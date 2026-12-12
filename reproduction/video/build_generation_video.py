"""Create the generation-first walkthrough from saved local artifacts."""
import csv
import json
import re
import textwrap
from pathlib import Path

import pypdfium2
from PIL import Image

import assemble_demo as video

work = video.BUILD / "build"
final_stage = work
project = video.ROOT
outputs = project / "outputs"
coding = outputs / "assignment5_coding"
app = coding / "generated_application"
video.SCENES = json.loads((video.BUILD / "scenes.json").read_text(encoding="utf-8"))
video.FRAMES = work / "frames"
video.FRAMES.mkdir(exist_ok=True)
video.CHAPTERS = [
    "Title and project overview", "Outline and project inputs",
    "Generating and reviewing requirements", "Requirements, models and design",
    "Generating the coding manifest", "Generated mapping, test plan and SQL response",
    "Scripted build, reliance on AI and context limits", "Generation obstacles and code",
    "Run TraceLab and test the allowed link", "Self-link, report and conclusion",
]
assert len(video.SCENES) == 30 and all(row[0] == "opening" for row in video.SCENES[:3])

deck = pypdfium2.PdfDocument(outputs.parent / "deliverables/Presentation.pdf")
assert len(deck) == 6


def textfile(relative):
    return (project / relative).read_text(encoding="utf-8-sig")


def section(relative, start, count):
    lines = textfile(relative).splitlines()
    i = next(i for i, line in enumerate(lines) if start in line)
    return lines[i:i + count]


def req(relative, design_id):
    prefix = f"| {design_id} |"
    line = next(line for line in textfile(relative).splitlines() if line.startswith(prefix))
    return [part.strip().replace("**", "").replace("\u0060", "") for part in line.strip("|").split("|")]


def card(draw, source, lines):
    wrapped = []
    for line in lines:
        wrapped.extend(textwrap.wrap(line, width=95, replace_whitespace=False, subsequent_indent="  ") or [""])
    if len(wrapped) > 11:
        raise ValueError(f"Too much evidence for {source}: {len(wrapped)} lines")
    video.console(draw, source, wrapped)


def deck_frame(index, key):
    image = deck[index].render(scale=2).to_pil().convert("RGB")
    image.resize((video.WIDTH, video.HEIGHT), Image.Resampling.LANCZOS).save(video.FRAMES / (key + ".png"))


def fitted_image(canvas, path, max_size):
    with Image.open(path) as source:
        graphic = source.convert("RGB")
    graphic.thumbnail(max_size, Image.Resampling.LANCZOS)
    canvas.paste(graphic, ((video.WIDTH - graphic.width) // 2, 151))


draft = "outputs/assignment5_coding/local_coding_agent_manifest.md"
agent_ack = "outputs/assignment5_coding/local_sqlserver_agent_acknowledgement.md"
coding_input = "outputs/assignment5_coding/design_agent_to_coding_agent_input.md"
req_raw = "outputs/01_requirements_raw.md"
req_optimized = "outputs/02_requirements_optimized.md"
requirements_code = project / "src/requirements_agent.py"
coding_code = project / "src/assignment5_coding_agent.py"
review_data = json.loads((project / "thesis/evidence.json").read_text(encoding="utf-8"))
version_counts = [len(row["ids"]) for row in review_data["versions"]]
assert version_counts == [22, 25, 27]
with (coding / "fr_function_traceability.csv").open(encoding="utf-8-sig", newline="") as stream:
    mapping = {row["requirement_id"]: row for row in csv.DictReader(stream)}
assert mapping["FR-06"]["function_name"] == "assign_stakeholder_to_requirement"
assert "### FR-06: Create Version" in textfile(draft)
sql = json.loads((coding / "sqlserver_execution_evidence.json").read_text(encoding="utf-8"))
assert sql["verified_table_count"] == 19 and sql["execution_status"] == "PASS"
observed = json.loads((project / "evidence/browser_validation.json").read_text(encoding="utf-8"))
assert observed["valid"]["status"] == "VALID" and observed["invalid"]["status"] == "BROKEN"

deck_frame(0, "opening")
deck_frame(1, "outline")
deck_frame(2, "pipeline-slide")
for index, (key, title, _) in enumerate(video.SCENES):
    if key in {"opening", "outline", "pipeline-slide"}:
        continue
    image, draw = video.base_frame(index, title)
    if (video.CAPTURES / (key + ".png")).exists():
        video.screenshot(image, key)
    elif key == "source":
        card(draw, "inputs/instructor_source.md  /  source excerpt", [
            next(line for line in textfile("inputs/instructor_source.md").splitlines()
                 if "| TraceabilityRule | Class | isLinkValid |" in line).replace("\u0060", ""),
            "",
            "Related source tables",
            *[line for line in textfile("inputs/instructor_source.md").splitlines()
              if re.match(r"^### Table (16|17|18):", line)],
        ])
    elif key == "req-prompt":
        card(draw, "src/requirements_agent.py  /  requirements prompt excerpt", [
            *section("src/requirements_agent.py", "Your source of truth is ONLY", 4),
            "",
            *section("src/requirements_agent.py", "For important functions use this reasoning method:", 2),
            "",
            *section("src/requirements_agent.py", "For each major function identify Function ID", 2),
        ])
    elif key in {"req-raw", "req-refined"}:
        source = req_raw if key == "req-raw" else req_optimized
        found = req(source, "FR-04")
        card(draw, Path(source).name + "  /  FR-04 row", [found[0], "", found[1], "", "Source basis", found[2]])
    elif key == "req-review":
        video.info_rows(draw, [
            (f"Agent draft   {version_counts[0]} IDs", "01_requirements_raw.md preserves the first generation."),
            (f"Human review   {version_counts[1]} IDs", "requirements_review_completed.md records reviewed revisions."),
            (f"Optimized baseline   {version_counts[2]} IDs", "02_requirements_optimized.md supplies the downstream agents."),
        ])
    elif key == "modelling":
        fitted_image(image, outputs / "assignment3/diagrams/use_case_diagram_papyrus.png", (1680, 835))
        video.write(draw, (72, 1014), "Saved Papyrus use-case output", 24, video.TEAL, True)
    elif key == "design":
        branch = section("outputs/assignment4_design/design_agent_output.md", "#### **2. Validate Trace Link (UC-008)**", 21)
        card(draw, "design_agent_output.md  /  fields from the generated use case", [
            branch[0].lstrip("# ").replace("**", ""),
            "Request",
            *[line.strip() for line in branch if "source_artifact_id" in line or "target_artifact_id" in line],
            "Response",
            *[line.strip() for line in branch if '"is_valid"' in line or '"rule_violations"' in line],
            "Traceability    UC-008 / FR-04",
        ])
    elif key == "handoff":
        video.console(draw, "src/assignment5_coding_agent.py  /  build_handoff",
                      video.excerpt(coding_code, "def build_handoff", 11))
    elif key == "coding-prompt":
        card(draw, Path(coding_input).name + "  /  prompt excerpt", [
            *section(coding_input, "Coding constraints:", 4),
        ])
    elif key == "crew":
        rows = textfile("src/assignment5_coding_agent.py").splitlines()
        config = next(row.strip() for row in rows if "llm = LLM(" in row)
        sequential = next(row.strip() for row in rows if "crew = Crew(" in row)
        card(draw, "src/assignment5_coding_agent.py  /  orchestration excerpt", [
            config,
            "",
            "Task 1   Coding Agent produces implementation manifest",
            "Task 2   SQL Server Agent receives Task 1 as context",
            "",
            sequential,
            "result = crew.kickoff(inputs={})",
        ])
    elif key == "manifest":
        card(draw, Path(draft).name + "  /  AI output excerpt", section(draft, "### FR-04: Validate Trace Link", 4))
    elif key == "test-plan":
        card(draw, Path(draft).name + "  /  proposed checks", section(draft, "## Test Plan", 11))
    elif key == "ack":
        card(draw, Path(agent_ack).name + "  /  output of Task 2", section(agent_ack, "Provisioning acknowledgement", 9))
    elif key == "builder":
        video.console(draw, "src/assignment5_coding_agent.py  /  saved responses and scripted build",
                      video.excerpt(coding_code, "coding, acknowledgement = run_local_crewai(handoff)", 4))
    elif key == "reliance":
        video.info_rows(draw, [
            ("AI drafts the specification and plans", "The agent outputs supply requirement statements, design and implementation guidance."),
            ("Scripts produce the artifacts", "Host code writes the first Python and SQL source files."),
            ("Engineers make the final decisions", "Review fixes semantic mismatches. Local checks verify selected behavior in the finished app."),
        ])
    elif key == "truncation":
        video.info_rows(draw, [
            ("Requirements context   8,192 tokens configured", "Ollama logged truncated = 1 after 8,306 processed tokens."),
            ("Coding handoff   30,000 characters", "build_handoff appends design[:30000] after the requirement and inventory IDs."),
            ("Review the transmitted sections", "Compare the saved handoff with the source design before using the draft."),
        ])
    elif key == "drift":
        video.info_rows(draw, [
            ("Generated manifest", "FR-06   Create Version"),
            ("Reviewed source requirement", "FR-06   Requirement-to-stakeholder association"),
            ("Implementation mapping", mapping["FR-06"]["function_name"] + "   |   UC-002"),
        ])
    elif key == "provision":
        video.info_rows(draw, [
            ("Agent acknowledgement", "PENDING_CONNECTION_CONFIGURATION"),
            ("Separate SQL Server execution record", f"{sql['execution_status']}   /   {sql['verified_table_count']} tables verified"),
            ("Runnable application", "TraceLab reads from the provisioned SQL Server schema."),
        ])
    elif key == "code":
        video.console(draw, "domain/traceability_link.py  /  CL-005 invokes CL-007",
                      video.excerpt(app / "domain/traceability_link.py", "    def validate(", 8))
    elif key == "launch":
        card(draw, "PowerShell  /  local output from the recorded demo", [
            r"PS> .\tools\start_traceability_ui.ps1 -NoBrowser",
            "TraceLab is running at http://127.0.0.1:5055",
            "",
            "PS> Invoke-RestMethod http://127.0.0.1:5055/health | ConvertTo-Json -Compress",
            '{"application":"TMS local console","status":"running"}',
        ])
    elif key == "closing":
        video.info_rows(draw, [
            ("Generation", "Specific tasks and IDs make each AI-produced draft inspectable."),
            ("Review", "Compare requirement meaning with the source before turning a draft into code."),
            ("Verification", "FR-04 is traceable from its requirement and manifest to Python and two observed outcomes."),
        ])
    else:
        raise ValueError(f"No evidence frame for {key}")
    image.save(video.FRAMES / (key + ".png"), compress_level=3)
    for frame in sorted((video.CAPTURES / "motion" / key).glob("*.png")):
        still, _ = video.base_frame(index, title)
        video.screenshot(still, key, frame)
        still.save(video.FRAMES / f"{key}-{frame.stem}.png", compress_level=3)

print("Rendered the saved prompt, generation, code and browser evidence.", flush=True)
narration = video.create_audio(work / "narration.wav", work / "audio")
target = final_stage / "Generation_Process_Demo.mp4"
video.mux(narration, video.write_subtitles(work / "demo.srt"), target,
          work_dir=work, metadata_title="Collaborative AI Agent for Software Development: Coding & Testing")
print(target)
