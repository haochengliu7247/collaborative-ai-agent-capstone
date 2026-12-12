"""Run the Requirements Engineering phase through local CrewAI and Ollama.

This program intentionally creates one agent, one task, and one sequential
crew.  It does not implement design, development, database, or testing work.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import time
import traceback
import warnings
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.request import urlopen


# Disable CrewAI tracing and OpenTelemetry before importing CrewAI. LLM
# inference is explicitly routed to the loopback Ollama endpoint below.
os.environ["CREWAI_TRACING_ENABLED"] = "false"
os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
os.environ["OTEL_SDK_DISABLED"] = "true"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

import crewai  # noqa: E402
from crewai import Agent, Crew, LLM, Process, Task  # noqa: E402


PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "inputs" / "instructor_source.md"
RUN_MODE = os.environ.get("REQUIREMENTS_RUN_MODE", "raw").strip().lower()
if RUN_MODE not in {"raw", "optimize"}:
    raise RuntimeError(
        "REQUIREMENTS_RUN_MODE must be 'raw' or 'optimize', "
        f"found {RUN_MODE!r}"
    )
if RUN_MODE == "optimize":
    OUTPUT_FILE = PROJECT_ROOT / "outputs" / "02_requirements_optimized_local.md"
    RUN_LOG_FILE = PROJECT_ROOT / "diagnostics" / "requirements_run_002_optimize.txt"
    CONSOLE_LOG_FILE = (
        PROJECT_ROOT / "diagnostics" / "requirements_run_002_optimize_console.txt"
    )
else:
    OUTPUT_FILE = PROJECT_ROOT / "outputs" / "01_requirements_raw.md"
    RUN_LOG_FILE = PROJECT_ROOT / "diagnostics" / "requirements_run_001.txt"
    CONSOLE_LOG_FILE = PROJECT_ROOT / "diagnostics" / "requirements_run_001_console.txt"
PREVIOUS_OUTPUT_FILE = PROJECT_ROOT / "outputs" / "01_requirements_raw.md"

MODEL = "qwen3:32b-q4_K_M"
MODEL_DIGEST = "030ee887880fc378860c2dd35101da424377520441ae4bfe7be6deff8ade7840"
BASE_URL = "http://localhost:11434/v1"
OLLAMA_API_ROOT = "http://localhost:11434"
DUMMY_API_KEY = "ollama"
OLLAMA_VERSION = "0.34.0"
CONTEXT_TOKENS = 8192
TEMPERATURE = 0
MAX_OUTPUT_TOKENS = 4096

CLOUD_CREDENTIAL_VARIABLES = (
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "GOOGLE_API_KEY",
    "GEMINI_API_KEY",
    "GROQ_API_KEY",
    "AZURE_OPENAI_API_KEY",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
)


TASK_INSTRUCTIONS = r"""You are performing Requirements Engineering for a
Traceability Management System for safety-critical systems.

Your source of truth is ONLY the instructor-provided UML model, database
schema, and framework description included below. This is a reverse-
engineering task. You are NOT designing a new product.

Infer only software functions implied by the existing classes, attributes,
associations, enumerations, database tables, primary keys, foreign keys, and
explicitly identified framework components. DO NOT invent unsupported
functionality. If a behavior is plausible but not actually supported by the
supplied material, label it exactly: REQUIRES STAKEHOLDER VALIDATION. If the
source is inconsistent or ambiguous, report the ambiguity. DO NOT silently
repair the source.

For important functions use this reasoning method:
Input Data -> Process / Function -> Output Data -> Formal Requirement.

For each major function identify Function ID, Function Name, Input Data,
Process / Behavior, Output Data, Source Basis, and Formal Requirement.

Functional requirement rules:
- Give each requirement a unique ID such as FR-01.
- Normally begin each requirement with "The system shall...".
- Make each requirement atomic whenever practical, testable, and specific.
- Avoid vague terms such as fast, efficient, robust, user-friendly,
  appropriate, and easy.
- Do not invent email notifications, login/authentication, role-based
  authorization, cloud integration, REST APIs, blockchain, machine learning
  features, arbitrary performance numbers, or arbitrary availability
  percentages unless explicitly supported by the instructor source.

Produce one formal Markdown document with all ten sections below:

1. System Purpose
2. System Boundary
3. Actors — identify only actors supported by the source model.
4. Input-Process-Output Function Analysis — use a table with Function ID,
   Function Name, Input Data, Process, Output Data, and Source Basis. For each
   function, also give its Formal Requirement in this section or map it
   unambiguously to the corresponding FR.
5. Functional Requirements — for every requirement provide Requirement ID,
   Requirement Statement, Source Basis, and Confidence. Confidence must be
   exactly HIGH, MEDIUM, or REQUIRES STAKEHOLDER VALIDATION.
6. Data / Integrity Requirements — include only requirements that genuinely
   follow from PK, FK, UNIQUE, NOT NULL, enumerations, or structural
   relationships. Give each one a unique ID and include statement, source
   basis, and confidence.
7. Non-Functional Requirements — be conservative and give any derived NFR a
   unique ID, source basis, and confidence. Do not invent numerical NFRs. If
   performance, availability, security, scalability, or usability targets
   cannot be established from the supplied artifacts, explicitly say so.
8. Assumptions — clearly separate assumptions from confirmed requirements.
9. Ambiguities / Model Issues — identify important ambiguities or
   inconsistencies without repairing them. Check, based on evidence rather
   than presumption: enum categories without matching subtype classes/tables;
   duplicated attributes through inheritance/subtypes; insufficient semantics
   for TraceabilityRule.isLinkValid(); unclear source/target artifact-type
   semantics; and high-level Visualization or Reporting functions without
   detailed behavior.
10. Requirements Traceability Matrix — use columns Requirement ID,
    Requirement Summary, UML Source, Database Source, and Confidence.

Use compact language so every required section is completed within the fixed
8192-token context. Do not use tools, external knowledge, or another agent.
Return only the formal Markdown requirements document. /no_think
"""


OPTIMIZATION_TASK_INSTRUCTIONS = r"""You are performing a second Requirements
Engineering pass for a Traceability Management System for safety-critical
systems. The instructor source below is authoritative and the previous formal
requirements are the draft to improve. Preserve every source-supported draft
capability, make each statement atomic and testable, and add source-supported
capabilities that the draft omitted. Do not invent authentication,
authorization, cloud services, external integrations, performance numbers, or
other unsupported behavior. Do not silently repair an ambiguous UML/database
detail. Mark derived or unresolved items exactly REQUIRES STAKEHOLDER VALIDATION
and explain them in the assumptions or ambiguities section.

The following acceptance checklist is mandatory. The output is rejected if any
item is absent, even if the response must use compact one-line table rows:

1. Use exactly these ten sections: System Purpose; System Boundary; Actors;
Input-Process-Output Function Analysis; Optimized Functional Requirements;
Optimized Data / Integrity Requirements; Optimized Non-Functional Requirements;
Assumptions and Validation Items; Ambiguities / Model Issues; Requirements
Traceability Matrix.
2. The functional table must contain FR-01 through FR-13. Retain FR-01 through
FR-10 from the draft and add/retain these source-supported capabilities:
FR-11 graphical visualization of artifacts and links; FR-12 stakeholder records
with stakeholder_id, name, title, role, affiliation, and contact_id; and FR-13
subtype records containing all six source subtype groups: RequirementArtifact
priority, ModelArtifact modelingTool, CodeArtifact language, TestArtifact
testType, HardwareArtifact name and partNumber, and DocumentArtifact fileFormat.
FR-10 reporting may be marked REQUIRES STAKEHOLDER VALIDATION because its exact
format is unspecified, and FR-11 may carry the same status for UI details.
3. FR-02 must explicitly include version_id, artifact_id, change_comment,
ts_created_at, and created_by_stakeholder_id. FR-03 must include link_id,
source_artifact_id, target_artifact_id, link_kind_id, and trace_status_id.
FR-04 must describe calling isLinkValid(source: Artifact, target: Artifact)
and returning a Boolean for a proposed link. FR-07 must describe storing a
traceability_rule plus its permitted-link-kind and allowed-artifact-type
junction rows; do not duplicate FR-04 and FR-07.
4. FR-05 must explicitly include evidence_id, trace_link_id, rationale, notes,
ts_recorded_at, and created_by_stakeholder_id. FR-06 must identify the
req_stakeholder_junction relationship and its two IDs.
5. The integrity table must contain DIR-01 through DIR-10. DIR-06 must state
that artifact_version.ts_created_at references structured_timestamp.ts_id and
created_by_stakeholder_id references stakeholder, in addition to artifact_id.
DIR-07 must state the equivalent ts_recorded_at, trace_link_id, and creator
references for trace_evidence. DIR-09 must cover the primary-key/foreign-key
relationship for all six subtype tables. DIR-10 must cover the required
structured_timestamp fields (year, month, day, hour, minute) and their source
constraints without inventing extra constraints.
6. Actors must identify Systems Engineer as the supported human actor. Put TMS,
visualization, and reporting under system components or outputs; do not list
them as human actors.
7. The traceability matrix must include every FR, DIR, and NFR row and use the
columns Requirement ID, Requirement Summary, UML Source, Database Source, and
Status. Return only the Markdown document; never wrap it in a code fence.

Use concise wording so all mandatory rows fit the fixed 8192-token context. /no_think
"""


class Tee(io.TextIOBase):
    """Mirror console output to a UTF-8 diagnostic file."""

    def __init__(self, terminal: io.TextIOBase, log_file: io.TextIOBase) -> None:
        self.terminal = terminal
        self.log_file = log_file

    @property
    def encoding(self) -> str:
        return "utf-8"

    def write(self, data: str) -> int:
        self.terminal.write(data)
        self.log_file.write(data)
        self.log_file.flush()
        return len(data)

    def flush(self) -> None:
        self.terminal.flush()
        self.log_file.flush()

    def isatty(self) -> bool:
        return self.terminal.isatty()


def get_json(path: str, timeout: int = 20) -> dict[str, Any]:
    with urlopen(f"{OLLAMA_API_ROOT}{path}", timeout=timeout) as response:
        return json.load(response)


def assert_local_endpoint() -> None:
    parsed = urlparse(BASE_URL)
    if parsed.scheme != "http" or parsed.hostname not in {
        "localhost",
        "127.0.0.1",
        "::1",
    }:
        raise RuntimeError(f"Refusing non-loopback LLM endpoint: {BASE_URL}")
    if parsed.port != 11434 or parsed.path.rstrip("/") != "/v1":
        raise RuntimeError(f"Unexpected Ollama endpoint: {BASE_URL}")


def assert_no_cloud_credentials() -> None:
    present = [name for name in CLOUD_CREDENTIAL_VARIABLES if os.environ.get(name)]
    if present:
        raise RuntimeError(
            "Cloud credential environment variables are present; refusing to run: "
            + ", ".join(present)
        )


def assert_exact_local_model_installed() -> None:
    version = get_json("/api/version").get("version")
    if version != OLLAMA_VERSION:
        raise RuntimeError(f"Expected Ollama {OLLAMA_VERSION}, found {version!r}")

    models = get_json("/api/tags").get("models", [])
    target = next((item for item in models if item.get("name") == MODEL), None)
    if target is None:
        raise RuntimeError(f"Exact local model {MODEL!r} is not installed")
    if target.get("digest") != MODEL_DIGEST:
        raise RuntimeError(
            f"Digest mismatch for {MODEL}: expected {MODEL_DIGEST}, "
            f"found {target.get('digest')}"
        )


def assert_ollama_process_state() -> dict[str, Any]:
    models = get_json("/api/ps").get("models", [])
    target = next((item for item in models if item.get("name") == MODEL), None)
    if target is None:
        raise RuntimeError(f"Ollama does not report {MODEL!r} as loaded")
    if target.get("digest") != MODEL_DIGEST:
        raise RuntimeError(f"Unexpected loaded-model digest: {target.get('digest')}")
    if target.get("context_length") != CONTEXT_TOKENS:
        raise RuntimeError(
            f"Expected loaded context {CONTEXT_TOKENS}, found "
            f"{target.get('context_length')}. Restart Ollama with "
            f"OLLAMA_CONTEXT_LENGTH={CONTEXT_TOKENS}."
        )
    if target.get("size_vram") != target.get("size"):
        raise RuntimeError(
            "Ollama reports partial CPU offload instead of a 100% GPU-loaded model"
        )
    return target


def gpu_snapshot() -> str:
    command = [
        "nvidia-smi",
        "--query-gpu=name,memory.total,memory.used,memory.free,driver_version,utilization.gpu",
        "--format=csv,noheader,nounits",
    ]
    completed = subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return completed.stdout.strip()


def write_raw_output(raw: str) -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    prefix = (
        "Generated by:\n"
        "CrewAI Requirements Agent\n\n"
        "CrewAI:\n"
        "1.15.21\n\n"
        "Ollama:\n"
        "0.34.0\n\n"
        "Model:\n"
        "qwen3:32b-q4_K_M\n\n"
        "Model Digest:\n"
        f"{MODEL_DIGEST}\n\n"
        "Context:\n"
        "8192\n\n"
        "--- BEGIN RAW AI AGENT OUTPUT ---\n\n"
    )
    suffix = "\n\n--- END RAW AI AGENT OUTPUT ---\n"
    OUTPUT_FILE.write_text(prefix + raw + suffix, encoding="utf-8", newline="\n")


def extract_previous_requirement_sections() -> str:
    """Return only the previous formal requirement sections for optimization."""

    contents = PREVIOUS_OUTPUT_FILE.read_text(encoding="utf-8")
    begin_marker = "--- BEGIN RAW AI AGENT OUTPUT ---\n\n"
    end_marker = "\n\n--- END RAW AI AGENT OUTPUT ---"
    if begin_marker not in contents or end_marker not in contents:
        raise RuntimeError(
            f"Previous raw requirement boundaries are missing in {PREVIOUS_OUTPUT_FILE}"
        )
    raw = contents.split(begin_marker, 1)[1].split(end_marker, 1)[0]
    sections = []
    headings = (
        ("## 5. Functional Requirements", "## 6. Data / Integrity Requirements"),
        ("## 6. Data / Integrity Requirements", "## 7. Non-Functional Requirements"),
        ("## 7. Non-Functional Requirements", "## 8. Assumptions"),
    )
    for start_heading, end_heading in headings:
        start = raw.index(start_heading)
        end = raw.index(end_heading, start + len(start_heading))
        sections.append(raw[start:end].strip())
    return "\n\n".join(sections)


def write_run_log(
    *,
    started_at: datetime,
    elapsed_seconds: float,
    status: str,
    gpu_before: str,
    gpu_after: str,
    process_state: dict[str, Any] | None,
    captured_warnings: list[str],
    error_text: str | None,
) -> None:
    fully_gpu = (
        process_state is not None
        and process_state.get("size") == process_state.get("size_vram")
    )
    warnings_text = "None" if not captured_warnings else " | ".join(captured_warnings)
    error_value = "None" if error_text is None else error_text
    lines = [
        f"Date/time: {started_at.astimezone().isoformat(timespec='seconds')}",
        f"Python version: {sys.version.split()[0]}",
        f"CrewAI version: {crewai.__version__}",
        f"Ollama version: {OLLAMA_VERSION}",
        f"Model: {MODEL}",
        f"Model digest: {MODEL_DIGEST}",
        f"Context: {CONTEXT_TOKENS}",
        f"Temperature: {TEMPERATURE}",
        "Execution: one agent, one task, Process.sequential",
        "Parallel agents/requests: disabled (Ollama OLLAMA_NUM_PARALLEL=1)",
        f"Configured base URL: {BASE_URL}",
        "API key: dummy literal 'ollama'; no real provider key",
        "Cloud credentials in process: none",
        "CrewAI tracing/telemetry: disabled",
        "Ollama cloud capability: disabled at server start with OLLAMA_NO_CLOUD=1",
        f"GPU before: {gpu_before}",
        f"GPU after: {gpu_after}",
        f"Loaded model size bytes: {process_state.get('size') if process_state else 'unavailable'}",
        f"Loaded model VRAM bytes: {process_state.get('size_vram') if process_state else 'unavailable'}",
        f"Model was 100% GPU: {'Yes' if fully_gpu else 'No or unavailable'}",
        f"Input source file: {INPUT_FILE}",
        f"Output file: {OUTPUT_FILE}",
        f"Verbose console log: {CONSOLE_LOG_FILE}",
        f"Execution status: {status}",
        f"Approximate execution time: {elapsed_seconds:.3f} seconds",
        f"Warnings: {warnings_text}",
        f"Errors: {error_value}",
    ]
    RUN_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    RUN_LOG_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    started_at = datetime.now().astimezone()
    started_clock = time.perf_counter()
    status = "FAILED"
    error_text: str | None = None
    captured_warning_texts: list[str] = []
    process_state: dict[str, Any] | None = None
    gpu_before = "unavailable"
    gpu_after = "unavailable"

    CONSOLE_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with CONSOLE_LOG_FILE.open("w", encoding="utf-8", newline="\n") as console_file:
        original_stdout = sys.stdout
        original_stderr = sys.stderr
        sys.stdout = Tee(original_stdout, console_file)
        sys.stderr = Tee(original_stderr, console_file)
        try:
            with warnings.catch_warnings(record=True) as warning_records:
                warnings.simplefilter("always")

                assert_local_endpoint()
                assert_no_cloud_credentials()
                if not INPUT_FILE.is_file():
                    raise FileNotFoundError(f"Missing instructor source: {INPUT_FILE}")
                if crewai.__version__ != "1.15.21":
                    raise RuntimeError(
                        f"Expected CrewAI 1.15.21, found {crewai.__version__}"
                    )
                assert_exact_local_model_installed()
                process_state = assert_ollama_process_state()
                gpu_before = gpu_snapshot()

                instructor_source = INPUT_FILE.read_text(encoding="utf-8")
                if RUN_MODE == "optimize":
                    previous_requirements = extract_previous_requirement_sections()
                    task_description = (
                        OPTIMIZATION_TASK_INSTRUCTIONS
                        + "\n\n--- BEGIN INSTRUCTOR SOURCE ---\n\n"
                        + instructor_source
                        + "\n\n--- END INSTRUCTOR SOURCE ---\n\n"
                        + "--- BEGIN PREVIOUS FORMAL REQUIREMENTS ---\n\n"
                        + previous_requirements
                        + "\n\n--- END PREVIOUS FORMAL REQUIREMENTS ---\n"
                    )
                else:
                    task_description = (
                        TASK_INSTRUCTIONS
                        + "\n\n--- BEGIN INSTRUCTOR SOURCE ---\n\n"
                        + instructor_source
                        + "\n\n--- END INSTRUCTOR SOURCE ---\n"
                    )

                local_llm = LLM(
                    model=MODEL,
                    custom_openai=True,
                    base_url=BASE_URL,
                    api_key=DUMMY_API_KEY,
                    temperature=TEMPERATURE,
                    max_tokens=MAX_OUTPUT_TOKENS,
                    timeout=1800,
                )

                agent_goal = (
                    "Optimize the previous formal requirements against the "
                    "instructor source while preserving source-supported intent."
                    if RUN_MODE == "optimize"
                    else
                    "Reverse-engineer formal, testable software requirements "
                    "from the instructor-provided UML model and relational "
                    "database schema."
                )
                requirements_agent = Agent(
                    role="Senior Software Requirements Engineer",
                    goal=agent_goal,
                    backstory=(
                        "You are a senior requirements engineer specializing in "
                        "traceability systems and safety-critical software. You "
                        "derive requirements from existing engineering artifacts. "
                        "You must distinguish evidence-supported requirements from "
                        "assumptions and must not invent product features."
                    ),
                    llm=local_llm,
                    verbose=True,
                    allow_delegation=False,
                    max_iter=1,
                    respect_context_window=False,
                )

                requirements_task = Task(
                    description=task_description,
                    expected_output=(
                        "A complete formal Markdown requirements document containing "
                        "all ten requested sections, optimized uniquely identified "
                        "and source-backed requirements, explicit validation items, "
                        "ambiguities, and a requirements traceability matrix."
                        if RUN_MODE == "optimize"
                        else
                        "A complete formal Markdown requirements document containing "
                        "all ten requested sections, uniquely identified and sourced "
                        "requirements, conservative confidence labels, explicit "
                        "ambiguities, and a requirements traceability matrix."
                    ),
                    agent=requirements_agent,
                )

                crew = Crew(
                    agents=[requirements_agent],
                    tasks=[requirements_task],
                    process=Process.sequential,
                    verbose=True,
                    share_crew=False,
                    tracing=False,
                    planning=False,
                    cache=False,
                )

                print("REQUIREMENTS_RUN_CONFIG_BEGIN")
                print(f"python={sys.version.split()[0]}")
                print(f"crewai={crewai.__version__}")
                print(f"ollama={OLLAMA_VERSION}")
                print(f"model={MODEL}")
                print(f"digest={MODEL_DIGEST}")
                print(f"base_url={BASE_URL}")
                print("api_key_kind=dummy-local-value")
                print(f"temperature={TEMPERATURE}")
                print(f"context={CONTEXT_TOKENS}")
                print(f"run_mode={RUN_MODE}")
                print("context_enforcement=OLLAMA_CONTEXT_LENGTH=8192")
                print("ollama_cloud=disabled (OLLAMA_NO_CLOUD=1)")
                print("process=sequential")
                print("agents=1 tasks=1 parallel_requests=disabled")
                print(f"input_file={INPUT_FILE}")
                if RUN_MODE == "optimize":
                    print(f"previous_requirements_file={PREVIOUS_OUTPUT_FILE}")
                print(f"output_file={OUTPUT_FILE}")
                print(
                    "llm_implementation="
                    f"{type(local_llm).__module__}.{type(local_llm).__name__}"
                )
                print(f"llm_provider={local_llm.provider}")
                print(f"llm_custom_openai={getattr(local_llm, 'custom_openai', None)}")
                print("REQUIREMENTS_RUN_CONFIG_END")

                result = crew.kickoff()
                raw = result.raw
                if not isinstance(raw, str) or not raw:
                    raise RuntimeError("CrewAI returned no non-empty raw task output")

                # Preserve result.raw exactly. Metadata and boundary markers are
                # added only outside the raw block.
                write_raw_output(raw)
                process_state = assert_ollama_process_state()
                gpu_after = gpu_snapshot()
                status = "SUCCESS"

                print("RAW_OUTPUT_SAVED")
                print(f"raw_characters={len(raw)}")
                print(f"output_file={OUTPUT_FILE}")

                captured_warning_texts = [
                    f"{record.category.__name__}: {record.message}"
                    for record in warning_records
                ]
        except BaseException as exc:
            error_text = f"{type(exc).__name__}: {exc}"
            traceback.print_exc()
            raise
        finally:
            try:
                if gpu_after == "unavailable":
                    gpu_after = gpu_snapshot()
            except Exception as exc:
                gpu_after = f"unavailable ({type(exc).__name__}: {exc})"
            elapsed_seconds = time.perf_counter() - started_clock
            write_run_log(
                started_at=started_at,
                elapsed_seconds=elapsed_seconds,
                status=status,
                gpu_before=gpu_before,
                gpu_after=gpu_after,
                process_state=process_state,
                captured_warnings=captured_warning_texts,
                error_text=error_text,
            )
            sys.stdout = original_stdout
            sys.stderr = original_stderr


if __name__ == "__main__":
    main()
