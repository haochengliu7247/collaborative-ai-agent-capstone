# Runnable web interface — implementation and acceptance record

Date: 4 November 2026 (Asia/Shanghai).

## Delivered application

- Live user URL: **http://127.0.0.1:5055**.
- Launcher: `crewai_traceability_project/Start_TraceLab.cmd`.
- Server: Flask 3.1.2 + Waitress 3.0.2, loopback only, separate `.venv_web`.
- Database: the existing `TraceabilityManagement` SQL Server database; unchanged
  19-table business schema. No SQLite fallback, schema rebuild, cloud API, or LLM
  inference is used by the browser interface.
- First visit: the user creates their own local operator username/password.
  The temporary browser QA login is separate and is not the user's account.
- Pages: overview; artifacts; version history; trace links; stakeholders and
  ownership; validation rules; evidence; interactive relationship graph; reports;
  19-table database explorer; input–agent–output pipeline; account/settings.

## Automated acceptance

Command from project root:

```powershell
$env:TMS_RUN_SQL_TESTS='1'
& .\.venv_web\Scripts\python.exe -m pytest .\outputs\assignment5_coding\generated_application\tests -q --junitxml=outputs/assignment5_coding/web_test_results.xml
```

**37 passed**, including the existing 7 tests and 30 new parameterized test cases.
Six new integration tests run against real SQL Server. Their fixture wraps each
test in a rollback-only connection and rolls back failed requests to savepoints.
No `UITEST-*` rows are intentionally retained.

One existing pytest collection warning remains: the domain class `TestArtifact`
has a generated constructor and is not itself a test case. This warning does not
represent a failed test. Branch/statement coverage of this new revision was not
measured; the earlier thesis's 69.59% snapshot is not reused as a new UI result.

| Area | Executed checks |
|---|---|
| Authentication | First setup; hashed password; valid/invalid login; logout; eight-attempt rate limit; password rotation revokes other session. |
| Request security | Missing CSRF causes 403 without repository write; non-loopback requests rejected; untrusted Host rejected; security headers; malformed JSON/unknown operation rejected. |
| Domain input | Invalid IDs, oversized fields, self-link creation, empty permission sets, Boolean-as-integer, missing comments, impossible dates and invalid years rejected. |
| Atomic artifacts | Existing ArtifactService + modeled subtype produce records; six subtypes and two base-only types persist; duplicate and mismatched subtype fail without leaving partial artifacts. |
| Version integrity | Version/history retrieval succeeds; missing creator fails and rolls back both version and newly inserted timestamp. |
| Validation | Hydrated domain classes invoke TraceabilityRule.isLinkValid; permitted pair succeeds; self-pair and forbidden kind fail; stored result becomes VALID; obsolete link cannot be revalidated. |
| Evidence/report | Rationale/notes and source/target names persist and appear in JSON/CSV; spreadsheet formula-like values escaped. |
| Schema | All 19 table schema endpoints return definitions; arbitrary table/SQL targets rejected. |

## Browser acceptance actually performed

The in-app browser used a temporary local QA instance on port 5056, with the same
SQL database and the same application source. Its temporary operator account is
separate from the permanent user instance on 5055.

1. Logged into the QA instance and observed a connected, initially empty dashboard.
2. Created `UI-DEMO-ENG` through the stakeholder form; verified it in the list.
3. Created `UI-DEMO-REQ` with RequirementArtifact.priority and `UI-DEMO-CODE`
   with CodeArtifact.language; verified each saved record.
4. Created `UI-DEMO-RULE` using kind/type checkboxes; verified saved permissions.
5. Created `UI-DEMO-L1` from code to requirement as PROPOSED; ran validation and
   observed VALID plus the concrete class-method call path in the result dialog.
6. Recorded `UI-DEMO-V1` and verified comment, creator and structured timestamp.
7. Recorded `UI-DEMO-E1` and verified rationale and additional notes.
8. Assigned the demonstration engineer to the requirement and verified the row.
9. Opened the report and downloaded `traceability-report.csv` through the export
   button; saved a copy as `ui_evidence/browser-export.csv`.
10. Explored the arrow graph, selected the code node, enabled neighborhood-only
    filtering and used zoom. Re-routed edges to avoid running through node boxes.
11. Opened the 19-table explorer and inspected traceability_link columns, four
    outgoing foreign keys and stored link rows.
12. Opened the required input–agent–output view and reviewed its mappings.
13. Ran a read-only self-pair eligibility check: result BROKEN / validation
    rejected, with the explicit statement that no stored records changed.

No browser warning/error messages were observed in the QA tab's console after
these actions. Screenshots under `ui_evidence/` preserve overview, artifacts,
relationship graph, input–agent–output, and rejected validation states.

## Demonstration records and provenance

The application was initially connected to an empty schema. Startup added only
the original catalog values (8 artifact types, 7 link kinds, 4 statuses). Browser
actions created the labeled demo records listed above. A separate idempotent
`tools/create_ui_demo.py` added four more demo artifact types and six more links
through the same application services. It does not replace existing records.

The resulting demonstration set contains **6 artifacts, 7 directed links,
1 stakeholder, 1 version, 1 evidence record, 1 ownership association and 1 rule**.
These are new UI demonstration data, not historical model outputs, earlier
course experiments, peer-submission evidence, or safety certification.

## Code ownership and important fixes

- `webapp/service.py`: typed input validation and orchestration into existing
  ArtifactService, StakeholderService, VersionService, TraceEvidenceService,
  TraceLinkService and TraceabilityRuleService entry points.
- `webapp/repository.py`: existing SQL repository extension, atomic typed
  creation, domain hydration for validation, modeled lifecycle checks, complete
  report projections, read-only history/schema queries.
- `application/services.py`: completes HistoryQueryService.getArtifactHistory.
- `domain/structured_timestamp.py`: aligns the domain year range to 1000–9999.
- `webapp/app.py`: routes, one-time operator setup, session/CSRF/rate limiting,
  safe error responses and CSV export. Local credentials are never returned.
- `webapp/static/app.js` and `app.css`: offline responsive UI and SVG arrow graph.
- `run_web.py` and `tools/start_traceability_ui.ps1`: reliable local startup.

These changes are a new engineering revision. The existing thesis and archived
agent outputs were not silently rewritten. In particular, historical LLM pending
acknowledgements and earlier code-audit findings retain their original meaning.

## Remaining deployment boundaries

The delivered interface is runnable and tested locally, not certified for
public production operation. Enterprise RBAC, multiple operator accounts,
load/concurrency benchmarks and safety certification are not claimed. Login is
a supporting local implementation construct, not a new modeled business table.
