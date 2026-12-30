# Turns OCR text hits into inpainting masks (white = remove) for tools/clean-photos.ps1.
# Inputs (all in seed/):
#   text-hits.json, text-hits-vertical.json  from find-text.ps1 (vertical: only web addresses are used)
#   clean-rules.txt   one rule per line:
#       approve <id> [regex]   also remove "maybe" text in this photo (all of it, or lines matching regex)
#       skip <id>              leave this photo alone (text is part of the product)
#       box <id> x0 y0 x1 y1   hand-drawn box, as fractions of width/height (0..1)
#       faint <id>             remove faint grey text tiled over a white background
#       poly <id> x,y x,y ...  hand-drawn shape in pixels of the web image (e.g. around a person)
#       crop <id> x0 y0 x1 y1  keep only this part after cleaning, as fractions (e.g. to drop a person)
#       people <id>            photo has people (documentation only; use poly / crop to deal with them)
#   masks/<id>.png    hand-made masks, merged in
# "sure" text = website addresses, e-mails, (c), dates, times. Photos in the signs category are skipped
# except for sure text (camera date stamps).
# Writes tools/_work/in/<id>.png, tools/_work/mask/<id>.png and tools/_work/review.json.
param(
  [string]$Seed = (Join-Path $PSScriptRoot "..\seed"),
  [string]$Root = (Join-Path $PSScriptRoot "..\wwwroot"),
  [string]$Work = (Join-Path $PSScriptRoot "_work"),
  [string[]]$Only = @()
)
Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @'
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class Faint {
  // Light-grey, low-colour pixels that are not next to dark pixels: watermark text on a white background.
  // Silver highlights on ironwork sit next to dark metal, so they are kept.
  public static void Mark(Bitmap src, Bitmap mask) {
    int w = src.Width, h = src.Height;
    var d = src.LockBits(new Rectangle(0, 0, w, h), ImageLockMode.ReadOnly, PixelFormat.Format24bppRgb);
    var px = new byte[d.Stride * h]; Marshal.Copy(d.Scan0, px, 0, px.Length); src.UnlockBits(d);
    var cand = new bool[w * h]; var dark = new bool[w * h]; var white = new bool[w * h];
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
      int o = y * d.Stride + x * 3, b = px[o], g = px[o + 1], r = px[o + 2];
      int mx = Math.Max(r, Math.Max(g, b)), mn = Math.Min(r, Math.Min(g, b)), l = (r + g + b) / 3;
      cand[y * w + x] = l >= 150 && l <= 246 && mx - mn <= 28;
      dark[y * w + x] = l < 120 || mx - mn > 60;
      white[y * w + x] = l >= 247;
    }
    const int R = 4;   // distance to keep from dark / coloured pixels
    var near = new bool[w * h];
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) if (dark[y * w + x])
      for (int yy = Math.Max(0, y - R); yy <= Math.Min(h - 1, y + R); yy++)
        for (int xx = Math.Max(0, x - R); xx <= Math.Min(w - 1, x + R); xx++) near[yy * w + xx] = true;
    // share of pure white pixels around each pixel (integral image): watermark letters sit on white paper
    var ii = new int[(w + 1) * (h + 1)];
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++)
      ii[(y + 1) * (w + 1) + x + 1] = (white[y * w + x] ? 1 : 0) + ii[y * (w + 1) + x + 1] + ii[(y + 1) * (w + 1) + x] - ii[y * (w + 1) + x];
    const int Q = 8;
    using (var g = Graphics.FromImage(mask))
      for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        if (!cand[y * w + x] || near[y * w + x]) continue;
        int x0 = Math.Max(0, x - Q), y0 = Math.Max(0, y - Q), x1 = Math.Min(w, x + Q + 1), y1 = Math.Min(h, y + Q + 1);
        int s = ii[y1 * (w + 1) + x1] - ii[y0 * (w + 1) + x1] - ii[y1 * (w + 1) + x0] + ii[y0 * (w + 1) + x0];
        if (s * 100 >= 45 * (x1 - x0) * (y1 - y0)) g.FillRectangle(Brushes.White, x - 2, y - 2, 5, 5);
      }
  }
}
'@
$sure = '(?i)w{2,}|vv|http|\.(ru|com|bg|ua|net|org|pl|de|it|by|eu|info|biz)\b|@|©|\(c\)|\b\d{2,4}\s*[/.\-]\s*\d{1,2}\s*[/.\-]\s*\d{2,4}\b|\b\d{1,2}\s*:\s*\d{2}\b'
$word = '[A-Za-zА-Яа-яЁё]{4,}'
function Get-TextClass($t) { if ($t -match $sure) { 'sure' } elseif ($t -match $word) { 'maybe' } else { $null } }
function Test-Overlap($a, $b) { $a.x -lt $b.x + $b.w -and $b.x -lt $a.x + $a.w -and $a.y -lt $b.y + $b.h -and $b.y -lt $a.y + $a.h }

# ---- inputs
$photos = Get-Content (Join-Path $Seed 'photos.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$info = @{}; foreach ($p in $photos) { $info[$p.id] = $p }
$lines = @{}
foreach ($f in 'text-hits.json', 'text-hits-vertical.json') {
  $path = Join-Path $Seed $f; if (-not (Test-Path $path)) { continue }
  foreach ($h in ((Get-Content $path -Raw -Encoding UTF8 | ConvertFrom-Json) | ForEach-Object { $_ })) {
    if (-not $lines[$h.id]) { $lines[$h.id] = New-Object System.Collections.Generic.List[object] }
    foreach ($ln in $h.lines) { if ($f -eq 'text-hits.json' -or $ln.text -match '(?i)http|www|\.(com|ru|bg|net)\b') { $lines[$h.id].Add($ln) } }
  }
}
$approve = @{}; $skip = @{}; $boxes = @{}; $faint = @{}; $people = @{}; $polys = @{}; $crops = @{}
$rulesPath = Join-Path $Seed 'clean-rules.txt'
if (Test-Path $rulesPath) {
  foreach ($r in Get-Content $rulesPath -Encoding UTF8) {
    $r = ($r -replace '#.*$', '').Trim(); if (-not $r) { continue }
    $a = $r -split '\s+', 3
    switch ($a[0]) {
      'approve' { $approve[$a[1]] = if ($a.Count -gt 2) { $a[2] } else { '.' } }
      'skip'    { $skip[$a[1]] = $true }
      'faint'   { $faint[$a[1]] = $true }
      'people'  { $people[$a[1]] = $true }
      'poly'    { $pts = @($a[2] -split '\s+' | ForEach-Object { $xy = $_ -split ','; New-Object Drawing.PointF ([float]$xy[0]), ([float]$xy[1]) }); if (-not $polys[$a[1]]) { $polys[$a[1]] = @() }; $polys[$a[1]] += , $pts }
      'crop'    { $crops[$a[1]] = @($a[2] -split '\s+' | ForEach-Object { [double]$_ }) }
      'box'     { $v = @($a[2] -split '\s+' | ForEach-Object { [double]$_ }); if (-not $boxes[$a[1]]) { $boxes[$a[1]] = @() }; $boxes[$a[1]] += , $v }
    }
  }
}
$manualDir = Join-Path $Seed 'masks'
$manual = @{}; if (Test-Path $manualDir) { Get-ChildItem $manualDir -Filter *.png | ForEach-Object { $manual[$_.BaseName] = $_.FullName } }

$ids = @($lines.Keys) + @($boxes.Keys) + @($faint.Keys) + @($manual.Keys) + @($polys.Keys) + @($crops.Keys) | Select-Object -Unique | Sort-Object
if ($Only.Count) { $ids = $ids | Where-Object { $_ -in $Only } }
foreach ($d in 'in', 'mask') { $dd = Join-Path $Work $d; if (Test-Path $dd) { Remove-Item -Recurse -Force $dd }; New-Item -ItemType Directory -Force $dd | Out-Null }

$review = New-Object System.Collections.Generic.List[object]
$n = 0
foreach ($id in $ids) {
  if ($skip[$id] -or -not $info[$id]) { continue }
  $isSign = $info[$id].cat -eq 'signs'
  $sureL = @(); $maybeL = @(); $other = @()
  foreach ($ln in $(if ($lines[$id]) { $lines[$id].ToArray() } else { @() })) {
    if (-not $ln) { continue }
    $c = Get-TextClass $ln.text
    if ($c -eq 'sure') { $sureL += $ln }
    elseif ($c -eq 'maybe' -and -not $isSign -and $approve[$id] -and $ln.text -match $approve[$id]) { $sureL += $ln }
    elseif ($c -eq 'maybe') { $maybeL += $ln }
    else { $other += $ln }
  }
  # the other OCR language often reads the same stamp differently: take its overlapping box too
  foreach ($ln in @($maybeL) + @($other)) { if ($ln -and @($sureL | Where-Object { Test-Overlap $_ $ln }).Count) { $sureL += $ln } }
  $maybeL = @($maybeL | Where-Object { $_ -notin $sureL })
  $hasExtra = $boxes[$id] -or $faint[$id] -or $manual[$id] -or $polys[$id] -or $crops[$id]
  $review.Add([pscustomobject]@{ id = $id; sure = $sureL; maybe = $maybeL; boxes = @($boxes[$id]); faint = [bool]$faint[$id]; manual = [bool]$manual[$id] })
  if (-not $sureL.Count -and -not $hasExtra) { continue }

  # once a photo is installed by clean-photos.ps1, its untouched original is kept in _work\originals
  $bk = Join-Path $PSScriptRoot "_work\originals\$id.jpg"
  $src = New-Object Drawing.Bitmap $(if (Test-Path $bk) { $bk } else { [IO.Path]::GetFullPath((Join-Path $Root $info[$id].img)) })
  $m = New-Object Drawing.Bitmap $src.Width, $src.Height
  $g = [Drawing.Graphics]::FromImage($m); $g.Clear([Drawing.Color]::Black)
  foreach ($b in $sureL) {
    $pad = [math]::Max(4, [int]([math]::Min($b.w, $b.h) * 0.45))
    $g.FillRectangle([Drawing.Brushes]::White, $b.x - $pad, $b.y - $pad, $b.w + 2 * $pad, $b.h + 2 * $pad)
  }
  foreach ($v in @($boxes[$id])) { if ($v) { $g.FillRectangle([Drawing.Brushes]::White, [float]($v[0] * $src.Width), [float]($v[1] * $src.Height), [float](($v[2] - $v[0]) * $src.Width), [float](($v[3] - $v[1]) * $src.Height)) } }
  foreach ($pts in @($polys[$id])) { if ($pts) { $g.FillPolygon([Drawing.Brushes]::White, [Drawing.PointF[]]$pts) } }
  if ($manual[$id]) {
    $mm = [Drawing.Image]::FromFile($manual[$id])
    $ia = New-Object Drawing.Imaging.ImageAttributes
    $ia.SetColorKey([Drawing.Color]::FromArgb(0, 0, 0), [Drawing.Color]::FromArgb(40, 40, 40))   # black = keep
    $g.DrawImage($mm, (New-Object Drawing.Rectangle 0, 0, $src.Width, $src.Height), 0, 0, $mm.Width, $mm.Height, 'Pixel', $ia)
    $mm.Dispose()
  }
  $g.Dispose()
  if ($faint[$id]) { $rgb = $src.Clone((New-Object Drawing.Rectangle 0, 0, $src.Width, $src.Height), [Drawing.Imaging.PixelFormat]::Format24bppRgb); [Faint]::Mark($rgb, $m); $rgb.Dispose() }
  $m.Save((Join-Path $Work "mask\$id.png"), [Drawing.Imaging.ImageFormat]::Png); $m.Dispose()
  $src.Save((Join-Path $Work "in\$id.png"), [Drawing.Imaging.ImageFormat]::Png); $src.Dispose()
  $n++
}
[IO.File]::WriteAllText((Join-Path $Work 'crops.json'), (ConvertTo-Json $crops -Depth 3), (New-Object Text.UTF8Encoding $false))
[IO.File]::WriteAllText((Join-Path $Work 'review.json'), ($review | ConvertTo-Json -Depth 6), (New-Object Text.UTF8Encoding $false))
"masks=$n  photosWithText=$($review.Count)  people=$(@($people.Keys).Count)"
