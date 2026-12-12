"""Render the local walkthrough and mux exactly ten minutes of narration."""
import csv
import json
import os
import re
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
import pypdfium2
from PIL import Image, ImageDraw, ImageFont

BUILD = Path(__file__).resolve().parent
sys.path.insert(0, str(BUILD / "pydeps"))
import imageio_ffmpeg

ROOT = BUILD.parents[1]
APP = ROOT / "outputs/assignment5_coding/generated_application"
CAPTURES = BUILD / "captures"
FRAMES = BUILD / "build" / "frames"
FRAMES.mkdir(parents=True, exist_ok=True)
SCENES = json.loads((BUILD / "scenes.json").read_text(encoding="utf-8"))
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
WIDTH, HEIGHT, LENGTH, FPS = 1920, 1080, 20, 24
NAVY, PAPER, INK, TEAL = "#0C2D4D", "#F0F5F7", "#182E40", "#08756B"
CHAPTERS = [
    "Project overview", "Start TraceLab", "Workspace and agent handoffs",
    "Artifacts and version history", "Prepare link validation",
    "Run positive and negative checks", "Follow the Python implementation",
    "Graph and evidence", "Report export and database explorer",
    "Database relationships and project results",
]


def ffmpeg(*args, capture=False):
    return subprocess.run(
        [FFMPEG, "-hide_banner", "-nostdin", *map(str, args)],
        check=True, capture_output=capture, cwd=BUILD,
    )


def font(size, bold=False, mono=False):
    name = "consola.ttf" if mono else "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype("C:/Windows/Fonts/" + name, size)


def write(draw, xy, value, size, color=INK, bold=False, mono=False):
    draw.text(xy, value, font=font(size, bold, mono), fill=color)


def base_frame(index, title):
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, WIDTH, 126), fill=NAVY)
    write(draw, (64, 18), "GROUP NO. 3  /  TRACELAB DEMONSTRATION", 20, "#C6E9E3", True)
    write(draw, (64, 48), title, 49, "#FFFFFF", True)
    stamp = f"{index * LENGTH // 60:02d}:{index * LENGTH % 60:02d}"
    write(draw, (1745, 57), stamp, 31, "#C6E9E3", True)
    return img, draw


def screenshot(img, key, frame=None):
    with Image.open(frame or CAPTURES / (key + ".png")) as original:
        view = original.convert("RGB")
    if frame is None and key in {"valid-result", "invalid-result"}:
        view = view.crop((310, 175, 1130, 640))
    scale = min(1790 / view.width, 912 / view.height)
    view = view.resize((round(view.width * scale), round(view.height * scale)), Image.Resampling.LANCZOS)
    img.paste(view, ((WIDTH - view.width) // 2, 142 + (912 - view.height) // 2))


def excerpt(file, start, count):
    rows = file.read_text(encoding="utf-8-sig").splitlines()
    offset = next(i for i, line in enumerate(rows) if start in line)
    chunk = rows[offset:offset + count]
    indent = min(len(line) - len(line.lstrip()) for line in chunk if line.strip())
    return [f"{i:>3}  {line[indent:]}" for i, line in enumerate(chunk, offset + 1)]


def console(draw, file, rows):
    draw.rounded_rectangle((65, 174, 1855, 944), radius=20, fill="#142B3C")
    write(draw, (112, 215), file, 27, "#ABD8D2", True)
    draw.line((112, 266, 1808, 266), fill="#496578", width=2)
    size = 33
    while any(draw.textlength(line, font=font(size, mono=True)) > 1670 for line in rows):
        size -= 1
    for i, line in enumerate(rows):
        color = "#B7EFE2" if line.startswith(("PS>", ">", " 27", " 28")) else "#F1F7FA"
        write(draw, (113, 307 + i * 53), line, size, color, mono=True)


def info_rows(draw, rows):
    for index, (label, text) in enumerate(rows):
        y = 264 + 190 * index
        write(draw, (90, y), label, 36, TEAL, True)
        write(draw, (90, y + 58), text, 34)
        if index < len(rows) - 1:
            draw.line((90, y + 132, 1829, y + 132), fill="#CEDCE2", width=2)


def get_launch():
    result = subprocess.run([
        "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
        "-File", str(ROOT / "tools/start_traceability_ui.ps1"), "-NoBrowser",
    ], cwd=ROOT, check=True, capture_output=True, text=True)
    health = subprocess.run([
        "powershell.exe", "-NoProfile", "-Command",
        "Invoke-RestMethod http://127.0.0.1:5055/health | ConvertTo-Json -Compress",
    ], cwd=ROOT, check=True, capture_output=True, text=True)
    response = json.loads(health.stdout)
    assert response["status"] == "running"
    return [
        r"PS> powershell -ExecutionPolicy Bypass -File .\tools\start_traceability_ui.ps1 -NoBrowser",
        result.stdout.splitlines()[0],
        "",
        "PS> Invoke-RestMethod http://127.0.0.1:5055/health | ConvertTo-Json -Compress",
        health.stdout.strip(),
    ]


def render():
    deck_pdf = BUILD / "overview_render/Group_3_Project_Overview.pdf"
    pdf = pypdfium2.PdfDocument(deck_pdf)
    assert len(pdf) == 1
    slide = pdf[0].render(scale=2).to_pil().convert("RGB").resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    slide.save(FRAMES / "opening.png")
    tool_output = get_launch()
    with (CAPTURES / "traceability-report.csv").open(encoding="utf-8-sig", newline="") as stream:
        records = list(csv.DictReader(stream))
    exported = next(row for row in records if row["link_id"] == "UI-DEMO-L1")
    with (APP.parent / "fr_function_traceability.csv").open(encoding="utf-8-sig", newline="") as stream:
        fr = next(row for row in csv.DictReader(stream) if row["requirement_id"] == "FR-04")
    run = json.loads((CAPTURES / "run.json").read_text(encoding="utf-8"))
    assert run["valid"]["status"] == "VALID" and run["invalid"]["status"] == "BROKEN"
    assert run["workspace"] == {"artifacts": 6, "links": 7, "tables": 19}
    provision = json.loads((APP.parent / "sqlserver_execution_evidence.json").read_text(encoding="utf-8"))
    log = json.loads((APP.parent / "coding_agent_communication_log.json").read_text(encoding="utf-8"))

    for index, (key, title, _) in enumerate(SCENES):
        if key == "opening":
            continue
        img, draw = base_frame(index, title)
        if (CAPTURES / (key + ".png")).exists():
            screenshot(img, key)
        elif key == "launch":
            console(draw, "PowerShell  /  verified local command output", tool_output)
        elif key == "runtime":
            info_rows(draw, [
                ("Python web environment", ".venv_web runs Flask and Waitress. Dependencies are listed in web_requirements.txt."),
                ("SQL Server Express", "The application reads the local connection settings and uses the existing modeled schema."),
                ("Loopback address", "Open http://127.0.0.1:5055 in your browser."),
            ])
        elif key == "handoff":
            console(draw, "src/assignment5_coding_agent.py  /  build_handoff",
                    excerpt(ROOT / "src/assignment5_coding_agent.py", "def build_handoff", 11))
        elif key == "link-code":
            console(draw, "domain/traceability_link.py  /  CL-005",
                    excerpt(APP / "domain/traceability_link.py", "    def validate(", 8))
        elif key == "rule-code":
            console(draw, "domain/traceability_rule.py  /  CL-007",
                    excerpt(APP / "domain/traceability_rule.py", "    def isLinkValid(", 9))
        elif key == "mapping":
            info_rows(draw, [
                ("Requirement  " + fr["requirement_id"], fr["purpose"].capitalize()),
                ("Design use case  " + fr["use_case_ids"], "TraceabilityLink delegates eligibility to TraceabilityRule."),
                ("Python entry point", fr["function_name"]),
            ])
        elif key == "csv":
            console(draw, "traceability-report.csv  /  exported browser record", [
                f"{len(records)} exported rows   |   Selected row: {exported['link_id']}",
                "",
                "SOURCE              TARGET              KIND          STATUS    EVIDENCE",
                f"{exported['source_id']:<20}{exported['target_id']:<20}{exported['kind_name']:<14}"
                + f"{exported['status_name']:<10}{exported['evidence_id']}",
                "",
                "Rationale",
                exported["rationale"],
            ])
        elif key == "handoff-result":
            info_rows(draw, [
                ("Agent communication log", "Design sent to Coding. SQL acknowledgement: " + log[-1]["execution_status"]),
                ("SQL Server execution record", f"{provision['execution_status']}. {provision['verified_table_count']} tables verified."),
                ("Browser walkthrough", "Allowed link and self-link produce different results. The report CSV contains the stored trace."),
            ])
        elif key == "closing":
            for i, (number, label) in enumerate([("27", "Requirements"), ("13", "Domain classes"), ("19", "SQL Server tables")]):
                x = 100 + i * 590
                write(draw, (x, 317), number, 128, TEAL, True)
                write(draw, (x + 4, 464), label, 40, INK, True)
            draw.line((105, 595, 1800, 595), fill="#C4D6DE", width=2)
            write(draw, (105, 670), "FR-04  →  UC-008  →  Python rule  →  Browser result", 52, NAVY, True)
            write(draw, (105, 814), "LIU HAOCHENG and LU YINGJIE  /  GROUP NO. 3", 32, TEAL, True)
        else:
            raise ValueError("No frame builder for " + key)
        img.save(FRAMES / (key + ".png"), compress_level=3)
        for frame in sorted((CAPTURES / "motion" / key).glob("*.png")):
            motion_img, _ = base_frame(index, title)
            screenshot(motion_img, key, frame)
            motion_img.save(FRAMES / f"{key}-{frame.stem}.png", compress_level=3)


def create_audio(out=None, raw_dir=None, segment_count=None):
    out = out or BUILD / "narration.wav"
    raw_dir = raw_dir or BUILD / "audio"
    segment_count = len(SCENES) if segment_count is None else segment_count
    with wave.open(str(out), "wb") as combined:
        combined.setparams((1, 2, 48000, 0, "NONE", "not compressed"))
        for index in range(segment_count):
            raw = raw_dir / f"scene-{index:02}.wav"
            with wave.open(str(raw), "rb") as source:
                rate = source.getframerate()
                channels = source.getnchannels()
                assert source.getsampwidth() == 2
                samples = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2").reshape(-1, channels)
            audible = np.flatnonzero(np.max(np.abs(samples.astype(np.int32)), axis=1) >= 260)
            start = max(0, audible[0] - int(rate * .055))
            stop = min(len(samples), audible[-1] + int(rate * .11))
            assert stop > start
            duration = (stop - start) / rate
            tempo = duration / (LENGTH - .33)
            assert .65 < tempo < 1.45, (index, tempo)
            args = ["-loglevel", "error", "-i", raw,
                    "-af", f"atrim=start_sample={start}:end_sample={stop},asetpts=PTS-STARTPTS,"
                    f"atempo={tempo:.7f},highpass=f=75,volume=1.3,alimiter=limit=0.82,"
                    f"adelay=105:all=1,apad=whole_dur={LENGTH}",
                    "-t", str(LENGTH), "-ar", "48000", "-ac", "1", "-f", "s16le", "pipe:1"]
            fitted = ffmpeg(*args, capture=True).stdout
            assert len(fitted) == LENGTH * 48000 * 2
            combined.writeframes(fitted)
    return out


def stamp(seconds):
    ms = round(seconds * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_subtitles(target=None):
    # Split narration into short captions. Durations are weighted by spoken word count.
    all_cues = []
    for i, (_, _, text) in enumerate(SCENES):
        words = text.split()
        for j in range(0, len(words), 11):
            end = min(j + 11, len(words))
            t0 = i * LENGTH + .12 + (LENGTH - .35) * j / len(words)
            t1 = i * LENGTH + .12 + (LENGTH - .35) * end / len(words)
            all_cues.append(f"{len(all_cues)+1}\n{stamp(t0)} --> {stamp(t1)}\n{' '.join(words[j:end])}\n")
    target = target or BUILD / "demo.srt"
    target.write_text("\n".join(all_cues), encoding="utf-8")
    return target


def mux(audio, subtitles, target, opening=None, work_dir=None, metadata_title=None):
    work_dir = work_dir or BUILD
    timeline = work_dir / "frames.ffconcat"
    ordered = [key for key, _, _ in SCENES]
    # A single 60-second entry guarantees the exact opening slide hold.
    ordered_clips = [("opening", 60)]
    for key in ordered[3:]:
        motion_frames = sorted((CAPTURES / "motion" / key).glob("*.png"))
        ordered_clips.extend((f"{key}-{frame.stem}", .20) for frame in motion_frames)
        ordered_clips.append((key, LENGTH - .20*len(motion_frames)))
    assert abs(sum(seconds for _, seconds in ordered_clips) - 600) < 1e-6
    entries = ["ffconcat version 1.0"]
    for name, seconds in ordered_clips:
        frame = opening if name == "opening" and opening else FRAMES / (name + ".png")
        entries.extend([f"file '{os.path.relpath(frame, work_dir).replace(os.sep, '/')}'", f"duration {seconds}"])
    last = os.path.relpath(FRAMES / (ordered[-1] + ".png"), work_dir).replace(os.sep, "/")
    entries.append(f"file '{last}'")
    timeline.write_text("\n".join(entries) + "\n", encoding="ascii")
    meta = work_dir / "chapters.ffmeta"
    parts = [";FFMETADATA1", "title=" + (metadata_title or "Group 3 Capstone Project Demonstration")]
    for i, title in enumerate(CHAPTERS):
        parts += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={60000*i}", f"END={60000*(i+1)}", "title=" + title]
    meta.write_text("\n".join(parts) + "\n", encoding="utf-8")
    ffmpeg(
        "-v", "warning", "-y", "-f", "concat", "-safe", "0", "-i", timeline,
        "-i", audio, "-i", subtitles, "-f", "ffmetadata", "-i", meta,
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0", "-map_metadata", "3", "-map_chapters", "3",
        "-vf", f"fps={FPS},format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
        "-crf", "18", "-g", str(2 * FPS), "-threads", "8", "-c:a", "aac", "-b:a", "160k",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-disposition:s:0", "0",
        "-movflags", "+faststart", "-t", "600", target,
    )


if __name__ == "__main__":
    assert len(SCENES) * LENGTH == 600
    render()
    print("Rendered the overview, browser evidence, and code excerpts.", flush=True)
    audio = create_audio()
    print("Prepared 600 seconds of aligned English narration.", flush=True)
    destination = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else BUILD / "Group_3_Capstone_Demo.mp4"
    mux(audio, write_subtitles(), destination)
    print(destination)
