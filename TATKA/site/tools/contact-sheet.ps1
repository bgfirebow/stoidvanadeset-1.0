# Builds a contact sheet (grid of labelled thumbnails) for eyeballing photos.
# Usage: contact-sheet.ps1 -Ids d0001,d0002 -Out sheet.jpg [-Cols 6] [-Cell 300] [-Full]
param([string[]]$Ids, [string]$Out, [int]$Cols = 6, [int]$Cell = 300, [switch]$Full)
Add-Type -AssemblyName System.Drawing
$root = Split-Path $PSScriptRoot
$photos = Get-Content "$root\seed\photos.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$byId = @{}; foreach ($p in $photos) { $byId[$p.id] = $p }
$rows = [math]::Ceiling($Ids.Count / $Cols)
$bmp = New-Object Drawing.Bitmap ($Cols * $Cell), ($rows * $Cell)
$g = [Drawing.Graphics]::FromImage($bmp); $g.Clear([Drawing.Color]::White)
$g.InterpolationMode = 'HighQualityBicubic'
$font = New-Object Drawing.Font 'Arial', 11, ([Drawing.FontStyle]::Bold)
for ($i = 0; $i -lt $Ids.Count; $i++) {
  $p = $byId[$Ids[$i]]; if (-not $p) { continue }
  $rel = if ($Full) { $p.img } else { $p.thumb }
  $path = Join-Path "$root\wwwroot" ($rel -replace '/', '\')
  if (-not (Test-Path $path)) { continue }
  $im = [Drawing.Image]::FromFile($path)
  $s = [math]::Min(($Cell - 4) / $im.Width, ($Cell - 4) / $im.Height)
  $w = [int]($im.Width * $s); $h = [int]($im.Height * $s)
  $x = ($i % $Cols) * $Cell + [int](($Cell - $w) / 2); $y = [math]::Floor($i / $Cols) * $Cell + [int](($Cell - $h) / 2)
  $g.DrawImage($im, $x, $y, $w, $h); $im.Dispose()
  $lx = ($i % $Cols) * $Cell + 3; $ly = [math]::Floor($i / $Cols) * $Cell + 3
  $g.FillRectangle([Drawing.Brushes]::Yellow, $lx, $ly, 52, 18)
  $g.DrawString($p.id, $font, [Drawing.Brushes]::Black, $lx + 1, $ly + 1)
}
$g.Dispose()
$enc = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$ep = New-Object Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality), 82L
$bmp.Save($Out, $enc, $ep); $bmp.Dispose()
