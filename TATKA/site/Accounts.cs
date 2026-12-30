using System.Security.Cryptography;
using System.Text;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;

namespace Sto12;

// =====================================================================================
//  Accounts database, defined in C# (Entity Framework Core, code-first, SQLite file
//  data/accounts.db). The classes below ARE the tables: EF Core creates the database
//  from them on first start.
// =====================================================================================

/// <summary>Table "Users": the Shop Owner and the customers.</summary>
public class User
{
    public long Id { get; set; }
    /// <summary>E-mail for customers, "admin" for the Shop Owner. Unique, case-insensitive.</summary>
    public string Login { get; set; } = "";
    public string Name { get; set; } = "";
    public string Phone { get; set; } = "";
    /// <summary>Installation / delivery address, filled into inquiries.</summary>
    public string Address { get; set; } = "";
    /// <summary>"owner" or "customer".</summary>
    public string Role { get; set; } = UserRoles.Customer;
    /// <summary>PBKDF2-SHA256 (100 000 rounds) of the password, base64. The password itself is never stored.</summary>
    public string PasswordHash { get; set; } = "";
    public string PasswordSalt { get; set; } = "";
    public DateTime CreatedUtc { get; set; }
    public DateTime? LastLoginUtc { get; set; }
    /// <summary>Blocked by the Shop Owner: cannot log in.</summary>
    public bool Disabled { get; set; }

    public List<Session> Sessions { get; set; } = new();
    public List<PasswordReset> PasswordResets { get; set; } = new();
}

public static class UserRoles { public const string Owner = "owner", Customer = "customer"; }

/// <summary>Table "Sessions": who is logged in. Only a SHA-256 hash of the cookie token is kept.</summary>
public class Session
{
    public string TokenHash { get; set; } = "";
    public long UserId { get; set; }
    public User User { get; set; } = null!;
    public DateTime CreatedUtc { get; set; }
    public DateTime ExpiresUtc { get; set; }
    public string Ip { get; set; } = "";
    public string UserAgent { get; set; } = "";
}

/// <summary>Table "LoginAttempts": every login, good or bad (kept 180 days).</summary>
public class LoginAttempt
{
    public long Id { get; set; }
    public string Login { get; set; } = "";
    public long? UserId { get; set; }
    public User? User { get; set; }
    public DateTime AtUtc { get; set; }
    public bool Ok { get; set; }
    public string Ip { get; set; } = "";
    /// <summary>"" when it worked ("backup" with a backup code, "reset" with a new password from a reset link), else "wrong", "code" (wrong second step), "locked" or "disabled".</summary>
    public string Reason { get; set; } = "";
}

/// <summary>Table "PasswordResets": one-time "forgot password" links (valid 1 hour; only the token hash is kept).</summary>
public class PasswordReset
{
    public string TokenHash { get; set; } = "";
    public long UserId { get; set; }
    public User User { get; set; } = null!;
    public DateTime CreatedUtc { get; set; }
    public DateTime ExpiresUtc { get; set; }
    public string Ip { get; set; } = "";
}

/// <summary>Table "TwoFactor": the second login step of the Shop Owner (a code from an authenticator app).</summary>
public class TwoFactor
{
    public long UserId { get; set; }
    public User User { get; set; } = null!;
    /// <summary>The key shared with the phone (base32). It must be readable to check codes, so keep accounts.db private.</summary>
    public string Secret { get; set; } = "";
    public DateTime EnabledUtc { get; set; }
    /// <summary>The 30-second step of the last accepted code, so no code works twice.</summary>
    public long LastStep { get; set; }
    /// <summary>SHA-256 hashes of the unused backup codes, separated by spaces.</summary>
    public string BackupCodes { get; set; } = "";
}

public class AccountsDb(DbContextOptions<AccountsDb> options) : DbContext(options)
{
    public DbSet<TwoFactor> TwoFactor => Set<TwoFactor>();
    public DbSet<User> Users => Set<User>();
    public DbSet<Session> Sessions => Set<Session>();
    public DbSet<LoginAttempt> LoginAttempts => Set<LoginAttempt>();
    public DbSet<PasswordReset> PasswordResets => Set<PasswordReset>();

    protected override void OnModelCreating(ModelBuilder b)
    {
        b.Entity<TwoFactor>(e =>
        {
            e.HasKey(t => t.UserId);
            e.Property(t => t.UserId).ValueGeneratedNever();
            e.HasOne(t => t.User).WithOne().HasForeignKey<TwoFactor>(t => t.UserId).OnDelete(DeleteBehavior.Cascade);
        });
        b.Entity<User>(e =>
        {
            e.HasIndex(u => u.Login).IsUnique();
            e.Property(u => u.Login).HasMaxLength(160).UseCollation("NOCASE");
            e.Property(u => u.Name).HasMaxLength(120);
            e.Property(u => u.Phone).HasMaxLength(40);
            e.Property(u => u.Address).HasMaxLength(300);
            e.Property(u => u.Role).HasMaxLength(16);
            e.ToTable(t => t.HasCheckConstraint("CK_Users_Role", "Role IN ('owner', 'customer')"));
        });
        b.Entity<Session>(e =>
        {
            e.HasKey(s => s.TokenHash);
            e.HasOne(s => s.User).WithMany(u => u.Sessions).HasForeignKey(s => s.UserId).OnDelete(DeleteBehavior.Cascade);
            e.HasIndex(s => s.ExpiresUtc);
            e.Property(s => s.UserAgent).HasMaxLength(300);
        });
        b.Entity<LoginAttempt>(e =>
        {
            e.HasOne(a => a.User).WithMany().HasForeignKey(a => a.UserId).OnDelete(DeleteBehavior.SetNull);
            e.Property(a => a.Login).HasMaxLength(160).UseCollation("NOCASE");
            e.HasIndex(a => a.AtUtc);
        });
        b.Entity<PasswordReset>(e =>
        {
            e.HasKey(r => r.TokenHash);
            e.HasOne(r => r.User).WithMany(u => u.PasswordResets).HasForeignKey(r => r.UserId).OnDelete(DeleteBehavior.Cascade);
        });
    }

    // SQLite keeps no time zone: every time is stored in UTC and read back marked as UTC
    protected override void ConfigureConventions(ModelConfigurationBuilder c)
    {
        c.Properties<DateTime>().HaveConversion<UtcConverter>();
        c.Properties<DateTime?>().HaveConversion<UtcConverter>();
    }
    class UtcConverter() : Microsoft.EntityFrameworkCore.Storage.ValueConversion.ValueConverter<DateTime, DateTime>(
        v => v.ToUniversalTime(), v => DateTime.SpecifyKind(v, DateTimeKind.Utc));
}

/// <summary>Six-digit codes that change every 30 seconds, as in Google Authenticator, Microsoft Authenticator and others (RFC 6238, SHA-1).</summary>
public static class Totp
{
    const string Alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";

    public static string NewSecret() => RandomNumberGenerator.GetString(Alphabet, 32);   // 160 bits

    public static string Uri(string issuer, string login, string secret) =>
        $"otpauth://totp/{System.Uri.EscapeDataString(issuer)}:{System.Uri.EscapeDataString(login)}?secret={secret}&issuer={System.Uri.EscapeDataString(issuer)}";

    public static string Code(string secret, long step)
    {
        var key = new List<byte>(); int buffer = 0, bits = 0;
        foreach (var ch in secret)
        {
            buffer = (buffer << 5 | Alphabet.IndexOf(ch)) & 0xFFFF; bits += 5;
            if (bits >= 8) { bits -= 8; key.Add((byte)(buffer >> bits)); }
        }
        var msg = BitConverter.GetBytes(step);
        if (BitConverter.IsLittleEndian) Array.Reverse(msg);
        var h = HMACSHA1.HashData(key.ToArray(), msg);
        var o = h[^1] & 15;
        var n = (h[o] & 0x7F) << 24 | h[o + 1] << 16 | h[o + 2] << 8 | h[o + 3];
        return (n % 1_000_000).ToString("D6");
    }

    /// <summary>The step a code belongs to (now, or 30 seconds either side for a slightly wrong clock); null when wrong or already used.</summary>
    public static long? Match(string secret, string code, long after)
    {
        if (code.Length != 6 || !code.All(char.IsAsciiDigit)) return null;
        var now = DateTimeOffset.UtcNow.ToUnixTimeSeconds() / 30;
        for (var s = now - 1; s <= now + 1; s++)
            if (s > after && CryptographicOperations.FixedTimeEquals(Encoding.ASCII.GetBytes(Code(secret, s)), Encoding.ASCII.GetBytes(code))) return s;
        return null;
    }
}

// ---------- what the rest of the server sees ----------

/// <summary>An account as shown to the browser (never the password hash).</summary>
public record Account(long Id, string Login, string Name, string Phone, string Role, DateTime Created, DateTime? LastLogin, bool Disabled, string Address);

public record LoginEntry(long Id, string Login, DateTime At, bool Ok, string Ip, string Reason);

public enum LoginResult { Ok, Wrong, Locked, Disabled }

/// <summary>Account logic on top of <see cref="AccountsDb"/>: register, log in (with lock-out), sessions, password resets.</summary>
public class Accounts
{
    public const string OwnerLogin = "admin";
    public static readonly TimeSpan SessionLife = TimeSpan.FromDays(14), OwnerSessionLife = TimeSpan.FromHours(12);
    const int Iter = 100_000, MaxFails = 5, MaxFailsAnywhere = 20;
    static readonly TimeSpan FailWindow = TimeSpan.FromMinutes(15);
    readonly DbContextOptions<AccountsDb> _opt;

    /// <summary>Password rule: 8–200 characters with at least one capital letter, one small letter and one symbol.</summary>
    public static bool PasswordOk(string? pw) =>
        pw != null && pw.Length is >= 8 and <= 200 && pw.Any(char.IsUpper) && pw.Any(char.IsLower) && pw.Any(ch => !char.IsLetterOrDigit(ch) && !char.IsWhiteSpace(ch));

    public Accounts(string dataDir, Store store, ILogger<Accounts> log)
    {
        var file = Path.Combine(dataDir, "accounts.db");
        _opt = new DbContextOptionsBuilder<AccountsDb>().UseSqlite($"Data Source={file}").Options;
        using var db = Db();
        db.Database.EnsureCreated();
        db.Database.ExecuteSqlRaw("PRAGMA journal_mode = WAL;");
        // EnsureCreated does not add new tables to a database that already exists
        db.Database.ExecuteSqlRaw("""
            CREATE TABLE IF NOT EXISTS "TwoFactor" (
                "UserId" INTEGER NOT NULL CONSTRAINT "PK_TwoFactor" PRIMARY KEY,
                "Secret" TEXT NOT NULL, "EnabledUtc" TEXT NOT NULL, "LastStep" INTEGER NOT NULL, "BackupCodes" TEXT NOT NULL,
                CONSTRAINT "FK_TwoFactor_Users_UserId" FOREIGN KEY ("UserId") REFERENCES "Users" ("Id") ON DELETE CASCADE)
            """);

        if (!db.Users.Any(u => u.Role == UserRoles.Owner))
        {
            // the previous accounts file (plain SQL, data/sto12.db) is carried over once, then renamed
            var old = Path.Combine(dataDir, "sto12.db");
            if (File.Exists(old)) { ImportOld(db, old, log); SqliteConnection.ClearAllPools(); File.Move(old, old + ".imported", true); foreach (var x in new[] { "-wal", "-shm" }) if (File.Exists(old + x)) File.Delete(old + x); }
            // otherwise the Shop Owner account takes over the panel password kept in settings.json
            if (!db.Users.Any(u => u.Role == UserRoles.Owner))
            {
                db.Users.Add(new User { Login = OwnerLogin, Name = store.Settings.Shop.Name, Role = UserRoles.Owner,
                    PasswordHash = store.Settings.AdminHash, PasswordSalt = store.Settings.AdminSalt, CreatedUtc = DateTime.UtcNow });
                db.SaveChanges();
            }
            log.LogInformation("Accounts database ready (data/accounts.db); Shop Owner login is '{login}'", OwnerLogin);
        }
        var now = DateTime.UtcNow;
        db.Sessions.Where(s => s.ExpiresUtc < now).ExecuteDelete();
        db.PasswordResets.Where(r => r.ExpiresUtc < now).ExecuteDelete();
        var keep = now.AddDays(-180);
        db.LoginAttempts.Where(a => a.AtUtc < keep).ExecuteDelete();
    }

    static void ImportOld(AccountsDb db, string file, ILogger log)
    {
        using var c = new SqliteConnection($"Data Source={file};Mode=ReadOnly");
        c.Open();
        using var cmd = c.CreateCommand();
        var hasAddress = false;
        cmd.CommandText = "SELECT COUNT(*) FROM pragma_table_info('users') WHERE name = 'address'";
        hasAddress = (long)cmd.ExecuteScalar()! > 0;
        cmd.CommandText = $"SELECT login, name, phone, role, password_hash, password_salt, created_utc, last_login_utc, disabled{(hasAddress ? ", address" : "")} FROM users";
        using var r = cmd.ExecuteReader();
        var n = 0;
        while (r.Read())
        {
            db.Users.Add(new User
            {
                Login = r.GetString(0), Name = r.GetString(1), Phone = r.GetString(2), Role = r.GetString(3),
                PasswordHash = r.GetString(4), PasswordSalt = r.GetString(5),
                CreatedUtc = DateTime.Parse(r.GetString(6), null, System.Globalization.DateTimeStyles.AdjustToUniversal),
                LastLoginUtc = r.IsDBNull(7) ? null : DateTime.Parse(r.GetString(7), null, System.Globalization.DateTimeStyles.AdjustToUniversal),
                Disabled = r.GetInt64(8) == 1, Address = hasAddress ? r.GetString(9) : ""
            });
            n++;
        }
        db.SaveChanges();
        log.LogInformation("Imported {n} account(s) from the old data/sto12.db", n);
    }

    AccountsDb Db() => new(_opt);
    static Account ToAccount(User u) => new(u.Id, u.Login, u.Name, u.Phone, u.Role, u.CreatedUtc, u.LastLoginUtc, u.Disabled, u.Address);

    // ---------- accounts ----------

    /// <summary>Creates a customer account; null when the e-mail is already registered.</summary>
    // two sign-ups with one e-mail at the same moment: the unique index lets only the first one through
    public Account? Register(string email, string name, string phone, string password)
    {
        using var db = Db();
        if (db.Users.Any(u => u.Login == email)) return null;
        var (h, s) = Hash(password);
        var u = new User { Login = email, Name = name, Phone = phone, Role = UserRoles.Customer, PasswordHash = h, PasswordSalt = s, CreatedUtc = DateTime.UtcNow };
        db.Users.Add(u);
        try { db.SaveChanges(); }
        catch (DbUpdateException ex) when (ex.InnerException is SqliteException { SqliteErrorCode: 19 }) { return null; }
        return ToAccount(u);
    }

    public Account? ById(long id) { using var db = Db(); return db.Users.AsNoTracking().FirstOrDefault(u => u.Id == id) is { } u ? ToAccount(u) : null; }

    public List<Account> List()
    {
        using var db = Db();
        return db.Users.AsNoTracking().OrderByDescending(u => u.Role).ThenByDescending(u => u.CreatedUtc).AsEnumerable().Select(ToAccount).ToList();
    }

    public void UpdateProfile(long id, string name, string phone, string address)
    {
        using var db = Db();
        db.Users.Where(u => u.Id == id).ExecuteUpdate(s => s.SetProperty(u => u.Name, name).SetProperty(u => u.Phone, phone).SetProperty(u => u.Address, address));
    }

    public void SetDisabled(long id, bool disabled)
    {
        using var db = Db();
        var changed = db.Users.Where(u => u.Id == id && u.Role != UserRoles.Owner).ExecuteUpdate(s => s.SetProperty(u => u.Disabled, disabled));
        if (disabled && changed > 0) db.Sessions.Where(s => s.UserId == id).ExecuteDelete();
    }

    public bool Delete(long id)
    {
        using var db = Db();
        var u = db.Users.Include(x => x.Sessions).Include(x => x.PasswordResets).FirstOrDefault(x => x.Id == id && x.Role != UserRoles.Owner);
        if (u == null) return false;
        db.LoginAttempts.Where(a => a.UserId == id).ExecuteUpdate(s => s.SetProperty(a => a.UserId, (long?)null));
        db.Users.Remove(u);
        db.SaveChanges();
        return true;
    }


    /// <summary>Sets a new password and ends every other session of that account.</summary>
    public void SetPassword(long id, string password, string? keepToken = null)
    {
        var (h, s) = Hash(password);
        var keep = keepToken == null ? "" : TokenHash(keepToken);
        using var db = Db();
        db.Users.Where(u => u.Id == id).ExecuteUpdate(x => x.SetProperty(u => u.PasswordHash, h).SetProperty(u => u.PasswordSalt, s));
        db.Sessions.Where(x => x.UserId == id && x.TokenHash != keep).ExecuteDelete();
    }

    // ---------- logging in ----------

    // tries from one address are checked one after another, so many at once cannot slip past the count
    readonly object[] _gates = Enumerable.Range(0, 64).Select(_ => new object()).ToArray();
    object Gate(string ip) => _gates[(uint)ip.GetHashCode() % 64];

    /// <summary>
    /// Lock-out: 5 wrong passwords or codes from one address in 15 minutes. It is kept per address, so nobody else can lock
    /// the Shop Owner (or a customer) out. Tries refused during a lock-out don't count, so it always ends 15 minutes after the
    /// mistakes; a successful login clears the earlier mistakes made for that login from that address.
    /// Guessing spread over many addresses is stopped after 20 mistakes for one login, except for addresses that have
    /// logged in to it before. The Shop Owner's password needs no such limit once the second step is on: there it is on the codes.
    /// </summary>
    static bool IsLocked(AccountsDb db, string login, string ip, bool codeStep = false)
    {
        var since = DateTime.UtcNow - FailWindow;
        var rows = db.LoginAttempts.AsNoTracking()
            .Where(a => a.AtUtc > since && (a.Login == login || a.Ip == ip) && (a.Ok || a.Reason == "wrong" || a.Reason == "code"))
            .OrderBy(a => a.Id).Select(a => new { a.Login, a.Ip, a.Ok, a.Reason }).ToList();
        var here = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
        foreach (var a in rows.Where(a => a.Ip == ip)) here[a.Login] = a.Ok ? 0 : here.GetValueOrDefault(a.Login) + 1;
        if (here.Values.Sum() >= MaxFails) return true;

        if (!codeStep && db.TwoFactor.Any(t => t.User.Login == login)) return false;
        var mine = rows.Where(a => string.Equals(a.Login, login, StringComparison.OrdinalIgnoreCase)).ToList();
        var fails = mine.Skip(mine.FindLastIndex(a => a.Reason == "reset") + 1).Count(a => !a.Ok && (!codeStep || a.Reason == "code"));
        return fails >= MaxFailsAnywhere && !db.LoginAttempts.Any(a => a.Ok && a.Login == login && a.Ip == ip);
    }

    /// <summary>Checks a login (see <see cref="IsLocked"/> for the lock-out).</summary>
    /// <param name="passwordOnly">Only the first of two steps: a right password is not yet recorded as a login.</param>
    public (LoginResult result, Account? account) Login(string login, string password, string ip, string? role = null, bool passwordOnly = false)
    {
        lock (Gate(ip)) return LoginNow(login, password, ip, role, passwordOnly);
    }
    (LoginResult, Account?) LoginNow(string login, string password, string ip, string? role, bool passwordOnly)
    {
        using var db = Db();
        if (IsLocked(db, login, ip)) { Log(db, login, null, false, ip, "locked"); return (LoginResult.Locked, null); }

        var u = db.Users.FirstOrDefault(x => x.Login == login);
        if (u == null || (role != null && u.Role != role) || !Verify(password, u.PasswordHash, u.PasswordSalt))
        {
            Log(db, login, u?.Id, false, ip, "wrong");
            return (LoginResult.Wrong, null);
        }
        if (u.Disabled) { Log(db, login, u.Id, false, ip, "disabled"); return (LoginResult.Disabled, null); }
        if (passwordOnly) return (LoginResult.Ok, ToAccount(u));
        u.LastLoginUtc = DateTime.UtcNow;
        Log(db, login, u.Id, true, ip, "");
        return (LoginResult.Ok, ToAccount(u));
    }

    // ---------- second step: a code from an authenticator app (TOTP, RFC 6238), or a backup code ----------

    readonly object _codeLock = new();

    public bool HasTwoFactor(long userId) { using var db = Db(); return db.TwoFactor.Any(t => t.UserId == userId); }

    public (DateTime since, int backupLeft)? TwoFactorInfo(long userId)
    {
        using var db = Db();
        return db.TwoFactor.AsNoTracking().FirstOrDefault(t => t.UserId == userId) is { } t ? (t.EnabledUtc, SplitCodes(t.BackupCodes).Count) : null;
    }

    /// <summary>Checks the second step and records the login. Wrong codes count towards the same lock-out as wrong passwords.</summary>
    public LoginResult CheckCode(long userId, string code, string ip)
    {
        lock (_codeLock)
        {
            using var db = Db();
            var u = db.Users.FirstOrDefault(x => x.Id == userId && !x.Disabled);
            var t = db.TwoFactor.FirstOrDefault(x => x.UserId == userId);
            if (u == null || t == null) return LoginResult.Wrong;
            if (IsLocked(db, u.Login, ip, codeStep: true))
            {
                Log(db, u.Login, u.Id, false, ip, "locked");
                return LoginResult.Locked;
            }
            code = new string(code.Where(char.IsLetterOrDigit).ToArray()).ToUpperInvariant();
            var reason = "";
            if (Totp.Match(t.Secret, code, t.LastStep) is { } step) t.LastStep = step;
            else
            {
                var codes = SplitCodes(t.BackupCodes);
                if (code.Length != BackupLength || !codes.Remove(TokenHash(code))) { Log(db, u.Login, u.Id, false, ip, "code"); return LoginResult.Wrong; }
                t.BackupCodes = string.Join(' ', codes);
                reason = "backup";
            }
            u.LastLoginUtc = DateTime.UtcNow;
            Log(db, u.Login, u.Id, true, ip, reason);
            return LoginResult.Ok;
        }
    }

    /// <summary>Turns the second step on (or moves it to another phone) once the phone shows a right code. Ends the other sessions; returns new backup codes, or null when the code is wrong.</summary>
    public List<string>? EnableTwoFactor(long userId, string secret, string code, bool replace, string? keepToken = null)
    {
        lock (_codeLock)
        {
            using var db = Db();
            var t = db.TwoFactor.FirstOrDefault(x => x.UserId == userId);
            if (t != null && !replace) return null;   // set up from another window meanwhile
            if (Totp.Match(secret, new string(code.Where(char.IsAsciiDigit).ToArray()), 0) is not { } step) return null;
            if (t == null) db.TwoFactor.Add(t = new TwoFactor { UserId = userId });
            var (codes, hashes) = NewCodes();
            t.Secret = secret; t.LastStep = step; t.EnabledUtc = DateTime.UtcNow; t.BackupCodes = hashes;
            db.SaveChanges();
            var keep = keepToken == null ? "" : TokenHash(keepToken);
            db.Sessions.Where(s => s.UserId == userId && s.TokenHash != keep).ExecuteDelete();
            return codes;
        }
    }

    public List<string> NewBackupCodes(long userId)
    {
        lock (_codeLock)
        {
            var (codes, hashes) = NewCodes();
            using var db = Db();
            db.TwoFactor.Where(t => t.UserId == userId).ExecuteUpdate(s => s.SetProperty(t => t.BackupCodes, hashes));
            return codes;
        }
    }

    /// <summary>For a lost phone without backup codes: the next login sets the second step up again.</summary>
    public void RemoveTwoFactor(long userId)
    {
        using var db = Db();
        db.TwoFactor.Where(t => t.UserId == userId).ExecuteDelete();
        db.Sessions.Where(s => s.UserId == userId).ExecuteDelete();
    }

    /// <summary>Records a login whose second step was just set up, or (reason "reset") one with a new password from a reset link.</summary>
    public void LoginDone(Account a, string ip, string reason = "")
    {
        using var db = Db();
        db.Users.Where(u => u.Id == a.Id).ExecuteUpdate(s => s.SetProperty(u => u.LastLoginUtc, DateTime.UtcNow));
        Log(db, a.Login, a.Id, true, ip, reason);
    }

    const int BackupLength = 8, BackupCount = 8;
    static List<string> SplitCodes(string s) => s.Split(' ', StringSplitOptions.RemoveEmptyEntries).ToList();
    static (List<string> codes, string hashes) NewCodes()
    {
        // no 0/O or 1/I, so they can be copied by hand
        var codes = Enumerable.Range(0, BackupCount).Select(_ => RandomNumberGenerator.GetString("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", BackupLength)).ToList();
        return (codes.Select(c => c[..4] + "-" + c[4..]).ToList(), string.Join(' ', codes.Select(TokenHash)));
    }

    static void Log(AccountsDb db, string login, long? userId, bool ok, string ip, string reason)
    {
        db.LoginAttempts.Add(new LoginAttempt { Login = login.Length > 160 ? login[..160] : login, UserId = userId, AtUtc = DateTime.UtcNow, Ok = ok, Ip = ip, Reason = reason });
        db.SaveChanges();
    }

    public List<LoginEntry> RecentLogins(int n = 200)
    {
        using var db = Db();
        return db.LoginAttempts.AsNoTracking().OrderByDescending(a => a.Id).Take(n).AsEnumerable()
            .Select(a => new LoginEntry(a.Id, a.Login, a.AtUtc, a.Ok, a.Ip, a.Reason)).ToList();
    }

    // ---------- sessions ----------

    public string StartSession(long userId, TimeSpan life, string ip, string userAgent)
    {
        var token = Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
        using var db = Db();
        db.Sessions.Add(new Session { TokenHash = TokenHash(token), UserId = userId, CreatedUtc = DateTime.UtcNow, ExpiresUtc = DateTime.UtcNow + life,
            Ip = ip, UserAgent = userAgent.Length > 300 ? userAgent[..300] : userAgent });
        db.SaveChanges();
        return token;
    }

    static readonly TimeZoneInfo ShopTime = TimeZoneInfo.FindSystemTimeZoneById("Europe/Sofia");
    /// <summary>The latest Monday 00:00 in Sofia, as UTC. The Shop Owner is logged out then: older sessions stop being valid.</summary>
    public static DateTime WeekStart(DateTime utc)
    {
        var day = TimeZoneInfo.ConvertTimeFromUtc(utc, ShopTime).Date;
        return TimeZoneInfo.ConvertTimeToUtc(day.AddDays(-(((int)day.DayOfWeek + 6) % 7)), ShopTime);
    }

    /// <summary>The account a session token belongs to, if the session is still valid and the account enabled.</summary>
    public Account? BySession(string? token)
    {
        if (string.IsNullOrEmpty(token) || token.Length > 128) return null;
        var h = TokenHash(token); var now = DateTime.UtcNow;
        using var db = Db();
        var s = db.Sessions.AsNoTracking().Include(s => s.User).FirstOrDefault(s => s.TokenHash == h && s.ExpiresUtc > now && !s.User.Disabled);
        if (s == null || (s.User.Role == UserRoles.Owner && s.CreatedUtc < WeekStart(now))) return null;
        return ToAccount(s.User);
    }

    public void EndSession(string? token)
    {
        if (string.IsNullOrEmpty(token)) return;
        var h = TokenHash(token);
        using var db = Db();
        db.Sessions.Where(s => s.TokenHash == h).ExecuteDelete();
    }

    // ---------- forgotten password ----------

    /// <summary>A one-time reset link token (valid 1 hour) for an enabled customer account; null when there is none.
    /// At most 3 links per account per hour.</summary>
    public (string token, Account acc)? CreateReset(string email, string ip)
    {
        using var db = Db();
        var u = db.Users.AsNoTracking().FirstOrDefault(x => x.Login == email && x.Role == UserRoles.Customer && !x.Disabled);
        if (u == null) return null;
        var hourAgo = DateTime.UtcNow.AddHours(-1);
        if (db.PasswordResets.Count(r => r.UserId == u.Id && r.CreatedUtc > hourAgo) >= 3) return null;
        var token = Convert.ToHexString(RandomNumberGenerator.GetBytes(32));
        db.PasswordResets.Add(new PasswordReset { TokenHash = TokenHash(token), UserId = u.Id, CreatedUtc = DateTime.UtcNow, ExpiresUtc = DateTime.UtcNow.AddHours(1), Ip = ip });
        db.SaveChanges();
        return (token, ToAccount(u));
    }

    /// <summary>Whether a reset link is still valid.</summary>
    public bool ResetValid(string token)
    {
        var h = TokenHash(token); var now = DateTime.UtcNow;
        using var db = Db();
        return db.PasswordResets.Any(r => r.TokenHash == h && r.ExpiresUtc > now);
    }

    /// <summary>Sets the new password from a reset link (used once), ends all sessions; the account, or null if the link is invalid.</summary>
    public Account? Reset(string token, string password)
    {
        var h = TokenHash(token); var now = DateTime.UtcNow;
        long uid;
        using (var db = Db())
        {
            var r = db.PasswordResets.AsNoTracking().FirstOrDefault(x => x.TokenHash == h && x.ExpiresUtc > now);
            if (r == null) return null;
            uid = r.UserId;
            db.PasswordResets.Where(x => x.UserId == uid).ExecuteDelete();
        }
        SetPassword(uid, password);
        return ById(uid);
    }

    // ---------- helpers ----------

    public static (string hash, string salt) Hash(string pw)
    {
        var salt = RandomNumberGenerator.GetBytes(16);
        return (Convert.ToBase64String(Rfc2898DeriveBytes.Pbkdf2(pw, salt, Iter, HashAlgorithmName.SHA256, 32)), Convert.ToBase64String(salt));
    }

    static bool Verify(string pw, string hash, string salt)
    {
        if (string.IsNullOrEmpty(hash) || string.IsNullOrEmpty(salt)) return false;
        var h = Rfc2898DeriveBytes.Pbkdf2(pw, Convert.FromBase64String(salt), Iter, HashAlgorithmName.SHA256, 32);
        return CryptographicOperations.FixedTimeEquals(h, Convert.FromBase64String(hash));
    }

    static string TokenHash(string token) => Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(token)));
}
