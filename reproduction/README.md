# Rebuilding the submission materials

The canonical editable presentation and poster are in [deliverables](../deliverables). [The thesis source](../thesis/main.tex) has its original figure assets and listings. The saved [narration scenes](video/scenes.json) and [browser captures](video/captures) are the inputs to the final generation-process video.

## Rebuild the ten-minute video on Windows

Run these commands from the repository root. This uses the archived browser frames and the same local English speech engine as the submitted video. It needs an installed Windows SAPI English voice. No model inference or database connection is needed to assemble the saved recording.

```powershell
py -3.11 -m venv .venv_video
.\.venv_video\Scripts\python.exe -m pip install -r .\reproduction\video\requirements-video.txt
.\reproduction\video\speak.ps1 -Scenes .\reproduction\video\scenes.json -Output .\reproduction\video\build\audio
.\.venv_video\Scripts\python.exe .\reproduction\video\build_generation_video.py
```

The rebuilt MP4 appears under `reproduction/video/build`. Windows voice or FFmpeg version differences can affect the encoded bytes. The submitted version and its [caption track](../deliverables/Demo.srt) are preserved separately. The optional Playwright capture script saves fresh captures under `build/live_captures` and expects the seeded local database and Chrome.

The Node authoring scripts record how the editable PPTX files were produced. They use `@oai/artifact-tool` and the local presentation finalizer. To run them with that toolchain available, set `TRACELAB_PRESENTATION_SKILL` to its skill directory, `TRACELAB_PYTHON` to the validator's Python, and make the toolchain's Node dependencies resolvable. The PPTX files can also be edited directly in a presentation application.

## Archived evidence and runtime prerequisites

- [Model configuration and exact manifests](../docs/MODEL_CONFIGURATION.md)
- [Demo database export](../evidence/demo_seed.sql) and [browser report](../evidence/traceability-report.csv)
- [Requirements generation logs](../diagnostics) and [design handoff records](../outputs/assignment4_design)
- [Tool installation and diagrams](../tools/PAPYRUS_SETUP.md)

The thesis compiles with `tectonic main.tex` from `thesis/`. To recreate the analysis figures from the saved evidence, install `matplotlib==3.11.2` and run `python thesis/build_collaboration_figures.py` from the repository root. The script refreshes figure files, the figure registry and the schema relationship CSV. Set `THESIS_REVISION_DIR` to a scratch directory containing a copy of `thesis/evidence.json` to keep the archived figures in place.

The public snapshot includes the project-authored materials and reproducible demo data. Account stores, private SQL connection values, other students' original submissions, installed runtimes and personal workspace caches stay on the originating machine. Source and output paths in some historical text logs are normalized for public viewing. Their recorded hashes refer to the original run.
