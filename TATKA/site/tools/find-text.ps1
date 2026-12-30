# Finds text in catalogue photos (watermarks, website addresses, camera date stamps) with the
# OCR built into Windows 10/11, in Bulgarian and English. Writes seed/text-hits.json:
# [{ id, img, w, h, lines: [{ lang, text, x, y, w, h }] }] in the pixel space of the web image.
# Run with Windows PowerShell 5.1. Review the hits (tools/contact-sheet.ps1) before cleaning.
param(
  [string]$Manifest = (Join-Path $PSScriptRoot "..\seed\photos.json"),
  [string]$Root = (Join-Path $PSScriptRoot "..\wwwroot"),
  [string]$Out = (Join-Path $PSScriptRoot "..\seed\text-hits.json"),
  [switch]$Rotate   # read the photo turned 90° clockwise, to find vertical text (boxes are mapped back)
)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]

$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
  $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result }

$engines = @{}
foreach ($tag in 'en-US', 'bg') { $engines[$tag] = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage((New-Object Windows.Globalization.Language $tag)) }

$items = Get-Content $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json
$hits = New-Object System.Collections.Generic.List[object]
$i = 0
foreach ($it in $items) {
  $i++
  try {
    $path = [IO.Path]::GetFullPath((Join-Path $Root $it.img))
    $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($path)) ([Windows.Storage.StorageFile])
    $stream = Await ($file.OpenReadAsync()) ([Windows.Storage.Streams.IRandomAccessStreamWithContentType])
    $dec = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
    if ($Rotate) {
      $tr = New-Object Windows.Graphics.Imaging.BitmapTransform; $tr.Rotation = [Windows.Graphics.Imaging.BitmapRotation]::Clockwise90Degrees
      $bmp = Await ($dec.GetSoftwareBitmapAsync([Windows.Graphics.Imaging.BitmapPixelFormat]::Bgra8, [Windows.Graphics.Imaging.BitmapAlphaMode]::Premultiplied, $tr,
        [Windows.Graphics.Imaging.ExifOrientationMode]::IgnoreExifOrientation, [Windows.Graphics.Imaging.ColorManagementMode]::DoNotColorManage)) ([Windows.Graphics.Imaging.SoftwareBitmap])
    } else { $bmp = Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap]) }
    $lines = @()
    foreach ($tag in $engines.Keys) {
      $res = Await ($engines[$tag].RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
      foreach ($ln in $res.Lines) {
        $xs = $ln.Words | ForEach-Object { $_.BoundingRect }
        $x0 = ($xs | Measure-Object X -Minimum).Minimum; $y0 = ($xs | Measure-Object Y -Minimum).Minimum
        $x1 = ($xs | ForEach-Object { $_.X + $_.Width } | Measure-Object -Maximum).Maximum
        $y1 = ($xs | ForEach-Object { $_.Y + $_.Height } | Measure-Object -Maximum).Maximum
        if ($Rotate) {   # rotated (x,y) -> original (y, H - x)
          $lines += [pscustomobject]@{ lang = $tag; text = $ln.Text; x = [int]$y0; y = [int]($dec.PixelHeight - $x1); w = [int]($y1 - $y0); h = [int]($x1 - $x0); vertical = $true }
        } else {
          $lines += [pscustomobject]@{ lang = $tag; text = $ln.Text; x = [int]$x0; y = [int]$y0; w = [int]($x1 - $x0); h = [int]($y1 - $y0) }
        }
      }
    }
    if ($lines.Count) { $hits.Add([pscustomobject]@{ id = $it.id; cat = $it.cat; img = $it.img; w = $dec.PixelWidth; h = $dec.PixelHeight; lines = $lines }) }
    $bmp.Dispose(); $stream.Dispose()
  } catch { Write-Warning "$($it.id): $($_.Exception.Message)" }
  if ($i % 200 -eq 0) { Write-Host "$i / $($items.Count)  with text so far: $($hits.Count)" }
}
# ConvertTo-Json in PS 5.1 mangles non-ASCII when written with Set-Content; write UTF-8 explicitly.
[IO.File]::WriteAllText([IO.Path]::GetFullPath($Out), ($hits | ConvertTo-Json -Depth 5), (New-Object Text.UTF8Encoding $false))
"checked=$($items.Count) withText=$($hits.Count)"
