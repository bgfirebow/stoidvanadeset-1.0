// Lamps, furniture, mirrors and small ironwork. Each one is made in Blender (blender/items/*.py) and has a fixed size: its sizes, description,
// cut list and centre lines are in /models/<id>.json. Here they take the same form as the output of build() in model.js.
import { COLORS } from './model.js';

const loading = new Map(), loaded = new Map();

/** Reads the data of a design once per page. buildItem() works without it too, but then has only the weight and the size. */
export const loadItem = id => {
  if (!loading.has(id)) loading.set(id, fetch(new URL(`../../models/${id}.json`, import.meta.url))
    .then(r => { if (!r.ok) throw new Error(`${id}.json: ${r.status}`); return r.json(); })
    .then(d => { loaded.set(id, d); return d; }, e => { loading.delete(id); throw e; }));
  return loading.get(id);
};
export const itemLoaded = id => loaded.has(id);

const num = (v, li) => v.toLocaleString(li ? 'en-GB' : 'bg-BG', { maximumFractionDigits: 1 });
/** Width × height × depth in cm; a curtain rod is made to the width of the window, so it has no width here. */
export const itemSize = (preset, li) => preset.size.filter(Boolean).map(v => num(v / 10, li)).join(' × ') + (li ? ' cm' : ' см');

export function buildItem(preset, params, li = 0) {
  const d = loaded.get(preset.id) || { text: [[], []], cutList: [], bars: [], cut: [], dims: [], env: [], scene: 'room', welds: 0, steel: preset.kg / 7.85, view: [30, 14] };
  const lines = i => [
    ...(d.text[i].length ? d.text[i] : [(i ? 'Size: ' : 'Размери: ') + itemSize(preset, i)]),
    `${i ? 'Finish: Paint, Colour' : 'Покритие: Боя, Цвят'} RAL ${params.color} (${COLORS[params.color]?.[i + 1] || ''})`,
  ];
  // what hangs on a wall is drawn from its own lowest edge, not from the floor
  const low = Math.min(...d.bars.flatMap(b => b.p.map(q => q[1] - b.w / 2)), ...d.cut.flatMap(P => P.map(q => q[1]))), y0 = low > 50 ? Math.round(low) : 0;
  // seen from the front, or from the side what has almost no width (a single hook) and one of a pair of brackets
  const span = k => { const v = d.bars.flatMap(b => b.p.map(q => q[k])); return Math.max(...v) - Math.min(...v); }, side = d.pair || !d.cut.length && span(2) > 2 * span(0) ? 2 : 0, drawn = d.pair ? d.bars.filter(b => b.p[0][0] > 0) : d.bars;
  const flat = P => P.map(q => [q[side], q[1] - y0]).filter((q, i, a) => !i || q[0] !== a[i - 1][0] || q[1] !== a[i - 1][1]);
  const cuts = d.cutList.reduce((a, c) => a + c.qty, 0);
  return {
    tpl: 'item', params: { template: 'item', ...params },
    items: [...d.bars.map(b => ({ kind: 'poly', layer: 'frame', w: b.w, d: b.d, pts3: b.p })), ...d.cut.map(P => ({ kind: 'poly', layer: 'ornament', w: 4, d: 4, pts3: P }))],
    // white and light grey need a darker wall behind them
    env: d.env.map(e => ({ ...e, color: ['9010', '7035'].includes(params.color) ? '#a98d78' : undefined })), scene: d.scene, look: d.view, tex: d.tex ?? .45, rub: d.rub && (params.color === preset.color ? [...d.rub] : [null, d.rub[1] * .7]), pair: d.pair,
    dims: d.dims.map(m => ({ ...m, text: `${num(m.mm / 10, li)} ${li ? 'cm' : 'см'}` })),
    cutList: d.cutList, welds: d.welds, cuts,
    // the weight comes from the volume of the model, given as a 5 mm sheet: a design has bars of any section, not only those in the price list
    bom: { template: 'item', pattern: preset.cat, finish: params.finish, lengthMm: preset.size[0], lines: [], sheets: [[+(d.steel / 5).toFixed(4), 5]], welds: d.welds, cuts, extras: {}, footings: 0 },
    summary: lines(0), summaryLocal: lines(li),
    // the drawing; a bar that points at the viewer has no length there
    members2d: [
      ...drawn.map(b => ({ kind: b.p.length === 2 ? 'bar' : 'poly', layer: 'frame', w: b.w, pts: flat(b.p) })),
      ...d.cut.map(P => ({ kind: 'poly', layer: 'ornament', pts: flat(P) })),
    ].filter(m => m.pts.length > 1),
  };
}
