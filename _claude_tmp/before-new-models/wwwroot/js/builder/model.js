// Parametric fence / railing model. All dimensions in millimetres.
// Coordinates: x along the run, y up (0 = ground or slab top), z depth (+z towards the street / viewer).

import { TRACED } from './traced.js';
import { PANELS } from './panels.js';

export const PATTERNS = {
  vbars:   ['Вертикални пръти', 'Vertical bars'],
  spears:  ['Пръти с копия', 'Bars with spear tops'],
  rings:   ['Пръти с рингове', 'Bars with rings'],
  scrolls: ['Пръти с S-орнаменти', 'Bars with S-scrolls'],
  arch:    ['Дъга (кобилица)', 'Arched top'],
  invarch: ['Обърната дъга', 'Inverted arch'],
  lattice: ['Диагонална решетка', 'Diagonal lattice'],
  grid:    ['Квадратна решетка', 'Square grid'],
  hslats:  ['Хоризонтални ламели', 'Horizontal slats'],
  sheet:   ['Плътна ламарина', 'Solid sheet'],
  waves:   ['Огънати (вълнообразни) пръти', 'Wavy bent bars'],
  tallscrolls: ['Високи S-орнаменти', 'Tall S-scrolls'],
  xcross:  ['Кръстове с розетки', 'X-crosses with rosettes'],
  compass: ['Ромбове с кръст и розетка', 'Diamonds with a cross and rosette'],
  none:    ['Само орнаменти', 'Ornaments only'],
};

export const FINISHES = {
  none: ['Без покритие (суров метал)', 'Bare steel'],
  paint: ['Боя', 'Paint'],
  galv: ['Горещо поцинковане', 'Hot-dip galvanized'],
  galvpaint: ['Поцинковане + боя', 'Galvanized + paint'],
};

export const COLORS = {
  '9005': ['#111214', 'Черно', 'Black'],
  '7016': ['#383e42', 'Антрацит', 'Anthracite'],
  '8017': ['#45322e', 'Тъмнокафяво', 'Chocolate brown'],
  '6005': ['#0f4336', 'Тъмнозелено', 'Moss green'],
  '7035': ['#c5cac6', 'Светлосиво', 'Light grey'],
  '9010': ['#f0ece0', 'Бяло', 'White'],
};

export const BASES = { wall: ['Върху зид', 'On a wall'], posts: ['Колове в земята', 'Posts in the ground'], pillars: ['Между зидани колони', 'Between masonry pillars'] };
export const MOUNTS = { top: ['Отгоре на плочата', 'Top-mounted'], side: ['Челно към плочата', 'Side-mounted (slab edge)'] };
export const LEAVES = { 1: ['Еднокрила', 'Single leaf'], 2: ['Двукрила', 'Double leaf'], slide: ['Плъзгаща', 'Sliding'] };

export function defaults(tpl, cfg) {
  if (tpl === 'bed') {
    const orn = cfg.profiles.find(p => p.roles.includes('ornament'))?.id;
    return {
      width: 1600, length: 2000, height: 1300, footHeight: 750, mattressTop: 560, railHeight: 330,
      postProfile: 'o42', frameProfile: 'o42', infillProfile: 'sq12', ornamentProfile: orn, railProfile: 'r40x20',
      pattern: 'vbars', gap: 110, top: 'flat', archRise: 200, finials: 'ball', postRise: 70,
      finish: 'paint', color: '9005',
    };
  }
  if (tpl === 'gate') {
    const g = cfg.gate?.defaultProfiles || { post: 'r80x80', frame: 'r40x40', infill: 'sq14', slat: 'r60x20' };
    const orn = cfg.profiles.find(p => p.roles.includes('ornament'))?.id;
    return {
      base: 'pillars', length: 3500, height: 1700, leaves: 2, pillarSize: 400, bottomGap: 60,
      pattern: 'vbars', gap: 110, archRise: 250, panelHeight: 0, sheetT: 2,
      postProfile: g.post, frameProfile: g.frame, infillProfile: g.infill, slatProfile: g.slat, ornamentProfile: orn,
      finish: 'paint', color: '9005',
    };
  }
  const d = (tpl === 'fence' ? cfg.fence : cfg.railing).defaultProfiles;
  const orn = cfg.profiles.find(p => p.roles.includes('ornament'))?.id;
  if (tpl === 'fence') return {
    base: 'pillars', length: 6000, height: 1600, wallHeight: 400, pillarSize: 380, bottomGap: 50,
    pattern: 'vbars', gap: 110, archRise: 250, sheetT: 2,
    postProfile: d.post, frameProfile: d.frame, infillProfile: d.infill, slatProfile: d.slat, ornamentProfile: orn,
    finish: 'paint', color: '9005',
  };
  return {
    mounting: 'top', length: 4000, height: 1000, slabThickness: 180, bottomGap: 80,
    pattern: 'vbars', gap: 100, sheetT: 2,
    postProfile: d.post, handrailProfile: d.handrail, frameProfile: d.frame, infillProfile: d.infill, slatProfile: d.slat, ornamentProfile: orn,
    finish: 'paint', color: '7016',
  };
}

class Builder {
  constructor(profiles) {
    this.P = Object.fromEntries(profiles.map(p => [p.id, p]));
    this.items = []; this.env = []; this.cuts = new Map();
    this.welds = 0; this.extras = {}; this.sheets = []; this.plates = new Map(); this.footings = 0;
  }
  sec(id, orient) {
    const p = this.P[id];
    if (!p) return { w: 20, d: 20, round: false };
    if (p.kind === 'round' || p.kind === 'rbar') return { w: p.a, d: p.a, round: true };
    if (p.kind === 'flat') return { w: p.t, d: p.a, round: false };
    if (orient === 'flat') return { w: Math.min(p.a, p.b), d: Math.max(p.a, p.b), round: false };
    return { w: p.a, d: p.b, round: false };
  }
  bar(a, b, prof, { layer = 'infill', role = '', angles = '90/90', orient, cut = true, twist = false } = {}) {
    const s = this.sec(prof, orient);
    this.items.push({ kind: 'bar', a, b, w: s.w, d: s.d, round: s.round, layer, role, ...(twist && !s.round ? { twist: true } : {}) });
    if (cut) this.cut(prof, Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), role, angles, false);
  }
  poly(pts, z, prof, { layer = 'ornament', role = '', closed = false, face = false, out = null, cut = true } = {}) {   // out: how far each point stands out of the plane (mm); cut: listed in the cut list
    let s = this.sec(prof);
    if (face) s = { ...s, w: s.d, d: s.w };
    if (closed) pts = [...pts, pts[0]];
    this.items.push({ kind: 'poly', pts, z, w: s.w, d: s.d, round: s.round, layer, role, ...(out ? { pts3: pts.map(([x, y], i) => [x, y, z + out[i]]) } : {}) });
    let len = 0; for (let i = 1; i < pts.length; i++) len += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], out ? out[i] - out[i - 1] : 0);
    if (cut) this.cut(prof, len, role, '—', true);
  }
  cone(at, r, h) { this.items.push({ kind: 'cone', at, r, h, layer: 'infill' }); }
  ball(at, r, layer = 'ornament', ry) { this.items.push({ kind: 'ball', at, r, layer, ...(ry ? { ry } : {}) }); }
  // round cast rosette / disc lying in the panel plane (axis along z)
  disc(at, r, t = 6, layer = 'ornament', shape) { this.items.push({ kind: 'disc', at, r, t, layer, ...(shape || {}) }); }   // shape: { sx, rot } an oval (a cast leaf), turned rot rad
  leaf(x, y, z, l, a, layer = 'ornament', sx = 0.36) { this.disc([x + Math.cos(a) * l / 2, y + Math.sin(a) * l / 2, z], l / 2, 5, layer, { sx, rot: a + Math.PI / 2 }); this.extra('leaf'); }
  plate(min, max, layer = 'frame') { this.items.push({ kind: 'plate', min, max, layer }); }
  envBox(type, min, max, color) { this.env.push({ type, min, max, ...(color ? { color } : {}) }); }
  cut(prof, len, role, angles, bent) {
    const L = Math.round(len);
    const key = `${prof}|${L}|${angles}|${role}`;
    const c = this.cuts.get(key);
    if (c) c.qty++; else this.cuts.set(key, { profile: prof, profileName: this.P[prof]?.name || prof, len: L, qty: 1, angles, role, bent });
  }
  /** A band forged around a joint: hw × hh mm (half sizes) in the plane, d the half depth. */
  clamp(x, y, z, hw, hh, d = 9) { this.items.push({ kind: 'plate', min: [x - hw, y - hh, z - d], max: [x + hw, y + hh, z + d], layer: 'ornament', clamp: true }); this.extra('collar'); }
  /** A steel plate w × h mm, t mm thick: counted by weight in the bom and listed with its size in the cut list. */
  sheet(w, h, t, role) {
    this.sheets.push([(w * h) / 1e6, t]);
    const len = Math.round(Math.max(w, h)), width = Math.round(Math.min(w, h)), key = `${len}|${width}|${t}|${role}`;
    const c = this.plates.get(key);
    if (c) c.qty++; else this.plates.set(key, { profile: `Ламарина ${t} мм`, len, width, qty: 1, angles: '', role, bent: false });
  }
  /** Says what the items added since items[i0] are together (tip, collar, finial), for the Blender models (blender/README.md). */
  mark(i0, part, kind, more) {
    const g = this.gid = (this.gid || 0) + 1;
    for (let i = i0; i < this.items.length; i++) { const it = this.items[i]; it[part] ??= kind; it.g ??= g; if (more) Object.assign(it, more); }
  }
  extra(k, n = 1) { this.extras[k] = (this.extras[k] || 0) + Math.round(n); }
  /**
   * Moves everything added since items[i0] / env[e0]: turn `rot` degrees about the vertical axis (multiples of 90),
   * then shift by [dx, 0, dz]. Turned pieces are marked `side` (left out of the front elevation drawing).
   */
  place(i0, e0, dx = 0, dz = 0, rot = 0) {
    const a = ((rot % 360) + 360) % 360 * Math.PI / 180, c = Math.round(Math.cos(a)), s = Math.round(Math.sin(a));
    const P = ([x, y, z]) => [x * c + z * s + dx, y, -x * s + z * c + dz];
    const N = ([x, y, z]) => [x * c + z * s, y, -x * s + z * c];
    const box = (min, max) => { const p = P(min), q = P(max); return [p.map((v, i) => Math.min(v, q[i])), p.map((v, i) => Math.max(v, q[i]))]; };
    for (let i = i0; i < this.items.length; i++) {
      const it = this.items[i], side = rot % 180 !== 0;
      if (it.kind === 'bar') { it.a = P(it.a); it.b = P(it.b); it.n = N(it.n || [0, 0, 1]); }
      else if (it.kind === 'poly') {
        it.pts3 = (it.pts3 || it.pts.map(([x, y]) => [x, y, it.z])).map(P); it.n = N(it.n || [0, 0, 1]);
        it.pts = it.pts3.map(([x, y]) => [x, y]);   // the front drawing (DXF) uses these
      }
      else if (it.kind === 'ball' || it.kind === 'cone') it.at = P(it.at);
      else if (it.kind === 'disc') { it.at = P(it.at); it.n = N(it.n || [0, 0, 1]); }
      else if (it.kind === 'plate') [it.min, it.max] = box(it.min, it.max);
      if (side) it.side = true;
    }
    for (let i = e0; i < this.env.length; i++) { const e = this.env[i]; [e.min, e.max] = box(e.min, e.max); }
  }
}

// even spacing: as many bars as needed so the clear gap is at most `gap`
/** Bars of width size spread between a and b with clear gaps of about gap; endGap: a fixed clear gap at both ends (the rest share what is left). */
function spread(a, b, size, gap, endGap) {
  const w = b - a;
  if (endGap != null) {
    const k = Math.max(1, Math.round((w - 2 * endGap + gap) / (size + gap)));
    const c = k > 1 ? (w - 2 * endGap - k * size) / (k - 1) : 0;
    return { pos: Array.from({ length: k }, (_, j) => a + endGap + size / 2 + j * (size + c)), clear: c };
  }
  const k = Math.max(1, Math.ceil((w - gap) / (size + gap)));
  const c = (w - k * size) / (k + 1);
  return { pos: Array.from({ length: k }, (_, j) => a + c + size / 2 + j * (size + c)), clear: c };
}

function arcFn(xa, xb, yEnds, yMid) {
  const w = xb - xa, s = yMid - yEnds, xm = (xa + xb) / 2;
  if (Math.abs(s) < 1) return () => yEnds;
  const R = (w * w / 4 + s * s) / (2 * Math.abs(s));
  return s > 0 ? x => yMid - R + Math.sqrt(Math.max(0, R * R - (x - xm) ** 2))
               : x => yMid + R - Math.sqrt(Math.max(0, R * R - (x - xm) ** 2));
}

/** The curved middle rail (deco.midArc) across an infill box: at mm above its bottom at the ends, sag mm lower in the middle (negative: higher). */
function midArcFn(box, m) { return (m.shape === 'bell' ? bellFn : arcFn)(box.xa, box.xb, box.ya + m.at, box.ya + m.at - m.sag); }

/** A bell-shaped top (half a cosine wave): leaves the ends level, rises steeply, rounds off in the middle. */
function bellFn(xa, xb, yEnds, yMid) { const xm = (xa + xb) / 2, h = (xb - xa) / 2; return x => yEnds + (yMid - yEnds) * (1 + Math.cos(Math.PI * Math.min(1, Math.abs(x - xm) / h))) / 2; }
const sample = (f, xa, xb, n = 24) => Array.from({ length: n + 1 }, (_, i) => { const x = xa + (xb - xa) * i / n; return [x, f(x)]; });

function sScroll(xm, yc, R) {
  // two spirals point-mirrored through (xm, yc) — the classic forged S
  const half = [];
  for (let i = 0; i <= 28; i++) {
    const s = i / 28, th = -Math.PI / 2 + s * 2 * Math.PI * 1.1, r = R * (1 - 0.72 * s);
    half.push([xm + r * Math.cos(th), yc + R + r * Math.sin(th)]);
  }
  const other = half.map(([x, y]) => [2 * xm - x, 2 * yc - y]).reverse();
  return [...other, ...half.slice(1)];
}
// open spiral around (cx, cy): starts at angle a0 with radius r0 and shrinks while turning (dir +1 = anticlockwise)
function spiral(cx, cy, r0, a0, turns, dir = 1, shrink = 0.72, n = 30) {
  return Array.from({ length: n + 1 }, (_, i) => {
    const s = i / n, a = a0 + dir * s * turns * 2 * Math.PI, r = r0 * (1 - shrink * s);
    return [cx + r * Math.cos(a), cy + r * Math.sin(a)];
  });
}
const circle = (cx, cy, r, n = 24) => Array.from({ length: n }, (_, i) => [cx + r * Math.cos(i / n * 2 * Math.PI), cy + r * Math.sin(i / n * 2 * Math.PI)]);
const mirrorX = (pts, xm) => pts.map(([x, y]) => [2 * xm - x, y]);
const mirrorY = (pts, ym) => pts.map(([x, y]) => [x, 2 * ym - y]);
/** Catmull-Rom curve through the given points (n steps per span), for shapes traced from photos. */
const catmull = (P, n = 6) => P.flatMap((_, i) => i === P.length - 1 ? [P[i]] : Array.from({ length: n }, (_, k) => {
  const t = k / n, p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)];
  const f = j => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t * t * t);
  return [f(0), f(1)];
}));
/** The same through unevenly spaced points without bumps (centripetal), for the traced panels. */
const flow = (P, n = 5) => P.flatMap((_, i) => i === P.length - 1 ? [P[i]] : Array.from({ length: n }, (_, k) => {
  const p1 = P[i], p2 = P[i + 1], p0 = P[i - 1] || [2 * p1[0] - p2[0], 2 * p1[1] - p2[1]], p3 = P[i + 2] || [2 * p2[0] - p1[0], 2 * p2[1] - p1[1]];
  const gap = (a, b) => Math.sqrt(Math.hypot(b[0] - a[0], b[1] - a[1])) || 1e-3, t1 = gap(p0, p1), t2 = t1 + gap(p1, p2), t3 = t2 + gap(p2, p3), t = t1 + (t2 - t1) * k / n;
  const mix = (a, b, u, v) => a.map((q, j) => (q * (v - t) + b[j] * (t - u)) / (v - u));
  const a1 = mix(p0, p1, 0, t1), a2 = mix(p1, p2, t1, t2), a3 = mix(p2, p3, t2, t3);
  return mix(mix(a1, a2, 0, t2), mix(a2, a3, t1, t3), t1, t2);
}));
const stretchY = (pts, yc, k) => pts.map(([x, y]) => [x, yc + (y - yc) * k]);
const lerp = (a, b, t) => a + (b - a) * t;
// one lobe of a forged "heart": rises from (xm, y0) and curls inwards at the top; mirror it for the other half
function heartLobe(xm, y0, w, h) {
  const r = Math.min(w / 2, h / 2) * 0.95;
  return [[xm, y0], ...spiral(xm - r, y0 + h - r, r, 0, 0.85, 1, 0.62, 22)];
}

/*
 * Decorative details, given per design as p.deco (all optional):
 *   bands:   [{ pos: 'top' | 'bottom' | mm above the bottom rail, h: mm, kind, links, nobars }]
 *            a second rail parallel to the top / bottom rail (it follows an arch) with an ornament in every gap between the bars.
 *            kind: 'rings' | 'cscroll' | 'gscroll' | 'hearts' | 'hearts-down' | 'squares' | 'rail' (rail only), or traced from photos (traced.js):
 *            'vine' | 'lyres' | 'split' | 'drops' | 'longS' | 'cbars';  hang: 'omega', hangC: true | 'tie' — scrolls hanging under the band's rail
 *            links: 'h' | 'v' — squares joined to the bars / separated by short uprights;  nobars: the bars stop at a bottom band
 *   center:  'medallion' | 'lyre' | 'flower' | 'fourC' | 'butterfly' | 'strap' | 'wicket'  — or { kind, x, y, size, h, flip, noHole } with x, y
 *            fractions of the free area (on a double gate x is measured from the hinge side), or an array of those
 *   gapOrn:  'diamond' (C-scroll lens in every 2nd gap) | 'bardiamond' (lens around every 2nd bar)
 *   pickets: { h } — short spear-tipped bars between the long ones, h mm above the bottom rail (or above midArc)
 *   midArc:  { at, sag } — an extra curved rail `at` mm above the bottom rail at the ends, dipping `sag` mm in the middle (negative: rising); profile
 *   xs:      [fractions] — where the bars stand, when the spacing is not even
 *   twist, collars, feet (curl at the foot of each bar), tips: 'spear' | 'lily' | 'plain', tipRise (mm above the top rail)
 *   crossRings (lattice), postBalls, xbar (upright in every X field)
 *   panels: n fields in a solid gate panel; fieldFrame (default true); rosettes; corners (cast corner leaves); applique ('long')
 *   crest: mm — scroll crest above a single gate leaf;  sides: mm — fixed side panels left and right of a gate; sideGap; sideBars: [y, y]
 */
function orn(o, p) { return p.ornamentProfile || p.infillProfile; }
/** Bends the traced strokes (traced.js): each one goes through `at` ([x, y] → place on the piece), once per mirror pair in `mir`. */
const ALL4 = [[1, 1], [-1, 1], [1, -1], [-1, -1]], LR = [[1, 1], [-1, 1]];
function bend(o, strokes, at, z, prof, role = 'Волута', mir = [[1, 1]]) {
  for (const s of strokes) for (const [mx, my] of mir) o.poly(catmull(s, 4).map(([x, y]) => at(x * mx, y * my)), z, prof, { role });
}
const wholeOf = half => [...half, ...half.slice(0, -1).reverse().map(([x, y]) => [-x, y])];   // a stroke given as its half up to the middle
const centers = D => [].concat(D.center || []).map(c => typeof c === 'string' ? { kind: c } : c);

/** The profile a panel part is made of: a short name for one of the design's own profiles, or a profile id. */
const profOf = (p, k) => ({ f: p.frameProfile, i: p.infillProfile, o: orn(null, p), r: p.railProfile || p.frameProfile, p: p.postProfile, h: p.handrailProfile })[k] || k;
/** Draws a traced panel (panels.js) with its middle at X and its base at Y; kx stretches it sideways to the piece it stands in. */
function drawPanel(o, p, key, X, Y, z, kx = 1) {
  const T = PANELS[key];
  for (const e of T.list) {
    const cx = e.cx ?? 0, cy = e.cy ?? T.cy ?? 0, all = e.m === 'all', lr = all || e.m === 'lr';
    // a part on the mirror line is not drawn twice
    const onX = e.x != null && Math.abs(e.x - cx) < 0.5, onY = e.y != null && Math.abs(e.y - cy) < 0.5;
    const mir = ALL4.filter(([mx, my]) => (mx > 0 || (lr && !onX)) && (my > 0 || (all && !onY)));
    for (const [mx, my] of mir) {
      const at = (x, y) => [X + (cx + (x - cx) * mx) * kx, Y + cy + (y - cy) * my];
      const prof = e.prof && profOf(p, e.prof), opt = { layer: e.layer || 'ornament', role: e.role || '' };
      if (e.k === 'stroke') {
        o.poly((e.raw ? e.s : flow(e.s)).map(q => at(...q)), z + (e.dz || 0), prof, { ...opt, closed: e.closed, cut: e.cut !== 0 }); o.welds += 2;
        if (e.corner) o.items[o.items.length - 1].corner = e.corner;   // bends sharper than this (degrees) stay corners
        if (e.feather) { o.items[o.items.length - 1].feather = e.feather; o.extra('leaf'); }   // drawn as a serrated leaf by blender/make.py
      } else if (e.k === 'bar') {
        const a = [...at(...e.a), z], b = [...at(...e.b), z], len = Math.hypot(b[0] - a[0], b[1] - a[1]), n = e.twist ? Math.max(1, Math.round(len / 130)) : 1;
        const q = i => a.map((v, j) => v + (b[j] - v) * i / n);
        for (let i = 0; i < n; i++) o.bar(q(i), q(i + 1), prof, { layer: e.layer || 'infill', role: e.role, cut: false, twist: !!e.twist });
        if (e.cut !== 0) { o.cut(prof, e.cut || len, e.role, '90/90', false); o.welds += 2; }   // cut: the whole bar's length when it is drawn in pieces (0: the other pieces)
        if (e.twist) o.extra('twist');
      } else {
        const [x, y] = at(e.x, e.y);
        if (e.k === 'ring') { o.poly(Array.from({ length: 28 }, (_, i) => [x + e.rx * Math.cos(i / 14 * Math.PI), y + e.ry * Math.sin(i / 14 * Math.PI)]), z, prof, { ...opt, role: 'Халка', closed: true }); o.welds += 2; }
        else if (e.k === 'tie') o.clamp(x, y, z, e.hw, e.hh, e.d || 10);
        else if (e.k === 'leaf') { o.leaf(x, y, z + (e.dz || 0), e.l, Math.atan2(Math.sin(e.a) * my, Math.cos(e.a) * mx), opt.layer, e.thin || 0.36); o.welds++; }
        else if (e.k === 'ball') o.ball([x, y, z + (e.dz || 0)], e.r);
        else if (e.k === 'collar') { const i0 = o.items.length; o.ball([x, y, z], e.r, 'ornament', e.ry); o.mark(i0, 'collar', 'plain'); o.extra('collar'); }
        else if (e.k === 'rose') { o.disc([x, y, z + 6], e.r, 8); o.ball([x, y, z + 12], e.r * 0.3); o.extra('rosette'); o.welds++; }
        else if (e.k === 'tip') tip(o, p, x, y, z);
        else if (e.k === 'cap') { const i0 = o.items.length, w = e.w / 2; o.plate([x - w - 3, y, z - w - 3], [x + w + 3, y + 6, z + w + 3], 'posts'); o.ball([x, y + 6, z], w * 0.95, 'posts', w * 0.6); o.mark(i0, 'finial', 'dome'); o.extra('cap'); }
        else if (e.k === 'foot') { o.disc([x, y, z], e.r, 12, 'posts', { n: [0, 1, 0] }); o.extra('basePlate'); }
        else if (e.k === 'socket') { o.disc([x, y, z], e.r, 14, 'posts', { n: [1, 0, 0] }); o.extra('bracket'); }
      }
    }
  }
}

/** Works out the free area between the bands and draws the centre ornaments (bars later stop at their `holes`). */
function prep(o, p, box, z) {
  const D = p.deco || {};
  box.rail = box.rail || box.top || (() => box.yb);
  box.holes = box.hole ? [box.hole] : [];
  const bh = where => (D.bands || []).filter(b => b.pos === where).reduce((a, b) => a + (b.h || 140), 0);
  const lo = box.ya + bh('bottom'), topH = bh('top');
  box.free = { lo, hi: x => box.rail(x) - topH };
  const nb = (D.bands || []).find(b => b.pos === 'bottom' && b.nobars);
  if (nb) box.barFrom = lo;
  if ((D.bands || []).some(b => b.pos === 'top' && b.nobars)) box.barTo = x => box.rail(x) - topH;   // nobars on a top band: the bars stop under it
  if (box.centerAt === false) return;
  centerOrn.box = box;
  for (const c of centers(D)) {
    const fx = box.mirror ? 1 - (c.x ?? 0.5) : (c.x ?? 0.5), fy = c.y ?? 0.5;
    const xm = lerp(box.xa, box.xb, fx), hi = box.free.hi(xm), yc = lerp(lo, hi, fy);
    centerOrn.c = c;
    const hole = centerOrn(o, p, c.kind, xm, yc, box.xb - box.xa, hi - lo, z, c.size, box.mirror ? !c.flip : !!c.flip);
    if (hole && !c.noHole) box.holes.push(hole);
  }
}

/** Big ornament centred at (xm, yc) inside a field W × H. Returns the rectangle the bars must leave free. */
function centerOrn(o, p, kind, xm, yc, W, H, z, size, flip) {
  const op = orn(o, p), role = 'Орнамент', box0 = centerOrn.box;
  if (kind === 'medallion') {
    const R = size ? size / 2 : Math.min(W * 0.3, H * 0.3, 220);
    o.poly(circle(xm, yc, R, 36), z, op, { role: 'Медальон (ринг)', closed: true });
    o.poly(circle(xm, yc, R * 0.62, 30), z, op, { role: 'Медальон (ринг)', closed: true });
    for (let i = 0; i < 8; i++) {
      const a = i / 8 * 2 * Math.PI;
      o.poly(spiral(xm + Math.cos(a) * R * 0.81, yc + Math.sin(a) * R * 0.81, R * 0.17, a + Math.PI, 0.8, 1, 0.6, 12), z, op, { role });
    }
    o.disc([xm, yc, z], R * 0.38, 8); o.ball([xm, yc, z + 6], R * 0.12);
    o.extra('rosette'); o.welds += 12;
    return { x0: xm - R, x1: xm + R, y0: yc - R, y1: yc + R };
  }
  if (kind === 'lyre') {
    // two tall S-scrolls back to back
    const Hh = size || Math.min(H * 0.62, 760), R = Math.min(Hh / 4, W * 0.17, 95), k = Hh / (4 * R);
    const left = stretchY(sScroll(xm - R - 3, yc, R), yc, k);
    o.poly(left, z, op, { role: 'S-орнамент' });
    o.poly(mirrorX(left, xm), z, op, { role: 'S-орнамент' });
    for (const y of [yc - Hh * 0.04, yc + Hh * 0.04]) o.ball([xm, y, z], 11);
    o.extra('collar', 2); o.welds += 6;
    return { x0: xm - 2 * R - 12, x1: xm + 2 * R + 12, y0: yc - Hh / 2 - 6, y1: yc + Hh / 2 + 6 };
  }
  if (kind === 'fourC') {
    // four C-scrolls back to back, clamped to each other and to the bar behind (photo 846)
    const T = TRACED.fourC, k = (size || 218) / 218;
    bend(o, T.strokes, (x, y) => [xm + x * k, yc + y * k], z, op, 'C-орнамент', ALL4);
    for (const [x, y, hw, hh] of T.ties) for (const s of [-1, 1]) o.clamp(xm + s * x * k, yc + s * y * k, z, hw, hh);
    o.welds += 10;
    return null;
  }
  if (kind === 'butterfly') {
    // (photo 993) big spirals running through a rosette, a loop above and below, two C-scrolls at each end; size: overall width.
    // The bars stop short of it (T.cuts).
    const T = TRACED.butterfly, k = (size || T.w) / T.w, at = (x, y) => [xm + x * k, yc + y * k];
    bend(o, [...T.turn, T.hook], at, z, op, 'Волута', ALL4);
    bend(o, [wholeOf(T.loop)], at, z, op, 'Халка', [[1, 1], [1, -1]]);
    bend(o, T.side, at, z, op, 'C-орнамент', LR);
    for (const [x, y, hw, hh] of T.ties) for (const [mx, my] of ALL4) o.clamp(...at(x * mx, y * my), z, hw, hh);
    for (const [x, h] of T.cuts) box0.holes.push({ x0: xm + x * k - 45, x1: xm + x * k + 45, y0: yc - h * k, y1: yc + h * k });
    o.disc([xm, yc, z + 5], 34, 8); o.ball([xm, yc, z + 11], 10);
    o.extra('rosette'); o.welds += 24;
    return null;
  }
  if (kind === 'strap') {
    // (photo 955) a tall scroll strapped to the middle bar and its two neighbours; size: overall height
    const T = TRACED.strap, k = (size || T.h) / T.h, at = (x, y) => [xm + x * k, yc + y * k];
    bend(o, T.strokes, at, z, op, 'C-орнамент', ALL4);
    for (const [x, y, hw, hh] of T.ties) for (const [mx, my] of ALL4) if ((x || mx > 0) && (y || my > 0)) o.clamp(...at(x * mx, y * my), z, hw, hh);
    o.welds += 14;
    return null;
  }
  if (kind === 'wicket') {
    // (photo 1014) the inside of the arched wicket gate: two sweeping rails with rings between them, S-bars with a cast leaf, turned
    // half round about the middle; placed over the whole leaf (box0), in mm of the traced leaf
    const T = TRACED.wicket, k = W / 940, at = (x, y) => [xm + (x - 500) * k, y], half = (x, y) => at(1000 - x, 1746 - y);
    for (const m of [at, half]) {
      bend(o, T.both, m, z, op, 'Волута'); bend(o, [T.stem], m, z, op, 'Стебло');
      for (const [x, y, l, a] of T.leaves) o.leaf(...m(x, y), z + 3, l, a + (m === half ? Math.PI : 0));
      for (const [x, y] of T.collars) { const i0 = o.items.length, [cx, cy] = m(x, y); o.ball([cx, cy, z], 13, 'ornament', 21); o.disc([cx, cy, z], 17, 7, 'ornament', { n: [0, 1, 0] }); o.mark(i0, 'collar', 'knuckle'); o.extra('collar'); }
    }
    for (const [x, y] of T.rings.at) o.poly(circle(...at(x, y), T.rings.r - o.sec(op).w / 2), z, op, { role: 'Ринг', closed: true });
    o.welds += 60;
    return null;
  }
  if (kind === 'flower') {
    // (photo 964) traced from the photo: the left half of the scrollwork (mirrored), x from the axis and y above the bottom of
    // the field, in mm. The field also gets two thin uprights up to the crown, a straight bar under the crown with the ring
    // standing on it, a lower bar with short bars under it, and a shield-shaped "pineapple" with a criss-cross and rosettes.
    const b = centerOrn.box, lo = b.free.lo, X = x => xm + x, Y = y => lo + y, UP = 426, TOPB = 1096, LOWB = 208;
    for (const sg of [-1, 1]) o.bar([X(sg * UP), lo - 20, z], [X(sg * UP), b.free.hi(X(sg * UP)) + 10, z], op, { layer: 'infill', role: 'Вертикала' });
    for (const yy of [TOPB, LOWB]) o.bar([b.xa, Y(yy), z], [b.xb, Y(yy), z], op, { layer: 'infill', role: 'Хоризонтала' });
    for (const x of [-226, -80, 80, 226]) o.bar([X(x), lo - 20, z], [X(x), Y(LOWB), z], op, { layer: 'infill', role: 'Къс прът' });
    for (const x of [-226, 226]) o.bar([X(x), Y(TOPB), z], [X(x), b.free.hi(X(x)) + 10, z], op, { layer: 'infill', role: 'Къс прът' });
    o.poly(circle(X(0), Y(1170), 61), z, op, { role: 'Ринг', closed: true });
    const Q = y => Y(208 + (y - 187) * 0.943);   // between the two cross bars
    bend(o, TRACED.shield, (x, y) => [X(x), Q(y)], z, op, 'Волута', LR);
    for (const sg of [-1, 1]) o.clamp(X(sg * 128), Q(411), z, 14, 9, 8);
    // the criss-cross: flat bars that fan out from the point, thirteen roses on their crossings
    for (const s of [[[113, 800], [95, 729], [76, 661], [43, 597], [0, 534], [-61, 467]], [[51, 778], [31, 725], [0, 655], [-44, 597], [-109, 538]], [[-4, 778], [-34, 725], [-78, 661], [-141, 604]], [[-61, 778], [-96, 729], [-155, 679]]])
      for (const sg of [-1, 1]) o.poly(s.map(([x, y]) => [X(sg * x), Q(y)]), z, 'fl20x4', { role: 'Шишарка', face: true });
    for (const [x, y] of [[0, 778], [56, 778], [33, 727], [95, 729], [0, 658], [77, 661], [43, 597], [0, 534]]) for (const sg of x ? [-1, 1] : [1]) { o.disc([X(sg * x), Q(y), z + 5], 20, 6, 'accent'); o.extra('rosette'); }
    o.welds += 32;
    o.welds += 60;
    return { x0: b.xa - 5, x1: b.xb + 5, y0: lo - 30, y1: b.free.hi(xm) + 40 };
  }
  // ---- ornaments of the bed boards (they use the whole board: box = { xa, xb, free: { lo, hi(x) } }) ----
  const box = centerOrn.box, inf = p.infillProfile;
  const along = (f, a, b, n = 28) => Array.from({ length: n + 1 }, (_, i) => { const x = lerp(a, b, i / n); return [x, f(x)]; });
  if (kind === 'scrollpanel' && box) {
    // (photo 1467) the whole panel: a pointed loop under the top rail, two tall open ovals on the lower rail whose ends curl in like
    // a 3, and from each oval an S-curve out to a curl by the leg, high and low
    const T = TRACED.board, lo = box.free.lo, kx = (box.xb - box.xa) / 2 / T.w, ky = (box.free.hi(xm) - lo) / T.h;
    for (const [role, s] of T.strokes) bend(o, [s], (x, y) => [xm + x * kx, lo + y * ky], z, inf, role, LR);
    o.clamp(xm, lo + T.h * ky - 14, z, 15, 12, 11);
    o.welds += 16;
    return null;
  }
  if (kind === 'swags' && box) {
    // The swags headboard (photo 1481), traced from the photo in mm for a 160 cm bed (x from the middle, y from the floor; left half,
    // mirrored): a deep U from collar to collar under the shoulders, and two shallow swags from the same collars that cross in the
    // middle and rise on the other side into a loop under the top rail.
    const k = (box.xb - box.xa + 30) / 1651, X = ([x, y]) => [xm + x * k, y];
    const U = [[-762, 1036], [-750, 1024], [-720, 991], [-690, 952], [-660, 913], [-630, 873], [-600, 832], [-570, 792], [-540, 756], [-510, 720],
      [-480, 688], [-450, 659], [-420, 633], [-390, 610], [-360, 591], [-330, 570], [-300, 552], [-270, 537], [-240, 524], [-210, 512], [-180, 500],
      [-150, 490], [-120, 484], [-90, 479], [-60, 476], [-30, 473], [0, 472]];
    o.poly(catmull([...U, ...U.slice(0, -1).reverse().map(([x, y]) => [-x, y])]).map(X), z, inf, { role: 'Голям гирлянд' });
    const S = [[-770, 1029], [-740, 1004], [-710, 977], [-680, 955], [-640, 925], [-600, 906], [-550, 883], [-500, 866], [-450, 851], [-400, 843],
      [-350, 835], [-300, 828], [-250, 830], [-200, 833], [-150, 842], [-120, 851], [-90, 863], [-60, 877], [-40, 887], [-20, 906], [0, 918],
      [44, 960], [59, 982], [70, 1004], [78, 1027], [85, 1043], [89, 1060], [92, 1082], [93, 1104], [91, 1126], [85, 1145], [72, 1160], [48, 1168], [20, 1170]];
    for (const sg of [-1, 1]) o.poly(catmull(S).map(([x, y]) => X([sg * x, y])), z, inf, { role: 'Гирлянд с халка' });
    // the collars binding the swags to the shoulders
    for (const sg of [-1, 1]) { const [cx, cy] = X([sg * 772, 1036]); o.plate([cx - 16, cy - 16, z - 16], [cx + 16, cy + 16, z + 16], 'ornament'); o.extra('collar'); }
    o.welds += 8;
    return null;
  }
  if (kind === 'tulipset' && box) {
    // The tulip headboard (photo 1524), traced from the photo in mm for a 160 cm bed (x from the middle, y from the floor; left half,
    // mirrored). From the stem the outer bars become the band rail out to the legs, the inner ones rise and roll over into big
    // spirals under the top rail; small S-scrolls sit on the band rail with their tails up to the top rail; three bars each side.
    const op = orn(o, p), inf = p.infillProfile, fp = p.frameProfile, k = (box.xb - box.xa + 30) / 1651, lo = box.free.lo;
    const C = [[-804, 1154], [-774, 1144], [-740, 1137], [-706, 1131], [-671, 1128], [-637, 1128], [-603, 1127], [-568, 1129], [-534, 1133], [-499, 1139],
      [-464, 1148], [-429, 1157], [-394, 1166], [-359, 1173], [-323, 1182], [-288, 1186], [-252, 1188], [-217, 1185], [-188, 1180], [-166, 1170],
      [-135, 1155], [-114, 1140], [-94, 1125], [-80, 1110], [-65, 1095], [-46, 1066], [-29, 1036], [-17, 1002], [-7, 978], [0, 960]];
    const I = [[0, 975], [-5, 1021], [-10, 1051], [-12, 1080], [-15, 1124], [-19, 1153], [-29, 1182], [-32, 1197], [-36, 1211], [-41, 1226], [-46, 1241],
      [-51, 1255], [-61, 1270], [-68, 1285], [-78, 1299], [-92, 1314], [-106, 1328], [-135, 1343], [-169, 1356], [-202, 1361], [-233, 1351], [-257, 1335],
      [-269, 1308], [-271, 1284], [-271, 1258], [-269, 1243], [-264, 1229], [-257, 1214], [-240, 1197], [-217, 1187], [-193, 1194], [-181, 1209],
      [-174, 1225], [-174, 1242], [-183, 1254], [-200, 1259], [-212, 1252], [-214, 1240], [-205, 1233]];
    const S = [[-229, 1346], [-250, 1330], [-276, 1316], [-295, 1301], [-309, 1287], [-321, 1273], [-335, 1259], [-347, 1244], [-354, 1230], [-363, 1216],
      [-373, 1202], [-385, 1188], [-403, 1173], [-424, 1164], [-448, 1167], [-466, 1174], [-478, 1189], [-483, 1203], [-485, 1220], [-480, 1234],
      [-466, 1246], [-450, 1248], [-436, 1238], [-434, 1224], [-441, 1212], [-452, 1215], [-457, 1224]];
    const at = sg => ([x, y]) => [xm - sg * x * k, y];
    const Cs = catmull(C);
    const cAt = x => { for (let i = 1; i < Cs.length; i++) if (x <= Cs[i][0]) { const [x0, y0] = Cs[i - 1], [x1, y1] = Cs[i]; return y0 + (y1 - y0) * (x - x0) / (x1 - x0 || 1); } return Cs[Cs.length - 1][1]; };
    o.bar([xm, lo, z], [xm, 975, z], fp, { role: 'Стъбло' });
    for (const sg of [-1, 1]) {
      o.poly(Cs.map(at(sg)), z, fp, { role: 'Горен пояс (лале)' });
      o.poly(catmull(I).map(at(sg)), z, op, { role: 'Лале със спирала' });
      o.poly(catmull(S).map(at(sg)), z, op, { role: 'S-волута' });
      for (const x of [-621, -420, -219]) { const [bx] = at(sg)([x, 0]); o.bar([bx, lo, z], [bx, cAt(x) - 6, z], inf, { role: 'Прът' }); }
    }
    o.welds += 26;
    return null;
  }
  if (kind === 'knotset' && box) {
    // The shop's woven headboard (photo 1499), measured from the photo with the camera's position worked out. Points are mm:
    // x from the middle, y from the floor (358 = the centre of the rail under the ornament, 810 = half the space between the legs).
    // The Blender model of the same bed uses the same measurements.
    const op = orn(o, p), s = (box.xb - box.xa) / 2 / 810, y0 = box.free.lo - o.sec(p.frameProfile).w / 2;
    // Catmull-Rom curve through the given points
    const smooth = P => P.flatMap((_, i) => i === P.length - 1 ? [P[i]] : Array.from({ length: 6 }, (_, t6) => {
      const t = t6 / 6, p0 = P[Math.max(0, i - 1)], p1 = P[i], p2 = P[i + 1], p3 = P[Math.min(P.length - 1, i + 2)];
      const f = j => 0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t * t * t);
      return [f(0), f(1)];
    }));
    const at = sg => ([x, y]) => [xm - sg * x * s, y0 + (y - 358) * s];
    // one bar per side: from the leg the wave dips and rises, crosses its twin at the top of the middle lens, runs down the
    // far side of the lens, crosses back at its foot and sweeps out and up into the big scroll of its own side
    const bar = [[-857, 861], [-822, 824], [-801, 807], [-772, 787], [-738, 771], [-707, 762], [-663, 754], [-630, 752], [-583, 754],
      [-517, 768], [-428, 802], [-365, 833], [-270, 889], [-225, 910], [-179, 921], [-124, 921], [-104, 918], [-82, 911],
      [-41, 894], [-17, 880], [35, 833], [53, 806], [68, 777], [80, 736], [84, 691], [79, 649], [65, 607], [38, 561], [6, 526],
      [-19, 506], [-59, 485], [-95, 473], [-144, 466], [-208, 477], [-241, 488], [-274, 506], [-301, 528], [-330, 559], [-392, 632],
      [-425, 662], [-451, 677], [-476, 688], [-503, 695], [-535, 699], [-573, 697], [-607, 691], [-650, 678], [-680, 664],
      [-708, 644], [-729, 622], [-747, 595], [-758, 567], [-762, 540], [-762, 512], [-756, 483], [-745, 458], [-729, 432],
      [-710, 412], [-686, 394], [-659, 382], [-621, 371], [-598, 372], [-579, 376], [-553, 386], [-534, 398], [-518, 413],
      [-506, 430], [-495, 458], [-495, 485], [-505, 513], [-523, 537], [-540, 548], [-561, 555], [-583, 555], [-605, 549],
      [-619, 538], [-628, 521], [-629, 508], [-624, 489], [-617, 479], [-607, 471], [-593, 467], [-581, 468], [-570, 475],
      [-563, 482], [-561, 489], [-562, 502], [-566, 511], [-571, 516], [-591, 518], [-597, 514], [-601, 508], [-603, 498],
      [-601, 491], [-595, 488], [-586, 491], [-583, 498], [-587, 503]];
    // the pointed oval: apex under the lily, round foot on the rail (half outline: offset from the middle, y)
    const half = [[4, 1002], [12, 992], [32, 952], [103, 864], [120, 837], [134, 810], [151, 768], [162, 732], [168, 693], [170, 650],
      [167, 598], [160, 556], [148, 515], [123, 455], [103, 429], [79, 407], [25, 375], [13, 371], [1, 370]];
    const side = sg => smooth(half.map(([d, y]) => [-d, y])).map(at(sg));
    o.poly([...side(-1), ...side(1).reverse().slice(1)], z, op, { role: 'Плетеница', closed: true });
    for (const sg of [-1, 1]) {
      o.poly(smooth(bar).map(at(sg)), z, op, { role: 'Вълна и голяма волута' });
      // cast rosette between the wave and the top of the scroll: a centre and eight petals
      const [rx, ry] = at(sg)([-577, 726]);
      o.disc([rx, ry, z + 4], 16, 6);
      for (let i = 0; i < 8; i++) o.ball([rx + 17 * Math.cos(i * Math.PI / 4), ry + 17 * Math.sin(i * Math.PI / 4), z + 4], 7);
      o.ball([rx, ry, z + 10], 6); o.extra('rosette');
    }
    // the small cast lily between the apex and the top rail
    const [lx, ly] = at(1)([0, 1004]), lh = 60 * s;
    o.ball([lx, ly + 6, z], 8);
    o.cone([lx, ly + 10, z], 9, lh - 10);
    for (const sg of [-1, 1]) o.poly(smooth([[lx, ly + 14], [lx + sg * 16, ly + 30], [lx + sg * 27, ly + 26], [lx + sg * 24, ly + 13], [lx + sg * 15, ly + 14]]), z, op, { role: 'Лилия' });
    o.extra('lily');
    o.welds += 20;
    return null;
  }
  if (kind === 'knot') {
    // two tall loops woven through each other, a ball on top
    const s = size || Math.min(W * 0.3, H * 0.9), rx = s * 0.2, ry = s / 2;
    for (const sg of [-1, 1]) o.poly(circle(0, 0, 1, 36).map(([a, b]) => [xm + sg * rx * 0.55 + a * rx, yc + b * ry]), z, inf, { role: 'Плетеница', closed: true });
    o.ball([xm, yc + ry + 12, z], 13);
    o.welds += 6;
    return { x0: xm - rx * 1.6, x1: xm + rx * 1.6, y0: yc - ry - 5, y1: yc + ry + 5 };
  }
  if (kind === 'fan' && box) {
    // curved bars fanning out from one point on the lower rail up to the top rail
    const n = size ? 5 : 7, spanX = size ? size / 2 : W * 0.34, y0 = box.free.lo, x0 = xm;
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1) * 2 - 1, xe = xm + t * spanX, ye = box.free.hi(xe);
      const pts = Array.from({ length: 21 }, (_, k) => { const u = k / 20; return [lerp(x0, xe, Math.sin(u * Math.PI / 2) ** 1.6), lerp(y0, ye, u)]; });
      o.poly(pts, z, inf, { role: 'Ветрило' });
    }
    for (const sg of [-1, 1]) o.poly(spiral(xm + sg * spanX * 1.25, box.free.hi(xm + sg * spanX * 1.25) - 70, 55, sg > 0 ? Math.PI * 0.2 : Math.PI * 0.8, 1.1, sg > 0 ? 1 : -1, 0.7, 20), z, orn(o, p), { role: 'C-орнамент' });
    o.ball([x0, y0 + 10, z], 16);
    o.welds += 2 * n + 4;
    return { x0: xm - spanX - 30, x1: xm + spanX + 30, y0: y0 - 5, y1: 1e6 };
  }
  if (kind === 'heart') {
    // a pair of C-scrolls meeting at the bottom
    const s = size || Math.min(W * 0.2, H * 0.6), lobe = heartLobe(xm, yc - s / 2, s * 0.9, s);
    o.poly(lobe, z, orn(o, p), { role: 'C-орнамент' }); o.poly(mirrorX(lobe, xm), z, orn(o, p), { role: 'C-орнамент' });
    o.welds += 3;
    return { x0: xm - s / 2, x1: xm + s / 2, y0: yc - s / 2 - 5, y1: yc + s / 2 + 5 };
  }
  if (kind === 'loop') {
    const s = size || 120;
    o.poly(circle(0, 0, 1, 26).map(([a, b]) => [xm + a * s * 0.36, yc + b * s / 2]), z, inf, { role: 'Халка', closed: true });
    o.welds += 2;
    return { x0: xm - s * 0.4, x1: xm + s * 0.4, y0: yc - s / 2 - 4, y1: yc + s / 2 + 4 };
  }
  return null;
}

/** One vertical bar from y0 to y1: left out where an ornament is, twisted, with collars and a curl at the foot. */
function vbar(o, p, x, y0, y1, z, box, role = 'Пълнеж') {
  const inf = p.infillProfile, D = p.deco || {}, iw = o.sec(inf).w;
  if (box.barFrom) y0 = Math.max(y0, box.barFrom);
  if (box.barTo) y1 = Math.min(y1, box.barTo(x));
  // deco.barDrop: the bars stop that far above the bottom rail and end in a cast drop
  if (D.barDrop && box.free) { y0 = Math.max(y0, box.ya + D.barDrop); o.ball([x, y0 - iw, z], iw * 0.9, 'ornament', iw * 1.3); o.extra('collar'); }
  if (D.drop && !D.feet) y0 -= D.drop;   // bars run on below the bottom rail (down to the wall top)
  if (D.feet?.omega) {
    // the bar stands clear of the rail, inside a scroll shaped like an omega (photo 993)
    bend(o, [TRACED.omega.half], (dx, dy) => [x + dx, y0 - dy], z, orn(o, p), 'Къдрица', LR);
    y0 -= TRACED.omega.end; o.welds += 3;
  } else if (D.feet) {
    // a curl at the foot (feet.pair: one each side, feet.r: radius); with feet.drop the bars hang that far below the bottom rail and end in a loop
    const drop = D.feet.drop || 0, r = D.feet.r || (drop ? iw * 2.6 : iw * 1.9);
    y0 -= drop;
    const c = spiral(x - r, y0 + r, r, 0, drop ? 1.25 : 0.9, -1, 0.55, 18);
    o.poly(c, z, orn(o, p), { role: 'Къдрица' });
    if (D.feet.pair) o.poly(mirrorX(c, x), z, orn(o, p), { role: 'Къдрица' });   // feet.pair: curls to both sides
    y0 += r;
  }
  let segs = [[y0, y1]];
  for (const hl of box.holes || []) if (x > hl.x0 && x < hl.x1)
    segs = segs.flatMap(([a, b]) => [[a, Math.min(b, hl.y0)], [Math.max(a, hl.y1), b]]).filter(([a, b]) => b - a > 5);
  for (const [a, b] of segs) o.cut(inf, b - a, role, '90/90', false);
  const tw = D.twist && box.free ? [box.free.lo + 70, box.free.hi(x) - 70] : null;
  for (const [a, b] of segs) {
    const t0 = tw ? Math.max(a, tw[0]) : 0, t1 = tw ? Math.min(b, tw[1]) : 0;
    if (tw && t1 - t0 > 150) {
      if (t0 > a) o.bar([x, a, z], [x, t0, z], inf, { cut: false });
      const n = Math.max(1, Math.round((t1 - t0) / 130));
      for (let i = 0; i < n; i++) o.bar([x, t0 + (t1 - t0) * i / n, z], [x, t0 + (t1 - t0) * (i + 1) / n, z], inf, { cut: false, twist: true });
      if (b > t1) o.bar([x, t1, z], [x, b, z], inf, { cut: false });
    } else o.bar([x, a, z], [x, b, z], inf, { cut: false });
  }
  if (D.twist) o.extra('twist');
  if (D.collars && box.free && !box.skipCollar) {
    // 'mid', true (near both ends), or fractions of the free height, e.g. [0.42, 0.58]; { f, r, ry } is a cast spindle r wide, ry tall (mm)
    // { arc: true } counts f from the curved middle rail (deco.midArc) instead of the bottom; { knuckle: true } adds a ring round the spindle's waist
    const cs = Array.isArray(D.collars) ? D.collars.map(c => typeof c === 'number' ? { f: c } : c)
      : D.collars === 'mid' ? [{ f: 0.5 }] : [{ y: box.free.lo + 40 }, { y: box.free.hi(x) - 40 }];
    for (const c of cs) {
      const lo = c.arc && D.midArc ? midArcFn(box, D.midArc)(x) : box.free.lo;
      const y = c.y ?? lerp(lo, box.free.hi(x), c.f);
      if (!segs.some(([a, b]) => y > a && y < b)) continue;
      const r = c.r || iw * 0.95;
      const i0 = o.items.length;
      o.ball([x, y, z], r, 'ornament', c.ry);
      if (c.knuckle) o.disc([x, y, z], r * 1.3, 7, 'ornament', { n: [0, 1, 0] });
      o.mark(i0, 'collar', c.knuckle ? 'knuckle' : 'plain');
      o.extra('collar');
    }
  }
}

/** Spear, lily or plain end on a bar ending at yt. */
function tip(o, p, x, yt, z) {
  const iw = o.sec(p.infillProfile).w, t = (p.deco || {}).tips;
  if (t === 'plain') { o.plate([x - iw / 2 - 1, yt, z - iw / 2 - 1], [x + iw / 2 + 1, yt + 3, z + iw / 2 + 1], 'infill'); return; }
  o.extra('spear');
  const i0 = o.items.length;
  if ((p.deco || {}).tipCollar) { o.ball([x, yt - 45, z], iw * 1.05); o.ball([x, yt - 75, z], iw * 0.8); o.extra('collar'); o.mark(i0, 'collar', 'plain'); }
  if (t === 'lily') {
    o.cone([x, yt, z], iw * 1.3, 110);
    for (const s of [-1, 1]) o.poly([[x, yt + 18], [x + s * iw * 1.6, yt + 42], [x + s * iw * 2.4, yt + 26], [x + s * iw * 1.9, yt + 8]], z, orn(o, p), { role: 'Лилия' });
    o.ball([x, yt - 6, z], iw * 0.9);
    o.extra('lily'); o.mark(i0, 'tip', 'lily');
  } else spearHead(o, x, yt, z, iw * 1.5, (p.deco || {}).tipLen || 90, t === 'leaf');   // deco.tipLen: a shorter (or longer) spear head
}

/** A spear head L mm long on a bar ending at yt: a pyramid, or (leaf) a forged leaf swelling out of the bar and tapering to a point. */
function spearHead(o, x, yt, z, r, L, leaf) {
  const i0 = o.items.length;
  if (!leaf) o.cone([x, yt, z], r, L);
  else {
    o.ball([x, yt + L * 0.3, z], r * 0.8, 'infill', L * 0.3);
    o.cone([x, yt + L * 0.3, z], r * 0.8, L * 0.7);
  }
  o.mark(i0, 'tip', leaf ? 'leaf' : 'spear');
}

/** Bands (second rail + ornament per gap), pickets, sloping bands and small gap ornaments; `pos` are the bar centres. */
function bands(o, p, box, z, pos) {
  const D = p.deco || {}, inf = p.infillProfile, iw = o.sec(inf).w, op = orn(o, p), ow = o.sec(op).w;
  // band rails: a plain extra rail is a 30×20 tube the bars pass through; ornament bands sit between bars of the infill size
  const railAt = (f, prof = inf, role = 'Междинна рамка') => {
    if (box.curved) o.poly(sample(f, box.xa, box.xb), z, prof, { layer: 'frame', role });
    else o.bar([box.xa, f(box.xa), z], [box.xb, f(box.xa), z], prof, { layer: 'frame', role });
    o.welds += 2 + pos.length;
  };
  // gaps between the bars (edge to edge)
  const edges = [box.xa, ...pos.flatMap(x => [x - iw / 2, x + iw / 2]), box.xb];
  const gaps = [];
  for (let i = 0; i < edges.length; i += 2) if (edges[i + 1] - edges[i] > 30) gaps.push([edges[i], edges[i + 1]]);
  const inHole = (x, y) => (box.holes || []).some(h => x > h.x0 && x < h.x1 && y > h.y0 && y < h.y1);
  let below = 0, above = 0;
  for (const b of D.bands || []) {
    const h = b.h || 140;
    let lo, hi;
    const rp = b.profile || (b.kind === 'rail' ? 'r30x20' : inf);
    if (b.pos === 'top') {
      // b.hEnds: the band is that tall where the (arched) top rail is lowest and h where it is highest
      const off = above, ys = box.curved && b.hEnds != null ? Array.from({ length: 17 }, (_, i) => box.rail(lerp(box.xa, box.xb, i / 16))) : null;
      const r0 = ys ? Math.min(...ys) : 0, r1 = ys ? Math.max(...ys) : 0, hx = ys && r1 - r0 > 1 ? x => b.hEnds + (h - b.hEnds) * (box.rail(x) - r0) / (r1 - r0) : () => h;
      hi = x => box.rail(x) - off; lo = x => box.rail(x) - off - hx(x); above += h; railAt(lo, rp);
    }
    else if (b.pos === 'bottom') { const off = below; lo = () => box.ya + off; hi = () => box.ya + off + h; below += h; railAt(hi, rp); }
    else { lo = () => box.ya + b.pos; hi = () => box.ya + b.pos + h; railAt(lo, rp); if (b.kind !== 'rail') railAt(hi); }
    if (b.kind === 'rail' && !b.hang && !b.hangC) continue;
    if (b.kind === 'longS') {
      // one long S per panel: a spiral beside each pair of uprights (or each upright, or post) joined by a diagonal falling to the right
      // (with deco.pairGap only the left upright of each pair runs up through the band)
      const T = TRACED.longS, A = [box.xa - iw / 2, ...(D.pairGap ? pos.filter((_, i) => i % 2 === 0) : pos), box.xb + iw / 2], rw = o.sec(rp).w;
      for (let k = 0; k < A.length - 1; k++) {
        const a = A[k], c = A[k + 1], y0 = lo(a) + rw / 2 + ow / 2 - 1, hh = hi(a) - ow / 2 + 1 - y0;
        bend(o, [T.stroke], (x, y) => [a + iw / 2 + ow / 2 + (x - 9) / (T.w - 25) * (c - a - iw - ow), y0 + (y + 3) / (T.h + 3) * hh], z, op, 'S-орнамент');
        o.welds += 4;
      }
      continue;
    }
    if (b.kind === 'cpairs') {
      // pairs of C-scrolls (a ring with two eyes at the foot) standing on the band's rail, over the bars nearest
      // to b.n evenly spaced points of the whole run (default: one per ~1.3 m), b.w wide
      const RL = box.runL || box.xb - box.xa, n = b.n || Math.max(1, Math.round(RL / 1300));
      for (let i = 1; i <= n && pos.length; i++) {
        const t = i * RL / (n + 1);
        if (t < box.xa || t > box.xb) continue;
        const x = pos.reduce((a, q) => Math.abs(q - t) < Math.abs(a - t) ? q : a, pos[0]);
        const y0 = lo(x) + o.sec(rp).w / 2, hh = hi(x) - y0, w = b.w || hh * 2.2, dx = w * 0.22, r0 = Math.hypot(dx, hh * 0.58);
        const half = spiral(x - dx, y0 + hh * 0.42, r0, Math.atan2(hh * 0.58, dx), 0.95, 1, 0.7, 22);
        for (const q of [half, mirrorX(half, x)]) o.poly(q, z, op, { role: 'C-орнамент' });
        o.welds += 3;
      }
      continue;
    }
    if (b.kind === 'vine') {
      // a running vine across the whole bay (photo 1073): big C-scrolls with a ring, tendrils and cast leaves, every second one upside down
      const T = TRACED.vine, y0 = lo(box.xa), hh = hi(box.xa) - iw / 2 - y0, yc = y0 + hh / 2, n = 2 * Math.max(1, Math.round((box.xb - box.xa) / T.w / 2)), u = (box.xb - box.xa) / n, kx = u / T.w, ky = hh / T.h;
      for (let k = 0; k < n; k++) {
        const s = k % 2 ? 1 : -1, xc = box.xa + u * (k + 0.5), at = (x, y) => [xc + s * x * kx, yc + s * y * ky];
        bend(o, T.strokes, at, z, op, 'Волута');
        o.poly(circle(...at(T.ring[0], T.ring[1]), T.ring[2] * ky), z, op, { role: 'Ринг', closed: true });
        for (const [x, y, l, a] of T.leaves) o.leaf(...at(x, y), z + 4, l * ky, a + (s < 0 ? Math.PI : 0));
        o.welds += 8;
      }
      continue;
    }
    if (b.kind === 'drops') {
      // every second bar (from b.phase) ends in a cast drop above the bottom rail with a curl each side (photo 1014)
      const T = TRACED.wicket;
      pos.forEach((x, j) => {
        if (j % 2 !== (b.phase ?? 0)) return;
        const y0 = lo(x) - 90;
        bend(o, [T.foot], (dx, y) => [x + dx * 0.92, y0 + y], z, op, 'Къдрица', LR);
        o.ball([x, y0 + 124, z], iw * 0.8, 'ornament', 17); o.extra('collar'); o.welds += 2;
      });
      continue;
    }
    if (b.kind === 'cbars') {
      // a C-bar in every gap between the bars, clamped to them, its back to the outer rail (photo 846)
      const T = TRACED.hang, up = b.pos === 'top', rw = o.sec(rp).w, half = wholeOf(T.half.slice().reverse());
      for (let j = 0; j < pos.length - 1; j++) {
        const xm = (pos[j] + pos[j + 1]) / 2, k = (pos[j + 1] - pos[j] - iw - ow) / (T.w - 14);
        bend(o, [half], (x, y) => { const q = xm + x * k, y0 = lo(q) + (up ? rw / 2 : 0), y1 = hi(q) - (up ? 0 : rw / 2), v = 6 - y * (y1 - y0 - 14) / 70; return [q, up ? y1 - v : y0 + v]; }, z, op, 'C-орнамент');
        o.welds += 2;
      }
      for (const x of pos) { const y0 = lo(x) + (up ? rw / 2 : 0), y1 = hi(x) - (up ? 0 : rw / 2), v = 6 - T.tie * (y1 - y0 - 14) / 70; o.clamp(x, up ? y1 - v : y0 + v, z, iw / 2 + ow + 1, 7, iw / 2 + 3); }
      continue;
    }
    // b.hangC: C-bars hanging under the band's rail from bar to bar; 'tie': clamped to the bars
    if (b.hangC) {
      const T = TRACED.hang, xs = [box.xa - iw / 2, ...pos, box.xb + iw / 2], rw = o.sec(rp).w, un = x => (b.pos === 'top' ? lo(x) : hi(x)) - rw / 2;
      for (let j = 0; j < xs.length - 1; j++) {
        const xm = (xs[j] + xs[j + 1]) / 2, k = (xs[j + 1] - xs[j] - iw - ow) / (T.w - 14), ky = Math.min(1.15, k);
        bend(o, [wholeOf(T.half.slice().reverse())], (x, y) => [xm + x * k, un(xm + x * k) - ow / 2 + 2 + y * ky], z, op, 'C-орнамент');
        o.welds += 3;
      }
      if (b.hangC === 'tie') for (const x of pos) o.clamp(x, un(x) + T.tie, z, iw / 2 + ow + 2, 7, iw / 2 + 3);
      continue;
    }
    if (b.kind === 'lyres') {
      // C-bars from bar to bar, clamped high on every other bar (b.phase) with the ends curling out, and low on the bars between (photos 940, 1106)
      const T = TRACED.lyre, xs = [box.xa - iw / 2, ...pos, box.xb + iw / 2], ph = b.phase ?? 0, rw = o.sec(rp).w;
      const at = (x, v) => { const y0 = lo(x) + (b.pos === 'bottom' ? 0 : rw / 2), y1 = hi(x) - (b.pos === 'bottom' ? rw / 2 : 0); return y0 + ow / 2 - 2 + v / T.h * (y1 - y0 - ow + 4); };
      const span = (a, c) => { const k = (c - a) / T.w; bend(o, [T.stroke], (x, v) => { const q = a + x * k; return [q, at(q, v)]; }, z, op, 'C-орнамент'); o.welds += 3; };   // from the bar clamped high to the one clamped low
      const mid = D.midPost ? [(box.xa + box.xb) / 2, (o.sec(D.midPost).w - iw) / 2] : null;
      for (let j = -1; j < pos.length; j++) {
        const high = Math.abs(j) % 2 === ph, l = xs[j + 1], r = xs[j + 2];
        if (mid && l < mid[0] && r > mid[0]) {   // a heavier post stands in this gap: half a pattern each side of it
          const m0 = mid[0] - mid[1], m1 = mid[0] + mid[1]; high ? span(l, m0) : span(m0, l); high ? span(m1, r) : span(r, m1);
        } else high ? span(l, r) : span(r, l);
      }
      pos.forEach((x, j) => o.clamp(x, at(x, j % 2 === ph ? T.hi : T.lo), z, iw / 2 + ow + 2, 7, iw / 2 + 3));
      continue;
    }
    if (b.kind === 'split') {
      // every other bar stops in the band and splits into two arms that curl beside the next bar (photo 955); upside down in a bottom band
      const T = TRACED.split, xs = [box.xa - iw / 2, ...pos, box.xb + iw / 2], up = b.pos === 'top', rw = o.sec(rp).w;
      const at = (x, v) => { const y0 = lo(x) + (up ? rw / 2 : 0), y1 = hi(x) - (up ? 0 : rw / 2), u = up ? v : 1 - v; return y0 + ow / 2 - 2 + u * (y1 - y0 - ow + 4); };
      for (let j = -1; j < pos.length; j++) {
        const stop = Math.abs(j) % 2 === 0, a = xs[stop ? j + 1 : j + 2], c = xs[stop ? j + 2 : j + 1], s = Math.sign(c - a), f = a + s * ow / 2, w = Math.abs(c - a) - iw / 2 - ow;
        bend(o, [T.stroke], (u, v) => { const q = f + s * u * w; return [q, at(q, v)]; }, z, op, 'C-орнамент');
        o.welds += 3;
      }
      pos.forEach((x, j) => o.clamp(x, at(x, j % 2 ? T.tie : 0.41), z, iw / 2 + (j % 2 ? ow : ow * 0.4) + 2, 8, iw / 2 + 3));
      continue;
    }
    const kept = b.every ? pos.filter((_, j) => j % b.every === (b.phase ?? 1)) : null, ke = kept && [box.xa, ...kept.flatMap(x => [x - iw / 2, x + iw / 2]), box.xb];
    (kept ? Array.from({ length: ke.length / 2 }, (_, i) => [ke[2 * i], ke[2 * i + 1]]) : gaps).forEach(([g0, g1], j) => {
      const xm = (g0 + g1) / 2, cw = g1 - g0, y0 = lo(xm) + iw / 2, y1 = hi(xm) - iw / 2, hh = y1 - y0, yc = (y0 + y1) / 2;
      if (inHole(xm, yc) || hh < 40 || cw < 40 || b.kind === 'rail') return;
      if (b.kind === 'rings') {
        o.poly(circle(xm, yc, Math.min(cw, hh) / 2 - ow / 2), z, op, { role: 'Ринг', closed: true });
      } else if (b.kind === 'squares') {
        // b.per squares side by side in each gap; b.rect: rectangles filling the band height and their share of the gap
        const per = b.per || 1, cwi = cw / per, m = b.margin ?? (b.links ? 22 : b.tight ? 6 : 16);   // margin: clearance to the bars / rails
        for (let q = 0; q < per; q++) {
          const xq = g0 + cwi * (q + 0.5), sy = (b.rect ? hh : Math.min(cwi, hh)) / 2 - m, sx = b.rect ? cwi / 2 - m * 1.6 : sy;
          const box4 = (ax, ay) => [[xq - ax, yc - ay], [xq + ax, yc - ay], [xq + ax, yc + ay], [xq - ax, yc + ay]];
          o.poly(box4(sx, sy), z, op, { role: 'Квадрат', closed: true });
          if (b.inner) o.poly(box4(Math.max(sx * 0.55, sx - sy * 0.45), sy * 0.55), z, op, { role: 'Квадрат', closed: true });
          if (b.links === 'h') for (const sg of [-1, 1]) {
            o.bar([xq + sg * sx, yc, z], [xq + sg * cwi / 2, yc, z], op, { layer: 'ornament', role: 'Връзка' });
            if (b.knobs) o.ball([xq + sg * cwi / 2, yc, z], 10);
          }
          if (b.links === 'v') for (const sg of [-1, 1]) o.bar([xq, yc + sg * sy, z], [xq, sg < 0 ? y0 : y1, z], op, { layer: 'ornament', role: 'Връзка' });
        }
        if (b.knobs) o.extra('collar', per + 1);
      } else if (b.kind === 'cscroll') {
        o.poly(spiral(xm, yc, Math.min(cw, hh) / 2 - ow / 2, -Math.PI / 2, 0.92, j % 2 ? 1 : -1, 0.7, 22), z, op, { role: 'C-орнамент' });
      } else if (b.kind === 'gscroll') {
        if (cw < p.gap * 0.7) return;   // no scroll in the half gaps at the stiles
        // a round spiral filling the gap: an outer ring curling inwards into a G (sized to clear a wide band rail)
        const rw = o.sec(rp).w, R = Math.min(cw, hh - (rw - iw) / 2) / 2 - ow / 2;
        o.poly(Array.from({ length: 57 }, (_, i) => { const s = i / 56, a = -Math.PI / 2 - s * 4.5 * Math.PI, r = R * (1 - 0.86 * Math.max(0, (s - 0.36) / 0.64) ** 0.9); return [xm + r * Math.cos(a), yc + (rw - iw) / 4 + r * Math.sin(a)]; }), z, op, { role: 'Волута' });
      } else if (b.kind === 'hearts' || b.kind === 'hearts-down') {
        // a pair of C-scrolls rising from the middle of the gap (or hanging from the upper rail)
        const lobe = heartLobe(xm, y0, cw * 0.98, hh);
        for (let pts of [lobe, mirrorX(lobe, xm)]) {
          if (b.kind === 'hearts-down') pts = mirrorY(pts, yc);
          o.poly(pts, z, op, { role: 'C-орнамент' });
        }
      }
      o.welds += 2;
    });
    // b.ties: a small wrapped collar (cast knot) on each bar in the middle of the band

    if (b.ties) for (const x of pos) { o.ball([x, (lo(x) + hi(x)) / 2, z], iw * 0.8, 'ornament', iw * 1.4); o.extra('collar'); }
    // b.hang: a pair of curls hanging under the band's rail at each bar (true: the size of a foot curl, or the radius in mm); on a bottom band they hang inside it
    // 'omega': the bars stop short of the rail inside an omega-shaped scroll (photo 993)
    if (b.hang === 'omega') for (const x of pos) {
      const yb = lo(x) - o.sec(rp).w / 2; bend(o, [TRACED.omega.half], (dx, dy) => [x + dx, yb + dy], z, op, 'Къдрица', LR); o.welds += 3;
    } else if (b.hang) for (const x of pos) {
      const r = b.hang === true ? iw * 1.9 : b.hang, yb = (b.pos === 'top' ? lo(x) : hi(x)) - o.sec(rp).w / 2, c = spiral(x - r, yb - r, r, 0, 0.9, 1, 0.55, 18);
      o.poly(c, z, op, { role: 'Къдрица' }); o.poly(mirrorX(c, x), z, op, { role: 'Къдрица' }); o.welds += 2;
    }
  }
  // pickets: short spear-tipped bars in every gap, standing on the bottom rail (or on top of a bottom band); h is counted from the bottom rail
  if (D.pickets) {
    const pk = D.pickets, arc = D.midArc ? midArcFn(box, D.midArc) : null, p0 = box.free?.lo ?? box.ya;
    gaps.forEach(([g0, g1]) => {
      const xm = (g0 + g1) / 2, yt = (arc ? arc(xm) : box.ya) + (pk.h || 120);
      if (g1 - g0 < 60 || inHole(xm, yt - 30)) return;
      // twisted like the long bars (deco.twist), with a plain end at the foot and under the tip
      const t0 = p0 + 60, t1 = yt - 40;
      if (D.twist && t1 - t0 > 150) {
        o.cut(inf, yt - p0, 'Къс прът', '90/90', false);
        o.bar([xm, p0, z], [xm, t0, z], inf, { cut: false });
        const n = Math.max(1, Math.round((t1 - t0) / 130));
        for (let i = 0; i < n; i++) o.bar([xm, t0 + (t1 - t0) * i / n, z], [xm, t0 + (t1 - t0) * (i + 1) / n, z], inf, { cut: false, twist: true });
        o.bar([xm, t1, z], [xm, yt, z], inf, { cut: false });
        o.extra('twist');
      } else o.bar([xm, p0, z], [xm, yt, z], inf, { role: 'Къс прът' });
      o.welds += 2;
      tip(o, { ...p, deco: { ...D, tips: pk.tips || D.tips } }, xm, yt, z);
    });
  }
  if (D.midArc) {
    // sag > 0 dips in the middle, sag < 0 rises (an arch following the top rail); its own profile, else the top / bottom rails'
    const f = midArcFn(box, D.midArc);
    o.poly(sample(f, box.xa, box.xb), z, D.midArc.profile || p.railProfile || p.frameProfile, { layer: 'frame', role: 'Междинна рамка (дъга)' });
    o.welds += 2 + pos.length;
  }

  if (D.gapOrn === 'diamond') gaps.forEach(([g0, g1], j) => {
    if (j % 2) return;
    const xm = (g0 + g1) / 2, cw = g1 - g0, yc = (box.free.lo + box.free.hi(xm)) / 2, hh = Math.min(260, (box.free.hi(xm) - box.free.lo) * 0.4);
    lens(o, p, xm, yc, cw / 2 - ow, hh, z);
  });
  if (D.gapOrn === 'bardiamond') pos.forEach((x, j) => {
    if (j % 2) return;
    // the bar splits into a double diamond pinched by a clamp at the waist, with a pair of curls each side of the waist (photo 1215)
    const { yc, hh, hw } = barDia(box, x, D), T = TRACED.diamond, kx = hw / 65, ky = hh / 2 / T.half;
    for (const s of T.strokes) for (const [mx, my] of ALL4) {
      const i = s.findIndex(([, y]) => y === 101), at = ([u, v]) => [x + u * mx * kx, yc + v * my * ky];   // the diamond keeps its sharp outer corner
      o.poly((i > 0 ? [...catmull(s.slice(0, i + 1), 4), ...catmull(s.slice(i), 4).slice(1)] : catmull(s, 4)).map(at), z, op, { role: 'C-орнамент' });
    }
    for (const y of [yc - hh / 2, yc + hh / 2]) { const i0 = o.items.length; o.ball([x, y, z], iw * 0.85); o.mark(i0, 'collar', 'plain'); o.extra('collar'); }
    o.clamp(x, yc, z, ow + 6, 9, ow / 2 + 4);
    o.welds += 8;
  });
  // small heart scrolls hanging under the handrail every few gaps
  if (D.railCurls) gaps.forEach(([g0, g1], j) => {
    if (j % D.railCurls !== Math.floor(D.railCurls / 2)) return;
    const xm = (g0 + g1) / 2, yt = box.rail(xm), cw = g1 - g0, lobe = heartLobe(xm, yt - 85, cw * 0.8, 85);
    for (const pts of [lobe, mirrorX(lobe, xm)]) o.poly(mirrorY(pts, yt - 42), z, op, { role: 'C-орнамент' });
    o.welds += 3;
  });
}

/** Height, half width and centre of the double diamond around a bar (deco.gapOrnH / gapOrnW / gapOrnY). */
const barDia = (box, x, D) => ({ yc: lerp(box.free.lo, box.free.hi(x), D.gapOrnY ?? 0.5), hh: D.gapOrnH || 360, hw: (D.gapOrnW || 114) / 2 });

/** The tall scroll panel between two uprights (photo 1154), fitted between x0, x1 (the uprights' faces) and the rails lo, hi. */
function tallComp(o, x0, x1, lo, hi, z, op) {
  const T = TRACED.tall, w = o.sec(op).w, kx = (x1 - x0 - w) / 345, ky = (hi - lo - w + 3) / 764;
  bend(o, T.strokes, (x, y) => [x0 + w / 2 + (x - 10) * kx, lo + w / 2 - 1.5 + (y + 7) * ky], z, op, 'Волута');
}

/** Lens of two C-bars with small curls at both ends and collars (used between or around bars). */
function lens(o, p, xm, yc, half, hh, z) {
  const op = orn(o, p);
  for (const s of [-1, 1]) {
    o.poly(Array.from({ length: 17 }, (_, i) => { const u = i / 16; return [xm + s * half * Math.sin(Math.PI * u), yc - hh / 2 + hh * u]; }), z, op, { role: 'C-орнамент' });
    o.poly(spiral(xm + s * half * 0.36, yc - hh / 2 - 22, 18, s > 0 ? Math.PI : 0, 0.8, s > 0 ? -1 : 1, 0.6, 10), z, op, { role: 'C-орнамент' });
    o.poly(spiral(xm + s * half * 0.36, yc + hh / 2 + 22, 18, s > 0 ? Math.PI : 0, 0.8, s > 0 ? 1 : -1, 0.6, 10), z, op, { role: 'C-орнамент' });
  }
  o.ball([xm, yc - hh / 2, z], 9); o.ball([xm, yc + hh / 2, z], 9);
  o.welds += 6; o.extra('collar', 2);
}

/** Fills one bay (between rails / posts) with the chosen pattern. */
function infill(o, p, box, z) {
  const { xa, xb, ya, yb } = box;
  prep(o, p, box, z);
  const D = p.deco || {};
  const top = box.top || (() => yb);
  const inf = p.infillProfile, iw = o.sec(inf).w, gap = p.gap, h = yb - ya;
  const op = orn(o, p), ow = o.sec(op).w;
  const fLo = box.free.lo, fHi = x => box.free.hi(x);
  const role = 'Пълнеж';
  let pos = [];
  switch (p.pattern) {
    case 'vbars': case 'spears': case 'rings': case 'scrolls': case 'arch': case 'invarch': {
      let s = D.xs ? { pos: D.xs.map(f => lerp(xa, xb, f)), clear: gap } : spread(xa, xb, iw, gap, p.endGap);   // deco.xs: where the bars stand (0 = left stile, 1 = right)
      const clear = s.clear;
      pos = s.pos;
      if (D.midPost) {
        // a heavier upright in the middle of the panel, the bars spaced on each side of it
        const xm = (xa + xb) / 2, mw = o.sec(D.midPost).w, l = spread(xa, xm - mw / 2, iw, gap), r = spread(xm + mw / 2, xb, iw, gap);
        pos = [...l.pos, ...r.pos];
        // the post ends in a spear standing above the bars (postSpear), else a cap and a ball
        const pTop = top(xm) + (D.postSpear ? 40 : 10);
        o.bar([xm, ya - 20 - (D.drop || 0), z], [xm, pTop, z], D.midPost, { layer: 'posts', role: 'Средна стойка' });
        if (D.postSpear) o.cone([xm, pTop, z], mw * 0.75, 90);
        else { o.plate([xm - mw / 2 - 3, pTop, z - mw / 2 - 3], [xm + mw / 2 + 3, pTop + 6, z + mw / 2 + 3], 'posts'); o.ball([xm, pTop + 6 + mw * 0.5, z], mw * 0.55); }
        o.extra('cap');
        o.welds += 3;
      }
      // the double diamonds on every 2nd bar: the bar is left out inside them
      // a bottom band with b.every: only every n-th bar runs through it (the others stop on its upper rail); b.phase: which ones run
      { let off = 0; for (const b of D.bands || []) if (b.pos === 'bottom') { const hb = b.h || 140; if (b.every) pos.forEach((x, j) => { if (j % b.every !== (b.phase ?? 1)) box.holes.push({ x0: x - 1, x1: x + 1, y0: box.ya + off - 40, y1: box.ya + off + hb }); }); off += hb; } }
      // bars that end inside a band: split bars, cast drops, bars standing clear of the rail inside an omega
      { let off = 0, up = 0; for (const b of D.bands || []) { const hb = b.h || 140, bot = b.pos === 'bottom', hole = (x, y0, y1) => box.holes.push({ x0: x - 1, x1: x + 1, y0, y1 });
        if (b.kind === 'split') pos.forEach((x, j) => { if (j % 2) return; const y = bot ? ya + off : box.rail(x) - up - hb; bot ? hole(x, y - 60, y + hb * (1 - TRACED.split.stop)) : hole(x, y + hb * TRACED.split.stop, y + hb + 60); });
        if (b.kind === 'drops') pos.forEach((x, j) => { if (j % 2 === (b.phase ?? 0)) hole(x, ya + off - 60, ya + off + 40); });
        if (b.hang === 'omega') { const rw = o.sec(b.profile || inf).w; pos.forEach(x => { const y = box.rail(x) - up - hb - rw / 2; hole(x, y + TRACED.omega.end, y); }); }
        if (bot) off += hb; else if (b.pos === 'top') up += hb; } }
      if (D.gapOrn === 'bardiamond') pos.forEach((x, j) => { if (j % 2) return; const g = barDia(box, x, D); box.holes.push({ x0: x - 1, x1: x + 1, y0: g.yc - g.hh / 2, y1: g.yc + g.hh / 2 }); });
      for (const x of pos) {
        const yt = top(x);
        vbar(o, p, x, ya, yt, z, box, role);
        o.welds += p.pattern === 'spears' ? 3 : 2;
        if (p.pattern === 'spears') tip(o, p, x, yt, z);
      }
      if (p.pattern === 'rings' && p.ornamentProfile) {
        const r = clear / 2 - ow / 2, yc = ya + h * 0.82;
        if (r > 15) for (let j = 0; j < pos.length - 1; j++) {
          o.poly(circle((pos[j] + pos[j + 1]) / 2, yc, r), z, op, { role: 'Ринг', closed: true });
          o.welds += 2;
        }
      }
      if (p.pattern === 'scrolls' && p.ornamentProfile) {
        const R = clear / 2 - ow / 2, yc = ya + Math.max(2 * R + 30, h * 0.24);
        if (R > 15 && 4 * R + 60 < h) for (let j = 0; j < pos.length - 1; j++) {
          o.poly(sScroll((pos[j] + pos[j + 1]) / 2, yc, R), z, op, { role: 'S-орнамент' });
          o.welds += 2;
        }
      }
      break;
    }
    case 'waves': {
      // bent bars: straight at both ends, one S-bend in the middle (flat bars show their wide face)
      const face = o.P[inf]?.kind === 'flat', bw = face ? o.sec(inf).d : iw;
      const s = spread(xa, xb, bw, gap), A = D.waveA ?? Math.min(s.clear * 0.42, 60);   // deco.waveA: the bend's amplitude (mm)
      pos = s.pos;
      pos.forEach((x, j) => {
        const yt = top(x), H = yt - ya;
        if (D.belly) {   // bellied: straight at both ends, bulging out of the railing by D.belly mm a little above the middle (photo 1163)
          const u = Array.from({ length: 33 }, (_, i) => i / 32);
          o.poly(u.map(v => [x, ya + H * v]), z, inf, { layer: 'infill', role: 'Пълнеж огънат', face, out: u.map(v => { const t = (v - 0.06) / 0.88; return t <= 0 || t >= 1 ? 0 : D.belly * Math.sin(Math.PI * t ** 1.15) ** 2; }) });
          o.welds += 2; return;
        }
        // S-bend, or with deco.bow a single bow, every second bar bowed the other way
        const pts = Array.from({ length: 33 }, (_, i) => {
          const u = i / 32, w = u < 0.12 || u > 0.88 ? 0 : Math.sin(Math.PI * (u - 0.12) / 0.76);
          return [x + (D.bow ? (j % 2 ? -1 : 1) * A * 0.8 * w : A * w * Math.sin(2 * Math.PI * (D.waveN || 1) * (u - 0.12) / 0.76) * 0.9), ya + H * u];   // deco.waveN: periods along the bar
        });
        o.poly(pts, z, inf, { layer: 'infill', role: 'Пълнеж огънат', face });
        o.welds += 2;
      });
      break;
    }
    case 'tallscrolls': {
      // a few uprights, a tall S-scroll in every gap (mirrored every second one)
      if (D.pairGap) {
        // uprights in pairs D.pairGap clear apart (the right one of each pair collared, the gap left empty);
        // every wide panel (about `gap` wide) holds a tall S with a C-scroll curling under it
        const g = D.pairGap, w = xb - xa, n = Math.max(1, Math.round((w + g + 2 * iw) / (gap + g + 2 * iw))), Wp = (w - (n - 1) * (g + 2 * iw)) / n;
        pos = [];
        for (let k = 0; k < n; k++) {
          const x0 = xa + k * (Wp + g + 2 * iw), x1 = x0 + Wp;
          if (k < n - 1) pos.push(x1 + iw / 2, x1 + iw * 1.5 + g);
          tallComp(o, x0, x1, fLo, fHi((x0 + x1) / 2) - iw / 2, z, op);
          o.welds += 9;
        }
        pos.forEach((x, i) => { box.skipCollar = i % 2 === 0; vbar(o, p, x, ya, i % 2 ? fHi(x) : top(x), z, box, role); box.skipCollar = false; o.welds += 2; });
        break;
      }
      const s = spread(xa, xb, iw, gap);
      pos = s.pos;
      for (const x of pos) { vbar(o, p, x, ya, top(x), z, box, role); o.welds += 2; }
      const edges = [xa, ...pos, xb];
      for (let j = 0; j < edges.length - 1; j++) {
        const x0 = edges[j] + (j ? iw / 2 : 0), x1 = edges[j + 1] - (j < edges.length - 2 ? iw / 2 : 0), xm = (x0 + x1) / 2;
        const lo = fLo + 10, hi = fHi(xm) - 10, yc = (lo + hi) / 2, R = Math.min((x1 - x0) / 2 - ow, (hi - lo) / 4.2);
        if (R < 20) continue;
        let pts = stretchY(sScroll(xm, yc, R), yc, ((hi - lo) * 0.96) / (4 * R));
        if (j % 2) pts = mirrorX(pts, xm);
        o.poly(pts, z, op, { role: 'S-орнамент' });
        o.welds += 4;
      }
      break;
    }
    case 'xcross': case 'compass': {
      // square-ish fields between uprights: an X with a rosette (xcross) or a diamond with a spear-tipped cross (compass)
      const lo = fLo, hi = fHi((xa + xb) / 2), fh = hi - lo, n = D.fields || Math.max(1, Math.round((xb - xa) / (fh * (p.pattern === 'compass' ? 0.9 : 1.15))));   // deco.fields: fields per bay
      const xs = Array.from({ length: n + 1 }, (_, i) => xa + (xb - xa) * i / n);
      pos = xs.slice(1, -1);
      for (const x of pos) { vbar(o, p, x, ya, top(x), z, box, role); o.welds += 2; }
      for (let i = 0; i < n; i++) {
        const a = xs[i] + (i ? iw / 2 : 0), b = xs[i + 1] - (i < n - 1 ? iw / 2 : 0), xm = (a + b) / 2, yc = (lo + hi) / 2, w = b - a;
        if (p.pattern === 'xcross') {
          o.bar([a, lo, z], [b, hi, z], inf, { role: 'Диагонал' }); o.bar([a, hi, z], [b, lo, z], inf, { role: 'Диагонал' });
          if (D.xbar) { o.bar([xm, lo, z], [xm, hi, z], inf, { role: 'Пълнеж' }); o.welds += 2; }
          o.poly(circle(xm, yc, 42), z, op, { role: 'Ринг', closed: true });
          o.disc([xm, yc, z], 28, 8); o.extra('rosette');
          o.welds += 6;
        } else {
          // (photo 1189) two bars side by side in each direction: the outer ones straight, the inner ones run on into curls at the frame
          const T = TRACED.compass, kx = (w - iw) / T.w, ky = (fh - iw) / T.h, at = (x, y) => [xm + x * kx, yc + y * ky];
          bend(o, [T.curl], at, z, inf, 'Ромб с волути', ALL4);
          for (const [mx, my] of ALL4) o.bar([...at(T.bar[0][0] * mx, T.bar[0][1] * my), z], [...at(T.bar[1][0] * mx, T.bar[1][1] * my), z], inf, { role: 'Ромб', angles: '45/45' });
          // cross: both bars end in lance tips; a large cast rosette in the middle
          const cv = T.cross[1] * ky - 34, chz = T.cross[0] * kx - 34;
          o.bar([xm, yc - cv, z], [xm, yc + cv, z], inf, { role: 'Кръст' }); o.bar([xm - chz, yc, z], [xm + chz, yc, z], inf, { role: 'Кръст' });
          for (const s of [-1, 1]) {
            o.poly([[xm, yc + s * cv], [xm - iw * 1.3, yc + s * (cv - 26)], [xm, yc + s * (cv + 34)], [xm + iw * 1.3, yc + s * (cv - 26)]], z, op, { role: 'Копие', closed: true });
            o.poly([[xm + s * chz, yc], [xm + s * (chz - 26), yc - iw * 1.3], [xm + s * (chz + 34), yc], [xm + s * (chz - 26), yc + iw * 1.3]], z, op, { role: 'Копие', closed: true });
          }
          o.disc([xm, yc, z + 4], 56, 10); o.ball([xm, yc, z + 12], 16); o.extra('rosette'); o.extra('spear', 4);
          for (let k = 0; k < 14; k++) { const an = k / 14 * 2 * Math.PI; o.ball([xm + Math.cos(an) * 46, yc + Math.sin(an) * 46, z + 8], 11); }
          o.welds += 24;
        }
      }
      break;
    }
    case 'lattice': {
      const lo = fLo, hl = h - (lo - ya) - (yb - fHi((xa + xb) / 2)), s = (iw + gap) * Math.SQRT2, A = [], B = [];
      for (let c = xa - hl + s / 2; c < xb; c += s) {
        const t0 = Math.max(0, xa - c), t1 = Math.min(hl, xb - c);
        if (t1 - t0 > 30) A.push([[c + t0, lo + t0], [c + t1, lo + t1]]);
      }
      for (let c = xa + s / 2; c < xb + hl; c += s) {
        const t0 = Math.max(0, c - xb), t1 = Math.min(hl, c - xa);
        if (t1 - t0 > 30) B.push([[c - t0, lo + t0], [c - t1, lo + t1]]);
      }
      for (const [a, b] of [...A, ...B]) { o.bar([a[0], a[1], z], [b[0], b[1], z], inf, { role, angles: '45/45' }); o.welds += 2; }
      // welded crossings (with a ring if the design has them)
      for (const [a1, b1] of A) for (const [a2, b2] of B) {
        const u1 = a1[0] - a1[1], v2 = a2[0] + a2[1];
        const x = (u1 + v2) / 2, y = (v2 - u1) / 2;
        if (x > Math.min(a1[0], b1[0]) && x < Math.max(a1[0], b1[0]) && x > Math.min(a2[0], b2[0]) && x < Math.max(a2[0], b2[0]) && y > lo && y < lo + hl) {
          o.welds++;
          if (D.crossRings) { o.poly(circle(x, y, D.crossRings), z, op, { role: 'Ринг', closed: true }); o.disc([x, y, z], D.crossRings * 0.45, 6); o.extra('rosette'); o.welds += 4; }
        }
      }
      pos = spread(xa, xb, iw, gap * 2.2).pos;
      break;
    }
    case 'grid': {
      const xs = spread(xa, xb, iw, gap).pos, ys = spread(fLo, fHi(xa), iw, gap).pos;
      pos = xs;
      for (const x of xs) { o.bar([x, ya, z], [x, yb, z], inf, { role }); o.welds += 2; }
      for (const y of ys) { o.bar([xa, y, z], [xb, y, z], inf, { role: 'Пълнеж хоризонтален' }); o.welds += 2; }
      o.welds += xs.length * ys.length;
      break;
    }
    case 'hslats': {
      const sp = p.slatProfile || inf, sw = o.sec(sp).w;
      for (const y of spread(ya, yb, sw, gap).pos) { o.bar([xa, y, z], [xb, y, z], sp, { role: 'Ламела' }); o.welds += 2; }
      return;
    }
    case 'sheet': {
      const t = p.sheetT || 2;
      o.plate([xa, ya, z - t / 2], [xb, yb, z + t / 2], 'infill');
      o.sheet(xb - xa, yb - ya, t, 'Плътен пълнеж');
      o.welds += Math.ceil(2 * ((xb - xa) + (yb - ya)) / 200);
      return;
    }
  }
  bands(o, p, box, z, ['xcross', 'compass'].includes(p.pattern) && !p.deco?.fields ? spread(xa, xb, iw, gap * 1.4).pos : pos);   // with deco.fields the bands follow the field dividers
}

function fence(o, p, tc) {
  const L = p.length, H = p.height, frame = p.frameProfile;
  // p.railProfile: the top and bottom rails (e.g. a wide flat band) when they differ from the uprights
  const fw = o.sec(frame).w, rail = p.railProfile || frame, rw = o.sec(rail).w;
  const wallH = p.base === 'posts' ? 0 : Math.max(0, p.wallHeight || 0);
  const y0 = wallH + p.bottomGap, y1 = wallH + H;
  const shape = p.top || (['arch', 'invarch'].includes(p.pattern) ? p.pattern : 'flat');
  const fill = ['arch', 'invarch'].includes(p.pattern) ? 'vbars' : p.pattern;
  const spear = fill === 'spears', tr = p.deco?.tipRise ?? 60;
  const tl = p.deco?.tipLen || 90;   // spear head length
  const yT = spear ? y1 - tr - tl - rw / 2 : y1 - rw / 2;
  const yB = y0 + rw / 2;
  const rise = xw => Math.min(p.archRise || 250, xw * 0.25);
  const bays = [];

  // p.bay: distance between pillars / posts (else the shop's standard);  p.ends: [left, right] pillar at the ends (a gate may stand there)
  const ends = p.ends || [1, 1], wt = p.wallThick || 250;
  if (wallH > 0) {
    o.envBox('wall', [p.base === 'pillars' ? 0 : -60, 0, -wt / 2], [p.base === 'pillars' ? L : L + 60, wallH, wt / 2]);
    if (p.site?.coping) o.envBox('coping', [p.base === 'pillars' ? 0 : -90, wallH, -wt / 2 - 35], [p.base === 'pillars' ? L : L + 90, wallH + 55, wt / 2 + 35]);
  }

  if (p.base === 'pillars') {
    const pw = p.pillarSize, n = Math.max(1, Math.round((L - pw) / (p.bay || tc.pillarSpacing)));
    const xs = Array.from({ length: n + 1 }, (_, i) => pw / 2 + i * (L - pw) / n);
    const ph = y1 + (p.pillarRise ?? 100), ch = p.capH ?? 60;
    xs.forEach((x, i) => {
      if ((i === 0 && !ends[0]) || (i === n && !ends[1])) return;
      o.envBox('pillar', [x - pw / 2, 0, -pw / 2], [x + pw / 2, ph, pw / 2]);
      if (ch > 0) o.envBox('cap', [x - pw / 2 - 30, ph, -pw / 2 - 30], [x + pw / 2 + 30, ph + ch, pw / 2 + 30]);
    });
    for (let i = 0; i < n; i++) {
      const xa = xs[i] + pw / 2 + 15, xb = xs[i + 1] - pw / 2 - 15;
      bays.push({ xa, xb, closed: true });
      if (p.panel) { o.extra('anchor', 4); continue; }   // a traced panel's own rails run into the pillars
      o.extra('bracket', 4); o.extra('anchor', 4);
      // L-brackets holding the panel to the pillars
      const yE = ['arch', 'bell'].includes(shape) ? yT - rise(xb - xa) : yT;   // an arch is lowest at the pillars
      for (const x of [xa - 15, xb + 15]) for (const y of [yB + 120, yE - 120]) o.plate([x - 15, y - 25, -20], [x + 15, y + 25, 20], 'posts');
    }
  } else {
    const pw = o.sec(p.postProfile).w, n = p.postXs ? p.postXs.length - 1 : Math.max(1, Math.round((L - pw) / (p.bay || tc.postSpacing)));
    // p.postXs: the posts' own positions along the run (a copy of a real fence); else evenly spaced
    const xs = p.postXs ? p.postXs.map(x => Math.min(L - pw / 2, Math.max(pw / 2, x))) : Array.from({ length: n + 1 }, (_, i) => pw / 2 + i * (L - pw) / n);
    const bottom = p.base === 'posts' ? -600 : wallH, topY = y1 + (p.deco?.postRise ?? 30);
    for (const [i, x] of xs.entries()) {
      if ((i === 0 && !ends[0]) || (i === n && !ends[1])) {
        // no post at this end: the panel is held to a pillar (or the next part) by two brackets
        for (const y of [wallH + 150, y1 - 120]) o.plate([x - 15, y - 25, -20], [x + 15, y + 25, 20], 'posts');
        o.extra('bracket', 2); continue;
      }
      o.bar([x, bottom, 0], [x, topY, 0], p.postProfile, { layer: 'posts', role: 'Колона' });
      if (p.deco?.postSpear) o.cone([x, topY, 0], pw * 0.75, 110);   // the post ends in a spear
      else if (p.deco?.postDome) { const i0 = o.items.length; o.plate([x - pw / 2 - 3, topY, -pw / 2 - 3], [x + pw / 2 + 3, topY + 6, pw / 2 + 3], 'posts'); o.ball([x, topY + 6, 0], pw * 0.475, 'posts', pw * 0.3); o.mark(i0, 'finial', 'dome'); }
      else { o.plate([x - pw / 2 - 2, topY, -pw / 2 - 2], [x + pw / 2 + 2, topY + 4, pw / 2 + 2], 'posts'); if (p.deco?.postBalls) o.ball([x, topY + pw * 0.55, 0], pw * 0.6); }
      o.extra('cap'); o.welds++;
      if (p.base === 'posts') o.footings++;
      else { o.plate([x - 70, wallH, -70], [x + 70, wallH + 8, 70], 'posts'); o.extra('basePlate'); o.extra('anchor', 4); o.welds++; }
    }
    for (let i = 0; i < n; i++) bays.push({ xa: xs[i] + pw / 2, xb: xs[i + 1] - pw / 2, closed: false });
  }

  for (const { xa, xb, closed } of bays) {
    if (p.panel) { drawPanel(o, p, p.panel, (xa + xb) / 2, yB, 0); continue; }
    const ang = closed ? '45/45' : '90/90';
    o.bar([xa, yB, 0], [xb, yB, 0], rail, { layer: 'frame', role: 'Долна рамка', angles: ang });
    let topF = null, yEnd = yT;
    if (shape !== 'flat') {
      const r = rise(xb - xa);
      topF = shape === 'arch' ? arcFn(xa, xb, yT - r, yT) : shape === 'bell' ? bellFn(xa, xb, yT - r, yT) : arcFn(xa, xb, yT, yT - r);
      yEnd = topF(xa);
      o.poly(sample(topF, xa, xb), 0, rail, { layer: 'frame', role: 'Горна рамка (дъга)' });
    } else {
      o.bar([xa, yT, 0], [xb, yT, 0], rail, { layer: 'frame', role: 'Горна рамка', angles: ang });
    }
    o.welds += 4;
    let ia = xa, ib = xb;
    if (closed) {
      // the end uprights run down with the bars (deco.drop) and may end in spears above the bars (deco.postSpear)
      const Dc = p.deco || {}, uB = yB - rw / 2 - (Dc.drop || 0);
      for (const ux of [xa + fw / 2, xb - fw / 2]) {
        const uT = Dc.postSpear && spear ? (topF ? topF(ux) : yT) + rw / 2 + tr + (Dc.upRise ?? 40) : yEnd + rw / 2;   // upRise: how much higher than the bars
        o.bar([ux, uB, 0], [ux, uT, 0], frame, { layer: 'frame', role: 'Странична рамка', angles: '45/45' });
        if (Dc.postSpear && spear) { spearHead(o, ux, uT, 0, fw * 0.75, tl, Dc.tips === 'leaf'); o.extra('spear'); }
      }
      ia += fw; ib -= fw;
    }
    // rivets: small balls along the bottom rail; { r, step } with r over 10 makes cast rosettes
    const rv = p.deco?.rivets, rr = rv?.r || 7, rs = rv?.step || 110;
    if (rv) for (let x = xa + rs / 2 + 5; x < xb - 30; x += rs) { if (rr > 10) { o.disc([x, yB, o.sec(rail).d / 2 + 2], rr, 4); o.ball([x, yB, o.sec(rail).d / 2 + 4], rr * 0.4); o.extra('rosette'); } else o.ball([x, yB, fw / 2], rr); }
    infill(o, { ...p, pattern: fill }, {
      xa: ia, xb: ib, ya: yB + rw / 2, yb: yT - rw / 2, curved: !!topF,
      rail: topF ? x => topF(x) - rw / 2 : () => yT - rw / 2,
      top: spear ? (topF ? x => topF(x) + rw / 2 + tr : () => y1 - tl) : topF ? x => topF(x) - rw / 2 : null,
    }, 0);
    if (p.overlay) drawPanel(o, p, p.overlay, (xa + xb) / 2, y0, o.sec(p.infillProfile).d / 2 + 7);
  }
}

function railing(o, p, tc) {
  const L = p.length, H = p.height, slabT = p.slabThickness || 180;
  const ps = o.sec(p.postProfile), hs = o.sec(p.handrailProfile, 'flat'), fs = o.sec(p.frameProfile);
  const side = p.mounting === 'side';
  const dep = Math.max(1600, (p.returns || 0) + 200);   // the wall stands behind the returns
  o.envBox('slab', [-400, -slabT, -dep], [L + 400, 0, 0]);
  o.envBox('facade', [-400, -3000, -dep - 200], [L + 400, 2900, -dep]);
  const z = side ? ps.d / 2 + 12 : -Math.max(ps.d / 2 + 50, 70);
  const n = Math.max(1, Math.round((L - ps.w) / (p.bay || tc.postSpacing)));
  const xs = Array.from({ length: n + 1 }, (_, i) => ps.w / 2 + i * (L - ps.w) / n);
  const yH = H - hs.w / 2, postTop = H - hs.w;
  const balls = p.deco?.postBalls, bp = p.deco?.basePlate || 60;
  if (p.panel) return railingPanels(o, p, z);
  for (const x of xs) {
    const bottom = side ? -slabT + 30 : 0, pt = balls ? H + 70 : postTop;
    o.bar([x, bottom, z], [x, pt, z], p.postProfile, { layer: 'posts', role: 'Колона' });
    if (balls) { o.ball([x, pt + ps.w * 0.55, z], ps.w * 0.7); o.plate([x - ps.w / 2 - 6, pt - 4, z - ps.d / 2 - 6], [x + ps.w / 2 + 6, pt + 4, z + ps.d / 2 + 6], 'posts'); }
    o.welds += 2;
    if (side) {
      o.plate([x - 50, -slabT + 20, z - ps.d / 2 - 10], [x + 50, -20, z - ps.d / 2 - 2], 'posts');
      o.extra('sidePlate'); o.extra('anchor', 2);
    } else {
      o.plate([x - bp, 0, z - bp], [x + bp, 10, z + bp], 'posts');
      if (bp > 60) o.plate([x - bp * 0.6, 10, z - bp * 0.6], [x + bp * 0.6, 40, z + bp * 0.6], 'posts');   // cast foot cover
      o.extra('basePlate'); o.extra('anchor', 4);
    }
  }
  o.bar([0, yH, z], [L, yH, z], p.handrailProfile, { layer: 'frame', role: 'Ръкохватка', orient: 'flat' });
  if (o.sec(p.handrailProfile).round) for (const x of [0, L]) o.ball([x, yH, z], hs.w * 0.62);
  o.extra('cap', 2);
  const yB = p.bottomGap + fs.w / 2;
  for (let i = 0; i < n; i++) {
    const xa = xs[i] + ps.w / 2, xb = xs[i + 1] - ps.w / 2;
    o.bar([xa, yB, z], [xb, yB, z], p.frameProfile, { layer: 'frame', role: 'Долна рамка' });
    o.welds += 2;
    infill(o, p, { xa, xb, ya: yB + fs.w / 2, yb: postTop, rail: () => postTop, runL: L }, z);
  }
}

/**
 * A run of traced panels (panels.js), p.panels of them side by side. p.pier: { w, h, d, round } — white piers or round columns between them
 * and at the ends; without piers the panels touch: on posts (panel.post), or run on between two end uprights (panel.ends);
 * panel.feet: short feet with cast covers under it, mm from its middle.
 */
function railingPanels(o, p, z) {
  const T = PANELS[p.panel], n = p.panels || 1, pier = p.pier, pw = pier ? pier.w : 0, ps = o.sec(p.postProfile), hs = o.sec(p.handrailProfile, 'flat');
  const x0 = pier ? pw : T.post ? ps.w / 2 : T.ends ? ps.w : 0, L = p.length, mid = i => x0 + T.w / 2 + i * (T.w + pw), H = p.height;
  const foot = (x, w, top) => {
    o.plate([x - w, 0, z - w], [x + w, 10, z + w], 'posts'); o.plate([x - w * 0.62, 10, z - w * 0.62], [x + w * 0.62, 38, z + w * 0.62], 'posts');   // the cast cover
    if (top) o.bar([x, 0, z], [x, top, z], p.postProfile, { layer: 'posts', role: 'Стъпка' });
    o.extra('basePlate'); o.extra('anchor', 4); o.welds += 2;
  };
  if (pier) for (let i = 0; i <= n; i++) {
    const c = pw / 2 + i * (T.w + pw), d = (pier.d || pw) / 2;
    o.envBox('pillar', [c - pw / 2, 0, z - d], [c + pw / 2, pier.h || 2700, z + d]); if (pier.round) o.env[o.env.length - 1].round = true;
  }
  const xs = T.post ? Array.from({ length: n + 1 }, (_, i) => x0 + i * T.w) : T.ends ? [ps.w / 2, ...Array.from({ length: n - 1 }, (_, i) => x0 + (i + 1) * T.w), L - ps.w / 2] : [];   // ends: uprights at both ends, a short foot at every joint
  const low = T.list.find(e => e.k === 'bar' && e.layer === 'frame').a[1];
  for (const [i, x] of xs.entries()) {
    if (T.ends && i && i < n) { foot(x, 46, low); continue; }
    const m = p.deco?.postTwist ? [120, H - hs.w - 60] : null, k = m ? Math.round((m[1] - m[0]) / 360) : 0;   // twisted square posts, plain at both ends
    if (m) {
      o.bar([x, 0, z], [x, m[0], z], p.postProfile, { layer: 'posts', cut: false });
      for (let i = 0; i < k; i++) o.bar([x, lerp(...m, i / k), z], [x, lerp(...m, (i + 1) / k), z], p.postProfile, { layer: 'posts', cut: false, twist: true });
      o.bar([x, m[1], z], [x, H - hs.w, z], p.postProfile, { layer: 'posts', cut: false }); o.cut(p.postProfile, H - hs.w, 'Колона', '90/90', false); o.extra('twist');
    } else o.bar([x, 0, z], [x, H - hs.w, z], p.postProfile, { layer: 'posts', role: 'Колона' });
    foot(x, p.deco?.basePlate || 60); o.welds++;
  }
  if (!T.list.some(e => e.prof === 'h')) { o.bar([0, H - hs.w / 2, z], [L, H - hs.w / 2, z], p.handrailProfile, { layer: 'frame', role: 'Ръкохватка', orient: 'flat' }); o.extra('cap', 2); }
  for (let i = 0; i < n; i++) {
    drawPanel(o, p, p.panel, mid(i), 0, z);
    for (const f of T.feet || []) foot(mid(i) + f, 46, low);
  }
}

/**
 * Swing gate in an opening of `length` mm between two masonry pillars, two steel posts or the walls of an opening.
 * One or two leaves (plus optional fixed side panels); the top can be flat, an arch / inverted arch across the whole
 * opening, or a "crown" (raised in the middle with S-shoulders). Optional solid lower panel (`panelHeight`).
 * `height` is the highest point of the leaves above the ground.
 */
function gate(o, p) {
  const L = p.length, H = p.height, frame = p.frameProfile, fw = o.sec(frame).w;
  const y0 = p.bottomGap || 60, yB = y0 + fw / 2;
  const shape = p.top || (['arch', 'invarch'].includes(p.pattern) ? p.pattern : 'flat');
  const fill = ['arch', 'invarch'].includes(p.pattern) ? 'vbars' : p.pattern;
  const spear = fill === 'spears', tr = p.deco?.tipRise ?? 60;   // bars pass through the top rail and end in spear / plain tips
  const D = p.deco || {}, S = D.sides || 0;
  const yT = spear ? H - tr - (p.deco?.tipLen || 90) - fw / 2 - (D.tipArch || 0) : H - fw / 2;
  // a single leaf may have a full round top (rise = half the width)
  const r = Math.min(p.archRise || 250, L * (p.leaves == 2 ? 0.25 : 0.5));
  const slide = p.leaves === 'slide', sides = p.pillarSides || [1, 1];
  const crown = x => {   // raised middle part with S-shoulders
    const c = (L - 2 * S) * 0.22, s = (L - 2 * S) * 0.12, d = Math.abs(x - L / 2);
    if (d <= c) return yT;
    if (d >= c + s) return yT - r;
    const u = (d - c) / s; return yT - r * (3 * u * u - 2 * u * u * u);
  };
  const topF = shape === 'arch' ? arcFn(S, L - S, yT - r, yT) : shape === 'bell' ? bellFn(S, L - S, yT - r, yT) : shape === 'invarch' ? arcFn(S, L - S, yT, yT - r) : shape === 'crown' ? crown : null;
  const yTop = x => topF ? topF(Math.min(L - S, Math.max(S, x))) : yT;
  const tipA = D.tipArch ? arcFn(S, L - S, 0, D.tipArch) : null;

  // what the gate hangs on
  if (p.base === 'posts') {
    const pw = o.sec(p.postProfile).w;
    for (const x of [-pw / 2 - 10, L + pw / 2 + 10]) {
      o.bar([x, -700, 0], [x, H + 60, 0], p.postProfile, { layer: 'posts', role: 'Колона' });
      o.plate([x - pw / 2 - 2, H + 60, -pw / 2 - 2], [x + pw / 2 + 2, H + 64, pw / 2 + 2], 'posts');
      o.extra('cap'); o.footings++; o.welds++;
    }
  } else if (p.base === 'opening') {
    // the opening of a building or a passage: walls either side and a lintel, or with p.openingArch a round top
    // (the leaf hangs near the front face, so the wall does not hide it from the side)
    const top = H + (D.crest || 0) + 250, w = 900, z1 = 70, z0 = -330, oa = p.openingArch;
    const sky = oa ? (oa.spring ?? H + 150) + (L + 20) / 2 : top;
    if (oa) {
      // one wall with a true semicircular head cut out of it (a/b: the opening's sides, ys: where the arch springs; relative to min)
      o.env.push({ type: 'wall', min: [-w, 0, z0], max: [L + w, sky + 600, z1], arch: { a: w - 10, b: w + L + 10, ys: oa.spring ?? H + 150 } });
    } else {
      o.envBox('wall', [-w, 0, z0], [-10, top + 600, z1]);
      o.envBox('wall', [L + 10, 0, z0], [L + w, top + 600, z1]);
      o.envBox('wall', [-10, top, z0], [L + 10, top + 600, z1]);
    }
    // exposed brick plinth and threshold, as in some openings
    if (oa?.plinth) {
      const bh = oa.plinth, c = oa.brick || '#8c4a3a';
      o.envBox('wall', [-w, 0, z0 - 15], [-10, bh, z1 + 15], c);
      o.envBox('wall', [L + 10, 0, z0 - 15], [L + w, bh, z1 + 15], c);
      o.envBox('wall', [-10, 0, z0 - 15], [L + 10, 12, z1 + 15], c);
    }
    o.extra('anchor', 4 * (p.leaves == 2 ? 2 : 1));
  } else {
    const pw = p.pillarSize || 400, top = H + (p.pillarRise ?? 150), ch = p.capH ?? 60;
    [[-pw - 10, -10], [L + 10, L + pw + 10]].forEach(([a, b], i) => {
      if (!sides[i]) return;   // that pillar belongs to the next part of the design
      o.envBox('pillar', [a, 0, -pw / 2], [b, top, pw / 2]);
      if (ch > 0) o.envBox('cap', [a - 30, top, -pw / 2 - 30], [b + 30, top + ch, pw / 2 + 30]);
    });
    o.extra('anchor', 4 * (p.leaves == 2 ? 2 : 1));
  }
  if (slide) {
    // sliding gate: a rail in the ground, two wheels, a guide on the pillar
    o.envBox('track', [-(p.tail || 0) - 400, 0, -30], [L + 200, 25, 30]);
    o.plate([-40, H - 220, -60], [40, H - 120, -20], 'posts');
    o.extra('slideKit');
  }

  const inner = L - 2 * S;
  const leaves = p.leaves == 2 ? [[S + 15, S + inner / 2 - 5], [S + inner / 2 + 5, L - S - 15]] : [[S + 15, L - S - 15]];
  const panels = leaves.map(([a, b], i) => ({ xa: a, xb: b, mirror: i === 1, fixed: false }));
  if (S) panels.push({ xa: 15, xb: S - 5, fixed: true }, { xa: L - S + 5, xb: L - 15, fixed: true, mirror: true });
  // a medallion on a double gate sits once, on the meeting stiles
  const meet = centers(D).some(c => c.kind === 'medallion') && p.leaves == 2;
  const yFree = y0 + (p.panelHeight > 0 ? p.panelHeight + fw / 2 : fw)
    + (D.bands || []).filter(b => b.pos === 'bottom').reduce((a, b) => a + (b.h || 140), 0);
  const hiMeet = yTop(L / 2) - fw / 2 - (D.bands || []).filter(b => b.pos === 'top').reduce((a, b) => a + (b.h || 140), 0);
  const hole = meet ? centerOrn(o, p, 'medallion', L / 2, (yFree + hiMeet) / 2, L / 2, hiMeet - yFree, 0) : null;
  for (const { xa, xb, mirror, fixed } of panels) {
    // fixed side panels have a straight top at the level of the leaves' ends
    const yt = fixed ? x => yTop(S) : yTop;
    const curved = !fixed && !!topF;
    // frame: bottom rail, two stiles, top rail (straight or a piece of the arch)
    o.bar([xa, yB, 0], [xb, yB, 0], frame, { layer: 'frame', role: 'Долна рамка', angles: '45/45' });
    const lockLeft = p.leaves != 2 && (D.lock || {}).left, hinged = slide || fixed ? 0 : p.leaves == 2 ? (mirror ? 1 : -1) : lockLeft ? 1 : -1;   // the side the leaf hangs on
    for (const x of [xa + fw / 2, xb - fw / 2]) {
      o.bar([x, yB - fw / 2, 0], [x, yt(x) + fw / 2 + (fixed ? 0 : D.stileRise || 0), 0], frame, { layer: 'frame', role: fixed ? 'Стойка на страничното поле' : 'Стойка на крилото', angles: '45/45', twist: !!D.ropeStiles });
      if (hinged && (x < (xa + xb) / 2 ? -1 : 1) === hinged) o.items[o.items.length - 1].hinge = hinged;
    }
    // deco.stileSpears: the stiles run on through the top rail and end in a tip like the bars
    if (D.stileSpears && spear && !fixed) for (const x of [xa + fw / 2, xb - fw / 2]) {
      const yb = yt(x) + fw / 2; o.bar([x, yb, 0], [x, yb + tr, 0], p.infillProfile, { role: 'Връх на стойката' }); tip(o, p, x, yb + tr, 0); o.welds++;
    }
    if (curved) o.poly(sample(yt, xa, xb, 32), 0, frame, { layer: 'frame', role: 'Горна рамка (дъга)' });
    else o.bar([xa, yt(xa), 0], [xb, yt(xa), 0], frame, { layer: 'frame', role: 'Горна рамка', angles: '45/45' });
    o.welds += 4;
    if (slide) for (const x of [xa + 350, xb - 350]) { o.disc([x, y0 - 30, 0], 48, 30); o.items[o.items.length - 1].layer = 'posts'; }
    else if (!fixed) o.extra('hinge', 2);

    let ya = yB + fw / 2;
    if (p.panelHeight > 0) {   // solid lower panel under a middle rail
      const yP = y0 + p.panelHeight;
      o.bar([xa + fw, yP, 0], [xb - fw, yP, 0], frame, { layer: 'frame', role: 'Средна рамка' });
      o.welds += 2;
      const t = p.sheetT || 2;
      o.plate([xa + fw, ya, -t / 2], [xb - fw, yP - fw / 2, t / 2], 'infill');
      o.sheet(xb - xa - 2 * fw, yP - fw / 2 - ya, t, 'Плътна долна част');
      o.welds += Math.ceil(2 * ((xb - xa) + (yP - ya)) / 200);
      panelDeco(o, p, xa + fw, xb - fw, ya, yP - fw / 2, t / 2 + 4, fixed ? 1 : (D.panels || 0), fixed);
      ya = yP + fw / 2;
    }
    infill(o, { ...p, pattern: fill, ...(fixed && D.sideGap ? { gap: D.sideGap } : {}) }, {
      xa: xa + fw, xb: xb - fw, ya, yb: yt(xa) - fw / 2, curved, rail: x => yt(x) - fw / 2, mirror,
      top: spear ? x => yt(x) + fw / 2 + tr + (tipA ? tipA(x) : 0) : curved ? x => yt(x) - fw / 2 : null,   // deco.tipArch: the bar ends rise along an arc to the middle
      centerAt: meet || fixed ? false : undefined, hole: hole || undefined,
    }, 0);
    // (photo 964) deco.sideBars: two cross bars in a fixed side panel, their ends curled up / down against the outer stile
    if (fixed && D.sideBars) for (const [y, dn] of [[D.sideBars[0], -1], [D.sideBars[1], 1]]) {
      const x0 = mirror ? xb - fw : xa + fw, s = mirror ? -1 : 1, op = orn(o, p);
      o.poly(catmull([[xb - xa - 2 * fw, 0], [150, 0], [71, 0], [35, 7], [11, 25], [4, 50], [14, 74], [35, 85], [54, 78], [64, 57], [57, 40], [40, 35]], 4).map(([u, v]) => [x0 + s * u, ya + y + dn * v]), 0, op, { role: 'Хоризонтала с къдрица' }); o.welds += 5;
    }
  }
  // lock box with handle on the closing stile
  {
    const lk = D.lock || {}, xl = p.leaves == 2 ? S + inner / 2 - 5 - fw / 2 : lk.left ? S + 15 + fw / 2 : L - S - 15 - fw / 2, yl = lk.y ?? Math.min(1050, H * 0.55), zf = fw / 2 + 4;
    const lw = (lk.w || 90) / 2, lh = (lk.h || 280) / 2, lc = p.leaves == 2 && lk.w ? xl + fw / 2 + 5 : xl;   // deco.lock: { y, w, h } (a wide box spans both meeting stiles; left: on a single leaf hinged on the right)
    const i0 = o.items.length;
    o.plate([lc - lw, yl - lh, zf - 2], [lc + lw, yl + lh, zf + 6], 'posts');
    const hd = lk.left ? 1 : -1; o.bar([xl + hd * 20, yl + 30, zf + 8], [xl + hd * 130, yl + 30, zf + 30], 'r20x20', { layer: 'posts', cut: false });
    o.mark(i0, 'lock', hd);
  }
  // scroll crest above a single leaf (photo 1014), D.crest mm high
  if (D.crest && p.leaves != 2) {
    const [omega, ...rest] = TRACED.wicket.crest, k = (inner - 30) / 970, yb = yTop(L / 2) + fw / 2, ky = D.crest / 319, at = (x, y) => [L / 2 + (x - 500) * k, yb + (y - 1490) * ky];
    bend(o, [[...omega, ...omega.slice(0, -1).reverse().map(([x, y]) => [1000 - x, y])]], at, 0, orn(o, p), 'Корона');
    for (const s of rest) { bend(o, [s], at, 0, orn(o, p), 'Корона'); bend(o, [s.map(([x, y]) => [1000 - x, y])], at, 0, orn(o, p), 'Корона'); }
    o.welds += 14;
  }
  o.extra('latch');
  if (p.leaves == 2) o.extra('dropBolt');
}

/**
 * Wrought-iron bed. x across the bed (0 = middle), y up from the floor, z along it: headboard at z = 0, footboard at the far end.
 *   width × length: the mattress;  height: headboard;  footHeight: footboard (0 = none);  canopy: height of a four-poster frame
 *   head / foot: per-board { height, top: flat | arch | camel | swirl, archRise, pattern, gap, deco, rails: [y …], panel }
 *   head / foot: { traced: '<name>' } draws a whole board from panels.js between the legs
 *   finials: ball | knob | cap | cup | beehive | drop | crook | none
 */
function bed(o, p) {
  const W = p.width, Lm = p.length, pw = o.sec(p.postProfile).w, fw = o.sec(p.frameProfile).w;
  const xL = -W / 2 - pw / 2 - 12, xR = -xL, zH = 0, zF = Lm + pw + 24;
  const board = (b, z, which) => {
    const i0 = o.items.length;
    const H = b.height, top = b.top || 'flat', rise = b.archRise ?? 150;
    // basket: the legs stop where the top starts and bend smoothly into it
    const postTop = p.canopy || (top === 'basket' ? H - rise : H + (b.postRise ?? p.postRise ?? 60));
    for (const [k, x] of [[0, xL], [1, xR]]) {   // b.postTops: [left, right] leg heights when they differ (else both postTop)
      const pt = p.canopy ? postTop : b.postTops?.[k] ?? postTop;
      if (b.traced && PANELS[b.traced].legs) { const q = x / 825.5 * 835; o.plate([q - 16, 0, z - 16], [q + 16, 8, z + 16], 'posts'); o.extra('glide'); continue; }   // the panel brings its own legs
      o.bar([x, 0, z], [x, pt, z], p.postProfile, { layer: 'posts', role: which === 'head' ? 'Крак на таблата' : 'Крак на долната табла' });
      if (!p.canopy) finial(o, p, x, pt, z);
      o.plate([x - pw / 2 - 4, 0, z - pw / 2 - 4], [x + pw / 2 + 4, 8, z + pw / 2 + 4], 'posts');   // floor glide
      o.extra('glide');
    }
    const xa = xL + pw / 2, xb = xR - pw / 2, xm = 0;
    if (b.traced) { drawPanel(o, p, b.traced, 0, 0, z, xR / 825.5); return tag(i0, which); }
    // straight rails (the lowest carries the bed frame)
    const rails = b.rails || [p.railHeight + 40];
    for (const y of rails) { o.bar([xa, y, z], [xb, y, z], p.frameProfile, { layer: 'frame', role: 'Напречна рамка' }); o.welds += 2; }
    // b.band: a wide flat cross bar low between the legs ({ y: its middle, profile })
    if (b.band) { o.bar([xa, b.band.y, z], [xb, b.band.y, z], b.band.profile || 'r80x20', { layer: 'frame', role: 'Широка планка' }); o.welds += 2; }
    // short uprights between the lower rails (b.struts: offsets from the middle; 0 = one in the middle)
    if (b.struts && rails.length > 1) for (const d of b.struts) for (const sg of d ? [-1, 1] : [1]) {
      o.bar([xm + sg * d, Math.min(...rails), z], [xm + sg * d, Math.max(...rails), z], p.frameProfile, { layer: 'frame', role: 'Връзка между рамките' }); o.welds += 2;
    }
    if (b.bare) return tag(i0, which);   // legs and the frame rail only (foot end of a canopy bed)
    if (b.panel) {   // upholstered board between the legs
      o.envBox('upholstery', [xa, Math.max(...rails) + 20, z - 30], [xb, H, z + 30], b.panel);
      return tag(i0, which);
    }
    // top rail
    let topF = () => H - fw / 2;
    let topPts = null;
    if (top === 'arch') topF = arcFn(xa, xb, H - rise - fw / 2, H - fw / 2);
    if (top === 'trace') {
      // a top rail traced from a photo: b.trace = [[x, y] …] for the left half, from beside the leg to the middle (mirrored);
      // b.traceDrop: the rail's end runs down beside the leg to this height; b.legCollar: a clamp binding the two
      const sx = (xb - xm + pw / 2) / 825.5, half = catmull(b.trace).map(([x, y]) => [xm + x * sx, y]);
      topF = x => { const d = xm - Math.abs(x - xm); for (let i = 1; i < half.length; i++) if (d <= half[i][0]) { const [x0, y0] = half[i - 1], [x1, y1] = half[i]; return y0 + (y1 - y0) * (d - x0) / (x1 - x0 || 1); } return half[half.length - 1][1]; };
      topPts = [...half, ...half.slice(0, -1).reverse().map(([x, y]) => [2 * xm - x, y])];
      for (const sg of [-1, 1]) {
        const xi = xm + sg * (xm - half[0][0]), xl = sg < 0 ? xL : xR;
        if (b.traceDrop) { o.bar([xi, b.traceDrop, z], [xi, half[0][1], z], p.frameProfile, { layer: 'frame', role: 'Горна рамка (до крака)' }); o.welds += 2; }
        if (b.legCollar) o.plate([Math.min(xl, xi) - pw / 2 - 3, b.legCollar - 14, z - pw / 2 - 3], [Math.max(xl, xi) + pw / 2 + 3, b.legCollar + 14, z + pw / 2 + 3], 'posts');
      }
    }
    if (top === 'bell') {   // flat at the legs, rising in a smooth bell to the middle (b.bellD: where the rise starts, from the middle; b.bellK: its fullness)
      const D = b.bellD || xb - xm, e = b.bellK || 1.33;
      topF = x => { const u = Math.min(1, Math.abs(x - xm) / D); return H - rise - fw / 2 + rise * (1 + Math.cos(Math.PI * Math.pow(u, e))) / 2; };
    }
    if (top === 'basket') {
      const Hs = H - rise - fw / 2, half = (xb - xa) / 2 + pw / 2, k = b.k || 3;
      topF = x => Hs + rise * Math.pow(1 - Math.pow(Math.min(1, Math.abs(x - xm) / half), k), 1 / k);
      // sampled by angle so the vertical ends stay smooth; it starts and ends on the leg centres
      topPts = Array.from({ length: 49 }, (_, i) => { const t = Math.PI * i / 48, c = Math.cos(t), s = Math.sin(t); return [xm - Math.sign(c) * half * Math.pow(Math.abs(c), 2 / k), Hs + rise * Math.pow(s, 2 / k)]; });
    }
    if (top === 'camel') {   // raised centre with S-shoulders
      const c = (xb - xa) * 0.16, s = (xb - xa) * 0.2;
      topF = x => { const d = Math.abs(x - xm); if (d <= c) return H - fw / 2; if (d >= c + s) return H - rise - fw / 2; const u = (d - c) / s; return H - fw / 2 - rise * (3 * u * u - 2 * u * u * u); };
    }
    if (top === 'swirl') {
      // one rail sweeps from one leg across and rolls up into a big spiral (it is the whole top of the board)
      const sw = b.swirl || {}, side = sw.side === 'left' ? -1 : 1, R = sw.R || 190, y0 = sw.y0 || H * 0.62;
      const cx = xm + side * (W * (sw.cx ?? 0.3)), cy = sw.cy ?? H - R, xs = side > 0 ? xa : xb;
      const run = Array.from({ length: 25 }, (_, i) => { const u = i / 24, e = (1 - Math.cos(Math.PI * u)) / 2; return [lerp(xs, cx, u), lerp(y0, cy + R, e)]; });
      // sw.sx stretches the spiral sideways (an oval spiral, as most of these beds have)
      const sp = spiral(cx, cy, R, Math.PI / 2, sw.turns || 1.55, -side, sw.shrink ?? 0.82, 44).slice(1).map(([x, y]) => [cx + (x - cx) * (sw.sx || 1), y]);
      o.poly([...run, ...sp], z, p.frameProfile, { layer: 'frame', role: 'Горна рамка (спирала)' });
      o.welds += 4;
      if (sw.lower) {   // a second, smaller spiral lower down on the other side (footboard of the same design)
        const l = sw.lower, R2 = l.R || 150, cx2 = xm - side * W * (l.cx ?? 0.22), cy2 = l.cy || R2 + Math.max(...rails) + 40;
        const xs2 = side > 0 ? xb : xa, run2 = Array.from({ length: 25 }, (_, i) => { const u = i / 24, e = (1 - Math.cos(Math.PI * u)) / 2; return [lerp(xs2, cx2, u), lerp(l.y0 || H * 0.8, cy2 + R2, e)]; });
        o.poly([...run2, ...spiral(cx2, cy2, R2, Math.PI / 2, 1.55, side, 0.82, 40).slice(1)], z, p.frameProfile, { layer: 'frame', role: 'Спирала' });
        o.welds += 4;
      }
      return tag(i0, which);
    }
    if (b.gull) {
      // (photo 1509) under the bell top a second rail that dips near the legs and rolls up into them (b.gull.rail2, traced, mm, left
      // half from the leg to the middle); on the headboard a low arch (low) that turns down beside the middle into two arch bars;
      // bars hang from the top rail, the second rail, the low arch or a height; the middle motif is a ring on the middle bar or an
      // ox-eye of two C-scrolls under a small ring
      const g = b.gull, inf = p.infillProfile, lo = Math.min(...rails), kx = (xR - xm) / 825;
      const half = h => catmull(h).map(([x, y]) => [x * kx, y]), mir = h => [...h, ...h.slice(0, -1).reverse().map(([x, y]) => [-x, y])];
      const at = (c, x) => { x = -Math.abs(x); for (let i = 1; i < c.length; i++) if (x <= c[i][0]) { const [a, ya] = c[i - 1], [bb, yb] = c[i]; return ya + (yb - ya) * (x - a) / (bb - a || 1); } return c[c.length - 1][1]; };
      o.poly(sample(topF, xa, xb, 40), z, p.frameProfile, { layer: 'frame', role: 'Горна рамка (дъга)' }); o.welds += 2;
      const r2 = half(g.rail2);
      o.poly(mir(r2).map(([x, y]) => [xm + x, y]), z, p.frameProfile, { layer: 'frame', role: 'Втора рамка' }); o.welds += 4;
      // a small leaf scroll inside each end of the second rail
      if (g.leaf) for (const sg of [-1, 1]) {
        const cx = Math.abs(g.leaf[0]), cy = g.leaf[1];
        if (g.oxeye || g.ring) {   // (photo 1509) the rail's end opens into two leaves: one up along the leg, one curling in
          const e = xm + sg * (cx + 40) * kx, d = a => sg < 0 ? a : Math.PI - a;
          o.leaf(e, cy + 12, z, 50, d(1.66)); o.poly([[0, -6], [14, 16], [32, 27], [50, 24]].map(([x, y]) => [e - sg * x, cy + y]), z, inf, { role: 'Листо' }); o.leaf(e - sg * 28, cy + 27, z, 40, d(-0.18)); o.welds += 2; continue;
        }
        o.poly(spiral(xm + sg * cx * kx, cy, 22, sg < 0 ? Math.PI : 0, 1.1, -sg, 0.6, 18), z, inf, { role: 'Листо-волута' });
        o.leaf(xm + sg * (cx * kx - 30), cy + 8, z, 34, sg < 0 ? 0.5 : Math.PI - 0.5); o.welds += 1;
      }
      const low = g.low ? half(g.low) : null;
      if (low) for (const sg of [-1, 1]) {
        const l = low.map(([x, y]) => [xm + sg * x, y]);
        o.poly([...l, [l[l.length - 1][0], lo]], z, inf, { role: 'Дъга' }); o.welds += 3;
      }
      for (const [x0, from] of g.bars) for (const sg of x0 ? [-1, 1] : [1]) {
        const x = sg * x0 * kx, y1 = from === 'top' ? topF(xm + x) : from === 'low' ? at(low, x) : from === 'rail2' ? at(r2, x) : from;
        o.bar([xm + x, lo, z], [xm + x, y1, z], inf, { layer: 'infill', role: 'Прът' }); o.welds += 2;
      }
      if (g.ring) {   // a ring on the middle bar with a knob under it
        const { y, r } = g.ring;
        o.poly(circle(xm, y, r, 30), z, inf, { role: 'Халка', closed: true }); o.ball([xm, y - r - 9, z], 10); o.welds += 2;
      }
      if (g.oxeye) {  // two C-scrolls back to back, leaves inside, a small ring above hanging from the second rail
        // (photo 1509) each stroke leaves the top, swings out and down, turns up again, crosses its twin at the hub and opens into two leaves
        const { y, rx, ry, ring } = g.oxeye, k = rx / 149, v = ry / 88;
        for (const sg of [-1, 1]) {
          o.poly(catmull([[0, 85], [58, 81], [109, 60], [141, 18], [149, -27], [135, -65], [106, -91], [78, -92], [46, -80], [20, -56], [0, -23], [-13, 12]], 4).map(([x, q]) => [xm + sg * x * k, y + q * v]), z, inf, { role: 'C-волута' });
          o.leaf(xm - sg * 8, y + 8, z, 88, sg > 0 ? 2.45 : Math.PI - 2.45);
          o.poly([[-16, 14], [-36, 23], [-58, 21], [-74, 6], [-83, -10]].map(([x, q]) => [xm + sg * x * k, y + q * v]), z, inf, { role: 'Листо' });
          o.leaf(xm - sg * 40, y + 24, z, 52, sg > 0 ? 3.75 : Math.PI - 3.75);
        }
        o.ball([xm, y - 63 * v, z], 11);
        if (ring) { o.poly(circle(xm, y + 85 * v + ring, ring, 24), z, inf, { role: 'Халка', closed: true }); }
        o.welds += 8;
      }
      return tag(i0, which);
    }
    if (b.dropBand) {
      // (photo 1505) under the top rail a band between two straight rails (r1, r2 below it); the bars run from the lowest rail to r2,
      // the middle one on up through a pointed drop to the top rail; from the drop an arm each way rises, falls and rolls into a curl
      const { r1, r2, bars = 7, dropW = 90 } = b.dropBand, lo = Math.min(...rails), inf = p.infillProfile, kx = (xR - xm) / 825;
      o.poly(sample(topF, xa, xb, 40), z, p.frameProfile, { layer: 'frame', role: 'Горна рамка (дъга)' }); o.welds += 2;
      for (const y of [r1, r2]) { o.bar([xa, y, z], [xb, y, z], p.frameProfile, { layer: 'frame', role: 'Напречна рамка' }); o.welds += 2; }
      for (let i = 1; i <= bars; i++) {
        const x = lerp(xL, xR, i / (bars + 1)), mid = Math.abs(x - xm) < 1;
        o.bar([x, lo, z], [x, mid ? topF(x) : r2, z], inf, { layer: 'infill', role: mid ? 'Среден прът' : 'Прът' }); o.welds += mid ? 4 : 2;
      }
      const hd = topF(xm) - fw / 2 - r1, hw = dropW / 2;
      const drop = Array.from({ length: 25 }, (_, i) => { const v = i / 24; return [hw * Math.sin(Math.PI * Math.pow(v, 0.72)), r1 + v * hd]; });
      for (const sg of [-1, 1]) o.poly(drop.map(([x, y]) => [xm + sg * x, y]), z, inf, { role: 'Капка' });
      o.ball([xm, topF(xm) + fw / 2 + 6, z], 11); o.extra('cap');
      // arm (x from the middle, y above r1), then the curl under the top rail
      const arm = [[hw * 0.8, 30], [70, 62], [130, 88], [200, 86], [320, 62], [420, 38], [480, 20], [525, 6]];
      for (const sg of [-1, 1]) {
        const pts = [...arm.map(([x, y]) => [x * kx, r1 + y]), ...spiral(535 * kx, r1 + 44, 40, -Math.PI / 2, 1.45, 1, 0.75, 30).slice(1)];
        o.poly(catmull(pts.slice(0, arm.length)).concat(pts.slice(arm.length)).map(([x, y]) => [xm + sg * x, y]), z, inf, { role: 'Рамо с волута' });
      }
      o.welds += 8;
      return tag(i0, which);
    }
    if (top === 'flat') o.bar([xa, topF(xa), z], [xb, topF(xa), z], p.frameProfile, { layer: 'frame', role: 'Горна рамка' });
    else o.poly(topPts || sample(topF, xa, xb, 36), z, p.frameProfile, { layer: 'frame', role: 'Горна рамка (дъга)' });
    if (b.peak === 'lily') tip(o, { ...p, infillProfile: 'sq16', deco: { tips: 'lily' } }, xm, H - 4, z);
    else if (b.peak) { o.ball([xm, H + 10, z], 16); o.extra('cap'); }
    o.welds += 2;
    infill(o, { ...p, pattern: b.pattern || 'vbars', gap: b.gap || p.gap, deco: b.deco || {} }, {
      xa: xa + 2, xb: xb - 2, ya: Math.max(...rails) + fw / 2, yb: H - fw, curved: top !== 'flat', rail: x => topF(x) - fw / 2,
    }, z);
    return tag(i0, which);
  };
  const tag = (i0, which) => { for (let i = i0; i < o.items.length; i++) o.items[i].board = which; };

  board({ height: p.height, ...(p.head || {}) }, zH, 'head');
  if (p.footHeight > 0) board({ height: p.footHeight, ...(p.foot || {}) }, zF, 'foot');
  else if (p.canopy) board({ height: p.railHeight + 60, bare: true }, zF, 'foot');
  else for (const x of [xL, xR]) {   // no footboard: two short legs carry the frame
    o.bar([x, 0, zF], [x, p.railHeight + 60, zF], p.postProfile, { layer: 'posts', role: 'Крак' });
    finial(o, { ...p, finials: 'knob' }, x, p.railHeight + 60, zF);
    o.bar([xL + pw / 2, p.railHeight + 40, zF], [xR - pw / 2, p.railHeight + 40, zF], p.frameProfile, { layer: 'frame', role: 'Напречна рамка' });
  }
  // side rails (angle) and cross bars, wooden slats on top
  for (const x of [xL + pw / 2 + 15, xR - pw / 2 - 15]) {
    o.bar([x, p.railHeight, zH + pw / 2], [x, p.railHeight, zF - pw / 2], p.railProfile, { layer: 'frame', role: 'Странична рамка', orient: 'flat' });
    o.welds += 2;
  }
  if (!p.steelBase) for (const f of [0.33, 0.66]) o.bar([xL + pw, p.railHeight - 20, zH + (zF - zH) * f], [xR - pw, p.railHeight - 20, zH + (zF - zH) * f], p.railProfile, { layer: 'frame', role: 'Напречна шина', orient: 'flat' });
  if (p.steelBase) {   // two steel slat frames side by side instead of wooden slats
    const xi = xL + pw / 2 + 32, y = p.railHeight + 4, za = zH + pw / 2 + 12, zb = zF - pw / 2 - 12;
    for (const sg of [-1, 1]) {
      const q = f => sg * (6 - f * (xi + 6));   // f: 0 = the middle of the bed, 1 = the side rail
      for (const f of [0, 1]) o.bar([q(f), y, za], [q(f), y, zb], 'r20x20', { layer: 'frame', role: 'Рамка на скарата' });
      for (const z of [za, zb]) o.bar([q(0), y, z], [q(1), y, z], 'r20x20', { layer: 'frame', role: 'Рамка на скарата' });
      for (const f of [.25, .5, .75]) o.bar([q(f), y, za], [q(f), y, zb], 'fl20x4', { layer: 'frame', role: 'Надлъжна шина на скарата', orient: 'flat' });
      for (let k = 0; k < 9; k++) { const z = 222 + k * 215 * Lm / 2000; o.bar([q(0), y + 4, z], [q(1), y + 4, z], 'fl20x4', { layer: 'frame', role: 'Напречна шина на скарата', orient: 'flat' }); }
      o.welds += 8 + 6 + 18;
    }
  } else o.extra('slats');
  // canopy frame on four tall legs
  if (p.canopy) {
    const y = p.canopy - fw / 2;
    for (const z of [zH, zF]) o.bar([xL, y, z], [xR, y, z], p.frameProfile, { layer: 'frame', role: 'Балдахин' });
    for (const x of [xL, xR]) o.bar([x, y, zH], [x, y, zF], p.frameProfile, { layer: 'frame', role: 'Балдахин' });
    if (p.footRail) {   // a rail between the foot posts with a small diamond in the middle (photo 1449)
      const m = (xL + xR) / 2, q = 34; o.bar([xL, p.footRail, zF], [xR, p.footRail, zF], p.frameProfile, { layer: 'frame', role: 'Рамка при краката' });
      o.poly([[m - q, p.footRail], [m, p.footRail + q * 1.35], [m + q, p.footRail], [m, p.footRail - q * 1.35]], zF, p.frameProfile, { role: 'Ромб', closed: true }); o.welds += 4;
    }
    for (const x of [xL, xR]) for (const z of [zH, zF]) finial(o, p, x, p.canopy, z);
    o.welds += 8;
  }
  // the room: wall behind the headboard, mattress, cover and pillows
  const zm0 = zH + pw / 2 + 12, zm1 = zF - pw / 2 - 12, mt = p.mattressTop, bd = p.bedding || {};
  o.envBox('roomwall', [-W - 1200, 0, -pw - 140], [W + 1200, 2800, -pw - 40]);
  if (!p.steelBase) o.envBox('slats', [-W / 2, p.railHeight + 8, zm0], [W / 2, p.railHeight + 26, zm1]);
  o.envBox('mattress', [-W / 2 + 5, p.railHeight + 26, zm0 + 5], [W / 2 - 5, mt, zm1 - 5], bd.mattress);
  o.envBox('linen', [-W / 2 - 25, mt - 150, zm0 + Lm * 0.3], [W / 2 + 25, mt + 45, zm1 + 15], bd.cover);
  const np = W >= 1200 ? 2 : 1, pwid = Math.min(620, W / np - 60);
  for (let i = 0; i < np; i++) { const cx = np === 1 ? 0 : (i ? 1 : -1) * W / 4; o.envBox('pillow', [cx - pwid / 2, mt, zm0 + 40], [cx + pwid / 2, mt + 140, zm0 + 400], bd.pillow); }
}

/** Top of a bed leg: ball with a collar, a small knob, or a square cap with a pyramid. */
function finial(o, p, x, y, z) {
  const pw = o.sec(p.postProfile).w, f = p.finials || 'ball';
  if (f === 'none') return;
  const i0 = o.items.length; finialShape(o, p, x, y, z, pw, f); o.mark(i0, 'finial', f, f === 'cup' ? { layer: 'accent' } : null);   // the cups are bronze-coloured castings
}
function finialShape(o, p, x, y, z, pw, f) {
  o.extra('cap');
  if (f === 'cap') { o.plate([x - pw * 0.75, y, z - pw * 0.75], [x + pw * 0.75, y + 14, z + pw * 0.75], 'posts'); o.cone([x, y + 14, z], pw * 1.0, pw * 1.1); o.ball([x, y + 14 + pw * 1.15, z], pw * 0.22); return; }
  if (f === 'knob') { o.ball([x, y + pw * 0.45, z], pw * 0.6); return; }
  if (f === 'cup') { o.cone([x, y + 48, z], pw * 1.0, -48); o.plate([x - pw * 0.75, y + 44, z - pw * 0.75], [x + pw * 0.75, y + 48, z + pw * 0.75], 'posts'); return; }   // a square flared cup (photo 1475)
  if (f === 'beehive') { o.disc([x, y + 6, z], pw * 0.85, 12, 'ornament', { n: [0, 1, 0] }); o.ball([x, y + 62, z], pw * 0.85, 'posts', 56); return; }   // a tall ribbed cast knob (photo 1493)
  if (f === 'drop') { o.ball([x, y + 26, z], Math.max(pw * 0.5, 12), 'posts', 30); return; }   // an upright drop (photo 1509)
  if (f === 'crook') {   // the leg bends over towards the bed into a hook ending in a knob (traced from photo 1524)
    const s = x > 0 ? -1 : 1, hook = [[0, 0], [2, 23], [13, 37], [31, 44], [52, 46], [72, 41], [93, 34], [113, 22], [133, 8], [152, -4], [172, -12]];
    o.poly(catmull(hook).map(([dx, dy]) => [x + s * dx, y + dy]), z, p.postProfile, { layer: 'posts', role: 'Накрайник (кука)' });
    o.ball([x + s * 186, y - 14, z], Math.max(pw * 0.5, 11));
    return;
  }
  o.disc([x, y + 6, z], pw * 0.62, 12); o.items[o.items.length - 1].n = [0, 1, 0];
  o.ball([x, y + 12 + pw * 0.78, z], pw * 0.85);
}

/** Framed fields on a solid gate panel: frame line, rosette or long applique, cast corner leaves (bronze). */
function panelDeco(o, p, pa, pb, q0, q1, zf, n, side) {
  const D = p.deco || {}, op = orn(o, p);
  if (!n) return;
  for (let k = 0; k < n; k++) {
    const a = pa + (pb - pa) * k / n, b = pa + (pb - pa) * (k + 1) / n, m = 45, xm = (a + b) / 2, ym = (q0 + q1) / 2;
    if (k) { o.bar([a, q0, zf], [a, q1, zf], p.infillProfile, { role: 'Разделител' }); o.welds += 2; }
    if (D.fieldFrame !== false) { o.poly([[a + m, q0 + m], [b - m, q0 + m], [b - m, q1 - m], [a + m, q1 - m]], zf, op, { layer: 'accent', role: 'Рамка на поле', closed: true }); o.welds += 4; }
    if (D.applique === 'long') {
      // long cast applique: an oval boss with leaf scrolls to both sides
      const w = Math.min(420, (b - a) * 0.55), i0 = o.items.length;
      o.disc([xm, ym, zf], 40, 10, 'accent'); o.ball([xm, ym, zf + 8], 16, 'accent');
      for (const s of [-1, 1]) {
        o.poly(spiral(xm + s * w * 0.28, ym, w * 0.2, s > 0 ? Math.PI : 0, 0.9, 1, 0.6, 16), zf + 2, op, { layer: 'accent', role: 'Апликация' });
        o.poly(spiral(xm + s * w * 0.28, ym, w * 0.2, s > 0 ? Math.PI : 0, 0.9, -1, 0.6, 16), zf + 2, op, { layer: 'accent', role: 'Апликация' });
      }
      o.extra('rosette', 2); o.mark(i0, 'cast', 'long', { size: w });
    } else if (D.rosettes) {
      const rr = Math.min(70, (b - a) * 0.18);
      o.disc([xm, ym, zf], rr, 10, 'accent'); o.ball([xm, ym, zf + 8], 18, 'accent');
      for (let i = 0; i < 8; i++) { const an = i / 8 * 2 * Math.PI; o.ball([xm + Math.cos(an) * rr * 0.95, ym + Math.sin(an) * rr * 0.95, zf + 4], rr * 0.28, 'accent'); }
      o.extra('rosette');
    }
    if (D.corners && !(D.corners === 'main' && side)) for (const [cx, cy] of [[a + 70, q0 + 70], [b - 70, q0 + 70], [a + 70, q1 - 70], [b - 70, q1 - 70]]) {
      const ang = Math.atan2(ym - cy, xm - cx), i0 = o.items.length;
      for (const s of [-1, 1]) o.poly(spiral(cx + Math.cos(ang + s * 0.9) * 22, cy + Math.sin(ang + s * 0.9) * 22, 20, ang + s * 0.9 + Math.PI, 0.8, s, 0.6, 10), zf + 2, op, { layer: 'accent', role: 'Ъглов орнамент' });
      o.ball([cx, cy, zf + 4], 12, 'accent');
      o.extra('rosette', 0.5); o.mark(i0, 'cast', 'corner', { dir: [Math.sign(xm - cx), Math.sign(ym - cy)] });
    }
  }
}

const lbl = (tbl, k, li) => (tbl[k] || [k, k])[li];

// steel profiles are named in Bulgarian in the stock list; for the English pages the kind is translated
const PROFILE_EN = [['Кутия', 'Box section'], ['Тръба', 'Tube'], ['Квадрат плътен', 'Solid square bar'], ['Кръгъл плътен', 'Solid round bar'], ['Шина', 'Flat bar'], ['орнаменти', 'ornaments']];
const profileName = (o, id, li) => {
  const n = o.P[id]?.name || id;
  return li ? PROFILE_EN.reduce((s, [bg, en]) => s.replace(bg, en), n) : n;
};

function bedSummary(p, o, li) {
  const P = id => profileName(o, id, li), cm = v => Math.round(v / 10), m = v => (v / 1000).toLocaleString(li ? 'en-GB' : 'bg-BG', { maximumFractionDigits: 2 });
  const T = li ? {
    bed: 'Bed', mattress: 'mattress', head: 'Headboard', foot: 'Footboard', none: 'no footboard (short legs)', canopyFoot: 'no footboard (canopy posts at the foot)', h: 'height', top: 'top',
    tops: { flat: 'straight', arch: 'arched', camel: 'raised in the middle', swirl: 'sweeping rail ending in a spiral', basket: 'rounded, the legs bend into it', bell: 'bell-shaped', trace: 'curved, with rounded shoulders at the legs', curls: 'a wave ending in small curls' }, panel: 'upholstered panel',
    canopy: 'Four-poster canopy frame, height', footRail: 'rail between the foot posts with a small diamond', legs: 'Legs', finials: { ball: 'ball finials', knob: 'small knobs', cap: 'square caps', crook: 'tops bent over into hooks', cup: 'square flared cups', beehive: 'tall ribbed knobs', drop: 'drop-shaped tips', none: 'no finials' },
    frame: 'Frame', infill: 'Infill', orn: 'Ornaments', slats: 'Wooden slat base and side rails included', grid: 'Steel slat base in two halves and side rails included', finish: 'Finish', color: 'Colour', mattressNote: 'Mattress and bedding not included',
    k: { dropband: 'band with a pointed drop and arms rolling into curls', oxeye: 'second rail, low arches and an ox-eye of C-scrolls with leaves under a small ring', gullring: 'second rail and a ring on the middle bar', scrollpanel: 'pointed loop, tall ovals with S-scrolls, curls by the legs', swags: 'scroll swags', knot: 'woven loops', knotset: 'woven loops, wavy rails and large scrolls with rosettes', tulipset: 'tulip of curved bars rolling into spirals, S-scrolls, straight bars', fan: 'fan of curved bars', heart: 'heart scroll', loop: 'small loop', sscroll: 'large S-scrolls', quatrefoil: 'four-scroll ornament', medallion: 'medallion', lyre: 'pair of tall S-scrolls', rail: 'extra rail' },
  } : {
    bed: 'Легло', mattress: 'матрак', head: 'Горна табла', foot: 'Долна табла', none: 'без долна табла (къси крачета)', canopyFoot: 'без долна табла (колони на балдахина в долния край)', h: 'височина', top: 'горен край',
    tops: { flat: 'прав', arch: 'дъга', camel: 'повдигнат в средата', swirl: 'извита рамка, завършваща със спирала', basket: 'заоблен, краката преминават в него', bell: 'камбановиден', trace: 'извит, със заоблени рамена при краката', curls: 'вълна, завършваща с малки спирали' }, panel: 'тапицирано пано',
    canopy: 'Балдахин (рамка на четири колони), височина', footRail: 'рамка между колоните при краката, с малък ромб', legs: 'Крака', finials: { ball: 'топки', knob: 'малки топчета', cap: 'капачки с пирамида', crook: 'горните краища извити на кука', cup: 'разширени квадратни чашки', beehive: 'високи оребрени топки', drop: 'накрайници като капка', none: 'без накрайници' },
    frame: 'Рамка', infill: 'Пълнеж', orn: 'Орнаменти', slats: 'С дървена скара и странични рамки', grid: 'С метална скара от две половини и странични рамки', finish: 'Покритие', color: 'Цвят', mattressNote: 'Матракът и спалното бельо не са включени',
    k: { dropband: 'пояс с островърха капка и рамена, завършващи с волути', oxeye: 'втора рамка, ниски дъги и око от C-волути с листа под малка халка', gullring: 'втора рамка и халка на средния прът', scrollpanel: 'островърха халка, високи овали със S-волути, спирали до краката', swags: 'гирлянди от волути', knot: 'преплетени халки', knotset: 'преплетени халки, вълнообразни рамки и големи волути с розетки', tulipset: 'лале от извити пръти, завършващи със спирали, S-волути, прави пръти', fan: 'ветрило от извити пръти', heart: 'сърце от волути', loop: 'малка халка', sscroll: 'големи S-волути', quatrefoil: 'орнамент от четири волути', medallion: 'медальон', lyre: 'двойка високи S-орнаменти', rail: 'допълнителна рамка' },
  };
  const brd = b => b.traced ? `${T.h} ${m(b.height)} ${li ? 'm' : 'м'}, ${PANELS[b.traced].text[li]}` : [`${T.h} ${m(b.height)} ${li ? 'm' : 'м'}`, b.panel ? T.panel : `${T.top}: ${T.tops[b.topName || b.top || 'flat']}`,
    ...(!b.panel && b.pattern !== 'none' && b.top !== 'swirl' ? [lbl(PATTERNS, b.pattern || 'vbars', li).replace(/^./, ch => ch.toLowerCase())] : []),
    ...new Set([...centers(b.deco || {}).map(c => T.k[c.kind]), ...(b.deco?.bands || []).map(x => T.k[x.kind]),
      b.dropBand && T.k.dropband, b.gull && T.k[b.gull.oxeye ? 'oxeye' : 'gullring']].filter(Boolean))].join(', ');
  const lines = [`${T.bed}: ${T.mattress} ${cm(p.width)} × ${cm(p.length)} ${li ? 'cm' : 'см'}`];
  lines.push(`${T.head}: ${brd({ height: p.height, ...(p.head || {}) })}`);
  lines.push(`${T.foot}: ${p.footHeight > 0 ? brd({ height: p.footHeight, ...(p.foot || {}) }) : p.canopy ? T.canopyFoot : T.none}`);
  if (p.canopy) lines.push(`${T.canopy} ${m(p.canopy)} ${li ? 'm' : 'м'}${p.footRail ? ', ' + T.footRail : ''}`);
  lines.push(`${T.legs}: ${P(p.postProfile)}, ${T.finials[p.finials || 'ball']}; ${T.frame}: ${P(p.frameProfile)}; ${T.infill}: ${P(p.infillProfile)}`);
  lines.push((p.steelBase ? T.grid : T.slats) + '. ' + T.mattressNote + '.');
  lines.push(`${T.finish}: ${lbl(FINISHES, p.finish, li)}` + (['paint', 'galvpaint'].includes(p.finish) ? `, ${T.color} RAL ${p.color} (${COLORS[p.color]?.[li + 1] || ''})` : ''));
  return lines;
}

function summary(tpl, p, o, li) {
  if (tpl === 'bed') return bedSummary(p, o, li);
  const P = id => profileName(o, id, li);
  const m = v => (v / 1000).toLocaleString(li ? 'en-GB' : 'bg-BG', { maximumFractionDigits: 2 });
  const T = li ? {
    fence: 'Straight fence', railing: 'Balcony railing', len: 'Length', h: 'Height', base: 'Base', mount: 'Mounting', wall: 'Wall height',
    pattern: 'Infill', gap: 'Bar gap', posts: 'Posts', frame: 'Frame', handrail: 'Handrail', infill: 'Infill profile', finish: 'Finish',
    bays: 'Panels', color: 'Colour', orn: 'Ornaments', slat: 'Slats',
    gate: 'Swing gate', width: 'Opening', leaves: 'Leaves', top: 'Top', panel: 'Solid lower panel', tops: { flat: 'straight', arch: 'arched', invarch: 'inverted arch', crown: 'raised in the middle', bell: 'bell-shaped arch' }, sides: 'fixed side panels', opening: 'In a wall opening',
    details: 'Details', d: { twist: 'twisted bars', belly: 'bars bellied outwards', vine: 'frieze of vine scrolls with leaves', cbars: 'band of C-scrolls between the bars', split: 'band of split scrolls', drops: 'band of hanging scrolls', fourC: 'scroll cross in the middle', butterfly: 'large butterfly of scrolls with a rosette', strap: 'upright ornament of four scrolls', wicket: 'sweeping rails with rings, scrolls and leaves', collars: 'cast collars', lily: 'lily tips', rings: 'band of rings', cscroll: 'band of C-scrolls', gscroll: 'band of spiral rings', cpairs: 'C-scroll pairs under the handrail', longS: 'band of long S-scrolls', lyres: 'band of S-scroll lyres', squares: 'band of squares', rail: 'extra rail',
      medallion: 'medallion', lyre: 'pair of tall S-scrolls', flower: 'scroll ornament', diamond: 'C-scroll diamonds', crossRings: 'rings at the crossings', postBalls: 'ball finials', panels: 'framed panel fields', rosettes: 'rosettes', crest: 'scroll crest',
      hearts: 'band of heart scrolls', 'hearts-down': 'band of heart scrolls', running: 'running scroll frieze', quatrefoil: 'four-scroll ornaments', chain: 'scroll chain ornament', sscroll: 'large side scrolls',
      bardiamond: 'scroll diamonds on the bars', pickets: 'short spear bars', midArc: 'curved middle rail', feet: 'curled bar ends', corners: 'cast corner leaves', applique: 'cast appliques', diag: 'sloping band of rings', plain: 'bars through the top rail', xbar: 'centre bars' }
  } : {
    fence: 'Права ограда', railing: 'Парапет за тераса', len: 'Дължина', h: 'Височина', base: 'Основа', mount: 'Монтаж', wall: 'Височина на зида',
    pattern: 'Пълнеж', gap: 'Отвор между прътите', posts: 'Колони', frame: 'Рамка', handrail: 'Ръкохватка', infill: 'Профил пълнеж', finish: 'Покритие',
    bays: 'Пана', color: 'Цвят', orn: 'Орнаменти', slat: 'Ламели',
    gate: 'Портална врата', width: 'Отвор', leaves: 'Крила', top: 'Горен край', panel: 'Плътна долна част', tops: { flat: 'прав', arch: 'дъга (кобилица)', invarch: 'обърната дъга', crown: 'повдигнат в средата', bell: 'камбановидна дъга' }, sides: 'неподвижни странични полета', opening: 'В отвор на стена',
    details: 'Детайли', d: { twist: 'усукани пръти', belly: 'пръти, извити навън', vine: 'фриз от ластари с листа', cbars: 'пояс с C-волути между прътите', split: 'пояс с разцепени волути', drops: 'пояс с висящи волути', fourC: 'кръст от волути в средата', butterfly: 'голяма „пеперуда“ от волути с розетка', strap: 'изправен орнамент от четири волути', wicket: 'извити рамки с рингове, волути и листа', collars: 'отливки (топки) по прътите', lily: 'връхчета лилия', rings: 'пояс с рингове', cscroll: 'пояс с C-орнаменти', gscroll: 'пояс със спирали', cpairs: 'двойни C-волути под ръкохватката', longS: 'пояс с дълги S-волути', lyres: 'пояс с лири от S-волути', squares: 'пояс с квадрати', rail: 'допълнителна рамка',
      medallion: 'медальон', lyre: 'двойка високи S-орнаменти', flower: 'голям орнамент от волути', diamond: 'ромбове от C-орнаменти', crossRings: 'рингове на кръстосванията', postBalls: 'топки на колоните', panels: 'полета с рамки', rosettes: 'розетки', crest: 'корона от волути',
      hearts: 'пояс със сърца от волути', 'hearts-down': 'пояс със сърца от волути', running: 'фриз от S-волути', quatrefoil: 'орнаменти от четири волути', chain: 'верига от волути', sscroll: 'големи странични волути',
      bardiamond: 'ромбове от волути на прътите', pickets: 'къси пръти с копия', midArc: 'извита средна рамка', feet: 'къдрици в края на прътите', corners: 'ъглови отливки', applique: 'отливки (апликации)', diag: 'наклонен пояс с рингове', plain: 'пръти над горната рамка', xbar: 'средни пръти' }
  };
  const U = li ? { m: 'm', cm: 'cm', mm: 'mm' } : { m: 'м', cm: 'см', mm: 'мм' };
  const lines = [`${T[tpl]}: ${tpl === 'gate' ? T.width : T.len} ${m(p.length)} ${U.m} × ${T.h} ${m(p.height)} ${U.m}`];
  if (tpl === 'gate') {
    const shape = p.top || (['arch', 'invarch'].includes(p.pattern) ? p.pattern : 'flat');
    lines.push(`${T.leaves}: ${lbl(LEAVES, p.leaves, li)}; ${T.top}: ${T.tops[shape]}`);
    lines.push(`${T.base}: ${p.base === 'posts' ? lbl(BASES, 'posts', li) + ', ' + P(p.postProfile) : p.base === 'opening' ? T.opening : lbl(BASES, 'pillars', li)}`);
    if (p.panelHeight > 0) lines.push(`${T.panel}: ${m(p.panelHeight)} ${U.m}, ${p.sheetT || 2} ${U.mm}`);
  } else if (tpl === 'fence') {
    if (p.top && p.top !== 'flat') lines.push(`${T.top}: ${T.tops[p.top]}`);
    lines.push(`${T.base}: ${lbl(BASES, p.base, li)}` + (p.base !== 'posts' && p.wallHeight ? `, ${T.wall} ${m(p.wallHeight)} ${U.m}` : ''));
    if (p.base !== 'pillars') lines.push(`${T.posts}: ${P(p.postProfile)}`);
  } else {
    lines.push(`${T.mount}: ${lbl(MOUNTS, p.mounting, li)}`);
    lines.push((p.panel && !PANELS[p.panel].post ? '' : `${T.posts}: ${P(p.postProfile)}; `) + `${T.handrail}: ${P(p.handrailProfile)}`);
  }
  lines.push(`${T.frame}: ${P(p.frameProfile)}`);
  if (p.panel) lines.push(`${T.pattern}: ${PANELS[p.panel].text[li]}; ${T.infill}: ${P(p.infillProfile)}; ${T.orn}: ${P(p.ornamentProfile)}`);
  else lines.push(`${T.pattern}: ${lbl(PATTERNS, p.pattern, li)}` + (p.pattern === 'hslats' ? `; ${T.slat}: ${P(p.slatProfile)}` : p.pattern === 'sheet' ? ` ${p.sheetT} ${U.mm}` : `; ${T.infill}: ${P(p.infillProfile)}`)
    + (p.pattern !== 'sheet' ? `; ${T.gap} ${Math.round(p.gap / 10)} ${U.cm}` : ''));
  if (!p.panel && ['rings', 'scrolls', 'tallscrolls'].includes(p.pattern)) lines.push(`${T.orn}: ${P(p.ornamentProfile)}`);
  const D = p.panel ? {} : p.deco || {}, det = [];   // a traced panel describes itself
  if (p.overlay) det.push(PANELS[p.overlay].text[li]);
  if (D.twist) det.push(T.d.twist);
  if (D.belly) det.push(T.d.belly);
  if (D.collars) det.push(T.d.collars);
  if (D.tips === 'lily') det.push(T.d.lily);
  for (const b of D.bands || []) det.push(T.d[b.kind]);
  if (D.tips === 'plain') det.push(T.d.plain);
  for (const c of centers(D)) det.push(T.d[c.kind]);
  if (D.gapOrn) det.push(T.d[D.gapOrn]);
  for (const k of ['pickets', 'midArc', 'diag', 'feet', 'xbar', 'crossRings', 'postBalls', 'panels', 'rosettes', 'applique', 'corners', 'crest']) if (D[k] && (!Array.isArray(D[k]) || D[k].length)) det.push(T.d[k]);
  if (D.sides) det.push(T.sides);
  if (det.length) lines.push(`${T.details}: ${[...new Set(det.filter(Boolean))].join(', ')}`);
  lines.push(`${T.finish}: ${lbl(FINISHES, p.finish, li)}` + (['paint', 'galvpaint'].includes(p.finish) ? `, ${T.color} RAL ${p.color} (${COLORS[p.color]?.[li + 1] || ''})` : ''));
  return lines;
}

/** Builds everything the builder needs from template + parameters. */
function one(o, tpl, p, cfg) {
  if (tpl === 'fence') fence(o, p, cfg.fence); else if (tpl === 'gate') gate(o, p); else if (tpl === 'bed') bed(o, p); else railing(o, p, cfg.railing);
}

/**
 * A design may be several parts side by side, e.g. fence + gate + wicket + fence as in one photo:
 *   p.parts = [{ tpl, x, z, rot, params: {...}, noEnv }]  (params override the design's own; x, z in mm; rot in degrees)
 * A railing may turn back to the wall at both ends: p.returns = depth in mm.
 * Returns the parts as they were built (for the summary and the dimension lines).
 */
function compose(o, tpl, p, cfg) {
  const { parts, ...base } = p;
  const list = (parts || [{}]).map(pt => ({ tpl: pt.tpl || tpl, x: pt.x || 0, z: pt.z || 0, rot: pt.rot || 0, noEnv: pt.noEnv, p: { ...base, ...(pt.params || {}) } }));
  if (tpl === 'railing' && p.returns) for (const end of [0, 1]) {
    const L = list[0].p.length, sides = p.returnSides || [1, 1];
    if (sides[end]) list.push({ tpl: 'railing', x: end ? L + 70 : 70, z: -70, rot: 90, noEnv: true, ret: true, p: { ...base, length: p.returns, returns: 0 } });
  }
  for (const pt of list) {
    const i0 = o.items.length, e0 = o.env.length;
    one(o, pt.tpl, pt.p, cfg);
    if (pt.noEnv) o.env.length = e0;
    if (pt.x || pt.z || pt.rot) o.place(i0, e0, pt.x, pt.z, pt.rot);
  }
  return list;
}

/** Dimension lines (mm) for the 3D view: overall width, height, and for a bed its length. */
function dims(tpl, p, list, o) {
  const front = list.filter(pt => !pt.rot);
  const x0 = Math.min(...front.map(pt => pt.x)), x1 = Math.max(...front.map(pt => pt.x + (pt.tpl === 'bed' ? 0 : pt.p.length)));
  if (tpl === 'bed') {
    // overall height: the board top or the leg tops, whichever is higher (a board's own postRise wins over the bed's)
    const hw = p.width / 2 + 60, hh = p.canopy || Math.max(p.height + Math.max(0, p.head?.postRise ?? p.postRise ?? 0), ...(p.head?.postTops || []));
    return [
      { a: [-hw, 20, p.length + 360], b: [hw, 20, p.length + 360], mm: p.width + 120 },
      { a: [hw + 300, 20, -40], b: [hw + 300, 20, p.length + 120], mm: p.length + 160 },
      { a: [hw + 250, 0, -40], b: [hw + 250, hh, -40], mm: hh },
    ];
  }
  const wallH = pt => pt.tpl === 'fence' && pt.p.base !== 'posts' ? (pt.p.wallHeight || 0) : 0;
  const top = Math.max(...front.map(pt => wallH(pt) + pt.p.height)), base = Math.min(...front.map(wallH));
  const zf = tpl === 'railing' && p.mounting === 'side' ? 150 : 300;
  return [
    { a: [x0, 20, zf], b: [x1, 20, zf], mm: x1 - x0 },
    { a: [x1 + 250, base, 0], b: [x1 + 250, top, 0], mm: top - base },
  ];
}

export function build(tpl, p, cfg, langIndex = 0) {
  const o = new Builder(cfg.profiles);
  const list = compose(o, tpl, p, cfg);
  const cutList = [...o.cuts.values()].sort((a, b) => a.profile.localeCompare(b.profile) || b.len - a.len);
  const cuts = cutList.reduce((a, c) => a + c.qty * (c.angles === '45/45' ? 2 : 1), 0);
  const r1 = v => Math.round(v * 10) / 10;
  // front elevation for the DXF; a bed is drawn by its headboard (z = 0) only
  const atFoot = it => it.board === 'foot' || (it.a || it.at || it.min || [0, 0, it.z || 0])[2] > p.length * 0.75;   // footboard, or the short front legs
  const members2d = o.items.filter(it => !it.side && !(tpl === 'bed' && atFoot(it))).flatMap(it => {
    if (it.kind === 'bar') return [{ kind: 'bar', layer: it.layer, w: r1(it.w), pts: [[r1(it.a[0]), r1(it.a[1])], [r1(it.b[0]), r1(it.b[1])]] }];
    if (it.kind === 'poly') return [{ kind: 'poly', layer: it.layer, w: r1(it.w), pts: it.pts.map(q => [r1(q[0]), r1(q[1])]) }];
    if (it.kind === 'plate') { const [a, b] = [it.min, it.max]; return [{ kind: 'poly', layer: it.layer, pts: [[a[0], a[1]], [b[0], a[1]], [b[0], b[1]], [a[0], b[1]], [a[0], a[1]]].map(q => q.map(r1)) }]; }
    if (it.kind === 'cone') return [{ kind: 'poly', layer: 'infill', pts: [[r1(it.at[0] - it.r), r1(it.at[1])], [r1(it.at[0]), r1(it.at[1] + it.h)], [r1(it.at[0] + it.r), r1(it.at[1])]] }];
    if (it.kind === 'ball' || it.kind === 'disc') { const cs = Math.cos(it.rot || 0), sn = Math.sin(it.rot || 0), c = circle(0, 0, 1, 20).map(([a, b]) => { const u = a * (it.n?.[0] ? it.t / 2 : it.r * (it.sx || 1)), v = b * (it.n?.[1] ? it.t / 2 : it.ry || it.r); return [it.at[0] + u * cs - v * sn, it.at[1] + u * sn + v * cs]; }); return [{ kind: 'poly', layer: 'ornament', pts: [...c, c[0]].map(q => q.map(r1)) }]; }
    return [];
  });
  for (const e of o.env) if (tpl !== 'bed') {
    const [x0, y0] = e.min, [x1, y1] = e.max;
    let pts = [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]];
    if (e.arch) {   // a wall with a round-topped opening
      const a = x0 + e.arch.a, b = x0 + e.arch.b, ys = y0 + e.arch.ys, r = (b - a) / 2;
      const arc = Array.from({ length: 25 }, (_, i) => [a + r - r * Math.cos(Math.PI * i / 24), ys + r * Math.sin(Math.PI * i / 24)]);
      pts = [[x0, y0], [a, y0], ...arc, [b, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]];
    }
    members2d.push({ kind: 'poly', layer: 'site', pts });
  }
  const runMm = tpl === 'bed' ? p.width : list.reduce((a, pt) => a + (pt.p.length || 0), 0);
  // a part of another kind (a gate next to a fence …) adds its own first summary line; returns add one line
  const extraLines = li => [
    ...list.slice(1).filter(pt => !pt.ret).map(pt => summary(pt.tpl, pt.p, o, li)[0]),
    ...(list.some(pt => pt.ret) ? [(li ? 'Returns to the wall: ' : 'Странични връщания до стената: ') + list.filter(pt => pt.ret).length + ' × ' + (p.returns / 1000).toLocaleString(li ? 'en-GB' : 'bg-BG') + (li ? ' m' : ' м')] : []),
  ];
  const withParts = li => { const s = summary(tpl, list[0].p, o, li); s.splice(1, 0, ...extraLines(li)); return s; };
  return {
    tpl, params: { template: tpl, ...p },
    items: o.items, env: o.env, dims: dims(tpl, p, list, o), scene: tpl === 'bed' ? 'room' : tpl === 'railing' ? 'balcony' : 'yard',
    cutList: [...cutList.map(c => ({ ...c, profile: c.profileName })), ...o.plates.values()],
    welds: o.welds, cuts,
    bom: {
      template: tpl, pattern: p.pattern, finish: p.finish, lengthMm: runMm,
      lines: cutList.map(c => ({ profile: c.profile, len: c.len, qty: c.qty, bent: c.bent })),
      sheets: o.sheets, welds: o.welds, cuts, extras: o.extras, footings: o.footings,
    },
    summary: withParts(0),          // Bulgarian — goes to the Shop Owner and the DXF
    summaryLocal: withParts(langIndex),
    members2d,
  };
}

/** Small SVG preview of a pattern for the picker. */
export function patternSvg(pattern, cfg, tpl) {
  const base = defaults(tpl, cfg);
  const p = { ...base, pattern, gap: 90 };
  const o = new Builder(cfg.profiles);
  const fw = 30;
  o.items.push({ kind: 'bar', a: [0, fw / 2, 0], b: [600, fw / 2, 0], w: fw });
  let topF = null;
  if (pattern === 'arch') topF = arcFn(0, 600, 300, 400 - fw / 2);
  if (pattern === 'invarch') topF = arcFn(0, 600, 400 - fw / 2, 300);
  if (topF) o.items.push({ kind: 'poly', pts: sample(topF, 0, 600), w: fw });
  else o.items.push({ kind: 'bar', a: [0, pattern === 'spears' ? 320 : 400 - fw / 2, 0], b: [600, pattern === 'spears' ? 320 : 400 - fw / 2, 0], w: fw });
  infill(o, p, { xa: 0, xb: 600, ya: fw, yb: (pattern === 'spears' ? 320 : 400) - fw, top: topF ? x => topF(x) - fw / 2 : pattern === 'spears' ? () => 360 : null }, 0);
  const sw = it => Math.max(6, (it.w || 10) * 0.8);
  const parts = o.items.map(it => {
    if (it.kind === 'bar') return `<line x1="${it.a[0]}" y1="${400 - it.a[1]}" x2="${it.b[0]}" y2="${400 - it.b[1]}" stroke-width="${sw(it)}"/>`;
    if (it.kind === 'poly') return `<polyline fill="none" points="${it.pts.map(q => `${q[0].toFixed(1)},${(400 - q[1]).toFixed(1)}`).join(' ')}" stroke-width="${sw(it)}"/>`;
    if (it.kind === 'plate') return `<rect x="${it.min[0]}" y="${400 - it.max[1]}" width="${it.max[0] - it.min[0]}" height="${it.max[1] - it.min[1]}" fill="currentColor" opacity=".55"/>`;
    if (it.kind === 'cone') return `<polygon points="${it.at[0] - 14},${400 - it.at[1]} ${it.at[0]},${400 - it.at[1] - 40} ${it.at[0] + 14},${400 - it.at[1]}" fill="currentColor"/>`;
    return '';
  });
  return `<svg viewBox="-20 -20 640 440" stroke="currentColor" stroke-linecap="square">${parts.join('')}</svg>`;
}
