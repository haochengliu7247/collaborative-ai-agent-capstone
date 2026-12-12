import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const build = path.dirname(fileURLToPath(import.meta.url));
const project = path.resolve(build, "../..");
const skill = process.env.TRACELAB_PRESENTATION_SKILL;
const python = process.env.TRACELAB_PYTHON ?? "python";
if (!skill) throw new Error("Set TRACELAB_PRESENTATION_SKILL to the local presentation skill directory.");
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
let slide = deck.slides.add();
const navy = "#0C2D4D", slate = "#203C53", teal = "#08756B", paper = "#F4F7F8";
const noLine = { width: 0, fill: "none" };
slide.background.fill = paper;
const rectangle = (name, left, top, width, height, fill) =>
  slide.shapes.add({ name, geometry: "rect", position: { left, top, width, height }, fill, line: noLine });
function text(name, value, left, top, width, height, fontSize, color, bold = false) {
  const box = slide.shapes.add({
    name, geometry: "textbox", position: { left, top, width, height }, fill: "none", line: noLine,
  });
  box.text = value;
  box.text.style = {
    typeface: "Arial", fontSize, color, bold, insets: 0, verticalAlignment: "top",
    alignment: "left", autoFit: "none", wrap: "square",
  };
}
rectangle("Header field", 0, 0, 1280, 335, navy);
rectangle("Header accent", 0, 335, 1280, 6, teal);
text("Group", "GROUP NO. 3", 72, 53, 850, 38, 25, "#BCE8E1", true);
text("Project title", "Collaborative AI Agent for Software\nDevelopment: Coding & Testing",
  72, 101, 1150, 139, 53, "#FFFFFF", true);
text("Authors", "LIU HAOCHENG and LU YINGJIE", 74, 251, 1120, 47, 31, "#FFFFFF", true);
text("Affiliation and advisor", "Wenzhou-Kean University     /     Advisor Dr. Nasser Mustafa",
  75, 296, 1120, 28, 20, "#CBDFEB");

const sections = [
  ["Purpose", "Study how AI agents generate the artifacts that guide software coding and verification."],
  ["Objectives", "Explain the generation steps, identify where engineers intervene, and trace one agent output into running Python code."],
  ["Core functionality", "TraceLab registers artifacts, tracks versions and evidence, validates links against rules, and exports traceability reports."],
];
for (const [i, [name, detail]] of sections.entries()) {
  const y = 378 + i * 104;
  text(name, name, 75, y, 270, 46, 27, teal, true);
  text(name + " description", detail, 357, y - 1, 830, 80, 27, slate);
  if (i < 2) rectangle(name + " divider", 75, y + 77, 1130, 1, "#CAD8DF");
}
slide.speakerNotes.text = "Source: LIU HAOCHENG and LU YINGJIE, Collaborative AI Agent for Software Development: Coding & Testing, Chapters 1, 3 and 4. TraceLab is the runnable case study. Group No. 3 is the recording assignment group.";

const includeWalkthrough = process.argv.includes("--full");
if (includeWalkthrough) {
  const border = "#CAD8DF";
  const white = "#FFFFFF";
  function contentPage(title) {
    slide = deck.slides.add();
    slide.background.fill = paper;
    rectangle("Header field", 0, 0, 1280, 126, navy);
    rectangle("Header accent", 0, 126, 1280, 5, teal);
    text("Group", "GROUP NO. 3", 73, 22, 300, 24, 18, "#BCE8E1", true);
    text("Title", title, 72, 51, 1140, 58, 45, white, true);
  }

  contentPage("Outline");
  const outline = [
    ["01", "Generation process", "How Requirements, Modelling, Design and Coding Agents turn inputs into outputs."],
    ["02", "Reliance on AI", "What the model drafts, what the builder writes and what engineers verify."],
    ["03", "Generation obstacles", "Context limits, changes in requirement meaning and missing SQL configuration."],
    ["04", "TraceLab example", "FR-04 from design to Python, then an allowed pair and a self-link in the browser."],
    ["05", "Conclusion", "What made the generated artifacts useful for implementation."],
  ];
  for (const [i, [number, heading, detail]] of outline.entries()) {
    const y = 166 + i * 102;
    text(heading + " number", number, 73, y, 65, 43, 33, teal, true);
    text(heading, heading, 150, y, 1050, 38, 29, navy, true);
    text(heading + " detail", detail, 151, y + 40, 1045, 38, 22, slate);
    if (i < outline.length - 1) rectangle(heading + " divider", 150, y + 79, 1058, 1, border);
  }
  slide.speakerNotes.text = "The outline follows the instructor's classroom guidance. It leads with generation and uses TraceLab to show the implementation result.";

  contentPage("Generation Process");
  text("Workflow context", "CrewAI coordinates local model tasks. The center column shows how each agent transforms its input.",
    73, 156, 1134, 72, 27, slate);
  const lanes = [
    { name: "Input", x: 72, w: 270 },
    { name: "AI Agent Process", x: 369, w: 479 },
    { name: "Output", x: 875, w: 333 },
  ];
  for (const lane of lanes) {
    text(lane.name + " heading", lane.name, lane.x + 14, 232, lane.w - 28, 31, 22, teal, true);
  }
  const stages = [
    ["Instructor UML and SQL", "Requirements Agent drafts and revises IDs", "Reviewed requirements"],
    ["Requirements + UML/ER", "Modelling Agent builds UML and ER artifacts", "Use cases, classes and ER"],
    ["Requirements + models", "Design Agent allocates class responsibilities", "Detailed design"],
    ["IDs + selected design text", "Coding Agent drafts mappings and a test plan", "Implementation manifest"],
  ];
  for (const [i, cells] of stages.entries()) {
    const y = 267 + 73 * i;
    for (const [j, lane] of lanes.entries()) {
      rectangle(lane.name + " cell " + (i + 1), lane.x, y, lane.w, 59, j === 1 ? "#DFEBF3" : white);
      text(lane.name + " stage " + (i + 1), cells[j], lane.x + 14, y + 15, lane.w - 28, 31, 20, slate, j === 1);
    }
    for (const x of [348, 854]) {
      slide.shapes.add({ name: "Stage connector", geometry: "rightArrow",
        position: { left: x, top: y + 24, width: 15, height: 11 }, fill: teal, line: noLine });
    }
  }
  rectangle("Implementation divider", 72, 581, 1136, 1, border);
  text("Implementation", "The saved files connect each task to the next. The Coding Agent's manifest becomes the input to the SQL Server Agent's review.",
    73, 602, 1134, 68, 25, slate);
  slide.speakerNotes.text = "Source: capstone thesis, Chapter 3 sections 3.3–3.6. Inputs and boundaries are documented in design_agent_input_manifest.json and src/assignment5_coding_agent.py.";

  function processRows(rows, top = 165, rowHeight = 112) {
    for (const [i, [heading, detail]] of rows.entries()) {
      const y = top + i * rowHeight;
      text(heading, heading, 73, y, 304, 64, 25, teal, true);
      text(heading + " detail", detail, 394, y, 810, 82, 24, slate);
      if (i < rows.length - 1) rectangle(heading + " divider", 73, y + rowHeight - 18, 1135, 1, border);
    }
  }
  contentPage("How the Coding Agent generates its plan");
  processRows([
    ["1. Assemble the prompt", "Load requirements and the design manifest. Carry requirement, use-case, class and table IDs into the coding task."],
    ["2. Generate the manifest", "CrewAI calls local Qwen2.5-Coder. The task requests a module plan, requirement mappings and a test plan."],
    ["3. Review the SQL request", "The SQL Server Agent receives the first task's output. Its acknowledgement records pending connection configuration."],
    ["4. Build and verify", "A scripted builder writes initial Python and SQL files. Engineers revise class ownership and check runtime behavior."],
  ], 174, 120);
  slide.speakerNotes.text = "Sources: src/assignment5_coding_agent.py, outputs/assignment5_coding/design_agent_to_coding_agent_input.md, local_coding_agent_manifest.md and local_sqlserver_agent_acknowledgement.md.";

  contentPage("AI reliance and generation obstacles");
  processRows([
    ["AI drafts, engineers decide", "We use agents for draft specifications, design and implementation planning. Scripts and engineers create, review and validate the runnable application."],
    ["Context limits", "The requirements run logged truncation. The coding handoff includes only the first 30,000 design characters."],
    ["Requirement meaning drift", "The draft called FR-06 “Create Version.” The reviewed specification and implementation retain stakeholder assignment."],
    ["Execution evidence", "The agent acknowledgement says pending. A separate SQL Server provisioning record shows 19 tables verified."],
  ], 174, 120);
  slide.speakerNotes.text = "Sources: diagnostics/requirements_run_001.txt, src/assignment5_coding_agent.py, outputs/02_requirements_optimized.md, local_coding_agent_manifest.md, fr_function_traceability.csv and sqlserver_execution_evidence.json.";

  contentPage("TraceLab example and conclusion");
  text("Validation route", "FR-04  →  UC-008  →  Coding manifest  →  Python  →  Browser", 73, 165, 1134, 48, 31, navy, true);
  processRows([
    ["Generated mapping", "The Coding Agent proposed validate_trace_link. The final implementation delegates from TraceabilityLink.validate to TraceabilityRule.isLinkValid."],
    ["Observed results", "The allowed implementation-to-requirement pair returned VALID. A self-link returned BROKEN under the same rule."],
    ["Conclusion", "A structured handoff helps engineers locate the intent. Comparing the draft with its source and running checks connects the plan to working code."],
  ], 251, 128);
  slide.speakerNotes.text = "Sources: design_agent_output.md, local_coding_agent_manifest.md, domain/traceability_link.py, domain/traceability_rule.py, browser captures and captures/run.json.";
}

const draft = path.join(build, includeWalkthrough ? "walkthrough_deck_draft.pptx" : "overview_draft.pptx");
await (await PresentationFile.exportPptx(deck)).save(draft);
const { finalizePresentation } = await import(pathToFileURL(
  path.join(skill, "container_tools/artifact_tool_utils.mjs"),
).href);
const fileName = includeWalkthrough ? "Group_3_Capstone_Presentation.pptx" : "Group_3_Project_Overview.pptx";
const deliverable = process.argv.slice(2).find(argument => argument !== "--full") ??
  path.join(project, "reproduction/video/build", fileName);
await fs.mkdir(path.dirname(deliverable), { recursive: true });
const receipt = await finalizePresentation({
  workspaceDir: project, candidatePath: draft, finalPath: deliverable, pythonExecutable: python,
  integrityValidatorPath: path.join(skill, "container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skill, "container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000"],
  explicitTotalSlideCount: includeWalkthrough ? 6 : 1,
  requiredNativeTableOwnerSlides: [], requiredNativeChartOwnerSlides: [],
  fontPolicy: { basis: "design", families: ["Arial"] }, verifyArtifactToolImport: true,
  receiptPath: path.join(build, "overview-validation-" + Date.now() + ".json"),
});
console.log(receipt.finalPath);
