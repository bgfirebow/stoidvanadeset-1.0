# Сто и дванадесет — website (placeholder version)

ASP.NET Core (.NET 10) server + plain HTML/JS front end. 3D builder uses three.js, maps use Leaflet/OpenStreetMap (both loaded from CDNs). Clicking the map in the inquiry form fills in the address via the free OpenStreetMap Nominatim service (max 1 request/second, no key; `js/geo.js`), and the marker starts at the address in the customer's account.

## Run locally

```
dotnet run --project D:/PROJ/TATKA/site/Sto12.csproj --urls http://127.0.0.1:5112
```

Open http://127.0.0.1:5112. Shop Owner Panel: http://127.0.0.1:5112/admin.html
Panel: `/admin.html`, user `admin`. The first start creates a random password in `data/admin-initial-password.txt` — change it in Панел → Настройки (the file is then deleted).

**Two-factor login:** the panel needs the password and a 6-digit code from an authenticator app (Google Authenticator, Microsoft Authenticator…). The first login with the password shows a QR code to connect the phone, then 8 one-time backup codes. Another phone or new backup codes: Панел → Настройки → "Вход с код от телефона". Lost phone and no backup codes: create an empty file `data/reset-2fa` on the server and log in with the password; the set-up starts again and the file is deleted. Wrong codes count towards the same lock-out as wrong passwords (5 in 15 minutes). The server's clock must be right.

**Log-outs:** a panel login lasts 12 hours, and every login ends on Monday at 00:00 Sofia time (`Accounts.WeekStart`). Customers' logins are not affected.

**Accounts tab:** asks for the password every time it is opened; the server refuses the customer list, the login log, blocking and deleting without it. After 10 minutes without use it asks again. Wrong passwords count towards the lock-out.

**Lock-out:** 5 wrong passwords or codes from one address (IP) stop that address for 15 minutes. Other addresses are not affected, so nobody can lock the Shop Owner out. Guessing one login from many addresses is stopped after 20 mistakes, except for addresses that have logged in to it before.

In Панел → **Сайт** the owner changes the site without code: announcement bar, texts (BG/EN), button colour, home page photo, sections and the list of categories.

**English by itself** (`Translator.cs`): when the owner saves something in Bulgarian in the panel, the server fills in the English. This covers site texts, the announcement, category names, design names and kinds ("Вид"), via the free MyMemory service (api.mymemory.translated.net: no key, about 5,000 characters a day, and the text is sent to them). Names and short headings are asked inside a sentence about wrought iron, because a word alone often comes back wrong ("Маса" gave "Maeses", "Мангали" gave "Gypsies"). The words that must always read the same are listed in `Translator.cs`: add a word to `Known` when the service gets it wrong; `InPages` must stay the same as `SUB_EN` in `wwwroot/js/common.js`. An answer that makes no sense is not used and the (EN) field stays empty. People's names, the address and usual opening hours are written in Latin letters on the server, without the service. The English is replaced only when the Bulgarian changed and the English was not edited in the same save; an empty (EN) field is translated again on the next save. Without internet everything is still saved, and the panel says that the English is missing.

**Logo**: `wwwroot/img/logo.svg`, redrawn from `../1798065191120.png`; used in the header, the panel, the quote and as the browser icon.

**Categories** (Панел → Категории): "+ Добави категория" adds one, "✕ Премахни" removes one; both are saved at once. Every ticked category is shown on the site, also one without designs yet ("По поръчка"). "+ Добави модели" or the number of designs opens them in "Дизайни", where a photo can be uploaded or ticked designs moved from another category ("Премести"). Removing takes the designs off the site together with the category, or moves them to another one; nothing is deleted, and "Премахнати категории" puts the category back with its designs. The built-in list is in `wwwroot/js/common.js` (`BUILT_IN_CATS`) and `Models.cs` (`Design.BuiltInCategories`); what the owner changes is in `data/settings.json` (`addedCategories`, `removedCategories`), and a design remembers its removed category in `fromCat`.

## Run with VS Code "Go Live" (Live Server extension)

Open `D:\PROJ\TATKA\site` (or `D:\PROJ\TATKA`, or `D:\PROJ`) as the folder in VS Code and click **Go Live** in the status bar. It opens http://127.0.0.1:5500.

- **Go Live alone**: home, catalogue and 3D designs work. A blue bar says sending inquiries and the owner panel need the server.
- **Go Live + server**: everything works. The task "Сто и дванадесет: start server" starts the server when the folder opens (VS Code asks once to allow automatic tasks; or run it from Terminal → Run Task). Live Server forwards `/api` to it.

The catalogue files Go Live uses (`wwwroot/static-data/`) are rewritten by the server each time it starts or the panel changes something. Photos uploaded from the panel only show when the server is running.

## On the internet

Address: https://preotkrivanegk.com/stoidvanadeset/ (a folder on shared hosting; the domain itself shows another site, which is never touched).

**Every update on GitHub updates the site by itself.** A push to `main` that changes `TATKA/site/wwwroot` or `TATKA/site/hosting` starts `.github/workflows/deploy.yml`, which makes the copy for the hosting (`hosting/build.py`) and uploads only the changed files over FTPS (`hosting/deploy.py`). The first upload takes much longer than the later ones. To start it by hand: GitHub → Actions → "Update the website" → Run workflow.

- **Password**: kept only in the repository's encrypted secrets (GitHub → Settings → Secrets and variables → Actions): `FTP_USERNAME` and `FTP_PASSWORD`. The repository is public, so never write them in a file. After changing the FTP password on the hosting, change the secret too.
- **What is uploaded is listed on the hosting** in `.deploy.json`; only those files are ever replaced or deleted. Changes made there by hand are overwritten the next time that file changes.
- **The hosting has PHP only, no .NET**, so the Shop Owner Panel is not there; it works only where the C# server runs. In the copy for the hosting `HOSTED` in `js/common.js` is `true`: the link to the panel is hidden, inquiries go to `hosting/inquiry.php` and the accounts to `hosting/api.php`.
- **Customers' accounts** work there as they do here (register, sign in, forgotten password, details, "Моите запитвания", cancelling), with the same rules and lock-outs; `hosting/api.php` answers the same requests as `/api/account/*` in `Program.cs`, so **a change in one belongs in the other too**. They are a separate list: accounts made here do not exist there, and the other way round. They are kept in an SQLite file in `private/` with a random name (written in `private/config.php`); neither is on GitHub or touched by an upload, so **back that folder up over FTP** from time to time. Errors are written to `private/errors.log`.
  Without the panel there, every inquiry stays "Получено" for the customer until they cancel it (the shop then gets a letter), and an account can be blocked or deleted only in the database file.
- **Inquiries** arrive as a letter to the shop's email (the one in Настройки, through `static-data/config.json`), with the customer's files and the 3D pictures, up to 15 MB of files together. They do not show in the panel, and there is no DXF drawing; the cut list is in the letter. A copy of the text is kept on the hosting in `private/orders.php` (it cannot be opened from the internet; read it over FTP, and delete old ones from time to time, because they hold customers' data). The form, the accounts and a whole visit in a browser are tested by `.github/workflows/test-hosting.yml` (`hosting/test-*`), without real letters.
- **Changes made in the panel** (texts, categories, designs) are written to `wwwroot/static-data/` on this computer and reach the internet when that folder is uploaded to GitHub. Photos added from the panel are in `data/uploads` and are not on the hosting.
- **Addresses in the pages are relative** (`catalog.html`, `img/…`, not `/catalog.html`), because the site is in a folder there.

## Pages

| Page | What it does |
|---|---|
| `/` | Home: hero, the categories (17 to begin with), how it works, contact + map |
| `/catalog.html` | 1,877 designs by category/sub-type; each opens with size/price and an inquiry form; the 307 designs that have a 3D model (every design of the loungers, signs, panels, decorations, curtain rods, wine racks, shelves and plant stands; 18 hooks, 18 fireplace pieces, 10 fences, 8 gates, 10 railings, 12 beds; 10 tables, 10 seats, 10 lamps, 10 mirrors) get a Photo ↔ 3D switch there |
| `/builder.html` | Price, colour and quote page for one 3D design (opened from its catalogue item, no menu link). Fences, gates, railings and beds are in `js/builder/presets.js`, the other categories in `js/builder/items.js` (written by Blender, see below). For the first group the photo details (bands, scrolls, twisted bars, rosettes…) are the `deco` options documented in `js/builder/model.js`. What is shown is the design's Blender model from `wwwroot/models/<id>.glb`, the same file on computers and phones. The numbers in `presets.js` (and the scrollwork traced from the photos in `traced.js`, and the whole panels and bed boards traced in `panels.js`) still give the text, cut list and DXF, and a simpler generated model appears if the file cannot be loaded. Beds are shown as a bare metal frame; the switch "Матрак и възглавници" in the 3D view (`preview.js`) adds everything that is not metal: mattress, cover, pillows, wooden slats and upholstery (`BEDDING` in `view3d.js`). The pictures in a quote or inquiry show what the customer has on screen |
| `/quote.html` | Printable quote (customer saves it as PDF) |
| `/admin.html` | Orders (every inquiry sent from the site: search, status filter, notes, files; refreshes itself every 30 s), site content, accounts, designs, settings |

**Cancelling:** a signed-in customer can cancel their own order from "Моите запитвания" while its status is Ново, Свързан or Оферирано. Once the Shop Owner accepts it (button "Приеми поръчката", or any later status) only the Shop Owner can cancel it. The rule is `Inquiry.CustomerCanCancel` in `Models.cs`. A cancelled order stays in the panel, marked "от клиента", and the Shop Owner gets an email.

## Where things are stored (`data/`, not in git)

- `settings.json` — rates, profiles, template settings, shop info, SMTP
- `accounts.db` — accounts database (SQLite, defined in C# with Entity Framework Core — the classes `User`, `Session`, `LoginAttempt`, `PasswordReset`, `TwoFactor` and `AccountsDb` in `Accounts.cs`; it is created from them on first start). Holds the Shop Owner login (`admin`), customer accounts, sessions, password-reset links and the login log. Passwords are stored only as PBKDF2 hashes and must have 8+ characters with a capital letter, a small letter and a symbol. Back it up together with the rest of `data/`. (`sto12.db.imported` is the older accounts file, already copied in — it can be deleted.)
- `designs.json` — catalogue (seeded from `seed/photos.json` on first start). A design removed in Панел → Дизайни stays here with `deleted: true`, so it can be put back and old orders still show it
- `inquiries/<year-nnnn>/` — inquiry JSON, DXF blueprint, 3D snapshots, customer files. Saved before the drawing/files are processed, so an order is never lost; problems are listed in the panel as warnings. Suspected spam and unreadable files are listed too
- `outbox/` — copies of emails while SMTP is not configured, and of every email that could not be sent (the panel then shows a notice with the reason)
- `uploads/` — design photos added from the panel

## Placeholders — still to replace

- **Prices**: the site shows no prices — every item says "При запитване". The rates in `data/settings.json` are samples (there is no panel tab for them; stop the server before editing the file); they are only used for the internal estimate the Shop Owner sees with each inquiry.
- **Shop email / hours**: sample values in Панел → Настройки. Phones are real (second contact name still to add).
- **Email**: in Настройки type a Gmail address and an app password (myaccount.google.com/apppasswords) and press "Изпрати пробно писмо и запази"; it is saved only when the letter was accepted. Other mail services: "Пощата не е Gmail" (STARTTLS, port 587). Otherwise emails go to `data/outbox`. Until then "Забравена парола?" tells customers to call instead of promising a letter.
- **Address of the site**: fill in "Адрес на сайта в интернет" in Настройки (it also fills itself in the first time the Shop Owner logs in on the real address). Links for a forgotten password use only this address; without it they are not sent, except when the site is opened on this computer.
- **Web server in front**: if one runs on the same computer (IIS, nginx, a tunnel), it must send `X-Forwarded-For` and `X-Forwarded-Proto`, so that each visitor gets their own limits.
- **Privacy text**: draft, needs review.
- **Photos**: near-duplicates removed, everything resized, and 94 photos cleaned with IOPaint (LaMa): camera date stamps, other shops' web addresses / logos / catalogue captions, and people. Rules and hand-drawn boxes are in `seed/clean-rules.txt`; cleaned copies in `seed/cleaned/`. Faint or unusual watermarks that text recognition misses can still exist — if you spot one, add a `box` rule and re-run (see below).
  People: d1873 and the right man on d1161 painted out; d0187, d1018 and d1161 cropped where painting out could not rebuild the ironwork. Face detection misses people seen from behind, so check by eye too.
  `tools/find-people.ps1` (Windows face detection) found 3 photos with people — d0187, d1161, d1873; they are flagged "Нужно почистване" and hidden until edited. Face detection misses people seen from behind, so check the rest by eye. Use the flag filter in Дизайни to track photos still to clean.

## Photo pipeline

`tools/process-photos.ps1` (Windows PowerShell 5.1) rebuilds `wwwroot/img/catalog` and `seed/photos.json` from `../Father project pics/Ковано желязо`. A photo with a cleaned copy in `seed/cleaned/<id>.jpg` is used instead of its original.

### Cleaning photos (watermarks, dates, people)

IOPaint is installed in `D:\DOWNLOADS\IOPaint` (its own Python; uses the NVIDIA GPU). All scripts run in Windows PowerShell 5.1; the order is written at the top of `tools/clean-photos.ps1`:

1. `tools/find-text.ps1` and `tools/find-text.ps1 -Rotate -Out seed\text-hits-vertical.json`: find text with Windows OCR.
2. `tools/make-masks.ps1`: build masks from the hits plus `seed/clean-rules.txt` (`approve`, `skip`, `box`, `poly`, `crop`, `faint`).
3. `iopaint run --model=lama --device=cuda --image=tools\_work\in --mask=tools\_work\mask --output=tools\_work\out`
4. `tools/review-sheet.ps1 -After tools\_work\out`: before/after sheets to check by eye.
5. `tools/clean-photos.ps1`: install into the site (originals kept in `tools/_work/originals`).

## Blender models (`blender/`)

There are two groups. **Fences, gates, railings, beds** are described in the site's own code (`js/builder/`) and Blender makes them from those measurements. **All other categories** are described only in `items/*.py`, and Blender writes everything the site needs about them.

Every 3D design has one file, `wwwroot/models/<id>.glb`, and computers and phones load the same one. The designs are built at their finest level (`k.fine` in `forge.py`: veined leaves, rounded edges, welds, screws); the third value in `k.lod(full, phone, fine)` belongs to it. The `phone` values and branches in the scripts are left over from the time phones had files of their own and are no longer used.

The last step of every build is `glb.py`. It works out how much light reaches each point (joints, creases, undersides) by casting rays with the Embree library that comes with Blender, adds points where the shade changes, makes the soft shadow on the floor or wall (`contact`) and packs the file with `EXT_meshopt_compression`, which three.js reads with its `meshopt_decoder`. Weld beads where bars touch come from `forge.touches`; the light in lamp shades from `lamplight` in `items/core.py`.

The viewer (`js/builder/view3d.js`) gives every design a surface worked out per pixel: hammered steel, stone, wood grain, cloth weave, wire mesh (`SURFACE`), glass (`pane`), lit bulbs (`bulb`). It draws a new picture only when something has changed, and the shadows once per model; code that changes the scene must call `redraw()`. On a device that is too slow while the model is being turned it draws fewer pixels until the movement stops (see the loop in the constructor); the models stay the same.

| File | What it does |
|---|---|
| `export.js`, `split.py` | take the measured shapes of the designs from the site into `shapes/<id>.json` (run again after a change in `js/builder/`) |
| `make_items.py` | builds the designs of `items/`: `<id>.glb`, `<id>.json` (sizes, description, cut list, centre lines for the drawing) and the list `js/builder/items.js` |
| `items/<category>.py` | lamps, tables, seating, mirrors, fireplace, hooks, plant stands, shelves, wine racks, decorations, curtain rods, signs, panels, loungers; one function per design |
| `items/core.py` | the parts these designs are made of (bars, scrolls, leaves, cut sheets, glass, cushions …) and how sizes, weight and cut list are worked out |
| `items/props.py` | what stands on the furniture in the photos: glasses, crockery, baskets, plants, flowers, books, towels, hats, shoe boxes … |
| `items/planters.py`, `items/homeware.py` | the plant stands, window boxes and balcony planters (48 of the 58); magazine racks, pot racks, a clothes rail, andirons, log holders and screens |
| `items/trace.py`, `items/traces/` | outlines read off a photo |
| `make.py` | builds the fences, gates, railings and beds in Blender from `shapes/` (all but `b-knot`) |
| `glb.py` | the last step for all of them: shade in the joints, the soft shadow on floor and wall, the packed file |
| `forge.py` | the forged parts: bars, twisted bars, bent scrolls, spear heads, collars, clamps, rosettes, leaves, locks, hinges |
| `masonry.py` | walls, pillars and slabs: stone, brick, blocks, render, mouldings (coloured per point, no pictures) |
| `bedding.py` | mattress, cover, pillows, slats, upholstery |
| `styles.py` | what each photo shows beyond the measurements: the casting on the bars, hammered or twisted steel, the stone around it |
| `b-knot/` | the first bed, built by its own scripts: `bed.py`, `bedding.py`, and `build.py`, which writes the file for the site |

```
blender -b --factory-startup --python make.py -- --no-render --jobs 3   (all designs but b-knot, three at a time)
blender -b --factory-startup --python make.py -- f-arch g-wicket       (some)
blender -b --factory-startup --python make.py -- f-arch --draft        (only into blender/preview, with pictures)
blender -b --factory-startup --python b-knot/build.py

blender -b --factory-startup --python make_items.py -- --no-render --jobs 8       (all designs of items/, eight at a time: about 7 minutes)
blender -b --factory-startup --python make_items.py -- lamps t-bistro    (a category, a design; with a picture in blender/preview)
blender -b --factory-startup --python make_items.py -- lamps --draft     (only into blender/preview)
```

To add a lamp, table …: write a function with `@item(id, photo, category, name bg, name en, colour, …)` in `items/<category>.py`, run `make_items.py` for it and reload the page. Ids are small letters and dashes and must be new. Sizes are read off the photos. For scrollwork, read a whole line with its spirals as a list of points from an enlarged photo and draw it with one `o.rod(spl(points), width, e='k')`. The weight comes from the volume of the model. `tex` (0 to 1) is how strongly the steel looks hammered.

`patina=(colour, amount, darkening)` in `@item(...)` makes raised edges look rubbed to that colour, as on the photos; the darkening (0 to 1, optional) makes the paint in the hollows darker. It shows in the design's own colour; in another colour the edges just get lighter.

To see what a change does, build with `--draft --out DIR` and compare the files with `wwwroot/models`. Keep a file below about 6 MB, because phones download it too: `with coarse(o):` for things that stand in piles, `o.many = True` for dozens of bottles.

Parts made inside `with o.optional():` (cushions, bottles, firewood, plants, towels) are hidden until the visitor switches them on, like the mattress of a bed. The label of the switch comes from `opt=` (`OPTS` in `items/core.py`); if a file has nothing to switch on, the page hides the switch. Curtain rods are modelled short, with both ends; they are made to the width of the window.

Shelf brackets are sold as a set of two (`pair=True`, built with `bracketpair`): weight and cut list are for both, the size and the drawing for one. The board on them is made inside `with o.sample():`; it is always shown, never counted, and the page warns that the shelf is not included (`preview.js`). Give every new bracket the same treatment.

Materials are told apart by name: `steel` takes the customer's colour, `bronze` is the patina of the castings, `stone` carries its own colours; `mattress`, `linen`, `pillow`, `slats`, `upholstery` are the bed's; `wood`, `glass`, `mirror`, `shade`, `glow`, `cloth`, `gloss`, `metal`, `mesh`, `bottle` (tinted glass), `wicker`, `copper` (polished copper; `copperRoom` in `view3d.js` is what it reflects) belong to the designs of `items/` and carry their own colours (`brass` and `thread` are ready-made shades of `metal` and `cloth`), and an `x-` in front marks an optional part, a `p-` an example that is not part of the product (the board on the brackets). Site axes: x along the run, y up, z towards the viewer, metres. `make.py` skips `b-knot`, which has its own script. The finished scenes can be opened in Blender from `blender/scenes/`.
