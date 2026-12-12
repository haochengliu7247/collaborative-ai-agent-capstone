# TraceLab — runnable local interface

## Start

Double-click `crewai_traceability_project/Start_TraceLab.cmd`, or run:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\start_traceability_ui.ps1
```

Open **http://127.0.0.1:5055**. On first use, choose an operator username and a
12–128-character password. The operator account is not a business Stakeholder.
The application binds only to loopback. The launcher does not kill occupied
ports, restart SQL Server, launch an LLM, or alter the original CrewAI environment.
Its separate `.venv_web` contains the packages pinned in `web_requirements.txt`.

SQL settings are loaded from the existing `generated_application/.env`, with
process environment taking precedence. This machine uses `localhost\SQLEXPRESS`,
database `TraceabilityManagement`, and ODBC Driver 17. There is no SQLite/demo
fallback. Startup idempotently loads the original 8 artifact types, 7 link kinds
and 4 statuses. It creates no new business tables and never recreates the schema.

## Screens and class ownership

| Screen | Source contract | Existing class behavior / persistence |
|---|---|---|
| Artifact registry | FR-01, 08, 09, 13 / UC-001, 012 | ArtifactService; Artifact and six subtype classes. Base + subtype insert is atomic. |
| Version history | FR-02 / UC-004, 010 | VersionService; Artifact.addVersion, Version.recordChange, StructuredTimestamp; history joins existing tables. |
| Stakeholders / ownership | FR-06, 12 / UC-002 | StakeholderService; Stakeholder.assignToRequirement. |
| Rules / eligibility | FR-07, 04 / UC-003, 009, 008 | TraceabilityRuleService; CL-007 permission sets. Eligibility uses the same domain rule as stored-link validation. |
| Directed links | FR-03, 04 / UC-007, 008 | TraceLinkService; hydrated TraceabilityLink.validate calls TraceabilityRule.isLinkValid, with a real kind/type catalog lookup. |
| Evidence | FR-05 / UC-006 | TraceEvidenceService; TraceEvidence.capture and timestamp validation. |
| Relationship graph | FR-11 / UC-011 | SVG nodes, labeled arrows, search, pan, zoom, neighborhood and node inspector; live artifact/link records. |
| Reports | FR-10 / UC-013 | ReportService; source/target IDs and names, kind/status, rationale/notes, CSV export. |
| Database explorer | TB-001–019 | Read-only allowlisted queries over the original 19 tables, columns and FK relationships. |
| Agent pipeline | Requirements → Modeling → Design → Coding | Input–agent–output view distinguishing historical LLM output from the later runnable engineering revision. |
| Account / login | Supporting implementation choice | Hashed local password, signed session, CSRF, rate limit; no extra modeled SQL table. |

All web mutations pass through `ConsoleService`, then existing application/domain
owners and the `ConsoleRepository` adapter. The adapter inherits parameterized
SQL handlers, adds read models, fixes rule hydration and includes full report
fields. Existing historical files and thesis evidence are not rewritten.

## Intentional decisions

- All new links start PROPOSED; only rule validation sets VALID/BROKEN.
- Validating a stored link persists the result. Checking an unrecorded pair is
  read-only. Self-links are rejected. OBSOLETE is a terminal state.
- The same allowed type set is used for both endpoints, matching the modeled
  junction tables; no new directional business rule is introduced.
- Hardware subtype names come from the existing base artifact. Subtypes must
  match the catalog type and cannot be attached more than once through the UI.
- SIMULATION_OUTPUT and INTERFACE_DEFINITION use the base artifact only because
  the original class model supplies no matching subclass/table.
- Structured timestamps reject invalid calendar dates and years outside
  1000–9999. UI date/time is workstation-local with minute precision.
- The original SQL schema allows only one NULL in the unique contact column.
  The UI therefore requires a unique nonempty contact identifier for each person.
- No destructive record deletion is exposed; versions and evidence remain auditable.
- SQL schema errors are surfaced as user feedback; failed writes roll back.
- Text is escaped, SQL values parameterized, credentials never returned, and CSV
  formula-like values escaped. No external fonts/CDNs or cloud calls are used.

## Verify

From the project root:

```powershell
& .\.venv_web\Scripts\python.exe -m pytest .\outputs\assignment5_coding\generated_application\tests -q
$env:TMS_RUN_SQL_TESTS='1'
& .\.venv_web\Scripts\python.exe -m pytest .\outputs\assignment5_coding\generated_application\tests\test_web_sql.py -v
```

SQL integration tests use the actual SQL Server schema and a rollback-only
transaction per test. They do not fake a database or leave their test rows behind.
Browser demonstration records, if present, are separately labeled `UI-DEMO-*`.
Server logs are under `generated_application/.runtime/`. Login hashes/signing key
are also kept there and must not be submitted or published.

## Boundaries

This is a local capstone application, not a public production deployment.
Single-operator login is implemented; enterprise RBAC, multi-tenancy, load testing,
and safety certification are not claimed. Existing 70-page thesis measurements
describe the earlier audited snapshot, not this new UI revision; do not relabel
the earlier 7-test/69.59% result as the new interface's acceptance result.

Framework reference: [Flask / Waitress on Windows](https://flask.palletsprojects.com/en/stable/deploying/waitress/).
