$ErrorActionPreference = 'Stop'

$project = Split-Path -Parent $PSScriptRoot
$install = Join-Path $env:LOCALAPPDATA 'Eclipse\PapyrusDesktop\2025-06\Papyrus'
$executable = Join-Path $install 'papyrus-desktop.exe'
$sourceRoot = Join-Path $PSScriptRoot 'papyrus_exporter'
$outputRoot = Join-Path $project 'outputs\assignment3'
$papyrusRoot = Join-Path $outputRoot 'papyrus'
$exportRoot = Join-Path $papyrusRoot 'native_exports'
$runtimeRoot = Join-Path $outputRoot 'papyrus_export_runtime'
$configuration = Join-Path $runtimeRoot 'configuration'
$simpleConfigurator = Join-Path $configuration 'org.eclipse.equinox.simpleconfigurator'
$runId = [guid]::NewGuid().ToString('N')
$workspace = Join-Path $runtimeRoot "workspace-$runId"
$classModel = Join-Path $papyrusRoot 'class_diagram.di'
$useCaseModel = Join-Path $papyrusRoot 'use_case_diagram.di'
$resultFile = Join-Path $exportRoot 'export_result.json'
$manifestFile = Join-Path $papyrusRoot 'native_export_manifest.json'
$classTarget = Join-Path $outputRoot 'diagrams\class_diagram_papyrus.png'
$useCaseTarget = Join-Path $outputRoot 'diagrams\use_case_diagram_papyrus.png'

if (-not (Test-Path -LiteralPath $executable -PathType Leaf)) {
    throw "Papyrus Desktop was not found at '$executable'. See tools\PAPYRUS_SETUP.md."
}
if (-not (Test-Path -LiteralPath $classModel -PathType Leaf) -or -not (Test-Path -LiteralPath $useCaseModel -PathType Leaf)) {
    throw 'Both native Papyrus .di models must exist before exporting.'
}

$compiler = Get-ChildItem -LiteralPath (Join-Path $install 'plugins') -Recurse -File -Filter 'javac.exe' -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty FullName
if (-not $compiler) {
    throw 'Papyrus bundled Java 21 compiler was not found.'
}
$javaBin = Split-Path -Parent $compiler
$jarTool = Join-Path $javaBin 'jar.exe'
if (-not (Test-Path -LiteralPath $jarTool -PathType Leaf)) {
    throw 'Papyrus bundled JAR tool was not found.'
}

$classExport = Join-Path $exportRoot (Join-Path $runId 'class')
$useCaseExport = Join-Path $exportRoot (Join-Path $runId 'use_case')
$classOutput = Join-Path $runtimeRoot 'classes'
$bundleJar = Join-Path $runtimeRoot 'local.papyrus.nativeexport_1.0.0.jar'
$sourceFile = Join-Path $sourceRoot 'src\local\papyrus\nativeexport\ExportOnStartup.java'
$manifest = Join-Path $sourceRoot 'META-INF\MANIFEST.MF'
$pluginCustomization = Join-Path $sourceRoot 'plugin_customization.ini'
$bundleInfoSource = Join-Path $install 'configuration\org.eclipse.equinox.simpleconfigurator\bundles.info'
$configIniSource = Join-Path $install 'configuration\config.ini'

New-Item -ItemType Directory -Force -Path $runtimeRoot, $configuration, $simpleConfigurator, $workspace, $classOutput, $classExport, $useCaseExport | Out-Null
Copy-Item -LiteralPath $configIniSource -Destination (Join-Path $configuration 'config.ini') -Force
Copy-Item -LiteralPath $bundleInfoSource -Destination (Join-Path $simpleConfigurator 'bundles.info') -Force

$pluginJars = Get-ChildItem -LiteralPath (Join-Path $install 'plugins') -File -Filter '*.jar' | ForEach-Object { $_.FullName.Replace('\', '/') }
$classPath = [string]::Join(';', $pluginJars)
$argumentFile = Join-Path $runtimeRoot 'javac.args'
$compilerArguments = @(
    '-classpath'
    ('"' + $classPath + '"')
    '-d'
    ('"' + $classOutput.Replace('\', '/') + '"')
    ('"' + $sourceFile.Replace('\', '/') + '"')
)
[System.IO.File]::WriteAllLines($argumentFile, $compilerArguments, [System.Text.Encoding]::ASCII)
& $compiler "@$argumentFile"
if ($LASTEXITCODE -ne 0) {
    throw "Papyrus export helper compilation failed with exit code $LASTEXITCODE."
}

& $jarTool --create --file $bundleJar --manifest $manifest -C $classOutput . -C $sourceRoot plugin.xml
if ($LASTEXITCODE -ne 0) {
    throw "Papyrus export helper bundle creation failed with exit code $LASTEXITCODE."
}

$bundlesInfo = Join-Path $simpleConfigurator 'bundles.info'
$bundleLines = [System.Collections.Generic.List[string]]::new()
$bundleLines.AddRange([string[]][System.IO.File]::ReadAllLines($bundlesInfo))
$bundleUri = ([System.Uri]$bundleJar).AbsoluteUri
$bundleLines.Add("local.papyrus.nativeexport,1.0.0,$bundleUri,4,true")
[System.IO.File]::WriteAllLines($bundlesInfo, $bundleLines, [System.Text.UTF8Encoding]::new($false))

if (Test-Path -LiteralPath $resultFile -PathType Leaf) {
    Remove-Item -LiteralPath $resultFile -Force
}
$launchArguments = @(
    '-nosplash',
    '-consoleLog',
    '-pluginCustomization', $pluginCustomization,
    '-configuration', $configuration,
    '-data', $workspace,
    '-application', 'org.eclipse.ui.ide.workbench',
    '-vmargs',
    "-Dpapyrus.export.class.di=$classModel",
    "-Dpapyrus.export.use_case.di=$useCaseModel",
    "-Dpapyrus.export.class.output=$classExport",
    "-Dpapyrus.export.use_case.output=$useCaseExport",
    "-Dpapyrus.export.result=$resultFile"
)

$process = Start-Process -FilePath $executable -ArgumentList $launchArguments -WorkingDirectory $install -WindowStyle Hidden -PassThru
if (-not $process.WaitForExit(240000)) {
    Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
    throw 'Papyrus Desktop did not complete the native diagram export within four minutes.'
}
$process.Refresh()
if (-not (Test-Path -LiteralPath $resultFile -PathType Leaf)) {
    throw "Papyrus Desktop exited without an export result manifest (exit code $($process.ExitCode)). Check $workspace\.metadata\.log."
}
$nativeResult = Get-Content -LiteralPath $resultFile -Raw | ConvertFrom-Json
if ($nativeResult.status -ne 'exported') {
    throw "Papyrus Desktop export failed: $($nativeResult.message). Check $workspace\.metadata\.log."
}

$classPngs = @(Get-ChildItem -LiteralPath $classExport -File -Filter '*.png')
$useCasePngs = @(Get-ChildItem -LiteralPath $useCaseExport -File -Filter '*.png')
if ($classPngs.Count -ne 1 -or $useCasePngs.Count -ne 1) {
    throw "Expected one Papyrus-exported PNG per diagram; found class=$($classPngs.Count), use_case=$($useCasePngs.Count)."
}

Copy-Item -LiteralPath $classPngs[0].FullName -Destination $classTarget -Force
Copy-Item -LiteralPath $useCasePngs[0].FullName -Destination $useCaseTarget -Force
if ((Get-Item -LiteralPath $classTarget).Length -lt 1000 -or (Get-Item -LiteralPath $useCaseTarget).Length -lt 1000) {
    throw 'Papyrus returned an unexpectedly small PNG image.'
}

$manifestObject = [ordered]@{
    application = 'Eclipse Papyrus Desktop 2025-06 (7.1.0)'
    exporter = 'org.eclipse.papyrus.infra.gmfdiag.export.engine.ExportAllDiagramsEngine'
    class_model = $classModel
    class_native_export = $classPngs[0].FullName
    class_report_figure = $classTarget
    use_case_model = $useCaseModel
    use_case_native_export = $useCasePngs[0].FullName
    use_case_report_figure = $useCaseTarget
    status = 'exported'
}
$manifestJson = $manifestObject | ConvertTo-Json -Depth 4
[System.IO.File]::WriteAllText($manifestFile, $manifestJson + [Environment]::NewLine, [System.Text.UTF8Encoding]::new($false))
Write-Host "Papyrus class diagram export: $classTarget"
Write-Host "Papyrus use-case diagram export: $useCaseTarget"
