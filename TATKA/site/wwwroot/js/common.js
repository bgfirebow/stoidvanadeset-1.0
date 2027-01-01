// Shared helpers: language, header/footer, API, formatting.
export const LANGS = ['bg', 'en'];
// Bulgarian is the main language; English only when chosen.
export let lang = LANGS.includes(localStorage.getItem('sto12-lang')) ? localStorage.getItem('sto12-lang') : 'bg';

const T = {
  bg: {
    nav_home: 'Начало', nav_catalog: 'Каталог', nav_fence: '3D Огради', nav_gate: '3D Врати', nav_railing: '3D Парапети', nav_contact: 'Контакти', nav_account: 'Профил', acc_hello: 'Здравейте!', acc_hello_n: 'Здравейте, {n}', acc_signin: 'Вход / Регистрация', acc_mine: 'Моят профил', acc_login: 'Вход', acc_new: 'Нов клиент?', acc_register: 'Регистрирайте се', acc_orders: 'Моите запитвания', acc_details: 'Лични данни и адрес', acc_security: 'Парола и сигурност', acc_logout: 'Изход',
    sample_prices: 'Демо версия: цените в сайта са примерни и ще бъдат обновени.',
    hero_title: 'Ковано желязо и метални конструкции',
    hero_lead: 'Огради, врати, парапети, спални, лампи, огледала и декорации — изработени в нашата работилница в София. При много от моделите може да превключите между снимката и 3D модела.',
    hero_cta_builder: 'Огради и парапети в 3D', hero_cta_catalog: 'Разгледай каталога',
    builders_title: '3D модели', builders_lead: 'Готови модели по наши изпълнения. Превключете между снимката и 3D модела, изберете цвят и изпратете запитване.',
    tpl_fence: 'Огради', tpl_fence_desc: 'Готови модели огради — между зидани колони или върху зид.',
    tpl_gate: 'Портални врати', tpl_gate_desc: 'Готови модели врати — еднокрили и двукрили, прави или с дъга.',
    tpl_railing: 'Парапети за тераса', tpl_railing_desc: 'Готови модели парапети — монтирани отгоре на плочата или челно.',
    open_builder: 'Виж моделите в 3D', badge3d: '3D модел', see_price_3d: 'Цвят и запитване',
    cats_title: 'Какво изработваме', cats_lead: 'Модели от ковано желязо.',
    designs: 'модела', cat_empty_short: 'По поръчка',
    cat_empty: 'Тук скоро ще има снимки. Обадете ни се или ни пишете — изработваме по ваш размер.',
    how_title: 'Как работи',
    how_1: 'Изберете модел от каталога — при много от тях може да го разгледате и в 3D.',
    how_2: 'Въведете адреса за монтаж и изберете дали искате монтаж.',
    how_3: 'Изпратете запитване — без плащане онлайн.',
    how_4: 'Ние се свързваме с вас, уточняваме детайлите, срока и начина на плащане.',
    contact_title: 'Контакти', phone: 'Телефони', email: 'Имейл', address: 'Адрес', hours: 'Работно време',
    footer_rights: 'Всички права запазени.', privacy: 'Поверителност', admin: 'Вход за собственика',
    all: 'Всички', price_on_request: 'При запитване', size: 'Стандартен размер', size_none: 'По ваш размер',
    cm: 'см', show_more: 'Покажи още', ask_for_this: 'Искам този модел', category: 'Категория', type: 'Вид',
    euro_from: 'от',
    // inquiry
    inq_title: 'Изпращане на запитване', inq_lead: 'Не плащате нищо сега. Ще се свържем с вас, за да уточним детайлите, срока и начина на плащане.',
    name: 'Име и фамилия', phone_f: 'Телефон', email_f: 'Имейл', site_address: 'Адрес за монтаж / доставка',
    site_address_hint: 'Натиснете мястото на картата и адресът ще се попълни сам, или го напишете.',
    addr_searching: 'Търсим адреса…', addr_filled: 'Адресът е попълнен от картата. Ако не е точен, натиснете вярната сграда или го поправете. Добавете вход и етаж, ако има.',
    addr_none: 'Мястото е отбелязано, но не намерихме адрес. Моля, напишете го.', addr_use: 'Адрес от картата: {a}', addr_use_btn: 'Използвай този адрес',
    addr_back: 'Върни адреса от профила', addr_acc_searching: 'Търсим на картата адреса от профила ви…',
    addr_acc: 'Маркерът е на адреса от профила ви. Ако мястото не е точно, натиснете вярната сграда.',
    addr_acc_street: 'Намерихме улицата от профила ви, но не и точния номер. Натиснете вярната сграда на картата.',
    addr_acc_area: 'Намерихме само района на адреса от профила ви. Натиснете точното място на картата.',
    addr_acc_none: 'Не намерихме на картата адреса от профила ви. Натиснете мястото, за да го отбележите.',
    install_q: 'Желаете ли монтаж?', install_yes: 'Да, с монтаж', install_no: 'Не, само изработка',
    install_price: 'Монтаж', install_pin: 'Отбележете мястото на картата, за да уточним монтажа.',
    req_size: 'Желан размер (Ш × В × Д, см)', req_size_hint: 'Оставете празно за стандартния размер.',
    message: 'Съобщение', files: 'Скици, снимки или чертежи (по желание)', files_hint: 'JPG, PNG, PDF, DXF, DWG — до 6 файла, 15 MB всеки.',
    consent: 'Съгласен/на съм данните ми да бъдат използвани само за обработка на това запитване.',
    send: 'Изпрати запитване', sending: 'Изпращане…', required: 'Попълнете всички задължителни полета.',
    sent_title: 'Запитването е изпратено', sent_text: 'Номер на запитването: {id}. Ще се свържем с вас скоро.',
    bad_name: 'Напишете името си.', bad_phone: 'Проверете телефонния номер.', bad_email: 'Имейлът не е правилен. Проверете го, например ime@abv.bg.',
    bad_address: 'Напишете адреса по-подробно.', bad_consent: 'Отбележете, че сте съгласни с използването на данните ви.',
    files_many: 'Избрахте {n} файла. Може да изпратите най-много 6.', files_type: 'Файлът „{f}“ не е от приетите видове: JPG, PNG, HEIC, WEBP, PDF, DXF, DWG.', files_big: 'Файлът „{f}“ е над 15 MB.',
    rate_limited: 'Твърде много запитвания. Опитайте отново по-късно.', send_failed: 'Грешка при изпращане. Опитайте отново.',
    static_mode: 'Преглед без сървър (Go Live): изпращането на запитвания и панелът работят само когато сървърът е стартиран.', server_needed: 'Изпращането работи само когато сървърът е стартиран (вижте README).',
    close: 'Затвори', download_quote: 'Изтегли оферта (PDF)', km: 'км',
    product_price: 'Цена на изделието', total: 'Общо', min_order_note: 'Минимална стойност на поръчка: € {n}.',
  },
  en: {
    nav_home: 'Home', nav_catalog: 'Catalogue', nav_fence: '3D Fences', nav_gate: '3D Gates', nav_railing: '3D Railings', nav_contact: 'Contact', nav_account: 'Account', acc_hello: 'Hello!', acc_hello_n: 'Hello, {n}', acc_signin: 'Sign in / Register', acc_mine: 'My account', acc_login: 'Sign in', acc_new: 'New customer?', acc_register: 'Create an account', acc_orders: 'My inquiries', acc_details: 'Personal details and address', acc_security: 'Password and security', acc_logout: 'Sign out',
    sample_prices: 'Demo version: prices on this site are samples and will be updated.',
    hero_title: 'Wrought iron and metalwork',
    hero_lead: 'Fences, gates, railings, beds, lamps, mirrors and decorations — made in our workshop in Sofia. Many designs can be switched between the photo and a 3D model.',
    hero_cta_builder: 'Fences & railings in 3D', hero_cta_catalog: 'Browse the catalogue',
    builders_title: '3D designs', builders_lead: 'Ready-made designs from our own work. Switch between the photo and the 3D model, pick a colour and send an inquiry.',
    tpl_fence: 'Fences', tpl_fence_desc: 'Ready-made fences — between masonry pillars or on a wall.',
    tpl_gate: 'Gates', tpl_gate_desc: 'Ready-made gates — single or double leaf, straight or arched.',
    tpl_railing: 'Balcony railings', tpl_railing_desc: 'Ready-made railings — mounted on top of the slab or to its edge.',
    open_builder: 'See the designs in 3D', badge3d: '3D model', see_price_3d: 'Colour and inquiry',
    cats_title: 'What we make', cats_lead: 'Wrought-iron designs.',
    designs: 'designs', cat_empty_short: 'Made to order',
    cat_empty: 'Photos are coming soon. Call or write to us and we will make it to your size.',
    how_title: 'How it works',
    how_1: 'Pick a design from the catalogue — many can also be viewed in 3D.',
    how_2: 'Enter the installation address and choose whether you want installation.',
    how_3: 'Send an inquiry — nothing is paid online.',
    how_4: 'We contact you to agree the details, lead time and payment.',
    contact_title: 'Contact', phone: 'Phones', email: 'Email', address: 'Address', hours: 'Opening hours',
    footer_rights: 'All rights reserved.', privacy: 'Privacy', admin: 'Owner login',
    all: 'All', price_on_request: 'On request', size: 'Standard size', size_none: 'Made to your size',
    cm: 'cm', show_more: 'Show more', ask_for_this: 'I want this design', category: 'Category', type: 'Type',
    euro_from: 'from',
    inq_title: 'Send an inquiry', inq_lead: 'You pay nothing now. We will contact you to agree the details, lead time and payment.',
    name: 'Full name', phone_f: 'Phone', email_f: 'Email', site_address: 'Installation / delivery address',
    site_address_hint: 'Click the place on the map and the address fills in by itself, or type it.',
    addr_searching: 'Looking up the address…', addr_filled: 'Address filled in from the map. If it is not exact, click the right building or correct it. Add the entrance and floor if any.',
    addr_none: 'The place is marked, but we found no address there. Please type it.', addr_use: 'Address from the map: {a}', addr_use_btn: 'Use this address',
    addr_back: 'Restore my account address', addr_acc_searching: 'Finding your account address on the map…',
    addr_acc: 'The marker is at your account address. If the place is not exact, click the right building.',
    addr_acc_street: 'We found the street from your account, but not the exact number. Click the right building on the map.',
    addr_acc_area: 'We found only the area of your account address. Click the exact place on the map.',
    addr_acc_none: 'We could not find your account address on the map. Click the place to mark it.',
    install_q: 'Do you want installation?', install_yes: 'Yes, with installation', install_no: 'No, manufacture only',
    install_price: 'Installation', install_pin: 'Mark the place on the map so we can plan the installation.',
    req_size: 'Size you want (W × H × D, cm)', req_size_hint: 'Leave empty for the standard size.',
    message: 'Message', files: 'Sketches, photos or drawings (optional)', files_hint: 'JPG, PNG, PDF, DXF, DWG — up to 6 files, 15 MB each.',
    consent: 'I agree that my details are used only to handle this inquiry.',
    send: 'Send inquiry', sending: 'Sending…', required: 'Please fill in all required fields.',
    sent_title: 'Inquiry sent', sent_text: 'Inquiry number: {id}. We will contact you soon.',
    bad_name: 'Please enter your name.', bad_phone: 'Please check the phone number.', bad_email: 'The email is not valid. Please check it, for example name@mail.com.',
    bad_address: 'Please write the address in more detail.', bad_consent: 'Please tick that you agree to the use of your details.',
    files_many: 'You chose {n} files. You can send at most 6.', files_type: 'The file "{f}" is not an accepted type: JPG, PNG, HEIC, WEBP, PDF, DXF, DWG.', files_big: 'The file "{f}" is over 15 MB.',
    rate_limited: 'Too many inquiries. Please try again later.', send_failed: 'Sending failed. Please try again.',
    static_mode: 'Preview without the server (Go Live): sending inquiries and the owner panel only work when the server is running.', server_needed: 'Sending only works when the server is running (see README).',
    close: 'Close', download_quote: 'Download quote (PDF)', km: 'km',
    product_price: 'Product price', total: 'Total', min_order_note: 'Minimum order value: € {n}.',
  }
};

// the categories the site comes with; the owner can add, remove and rename them in the panel (tab "Сайт")
const BUILT_IN_CATS = {
  'fences-gates': ['Огради и врати', 'Fences & gates'],
  'railings': ['Парапети', 'Railings'],
  'beds': ['Спални', 'Beds'],
  'tables': ['Маси', 'Tables'],
  'seating': ['Столове и пейки', 'Chairs & benches'],
  'lamps': ['Лампи', 'Lamps'],
  'mirrors': ['Огледала', 'Mirrors'],
  'hooks': ['Закачалки', 'Hooks & hangers'],
  'fireplace': ['Прибори и решетки за камина', 'Fireplace tools & screens'],
  'plant-stands': ['Цветарници', 'Plant stands'],
  'shelves': ['Стелажи и конзоли', 'Shelves & brackets'],
  'wine-racks': ['Винарници', 'Wine racks'],
  'curtain-rods': ['Корнизи', 'Curtain rods'],
  'decorations': ['Декорации', 'Decorations'],
  'panels': ['Пана', 'Decorative panels'],
  'signs': ['Табели', 'Signs'],
  'loungers': ['Шезлонги', 'Loungers'],
};
let subNames = {};   // kinds the owner typed, translated by the server: { bg: en }
let catDefaults = { ...BUILT_IN_CATS };
/** The names of all categories, also of removed ones (an old order can still be in one). */
export const CATS = { ...BUILT_IN_CATS };
/** The categories in use, in the order they are shown. */
export const CAT_ORDER = Object.keys(CATS);
/** The name of a category before the owner changed it: [bg, en]. */
export const defaultCat = id => catDefaults[id];
/** Brings both lists up to date with the owner's settings (settings.site). */
export function applyCategories(site) {
  subNames = site.subNames || {};
  catDefaults = { ...BUILT_IN_CATS, ...Object.fromEntries((site.addedCategories || []).map(c => [c.id, [c.bg, c.en || c.bg]])) };
  const removed = site.removedCategories || [], own = site.categoryNames || {};
  for (const id of Object.keys(CATS)) if (!catDefaults[id]) delete CATS[id];
  for (const [id, [bg, en]] of Object.entries(catDefaults)) CATS[id] = [own[id]?.bg || bg, own[id]?.en || en];
  CAT_ORDER.splice(0, CAT_ORDER.length, ...Object.keys(catDefaults).filter(id => !removed.includes(id)));
}

const SUB_EN = {
  'Аксесоари': 'Accessories', 'Закачалки': 'Coat hooks', 'Кухненски': 'Kitchen', 'Стенни': 'Wall', 'Тоалетни': 'Bathroom',
  'Щендери': 'Coat stands', 'Висящи': 'Hanging', 'Комплекти': 'Sets', 'Лампиони': 'Street lamps', 'Модерни': 'Modern',
  'Настолни': 'Table', 'Фенери': 'Lanterns', 'Високи': 'Tall', 'Маси': 'Tables', 'Маси Със Столове': 'Tables with chairs',
  'Нощни маси': 'Bedside tables', 'Холна': 'Coffee tables', 'Овални': 'Oval', 'Прави': 'Straight', 'Тоалетки': 'Dressing tables',
  'Врати': 'Gates', 'Без рамка': 'Frameless', 'Кобилици Дъга': 'Arched', 'Междинни': 'Between walls', 'Готов елемент': 'Ready-made',
  'На Тераси': 'Balconies', 'Френски прозорци': 'French balconies', 'Дърварник': 'Log holders', 'Прибори': 'Tools',
  'Решетки': 'Screens', 'Легла': 'Beds', 'С надстройка': 'Four-poster', 'Спални': 'Bedroom sets', 'Етажерки': 'Shelving units',
  'Конзоли': 'Brackets', 'Стилаж': 'Racks', 'Бар Столове': 'Bar stools', 'Пейки': 'Benches', 'Столове': 'Chairs',
  'С подлакътници': 'With armrests', 'Табуретки': 'Stools', 'Фотьойли': 'Armchairs', 'Парапетни': 'Railing planters',
};

export function t(key, vars) {
  let s = T[lang][key] ?? T.bg[key] ?? key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replace(`{${k}}`, () => v);
  return s;
}
export const catName = id => (CATS[id] || [id, id])[lang === 'en' ? 1 : 0];
export function subName(sub) {
  if (!sub) return '';
  const fixed = sub.split(' / ').map(p => p.charAt(0).toUpperCase() + p.slice(1));
  return lang === 'en' ? fixed.map(p => SUB_EN[p] || subNames[p] || p).join(' / ') : fixed.join(' / ');
}
/** Name of a catalogue design: its own title, or category and kind. */
export const designTitle = d => (lang === 'en' ? d.titleEn : d.titleBg) || [catName(d.cat), subName(d.sub)].filter(Boolean).join(' · ');
export const money = n => n == null ? '' : '€ ' + Number(n).toLocaleString(lang === 'en' ? 'en-GB' : 'bg-BG', { maximumFractionDigits: 0 });
export const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// true only in the copy on the web hosting (hosting/build.py sets it): no C# server there, inquiries go to inquiry.php and accounts to api.php
export const HOSTED = false;
if (HOSTED) {   // the files go to the shop in one letter
  T.bg.files_hint = 'JPG, PNG, PDF, DXF, DWG — до 6 файла, общо до 15 MB.';
  T.en.files_hint = 'JPG, PNG, PDF, DXF, DWG — up to 6 files, 15 MB in total.';
}

// "server" when the C# server answers; "static" under a plain static server such as VS Code Go Live
let modeP;
export const serverMode = () => (modeP ??= HOSTED ? Promise.resolve('static') : fetch('/api/config', { cache: 'no-store' })
  .then(r => r.ok && (r.headers.get('content-type') || '').includes('json') ? 'server' : 'static')
  .catch(() => 'static'));

export async function api(path, opts = {}) {
  if (HOSTED && path.startsWith('/api/account/')) path = path.slice(1);   // the site is in a folder there
  else if (path.startsWith('/api/') && await serverMode() === 'static') return (await import('./static.js')).staticApi(path, opts);
  const init = { ...opts, headers: { ...(opts.body && !(opts.body instanceof FormData) ? { 'Content-Type': 'application/json' } : {}), ...(opts.headers || {}) } };
  if (init.body && typeof init.body !== 'string' && !(init.body instanceof FormData)) init.body = JSON.stringify(init.body);
  const r = await fetch(path, init);
  const ct = r.headers.get('content-type') || '';
  const data = ct.includes('json') ? await r.json() : await r.text();
  if (!r.ok) { const e = new Error(data?.error || r.statusText); e.status = r.status; e.data = data; throw e; }
  return data;
}

// the built-in text, for the owner panel
export const defaultText = (key, l) => T[l][key] ?? '';

/** Puts the number of designs that visitors see, in round hundreds, in the text under "Какво изработваме". */
export function countDesigns(categories) {
  const n = Math.floor(((categories || []).reduce((sum, c) => sum + c.count, 0) - 1) / 100) * 100;
  if (n < 100) return;
  T.bg.cats_lead = `Над ${n} модела от ковано желязо.`;
  T.en.cats_lead = `Over ${n.toLocaleString('en-GB')} wrought-iron designs.`;
}

// what the owner changed in the panel (tab "Сайт"): texts, categories, colour
function applySite(cfg) {
  const s = cfg.site;
  countDesigns(cfg.categories);
  if (!s) return cfg;
  for (const [k, v] of Object.entries(s.texts || {})) for (const l of LANGS) if (v[l]) T[l][k] = v[l];
  applyCategories(s);
  if (/^#[0-9a-f]{6}$/i.test(s.accent || '') && s.accent.toLowerCase() !== '#b0532a') {
    const dark = '#' + [1, 3, 5].map(i => Math.round(parseInt(s.accent.slice(i, i + 2), 16) * .76).toString(16).padStart(2, '0')).join('');
    document.documentElement.style.setProperty('--rust', s.accent);
    document.documentElement.style.setProperty('--rust-2', dark);
  }
  return cfg;
}
// "Сто и дванадесет" → the last word in the accent colour
export const brandHtml = name => { const w = String(name || '').trim().split(/\s+/), last = w.pop(); return `<img src="img/logo.svg" alt=""><span>${esc(w.join(' '))} <b>${esc(last)}</b></span>`; };

let configPromise;
export const getConfig = () => (configPromise ??= api('/api/config').then(applySite));

export function setLang(l) {
  localStorage.setItem('sto12-lang', l);
  location.reload();
}

export function applyI18n(root = document) {
  root.querySelectorAll('[data-i18n]').forEach(el => { el.textContent = t(el.dataset.i18n); });
  root.querySelectorAll('[data-i18n-ph]').forEach(el => { el.placeholder = t(el.dataset.i18nPh); });
}

export async function mountChrome(active) {
  document.documentElement.lang = lang;
  const cfg = await getConfig();
  const header = document.createElement('div');
  header.innerHTML = `
    ${!HOSTED && await serverMode() === 'static' ? `<div class="demo-banner" style="background:#dfe9f3;color:#1f3b57;border-color:#bccfe2">${esc(t('static_mode'))}</div>` : ''}
    ${cfg.site?.announcementOn && (cfg.site.announcement[lang] || cfg.site.announcement.bg) ? `<div class="demo-banner">${esc(cfg.site.announcement[lang] || cfg.site.announcement.bg)}</div>` : ''}

    <header class="site-header"><div class="wrap">
      <a class="brand" href="./">${brandHtml(cfg.shop.name)}</a>
      <div class="acct"></div>
      <button class="menu-btn" aria-label="Menu">☰</button>
      <nav class="nav">
        <a href="./" data-k="home">${t('nav_home')}</a>
        <a href="catalog.html" data-k="catalog">${t('nav_catalog')}</a>
        <a href="./#contact" data-k="contact">${t('nav_contact')}</a>
        <div class="lang">${LANGS.map(l => `<button data-l="${l}" class="${l === lang ? 'on' : ''}">${l.toUpperCase()}</button>`).join('')}</div>
      </nav>
    </div></header>`;
  document.body.prepend(...header.children);
  document.querySelector(`.nav a[data-k="${active}"]`)?.classList.add('active');
  document.querySelectorAll('.lang button').forEach(b => b.onclick = () => setLang(b.dataset.l));
  document.querySelector('.menu-btn').onclick = () => document.querySelector('.nav').classList.toggle('open');
  await mountAccountMenu();

  const footer = document.querySelector('footer.site-footer');
  if (footer) footer.innerHTML = `<div class="wrap">
      <div>© ${new Date().getFullYear()} ${esc(cfg.shop.name)}. ${esc(t('footer_rights'))}</div>
      <div><a href="privacy.html">${t('privacy')}</a>${HOSTED ? '' : ` · <a href="/admin.html">${t('admin')}</a>`}</div>
    </div>`;
  document.title = document.title.replace('Сто и дванадесет', () => cfg.shop.name);
  applyI18n();
  return cfg;
}

export function modal(html, { onClose, wide } = {}) {
  const m = document.createElement('div');
  m.className = 'modal';
  m.innerHTML = `<div class="box" style="${wide ? '' : 'max-width:640px'}"><button class="close" aria-label="${t('close')}">×</button>${html}</div>`;
  const close = () => { m.remove(); document.removeEventListener('keydown', onKey); onClose?.(); };
  const onKey = e => { if (e.key === 'Escape') close(); };
  m.addEventListener('mousedown', e => { if (e.target === m) close(); });
  m.querySelector('.close').onclick = close;
  document.addEventListener('keydown', onKey);
  document.body.append(m);
  return { el: m.querySelector('.box'), close };
}

// Leaflet is loaded on demand (only pages with a map need it)
let leafletP;
export function leaflet() {
  return leafletP ??= new Promise((res, rej) => {
    const css = document.createElement('link');
    css.rel = 'stylesheet'; css.href = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css';
    document.head.append(css);
    const s = document.createElement('script');
    s.src = 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js';
    s.onload = () => res(window.L); s.onerror = rej;
    document.head.append(s);
  });
}

// ---------- account menu in the header (as on big shops: "Hello, sign in" with a drop-down) ----------
const ICON_USER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/></svg>';
export const accountUrl = (view = '', next = location.pathname + location.search) =>
  `account.html${view ? `?view=${view}&` : '?'}next=${encodeURIComponent(next)}`;

async function mountAccountMenu() {
  const box = document.querySelector('.acct'); if (!box) return;
  if (!HOSTED && await serverMode() === 'static') { box.remove(); return; }
  const me = await api('/api/account/me').catch(() => null);
  const onAccountPage = location.pathname.endsWith('/account.html');
  const nextHere = location.pathname + location.search;
  box.innerHTML = `
    <button type="button" aria-haspopup="true" aria-expanded="false">${ICON_USER}
      <span><small>${esc(me ? t('acc_hello_n').replace('{n}', me.name.split(' ')[0]) : t('acc_hello'))}</small><b>${me ? t('acc_mine') : t('acc_signin')}</b></span></button>
    <div class="dd" role="menu">${me ? `
      <div class="who">${esc(me.name)}<span>${esc(me.email)}</span></div>
      <a class="item" href="account.html">${t('acc_mine')}</a>
      <a class="item" href="account.html#orders">${t('acc_orders')}</a>
      <a class="item" href="account.html#details">${t('acc_details')}</a>
      <a class="item" href="account.html#security">${t('acc_security')}</a>
      <button type="button" class="btn ghost out">${t('acc_logout')}</button>` : `
      <a class="btn accent" href="${accountUrl('login', nextHere)}">${t('acc_login')}</a>
      <p class="small">${t('acc_new')} <a href="${accountUrl('register', nextHere)}">${t('acc_register')}</a></p>`}
    </div>`;
  const btn = box.querySelector('button');
  btn.onclick = e => { e.stopPropagation(); const o = box.classList.toggle('open'); btn.setAttribute('aria-expanded', o); };
  document.addEventListener('click', e => { if (!box.contains(e.target)) box.classList.remove('open'); });
  box.querySelector('.out')?.addEventListener('click', async () => {
    await api('/api/account/logout', { method: 'POST' }).catch(() => {});
    location.href = onAccountPage ? 'account.html?view=login' : location.href;
  });
}
