using System.Net;
using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace Sto12;

/// <summary>
/// Writes the English of what the Shop Owner typed in Bulgarian in the panel. Sentences go to the free MyMemory service (no key);
/// names, addresses and usual opening hours are done here. The rule for every pair of fields is in <see cref="Job.Pair"/>.
/// </summary>
public class Translator(string? url, ILogger<Translator> log)
{
    readonly string _url = url ?? "https://api.mymemory.translated.net/get";
    readonly HttpClient _http = new() { Timeout = TimeSpan.FromSeconds(10) };
    readonly SemaphoreSlim _atOnce = new(4);

    public Job Start() => new(this);

    static bool Cyrillic(string s) => s.Any(c => c is >= '\u0400' and <= '\u04FF');

    /// <summary>English of a Bulgarian text; null when it could not be translated.</summary>
    async Task<string?> Translate(string bg, CancellationToken stop)
    {
        if (Known.TryGetValue(bg.Trim(), out var known) || InPages.TryGetValue(bg.Trim(), out known)) return known;
        try
        {
            var parts = await Task.WhenAll(Pieces(bg).Select(p => Cyrillic(p) ? Ask(p, stop) : Task.FromResult<string?>(p)));
            return parts.Any(p => p == null) ? null : string.Join(' ', parts);
        }
        catch (Exception e) when (e is HttpRequestException or OperationCanceledException or JsonException or KeyNotFoundException or InvalidOperationException)
        {
            log.LogWarning("Translation failed: {error}", e.Message);
            return null;
        }
    }

    // A word alone gets whatever somebody once saved for it ("Маса" came back as "Maeses"), so a name is asked inside a sentence about this trade.
    const string Context = "Изделия от ковано желязо: ";
    static bool IsName(string s) => s.Length <= 80 && !Regex.IsMatch(s, @"[.!?…:](\s|$)");
    static string InContext(string s) => Context + (s.Length > 1 && char.IsUpper(s[1]) ? s : char.ToLowerInvariant(s[0]) + s[1..]) + ".";
    /// <summary>The name out of "Wrought iron products: tables."; empty when the answer is something else.</summary>
    static string OutOfContext(string en) => Regex.Match(en, @"^[^:]*\biron\b[^:]*:\s*(.+?)\.?$", RegexOptions.IgnoreCase).Groups[1].Value;

    static readonly (string from, string to)[] Clearer = [("мангалите", "барбекютата"), ("мангали", "барбекюта"), ("мангалът", "барбекюто"), ("мангала", "барбекюто"), ("мангал", "барбекю")];
    /// <summary>The service does not know the word "мангал" (it answered "Gypsies", "woks" and "rakes"), so it is asked for "барбекю".</summary>
    static string Clear(string s)
    {
        foreach (var (from, to) in Clearer) s = Regex.Replace(s, from, m => char.IsUpper(m.Value[0]) ? char.ToUpperInvariant(to[0]) + to[1..] : to, RegexOptions.IgnoreCase);
        return s;
    }

    /// <summary>The machine translation when there is one; the first answer can be of another, similar text.</summary>
    static string Best(JsonElement root)
    {
        if (root.TryGetProperty("matches", out var all) && all.ValueKind == JsonValueKind.Array)
            foreach (var m in all.EnumerateArray())
                if (m.TryGetProperty("created-by", out var by) && by.ToString() == "MT!" && m.TryGetProperty("translation", out var en) && en.ToString() != "") return en.ToString();
        return root.GetProperty("responseData").GetProperty("translatedText").GetString() ?? "";
    }

    async Task<string?> Ask(string text, CancellationToken stop)
    {
        var name = IsName(text); var ask = Clear(text); if (name) ask = InContext(ask);
        await _atOnce.WaitAsync(stop);
        try
        {
            using var r = await _http.GetAsync($"{_url}?langpair=bg%7Cen&q={Uri.EscapeDataString(ask)}", stop);
            r.EnsureSuccessStatusCode();
            using var doc = JsonDocument.Parse(await r.Content.ReadAsStringAsync(stop));
            var root = doc.RootElement;
            // the service reports its own errors (such as the daily limit) in the body, as a number or as text
            var status = root.GetProperty("responseStatus").ToString();
            var answer = In.OneLine(WebUtility.HtmlDecode(Best(root)).Replace("<", "").Replace(">", ""));
            var en = name ? OutOfContext(answer) : answer;
            var insult = Regex.IsMatch(en, @"\bgyps(y|ies)\b", RegexOptions.IgnoreCase) && !text.Contains("циган", StringComparison.OrdinalIgnoreCase);
            if (status != "200" || !en.Any(char.IsLetter) || insult || Cyrillic(en) || answer.StartsWith("MYMEMORY WARNING", StringComparison.OrdinalIgnoreCase))
            {
                log.LogWarning("Translation refused: {status} {text}", status, answer);
                return null;
            }
            return char.IsUpper(text[0]) ? char.ToUpperInvariant(en[0]) + en[1..] : en;
        }
        finally { _atOnce.Release(); }
    }

    /// <summary>The service takes at most 500 bytes at a time: whole sentences, and words when one sentence is longer.</summary>
    static List<string> Pieces(string text)
    {
        const int max = 480;
        static int Size(string s) => Encoding.UTF8.GetByteCount(s);
        var list = new List<string>(); var cur = "";
        void Add(string s) { if (cur != "" && Size(cur) + 1 + Size(s) > max) { list.Add(cur); cur = ""; } cur = cur == "" ? s : cur + " " + s; }
        foreach (var sentence in Regex.Split(In.OneLine(text), @"(?<=[.!?…])\s+"))
            if (Size(sentence) <= max) Add(sentence);
            else foreach (var word in sentence.Split(' ', StringSplitOptions.RemoveEmptyEntries)) Add(word);
        if (cur != "") list.Add(cur);
        return list;
    }

    // ----- done here, without the service -----

    /// <summary>Latin letters by the official Bulgarian rules (-ия at the end of a word is -ia).</summary>
    public static string Latin(string s) => Dxf.Translit(Regex.Replace(s, @"(?<=\p{L})ия\b", "ia"));

    /// <summary>"гр. София, бул. Европа 138" → "Sofia, Evropa Blvd 138"</summary>
    public static string Address(string bg)
    {
        const RegexOptions I = RegexOptions.IgnoreCase;
        var parts = bg.Split(',', StringSplitOptions.TrimEntries | StringSplitOptions.RemoveEmptyEntries).Select(p =>
        {
            p = Regex.Replace(p, @"^(гр|с)\.\s*|^град\s+", "", I);
            foreach (var (from, to) in new[] { (@"бул(?:\.|евард\b)", "Blvd"), (@"ул(?:\.|ица\b)", "St"), (@"пл(?:\.|ощад\b)", "Sq"), (@"(?:ж\.?\s?к\.?|кв\.)(?=\s)", "district") })
                p = Regex.Replace(p, $@"^{from}\s*(.+?)(\s+№?\s*\d.*)?$", $"$1 {to}$2", I);
            foreach (var (from, to) in new[] { ("бл", "bl."), ("вх", "entr."), ("ет", "floor"), ("ап", "apt.") })
                p = Regex.Replace(p, $@"\b{from}\.\s*", to + " ", I);
            return Latin(Regex.Replace(p, @"№\s*", ""));
        });
        return string.Join(", ", parts);
    }

    static readonly (string bg, string en)[] HourWords = [("понеделник", "Mon"), ("вторник", "Tue"), ("сряда", "Wed"), ("четвъртък", "Thu"), ("петък", "Fri"), ("събота", "Sat"), ("неделя", "Sun"),
        ("пон", "Mon"), ("пн", "Mon"), ("вто", "Tue"), ("вт", "Tue"), ("сря", "Wed"), ("ср", "Wed"), ("чет", "Thu"), ("чт", "Thu"), ("пет", "Fri"), ("пт", "Fri"), ("съб", "Sat"), ("сб", "Sat"), ("нед", "Sun"), ("нд", "Sun"),
        ("почивен ден", "closed"), ("почивни дни", "closed"), ("почивка", "closed"), ("затворено", "closed"), ("всеки ден", "every day"), ("и", "and")];
    /// <summary>"Пон–Пет 8:00–18:00, Нед затворено"; null when there are other words in it.</summary>
    public static string? Hours(string bg)
    {
        var s = Regex.Replace(bg, @"(?<=\d)\s*ч\b\.?", "");
        foreach (var (from, to) in HourWords) s = Regex.Replace(s, $@"\b{from}\b\.?", to, RegexOptions.IgnoreCase);
        return Cyrillic(s) ? null : s.Trim(' ', ',');
    }

    /// <summary>The words of this trade, so they always read the same: the categories (as in wwwroot/js/common.js) and words the service gets wrong.</summary>
    static readonly Dictionary<string, string> Known = new(StringComparer.InvariantCultureIgnoreCase)
    {
        ["Огради и врати"] = "Fences & gates", ["Огради"] = "Fences", ["Парапети"] = "Railings", ["Столове и пейки"] = "Chairs & benches",
        ["Лампи"] = "Lamps", ["Огледала"] = "Mirrors", ["Цветарници"] = "Plant stands", ["Стелажи и конзоли"] = "Shelves & brackets",
        ["Винарници"] = "Wine racks", ["Корнизи"] = "Curtain rods", ["Декорации"] = "Decorations", ["Пана"] = "Decorative panels", ["Табели"] = "Signs", ["Шезлонги"] = "Loungers",
        ["Прибори и решетки за камина"] = "Fireplace tools & screens",
        ["Мангали"] = "Barbecues", ["Мангал"] = "Barbecue", ["Скари"] = "Grills", ["Скара"] = "Grill", ["Маса"] = "Table", ["Врата"] = "Gate", ["Решетка"] = "Grille",
    };

    /// <summary>The kinds that the pages translate themselves: the same list as SUB_EN in wwwroot/js/common.js. The pages know them only with these capital letters.</summary>
    static readonly Dictionary<string, string> InPages = new(StringComparer.InvariantCultureIgnoreCase)
    {
        ["Закачалки"] = "Coat hooks", ["Маси"] = "Tables",
        ["Аксесоари"] = "Accessories", ["Кухненски"] = "Kitchen", ["Стенни"] = "Wall", ["Тоалетни"] = "Bathroom", ["Щендери"] = "Coat stands", ["Висящи"] = "Hanging",
        ["Комплекти"] = "Sets", ["Лампиони"] = "Street lamps", ["Модерни"] = "Modern", ["Настолни"] = "Table", ["Фенери"] = "Lanterns", ["Високи"] = "Tall",
        ["Маси Със Столове"] = "Tables with chairs", ["Нощни маси"] = "Bedside tables", ["Холна"] = "Coffee tables", ["Овални"] = "Oval", ["Прави"] = "Straight",
        ["Тоалетки"] = "Dressing tables", ["Врати"] = "Gates", ["Без рамка"] = "Frameless", ["Кобилици Дъга"] = "Arched", ["Междинни"] = "Between walls",
        ["Готов елемент"] = "Ready-made", ["На Тераси"] = "Balconies", ["Френски прозорци"] = "French balconies", ["Дърварник"] = "Log holders", ["Прибори"] = "Tools",
        ["Решетки"] = "Screens", ["Легла"] = "Beds", ["С надстройка"] = "Four-poster", ["Спални"] = "Bedroom sets", ["Етажерки"] = "Shelving units", ["Конзоли"] = "Brackets",
        ["Стилаж"] = "Racks", ["Бар Столове"] = "Bar stools", ["Пейки"] = "Benches", ["Столове"] = "Chairs", ["С подлакътници"] = "With armrests", ["Табуретки"] = "Stools",
        ["Фотьойли"] = "Armchairs", ["Парапетни"] = "Railing planters",
    };
    static readonly HashSet<string> InPagesExactly = new(InPages.Keys, StringComparer.Ordinal);

    /// <summary>One save in the panel: translates what changed and counts what worked. All of it together takes at most 25 seconds.</summary>
    public class Job(Translator tr)
    {
        readonly CancellationTokenSource _stop = new(TimeSpan.FromSeconds(25));
        int _done, _failed;
        public int Translated => _done;
        public int Untranslated => _failed;

        /// <summary>
        /// The English to save. What the owner wrote in English is kept. It is translated when it is empty, when it is itself in Bulgarian,
        /// or when only the Bulgarian was changed. When translating fails it is left empty, so the next save tries again.
        /// </summary>
        async Task<string> Pair(string bg, string en, string oldBg, string oldEn, Func<string, Task<string?>> work)
        {
            bg = bg.Trim(); en = en.Trim();
            var from = Cyrillic(en) ? en : bg;
            if (from == bg && en != "" && (en != (oldEn ?? "").Trim() || bg == (oldBg ?? "").Trim())) return en;
            if (from == "") return "";
            if (!Cyrillic(from)) return from;
            var res = await work(from);
            Interlocked.Increment(ref res == null ? ref _failed : ref _done);
            return res ?? "";
        }

        public Task<string> Text(string bg, string en, string oldBg, string oldEn) => Pair(bg, en, oldBg, oldEn, s => tr.Translate(s, _stop.Token));

        /// <summary>Kinds of a design ("Маси / Кръгли") that have no English yet. The key is written as the pages show it, with a capital letter.</summary>
        public async Task<Dictionary<string, string>> Kinds(string sub, Dictionary<string, string> have)
        {
            var names = sub.Split(" / ", StringSplitOptions.RemoveEmptyEntries).Select(p => char.ToUpperInvariant(p[0]) + p[1..])
                .Where(p => p.Length <= 60 && Cyrillic(p) && !InPagesExactly.Contains(p) && !have.ContainsKey(p)).Distinct().Take(5).ToList();
            var en = await Task.WhenAll(names.Select(p => Text(p, "", "", "")));
            return names.Zip(en).Where(x => x.Second != "").ToDictionary(x => x.First, x => x.Second);
        }

        public async Task Settings(Settings s, Settings old)
        {
            static string Cut(string v, int n) => v.Length > n ? v[..n].Trim() : v;
            var work = new List<Task>();
            async Task Two(TwoLang now, TwoLang? was, int max) => now.En = Cut(await Text(now.Bg, now.En, was?.Bg ?? "", was?.En ?? ""), max);

            foreach (var (k, v) in s.Site.Texts) work.Add(Two(v, old.Site.Texts.GetValueOrDefault(k), 600));
            work.Add(Two(s.Site.Announcement, old.Site.Announcement, 300));
            foreach (var (k, v) in s.Site.CategoryNames) work.Add(Two(v, old.Site.CategoryNames.GetValueOrDefault(k), 60));
            // a category added while there was no translation
            foreach (var c in old.Site.AddedCategories.Where(c => c.En == "" && !s.Site.CategoryNames.ContainsKey(c.Id) && !old.Site.RemovedCategories.Contains(c.Id)).ToList())
            {
                var name = s.Site.CategoryNames[c.Id] = new TwoLang();
                work.Add(((Func<Task>)(async () => name.En = Cut(await Text(c.Bg, "", "", ""), 60)))());
            }

            Shop(s.Shop, old.Shop, work);
            await Task.WhenAll(work);
            foreach (var k in s.Site.CategoryNames.Where(x => x.Value is { Bg: "", En: "" }).Select(x => x.Key).ToList()) s.Site.CategoryNames.Remove(k);
            foreach (var k in s.Site.Texts.Where(x => x.Value is { Bg: "", En: "" }).Select(x => x.Key).ToList()) s.Site.Texts.Remove(k);
        }

        void Shop(ShopInfo now, ShopInfo old, List<Task> work)
        {
            async Task Place() => now.AddressEn = await Pair(now.AddressBg, now.AddressEn, old.AddressBg, old.AddressEn, s => Task.FromResult<string?>(Address(s)));
            async Task Open() => now.HoursEn = await Pair(now.HoursBg, now.HoursEn, old.HoursBg, old.HoursEn, async s => Hours(s) ?? await tr.Translate(s, _stop.Token));
            async Task Person(ShopPhone p, ShopPhone? was) => p.NameEn = await Pair(p.NameBg, p.NameEn, was?.NameBg ?? "", was?.NameEn ?? "", s => Task.FromResult<string?>(Latin(s)));
            work.Add(Place()); work.Add(Open());
            for (var i = 0; i < now.Phones.Count; i++)
            {
                var p = now.Phones[i];
                work.Add(Person(p, old.Phones.FirstOrDefault(o => o.Number == p.Number) ?? old.Phones.ElementAtOrDefault(i)));
            }
        }
    }
}
