// Runs the pages without the C# server: on the web hosting (HOSTED) and under a plain static server such as VS Code "Go Live".
// Catalogue data comes from /static-data/*.json (written by the server). Prices are never
// shown on the site (only "on request"), so only the weight is worked out here.
// Inquiries: on the hosting inquiry.php takes them (and api.php the accounts, see api() in common.js). The owner panel needs the real server.
import { HOSTED } from './common.js';

let configP, designsP;
const load = f => fetch(new URL(`../static-data/${f}`, import.meta.url)).then(r => { if (!r.ok) throw new Error('static-data missing'); return r.json(); });
const config = () => (configP ??= load('config.json'));
const designs = () => (designsP ??= load('designs.json'));

function perimeter(p) {
  if (p.kind === 'round' || p.kind === 'rbar') return Math.PI * p.a;
  if (p.kind === 'sqbar') return 4 * p.a;
  if (p.kind === 'flat') return 2 * (p.a + p.t);
  return 2 * (p.a + p.b);
}

// weight and painted area, as on the server
async function price({ bom }) {
  const cfg = await config();
  const P = Object.fromEntries(cfg.profiles.map(p => [p.id, p]));
  let kg = 0, area = 0;
  for (const l of bom.lines) {
    const p = P[l.profile]; if (!p) continue;
    kg += p.kgPerM * l.len / 1000 * l.qty;
    area += perimeter(p) * l.len / 1e6 * l.qty;
  }
  for (const [a, t] of bom.sheets || []) { kg += a * t * 7.85; area += a * 2; }
  return { weightKg: Math.round(kg * 10) / 10, areaM2: Math.round(area * 100) / 100 };
}

export async function staticApi(path, opts = {}) {
  const url = new URL(path, location.origin);
  if (url.pathname === '/api/config') return config();
  if (url.pathname === '/api/designs') { const cat = url.searchParams.get('cat'); return (await designs()).filter(d => !cat || d.cat === cat); }
  if (url.pathname === '/api/price') return price(typeof opts.body === 'string' ? JSON.parse(opts.body) : opts.body);
  if (HOSTED && url.pathname === '/api/inquiries') {
    const body = new FormData();
    for (const [k, v] of opts.body) body.append(k === 'files' ? 'files[]' : k, v);   // PHP takes several files only under such a name
    const r = await fetch('inquiry.php', { method: 'POST', body }), data = await r.json().catch(() => ({}));
    if (r.ok && data.id) return data;
    const e = new Error(data.error || 'send failed'); e.status = r.ok ? 500 : r.status; throw e;
  }
  const e = new Error('server needed'); e.status = 503; throw e;
}
