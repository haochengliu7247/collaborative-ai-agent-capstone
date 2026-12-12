"""Restore the release's pinned upstream Ollama models into a chosen model store."""

import argparse
import hashlib
import json
import re
import shutil
import tempfile
import urllib.request
from pathlib import Path


LOCK = Path(__file__).resolve().parents[1] / "models"
REGISTRY = "https://registry.ollama.ai/v2/library"
MODELS = {
    ("qwen3", "32b-q4_K_M"): "030ee887880fc378860c2dd35101da424377520441ae4bfe7be6deff8ade7840",
    ("qwen2.5-coder", "7b-instruct"): "dae161e27b0e90dd1856c8bb3209201fd6736d8eb66298e75ed87571486f4364",
}


def load_manifest(name, tag, checksum):
    raw = (LOCK / f"{name}-{tag}.manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError(f"Manifest checksum mismatch: {name}:{tag}")
    manifest = json.loads(raw)
    blobs = [manifest["config"], *manifest["layers"]]
    for blob in blobs:
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", blob["digest"]) or blob["size"] < 1:
            raise ValueError(f"Invalid blob descriptor: {name}:{tag}")
    return raw, blobs


def ensure_blob(store, name, blob):
    digest, size = blob["digest"], blob["size"]
    path = store / "blobs" / digest.replace(":", "-")
    if path.exists():
        with path.open("rb") as handle:
            actual = hashlib.file_digest(handle, "sha256").hexdigest()
        if path.stat().st_size != size or actual != digest[7:]:
            raise ValueError(f"Existing blob has a checksum mismatch: {path}")
        return
    request = urllib.request.Request(
        f"{REGISTRY}/{name}/blobs/{digest}", headers={"User-Agent": "TraceLab-Capstone-Restore"}
    )
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".part", delete=False) as file:
        stage = Path(file.name)
    try:
        h = hashlib.sha256()
        received = 0
        print(f"Downloading {digest[:19]} ({size:,} bytes)", flush=True)
        with urllib.request.urlopen(request, timeout=120) as response, stage.open("wb") as out:
            while chunk := response.read(4 * 1024 * 1024):
                received += len(chunk)
                if received > size:
                    raise ValueError(f"Unexpected size for {digest}")
                h.update(chunk)
                out.write(chunk)
        if received != size or h.hexdigest() != digest[7:]:
            raise ValueError(f"Downloaded blob has a checksum mismatch: {digest}")
        stage.rename(path)
    finally:
        stage.unlink(missing_ok=True)


def restore(store):
    jobs = []
    needed = {}
    for (name, tag), checksum in MODELS.items():
        raw, blobs = load_manifest(name, tag, checksum)
        dest = store / "manifests" / "registry.ollama.ai" / "library" / name / tag
        if dest.exists() and dest.read_bytes() != raw:
            raise FileExistsError(f"{dest} contains a different model. Choose a separate Ollama model store.")
        jobs.append((name, tag, raw, blobs, dest))
        for blob in blobs:
            if not (store / "blobs" / blob["digest"].replace(":", "-")).exists():
                needed[blob["digest"]] = blob["size"]
    (store / "blobs").mkdir(parents=True, exist_ok=True)
    if sum(needed.values()) > shutil.disk_usage(store).free:
        raise OSError(f"Need {sum(needed.values()):,} bytes free for missing Ollama blobs.")
    for name, tag, raw, blobs, dest in jobs:
        for blob in blobs:
            ensure_blob(store, name, blob)
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists():
            with dest.open("xb") as handle:
                handle.write(raw)
        print(f"Verified {name}:{tag}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", required=True, type=Path, help="Directory to set as OLLAMA_MODELS")
    args = parser.parse_args()
    restore(args.store.resolve())
