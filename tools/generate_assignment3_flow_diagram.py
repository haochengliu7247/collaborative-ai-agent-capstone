"""Draw the two-agent Assignment 3 workflow for a landscape report page."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs" / "assignment3" / "diagrams" / "agent_input_output_flow.png"
W, H = 3000, 1890
NAVY = "#173B63"
INK = "#1A2C3D"
MUTED = "#52677B"
BLUE = "#2872AA"
GREEN = "#DFF2E9"
LILAC = "#ECE8FA"
PALE = "#EAF4FC"
AMBER = "#FFF0D8"
WHITE = "#FFFFFF"
EDGE = "#A9BDCE"


def font(size: int, bold: bool = False):
    names = ([r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
             if bold else [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"])
    return ImageFont.truetype(next(name for name in names if Path(name).exists()), size)


F_TITLE = font(68, True)
F_SUB = font(36)
F_HEAD = font(43, True)
F_BODY = font(36)
F_SMALL = font(32)
F_STEP = font(32, True)


def text_lines(draw, x, y, lines, chosen_font=F_BODY, color=INK, gap=48):
    for line in lines:
        draw.text((x, y), line, font=chosen_font, fill=color)
        y += gap


def card(draw, box, title, lines, fill, *, head=F_HEAD, body=F_BODY):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=24, fill=fill, outline=EDGE, width=3)
    draw.text((x1 + 34, y1 + 20), title, font=head, fill=NAVY)
    text_lines(draw, x1 + 34, y1 + 82, lines, body, INK, 48)


def arrow(draw, x1, y1, x2, y2):
    draw.line((x1, y1, x2, y2), fill=BLUE, width=9)
    if x1 == x2:
        draw.polygon(((x2, y2), (x2 - 20, y2 - 28), (x2 + 20, y2 - 28)), fill=BLUE)
    else:
        draw.polygon(((x2, y2), (x2 - 28, y2 - 20), (x2 - 28, y2 + 20)), fill=BLUE)


def pill(draw, xy, label, fill):
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=24, fill=fill)
    draw.text((x1 + 25, y1 + 10), label, font=F_STEP, fill=NAVY)


def main():
    image = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(image)
    draw.text((76, 30), "Assignment 3  Input → Agent → Output", font=F_TITLE, fill=NAVY)
    draw.text((80, 121), "Two agents exchange one complete package; a review checkpoint records unresolved decisions.", font=F_SUB, fill=MUTED)

    pill(draw, (80, 190, 420, 260), "1  INPUT", PALE)
    card(draw, (80, 280, 1430, 510), "Optimized requirements", [
        "outputs/02_requirements_optimized.md",
        "27 IDs: 13 functional, 10 data, 4 non-functional",
        "Full statements, status, and traceability matrix",
    ], PALE)
    card(draw, (1570, 280, 2920, 510), "Instructor UML and database source", [
        "inputs/instructor_source.md",
        "13 classes, 3 enums, 11 associations",
        "19 tables with columns, keys, and constraints",
    ], PALE)

    arrow(draw, 1500, 520, 1500, 576)
    pill(draw, (80, 590, 1130, 660), "2  REQUIREMENTS AGENT", LILAC)
    card(draw, (80, 680, 1780, 960), "Agent 1  Requirements Agent", [
        "Reads both input files and preserves source facts.",
        "Extracts requirements, UML elements, and all 19 tables.",
        "Marks 10 added UML methods as design proposals.",
    ], LILAC)
    arrow(draw, 1790, 820, 1870, 820)
    card(draw, (1880, 680, 2920, 960), "Output  Complete JSON package", [
        "requirements_agent_package.json",
        "27 requirements, 13 classes, 3 enums,",
        "11 associations, 19 tables",
    ], GREEN)

    card(draw, (80, 1010, 1430, 1245), "ChatGPT review checkpoint", [
        "Checks source alignment, 27 IDs, matrix,",
        "testability, and model conflicts.",
        "Writes concrete findings; does not edit package.",
    ], AMBER, head=F_HEAD, body=F_SMALL)
    arrow(draw, 2410, 970, 2410, 1004)
    card(draw, (1570, 1010, 2920, 1245), "Automatic inter-agent hand-off", [
        "InterAgentChannel.send() → receive()",
        "Same message ID and SHA-256 at both ends.",
        "manual_model_input = false",
    ], GREEN, head=F_HEAD, body=F_SMALL)

    draw.line((2410, 1245, 2410, 1280, 750, 1280, 750, 1372), fill=BLUE, width=9)
    draw.polygon(((750, 1400), (730, 1372), (770, 1372)), fill=BLUE)
    pill(draw, (80, 1310, 670, 1380), "3  MODELLING AGENT", LILAC)
    card(draw, (80, 1400, 1430, 1640), "Agent 2  Modelling Agent", [
        "Receives only the channel package.",
        "Sends UML to Papyrus and 19 tables",
        "to the independent ERD adapter.",
    ], LILAC)
    arrow(draw, 1440, 1520, 1530, 1520)
    card(draw, (1540, 1400, 2920, 1640), "Output  Three diagrams", [
        "Papyrus use-case PNG + editable UML",
        "Papyrus class PNG + editable UML",
        "Separate ERD PNG + SQL schema",
    ], GREEN)
    draw.line((80, 1700, 2920, 1700), fill=EDGE, width=3)
    text_lines(draw, 80, 1732, [
        "Evidence: requirements_agent_package.json  •  chatgpt_review.md  •  agent_communication_log.jsonl",
        "Editable Papyrus files: .uml + .notation + .di  •  PlantUML PNGs are separate previews",
    ], F_SMALL, MUTED, 51)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUTPUT, dpi=(300, 300))
    print(f"Saved {OUTPUT} ({W}x{H})")


if __name__ == "__main__":
    main()
