// Customer account, laid out like the big online shops: log in (returning | new customer), register,
// forgotten password, and an account area with a side menu (overview, inquiries, details, security).
import { mountChrome, esc, api, lang, getConfig, designTitle } from './common.js';
import { presetById } from './builder/presets.js';

const en = lang === 'en';
const L = en ? {
  title: 'Account', loginT: 'Sign in', loginLead: 'Sign in with your email and password.', email: 'Email', password: 'Password',
  remember: 'Keep me signed in', forgot: 'Forgot your password?', signin: 'Sign in',
  newT: 'New customer?', newLead: 'Create an account in under a minute and:', createBtn: 'Create an account',
  perks: ['your contact details are filled in for you in every inquiry', 'you can follow the status of your inquiries', 'your installation address is saved'],
  regT: 'Create an account', regLead: 'All fields marked * are required.', name: 'Full name', phone: 'Phone', phoneHint: 'optional — so we can call you about your inquiries',
  password2: 'Repeat the password', pwHint: 'At least 8 characters, with:', agree: 'I have read and accept the <a href="privacy.html" target="_blank">privacy notice</a>',
  haveAcc: 'Already have an account?', show: 'Show password', hide: 'Hide password',
  strength: ['Too short', 'Weak', 'Fair', 'Good', 'Strong'], rules: ['8 or more characters', 'a capital letter (A–Z)', 'a small letter (a–z)', 'a symbol (e.g. ! ? - _ #)'],
  forgotT: 'Forgot your password?', forgotLead: 'Enter the email of your account and we will send you a link to choose a new password.', sendLink: 'Send the link',
  sent: 'If there is an account with this email, a link to choose a new password is on its way. It is valid for 1 hour. Check your spam folder too.',
  back: 'Back to sign in', resetT: 'Choose a new password', resetLead: 'Enter your new password twice.', savePw: 'Save the new password',
  expired: 'This link is no longer valid. Ask for a new one.', secure: 'Your password is stored encrypted and is never seen by anyone.',
  overview: 'Overview', orders: 'My inquiries', details: 'Personal details and address', security: 'Password and security', logout: 'Sign out',
  hello: 'Hello, {n}', helloLead: 'Here you can follow your inquiries and keep your details up to date.',
  nInq: 'inquiries', recent: 'Latest inquiries', all: 'See all', none: 'You have no inquiries yet.', browse: 'Browse the catalogue',
  no: 'No.', date: 'Date', item: 'Item', status: 'Status', install: 'Installation', yes: 'yes', no2: 'no',
  st: { new: 'Received', contacted: 'We contacted you', quoted: 'Offer sent', accepted: 'Accepted', production: 'In production', done: 'Completed', cancelled: 'Cancelled' },
  cancel: 'Cancel', cancelQ: 'Cancel inquiry {id}?', cancelYes: 'Yes, cancel it', cancelNo: 'No, keep it', cancelled: 'Inquiry {id} is cancelled.',
  cancelHint: 'You can cancel an inquiry until we accept it. After that, please call us: ',
  address: 'Installation / delivery address', addrHint: 'Filled in for you when you send an inquiry.', emailHint: 'Your email is also your sign-in name and cannot be changed.',
  save: 'Save changes', saved: 'Your changes are saved.', pwT: 'Change password', current: 'Current password', newPw: 'New password',
  pwChanged: 'Your password is changed. You stay signed in here; other devices are signed out.', pwInfo: 'Changing the password signs you out on all other devices.',
  e: { auth: 'Wrong email or password.', locked: 'Too many attempts. Please try again in 15 minutes.', disabled: 'This account is blocked. Please contact us.',
    exists: 'There is already an account with this email. Sign in or reset the password.', fields: 'Please fill in your name and a valid email.', email: 'Please enter a valid email, for example name@mail.com.',
    mail: 'We cannot send emails at the moment. Please call us and we will help you: ',
    short: 'The password must be at least 8 characters.', weak: 'The password needs at least 8 characters, a capital letter, a small letter and a symbol (e.g. ! ? - _ #).', match: 'The passwords do not match.', wrong: 'The current password is wrong.', agree: 'Please accept the privacy notice.',
    accepted: 'We have already accepted this inquiry, so it cannot be cancelled here. Please call us.', missing: 'This inquiry was not found.',
    rate: 'Too many requests. Please try again later.', expired: 'This link is no longer valid. Ask for a new one.',
    server: 'Accounts only work when the server is running.', other: 'Something went wrong. Please try again.' },
} : {
  title: 'Профил', loginT: 'Вход', loginLead: 'Влезте с имейла и паролата си.', email: 'Имейл', password: 'Парола',
  remember: 'Запомни ме', forgot: 'Забравена парола?', signin: 'Вход',
  newT: 'Нов клиент?', newLead: 'Създайте профил за по-малко от минута и:', createBtn: 'Създай профил',
  perks: ['данните ви за контакт се попълват автоматично при всяко запитване', 'следите състоянието на запитванията си', 'адресът за монтаж се запазва'],
  regT: 'Създаване на профил', regLead: 'Полетата със * са задължителни.', name: 'Име и фамилия', phone: 'Телефон', phoneHint: 'по желание — за да ви се обадим за запитванията',
  password2: 'Повторете паролата', pwHint: 'Поне 8 знака, от които:', agree: 'Прочетох и приемам <a href="privacy.html" target="_blank">политиката за поверителност</a>',
  haveAcc: 'Вече имате профил?', show: 'Покажи паролата', hide: 'Скрий паролата',
  strength: ['Твърде кратка', 'Слаба', 'Средна', 'Добра', 'Силна'], rules: ['8 или повече знака', 'главна буква (А–Я, A–Z)', 'малка буква (а–я, a–z)', 'символ (напр. ! ? - _ #)'],
  forgotT: 'Забравена парола?', forgotLead: 'Въведете имейла на профила си и ще ви изпратим линк за избор на нова парола.', sendLink: 'Изпрати линк',
  sent: 'Ако има профил с този имейл, изпратихме линк за нова парола. Валиден е 1 час. Проверете и папката за нежелана поща.',
  back: 'Обратно към вход', resetT: 'Изберете нова парола', resetLead: 'Въведете новата парола два пъти.', savePw: 'Запази новата парола',
  expired: 'Този линк вече не е валиден. Поискайте нов.', secure: 'Паролата ви се пази криптирана и никой не може да я види.',
  overview: 'Преглед', orders: 'Моите запитвания', details: 'Лични данни и адрес', security: 'Парола и сигурност', logout: 'Изход',
  hello: 'Здравейте, {n}', helloLead: 'Тук следите запитванията си и поддържате данните си актуални.',
  nInq: 'запитвания', recent: 'Последни запитвания', all: 'Виж всички', none: 'Все още нямате запитвания.', browse: 'Разгледайте каталога',
  no: '№', date: 'Дата', item: 'Изделие', status: 'Състояние', install: 'Монтаж', yes: 'да', no2: 'не',
  st: { new: 'Получено', contacted: 'Свързахме се с вас', quoted: 'Изпратена оферта', accepted: 'Прието', production: 'В производство', done: 'Завършено', cancelled: 'Отказано' },
  cancel: 'Откажи', cancelQ: 'Да откажем ли запитване {id}?', cancelYes: 'Да, откажи го', cancelNo: 'Не, запази го', cancelled: 'Запитване {id} е отказано.',
  cancelHint: 'Можете да откажете запитване, докато не сме го приели. След това ни се обадете: ',
  address: 'Адрес за монтаж / доставка', addrHint: 'Попълва се автоматично, когато изпращате запитване.', emailHint: 'Имейлът е и вашето име за вход и не може да се променя.',
  save: 'Запази промените', saved: 'Промените са запазени.', pwT: 'Смяна на парола', current: 'Текуща парола', newPw: 'Нова парола',
  pwChanged: 'Паролата е сменена. Тук оставате в профила си, а на другите устройства излизате.', pwInfo: 'Смяната на паролата ви изкарва от профила на всички други устройства.',
  e: { auth: 'Грешен имейл или парола.', locked: 'Твърде много опити. Опитайте отново след 15 минути.', disabled: 'Профилът е блокиран. Моля, свържете се с нас.',
    exists: 'Вече има профил с този имейл. Влезте или възстановете паролата.', fields: 'Попълнете име и валиден имейл.', email: 'Въведете валиден имейл, например ime@abv.bg.',
    mail: 'В момента не можем да изпращаме писма. Обадете ни се и ще ви помогнем: ',
    short: 'Паролата трябва да е поне 8 знака.', weak: 'Паролата трябва да е поне 8 знака и да съдържа главна буква, малка буква и символ (напр. ! ? - _ #).', match: 'Паролите не съвпадат.', wrong: 'Текущата парола е грешна.', agree: 'Моля, приемете политиката за поверителност.',
    accepted: 'Вече сме приели това запитване и не може да се откаже оттук. Моля, обадете ни се.', missing: 'Запитването не е намерено.',
    rate: 'Твърде много заявки. Опитайте по-късно.', expired: 'Този линк вече не е валиден. Поискайте нов.',
    server: 'Профилите работят само когато сървърът е стартиран.', other: 'Нещо се обърка. Опитайте отново.' },
};

const I = {
  eye: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
  eyeOff: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 3l18 18M10.6 5.1A10 10 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.2 4M6.6 6.6A17 17 0 0 0 2 12s3.6 7 10 7a9.6 9.6 0 0 0 5.4-1.6"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/></svg>',
  lock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>',
  home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/></svg>',
  list: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/></svg>',
  user: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/></svg>',
  shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/></svg>',
  out: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4M10 17l-5-5 5-5M5 12h12"/></svg>',
};

const root = document.getElementById('acc');
const qs = new URLSearchParams(location.search);
// where to go after signing in (only paths on this site)
const next = (() => {
  if (!qs.get('next')) return null;
  try { const u = new URL(qs.get('next'), location.href); return u.origin === location.origin && u.pathname !== location.pathname ? u.pathname + u.search + u.hash : null; }
  catch { return null; }
})();
const errText = ex => ex.status === 503 ? L.e.server : L.e[ex.data?.error] || (ex.status === 401 ? L.e.auth : L.e.other);
const dateF = s => new Date(s).toLocaleDateString(en ? 'en-GB' : 'bg-BG');
const initials = n => n.split(/\s+/).filter(Boolean).slice(0, 2).map(w => w[0].toUpperCase()).join('');
const go = (view, extra = '') => { history.pushState(null, '', `account.html?view=${view}${next ? '&next=' + encodeURIComponent(next) : ''}${extra}`); route(); };

const field = (name, label, type = 'text', attrs = '', hint = '') =>
  `<div class="field"><label for="f-${name}">${label}</label><input id="f-${name}" name="${name}" type="${type}" ${attrs}>${hint ? `<div class="small muted">${hint}</div>` : ''}</div>`;
const pwField = (name, label, attrs = '', meter = false) => `<div class="field"><label for="f-${name}">${label}</label>
  <div class="pw"><input id="f-${name}" name="${name}" type="password" ${attrs}><button type="button" class="eye" aria-label="${L.show}" title="${L.show}">${I.eye}</button></div>
  ${meter ? `<div class="meter"><i></i></div><div class="meter-t"></div>
    <div class="small muted" style="margin-top:.3rem">${L.pwHint}</div><ul class="rules">${L.rules.map(r => `<li>${r}</li>`).join('')}</ul>` : ''}</div>`;

// the password rule (the same check runs on the server): 8–200 characters, a capital letter, a small letter and a symbol
const pwRules = v => [v.length >= 8 && v.length <= 200, /\p{Lu}/u.test(v), /\p{Ll}/u.test(v), /[^\p{L}\p{N}\s]/u.test(v)];
const pwOk = v => pwRules(v).every(Boolean);

// show / hide password, the strength meter and the rule checklist (each rule turns green when met)
function wirePw(form) {
  form.querySelectorAll('.pw .eye').forEach(b => b.onclick = () => {
    const i = b.previousElementSibling, show = i.type === 'password';
    i.type = show ? 'text' : 'password'; b.innerHTML = show ? I.eyeOff : I.eye; b.title = b.ariaLabel = show ? L.hide : L.show;
  });
  form.querySelectorAll('.meter').forEach(m => {
    const fieldEl = m.parentElement, input = fieldEl.querySelector('input'), bar = m.querySelector('i'), txt = m.nextElementSibling, items = fieldEl.querySelectorAll('.rules li');
    const update = () => {
      const v = input.value, rules = pwRules(v), met = rules.filter(Boolean).length;
      items.forEach((li, k) => li.classList.toggle('met', rules[k]));
      // weak until every rule is met; then fair, good (12+ characters) or strong (12+ with a digit too)
      const s = !v ? 0 : !rules[0] ? 0 : met < 4 ? 1 : 2 + (v.length >= 12) + (v.length >= 12 && /\d/.test(v));
      bar.style.width = v ? `${Math.max(12, s * 25)}%` : '0';
      bar.style.background = ['#c0392b', '#e67e22', '#e6b400', '#7cb342', '#2e7d32'][s];
      txt.textContent = v ? L.strength[s] : '';
    };
    input.addEventListener('input', update);
    form.addEventListener('reset', () => setTimeout(update));
  });
}
let me = null;
const secure = `<div class="secure">${I.lock}${L.secure}</div>`;


function route() {
  const view = new URLSearchParams(location.search).get('view'), reset = new URLSearchParams(location.search).get('reset');
  if (reset) return showReset(reset);
  if (me) return view && view !== 'account' ? (history.replaceState(null, '', 'account.html' + location.hash), showAccount()) : showAccount();
  if (view === 'register') return showRegister();
  if (view === 'forgot') return showForgot();
  showLogin();
}
function done(acc) {
  me = acc;
  if (next) location.href = next;
  else { history.replaceState(null, '', 'account.html'); location.reload(); }   // reload so the header shows the account
}

// ---------- sign in ----------
function showLogin() {
  root.innerHTML = `<div class="auth2">
    <div class="abox"><h1>${L.loginT}</h1><p class="lead">${L.loginLead}</p>
      <form novalidate>
        <div class="err"></div>
        ${field('email', L.email, 'email', 'autocomplete="username" required autofocus')}
        ${pwField('password', L.password, 'autocomplete="current-password" required')}
        <div class="row-between"><label class="check"><input type="checkbox" name="remember" checked> ${L.remember}</label>
          <a href="#" class="to-forgot">${L.forgot}</a></div>
        <button class="btn accent wide">${L.signin}</button>
      </form>${secure}</div>
    <div class="abox"><h2>${L.newT}</h2><p class="lead">${L.newLead}</p>
      <ul class="perks">${L.perks.map(p => `<li>${p}</li>`).join('')}</ul>
      <button class="btn ghost wide to-reg">${L.createBtn}</button></div>
  </div>`;
  const form = root.querySelector('form'), err = form.querySelector('.err');
  wirePw(form);
  root.querySelector('.to-reg').onclick = () => go('register');
  root.querySelector('.to-forgot').onclick = e => { e.preventDefault(); go('forgot'); };
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = '';
    if (!form.email.value || !form.password.value) { err.textContent = L.e.auth; return; }
    const b = form.querySelector('button.accent'); b.disabled = true;
    try { done(await api('/api/account/login', { method: 'POST', body: { email: form.email.value.trim(), password: form.password.value, remember: form.remember.checked } })); }
    catch (ex) { err.textContent = errText(ex); form.password.value = ''; form.password.focus(); b.disabled = false; }
  };
}

// ---------- register ----------
function showRegister() {
  root.innerHTML = `<div class="auth1"><div class="abox"><h1>${L.regT}</h1><p class="lead">${L.regLead}</p>
    <form novalidate>
      <div class="err"></div>
      ${field('name', L.name + ' *', 'text', 'autocomplete="name" required autofocus')}
      ${field('email', L.email + ' *', 'email', 'autocomplete="email" required')}
      ${field('phone', L.phone, 'tel', 'autocomplete="tel"', L.phoneHint)}
      ${pwField('password', L.password + ' *', 'autocomplete="new-password" minlength="8" required', true)}
      ${pwField('password2', L.password2 + ' *', 'autocomplete="new-password" required')}
      <label class="check" style="margin:.2rem 0 1.2rem"><input type="checkbox" name="agree"> <span>${L.agree}</span></label>
      <button class="btn accent wide">${L.createBtn}</button>
    </form>
    <div class="below">${L.haveAcc} <a href="#" class="to-login">${L.signin}</a></div>${secure}</div></div>`;
  const form = root.querySelector('form'), err = form.querySelector('.err');
  wirePw(form);
  root.querySelector('.to-login').onclick = e => { e.preventDefault(); go('login'); };
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = '';
    const f = Object.fromEntries(new FormData(form));
    if (f.name.trim().length < 2 || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email.trim())) { err.textContent = L.e.fields; return; }
    if (!pwOk(f.password)) { err.textContent = L.e.weak; return; }
    if (f.password !== f.password2) { err.textContent = L.e.match; return; }
    if (!form.agree.checked) { err.textContent = L.e.agree; return; }
    const b = form.querySelector('button.accent'); b.disabled = true;
    try { done(await api('/api/account/register', { method: 'POST', body: { name: f.name, phone: f.phone, email: f.email.trim(), password: f.password, remember: true } })); }
    catch (ex) { err.textContent = errText(ex); b.disabled = false; }
  };
}

// ---------- forgotten password ----------
function showForgot() {
  root.innerHTML = `<div class="auth1"><div class="abox"><h1>${L.forgotT}</h1><p class="lead">${L.forgotLead}</p>
    <form novalidate><div class="err"></div><div class="ok"></div>
      ${field('email', L.email, 'email', 'autocomplete="email" required autofocus')}
      <button class="btn accent wide">${L.sendLink}</button></form>
    <div class="below"><a href="#" class="to-login">${L.back}</a></div></div></div>`;
  const form = root.querySelector('form'), err = form.querySelector('.err'), ok = form.querySelector('.ok');
  root.querySelector('.to-login').onclick = e => { e.preventDefault(); go('login'); };
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = ok.textContent = '';
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.email.value.trim())) { err.textContent = L.e.email; form.email.focus(); return; }
    const b = form.querySelector('button'); b.disabled = true;
    try { await api('/api/account/forgot', { method: 'POST', body: { email: form.email.value.trim(), lang } }); ok.textContent = L.sent; }
    catch (ex) {
      b.disabled = false; err.textContent = errText(ex);
      if (ex.data?.error === 'mail') err.innerHTML += (await getConfig()).shop.phones.map(p => `<a href="tel:${esc(p.number.replace(/[^\d+]/g, ''))}">${esc(p.number)}</a>`).join(', ');
    }
  };
}

async function showReset(token) {
  const { valid } = await api(`/api/account/reset?token=${encodeURIComponent(token)}`).catch(() => ({ valid: false }));
  if (!valid) {
    root.innerHTML = `<div class="auth1"><div class="abox"><h1>${L.resetT}</h1><div class="err">${L.expired}</div>
      <button class="btn accent wide">${L.forgot}</button></div></div>`;
    root.querySelector('button').onclick = () => { history.replaceState(null, '', 'account.html'); go('forgot'); };
    return;
  }
  root.innerHTML = `<div class="auth1"><div class="abox"><h1>${L.resetT}</h1><p class="lead">${L.resetLead}</p>
    <form novalidate><div class="err"></div>
      ${pwField('password', L.newPw, 'autocomplete="new-password" required autofocus', true)}
      ${pwField('password2', L.password2, 'autocomplete="new-password" required')}
      <button class="btn accent wide">${L.savePw}</button></form>${secure}</div></div>`;
  const form = root.querySelector('form'), err = form.querySelector('.err');
  wirePw(form);
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = '';
    if (!pwOk(form.password.value)) { err.textContent = L.e.weak; return; }
    if (form.password.value !== form.password2.value) { err.textContent = L.e.match; return; }
    try { me = await api('/api/account/reset', { method: 'POST', body: { token, password: form.password.value } }); history.replaceState(null, '', 'account.html'); location.reload(); }
    catch (ex) { err.textContent = errText(ex); }
  };
}

// ---------- account area ----------
let inqs = null, phones = [];
async function showAccount() {
  const tab = (location.hash || '#overview').slice(1);
  const menu = [['overview', I.home, L.overview], ['orders', I.list, L.orders], ['details', I.user, L.details], ['security', I.shield, L.security]];
  root.innerHTML = `<div class="acc-grid">
    <nav class="side-menu"><div class="me"><div class="avatar">${esc(initials(me.name))}</div><div><b>${esc(me.name)}</b><span>${esc(me.email)}</span></div></div>
      ${menu.map(([k, ic, t]) => `<a href="#${k}" class="${tab === k ? 'on' : ''}">${ic}${t}</a>`).join('')}
      <button type="button" class="out">${I.out}${L.logout}</button></nav>
    <section class="abox content"></section></div>`;
  root.querySelector('.out').onclick = async () => { await api('/api/account/logout', { method: 'POST' }).catch(() => {}); location.href = 'account.html?view=login'; };
  const box = root.querySelector('.content');
  phones = ((await getConfig().catch(() => null))?.shop?.phones || []).map(p => p.number).filter(Boolean);
  inqs ??= await api('/api/account/inquiries').catch(() => []);
  ({ overview, orders, details, security }[tab] || overview)(box);
}

// what was ordered, in the language of the page: the design's name and number, or the name of the 3D design
function itemName(q) {
  if (q.design) return `${designTitle(q.design)} · #${q.design.id}`;
  const preset = presetById(/\(([a-z-]+), снимка #/.exec(q.title)?.[1]);
  return preset ? preset.name[en ? 1 : 0] : String(q.title).replace(/^(Модел|Design): /, '').replace(/ \(.*\)$/, '');
}
const inqTable = list => `<div class="err"></div><div class="ok"></div><table class="inq"><tr><th>${L.no}</th><th>${L.date}</th><th>${L.item}</th><th>${L.install}</th><th>${L.status}</th><th></th></tr>${list.map(q => `<tr data-id="${esc(q.id)}">
  <td>${esc(q.id)}</td><td>${dateF(q.created)}</td><td>${esc(itemName(q))}</td>
  <td data-l="${L.install}: ">${q.installation ? L.yes : L.no2}</td><td><span class="st ${esc(q.status)}">${esc(L.st[q.status] || q.status)}</span></td>
  <td class="act">${q.canCancel ? `<button type="button" class="btn small ghost ask" aria-label="${L.cancel} ${esc(q.id)}">${L.cancel}</button>` : ''}</td></tr>`).join('')}</table>
  <p class="small muted cancel-hint">${L.cancelHint}${phones.map(p => `<a href="tel:${esc(p.replace(/[^+\d]/g, ''))}">${esc(p)}</a>`).join(', ')}</p>`;

// cancelling: the first click asks in the row itself, the second one cancels
function wireCancel(box, redraw) {
  box.querySelector('table.inq')?.addEventListener('click', async e => {
    const tr = e.target.closest('tr.confirm')?.previousElementSibling ?? e.target.closest('tr[data-id]'), id = tr?.dataset.id;
    box.querySelectorAll('tr.asking').forEach(r => { if (r !== tr || e.target.closest('.no')) { r.nextElementSibling.remove(); r.classList.remove('asking'); r.querySelector('.ask').hidden = false; r.querySelector('.ask').focus(); } });
    if (e.target.closest('.ask')) {
      tr.classList.add('asking'); tr.querySelector('.ask').hidden = true;
      tr.insertAdjacentHTML('afterend', `<tr class="confirm"><td colspan="6"><div><b>${esc(L.cancelQ.replace('{id}', id))}</b>
        <button type="button" class="btn small accent yes" data-id="${esc(id)}">${L.cancelYes}</button><button type="button" class="btn small ghost no">${L.cancelNo}</button></div></td></tr>`);
      tr.nextElementSibling.querySelector('.no').focus();
    }
    const yes = e.target.closest('.yes');
    if (!yes) return;
    yes.disabled = true;
    let failed = '';
    try { await api(`/api/account/inquiries/${yes.dataset.id}/cancel`, { method: 'POST' }); }
    catch (ex) { if (ex.status === 401) { location.href = 'account.html?view=login'; return; } failed = errText(ex); }
    inqs = await api('/api/account/inquiries').catch(() => inqs);   // the real state, also when it was accepted meanwhile
    redraw(box);
    box.querySelector(failed ? '.err' : '.ok').textContent = failed || L.cancelled.replace('{id}', yes.dataset.id);
  });
}
const empty = `<div class="empty"><p>${L.none}</p><a class="btn accent" href="catalog.html">${L.browse}</a></div>`;

function overview(box) {
  box.innerHTML = `<h1>${esc(L.hello.replace('{n}', me.name.split(' ')[0]))}</h1><p class="lead">${L.helloLead}</p>
    <div class="tiles">
      <a class="tile" href="#orders"><b>${inqs.length}</b><span>${L.nInq}</span></a>
      <a class="tile" href="#details">${I.user.replace('<svg', '<svg width="26" height="26"')}<span style="display:block;margin-top:.3rem">${L.details}</span></a>
      <a class="tile" href="#security">${I.shield.replace('<svg', '<svg width="26" height="26"')}<span style="display:block;margin-top:.3rem">${L.security}</span></a>
    </div>
    <div class="row-between" style="margin-top:1.6rem"><h2 style="margin:0">${L.recent}</h2>${inqs.length > 3 ? `<a href="#orders">${L.all}</a>` : ''}</div>
    ${inqs.length ? inqTable(inqs.slice(0, 3)) : empty}`;
  wireCancel(box, overview);
}

function orders(box) {
  box.innerHTML = `<h1>${L.orders}</h1>${inqs.length ? inqTable(inqs) : empty}`;
  wireCancel(box, orders);
}

function details(box) {
  box.innerHTML = `<h1>${L.details}</h1><p class="lead"></p>
    <form novalidate style="max-width:560px"><div class="err"></div><div class="ok"></div>
      <div class="grid2">${field('name', L.name, 'text', 'autocomplete="name"')}${field('phone', L.phone, 'tel', 'autocomplete="tel"')}</div>
      ${field('email', L.email, 'email', 'disabled', L.emailHint)}
      <div class="field"><label for="f-address">${L.address}</label><textarea id="f-address" name="address" rows="3" autocomplete="street-address"></textarea><div class="small muted">${L.addrHint}</div></div>
      <button class="btn accent">${L.save}</button></form>`;
  const form = box.querySelector('form'), err = form.querySelector('.err'), ok = form.querySelector('.ok');
  form.name.value = me.name; form.phone.value = me.phone || ''; form.email.value = me.email; form.address.value = me.address || '';
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = ok.textContent = '';
    try { me = await api('/api/account/me', { method: 'PUT', body: { name: form.name.value, phone: form.phone.value, address: form.address.value } }); ok.textContent = L.saved;
      root.querySelector('.side-menu .me b').textContent = me.name; root.querySelector('.avatar').textContent = initials(me.name); }
    catch (ex) { err.textContent = errText(ex); }
  };
}

function security(box) {
  box.innerHTML = `<h1>${L.security}</h1><p class="lead">${L.pwInfo}</p>
    <form novalidate style="max-width:460px"><div class="err"></div><div class="ok"></div>
      ${pwField('current', L.current, 'autocomplete="current-password"')}
      ${pwField('new', L.newPw, 'autocomplete="new-password"', true)}
      ${pwField('new2', L.password2, 'autocomplete="new-password"')}
      <button class="btn accent">${L.savePw}</button></form>`;
  const form = box.querySelector('form'), err = form.querySelector('.err'), ok = form.querySelector('.ok');
  wirePw(form);
  form.onsubmit = async e => {
    e.preventDefault(); err.textContent = ok.textContent = '';
    if (!pwOk(form.new.value)) { err.textContent = L.e.weak; return; }
    if (form.new.value !== form.new2.value) { err.textContent = L.e.match; return; }
    try { await api('/api/account/password', { method: 'POST', body: { current: form.current.value, new: form.new.value } }); form.reset(); form.querySelector('.meter i').style.width = '0'; form.querySelector('.meter-t').textContent = ''; ok.textContent = L.pwChanged; }
    catch (ex) { err.textContent = errText(ex); }
  };
}

// bring an error message into view (the forms can be taller than the screen)
new MutationObserver(ms => ms.forEach(m => { const el = m.target.nodeType === 1 ? m.target : m.target.parentElement; if (el?.matches?.('.err, .ok') && el.textContent) el.scrollIntoView({ block: 'center', behavior: 'smooth' }); }))
  .observe(root, { childList: true, characterData: true, subtree: true });

// start (after everything above is defined)
await mountChrome('account');
document.title = `${L.title} — ${document.title.split(' — ').pop()}`;
me = await api('/api/account/me').catch(() => null);
window.addEventListener('popstate', route);
window.addEventListener('hashchange', route);
route();
