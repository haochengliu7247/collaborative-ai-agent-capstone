$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$python = Join-Path $project '.venv\Scripts\python.exe'
$papyrusBridge = Join-Path $PSScriptRoot 'papyrus_cli_bridge.py'
$erdBridge = Join-Path $PSScriptRoot 'erd_cli_bridge.py'

# The adapters split these command prefixes and append their input/output paths.
$env:PAPYRUS_CLI = "`"$python`" `"$papyrusBridge`""
$env:ERD_TOOL_CLI = "`"$python`" `"$erdBridge`""

Write-Host "PAPYRUS_CLI=$env:PAPYRUS_CLI"
Write-Host "ERD_TOOL_CLI=$env:ERD_TOOL_CLI"
& $python (Join-Path $project 'src\assignment3_multi_agent.py')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
