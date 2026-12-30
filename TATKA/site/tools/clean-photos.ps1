# Installs cleaned photos (IOPaint output in tools/_work/out/<id>.png) into the site:
#  - applies crops from tools/_work/crops.json (written by make-masks.ps1)
#  - saves seed/cleaned/<id>.jpg (process-photos.ps1 uses these instead of the originals)
#  - rewrites the web image (max 1400px) and thumbnail (max 480px)
# The replaced web images are kept in tools/_work/originals/.
#
# Whole workflow (Windows PowerShell 5.1, IOPaint installed in D:\DOWNLOADS\IOPaint):
#   tools\find-text.ps1                    # OCR all photos            -> seed\text-hits.json
#   tools\find-text.ps1 -Rotate -Out seed\text-hits-vertical.json
#   tools\make-masks.ps1                   # rules in seed\clean-rules.txt -> tools\_work\in, mask
#   iopaint run --model=lama --device=cuda --image=tools\_work\in --mask=tools\_work\mask --output=tools\_work\out
#   tools\review-sheet.ps1 -After tools\_work\out   # check by eye, adjust clean-rules.txt, repeat
#   tools\clean-photos.ps1                 # install
param(
  [string]$Work = (Join-Path $PSScriptRoot "_work"),
  [string]$Seed = (Join-Path $PSScriptRoot "..\seed"),
  [string]$Root = (Join-Path $PSScriptRoot "..\wwwroot")
)
Add-Type -AssemblyName System.Drawing
$photos = Get-Content (Join-Path $Seed 'photos.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$info = @{}; foreach ($p in $photos) { $info[$p.id] = $p }
$crops = @{}
$cp = Join-Path $Work 'crops.json'
if (Test-Path $cp) { $o = Get-Content $cp -Raw | ConvertFrom-Json; foreach ($pr in $o.PSObject.Properties) { $crops[$pr.Name] = @($pr.Value) } }
$enc = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -eq 'image/jpeg'
function Save-Jpg($bmp, [int]$max, [string]$path, [long]$q) {
  $k = [math]::Min(1.0, $max / [math]::Max($bmp.Width, $bmp.Height))
  $w = [int][math]::Round($bmp.Width * $k); $h = [int][math]::Round($bmp.Height * $k)
  $r = New-Object Drawing.Bitmap $w, $h
  $g = [Drawing.Graphics]::FromImage($r); $g.InterpolationMode = 'HighQualityBicubic'; $g.PixelOffsetMode = 'HighQuality'
  $g.DrawImage($bmp, 0, 0, $w, $h); $g.Dispose()
  $ep = New-Object Drawing.Imaging.EncoderParameters 1
  $ep.Param[0] = New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality), $q
  New-Item -ItemType Directory -Force (Split-Path $path) | Out-Null
  $r.Save($path, $enc, $ep); $r.Dispose()
}
$cleanDir = Join-Path $Seed 'cleaned'; $orig = Join-Path $Work 'originals'
New-Item -ItemType Directory -Force $cleanDir, $orig | Out-Null
$n = 0
foreach ($f in Get-ChildItem (Join-Path $Work 'out') -Filter *.png) {
  $id = $f.BaseName; $it = $info[$id]; if (-not $it) { continue }
  $src = New-Object Drawing.Bitmap $f.FullName
  $bmp = $src
  if ($crops[$id]) {
    $c = $crops[$id]
    $rect = New-Object Drawing.Rectangle ([int]($c[0] * $src.Width)), ([int]($c[1] * $src.Height)), ([int](($c[2] - $c[0]) * $src.Width)), ([int](($c[3] - $c[1]) * $src.Height))
    $bmp = $src.Clone($rect, [Drawing.Imaging.PixelFormat]::Format24bppRgb)
  }
  $web = [IO.Path]::GetFullPath((Join-Path $Root $it.img)); $thumb = [IO.Path]::GetFullPath((Join-Path $Root $it.thumb))
  $bk = Join-Path $orig "$id.jpg"; if (-not (Test-Path $bk)) { Copy-Item $web $bk }
  Save-Jpg $bmp 1400 (Join-Path $cleanDir "$id.jpg") 92
  Save-Jpg $bmp 1400 $web 85
  Save-Jpg $bmp 480 $thumb 80
  if ($bmp -ne $src) { $bmp.Dispose() }; $src.Dispose()
  $n++
}
"installed=$n  (originals kept in $orig)"
