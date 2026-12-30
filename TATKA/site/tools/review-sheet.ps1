# Draws review sheets from tools/_work/review.json: each photo with red boxes (will be removed)
# and orange boxes (found text, left alone unless approved). Optionally shows the cleaned result
# next to the original (-After tools/_work/out).
param(
  [string]$Work = (Join-Path $PSScriptRoot "_work"),
  [string]$Root = (Join-Path $PSScriptRoot "..\wwwroot"),
  [string]$OutPrefix = (Join-Path $PSScriptRoot "_work\sheet"),
  [string[]]$Only = @(),
  [string]$After = "",
  [int]$Cols = 5, [int]$Cell = 380, [int]$PerSheet = 25
)
Add-Type -AssemblyName System.Drawing
$photos = Get-Content (Join-Path $PSScriptRoot "..\seed\photos.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$img = @{}; foreach ($p in $photos) { $img[$p.id] = $p.img }
$rev = @((Get-Content (Join-Path $Work 'review.json') -Raw -Encoding UTF8 | ConvertFrom-Json) | ForEach-Object { $_ })
if ($Only.Count) { $rev = @($rev | Where-Object { $_.id -in $Only }) }
$enc = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
$ep = New-Object Drawing.Imaging.EncoderParameters 1
$ep.Param[0] = New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality), 80L
$font = New-Object Drawing.Font 'Arial', 11, ([Drawing.FontStyle]::Bold)
$red = New-Object Drawing.Pen ([Drawing.Color]::Red), 2; $org = New-Object Drawing.Pen ([Drawing.Color]::Orange), 2
$sheets = @()
for ($s = 0; $s * $PerSheet -lt $rev.Count; $s++) {
  $chunk = $rev[($s * $PerSheet)..([math]::Min($rev.Count, ($s + 1) * $PerSheet) - 1)]
  $tiles = @(); foreach ($r in $chunk) { $tiles += @{ r = $r; after = $false }; if ($After) { $tiles += @{ r = $r; after = $true } } }
  $rows = [math]::Ceiling($tiles.Count / $Cols)
  $bmp = New-Object Drawing.Bitmap ($Cols * $Cell), ($rows * $Cell)
  $g = [Drawing.Graphics]::FromImage($bmp); $g.Clear([Drawing.Color]::White); $g.InterpolationMode = 'HighQualityBicubic'
  for ($i = 0; $i -lt $tiles.Count; $i++) {
    $r = $tiles[$i].r
    $path = if ($tiles[$i].after) { Join-Path $After "$($r.id).png" } else { [IO.Path]::GetFullPath((Join-Path $Root $img[$r.id])) }
    if (-not (Test-Path $path)) { continue }
    $im = [Drawing.Image]::FromFile($path)
    $k = [math]::Min(($Cell - 6) / $im.Width, ($Cell - 6) / $im.Height)
    $ox = ($i % $Cols) * $Cell + 3; $oy = [math]::Floor($i / $Cols) * $Cell + 3
    $g.DrawImage($im, $ox, $oy, [int]($im.Width * $k), [int]($im.Height * $k)); $im.Dispose()
    if (-not $tiles[$i].after) {
      foreach ($b in $r.sure) { $g.DrawRectangle($red, [int]($ox + $b.x * $k) - 2, [int]($oy + $b.y * $k) - 2, [int]($b.w * $k) + 4, [int]($b.h * $k) + 4) }
      foreach ($b in $r.maybe) { $g.DrawRectangle($org, [int]($ox + $b.x * $k) - 2, [int]($oy + $b.y * $k) - 2, [int]($b.w * $k) + 4, [int]($b.h * $k) + 4) }
    }
    $label = if ($tiles[$i].after) { "$($r.id) after" } else { $r.id }
    $g.FillRectangle([Drawing.Brushes]::Yellow, $ox, $oy, 8 * $label.Length + 6, 18)
    $g.DrawString($label, $font, [Drawing.Brushes]::Black, $ox + 1, $oy + 1)
  }
  $g.Dispose()
  $f = "$OutPrefix-$($s + 1).jpg"; $bmp.Save($f, $enc, $ep); $bmp.Dispose(); $sheets += $f
}
$sheets
