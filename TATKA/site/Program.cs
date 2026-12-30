using System.Collections.Concurrent;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Http.Features;
using Microsoft.AspNetCore.HttpOverrides;
using Microsoft.Extensions.FileProviders;
using Sto12;

// numbers in emails, links and DXF must use a decimal point regardless of the server's locale
System.Globalization.CultureInfo.DefaultThreadCurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
System.Globalization.CultureInfo.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;

var builder = WebApplication.CreateBuilder(args);
builder.Services.ConfigureHttpJsonOptions(o => { o.SerializerOptions.PropertyNamingPolicy = JsonNamingPolicy.CamelCase; });
const long OrderLimit = 110L * 1024 * 1024;   // an order may bring 6 files of 15 MB and the 3D pictures
builder.Services.Configure<FormOptions>(o => o.MultipartBodyLengthLimit = OrderLimit);
builder.WebHost.ConfigureKestrel(k => k.Limits.MaxRequestBodySize = 40 * 1024 * 1024);
// the 3D models are sent compressed (about half the size); only them, see UseWhen below
builder.Services.AddResponseCompression(o => { o.EnableForHttps = true; o.MimeTypes = ["model/gltf-binary"]; });
builder.Services.Configure<Microsoft.AspNetCore.ResponseCompression.BrotliCompressionProviderOptions>(o => o.Level = System.IO.Compression.CompressionLevel.Optimal);

var dataDir = Path.GetFullPath(builder.Configuration["DataDir"] ?? Path.Combine(builder.Environment.ContentRootPath, "data"));
var seedDir = Path.Combine(builder.Environment.ContentRootPath, "seed");
builder.Services.AddSingleton(sp => new Store(dataDir, seedDir, sp.GetRequiredService<ILogger<Store>>()));
builder.Services.AddSingleton<Mailer>();
builder.Services.AddSingleton(sp => new Translator(builder.Configuration["TranslateUrl"], sp.GetRequiredService<ILogger<Translator>>()));
builder.Services.AddSingleton(sp => new Accounts(dataDir, sp.GetRequiredService<Store>(), sp.GetRequiredService<ILogger<Accounts>>()));

var app = builder.Build();
var store = app.Services.GetRequiredService<Store>();
var mailer = app.Services.GetRequiredService<Mailer>();
var translator = app.Services.GetRequiredService<Translator>();
var accounts = app.Services.GetRequiredService<Accounts>();

// behind a web server or tunnel on the same computer, the visitor's own address and https are used (nobody else's headers are trusted)
app.UseForwardedHeaders(new ForwardedHeadersOptions { ForwardedHeaders = ForwardedHeaders.XForwardedFor | ForwardedHeaders.XForwardedProto });

app.Use(async (ctx, next) =>
{
    var h = ctx.Response.Headers;
    h.XContentTypeOptions = "nosniff";
    h.XFrameOptions = "SAMEORIGIN";
    // the panel runs only its own scripts, even if some text on it were not made safe
    if (ctx.Request.Path.StartsWithSegments("/admin.html", StringComparison.OrdinalIgnoreCase))
        h.ContentSecurityPolicy = "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'self'";
    try { await next(); }
    catch (Exception ex) when (ctx.Request.Path.StartsWithSegments("/api") && !ctx.Response.HasStarted)
    {
        var status = ex is BadHttpRequestException b ? b.StatusCode : ex is JsonException or InvalidDataException ? 400 : 500;
        if (status == 500) app.Logger.LogError(ex, "{method} {path}", ctx.Request.Method, ctx.Request.Path);
        ctx.Response.StatusCode = status;
        await ctx.Response.WriteAsJsonAsync(new { error = status == 500 ? "server" : status == 413 ? "size" : "bad" });
    }
});

app.UseDefaultFiles();
app.UseWhen(c => c.Request.Path.StartsWithSegments("/models"), a => a.UseResponseCompression());
// .glb: the 3D models made in Blender (wwwroot/models)
var fileTypes = new Microsoft.AspNetCore.StaticFiles.FileExtensionContentTypeProvider();
fileTypes.Mappings[".glb"] = "model/gltf-binary";
app.UseStaticFiles(new StaticFileOptions
{
    ContentTypeProvider = fileTypes,
    // the browser asks each time whether pages and scripts changed, so an update never mixes with old files
    OnPrepareResponse = c => { if (Path.GetExtension(c.File.Name) is ".html" or ".js" or ".css" or ".json" or ".glb") c.Context.Response.Headers.CacheControl = "no-cache"; }
});
// photos uploaded from the panel live in data/uploads
app.UseStaticFiles(new StaticFileOptions { FileProvider = new PhysicalFileProvider(Path.Combine(dataDir, "uploads")), RequestPath = "/uploads" });

// ---------------- Sessions (accounts database: data/accounts.db) ----------------
// two cookies so the Shop Owner panel and a customer account can be open in the same browser
const string Cookie = "sto12_admin", UserCookie = "sto12_user";
Account? Owner(HttpContext c) => c.Request.Cookies.TryGetValue(Cookie, out var t) && accounts.BySession(t) is { Role: "owner" } a && accounts.HasTwoFactor(a.Id) ? a : null;
bool IsAdmin(HttpContext c) => Owner(c) != null;
Account? SignedIn(HttpContext c) => c.Request.Cookies.TryGetValue(UserCookie, out var t) ? accounts.BySession(t) : null;
IResult Deny() => Results.Json(new { error = "auth" }, statusCode: 401);
string Ip(HttpContext c) => c.Connection.RemoteIpAddress?.ToString() ?? "?";
void SetCookie(HttpContext ctx, string name, string token, TimeSpan life) =>
    ctx.Response.Cookies.Append(name, token, new CookieOptions { HttpOnly = true, SameSite = SameSiteMode.Strict, Secure = ctx.Request.IsHttps, MaxAge = life });

// ---------------- Public API ----------------

object PublicConfig()
{
    var s = store.Settings; var shown = s.Site.ShownCategories();
    var inCat = store.Designs.Where(d => !d.Deleted && !d.Hidden).ToLookup(d => d.Cat);
    return new
    {
        shop = new { s.Shop.Name, s.Shop.Phones, s.Shop.Email, s.Shop.AddressBg, s.Shop.AddressEn, s.Shop.HoursBg, s.Shop.HoursEn, s.Shop.Lat, s.Shop.Lng, s.Shop.SamplePrices },
        profiles = s.Profiles.Where(p => p.Active).Select(p => new { p.Id, p.Name, p.Kind, p.A, p.B, p.T, p.Roles, kgPerM = Math.Round(p.KgPerM(), 3) }),
        fence = s.Fence,
        railing = s.Railing,
        site = s.Site,
        finishes = s.Rates.FinishPerM2.Keys,
        // one without designs is there too (no cover), so a category the owner has just added is seen at once
        categories = shown.Select(id => new { id, count = inCat[id].Count(), cover = (inCat[id].FirstOrDefault(d => d.Featured) ?? inCat[id].MaxBy(d => d.W * d.H))?.Thumb })
    };
}

object PublicDesigns(string? cat)
{
    var shown = store.Settings.Site.ShownCategories();
    return store.Designs.Where(d => !d.Deleted && !d.Hidden && shown.Contains(d.Cat) && (cat == null || d.Cat == cat))
        .OrderByDescending(d => d.Featured).ThenBy(d => d.Sub).ThenBy(d => d.Id)
        .Select(d => new { d.Id, d.Cat, d.Sub, d.Img, d.Thumb, d.W, d.H, d.TitleBg, d.TitleEn, d.SizeX, d.SizeY, d.SizeZ, d.Featured })   // no prices: they are given only on request
        .ToList();
}

// Public catalogue data as plain files, so the pages also open from a static server
// such as VS Code "Go Live" (no rates or customer data in here).
void ExportStatic()
{
    try
    {
        var dir = Path.Combine(app.Environment.WebRootPath, "static-data");
        Directory.CreateDirectory(dir);
        File.WriteAllText(Path.Combine(dir, "config.json"), JsonSerializer.Serialize(PublicConfig(), Store.Json));
        File.WriteAllText(Path.Combine(dir, "designs.json"), JsonSerializer.Serialize(PublicDesigns(null), Store.Json));
    }
    catch (Exception e) { app.Logger.LogWarning(e, "Static export failed"); }
}
ExportStatic();

app.MapGet("/api/config", () => Results.Ok(PublicConfig()));
app.MapGet("/api/designs", (string? cat) => Results.Ok(PublicDesigns(cat)));

// only the weight is public; prices are given on request (the Shop Owner still sees the estimate with each inquiry)
app.MapPost("/api/price", (PriceRequest req) => { var r = Pricing.Quote(store.Settings, req); return Results.Ok(new { r.WeightKg, r.AreaM2 }); });

// per-IP limits: 8 orders per hour; refused ones (a wrong field …) don't count, but there may not be more than 60 tries
var orderLog = new ConcurrentDictionary<string, List<DateTime>>(); var orderTries = new ConcurrentDictionary<string, List<DateTime>>();
static bool Allowed(ConcurrentDictionary<string, List<DateTime>> log, string ip, int max, bool count = true)
{
    var times = log.GetOrAdd(ip, _ => new());
    lock (times)
    {
        times.RemoveAll(t => t < DateTime.UtcNow.AddHours(-1));
        if (times.Count >= max) return false;
        if (count) times.Add(DateTime.UtcNow);
        return true;
    }
}
IResult TooMany() => Results.Json(new { error = "rate" }, statusCode: 429);
app.MapPost("/api/inquiries", async (HttpContext ctx) =>
{
    var ip = Ip(ctx);
    if (!Allowed(orderLog, ip, 8, count: false) || !Allowed(orderTries, ip, 60)) return TooMany();
    if (!ctx.Request.HasFormContentType) return Results.BadRequest(new { error = "payload" });

    var form = await ctx.Request.ReadFormAsync();
    // hidden field that only robots fill in; kept as "suspected spam" because a browser's autofill can fill it too
    var suspect = !string.IsNullOrEmpty(form["website"]);
    JsonObject? body = null; Customer? cust = null;
    try
    {
        body = JsonNode.Parse(form["payload"].ToString()) as JsonObject;
        cust = body?["customer"] is JsonObject c ? c.Deserialize<Customer>(Store.Json) : null;
    }
    catch (Exception ex) when (ex is JsonException or ArgumentException) { }   // not JSON, a wrong type, or a field given twice
    if (body == null) return Results.BadRequest(new { error = "payload" });
    if (cust == null) return Results.BadRequest(new { error = "fields" });

    static string Clip(string? v, int n) { v = (v ?? "").Trim(); return v.Length > n ? v[..n] : v; }
    static string Line(string? v, int n) => Clip(In.OneLine(v), n);
    cust.Name = Line(cust.Name, 120); cust.Phone = Line(cust.Phone, 40); cust.Email = Line(cust.Email, 160);
    cust.Address = Line(cust.Address, 300); cust.Message = Clip(cust.Message, 3000);
    if (!In.OnMap(cust.Lat, cust.Lng)) cust.Lat = cust.Lng = null;
    if (cust.Name.Length < 2 || cust.Phone.Length < 5 || !Regex.IsMatch(cust.Email, @"^[^@\s]+@[^@\s]+\.[^@\s]+$") || cust.Address.Length < 5)
        return Results.BadRequest(new { error = "fields" });
    if (!Allowed(orderLog, ip, 8)) return TooMany();

    var s = store.Settings;
    var q = new Inquiry
    {
        Id = store.NextInquiryId(), Created = DateTime.Now, Customer = cust, UserId = SignedIn(ctx)?.Id,
        Kind = In.Str(body["kind"]) == "design" ? "design" : "builder",
        Lang = In.Str(body["lang"]) == "en" ? "en" : "bg",
        Installation = In.Bool(body["installation"]) ?? false,
        Status = suspect ? "spam" : "new",
        DesignId = In.Str(body["kind"]) == "design" ? Line(In.Str(body["designId"]), 20) : null,
        RequestedSize = In.Str(body["kind"]) == "design" ? Line(In.Str(body["requestedSize"]), 120) : null,
    };
    var dir = store.InquiryDir(q.Id);
    var attachments = new List<string>();
    // saved before anything else, so a problem with the drawing or a file can never lose the order
    store.SaveInquiry(q);
    async Task Try(string what, Func<Task> work)
    {
        try { await work(); }
        catch (Exception ex)
        {
            app.Logger.LogError(ex, "Order {id}: {what}", q.Id, what);
            q.Warnings.Add(what + " Попитайте клиента при нужда.");
        }
    }

    if (q.Kind == "builder")
    {
        // three separate steps: a problem in one does not lose the others
        var model = body["model"] as JsonObject;
        await Try("Списъкът с материали не можа да бъде прочетен.", () =>
        {
            var bom = (model?["bom"].Deserialize<Bom>(Store.Json) ?? new Bom()).Clean();
            var price = Pricing.Quote(s, new PriceRequest { Bom = bom, Installation = q.Installation, Lat = cust.Lat, Lng = cust.Lng });  // re-priced on the server, never trusted from the browser
            q.Price = price.Price; q.InstallPrice = price.InstallPrice; q.Total = price.Total; q.DistanceKm = price.DistanceKm; q.WeightKg = price.WeightKg;
            if (model?["params"] is JsonObject p && p.ToJsonString().Length < 200_000) q.Config = p.DeepClone();
            q.Bom = bom.ForPanel(model, price.AreaM2);
            return Task.CompletedTask;
        });
        await Try("Чертежът не можа да бъде записан.", async () =>
        {
            var dxfPath = Path.Combine(dir, $"blueprint-{q.Id}.dxf");
            await File.WriteAllTextAsync(dxfPath, Dxf.Build(q, model, s));
            q.Files.Add(Path.GetFileName(dxfPath)); attachments.Add(dxfPath);
        });
        await Try("3D изгледите не можаха да бъдат записани.", async () =>
        {
            int i = 0;
            foreach (var sh in (body["snapshots"] as JsonArray ?? new()).Take(4))
            {
                var m = Regex.Match(In.Str(sh) ?? "", @"^data:image/(png|jpeg);base64,(.+)$");
                if (!m.Success) continue;
                var bytes = Convert.FromBase64String(m.Groups[2].Value);
                if (bytes.Length > 6_000_000) continue;
                var f = $"view-{++i}.{(m.Groups[1].Value == "png" ? "png" : "jpg")}";
                await File.WriteAllBytesAsync(Path.Combine(dir, f), bytes);
                q.Files.Add(f);
            }
        });
    }
    else
    {
        var d = store.Designs.FirstOrDefault(x => x.Id == q.DesignId);
        if (d == null && q.DesignId == "") q.Warnings.Add("Не е посочен модел. Попитайте клиента кой модел иска.");
        else if (d == null) q.Warnings.Add($"Дизайн #{q.DesignId} не е намерен в каталога. Попитайте клиента кой модел иска.");
        else q.Price = d.Price;
    }

    // customer files: sketches, photos, PDF, DXF/DWG
    var allowed = new[] { ".jpg", ".jpeg", ".png", ".heic", ".webp", ".pdf", ".dxf", ".dwg" };
    int fi = 0;
    if (form.Files.Count > 6) q.Warnings.Add($"Клиентът прати {form.Files.Count} файла; записани са първите 6.");
    foreach (var file in form.Files.Take(6))
    {
        var ext = Path.GetExtension(file.FileName).ToLowerInvariant();
        if (!allowed.Contains(ext) || file.Length > 15_000_000)
        {
            q.Warnings.Add($"Клиентът прати файл, който не е приет (вид или размер над 15 MB): {Clip(file.FileName, 80)}");
            continue;
        }
        var safe = $"customer-{++fi}{ext}";
        await Try($"Файлът {Clip(file.FileName, 80)} не можа да бъде записан.", async () =>
        {
            await using (var fs = File.Create(Path.Combine(dir, safe))) await file.CopyToAsync(fs);
            q.Files.Add(safe); attachments.Add(Path.Combine(dir, safe));
        });
    }
    store.SaveInquiry(q);
    if (suspect) return Results.Ok(new { id = q.Id });  // visible in the panel, but no e-mail

    // notify the Shop Owner
    var sb = new StringBuilder();
    sb.AppendLine($"Дата: {q.Created:dd.MM.yyyy HH:mm}");
    sb.AppendLine($"Ново запитване {q.Id} ({(q.Kind == "builder" ? "3D конфигуратор" : "каталог")})");
    sb.AppendLine($"Клиент: {cust.Name}\nТелефон: {cust.Phone}\nИмейл: {cust.Email}\nАдрес: {cust.Address}");
    if (cust.Lat != null) sb.AppendLine($"Карта: https://www.openstreetmap.org/?mlat={cust.Lat}&mlon={cust.Lng}#map=17/{cust.Lat}/{cust.Lng}");
    if (q.DesignId != null) sb.AppendLine($"Дизайн: {q.DesignId}   Желан размер: {q.RequestedSize}");
    if (q.Bom?["summary"] is JsonArray sum) foreach (var l in sum) sb.AppendLine(" • " + l);
    if (q.Price != null) sb.AppendLine($"Цена: € {q.Price}");
    sb.AppendLine($"Монтаж: {(q.Installation ? (q.InstallPrice != null ? $"да, € {q.InstallPrice} ({q.DistanceKm} км)" : "да") : "не")}");
    if (!string.IsNullOrEmpty(cust.Message)) sb.AppendLine($"\nСъобщение:\n{cust.Message}");
    var to = string.IsNullOrWhiteSpace(s.Shop.NotifyEmail) ? s.Shop.Email : s.Shop.NotifyEmail;
    _ = Task.Run(async () =>
    {
        if (await mailer.Send(to, $"Запитване {q.Id} — {cust.Name}", sb.ToString(), attachments)) return;
        store.UpdateInquiry(q.Id, x => { x.Warnings.Add("Писмото с известие за тази поръчка не беше изпратено. Проверете „Известия по имейл“ в Настройки."); return true; });
    });

    return Results.Ok(new { id = q.Id });
}).WithMetadata(new Microsoft.AspNetCore.Mvc.RequestSizeLimitAttribute(OrderLimit));

// ---------------- Customer accounts ----------------

static string Clip2(string? v, int n) { v = (v ?? "").Trim(); return v.Length > n ? v[..n] : v; }
object Me(Account a) => new { a.Id, email = a.Login, a.Name, a.Phone, a.Address, a.Created };
// "remember me": a 30-day cookie; otherwise the login lasts until the browser is closed (and at most a day)
void StartCustomer(HttpContext ctx, Account acc, bool remember)
{
    var life = remember ? TimeSpan.FromDays(30) : TimeSpan.FromDays(1);
    var token = accounts.StartSession(acc.Id, life, Ip(ctx), ctx.Request.Headers.UserAgent.ToString());
    ctx.Response.Cookies.Append(UserCookie, token, new CookieOptions { HttpOnly = true, SameSite = SameSiteMode.Lax, Secure = ctx.Request.IsHttps, MaxAge = remember ? life : null });
}

app.MapPost("/api/account/register", (HttpContext ctx, JsonObject body) =>
{
    var email = Clip2(In.Str(body["email"]), 160).ToLowerInvariant(); var name = Clip2(In.Str(body["name"]), 120);
    var phone = Clip2(In.Str(body["phone"]), 40); var pw = In.Str(body["password"]) ?? "";
    if (!Regex.IsMatch(email, @"^[^@\s]+@[^@\s]+\.[^@\s]+$") || name.Length < 2) return Results.BadRequest(new { error = "fields" });
    if (!Accounts.PasswordOk(pw)) return Results.BadRequest(new { error = "weak" });
    var acc = accounts.Register(email, name, phone, pw);
    if (acc == null) return Results.Conflict(new { error = "exists" });
    accounts.Login(email, pw, Ip(ctx));   // records the first login
    StartCustomer(ctx, acc, In.Bool(body["remember"]) ?? false);
    return Results.Ok(Me(acc));
});

app.MapPost("/api/account/login", (HttpContext ctx, JsonObject body) =>
{
    var (res, acc) = accounts.Login(Clip2(In.Str(body["email"]), 160), In.Str(body["password"]) ?? "", Ip(ctx), role: "customer");
    if (res == LoginResult.Locked) return Results.Json(new { error = "locked" }, statusCode: 429);
    if (res == LoginResult.Disabled) return Results.Json(new { error = "disabled" }, statusCode: 403);
    if (acc == null) return Deny();
    StartCustomer(ctx, acc, In.Bool(body["remember"]) ?? false);
    return Results.Ok(Me(acc));
});

app.MapPost("/api/account/logout", (HttpContext ctx) =>
{
    if (ctx.Request.Cookies.TryGetValue(UserCookie, out var t)) accounts.EndSession(t);
    ctx.Response.Cookies.Delete(UserCookie);
    return Results.Ok();
});


// The address used in e-mailed links comes from the settings. What the browser says (the Host header) can be forged, so it is
// used only on this computer; and it is remembered when the Shop Owner, with password and phone code, logs in on a real address.
static bool IsLocalHost(string h) => h is "localhost" or "127.0.0.1" or "[::1]" || h.EndsWith(".localhost");
string? SiteUrl(HttpContext ctx) =>
    store.Settings.Shop.SiteUrl is { Length: > 0 } u ? u : IsLocalHost(ctx.Request.Host.Host) ? $"{ctx.Request.Scheme}://{ctx.Request.Host}" : null;
void LearnSiteUrl(HttpContext ctx)
{
    var host = ctx.Request.Host;
    if (store.Settings.Shop.SiteUrl != "" || IsLocalHost(host.Host) || System.Net.IPAddress.TryParse(host.Host.Trim('[', ']'), out _)) return;
    store.Settings.Shop.SiteUrl = ShopInfo.CleanUrl($"{ctx.Request.Scheme}://{host}"); store.SaveSettings();
}

// forgotten password: always the same answer, so the form does not reveal who has an account
var resetLog = new ConcurrentDictionary<string, List<DateTime>>();
app.MapPost("/api/account/forgot", (HttpContext ctx, JsonObject body) =>
{
    var times = resetLog.GetOrAdd(Ip(ctx), _ => new());
    lock (times)
    {
        times.RemoveAll(t => t < DateTime.UtcNow.AddHours(-1));
        if (times.Count >= 5) return Results.Json(new { error = "rate" }, statusCode: 429);
        times.Add(DateTime.UtcNow);
    }
    var email = Clip2(In.Str(body["email"]), 160).ToLowerInvariant();
    var site = SiteUrl(ctx);
    if (site == null || !mailer.Ready)   // nobody can get a link now: say so (the same for every email) instead of promising a letter
    {
        app.Logger.LogError("Password link not sent: fill in {what} in the panel (Настройки)", site == null ? "the address of the site" : "the e-mail settings");
        return Results.Conflict(new { error = "mail" });
    }
    if (accounts.CreateReset(email, Ip(ctx)) is { } r)
    {
        var link = $"{site}/account.html?reset={r.token}";
        var en = In.Str(body["lang"]) == "en";
        _ = mailer.Send(r.acc.Login, en ? $"{store.Settings.Shop.Name}: reset your password" : $"{store.Settings.Shop.Name}: нова парола",
            en ? $"Hello {r.acc.Name},\r\n\r\nTo choose a new password open this link (valid for 1 hour):\r\n{link}\r\n\r\nIf you did not ask for this, just ignore this email.\r\n"
               : $"Здравейте, {r.acc.Name},\r\n\r\nЗа да изберете нова парола, отворете този линк (валиден 1 час):\r\n{link}\r\n\r\nАко не сте поискали това, просто игнорирайте писмото.\r\n",
            Array.Empty<string>());
    }
    return Results.Ok(new { ok = true });
});
app.MapGet("/api/account/reset", (string token) => Results.Ok(new { valid = token.Length < 129 && accounts.ResetValid(token) }));
app.MapPost("/api/account/reset", (HttpContext ctx, JsonObject body) =>
{
    var pw = In.Str(body["password"]) ?? "";
    if (!Accounts.PasswordOk(pw)) return Results.BadRequest(new { error = "weak" });
    var acc = accounts.Reset(Clip2(In.Str(body["token"]), 128), pw);
    if (acc == null) return Results.BadRequest(new { error = "expired" });
    accounts.LoginDone(acc, Ip(ctx), "reset");
    StartCustomer(ctx, acc, false);
    return Results.Ok(Me(acc));
});
app.MapGet("/api/account/me", (HttpContext ctx) => SignedIn(ctx) is { } a ? Results.Ok(Me(a)) : Deny());

app.MapPut("/api/account/me", (HttpContext ctx, JsonObject body) =>
{
    if (SignedIn(ctx) is not { } a) return Deny();
    var name = Clip2(In.Str(body["name"]), 120);
    if (name.Length < 2) return Results.BadRequest(new { error = "fields" });
    accounts.UpdateProfile(a.Id, name, Clip2(In.Str(body["phone"]), 40), Clip2(In.Str(body["address"]), 300));
    return Results.Ok(Me(accounts.ById(a.Id)!));
});

app.MapPost("/api/account/password", (HttpContext ctx, JsonObject body) =>
{
    if (SignedIn(ctx) is not { } a) return Deny();
    // the same lock-out as when logging in
    var check = accounts.Login(a.Login, In.Str(body["current"]) ?? "", Ip(ctx), role: a.Role, passwordOnly: true).result;
    if (check == LoginResult.Locked) return Results.Json(new { error = "locked" }, statusCode: 429);
    if (check != LoginResult.Ok) return Results.BadRequest(new { error = "wrong" });
    var nw = In.Str(body["new"]) ?? "";
    if (!Accounts.PasswordOk(nw)) return Results.BadRequest(new { error = "weak" });
    accounts.SetPassword(a.Id, nw, ctx.Request.Cookies[UserCookie]);
    return Results.Ok(new { ok = true });
});

// the customer's own inquiries (no prices: those are given on request)
app.MapGet("/api/account/inquiries", (HttpContext ctx) =>
{
    if (SignedIn(ctx) is not { } a) return Deny();
    var designs = store.Designs.GroupBy(d => d.Id).ToDictionary(g => g.Key, g => g.First());
    return Results.Ok(store.ListInquiries().Where(q => q.UserId == a.Id).Select(q => new
    {
        design = q.DesignId != null && designs.GetValueOrDefault(q.DesignId) is { } d ? new { d.Id, d.Cat, d.Sub, d.TitleBg, d.TitleEn } : null,
        q.Id, q.Created, Status = q.Status == "spam" ? "new" : q.Status, q.Kind, q.DesignId, q.Installation, canCancel = q.CustomerCanCancel,
        title = (q.Bom?["summary"] as JsonArray)?.FirstOrDefault()?.ToString() ?? q.DesignId ?? ""
    }));
});

// a customer may cancel their own order until the Shop Owner accepts it
app.MapPost("/api/account/inquiries/{id}/cancel", (HttpContext ctx, string id) =>
{
    if (SignedIn(ctx) is not { } a) return Deny();
    bool mine = false, cancelled = false, spam = false;
    var q = store.UpdateInquiry(id, x =>
    {
        mine = x.UserId == a.Id;
        if (!mine || !x.CustomerCanCancel) return false;
        spam = x.Status == "spam";
        x.Status = "cancelled"; x.CancelledByCustomer = DateTime.Now;
        return cancelled = true;
    });
    if (q == null || !mine) return Results.NotFound(new { error = "missing" });
    if (!cancelled) return q.Status == "cancelled" ? Results.Ok(new { q.Status }) : Results.Conflict(new { error = "accepted", q.Status });
    if (!spam)
    {
        var shop = store.Settings.Shop;
        _ = mailer.Send(string.IsNullOrWhiteSpace(shop.NotifyEmail) ? shop.Email : shop.NotifyEmail, $"Отказано запитване {q.Id} — {q.Customer.Name}",
            $"Клиентът отказа запитване {q.Id} от профила си.\nДата на отказа: {q.CancelledByCustomer:dd.MM.yyyy HH:mm}\n\nКлиент: {q.Customer.Name}\nТелефон: {q.Customer.Phone}\nИмейл: {q.Customer.Email}", []);
    }
    return Results.Ok(new { q.Status });
});

// ---------------- Admin API ----------------

// The Shop Owner logs in in two steps: the password gives a short-lived ticket, and the ticket plus a code from the
// phone gives the session. The first time, the ticket comes with a new key for the phone (QR code).
var tickets = new ConcurrentDictionary<string, Ticket>();
string NewTicket(Account a, string? secret, bool replace)
{
    foreach (var (k, v) in tickets) if (v.Expires < DateTime.UtcNow) tickets.TryRemove(k, out _);
    var id = Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
    tickets[id] = new Ticket(a, DateTime.UtcNow.AddMinutes(10), secret, replace);
    return id;
}
Ticket? FindTicket(JsonObject body, bool replace) =>
    tickets.TryGetValue(In.Str(body["ticket"]) ?? "", out var t) && t.Expires > DateTime.UtcNow && t.Replace == replace ? t : null;
object SetUp(Account a, bool replace)
{
    var secret = Totp.NewSecret();
    return new { step = "setup", ticket = NewTicket(a, secret, replace), secret, uri = Totp.Uri("Sto i 12", a.Login, secret) };
}
IResult Locked() => Results.Json(new { error = "locked" }, statusCode: 429);

app.MapPost("/api/admin/login", (HttpContext ctx, JsonObject body) =>
{
    var login = (In.Str(body["login"]) ?? "").Trim();
    var (res, acc) = accounts.Login(login == "" ? Accounts.OwnerLogin : login, In.Str(body["password"]) ?? "", Ip(ctx), role: "owner", passwordOnly: true);
    if (res == LoginResult.Locked) return Locked();
    if (acc == null) return Deny();
    // lost phone and no backup codes: a file named reset-2fa in the data folder starts the set-up again
    var reset = Directory.GetFiles(dataDir, "reset-2fa*");
    if (reset.Length > 0)
    {
        accounts.RemoveTwoFactor(acc.Id);
        foreach (var f in reset) File.Delete(f);
        app.Logger.LogWarning("Two-factor login was reset with the file data/reset-2fa");
    }
    return Results.Ok(accounts.HasTwoFactor(acc.Id) ? new { step = "code", ticket = NewTicket(acc, null, false) } : SetUp(acc, false));
});

app.MapPost("/api/admin/login/code", (HttpContext ctx, JsonObject body) =>
{
    if (FindTicket(body, false) is not { } t) return Results.Json(new { error = "expired" }, statusCode: 401);
    var code = In.Str(body["code"]) ?? "";
    List<string>? backupCodes = null;
    if (t.Secret != null)
    {
        backupCodes = accounts.EnableTwoFactor(t.Account.Id, t.Secret, code, false);
        if (backupCodes == null) return Results.Json(new { error = "code" }, statusCode: 401);
        accounts.LoginDone(t.Account, Ip(ctx));
    }
    else
    {
        var res = accounts.CheckCode(t.Account.Id, code, Ip(ctx));
        if (res == LoginResult.Locked) return Locked();
        if (res != LoginResult.Ok) return Results.Json(new { error = "code" }, statusCode: 401);
    }
    tickets.TryRemove((string)body["ticket"]!, out _);
    SetCookie(ctx, Cookie, accounts.StartSession(t.Account.Id, Accounts.OwnerSessionLife, Ip(ctx), ctx.Request.Headers.UserAgent.ToString()), Accounts.OwnerSessionLife);
    LearnSiteUrl(ctx);
    return Results.Ok(new { ok = true, backupCodes });
});

app.MapPost("/api/admin/logout", (HttpContext ctx) =>
{
    if (ctx.Request.Cookies.TryGetValue(Cookie, out var t)) accounts.EndSession(t);
    ctx.Response.Cookies.Delete(Cookie);
    return Results.Ok();
});

var admin = app.MapGroup("/api/admin").AddEndpointFilter(async (ic, next) =>
{
    var path = ic.HttpContext.Request.Path.Value ?? "";
    if (path.EndsWith("/login") || path.EndsWith("/logout")) return await next(ic);
    return IsAdmin(ic.HttpContext) ? await next(ic) : Deny();
});

admin.MapGet("/me", () => Results.Ok(new { ok = true }));
// the last letter that could not be sent (null while everything is fine)
admin.MapGet("/mail", () => Results.Ok(new { failure = mailer.Failure }));
// tries the mailbox by sending a letter to itself, and saves it only when that worked
admin.MapPost("/mail/test", async (JsonObject body) =>
{
    var old = store.Settings.Smtp;
    string F(string k) => In.OneLine(In.Str(body[k])) is { Length: <= 200 } v ? v : "";
    var cfg = new SmtpCfg { Host = F("host"), Port = (int)In.Num(body["port"], 65535), Ssl = In.Bool(body["ssl"]) ?? true, User = F("user"), From = F("from"), Password = In.Str(body["password"]) ?? "" };
    if (cfg.Port < 1) cfg.Port = 587;
    cfg.Fill();
    if (cfg.Password == "********")   // the saved password goes only to the server and mailbox it was saved for
    {
        if (cfg.Host != old.Host || cfg.User != old.User) return Results.BadRequest(new { error = "password" });
        cfg.Password = old.Password;
    }
    if (!Regex.IsMatch(cfg.User, @"^[^@\s]+@[^@\s]+\.[^@\s]+$") || cfg.Password == "") return Results.BadRequest(new { error = "fields" });
    if (cfg.Host == "") return Results.BadRequest(new { error = "host" });
    var name = store.Settings.Shop.Name;
    if (await mailer.Test(cfg, cfg.User, $"{name}: пробно писмо", $"Това е пробно писмо от сайта {name}.\r\n\r\nПощата е настроена правилно. Писмата за забравена парола и известията за поръчки ще се изпращат от този адрес.\r\n") is { } bad)
        return Results.Json(new { bad.error, bad.detail }, statusCode: 400);
    store.Settings.Smtp = cfg; store.SaveSettings();
    return Results.Ok(new { cfg.Host, cfg.Port, cfg.Ssl, cfg.User, cfg.From });
});

// second login step: its state, another phone, new backup codes (both changes ask for the password again)
admin.MapGet("/2fa", (HttpContext ctx) => { var i = accounts.TwoFactorInfo(Owner(ctx)!.Id)!.Value; return Results.Ok(new { i.since, i.backupLeft }); });
IResult WithPassword(HttpContext ctx, JsonObject body, Func<Account, object> work)
{
    var me = Owner(ctx)!;
    var res = accounts.Login(me.Login, In.Str(body["password"]) ?? "", Ip(ctx), role: "owner", passwordOnly: true).result;
    return res == LoginResult.Locked ? Locked() : res != LoginResult.Ok ? Results.BadRequest(new { error = "wrong" }) : Results.Ok(work(me));
}
admin.MapPost("/2fa/phone", (HttpContext ctx, JsonObject body) => WithPassword(ctx, body, me => SetUp(me, true)));
admin.MapPost("/2fa/backup", (HttpContext ctx, JsonObject body) => WithPassword(ctx, body, me => new { backupCodes = accounts.NewBackupCodes(me.Id) }));
admin.MapPost("/2fa/confirm", (HttpContext ctx, JsonObject body) =>
{
    if (FindTicket(body, true) is not { Secret: not null } t) return Results.BadRequest(new { error = "expired" });
    var codes = accounts.EnableTwoFactor(t.Account.Id, t.Secret, In.Str(body["code"]) ?? "", true, ctx.Request.Cookies[Cookie]);
    if (codes == null) return Results.BadRequest(new { error = "code" });
    tickets.TryRemove((string)body["ticket"]!, out _);
    return Results.Ok(new { ok = true, backupCodes = codes });
});

admin.MapGet("/settings", () =>
{
    var s = JsonSerializer.SerializeToNode(store.Settings, Store.Json)!.AsObject();
    s.Remove("adminHash"); s.Remove("adminSalt");
    if (s["smtp"] is JsonObject smtp) smtp["password"] = string.IsNullOrEmpty(store.Settings.Smtp.Password) ? "" : "********";
    return Results.Ok(s);
});

admin.MapPut("/settings", async (Settings s) =>
{
    s.Clean(store.Settings);
    var job = translator.Start();
    await job.Settings(s, store.Settings);
    store.ReplaceSettings(s); ExportStatic();
    return Results.Ok(new { ok = true, job.Translated, job.Untranslated });
});

// a JPEG sent by the panel as a data: address; null when it is anything else
static byte[]? Jpeg(JsonNode? n)
{
    const string head = "data:image/jpeg;base64,";
    if (In.Str(n) is not { } s || !s.StartsWith(head)) return null;
    var b = new byte[(s.Length - head.Length) * 3 / 4 + 3];
    return Convert.TryFromBase64String(s[head.Length..], b, out var len) && len > 3 && b[0] == 0xFF && b[1] == 0xD8 && b[2] == 0xFF ? b[..len] : null;
}

// photo for the home page (tab "Сайт"); it is used once the settings are saved with it
admin.MapPost("/site-image", (JsonObject body) =>
{
    if (Jpeg(body["img"]) is not { } img) return Results.BadRequest(new { error = "image" });
    var dir = Path.Combine(dataDir, "uploads", "site"); Directory.CreateDirectory(dir);
    var name = $"hero-{DateTime.Now:yyMMddHHmmss}.jpg";
    File.WriteAllBytes(Path.Combine(dir, name), img);
    return Results.Ok(new { path = $"uploads/site/{name}" });
});

admin.MapPost("/password", (HttpContext ctx, JsonObject body) =>
{
    var me = Owner(ctx)!; var cur = In.Str(body["current"]) ?? ""; var nw = In.Str(body["new"]) ?? "";
    var check = accounts.Login(me.Login, cur, Ip(ctx), role: "owner", passwordOnly: true).result;
    if (check == LoginResult.Locked) return Locked();
    if (check != LoginResult.Ok) return Results.BadRequest(new { error = "wrong" });
    if (!Accounts.PasswordOk(nw)) return Results.BadRequest(new { error = "weak" });
    accounts.SetPassword(me.Id, nw, ctx.Request.Cookies[Cookie]);
    var f = Path.Combine(dataDir, "admin-initial-password.txt"); if (File.Exists(f)) File.Delete(f);
    return Results.Ok(new { ok = true });
});

// accounts and the login log (customers' accounts can be blocked or deleted; the owner's cannot).
// The password is asked for every time the tab is opened: it gives a key that the page keeps only while the tab is shown.
// The key works only with the same login session, and stops 10 minutes after its last use.
var accountKeys = new ConcurrentDictionary<string, (string Session, DateTime Expires)>();
admin.MapPost("/accounts/unlock", (HttpContext ctx, JsonObject body) => WithPassword(ctx, body, _ =>
{
    foreach (var (k, v) in accountKeys) if (v.Expires < DateTime.UtcNow) accountKeys.TryRemove(k, out var _);
    var key = Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
    accountKeys[key] = (ctx.Request.Cookies[Cookie]!, DateTime.UtcNow.AddMinutes(10));
    return new { key };
}));
var locked = admin.MapGroup("").AddEndpointFilter(async (ic, next) =>
{
    var key = ic.HttpContext.Request.Headers["X-Accounts-Key"].ToString(); var session = ic.HttpContext.Request.Cookies[Cookie];
    if (!accountKeys.TryGetValue(key, out var v) || v.Session != session || v.Expires < DateTime.UtcNow)
        return Results.Json(new { error = "password" }, statusCode: 403);
    accountKeys[key] = (v.Session, DateTime.UtcNow.AddMinutes(10));
    return await next(ic);
});
// leaving the tab: the key stops at once
locked.MapPost("/accounts/lock", (HttpContext ctx) => { accountKeys.TryRemove(ctx.Request.Headers["X-Accounts-Key"].ToString(), out _); return Results.Ok(new { ok = true }); });
locked.MapGet("/accounts", () =>
{
    var counts = store.ListInquiries().Where(q => q.UserId != null).GroupBy(q => q.UserId!.Value).ToDictionary(g => g.Key, g => g.Count());
    return Results.Ok(accounts.List().Select(a => new { a.Id, a.Login, a.Name, a.Phone, a.Role, a.Created, a.LastLogin, a.Disabled, inquiries = counts.GetValueOrDefault(a.Id) }));
});
locked.MapPatch("/accounts/{id:long}", (long id, JsonObject body) =>
{
    if (In.Bool(body["disabled"]) is { } d) accounts.SetDisabled(id, d);
    return Results.Ok(new { ok = true });
});
locked.MapDelete("/accounts/{id:long}", (long id) => accounts.Delete(id) ? Results.Ok(new { ok = true }) : Results.NotFound());
locked.MapGet("/logins", () => Results.Ok(accounts.RecentLogins()));

admin.MapGet("/designs", (bool? removed) => Results.Ok(store.Designs.Where(d => removed == true || !d.Deleted)));

// takes designs out of the catalogue, or puts them back; the photo and data stay, so old orders still show them
admin.MapPost("/designs/removed", (JsonObject body) =>
{
    var ids = (body["ids"] as JsonArray)?.Select(x => x?.ToString() ?? "").ToHashSet() ?? new();
    var removed = In.Bool(body["removed"]) ?? true;
    var changed = store.Designs.Where(d => ids.Contains(d.Id) && d.Deleted != removed).ToList();
    // a design cannot come back while its category is removed
    var active = store.Settings.Site.ActiveCategories(); var blocked = removed ? 0 : changed.RemoveAll(d => !active.Contains(d.Cat));
    foreach (var d in changed) d.Deleted = removed;
    if (changed.Count > 0) { store.SaveDesigns(); ExportStatic(); }
    return Results.Ok(new { changed = changed.Count, blocked });
});

// the list of categories (tab "Сайт"): these changes are saved at once, apart from the other settings
object Categories()
{
    var site = store.Settings.Site;
    return new
    {
        added = site.AddedCategories, removed = site.RemovedCategories,
        counts = store.Designs.Where(d => !d.Deleted).GroupBy(d => d.Cat).ToDictionary(g => g.Key, g => g.Count()),
        comeBack = store.Designs.Where(d => d.FromCat != null && (d.Cat == d.FromCat || !d.Deleted)).GroupBy(d => d.FromCat!).ToDictionary(g => g.Key, g => g.Count())   // how many designs return with a removed category
    };
}
admin.MapGet("/categories", () => Results.Ok(Categories()));

admin.MapPost("/categories", async (JsonObject body) =>
{
    string bg = SiteCategory.CleanName(In.Str(body["bg"])), en = SiteCategory.CleanName(In.Str(body["en"])); var site = store.Settings.Site;
    if (bg == "") return Results.BadRequest(new { error = "name" });
    if (site.AddedCategories.Any(c => !site.RemovedCategories.Contains(c.Id) && c.Bg.Equals(bg, StringComparison.InvariantCultureIgnoreCase))) return Results.Conflict(new { error = "exists" });
    if (site.AddedCategories.Count >= 100) return Results.BadRequest(new { error = "many" });
    var job = translator.Start();
    en = SiteCategory.CleanName(await job.Text(bg, en, "", ""));
    var c = store.AddCategory(bg, en); ExportStatic();
    return Results.Ok(new { c.Id, list = Categories(), job.Translated, job.Untranslated });
});

// moveTo: the category its designs go to; withDesigns: they leave the site together with it
admin.MapPost("/categories/{id}/remove", (string id, JsonObject body) =>
{
    var active = store.Settings.Site.ActiveCategories(); var to = In.Str(body["moveTo"]); if (to == "") to = null;
    if (!active.Contains(id)) return Results.NotFound(new { error = "category" });
    if (active.Count == 1) return Results.Conflict(new { error = "last" });
    if (to != null && (to == id || !active.Contains(to))) return Results.BadRequest(new { error = "category" });
    if (to == null && In.Bool(body["withDesigns"]) != true && store.Designs.Any(d => d.Cat == id && !d.Deleted)) return Results.Conflict(new { error = "designs" });
    store.RemoveCategory(id, to); ExportStatic();
    return Results.Ok(new { list = Categories() });
});

admin.MapPost("/categories/{id}/restore", (string id) =>
{
    if (!store.Settings.Site.RemovedCategories.Contains(id)) return Results.NotFound(new { error = "category" });
    store.RestoreCategory(id); ExportStatic();
    return Results.Ok(new { list = Categories() });
});

admin.MapPut("/designs/{id}", async (string id, Design upd) =>
{
    var d = store.Designs.FirstOrDefault(x => x.Id == id);
    if (d == null) return Results.NotFound();
    var job = translator.Start();
    var title = job.Text(upd.TitleBg ?? "", upd.TitleEn ?? "", d.TitleBg, d.TitleEn);
    var subs = job.Kinds(upd.Sub ?? "", store.Settings.Site.SubNames);
    upd.TitleEn = await title; store.AddSubNames(await subs);
    if (!string.IsNullOrWhiteSpace(upd.Cat) && upd.Cat != d.Cat && !store.Settings.Site.ActiveCategories().Contains(upd.Cat)) return Results.BadRequest(new { error = "category" });
    d.TitleBg = upd.TitleBg ?? ""; d.TitleEn = upd.TitleEn ?? ""; d.SizeX = upd.SizeX; d.SizeY = upd.SizeY; d.SizeZ = upd.SizeZ;
    d.Price = upd.Price; d.Hidden = upd.Hidden; d.Featured = upd.Featured; d.NeedsCleanup = upd.NeedsCleanup;
    if (!string.IsNullOrWhiteSpace(upd.Cat) && upd.Cat != d.Cat) { d.Cat = upd.Cat; d.FromCat = null; }
    d.Sub = upd.Sub ?? "";
    store.SaveDesigns(); ExportStatic();
    return Results.Ok(new { design = d, store.Settings.Site.SubNames, job.Translated, job.Untranslated });
});

// several designs to another category at once
admin.MapPost("/designs/move", (JsonObject body) =>
{
    var ids = (body["ids"] as JsonArray)?.Select(x => x?.ToString() ?? "").ToHashSet() ?? new(); var cat = In.Str(body["cat"]) ?? "";
    if (!store.Settings.Site.ActiveCategories().Contains(cat)) return Results.BadRequest(new { error = "category" });
    var changed = store.Designs.Where(d => ids.Contains(d.Id) && !d.Deleted && d.Cat != cat).ToList();
    foreach (var d in changed) { d.Cat = cat; d.FromCat = null; }
    if (changed.Count > 0) { store.SaveDesigns(); ExportStatic(); }
    return Results.Ok(new { changed = changed.Count });
});

admin.MapDelete("/designs/{id}", (string id) =>
{
    var d = store.Designs.FirstOrDefault(x => x.Id == id);
    if (d == null) return Results.NotFound();
    d.Deleted = true; store.SaveDesigns(); ExportStatic();
    return Results.Ok();
});

// new design photo: the panel resizes in the browser and sends full + thumbnail JPEG
admin.MapPost("/designs", async (JsonObject body) =>
{
    var job = translator.Start();
    store.AddSubNames(await job.Kinds(In.Str(body["sub"]) ?? "", store.Settings.Site.SubNames));
    var full = Jpeg(body["img"]); var thumb = Jpeg(body["thumb"]); var cat = In.Str(body["cat"]) ?? "";
    if (full == null || thumb == null) return Results.BadRequest(new { error = "image" });
    if (!store.Settings.Site.ActiveCategories().Contains(cat)) return Results.BadRequest(new { error = "category" });
    var dir = Path.Combine(dataDir, "uploads", "designs"); Directory.CreateDirectory(dir);
    string id;
    do id = "u" + DateTime.Now.ToString("yyMMddHHmmss") + RandomNumberGenerator.GetInt32(100_000, 1_000_000);
    while (File.Exists(Path.Combine(dir, id + ".jpg")));
    File.WriteAllBytes(Path.Combine(dir, id + ".jpg"), full);
    File.WriteAllBytes(Path.Combine(dir, id + "-t.jpg"), thumb);
    var d = new Design
    {
        Id = id, Cat = cat, Sub = In.Str(body["sub"]) ?? "", Img = $"uploads/designs/{id}.jpg", Thumb = $"uploads/designs/{id}-t.jpg",
        W = (int)In.Num(body["w"], 100_000), H = (int)In.Num(body["h"], 100_000), Source = "panel upload"
    };
    store.AddDesign(d); ExportStatic();
    return Results.Ok(new { design = d, store.Settings.Site.SubNames, job.Translated, job.Untranslated });
});

// every order ever sent, newest first
admin.MapGet("/inquiries", () =>
{
    var logins = accounts.List().ToDictionary(a => a.Id, a => a.Login);
    var designs = store.Designs.GroupBy(d => d.Id).ToDictionary(g => g.Key, g => g.First());
    return Results.Ok(store.ListInquiries().Select(q =>
    {
        var d = q.DesignId != null ? designs.GetValueOrDefault(q.DesignId) : null;
        var shot = q.Kind == "builder" ? q.Files.FirstOrDefault(f => f.StartsWith("view-")) : null;
        return new
        {
            q.Id, q.Created, q.Status, q.Kind, q.Customer.Name, q.Customer.Phone, q.Customer.Email, q.Customer.Address, q.Customer.Message,
            q.Total, q.Price, q.Installation, q.DesignId, q.RequestedSize, q.Notes, q.CancelledByCustomer, warnings = q.Warnings.Count,
            title = (q.Bom?["summary"] as JsonArray)?.FirstOrDefault()?.ToString() ?? d?.TitleBg, d?.Cat, d?.Sub,
            thumb = shot != null ? $"/api/admin/inquiries/{q.Id}/files/{shot}" : d != null ? "/" + d.Thumb : null,
            account = q.UserId is { } u ? logins.GetValueOrDefault(u) : null
        };
    }));
});

// the design comes along even when it was hidden or deleted from the catalogue later
admin.MapGet("/inquiries/{id}", (string id) =>
{
    if (store.GetInquiry(id) is not { } q) return Results.NotFound();
    return Results.Ok(new
    {
        order = q, design = store.Designs.FirstOrDefault(d => d.Id == q.DesignId),
        account = q.UserId is { } u ? accounts.List().FirstOrDefault(a => a.Id == u)?.Login ?? "изтрит профил" : null
    });
});

admin.MapPatch("/inquiries/{id}", (string id, JsonObject body) =>
{
    // "was" is the status the panel was showing: if the customer cancelled in the meantime, nothing is overwritten
    string? status = In.Str(body["status"]), was = In.Str(body["was"]), error = null;
    var q = store.UpdateInquiry(id, x =>
    {
        if (x.Status == "damaged") { error = "damaged"; return false; }  // never overwrite the original file
        if (status != null && status != x.Status && !Inquiry.Statuses.Contains(status)) { error = "status"; return false; }
        if (status != null && status != was && status != x.Status)
        {
            if (was != null && was != x.Status) { error = "changed"; return false; }
            x.Status = status;
            if (status != "cancelled") x.CancelledByCustomer = null;
        }
        if (In.Str(body["notes"]) is { } n) x.Notes = Clip2(n, 10_000);
        return true;
    });
    if (q == null) return Results.NotFound();
    return error == "status" ? Results.BadRequest(new { error }) : error != null ? Results.Conflict(new { error }) : Results.Ok(q);
});

admin.MapGet("/inquiries/{id}/files/{name}", (string id, string name) =>
{
    var q = store.GetInquiry(id);
    if (q == null || !q.Files.Contains(name)) return Results.NotFound();
    var path = Path.Combine(store.InquiryDir(id), name);
    var type = Path.GetExtension(name).ToLowerInvariant() switch
    {
        ".png" => "image/png", ".jpg" or ".jpeg" => "image/jpeg", ".pdf" => "application/pdf", ".webp" => "image/webp",
        _ => "application/octet-stream"
    };
    return Results.File(path, type, type.StartsWith("image/") || type == "application/pdf" ? null : name);
});

app.Run();

/// <summary>A login waiting for its second step; Secret is set while a phone is being connected.</summary>
record Ticket(Account Account, DateTime Expires, string? Secret, bool Replace);
