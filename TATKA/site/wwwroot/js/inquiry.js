// Inquiry form used by both the catalogue (kind "design") and the 3D builder (kind "builder").
import { t, esc, api, modal, leaflet, getConfig, lang, HOSTED } from './common.js';
import { addressAt, placeOf, samePlace } from './geo.js';

/**
 * @param {object} o
 * @param {'design'|'builder'} o.kind
 * @param {object} [o.design]       catalogue design
 * @param {() => object} [o.getModel]  builder model (bom, summary, cutList, members, params)
 * @param {() => Promise<string[]>} [o.getSnapshots]
 * @param {(extra) => void} [o.onQuote]  open printable quote with install info
 */
export async function openInquiry(o) {
  const cfg = await getConfig();
  const saved = JSON.parse(localStorage.getItem('sto12-customer') || '{}');
  // a logged-in customer's account fills in the contact details
  const me = await api('/api/account/me').catch(() => null);
  // the place marked with the last order is reused only when it belongs to the same address
  if (me?.address && !samePlace(me.address, saved.address || '')) delete saved.lat;
  if (me) Object.assign(saved, { name: me.name, email: me.email, phone: me.phone || saved.phone, address: me.address || saved.address });
  const isBuilder = o.kind === 'builder';
  const m = modal(`
    <form class="inq" style="padding:1.5rem" novalidate>
      <h2>${t('inq_title')}</h2>
      <p class="muted small">${esc(t("inq_lead"))}</p>
      ${o.design ? `<div style="display:flex;gap:.8rem;align-items:center;margin-bottom:1rem">
          <img src="${esc(o.design.thumb)}" style="width:72px;height:72px;object-fit:contain;background:#fff;border-radius:4px">
          <div class="small"><strong>${esc(o.designTitle || '')}</strong><br><span class="muted">#${esc(o.design.id)}</span></div></div>` : ''}
      <div class="row">
        <div class="field"><label>${t('name')} *</label><input name="fullname" autocomplete="name" required value="${esc(saved.name)}"></div>
        <div class="field"><label>${t('phone_f')} *</label><input name="phone" type="tel" autocomplete="tel" required value="${esc(saved.phone)}"></div>
      </div>
      <div class="field"><label>${t('email_f')} *</label><input name="email" type="email" autocomplete="email" required value="${esc(saved.email)}"></div>
      <div class="field"><label>${t('site_address')} *</label>
        <input name="address" autocomplete="street-address" required value="${esc(saved.address)}">
        <div class="muted small" style="margin-top:.3rem">${t('site_address_hint')}</div>
        <div class="pin-map"></div>
        <div class="addr-info small" role="status" style="margin-top:.4rem"></div>
      </div>
      ${!isBuilder ? `<div class="field"><label>${t('req_size')}</label><input name="size" placeholder="${o.design?.sizeX ? `${o.design.sizeX} × ${o.design.sizeY} × ${o.design.sizeZ}` : ''}">
        <div class="muted small">${t('req_size_hint')}</div></div>` : ''}
      <div class="field"><label>${t('install_q')}</label>
        <label class="check"><input type="radio" name="inst" value="no" checked> ${t('install_no')}</label>
        <label class="check"><input type="radio" name="inst" value="yes"> ${t('install_yes')}</label>
        <div class="inst-info small" style="margin-top:.4rem"></div>
      </div>
      <div class="field"><label>${t('message')}</label><textarea name="message" rows="3"></textarea></div>
      <div class="field"><label>${t('files')}</label>
        <input type="file" name="files" multiple accept=".jpg,.jpeg,.png,.heic,.webp,.pdf,.dxf,.dwg">
        <div class="muted small">${t('files_hint')}</div><div class="err files-err"></div></div>
      <input name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true">
      <label class="check small field"><input type="checkbox" name="consent" required> <span>${t('consent')} <a href="privacy.html" target="_blank">${t('privacy')}</a></span></label>
      <div class="totals notice hidden"></div>
      <div class="err form-err"></div>
      <div style="display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1rem">
        <button class="btn accent" type="submit">${t('send')}</button>
        ${isBuilder ? `<button class="btn ghost quote-btn" type="button">${t('download_quote')}</button>` : ''}
      </div>
    </form>`);

  const form = m.el.querySelector('form');
  let pin = saved.lat ? { lat: saved.lat, lng: saved.lng } : null;

  // a click on the map fills in the address; one typed by hand is never overwritten, only offered a replacement
  const addrInfo = m.el.querySelector('.addr-info');
  let typed = false, auto = '', lookup = 0;
  form.address.addEventListener('input', () => { typed = form.address.value.trim() !== ''; });
  const button = (label, run) => {
    addrInfo.insertAdjacentHTML('beforeend', ` <button type="button" class="btn small ghost">${label}</button>`);
    addrInfo.lastElementChild.onclick = run;
  };
  async function fillAddress({ lat, lng }) {
    const mine = ++lookup;
    addrInfo.innerHTML = `<span class="spinner"></span> ${t('addr_searching')}`;
    await new Promise(r => setTimeout(r, 250));
    if (mine !== lookup) return;  // clicked somewhere else meanwhile
    const found = await addressAt(lat, lng, () => mine === lookup).catch(() => '');
    if (mine !== lookup) return;
    if (!found) {
      if (auto && form.address.value === auto) form.address.value = '';  // it was the previous place's address
      addrInfo.textContent = t('addr_none'); return;
    }
    const use = () => {
      const before = form.address.value;
      form.address.value = auto = found; typed = false;
      addrInfo.textContent = t('addr_filled');
      if (me?.address && before === me.address && before !== found)
        button(t('addr_back'), () => { form.address.value = before; typed = true; addrInfo.textContent = ''; });
    };
    if (!typed) return use();
    addrInfo.textContent = t('addr_use', { a: found });
    button(t('addr_use_btn'), use);
  }

  // map with shop marker and customer pin
  leaflet().then(L => {
    const map = L.map(m.el.querySelector('.pin-map')).setView(pin ? [pin.lat, pin.lng] : [cfg.shop.lat, cfg.shop.lng], pin ? 14 : 11);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap' }).addTo(map);
    L.circleMarker([cfg.shop.lat, cfg.shop.lng], { radius: 7, color: '#b0532a', fillOpacity: .9 }).addTo(map).bindTooltip(cfg.shop.name);
    let marker = null, pinAddress = pin ? saved.address : null;  // the address an automatic marker stands for
    const mark = at => { pin = { lat: at.lat, lng: at.lng }; marker ? marker.setLatLng(at) : (marker = L.marker(at).addTo(map)); };
    if (pin) mark(pin);
    if (me?.address) startAtAccount();

    // the marker starts at the address saved in the customer's account
    async function startAtAccount() {
      if (pin) { map.setView(pin, 17); addrInfo.textContent = t('addr_acc'); return; }
      const mine = ++lookup, cached = JSON.parse(localStorage.getItem('sto12-place') || 'null');
      let at = cached?.address === me.address ? cached : null;
      if (!at) {
        addrInfo.innerHTML = `<span class="spinner"></span> ${t('addr_acc_searching')}`;
        at = await placeOf(me.address, cfg.shop, () => mine === lookup).catch(() => null);
        if (mine !== lookup) return;  // the customer has already clicked on the map
        if (at) localStorage.setItem('sto12-place', JSON.stringify({ address: me.address, ...at }));
      }
      if (!samePlace(form.address.value, me.address)) { addrInfo.textContent = ''; return; }  // typed another address meanwhile
      if (!at) { addrInfo.textContent = t('addr_acc_none'); return; }
      map.setView(at, { house: 17, street: 16, area: 14 }[at.level]);
      if (at.level !== 'area') { mark(at); pinAddress = me.address; refreshInstall(); }
      addrInfo.textContent = t(at.level === 'house' ? 'addr_acc' : at.level === 'street' ? 'addr_acc_street' : 'addr_acc_area');
    }
    // another address typed by hand: an automatic marker would point the workshop to the wrong place
    form.address.addEventListener('change', () => {
      if (!marker || pinAddress == null || samePlace(form.address.value, pinAddress)) return;
      marker.remove(); marker = pin = pinAddress = null; addrInfo.textContent = ''; refreshInstall();
    });

    map.on('click', e => {
      mark({ lat: +e.latlng.lat.toFixed(6), lng: +e.latlng.lng.toFixed(6) }); pinAddress = null;
      if (map.getZoom() < 17) map.setView(e.latlng, 17);  // close enough to pick the exact building with a second click
      refreshInstall();
      fillAddress(pin);
    });
  }).catch(() => m.el.querySelector('.pin-map').remove());

  const instInfo = m.el.querySelector('.inst-info');
  const totals = m.el.querySelector('.totals');
  const wantsInstall = () => form.inst.value === 'yes';
  async function refreshInstall() {
    instInfo.textContent = '';
    totals.classList.add('hidden');
    if (!isBuilder) return;
    // prices are given only on request: just remind the customer to mark the place when installation is wanted
    if (wantsInstall() && !pin) instInfo.innerHTML = `<span class="muted">${t('install_pin')}</span>`;
  }
  form.querySelectorAll('input[name=inst]').forEach(r => r.onchange = refreshInstall);
  refreshInstall();

  m.el.querySelector('.quote-btn')?.addEventListener('click', () =>
    o.onQuote?.({ installation: wantsInstall(), address: form.address.value }));

  // files the server would not take are pointed out at once, not dropped in silence
  const FILES = /\.(jpe?g|png|heic|webp|pdf|dxf|dwg)$/i;
  const fileError = () => {
    const l = [...form.files.files], bad = l.find(x => !FILES.test(x.name)), big = l.find(x => x.size > 15e6);
    return l.length > 6 ? t('files_many', { n: l.length }) : bad ? t('files_type', { f: bad.name }) : big ? t('files_big', { f: big.name })
      : HOSTED && l.reduce((sum, x) => sum + x.size, 0) > 15e6 ? t('files_hint') : '';
  };
  form.files.addEventListener('change', () => { m.el.querySelector('.files-err').textContent = fileError(); });

  form.onsubmit = async e => {
    e.preventDefault();
    const err = m.el.querySelector('.form-err');
    err.textContent = '';
    const f = form;
    const customer = {
      name: f.fullname.value.trim(), phone: f.phone.value.trim(), email: f.email.value.trim(), address: f.address.value.trim(),
      lat: pin?.lat ?? null, lng: pin?.lng ?? null, message: f.message.value.trim()
    };
    // says what exactly is wrong and goes to that field
    const wrong = [
      [!customer.name || !customer.phone || !customer.email || !customer.address, 'required', ['fullname', 'phone', 'email', 'address'].find(k => !f[k].value.trim())],
      [customer.name.length < 2, 'bad_name', 'fullname'], [customer.phone.replace(/\D/g, '').length < 5, 'bad_phone', 'phone'],
      [!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(customer.email), 'bad_email', 'email'], [customer.address.length < 5, 'bad_address', 'address'],
      [!f.consent.checked, 'bad_consent', 'consent'],
    ].find(x => x[0]);
    if (wrong) { err.textContent = t(wrong[1]); f[wrong[2]].focus(); return; }
    const fe = fileError();
    if (fe) { err.textContent = fe; return; }
    localStorage.setItem('sto12-customer', JSON.stringify({ name: customer.name, phone: customer.phone, email: customer.email, address: customer.address, lat: customer.lat, lng: customer.lng }));
    const btn = f.querySelector('button[type=submit]');
    btn.disabled = true; btn.innerHTML = `<span class="spinner"></span> ${t('sending')}`;
    const payload = { kind: o.kind, lang, customer, installation: wantsInstall() };
    try {
      if (isBuilder) {
        const model = o.getModel();
        payload.model = { params: model.params, bom: model.bom, summary: model.summary, cutList: model.cutList, welds: model.welds, cuts: model.cuts, members: model.members2d };
        // the 3D pictures are an extra: an order goes out without them when the device has no 3D graphics or is too slow
        payload.snapshots = await Promise.race([o.getSnapshots?.(), new Promise(r => setTimeout(r, 20000))])
          .catch(ex => { console.warn('sent without 3D pictures', ex); }) ?? [];
      } else {
        payload.designId = o.design.id;
        payload.requestedSize = f.size.value.trim();
      }
      const fd = new FormData();
      fd.append('payload', JSON.stringify(payload));
      fd.append('website', f.website.value);
      [...f.files.files].forEach(file => fd.append('files', file));
      const res = await api('/api/inquiries', { method: 'POST', body: fd });
      m.el.innerHTML = `<button class="close" aria-label="${t('close')}">×</button><div style="padding:2rem">
        <h2>✓ ${t('sent_title')}</h2><p>${esc(t('sent_text', { id: res.id }))}</p>
        <div style="display:flex;gap:.6rem;flex-wrap:wrap">
          ${isBuilder ? `<button class="btn ghost quote-btn">${t('download_quote')}</button>` : ''}
          <button class="btn done">${t('close')}</button></div></div>`;
      m.el.querySelector('.close').onclick = m.close;
      m.el.querySelector('.done').onclick = m.close;
      m.el.querySelector('.quote-btn')?.addEventListener('click', () =>
        o.onQuote?.({ id: res.id, installation: payload.installation, address: customer.address }));
    } catch (ex) {
      err.textContent = ex.status === 503 ? t('server_needed') : ex.status === 429 ? t('rate_limited') : ex.status === 400 ? t('required') : ex.status === 413 ? t('files_hint') : t('send_failed');
      btn.disabled = false; btn.textContent = t('send');
    }
  };
}
