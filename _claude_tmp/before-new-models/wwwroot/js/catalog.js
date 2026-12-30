import { mountChrome, catName, subName, designTitle as title, CAT_ORDER, t, esc, api, modal, lang } from './common.js';
import { openInquiry } from './inquiry.js';
import { presetForPhoto } from './builder/presets.js';

const cfg = await mountChrome('catalog');
const params = new URLSearchParams(location.search);
const counts = Object.fromEntries(cfg.categories.map(c => [c.id, c.count]));
const cats = CAT_ORDER.filter(c => c in counts);
const touch = matchMedia('(pointer: coarse)').matches;
let cat = cats.includes(params.get('cat')) ? params.get('cat') : null;
let sub = params.get('sub') || '';
const PAGE = 48;
let shown = PAGE, designs = [];

const total = cfg.categories.reduce((a, c) => a + c.count, 0);
const nav = document.querySelector('.side-nav');
nav.innerHTML = `<a href="?" data-c="">${t('all')} <span>${total}</span></a>` +
  cats.map(c => `<a href="?cat=${c}" data-c="${c}">${esc(catName(c))} <span>${counts[c]}</span></a>`).join('');
nav.addEventListener('click', e => {
  const a = e.target.closest('a'); if (!a) return;
  e.preventDefault(); cat = a.dataset.c || null; sub = ''; load();
});


const sizeText = d => d.sizeX ? `${d.sizeX} × ${d.sizeY} × ${d.sizeZ} ${t('cm')}` : '';

async function load() {
  history.replaceState(null, '', cat ? `?cat=${cat}${sub ? '&sub=' + encodeURIComponent(sub) : ''}` : '?');
  nav.querySelectorAll('a').forEach(a => a.classList.toggle('on', (a.dataset.c || null) === cat));
  document.querySelector('.title').textContent = cat ? catName(cat) : t('nav_catalog');
  designs = await api('/api/designs' + (cat ? `?cat=${cat}` : ''));
  shown = PAGE;
  renderChips(); render();
}

function renderChips() {
  const el = document.querySelector('.chips');
  if (!cat) { el.innerHTML = ''; return; }
  const subs = [...new Set(designs.map(d => d.sub).filter(Boolean))].sort();
  el.innerHTML = subs.length < 2 ? '' : [`<button class="chip ${sub ? '' : 'on'}" data-s="">${t('all')}</button>`,
    ...subs.map(s => `<button class="chip ${s === sub ? 'on' : ''}" data-s="${esc(s)}">${esc(subName(s))}</button>`)].join('');
  el.onclick = e => { const b = e.target.closest('.chip'); if (!b) return; sub = b.dataset.s; shown = PAGE; load(); };
}

function render() {
  // the owner's "show first" designs, then the ones with a 3D model, then the rest
  const rank = d => d.featured ? 2 : presetForPhoto(d.id) ? 1 : 0;
  const list = designs.filter(d => !sub || d.sub === sub || d.sub.startsWith(sub + ' / ')).sort((a, b) => rank(b) - rank(a));
  document.querySelector('.count').textContent = list.length ? `${list.length} ${t('designs')}` : '';
  document.querySelector('.grid').innerHTML = !designs.length ? `<div class="cat-empty"><p>${t('cat_empty')}</p><a class="btn accent" href="/#contact">${t('nav_contact')}</a></div>` : list.slice(0, shown).map(d => `
    <button class="card" data-id="${d.id}">
      <div class="ph" style="position:relative"><img src="/${esc(d.thumb)}" alt="${esc(title(d))}" loading="lazy">${presetForPhoto(d.id) ? `<span class="badge3d">3D</span>` : ''}</div>
      <div class="meta"><strong>${esc(title(d))}</strong>
        <span>${t('price_on_request')}${sizeText(d) ? ' · ' + sizeText(d) : ''}</span></div>
    </button>`).join('');
  const more = document.querySelector('.more');
  more.innerHTML = list.length > shown ? `<button class="btn ghost">${t('show_more')} (${list.length - shown})</button>` : '';
  more.querySelector('button')?.addEventListener('click', () => { shown += PAGE; render(); });
}

document.querySelector('.grid').addEventListener('click', e => {
  const card = e.target.closest('.card'); if (!card) return;
  openDesign(designs.find(d => d.id === card.dataset.id));
});

function openDesign(d) {
  const preset = presetForPhoto(d.id);
  let pv = null;
  const m = modal(`<div class="design-view">
      <div class="ph"${preset ? ' style="height:min(70vh,560px);position:relative"' : ''}><img src="/${esc(d.img)}" alt=""></div>
      <div class="info">
        <h2>${esc(title(d))}</h2>
        <dl class="kv">
          <dt>${t('category')}</dt><dd>${esc(catName(d.cat))}</dd>
          ${d.sub ? `<dt>${t('type')}</dt><dd>${esc(subName(d.sub))}</dd>` : ''}
          <dt>${t('size')}</dt><dd>${sizeText(d) || t('size_none')}</dd>
        </dl>
        <div class="price-tag">${t('price_on_request')}</div>
        <p class="muted small" style="margin-top:.6rem">${t('inq_lead')}</p>
        <button class="btn accent ask">${t('ask_for_this')}</button>
        ${preset ? `<p style="margin-top:.6rem"><a class="btn ghost" href="/builder.html?d=${preset.id}&view=3d">${t('see_price_3d')}</a></p>` : ''}
        <p class="muted small" style="margin-top:1rem">#${esc(d.id)}</p>
      </div></div>`, { wide: true, onClose: () => pv?.destroy() });
  m.el.querySelector('.ask').onclick = () => { m.close(); openInquiry({ kind: 'design', design: d, designTitle: title(d) }); };
  // designs that have a 3D model get the same photo ↔ 3D toggle as the 3D page (three.js loads only here)
  if (preset) import('./builder/preview.js').then(({ mountPreview }) => {
    const li = lang === 'en' ? 1 : 0;
    pv = mountPreview(m.el.querySelector('.design-view .ph'), {
      preset, cfg, li, photo: '/' + d.img,
      labels: li ? { photo: 'Photo', model: '3D', hint: touch ? 'Drag to rotate · pinch to zoom' : 'Drag to rotate · scroll to zoom' } : { photo: 'Снимка', model: '3D', hint: touch ? 'Влачете за завъртане · с два пръста за мащаб' : 'Влачете за завъртане · колелце за мащаб' },
    });
  });
}

load();
