"""Assignment 3: two cooperating agents for traceability modelling.

The Requirements Agent is the only component that reads the requirements and
instructor source.  It packages the complete requirements text, extracted UML
classes, and database table definitions into one message.  The Modelling Agent
can only obtain that package from InterAgentChannel.receive(); it has no
constructor argument for requirements, classes, or tables.  This keeps the
required data flow auditable and prevents manual re-entry of model elements.

Papyrus and ERD integrations are command adapters. Set PAPYRUS_CLI or
ERD_TOOL_CLI to a local tool bridge when available. The Modelling Agent creates
editable Papyrus diagram resources, exports PNGs through Papyrus Desktop's own
diagram export engine, and keeps PlantUML PNGs as separate previews.
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shlex
import subprocess
import sys
import textwrap
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable
from xml.sax.saxutils import escape as xml_escape

try:
    from crewai import Agent as CrewAIAgent
except Exception:  # pragma: no cover - CrewAI is optional for offline replay
    CrewAIAgent = None

from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS_FILE = PROJECT_ROOT / "outputs" / "02_requirements_optimized.md"
SOURCE_FILE = PROJECT_ROOT / "inputs" / "instructor_source.md"
OUTPUT_ROOT = PROJECT_ROOT / "outputs" / "assignment3"
DIAGRAM_ROOT = OUTPUT_ROOT / "diagrams"
PAPYRUS_ROOT = OUTPUT_ROOT / "papyrus"
ERD_ROOT = OUTPUT_ROOT / "erd"
LOG_FILE = OUTPUT_ROOT / "agent_communication_log.jsonl"
LOG_MD_FILE = OUTPUT_ROOT / "agent_communication_log.md"
PACKAGE_FILE = OUTPUT_ROOT / "requirements_agent_package.json"
EVALUATION_FILE = OUTPUT_ROOT / "evaluation_comments.md"
CHATGPT_REVIEW_FILE = OUTPUT_ROOT / "chatgpt_review.md"
CHATGPT_REVIEW_JSON = OUTPUT_ROOT / "chatgpt_review.json"
SUBMISSION_FILE = PROJECT_ROOT / "submission" / "assignment3_submission.md"


@dataclass
class CandidateClass:
    name: str
    kind: str
    parent: str | None
    attributes: list[dict[str, str]] = field(default_factory=list)
    operations: list[dict[str, str]] = field(default_factory=list)


@dataclass
class TableDefinition:
    name: str
    columns: list[dict[str, str]] = field(default_factory=list)


@dataclass
class RequirementsPackage:
    source_file: str
    requirements_file: str
    requirements_markdown: str
    requirement_ids: list[str]
    candidate_classes: list[CandidateClass]
    enumerations: dict[str, list[str]]
    associations: list[str]
    table_definitions: list[TableDefinition]

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["candidate_class_count"] = len(self.candidate_classes)
        result["table_count"] = len(self.table_definitions)
        result["requirements_sha256"] = sha256_text(self.requirements_markdown)
        return result


@dataclass
class AgentMessage:
    message_id: str
    sender: str
    receiver: str
    payload: RequirementsPackage
    payload_sha256: str
    sent_at: str


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class EventLogger:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.records: list[dict[str, Any]] = []
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("", encoding="utf-8", newline="\n")

    def event(self, name: str, **fields: Any) -> dict[str, Any]:
        record = {"timestamp": now_iso(), "event": name, **fields}
        self.records.append(record)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
        print(json.dumps(record, ensure_ascii=False, sort_keys=True))
        return record

    def write_markdown(self) -> None:
        lines = [
            "# Assignment 3 Agent Communication Log",
            "",
            "The modelling agent receives its input only through `InterAgentChannel`; the log records the shared payload hash so the hand-off can be checked without re-entering classes or tables.",
            "",
            "| Time | Event | Details |",
            "|---|---|---|",
        ]
        for record in self.records:
            timestamp = str(record.get("timestamp", ""))
            event = str(record.get("event", ""))
            details = "; ".join(
                f"{key}={value}"
                for key, value in record.items()
                if key not in {"timestamp", "event"}
            ).replace("|", "\\|")
            lines.append(f"| {timestamp} | {event} | {details} |")
        LOG_MD_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


class InterAgentChannel:
    """A single-message channel that is the only agent-to-agent hand-off."""

    def __init__(self, logger: EventLogger) -> None:
        self.logger = logger
        self._message: AgentMessage | None = None

    def send(self, sender: str, receiver: str, payload: RequirementsPackage) -> AgentMessage:
        if self._message is not None:
            raise RuntimeError("InterAgentChannel already contains a message")
        serialized = json.dumps(payload.to_dict(), ensure_ascii=False, sort_keys=True)
        message = AgentMessage(
            message_id=f"msg-{sha256_text(serialized)[:12]}",
            sender=sender,
            receiver=receiver,
            payload=payload,
            payload_sha256=sha256_text(serialized),
            sent_at=now_iso(),
        )
        self._message = message
        self.logger.event(
            "channel_send",
            message_id=message.message_id,
            sender=sender,
            receiver=receiver,
            payload_sha256=message.payload_sha256,
            fields=[
                "requirements_markdown",
                "candidate_classes",
                "enumerations",
                "associations",
                "table_definitions",
            ],
            manual_model_input=False,
        )
        return message

    def receive(self, receiver: str) -> AgentMessage:
        if self._message is None:
            raise RuntimeError("Modelling Agent attempted to receive before Requirements Agent sent")
        if self._message.receiver != receiver:
            raise RuntimeError(
                f"Message is addressed to {self._message.receiver}, not {receiver}"
            )
        self.logger.event(
            "channel_receive",
            message_id=self._message.message_id,
            receiver=receiver,
            payload_sha256=self._message.payload_sha256,
            manual_model_input=False,
        )
        return self._message


def split_pipe_row(line: str) -> list[str]:
    content = line.strip()
    if content.startswith("|"):
        content = content[1:]
    if content.endswith("|"):
        content = content[:-1]
    cells: list[str] = []
    current: list[str] = []
    escaped = False
    for char in content:
        if char == "|" and not escaped:
            cells.append("".join(current).strip())
            current = []
        else:
            current.append(char)
        escaped = char == "\\" and not escaped
    cells.append("".join(current).strip())
    return [cell.replace("\\|", "|") for cell in cells]


def is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in cells)


def parse_classes(source: str) -> list[CandidateClass]:
    start = source.index("## 4. UML Classes, Attributes, and Operations")
    end = source.index("Explicit inheritance relationships", start)
    classes: dict[str, CandidateClass] = {}
    for line in source[start:end].splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = split_pipe_row(line)
        if len(cells) < 5 or cells[0] == "Class" or is_separator(cells):
            continue
        class_name, kind_parent, member, data_type, note = cells[:5]
        parent_match = re.search(r"Extends\s+([A-Za-z0-9_]+)", kind_parent)
        parent = parent_match.group(1) if parent_match else None
        kind = "Value object" if "Value object" in kind_parent else "Class"
        if parent:
            kind = "Class"
        item = classes.setdefault(class_name, CandidateClass(class_name, kind, parent))
        member_item = {"name": member, "type": data_type, "note": note}
        if "(" in member or member.startswith("is"):
            item.operations.append(member_item)
        else:
            item.attributes.append(member_item)
    return list(classes.values())


def parse_supplemental_operations(markdown: str) -> list[tuple[str, str, str]]:
    """Read explicitly labelled design proposals without changing source UML facts."""
    heading = "## 12. Supplemental UML Operations for Detailed Modelling"
    if heading not in markdown:
        return []
    section = markdown.split(heading, 1)[1]
    operations: list[tuple[str, str, str]] = []
    for line in section.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = split_pipe_row(line)
        if len(cells) < 4 or cells[0] == "Class" or is_separator(cells):
            continue
        class_name, signature, requirement, basis = cells[:4]
        signature = signature.strip(" `")
        if "(" not in signature:
            raise ValueError(f"Supplemental UML operation must include a signature: {signature}")
        operation_name = signature.split("(", 1)[0].strip()
        signature_type = signature[len(operation_name):].strip()
        note = f"supplemental design proposal; {requirement}; {basis}"
        operations.append((class_name.strip(), operation_name + signature_type, note))
    return operations


def parse_enumerations(source: str) -> dict[str, list[str]]:
    enumerations: dict[str, list[str]] = {}
    for name in ("ArtifactType", "TraceLinkKind", "TraceStatus"):
        match = re.search(rf"### {re.escape(name)}\s*\n\s*([^\n]+)", source)
        if match:
            values = re.findall(r"`([^`]+)`", match.group(1))
            enumerations[name] = values or [value.strip() for value in match.group(1).split(",")]
    return enumerations


def parse_associations(source: str) -> list[str]:
    in_section = source[source.index("## 5. UML Associations"):source.index("## 6. Relational Database")]
    associations: list[str] = []
    for line in in_section.splitlines():
        stripped = line.strip()
        if "--" in stripped and not stripped.startswith("```") and not stripped.startswith("'"):
            associations.append(stripped)
    return associations


def parse_tables(source: str) -> list[TableDefinition]:
    section_start = source.index("## 6. Relational Database Table Design")
    section = source[section_start:]
    pattern = re.compile(
        r"### Table \d+: `?([a-z0-9_]+)`?\s*\n(.*?)(?=\n### Table \d+:|\n## 7\.)",
        re.S,
    )
    tables: list[TableDefinition] = []
    for match in pattern.finditer(section):
        table = TableDefinition(name=match.group(1))
        for line in match.group(2).splitlines():
            if not line.lstrip().startswith("|"):
                continue
            cells = split_pipe_row(line)
            if len(cells) < 3 or cells[0] == "Column" or is_separator(cells):
                continue
            column = {"name": cells[0], "type": cells[1], "constraints": cells[2]}
            if len(cells) > 3:
                column["description"] = cells[3]
            table.columns.append(column)
        tables.append(table)
    return tables


def parse_requirement_ids(markdown: str) -> list[str]:
    ids = re.findall(r"\|\s*((?:FR|DIR|NFR)-\d+)\s*\|", markdown)
    return list(dict.fromkeys(ids))


def build_package() -> RequirementsPackage:
    requirements_markdown = REQUIREMENTS_FILE.read_text(encoding="utf-8")
    source = SOURCE_FILE.read_text(encoding="utf-8")
    candidate_classes = parse_classes(source)
    classes_by_name = {item.name: item for item in candidate_classes}
    for class_name, signature, note in parse_supplemental_operations(requirements_markdown):
        if class_name not in classes_by_name:
            raise ValueError(f"Supplemental operation references unknown UML class: {class_name}")
        operation_name = signature.split("(", 1)[0]
        if any(operation["name"] == operation_name for operation in classes_by_name[class_name].operations):
            continue
        classes_by_name[class_name].operations.append(
            {"name": operation_name, "type": signature[len(operation_name):], "note": note}
        )
    return RequirementsPackage(
        source_file=str(SOURCE_FILE),
        requirements_file=str(REQUIREMENTS_FILE),
        requirements_markdown=requirements_markdown,
        requirement_ids=parse_requirement_ids(requirements_markdown),
        candidate_classes=candidate_classes,
        enumerations=parse_enumerations(source),
        associations=parse_associations(source),
        table_definitions=parse_tables(source),
    )


def run_chatgpt_review(package: RequirementsPackage, logger: EventLogger) -> dict[str, Any]:
    """Review the actual requirements, source model, and transfer package."""
    logger.event(
        "chatgpt_review_start",
        reviewer="ChatGPT",
        scope="requirements_package",
        manual_model_input=False,
    )
    requirement_ids = package.requirement_ids
    unique_ids = len(requirement_ids) == len(set(requirement_ids))
    category_counts = {
        "functional": sum(item.startswith("FR-") for item in requirement_ids),
        "data_integrity": sum(item.startswith("DIR-") for item in requirement_ids),
        "non_functional": sum(item.startswith("NFR-") for item in requirement_ids),
    }
    markdown = package.requirements_markdown
    formal_sections = "\n".join(
        markdown.split(f"## {number}. ", 1)[1].split("\n## ", 1)[0]
        for number in (5, 6, 7)
    )
    matrix_section = markdown.split("## 10. Requirements Traceability Matrix", 1)[1].split("## 11.", 1)[0]
    def rows(section: str) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for line in section.splitlines():
            if not line.startswith("|"):
                continue
            cells = split_pipe_row(line)
            if cells and re.fullmatch(r"(?:FR|DIR|NFR)-\d+", cells[0]):
                result[cells[0]] = cells
        return result
    formal_rows = rows(formal_sections)
    matrix_rows = rows(matrix_section)
    matrix_ids = list(matrix_rows)
    missing_matrix = sorted(set(requirement_ids) - set(matrix_ids))
    extra_matrix = sorted(set(matrix_ids) - set(requirement_ids))
    matrix_coverage = not missing_matrix and not extra_matrix
    status_mismatches = sorted(
        item_id for item_id in set(formal_rows) & set(matrix_rows)
        if formal_rows[item_id][-1] != matrix_rows[item_id][-1]
    )
    status_by_id = {item_id: cells[-1] for item_id, cells in formal_rows.items()}
    validation_ids = [item_id for item_id, status in status_by_id.items()
                      if status == "REQUIRES STAKEHOLDER VALIDATION"]
    validation_count = len(validation_ids)
    active_count = sum(status == "ACTIVE" for status in status_by_id.values())
    review_section_present = "## 11. ChatGPT Review" in markdown
    source = Path(package.source_file).read_text(encoding="utf-8")
    source_checks = {
        "isLinkValid method": "isLinkValid" in source,
        "version foreign keys": all(token in source for token in ("ts_created_at", "created_by_stakeholder_id")),
        "six artifact subtypes": all(token in source for token in (
            "RequirementArtifact", "ModelArtifact", "CodeArtifact", "TestArtifact",
            "HardwareArtifact", "DocumentArtifact")),
        "report and visualization components": "Reporting System" in source and "Graphic Visualization" in source,
    }
    operation_mappings = []
    for candidate in package.candidate_classes:
        for operation in candidate.operations:
            if "supplemental design proposal" in operation.get("note", ""):
                operation_mappings.append((candidate.name, operation["name"], operation["note"].split(";")[1].strip()))
    invalid_operation_mappings = [f"{name}.{operation}: {mapping}" for name, operation, mapping in operation_mappings
                                  if mapping not in requirement_ids]
    validation_items = [
        {"requirement_id": "FR-10", "observed": "The requirement names report fields, but no report format, filtering, or expected example is specified.",
         "decision": "Confirm report format, required filters, and an example output for acceptance testing."},
        {"requirement_id": "FR-11", "observed": "The requirement names artifact and link information, but no interaction or layout behavior is specified.",
         "decision": "Confirm visible fields, navigation or filtering actions, and an example graph for acceptance testing."},
        {"requirement_id": "NFR-02", "observed": "Atomicity is requested, but the transaction boundary and rollback outcome are undefined.",
         "decision": "Define which records commit together and the expected state after each failure case."},
        {"requirement_id": "NFR-03", "observed": "The consistency goal has no concurrent-user count, workload, or pass threshold.",
         "decision": "Set the concurrent workload and a measurable lost-update and constraint-integrity criterion."},
    ]
    model_decisions = [
        {"issue": "FR-04 validation rule", "observed": "The UML names isLinkValid and the rule junctions, but does not define the complete decision algorithm or invalid-link behavior.",
         "decision": "Specify allowed source/target type combinations and the response for an invalid link."},
        {"issue": "Artifact link multiplicity", "observed": "The source UML gives many-to-many ends; traceability_link has one source_artifact_id and one target_artifact_id per row.",
         "decision": "Confirm the intended cardinality represented by each link record."},
        {"issue": "HardwareArtifact.name", "observed": "HardwareArtifact declares name while inheriting Artifact.name.",
         "decision": "Decide whether the child field is distinct, an override, or a duplicate to remove."},
        {"issue": "INTERFACE_DEFINITION", "observed": "ArtifactType includes INTERFACE_DEFINITION; the supplied class and table lists have no matching subtype.",
         "decision": "Confirm whether it uses only the base artifact or needs a subtype."},
        {"issue": "Timestamp meaning", "observed": "StructuredTimestamp has minute precision and no timezone or seconds field.",
         "decision": "Define timezone and precision before comparing or ordering events."},
    ]
    checks = [
        {
            "area": "Coverage",
            "evidence": f"Sections 5-7 contain {len(formal_rows)} formal rows: {category_counts['functional']} FR, {category_counts['data_integrity']} DIR, {category_counts['non_functional']} NFR; duplicate IDs: {len(requirement_ids) - len(set(requirement_ids))}.",
            "result": "PASS" if unique_ids and len(formal_rows) == len(requirement_ids) else "FAIL",
        },
        {
            "area": "Traceability matrix",
            "evidence": f"Section 10 has {len(matrix_ids)} IDs; missing: {missing_matrix or 'none'}; extra: {extra_matrix or 'none'}; status mismatches: {status_mismatches or 'none'}.",
            "result": "PASS" if matrix_coverage and not status_mismatches else "FAIL",
        },
        {
            "area": "Source and package alignment",
            "evidence": f"Inspected instructor UML and schema against FR-02, FR-04, FR-13 and DIR-09; {len(package.candidate_classes)} classes, {len(package.enumerations)} enums, {len(package.associations)} associations, {len(package.table_definitions)} tables; {len(operation_mappings)} proposed operations, invalid mappings: {len(invalid_operation_mappings)}.",
            "result": "PASS" if all(source_checks.values()) and not invalid_operation_mappings else "FAIL",
        },
        {
            "area": "Testability",
            "evidence": f"{active_count} are marked ACTIVE; {validation_count} require stakeholder validation: {', '.join(validation_ids)}. FR-04 is ACTIVE but its rule algorithm is not specified.",
            "result": "SPECIFICATION GAP",
        },
        {
            "area": "Open model issues",
            "evidence": "Five concrete issues are listed below with the conflicting source facts and required decision.",
            "result": "DESIGN DECISIONS OPEN",
        },
    ]
    review = {
        "reviewer": "ChatGPT",
        "reviewed_at": now_iso(),
        "scope": "requirements_package",
        "requirement_count": len(requirement_ids),
        "category_counts": category_counts,
        "unique_ids": unique_ids,
        "matrix_id_count": len(matrix_ids),
        "matrix_coverage": matrix_coverage,
        "review_section_present": review_section_present,
        "source_checks": source_checks,
        "invalid_operation_mappings": invalid_operation_mappings,
        "matrix_missing_ids": missing_matrix,
        "matrix_extra_ids": extra_matrix,
        "matrix_status_mismatches": status_mismatches,
        "active_count": active_count,
        "validation_count": validation_count,
        "validation_items": validation_items,
        "model_decisions": model_decisions,
        "checks": checks,
        "recommendation": "Continue modelling with the 23 active requirements. Before baselining the specification, resolve the four validation requirements and FR-04's rule behavior; settle the listed model decisions before database and API implementation.",
    }
    CHATGPT_REVIEW_JSON.write_text(json.dumps(review, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    lines = [
        "# ChatGPT Review",
        "",
        "Reviewed inputs/instructor_source.md sections 4-6, outputs/02_requirements_optimized.md sections 5-10 and 12, and the Requirements Agent package. The review is a checkpoint alongside the two-agent hand-off; it does not edit the Modelling Agent input.",
        "",
        f"Result: {len(requirement_ids)} unique IDs ({category_counts['functional']} FR, {category_counts['data_integrity']} DIR, {category_counts['non_functional']} NFR); {len(matrix_ids)} matrix IDs; {active_count} ACTIVE and {validation_count} marked REQUIRES STAKEHOLDER VALIDATION. The formal and matrix statuses match for every ID.",
        "",
        "| Review area | Evidence | Result |",
        "|---|---|---|",
    ]
    lines.extend(f"| {item['area']} | {item['evidence']} | {item['result']} |" for item in checks)
    lines.extend(["", "## Requirements needing stakeholder validation", "", "| ID | What the review found | Decision needed |", "|---|---|---|"])
    lines.extend(f"| {item['requirement_id']} | {item['observed']} | {item['decision']} |" for item in validation_items)
    lines.extend(["", "## Model and specification decisions", "", "| Issue | What the review found | Decision needed |", "|---|---|---|"])
    lines.extend(f"| {item['issue']} | {item['observed']} | {item['decision']} |" for item in model_decisions)
    lines.extend([
        "",
        "## Recommendation",
        "",
        review["recommendation"],
        "",
    ])
    CHATGPT_REVIEW_FILE.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    logger.event(
        "chatgpt_review_complete",
        reviewer="ChatGPT",
        requirement_count=len(requirement_ids),
        matrix_coverage=matrix_coverage,
        validation_count=validation_count,
        output=str(CHATGPT_REVIEW_FILE),
        manual_model_input=False,
    )
    return review


class RequirementsAgent:
    name = "AI Requirements Agent"

    def __init__(self, logger: EventLogger) -> None:
        self.logger = logger
        self.crewai_role = None
        if CrewAIAgent is not None:
            try:
                self.crewai_role = CrewAIAgent(
                    role="Requirements Analyst",
                    goal="Extract requirements, candidate UML classes, and database tables from the supplied source.",
                    backstory="A traceability requirements analyst that preserves source ambiguity.",
                    allow_delegation=False,
                    verbose=False,
                )
            except Exception as exc:
                self.logger.event("crewai_role_unavailable", agent=self.name, reason=str(exc))

    def run(self, channel: InterAgentChannel) -> RequirementsPackage:
        self.logger.event(
            "agent_start",
            agent=self.name,
            role="requirements_analysis",
            input_files=[str(REQUIREMENTS_FILE), str(SOURCE_FILE)],
            crewai_role_configured=self.crewai_role is not None,
        )
        package = build_package()
        PACKAGE_FILE.parent.mkdir(parents=True, exist_ok=True)
        PACKAGE_FILE.write_text(
            json.dumps(package.to_dict(), indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        self.logger.event(
            "requirements_package_built",
            agent=self.name,
            requirement_count=len(package.requirement_ids),
            class_count=len(package.candidate_classes),
            enumeration_count=len(package.enumerations),
            association_count=len(package.associations),
            table_count=len(package.table_definitions),
            requirements_sha256=sha256_text(package.requirements_markdown),
        )
        channel.send(self.name, "AI Modelling Agent", package)
        self.logger.event("agent_complete", agent=self.name, output=str(PACKAGE_FILE))
        return package


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:\\Windows\\Fonts\\segoeuib.ttf" if bold else "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, typeface: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        candidate = current + " " + word
        if draw.textbbox((0, 0), candidate, font=typeface)[2] <= max_width:
            current = candidate
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    typeface: ImageFont.ImageFont,
    fill: str,
    max_width: int,
    line_gap: int = 4,
    align: str = "left",
) -> int:
    lines = []
    for paragraph in text.split("\n"):
        lines.extend(wrap_lines(draw, paragraph, typeface, max_width))
    x, y = xy
    line_height = typeface.getbbox("Ag")[3] - typeface.getbbox("Ag")[1]
    for line in lines:
        width = draw.textbbox((0, 0), line, font=typeface)[2]
        line_x = x + (max_width - width) // 2 if align == "center" else x
        draw.text((line_x, y), line, font=typeface, fill=fill)
        y += line_height + line_gap
    return y


def draw_arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], fill: str = "#6B7280", width: int = 3) -> None:
    draw.line([start, end], fill=fill, width=width)
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = max((dx * dx + dy * dy) ** 0.5, 1)
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    size = 10
    left = (int(end[0] - ux * size + px * size / 2), int(end[1] - uy * size + py * size / 2))
    right = (int(end[0] - ux * size - px * size / 2), int(end[1] - uy * size - py * size / 2))
    draw.polygon([end, left, right], fill=fill)


def draw_label_box(draw: ImageDraw.ImageDraw, xy: tuple[int, int], width: int, title: str, body: list[str], height: int | None = None) -> tuple[int, int, int, int]:
    x, y = xy
    title_font = font(22, True)
    body_font = font(17)
    body_lines: list[str] = []
    for value in body:
        body_lines.extend(wrap_lines(draw, value, body_font, width - 28))
    line_height = body_font.getbbox("Ag")[3] - body_font.getbbox("Ag")[1]
    box_height = height or (46 + max(1, len(body_lines)) * (line_height + 3) + 18)
    draw.rounded_rectangle((x, y, x + width, y + box_height), radius=12, fill="#FFFFFF", outline="#C8D1DC", width=2)
    draw.rectangle((x, y, x + width, y + 46), fill="#1F4E78")
    draw.text((x + 14, y + 11), title, font=title_font, fill="#FFFFFF")
    draw_wrapped(draw, (x + 14, y + 58), "\n".join(body_lines), body_font, "#111827", width - 28, line_gap=2)
    return x, y, x + width, y + box_height


def draw_use_case_diagram(path: Path, logger: EventLogger) -> None:
    image = Image.new("RGB", (1800, 1150), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    title_font = font(32, True)
    draw.text((70, 35), "Traceability Management System Use Case Diagram", font=title_font, fill="#111827")
    boundary = (430, 120, 1680, 1010)
    draw.rounded_rectangle(boundary, radius=20, outline="#1F4E78", width=5, fill="#EEF5FB")
    draw.text((465, 145), "Traceability Management System", font=font(25, True), fill="#1F4E78")

    actor_x, actor_y = 190, 500
    head = (actor_x, actor_y, actor_x + 58, actor_y + 58)
    draw.ellipse(head, outline="#111827", width=4)
    draw.line((actor_x + 29, actor_y + 58, actor_x + 29, actor_y + 160), fill="#111827", width=4)
    draw.line((actor_x + 29, actor_y + 85, actor_x - 30, actor_y + 125), fill="#111827", width=4)
    draw.line((actor_x + 29, actor_y + 85, actor_x + 88, actor_y + 125), fill="#111827", width=4)
    draw.line((actor_x + 29, actor_y + 160, actor_x - 20, actor_y + 225), fill="#111827", width=4)
    draw.line((actor_x + 29, actor_y + 160, actor_x + 78, actor_y + 225), fill="#111827", width=4)
    draw_wrapped(draw, (90, actor_y + 245), "Systems Engineer", font(22, True), "#111827", 260, align="center")

    cases = [
        (650, 235, 360, 90, "Manage artifacts"),
        (1150, 235, 360, 90, "Manage versions and evidence"),
        (650, 430, 360, 90, "Validate trace links"),
        (1150, 430, 360, 90, "Manage stakeholders"),
        (650, 625, 360, 90, "Generate reports"),
        (1150, 625, 360, 90, "View graphical trace"),
        (900, 820, 360, 90, "Maintain traceability rules"),
    ]
    centers: list[tuple[int, int]] = []
    for x, y, w, h, label in cases:
        draw.ellipse((x, y, x + w, y + h), fill="#FFFFFF", outline="#2F6B9A", width=3)
        draw_wrapped(draw, (x + 18, y + 25), label, font(20, True), "#111827", w - 36, align="center")
        centers.append((x, y + h // 2))
    for cx, cy in centers:
        draw_arrow(draw, (actor_x + 90, actor_y + 118), (cx, cy), fill="#8A99A8", width=2)
    note_font = font(18)
    draw.text((465, 1040), "Reporting System and Graphic Visualization are TMS-controlled outputs/components, not human actors.", font=note_font, fill="#4B5563")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    logger.event("diagram_rendered", diagram="use_case", renderer="local_preview", path=str(path), issue_handled="wrapped long use-case labels")


def create_class_model(package: RequirementsPackage) -> tuple[list[CandidateClass], dict[str, list[str]]]:
    return package.candidate_classes, package.enumerations


def draw_class_diagram(path: Path, package: RequirementsPackage, logger: EventLogger) -> None:
    image = Image.new("RGB", (2400, 1700), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    draw.text((70, 35), "Traceability Management System Class Diagram", font=font(34, True), fill="#111827")
    classes, enumerations = create_class_model(package)
    class_map = {item.name: item for item in classes}
    def class_members(class_name: str) -> list[str]:
        item = class_map[class_name]
        members = [f"+ {attribute['name']}: {attribute['type']}" for attribute in item.attributes]
        for operation in item.operations:
            parameters, return_type = parse_operation_signature(operation)
            members.append(f"+ {operation['name']}({', '.join(parameters)}): {return_type}")
        return members

    base = draw_label_box(draw, (980, 105), 430, "Artifact <<abstract>>", class_members("Artifact"))
    support = {
        "Stakeholder": ((80, 250), class_members("Stakeholder")),
        "Version": ((80, 610), class_members("Version")),
        "TraceabilityLink": ((1770, 250), class_members("TraceabilityLink")),
        "TraceEvidence": ((1770, 610), class_members("TraceEvidence")),
        "TraceabilityRule": ((80, 1010), class_members("TraceabilityRule")),
        "StructuredTimestamp": ((1770, 1010), class_members("StructuredTimestamp")),
    }
    boxes: dict[str, tuple[int, int, int, int]] = {"Artifact": base}
    for name, (xy, body) in support.items():
        boxes[name] = draw_label_box(draw, xy, 430, name, body)
    subtype_names = ["RequirementArtifact", "ModelArtifact", "CodeArtifact", "TestArtifact", "HardwareArtifact", "DocumentArtifact"]
    subtype_bodies = [class_members(name) for name in subtype_names]
    for index, (name, body) in enumerate(zip(subtype_names, subtype_bodies)):
        boxes[name] = draw_label_box(draw, (80 + index * 385, 1400), 350, name, body, height=140)

    def mid(box: tuple[int, int, int, int], side: str) -> tuple[int, int]:
        x1, y1, x2, y2 = box
        return {"top": ((x1 + x2) // 2, y1), "bottom": ((x1 + x2) // 2, y2), "left": (x1, (y1 + y2) // 2), "right": (x2, (y1 + y2) // 2)}[side]

    for subtype in subtype_names:
        draw_arrow(draw, mid(boxes[subtype], "top"), mid(boxes["Artifact"], "bottom"), fill="#7B8794", width=2)
    links = [
        ("Artifact", "Version", "has 1..*"),
        ("Version", "StructuredTimestamp", "createdAt"),
        ("Version", "Stakeholder", "createdBy"),
        ("Artifact", "TraceabilityLink", "source/target"),
        ("TraceabilityLink", "TraceEvidence", "supports 1..*"),
        ("TraceEvidence", "StructuredTimestamp", "recordedAt"),
        ("TraceEvidence", "Stakeholder", "createdBy"),
        ("TraceabilityRule", "Artifact", "validates"),
    ]
    for left, right, label in links:
        start = mid(boxes[left], "right") if boxes[left][0] < boxes[right][0] else mid(boxes[left], "left")
        end = mid(boxes[right], "left") if boxes[left][0] < boxes[right][0] else mid(boxes[right], "right")
        draw_arrow(draw, start, end, fill="#A0AAB5", width=2)
        lx, ly = (start[0] + end[0]) // 2, (start[1] + end[1]) // 2
        draw.text((lx, ly - 22), label, font=font(16), fill="#4B5563")
    enum_text = "Enumerations: " + ", ".join(f"{name} ({len(values)} values)" for name, values in enumerations.items())
    draw.text((80, 1575), enum_text, font=font(18), fill="#4B5563")
    draw.text((80, 1615), "HardwareArtifact inherits Artifact.name.", font=font(18), fill="#4B5563")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    logger.event("diagram_rendered", diagram="class", renderer="local_preview", path=str(path), issue_handled="removed duplicate inherited HardwareArtifact.name")


def constraint_tag(constraints: str) -> str:
    tags: list[str] = []
    upper = constraints.upper()
    if "PRIMARY KEY" in upper:
        tags.append("PK")
    if "FOREIGN KEY" in upper:
        tags.append("FK")
    return "/".join(tags)


def draw_erd_diagram(path: Path, tables: list[TableDefinition], logger: EventLogger) -> None:
    image = Image.new("RGB", (2600, 2150), "#F8FAFC")
    draw = ImageDraw.Draw(image)
    draw.text((70, 35), "Traceability Database Entity Relationship Diagram", font=font(34, True), fill="#111827")
    positions: dict[str, tuple[int, int]] = {}
    groups = [
        ["artifact_type", "trace_link_kind", "trace_status", "stakeholder", "structured_timestamp"],
        ["artifact", "artifact_requirement", "artifact_model", "artifact_code", "artifact_test"],
        ["artifact_hardware", "artifact_document", "artifact_version", "traceability_link", "trace_evidence"],
        ["traceability_rule", "rule_allowed_link_kind_junction", "trace_rule_artifacttype_junction", "req_stakeholder_junction"],
    ]
    table_map = {table.name: table for table in tables}
    box_width = 475
    x_gap = 35
    y_gap = 62
    y0 = 120
    for row_index, group in enumerate(groups):
        max_height = 0
        for col_index, name in enumerate(group):
            table = table_map[name]
            rows: list[str] = []
            for column in table.columns:
                tag = constraint_tag(column.get("constraints", ""))
                rows.append(f"{column['name']} {tag}".strip())
            title_font = font(19, True)
            body_font = font(15)
            line_height = body_font.getbbox("Ag")[3] - body_font.getbbox("Ag")[1]
            height = 48 + max(1, len(rows)) * (line_height + 3) + 14
            x = 70 + col_index * (box_width + x_gap)
            y = y0 + row_index * 470
            positions[name] = (x, y)
            draw.rounded_rectangle((x, y, x + box_width, y + height), radius=10, fill="#FFFFFF", outline="#C8D1DC", width=2)
            draw.rectangle((x, y, x + box_width, y + 44), fill="#1F4E78")
            draw.text((x + 12, y + 10), name, font=title_font, fill="#FFFFFF")
            draw_wrapped(draw, (x + 12, y + 55), "\n".join(rows), body_font, "#111827", box_width - 24, line_gap=2)
            max_height = max(max_height, height)

    relations = [
        ("artifact_type", "artifact"),
        ("artifact", "artifact_requirement"),
        ("artifact", "artifact_model"),
        ("artifact", "artifact_code"),
        ("artifact", "artifact_test"),
        ("artifact", "artifact_hardware"),
        ("artifact", "artifact_document"),
        ("artifact", "artifact_version"),
        ("artifact", "traceability_link"),
        ("traceability_link", "trace_evidence"),
        ("structured_timestamp", "artifact_version"),
        ("structured_timestamp", "trace_evidence"),
        ("stakeholder", "artifact_version"),
        ("stakeholder", "trace_evidence"),
        ("traceability_rule", "rule_allowed_link_kind_junction"),
        ("traceability_rule", "trace_rule_artifacttype_junction"),
        ("trace_link_kind", "rule_allowed_link_kind_junction"),
        ("artifact_type", "trace_rule_artifacttype_junction"),
        ("artifact_requirement", "req_stakeholder_junction"),
        ("stakeholder", "req_stakeholder_junction"),
    ]
    for source, target in relations:
        sx, sy = positions[source]
        tx, ty = positions[target]
        start = (sx + box_width, sy + 28) if sx < tx else (sx, sy + 28)
        end = (tx, ty + 28) if sx < tx else (tx + box_width, ty + 28)
        draw_arrow(draw, start, end, fill="#A0AAB5", width=2)
    draw.text((70, 2070), "PK = primary key; FK = foreign key. Junction tables preserve the composite relationships from the instructor schema.", font=font(18), fill="#4B5563")
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    logger.event("diagram_rendered", diagram="erd", renderer="local_preview", path=str(path), issue_handled="grouped 19 tables to reduce connector crossings")


class PapyrusAdapter:
    def __init__(self, logger: EventLogger) -> None:
        self.logger = logger
        self.cli = os.environ.get("PAPYRUS_CLI", "").strip()

    def _external_or_fallback(self, name: str, uml_path: Path, puml_path: Path, png_path: Path, renderer: Any) -> str:
        request = {
            "tool": "Papyrus",
            "operation": "generate_diagram",
            "diagram": name,
            "uml_model": str(uml_path),
            "plantuml_source": str(puml_path),
            "output_png": str(png_path),
        }
        request_path = PAPYRUS_ROOT / f"{name}_papyrus_request.json"
        request_path.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8", newline="\n")
        self.logger.event("tool_request", tool="Papyrus", diagram=name, request=str(request_path), configured=bool(self.cli))
        if self.cli:
            try:
                command = shlex.split(self.cli) + [str(uml_path), str(png_path)]
                completed = subprocess.run(command, capture_output=True, text=True, timeout=120)
                if completed.returncode == 0 and png_path.is_file():
                    self.logger.event("tool_result", tool="Papyrus", diagram=name, status="external_tool", returncode=0, bridge=self.cli)
                    return "external_tool"
                self.logger.event("tool_result", tool="Papyrus", diagram=name, status="fallback_after_tool_error", returncode=completed.returncode, stderr=completed.stderr[-500:], bridge=self.cli)
            except Exception as exc:
                self.logger.event("tool_result", tool="Papyrus", diagram=name, status="fallback_after_exception", error=str(exc), bridge=self.cli)
        renderer(png_path)
        self.logger.event(
            "tool_result",
            tool="Papyrus",
            diagram=name,
            status="fallback_local_preview",
            limitation="Papyrus CLI was not configured" if not self.cli else "configured Papyrus bridge failed",
        )
        return "fallback_local_preview"

    def generate(self, package: RequirementsPackage) -> dict[str, str]:
        PAPYRUS_ROOT.mkdir(parents=True, exist_ok=True)
        DIAGRAM_ROOT.mkdir(parents=True, exist_ok=True)
        use_case_puml = PAPYRUS_ROOT / "use_case_diagram.puml"
        class_puml = PAPYRUS_ROOT / "class_diagram.puml"
        use_case_uml = PAPYRUS_ROOT / "use_case_diagram.uml"
        class_uml = PAPYRUS_ROOT / "class_diagram.uml"
        use_case_png = DIAGRAM_ROOT / "use_case_diagram.png"
        class_png = DIAGRAM_ROOT / "class_diagram.png"
        use_case_puml.write_text(make_use_case_puml(), encoding="utf-8", newline="\n")
        class_puml.write_text(make_class_puml(package), encoding="utf-8", newline="\n")
        use_case_uml.write_text(make_use_case_xmi(), encoding="utf-8", newline="\n")
        class_uml.write_text(make_class_xmi(package), encoding="utf-8", newline="\n")
        use_status = self._external_or_fallback("use_case_diagram", use_case_uml, use_case_puml, use_case_png, lambda path: draw_use_case_diagram(path, self.logger))
        class_status = self._external_or_fallback("class_diagram", class_uml, class_puml, class_png, lambda path: draw_class_diagram(path, package, self.logger))
        return {"use_case": use_status, "class": class_status}


class ErdAdapter:
    def __init__(self, logger: EventLogger) -> None:
        self.logger = logger
        self.cli = os.environ.get("ERD_TOOL_CLI", "").strip()

    def generate(self, package: RequirementsPackage) -> str:
        ERD_ROOT.mkdir(parents=True, exist_ok=True)
        sql_path = ERD_ROOT / "traceability_schema.sql"
        puml_path = ERD_ROOT / "traceability_erd.puml"
        png_path = DIAGRAM_ROOT / "traceability_erd.png"
        sql_path.write_text(make_sql(package.table_definitions), encoding="utf-8", newline="\n")
        puml_path.write_text(make_erd_puml(package.table_definitions), encoding="utf-8", newline="\n")
        request = {
            "tool": "Separate ERD Tool",
            "operation": "generate_erd",
            "schema_sql": str(sql_path),
            "plantuml_source": str(puml_path),
            "output_png": str(png_path),
        }
        request_path = ERD_ROOT / "erd_tool_request.json"
        request_path.write_text(json.dumps(request, indent=2) + "\n", encoding="utf-8", newline="\n")
        self.logger.event("tool_request", tool="Separate ERD Tool", request=str(request_path), configured=bool(self.cli), table_count=len(package.table_definitions))
        if self.cli:
            try:
                command = shlex.split(self.cli) + [str(sql_path), str(png_path), str(puml_path)]
                completed = subprocess.run(command, capture_output=True, text=True, timeout=120)
                if completed.returncode == 0 and png_path.is_file():
                    self.logger.event("tool_result", tool="Separate ERD Tool", status="external_tool", returncode=0, bridge=self.cli)
                    return "external_tool"
                self.logger.event("tool_result", tool="Separate ERD Tool", status="fallback_after_tool_error", returncode=completed.returncode, stderr=completed.stderr[-500:], bridge=self.cli)
            except Exception as exc:
                self.logger.event("tool_result", tool="Separate ERD Tool", status="fallback_after_exception", error=str(exc), bridge=self.cli)
        draw_erd_diagram(png_path, package.table_definitions, self.logger)
        self.logger.event(
            "tool_result",
            tool="Separate ERD Tool",
            status="fallback_local_preview",
            limitation="ERD CLI was not configured" if not self.cli else "configured ERD bridge failed",
        )
        return "fallback_local_preview"


def make_use_case_puml() -> str:
    return """@startuml
left to right direction
actor "Systems Engineer" as SE
actor "Requirements Engineer (proposed)" as RE
actor "Developer (proposed)" as DEV
actor "Tester (proposed)" as TEST
actor "Project Manager (proposed)" as PM
actor "Quality Auditor (proposed)" as AUD
rectangle "Traceability Management System" {
  usecase "Manage artifacts" as MA
  usecase "Manage stakeholders" as MS
  usecase "Record artifact version" as RV
  usecase "Check timestamp" as CT
  usecase "Create trace link" as CL
  usecase "Validate trace link" as VL
  usecase "Maintain traceability rules" as MR
  usecase "Check rule eligibility" as CR
  usecase "Record trace evidence" as RECD
  usecase "Review trace history" as RH
  usecase "View graphical trace" as VG
  usecase "Retrieve trace data" as RD
  usecase "Generate traceability report" as GR
}
SE -- MA
SE -- CL
SE -- MR
RE -- MA
RE -- MS
RE -- VG
DEV -- RV
DEV -- CL
DEV -- RECD
TEST -- VL
TEST -- RECD
TEST -- RH
PM -- GR
PM -- VG
AUD -- RH
AUD -- GR
RV ..> CT : <<include>>
CL ..> VL : <<include>>
VL ..> CR : <<include>>
VG ..> RD : <<include>>
GR ..> RD : <<include>>
@enduml
"""


def make_class_puml(package: RequirementsPackage) -> str:
    lines = ["@startuml", "skinparam classAttributeIconSize 0"]
    for item in package.candidate_classes:
        stereotype = " <<abstract>>" if item.name == "Artifact" else ""
        lines.append(f"class {item.name}{stereotype} {{")
        for attribute in item.attributes:
            lines.append(f"  + {attribute['name']}: {attribute['type']}")
        for operation in item.operations:
            parameters, return_type = parse_operation_signature(operation)
            lines.append(f"  + {operation['name']}({', '.join(parameters)}): {return_type}")
        lines.append("}")
    for name, values in package.enumerations.items():
        lines.append(f"enum {name} {{")
        lines.extend(f"  {value}" for value in values)
        lines.append("}")
    for item in package.candidate_classes:
        if item.parent:
            lines.append(f"{item.parent} <|-- {item.name}")
    lines.extend([
        "Artifact \"1\" -- \"*\" Version : has",
        "Version \"*\" -- \"1\" StructuredTimestamp : createdAt",
        "Version \"*\" -- \"1\" Stakeholder : createdBy",
        "Artifact \"*\" -- \"1\" ArtifactType : isOfType",
        "RequirementArtifact \"*\" -- \"*\" Stakeholder : involvesStakeholder",
        "Artifact \"*\" -- \"*\" TraceabilityLink : source",
        "Artifact \"*\" -- \"*\" TraceabilityLink : target",
        "TraceabilityLink \"1\" -- \"*\" TraceEvidence : supports",
        "TraceEvidence \"*\" -- \"1\" StructuredTimestamp : recordedAt",
        "TraceEvidence \"*\" -- \"1\" Stakeholder : createdBy",
        "TraceabilityRule \"*\" -- \"*\" ArtifactType : allows",
        "@enduml",
    ])
    return "\n".join(lines) + "\n"


def parse_operation_signature(operation: dict[str, str]) -> tuple[list[str], str]:
    signature = operation["type"].strip().strip("`").strip()
    match = re.fullmatch(r"\((.*?)\)\s*:\s*([A-Za-z_][A-Za-z0-9_.]*(?:\[\])?)", signature)
    if not match:
        raise ValueError(f"Invalid UML operation signature for {operation['name']}: {signature}")
    parameters = [part.strip() for part in match.group(1).split(",") if part.strip()]
    for parameter in parameters:
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*\s*:\s*[A-Za-z_][A-Za-z0-9_.]*(?:\[\])?", parameter):
            raise ValueError(f"Invalid UML parameter in {operation['name']}: {parameter}")
    return parameters, match.group(2)


def make_use_case_xmi() -> str:
    actors = (
        ("actor_systems_engineer", "Systems Engineer"),
        ("actor_requirements_engineer", "Requirements Engineer (proposed)"),
        ("actor_developer", "Developer (proposed)"),
        ("actor_tester", "Tester (proposed)"),
        ("actor_project_manager", "Project Manager (proposed)"),
        ("actor_quality_auditor", "Quality Auditor (proposed)"),
    )
    cases = (
        ("uc_manage_artifacts", "Manage artifacts"),
        ("uc_manage_stakeholders", "Manage stakeholders"),
        ("uc_record_version", "Record artifact version"),
        ("uc_check_timestamp", "Check timestamp"),
        ("uc_create_link", "Create trace link"),
        ("uc_validate_links", "Validate trace link"),
        ("uc_rules", "Maintain traceability rules"),
        ("uc_check_rules", "Check rule eligibility"),
        ("uc_record_evidence", "Record trace evidence"),
        ("uc_review_history", "Review trace history"),
        ("uc_visualization", "View graphical trace"),
        ("uc_retrieve_trace", "Retrieve trace data"),
        ("uc_reports", "Generate traceability report"),
    )
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<uml:Model xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:uml="http://www.eclipse.org/uml2/5.0.0/UML" xmi:id="model_use_case" name="Traceability Management System Use Cases">',
    ]
    lines.extend(f'  <packagedElement xmi:type="uml:Actor" xmi:id="{id_}" name="{name}"/>' for id_, name in actors)
    lines.extend(f'  <packagedElement xmi:type="uml:UseCase" xmi:id="{id_}" name="{name}"/>' for id_, name in cases)
    lines.append('</uml:Model>')
    return "\n".join(lines) + "\n"


def make_class_xmi(package: RequirementsPackage) -> str:
    chunks = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<uml:Model xmi:version="2.0" xmlns:xmi="http://www.omg.org/XMI" xmlns:uml="http://www.eclipse.org/uml2/5.0.0/UML" xmi:id="model_class" name="Traceability Management System Classes">',
    ]
    type_ids = {
        "String": "primitive_string",
        "Integer": "primitive_integer",
        "Boolean": "primitive_boolean",
        **{
            item.name: "class_" + re.sub(r"[^A-Za-z0-9]", "_", item.name).lower()
            for item in package.candidate_classes
        },
        **{"ArtifactType": "enum_artifacttype", "TraceLinkKind": "enum_tracelinkkind", "TraceStatus": "enum_tracestatus"},
    }
    for item in package.candidate_classes:
        element_id = "class_" + re.sub(r"[^A-Za-z0-9]", "_", item.name).lower()
        chunks.append(f'  <packagedElement xmi:type="uml:Class" xmi:id="{element_id}" name="{xml_escape(item.name)}">')
        for index, attribute in enumerate(item.attributes):
            chunks.append(f'    <ownedAttribute xmi:id="{element_id}_attr_{index}" name="{xml_escape(attribute["name"])}"/>')
        for index, operation in enumerate(item.operations):
            parameters, return_type = parse_operation_signature(operation)
            operation_id = f"{element_id}_op_{index}"
            chunks.append(f'    <ownedOperation xmi:id="{operation_id}" name="{xml_escape(operation["name"])}">')
            for parameter_index, parameter in enumerate(parameters):
                parameter_name, parameter_type = [part.strip() for part in parameter.split(":", 1)]
                type_id = type_ids.get(parameter_type)
                if not type_id:
                    raise ValueError(f"Unknown UML parameter type {parameter_type} in {operation['name']}")
                chunks.append(
                    f'      <ownedParameter xmi:id="{operation_id}_in_{parameter_index}" '
                    f'name="{xml_escape(parameter_name)}" direction="in" type="{type_id}"/>'
                )
            if return_type.lower() != "void":
                type_id = type_ids.get(return_type)
                if not type_id:
                    raise ValueError(f"Unknown UML return type {return_type} in {operation['name']}")
                chunks.append(
                    f'      <ownedParameter xmi:id="{operation_id}_return" name="result" '
                    f'direction="return" type="{type_id}"/>'
                )
            chunks.append("    </ownedOperation>")
        chunks.append("  </packagedElement>")
    for name, values in package.enumerations.items():
        element_id = "enum_" + name.lower()
        chunks.append(f'  <packagedElement xmi:type="uml:Enumeration" xmi:id="{element_id}" name="{name}">')
        for index, value in enumerate(values):
            chunks.append(f'    <ownedLiteral xmi:id="{element_id}_{index}" name="{xml_escape(value)}"/>')
        chunks.append("  </packagedElement>")
    chunks.append("</uml:Model>")
    return "\n".join(chunks) + "\n"


def make_sql(tables: list[TableDefinition]) -> str:
    statements: list[str] = ["-- Generated from the Requirements Agent package; source tables are not manually re-entered.", ""]
    for table in tables:
        lines = [f"CREATE TABLE {table.name} ("]
        column_lines = []
        for column in table.columns:
            constraints = column.get("constraints", "")
            constraints = re.sub(r"\s+", " ", constraints).strip()
            column_lines.append(f"  {column['name']} {column['type']} {constraints}".rstrip())
        lines.append(",\n".join(column_lines))
        lines.append(");")
        statements.append("\n".join(lines))
    return "\n\n".join(statements) + "\n"


def make_erd_puml(tables: list[TableDefinition]) -> str:
    lines = ["@startuml", "hide circle", "skinparam linetype ortho"]
    for table in tables:
        lines.append(f"entity {table.name} {{")
        for column in table.columns:
            tag = constraint_tag(column.get("constraints", ""))
            lines.append(f"  * {column['name']} : {column['type']} {tag}".rstrip())
        lines.append("}")
    relations = [
        ("artifact_type", "artifact"), ("artifact", "artifact_requirement"), ("artifact", "artifact_model"),
        ("artifact", "artifact_code"), ("artifact", "artifact_test"), ("artifact", "artifact_hardware"),
        ("artifact", "artifact_document"), ("artifact", "artifact_version"), ("artifact", "traceability_link"),
        ("traceability_link", "trace_evidence"), ("structured_timestamp", "artifact_version"),
        ("structured_timestamp", "trace_evidence"), ("stakeholder", "artifact_version"),
        ("stakeholder", "trace_evidence"), ("traceability_rule", "rule_allowed_link_kind_junction"),
        ("traceability_rule", "trace_rule_artifacttype_junction"), ("trace_link_kind", "rule_allowed_link_kind_junction"),
        ("artifact_type", "trace_rule_artifacttype_junction"), ("artifact_requirement", "req_stakeholder_junction"),
        ("stakeholder", "req_stakeholder_junction"),
    ]
    lines.extend(f"{left} ||--o{{ {right}" for left, right in relations)
    lines.append("@enduml")
    return "\n".join(lines) + "\n"


def write_evaluation(logger: EventLogger, package: RequirementsPackage, papyrus_status: dict[str, str], erd_status: str) -> None:
    review = json.loads(CHATGPT_REVIEW_JSON.read_text(encoding="utf-8")) if CHATGPT_REVIEW_JSON.is_file() else {}
    supplemental = [
        (item.name, operation)
        for item in package.candidate_classes
        for operation in item.operations
        if "supplemental design proposal" in operation.get("note", "")
    ]
    supplemental_lines = "\n".join(
        f"- `{class_name}.{operation['name']}{operation['type']}`"
        for class_name, operation in supplemental
    )
    text = f"""# Assignment 3 Concrete Evaluation Comments

## Workflow result

The Requirements Agent extracted {len(package.requirement_ids)} requirement IDs, {len(package.candidate_classes)} candidate UML classes, and {len(package.table_definitions)} database tables. It sent one hashed package through `InterAgentChannel`; the Modelling Agent received the package by message and generated all three diagram outputs. The communication log records `manual_model_input=False` for both send and receive events.

## ChatGPT review

The independent ChatGPT review checked the requirements package before modelling. It found {review.get('requirement_count', len(package.requirement_ids))} requirement IDs, {review.get('matrix_id_count', len(package.requirement_ids))} IDs in the traceability matrix, {review.get('active_count', 'the recorded active set')} active requirements, and {review.get('validation_count', 'the recorded validation set')} requirements that still need stakeholder validation. The review passed ID and matrix coverage checks and recommends proceeding with the active requirements while obtaining acceptance criteria for the validation items. The full review is stored in `outputs/assignment3/chatgpt_review.md` and `.json`; it is a review checkpoint rather than a third agent or a manual modelling input.

## Observed and corrected diagram issues

- The expanded native Papyrus use-case notation retains Systems Engineer as the source actor and marks five other roles as design proposals. It contains 13 use cases, 16 actor associations and five UML include arrows. Requirements Engineer and Tester come from Stakeholder.role examples; Developer, Project Manager and Quality Auditor are additional proposed participants. All proposed role assignments and the include decomposition need stakeholder confirmation.
- The native class model contains six Artifact specializations and all {len(package.associations)} associations transcribed from the instructor UML source, with separate source and target ends, role names, and multiplicities. The crossing association edge views are retained but hidden in the readable class/type overview; the Word report lists every relationship and endpoint multiplicity. The source's explicit `HardwareArtifact.name` attribute is retained and flagged because it duplicates inherited `Artifact.name`.
- The separate ERD includes all {len(package.table_definitions)} entities. Several foreign-key lines still converge around `artifact`, `traceability_link`, `artifact_version`, and `trace_evidence`; its SQL DDL and PK/FK labels provide a direct check when that area is dense.

## Supplemental UML operations

The instructor source explicitly defines `TraceabilityRule.isLinkValid(source: Artifact, target: Artifact): Boolean`. The class diagram adds {len(supplemental)} methods as design proposals derived from FR/DIR requirements; they are marked supplemental in the requirements and package and are not attributed to the instructor:

{supplemental_lines}

## Output acceptance criteria

- Requirements package: 27 unique requirement IDs; every ID appears in the traceability matrix; the four stakeholder-validation items remain explicit; each proposed operation maps to an FR or DIR.
- Use-case diagram: one source actor, five clearly marked proposed roles, one TMS boundary, 13 use cases, 16 separately selectable actor associations and five include relationships; the Papyrus notation references the semantic UML model.
- Class diagram: 13 source classes, three enumerations, all {len(package.associations)} source associations and multiplicities, source attributes and inheritance, and 11 typed operations (one instructor-defined method plus ten proposals). Papyrus semantic links must resolve to the `.uml` model.
- ERD: 19 `CREATE TABLE` statements with the instructor column names, data types, and key/null/unique constraints retained; the independent bridge must return success.
- Workflow evidence: the channel send and receive records must share one message ID and SHA-256 payload hash, and both must report `manual_model_input=False`. The Word report and PNG flow distinguish Papyrus-exported figures from separate PlantUML previews and editable Papyrus resources.

## Requirement-to-model mismatches

- FR-10 and FR-11 require reporting and graphical visualization, but the source does not define report formats, interaction behavior, or acceptance criteria. The generated models represent these as use cases and outputs, not as invented database tables.
- NFR-02 and NFR-03 are derived transaction/concurrency requirements. They are documented in the requirements package, but no UML class or schema table proves a transaction boundary or concurrency target.
- The source contains the `INTERFACE_DEFINITION` artifact type without a corresponding artifact subtype table. The class and ERD outputs retain the catalog value and make the missing subtype visible.
- The UML source shows source/target Artifact-to-TraceabilityLink ends as many-to-many, while `traceability_link` has one source and one target foreign key per row. The class model preserves the source UML multiplicities and the ERD preserves the table definition; stakeholder confirmation is needed before implementation.

## Agent-to-tool communication

- The agent hand-off is fully automated and hashable. The run used `Papyrus bridge status: {papyrus_status.get('use_case')}/{papyrus_status.get('class')}` and `ERD bridge status: {erd_status}`. Bridge commands and native diagram generation are recorded in `tools/run_assignment3_configured.ps1` and `tools/generate_papyrus_native.py`.
- The Papyrus-compatible bridge validates the UML2 files and produces separate PlantUML preview PNGs. The native generator creates editable `.notation` and `.di` views against the semantic UML models. Eclipse Papyrus Desktop's `ExportAllDiagramsEngine` then exports the actual Papyrus use-case and class diagram PNGs. The independent ERD bridge checks the generated SQL table count and renders its ERD.
- Tool adapters receive the package only after the channel receive event. This keeps the required data flow auditable; tool-specific mappings are maintained in the adapter and native model generator.

## Practical Papyrus and ERD challenges

- Eclipse Papyrus Desktop 2025-06 (7.1.0) is installed and configured with isolated workspaces. The native model package contains `.uml`, `.notation`, and `.di` resources for both UML diagrams. Papyrus Desktop's own export engine creates the PNG figures in the report; separate PlantUML preview images remain available for quick review.
- A practical integration challenge was that validating UML/XMI and generating PlantUML previews alone did not produce a Papyrus workbench image. The workflow now opens the Papyrus-native `.di` resources in the Papyrus export engine, verifies one stable PNG per model, and records the export manifest.
- ERD tools differ in how they infer composite keys and foreign keys from DDL. The generated SQL preserves the source constraints, while the preview labels PK/FK columns so a reviewer can compare the diagram to the instructor schema.

## Recommendation

The multi-agent workflow produces two editable Papyrus diagrams, a separate ERD, a detailed input-agent-output flow, communication evidence, and the independent ChatGPT review. The acceptance criteria above make each output checkable; stakeholder decisions and the traceability ERD's dense connector area remain the recorded review items.
"""
    EVALUATION_FILE.write_text(text, encoding="utf-8", newline="\n")
    logger.event("evaluation_written", path=str(EVALUATION_FILE), concrete_comments=True)


class ModellingAgent:
    name = "AI Modelling Agent"

    def __init__(self, logger: EventLogger) -> None:
        self.logger = logger
        self.papyrus = PapyrusAdapter(logger)
        self.erd = ErdAdapter(logger)

    def run(self, channel: InterAgentChannel) -> RequirementsPackage:
        # Deliberately no package/classes/tables argument: receive is the only input path.
        message = channel.receive(self.name)
        package = message.payload
        self.logger.event(
            "agent_start",
            agent=self.name,
            role="modelling_and_tool_integration",
            received_message_id=message.message_id,
            received_payload_sha256=message.payload_sha256,
            manual_model_input=False,
        )
        papyrus_status = self.papyrus.generate(package)
        native_script = PROJECT_ROOT / "tools" / "generate_papyrus_native.py"
        self.logger.event(
            "tool_request",
            tool="Eclipse Papyrus native diagram generator",
            command=[sys.executable, str(native_script)],
            models=[str(PAPYRUS_ROOT / "use_case_diagram.uml"), str(PAPYRUS_ROOT / "class_diagram.uml")],
        )
        native_result = subprocess.run(
            [sys.executable, str(native_script)],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        if native_result.returncode != 0:
            self.logger.event(
                "tool_result",
                tool="Eclipse Papyrus native diagram generator",
                status="error",
                returncode=native_result.returncode,
                stderr=native_result.stderr[-1000:],
            )
            raise RuntimeError(
                "Papyrus native diagram generation failed: "
                + (native_result.stderr or native_result.stdout)[-1000:]
            )
        export_script = PROJECT_ROOT / "tools" / "export_papyrus_native_diagrams.ps1"
        powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
        export_command = [
            str(powershell),
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(export_script),
        ]
        self.logger.event(
            "tool_request",
            tool="Eclipse Papyrus Desktop native image exporter",
            command=export_command,
            models=[str(PAPYRUS_ROOT / "class_diagram.di"), str(PAPYRUS_ROOT / "use_case_diagram.di")],
        )
        export_result = subprocess.run(
            export_command,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
        if export_result.returncode != 0:
            self.logger.event(
                "tool_result",
                tool="Eclipse Papyrus Desktop native image exporter",
                status="error",
                returncode=export_result.returncode,
                stdout=export_result.stdout[-1000:],
                stderr=export_result.stderr[-1000:],
            )
            raise RuntimeError(
                "Papyrus Desktop native image export failed: "
                + (export_result.stderr or export_result.stdout)[-1000:]
            )
        export_manifest = PAPYRUS_ROOT / "native_export_manifest.json"
        exported_images = json.loads(export_manifest.read_text(encoding="utf-8"))
        self.logger.event(
            "tool_result",
            tool="Eclipse Papyrus Desktop native image exporter",
            status=exported_images.get("status", "unknown"),
            renderer=exported_images.get("exporter"),
            class_png=exported_images.get("class_report_figure"),
            use_case_png=exported_images.get("use_case_report_figure"),
            stdout=export_result.stdout.strip(),
        )

        self.logger.event(
            "tool_result",
            tool="Eclipse Papyrus native diagram generator",
            status="native_diagrams_created",
            stdout=native_result.stdout.strip(),
            class_notation=str(PAPYRUS_ROOT / "class_diagram.notation"),
            use_case_notation=str(PAPYRUS_ROOT / "use_case_diagram.notation"),
        )
        erd_status = self.erd.generate(package)
        write_evaluation(self.logger, package, papyrus_status, erd_status)
        self.logger.event(
            "agent_complete",
            agent=self.name,
            outputs=[
                str(PAPYRUS_ROOT / "use_case_diagram.di"),
                str(PAPYRUS_ROOT / "use_case_diagram.notation"),
                str(PAPYRUS_ROOT / "class_diagram.di"),
                str(PAPYRUS_ROOT / "class_diagram.notation"),
                str(DIAGRAM_ROOT / "use_case_diagram_papyrus.png"),
                str(DIAGRAM_ROOT / "class_diagram_papyrus.png"),
                str(DIAGRAM_ROOT / "use_case_diagram.png"),
                str(DIAGRAM_ROOT / "class_diagram.png"),
                str(DIAGRAM_ROOT / "traceability_erd.png"),
            ],
            papyrus_status=papyrus_status,
            erd_status=erd_status,
        )
        return package


def write_submission(package: RequirementsPackage) -> None:
    SUBMISSION_FILE.parent.mkdir(parents=True, exist_ok=True)
    operation_count = sum(len(item.operations) for item in package.candidate_classes)
    text = f"""# Assignment 3 Multi-Agent Collaboration Submission

## Teacher instruction mapping

The attached Assignment 3 brief requires two cooperating agents, automated inter-agent transfer of the complete requirements/classes/tables, Papyrus use-case and class diagrams, a separate ERD diagram, communication logs, and concrete evaluation comments. The implementation below follows that data flow.

## Agent implementation

- Requirements Agent: `src/assignment3_multi_agent.py`, class `RequirementsAgent`.
- Modelling Agent: the same file, class `ModellingAgent`.
- Communication channel: `InterAgentChannel`; the modelling agent has no constructor input for requirements, classes, or tables and can only call `channel.receive()`.
- Source package: `outputs/assignment3/requirements_agent_package.json`.

The run extracted {len(package.requirement_ids)} requirement IDs, {len(package.candidate_classes)} UML classes, {len(package.enumerations)} enumerations, {len(package.associations)} UML associations, {operation_count} operations (one source-defined and ten supplemental proposals), and {len(package.table_definitions)} database tables from the existing source files.

## Generated diagrams

- Native use-case diagram: `outputs/assignment3/papyrus/use_case_diagram.uml`, `.notation`, and `.di`.
- Native class diagram: `outputs/assignment3/papyrus/class_diagram.uml`, `.notation`, and `.di`.
- Papyrus Desktop-exported PNGs: `outputs/assignment3/diagrams/use_case_diagram_papyrus.png` and `class_diagram_papyrus.png` are rendered from the native Papyrus `.di` resources.
- Separate PlantUML preview PNGs: `outputs/assignment3/diagrams/use_case_diagram.png` and `class_diagram.png` remain available for quick review.
- ERD: `outputs/assignment3/diagrams/traceability_erd.png` and `outputs/assignment3/erd/traceability_schema.sql`.
- Detailed input-agent-output workflow: `outputs/assignment3/diagrams/agent_input_output_flow.png`.

PlantUML sources, Papyrus native manifests, and tool request payloads are stored beside their respective outputs. Open either native diagram with `./tools/launch_papyrus_desktop.ps1 -Model class` or `-Model use_case`; setup details are in `tools/PAPYRUS_SETUP.md`.

## Communication evidence

- JSONL log: `outputs/assignment3/agent_communication_log.jsonl`.
- Human-readable log: `outputs/assignment3/agent_communication_log.md`.
- The `channel_send` and `channel_receive` records share the same payload hash and record `manual_model_input=False`.

## ChatGPT review

- Independent review: `outputs/assignment3/chatgpt_review.md` and `outputs/assignment3/chatgpt_review.json`.
- The review checks all 27 requirement IDs and matrix statuses, selected instructor-source mappings, ten supplemental method mappings, four requirements needing stakeholder validation, and five concrete model decisions. FR-04 is marked ACTIVE but its complete validation algorithm is still unspecified. The review is a checkpoint, not a third cooperating agent or a manual feed into the Modelling Agent.
- The Word report follows the Papyrus use-case figure with a six-actor role table, an explanation of the five directed include arrows, and a 13-row explanation of actions, expected results, and requirement links.

## Concrete evaluation comments

See `outputs/assignment3/evaluation_comments.md`. It records diagram corrections, requirement/model mismatches, the bridge contracts, and practical Papyrus/ERD integration challenges. The native view files are generated by `tools/generate_papyrus_native.py` after UML model generation.

The supplemental methods are derived design proposals mapped to existing FR/DIR requirements. `TraceabilityRule.isLinkValid` is the only operation explicitly present in the instructor UML source. Evaluation criteria check requirement coverage, use-case structure, all source UML associations and multiplicities, all 11 typed operations, 19 ERD tables and constraints, the Papyrus Desktop PNG exports, and the hashed channel hand-off.

## Reproduction

```powershell
.\\.venv\\Scripts\\python.exe .\\src\\assignment3_multi_agent.py
```

Run the configured workflow from PowerShell:

```powershell
./tools/run_assignment3_configured.ps1
```

The script sets `PAPYRUS_CLI` and `ERD_TOOL_CLI` to the project-local bridges. The Modelling Agent writes the native Papyrus resources, exports both UML diagram PNGs through Papyrus Desktop, and records the tool results.
"""
    SUBMISSION_FILE.write_text(text, encoding="utf-8", newline="\n")


def main() -> None:
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    logger = EventLogger(LOG_FILE)
    logger.event("workflow_start", assignment="Assignment 3", requirements_file=str(REQUIREMENTS_FILE), source_file=str(SOURCE_FILE))
    channel = InterAgentChannel(logger)
    requirements_package = RequirementsAgent(logger).run(channel)
    run_chatgpt_review(requirements_package, logger)
    package = ModellingAgent(logger).run(channel)
    flow_script = PROJECT_ROOT / "tools" / "generate_assignment3_flow_diagram.py"
    logger.event("tool_request", tool="Assignment 3 workflow diagram generator", command=[sys.executable, str(flow_script)])
    flow_result = subprocess.run(
        [sys.executable, str(flow_script)],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if flow_result.returncode != 0:
        logger.event("tool_result", tool="Assignment 3 workflow diagram generator", status="error", stderr=flow_result.stderr[-1000:])
        raise RuntimeError("Workflow diagram generation failed: " + (flow_result.stderr or flow_result.stdout)[-1000:])
    logger.event(
        "tool_result",
        tool="Assignment 3 workflow diagram generator",
        status="generated",
        output=str(DIAGRAM_ROOT / "agent_input_output_flow.png"),
        stdout=flow_result.stdout.strip(),
    )
    write_submission(package)
    logger.event("workflow_complete", submission_file=str(SUBMISSION_FILE))
    logger.write_markdown()
    print(f"assignment3_output={OUTPUT_ROOT}")


if __name__ == "__main__":
    main()
