# Papyrus Desktop and native diagrams

Eclipse Papyrus Desktop 2025-06 (7.1.0) is installed for the current Windows user. The project launcher uses an isolated Eclipse workspace under `outputs/assignment3/papyrus_workspace`.

## Installation

Install Java 17 and put `java` on PATH for the command-line preview bridges, or use a Java 17 runtime at `tools/portable/jdk17`. Install Graphviz and put `dot` on PATH. The checked-in `tools/portable/plantuml.jar` is the renderer used for these previews. It is the upstream [PlantUML 1.2026.8 GPL release](https://github.com/plantuml/plantuml/releases/tag/v1.2026.8), with [corresponding source](https://github.com/plantuml/plantuml/tree/v1.2026.8) and SHA-256 `5e1ecfa8ecd32c90b03bbf3b1eb6f020943f98ab0fcf4032be31a0002ee2c462`. Papyrus Desktop uses its separate bundled Java runtime for its native export.

- Official Eclipse download: <https://download.eclipse.org/modeling/mdt/papyrus/papyrus-desktop/rcp/2025-06/7.1.0/papyrus-desktop-2025-06-7.1.0-win32.win32.x86_64.zip>
- Downloaded archive: `%LOCALAPPDATA%\EclipseDownloads\papyrus-desktop-2025-06-7.1.0-win32-x64.zip`
- SHA-256: `680159A38FD5CA06A38177A90378C25E87DCEC1BA52C357EA08EAD11C4181305`
- Installed application: `%LOCALAPPDATA%\Eclipse\PapyrusDesktop\2025-06\Papyrus\papyrus-desktop.exe`
- The installation bundles Java 21; a system-wide Java or Eclipse configuration is not required.

## Build and open the diagrams

Run the configured Assignment 3 workflow from PowerShell:

```powershell
./tools/run_assignment3_configured.ps1
```

It runs the two-agent modelling workflow, creates the editable Papyrus `.uml`, `.notation`, and `.di` resources, exports the use-case and class diagram PNGs with Papyrus Desktop's native export engine, and refreshes the separate PlantUML previews. To open either native Papyrus diagram, run:

```powershell
./tools/launch_papyrus_desktop.ps1 -Model class
./tools/launch_papyrus_desktop.ps1 -Model use_case
```

The UML2 files hold the semantic model, `.notation` stores the Papyrus GMF diagram, and `.di` is the Papyrus model entry resource. Each model has its own native diagram and can be edited in Papyrus Desktop. The exported UML figures are `outputs/assignment3/diagrams/class_diagram_papyrus.png` and `use_case_diagram_papyrus.png`; `papyrus/native_export_manifest.json` records the exporter and source models.

## Rendered previews

`outputs/assignment3/diagrams/class_diagram.png` and `use_case_diagram.png` are PlantUML previews for quick review. The separate `*_papyrus.png` figures are exported by the Papyrus Desktop export engine from the Papyrus-native `.uml` + `.notation` + `.di` resource sets under `outputs/assignment3/papyrus/`.
