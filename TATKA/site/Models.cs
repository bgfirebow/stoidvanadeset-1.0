using System.Text.Json;
using System.Text.Json.Nodes;

namespace Sto12;

// ---------- Settings (edited in the Shop Owner Panel) ----------

public class Settings
{
    public ShopInfo Shop { get; set; } = new();
    public Rates Rates { get; set; } = new();
    public List<Profile> Profiles { get; set; } = Defaults.Profiles();
    public TemplateCfg Fence { get; set; } = Defaults.FenceCfg();
    public TemplateCfg Railing { get; set; } = Defaults.RailingCfg();
    public SmtpCfg Smtp { get; set; } = new();
    public SiteCfg Site { get; set; } = new();
    public string AdminSalt { get; set; } = "";
    public string AdminHash { get; set; } = "";

    /// <summary>Makes settings sent by the panel safe to use: a missing or impossible part keeps its previous value.</summary>
    public Settings Clean(Settings old)
    {
        static string T(string? v, int n = 200) { v = In.OneLine(v); return v.Length > n ? v[..n] : v; }
        if (Rates is not { Install: not null, FinishPerM2: not null, Extras: not null, PatternFactor: not null }) Rates = old.Rates;
        Profiles = Profiles == null ? old.Profiles
            : Profiles.Where(p => p?.Roles != null && !string.IsNullOrWhiteSpace(p.Id)).GroupBy(p => p.Id).Select(g => g.First()).ToList();
        Fence ??= old.Fence; Railing ??= old.Railing;
        Site = (Site ?? old.Site).Clean();

        Smtp ??= old.Smtp;
        if (Smtp.Password == "********") Smtp.Password = old.Smtp.Password;
        Smtp.Password ??= ""; Smtp.Host = T(Smtp.Host); Smtp.User = T(Smtp.User); Smtp.From = T(Smtp.From);
        if (Smtp.Port is < 1 or > 65535) Smtp.Port = old.Smtp.Port;
        Smtp.Fill();

        Shop ??= old.Shop;
        Shop.Name = T(Shop.Name, 80) is { Length: > 0 } name ? name : old.Shop.Name;
        Shop.Email = T(Shop.Email); Shop.NotifyEmail = T(Shop.NotifyEmail);
        Shop.AddressBg = T(Shop.AddressBg); Shop.AddressEn = T(Shop.AddressEn); Shop.HoursBg = T(Shop.HoursBg).TrimEnd(',', ' '); Shop.HoursEn = T(Shop.HoursEn).TrimEnd(',', ' ');
        Shop.Phones = (Shop.Phones ?? old.Shop.Phones).Where(p => !string.IsNullOrWhiteSpace(p?.Number))
            .Select(p => new ShopPhone { Number = T(p.Number, 40), NameBg = T(p.NameBg, 80), NameEn = T(p.NameEn, 80) }).ToList();
        if (!In.OnMap(Shop.Lat, Shop.Lng)) { Shop.Lat = old.Shop.Lat; Shop.Lng = old.Shop.Lng; }
        Shop.SiteUrl = ShopInfo.CleanUrl(Shop.SiteUrl);
        return this;
    }
}

/// <summary>Reads values sent by a browser without trusting their type: a wrong type gives null, never an error.</summary>
public static class In
{
    public static string? Str(JsonNode? n) => n is JsonValue v && v.TryGetValue(out string? s) ? s : null;
    public static bool? Bool(JsonNode? n) => n is JsonValue v && v.TryGetValue(out bool b) ? b : null;
    public static double Num(JsonNode? n, double max) => n is JsonValue v && v.TryGetValue(out double d) && double.IsFinite(d) ? Math.Clamp(d, 0, max) : 0;
    /// <summary>One line of plain text: line breaks and other control characters become spaces.</summary>
    public static string OneLine(string? s) => new string((s ?? "").Select(c => char.IsControl(c) ? ' ' : c).ToArray()).Trim();
    /// <summary>A real place; 0 stands for "left empty".</summary>
    public static bool OnMap(double? lat, double? lng) => lat is >= -90 and <= 90 and not 0 && lng is >= -180 and <= 180 and not 0;
}

/// <summary>What the Shop Owner can change on the public site from the panel (tab "Сайт"), without touching the code.</summary>
public class SiteCfg
{
    /// <summary>Site texts that replace the built-in ones; an empty text means "use the built-in one".</summary>
    public Dictionary<string, TwoLang> Texts { get; set; } = new();
    /// <summary>Category names that replace the built-in ones.</summary>
    public Dictionary<string, TwoLang> CategoryNames { get; set; } = new();
    /// <summary>Categories (with all their designs) not shown on the site.</summary>
    public List<string> HiddenCategories { get; set; } = new();
    /// <summary>Categories the owner added. This list and the next one change only through the store (AddCategory …), not with the other settings.</summary>
    public List<SiteCategory> AddedCategories { get; set; } = new();
    /// <summary>Categories the owner removed, built-in or added. They can be put back together with their designs (Design.FromCat).</summary>
    public List<string> RemovedCategories { get; set; } = new();
    /// <summary>English names of the kinds (Design.Sub) the owner typed; filled in by the translator, not by the panel.</summary>
    public Dictionary<string, string> SubNames { get; set; } = new();
    public bool AnnouncementOn { get; set; }
    public TwoLang Announcement { get; set; } = new();
    /// <summary>Colour of buttons and links, #rrggbb.</summary>
    public string Accent { get; set; } = DefaultAccent;
    /// <summary>Photo behind the home page title; empty = a collage from the catalogue.</summary>
    public string HeroImage { get; set; } = "";
    public bool ShowHow { get; set; } = true;
    public bool ShowMap { get; set; } = true;

    public const string DefaultAccent = "#b0532a";
    /// <summary>The texts that may be changed (keys in wwwroot/js/common.js).</summary>
    static readonly HashSet<string> Editable = new() { "hero_title", "hero_lead", "hero_cta_catalog", "cats_title", "cats_lead",
        "how_title", "how_1", "how_2", "how_3", "how_4", "contact_title", "footer_rights", "inq_lead" };

    /// <summary>Every category a design can be in now.</summary>
    public HashSet<string> ActiveCategories() => [.. Design.BuiltInCategories.Concat(AddedCategories.Select(c => c.Id)).Except(RemovedCategories)];
    /// <summary>The categories visitors see.</summary>
    public HashSet<string> ShownCategories() => [.. ActiveCategories().Except(HiddenCategories)];

    /// <summary>Plain text only (no HTML), known keys only, sensible lengths.</summary>
    public SiteCfg Clean()
    {
        static TwoLang C(TwoLang? t, int n) => new() { Bg = One(t?.Bg, n), En = One(t?.En, n) };
        static string One(string? v, int n) { v = (v ?? "").Replace("<", "").Replace(">", "").Trim(); return v.Length > n ? v[..n] : v; }
        static Dictionary<string, TwoLang> D(Dictionary<string, TwoLang>? d, Func<string, bool> ok, int n) =>
            (d ?? new()).Where(x => ok(x.Key)).Select(x => (x.Key, v: C(x.Value, n))).Where(x => x.v.Bg != "" || x.v.En != "").ToDictionary(x => x.Key, x => x.v);
        bool Cat(string c) => System.Text.RegularExpressions.Regex.IsMatch(c ?? "", "^[a-z0-9-]{1,40}$");
        Texts = D(Texts, Editable.Contains, 600);
        CategoryNames = D(CategoryNames, Cat, 60);
        HiddenCategories = (HiddenCategories ?? new()).Where(Cat).Distinct().ToList();
        Announcement = C(Announcement, 300);
        if (!System.Text.RegularExpressions.Regex.IsMatch(Accent ?? "", "^#[0-9a-fA-F]{6}$")) Accent = DefaultAccent;
        if (!System.Text.RegularExpressions.Regex.IsMatch(HeroImage ?? "", @"^uploads/site/[a-z0-9-]+\.jpg$")) HeroImage = "";
        return this;
    }
}

public class TwoLang { public string Bg { get; set; } = ""; public string En { get; set; } = ""; }

public class SiteCategory
{
    public string Id { get; set; } = "";
    public string Bg { get; set; } = "";
    public string En { get; set; } = "";

    /// <summary>A name as it may be shown: one line of plain text, at most 60 characters.</summary>
    public static string CleanName(string? v) { v = In.OneLine((v ?? "").Replace("<", "").Replace(">", "")); return v.Length > 60 ? v[..60].Trim() : v; }

    // words that already mean something else in the pages
    static readonly string[] Reserved = ["constructor", "fence", "gate", "railing", "bed", "all"];
    /// <summary>The name in the address (?cat=…): Latin letters, digits and dashes, not used before.</summary>
    public static string NewId(string name, Func<string, bool> used)
    {
        const string from = "абвгдежзийклмнопрстуфхцчшщъьюя";
        string[] to = ["a", "b", "v", "g", "d", "e", "zh", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u", "f", "h", "ts", "ch", "sh", "sht", "a", "y", "yu", "ya"];
        var s = string.Concat(name.ToLowerInvariant().Select(c => from.IndexOf(c) is var i and >= 0 ? to[i] : c is >= 'a' and <= 'z' or >= '0' and <= '9' ? c.ToString() : "-"));
        s = string.Join('-', s.Split('-', StringSplitOptions.RemoveEmptyEntries));
        s = s.Length > 34 ? s[..34].Trim('-') : s == "" ? "category" : s;
        var id = s;
        for (var n = 2; Reserved.Contains(id) || used(id); n++) id = $"{s}-{n}";
        return id;
    }
}

public class ShopInfo
{
    public string Name { get; set; } = "Сто и дванадесет";
    /// <summary>Contact numbers shown on the site, each with the person's name.</summary>
    public List<ShopPhone> Phones { get; set; } = new()
    {
        new() { Number = "+359 889 107 481", NameBg = "Любомир Цеков", NameEn = "Lyubomir Tsekov" },
        new() { Number = "+359 888 677 202" },
    };
    public string Email { get; set; } = "info@example.bg";
    public string AddressBg { get; set; } = "гр. София";
    public string AddressEn { get; set; } = "Sofia, Bulgaria";
    public string HoursBg { get; set; } = "Пон–Пет 8:00–18:00, Съб 9:00–14:00";
    public string HoursEn { get; set; } = "Mon–Fri 8:00–18:00, Sat 9:00–14:00";
    public double Lat { get; set; } = 42.734;
    public double Lng { get; set; } = 23.254972;
    public string NotifyEmail { get; set; } = "";
    /// <summary>Public address of the site, e.g. https://sto12.bg, used in the links sent by e-mail. Never taken from a visitor's
    /// request, which can be forged. Filled in by itself the first time the Shop Owner logs in on a real address.</summary>
    public string SiteUrl { get; set; } = "";
    public static string CleanUrl(string? v)
    {
        v = (v ?? "").Trim();
        if (v != "" && !v.Contains("://")) v = "https://" + v;
        return Uri.TryCreate(v, UriKind.Absolute, out var u) && u.Scheme is "http" or "https" && u.UserInfo == "" ? u.GetLeftPart(UriPartial.Authority) : "";
    }
    /// <summary>Shows the "sample prices" banner while real prices are not set.</summary>
    public bool SamplePrices { get; set; } = true;
}

public class ShopPhone
{
    public string Number { get; set; } = "";
    public string NameBg { get; set; } = "";
    public string NameEn { get; set; } = "";
}

public class Rates
{
    public decimal Markup { get; set; } = 1.15m;
    public decimal MinOrder { get; set; } = 200m;
    public decimal SteelPerKg { get; set; } = 1.90m;
    public decimal WastePct { get; set; } = 8m;
    public decimal SetupFee { get; set; } = 40m;
    public decimal PerCut { get; set; } = 1.00m;
    public decimal PerWeld { get; set; } = 1.80m;
    public decimal PerBend { get; set; } = 6.00m;
    public Dictionary<string, decimal> FinishPerM2 { get; set; } = new()
    { ["none"] = 0m, ["paint"] = 14m, ["galv"] = 22m, ["galvpaint"] = 34m };
    public Dictionary<string, decimal> Extras { get; set; } = new()
    {
        ["basePlate"] = 6m, ["anchor"] = 1.5m, ["cap"] = 2m, ["spear"] = 3.5m,
        ["bracket"] = 4m, ["sidePlate"] = 7m,
        ["hinge"] = 12m, ["latch"] = 18m, ["dropBolt"] = 9m,
        ["rosette"] = 4m, ["collar"] = 1.5m, ["twist"] = 3m, ["lily"] = 2.5m, ["leaf"] = 2m, ["slideKit"] = 160m, ["slats"] = 45m, ["glide"] = 1m
    };
    public Dictionary<string, decimal> PatternFactor { get; set; } = new()
    {
        ["vbars"] = 1.00m, ["spears"] = 1.15m, ["rings"] = 1.30m, ["scrolls"] = 1.45m, ["arch"] = 1.25m,
        ["invarch"] = 1.25m, ["lattice"] = 1.30m, ["grid"] = 1.25m, ["hslats"] = 1.05m, ["sheet"] = 1.10m,
        ["waves"] = 1.35m, ["tallscrolls"] = 1.50m, ["xcross"] = 1.30m, ["compass"] = 1.45m
    };
    public InstallRates Install { get; set; } = new();
}

public class InstallRates
{
    public decimal Base { get; set; } = 60m;
    public decimal PerMeter { get; set; } = 12m;
    public decimal PerKg { get; set; } = 0.15m;
    public decimal PerKm { get; set; } = 0.60m;
    public decimal PerFooting { get; set; } = 15m;
    public double RoadFactor { get; set; } = 1.3;
}

public class Profile
{
    public string Id { get; set; } = "";
    public string Name { get; set; } = "";
    /// <summary>rect (tube), round (tube), sqbar, rbar, flat</summary>
    public string Kind { get; set; } = "rect";
    public double A { get; set; }
    public double B { get; set; }
    public double T { get; set; }
    public List<string> Roles { get; set; } = new();
    public bool Active { get; set; } = true;

    /// <summary>Steel mass in kg per metre (density 7850 kg/m³).</summary>
    public double KgPerM() => Area() * 0.00785;

    public double Area() => Kind switch
    {
        "rect" => 2 * (A + B) * T - 4 * T * T,
        "round" => Math.PI * (A - T) * T,
        "sqbar" => A * A,
        "rbar" => Math.PI * A * A / 4,
        "flat" => A * T,
        _ => A * T
    };

    /// <summary>Paintable outside perimeter in mm.</summary>
    public double Perimeter() => Kind switch
    {
        "round" or "rbar" => Math.PI * A,
        "sqbar" => 4 * A,
        "flat" => 2 * (A + T),
        _ => 2 * (A + B)
    };
}

public class TemplateCfg
{
    public int PostSpacing { get; set; }
    public int PillarSpacing { get; set; }
    public List<string> Patterns { get; set; } = new();
    public Dictionary<string, string> DefaultProfiles { get; set; } = new();
}

public class SmtpCfg
{
    public string Host { get; set; } = "";
    public int Port { get; set; } = 587;
    public bool Ssl { get; set; } = true;
    public string User { get; set; } = "";
    public string Password { get; set; } = "";
    public string From { get; set; } = "";

    /// <summary>For a Gmail address the mail server is known, and the app password works with or without the spaces Google shows in it.</summary>
    public SmtpCfg Fill()
    {
        if (Host == "" && User.EndsWith("@gmail.com", StringComparison.OrdinalIgnoreCase)) { Host = "smtp.gmail.com"; Port = 587; Ssl = true; }
        if (Host.Equals("smtp.gmail.com", StringComparison.OrdinalIgnoreCase)) Password = string.Concat(Password.Where(c => !char.IsWhiteSpace(c)));
        if (From == "") From = User;
        return this;
    }
}

public static class Defaults
{
    static Profile P(string id, string name, string kind, double a, double b, double t, params string[] roles) =>
        new() { Id = id, Name = name, Kind = kind, A = a, B = b, T = t, Roles = roles.ToList() };

    // Placeholder stock list — the Shop Owner edits it in the panel.
    public static List<Profile> Profiles() => new()
    {
        P("r20x20", "Кутия 20×20×1.5", "rect", 20, 20, 1.5, "infill", "frame"),
        P("r30x20", "Кутия 30×20×1.5", "rect", 30, 20, 1.5, "infill", "frame"),
        P("r40x20", "Кутия 40×20×2", "rect", 40, 20, 2, "frame", "infill", "slat"),
        P("r40x40", "Кутия 40×40×2", "rect", 40, 40, 2, "post", "frame", "handrail"),
        P("r50x30", "Кутия 50×30×2", "rect", 50, 30, 2, "frame", "handrail", "post"),
        P("r60x40", "Кутия 60×40×2", "rect", 60, 40, 2, "post", "frame", "handrail"),
        P("r60x20", "Кутия 60×20×1.5", "rect", 60, 20, 1.5, "slat"),
        P("r80x20", "Кутия 80×20×1.5", "rect", 80, 20, 1.5, "slat"),
        P("r60x60", "Кутия 60×60×3", "rect", 60, 60, 3, "post"),
        P("r80x80", "Кутия 80×80×3", "rect", 80, 80, 3, "post"),
        P("o42", "Тръба Ø42×2", "round", 42.4, 42.4, 2, "handrail", "post"),
        P("o27", "Тръба Ø27×2", "round", 26.9, 26.9, 2, "post"),
        P("sq12", "Квадрат плътен 12×12", "sqbar", 12, 12, 0, "infill"),
        P("sq14", "Квадрат плътен 14×14", "sqbar", 14, 14, 0, "infill"),
        P("sq16", "Квадрат плътен 16×16", "sqbar", 16, 16, 0, "infill"),
        P("rb16", "Кръгъл плътен Ø16", "rbar", 16, 16, 0, "infill"),
        P("fl12x6", "Шина 12×6 (орнаменти)", "flat", 12, 12, 6, "ornament"),
        P("fl20x4", "Шина 20×4", "flat", 20, 20, 4, "ornament", "infill"),
    };

    public static TemplateCfg FenceCfg() => new()
    {
        PostSpacing = 2500,
        PillarSpacing = 3000,
        Patterns = new() { "vbars", "spears", "rings", "scrolls", "arch", "invarch", "lattice", "grid", "hslats", "sheet" },
        DefaultProfiles = new() { ["post"] = "r60x60", ["frame"] = "r40x40", ["infill"] = "sq14", ["slat"] = "r60x20" }
    };

    public static TemplateCfg RailingCfg() => new()
    {
        PostSpacing = 1200,
        Patterns = new() { "vbars", "rings", "scrolls", "lattice", "grid", "hslats", "sheet" },
        DefaultProfiles = new() { ["post"] = "r40x40", ["handrail"] = "r50x30", ["frame"] = "r40x20", ["infill"] = "sq12", ["slat"] = "r40x20" }
    };
}

// ---------- Catalogue ----------

public class Design
{
    /// <summary>The categories the site comes with (the same ids as in wwwroot/js/common.js). The owner can add and remove: see SiteCfg.ActiveCategories.</summary>
    public static readonly HashSet<string> BuiltInCategories = new() { "fences-gates", "railings", "beds", "tables", "seating", "lamps", "mirrors", "hooks",
        "fireplace", "plant-stands", "shelves", "wine-racks", "curtain-rods", "decorations", "panels", "signs", "loungers" };

    public string Id { get; set; } = "";
    public string Cat { get; set; } = "";
    /// <summary>The removed category this design was in: it was moved to Cat, or, when Cat is the same, taken off the site together with it.</summary>
    [System.Text.Json.Serialization.JsonIgnore(Condition = System.Text.Json.Serialization.JsonIgnoreCondition.WhenWritingNull)]
    public string? FromCat { get; set; }
    public string Sub { get; set; } = "";
    public string Img { get; set; } = "";
    public string Thumb { get; set; } = "";
    public int W { get; set; }
    public int H { get; set; }
    public string TitleBg { get; set; } = "";
    public string TitleEn { get; set; } = "";
    /// <summary>Standard size in cm; null until the Shop Owner gives it.</summary>
    public double? SizeX { get; set; }
    public double? SizeY { get; set; }
    public double? SizeZ { get; set; }
    /// <summary>Quoted price in €, shown as-is; null = price on request.</summary>
    public decimal? Price { get; set; }
    public bool Hidden { get; set; }
    public bool Deleted { get; set; }
    public bool Featured { get; set; }
    /// <summary>Photo still needs watermark or people removal.</summary>
    public bool NeedsCleanup { get; set; }
    public string Source { get; set; } = "";
}

// ---------- Inquiries ----------

public class Customer
{
    public string Name { get; set; } = "";
    public string Phone { get; set; } = "";
    public string Email { get; set; } = "";
    public string Address { get; set; } = "";
    public double? Lat { get; set; }
    public double? Lng { get; set; }
    public string Message { get; set; } = "";
}

public class Inquiry
{
    public string Id { get; set; } = "";
    public DateTime Created { get; set; }
    /// <summary>The statuses the Shop Owner may choose.</summary>
    public static readonly HashSet<string> Statuses = new() { "new", "contacted", "quoted", "accepted", "production", "done", "cancelled" };
    public string Status { get; set; } = "new"; // new | contacted | quoted | accepted | production | done | cancelled | spam (suspected) | damaged (file unreadable)
    public string Kind { get; set; } = "builder"; // builder | design
    public string Lang { get; set; } = "bg";
    public Customer Customer { get; set; } = new();
    public bool Installation { get; set; }
    public double? DistanceKm { get; set; }
    public decimal? Price { get; set; }
    public decimal? InstallPrice { get; set; }
    public decimal? Total { get; set; }
    public double? WeightKg { get; set; }
    public string? DesignId { get; set; }
    public string? RequestedSize { get; set; }
    public JsonNode? Config { get; set; }
    public JsonNode? Bom { get; set; }
    public List<string> Files { get; set; } = new();
    public string Notes { get; set; } = "";
    public long? UserId { get; set; }   // the customer account that sent it, if logged in
    public DateTime? CancelledByCustomer { get; set; }   // when the customer cancelled it from their account
    // until the Shop Owner accepts the order, the customer may still cancel it
    [System.Text.Json.Serialization.JsonIgnore] public bool CustomerCanCancel => Status is "new" or "contacted" or "quoted" or "spam";
    public List<string> Warnings { get; set; } = new();  // shown to the Shop Owner when something with the order went wrong
}

// ---------- Pricing input ----------

public class BomLine
{
    public string Profile { get; set; } = "";
    public double Len { get; set; }
    public int Qty { get; set; } = 1;
    public bool Bent { get; set; }
}

public class Bom
{
    public string Template { get; set; } = "fence";
    public string Pattern { get; set; } = "vbars";
    public string Finish { get; set; } = "none";
    public double LengthMm { get; set; }
    public List<BomLine> Lines { get; set; } = new();
    public List<double[]> Sheets { get; set; } = new(); // [areaM2, thicknessMm]
    public int Welds { get; set; }
    public int Cuts { get; set; }
    public Dictionary<string, int> Extras { get; set; } = new();
    public int Footings { get; set; }

    /// <summary>Drops missing parts and limits every number, so a wrong or forged order cannot break the estimate.</summary>
    public Bom Clean()
    {
        static double D(double v, double max) => double.IsFinite(v) ? Math.Clamp(v, 0, max) : 0;
        Pattern ??= ""; Finish ??= "";
        LengthMm = D(LengthMm, 1_000_000);
        Lines = (Lines ?? new()).Where(l => l?.Profile != null).Take(2000).ToList();
        foreach (var l in Lines) { l.Len = D(l.Len, 50_000); l.Qty = Math.Clamp(l.Qty, 0, 10_000); }
        Sheets = (Sheets ?? new()).Where(x => x?.Length >= 2).Take(200).Select(x => new[] { D(x[0], 1000), D(x[1], 50) }).ToList();
        Welds = Math.Clamp(Welds, 0, 100_000); Cuts = Math.Clamp(Cuts, 0, 100_000); Footings = Math.Clamp(Footings, 0, 1000);
        // names of extras are shown in the panel: plain words only
        Extras = (Extras ?? new()).Where(e => System.Text.RegularExpressions.Regex.IsMatch(e.Key, "^[a-zA-Z]{1,24}$")).Take(60)
            .ToDictionary(e => e.Key, e => Math.Clamp(e.Value, 0, 10_000));
        return this;
    }

    /// <summary>What the panel and the drawing show about a 3D order: only the known fields, as plain text and numbers.</summary>
    public JsonObject ForPanel(JsonNode? model, double areaM2)
    {
        static string T(JsonNode? n, int max) { var s = In.OneLine(In.Str(n)); return s.Length > max ? s[..max] : s; }
        var rows = (model?["cutList"] as JsonArray ?? new()).OfType<JsonObject>().Take(1000).Select(c =>
        {
            var r = new JsonObject
            {
                ["profile"] = T(c["profile"], 80), ["len"] = Math.Round(In.Num(c["len"], 100_000)), ["qty"] = (int)In.Num(c["qty"], 10_000),
                ["angles"] = T(c["angles"], 20), ["role"] = T(c["role"], 80)
            };
            if (In.Num(c["width"], 100_000) is > 0 and var w) r["width"] = Math.Round(w);   // a plate: width × length
            return (JsonNode)r;
        });
        var lines = (model?["summary"] as JsonArray ?? new()).Select(l => T(l, 400)).Where(l => l != "").Take(60).Select(l => (JsonNode)l!);
        return new JsonObject
        {
            ["summary"] = new JsonArray(lines.ToArray()), ["cutList"] = new JsonArray(rows.ToArray()),
            ["welds"] = Welds, ["cuts"] = Cuts, ["areaM2"] = areaM2, ["extras"] = JsonSerializer.SerializeToNode(Extras)
        };
    }
}

public class PriceRequest
{
    public Bom Bom { get; set; } = new();
    public bool Installation { get; set; }
    public double? Lat { get; set; }
    public double? Lng { get; set; }
}

public record PriceResult(decimal Price, bool MinApplied, double WeightKg, double AreaM2,
    decimal? InstallPrice, double? DistanceKm, decimal Total);
