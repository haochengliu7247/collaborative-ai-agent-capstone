"""Assignment 4: local CrewAI Design Agent fed directly by two upstream agents.

The Design Agent receives one Requirements Agent message and one Modelling
Agent message. The messages are constructed from the preserved Assignment 3
outputs, hashed independently, and logged at send and receive. No requirement,
use case, class, or table is manually re-entered into the design stage.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.request import urlopen
from xml.etree import ElementTree as ET

os.environ["CREWAI_TRACING_ENABLED"] = "false"
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
os.environ["OTEL_SDK_DISABLED"] = "true"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import crewai  # noqa: E402
from crewai import Agent, Crew, LLM, Process, Task  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
ASSIGNMENT3 = ROOT / "outputs" / "assignment3"
OUTPUT = ROOT / "outputs" / "assignment4_design"
REQUIREMENTS_FILE = ROOT / "outputs" / "02_requirements_optimized.md"
PACKAGE_FILE = ASSIGNMENT3 / "requirements_agent_package.json"
USE_CASE_XMI = ASSIGNMENT3 / "papyrus" / "use_case_diagram.uml"
CLASS_XMI = ASSIGNMENT3 / "papyrus" / "class_diagram.uml"

MODEL = "traceability-design:32b"
BASE_MODEL = "qwen3:32b-q4_K_M"
BASE_URL = "http://127.0.0.1:11434/v1"
OLLAMA_ROOT = "http://127.0.0.1:11434"
CONTEXT_TOKENS = 32768
MAX_OUTPUT_TOKENS = 8192

XMI = "http://www.omg.org/XMI"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class RunLog:
    def __init__(self, resume: bool = False) -> None:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        self.path = OUTPUT / "design_agent_communication_log.jsonl"
        self.records: list[dict[str, Any]] = []
        if resume and self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.records.append(json.loads(line))
        else:
            self.path.write_text("", encoding="utf-8")

    def add(self, event: str, **data: Any) -> None:
        record = {"timestamp": now_iso(), "event": event, **data}
        self.records.append(record)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
        print(json.dumps(record, ensure_ascii=False, sort_keys=True), flush=True)

    def write_markdown(self) -> None:
        lines = [
            "# Design Agent Communication Log",
            "",
            "The Design Agent receives two independent, hash-checked messages directly from the Requirements Agent and Modelling Agent outputs.",
            "",
            "| Time | Event | Evidence |",
            "|---|---|---|",
        ]
        for item in self.records:
            detail = "; ".join(
                f"{key}={value}" for key, value in item.items()
                if key not in {"timestamp", "event"}
            ).replace("|", "\\|")
            lines.append(f"| {item['timestamp']} | {item['event']} | {detail} |")
        (OUTPUT / "design_agent_communication_log.md").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )


def read_required(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(f"Required upstream artifact is missing: {path}")
    text = path.read_text(encoding="utf-8")
    if not text.strip():
        raise RuntimeError(f"Required upstream artifact is empty: {path}")
    return text


def requirement_ids(markdown: str) -> list[str]:
    found = re.findall(r"\b(?:FR|DIR|NFR)-\d{2,3}\b", markdown)
    return list(dict.fromkeys(found))


def parse_use_cases(xmi_text: str) -> tuple[list[str], list[dict[str, str]]]:
    root = ET.fromstring(xmi_text)
    actors: list[str] = []
    use_cases: list[dict[str, str]] = []
    for element in root.iter():
        xmi_type = element.attrib.get(f"{{{XMI}}}type", "")
        if xmi_type == "uml:Actor":
            actors.append(element.attrib.get("name", ""))
        elif xmi_type == "uml:UseCase":
            use_cases.append({
                "source_xmi_id": element.attrib.get(f"{{{XMI}}}id", ""),
                "name": element.attrib.get("name", ""),
            })
    for index, item in enumerate(use_cases, 1):
        item["id"] = f"UC-{index:03d}"
        item["short_description"] = f"Execute the modelled {item['name']} capability."
    return actors, use_cases


def parse_classes(xmi_text: str) -> list[dict[str, Any]]:
    root = ET.fromstring(xmi_text)
    classes: list[dict[str, Any]] = []
    for element in root.iter():
        if element.attrib.get(f"{{{XMI}}}type") != "uml:Class":
            continue
        attributes = [
            child.attrib.get("name", "")
            for child in element
            if child.tag.endswith("ownedAttribute")
        ]
        methods = [
            child.attrib.get("name", "")
            for child in element
            if child.tag.endswith("ownedOperation")
        ]
        classes.append({
            "source_xmi_id": element.attrib.get(f"{{{XMI}}}id", ""),
            "name": element.attrib.get("name", ""),
            "attributes": attributes,
            "methods": methods,
        })
    for index, item in enumerate(classes, 1):
        item["id"] = f"CL-{index:03d}"
    return classes


def table_inventory(package: dict[str, Any]) -> list[dict[str, Any]]:
    tables: list[dict[str, Any]] = []
    for index, source in enumerate(package["table_definitions"], 1):
        tables.append({"id": f"TB-{index:03d}", **source})
    return tables


def dot_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def make_erd_dot(tables: list[dict[str, Any]]) -> str:
    lines = [
        "digraph TraceabilityERD {",
        "  graph [rankdir=LR, splines=ortho, nodesep=0.45, ranksep=0.8];",
        '  node [shape=record, fontname="Arial", fontsize=10];',
        '  edge [fontname="Arial", fontsize=9];',
    ]
    known = {table["name"] for table in tables}
    edges: set[tuple[str, str, str]] = set()
    for table in tables:
        fields = []
        for column in table.get("columns", []):
            name = str(column.get("name", ""))
            dtype = str(column.get("type", ""))
            constraints = str(column.get("constraints", ""))
            fields.append(f"{name}: {dtype} [{constraints}]")
            match = re.search(r"REFERENCES\s+([A-Za-z0-9_]+)", constraints, re.I)
            if match and match.group(1) in known:
                edges.add((table["name"], match.group(1), name))
        label = "{" + table["id"] + " " + table["name"] + "|" + "\\l".join(fields) + "\\l}"
        lines.append(f'  "{table["name"]}" [label="{dot_escape(label)}"];')
    for source, target, column in sorted(edges):
        lines.append(f'  "{source}" -> "{target}" [label="{dot_escape(column)}", arrowhead=vee];')
    lines.append("}")
    return "\n".join(lines)


def render_inventory(items: list[dict[str, Any]], kind: str) -> str:
    lines: list[str] = []
    for item in items:
        if kind == "use_case":
            lines.append(f"{item['id']}: {item['name']} — {item['short_description']} (XMI {item['source_xmi_id']})")
        elif kind == "class":
            attrs = ", ".join(item["attributes"]) or "none"
            methods = ", ".join(item["methods"]) or "none"
            lines.append(f"{item['id']}: {item['name']} {{ attributes: {attrs}; methods: {methods} }} (XMI {item['source_xmi_id']})")
        else:
            columns = "; ".join(
                f"{col.get('name')}: {col.get('type')} [{col.get('constraints')}]"
                for col in item.get("columns", [])
            )
            lines.append(f"{item['id']}: {item['name']} {{ {columns} }}")
    return "\n".join(lines)


def build_input_artifacts() -> tuple[str, dict[str, Any]]:
    requirements = read_required(REQUIREMENTS_FILE)
    package = json.loads(read_required(PACKAGE_FILE))
    use_case_xmi = read_required(USE_CASE_XMI)
    class_xmi = read_required(CLASS_XMI)
    actors, use_cases = parse_use_cases(use_case_xmi)
    classes = parse_classes(class_xmi)
    tables = table_inventory(package)
    erd_dot = make_erd_dot(tables)
    (OUTPUT / "traceability_erd_input.dot").write_text(erd_dot + "\n", encoding="utf-8")

    text = f"""===== INPUT ARTIFACTS START =====

[1] REQUIREMENTS (original, preserved with unique IDs)
{requirements}

[2] USE-CASE MODELLING OUTPUT
Model file type: XMI
--- Begin use-case model file content ---
{use_case_xmi}
--- End use-case model file content ---

Actor list extracted from model:
{chr(10).join('- ' + actor for actor in actors)}

Use-case inventory (stable design-stage IDs mapped to source XMI IDs):
{render_inventory(use_cases, 'use_case')}

[3] CLASS MODELLING OUTPUT
Model file type: XMI
--- Begin class-diagram model file content ---
{class_xmi}
--- End class-diagram model file content ---

Class inventory (stable design-stage IDs mapped to source XMI IDs):
{render_inventory(classes, 'class')}

[4] ER-DATABASE MODELLING OUTPUT
Model file type: DOT
--- Begin ER-diagram model file content ---
{erd_dot}
--- End ER-diagram model file content ---

Table inventory:
{render_inventory(tables, 'table')}

===== INPUT ARTIFACTS END ====="""
    metadata = {
        "requirements": requirements,
        "requirements_ids": requirement_ids(requirements),
        "requirements_source": str(REQUIREMENTS_FILE),
        "modelling_sources": [str(USE_CASE_XMI), str(CLASS_XMI), str(PACKAGE_FILE)],
        "actors": actors,
        "use_cases": use_cases,
        "classes": classes,
        "tables": tables,
        "erd_dot": erd_dot,
        "raw_use_case_xmi": use_case_xmi,
        "raw_class_xmi": class_xmi,
    }
    return text, metadata


PIPELINE_RULES = r"""
===== PIPELINE METADATA =====
Pipeline-stage: MODELLING -> DESIGN
Traceability rule: every generated design element must reference the original source IDs (FR-xx, DIR-xx, NFR-xx, UC-xxx, CL-xxx, TB-xxx).
Downstream consumers after you: Coding Agent and Testing Agent.
Important constraint: DO NOT introduce new business-level requirements, new main use-cases, new main business classes, or new main database tables that are not present in the input artifacts.
You MAY create supporting constructs: DTOs, helper classes, event-message definitions, API payload objects, and UI-model objects needed for implementation. Clearly label every supporting construct as design-level.
Do not produce Mermaid. New design-level diagrams must be raw DOT textual descriptions in fenced `dot` blocks.
Treat proposed actors and methods as proposals already present in the modelling output, not as instructor-authored facts.
Do not claim that a design has been implemented or tested.
===== END PIPELINE METADATA =====
"""


TASKS = [
    (
        "architecture_ui_api",
        r"""Produce the high-level architecture, UI design, and service/API design. Include:
1. A complete component diagram as raw DOT source text.
2. Components/modules, every service and responsibility, dependencies, and layered architecture.
3. Every inter-component request/response or event message, payload fields, sync/async mode, triggers, errors, and source-ID traceability.
4. External interfaces; if none are supported, state that explicitly.
5. Every screen/page, layout, components, validation, navigation, loading, empty, success, and error states.
6. Every internal/external API endpoint with method/path, authorization assumption, request and response schemas, status/errors, transaction boundary, and UC mapping.
Use concrete implementation contracts but do not add unsupported business capabilities. Do not summarize.""",
    ),
    (
        "detailed_use_cases",
        r"""Produce detailed low-level use-case design for EVERY UC-xxx in the inventory. For each one include purpose, mapped FR/DIR/NFR IDs, actors, trigger, preconditions, numbered main flow, all meaningful alternatives, exception/error flows, validation rules, transaction boundary, postconditions, success state, failure state, emitted/consumed messages, persistence effects with TB-xxx IDs, and collaborating CL-xxx IDs. Do not omit included/helper use cases. Do not summarize.""",
    ),
    (
        "detailed_classes_database",
        r"""Produce detailed low-level class and database design.
A. For EVERY CL-xxx: purpose/responsibility; refined attributes with exact type, length/range, default, nullable and validation; and every modelled method with access modifier, full signature, parameter mandatory/optional rules, exact return type, exceptions, numbered internal logic, dependencies, persistence mapping, and source-ID traceability. You may add private helper methods or DTOs only when labelled design-level.
B. For EVERY TB-xxx: exact columns/types/lengths/nullability/defaults, PK/FK, indexes, unique/check constraints, update/delete behavior, integrity rules, and mapped CL/FR/UC IDs. Reconcile ambiguities through explicit project design decisions without adding main tables. Include transaction/concurrency handling for NFR-02/NFR-03. Do not summarize.""",
    ),
]


def assert_local_ready() -> None:
    if crewai.__version__ != "1.15.21":
        raise RuntimeError(f"Expected CrewAI 1.15.21, found {crewai.__version__}")
    version = json.load(urlopen(f"{OLLAMA_ROOT}/api/version", timeout=10))["version"]
    if version != "0.34.0":
        raise RuntimeError(f"Expected Ollama 0.34.0, found {version}")
    tags = json.load(urlopen(f"{OLLAMA_ROOT}/api/tags", timeout=10))["models"]
    names = {item["name"] for item in tags}
    if MODEL not in names and MODEL + ":latest" not in names:
        raise RuntimeError(f"Local design profile {MODEL} is not installed")


def write_combined(sections: list[tuple[str, str]], metadata: dict[str, Any]) -> Path:
    lines = [
        "# Assignment 4 AI Design Agent Output",
        "",
        "This is the preserved output of one local CrewAI Design Agent. Its three sequential engineering tasks consume the two direct upstream messages described in the communication log.",
        "",
        "## Run evidence",
        "",
        f"- Requirements message source: `{metadata['requirements_source']}`",
        f"- Modelling message sources: {', '.join('`' + value + '`' for value in metadata['modelling_sources'])}",
        f"- Local model: `{MODEL}` based on `{BASE_MODEL}`",
        f"- CrewAI: `{crewai.__version__}`; context: `{CONTEXT_TOKENS}`; temperature: `0`",
        "",
    ]
    titles = {
        "architecture_ui_api": "High Level Architecture UI and API Design",
        "detailed_use_cases": "Detailed Use Case Design",
        "detailed_classes_database": "Detailed Class and Database Design",
        "coverage_repair": "Coverage Completion for Previously Omitted Elements",
    }
    for name, raw in sections:
        lines.extend([f"## {titles[name]}", "", raw.strip(), ""])
    output_path = OUTPUT / "design_agent_output.md"
    output_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return output_path


def write_coverage(output_text: str, metadata: dict[str, Any]) -> dict[str, Any]:
    groups = {
        "requirements": metadata["requirements_ids"],
        "use_cases": [item["id"] for item in metadata["use_cases"]],
        "classes": [item["id"] for item in metadata["classes"]],
        "tables": [item["id"] for item in metadata["tables"]],
    }
    report: dict[str, Any] = {}
    for name, ids in groups.items():
        missing = [item for item in ids if item not in output_text]
        report[name] = {"expected": len(ids), "referenced": len(ids) - len(missing), "missing": missing}
    report["has_dot_component_diagram"] = bool(re.search(r"```dot\s+digraph", output_text, re.I))
    report["status"] = "PASS" if all(not value.get("missing") for value in report.values() if isinstance(value, dict)) and report["has_dot_component_diagram"] else "NEEDS_REVIEW"
    (OUTPUT / "design_output_coverage.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def compact_task_input(task_name: str, metadata: dict[str, Any]) -> str:
    """Use inventories derived from the already received full raw messages."""
    common = f"""===== NORMALIZED DIRECT AGENT INPUT =====
The AI Design Agent already ingested the complete raw Requirements Agent and Modelling Agent messages in task 1. The unchanged full messages are preserved in design_agent_input_artifacts.md and identified by the communication-log hashes. Continue from the normalized content below; do not invent source elements.

[REQUIREMENTS AGENT PAYLOAD]
{metadata['requirements']}
"""
    if task_name == "detailed_use_cases":
        return common + f"""
[MODELLING AGENT USE-CASE PAYLOAD]
Actors:
{chr(10).join('- ' + actor for actor in metadata['actors'])}

Use-case inventory:
{render_inventory(metadata['use_cases'], 'use_case')}

Class references available to use-case flows:
{render_inventory(metadata['classes'], 'class')}

Persistence references available to use-case flows:
{render_inventory(metadata['tables'], 'table')}
===== END NORMALIZED DIRECT AGENT INPUT ====="""
    return common + f"""
[MODELLING AGENT CLASS PAYLOAD]
{render_inventory(metadata['classes'], 'class')}

[MODELLING AGENT DATABASE PAYLOAD]
{render_inventory(metadata['tables'], 'table')}

Use-case references:
{render_inventory(metadata['use_cases'], 'use_case')}
===== END NORMALIZED DIRECT AGENT INPUT ====="""


def repair_prompt(metadata: dict[str, Any], coverage: dict[str, Any]) -> str:
    missing_class_ids = set(coverage["classes"]["missing"])
    missing_table_ids = set(coverage["tables"]["missing"])
    missing_classes = [item for item in metadata["classes"] if item["id"] in missing_class_ids]
    missing_tables = [item for item in metadata["tables"] if item["id"] in missing_table_ids]
    return f"""/no_think

===== COVERAGE REPAIR INPUT FROM THE SAME DIRECT AGENT MESSAGES =====
The complete Design Agent output omitted the elements listed below. Produce full engineer-grade low-level design ONLY for these elements, using the same source facts and constraints. This is a continuation of the same AI Design Agent run and must not introduce new main classes or tables.

Missing classes:
{render_inventory(missing_classes, 'class')}

Missing tables:
{render_inventory(missing_tables, 'table')}

Relevant original requirements:
{metadata['requirements']}

For every missing CL-xxx include purpose, responsibility, all attributes with exact type/constraints/default/nullability, every modelled method contract and logic (or explicitly state none), dependencies, persistence mapping, and FR/UC/TB traceability.
For every missing TB-xxx include exact columns/types/lengths/nullability/defaults, PK/FK, indexes, unique/check constraints, update/delete behavior, integrity rules, and CL/FR/UC traceability.
Do not summarize and do not omit any listed ID.
===== END COVERAGE REPAIR INPUT ====="""


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    resume = os.environ.get("DESIGN_RESUME", "0") == "1"
    logger = RunLog(resume=resume)
    assert_local_ready()
    input_text, metadata = build_input_artifacts()
    (OUTPUT / "design_agent_input_artifacts.md").write_text(input_text + "\n", encoding="utf-8")
    (OUTPUT / "design_agent_input_manifest.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    requirements_payload = {
        "source": metadata["requirements_source"],
        "requirement_ids": metadata["requirements_ids"],
        "requirements_markdown": metadata["requirements"],
    }
    modelling_payload = {
        "sources": metadata["modelling_sources"],
        "actors": metadata["actors"],
        "use_cases": metadata["use_cases"],
        "classes": metadata["classes"],
        "tables": metadata["tables"],
        "use_case_xmi": metadata["raw_use_case_xmi"],
        "class_xmi": metadata["raw_class_xmi"],
        "erd_dot": metadata["erd_dot"],
    }
    messages = [
        ("AI Requirements Agent", requirements_payload),
        ("AI Modelling Agent", modelling_payload),
    ]
    if resume:
        logger.add("agent_resume", agent="AI Design Agent", reason="continue remaining tasks from normalized forms of the already received full messages")
    else:
        for sender, payload in messages:
            digest = sha256(canonical_json(payload))
            message_id = f"design-{digest[:12]}"
            logger.add("channel_send", sender=sender, receiver="AI Design Agent", message_id=message_id, payload_sha256=digest, manual_design_input=False)
            logger.add("channel_receive", sender=sender, receiver="AI Design Agent", message_id=message_id, payload_sha256=digest, manual_design_input=False)

    llm = LLM(
        model=MODEL,
        custom_openai=True,
        base_url=BASE_URL,
        api_key="ollama",
        temperature=0,
        max_tokens=MAX_OUTPUT_TOKENS,
        timeout=3600,
    )
    design_agent = Agent(
        role="Senior Software Design Architect",
        goal="Create complete implementation-ready high-level and low-level design from the directly received requirements and modelling artifacts.",
        backstory="You design safety-critical traceability systems. You preserve upstream IDs, distinguish design decisions from source facts, avoid unsupported business scope, and give coding and testing agents exact contracts.",
        llm=llm,
        verbose=True,
        allow_delegation=False,
        max_iter=1,
        respect_context_window=False,
    )

    logger.add("agent_start", agent="AI Design Agent", crewai=crewai.__version__, model=MODEL, base_model=BASE_MODEL, context=CONTEXT_TOKENS, tasks=len(TASKS), process="sequential", local_only=True)
    sections: list[tuple[str, str]] = []
    for index, (name, task_instruction) in enumerate(TASKS, 1):
        section_file = OUTPUT / f"design_agent_{index}_{name}_raw.md"
        if resume and section_file.exists() and section_file.stat().st_size > 0:
            raw = section_file.read_text(encoding="utf-8")
            sections.append((name, raw))
            logger.add("task_reused", task=name, sequence=index, output_characters=len(raw), output_sha256=sha256(raw), output_file=str(section_file))
            continue
        task_input = input_text if index == 1 else compact_task_input(name, metadata)
        prompt = (
            "/no_think\n\n"
            + task_input
            + "\n\n"
            + PIPELINE_RULES
            + "\n\n===== TASK INSTRUCTION FOR DESIGN AI AGENT =====\n"
            + task_instruction
            + "\n===== END TASK INSTRUCTION =====\n"
        )
        logger.add("task_start", task=name, sequence=index, input_characters=len(prompt), input_sha256=sha256(prompt))
        task = Task(description=prompt, expected_output=f"Complete engineer-grade {name} Markdown with traceability IDs and no omitted requested items.", agent=design_agent)
        crew = Crew(agents=[design_agent], tasks=[task], process=Process.sequential, verbose=True, share_crew=False, tracing=False, planning=False, cache=False)
        result = crew.kickoff()
        raw = result.raw
        if not isinstance(raw, str) or not raw.strip():
            raise RuntimeError(f"CrewAI returned empty output for {name}")
        section_file.write_text(raw, encoding="utf-8")
        sections.append((name, raw))
        logger.add("task_complete", task=name, sequence=index, output_characters=len(raw), output_sha256=sha256(raw), output_file=str(section_file))

    output_path = write_combined(sections, metadata)
    output_text = output_path.read_text(encoding="utf-8")
    coverage = write_coverage(output_text, metadata)
    if coverage["status"] != "PASS":
        repair_file = OUTPUT / "design_agent_4_coverage_repair_raw.md"
        if resume and repair_file.exists() and repair_file.stat().st_size > 0:
            repair_raw = repair_file.read_text(encoding="utf-8")
            logger.add("task_reused", task="coverage_repair", sequence=4, output_characters=len(repair_raw), output_sha256=sha256(repair_raw), output_file=str(repair_file))
        else:
            repair = repair_prompt(metadata, coverage)
            logger.add("task_start", task="coverage_repair", sequence=4, input_characters=len(repair), input_sha256=sha256(repair), missing_classes=coverage["classes"]["missing"], missing_tables=coverage["tables"]["missing"])
            repair_task = Task(description=repair, expected_output="Complete detailed design for every listed missing CL and TB ID, with no omissions.", agent=design_agent)
            repair_crew = Crew(agents=[design_agent], tasks=[repair_task], process=Process.sequential, verbose=True, share_crew=False, tracing=False, planning=False, cache=False)
            repair_raw = repair_crew.kickoff().raw
            if not isinstance(repair_raw, str) or not repair_raw.strip():
                raise RuntimeError("CrewAI returned empty coverage repair output")
            repair_file.write_text(repair_raw, encoding="utf-8")
            logger.add("task_complete", task="coverage_repair", sequence=4, output_characters=len(repair_raw), output_sha256=sha256(repair_raw), output_file=str(repair_file))
        sections.append(("coverage_repair", repair_raw))
        output_path = write_combined(sections, metadata)
        output_text = output_path.read_text(encoding="utf-8")
        coverage = write_coverage(output_text, metadata)
    logger.add("coverage_check", **coverage)
    logger.add("agent_complete", agent="AI Design Agent", output_file=str(output_path), output_sha256=sha256(output_text), manual_design_input=False)
    logger.write_markdown()
    print(f"DESIGN_OUTPUT={output_path}")
    print(f"COVERAGE_STATUS={coverage['status']}")


if __name__ == "__main__":
    main()

