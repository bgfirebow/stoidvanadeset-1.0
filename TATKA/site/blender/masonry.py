"""Walls, pillars and slabs around the ironwork, after the photos: flagstones, bricks, ledge stone, cut blocks, render, mouldings.
Everything is one material ("stone") coloured per corner point, so the files need no pictures. Site axes, mm.
"""
import math, random, numpy as np
from forge import A
DEF = {'wall': '#c9c0b0', 'pillar': '#b9a58c', 'cap': '#d8d2c6', 'slab': '#b4afa6', 'facade': '#e9e1d2', 'coping': '#d8d2c6', 'track': '#8f8f8f'}

class Mason:
    def __init__(s, k, d, st, lin): s.k, s.d, s.st, s.lin = k, d, st, lin; s.rng = random.Random(7)
    def col(s, e, key=None): return (e.get('color') if key is None else None) or (s.d['params'].get('site') or {}).get(key or e['type']) or DEF[key or e['type']]
    def tint(s, h, j=.06): c = s.lin(h) if isinstance(h, str) else h; f = 1 + s.rng.uniform(-j, j); return [min(1, max(0, v * f)) for v in c]

    # ---- pieces ----
    def box(s, lo, hi, col, c=5): s.k.box(lo, hi, 'stone', c, s.lin(col) if isinstance(col, str) else col)
    def faces(s, lo, hi, which='fblr'):
        """The four upright faces: corner (bottom left seen from outside), direction to the right, outward normal, width."""
        x0, y0, z0 = lo; x1, y1, z1 = hi; F = {'f': (A(x0, y0, z1), A(1, 0, 0), A(0, 0, 1), x1 - x0), 'b': (A(x1, y0, z0), A(-1, 0, 0), A(0, 0, -1), x1 - x0), 'r': (A(x1, y0, z1), A(0, 0, -1), A(1, 0, 0), z1 - z0), 'l': (A(x0, y0, z0), A(0, 0, 1), A(-1, 0, 0), z1 - z0)}
        return [F[c] for c in which]
    def stones(s, face, polys, proud=8, bevel=5, ang=35):
        """polys: [(outline, colour, extra height)]: flat stones standing `proud` mm out of the face."""
        O, u, n, _ = face; V, F, C = [], [], []; y = A(0, 1, 0)
        for P, c, ex in polys:
            P = np.array(P, float); K = len(P); b = len(V); m = P.mean(0); h = proud + ex; at = lambda q, z: O + u * q[0] + y * q[1] + n * z
            if s.k.phone: V += [at(q, h) for q in P]; C += [c] * K; F += [(b, b + i, b + i + 1) for i in range(1, K - 1)]; continue
            r = np.linalg.norm(P - m, axis=1).max(); In = m + (P - m) * max(.5, 1 - bevel * 1.3 / r); dark = [v * .78 for v in c]
            V += [at(q, 0) for q in P] + [at(q, h) for q in In] ; C += [dark] * K + [c] * K; F += [(b + K, b + K + i, b + K + i + 1) for i in range(1, K - 1)]
            for i in range(K): j = (i + 1) % K; F += [(b + i, b + j, b + K + j), (b + i, b + K + j, b + K + i)]
        if F: s.k.add(np.array(V), [np.array(F)], 'stone', ang, np.array(C), solid=False)
    def bond(s, w, h, bw, bh, cols, joint=8, j=.06, ragged=0, grow=8, shift=.5, first=0):
        """Rows of blocks w x h; ragged > 0 mixes the lengths and heights like split stone."""
        r, ys = s.rng, [0]
        while ys[-1] < h - bh * .45: ys.append(ys[-1] + bh * (1 + r.uniform(-ragged, ragged) * .8))
        ys = [y * h / ys[-1] for y in ys]; out = []
        for i, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
            xs = [0]; x = bw * (shift if (i + first) % 2 else 1) if not ragged else bw * r.uniform(.3, 1)
            while x < w - bw * .22: xs.append(x); x += bw * (1 + r.uniform(-ragged, ragged))
            xs.append(w)
            for q, t in zip(xs[:-1], xs[1:]):
                x0 = q - grow if q == 0 else q + joint / 2; x1 = t + grow if t == w else t - joint / 2; y0, y1 = a + joint / 2, b - joint / 2
                if ragged: k = joint * .6; P = [(x0, y0 + r.uniform(0, k)), (x1, y0 + r.uniform(0, k)), (x1 - (r.uniform(0, k) if t < w else 0), y1 - r.uniform(0, k)), (x0, y1 - r.uniform(0, k))]
                else: P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
                out.append((P, s.tint(r.choice(cols), j), r.uniform(0, 14) if ragged else 0))
        return out
    def flags(s, w, h, size, cols, joint=14, grow=0):
        """Crazy paving: broken flagstones fitted together (cells around scattered points)."""
        r = s.rng; nx, ny = max(1, round(w / size)), max(1, round(h / size)); pts = [((i + .5 + r.uniform(-.38, .38)) * w / nx, (j + .5 + r.uniform(-.36, .36)) * h / ny) for i in range(nx) for j in range(ny)]; out = []
        for i, p in enumerate(pts):
            P = [(-grow, 0), (w + grow, 0), (w + grow, h), (-grow, h)]
            for q in sorted((q for q in pts if q is not p), key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)[:14]:
                dx, dy = q[0] - p[0], q[1] - p[1]; l = math.hypot(dx, dy); f = lambda v: (v[0] - (p[0] + q[0]) / 2) * dx / l + (v[1] - (p[1] + q[1]) / 2) * dy / l + joint / 2; Q = []
                for a, b in zip(P, P[1:] + P[:1]):
                    fa, fb = f(a), f(b)
                    if fa <= 0: Q.append(a)
                    if fa * fb < 0: t = fa / (fa - fb); Q.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                P = Q
                if len(P) < 3: break
            if len(P) >= 3: out.append((P, s.tint(r.choice(cols), .10), r.uniform(0, 4)))
        return out
    def sheet(s, face, h, col, step=260, hole=None):
        """A rendered face with the faint patchiness of real plaster or concrete."""
        O, u, n, w = face; c = np.array(s.lin(col) if isinstance(col, str) else col); m, q = (1, 1) if s.k.phone else (max(1, round(w / step)), max(1, round(h / step))); X, Y = np.meshgrid(np.linspace(0, w, m + 1), np.linspace(0, h, q + 1)); P = O + X.ravel()[:, None] * u + Y.ravel()[:, None] * A(0, 1, 0)
        f = 1 + s.st.get('patchy', .010) * (np.sin(X * .0061 + Y * .0043) + np.sin(X * .0027 - Y * .0089 + 2) + np.array([s.rng.uniform(-1, 1) for _ in range(X.size)]).reshape(X.shape)).ravel(); i = (np.arange(q)[:, None] * (m + 1) + np.arange(m)[None]).ravel()
        s.k.add(P, [np.stack([i, i + 1, i + m + 2, i + m + 1], 1)], 'stone', 50, np.clip(c * f[:, None], 0, 1), solid=False)
    def plain(s, lo, hi, col, top=True):
        lo, hi = A(*lo), A(*hi); c = 0 if s.k.phone else 6
        if s.k.phone or min(hi - lo) < 60: return s.box(lo, hi, col, 4)
        # chamfered corners, patchy faces
        x0, y0, z0 = lo; x1, y1, z1 = hi
        for O, u, n, w in s.faces(lo, hi): s.sheet((O + u * c, u, n, w - 2 * c), y1 - y0 - c, col)
        base = np.array(s.lin(col) if isinstance(col, str) else col); ring = lambda y, i: [[x0 + i, y, z1 - i], [x1 - i, y, z1 - i], [x1 - i, y, z0 + i], [x0 + i, y, z0 + i]]; oc = lambda y: [[x0 + c, y, z1], [x1 - c, y, z1], [x1, y, z1 - c], [x1, y, z0 + c], [x1 - c, y, z0], [x0 + c, y, z0], [x0, y, z0 + c], [x0, y, z1 - c]]
        V = np.array(oc(y0) + oc(y1 - c) + [p for q in ring(y1, c) for p in (q,)]); F3 = [(16, 17, 18), (16, 18, 19)] ; F = [(1, 2, 10, 9), (3, 4, 12, 11), (5, 6, 14, 13), (7, 0, 8, 15), (8, 9, 17, 16), (10, 11, 18, 17), (12, 13, 19, 18), (14, 15, 16, 19)]; F3 += [(9, 10, 17), (11, 12, 18), (13, 14, 19), (15, 8, 16)]
        if abs(y0) > 1: F += [(7, 6, 5, 4), (7, 4, 3, 0), (0, 3, 2, 1)]    # off the ground (balcony, lintel): its underside shows and casts the shadow
        s.k.add(V, [np.array(F), np.array(F3)], 'stone', 40, base, solid=False)
    def slabcap(s, lo, hi, col, slope=0):
        """A pillar cap: a chamfered slab, slope > 0 = a low pyramid on top."""
        s.box(lo, hi, col, 9)
        if slope: x0, _, z0 = lo; x1, y1, z1 = hi; i = 18; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; s.k.add(A([x0 + i, y1 - 1, z1 - i], [x1 - i, y1 - 1, z1 - i], [x1 - i, y1 - 1, z0 + i], [x0 + i, y1 - 1, z0 + i], [cx, y1 + slope, cz]), [np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])], 'stone', 10, s.lin(col), solid=False)

    # ---- the styles (st['masonry'] = {type: style}) ----
    def lay(s, e, how):
        lo, hi = e['min'], e['max']; w, h = hi[0] - lo[0], hi[1] - lo[1]; c = s.col(e); t = e['type']; ins = lambda v: ([lo[0] + v, lo[1], lo[2] + v], [hi[0] - v, hi[1], hi[2] - v]); kind = how if isinstance(how, str) else how['kind']; o = {} if isinstance(how, str) else how
        if kind in ('blocks', 'ledge', 'bricks'):
            p = o.get('proud', 8 if kind != 'ledge' else 6); a, b = ins(p); s.box(a, b, o.get('mortar', '#8d877c'), 1); b2 = [b[0], b[1], b[2]]
            for i, f in enumerate(s.faces(a, b2, 'fb' if t == 'wall' and not e.get('color') else 'fblr')): s.stones(f, s.bond(f[3], h - (0 if kind == 'ledge' else .5), o['bw'], o['bh'], o.get('cols', [c]), o.get('joint', 8), o.get('jit', .06), .35 if kind == 'ledge' else 0, p, .5, i // 2 if kind == 'blocks' else 0), p, o.get('bevel', 4), 100 if kind == 'ledge' else 35)
            if kind == 'ledge': s.box([lo[0], hi[1] - 6, lo[2]], [hi[0], hi[1], hi[2]], o['cols'][0], 2)
        elif kind == 'flags':
            a, b = ins(8); s.box(a, b, o.get('mortar', '#a79b84'), 1)
            for f in s.faces(a, b, 'fb'): s.stones(f, s.flags(f[3], h, o.get('size', 300), o['cols']), 8, 5)
        elif kind == 'quoins':   # brick corners with flagstones between them, courses `bh` high (photo 1073)
            a, b = ins(8); s.box(a, b, o['mortar'], 1); q, bh = o['bw'], o['bh']; n = round(h / bh); bh = h / n
            for f in s.faces(a, b):
                W = f[3]; R = []
                for i in range(n):
                    y0, y1 = i * bh + 5, (i + 1) * bh - 5
                    for x0, x1 in ((-8, q), (W - q, W + 8)): R.append(([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], s.tint(c, .10), 0))
                s.stones(f, R, 8, 4); O, u, nn, _ = f; s.stones((O + u * (q + 10), u, nn, W - 2 * q - 20), s.flags(W - 2 * q - 20, h, 260, o['cols'], 12), 5, 4)
        elif kind == 'roll':     # bricks on edge with a rounded front, laid across the wall (photo 1073)
            z0, z1, H = lo[2], hi[2], h; pro = lambda g: [[y, z] for y, z in ((0, z1 - g), (H * .35, z1 - g), (H * .72, z1 - 10 - g), (H * .93, z1 - 34), (H - g, z1 - 62), (H - g, z0 + 62), (H * .93, z0 + 34), (H * .72, z0 + 10 + g), (H * .35, z0 + g), (0, z0 + g))]
            s.box([lo[0], lo[1], z0 + 12], [hi[0], hi[1] - 12, z1 - 12], '#a08d78', 1); n = round(w / o.get('bw', 76)); bw = w / n; P = pro(0) if not s.k.phone else [pro(0)[i] for i in (0, 2, 4, 5, 7, 9)]
            for i in range(n): x0, x1 = lo[0] + i * bw + 5, lo[0] + (i + 1) * bw - 5; s.k.loft([[[x, lo[1] + y, z] for y, z in P] for x in (x0, x1)], 'stone', 50, s.tint(c, .10))
        elif kind == 'brickcap':   # courses of brick stepping out, a sloped top (photo 1073)
            m = lo[1] + h * .62; a = [lo[0] + 8, lo[1], lo[2] + 8]; b = [hi[0] - 8, m, hi[2] - 8]; s.box(a, b, '#a08d78', 1)
            for f in s.faces(a, b): s.stones(f, s.bond(f[3], m - lo[1], 78, m - lo[1], [c], 9, .1, 0, 8), 8, 4)
            i = 95; x0, z0, x1, z1 = lo[0], lo[2], hi[0], hi[2]; s.k.loft([[[x0, m, z1], [x1, m, z1], [x1, m, z0], [x0, m, z0]], [[x0 + 12, m + 14, z1 - 12], [x1 - 12, m + 14, z1 - 12], [x1 - 12, m + 14, z0 + 12], [x0 + 12, m + 14, z0 + 12]], [[x0 + i, hi[1], z1 - i], [x1 - i, hi[1], z1 - i], [x1 - i, hi[1], z0 + i], [x0 + i, hi[1], z0 + i]]], 'stone', 20, s.tint(c, .02))
        elif kind == 'framed':    # travertine: light strips around yellower split panels (photo 1004)
            fw = o.get('fw', 70); a, b = ins(12); s.plain(a, b, c); L = o['frame']
            for f in s.faces(a, b, 'fb' if w > 1200 else 'fblr'):
                W = f[3]; n = max(1, round(W / o.get('bay', 1200))) if W > 700 else 1; st_ = [(-12, fw)] + [(W * i / n - fw / 2, W * i / n + fw / 2) for i in range(1, n)] + [(W - fw, W + 12)]
                R = [([(x0, 0), (x1, 0), (x1, h), (x0, h)], s.tint(L, .03), 0) for x0, x1 in st_]
                if t == 'wall': R += [([(p[1], 0), (q[0], 0), (q[0], fw * .8), (p[1], fw * .8)], s.tint(L, .03), 0) for p, q in zip(st_[:-1], st_[1:])] + [([(p[1], h - fw * .6), (q[0], h - fw * .6), (q[0], h), (p[1], h)], s.tint(L, .03), 0) for p, q in zip(st_[:-1], st_[1:])]
                s.stones(f, R, 12, 3)
        elif kind == 'cap': s.slabcap(lo, hi, c, o.get('slope', 0))
        elif kind == 'column':     # a round rendered column on a stone base ring (photo 1173)
            x, z, r = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, w / 2; b = r * o.get('base', 1.22); P = [(b * .985, 0), (b, 5), (b, 52), (b * .97, 58), (b * .93, 62), (b * .93, 78), (b * .9, 84), (r * 1.02, 90), (r, 100), *[(r * (1 - .015 * q), 100 + (h - 106) * q) for q in (.01, .04, .25, .5, .75, .96, .99)], (r * .985, h - 6), (r * .97, h), (.1, h)]      # points along the shaft keep it straight when the profile is smoothed
            s.k.lathe(P, (x, lo[1], z), seg=s.k.lod(56, 24), mat='stone', ang=40, col=s.lin(c))
        elif kind == 'flared':     # a cap whose sides lean out towards the top (photo 1082)
            i = o.get('lean', 42); y = lo[1] + h * .10; t = hi[1] - h * .10; R = lambda y, g: [[lo[0] + g, y, hi[2] - g], [hi[0] - g, y, hi[2] - g], [hi[0] - g, y, lo[2] + g], [lo[0] + g, y, lo[2] + g]]
            s.k.loft([R(lo[1], i + 4), R(y, i), R(t, 4), R(hi[1] - 5, 0), R(hi[1], 5)], 'stone', 20, s.lin(c))
        elif kind == 'footed':     # a rendered pier on a moulded gilt base (photo 1158)
            s.plain(lo, hi, c); y = lo[1]
            for a, b_, g in o['steps']: s.box([lo[0] - g, y + a, lo[2] - g], [hi[0] + g, y + b_, hi[2] + g], o.get('base', c), o.get('bevel', 6))
        elif kind == 'steps':      # a cap of mouldings: list of (height share, how far it stands out from the pillar)
            for a, b_, g in o['steps']: s.box([lo[0] + g, lo[1] + h * a, lo[2] + g], [hi[0] - g, lo[1] + h * b_, hi[2] - g], c, o.get('bevel', 8))
        elif kind == 'moulded':    # a balcony slab with a run of mouldings around its three free sides (photo 1154)
            x0, _, z0 = lo; x1, y1, z1 = hi; s.plain([x0 + 60, lo[1], z0], [x1 - 60, y1 - 4, z1 - 60], c); prof = o['prof']
            if s.k.phone: prof = [prof[i] for i in range(0, len(prof), 2)]
            R = [[[x0 + 60 - p, y1 - q, z0], [x0 + 60 - p, y1 - q, z1 - 60 + p], [x1 - 60 + p, y1 - q, z1 - 60 + p], [x1 - 60 + p, y1 - q, z0]] for p, q in prof]; R = np.array(R); M = len(R); V = R.reshape(-1, 3); F = []
            for i in range(M - 1):
                for j in range(3): F.append((i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1))
            s.k.add(V, [np.array(F)], 'stone', 25, s.lin(o.get('col', c)), solid=False)
        elif kind == 'flashed':    # a thin edging on top of the slab, standing out a little (photos 1189, 1194)
            s.plain(lo, [hi[0], hi[1] - 22, hi[2]], c); s.box([lo[0] - 22, hi[1] - 22, lo[2]], [hi[0] + 22, hi[1], hi[2] + 22], o.get('edge', '#e9e4d8'), 4)
            if 'prof' in o: s.lay({**e, 'min': [lo[0] - 60, lo[1], lo[2]], 'max': [hi[0] + 60, lo[1] + o['drop'], hi[2] + 60]}, {'kind': 'moulded', 'prof': o['prof'], 'col': o.get('edge')})
        else: s.plain(lo, hi, c)

    def arch(s, e):
        """A rendered wall with a round-headed opening."""
        lo, hi = e['min'], e['max']; a, b, ys = lo[0] + e['arch']['a'], lo[0] + e['arch']['b'], e['arch']['ys']; c = s.col(e); r = (b - a) / 2; m = (a + b) / 2; n = s.k.lod(40, 16); q = np.linspace(math.pi, 0, n + 1); X = m + r * np.cos(q); Y = ys + r * np.sin(q); col = np.array(s.lin(c))
        for x0, x1 in ((lo[0], a), (b, hi[0])):
            s.sheet((A(x0, 0, hi[2]), A(1, 0, 0), A(0, 0, 1), x1 - x0), hi[1], c, 220); s.sheet((A(x1, 0, lo[2]), A(-1, 0, 0), A(0, 0, -1), x1 - x0), hi[1], c, 220)
        for z, f in ((hi[2], 1), (lo[2], -1)):
            V = np.concatenate([np.c_[X, Y, 0 * X + z], np.c_[X, 0 * X + hi[1], 0 * X + z]]); i = np.arange(n); F = np.stack([i, i + 1, i + n + 2, i + n + 1], 1); s.k.add(V, [F if f > 0 else F[:, ::-1]], 'stone', 50, col, solid=False)
        # the reveal: straight sides and the curved head
        X, Y = np.r_[a, X, b], np.r_[0, Y, 0]; n += 2; V = np.concatenate([np.c_[X, Y, 0 * X + hi[2]], np.c_[X, Y, 0 * X + lo[2]]]); i = np.arange(n); s.k.add(V, [np.stack([i, i + n + 1, i + n + 2, i + 1], 1)[:, ::-1]], 'stone', 40, col * .96, solid=False)
        s.box([lo[0], hi[1] - 2, lo[2]], [hi[0], hi[1], hi[2]], c, 1)
        for x, sg in ((lo[0], 'l'), (hi[0], 'r')): s.sheet(s.faces(lo, hi, sg)[0], hi[1], c)

def make(k, d, st, lin):
    s = Mason(k, d, st, lin); how = st.get('masonry', {})
    for e in d['env']:
        if e.get('arch'): s.arch(e)
        elif e.get('color') and 'plinth' in how and e['type'] == 'wall': s.lay(e, how['plinth']) if e['max'][1] > 50 else s.box(e['min'], e['max'], e['color'], 2)
        elif e['type'] == 'track': s.box(e['min'], e['max'], s.col(e), 2)
        elif e['type'] in ('cap', 'coping') and e['type'] not in how: s.slabcap(e['min'], e['max'], s.col(e))
        else: s.lay(e, how.get(e['type'], 'plain'))
