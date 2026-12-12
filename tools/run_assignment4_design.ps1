$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$python = Join-Path $project '.venv\Scripts\python.exe'
$modelFile = Join-Path $PSScriptRoot 'design_agent.Modelfile'

Write-Host 'Creating/updating the local 32768-context Design Agent model profile...'
& ollama create traceability-design:32b -f $modelFile
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host 'Running the local CrewAI Design Agent...'
& $python (Join-Path $project 'src\assignment4_design_agent.py')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host 'Generating the Design Agent input-agent-output figure...'
& $python (Join-Path $project 'tools\generate_assignment4_flow_diagram.py')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

