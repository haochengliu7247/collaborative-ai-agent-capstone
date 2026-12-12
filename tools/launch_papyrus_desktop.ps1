param(
    [ValidateSet('class', 'use_case')]
    [string]$Model = 'class'
)

$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$install = Join-Path $env:LOCALAPPDATA 'Eclipse\PapyrusDesktop\2025-06\Papyrus'
$executable = Join-Path $install 'papyrus-desktop.exe'
$workspace = Join-Path $project 'outputs\assignment3\papyrus_workspace'
$models = @{
    class = Join-Path $project 'outputs\assignment3\papyrus\class_diagram.di'
    use_case = Join-Path $project 'outputs\assignment3\papyrus\use_case_diagram.di'
}
$modelFile = $models[$Model]

if (-not (Test-Path -LiteralPath $executable -PathType Leaf)) {
    throw "Papyrus Desktop was not found at '$executable'. See tools\PAPYRUS_SETUP.md for the official download and install steps."
}
if (-not (Test-Path -LiteralPath $modelFile -PathType Leaf)) {
    throw "The native Papyrus diagram was not found at '$modelFile'. Run the configured Assignment 3 workflow first."
}

New-Item -ItemType Directory -Force -Path $workspace | Out-Null
$argumentLine = "-data `"$workspace`" -consoleLog `"$modelFile`""
Start-Process -FilePath $executable -ArgumentList $argumentLine -WorkingDirectory $install
