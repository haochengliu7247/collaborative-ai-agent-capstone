"""Independent ERD command bridge for Assignment 3.

The bridge checks the generated DDL and renders its sibling PlantUML entity
source with a separate, reproducible PlantUML runtime. It is intentionally a
separate command from the Papyrus bridge so the ERD path can be inspected and
replaced independently.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


BRIDGE_ROOT = Path(__file__).resolve().parent
BUNDLED_JAVA = BRIDGE_ROOT / "portable" / "jdk17" / "bin" / "java.exe"
JAVA = BUNDLED_JAVA if BUNDLED_JAVA.is_file() else Path(shutil.which("java") or "java")
PLANTUML = BRIDGE_ROOT / "portable" / "plantuml.jar"


def fail(message: str) -> "NoReturn":
    print(json.dumps({"status": "error", "message": message}, ensure_ascii=False))
    raise SystemExit(2)


def render(source: Path, output: Path) -> None:
    generated = source.with_suffix(".png")
    completed = subprocess.run(
        [str(JAVA), "-jar", str(PLANTUML), "-tpng", str(source)],
        cwd=str(source.parent),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if completed.returncode != 0 or not generated.is_file():
        fail((completed.stderr or completed.stdout or "ERD rendering failed").strip())
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(generated, output)
    generated.unlink(missing_ok=True)


def main() -> None:
    if len(sys.argv) not in (3, 4):
        fail("usage: erd_cli_bridge.py SCHEMA_SQL OUTPUT_PNG [PLANTUML_SOURCE]")
    sql_path = Path(sys.argv[1]).resolve()
    output_path = Path(sys.argv[2]).resolve()
    puml_path = Path(sys.argv[3]).resolve() if len(sys.argv) == 4 else sql_path.with_name("traceability_erd.puml")
    if not sql_path.is_file():
        fail(f"SQL schema not found: {sql_path}")
    if not puml_path.is_file():
        fail(f"ERD source not found beside SQL schema: {puml_path}")
    sql = sql_path.read_text(encoding="utf-8")
    table_count = len(re.findall(r"(?im)^CREATE\s+TABLE\s+", sql))
    if table_count == 0:
        fail("SQL schema contains no CREATE TABLE statements")
    if not JAVA.is_file() or not PLANTUML.is_file():
        fail("Java or PlantUML is missing. Install Java 17 and add java to PATH.")
    render(puml_path, output_path)
    manifest = sql_path.with_name(sql_path.stem + "_bridge_result.json")
    manifest.write_text(
        json.dumps(
            {
                "bridge": "independent-erd-plantuml",
                "schema_sql": str(sql_path),
                "plantuml_source": str(puml_path),
                "output_png": str(output_path),
                "create_table_count": table_count,
                "renderer": "PlantUML entity renderer 1.2026.8",
                "status": "validated_and_rendered",
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"status": "ok", "table_count": table_count, "output_png": str(output_path)}))


if __name__ == "__main__":
    main()
