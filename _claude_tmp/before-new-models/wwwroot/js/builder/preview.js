// Photo ↔ 3D toggle for one ready-made design. The 3D scene is only created while it is shown.
import { build, defaults } from './model.js';
import { buildItem, itemLoaded, loadItem } from './item.js';
import { View3D, hasExtras, isPhone, loadGlb } from './view3d.js';

export const fullParams = (preset, cfg, color) =>
  ({ ...(preset.tpl === 'item' ? {} : defaults(preset.tpl, cfg)), ...preset.params, finish: 'paint', color: color || preset.color, preset: preset.id });

/**
 * @param {HTMLElement} host  empty element; gets the photo, the 3D stage and the toggle
 * @param {object} o  { preset, cfg, photo (url), labels: {photo, model}, li (0 bg / 1 en), mode: 'photo'|'3d', onMode }
 */
export function mountPreview(host, o) {
  const item = o.preset.tpl === 'item';
  // what the visitor may switch on; a bed starts as a bare metal frame, a wine rack without bottles
  const extra = o.preset.tpl === 'bed' ? ['Матрак и възглавници', 'Mattress and pillows'] : o.preset.opt;
  // a pair of brackets is shown with a board that the customer does not get
  const sample = o.preset.pair && ['Рафтът не е включен. Показан е само за пример.', 'The shelf is not included. It is shown only as an example.'][o.li];
  // phones get lighter models, and the visitor is told so
  const lighter = isPhone() && ['На компютър моделите са с повече детайли.', 'The desktop site shows more detail.'][o.li];
  const notes = [sample, lighter].filter(Boolean);
  let color = o.preset.color, view = null, mode = 'photo', extras = false;
  host.classList.add('pv');
  host.innerHTML = `
    <img class="pv-photo" src="${o.photo}" alt="">
    <div class="pv-3d"></div>
    <div class="pv-toggle" role="tablist">
      <button role="tab" data-m="photo">${o.labels.photo}</button>
      <button role="tab" data-m="3d">${o.labels.model}</button>
    </div>
    ${extra ? `<label class="pv-extra"><input type="checkbox"> ${extra[o.li]}</label>` : ''}
    ${notes.length ? `<div class="pv-notes">${notes.map(n => `<div class="pv-note" role="note">${n}</div>`).join('')}</div>` : ''}
    <div class="pv-hint"></div>`;
  const stage = host.querySelector('.pv-3d');
  const params = () => fullParams(o.preset, o.cfg, color);
  const model = () => item ? buildItem(o.preset, params(), o.li) : build(o.preset.tpl, params(), o.cfg, o.li);
  // every design has a model made in Blender (wwwroot/models); if the file cannot be loaded, the generated model is shown instead
  let glb = null;
  const ready = async () => {
    const data = item && loadItem(o.preset.id).catch(e => console.warn('design data not loaded', e));
    if (!glb) glb = await loadGlb(o.preset.id).catch(e => { console.warn('3D model not loaded, using the generated one', e); return null; });
    await data;
    if (item && glb && extra) host.querySelector('.pv-extra').style.display = hasExtras(glb) ? '' : 'none';   // nothing to switch on in this file
    if (item && !glb && !itemLoaded(o.preset.id)) throw new Error('nothing to show');
  };
  const draw = v => v.show(model(), params(), o.preset.tpl, glb, extras);
  const hint = s => { host.querySelector('.pv-hint').textContent = s; };
  async function open() {
    let v;
    try { v = view = new View3D(stage); }
    catch (e) {   // the device or browser has no 3D graphics (WebGL): stay with the photo
      console.warn('3D view not available', e);
      await null;   // let the switch to 3D finish first
      setMode('photo'); hint(o.li ? 'This device cannot show the 3D model.' : 'Това устройство не може да покаже 3D модела.');
      return;
    }
    if (!glb) {
      hint(o.li ? 'Loading the 3D model …' : 'Зареждане на 3D модела …');
      const ok = await ready().then(() => true, () => false);
      if (view !== v) return;
      if (!ok) { setMode('photo'); hint(o.li ? 'The 3D model could not be loaded. Please try again.' : 'Моделът не можа да се зареди. Опитайте отново.'); return; }
    }
    draw(v); hint(o.labels.hint || '');
  }

  function setMode(m) {
    mode = m;
    host.dataset.mode = m;
    host.querySelectorAll('.pv-toggle button').forEach(b => b.setAttribute('aria-selected', b.dataset.m === m));
    hint('');
    if (m === '3d' && !view) open();
    if (m === 'photo' && view) { view.dispose(); view = null; }
    o.onMode?.(m);
  }
  host.querySelector('.pv-toggle').onclick = e => { const b = e.target.closest('button'); if (b && b.dataset.m !== mode) setMode(b.dataset.m); };
  host.querySelector('.pv-extra input')?.addEventListener('change', e => { extras = e.target.checked; if (view?.center) draw(view); });
  setMode(o.mode || 'photo');

  return {
    setColor(c) { color = c; if (view?.center) draw(view); },   // no centre yet = still loading; it will open in the new colour
    model, params, setMode,
    get mode() { return mode; },
    view: k => { if (view?.center) view.view(k); },
    // JPEG views for the quote / inquiry, rendered off-screen if the 3D view is not open
    async snapshots() {
      if (view?.center) return view.snapshots();
      await ready();
      const tmp = Object.assign(document.createElement('div'), { style: 'position:fixed;left:-10000px;top:0;width:1000px;height:640px' });
      document.body.append(tmp);
      let v;
      try { v = new View3D(tmp); v.resize(); draw(v); return await v.snapshots(); }
      finally { v?.dispose(); tmp.remove(); }
    },
    destroy() { if (view) { view.dispose(); view = null; } },
  };
}
