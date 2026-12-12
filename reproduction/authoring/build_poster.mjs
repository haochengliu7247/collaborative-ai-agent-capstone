import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";
import sharp from "sharp";

const build = path.dirname(fileURLToPath(import.meta.url));
const project = path.resolve(build, "../..");
const thesis = path.join(project, "thesis");
const destination = path.join(project, "reproduction/video/build");
const skill = process.env.TRACELAB_PRESENTATION_SKILL;
const python = process.env.TRACELAB_PYTHON ?? "python";
if (!skill) throw new Error("Set TRACELAB_PRESENTATION_SKILL to the local presentation skill directory.");
const factor = 96 / 50.8;
const deck = Presentation.create({ slideSize: { width: 1682 * factor, height: 1188 * factor } });
const slide = deck.slides.add();
slide.background.fill = "#FFFFFF";
const navy = "#0C2D4D";
const ink = "#15283B";
const light = "#EBEFF2";
const muted = "#40576C";
const teal = "#076B64";
const outline = "#BFCDD8";
const white = "#FFFFFF";
const none = { width: 0, fill: "none" };
const position = (x, y, w, h) => ({
  left: x * factor, top: y * factor, width: w * factor, height: h * factor,
});

function block(name, x, y, w, h, color, options = {}) {
  return slide.shapes.add({
    name, geometry: options.geometry ?? "rect", position: position(x, y, w, h),
    fill: color, line: options.border ? { width: factor, fill: options.border } : none,
    ...(options.radius ? { borderRadius: options.radius * factor } : {}),
  });
}

function label(name, value, x, y, w, h, size, options = {}) {
  const shape = slide.shapes.add({
    name, geometry: "textbox", position: position(x, y, w, h), fill: "none", line: none,
  });
  shape.text = value;
  shape.text.style = {
    typeface: "Arial", fontSize: size * factor, color: options.color ?? ink,
    bold: options.bold ?? false, italic: options.italic ?? false,
    alignment: options.align ?? "left", verticalAlignment: options.vertical ?? "top",
    autoFit: "none", insets: 0, wrap: "square",
  };
  return shape;
}

function panel(name, x, y, h) {
  block(name + " panel", x, y, 538, h, light, { geometry: "roundRect", radius: 11 });
  label(name + " heading", name, x + 21, y + 18, 496, 42, 33,
    { bold: true, color: navy, align: "center" });
}

function callout(name, text, x, y, w, h) {
  label(name, name, x, y, w, 26, 21, { bold: true, color: navy });
  label(name + " description", text, x, y + 27, w, h, 20);
}

function arrow(name, x, y, w, h, direction = "right") {
  block(name, x, y, w, h, teal, { geometry: direction + "Arrow" });
}

function embed(data, contentType, alt, x, y, w, h) {
  return slide.images.add({
    blob: data.buffer.slice(data.byteOffset, data.byteOffset + data.byteLength), contentType, alt,
    position: position(x, y, w, h), fit: "contain",
  });
}

// Tint the saved thesis seal to match the low-contrast treatment in the example.
const pixels = await sharp(path.join(thesis, "assets/university_seal.png"))
  .resize(500, 500, { fit: "contain", background: "#FFFFFF" })
  .flatten({ background: "#FFFFFF" }).removeAlpha().raw().toBuffer();
const watermark = Buffer.alloc(500 * 500 * 4);
for (let i = 0; i < 500 * 500; i++) {
  const darkness = 1 - Math.min(pixels[i * 3], pixels[i * 3 + 1], pixels[i * 3 + 2]) / 255;
  watermark.set([166, 190, 214, Math.round(darkness * 76)], i * 4);
}
const seal = await sharp(watermark, { raw: { width: 500, height: 500, channels: 4 } }).png().toBuffer();

block("Title band", 0, 0, 1682, 228, navy);
embed(seal, "image/png", "Kean University seal", 31, 25, 176, 176);
embed(seal, "image/png", "Kean University seal", 1475, 25, 176, 176);
label("Title first line", "Collaborative AI Agent for Software", 230, 20, 1222, 60, 53,
  { bold: true, color: white, align: "center" });
label("Title second line", "Development: Coding & Testing", 230, 77, 1222, 62, 53,
  { bold: true, color: white, align: "center" });
label("College", "College of Science, Mathematics and Technology, Wenzhou-Kean University",
  230, 146, 1222, 31, 24, { bold: true, color: white, align: "center" });
label("Authors and advisor", "LIU HAOCHENG and LU YINGJIE     /     Advisor Dr. Nasser Mustafa",
  230, 181, 1222, 32, 24, { color: white, align: "center" });

panel("Introduction", 20, 246, 191);
label("Project introduction",
  "We study how AI agents generate requirements, design and coding plans for TraceLab. Each handoff gives the next role a specific input that engineers can review.",
  44, 309, 490, 115, 21);

panel("Objectives", 20, 449, 242);
const objectives = [
  "Explain how each AI agent turns its inputs into a development artifact.",
  "Identify obstacles in generation and where the workflow depends on engineers.",
  "Trace one coding decision into Python and check it in TraceLab.",
];
objectives.forEach((item, i) => {
  const y = 511 + 53 * i;
  block("Objective bullet " + (i + 1), 46, y + 8, 6, 6, teal);
  label("Objective " + (i + 1), item, 64, y, 470, 51, 20.5);
});

const codingRecords = path.join(project, "outputs/assignment5_coding");
const log = JSON.parse(await fs.readFile(path.join(codingRecords, "coding_agent_communication_log.json"), "utf8"));
const provision = JSON.parse(await fs.readFile(path.join(codingRecords, "sqlserver_execution_evidence.json"), "utf8"));
const designSend = log.find(entry => entry.event === "DESIGN_AGENT_SEND");
const codingReceipt = log.find(entry => entry.event === "CODING_AGENT_RECEIVE");
const sqlAck = log.find(entry => entry.event === "SQLSERVER_AGENT_ACKNOWLEDGE");
if (!designSend?.sha256 || designSend.sha256 !== codingReceipt?.sha256 ||
    sqlAck?.execution_status !== "PENDING_CONNECTION_CONFIGURATION" ||
    provision.execution_status !== "PASS" || provision.verified_table_count !== 19) {
  throw new Error("The local records do not match the handoff evidence described on the poster.");
}

panel("Reliance on AI", 20, 703, 445);
const responsibility = [
  ["AI agents draft the artifacts", "The Requirements Agent drafts and revises specifications. The Coding Agent proposes mappings, modules and a test plan."],
  ["Scripts create project files", "The builder writes the first Python and SQL files. A separate provisioning run verifies the 19 tables."],
  ["Engineers review and verify", "Engineers resolve mismatched requirement meanings, align class ownership and run browser checks."],
];
responsibility.forEach(([title, detail], i) => {
  const y = 771 + 120 * i;
  callout(title, detail, 44, y, 490, 78);
  if (i < 2) block(title + " divider", 44, y + 103, 490, 1.5, outline);
});

panel("Generation Process", 572, 246, 902);
label("Method overview",
  "CrewAI passes project artifacts between tasks. The process column shows what each agent does with its input.",
  596, 310, 490, 72, 20);

const widths = [132, 180, 139];
const cols = [594, 747, 948];
["Input", "AI Agent Process", "Output"].forEach((item, i) =>
  label(item + " lane", item, cols[i], 389, widths[i], 28, 21,
    { bold: true, color: navy, align: "center" }));
const handoffs = [
  ["Instructor\nUML and SQL", "Requirements Agent\nDrafts and revises IDs", "Reviewed\nrequirements"],
  ["Requirements +\nsource UML/ER", "Modelling Agent\nBuilds UML and ER", "Use cases,\nclasses and ER"],
  ["Requirements +\nmodel files", "Design Agent\nAssigns class owners", "Detailed\ndesign"],
  ["IDs + selected\ndesign text", "Coding Agent\nDrafts the coding plan", "Manifest +\ntest plan"],
];
handoffs.forEach((row, i) => {
  const y = 424 + 75 * i;
  row.forEach((value, j) => {
    block("Handoff " + (i + 1) + " lane " + (j + 1), cols[j], y, widths[j], 61,
      j === 1 ? "#DCE8F1" : white, { geometry: "roundRect", radius: 7, border: outline });
    label("Workflow " + (i + 1) + "." + (j + 1), value, cols[j] + 4, y + 4, widths[j] - 8, 53,
      16, { bold: j === 1, color: navy, align: "center", vertical: "middle" });
  });
  arrow("Input to agent " + (i + 1), 729, y + 24, 15, 12);
  arrow("Agent to output " + (i + 1), 930, y + 24, 15, 12);
});
label("Implementation handoff",
  "CrewAI runs the coding task first. The SQL Server Agent then reviews its manifest and records provisioning status.",
  596, 724, 490, 71, 20);

block("Method separator", 596, 800, 490, 1.5, outline);
label("Validation example heading", "Example: FR-04 link validation", 596, 820, 490, 35, 24,
  { bold: true, color: navy, align: "center" });
const steps = [
  ["INPUT", "FR-04 and UC-008 specify rule-based link validation."],
  ["GENERATE", "The Coding Agent proposes validate_trace_link in its manifest."],
  ["VERIFY", "The Python rule passes the allowed pair and rejects a self-link."],
];
steps.forEach(([tag, detail], i) => {
  const y = 866 + 80 * i;
  block(tag + " step", 596, y, 490, 62, white, { geometry: "roundRect", radius: 6, border: outline });
  label(tag + " identifier", tag, 610, y, 105, 62, 17,
    { bold: true, color: teal, vertical: "middle" });
  label(tag + " detail", detail, 720, y, 354, 62, 17.5, { vertical: "middle" });
  if (i < 2) arrow(tag + " next step", 835, y + 64, 12, 14, "down");
});

panel("Results", 1124, 246, 464);
const metrics = [["27", "Requirements"], ["13", "Domain classes"], ["19", "SQL Server tables"]];
metrics.forEach(([count, metric], i) => {
  const x = 1148 + 164 * i;
  if (i > 0) block(metric + " divider", x - 1, 327, 1.5, 67, outline);
  label(metric + " count", count, x, 310, 164, 58, 48, { bold: true, color: teal, align: "center" });
  label(metric, metric, x, 373, 164, 24, 17, { bold: true, color: navy, align: "center" });
});
block("Results separator", 1148, 413, 490, 1.5, outline);
callout("Context limit",
  "The requirements run logged truncation. Coding later took the first 30,000 design characters.",
  1148, 432, 490, 54);
callout("ID meaning drift",
  "The AI draft used FR-06 for versions. Review kept its original stakeholder-assignment meaning.",
  1148, 520, 490, 55);
callout("Browser validation",
  "The same domain rule accepted an allowed link and rejected a self-link in TraceLab.",
  1148, 608, 490, 76);

panel("Conclusion", 1124, 722, 268);
const conclusions = [
  ["Finding", "Agent drafts help structure the build.\nThe trace links let engineers check it."],
  ["Review", "Compare the draft with the source.\nTest the rule in the running application."],
  ["Next steps", "Pass complete design artifacts and verify the required sections before coding."],
];
conclusions.forEach(([heading, detail], i) => {
  const y = 784 + 67 * i;
  label(heading, heading, 1148, y, 105, 48, 18.5, { bold: true, color: teal });
  label(heading + " detail", detail, 1258, y, 380, 62, 18.5);
  if (i < 2) block(heading + " separator", 1148, y + 61, 490, 1, outline);
});

panel("Selected References", 1124, 1002, 146);
const references = [
  ["AutoGen", "Wu et al., arXiv:2308.08155"],
  ["MetaGPT", "Hong et al., arXiv:2308.00352"],
  ["ChatDev", "Qian et al., ACL 2024"],
  ["SWE-agent", "Yang et al., arXiv:2405.15793"],
];
block("Reference column divider", 1392, 1061, 1, 72, outline);
references.forEach(([title, citation], i) => {
  const x = 1148 + 254 * (i % 2);
  const y = 1060 + 40 * Math.floor(i / 2);
  label(title + " reference title", title, x, y, 234, 21, 17.5, { bold: true, color: navy });
  label(title + " citation", citation, x, y + 19, 234, 19, 15.5, { color: muted });
});
block("Footer band", 0, 1160, 1682, 28, navy);
label("Program footer", "CIS Program, CSMT, Wenzhou-Kean University", 20, 1161, 1642, 26, 17,
  { color: white, bold: true, align: "center", vertical: "middle" });

slide.speakerNotes.text = [
  "Project source: LIU HAOCHENG and LU YINGJIE, Collaborative AI Agent for Software Development: Coding & Testing. Chapters 3 and 4 document the agent handoffs and the implementation. The local demo record captures/run.json records the allowed pair and self-link results.",
  "Project records: outputs/02_requirements_optimized.md, outputs/assignment4_design/design_agent_input_manifest.json, outputs/assignment5_coding/fr_function_traceability.csv, class_code_traceability.csv, coding_agent_communication_log.json, sqlserver_execution_evidence.json, and generated_application/schema.sql.",
  "Handoff evidence: Design Agent send and Coding Agent receipt both record SHA-256 " + designSend.sha256 + ". The SQL Server Agent acknowledgement has status " + sqlAck.execution_status + ". The later provisioning record shows " + provision.execution_status + " with " + provision.verified_table_count + " verified tables.",
  "Visual source: the Kean seal comes from the local thesis asset. Header color and panel placement follow the supplied poster reference.",
  "Related work from the local thesis bibliography: Wu et al., https://arxiv.org/abs/2308.08155. Hong et al., https://arxiv.org/abs/2308.00352. Qian et al., https://aclanthology.org/2024.acl-long.810/. Yang et al., https://arxiv.org/abs/2405.15793.",
].join("\n\n");

const draft = path.join(build, "draft.pptx");
await (await PresentationFile.exportPptx(deck)).save(draft);
const { finalizePresentation } = await import(pathToFileURL(
  path.join(skill, "container_tools/artifact_tool_utils.mjs"),
).href);
const output = process.argv[2] ?? path.join(destination, "Capstone_Poster_A1_Clean.pptx");
await fs.mkdir(path.dirname(output), { recursive: true });
const result = await finalizePresentation({
  workspaceDir: project, candidatePath: draft, finalPath: output,
  pythonExecutable: python,
  integrityValidatorPath: path.join(skill, "container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skill, "container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "30276000,21384000"],
  explicitTotalSlideCount: 1, requiredNativeTableOwnerSlides: [], requiredNativeChartOwnerSlides: [],
  fontPolicy: { basis: "design", families: ["Arial"] }, verifyArtifactToolImport: true,
  receiptPath: path.join(build, `validation-${Date.now()}.json`),
});
console.log(JSON.stringify(result, null, 2));
