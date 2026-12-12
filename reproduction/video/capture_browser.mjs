import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { chromium } from "playwright";

const build = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(build, "../..");
const app = path.join(root, "outputs/assignment5_coding/generated_application");
const capture = path.join(build, "build", "live_captures");
await fs.mkdir(capture, { recursive: true });
const port = 5065;
const base = "http://127.0.0.1:" + port;
const server = spawn(path.join(root, ".venv_web/Scripts/python.exe"),
  [path.join(build, "demo_server.py"), String(port)], { cwd: app, windowsHide: true });
let browser;
try {
  for (let attempt = 0; ; attempt++) {
    const response = await fetch(base + "/health").catch(() => null);
    if (response?.ok) break;
    if (attempt === 30 || server.exitCode !== null) throw new Error("Recording server failed to start");
    await new Promise(resolve => setTimeout(resolve, 300));
  }
  browser = await chromium.launch({ channel: "chrome", headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 820 } });
  const save = async (name, locator) => {
    await page.waitForTimeout(180);
    const file = path.join(capture, name + ".png");
    if (locator) await locator.screenshot({ path: file, animations: "disabled" });
    else await page.screenshot({ path: file, animations: "disabled" });
    console.log(name);
  };
  const nav = async (key, selector) => {
    await page.locator('a[data-page="' + key + '"]').click();
    if (selector) await page.locator(selector).first().waitFor();
  };
  const motion = async (key, action) => {
    const folder = path.join(capture, "motion", key);
    await fs.mkdir(folder, { recursive: true });
    const recording = (async () => {
      for (let i = 0; i < 12; i++) {
        await page.screenshot({ path: path.join(folder, String(i).padStart(2, "0") + ".png") });
        await page.waitForTimeout(100);
      }
    })();
    await page.waitForTimeout(400);
    await action();
    await recording;
  };
  const close = async () => {
    await page.locator("#modal-close").click();
    await page.locator("#modal").waitFor({ state: "hidden" });
  };
  const evidence = {};
  await page.goto(base);
  await page.locator('[name="confirm"]').waitFor();
  await save("setup");
  const password = randomBytes(24).toString("base64url");
  await page.locator('[name="username"]').fill("capstone-demo");
  await page.locator('[name="password"]').fill(password);
  await page.locator('[name="confirm"]').fill(password);
  const workspaceResponse = page.waitForResponse(r => r.url().endsWith("/api/workspace") && r.ok());
  await page.getByRole("button", { name: /create account & open workspace/i }).click();
  const db = await (await workspaceResponse).json();
  await page.getByText("Total artifacts", { exact: true }).waitFor();
  for (const id of ["UI-DEMO-CODE", "UI-DEMO-REQ"]) {
    if (!db.artifacts.some(a => a.artifact_id === id)) throw new Error("Missing fixture " + id);
  }
  evidence.workspace = {
    artifacts: db.artifacts.length, links: db.links.length,
    tables: Object.keys(db.table_counts).length,
  };
  await save("overview");

  await nav("artifacts", "#search");
  await save("artifacts");
  await motion("artifact-filter", () => page.locator("#search").pressSequentially("UI-DEMO-CODE", { delay: 83 }));
  await save("artifact-filter");
  await page.locator('[data-action="artifact_detail"][data-id="UI-DEMO-CODE"]').click();
  await page.getByText("UI-DEMO-V1", { exact: true }).waitFor();
  await save("artifact-history");
  await close();

  await nav("rules", "table");
  await save("rules");
  await nav("links", '[data-action="validate_link"]');
  await save("links");
  const proposed = page.getByRole("button", { name: "Check proposed pair" });
  await proposed.click();
  await save("validation-empty");
  const demoLink = db.links.find(l => l.link_id === "UI-DEMO-L1");
  const choice = async (field, value) => page.locator("#field-" + field).selectOption(String(value));
  const fillValidation = async target => {
    await choice("rule_id", "UI-DEMO-RULE");
    await choice("link_kind_id", demoLink.link_kind_id);
    await choice("source_artifact_id", "UI-DEMO-CODE");
    await choice("target_artifact_id", target);
  };
  const validate = async (target, name, expected) => {
    await fillValidation(target);
    await save(name + "-form");
    const response = page.waitForResponse(r => r.url().endsWith("/api/actions/validate_link") && r.ok());
    await motion(name + "-result", () => page.getByRole("button", { name: "Run validation" }).click());
    const payload = await (await response).json();
    if (payload.result.valid !== expected || payload.result.persisted) {
      throw new Error("Unexpected validation result " + name);
    }
    await page.getByText(expected ? "Validation passed" : "Validation rejected", { exact: true }).waitFor();
    await save(name + "-result");
    evidence[name] = payload.result;
    await close();
  };
  await validate("UI-DEMO-REQ", "valid", true);
  await proposed.click();
  await validate("UI-DEMO-CODE", "invalid", false);

  await nav("graph", '#main-graph [data-node="UI-DEMO-CODE"]');
  await save("graph");
  await motion("graph-inspector", async () => {
    await page.locator('#main-graph [data-node="UI-DEMO-CODE"]').click();
    await page.locator("#graph-inspector").scrollIntoViewIfNeeded();
  });
  await save("graph-inspector");
  await nav("evidence", "table");
  await save("evidence");
  await nav("reports", "#report-body table");
  await save("reports");
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.locator('a[href*="/api/report?format=csv"]').click(),
  ]);
  const csv = path.join(capture, "traceability-report.csv");
  await download.saveAs(csv);
  const downloaded = await fs.readFile(csv, "utf8");
  if (!downloaded.includes("UI-DEMO-L1") || !downloaded.includes("UI-DEMO-E1")) {
    throw new Error("Browser export is missing the showcased rows");
  }

  await nav("schema", ".schema-card");
  await save("schema");
  await motion("schema-link", () =>
    page.locator('[data-action="inspect_table"][data-id="traceability_link"]').click());
  await page.getByText("Foreign keys", { exact: true }).waitFor();
  await save("schema-link");
  await close();
  await nav("pipeline", ".pipeline-block");
  await save("pipeline");
  await fs.writeFile(path.join(capture, "run.json"), JSON.stringify(evidence, null, 2));
} finally {
  if (browser) await browser.close();
  server.kill();
}
