# Builds the web catalogue from the original photo folder.
#  - finds near-duplicate photos (perceptual dHash) and keeps the largest of each group
#  - fixes EXIF rotation, converts BMP/GIF to JPG, never upscales
#  - writes full images (max 1400px) and thumbnails (max 480px) under wwwroot/img/catalog
#  - writes wwwroot/data/photos.json (the manifest the server seeds Designs from)
# Run from Windows PowerShell 5.1:  powershell -ExecutionPolicy Bypass -File tools\process-photos.ps1
param(
  [string]$Source = (Join-Path $PSScriptRoot "..\..\Father project pics\Ковано желязо"),
  [string]$Out = (Join-Path $PSScriptRoot "..\wwwroot\img\catalog"),
  [string]$Manifest = (Join-Path $PSScriptRoot "..\seed\photos.json"),
  [int]$Threshold = 5,
  [string]$Cleaned = (Join-Path $PSScriptRoot "..\seed\cleaned")
)

$code = @'
using System;
using System.IO;
using System.Linq;
using System.Text;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Collections.Generic;

public static class PhotoPipe {
  class Item { public string Path, Cat, Sub; public ulong Hash; public int W, H; public bool Camera; public int Parent; }

  static Bitmap Load(string p, out bool camera) {
    camera = false;
    var ms = new MemoryStream(File.ReadAllBytes(p));
    using (var img = Image.FromStream(ms)) {
      int orient = 1;
      try {
        if (img.PropertyIdList.Contains(0x010F)) camera = true;
        if (img.PropertyIdList.Contains(0x0112)) orient = img.GetPropertyItem(0x0112).Value[0];
      } catch { }
      var bmp = new Bitmap(img.Width, img.Height, PixelFormat.Format24bppRgb);
      using (var g = Graphics.FromImage(bmp)) { g.Clear(Color.White); g.DrawImage(img, 0, 0, img.Width, img.Height); }
      if (orient == 3) bmp.RotateFlip(RotateFlipType.Rotate180FlipNone);
      else if (orient == 6) bmp.RotateFlip(RotateFlipType.Rotate90FlipNone);
      else if (orient == 8) bmp.RotateFlip(RotateFlipType.Rotate270FlipNone);
      return bmp;
    }
  }

  static Bitmap Resize(Bitmap src, int w, int h) {
    var b = new Bitmap(w, h, PixelFormat.Format24bppRgb);
    using (var g = Graphics.FromImage(b)) {
      g.InterpolationMode = InterpolationMode.HighQualityBicubic;
      g.PixelOffsetMode = PixelOffsetMode.HighQuality;
      g.SmoothingMode = SmoothingMode.HighQuality;
      g.DrawImage(src, 0, 0, w, h);
    }
    return b;
  }

  static ulong DHash(Bitmap src) {
    using (var s = Resize(src, 9, 8)) {
      ulong h = 0; int bit = 0;
      for (int y = 0; y < 8; y++)
        for (int x = 0; x < 8; x++) {
          var a = s.GetPixel(x, y); var c = s.GetPixel(x + 1, y);
          double ga = a.R * .299 + a.G * .587 + a.B * .114, gc = c.R * .299 + c.G * .587 + c.B * .114;
          if (ga > gc) h |= 1UL << bit;
          bit++;
        }
      return h;
    }
  }

  static int Pop(ulong v) { int c = 0; while (v != 0) { v &= v - 1; c++; } return c; }

  static void SaveJpg(Bitmap src, int maxEdge, string path) {
    double k = Math.Min(1.0, (double)maxEdge / Math.Max(src.Width, src.Height));
    int w = Math.Max(1, (int)Math.Round(src.Width * k)), h = Math.Max(1, (int)Math.Round(src.Height * k));
    var enc = ImageCodecInfo.GetImageEncoders().First(e => e.MimeType == "image/jpeg");
    var ps = new EncoderParameters(1); ps.Param[0] = new EncoderParameter(System.Drawing.Imaging.Encoder.Quality, 84L);
    if (k >= 1.0) { src.Save(path, enc, ps); return; }
    using (var r = Resize(src, w, h)) r.Save(path, enc, ps);
  }

  static string J(string s) {
    var sb = new StringBuilder("\"");
    foreach (var ch in s) {
      if (ch == '"' || ch == '\\') sb.Append('\\').Append(ch);
      else if (ch < 32) sb.AppendFormat("\\u{0:x4}", (int)ch);
      else sb.Append(ch);
    }
    return sb.Append('"').ToString();
  }

  static int Find(List<Item> a, int i) { while (a[i].Parent != i) { a[i].Parent = a[a[i].Parent].Parent; i = a[i].Parent; } return i; }

  public static string Run(string source, string outDir, string manifest, int threshold, Dictionary<string, string> slugs, string cleaned) {
    var exts = new[] { ".jpg", ".jpeg", ".bmp", ".gif", ".png" };
    var files = Directory.GetFiles(source, "*", SearchOption.AllDirectories)
      .Where(f => exts.Contains(Path.GetExtension(f).ToLowerInvariant())).OrderBy(f => f, StringComparer.Ordinal).ToList();
    var items = new List<Item>(); int failed = 0;
    foreach (var f in files) {
      var rel = f.Substring(source.Length).TrimStart('\\', '/');
      var parts = rel.Split('\\', '/');
      if (parts.Length < 2) continue;
      try {
        bool cam;
        using (var b = Load(f, out cam)) {
          items.Add(new Item { Path = f, Cat = parts[0], Sub = string.Join(" / ", parts.Skip(1).Take(parts.Length - 2)), Hash = DHash(b), W = b.Width, H = b.Height, Camera = cam, Parent = items.Count });
        }
      } catch { failed++; }
    }
    for (int i = 0; i < items.Count; i++)
      for (int j = i + 1; j < items.Count; j++) {
        if (Pop(items[i].Hash ^ items[j].Hash) > threshold) continue;
        double ra = (double)items[i].W / items[i].H, rb = (double)items[j].W / items[j].H;
        if (Math.Abs(ra - rb) / Math.Max(ra, rb) > 0.12) continue;
        int a = Find(items, i), b = Find(items, j); if (a != b) items[b].Parent = a;
      }
    var groups = items.Select((it, i) => new { it, root = Find(items, i) }).GroupBy(x => x.root).ToList();
    var keep = groups.Select(g => new { best = g.OrderByDescending(x => (long)x.it.W * x.it.H).First().it, n = g.Count() })
      .OrderBy(x => x.best.Path, StringComparer.Ordinal).ToList();

    Directory.CreateDirectory(outDir);
    var sb = new StringBuilder("[\n"); int id = 0; bool first = true;
    foreach (var k in keep) {
      id++;
      string slug; if (!slugs.TryGetValue(k.best.Cat, out slug)) slug = "other";
      var dir = Path.Combine(outDir, slug); var tdir = Path.Combine(dir, "t");
      Directory.CreateDirectory(tdir);
      var name = id.ToString("D4") + ".jpg";
      int w, h;
      try {
        bool cam;
        // a cleaned version (watermark / people removed, see tools/clean-photos.ps1) replaces the original
        var cl = Path.Combine(cleaned, "d" + id.ToString("D4") + ".jpg");
        using (var b = File.Exists(cl) ? new Bitmap(cl) : Load(k.best.Path, out cam)) {
          SaveJpg(b, 1400, Path.Combine(dir, name));
          SaveJpg(b, 480, Path.Combine(tdir, name));
          w = k.best.W; h = k.best.H;
        }
      } catch { failed++; continue; }
      if (!first) sb.Append(",\n"); first = false;
      sb.AppendFormat("{{\"id\":\"d{0:D4}\",\"cat\":{1},\"sub\":{2},\"img\":{3},\"thumb\":{4},\"w\":{5},\"h\":{6},\"camera\":{7},\"dupes\":{8},\"source\":{9}}}",
        id, J(slug), J(k.best.Sub), J("img/catalog/" + slug + "/" + name), J("img/catalog/" + slug + "/t/" + name),
        w, h, k.best.Camera ? "true" : "false", k.n - 1, J(k.best.Path.Substring(source.Length).TrimStart('\\')));
    }
    sb.Append("\n]\n");
    Directory.CreateDirectory(Path.GetDirectoryName(manifest));
    File.WriteAllText(manifest, sb.ToString(), new UTF8Encoding(false));
    return string.Format("files={0} read={1} unique={2} duplicatesDropped={3} failed={4}", files.Count, items.Count, keep.Count, items.Count - keep.Count, failed);
  }
}
'@

Add-Type -TypeDefinition $code -ReferencedAssemblies System.Drawing, System.Core

$slugs = New-Object 'System.Collections.Generic.Dictionary[string,string]'
@{
  "ВИНАРНИЦИ" = "wine-racks"; "ДЕКОРАЦИИ" = "decorations"; "ЗАКАЧАЛКИ" = "hooks"; "КОРНИЗИ" = "curtain-rods";
  "ЛАМПИ" = "lamps"; "МАСИ" = "tables"; "ОГЛЕДАЛА" = "mirrors"; "ОГРАДИ" = "fences-gates"; "ПАНА" = "panels";
  "ПАРАПЕТИ" = "railings"; "ПРИБОРИ И РЕШЕТКИ ЗА КАМИНА" = "fireplace"; "СПАЛНИ" = "beds";
  "СТЕЛАЖИ И КОНЗОЛИ" = "shelves"; "СТОЛОВЕ ПЕЙКИ" = "seating"; "ТАБЕЛИ" = "signs"; "ЦВЕТАРНИЦИ" = "plant-stands"; "ШЕЗЛОНГ" = "loungers"
}.GetEnumerator() | ForEach-Object { $slugs[$_.Key] = $_.Value }

$src = (Resolve-Path $Source).Path
if (Test-Path $Out) { Remove-Item -Recurse -Force $Out }
[PhotoPipe]::Run($src, [IO.Path]::GetFullPath($Out), [IO.Path]::GetFullPath($Manifest), $Threshold, $slugs, [IO.Path]::GetFullPath($Cleaned))
