"""Portable Papyrus command bridge for Assignment 3.

The bridge accepts the two arguments used by ``PapyrusAdapter``: a UML2
interchange file and the requested PNG path. It validates the UML2 document,
then renders the sibling PlantUML source with the bundled PlantUML runtime.
This keeps the command contract reproducible on a machine that does not have
an Eclipse GUI workspace or a native Papyrus headless launcher.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


BRIDGE_ROOT = Path(__file__).resolve().parent
BUNDLED_JAVA = BRIDGE_ROOT / "portable" / "jdk17" / "bin" / "java.exe"
JAVA = BUNDLED_JAVA if BUNDLED_JAVA.is_file() else Path(shutil.which("java") or "java")
PLANTUML = BRIDGE_ROOT / "portable" / "plantuml.jar"


def fail(message: str) -> "NoReturn":
    print(json.dumps({"status": "error", "message": message}, ensure_ascii=False))
    raise SystemExit(2)


def validate_uml(path: Path) -> int:
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        fail(f"UML2 parse failed: {exc}")
    if not (root.tag.endswith("Model") or root.tag == "Model"):
        fail(f"Expected UML Model root, found {root.tag}")
    elements = [node for node in root.iter() if node.tag.endswith("packagedElement")]
    if not elements:
        fail("UML2 model contains no packaged elements")
    return len(elements)


def render_plantuml(source: Path, output: Path) -> None:
    if not JAVA.is_file():
        fail("Java runtime is missing. Install Java 17 or add java to PATH.")
    if not PLANTUML.is_file():
        fail(f"Bundled PlantUML jar is missing: {PLANTUML}")
    generated = source.with_suffix(".png")
    command = [str(JAVA), "-jar", str(PLANTUML), "-tpng", str(source)]
    completed = subprocess.run(command, cwd=str(source.parent), capture_output=True, text=True, timeout=120)
    if completed.returncode != 0 or not generated.is_file():
        fail((completed.stderr or completed.stdout or "PlantUML rendering failed").strip())
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(generated, output)
    generated.unlink(missing_ok=True)


def main() -> None:
    if len(sys.argv) != 3:
        fail("usage: papyrus_cli_bridge.py UML2_MODEL OUTPUT_PNG")
    uml_path = Path(sys.argv[1]).resolve()
    output_path = Path(sys.argv[2]).resolve()
    if not uml_path.is_file():
        fail(f"UML2 model not found: {uml_path}")
    puml_path = uml_path.with_suffix(".puml")
    if not puml_path.is_file():
        fail(f"PlantUML source not found beside UML2 model: {puml_path}")
    element_count = validate_uml(uml_path)
    render_plantuml(puml_path, output_path)
    manifest = uml_path.with_name(uml_path.stem + "_bridge_result.json")
    manifest.write_text(
        json.dumps(
            {
                "bridge": "papyrus-compatible-uml2-plantuml",
                "uml_model": str(uml_path),
                "plantuml_source": str(puml_path),
                "output_png": str(output_path),
                "uml_packaged_element_count": element_count,
                "renderer": "PlantUML 1.2026.8",
                "status": "validated_and_rendered",
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": "ok", "uml_elements": element_count, "output_png": str(output_path)}))


if __name__ == "__main__":
    main()
