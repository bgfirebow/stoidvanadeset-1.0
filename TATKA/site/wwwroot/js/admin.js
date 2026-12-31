// Shop Owner Panel (Bulgarian only).
import { api, esc, money, modal, CATS, CAT_ORDER, applyCategories, defaultCat, subName, defaultText, countDesigns, brandHtml } from './common.js';
import { qrSvg } from './qr.js';

const app = document.getElementById('app');
const toast = (msg, ms = 2200) => { document.querySelectorAll('.toast:not(.undo)').forEach(x => x.remove()); const d = document.createElement('div'); d.className = 'toast'; d.textContent = msg; document.body.append(d); setTimeout(() => d.remove(), ms); };
const catBg = id => (CATS[id] || [id])[0];
let settings = null, tab = 'inq';
// a request that failed: back to the login when it has ended, otherwise a message, so nothing fails in silence
function failed(ex, msg = 'Нещо се обърка. Опитайте отново.') {
  console.error(ex);
  if (ex?.status === 401) loggedOut(); else toast(msg);
}
addEventListener('unhandledrejection', e => { if (app.querySelector('.tabs')) { e.preventDefault(); failed(e.reason); } });

async function start() {
  try { await api('/api/admin/me'); shell(); }
  catch (ex) { login(ex.status === 503 ? 'Панелът работи само когато сървърът е стартиран (dotnet run — вижте README).' : ''); }
}

function login(msg = '') {
  app.innerHTML = `<div class="panel login"><img src="/img/logo.svg" alt="" style="height:84px;margin:0 auto 1rem"><h2>Сто и дванадесет — панел</h2>
    <form><div class="field"><label>Потребител</label><input name="user" value="admin" autocomplete="username"></div>
    <div class="field"><label>Парола</label><input type="password" name="pw" autocomplete="current-password" autofocus></div>
    <div class="err">${esc(msg)}</div><button class="btn accent">Вход</button></form></div>`;
  app.querySelector('form').onsubmit = async e => {
    e.preventDefault();
    const btn = e.target.querySelector('button'); btn.disabled = true;
    try {
      const r = await api('/api/admin/login', { method: 'POST', body: { login: e.target.user.value.trim(), password: e.target.pw.value } });
      if (!r.step) shell();   // the server is still the version without the second step
      else r.step === 'setup' ? firstSetup(r) : codeStep(r);
    } catch (ex) { login(ex.status === 503 ? 'Панелът работи само когато сървърът е стартиран (dotnet run — вижте README).' : ex.status === 429 ? 'Твърде много опити. Опитайте след 15 минути.' : "Грешен потребител или парола."); }
  };
}

// ---------- second login step: a code from an authenticator app on the phone ----------
const LOCKED = 'Твърде много опити. Опитайте след 15 минути.';
const codeField = (label, extra = '') => `<div class="field"><label>${label}</label><input name="code" class="code" autocomplete="one-time-code" autocapitalize="characters" spellcheck="false" maxlength="12" required ${extra}></div>`;

function codeStep({ ticket }) {
  app.innerHTML = `<div class="panel login"><h2>Код за вход</h2>
    <p class="muted small">Отворете приложението за кодове на телефона си (например Google Authenticator) и въведете 6-те цифри за „Sto i 12“.</p>
    <form>${codeField('Код', 'inputmode="numeric" autofocus')}<div class="err"></div>
      <button class="btn accent">Вход</button> <button type="button" class="btn ghost back">Назад</button></form>
    <p class="small" style="margin:1rem 0 0"><button type="button" class="linkbtn alt">Нямам телефона у себе си</button></p></div>`;
  const form = app.querySelector('form'), err = app.querySelector('.err');
  form.code.focus();
  app.querySelector('.back').onclick = () => login();
  app.querySelector('.alt').onclick = e => {
    err.textContent = ''; form.querySelector('label').textContent = 'Резервен код (напр. ABCD-EFGH)'; form.code.inputMode = 'text'; form.code.value = ''; form.code.focus();
    e.target.parentElement.textContent = 'Въведете един от резервните кодове, които записахте при включването. Всеки код важи само веднъж.';
  };
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = '';
    const btn = form.querySelector('.accent'); btn.disabled = true;
    try { await api('/api/admin/login/code', { method: 'POST', body: { ticket, code: form.code.value } }); shell(); }
    catch (ex) {
      if (ex.data?.error === 'expired') return login('Времето за въвеждане изтече. Влезте отново.');
      err.textContent = ex.status === 429 ? LOCKED : ex.data?.error === 'code' ? 'Грешен код. Всеки код важи около 30 секунди и само веднъж — изчакайте следващия.' : 'Нещо се обърка. Опитайте отново.';
      btn.disabled = false; form.code.select();
    }
  };
}

// connecting a phone: the first login, or "another phone" in the settings
const setupHtml = s => `<ol class="tfsteps">
    <li>Инсталирайте на телефона си <strong>Google Authenticator</strong> или <strong>Microsoft Authenticator</strong> (безплатни са).</li>
    <li>В приложението изберете „+“ и сканирайте този код:
      ${qrSvg(s.uri, 'QR код за приложението')}
      <details class="small"><summary>Не мога да сканирам кода</summary><p>Въведете ключа ръчно (вид: „на база време“):<br><code class="key">${esc(s.secret.match(/.{4}/g).join(' '))}</code></p>
        <p>Ако сте на телефона с приложението: <a href="${esc(s.uri)}">отвори в приложението</a>.</p></details></li>
    <li>Въведете 6-те цифри, които приложението показва:
      <form>${codeField('Код от приложението', 'inputmode="numeric"')}<div class="err"></div><button class="btn accent">Потвърди</button></form></li></ol>`;
function wireSetup(box, url, ticket, done, expired) {
  const form = box.querySelector('form'), err = form.querySelector('.err');
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = '';
    const btn = form.querySelector('button'); btn.disabled = true;
    try { done((await api(url, { method: 'POST', body: { ticket, code: form.code.value } })).backupCodes); }
    catch (ex) {
      if (ex.data?.error === 'expired') return expired();
      err.textContent = ex.data?.error === 'code' ? 'Кодът не съвпада. Въведете новия код и проверете дали часът на телефона е верен (автоматичен).' : 'Нещо се обърка. Опитайте отново.';
      btn.disabled = false; form.code.select();
    }
  };
}
function firstSetup(s) {
  app.innerHTML = `<div class="panel login wide"><h2>Защита с код от телефона</h2>
    <p>Освен паролата, вече е нужен и код от телефона ви. Така никой не може да влезе в панела само с паролата. Настройва се веднъж.</p>${setupHtml(s)}</div>`;
  wireSetup(app, '/api/admin/login/code', s.ticket, codes => {
    app.innerHTML = `<div class="panel login wide">${codesHtml(codes)}<button class="btn accent go" disabled>Към панела</button></div>`;
    wireCodes(app, codes);
    app.querySelector('.go').onclick = shell;
  }, () => login('Времето за настройка изтече. Влезте отново.'));
}
const codesHtml = codes => `<h2>Резервни кодове</h2>
  <p>Ако загубите телефона, влизате с един от тези кодове. Всеки важи само веднъж. <strong>Показват се само сега</strong> — запишете ги на хартия или ги пазете на сигурно място, не на същия телефон.</p>
  <ul class="codes">${codes.map(c => `<li><code>${esc(c)}</code></li>`).join('')}</ul>
  <p><button type="button" class="btn small ghost copy">Копирай</button> <button type="button" class="btn small ghost dl">Изтегли като файл</button></p>
  <label class="check"><input type="checkbox" class="saved"> Запазих кодовете</label>`;
function wireCodes(box, codes) {
  const text = `Сто и дванадесет — резервни кодове за панела (${new Date().toLocaleDateString('bg-BG')})\r\nВсеки код важи само веднъж.\r\n\r\n${codes.join('\r\n')}\r\n`;
  box.querySelector('.copy').onclick = async () => { try { await navigator.clipboard.writeText(text); toast('Копирано'); } catch { toast('Не може да се копира. Запишете кодовете на ръка.'); } };
  box.querySelector('.dl').onclick = () => {
    const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['\ufeff' + text], { type: 'text/plain' })); a.download = 'sto12-rezervni-kodove.txt'; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  box.querySelector('.saved').onchange = e => { box.querySelector('.go').disabled = !e.target.checked; };
}

// the panel in the settings: another phone, new backup codes
async function twoFactorPanel() {
  const box = view().querySelector('.twofa'), i = await api('/api/admin/2fa').catch(() => null);
  if (!i) box.remove();
  if (!box.isConnected) return;
  box.innerHTML = `<h2>Вход с код от телефона</h2>
    <p><span class="badge done">Включен</span> от ${dt(i.since)}. Останали резервни кодове: <strong>${i.backupLeft}</strong>.${i.backupLeft < 3 ? ' <strong>Направете нови.</strong>' : ''}</p>
    <form><div class="field" style="max-width:340px"><label>Текуща парола</label><input type="password" name="pw" autocomplete="current-password" required></div><div class="err"></div>
      <button class="btn small" value="phone">Смени телефона</button> <button class="btn small ghost" value="backup">Нови резервни кодове</button></form>
    <p class="muted small">Новите резервни кодове заменят старите. При смяна на телефона старият спира да важи.</p>`;
  const show = codes => {
    box.innerHTML = codesHtml(codes) + '<button class="btn accent go" disabled>Готово</button>';
    wireCodes(box, codes); box.querySelector('.go').onclick = twoFactorPanel; box.scrollIntoView({ block: 'nearest' });
  };
  box.querySelector('form').onsubmit = async e => {
    e.preventDefault();
    const what = e.submitter?.value || 'phone', err = box.querySelector('.err');
    try {
      const r = await api(`/api/admin/2fa/${what}`, { method: 'POST', body: { password: e.target.pw.value } });
      if (r.backupCodes) return show(r.backupCodes);
      box.innerHTML = `<h2>Нов телефон</h2>${setupHtml(r)}<p><button type="button" class="btn small ghost cancel">Отказ</button> <span class="muted small">Докато не потвърдите, старият телефон продължава да важи.</span></p>`;
      box.querySelector('.cancel').onclick = twoFactorPanel;
      wireSetup(box, '/api/admin/2fa/confirm', r.ticket, show, () => { toast('Времето изтече. Започнете отново.'); twoFactorPanel(); });
    } catch (ex) { err.textContent = ex.status === 429 ? LOCKED : ex.data?.error === 'wrong' ? 'Грешна парола.' : 'Нещо се обърка. Опитайте отново.'; }
  };
}

const TABS = { inq: 'Поръчки', site: 'Сайт', cats: 'Категории', designs: 'Дизайни', accounts: 'Акаунти', settings: 'Настройки' };
async function shell() {
  settings = await api('/api/admin/settings'); applyCategories(settings.site);
  api('/api/config').then(c => countDesigns(c.categories)).catch(() => {});   // for the grey sample text in the tab "Сайт"
  app.innerHTML = `<div class="bar"><div class="wrap"><a class="brand" href="/" target="_blank">${brandHtml(settings.shop.name)}</a>
      <nav class="tabs">${Object.entries(TABS).map(([k, v]) => `<button data-t="${k}">${v}</button>`).join('')}</nav>
      <button class="btn small ghost out" style="color:#fff;border-color:#666">Изход</button></div></div>
    <main><div class="wrap" id="view"></div></main>`;
  app.querySelector('.tabs').onclick = e => { const b = e.target.closest('button'); if (b) show(b.dataset.t); };
  app.querySelector('.out').onclick = async () => { clearInterval(ordTimer); accountsKey = null; await api('/api/admin/logout', { method: 'POST' }); login(); };
  show(tab);
  if (tab !== 'inq') loadOrders();
  // new orders appear without reloading the page
  clearInterval(ordTimer);
  ordTimer = setInterval(async () => {
    if (document.hidden) return;
    try { await loadOrders(); if (view()?.querySelector('.olist')) drawOrders(); }
    catch (ex) { if (ex.status === 401) { clearInterval(ordTimer); loggedOut(); } }
  }, 30000);
}

// the login ended: after 12 hours, or because a new week started (Monday 00:00)
function loggedOut() {
  clearInterval(ordTimer); accountsKey = null; tab = 'inq';
  document.querySelectorAll('.modal').forEach(m => m.remove());
  login(new Date().getDay() === 1 ? 'Нова седмица — всеки понеделник се иска нов вход.' : 'Сесията изтече. Влезте отново.');
}

function show(t) {
  lockAccounts();
  tab = t;
  app.querySelectorAll('.tabs button').forEach(b => b.classList.toggle('on', b.dataset.t === t));
  ({ inq: inquiries, site: siteTab, cats: catsTab, accounts: accountsTab, designs, settings: settingsTab })[t]();
}
const view = () => document.getElementById('view');

// ---------- accounts (customers' profiles and the login log, from data/accounts.db) ----------
const dt = s => s ? new Date(s).toLocaleString('bg-BG', { dateStyle: 'short', timeStyle: 'short' }) : '—';
// The password is asked for on every visit to this tab. The key it gives lives only in this variable and is dropped on leaving.
let accountsKey = null;
const accApi = (path, opts = {}) => api(path, { ...opts, headers: { 'X-Accounts-Key': accountsKey || '' } });
function lockAccounts() {
  if (accountsKey) accApi('/api/admin/accounts/lock', { method: 'POST' }).catch(() => {});
  accountsKey = null;
}

// going to another page and back must not bring the list back without the password
addEventListener('pagehide', () => { if (tab === 'accounts' && view()) { lockAccounts(); askPassword(); } });

function askPassword(msg = '') {
  accountsKey = null;
  view().innerHTML = `<div class="panel login"><h2>Акаунти</h2>
    <p class="muted small">Тази страница показва лични данни на клиентите. Въведете паролата си, за да я отворите.</p>
    <form><div class="field"><label>Парола</label><input type="password" name="pw" autocomplete="current-password" required></div>
      <div class="err">${esc(msg)}</div><button class="btn accent">Покажи акаунтите</button></form></div>`;
  const form = view().querySelector('form'), err = form.querySelector('.err'), btn = form.querySelector('button');
  form.pw.focus();
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = ''; btn.disabled = true;
    try {
      const { key } = await api('/api/admin/accounts/unlock', { method: 'POST', body: { password: form.pw.value } });
      accountsKey = key;
      if (!form.isConnected) return lockAccounts();   // another tab was opened meanwhile
      accountsTab();
    } catch (ex) {
      if (ex.status === 401) return loggedOut();
      err.textContent = ex.status === 429 ? LOCKED : ex.data?.error === 'wrong' ? 'Грешна парола.' : 'Нещо се обърка. Опитайте отново.';
      btn.disabled = false; form.pw.select();
    }
  };
}
// a refused request: the login ended, or the page stayed unused for more than 10 minutes
function accFailed(ex) {
  if (ex.status === 401) loggedOut();
  else if (ex.status === 403) askPassword('Мина време без действие. Въведете паролата отново.');
  else toast('Нещо се обърка. Опитайте отново.');
}

async function accountsTab() {
  if (!accountsKey) return askPassword();
  const key = accountsKey;
  let list, logins;
  try { [list, logins] = await Promise.all([accApi('/api/admin/accounts'), accApi('/api/admin/logins')]); }
  catch (ex) { if (key === accountsKey) accFailed(ex); return; }
  if (key !== accountsKey) return;   // the tab was left while loading
  view().innerHTML = `<div class="panel"><h2>Акаунти (${list.length})</h2>
      <p class="muted small">Клиентите сами създават профил от страницата „Профил“. Паролите се пазят само като хеш — не могат да бъдат видени. Блокиран профил не може да влиза.</p>
      <table class="t"><thead><tr><th>Вход / имейл</th><th>Име</th><th>Телефон</th><th>Роля</th><th>Създаден</th><th>Последен вход</th><th>Запитвания</th><th></th></tr></thead><tbody>
      ${list.map(a => `<tr data-id="${a.id}">
        <td>${esc(a.login)}</td><td>${esc(a.name)}</td><td>${esc(a.phone)}</td><td>${a.role === 'owner' ? 'Собственик' : 'Клиент'}</td>
        <td>${dt(a.created)}</td><td>${dt(a.lastLogin)}</td><td>${a.inquiries ? `<button class="btn small ghost ords" title="Покажи поръчките му">${a.inquiries}</button>` : 0}</td>
        <td style="white-space:nowrap">${a.role === 'owner' ? '' : `<button class="btn small ghost tog">${a.disabled ? 'Отблокирай' : 'Блокирай'}</button> <button class="btn small ghost del">Изтрий</button>`}</td></tr>`).join('')}
      </tbody></table></div>
    <div class="panel"><h2>Последни опити за вход</h2>
      <table class="t"><thead><tr><th>Време</th><th>Вход / имейл</th><th>Резултат</th><th>IP адрес</th></tr></thead><tbody>
      ${logins.map(l => `<tr><td>${dt(l.at)}</td><td>${esc(l.login)}</td>
        <td>${l.ok ? `<span class="badge done">${({ backup: 'успешен (резервен код)', reset: 'успешен (нова парола)' })[l.reason] || 'успешен'}</span>` : `<span class="badge new">${({ wrong: 'грешна парола', code: 'вярна парола, грешен код', locked: 'заключен (много опити)', disabled: 'блокиран профил' })[l.reason] || 'неуспешен'}</span>`}</td>
        <td>${esc(l.ip)}</td></tr>`).join('') || '<tr><td colspan="4" class="muted">Няма записи.</td></tr>'}
      </tbody></table></div>`;
  view().querySelector('tbody').onclick = async e => {
    const tr = e.target.closest('tr[data-id]'); if (!tr) return;
    const a = list.find(x => x.id === +tr.dataset.id);
    if (e.target.closest('.ords')) { ordQuery = a.login; ordStatus = ''; show('inq'); }
    if (e.target.closest('.tog')) {
      try { await accApi(`/api/admin/accounts/${a.id}`, { method: 'PATCH', body: { disabled: !a.disabled } }); } catch (ex) { return accFailed(ex); }
      toast(a.disabled ? 'Профилът е отблокиран' : 'Профилът е блокиран'); if (accountsKey) accountsTab();
    }
    if (e.target.closest('.del') && confirm(`Да се изтрие ли профилът на ${a.login}? Това не може да бъде отменено. Запитванията му остават.`)) {
      try { await accApi(`/api/admin/accounts/${a.id}`, { method: 'DELETE' }); } catch (ex) { return accFailed(ex); }
      toast('Профилът е изтрит'); if (accountsKey) accountsTab();
    }
  };
}

// ---------- helpers for settings forms ----------
const get = (o, path) => path.split('.').reduce((a, k) => a?.[k], o);
const set = (o, path, v) => { const ks = path.split('.'); const last = ks.pop(); ks.reduce((a, k) => a[k] ??= {}, o)[last] = v; };
const numF = (path, label, step = 0.01, hint = '') =>
  `<div class="field"><label>${label}</label><input type="number" step="${step}" data-path="${path}" value="${get(settings, path) ?? ''}">${hint ? `<div class="muted small">${hint}</div>` : ''}</div>`;
const txtF = (path, label, type = 'text') =>
  `<div class="field"><label>${label}</label><input type="${type}" data-path="${path}" value="${esc(get(settings, path) ?? '')}"></div>`;
function collect(root) {
  root.querySelectorAll('[data-path]').forEach(i => {
    const v = i.type === 'checkbox' ? i.checked : i.type === 'number' ? (i.value === '' ? 0 : +i.value) : i.value;
    set(settings, i.dataset.path, v);
  });
}
async function saveSettings() {
  const btn = view().querySelector('.savebar .save'), label = btn?.textContent;
  if (btn) { btn.disabled = true; btn.textContent = 'Запазване…'; }   // translating can take a few seconds
  try {
    const r = await api('/api/admin/settings', { method: 'PUT', body: settings });
    settings = await api('/api/admin/settings'); applyCategories(settings.site);
    savedToast(r);
  } finally { if (btn) { btn.disabled = false; btn.textContent = label; } }
}
// the server translates what was written in Bulgarian; the owner is told what happened with the English
function savedToast(r, text = 'Запазено') {
  if (r?.untranslated) toast(`${text}, но английският превод не успя. Запазете пак по-късно или го напишете сами.`, 7000);
  else toast(r?.translated ? `${text} и преведено на английски` : text, r?.translated ? 3500 : undefined);
}
const AUTO_EN = 'Пишете само на български: английският текст се превежда сам при запазване. Ако преводът не е добър, поправете го в полето (EN).';
const saveBar = () => `<div class="savebar"><button class="btn accent save">Запази промените</button><span class="muted small">Промените важат веднага за сайта. ${AUTO_EN}</span></div>`;

// ---------- orders (every inquiry sent from the site) ----------
const STATUS = { new: 'Ново', contacted: 'Свързан', quoted: 'Оферирано', accepted: 'Приета', production: 'В производство', done: 'Завършено', cancelled: 'Отказано', spam: 'Възможен спам', damaged: 'Повреден запис' };
// a letter that could not be sent is shown above the orders and in the settings, until sending works again
let mailFailure = null;
function drawMailFailure() {
  const el = view()?.querySelector('.mailfail'); if (!el) return;
  el.innerHTML = mailFailure ? `<div class="notice" style="margin-bottom:1rem"><strong>Писмо не беше изпратено</strong> (${dt(mailFailure.at)}, до ${esc(mailFailure.to)}): ${esc(mailFailure.error)}
    <div class="small">Поръчките не се губят, виждате ги тук. Проверете „Известия по имейл“ в Настройки. Копие от писмото има в папка <code>data/outbox</code> на сървъра.</div></div>` : '';
}
let orders = [], ordQuery = '', ordStatus = '', ordTimer = null;

async function loadOrders() {
  orders = await api('/api/admin/inquiries');
  mailFailure = (await api('/api/admin/mail').catch(() => null))?.failure || null;
  drawMailFailure();
  const n = orders.filter(q => q.status === 'new').length, b = app.querySelector('.tabs [data-t=inq]');
  if (b) b.innerHTML = TABS.inq + (n ? ` <span class="badge new" title="Нови поръчки">${n}</span>` : '');
}
const orderTitle = q => q.status === 'damaged' ? 'Отворете поръчката, за да видите файла' : q.title || (q.cat ? catBg(q.cat) + (q.sub ? ' · ' + subName(q.sub) : '') : q.kind === 'builder' ? '3D модел' : 'Дизайн');

async function inquiries() {
  await loadOrders();
  if (tab !== 'inq') return;
  view().innerHTML = `<div class="mailfail"></div><div class="panel orders"><h2>Поръчки и запитвания</h2>
    <p class="muted small">Тук е всичко, изпратено през сайта, най-новите са най-отгоре. Натиснете ред, за да видите цялата поръчка. Списъкът се обновява сам.</p>
    <input type="search" class="oq" placeholder="Търсене по номер, име, телефон, имейл, адрес, модел…" value="${esc(ordQuery)}" aria-label="Търсене в поръчките">
    <div class="chips"></div><div class="olist"></div></div>`;
  view().querySelector('.oq').oninput = e => { ordQuery = e.target.value; drawOrders(); };
  view().querySelector('.chips').onclick = e => { const b = e.target.closest('.chip'); if (b) { ordStatus = b.dataset.s; drawOrders(); } };
  view().querySelector('.olist').onclick = e => { const r = e.target.closest('tr[data-id]'); if (r && !e.target.closest('a')) inquiry(r.dataset.id).catch(ex => failed(ex, 'Поръчката не може да се отвори. Опитайте отново.')); };
  drawMailFailure(); drawOrders();
}

function drawOrders() {
  const words = ordQuery.toLowerCase().split(/\s+/).filter(Boolean), digits = s => s.replace(/\D/g, '');
  const found = orders.filter(q => {
    const text = [q.id, q.name, q.phone, digits(q.phone), q.email, q.address, q.message, q.notes, q.account, q.designId, orderTitle(q)].join(' ').toLowerCase();
    return words.every(w => text.includes(w));
  });
  const count = s => found.filter(q => q.status === s).length;
  if (ordStatus && !orders.some(q => q.status === ordStatus)) ordStatus = '';
  view().querySelector('.chips').innerHTML = [['', `Всички (${found.length})`], ...Object.entries(STATUS).filter(([k]) => orders.some(q => q.status === k)).map(([k, v]) => [k, `${v} (${count(k)})`])]
    .map(([k, v]) => `<button class="chip ${k === ordStatus ? 'on' : ''}" data-s="${k}">${v}</button>`).join('');
  const list = found.filter(q => !ordStatus || q.status === ordStatus);
  view().querySelector('.olist').innerHTML = !orders.length ? '<p class="muted">Все още няма поръчки.</p>' : !list.length ? '<p class="muted">Няма поръчки, които отговарят на търсенето.</p>'
    : `<table class="t"><thead><tr><th></th><th>№ / дата</th><th>Клиент</th><th>Какво иска</th><th>Монтаж</th><th>Сума</th><th>Статус</th></tr></thead><tbody>
    ${list.map(q => `<tr class="click" data-id="${q.id}">
      <td class="oimg">${q.thumb ? `<img src="${esc(q.thumb)}" alt="" loading="lazy">` : ''}</td>
      <td><button class="linkb"><strong>${q.id}</strong></button><div class="muted small">${dt(q.created)}</div></td>
      <td>${esc(q.name)}${q.account ? ' <span class="badge" title="Клиентът има профил">профил</span>' : ''}<div class="small"><a href="tel:${esc(q.phone)}">${esc(q.phone)}</a></div><div class="muted small">${esc(q.address)}</div></td>
      <td>${esc(orderTitle(q))}${q.designId ? ` <span class="muted small">#${esc(q.designId)}</span>` : ''}${q.requestedSize ? `<div class="small">Размер: ${esc(q.requestedSize)}</div>` : ''}${q.message ? `<div class="muted small omsg">„${esc(q.message)}“</div>` : ''}</td>
      <td data-l="Монтаж: ">${q.installation ? 'Да' : 'Не'}</td>
      <td data-l="Сума: ">${q.total != null ? money(q.total) : q.price != null ? money(q.price) : '—'}</td>
      <td><span class="badge ${esc(q.status)}">${STATUS[q.status] || esc(q.status)}</span>${q.cancelledByCustomer ? '<div class="muted small">от клиента</div>' : ''}${q.warnings ? ' <span title="Има забележка по поръчката">⚠</span>' : ''}</td></tr>`).join('')}</tbody></table>`;
}

// Cut length and angles of a piece. Everything in an order comes from a visitor's browser: always as text through esc().
const cutSize = r => r.width ? `${r.width} × ${r.len}` : String(r.len ?? '');
const cutAngles = a => a === '—' ? 'огъване' : a ? String(a).replace('/', '° / ') + '°' : '—';
const rows = v => Array.isArray(v) ? v : [];

async function inquiry(id) {
  const { order: q, design, account } = await api(`/api/admin/inquiries/${id}`);
  const c = q.customer, file = f => `/api/admin/inquiries/${q.id}/files/${encodeURIComponent(f)}`;
  const imgs = q.files.filter(f => /\.(png|jpe?g|webp)$/i.test(f)), others = q.files.filter(f => !imgs.includes(f));
  const damaged = q.status === 'damaged', open = ['new', 'contacted', 'quoted'].includes(q.status);
  view().innerHTML = `
    <p><button class="btn small ghost back">← Всички поръчки</button></p>
    ${q.warnings.length ? `<div class="notice" style="margin-bottom:1rem"><strong>Внимание:</strong><ul style="margin:.3rem 0 0">${q.warnings.map(w => `<li>${esc(w)}</li>`).join('')}</ul></div>` : ''}
    ${q.cancelledByCustomer ? `<div class="notice" style="margin-bottom:1rem"><strong>Клиентът отказа тази поръчка</strong> от профила си на ${new Date(q.cancelledByCustomer).toLocaleString('bg-BG')}</div>` : ''}
    <div class="two">
      <div class="panel"><h2>Поръчка ${q.id}</h2>
        ${open ? `<div class="accept"><button class="btn accent acc">✓ Приеми поръчката</button><span class="muted small">${account ? 'Докато не я приемете, клиентът може да я откаже от профила си.' : 'Клиентът вижда статуса само ако има профил.'}</span></div>` : ''}
        <dl class="kv">
          <dt>Дата</dt><dd>${new Date(q.created).toLocaleString('bg-BG')}</dd>
          <dt>Клиент</dt><dd>${esc(c.name)}</dd>
          <dt>Телефон</dt><dd><a href="tel:${esc(c.phone)}">${esc(c.phone)}</a></dd>
          <dt>Имейл</dt><dd><a href="mailto:${esc(c.email)}">${esc(c.email)}</a></dd>
          <dt>Адрес</dt><dd>${esc(c.address)}${c.lat ? ` · <a target="_blank" href="https://www.openstreetmap.org/?mlat=${c.lat}&mlon=${c.lng}#map=17/${c.lat}/${c.lng}">карта</a>` : ''}</dd>
          <dt>Профил</dt><dd>${account ? esc(account) : 'без профил (гост)'}</dd>
          <dt>Език</dt><dd>${q.lang === 'en' ? 'Английски' : 'Български'}</dd>
          <dt>Монтаж</dt><dd>${q.installation ? `Да${q.installPrice != null ? ` — ${money(q.installPrice)} (${q.distanceKm} км)` : ' (без отбелязано място)'}` : 'Не'}</dd>
          <dt>Цена изделие</dt><dd>${q.price != null ? money(q.price) : 'по запитване'}</dd>
          ${q.total != null ? `<dt>Общо</dt><dd>${money(q.total)}</dd>` : ''}
          ${q.weightKg ? `<dt>Тегло</dt><dd>${q.weightKg} кг</dd>` : ''}
        </dl>
        ${c.message ? `<h3>Съобщение</h3><p style="white-space:pre-wrap">${esc(c.message)}</p>` : ''}
        ${damaged ? '' : `<div class="field"><label>Статус</label><select class="st">${Object.entries(STATUS).filter(([k]) => k !== 'damaged' && (k !== 'spam' || q.status === 'spam')).map(([k, v]) => `<option value="${k}" ${q.status === k ? 'selected' : ''}>${v}</option>`).join('')}</select></div>
        <div class="field"><label>Бележки (виждате само вие)</label><textarea class="notes" rows="4">${esc(q.notes)}</textarea></div>
        <button class="btn ${open ? 'ghost' : 'accent'} savei">Запази</button>`}
      </div>
      <div class="panel">
        ${design ? `<h3>Дизайн #${esc(design.id)}${design.deleted ? ' <span class="muted small">(премахнат от каталога)</span>' : design.hidden ? ' <span class="muted small">(скрит в каталога)</span>' : ''}</h3><img src="/${esc(design.img)}" style="max-height:320px;margin-bottom:.6rem">
          <p><strong>Желан размер:</strong> ${esc(q.requestedSize || 'стандартен')}</p>` : ''}
        ${rows(q.bom?.summary).length ? `<h3>Спецификация</h3><ul>${rows(q.bom.summary).map(l => `<li>${esc(l)}</li>`).join('')}</ul>` : ''}
        <div class="shots">${imgs.map(f => `<a href="${file(f)}" target="_blank"><img src="${file(f)}" alt="${esc(f)}" style="margin-bottom:.5rem"></a>`).join('')}</div>
        ${others.length ? `<h3>Файлове</h3><ul>${others.map(f => `<li><a href="${file(f)}">${esc(f)}</a>${f.endsWith('.dxf') ? ' — чертеж за AutoCAD / LibreCAD / QCAD / DraftSight' : ''}</li>`).join('')}</ul>` : ''}
      </div>
    </div>
    ${rows(q.bom?.cutList).length ? `<div class="panel"><h2>Разкрой</h2>
      <p class="muted small">Заварки: <strong>${esc(q.bom.welds)}</strong> · Срязвания: <strong>${esc(q.bom.cuts)}</strong> · Площ за боядисване: <strong>${esc(q.bom.areaM2)} м²</strong> · Тегло: <strong>${esc(q.weightKg)} кг</strong></p>
      <table class="t"><thead><tr><th>Профил</th><th>Дължина, мм</th><th>Бр.</th><th>Ъгли на рязане</th><th>Елемент</th></tr></thead><tbody>
      ${rows(q.bom.cutList).map(r => `<tr><td>${esc(r.profile)}</td><td>${esc(cutSize(r))}</td><td>${esc(r.qty)}</td><td>${esc(cutAngles(r.angles))}</td><td>${esc(r.role)}</td></tr>`).join('')}
      </tbody></table>
      ${q.bom.extras ? `<p class="small" style="margin-top:.8rem">Допълнителни: ${Object.entries(q.bom.extras).map(([k, v]) => `${esc(EXTRAS[k] || k)}: ${esc(v)}`).join(' · ')}</p>` : ''}</div>` : ''}`;
  view().querySelector('.back').onclick = inquiries;
  if (damaged) return;
  const save = async status => {
    const notes = view().querySelector('.notes').value;
    try {
      await api(`/api/admin/inquiries/${q.id}`, { method: 'PATCH', body: { status, was: q.status, notes } });
      toast(status === 'accepted' && q.status !== 'accepted' ? 'Поръчката е приета' : 'Запазено');
      await inquiry(q.id);
    } catch (ex) {
      if (ex.data?.error !== 'changed') return failed(ex, 'Не е запазено. Опитайте отново.');
      // the customer cancelled (or another window changed it) while this order was open
      await inquiry(q.id); view().querySelector('.notes').value = notes;
      toast('Статусът се промени междувременно. Проверете го и запазете отново.');
    }
    loadOrders();
  };
  view().querySelector('.savei').onclick = () => save(view().querySelector('.st').value);
  if (open) view().querySelector('.acc').onclick = () => save('accepted');
}

// names of the extra parts, shown with each 3D order
const EXTRAS = { basePlate: 'Основна плоча (бр.)', anchor: 'Анкер (бр.)', cap: 'Тапа / капак (бр.)', spear: 'Копие (бр.)', bracket: 'Скоба към колона (бр.)', sidePlate: 'Челна плоча (бр.)', hinge: 'Панта за врата (бр.)', latch: 'Брава / резе (бр.)', dropBolt: 'Подово резе (бр.)', rosette: 'Розетка (бр.)', collar: 'Отливка / топка (бр.)', twist: 'Усукване на прът (бр.)', lily: 'Връх лилия, добавка (бр.)', leaf: 'Лист (отливка) (бр.)', slideKit: 'Комплект за плъзгаща врата (релса, колела, водач)', slats: 'Дървена скара за легло (бр.)', glide: 'Подложка за крак на легло (бр.)' };

// ---------- designs ----------
let dCat = '', dQuery = '', dLimit = 120, dFlag = false, dRemoved = false, dTo = '';   // dTo: the category models are being picked for
const dSel = new Set();   // ticked designs

// takes designs out of the catalogue or puts them back, with a moment to undo
async function setRemoved(ids, removed) {
  let r;
  try { r = await api('/api/admin/designs/removed', { method: 'POST', body: { ids, removed } }); }
  catch (ex) { failed(ex, 'Не е запазено. Опитайте отново.'); return ex.status === 401 ? undefined : designs(); }
  if (r.blocked) {   // their category is removed: they come back with it
    dSel.clear(); await designs();
    return toast(`${r.changed ? `Върнати: ${r.changed}. ` : ''}${r.blocked === 1 ? 'Категорията на 1 дизайн е премахната' : `Категорията на ${r.blocked} дизайна е премахната`} — първо я върнете от „Категории“.`, 7000);
  }
  ids.forEach(id => dSel.delete(id)); await designs();
  const what = ids.length === 1 ? `#${ids[0]} е ${removed ? 'премахнат' : 'върнат в каталога'}` : `${ids.length} дизайна са ${removed ? 'премахнати' : 'върнати в каталога'}`;
  undoToast(what, () => setRemoved(ids, !removed));
}
function undoToast(text, undo) {
  document.querySelectorAll('.toast').forEach(x => x.remove());
  const d = document.createElement('div'); d.className = 'toast undo'; d.setAttribute('role', 'status');
  d.innerHTML = `${esc(text)} <button type="button">Отмени</button>`;
  d.querySelector('button').onclick = () => { d.remove(); undo(); };
  document.body.append(d); setTimeout(() => d.remove(), 8000);
}

// moves designs to another category: groups = [[ids, category], …]
async function moveDesigns(groups) {
  try { for (const [ids, cat] of groups) await api('/api/admin/designs/move', { method: 'POST', body: { ids, cat } }); return true; }
  catch (ex) { failed(ex, 'Моделите не са преместени. Опитайте отново.'); return false; }
}

async function designs() {
  const every = await api('/api/admin/designs?removed=true');
  if (tab !== 'designs') return;
  const gone = every.filter(d => d.deleted).length, all = every.filter(d => !!d.deleted === dRemoved);
  const cats = [...CAT_ORDER, ...new Set(all.map(d => d.cat).filter(c => !CAT_ORDER.includes(c)))];   // the last ones: removed together with their designs
  if (!cats.includes(dCat)) dCat = '';
  if (!CAT_ORDER.includes(dTo) || dRemoved) dTo = '';
  const bare = dCat && !dRemoved && CAT_ORDER.includes(dCat) && !all.some(d => d.cat === dCat);   // a category without models: offer both ways to fill it
  const list = all.filter(d => (!dCat || d.cat === dCat) && (!dFlag || d.needsCleanup) && (!dQuery || (d.id + ' ' + d.sub + ' ' + d.titleBg + ' ' + d.source).toLowerCase().includes(dQuery.toLowerCase())));
  view().innerHTML = `
    ${dTo ? `<div class="notice pickto"><strong>Избирате модели за „${esc(catBg(dTo))}“.</strong> Отметнете ги и натиснете „Премести“ най-долу. <button type="button" class="btn small ghost pickno">Отказ</button></div>` : ''}
    <div class="panel"><h2>Дизайни в каталога</h2>
      <div class="row" style="align-items:end">
        <div class="field"><label>Покажи</label><select class="fr"><option value="">В каталога (${every.length - gone})</option><option value="1" ${dRemoved ? 'selected' : ''}>Премахнати (${gone})</option></select></div>
        <div class="field"><label>Категория</label><select class="fc"><option value="">Всички (${all.length})</option>${cats.map(c => `<option value="${c}" ${dCat === c ? 'selected' : ''}>${esc(catBg(c))} (${all.filter(d => d.cat === c).length})${CAT_ORDER.includes(c) ? '' : ' — премахната категория'}</option>`).join('')}</select></div>
        <div class="field"><label>Търсене</label><input class="fq" value="${esc(dQuery)}" placeholder="№, вид, име на файл…"></div>
        <div class="field"><label class="check"><input type="checkbox" class="ff" ${dFlag ? 'checked' : ''}> Само за почистване (воден знак / хора)</label></div>
      </div>
      <details ${bare ? 'open' : ''}><summary><strong>+ Добави нов дизайн (снимка)</strong></summary>
        <div class="row" style="margin-top:.6rem;align-items:end">
          <div class="field"><label>Снимка</label><input type="file" accept="image/*" class="up-f"></div>
          <div class="field"><label>Категория</label><select class="up-c">${CAT_ORDER.map(c => `<option value="${c}" ${dCat === c ? 'selected' : ''}>${esc(catBg(c))}</option>`).join('')}</select></div>
          <div class="field"><label>Вид (по желание)</label><input class="up-s" placeholder="напр. Прави"></div>
          <div class="field"><button class="btn up">Качи</button></div>
        </div></details>
      <p class="muted small">${list.length} дизайна. ${dRemoved ? 'Премахнатите не се виждат в сайта. „Върни“ ги показва отново в каталога с всички данни.'
        : 'Кликнете снимка, за да зададете име, размер, цена или да я скриете. „Премахни“ я маха от сайта; отметнете няколко, за да ги премахнете наведнъж. Жълта рамка = отбелязан за почистване.'}</p>
    </div>
    <div class="dgrid">${list.slice(0, dLimit).map(d => `
      <div class="dcard ${d.hidden ? 'hid' : ''} ${d.needsCleanup ? 'flag' : ''}" data-id="${d.id}">
        <label class="pick" title="Избери"><input type="checkbox" aria-label="Избери #${d.id}" ${dSel.has(d.id) ? 'checked' : ''}></label>
        <img src="/${esc(d.thumb)}" loading="lazy" alt="" ${dRemoved ? 'style="cursor:default"' : ''}>
        <div class="m"><span>#${d.id}${d.featured ? ' ★' : ''}</span><span>${d.price != null ? money(d.price) : ''}${d.sizeX ? ' · ' + d.sizeX + '×' + d.sizeY + '×' + d.sizeZ : ''}</span></div>
        <button type="button" class="rm" aria-label="${dRemoved ? 'Върни' : 'Премахни'} #${d.id}">${dRemoved ? '↩ Върни' : '✕ Премахни'}</button>
      </div>`).join('') || (bare ? `<div class="bare"><p>В „${esc(catBg(dCat))}“ още няма модели. Качете снимка по-горе или изберете от моделите, които вече са в каталога.</p><button type="button" class="btn accent pickm">Избери от каталога</button></div>` : '') || `<p class="muted">${dRemoved && !gone ? 'Няма премахнати дизайни.' : 'Няма дизайни, които отговарят на търсенето.'}</p>`}</div>
    ${list.length > dLimit ? `<p style="text-align:center;margin-top:1rem"><button class="btn ghost more">Покажи още (${list.length - dLimit})</button></p>` : ''}
    <div class="savebar selbar" hidden><strong></strong><button class="btn small accent selgo" ${dTo ? 'style="display:none"' : ''}>${dRemoved ? 'Върни избраните' : 'Премахни избраните'}</button>${dRemoved ? '' : `<span class="mv"><select class="selto" aria-label="Нова категория за избраните"><option value="">Премести в…</option>${CAT_ORDER.map(c => `<option value="${c}" ${dTo === c ? 'selected' : ''}>${esc(catBg(c))}</option>`).join('')}</select><button class="btn small ${dTo ? 'accent ' : ''}selmv">Премести</button></span>`}<button class="btn small ghost selno">Изчисти избора</button></div>`;
  // the ticks are cleared when the list changes, so nothing out of sight is removed
  const bar = view().querySelector('.selbar'), count = () => { bar.hidden = !dSel.size; bar.querySelector('strong').textContent = `Избрани: ${dSel.size}`; };
  count();
  view().querySelector('.fr').onchange = e => { dRemoved = !!e.target.value; dSel.clear(); dLimit = 120; designs(); };
  view().querySelector('.fc').onchange = e => { dCat = e.target.value; dSel.clear(); dLimit = 120; designs(); };
  view().querySelector('.ff').onchange = e => { dFlag = e.target.checked; dSel.clear(); designs(); };
  let qt; view().querySelector('.fq').oninput = e => { clearTimeout(qt); qt = setTimeout(() => { dQuery = e.target.value; dSel.clear(); designs(); }, 300); };
  bar.querySelector('.selno').onclick = () => { dSel.clear(); view().querySelectorAll('.pick input').forEach(i => { i.checked = false; }); count(); };
  view().querySelector('.pickm')?.addEventListener('click', () => { dTo = dCat; dCat = ''; dSel.clear(); dLimit = 120; designs(); });
  view().querySelector('.pickno')?.addEventListener('click', () => { dCat = dTo; dTo = ''; dSel.clear(); designs(); });
  bar.querySelector('.selmv')?.addEventListener('click', async e => {
    const to = bar.querySelector('.selto').value, ids = [...dSel].filter(id => every.find(d => d.id === id)?.cat !== to);
    if (!to) { bar.querySelector('.selto').focus(); return toast('Изберете в коя категория да отидат.'); }
    if (!ids.length) return toast('Избраните модели вече са в тази категория.');
    const cat0 = id => every.find(d => d.id === id).cat, before = [...new Set(ids.map(cat0))].map(c => [ids.filter(id => cat0(id) === c), c]);
    e.target.disabled = true;
    if (!await moveDesigns([[ids, to]])) { e.target.disabled = false; return; }
    dSel.clear(); dTo = ''; dCat = to; await designs();
    undoToast(`${models(ids.length)} ${ids.length === 1 ? 'е преместен' : 'са преместени'} в „${catBg(to)}“`, async () => { if (await moveDesigns(before.filter(([, c]) => CAT_ORDER.includes(c)))) designs(); });
  });
  bar.querySelector('.selgo').onclick = () => {
    if (dRemoved || confirm(`Да премахна ли ${dSel.size} ${dSel.size === 1 ? 'дизайн' : 'дизайна'} от каталога? Можете да ги върнете по-късно от „Премахнати“.`)) setRemoved([...dSel], !dRemoved);
  };
  view().querySelector('.more')?.addEventListener('click', () => { dLimit += 240; designs(); });
  view().querySelector('.dgrid').onclick = e => {
    const c = e.target.closest('.dcard'), id = c?.dataset.id;
    if (!c) return;
    if (e.target.closest('.pick')) { if (e.target.matches('input')) { e.target.checked ? dSel.add(id) : dSel.delete(id); count(); } }
    else if (e.target.closest('.rm')) { e.target.disabled = true; setRemoved([id], !dRemoved); }
    else if (!dRemoved) editDesign(all.find(d => d.id === id));
  };
  view().querySelector('.up').onclick = upload;
}

function editDesign(d) {
  const m = modal(`<div class="design-view"><div class="ph"><img src="/${esc(d.img)}"></div><form class="info">
    <h2>#${esc(d.id)}</h2>
    <p class="muted small">Оригинал: ${esc(d.source)}</p>
    <div class="field"><label>Категория</label><select name="cat">${CAT_ORDER.map(c => `<option value="${c}" ${d.cat === c ? 'selected' : ''}>${esc(catBg(c))}</option>`).join('')}</select></div>
    <div class="field"><label>Вид</label><input name="sub" value="${esc(d.sub)}"></div>
    <div class="field"><label>Име (BG)</label><input name="titleBg" value="${esc(d.titleBg)}" placeholder="${esc(catBg(d.cat) + (d.sub ? ' · ' + subName(d.sub) : ''))}"></div>
    <div class="field"><label>Име (EN)</label><input name="titleEn" value="${esc(d.titleEn)}"><div class="muted small">Ако смените българското име, английското се превежда само при запазване.</div></div>
    <label>Стандартен размер Ш × В × Д, см (празно = по размер на клиента)</label>
    <div class="row field"><input name="sizeX" type="number" step="0.1" value="${d.sizeX ?? ''}"><input name="sizeY" type="number" step="0.1" value="${d.sizeY ?? ''}"><input name="sizeZ" type="number" step="0.1" value="${d.sizeZ ?? ''}"></div>
    <div class="field"><label>Цена за клиента, € (празно = „Цена по запитване“)</label><input name="price" type="number" step="1" value="${d.price ?? ''}"></div>
    <label class="check"><input type="checkbox" name="featured" ${d.featured ? 'checked' : ''}> Показвай най-отпред</label>
    <label class="check"><input type="checkbox" name="hidden" ${d.hidden ? 'checked' : ''}> Скрит от сайта</label>
    <label class="check"><input type="checkbox" name="needsCleanup" ${d.needsCleanup ? 'checked' : ''}> Нужно почистване (воден знак / хора)</label>
    <div style="display:flex;gap:.5rem;margin-top:1rem"><button class="btn accent">Запази</button><button type="button" class="btn ghost del">Премахни от каталога</button></div>
  </form></div>`, { wide: true });
  const f = m.el.querySelector('form');
  const n = v => v === '' ? null : +v;
  f.onsubmit = async e => {
    e.preventDefault();
    const btn = f.querySelector('.btn.accent'); btn.disabled = true;
    let r;
    try { r = await api(`/api/admin/designs/${d.id}`, { method: 'PUT', body: {
      ...d, cat: f.cat.value, sub: f.sub.value.trim(), titleBg: f.titleBg.value.trim(), titleEn: f.titleEn.value.trim(),
      sizeX: n(f.sizeX.value), sizeY: n(f.sizeY.value), sizeZ: n(f.sizeZ.value), price: n(f.price.value),
      featured: f.featured.checked, hidden: f.hidden.checked, needsCleanup: f.needsCleanup.checked } }); }
    catch (ex) { btn.disabled = false; return failed(ex, 'Не е запазено. Опитайте отново.'); }
    m.close(); savedToast(r); learnSubs(r); designs();
  };
  m.el.querySelector('.del').onclick = () => { m.close(); setRemoved([d.id], true); };
}

// kinds translated just now, so a later save of the settings page shows the same
const learnSubs = r => { if (r?.subNames) { settings.site.subNames = r.subNames; applyCategories(settings.site); } };

async function resized(file, max) {
  const img = await createImageBitmap(file);
  const k = Math.min(1, max / Math.max(img.width, img.height));
  const c = Object.assign(document.createElement('canvas'), { width: Math.round(img.width * k), height: Math.round(img.height * k) });
  const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
  return { data: c.toDataURL('image/jpeg', .85), w: img.width, h: img.height };
}
async function upload() {
  const file = view().querySelector('.up-f').files[0];
  if (!file) return toast('Изберете снимка');
  const btn = view().querySelector('.up'); btn.disabled = true;
  let full, thumb;
  try { full = await resized(file, 1400); thumb = await resized(file, 480); }
  catch { btn.disabled = false; return toast('Снимката не може да се отвори. Използвайте JPG или PNG.'); }
  let r;
  try { r = await api('/api/admin/designs', { method: 'POST', body: { img: full.data, thumb: thumb.data, w: full.w, h: full.h, cat: view().querySelector('.up-c').value, sub: view().querySelector('.up-s').value.trim() } }); }
  catch (ex) { btn.disabled = false; return failed(ex, 'Снимката не е качена. Опитайте отново.'); }
  savedToast(r, 'Добавено'); learnSubs(r); dRemoved = false; dSel.clear(); designs();
}

// ---------- "Сайт": texts, look and sections of the public site ----------
const SITE_TEXTS = [
  ['Начална страница', [['hero_title', 'Голямо заглавие'], ['hero_lead', 'Текст под заглавието', 1], ['hero_cta_catalog', 'Бутон към каталога'], ['cats_title', 'Заглавие над категориите'], ['cats_lead', 'Текст над категориите', 1]]],
  ['„Как работи“', [['how_title', 'Заглавие'], ['how_1', 'Стъпка 1', 1], ['how_2', 'Стъпка 2', 1], ['how_3', 'Стъпка 3', 1], ['how_4', 'Стъпка 4', 1]]],
  ['Други', [['contact_title', 'Заглавие на контактите'], ['inq_lead', 'Текст в началото на формата за запитване', 1], ['footer_rights', 'Текст най-долу на страницата']]],
];
const COLORS_UI = ['#b0532a', '#8a2b2b', '#2f6b4f', '#1f5a8a', '#6b4a2b', '#8a6a1f'];
// white text must stay readable on the chosen colour
const contrastWhite = hex => { const [r, g, b] = [1, 3, 5].map(i => { const v = parseInt(hex.slice(i, i + 2), 16) / 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return 1.05 / (.2126 * r + .7152 * g + .0722 * b + .05); };

function siteTab() {
  const s = settings.site, chk = (path, label) => `<label class="check"><input type="checkbox" data-path="${path}" ${get(settings, path) ? 'checked' : ''}> ${label}</label>`;
  let hero = s.heroImage;
  const inp = (key, l, long) => { const v = s.texts[key]?.[l] || '', d = defaultText(key, l), a = `data-text="${key}" data-l="${l}" maxlength="600" placeholder="${esc(d)}"`;
    return long ? `<textarea rows="3" ${a}>${esc(v)}</textarea>` : `<input ${a} value="${esc(v)}">`; };
  view().innerHTML = `
    <p class="muted">Тук променяте сайта без код. <a href="/" target="_blank">Отвори сайта ↗</a></p>
    <div class="two">
      <div class="panel"><h2>Съобщение най-горе</h2>
        <p class="muted small">Лента над менюто на всяка страница — например за почивни дни или промоция.</p>
        ${chk('site.announcementOn', 'Показвай съобщението')}
        ${txtF('site.announcement.bg', 'Текст (BG)')}${txtF('site.announcement.en', 'Текст (EN) — празно = превежда се само')}
        <h2 style="margin-top:1.4rem">Секции на началната страница</h2>
        ${chk('site.showHow', 'Показвай „Как работи“')}
        ${chk('site.showMap', 'Показвай картата при контактите')}
      </div>
      <div class="panel"><h2>Цвят и снимка</h2>
        <div class="field"><label>Цвят на бутоните и връзките</label>
          <div style="display:flex;gap:.5rem;align-items:center;flex-wrap:wrap"><input type="color" data-path="site.accent" value="${esc(s.accent)}" style="width:64px;height:38px;padding:2px">
          ${COLORS_UI.map(c => `<button type="button" class="sw" data-c="${c}" title="${c}" style="width:28px;height:28px;border-radius:50%;border:1px solid #0003;background:${c};cursor:pointer"></button>`).join('')}</div>
          <div class="small warn-c" style="color:#b3261e"></div></div>
        <div class="field"><label>Снимка зад голямото заглавие</label>
          <div class="hero-p"></div>
          <input type="file" class="hero-f" accept="image/*">
          <button type="button" class="btn small ghost hero-x" style="margin-top:.4rem">Върни снимките от каталога</button></div>
      </div>
    </div>
    <div class="panel"><h2>Текстове</h2><p class="muted small">Сивият текст е сегашният вграден текст. Напишете свой, за да го смените; изтрийте го, за да се върне вграденият.</p>
      ${SITE_TEXTS.map(([h, rows]) => `<h3 style="margin-top:1.2rem">${h}</h3>${rows.map(([k, label, long]) => `
        <div class="two" style="gap:.8rem"><div class="field"><label>${label} (BG)</label>${inp(k, 'bg', long)}</div><div class="field"><label>${label} (EN)</label>${inp(k, 'en', long)}</div></div>`).join('')}`).join('')}
    </div>
    ${saveBar()}`;
  const v = view(), color = v.querySelector('[data-path="site.accent"]');
  const drawHero = () => { v.querySelector('.hero-p').innerHTML = hero ? `<img src="/${esc(hero)}" alt="" style="max-width:100%;max-height:160px;border-radius:6px">` : '<p class="muted small">Сега: колаж от снимки от каталога.</p>'; };
  const checkColor = () => { v.querySelector('.warn-c').textContent = contrastWhite(color.value) < 3 ? 'Този цвят е твърде светъл — белият текст върху бутоните няма да се чете добре.' : ''; };
  drawHero(); checkColor();
  color.oninput = checkColor;
  v.querySelectorAll('.sw').forEach(b => b.onclick = () => { color.value = b.dataset.c; checkColor(); });
  v.querySelector('.hero-x').onclick = () => { hero = ''; v.querySelector('.hero-f').value = ''; drawHero(); };
  v.querySelector('.hero-f').onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    try { hero = (await api('/api/admin/site-image', { method: 'POST', body: { img: (await resized(f, 1920)).data } })).path; drawHero(); toast('Снимката е качена — натиснете „Запази промените“'); }
    catch (ex) { e.target.value = ''; failed(ex, 'Снимката не може да се качи. Опитайте с JPG или PNG.'); }
  };
  v.querySelector('.save').onclick = async () => {
    collect(v);
    s.heroImage = hero; s.texts = {};
    v.querySelectorAll('[data-text]').forEach(i => { if (i.value.trim()) (s.texts[i.dataset.text] ??= { bg: '', en: '' })[i.dataset.l] = i.value.trim(); });
    try { await saveSettings(); siteTab(); } catch (ex) { failed(ex, 'Не беше запазено. Опитайте отново.'); }
  };
}

// ---------- categories ----------
let catInfo = null;   // { counts, comeBack }: designs per category, and how many return with a removed one
const models = n => n === 1 ? '1 модел' : `${n || 0} модела`;

function catsTab() {
  view().innerHTML = `
    <div class="panel"><h2>Категории</h2>
      <p class="muted">Всяка категория с отметка се вижда в сайта. Добавянето и премахването се записват веднага; отметките и имената — с „Запази промените“.</p>
      <form class="cat-add">
        <div class="field"><label for="cat-bg">Нова категория (BG)</label><input id="cat-bg" name="bg" maxlength="60" required placeholder="напр. Беседки"></div>
        <div class="field"><label for="cat-en">Име на английски (празно = превежда се само)</label><input id="cat-en" name="en" maxlength="60" placeholder="напр. Gazebos"></div>
        <button class="btn accent">+ Добави категория</button>
        <div class="err" role="alert"></div></form>
      <div class="cats-box"></div></div>
    ${saveBar()}`;
  drawCats(settings.site); loadCats();
  view().querySelector('.cat-add').onsubmit = addCat;
  view().querySelector('.save').onclick = async () => {
    Object.assign(settings.site, readCats());
    try { await saveSettings(); catsTab(); } catch (ex) { failed(ex, 'Не беше запазено. Опитайте отново.'); }
  };
}

// the names typed and the boxes ticked in the table; categories that are not in it keep what was saved
function readCats() {
  const categoryNames = { ...settings.site.categoryNames }, hidden = new Set(settings.site.hiddenCategories);
  view().querySelectorAll('.cats-t [data-cat]').forEach(tr => {
    const id = tr.dataset.cat, [bg, en] = ['bg', 'en'].map((l, i) => { const x = tr.querySelector(`[data-l="${l}"]`).value.trim(); return x === defaultCat(id)[i] ? '' : x; });   // only another name is saved
    tr.querySelector('[type=checkbox]').checked ? hidden.delete(id) : hidden.add(id);
    if (bg || en) categoryNames[id] = { bg, en }; else delete categoryNames[id];
  });
  return { categoryNames, hiddenCategories: [...hidden] };
}

function drawCats({ categoryNames, hiddenCategories }) {
  const gone = settings.site.removedCategories, count = c => catInfo ? catInfo.counts[c] || 0 : '…';
  const box = view().querySelector('.cats-box');
  box.innerHTML = `
    <table class="t cats-t"><thead><tr><th>Показвай</th><th>Име (BG)</th><th>Име (EN)</th><th>Модели</th><th></th></tr></thead><tbody>
      ${CAT_ORDER.map(c => `<tr data-cat="${c}"><td><input type="checkbox" ${hiddenCategories.includes(c) ? '' : 'checked'} aria-label="Показвай ${esc(catBg(c))}"></td>
        ${['bg', 'en'].map((l, i) => `<td><input data-l="${l}" maxlength="60" value="${esc(categoryNames[c]?.[l] || defaultCat(c)[i])}" placeholder="${esc(defaultCat(c)[i])}" aria-label="Име (${l.toUpperCase()}): ${esc(catBg(c))}"></td>`).join('')}
        <td class="n"><button type="button" class="btn small ghost cat-in" aria-label="Модели в ${esc(catBg(c))}">${catInfo && !catInfo.counts[c] ? '+ Добави модели' : `${catInfo ? models(count(c)) : '…'} →`}</button></td><td><button type="button" class="btn small ghost cat-rm" aria-label="Премахни ${esc(catBg(c))}" ${CAT_ORDER.length < 2 ? 'disabled' : ''}>✕ Премахни</button></td></tr>`).join('')}
    </tbody></table>
    <p class="muted small">Махнете отметката, за да скриете категория само временно. Числото отваря моделите в нея.</p>
    ${gone.length ? `<h3 style="margin-top:1.2rem">Премахнати категории</h3><ul class="cats-gone">${gone.map(c => `<li data-cat-gone="${c}"><strong>${esc(catBg(c))}</strong>
      <span class="muted small">${catInfo?.comeBack[c] ? `с нея ще се върнат ${models(catInfo.comeBack[c])}` : ''}</span><button type="button" class="btn small ghost cat-back" aria-label="Върни ${esc(catBg(c))}">↩ Върни</button></li>`).join('')}</ul>` : ''}`;
  box.querySelectorAll('.cat-in').forEach(b => b.onclick = () => { dCat = b.closest('tr').dataset.cat; dTo = ''; dQuery = ''; dFlag = dRemoved = false; dSel.clear(); dLimit = 120; show('designs'); });
  box.querySelectorAll('.cat-rm').forEach(b => b.onclick = () => removeCat(b.closest('tr').dataset.cat));
  box.querySelectorAll('.cat-back').forEach(b => b.onclick = () => { b.disabled = true; restoreCat(b.closest('li').dataset.catGone); });
}
async function restoreCat(id) {
  const name = catBg(id);
  try { takeCats((await api(`/api/admin/categories/${id}/restore`, { method: 'POST', body: {} })).list); toast(`Категорията „${name}“ е върната`, 3500); }
  catch (ex) { failed(ex, 'Не е върната. Опитайте отново.'); if (ex.status !== 401) loadCats(); }
}

// the server's list, without losing what is typed in the table but not saved yet
function takeCats(list) {
  const open = view()?.querySelector('.cats-box'), typed = open && readCats();
  catInfo = list; Object.assign(settings.site, { addedCategories: list.added, removedCategories: list.removed }); applyCategories(settings.site);
  if (open) drawCats(typed);
}
const loadCats = () => api('/api/admin/categories').then(takeCats, failed);

async function addCat(e) {
  e.preventDefault();
  const f = e.target, err = f.querySelector('.err'), btn = f.querySelector('button'), bg = f.bg.value.trim(), en = f.en.value.trim();
  const same = c => catBg(c).toLowerCase() === bg.toLowerCase();
  err.textContent = !bg ? 'Напишете име.' : CAT_ORDER.some(same) ? 'Вече има категория с това име.' : settings.site.removedCategories.some(same) ? 'Има премахната категория с това име. Върнете я от списъка по-долу.' : '';
  if (err.textContent) return;
  btn.disabled = true;
  try {
    const r = await api('/api/admin/categories', { method: 'POST', body: { bg, en } });
    f.reset(); takeCats(r.list); if (r.untranslated) savedToast(r, 'Добавена'); else toast(`Категорията „${catBg(r.id)}“ е добавена и вече се вижда в сайта`, 4000);
    const row = view().querySelector(`.cats-t [data-cat="${r.id}"]`); row?.classList.add('fresh'); row?.scrollIntoView({ block: 'center' });
  } catch (ex) {
    if (ex.status === 401) return failed(ex);
    err.textContent = { exists: 'Вече има категория с това име.', name: 'Напишете име с букви.', many: 'Категориите са твърде много.' }[ex.data?.error] || 'Не е добавена. Опитайте отново.';
  } finally { btn.disabled = false; }
}

// what happens to the models inside is always the owner's choice
async function removeCat(id) {
  try { takeCats(await api('/api/admin/categories')); } catch (ex) { return failed(ex); }
  if (!CAT_ORDER.includes(id)) return;   // removed meanwhile in another window
  const n = catInfo.counts[id] || 0, plain = catBg(id), name = esc(plain);
  const m = modal(`<form class="cat-del"><h2>Премахване на „${name}“</h2>
    ${n ? `<p>${n === 1 ? 'В тази категория има 1 модел. Какво да стане с него?' : `В тази категория има ${n} модела. Какво да стане с тях?`}</p>
      <label class="check"><input type="radio" name="what" value="with" checked> Махни ги от сайта заедно с категорията</label>
      <label class="check"><input type="radio" name="what" value="move"> Премести ги в друга категория</label>
      <div class="field to"><select name="to" aria-label="Нова категория за моделите"><option value="">— изберете категория —</option>${CAT_ORDER.filter(c => c !== id).map(c => `<option value="${c}">${esc(catBg(c))}</option>`).join('')}</select></div>
      <p class="muted small">Нищо не се изтрива завинаги. От „Премахнати категории“ можете да върнете категорията заедно с моделите ѝ.</p>`
    : '<p>В тази категория няма модели.</p>'}
    <div class="err" role="alert"></div>
    <div style="display:flex;gap:.5rem;flex-wrap:wrap;margin-top:1rem"><button class="btn accent">Премахни категорията</button><button type="button" class="btn ghost no">Отказ</button></div></form>`);
  const f = m.el.querySelector('form'), err = f.querySelector('.err');
  f.querySelector('.no').onclick = m.close;
  if (n) f.to.onchange = () => { f.what.value = 'move'; err.textContent = ''; };
  f.onsubmit = async e => {
    e.preventDefault(); err.textContent = '';
    const move = n && f.what.value === 'move';
    if (move && !f.to.value) { err.textContent = 'Изберете в коя категория да отидат моделите.'; return f.to.focus(); }
    const btn = f.querySelector('.accent'); btn.disabled = true;
    try {
      const r = await api(`/api/admin/categories/${id}/remove`, { method: 'POST', body: move ? { moveTo: f.to.value } : { withDesigns: !!n } });
      m.close(); takeCats(r.list);
      if (settings.site.removedCategories.includes(id)) undoToast(`Категорията „${plain}“ е премахната от сайта`, () => restoreCat(id)); else toast(`Категорията „${plain}“ е премахната`, 3500);
    } catch (ex) {
      btn.disabled = false;
      if (ex.status === 401) { m.close(); return failed(ex); }
      err.textContent = { last: 'Поне една категория трябва да остане.', designs: 'Междувременно в категорията е добавен модел. Затворете и опитайте отново.' }[ex.data?.error] || 'Не е премахната. Опитайте отново.';
    }
  };
}

// ---------- settings ----------
const phoneRow = p => `<tr>
  <td><input data-ph="number" value="${esc(p.number || '')}" placeholder="+359 …"></td>
  <td><input data-ph="nameBg" value="${esc(p.nameBg || '')}"></td>
  <td><input data-ph="nameEn" value="${esc(p.nameEn || '')}" placeholder="по желание"></td>
  <td><button type="button" class="btn small ghost del" title="Премахни">×</button></td></tr>`;

// the mailbox: a Gmail address fills in its mail server by itself; the button tries it and saves it when it works
function wireMail() {
  const f = k => view().querySelector(`[data-path="smtp.${k}"]`), res = view().querySelector('.mail-res'), btn = view().querySelector('.mail-test');
  f('password').autocomplete = 'new-password';
  let last = f('user').value;
  f('user').oninput = () => {
    const u = f('user').value.trim();
    if (!f('from').value || f('from').value === last) f('from').value = u;
    if (/@gmail\.com$/i.test(u)) { f('host').value = 'smtp.gmail.com'; f('port').value = 587; f('ssl').checked = true; }
    last = u;
  };
  btn.onclick = async () => {
    const show = (html, ok) => { res.innerHTML = html ? `<div class="${ok ? 'notice ok' : 'err'}" style="margin-bottom:.8rem">${html}</div>` : ''; };
    show(''); btn.disabled = true; const label = btn.textContent; btn.textContent = 'Изпращане…';
    try {
      const saved = await api('/api/admin/mail/test', { method: 'POST', body: { user: f('user').value.trim(), password: f('password').value, host: f('host').value.trim(), port: +f('port').value || 587, ssl: f('ssl').checked, from: f('from').value.trim() } });
      Object.assign(settings.smtp, saved, { password: '********' });
      for (const k of ['user', 'host', 'port', 'from', 'password']) f(k).value = settings.smtp[k];
      mailFailure = null; drawMailFailure(); view().querySelector('.mail-off')?.remove();
      show(`Готово! Пробното писмо е изпратено до ${esc(saved.user)} и пощата е запазена. Писмата за забравена парола вече работят.`, true);
    } catch (ex) {
      if (ex.status === 401) return failed(ex);
      const gmail = /gmail\.com$/i.test(f('host').value || f('user').value), e = ex.data?.error;
      if (e === 'host') view().querySelector('.mail-adv').open = true;
      show({
        fields: 'Попълнете имейл адреса и паролата за приложение.', host: 'За поща, която не е Gmail, попълнете и SMTP сървъра по-долу.', password: 'Въведете паролата отново, защото сменихте пощата.',
        login: gmail ? 'Gmail не прие паролата. Нужна е парола за приложение (16 букви), създадена в същия Google профил, а не обикновената парола.' : 'Пощата не прие потребителя или паролата.',
        server: 'Няма връзка с пощенския сървър. Проверете интернет връзката, сървъра и порта.',
      }[e] || `Писмото не беше изпратено. ${esc(ex.data?.detail || '')}`, false);
    } finally { btn.disabled = false; btn.textContent = label; }
  };
}

function settingsTab() {
  view().innerHTML = `
    <div class="two">
      <div class="panel"><h2>Данни за работилницата</h2>
        ${txtF('shop.name', 'Име в сайта')}
        ${txtF('shop.email', 'Имейл (показва се в сайта)', 'email')}
        <label>Телефони за контакт</label>
        <table class="t phones"><thead><tr><th>Номер</th><th>Име (BG)</th><th>Име (EN)</th><th></th></tr></thead><tbody>
          ${(settings.shop.phones || []).map(phoneRow).join('')}</tbody></table>
        <p><button type="button" class="btn small ghost addph">+ Телефон</button></p>
        <div class="row">${txtF('shop.addressBg', 'Адрес (BG)')}${txtF('shop.addressEn', 'Адрес (EN)')}</div>
        <div class="row">${txtF('shop.hoursBg', 'Работно време (BG)')}${txtF('shop.hoursEn', 'Работно време (EN)')}</div>
        <div class="row">${numF('shop.lat', 'Географска ширина', 0.000001)}${numF('shop.lng', 'Географска дължина', 0.000001)}</div>
        <p class="muted small">Координатите показват работилницата на картата и са началната точка за изчисляване на разстоянието за монтаж.</p>
        ${txtF('shop.siteUrl', 'Адрес на сайта в интернет, напр. https://sto12.bg')}
        <p class="muted small">Използва се в писмата за забравена парола. Докато е празно, те се изпращат само при отваряне на сайта от този компютър.</p>
      </div>
      <div class="panel"><h2>Известия по имейл</h2><div class="mailfail"></div>
        ${txtF('shop.notifyEmail', 'Къде да идват запитванията (празно = имейлът на сайта)', 'email')}
        <h3>Поща, от която сайтът изпраща писма</h3>
        ${settings.smtp.host ? '' : '<div class="notice small mail-off" style="margin-bottom:.8rem"><strong>Още не е настроена.</strong> Клиентите не могат да получат писмо за забравена парола.</div>'}
        <div class="row">${txtF('smtp.user', 'Gmail адрес', 'email')}${txtF('smtp.password', 'Парола за приложение (16 букви)', 'password')}</div>
        <p class="muted small">Това не е обикновената парола за Gmail. Създайте я на <a href="https://myaccount.google.com/apppasswords" target="_blank" rel="noopener">myaccount.google.com/apppasswords</a>
          (първо трябва да е включено „Потвърждаване в две стъпки“ за същия Google профил) и я поставете тук.</p>
        <p><button type="button" class="btn accent small mail-test">Изпрати пробно писмо и запази</button></p>
        <div class="mail-res" role="status"></div>
        <details class="mail-adv" ${settings.smtp.host && settings.smtp.host !== 'smtp.gmail.com' ? 'open' : ''}><summary class="small">Пощата не е Gmail</summary>
          <div class="row" style="margin-top:.6rem">${txtF('smtp.host', 'SMTP сървър')}${numF('smtp.port', 'Порт', 1)}</div>
          ${txtF('smtp.from', 'Подател (From)')}
          <label class="check"><input type="checkbox" data-path="smtp.ssl" ${settings.smtp.ssl ? 'checked' : ''}> SSL/TLS</label></details>
      </div>
    </div>
    ${saveBar()}
    <div class="panel" style="margin-top:1rem"><h2>Смяна на паролата за панела</h2>
      <form class="pw row" style="align-items:end">
        <div class="field"><label>Текуща парола</label><input type="password" name="cur" autocomplete="current-password"></div>
        <div class="field"><label>Нова парола (мин. 8 знака, с главна и малка буква и символ)</label><input type="password" name="nw" autocomplete="new-password"></div>
        <div class="field"><button class="btn">Смени</button></div>
      </form></div>
    <div class="panel twofa"></div>`;
  twoFactorPanel(); drawMailFailure(); wireMail();
  const tb = view().querySelector('.phones tbody');
  view().querySelector('.addph').onclick = () => tb.insertAdjacentHTML('beforeend', phoneRow({}));
  tb.onclick = e => { if (e.target.closest('.del')) e.target.closest('tr').remove(); };
  view().querySelector('.save').onclick = async () => {
    // an empty or impossible number is not saved: the map would point to a place in the ocean
    const bad = [['shop.lat', -90, 90, 'географската ширина'], ['shop.lng', -180, 180, 'географската дължина'], ['smtp.port', 1, 65535, 'порта']]
      .find(([p, a, b]) => { const i = view().querySelector(`[data-path="${p}"]`); return i.value === '' || !+i.value || +i.value < a || +i.value > b; });
    if (bad) { if (bad[0] === 'smtp.port') view().querySelector('.mail-adv').open = true; view().querySelector(`[data-path="${bad[0]}"]`).focus(); return toast(`Не е запазено: попълнете правилно ${bad[3]}.`); }
    collect(view());
    settings.shop.phones = [...tb.querySelectorAll('tr')].map(tr => {
      const v = f => tr.querySelector(`[data-ph="${f}"]`).value.trim();
      return { number: v('number'), nameBg: v('nameBg'), nameEn: v('nameEn') };
    }).filter(p => p.number);
    try { await saveSettings(); settingsTab(); } catch (ex) { failed(ex, 'Не беше запазено. Опитайте отново.'); }
  };
  view().querySelector('.pw').onsubmit = async e => {
    e.preventDefault();
    try { await api('/api/admin/password', { method: 'POST', body: { current: e.target.cur.value, new: e.target.nw.value } }); toast('Паролата е сменена'); e.target.reset(); }
    catch (ex) {
      failed(ex, ex.status === 429 ? LOCKED : ex.data?.error === 'wrong' ? 'Грешна текуща парола'
        : ex.data?.error === 'weak' ? 'Паролата трябва да е поне 8 знака и да съдържа главна буква, малка буква и символ (напр. ! ? - _ #)' : undefined);
    }
  };
}

start();
