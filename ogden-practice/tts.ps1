# 本地 TTS 朗读(Windows)。用法:
#   powershell -ExecutionPolicy Bypass -File tts.ps1 -Text "I want a box."
#   powershell -ExecutionPolicy Bypass -File tts.ps1 -Text "..." -Repeat 3   (重复次数,默认 2 遍)
#   powershell -ExecutionPolicy Bypass -File tts.ps1 -Text "..." -Rate -1     (语速,默认 -2 放慢;范围 -10~10)
#   powershell -ExecutionPolicy Bypass -File tts.ps1 -Text "..." -OutFile out.wav   (只合成,不发声)
param(
    [Parameter(Mandatory = $true)][string]$Text,
    [int]$Rate = -2,
    [int]$Repeat = 2,
    [string]$OutFile
)
Add-Type -AssemblyName System.Speech
$synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
$synth.Rate = $Rate
if ($OutFile) {
    $synth.SetOutputToWaveFile($OutFile)
} else {
    $synth.SetOutputToDefaultAudioDevice()
}
for ($i = 0; $i -lt $Repeat; $i++) {
    $synth.Speak($Text)
}
$synth.Dispose()
