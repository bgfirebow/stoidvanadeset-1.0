// "3D модели": ready-made designs of every category, each with a photo ↔ 3D toggle. Only the colour can change.
import { mountChrome, t, esc, api, lang, catName, CAT_ORDER } from '../common.js';
import { openInquiry } from '../inquiry.js';
import { COLORS } from './model.js';
import { PRESETS, presetById } from './presets.js';
import { itemSize, loadItem } from './item.js';
import { mountPreview, fullParams } from './preview.js';
import { build } from './model.js';

const qs = new URLSearchParams(location.search);
// the groups on the page: four kinds of large ironwork, then the other categories of the catalogue
const LARGE = ['fence', 'gate', 'railing', 'bed'];
const kind = p => p.tpl === 'item' ? photos[p.photo]?.cat || p.cat : p.tpl;   // the owner may have moved the design to another category
const cfg = await mountChrome('builder');
const KINDS = [...LARGE, ...CAT_ORDER];   // as the owner has them, known only after mountChrome
let filter = KINDS.includes(qs.get('t')) ? qs.get('t') : '';
const li = lang === 'en' ? 1 : 0;
const touch = matchMedia('(pointer: coarse)').matches;
const B = li ? {
  title: '3D designs', all: 'All', fence: 'Fences', gate: 'Gates', railing: 'Balcony railings', bed: 'Beds', mattress: 'mattress', photo: 'Photo', model: '3D',
  hint: touch ? 'Drag to rotate · pinch to zoom' : 'Drag to rotate · scroll to zoom', color: 'Colour (RAL)', fixed: 'Size and design are fixed. Need a different size? Write it in the inquiry.',
  price: 'Price', onRequest: 'On request', installLater: 'Installation is chosen when you send the inquiry.', weight: 'Weight ≈ {n} kg',
  inquiry: 'Send inquiry', quote: 'Quote (PDF)', v3d: '3D', vfront: 'Front', vside: 'Side', vtop: 'Top', open3d: 'View in 3D',
} : {
  title: '3D модели', all: 'Всички', fence: 'Огради', gate: 'Портални врати', railing: 'Парапети за тераса', bed: 'Легла', mattress: 'матрак', photo: 'Снимка', model: '3D',
  hint: touch ? 'Влачете за завъртане · с два пръста за мащаб' : 'Влачете за завъртане · колелце за мащаб', color: 'Цвят (RAL)', fixed: 'Размерът и моделът са фиксирани. Друг размер? Напишете го в запитването.',
  price: 'Цена', onRequest: 'При запитване', installLater: 'Монтажът се избира при изпращане на запитването.', weight: 'Тегло ≈ {n} кг',
  inquiry: 'Изпрати запитване', quote: 'Оферта (PDF)', v3d: '3D', vfront: 'Отпред', vside: 'Отстрани', vtop: 'Отгоре', open3d: 'Виж в 3D',
};
document.title = `${B.title} — ${cfg.shop.name}`;
const kindName = k => LARGE.includes(k) ? B[k] : catName(k);

// photos of the designs come from the catalogue
const photos = Object.fromEntries((await api('/api/designs')).map(d => [d.id, d]));
const presets = PRESETS.filter(p => photos[p.photo]).sort((a, b) => KINDS.indexOf(kind(a)) - KINDS.indexOf(kind(b)));
if (!presets.some(p => kind(p) === filter)) filter = '';
if (!presets.length) {   // the owner has hidden or removed every design that has a 3D model
  document.querySelector('.viewer').innerHTML = `<div><h1>${esc(B.title)}</h1><p>${li ? 'There are no 3D designs at the moment.' : 'В момента няма 3D модели.'}</p>
    <p><a class="btn accent" href="catalog.html">${t('hero_cta_catalog')}</a></p></div>`;
  document.querySelector('.pgrid').closest('section').remove();
  await new Promise(() => {});   // nothing more to set up on this page
}
const imgOf = p => photos[p.photo].img;

// weight per design (colour does not change it); prices are given only on request
const prices = {}, runs = {};
await Promise.all(presets.map(async p => {
  if (p.tpl === 'item') { prices[p.id] = { weightKg: p.kg }; return; }
  const m = build(p.tpl, fullParams(p, cfg), cfg, li);
  runs[p.id] = m.bom.lengthMm;
  prices[p.id] = await api('/api/price', { method: 'POST', body: { bom: m.bom } }).catch(() => null);
}));

let current = presetById(qs.get('d')) && photos[presetById(qs.get('d')).photo] ? presetById(qs.get('d')) : presets.find(p => !filter || kind(p) === filter);
let pv = null, color = current.color;

async function select(p, mode = 'photo') {
  current = p; color = p.color;
  if (p.tpl === 'item') await loadItem(p.id).catch(e => console.warn('design data not loaded', e));
  if (current !== p) return;   // another design was chosen meanwhile
  history.replaceState(null, '', `?d=${p.id}${filter ? '&t=' + filter : ''}`);
  pv?.destroy();
  pv = mountPreview(document.querySelector('.stage'), {
    preset: p, cfg, li, photo: imgOf(p), mode,
    labels: { photo: B.photo, model: B.model, hint: B.hint },
    onMode: m => {
      document.querySelector('.views').innerHTML = m === '3d'
        ? ['3d', 'front', ...(p.pair ? ['side'] : []), 'top'].map(v => `<button data-v="${v}">${B['v' + v]}</button>`).join('') : '';
    },
  });
  renderSide(); renderGrid();
}
document.querySelector('.views').onclick = e => { const b = e.target.closest('button'); if (b) pv.view(b.dataset.v); };

function renderSide() {
  const p = current, m = pv.model(), pr = prices[p.id];
  document.querySelector('.side .in').innerHTML = `
    <div class="muted small">${esc(kindName(kind(p)))}</div>
    <h1>${esc(p.name[li])}</h1>
    <ul>${m.summaryLocal.filter(l => !/^(Покритие|Finish)/.test(l)).map(l => `<li>${esc(l)}</li>`).join('')}</ul>
    <label>${B.color}</label>
    <div class="swatches">${Object.entries(COLORS).map(([k, c]) =>
      `<button type="button" data-color="${k}" class="${color === k ? 'on' : ''}" style="background:${c[0]}" title="RAL ${k} — ${esc(c[li + 1])}"></button>`).join('')}</div>
    <div class="small muted">RAL ${color} — ${esc(COLORS[color][li + 1])}</div>
    <p class="small muted" style="margin:.8rem 0 0">${B.fixed}</p>`;
  document.querySelector('.pricebox').innerHTML = `
    <div class="small" style="color:#c9c3b8">${B.price}</div>
    <div class="p">${B.onRequest}</div>
    <div class="s">${pr ? B.weight.replace('{n}', pr.weightKg < 10 ? num(pr.weightKg) : Math.round(pr.weightKg)) + ' · ' : ''}${B.installLater}</div>
    <div class="btns"><button class="btn accent inq">${B.inquiry}</button><button class="btn ghost qt">${B.quote}</button></div>`;
  document.querySelector('.swatches').onclick = e => {
    const b = e.target.closest('[data-color]'); if (!b) return;
    color = b.dataset.color; pv.setColor(color); renderSide();
  };
  document.querySelector('.inq').onclick = () => openInquiry({ kind: 'builder', getModel: inquiryModel, getSnapshots: () => pv.snapshots(), onQuote: openQuote });
  document.querySelector('.qt').onclick = () => openQuote({});
}

// what the Shop Owner receives: the fixed design + chosen colour, priced again on the server
function inquiryModel() {
  const m = pv.model();
  m.summary = [`Модел: ${current.name[0]} (${current.id}, снимка #${current.photo})`, ...m.summary];
  m.summaryLocal = [`${li ? 'Design' : 'Модел'}: ${current.name[li]}`, ...m.summaryLocal];
  return m;
}

async function openQuote(extra) {
  const win = window.open('', '_blank');
  const m = inquiryModel(), pr = prices[current.id];
  const shots = await pv.snapshots().catch(e => { console.warn('no 3D pictures', e); return []; });
  localStorage.setItem('sto12-quote', JSON.stringify({
    lang, tpl: current.tpl, date: new Date().toISOString(), shop: cfg.shop, summary: m.summaryLocal,
    weightKg: pr?.weightKg, shots, ...extra,
  }));
  const page = new URL('quote.html', location.href).href;
  if (win) win.location = page; else location.href = page;
}

// size on the card: mattress for beds, overall length × height for fences, gates and railings, all sizes for the rest
const num = v => v.toLocaleString(li ? 'en-GB' : 'bg-BG');
function sizeOf(p) {
  if (p.tpl === 'item') return itemSize(p, li);
  if (p.tpl === 'bed') return `${B.mattress} ${p.params.width / 10} × ${p.params.length / 10} ${li ? 'cm' : 'см'}`;
  return `${num(Math.round((runs[p.id] || p.params.length) / 100) / 10)} × ${num(p.params.height / 1000)} ${li ? 'm' : 'м'}`;
}

const shownPresets = () => presets.filter(p => !filter || kind(p) === filter);
function renderGrid() {
  document.querySelector('.gtitle').textContent = B.title;
  document.querySelector('.chips').innerHTML = ['', ...KINDS]
    .filter(k => !k || presets.some(p => kind(p) === k)).map(k => `<button class="chip ${filter === k ? 'on' : ''}" data-f="${k}">${esc(k ? kindName(k) : B.all)}</button>`).join('');
  document.querySelector('.pgrid').innerHTML = shownPresets().map(p => `
    <button class="pcard ${p === current ? 'on' : ''}" data-id="${p.id}">
      <img src="${esc(photos[p.photo].thumb)}" alt="" loading="lazy"><span class="badge3d" data-open3d title="${B.open3d}">3D</span>
      <div class="m"><strong>${esc(p.name[li])}</strong><span>${B.onRequest} · ${sizeOf(p)}</span></div>
    </button>`).join('');
}
document.querySelector('.chips').onclick = e => { const b = e.target.closest('.chip'); if (!b) return; filter = b.dataset.f; renderGrid(); };
document.querySelector('.pgrid').onclick = e => {
  const c = e.target.closest('.pcard'); if (!c) return;
  select(presetById(c.dataset.id), e.target.closest('[data-open3d]') ? '3d' : 'photo');
  scrollTo({ top: 0, behavior: 'smooth' });
};

select(current, qs.get('view') === '3d' ? '3d' : 'photo');
