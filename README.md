# Collaborative AI Agent for Software Development: Coding & Testing

**CPS 5995 Capstone · Group No. 3 · Wenzhou-Kean University**  
**Advisor:** Dr. Nasser Mustafa

| Group | Member | Student ID |
| --- | --- | --- |
| 3 | LIU HAOCHENG | 1356495 |
| 3 | LU YINGJIE | 1129494 |

This project studies how AI agents hand off requirements, models and design to a Coding Agent, and how engineers check the implementation. **TraceLab** is the runnable case study. It registers artifacts, records versions and evidence, validates directed trace links and exports a traceability report.

## Final submission

| Deliverable | File |
| --- | --- |
| Thesis | [PDF](deliverables/Thesis.pdf) · [LaTeX source](thesis/main.tex) |
| A1 poster | [PDF](deliverables/Poster_A1.pdf) · [Editable PowerPoint](deliverables/Poster_A1.pptx) |
| Six-slide presentation | [PowerPoint](deliverables/Presentation.pptx) · [PDF](deliverables/Presentation.pdf) |
| 10-minute demonstration | [MP4 download](deliverables/Demo.mp4?raw=true) · [Time-coded English narration](deliverables/Demo_Narration.txt) · [Subtitles](deliverables/Demo.srt) |

The video opens with the title, authors, advisor and group for one minute. After the outline, it shows the saved prompts, agent outputs, corrections and the TraceLab example.

The [reproduction guide](reproduction/README.md) links the editable sources, saved browser frames, narration script and local video build.

The editable [coursework reports](deliverables/stage-reports) cover requirements, modelling, design and coding. The [browser acceptance record](outputs/assignment5_coding/WEB_UI_ACCEPTANCE.md) documents the checks performed on the running application.

## AI agent generation process

| Stage | Input | Process | Output |
| --- | --- | --- | --- |
| Requirements | [Model and database specification](inputs/instructor_source.md) | The Requirements Agent drafts source-linked requirements. Review and optimization refine the inventory from 22 to 25 to 27 IDs. | [Draft](outputs/01_requirements_raw.md) · [Review](human_review/requirements_review_completed.md) · [Optimized baseline](outputs/02_requirements_optimized.md) |
| Modelling | Reviewed requirements and model data | A structured inter-agent handoff supplies the modelling tools. Papyrus produces the use-case and class models. An independent adapter renders the ERD. | [Handoff log](outputs/assignment3/agent_communication_log.md) · [Editable models](outputs/assignment3/papyrus) · [Diagrams](outputs/assignment3/diagrams) |
| Design | Requirements and model files | The Design Agent develops the architecture, use-case flows and class responsibilities. | [Input manifest](outputs/assignment4_design/design_agent_input_manifest.json) · [Design output](outputs/assignment4_design/design_agent_output.md) |
| Coding | Source IDs and selected design text | CrewAI runs the Coding Agent with local Qwen2.5-Coder and passes its manifest to the SQL Server Agent. | [Coding prompt](outputs/assignment5_coding/design_agent_to_coding_agent_input.md) · [Generated manifest](outputs/assignment5_coding/local_coding_agent_manifest.md) · [SQL acknowledgement](outputs/assignment5_coding/local_sqlserver_agent_acknowledgement.md) |
| Build and verification | Agent plan, source requirements and reviewed design | A scripted build writes initial files. Engineers revise class ownership and check the finished application. | [Python application](outputs/assignment5_coding/generated_application) · [SQL schema](outputs/assignment5_coding/generated_application/schema.sql) · [Browser checks](evidence/browser_validation.json) |

The requirements run logged truncation, and the coding handoff included only the first 30,000 design characters. The coding draft also called FR-06 “Create Version.” The [final implementation mapping](outputs/assignment5_coding/fr_function_traceability.csv) preserved FR-06 as stakeholder assignment.

### Example and observed results

For **FR-04 / UC-008**, the Coding Agent proposed `validate_trace_link`. The application calls `TraceabilityLink.validate`, which delegates to `TraceabilityRule.isLinkValid`. A proposed code-to-requirement link returned `VALID`, and a self-link returned `BROKEN` under the same rule. Both checks used the browser's eligibility form.

The project snapshot has **27 requirements, 13 use cases, 13 domain classes and 19 SQL Server tables**. The SQL Server Agent's acknowledgement records pending connection configuration. The [separate provisioning run](outputs/assignment5_coding/sqlserver_execution_evidence.json) verified 19 tables. The [browser report](evidence/traceability-report.csv) shows the demonstrated links and evidence.

## Run TraceLab locally

The browser app uses Python, Flask, Waitress and SQL Server. Install Python 3.11, SQL Server or SQL Server Express, and a Microsoft ODBC driver for SQL Server. The checked-in launcher targets Windows. Ollama is needed only to reproduce agent generation.

1. In SQL Server Management Studio, create an empty database named `TraceabilityManagement`. Select it and execute [schema.sql](outputs/assignment5_coding/generated_application/schema.sql) once. To load the same records shown in the video, run [demo_seed.sql](evidence/demo_seed.sql) immediately after the schema and before starting TraceLab.
2. From the repository root in PowerShell, create the web environment and copy the local configuration template:

   ```powershell
   py -3.11 -m venv .venv_web
   .\.venv_web\Scripts\python.exe -m pip install -r .\outputs\assignment5_coding\generated_application\web_requirements.txt
   Copy-Item .\outputs\assignment5_coding\generated_application\.env.example .\outputs\assignment5_coding\generated_application\.env
   ```

3. Edit the copied `.env` for your local server, database and installed driver. Leave the SQL username and password blank for Windows Integrated Authentication. Configure TLS for your SQL Server certificate.
4. Start the app and open `http://127.0.0.1:5055`:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\tools\start_traceability_ui.ps1 -NoBrowser
   Invoke-RestMethod http://127.0.0.1:5055/health
   ```

5. Create a local operator account on first visit. With the seeded database, use **Trace Links → Check proposed pair**. Choose `UI-DEMO-RULE` and `IMPLEMENTS`, then check `UI-DEMO-CODE` against `UI-DEMO-REQ` and against itself.

### Run the Python test suite

```powershell
.\.venv_web\Scripts\python.exe -m pytest .\outputs\assignment5_coding\generated_application\tests -q
```

SQL integration tests opt in separately and require a configured test database.

## Reproduce the agent runs

Use a separate working clone for generation experiments. The historical Coding Agent script writes under `outputs/assignment5_coding/generated_application` and can replace parts of the later reviewed implementation.

See [Model and inference configuration](docs/MODEL_CONFIGURATION.md) for the exact model IDs, temperature, context and output limits, preflight settings, and model setup. The [Design Agent Modelfile](tools/design_agent.Modelfile) is versioned here. Pretrained Ollama weights are installed separately. Neither the application nor the submission files require model weights for review.

| Stage | Local entry point |
| --- | --- |
| Requirements | `.\.venv\Scripts\python.exe .\src\requirements_agent.py` |
| Modelling | `.\tools\run_assignment3_configured.ps1` |
| Design | `.\tools\run_assignment4_design.ps1` |
| Coding | `.\.venv\Scripts\python.exe .\src\assignment5_coding_agent.py` |

Use Python 3.11 and the pinned agent dependencies in [requirements.txt](requirements.txt). From the repository root, run `py -3.11 -m venv .venv` and `.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt`. The source scripts define the Ollama profiles and runtime settings. [Papyrus setup](tools/PAPYRUS_SETUP.md) documents the modelling tools. The saved intermediate outputs can be reviewed independently of the model runtime.

To compile the thesis, run `tectonic main.tex` from the `thesis` directory.
