using System.Text.RegularExpressions;
using System.Globalization;
using System.Net;
using System.Net.Mail;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace Sto12;

/// <summary>Small JSON-file store. Good enough for one shop; swap for a database later if needed.</summary>
public class Store
{
    public static readonly JsonSerializerOptions Json = new(JsonSerializerDefaults.Web) { WriteIndented = true };
    readonly object _lock = new();
    public string Root { get; }
    public Settings Settings { get; private set; }
    public List<Design> Designs { get; private set; }

    public Store(string root, string seedDir, ILogger log)
    {
        Root = root;
        Directory.CreateDirectory(Path.Combine(root, "inquiries"));
        Directory.CreateDirectory(Path.Combine(root, "uploads"));
        Directory.CreateDirectory(Path.Combine(root, "outbox"));

        Settings = Load<Settings>("settings.json") ?? new Settings();
        if (string.IsNullOrEmpty(Settings.AdminHash))
        {
            var pw = "sto12-" + Convert.ToHexString(RandomNumberGenerator.GetBytes(4)).ToLowerInvariant();
            SetPassword(pw);
            File.WriteAllText(Path.Combine(root, "admin-initial-password.txt"),
                $"Първоначална парола за панела: {pw}\r\nСменете я от Настройки и изтрийте този файл.\r\n");
            log.LogWarning("Shop Owner Panel initial password: {pw} (also in data/admin-initial-password.txt)", pw);
        }
        Designs = Load<List<Design>>("designs.json") ?? new();
        SeedDesigns(Path.Combine(seedDir, "photos.json"));
        SaveSettings();
    }

    T? Load<T>(string file)
    {
        var p = Path.Combine(Root, file);
        return File.Exists(p) ? JsonSerializer.Deserialize<T>(File.ReadAllText(p), Json) : default;
    }

    void Write(string file, object value)
    {
        var p = Path.Combine(Root, file);
        var tmp = p + ".tmp";
        File.WriteAllText(tmp, JsonSerializer.Serialize(value, value.GetType(), Json));
        File.Move(tmp, p, true);
    }

    void SeedDesigns(string manifest)
    {
        if (!File.Exists(manifest)) return;
        var known = Designs.Select(d => d.Id).ToHashSet();
        var arr = JsonNode.Parse(File.ReadAllText(manifest))!.AsArray();
        int added = 0;
        foreach (var n in arr)
        {
            var id = (string)n!["id"]!;
            if (known.Contains(id)) continue;
            Designs.Add(new Design
            {
                Id = id, Cat = (string)n["cat"]!, Sub = (string)n["sub"]!, Img = (string)n["img"]!,
                Thumb = (string)n["thumb"]!, W = (int)n["w"]!, H = (int)n["h"]!, Source = (string)n["source"]!,
                NeedsCleanup = false
            });
            added++;
        }
        if (added > 0) SaveDesigns();
    }

    public void SaveSettings() { lock (_lock) Write("settings.json", Settings); }
    public void SaveDesigns() { lock (_lock) Write("designs.json", Designs); }
    /// <summary>Adds to a copy of the list, so pages that are reading the old one at that moment are not disturbed.</summary>
    public void AddDesign(Design d) { lock (_lock) { Designs = [.. Designs, d]; Write("designs.json", Designs); } }
    /// <summary>The login and the list of categories are not part of what the panel sends; they stay as they are.</summary>
    public void ReplaceSettings(Settings s)
    {
        lock (_lock)
        {
            s.AdminHash = Settings.AdminHash; s.AdminSalt = Settings.AdminSalt;
            s.Site.AddedCategories = Settings.Site.AddedCategories; s.Site.RemovedCategories = Settings.Site.RemovedCategories;
            s.Site.SubNames = Settings.Site.SubNames;
            foreach (var id in s.Site.CategoryNames.Keys.Where(id => !Known(s.Site, id)).ToList()) s.Site.CategoryNames.Remove(id);
            s.Site.HiddenCategories.RemoveAll(id => !Known(s.Site, id));
            Settings = s; Write("settings.json", s);
        }
    }

    public void AddSubNames(Dictionary<string, string> more)
    {
        if (more.Count == 0) return;
        lock (_lock)
        {
            var all = new Dictionary<string, string>(Settings.Site.SubNames);
            foreach (var (bg, en) in more) all[bg] = en;
            Settings.Site.SubNames = all; Write("settings.json", Settings);
        }
    }

    // ----- categories: nothing is lost when one is removed; its designs remember it (FromCat) until it is put back -----
    // Lists are replaced, not changed, so pages that are reading them at that moment are not disturbed.
    static bool Known(SiteCfg site, string id) => Design.BuiltInCategories.Contains(id) || site.AddedCategories.Any(c => c.Id == id);

    public SiteCategory AddCategory(string bg, string en)
    {
        lock (_lock)
        {
            var site = Settings.Site;
            var c = new SiteCategory { Bg = bg, En = en, Id = SiteCategory.NewId(en != "" ? en : bg, id => Known(site, id) || Designs.Any(d => d.Cat == id || d.FromCat == id)) };
            site.AddedCategories = [.. site.AddedCategories, c];
            Write("settings.json", Settings);
            return c;
        }
    }

    /// <summary>Its designs move to another category, or (moveTo = null) leave the site together with it.</summary>
    public void RemoveCategory(string id, string? moveTo)
    {
        lock (_lock)
        {
            var site = Settings.Site;
            var changed = false;
            foreach (var d in Designs.Where(d => d.Cat == id && (moveTo != null || !d.Deleted)))
            {
                if (moveTo != null) d.Cat = moveTo; else d.Deleted = true;
                d.FromCat = id; changed = true;
            }
            if (changed) Write("designs.json", Designs);
            if (Design.BuiltInCategories.Contains(id) || Designs.Any(d => d.Cat == id || d.FromCat == id)) site.RemovedCategories = [.. site.RemovedCategories, id];
            else   // the owner's own and never used: there is nothing to put back
            {
                site.AddedCategories = site.AddedCategories.Where(c => c.Id != id).ToList();
                site.CategoryNames = site.CategoryNames.Where(x => x.Key != id).ToDictionary(x => x.Key, x => x.Value);
                site.HiddenCategories = site.HiddenCategories.Where(x => x != id).ToList();
            }
            Write("settings.json", Settings);
        }
    }

    public void RestoreCategory(string id)
    {
        lock (_lock)
        {
            var changed = false;
            foreach (var d in Designs.Where(d => d.FromCat == id))
            {
                if (d.Cat == id) d.Deleted = false; else d.Cat = id;
                d.FromCat = null; changed = true;
            }
            if (changed) Write("designs.json", Designs);
            Settings.Site.RemovedCategories = Settings.Site.RemovedCategories.Where(x => x != id).ToList();
            Write("settings.json", Settings);
        }
    }

    public void SetPassword(string pw)
    {
        var salt = RandomNumberGenerator.GetBytes(16);
        Settings.AdminSalt = Convert.ToBase64String(salt);
        Settings.AdminHash = Convert.ToBase64String(Rfc2898DeriveBytes.Pbkdf2(pw, salt, 100_000, HashAlgorithmName.SHA256, 32));
    }

    public bool CheckPassword(string pw)
    {
        var salt = Convert.FromBase64String(Settings.AdminSalt);
        var h = Rfc2898DeriveBytes.Pbkdf2(pw, salt, 100_000, HashAlgorithmName.SHA256, 32);
        return CryptographicOperations.FixedTimeEquals(h, Convert.FromBase64String(Settings.AdminHash));
    }

    // ----- inquiries: one folder per inquiry -----
    public string InquiryDir(string id) => Path.Combine(Root, "inquiries", id);

    public string NextInquiryId()
    {
        lock (_lock)
        {
            var year = DateTime.Now.Year;
            var n = Directory.GetDirectories(Path.Combine(Root, "inquiries"), $"{year}-*").Length + 1;
            string id;
            do { id = $"{year}-{n:D4}"; n++; } while (Directory.Exists(InquiryDir(id)));
            Directory.CreateDirectory(InquiryDir(id));
            return id;
        }
    }

    public void SaveInquiry(Inquiry q) { lock (_lock) Write(Path.Combine("inquiries", q.Id, "inquiry.json"), q); }

    /// <summary>Reads, changes and saves an order in one step, so the customer and the Shop Owner cannot overwrite each other. Saves only when change returns true.</summary>
    public Inquiry? UpdateInquiry(string id, Func<Inquiry, bool> change)
    {
        lock (_lock)
        {
            var q = GetInquiry(id);
            if (q != null && change(q)) SaveInquiry(q);
            return q;
        }
    }

    public Inquiry? GetInquiry(string id)
    {
        if (!System.Text.RegularExpressions.Regex.IsMatch(id, @"^\d{4}-\d{4}$")) return null;
        var p = Path.Combine(InquiryDir(id), "inquiry.json");
        if (!File.Exists(p)) return null;
        try { return JsonSerializer.Deserialize<Inquiry>(File.ReadAllText(p), Json); }
        catch (Exception ex) when (ex is JsonException or IOException)
        {
            // one unreadable file must not hide the other orders, and this one stays visible too
            return new Inquiry
            {
                Id = id, Created = Directory.GetCreationTime(InquiryDir(id)), Status = "damaged",
                Files = Directory.GetFiles(InquiryDir(id)).Select(f => Path.GetFileName(f)!).ToList(),
                Warnings = { "Файлът на поръчката не може да бъде прочетен. Отворете inquiry.json от списъка с файлове, за да видите данните." }
            };
        }
    }

    public List<Inquiry> ListInquiries() =>
        Directory.GetDirectories(Path.Combine(Root, "inquiries"))
            .Select(d => GetInquiry(Path.GetFileName(d))).Where(q => q != null).Select(q => q!)
            .OrderByDescending(q => q.Created).ToList();
}

public static class Pricing
{
    public static double DistanceKm(double lat1, double lng1, double lat2, double lng2)
    {
        double R = 6371, dLat = (lat2 - lat1) * Math.PI / 180, dLng = (lng2 - lng1) * Math.PI / 180;
        double a = Math.Sin(dLat / 2) * Math.Sin(dLat / 2) +
                   Math.Cos(lat1 * Math.PI / 180) * Math.Cos(lat2 * Math.PI / 180) * Math.Sin(dLng / 2) * Math.Sin(dLng / 2);
        return 2 * R * Math.Asin(Math.Sqrt(a));
    }

    /// <summary>Placeholder cost model; every rate is editable in the panel. Quoted = Cost × Markup.</summary>
    public static PriceResult Quote(Settings s, PriceRequest req)
    {
        var r = s.Rates; var bom = (req.Bom ?? new Bom()).Clean();
        var profiles = s.Profiles.ToDictionary(p => p.Id);
        double kg = 0, area = 0; int bends = 0;
        foreach (var l in bom.Lines)
        {
            if (!profiles.TryGetValue(l.Profile, out var p)) continue;
            var qty = Math.Clamp(l.Qty, 0, 10000); var len = Math.Clamp(l.Len, 0, 50000);
            kg += p.KgPerM() * len / 1000 * qty;
            area += p.Perimeter() * len / 1e6 * qty;
            if (l.Bent) bends += qty;
        }
        foreach (var sh in bom.Sheets.Where(x => x.Length >= 2))
        {
            kg += sh[0] * sh[1] * 7.85; // m² × mm × 7.85 kg
            area += sh[0] * 2;
        }
        var factor = r.PatternFactor.GetValueOrDefault(bom.Pattern, 1m);
        decimal material = (decimal)kg * r.SteelPerKg * (1 + r.WastePct / 100);
        decimal labour = (r.SetupFee + bom.Cuts * r.PerCut + bom.Welds * r.PerWeld + bends * r.PerBend) * factor;
        decimal finish = (decimal)area * r.FinishPerM2.GetValueOrDefault(bom.Finish, 0m);
        decimal extras = bom.Extras.Sum(e => r.Extras.GetValueOrDefault(e.Key, 0m) * Math.Clamp(e.Value, 0, 10000));
        decimal cost = material + labour + finish + extras;
        decimal price = Math.Ceiling(cost * r.Markup);
        bool min = false;
        if (price < r.MinOrder) { price = r.MinOrder; min = true; }

        decimal? install = null; double? km = null;
        if (req.Installation)
        {
            var i = r.Install;
            decimal travel = 0;
            if (req.Lat is double la && req.Lng is double ln)
            {
                km = Math.Round(DistanceKm(s.Shop.Lat, s.Shop.Lng, la, ln) * i.RoadFactor, 1);
                travel = (decimal)km.Value * 2 * i.PerKm;
            }
            var icost = i.Base + (decimal)(bom.LengthMm / 1000) * i.PerMeter + (decimal)kg * i.PerKg + travel + bom.Footings * i.PerFooting;
            install = Math.Ceiling(icost * r.Markup);
        }
        return new PriceResult(price, min, Math.Round(kg, 1), Math.Round(area, 2), install, km, price + (install ?? 0));
    }
}

/// <summary>Writes an AutoCAD R12 ASCII DXF (opens in AutoCAD, LibreCAD, QCAD, DraftSight).</summary>
public static class Dxf
{
    static readonly CultureInfo C = CultureInfo.InvariantCulture;
    static readonly (string name, int color)[] Layers = [("POSTS", 1), ("FRAME", 5), ("INFILL", 3), ("ORNAMENT", 6), ("SITE", 8), ("TEXT", 7)];

    public static string Build(Inquiry q, JsonNode? model, Settings s)
    {
        var sb = new StringBuilder();
        void P(int code, string v) { sb.Append(code).Append("\r\n").Append(v).Append("\r\n"); }
        void N(int code, double v) => P(code, v.ToString("0.###", C));
        void Line(string layer, double x1, double y1, double x2, double y2)
        { P(0, "LINE"); P(8, layer); N(10, x1); N(20, y1); N(30, 0); N(11, x2); N(21, y2); N(31, 0); }
        void Text(string layer, double x, double y, double h, string t)
        { P(0, "TEXT"); P(8, layer); N(10, x); N(20, y); N(30, 0); N(40, h); P(1, Translit(t)); }

        P(0, "SECTION"); P(2, "HEADER"); P(9, "$INSUNITS"); P(70, "4"); P(0, "ENDSEC");
        P(0, "SECTION"); P(2, "TABLES"); P(0, "TABLE"); P(2, "LAYER"); P(70, "6");
        foreach (var (name, color) in Layers)
        { P(0, "LAYER"); P(2, name); P(70, "0"); P(62, color.ToString()); P(6, "CONTINUOUS"); }
        P(0, "ENDTAB"); P(0, "ENDSEC");
        P(0, "SECTION"); P(2, "ENTITIES");

        // the size of the ironwork itself (outer edges; heights from the ground) and of everything drawn, walls included
        double minX = double.MaxValue, maxX = double.MinValue, minY = 0, maxY = 0, allX = 0, lowX = 0, lowY = 0;
        var members = model?["members"]?.AsArray();
        if (members != null)
        {
            foreach (var m in members)
            {
                if (m == null) continue;
                var layer = (In.Str(m["layer"]) ?? "").ToUpperInvariant();
                if (!Layers.Any(l => l.name == layer)) layer = "INFILL";
                var w = In.Num(m["w"], 10_000);
                var pts = m["pts"]?.AsArray().Select(p => (x: (double)p![0]!, y: (double)p[1]!)).ToList();
                if (pts == null || pts.Count < 2) continue;
                foreach (var p in pts) { allX = Math.Max(allX, p.x); lowX = Math.Min(lowX, p.x); lowY = Math.Min(lowY, p.y); }
                if (layer != "SITE") for (int i = 1; i < pts.Count; i++)
                {
                    var (a, b) = (pts[i - 1], pts[i]);
                    double L = Math.Sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y)); if (L < 1e-6) continue;
                    double hx = Math.Abs(b.y - a.y) / L * w / 2, hy = Math.Abs(b.x - a.x) / L * w / 2;
                    minX = Math.Min(minX, Math.Min(a.x, b.x) - hx); maxX = Math.Max(maxX, Math.Max(a.x, b.x) + hx);
                    minY = Math.Min(minY, Math.Min(a.y, b.y) - hy); maxY = Math.Max(maxY, Math.Max(a.y, b.y) + hy);
                }
                if (In.Str(m["kind"]) == "bar" && pts.Count == 2 && w > 0)
                {
                    // draw the bar outline (true width), not just its centre line
                    var (a, b) = (pts[0], pts[1]);
                    double dx = b.x - a.x, dy = b.y - a.y, L = Math.Sqrt(dx * dx + dy * dy);
                    if (L < 1e-6) continue;
                    double nx = -dy / L * w / 2, ny = dx / L * w / 2;
                    Line(layer, a.x + nx, a.y + ny, b.x + nx, b.y + ny);
                    Line(layer, a.x - nx, a.y - ny, b.x - nx, b.y - ny);
                    Line(layer, a.x + nx, a.y + ny, a.x - nx, a.y - ny);
                    Line(layer, b.x + nx, b.y + ny, b.x - nx, b.y - ny);
                }
                else
                {
                    for (int i = 1; i < pts.Count; i++) Line(layer, pts[i - 1].x, pts[i - 1].y, pts[i].x, pts[i].y);
                }
            }
            // overall dimensions, beside everything drawn
            if (minX > maxX) minX = maxX = 0;
            lowX = Math.Min(lowX, minX); allX = Math.Max(allX, maxX); lowY = Math.Min(lowY, minY);
            double dy0 = lowY - 150;
            Line("TEXT", minX, dy0, maxX, dy0);
            Line("TEXT", minX, dy0 - 40, minX, dy0 + 40); Line("TEXT", maxX, dy0 - 40, maxX, dy0 + 40);
            Text("TEXT", (minX + maxX) / 2 - 150, dy0 + 30, 50, $"{maxX - minX:0} mm");
            double dx0 = allX + 200;
            Line("TEXT", dx0, minY, dx0, maxY);
            Text("TEXT", dx0 + 30, (minY + maxY) / 2, 50, $"{maxY - minY:0} mm");
        }

        // title block + cut list under the drawing
        double ty = lowY - 400; double tx = lowX;
        Text("TEXT", tx, ty, 80, $"{s.Shop.Name} - Inquiry {q.Id} - {q.Created:yyyy-MM-dd}"); ty -= 140;
        if (q.Bom?["summary"] is JsonArray summary) foreach (var line in summary) { Text("TEXT", tx, ty, 45, In.Str(line) ?? ""); ty -= 75; }
        ty -= 40;
        Text("TEXT", tx, ty, 55, "CUT LIST: profile | length mm | qty | cut angles | note"); ty -= 90;
        if (q.Bom?["cutList"] is JsonArray cuts) foreach (var c in cuts)
            {
                var width = In.Num(c!["width"], 1e6);
                Text("TEXT", tx, ty, 42, $"{In.Str(c["profile"])} | {(width > 0 ? $"{width:0} x " : "")}{In.Num(c["len"], 1e6):0} | {c["qty"]} | {(In.Str(c["angles"]) is { Length: > 0 } angles ? angles : "-")} | {In.Str(c["role"])}");
                ty -= 70;
            }
        ty -= 40;
        Text("TEXT", tx, ty, 50, $"Welds: {q.Bom?["welds"]}   Cuts: {q.Bom?["cuts"]}   Weight: {q.WeightKg:0.0} kg"); ty -= 80;
        P(0, "ENDSEC"); P(0, "EOF");
        return sb.ToString();
    }

    // R12 DXF has no reliable Unicode; keep Bulgarian readable in Latin letters.
    static readonly Dictionary<char, string> Map = new()
    {
        ['а']="a",['б']="b",['в']="v",['г']="g",['д']="d",['е']="e",['ж']="zh",['з']="z",['и']="i",['й']="y",['к']="k",['л']="l",['м']="m",
        ['н']="n",['о']="o",['п']="p",['р']="r",['с']="s",['т']="t",['у']="u",['ф']="f",['х']="h",['ц']="ts",['ч']="ch",['ш']="sh",['щ']="sht",
        ['ъ']="a",['ь']="y",['ю']="yu",['я']="ya",['×']="x",['ø']="D",['°']="deg",['–']="-",['—']="-",['€']="EUR",
        ['ы']="i",['э']="e",['ё']="e",['ѝ']="i",['№']="No",['²']="2",['³']="3",['≈']="~",['…']="...",['·']="-",['•']="-",
        ['„']="\"",['“']="\"",['”']="\"",['’']="'",['‘']="'",['\u00a0']=" "
    };   // small letters only: Translit looks every character up in lower case
    public static string Translit(string s)
    {
        var sb = new StringBuilder();
        foreach (var ch in s)
        {
            var lower = char.ToLowerInvariant(ch);
            if (Map.TryGetValue(lower, out var t)) sb.Append(char.IsUpper(ch) && t.Length > 0 ? char.ToUpperInvariant(t[0]) + t[1..] : t);
            else if (ch < 128) sb.Append(char.IsControl(ch) ? ' ' : ch);   // a line break would split the DXF record
            else sb.Append('?');
        }
        return sb.ToString();
    }
}

public record MailFailure(DateTime At, string To, string Error);

public class Mailer(Store store, ILogger<Mailer> log)
{
    const long MaxAttach = 15_000_000;   // mail services refuse bigger letters
    /// <summary>The last letter that could not be sent, shown in the panel; null once sending works again.</summary>
    public MailFailure? Failure { get; private set; }

    /// <summary>Whether a mail server is filled in at all.</summary>
    public bool Ready => !string.IsNullOrWhiteSpace(store.Settings.Smtp.Host);

    async Task Keep(string to, string subject, string body, IEnumerable<string> attachments)
    {
        try
        {
            var file = Path.Combine(store.Root, "outbox", $"{DateTime.Now:yyyyMMdd-HHmmss}-{Guid.NewGuid():N}.txt");
            await File.WriteAllTextAsync(file, $"To: {to}\r\nSubject: {subject}\r\nAttachments: {string.Join(", ", attachments.Select(Path.GetFileName))}\r\n\r\n{body}");
            log.LogInformation("Email saved to {file}", file);
        }
        catch (Exception e) { log.LogError(e, "Email to {to} could not be saved in data/outbox", to); }
    }

    static async Task Deliver(SmtpCfg smtp, string to, string subject, string text, IEnumerable<string> files, TimeSpan max)
    {
        using var msg = new MailMessage(string.IsNullOrEmpty(smtp.From) ? smtp.User : smtp.From, to, subject, text);
        foreach (var a in files) msg.Attachments.Add(new Attachment(a));
        using var client = new SmtpClient(smtp.Host, smtp.Port) { EnableSsl = smtp.Ssl, Credentials = new NetworkCredential(smtp.User, smtp.Password) };
        using var limit = new CancellationTokenSource(max);   // a wrong port would otherwise wait for ever
        await client.SendMailAsync(msg, limit.Token);
    }

    /// <summary>Sends a test letter with settings that are not saved yet. Null when the mail server took it, else "login", "server" or "other" and what it said.</summary>
    public async Task<(string error, string detail)?> Test(SmtpCfg smtp, string to, string subject, string text)
    {
        try { await Deliver(smtp, to, subject, text, [], TimeSpan.FromSeconds(25)); Failure = null; return null; }
        catch (Exception e)
        {
            var why = Why(e); log.LogWarning("Test letter failed ({kind}): {why}", why.error, why.detail);
            return why;
        }
    }

    /// <summary>"server" (no connection), "login" (user or password refused) or "other", with the technical message.</summary>
    static (string error, string detail) Why(Exception e)
    {
        var all = new List<Exception>(); for (Exception? x = e; x != null; x = x.InnerException) all.Add(x);
        var detail = all.Count > 1 ? all[1].Message : e.Message;
        if (all.Any(x => x is OperationCanceledException or System.Net.Sockets.SocketException)) return ("server", detail);
        // after a wrong password Gmail closes the connection, which SmtpClient reports only as a reading error
        var login = e is SmtpException { StatusCode: SmtpStatusCode.MustIssueStartTlsFirst or SmtpStatusCode.ClientNotPermitted }
            || all.Skip(1).Any(x => x is IOException) || Regex.IsMatch(e.Message, @"\b53[45]\b|5\.7\.\d|authenticat", RegexOptions.IgnoreCase);
        return (login ? "login" : "other", detail);
    }

    /// <summary>Sends via SMTP. When that is not configured or fails, a copy is kept in data/outbox so nothing is lost. False when sending failed.</summary>
    public async Task<bool> Send(string to, string subject, string body, IEnumerable<string> attachments)
    {
        var smtp = store.Settings.Smtp;
        subject = In.OneLine(subject);
        if (string.IsNullOrWhiteSpace(smtp.Host) || string.IsNullOrWhiteSpace(to)) { await Keep(to, subject, body, attachments); return true; }
        try
        {
            long size = 0; var left = new List<string>(); var fit = new List<string>();
            foreach (var a in attachments) { var n = new FileInfo(a).Length; if (size + n > MaxAttach) left.Add(Path.GetFileName(a)); else { size += n; fit.Add(a); } }
            var text = left.Count == 0 ? body : body + $"\n\nТвърде големи за имейл, вижте ги в панела: {string.Join(", ", left)}";
            await Deliver(smtp, to, subject, text, fit, TimeSpan.FromMinutes(2));
            Failure = null;
            return true;
        }
        catch (Exception e)
        {
            log.LogError(e, "Email to {to} failed", to);
            var (kind, detail) = Why(e);
            Failure = new MailFailure(DateTime.Now, to, kind == "server" ? "Няма връзка с пощенския сървър." : kind == "login" ? "Пощата не прие потребителя или паролата." : detail);
            await Keep(to, subject, body, attachments);
            return false;
        }
    }
}
