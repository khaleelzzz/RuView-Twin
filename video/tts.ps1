param([string]$textFile, [string]$wav, [int]$rate = 0)
# Speaks a UTF-8 text file with the Windows Arabic voice (Naayf) into a WAV file.
$text = [IO.File]::ReadAllText($textFile, [Text.Encoding]::UTF8)
$voice = New-Object -ComObject SAPI.SpVoice
$cat = New-Object -ComObject SAPI.SpObjectTokenCategory
$cat.SetId("HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices", $false)
$tok = $null
foreach ($t in $cat.EnumerateTokens()) { if ($t.Id -like "*arSA*") { $tok = $t } }
if ($null -eq $tok) { throw "Arabic voice not found" }
$voice.Voice = $tok
$voice.Rate = $rate
$fmt = New-Object -ComObject SAPI.SpAudioFormat
$fmt.Type = 22   # 24 kHz 16-bit mono
$fs = New-Object -ComObject SAPI.SpFileStream
$fs.Format = $fmt
$fs.Open($wav, 3, $false)
$voice.AudioOutputStream = $fs
[void]$voice.Speak($text)
$fs.Close()
