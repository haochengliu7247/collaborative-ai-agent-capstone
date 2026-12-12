# Model and inference configuration

The agent generators use Ollama on loopback and CrewAI for orchestration. The editable UML models, the ER diagram and the application schema are project deliverables. The pretrained Ollama weight files are separate runtime dependencies.

| Stage | Configured model | Temperature | Context | Output limit |
| --- | --- | --- | --- | --- |
| Requirements generation and optimization | `qwen3:32b-q4_K_M` | 0 | 8,192 tokens | 4,096 tokens |
| Modelling | Project parser and modelling tools | N/A | N/A | N/A |
| Design | `traceability-design:32b`, built from `qwen3:32b-q4_K_M` | 0 | 32,768 tokens | 8,192 tokens |
| Coding and SQL Server agent review | `qwen2.5-coder:7b-instruct` | 0 | Ollama runtime setting. The script does not override it. | 3,072 tokens |

## Requirements Agent

- The [agent script](../src/requirements_agent.py) checks for **Ollama 0.34.0**, **CrewAI 1.15.21**, and the exact requirements model digest recorded below.
- The [first run](../diagnostics/requirements_run_001.txt) recorded Python 3.11.15, NVIDIA RTX A5000, full GPU placement, 8,192-token context, and a truncation warning. The [optimization run](../diagnostics/requirements_run_002_optimize.txt) used the same model and context.
- Use the local endpoint `http://localhost:11434/v1`. The historical server used `OLLAMA_CONTEXT_LENGTH=8192`, `OLLAMA_NUM_PARALLEL=1` and `OLLAMA_NO_CLOUD=1`. The Requirements Agent's preflight checks the model loaded in memory and its reported context and placement. The local API key literal is `ollama`.
- Set `REQUIREMENTS_RUN_MODE=raw` for the initial draft or `REQUIREMENTS_RUN_MODE=optimize` for the optimization pass. The optimization pass reads the earlier draft and writes `outputs/02_requirements_optimized_local.md`. The reviewed baseline used downstream is [02_requirements_optimized.md](../outputs/02_requirements_optimized.md).

**Recorded model digest**

```text
030ee887880fc378860c2dd35101da424377520441ae4bfe7be6deff8ade7840
```

## Modelling and Design

The [Modelling Agent](../src/assignment3_multi_agent.py) assembles the models from the received package using the project parser and tool adapters. The [editable Papyrus files](../outputs/assignment3/papyrus), [ER model](../outputs/assignment3/diagrams/traceability_erd.png) and [ER DDL](../outputs/assignment3/erd/traceability_schema.sql) are in this repository.

After installing the base Ollama model locally, create the Design Agent alias from the repository root:

```powershell
ollama create traceability-design:32b -f .\tools\design_agent.Modelfile
```

The [Modelfile](../tools/design_agent.Modelfile) sets `num_ctx 32768`, `temperature 0` and `num_predict 8192`. The [Design Agent script](../src/assignment4_design_agent.py) uses `http://127.0.0.1:11434/v1`, a 3,600-second client timeout and sequential tasks with an optional coverage repair. The [design handoff log](../outputs/assignment4_design/design_agent_communication_log.md) records the model alias, base model, and context.

## Coding and SQL Server Agent

The [Coding Agent script](../src/assignment5_coding_agent.py) uses `http://127.0.0.1:11434/v1`. It adds the first 30,000 **characters** of the design to the [coding prompt](../outputs/assignment5_coding/design_agent_to_coding_agent_input.md). CrewAI runs the Coding Agent first and provides its manifest as context to the SQL Server Agent. This repository records the configured coding tag. A historical Coding Agent model digest or fixed context value was not recorded. The script does not pin a random seed.

## Local setup and archived artifacts

The [Qwen3 listing](https://ollama.com/library/qwen3:32b-q4_K_M) and [Qwen2.5-Coder listing](https://ollama.com/library/qwen2.5-coder:7b-instruct) provide the model weights. This repository pins the [Ollama registry manifests](../models/) and includes a checksum-verifying [restore tool](../tools/restore_ollama_models.py). The archived Qwen3 manifest exactly matches the historical Requirements Agent digest. The Qwen2.5-Coder manifest pins the upstream release checked for this submission. The October coding run recorded its model tag only.

To restore the pinned models, pick a dedicated Ollama model store with at least **26 GB** free. Run the following from the repository root with Ollama stopped for that store:

```powershell
$env:OLLAMA_MODELS = 'D:\TraceLab-Ollama-Models'
py -3.11 .\tools\restore_ollama_models.py --store $env:OLLAMA_MODELS
$env:OLLAMA_CONTEXT_LENGTH = '8192'
$env:OLLAMA_NUM_PARALLEL = '1'
$env:OLLAMA_NO_CLOUD = '1'
ollama serve
```

The tool downloads the upstream layers directly and checks their SHA-256 digests. It does not replace an existing manifest with different contents. In a second terminal, load the requirements model before invoking its preflight:

```powershell
$body = @{ model='qwen3:32b-q4_K_M'; prompt='Reply OK'; stream=$false; keep_alive='15m' } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:11434/api/generate -Method Post -ContentType 'application/json' -Body $body
ollama ps
```

Then create the Design Agent alias from the checked-in Modelfile. Inspect the profile and placement on the machine running Ollama. The requirements preflight expects the recorded GPU placement and context.

The [agent dependency file](../requirements.txt), saved prompts, manifests and logs are available for inspection without downloading weights. The runnable [TraceLab app](../README.md#run-tracelab-locally) requires SQL Server and its Python web dependencies. It does not run the language models when the browser opens.
