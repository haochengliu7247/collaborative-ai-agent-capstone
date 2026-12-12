"""Draw the Assignment 4 Requirements/Modelling to Design Agent workflow."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs" / "assignment4_design" / "design_agent_input_output_flow.png"
W, H = 3200, 2100
NAVY = "#163A5F"
INK = "#172A3A"
MUTED = "#536779"
BLUE = "#2474AA"
PALE = "#EAF4FC"
LILAC = "#EEEAFB"
GREEN = "#E3F4EA"
AMBER = "#FFF1D9"
WHITE = "#FFFFFF"
EDGE = "#A9BECE"


def font(size: int, bold: bool = False):
    candidates = ([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"] if bold else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"])
    return ImageFont.truetype(next(path for path in candidates if Path(path).exists()), size)


TITLE = font(68, True)
SUB = font(34)
HEAD = font(40, True)
BODY = font(31)
SMALL = font(28)
STEP = font(31, True)


def lines(draw, x, y, values, chosen=BODY, color=INK, gap=43):
    for value in values:
        draw.text((x, y), value, font=chosen, fill=color)
        y += gap


def card(draw, box, title, values, fill, body=BODY):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=24, fill=fill, outline=EDGE, width=3)
    draw.text((x1 + 30, y1 + 18), title, font=HEAD, fill=NAVY)
    lines(draw, x1 + 30, y1 + 75, values, body, INK, 43)


def arrow(draw, start, end, label=None, reverse=False):
    x1, y1 = start
    x2, y2 = end
    draw.line((x1, y1, x2, y2), fill=BLUE, width=8)
    if abs(x2 - x1) >= abs(y2 - y1):
        tip = ((x2, y2), (x2 - 27 if x2 > x1 else x2 + 27, y2 - 18), (x2 - 27 if x2 > x1 else x2 + 27, y2 + 18))
    else:
        tip = ((x2, y2), (x2 - 18, y2 - 27 if y2 > y1 else y2 + 27), (x2 + 18, y2 - 27 if y2 > y1 else y2 + 27))
    draw.polygon(tip, fill=BLUE)
    if reverse:
        arrow(draw, end, start)
    if label:
        draw.text(((x1 + x2) // 2 - 110, (y1 + y2) // 2 - 38), label, font=SMALL, fill=NAVY)


def pill(draw, box, label, fill):
    draw.rounded_rectangle(box, radius=22, fill=fill)
    draw.text((box[0] + 22, box[1] + 10), label, font=STEP, fill=NAVY)


def main():
    image = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(image)
    draw.text((70, 28), "Assignment 4  Direct Input → Design AI-Agent → Output", font=TITLE, fill=NAVY)
    draw.text((74, 120), "Two upstream AI agents send complete, hash-checked artifacts directly to one local CrewAI Design Agent.", font=SUB, fill=MUTED)

    pill(draw, (75, 190, 520, 252), "1  DIRECT INPUTS", PALE)
    card(draw, (75, 275, 1510, 555), "AI Requirements Agent output", [
        "27 preserved IDs: FR-01..FR-13, DIR-01..DIR-10, NFR-01..NFR-04",
        "Complete optimized requirement statements and traceability matrix",
        "Direct message A: message ID + SHA-256; manual_design_input=false",
    ], PALE, SMALL)
    card(draw, (1690, 275, 3125, 555), "AI Modelling Agent output", [
        "Full use-case XMI: 6 actors and 13 stable UC IDs",
        "Full class XMI: 13 stable CL IDs; full ER DOT: 19 TB IDs",
        "Direct message B: message ID + SHA-256; manual_design_input=false",
    ], PALE, SMALL)

    arrow(draw, (795, 555), (1320, 720), "message A")
    arrow(draw, (2405, 555), (1880, 720), "message B")

    pill(draw, (75, 650, 650, 712), "2  DESIGN AI-AGENT", LILAC)
    card(draw, (530, 720, 2670, 1080), "Local CrewAI Design Agent", [
        "Model: qwen3 32B Q4_K_M • local Ollama • 32,768-token context",
        "Task 1: high-level architecture + component DOT + UI + API contracts",
        "Task 2: full low-level design for every UC-xxx",
        "Task 3: full low-level design for every CL-xxx and TB-xxx",
        "Constraint: no new main requirements, use cases, classes, or tables",
    ], LILAC)

    arrow(draw, (1600, 1080), (1600, 1190), "three results")
    pill(draw, (75, 1120, 540, 1182), "3  OUTPUTS", GREEN)
    card(draw, (75, 1210, 1000, 1510), "High-level design", [
        "Component architecture as raw DOT",
        "Layers, modules, services, dependencies",
        "Messages, events and external interfaces",
    ], GREEN, SMALL)
    card(draw, (1135, 1210, 2065, 1510), "Low-level design", [
        "13 detailed use-case contracts",
        "13 detailed classes and methods",
        "19 detailed database tables",
    ], GREEN, SMALL)
    card(draw, (2200, 1210, 3125, 1510), "Implementation contracts", [
        "Screens, navigation and UI states",
        "Service APIs, payloads and errors",
        "Traceability IDs for coding and tests",
    ], GREEN, SMALL)

    arrow(draw, (900, 1570), (900, 1740), "design package")
    arrow(draw, (2300, 1570), (2300, 1740), "design package")
    card(draw, (260, 1740, 1450, 1955), "Downstream Coding Agent", [
        "Consumes component, class, API and schema contracts",
        "Returns implementation questions against design IDs",
    ], AMBER, SMALL)
    card(draw, (1750, 1740, 2940, 1955), "Downstream Testing Agent", [
        "Consumes use-case, validation and error contracts",
        "Builds tests mapped to FR / UC / CL / TB IDs",
    ], AMBER, SMALL)

    draw.line((75, 2010, 3125, 2010), fill=EDGE, width=3)
    draw.text((80, 2032), "Evidence: design_agent_input_artifacts.md • design_agent_communication_log.jsonl • design_agent_output.md • design_output_coverage.json", font=SMALL, fill=MUTED)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, dpi=(300, 300))
    print(f"Saved {OUTPUT} ({W}x{H})")


if __name__ == "__main__":
    main()
