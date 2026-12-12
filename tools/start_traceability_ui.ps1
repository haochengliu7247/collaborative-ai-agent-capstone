param([int]$Port = 5055, [switch]$NoBrowser)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$applicationRoot = Join-Path $projectRoot 'outputs\assignment5_coding\generated_application'
$pythonPath = Join-Path $projectRoot '.venv_web\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) {
    $basePython = Join-Path $projectRoot '.venv\Scripts\python.exe'
    if (-not (Test-Path -LiteralPath $basePython)) { throw 'Python environment missing. See WEB_INTERFACE_README.md.' }
    & $basePython -m venv (Join-Path $projectRoot '.venv_web')
    & $pythonPath -m pip install -r (Join-Path $applicationRoot 'web_requirements.txt')
    if ($LASTEXITCODE -ne 0) { throw 'Installing web dependencies failed.' }
}
$runtimeRoot = Join-Path $applicationRoot '.runtime'
New-Item -ItemType Directory -Force -Path $runtimeRoot | Out-Null
$url = "http://127.0.0.1:$Port"
$alreadyRunning = $false
try {
    $health = Invoke-RestMethod -Uri "$url/health" -TimeoutSec 2
    $alreadyRunning = $health.application -eq 'TMS local console'
} catch {}
if (-not $alreadyRunning) {
    $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
    if ($listener) { throw "Port $Port is occupied by another application. No process was stopped." }
    $entryPoint = Join-Path $applicationRoot 'run_web.py'
    # WMI creates a detached process, independent of the terminal/agent job.
    # ShowWindow=0 prevents a console window from appearing.
    $startupClass = Get-CimClass -ClassName Win32_ProcessStartup
    $startupInfo = New-CimInstance -CimClass $startupClass -ClientOnly
    $startupInfo.ShowWindow = 0
    $commandLine = '"' + $pythonPath + '" "' + $entryPoint + '" --port ' + $Port
    $createdProcess = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $commandLine; CurrentDirectory = $applicationRoot; ProcessStartupInformation = $startupInfo }
    if ($createdProcess.ReturnValue -ne 0) { throw "Starting the detached web process failed: $($createdProcess.ReturnValue)" }
    $createdProcess.ProcessId | Set-Content -LiteralPath (Join-Path $runtimeRoot 'server.pid')
    for ($attempt = 0; $attempt -lt 30; $attempt++) {
        Start-Sleep -Milliseconds 500
        try {
            $health = Invoke-RestMethod -Uri "$url/health" -TimeoutSec 1
            if ($health.application -eq 'TMS local console') { $alreadyRunning = $true; break }
        } catch {}
        if (-not (Get-Process -Id $createdProcess.ProcessId -ErrorAction SilentlyContinue)) { break }
    }
    if (-not $alreadyRunning) { throw "The server did not start. Read $runtimeRoot\server.log" }
}
Write-Output "TraceLab is running at $url"
Write-Output 'First visit: create your local operator account. SQL stakeholder profiles remain separate.'
if (-not $NoBrowser) { Start-Process $url }
