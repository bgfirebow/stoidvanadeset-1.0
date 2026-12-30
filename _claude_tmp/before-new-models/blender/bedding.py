"""Mattress, cover and pillows of the beds. The cloth was dropped over the b-knot bed once (b-knot/bedding.py, saved in bed_full.blend);
all the shop's beds take the same 160 x 200 mattress, so the other beds reuse it at their own height. Slats and upholstery are built here."""
import bpy, math, os, numpy as np
from forge import A
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'b-knot', 'bed_full.blend'); HAVE = {}
def cloth(phone):
    """name -> (points in site mm, triangles) of the saved bedding; the phone version is thinned out."""
    if phone in HAVE: return HAVE[phone]
    with bpy.data.libraries.load(SRC) as (src, dst): dst.objects = [n for n in src.objects if n.startswith(('mattress', 'cover', 'pillow'))]
    out = {}
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)
        if phone: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = .10 if o.name.startswith('cover') else .16 if o.name.startswith('pillow') else .5
        dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T)
        V = V.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; out[o.name.split('.')[0]] = (np.c_[V[:, 0], V[:, 2], -V[:, 1]] * 1000, T.reshape(-1, 3)); bpy.data.objects.remove(o)
    HAVE[phone] = out; return out

def make(k, d, st, lin):
    env = {}
    for e in d['env']: env.setdefault(e['type'], []).append(e)
    src = cloth(k.phone); m = env['mattress'][0]; top, low = m['max'][1], m['min'][1]; dz = m['min'][2] - 38; end = m['max'][2]
    foot = d['params'].get('footHeight', 0) > 0; V, T = src['mattress']; W = V.copy(); W[:, 1] = low + (V[:, 1] - 203) / 222 * (top - low); W[:, 2] += dz; k.add(W, [T], 'mattress', 60, solid=False)
    V, T = src['cover']; W = V.copy(); W[:, 1] += top - 425; W[:, 2] += dz
    if foot: b = end - 14; W[:, 2] = np.where(W[:, 2] > b, b + (W[:, 2] - b) * .10, W[:, 2])   # tucked in at the footboard
    k.add(W, [T], 'linen', 80, solid=False)
    for n in ('pillow0', 'pillow1'):
        V, T = src[n]; W = V.copy(); W[:, 1] += top - 425; W[:, 2] += dz + st.get('pillowZ', 0); k.add(W, [T], 'pillow', 80, solid=False)
    for e in env.get('slats', []):
        lo, hi = e['min'], e['max']; n = 14; p = (hi[2] - lo[2]) / n
        for i in range(n): k.box((lo[0], lo[1], lo[2] + i * p + p * .18), (hi[0], hi[1], lo[2] + (i + 1) * p - p * .18), 'slats', 3)
    for e in env.get('upholstery', []): padded(k, e['min'], e['max'], st)

def padded(k, lo, hi, st):
    """An upholstered headboard: soft edges, tufted with buttons when st['tuft'] = (columns, rows)."""
    lo, hi = A(*lo), A(*hi); w, h, t = hi - lo; nx, ny = k.lod((72, 84), (18, 20)); X, Y = np.meshgrid(np.linspace(0, w, nx + 1), np.linspace(0, h, ny + 1)); e = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); r = 45.; edge = np.sqrt(np.clip(1 - (1 - np.clip(e / r, 0, 1)) ** 2, 0, 1)); Z = t * (.35 + .65 * edge); B = []
    if st.get('tuft'):
        c, q = st['tuft']; px, py = w / c, h / q; dip = np.zeros_like(X)
        for j in range(q * 2 + 1):
            for i in range(c + 1):
                bx, by = (i + (.5 if j % 2 else 0)) * px, j * py / 2
                if 30 < bx < w - 30 and 30 < by < h - 30: d2 = ((X - bx) / 34) ** 2 + ((Y - by) / 34) ** 2; dip = np.maximum(dip, np.exp(-d2 / 2)); B.append((lo[0] + bx, lo[1] + by))
        u, v = X / px + Y / py, X / px - Y / py; f = lambda s_: np.exp(-((s_ - np.round(s_)) / .07) ** 2); Z = Z + 14 - 9 * np.maximum(f(u), f(v)) * edge - 14 * dip
    if st.get('channels'): Z = Z - 11 * np.exp(-(np.min([np.abs(lo[1] + Y - c) for c in st['channels']], 0) / (16 if not k.phone else 40)) ** 2) * edge
    P = np.stack([lo[0] + X, lo[1] + Y, lo[2] + Z], -1).reshape(-1, 3); i = (np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)[None]).ravel(); F = np.stack([i, i + 1, i + nx + 2, i + nx + 1], 1); k.add(P, [F], 'upholstery', 75, solid=False); k.box((lo[0], lo[1], lo[2]), (hi[0], hi[1], lo[2] + t * .36), 'upholstery', 3)
    for x, y in B: k.lathe([(9, 0), (8, 4), (4, 6.5), (.1, 7)], (x, y, lo[2] + t - 2), (0, 0, 1), seg=k.lod(10, 5), mat='upholstery')
