param([Parameter(Mandatory)][string]$Scenes, [Parameter(Mandatory)][string]$Output)
$ErrorActionPreference = 'Stop'
$items = Get-Content -LiteralPath $Scenes -Encoding UTF8 -Raw | ConvertFrom-Json
New-Item -ItemType Directory -Force -Path $Output | Out-Null
$speaker = New-Object -ComObject SAPI.SpVoice
$english = @($speaker.GetVoices() | Where-Object { $_.GetDescription() -match 'English' })
if (!$english.Count) { throw 'An installed English SAPI voice is required.' }
$speaker.Voice = $english[0]
$speaker.Rate = -1
$speaker.Volume = 100
for ($i = 0; $i -lt $items.Count; $i++) {
    $wav = Join-Path $Output ('scene-{0:00}.wav' -f $i)
    $stream = New-Object -ComObject SAPI.SpFileStream
    $stream.Format.Type = 22
    $stream.Open($wav, 3, $false)
    $speaker.AudioOutputStream = $stream
    [void]$speaker.Speak($items[$i][2], 0)
    $stream.Close()
}
Write-Output "Recorded $($items.Count) English narration segments with local Windows speech."
