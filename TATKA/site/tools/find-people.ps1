# Finds catalogue photos that contain people (face detection built into Windows 10/11)
# and writes their design ids to seed/people.txt. Run with Windows PowerShell 5.1.
param(
  [string]$Manifest = (Join-Path $PSScriptRoot "..\seed\photos.json"),
  [string]$Root = (Join-Path $PSScriptRoot "..\wwwroot"),
  [string]$Out = (Join-Path $PSScriptRoot "..\seed\people.txt")
)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
$null = [Windows.Media.FaceAnalysis.FaceDetector, Windows.Media.FaceAnalysis, ContentType = WindowsRuntime]

$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result }

$detector = Await ([Windows.Media.FaceAnalysis.FaceDetector]::CreateAsync()) ([Windows.Media.FaceAnalysis.FaceDetector])
$fmt = [Windows.Graphics.Imaging.BitmapPixelFormat]::Gray8
$items = Get-Content $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json
$found = New-Object System.Collections.Generic.List[string]
$i = 0
foreach ($it in $items) {
  $i++
  try {
    $path = [IO.Path]::GetFullPath((Join-Path $Root $it.img))
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($path)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenReadAsync()) ([Windows.Storage.Streams.IRandomAccessStreamWithContentType])
    $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $gray = [Windows.Graphics.Imaging.SoftwareBitmap]::Convert($bmp, $fmt)
    $faces = Await ($detector.DetectFacesAsync($gray)) ([System.Collections.Generic.IList[Windows.Media.FaceAnalysis.DetectedFace]])
    if ($faces.Count -gt 0) { $found.Add("$($it.id)`t$($faces.Count)`t$($it.img)") }
    $gray.Dispose(); $bmp.Dispose(); $stream.Dispose()
  } catch { Write-Warning "$($it.id): $($_.Exception.Message)" }
  if ($i % 200 -eq 0) { Write-Host "$i / $($items.Count)  faces so far: $($found.Count)" }
}
[IO.File]::WriteAllLines([IO.Path]::GetFullPath($Out), $found)
"checked=$($items.Count) withPeople=$($found.Count)"
