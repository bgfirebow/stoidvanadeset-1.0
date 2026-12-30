"""Builds the site's 3D models in Blender from shapes/<id>.json (exported from the site's own measured designs).

  blender -b --factory-startup --python make.py -- [ids ...] [--no-render] [--draft] [--out DIR] [--jobs N]
Without ids it builds all of them except b-knot, which has its own script: b-knot/build.py.
Writes wwwroot/models/<id>.glb (the same file for computers and phones), the editable <id>.blend and a preview picture in OUT.
"""
import warnings; warnings.simplefilter("ignore")
import bpy, json, math, os, struct, sys, time, collections, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import forge, masonry, bedding, glb
from forge import Kit, A
from styles import STYLE
MODELS = os.path.join(D, '..', 'wwwroot', 'models')

MATS = {'steel': ((.045, .05, .058), .35, .5), 'bronze': ((.39, .13, .058), .7, .4), 'stone': ((1, 1, 1), 0, .95), 'mattress': ((.9, .88, .84), 0, 1), 'linen': ((.77, .72, .61), 0, 1), 'pillow': ((.96, .95, .92), 0, 1), 'slats': ((.43, .25, .11), 0, .9), 'upholstery': ((.04, .04, .045), 0, 1)}

def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]

# ---- the ironwork ----------------------------------------------------------------------------------------------------------------
def iron(k, d, st):
    items = d['items']; iw = collections.Counter(i['w'] for i in items if i['kind'] == 'bar' and i['layer'] == 'infill').most_common(1); iw = iw[0][0] if iw else 14
    groups = collections.OrderedDict(); rest = []
    for it in items:
        if 'g' in it: groups.setdefault(it['g'], []).append(it)
        else: rest.append(it)
    pts = lambda it: np.array(it.get('pts3') or [[*p, it['z']] for p in it['pts']], float); nrm = lambda it: it.get('n') or (0, 0, 1); mat = lambda it: 'bronze' if it.get('layer') == 'accent' and st.get('bronze', True) else 'steel'
    # every centre line, to know which ends of a scroll are free
    SA, SB, SW, SO = [], [], [], []
    for i, it in enumerate(items):
        if it['kind'] == 'bar': P = np.array([it['a'], it['b']], float)
        elif it['kind'] == 'poly': P = pts(it)
        else: continue
        SA.append(P[:-1]); SB.append(P[1:]); SW += [max(it['w'], 6)] * (len(P) - 1); SO += [id(it)] * (len(P) - 1)
    SA, SB, SW, SO = np.concatenate(SA), np.concatenate(SB), np.array(SW), np.array(SO)
    def free(p, it):
        d_ = SB - SA; t = np.clip(np.einsum('ij,ij->i', p - SA, d_) / np.maximum(np.einsum('ij,ij->i', d_, d_), 1e-9), 0, 1); r = np.linalg.norm(SA + d_ * t[:, None] - p, axis=1); r[SO == id(it)] = 1e9
        return (r - SW / 2 - it['w'] / 2).min() > 4
    get = lambda G, kind: next((i for i in G if i['kind'] == kind), None)
    for G in groups.values():
        a = G[0]
        if get(G, 'cone') and any('tip' in i for i in G):
            c = get(G, 'cone'); x, y, z = c['at']; kind = st.get('tip') or a.get('tip') or 'spear'; w = st.get('tipw', iw)
            if kind == 'balltop':     # a cast spear: flared foot, long point with a small ball on it (photo 1082)
                L = c['h'] * 1.04; R = st.get('tipR', 15); k.lathe([(R * .5, -2), (R * .8, 0), (R * 1.0, L * .07), (R * .96, L * .15), (R * .66, L * .36), (R * .36, L * .60), (R * .20, L * .84), (R * .20, L * .885), (R * .32, L * .925), (R * .32, L * .965), (.1, L)], (x, y, z), seg=k.lod(12, 6), ang=50)
            elif kind == 'lily': forge.lily(k, x, y - 10, z, c['h'] * 1.02, w)
            else:
                leaf = a['tip'] == 'leaf'; L = c['h'] / .7 if leaf else c['h']; y = y - .3 * L if leaf else y; R = c['r'] * (1.05 if leaf else .72)
                if kind == 'pyramid': forge.pyramid(k, x, y, z, L, st.get('tipR', R), w)
                else: forge.blade(k, x, y, z, L, st.get('tipR', R), w, veins=kind == 'veined', **st.get('blade', {}))
        elif 'collar' in a:
            for b in G:
                if b['kind'] != 'ball': continue
                kd = st.get('collar', 'ball'); kd = kd if isinstance(kd, str) else kd[0] if b.get('ry', 0) > b['r'] * 1.4 else kd[1]; h = b.get('ry') or b['r'] * 1.25
                forge.collar(k, b['at'], b['r'], h, iw, kd, st.get('collarSquare', 0))
        elif 'finial' in a: finial(k, G, get, mat(a))
        elif 'cast' in a:
            if a['cast'] == 'long': b = get(G, 'disc')['at']; W = a['size']; forge.longcast(k, (b[0], b[1], b[2] - 3), W * st.get('castW', 1), W * .30 * st.get('castH', 1), mat(a))
            else: b = get(G, 'ball')['at']; s = st.get('corner', 1); S = 88 * s; e = 62 - st.get('cornerIn', 0); forge.cornercast(k, (b[0] - a['dir'][0] * e, b[1] - a['dir'][1] * e, b[2] - 6), S, *a['dir'], mat(a))
        elif 'lock' in a:
            if st.get('nolock'): continue
            p = get(G, 'plate'); lo, hi = A(*p['min']), A(*p['max']); m = (lo + hi) / 2; hw, hh = (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2; orn = st.get('lock', False)
            if hw > 100: [forge.lock(k, (m[0] + s * hw * .55, m[1], lo[2]), hw * .42, hh, -s if s < 0 else 1, True) for s in (1, -1)]
            else: forge.lock(k, (m[0], m[1], lo[2]), hw * (1 if orn else .62), hh * (1 if orn else .8), a['lock'], orn)
    # rosettes swallow the balls drawn around them
    balls = [i for i in rest if i['kind'] == 'ball']; gone = set()
    for it in rest:
        if it['kind'] != 'disc': continue
        at, n, R = A(*it['at']), nrm(it), it['r']
        if it.get('sx'): forge.leaf(k, at, 2 * R * st.get('leafL', 1), 2 * R * it['sx'] * st.get('leafW', 1), (it.get('rot') or 0) - math.pi / 2 + st.get('leafTurn', math.pi), n, st.get('lobes', 0), mat=mat(it)); continue
        if it['layer'] == 'posts': k.lathe([(R * .3, -18), (R, -16), (R, -8), (R * .8, -5), (R * .8, 5), (R, 8), (R, 16), (R * .3, 18)], at, n); continue
        for b in balls:
            v = A(*b['at']) - at
            if id(b) not in gone and abs(v @ A(*n)) < 22 and np.linalg.norm(v) < R * 1.35 + 4: gone.add(id(b)); R = max(R, float(np.linalg.norm(v - A(*n) * (v @ A(*n)))) + b['r'] * .9)
        R *= st.get('rose', 1)
        if it['layer'] == 'accent' and R > 40 and st.get('roseR'): R = st['roseR']
        if it['layer'] == 'accent' and R > 40: forge.bigrose(k, at - A(*n) * 4, R, n, mat(it))
        else: forge.rosette(k, at, R, n, st.get('petals', 12 if R > 22 else 8 if R > 15 else 5), mat(it))
    for b in balls:
        if id(b) in gone: continue
        x, y, z = b['at']; r = b['r']
        if b.get('ry'): c = st.get('clamp', 1); forge.clamp(k, (x, y, z), max(iw / 2 + 5, r * c), b['ry'] * .62, iw / 2 + 2.5)
        elif r >= 20 and b['layer'] == 'ornament': k.lathe([(r * .5, -r * 1.12), (r * .72, -r * 1.05), (r * .72, -r * .96), (r * .5, -r * .88)] + [(r * math.cos(q), r * math.sin(q)) for q in np.linspace(-1.05, math.pi / 2, k.lod(9, 5))], (x, y, z), ang=60, seg=k.lod(18, 8))
        elif st.get('knobs') == 'band': forge.clamp(k, (x, y, z), max(iw / 2 + 4, r * .95), r * .8, iw / 2 + 3)
        else: k.ball((x, y, z), r)
    # bars: pieces that continue each other become one bar
    runs = []
    for it in rest:
        if it['kind'] != 'bar': continue
        a, b = A(*it['a']), A(*it['b'])
        if np.linalg.norm(b - a) < .5: continue
        key = (it['w'], it['d'], it['round'], it['layer'], tuple(nrm(it))); u = (b - a) / np.linalg.norm(b - a)
        if runs and runs[-1][0] == key and np.linalg.norm(runs[-1][1][-1][1] - a) < .6 and runs[-1][2] @ u > .9999: runs[-1][1].append((a, b, it.get('twist', False))); continue
        runs.append((key, [(a, b, it.get('twist', False))], u, it))
    H = st.get('hammer', {})
    for (w, d_, rnd, layer, n), segs, u, it in runs:
        if layer == 'frame': segs = [(a, b, False) for a, b, _ in segs]   # one turn over a whole stile is no twist; ribbed frames use st['ropes'] / st['hammer']
        if st.get('ropes') and layer == 'frame' and it.get('role') in st['ropes']: L = np.linalg.norm(segs[-1][1] - segs[0][0]); m = max(1, round(L / st.get('ropePitch', 160))); a = segs[0][0]; segs = [(a + u * L * i / m, a + u * L * (i + 1) / m, True) for i in range(m)]
        if layer == 'frame' and it.get('role') in st.get('beads', []):     # a flat rail with a beaded edge above and below (photo 1082)
            up = np.cross(A(*n), u); L = np.linalg.norm(segs[-1][1] - segs[0][0]); a, b = segs[0][0], segs[-1][1]; e = w / 2 - 4.5; k.bar([(a, b, False)], w - 15, d_, rnd, n)
            for s_ in (1, -1):
                if k.phone: k.bar([(a + up * s_ * e, b + up * s_ * e, False)], 9, 9, False, n); continue
                m = round(L / 14); q = np.array([[0, 1], [1, 0], [0, -1], [-1, 0]]); k.loft([[a + up * s_ * e + (b - a) * i / m + (up * y + A(*n) * z) * (6.4 if i % 2 else 4) for y, z in q] for i in range(m + 1)], ang=70)
            continue
        k.bar(segs, w, d_, rnd, n, H.get(it.get('role'), H.get(layer, 0)))
        if it.get('hinge') and not st.get('nohinge'):
            lo, hi = sorted((segs[0][0][1], segs[-1][1][1]))
            for f in (.14, .84): forge.hinge(k, segs[0][0][0] + it['hinge'] * w / 2, lo + (hi - lo) * f, segs[0][0][2], w, it['hinge'])
    for it in rest:
        if it['kind'] != 'poly': continue
        P = pts(it); n = nrm(it); role = it.get('role', '')
        if role == 'Копие': forge.blade_on(k, P[0], P[2], iw * 1.25, iw, n); continue
        if it.get('feather'): forge.plume(k, P, it['feather'], n, mat(it)); continue
        closed = np.linalg.norm(P[0] - P[-1]) < .01; e = st.get('ends', {}); e = e.get(role, e.get('*', 'taper')) if isinstance(e, dict) else e
        end = (None, None) if closed or it['layer'] in ('frame', 'posts', 'infill') and not it['round'] else tuple(e if free(p, it) else None for p in (P[0], P[-1]))
        w, dd = it['w'], it['d']
        if role == 'Рамка на поле' and st.get('fieldRope'):   # two twisted bars around a panel, right at the frame
            c = P.mean(0); g = 31
            for j in (0,) if k.phone else (0, 1):
                Q = P + np.sign(P - c) * A(1, 1, 0) * (g - j * 15); Q[:, 2] += 1
                for a, b in zip(Q[:-1], Q[1:]): L = np.linalg.norm(b - a); m_ = 1 if k.phone else max(1, round(L / 75)); u = (b - a) / m_; k.bar([(a + u * i, a + u * (i + 1), not k.phone) for i in range(m_)], 12, 12, False, n)
            continue
        k.curve(P, w * st.get('ornW', 1) if it['layer'] == 'ornament' and not it['round'] else w, dd, it['round'], n, end, H.get('orn' if it['layer'] in ('ornament', 'accent') else 'wave' if it['layer'] == 'infill' else it['layer'], 0), mat(it), corner=it.get('corner', 48))
    for it in rest:
        if it['kind'] == 'cone':
            x, y, z = it['at']; w = it['r'] * 4 / 3; k.lathe([(w * .72, 0), (w * .72, 4), (w * .3, 15)], (x, y, z), seg=4, ang=30); k.lathe([(9, 0), (13, 4), (13, 9), (9, 13)], (x, y + 12, z)); forge.blade(k, x, y + 20, z, it['h'] - 20, it['r'] * .62, 14)
        elif it['kind'] == 'plate':
            lo, hi = A(*it['min']), A(*it['max']); s = hi - lo
            if it['layer'] == 'infill' and s[1] <= 4: continue            # the small cap on a plain bar end is part of the bar here
            if it.get('clamp'): forge.clamp(k, (lo + hi) / 2, *(s / 2)); continue
            if it['layer'] == 'ornament': m = (lo + hi) / 2; k.lathe([(9, -15), (14, -13), (15.5, -8), (15.5, 8), (14, 13), (9, 15)], m, (1, .35 * np.sign(-m[0]), 0)); continue
            if it['layer'] == 'posts' and s[1] < 16: (forge.plate_foot(k, lo, hi, 40, st.get('shoe', False)) if lo[1] < 60 or not s[0] > 60 else k.box(lo, hi))
            else: k.box(lo, hi)

def finial(k, G, get, mat='steel'):
    f = G[0]['finial']; b = get(G, 'ball')
    if f == 'ball':
        x, y, z = b['at']; r = b['r']; y0 = get(G, 'disc')['at'][1] - 6; R = get(G, 'disc')['r']; h = y - y0
        k.lathe([(R * .82, 0), (R * 1.02, 2), (R * 1.02, 8), (R * .72, 12), (max(R * .6, r * .5), max(13, h - r * .9))] + [(r * math.cos(q), h + r * math.sin(q)) for q in np.linspace(-.95, math.pi / 2, k.lod(10, 5))], (x, y0, z), seg=k.lod(20, 9), ang=58)
    elif f == 'knob': x, y, z = b['at']; r = b['r'] / .6 * .5; y0 = y - .45 * b['r'] / .6; k.lathe([(r, 0), (r * 1.16, 2), (r * 1.2, 7), (r * 1.12, 11), (r * 1.1, 14), (r * .98, 21), (r * .7, 27), (r * .3, 30.5), (.1, 31.5)], (x, y0, z), seg=k.lod(20, 9), ang=40)
    elif f == 'cap':
        p = get(G, 'plate'); lo, hi = A(*p['min']), A(*p['max']); x, z = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2; w = (hi[0] - lo[0]) / 2 * math.sqrt(2); y = lo[1]
        k.lathe([(w * .7, -34), (w * .86, -30), (w * .86, -24), (w * .7, -20)], (x, y, z), seg=4, ang=30); k.lathe([(w * .72, 0), (w, 5), (w, 15), (w * .62, 24), (w * .50, 30), (w * .66, 38), (w * .60, 44), (w * .16, 66), (w * .02, 72)], (x, y, z), seg=4, ang=30)
    elif f == 'dome':     # the domed cap of a square upright (photo 1021)
        x, y, z = b['at']; r = b['r'] / .95; w = r * math.sqrt(2); k.lathe([(w * 1.0, -8), (w * 1.12, -6), (w * 1.12, 0), (w * 1.0, 3), (w * .86, 9), (w * .55, 14), (w * .2, 16.5), (.1, 17)], (x, y, z), seg=4, ang=48)
    elif f == 'cup':      # a square cup flaring upwards, hollow (photo 1475)
        p = get(G, 'plate'); lo, hi = A(*p['min']), A(*p['max']); x, z = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2; w = (hi[0] - lo[0]) / 2 * math.sqrt(2); y = lo[1] - 44
        k.lathe([(w * .70, -10), (w * .80, -8), (w * .80, -2), (w * .52, 2), (w * .50, 8), (w * .58, 20), (w * .76, 34), (w * 1.0, 46), (w * 1.0, 49), (w * .90, 49), (w * .55, 28), (.1, 24)], (x, y, z), seg=4, ang=30, mat=mat)
    elif f == 'beehive':  # a tall cast knob with rings around it (photo 1493)
        x, y, z = b['at']; r = b['r']; y0 = y - 62; n = 9; P = [(r * .52, -26), (r * .78, -22), (r * .78, -14), (r * .56, -10), (r * .60, 0), (r * 1.02, 4), (r * 1.02, 10), (r * .74, 14)]
        for i in range(n): t = i / (n - 1); R = r * (.80 + .22 * math.sin(math.pi * (t * .8 + .1))); a = 18 + i * 9.6; P += [(R * .88, a), (R, a + 2.6), (R, a + 6.4), (R * .88, a + 9)]
        P += [(r * .72, 107), (r * .5, 113), (r * .2, 116), (.1, 116.5)]
        if k.phone: P = [(r * .52, -26), (r * .78, -18), (r * .58, -8), (r * 1.02, 6), (r * .8, 16), (r * .98, 50), (r * .9, 96), (r * .5, 113), (.1, 116.5)]
        k.lathe(P, (x, y0, z), seg=k.lod(22, 9), ang=46)
    elif f == 'drop': x, y, z = b['at']; r, h = b['r'], b['ry']; k.lathe([(r * .8, -h * .95), (r * .62, -h * .7), (r * .86, -h * .25), (r * 1.08, h * .22), (r * 1.0, h * .62), (r * .7, h * .92), (r * .25, h * 1.06), (.1, h * 1.08)], (x, y, z), seg=k.lod(16, 8), ang=60)
    elif f == 'crook':
        P = next(i for i in G if i['kind'] == 'poly'); Q = np.array([[*p, P['z']] for p in P['pts']], float); s = np.sign(Q[-1, 0] - Q[0, 0]); at = A(*b['at'])
        k.curve(np.r_[Q, [Q[-1] + A(s * 9, -7, 0)]], P['w'], P['d'], True, end=(None, 'taper')); forge.leaf(k, at + A(s * 4, 3, 0), 52, 26, -.5 if s > 0 else math.pi + .5, curl=.5)

# ---- Blender objects, file, picture ------------------------------------------------------------------------------------------------
def material(n):
    if n in bpy.data.materials: return bpy.data.materials[n]
    c, m, r = MATS[n]; x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = m; b.inputs['Roughness'].default_value = r
    if n == 'stone': a = x.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; x.node_tree.links.new(a.outputs['Color'], b.inputs['Base Color'])
    return x

def objects(k, col, limit=65000):
    out = []
    for m, ps in k.parts.items():
        lots = [[]]; size = 0
        for p in ps:
            if size + len(p[0]) > limit and lots[-1]: lots.append([]); size = 0
            lots[-1].append(p); size += len(p[0])
        for lot in lots:
            off = np.r_[0, np.cumsum([len(p[0]) for p in lot])]; V = np.concatenate([p[0] for p in lot]) / 1000; N = np.concatenate([p[1] for p in lot]); T = np.concatenate([p[2] + o for p, o in zip(lot, off)])
            V = np.c_[V[:, 0], -V[:, 2], V[:, 1]]; N = np.c_[N[:, 0], -N[:, 2], N[:, 1]]; me = bpy.data.meshes.new(m); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(T.size); me.loops.foreach_set('vertex_index', T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, T.size, 3)); me.update(calc_edges=True)
            me.polygons.foreach_set('use_smooth', np.ones(len(T), bool)); me.normals_split_custom_set_from_vertices(N); me.materials.append(material(m))
            if lot[0][3] is not None: c = np.concatenate([p[3] for p in lot]); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[c, np.ones(len(c))].ravel())
            o = bpy.data.objects.new(m, me); col.objects.link(o); out.append(o)
    return out

def parts_of(objs):
    """Blender meshes -> the parts glb.py works with (site axes, mm)."""
    out = {}
    for o in objs:
        me = o.data; me.calc_loop_triangles(); nv, nl, nt = len(me.vertices), len(me.loops), len(me.loop_triangles); V = np.empty(nv * 3, 'f4'); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); W = np.array(o.matrix_world); V = V @ W[:3, :3].T + W[:3, 3]
        L = np.empty(nt * 3, 'i4'); me.loop_triangles.foreach_get('loops', L); lv = np.empty(nl, 'i4'); me.loops.foreach_get('vertex_index', lv); N = np.empty(nl * 3, 'f4'); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3)[L]; P = V[lv[L]]; P = np.c_[P[:, 0], P[:, 2], -P[:, 1]] * 1000; N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; C = None
        if 'Col' in me.color_attributes: C = np.empty(nv * 4, 'f4'); me.color_attributes['Col'].data.foreach_get('color', C); C = C.reshape(-1, 4)[lv[L], :3].astype(float)
        _, ix, inv = np.unique(np.c_[np.round(P * 50), np.round(N * 60)].astype('i8'), axis=0, return_index=True, return_inverse=True); out.setdefault(me.materials[0].name, []).append((P[ix].astype(float), N[ix].astype(float), inv.reshape(-1, 3), None if C is None else C[ix]))
    return out

def render(path, objs, d, res=(1500, 1000), view='3d', zoom=None):
    from mathutils import Vector
    sc = bpy.context.scene; P = np.concatenate([np.array([o.matrix_world @ v.co for v in list(o.data.vertices)[::7]]) for o in objs if o.data.materials[0].name in ('steel',)]); lo, hi = P.min(0), P.max(0); lo[2] = max(0, lo[2]); c = Vector((lo + hi) / 2); W, Dp, Hh = (hi - lo)[0] + .5, (hi - lo)[1], (hi - lo)[2] + .35
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); cam.sensor_width = 36; cam.lens = 50; cam.clip_end = 200; hf = 2 * math.atan(18 / 50); vf = 2 * math.atan(math.tan(hf / 2) * res[1] / res[0]); fw = max(W, W * .8 + Dp * .6) if view == '3d' else W; dist = max(fw / 2 / math.tan(hf / 2), Hh / 2 / math.tan(vf / 2)) + .3
    if zoom: c = Vector(zoom[:3]); dist = zoom[3]
    co.location = c + (Vector((.45, -.85, .3)) if view == '3d' else Vector((0, -1, .03))) * dist; co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
    if 'sun' not in bpy.data.objects:
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = 3.4; l.angle = .05; so = bpy.data.objects.new('sun', l); so.rotation_euler = (math.radians(42), math.radians(24), 0); sc.collection.objects.link(so); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.74, .80, .86, 1); bg.inputs[1].default_value = .75
        bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -3 if d['scene'] == 'balcony' else -.001)); g = bpy.context.object; g.name = 'ground'; gm = bpy.data.materials.new('ground'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .25, .16, 1) if d['scene'] == 'room' else (.27, .31, .16, 1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.data.materials.append(gm)
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = path; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(co)

def welds(k, d, st):
    """Weld seams: where the cut end of a bar meets the side of another one, and where a scroll lies against its neighbour."""
    L, E = [], []; ow = st.get('ornW', 1)      # every bar as a line; which of its ends are cut
    for i in d['items']:
        if i['kind'] == 'bar': L.append((A(i['a'], i['b']), i['w'], i['d'], bool(i['round']), A(*(i.get('n') or (0, 0, 1))))); E.append((1, 1) if i['layer'] != 'posts' else (0, 0))
        elif i['kind'] == 'poly' and not i.get('feather'):
            P = np.array(i.get('pts3') or [[*p, i['z']] for p in i['pts']], float); P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .05]]
            if len(P) > 1: L.append((P, i['w'] * (ow if i['layer'] == 'ornament' and not i['round'] else 1), i['d'], bool(i['round']), A(*(i.get('n') or (0, 0, 1))))); shut = np.linalg.norm(P[0] - P[-1]) < 1; E.append((0, 0) if shut else (1, 1))
    if not L: return 0
    A_ = np.concatenate([q[0][:-1] for q in L]); B_ = np.concatenate([q[0][1:] for q in L]); own = np.concatenate([[i] * (len(q[0]) - 1) for i, q in enumerate(L)]); D_ = B_ - A_; l2 = np.maximum((D_ ** 2).sum(1), 1e-9); hw = np.array([(q[1] + q[2]) / 4 for q in L])[own]; m = 0
    ends = [(i, e) for i, q in enumerate(L) for e in (0, 1) if E[i][e] and min(q[1], q[2]) >= 6]
    for i, e in ends if len(ends) < 2400 else []:
        P, w, dd, rnd, n = L[i]; p, q = (P[0], P[1]) if e == 0 else (P[-1], P[-2]); u = p - q; u = u / (np.linalg.norm(u) + 1e-9)
        if np.linalg.norm(np.diff(P, axis=0), axis=1).sum() < 40: continue
        t = np.clip(((p - A_) * D_).sum(1) / l2, 0, 1); r = np.linalg.norm(A_ + D_ * t[:, None] - p, axis=1) - hw; r[own == i] = 1e9; j = int(r.argmin()); o = L[own[j]][0]
        if r[j] > 1.5 or abs(D_[j] @ u) / math.sqrt(l2[j]) > .5: continue
        f = A_[j] + D_[j] * t[j]
        if min(np.linalg.norm(f - o[0]), np.linalg.norm(f - o[-1])) < hw[j] * 1.1 and np.linalg.norm(o[0] - o[-1]) > 1: continue      # a corner, not a tee
        c = p - u * max(0., -r[j]); h = min(2.8, .2 * min(w, dd)); sec = k.section(w, dd, rnd); g = np.random.RandomState(i * 2 + e)
        R_ = [c + u * 1.2, c, c - u * h * .45, c - u * h]; f = [A(1 + 2 * h * s_ / w, 1 + 2 * h * s_ / dd) for s_ in (1, 1, .62, -.02)]
        k.sweep(R_, np.stack([sec * v * (1 + (g.uniform(-.035, .035, len(sec)) if 0 < s_ < 3 else np.zeros(len(sec))))[:, None] for s_, v in enumerate(f)]), n if abs(n @ u) < .9 else (1, 0, 0) if abs(u[0]) < .9 else (0, 1, 0), cap=None, ang=65); m += 1
    return m, forge.touches(k, L)

def build(d, k, st):
    iron(k, d, st)
    if d['tpl'] == 'bed': bedding.make(k, d, st, lin)
    else: masonry.make(k, d, st, lin)

if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; out = argv[argv.index('--out') + 1] if '--out' in argv else os.path.join(D, 'preview'); os.makedirs(out, exist_ok=True); os.makedirs(MODELS, exist_ok=True)
    ids = [a for a in argv if not a.startswith('--') and a != out and not a.isdigit()] or [f[:-5] for f in sorted(os.listdir(D + '/shapes')) if f != 'b-knot.json']; draft = '--draft' in argv; dest = out if draft else MODELS
    if '--jobs' in argv:      # several Blenders side by side
        import subprocess
        n = int(argv[argv.index('--jobs') + 1]); ids.sort(key=lambda i: -os.path.getsize(f'{MODELS}/{i}.glb') if os.path.exists(f'{MODELS}/{i}.glb') else 0); keep = [a for a in argv if a in ('--draft', '--no-render')] + ['--out', out]
        P = [subprocess.Popen([bpy.app.binary_path, '-b', '--factory-startup', '--python', os.path.abspath(__file__), '--', *ids[i::n], *keep], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') for i in range(min(n, len(ids)))]
        for p in P: t = p.communicate()[0]; print('\n'.join(l for l in t.splitlines() if l.startswith(('OK', 'Traceback', '  File', '    ')) or 'Error' in l), flush=True); p.returncode and print('FAILED: a Blender stopped early')
        ids = []
    for name in ids:
        t0 = time.time(); d = json.load(open(f'{D}/shapes/{name}.json', encoding='utf-8')); st = STYLE.get(name, {}); bz = (d['params'].get('site') or {}).get('bronze'); MATS['bronze'] = (tuple(lin(bz or '#a86544')), .7, .4); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
        k = Kit(); k.fine = True; k.leaf_e = st.get('leafFine', 1); build(d, k, st); nw = welds(k, d, st); objs = objects(k, sc.collection); kb, tri, info = glb.finish(f'{dest}/{name}.glb', k.parts, d['env'], MATS, ground=d['scene'] != 'balcony')
        if '--no-render' not in argv:
            material('steel').node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(d['color']), 1)
            for v in ('3d', 'front'): render(f'{out}/{name}_{v}.jpg', objs, d, view=v)
            for i, z in enumerate(st.get('zoom', [])): render(f'{out}/{name}_z{i}.jpg', objs, d, view='front', zoom=z)
        if not draft and os.path.isdir(D + '/scenes'): bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{D}/scenes/{name}.blend', compress=True)
        print('OK', name, f'{kb} KB {tri} tri', info, 'welds', nw, 's', round(time.time() - t0, 1), flush=True)
