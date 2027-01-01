"""Toolbox for the furniture, lamps, mirrors and small ironwork (every catalogue category except fences, railings and beds).

Each design is a function `def f(o)` marked with @item(...); `o` is an Obj: it forges the parts (see ../forge.py) and at the same time
writes down every bar for the cut list and the drawing. Millimetres; x to the right, y up, z towards the viewer; floor at y = 0.
Positions are given in the current frame: `with o.at(...)`, `for _ in o.ring(4)`, `for _ in o.both()` move, turn, repeat or mirror it.
"""
import math, os, json, numpy as np, forge
from forge import Kit, A, TAU
HERE = os.path.dirname(os.path.abspath(__file__)); ITEMS = {}
pi, sin, cos, rad = math.pi, math.sin, math.cos, math.radians

def item(id, photo, cat, bg, en, color='9005', scene='room', wall=None, hang=None, view=(28, 14), opt=None, note=None, cut=False, pair=False, tex=.45, patina=None):
    """wall: height of the middle of a piece that hangs on a wall; ('side', height) = the wall is on its left (brackets). hang: height of the lowest point of a piece that hangs from the ceiling. view: (turn, tilt) of the trial picture. opt: what `with o.optional()` adds (a key of OPTS): things that are not part of the piece, hidden until the visitor switches them on.
    note: (bg, en) extra lines for the description. cut: shown shortened (curtain rods), so no width is given.
    pair: two equal brackets with a board on them that is not part of the piece (`with o.sample()`): sizes are those of one bracket.
    tex: how hammered the steel looks close up (0 = smooth tube, 1 = heavily hammered).
    patina: (colour, amount[, depth]) of the metal rubbed bright on edges and bumps, on computers only; depth < 1 darkens the paint under it."""
    def reg(f): ITEMS[id] = dict(id=id, photo=photo, cat=cat, name=[bg, en], color=color, scene=scene, wall=wall, hang=hang, view=view, opt=opt, cut=cut, pair=pair, tex=tex, patina=patina, note=note or [], f=f); return f
    return reg

def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
OPTS = {'cushions': ('Възглавници', 'Cushions'), 'bottles': ('С бутилки', 'With bottles'), 'logs': ('С дърва', 'With firewood'), 'pots': ('Със саксии', 'With flower pots'), 'towel': ('С кърпа', 'With a towel'), 'decor': ('С аксесоари', 'With accessories'), 'curtain': ('Със завеса', 'With a curtain'), 'baskets': ('С кошове', 'With baskets'), 'pans': ('С тенджери', 'With pots and pans'), 'bed': ('Матрак и възглавници', 'Mattress and pillows')}
# materials that carry their own colour (default); everything else is steel (the colour the customer picks) or bronze
OWN = {'wood': '#8a5a33', 'glass': '#d8e8e6', 'mirror': '#e4eaee', 'shade': '#f4e2bd', 'glow': '#fff0c4', 'stone': '#cfc6b6', 'cloth': '#d8cbb4', 'gloss': '#f2ecdc', 'metal': '#b8894a', 'copper': '#d98d70', 'mesh': '#2a2a2a', 'edge': '#8fc4b2', 'bottle': '#20260f', 'wicker': '#a9803f'}
NAMES = {'wood': ('дърво', 'wood'), 'glass': ('стъкло', 'glass'), 'mirror': ('огледало', 'mirror'), 'shade': ('абажур', 'shade'), 'stone': ('камък', 'stone'), 'cloth': ('тапицерия', 'upholstery'),
         'metal': ('месинг / мед', 'brass / copper'), 'copper': ('полирана мед', 'polished copper'), 'mesh': ('метална мрежа', 'metal mesh'), 'bronze': ('бронзова патина', 'bronze patina')}

# ---- lines in a plane --------------------------------------------------------------------------------------------------------------
def P2(p): return np.asarray(p, float).reshape(-1, len(p[0]))
def arc(cx, cy, r, a0, a1, n=None, ry=None):
    """Part of a circle (degrees, 0 = right, 90 = up)."""
    n = n or max(4, int(abs(a1 - a0) / 9)); q = np.radians(np.linspace(a0, a1, n + 1)); return np.c_[cx + np.cos(q) * r, cy + np.sin(q) * (ry or r)]
def bez(*p, n=16): t = np.linspace(0, 1, n + 1)[:, None]; p = P2(p); d = len(p) - 1; return sum(math.comb(d, i) * (1 - t) ** (d - i) * t ** i * p[i] for i in range(d + 1))
def join(*ps):
    out = [P2(ps[0])]
    for p in ps[1:]: p = P2(p); out.append(p[1:] if np.linalg.norm(out[-1][-1] - p[0]) < .5 else p)
    return np.concatenate(out)
def spl(p, n=8, closed=False, tight=.5):
    """A smooth line through the given points."""
    p = P2(p); q = np.r_[p[-1:], p, p[:2]] if closed else np.r_[2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; ta, tb, tc = (np.linalg.norm(v) ** tight + 1e-9 for v in (b - a, c - b, d - c)); m1 = (c - b) + tb * ((b - a) / ta - (c - a) / (ta + tb)); m2 = (c - b) + tb * ((d - c) / tc - (d - b) / (tb + tc))
        t = np.linspace(0, 1, n + 1)[:-1, None]; out.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m1 + (-2 * t ** 3 + 3 * t ** 2) * c + (t ** 3 - t ** 2) * m2)
    return np.r_[np.concatenate(out), q[-2:-1]]
def curl(p, r, turns=1.25, side=1, q=.28, n=22):
    """Rolls the end of the line p into a spiral: first radius r, last r*q. side: 1 = to the left of the direction of travel, -1 = to the right."""
    p = P2(p); d = p[-1] - p[-2]; h = math.atan2(d[1], d[0]); x, y = p[-1][:2]; out = []; m = max(6, int(turns * n)); dp = turns * TAU / m
    for i in range(m): R = r * (q ** ((i + .5) / m)); h += side * dp / 2; ds = 2 * R * sin(dp / 2); x += cos(h) * ds; y += sin(h) * ds; h += side * dp / 2; out.append([x, y])
    return np.r_[p, out]
def curls(p, a=None, b=None):
    """Spirals at both ends: a = (r, turns, side) at the first point, b at the last; the side is seen while travelling outwards."""
    p = P2(p)
    if a: p = curl(p[::-1], *a)[::-1]
    return curl(p, *b) if b else p
def mir(p, x=0): p = P2(p).copy(); p[:, 0] = 2 * x - p[:, 0]; return p
def rect(w, h, r=0, n=5):
    """Closed outline centred on 0, corner radius r."""
    if not r: return A([-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2], [-w / 2, -h / 2])
    P = np.concatenate([arc(sx * (w / 2 - r), sy * (h / 2 - r), r, a, a + 90, n) for sx, sy, a in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180))]); return np.r_[P, P[:1]]
def oval(rx, ry=None, n=48): return arc(0, 0, rx, 0, 360, n, ry or rx)

class TKit(Kit):
    def __init__(s, phone=False): super().__init__(phone); s.fine = not phone; s.soft = phone; s.raw = False; s.M = [np.eye(4)]; s.mat = None; s.opt = ''
    def lod(s, full, phone, fine=None): return phone if s.phone and not isinstance(phone, int) else int(phone + .3 * max(0, full - phone) + .5) if s.phone else super().lod(full, phone, fine)      # phones: a third of the way from the plainest version to the usual one
    def add(s, V, F, mat='steel', ang=50, col=None, solid=True):
        M = s.M[-1]; V = np.asarray(V, float) @ M[:3, :3].T + M[:3, 3]; mat = s.mat[0] if s.mat and mat == 'steel' else mat; mat, col = ('metal', getattr(s, 'brass', None) or '#93805a') if mat == 'brass' else ('cloth', '#e9e6df') if mat == 'thread' else (mat, col); col = s.mat[1] if s.mat and col is None else col
        if mat in OWN: col = lin(col or OWN[mat]) if col is None or isinstance(col, str) else col
        else: col = None
        if not solid and np.linalg.det(M[:3, :3]) < 0: F = [np.asarray(f)[:, ::-1] for f in F]
        super().add(V, F, s.opt + mat, ang, col, solid)

def lamplight(k):
    """Paper and glass shades: each point as bright as the bulb behind it makes it, warmer where less light comes through. Only shades of one plain colour."""
    import glb
    lamps = [(p[0].min(0) + p[0].max(0)) / 2 for m, q in k.parts.items() if glb.base(m) == 'glow' for p in q]
    for m, q in k.parts.items():
        if glb.base(m) != 'shade': continue
        for i, (V, N, T_, C) in enumerate(q):
            if C is None or np.ptp(C, axis=0).max() > .004: continue
            lo, hi = V.min(0), V.max(0); sz = float((hi - lo).max()); V, N, T_, C = glb.refine(V, N, T_, C, max(7, sz / 26)); c = (lo + hi) / 2; c[1] = lo[1] + .42 * (hi[1] - lo[1])
            at = [l for l in lamps if (l > lo - .12 * sz).all() and (l < hi + .12 * sz).all()] or [c]; e = np.zeros(len(V))
            for l in at: d = l - V; r = np.linalg.norm(d, axis=1) + 1e-6; r = np.maximum(r, .12 * sz); e += np.abs((d * N).sum(1) / r) ** .5 / r ** 2
            e = np.clip(e / np.percentile(e, 97), 0, 1) ** .55; g = C[0] / max(C[0].max(), 1e-6); q[i] = (V, N, T_, np.clip(C * (.50 + .52 * e)[:, None] * g ** (.28 * (1 - e))[:, None], 0, 1))

def T(x=0, y=0, z=0): M = np.eye(4); M[:3, 3] = x, y, z; return M
def R(ax, deg): c, s = cos(rad(deg)), sin(rad(deg)); i, j = {'x': (1, 2), 'y': (2, 0), 'z': (0, 1)}[ax]; M = np.eye(4); M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
def S(x=1, y=1, z=1): return np.diag([x, y, z, 1.])

class Frame:
    def __init__(s, k, M): s.k, s.m = k, M
    def __enter__(s): s.k.M.append(s.k.M[-1] @ s.m)
    def __exit__(s, *e): s.k.M.pop()

class Obj:
    rich = True      # the extra parts seen on the photos; both versions have them, a phone draws them with fewer faces
    def n(s, full, phone): return phone if s.phone else full
    def __init__(s, phone=False): s.k = TKit(phone); s.phone = phone; s.log = []; s.extra = []; s.cut = []; s.ends = []; s.welds = 0
    # ---- frames
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, s_=1): return Frame(s.k, T(x, y, z) @ R('y', ry) @ R('x', rx) @ R('z', rz) @ S(s_, s_, s_))
    def hor(s, y=0, x=0, z=0): return s.at(x, y, z, rx=-90)          # lying flat: drawing plane = horizontal, its y goes away from the viewer, its z up
    def tf(s, M): return Frame(s.k, M)
    def mat(s, m, col=None):                                          # everything forged inside is made of m
        o = s
        class F_:
            def __enter__(f): f.old = o.k.mat; o.k.mat = (m, col)
            def __exit__(f, *e): o.k.mat = f.old
        return F_()
    def optional(s, k='x-'):                                          # what is shown only on request
        o = s
        class O_:
            def __enter__(f): o.k.opt = k
            def __exit__(f, *e): o.k.opt = ''
        return O_()
    def sample(s): return s.optional('p-')                            # always shown, but not part of the piece (the board on a pair of brackets)
    def _each(s, Ms):
        for i, M in enumerate(Ms): s.k.M.append(s.k.M[-1] @ M); yield i; s.k.M.pop()
    def ring(s, n, a0=0, arc_=360):
        """n copies turned around the vertical axis; local x points outwards; a0 = first direction (0 = right, 90 = towards the viewer)."""
        return s._each([R('y', -(a0 + arc_ * i / n)) for i in range(n)])
    def spin(s, n, a0=0): return s._each([R('z', a0 + 360 * i / n) for i in range(n)])      # around the axis of the drawing plane
    def both(s, ax='x'): return s._each([np.eye(4), S(*[-1 if c == ax else 1 for c in 'xyz'])])
    def four(s): return s._each([S(x, 1, z) for x in (1, -1) for z in (1, -1)])
    def quad(s): return s._each([S(x, y, 1) for x in (1, -1) for y in (1, -1)])
    # ---- bars
    def _w(s, P): M = s.k.M[-1]; return np.asarray(P, float) @ M[:3, :3].T + M[:3, 3]
    def _log(s, P, w, d, rnd, n=(0, 0, 1), ends=(1, 1)):
        if s.k.opt or s.k.mat and s.k.mat[0] not in ('steel', 'bronze', 'metal', 'copper'): return
        Q = np.asarray(P, float); P = s._w(P); L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); s.log.append((P, w, d, bool(rnd), L)); n = A(*n); q = np.diff(Q, axis=0); q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9; n = A(1, 0, 0) if np.abs(q @ n).max() > .994 else n; s.ends.append((s.k.M[-1][:3, :3] @ n, ends)); s.welds += 1
    def bar(s, a, b, w=12, d=None, rnd=False, twist=0, n=(0, 0, 1), cap='bevel'):
        """twist: number of full turns."""
        a, b = (A(*p) if len(p) == 3 else A(*p, 0) for p in (a, b)); d = d or w; m = max(1, int(math.ceil(twist))); s._log([a, b], w, d, rnd, n)
        s.k.bar([(a + (b - a) * i / m, a + (b - a) * (i + 1) / m, bool(twist)) for i in range(m)], w, d, rnd, n, cap=cap)
    def rod(s, P, w=10, d=None, rnd=None, e='', n=(0, 0, 1), corner=48, twist=0):
        """A bent bar. e: the two ends, one letter each: t = drawn out thin, k = knob, f = broad flare, s = snub, - = cut. Round unless d is given."""
        P = P2(P); P = np.c_[P, np.zeros(len(P))] if P.shape[1] == 2 else P; rnd = d is None if rnd is None else rnd; d = d or w; E = {'t': 'taper', 'k': 'knob', 'f': 'flare', 's': 'snub'}
        if len(P) == 2: return s.bar(P[0], P[1], w, d, rnd, twist, n)
        e = (e * 2)[:2] if len(e) == 1 else e; s._log(P, w, d, rnd, n, tuple(c not in E for c in e) if e else (1, 1)); s.k.curve(P, w, d, rnd, n, tuple(E.get(c) for c in e) if e else (None, None), corner=corner, twist=twist)
    def hoop(s, r, w=10, d=None, at=(0, 0, 0), ry=None, rnd=None):     # a ring in the drawing plane
        with s.at(*at): s.rod(oval(r, ry, 40), w, d, rnd)
    def spear(s, a, b, R_=14, w=10, wide=.4):
        a, b = (A(*p) if len(p) == 3 else A(*p, 0) for p in (a, b)); u = b - a; L = np.linalg.norm(u); u = u / L; v = A(0, 0, 1) if abs(u[2]) < .9 else A(1, 0, 0); x = np.cross(u, v); x /= np.linalg.norm(x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, u, np.cross(x, u), a
        with s.tf(M): forge.blade(s.k, 0, 0, 0, L, R_, w, wide=wide)
    def basket(s, a, b, r=26, n=4, w=6, turns=1.0):
        """Twisted 'birdcage' of n thin bars between a and b."""
        a, b = (A(*p) if len(p) == 3 else A(*p, 0) for p in (a, b)); u = b - a; L = np.linalg.norm(u); u /= L; v = np.cross(u, A(0, 0, 1) if abs(u[2]) < .9 else A(1, 0, 0)); v /= np.linalg.norm(v); q = np.cross(u, v); t = np.linspace(0, 1, s.k.lod(19, 9))
        for i in range(n): h = TAU * (i / n + turns * t); R_ = w * .5 + (r - w * .5) * np.sin(pi * t) ** .8; s.rod(a + np.outer(t * L, u) + R_[:, None] * (np.outer(np.cos(h), v) + np.outer(np.sin(h), q)), w)
        for p in (a, b): s.ball(p, w * 1.15)
    def chain(s, a, b, r=11, w=4):
        a, b = A(*a), A(*b); L = np.linalg.norm(b - a); u = (b - a) / L; p = 2 * r * 1.35 - w * .6; m = max(1, round(L / p)); v = np.cross(u, A(0, 0, 1) if abs(u[2]) < .9 else A(1, 0, 0)); v /= np.linalg.norm(v); q = np.cross(u, v); k = s.k.lod(14, 7, 24); h = np.arange(k + 1) / k * TAU
        s._log([a, b], w, w, True); s.welds -= 1; sec = s.k.circ(w / 2, s.k.lod(7, 4, 10))
        for i in range(m): c = a + u * L * (i + .5) / m; x = v if i % 2 else q; s.k.sweep(c + np.outer(np.cos(h) * (L / m / 2 + w * .7), u) + np.outer(np.sin(h) * r * .66, x), sec, np.cross(u, x), closed=True)
    # ---- turned and cut parts
    def lathe(s, prof, at=(0, 0, 0), axis=(0, 1, 0), mat='steel', col=None, seg=None, ang=42): s.k.lathe(prof, at, axis, seg=seg, mat=mat, col=col, ang=ang)
    def ball(s, at, r, ry=None, mat='steel', col=None): at = at if len(at) == 3 else (*at, 0); m = (4 if r < 9.5 else 5 if r <= 12 else int(min(10, 6 + r * .05))) if s.phone else 8 if r <= 12 else int(np.clip(6 + r * .8, 10, 30)); q = np.linspace(0, pi, m + 1); s.k.lathe(np.c_[np.sin(q) * r, -np.cos(q) * (ry or r)], at, seg=(7 if r < 9.5 else 8 if r <= 12 else int(min(18, 9 + r * .1))) if s.phone else 14 if r <= 12 else 18, mat=mat, ang=70, col=col)
    def box(s, lo, hi, mat='steel', col=None, c=1.5):
        s.k.box(lo, hi, mat, c, col); a, b = A(*lo), A(*hi); u, v = sorted(range(3), key=lambda i: a[i] - b[i])[:2]; q = [a.copy() for _ in range(5)]      # its largest face goes into the drawing
        for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1), (0, 0))): q[i][u], q[i][v] = (a, b)[x][u], (a, b)[y][v]
        s._cut(q, mat)
    def _cut(s, P, mat):
        if mat == 'steel' and not s.k.opt and not (s.k.mat and s.k.mat[0] not in ('steel', 'bronze', 'metal', 'copper')): s.cut.append(s._w(P))
    def plate(s, out, t=4, mat='steel', col=None, z=0, holes=()):
        """A sheet t thick cut along the outline `out` (drawing plane, centred on z)."""
        from mathutils.geometry import tessellate_polygon
        from mathutils import Vector
        L = [P2(q) for q in (out, *holes)]; L = [q[:-1] if np.linalg.norm(q[0] - q[-1]) < 1e-6 else q for q in L]; tri = np.array(tessellate_polygon([[Vector((*p[:2], 0)) for p in q] for q in L])); V = np.concatenate(L)[:, :2]; n = len(V); F = [tri, tri + n]
        a, b, c = (V[tri[:, i]] for i in range(3)); up = ((b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]) > 0; F = [np.where(up[:, None], tri[:, ::-1], tri), np.where(up[:, None], tri, tri[:, ::-1]) + n]; o = 0
        for i, q in enumerate(L):
            m = len(q); x, y = q[:, 0], q[:, 1]; ccw = (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() > 0; j = np.arange(m); k = (j + 1) % m; f = np.stack([j, k, k + n, j + n], 1) + o; F.append(f if ccw == (i == 0) else f[:, ::-1]); o += m
        s.k.add(np.r_[np.c_[V, np.full(n, z - t / 2)], np.c_[V, np.full(n, z + t / 2)]], F, mat, 35, col, solid=False)
        for q in L: s._cut(np.c_[q[:, 0], q[:, 1], np.full(len(q), z)][[*range(len(q)), 0]], mat)
        if mat not in OWN and not s.k.opt: x, y = V.max(0) - V.min(0); s.extra.append(('Ламарина %g мм' % t, max(x, y), min(x, y)))
    def top(s, shape, y, t=10, mat='glass', col=None, edge=None):
        """A table top or shelf lying flat with its upper face at y. shape: radius, (width, depth[, corner radius]) or an outline (x, away from the viewer)."""
        e = edge if edge is not None else t * .28
        if mat == 'glass':      # the green shine of a ground edge
            q = oval(shape - .4, n=110 if s.k.fine else 40) if np.isscalar(shape) else rect(shape[0] - .8, shape[1] - .8, *shape[2:], n=8) if np.ndim(shape[0]) == 0 else P2(shape); q = q if np.linalg.norm(q[0] - q[-1]) < 1e-6 else np.r_[q, q[:1]]
            with s.hor(y - t / 2): s.k.curve(np.c_[q, 0 * q[:, 0]], 1.4, t * .8, mat='edge', corner=30)
        if np.isscalar(shape): s.lathe([(shape - e, 0), (shape, e), (shape, t - e), (shape - e, t)], (0, y - t, 0), mat=mat, col=col, seg=s.k.lod(72, 28), ang=30)
        elif np.ndim(shape[0]) == 0 and len(shape) == 2: s.box((-shape[0] / 2, y - t, -shape[1] / 2), (shape[0] / 2, y, shape[1] / 2), mat, col, e)
        else:
            q = rect(*shape) if np.ndim(shape[0]) == 0 else P2(shape)
            with s.hor(y - t / 2): s.plate(q, t, mat, col)
    def planks(s, w, d, y, t=18, n=4, gap=0, col='#8a5a33', along='x'):
        """Boards side by side (each a little different in tone), upper face at y."""
        if s.k.fine and not gap: gap = -1e-9 if n == 1 else .9
        c = np.array(lin(col)); W = d if along == 'x' else w; b = (W - gap * (n - 1)) / n
        for i in range(n):
            a = -W / 2 + i * (b + gap); q = c * (1 + .14 * sin(i * 2.4 + 1)); s.box((-w / 2, y - t, a) if along == 'x' else (a, y - t, -d / 2), (w / 2, y, a + b - (.6 if not gap else 0)) if along == 'x' else (a + b - (.6 if not gap else 0), y, d / 2), 'wood', q, 1.5)
    def tube(s, r, h, at=(0, 0, 0), t=2, mat='steel', col=None, r2=None, seg=None): r2 = r if r2 is None else r2; s.lathe([(r - t, 0), (r, 0), (r2, h), (r2 - t, h), (r - t, 0)], at, mat=mat, col=col, seg=seg or s.k.lod(40, 16), ang=30)
    def shade(s, prof, at=(0, 0, 0), t=1.6, mat='shade', col=None, axis=(0, 1, 0), seg=None):
        """A thin-walled turned shade or bowl; prof = (radius, height) of its outside from one rim to the other."""
        p = P2(prof)
        if mat == 'shade':
            if s.phone and len(p) > 5: p = forge.rdp(p, .8)
            g = 14 if s.k.fine else max(34, np.ptp(p[:, 1]) / 6); p = np.concatenate([p[:1]] + [a + (b - a) * (np.arange(1, m + 1) / m)[:, None] for a, b in zip(p[:-1], p[1:]) for m in [max(1, int(np.linalg.norm(b - a) / g))]])
        d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; q = p - np.c_[d[:, 1], -d[:, 0]] * t; q[:, 0] = np.maximum(q[:, 0], .05); s.k.raw = mat == 'shade'; s.lathe(np.r_[p, q[::-1], p[:1]], at, axis, mat, col, seg or s.k.lod(48, 18 if p[:, 0].max() > 90 else 10), 35); s.k.raw = False
    def leaf(s, at, L=50, W=26, rot=90, lobes=0, curl=.18, mat='steel', n=(0, 0, 1)):
        at = at if len(at) == 3 else (*at, 0)
        if lobes == 5: return s.vine(at, L, W, rot, curl, mat)
        forge.leaf(s.k, A(*at), L, W, rad(rot), n, lobes, curl, mat)
    def vine(s, at, L=90, W=80, rot=90, curl=.3, mat='steel'):
        """A grape leaf of hammered sheet, five toothed lobes with raised veins; at = its middle, rot = where the tip points."""
        C5 = (0, 55, -55, 112, -112); near = lambda a: min(abs(((a - c + 180) % 360) - 180) for c in C5)
        def vein(a, t): b = near(a); u = (t * cos(rad(b)) - .75 * t * sin(rad(b))) * 6.5; return math.exp(-((u - math.floor(u) - .5) / .17) ** 2) * min(1, b / 9) * min(1, (1 - t) * 6 + .2)      # the small veins that leave the five large ones
        big = L > getattr(s.k, 'big', 62); ka = [0, 9, 18, 27, 36, 46, 56, 67, 78, 88, 99, 112, 124, 138, 152, 166, 180]; kr = [1, .95, .78, .50, .72, .92, .96, .84, .60, .44, .64, .76, .76, .68, .60, .48, .10]
        m = (48 if L > 62 else 32) if s.phone else s.k.lod(64, 26, 132 if big else 72); th = np.linspace(-180, 180, m + 1)[:-1]; r = np.interp(np.abs(th), ka, kr); teeth = (.055 * (-1.) ** np.arange(m) if s.phone else 0 * th); K = s.k.lod((.16, .4, .7, 1), (.5, 1), (.08, .18, .30, .43, .56, .69, .81, .91, 1) if big else (.14, .32, .52, .72, .88, 1)); V = [[0, -.187 * L, .012 * L]]
        if s.k.fine: r = .5 * r + .25 * (np.roll(r, 1) + np.roll(r, -1)); c = np.round(np.abs(th) * m / 360).astype(int); teeth = np.array([.045, 0, -.045, 0] if big else [.045, -.02, -.02])[c % (4 if big else 3)]
        for t in K:
            for a, q in zip(th, r + teeth * max(0, (t - .6) / .4) ** 1.5):
                b = near(a); v = math.exp(-(q * t * sin(rad(b)) / .04) ** 2) * (1 - t) ** .5 * min(1, 5 * t) if b < 80 else 0; x, y = -q * t * sin(rad(a)), q * t * cos(rad(a)); V.append([x * W / 1.75, (y - .28) * L / 1.5, (.06 * v + (.015 * vein(a, t) if s.k.fine else 0) + curl * (.42 * t - .85 * t * t) + .035 * sin(rad(a * 5)) * t) * L * .55])
        i = np.arange(m); j = (i + 1) % m; F = [np.stack([0 * i, 1 + i, 1 + j], 1)] + [f for a in range(len(K) - 1) for f in (np.stack([1 + a * m + i, 1 + (a + 1) * m + i, 1 + (a + 1) * m + j], 1), np.stack([1 + a * m + i, 1 + (a + 1) * m + j, 1 + a * m + j], 1))]; B = np.array(V); N = len(B)
        with s.at(*at, rz=rot - 90): s.k.add(np.r_[B, B - A(0, 0, 1.4)], [f for q in F for f in (q, q[:, ::-1] + N)], mat, 38, solid=False)
    def leafat(s, p, rot, L=50, W=26, **k): s.leaf((p[0] + cos(rad(rot)) * L / 2, p[1] + sin(rad(rot)) * L / 2, p[2] if len(p) > 2 else 0), L, W, rot, **k)     # grows from p
    def rose(s, at, r, petals=8, mat='steel', n=(0, 0, 1)): forge.rosette(s.k, A(*at) if len(at) == 3 else A(*at, 0), r, n, petals, mat)
    def band(s, at, hx, hy, hz): forge.clamp(s.k, at if len(at) == 3 else (*at, 0), hx, hy, hz)      # the wrapped collar around a joint
    def foot(s, x=0, z=0, r=14, h=8, y=0): s.lathe([(r * .8, 0), (r, 2), (r, h - 2), (r * .7, h)], (x, y, z))
    def text(s, t, size, at=(0, 0, 0), depth=6, mat='steel', col=None, font=None, align='CENTER', width=1):
        import bpy
        c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.size = size; c.extrude = depth / 2; c.align_x = align; c.align_y = 'CENTER'; c.resolution_u = 9 if s.k.fine else 3 if size > 90 else 2; c.space_character = width
        if s.k.fine and depth > 1.5: b = min(.8, depth * .2, size * .012); c.extrude = depth / 2 - b; c.bevel_depth = b; c.bevel_resolution = 1; c.offset = -b
        if font: c.font = bpy.data.fonts.load(font, check_existing=True)
        ob = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); F = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', F)
        V = V.reshape(-1, 3); 
        _, ix, inv = np.unique(np.round(V, 3), axis=0, return_index=True, return_inverse=True); V = V[ix]; F = inv.ravel()[F].reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; bpy.data.objects.remove(ob); s.k.add(V + A(*at), [F], mat, 40, col, solid=False)
    # ---- soft parts and lamps
    def pad(s, w, h, t, mat='cloth', col=None, puff=.35, r=None, fn=None, round_=False, tuft=None, taper=1, pipe=True, soft=1, seed=3, m=None, cord=None):
        """A cushion in the drawing plane, t thick, centred on 0; fn bends the finished points; tuft = (columns, rows) of buttons; taper = width at the top / at the bottom; pipe = a cord sewn around the edge (cord = its colour); soft = how much it creases; m = squares across."""
        m = m or s.k.lod(26, 8, 60); u = np.linspace(-1, 1, m + 1); u = np.sign(u) * (1 - (1 - np.abs(u)) ** 1.6); U, V = np.meshgrid(u, u)
        def flat(U, V):
            if round_: X = U * np.sqrt(1 - V ** 2 / 2) * w / 2; Y = V * np.sqrt(1 - U ** 2 / 2) * h / 2
            else: q = .07; X = U * (1 - q * V ** 4 * U ** 2) * w / 2; Y = V * (1 - q * U ** 4 * V ** 2) * h / 2
            return X, Y
        X, Y = flat(U, V); e = (1 - np.sqrt((2 * X / w) ** 2 + (2 * Y / h) ** 2)).clip(0) * min(w, h) / 2 if round_ else np.minimum((1 - np.abs(U)) * w / 2, (1 - np.abs(V)) * h / 2)
        X = X * (1 + (taper - 1) * (Y / h + .5)); r = r or t * .5; Z = np.sqrt((1 - (1 - (e / r).clip(0, 1)) ** 2).clip(0)) * t / 2 * (1 - puff) + t / 2 * puff * (1 - U ** 2) * (1 - V ** 2)
        at = [((i + .5) / tuft[0] - .5, (j + .5) / tuft[1] - .5) for i in range(tuft[0]) for j in range(tuft[1])] if tuft else []
        for x, y in at: Z = Z - t * .3 * np.exp(-((X - x * w) ** 2 + (Y - y * h) ** 2) / (t * .45) ** 2)
        if s.k.fine and soft:      # creases that run in from the seam
            g = np.random.RandomState(seed); a = np.arctan2(Y / h, X / w); k = np.exp(-e / (t * .55)) * np.minimum(1, e / (t * .12)); Z = Z + soft * t * .017 * k * sum(np.sin(a * f + p) for f, p in ((23, g.rand() * 6), (37, g.rand() * 6), (9, g.rand() * 6))) + soft * t * .018 * np.sin(X / w * 7 + Y / h * 4 + g.rand() * 6) * np.minimum(1, e / t)
        fn = fn or (lambda P: P); N = (m + 1) ** 2; V_ = np.r_[np.c_[X.ravel(), Y.ravel(), Z.ravel()], np.c_[X.ravel(), Y.ravel(), -Z.ravel()]]; i = (np.arange(m)[:, None] * (m + 1) + np.arange(m)[None]).ravel(); f = np.stack([i, i + 1, i + m + 2, i + m + 1], 1); s.k.add(fn(V_), [f, f[:, ::-1] + N], mat, 75, col, solid=False)
        if pipe:
            q = np.linspace(-1, 1, 41 if s.k.fine else 9); X, Y = flat(np.r_[q, 0 * q + 1, q[::-1], 0 * q - 1], np.r_[0 * q - 1, q, 0 * q + 1, q[::-1]]); X = X * (1 + (taper - 1) * (Y / h + .5)); P = fn(np.c_[X, Y, 0 * X]); P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .5]][:-1]
            c = np.array(lin(col or OWN[mat]) if col is None or isinstance(col, str) else col) * .72; c = np.array(lin(cord)) if cord else c; s.k.sweep(P, s.k.circ(max(2.2, min(4.5, t * .06)), 8 if s.k.fine else 4), (0, 0, 1) if np.ptp(P[:, 2]) < 1 else P.mean(0) - P, mat, closed=True, col=c, ang=75)
            for x, y in at:
                for sg in (1, -1) if s.k.fine else (1,): z = t / 2 * (1 - puff) + t / 2 * puff * (1 - (2 * x) ** 2) * (1 - (2 * y) ** 2) - t * .3; V_, F_ = dome(9, 4) if s.k.fine else dome(10, 5, 7, 2); s.k.add(fn(np.c_[V_[:, 0] + x * w * (1 + (taper - 1) * (y + .5)), V_[:, 1] + y * h, sg * (V_[:, 2] + z)]), [F_ if sg > 0 else F_[:, ::-1]], mat, 75, c, solid=False)
    def seat(s, w, d, y, t=45, **k):                                    # a seat pad lying with its underside at y
        with s.hor(y + t / 2): s.pad(w, d, t, **k)
    def flame(s, at, h=62): r = h * .2; s.lathe([(r * .62, 0), (r * .95, h * .18), (r, h * .32), (r * .82, h * .52), (r * .45, h * .76), (r * .14, h * .94), (.1, h)], at, mat='glow', ang=70)      # candle bulb
    def candle(s, at, h=85, r=11, col='#f3ead2', lamp=True):
        x, y, z = at if len(at) == 3 else (*at, 0)
        if s.k.fine:      # wax runs: a few long drops down the side, a hollow on top
            g = np.random.RandomState(int(abs(x) * 7 + abs(z) * 3 + h)); n = int(np.clip(20 + r * .5, 26, 56)); a = np.arange(n) * TAU / n; m = 18; dr = [(g.uniform(0, TAU), g.uniform(.25, .8), g.uniform(.10, .16) * min(r, 24)) for _ in range(5)]; R_ = []
            for t in np.r_[np.linspace(0, .98, m), 1]:
                q = r + sum(d * np.exp(-((((a - p + pi) % TAU) - pi) / .26) ** 2) * (1 if t > 1 - l else max(0, 1 - (1 - l - t) / .05)) * (.8 + .4 * (t < 1 - l + .06)) for p, l, d in dr) * (t < .995) - (1.2 if t == 1 else 0); R_.append(np.c_[x + np.cos(a) * q, np.full(n, y + h * t), z - np.sin(a) * q])
            for f, dy in ((.86, -1), (.6, -r * .16), (.2, -r * .22)): R_.append(np.c_[x + np.cos(a) * r * f, np.full(n, y + h + dy), z - np.sin(a) * r * f])
            s.k.loft(R_, 'gloss', 60, col)
            if not lamp: s.k.sweep([[x, y + h - r * .25, z], [x + r * .02, y + h + r * .12, z], [x + r * .07, y + h + r * .3, z]], s.k.circ(max(.9, r * .035), 7), mat='gloss', col='#1c1712')
        else: s.lathe([(r, 0), (r, h - 1.5), (r - 1.5, h), (r * .5, h)], (x, y, z), mat='gloss', col=col)
        if lamp: s.lathe([(r * .55, 0), (r * .55, 7)], (x, y + h - (r * .2 if s.k.fine else 0), z), mat='metal', col='#b9975a'); s.flame((x, y + h + 6, z))
    def bulb(s, at, r=30, dn=False):
        q = np.linspace(-1.05, pi / 2, 9); p = [(r * .42, -r * 1.35)] + [(r * cos(a), r * sin(a)) for a in q]; s.lathe(p, at, (0, -1 if dn else 1, 0), 'glow', ang=70)
    def cup(s, at, r=30, h=16, neck=9):
        """Drip pan with a candle socket; at = the underside in the middle."""
        x, y, z = at if len(at) == 3 else (*at, 0); s.lathe([(neck * .7, 0), (neck, 2), (r * .55, h * .35), (r * .94, h * .85), (r, h), (r * .93, h), (r * .5, h * .55), (neck * 1.35, h * .5), (neck * 1.35, h * 1.5), (neck * .5, h * 1.5)], (x, y, z), seg=s.k.lod(26, 10), ang=48)
    # ---- flat work traced from the photo (traces/<name>.json, made by trace.py)
    def traced(s, name, w=None, d=None, z=0, rnd=None, wk=1, skip=(), e=None):
        for i, q in enumerate(json.load(open(f'{HERE}/traces/{name}.json'))['strokes']):
            if i in skip: continue
            W = w or max(4, round(q['w'] * wk)); s.rod(np.c_[P2(q['p']), np.full(len(q['p']), z)], W, d if not rnd else None, e=e if e is not None else q.get('e', ''))

def dome(r, h, n=16, m=5):
    """A button: points and faces, its rim at z = 0."""
    a = np.arange(n) * TAU / n; q = np.linspace(0, pi / 2, m + 1)[:-1]; V = np.concatenate([np.c_[np.cos(a) * r * cos(t), np.sin(a) * r * cos(t), np.full(n, h * sin(t))] for t in q] + [[[0, 0, h]]]); i = np.arange(n); j = (i + 1) % n; k = len(V) - 1
    return V, np.concatenate([np.stack([b * n + i, b * n + j, (b + 1) * n + j, (b + 1) * n + i], 1) for b in range(m - 1)] + [np.stack([(m - 1) * n + i, (m - 1) * n + j, 0 * i + k, 0 * i + k], 1)])
def welds(o):
    """A small weld seam where the cut end of a bar meets the side of another one, and beads where a bent bar lies against its neighbour. Returns how many."""
    L = [p[0] for p in o.log]; A_ = np.concatenate([p[:-1] for p in L]); B_ = np.concatenate([p[1:] for p in L]); own = np.concatenate([[i] * (len(p) - 1) for i, p in enumerate(L)]); hw = np.array([(w + d) / 4 for _, w, d, _, _ in o.log])[own]; D_ = B_ - A_; l2 = np.maximum((D_ ** 2).sum(1), 1e-9); m = 0; old = o.k.M; o.k.M = [np.eye(4)]
    for i, ((P, w, d, rnd, ln), (n, ends)) in enumerate(zip(o.log, o.ends)):
        if min(w, d) < 5 or ln < 25: continue
        for e in (0, 1):
            if not ends[e]: continue
            p, q = (P[0], P[1]) if e == 0 else (P[-1], P[-2]); u = p - q; u = u / (np.linalg.norm(u) + 1e-9); s_ = np.arange(-1, w * 1.6 + 8, .5)
            t = np.clip(((p - A_) * D_).sum(1) / l2, 0, 1); r = np.linalg.norm(A_ + D_ * t[:, None] - p, axis=1) - hw; r[own == i] = 1e9; k = int(r.argmin())
            if r[k] > 1.5 or abs(D_[k] @ u) / math.sqrt(l2[k]) > .75: continue
            Q = p - np.outer(s_, u); t = np.clip((Q - A_[k]) @ D_[k] / l2[k], 0, 1); r = np.linalg.norm(A_[k] + np.outer(t, D_[k]) - Q, axis=1); f = np.where(r >= hw[k] - .3)[0]
            if not len(f): continue
            c = p - u * s_[f[0]]; h = min(3.2, .22 * min(w, d)); sec = o.k.section(w, d, rnd); g = np.random.RandomState(i * 2 + e); R_ = [c + u * 1.5, c, c - u * h * .45, c - u * h]; f = [A(1 + 2 * h * j / w, 1 + 2 * h * j / d) for j in (1, 1, .62, -.02)]
            o.k.sweep(R_, np.stack([sec * v * (1 + (g.uniform(-.035, .035, len(sec)) if 0 < j < 3 else np.zeros(len(sec))))[:, None] for j, v in enumerate(f)]), n if abs(n @ u) < .9 else (1, 0, 0) if abs(u[0]) < .9 else (0, 1, 0), cap=None, ang=65); m += 1
    m += forge.touches(o.k, [(P, w, d, rnd, n) for (P, w, d, rnd, ln), (n, ends) in zip(o.log, o.ends)]); o.k.M = old; return m

def slim(p, tol):
    """A closed outline with as few points as keep it within tol mm (0 = as it is)."""
    p = P2(p); 
    if not tol or len(p) < 12: return p
    p = p[:-1] if np.linalg.norm(p[0] - p[-1]) < 1e-6 else p; k = int(np.linalg.norm(p - p[0], axis=1).argmax()); q = np.r_[p, p[:1]]; return np.r_[forge.rdp(q[:k + 1], tol)[:-1], forge.rdp(q[k:], tol)[:-1]]
def blobs(name): return json.load(open(f'{HERE}/traces/{name}.json'))['blobs']
def cutsheet(o, name, t=5, mat='steel', col=None, z=0, tol=0):
    for q in json.load(open(f'{HERE}/traces/{name}.json'))['polys']:
        f = lambda p: slim(p, .7 if o.phone else 0); o.plate(f(q['out']), t, mat, col, z, [f(h) for h in q['holes'] if len(h) > 3])

def load():
    import importlib
    for f in sorted(os.listdir(HERE)):
        if f.endswith('.py') and f not in ('core.py', '__init__.py', 'trace.py'): importlib.import_module('items.' + f[:-3])
    return ITEMS

# ---- what the site needs besides the 3D file ------------------------------------------------------------------------------------------
def volume(p): V, N, F, C = p; a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; return abs(float(np.einsum('ij,ij->', a - V[0], np.cross(b - V[0], c - V[0])))) / 6
def section(w, d, rnd):
    g = lambda v: ('%.1f' % v).rstrip('0').rstrip('.')
    return ('Кръгло Ø' + g(w), 'round Ø' + g(w)) if rnd else ('Квадрат ' + g(w), 'square ' + g(w)) if abs(w - d) < .6 else ('Шина %s×%s' % (g(max(w, d)), g(min(w, d))), 'flat %s×%s' % (g(max(w, d)), g(min(w, d))))
def sheet(o, it):
    """Everything the page, the order and the drawing need: sizes, description, cut list, weight, centre lines."""
    ps = [(m, p) for m, q in o.k.parts.items() for p in q]; hard = np.concatenate([p[0] for m, p in ps if m[:2] not in ('x-', 'p-')]); hard = hard[hard[:, 0] > 0] if it['pair'] else hard; lo, hi = hard.min(0), hard.max(0); size = hi - lo
    kg = sum(volume(p) for m, p in ps if m in ('steel', 'bronze', 'metal', 'copper')) * 7.85e-6; rows = {}
    for P, w, d, rnd, L in o.log: key = (section(w, d, rnd), round(L / 5) * 5, len(P) > 2); rows[key] = rows.get(key, 0) + 1
    cut = [{'profile': s[0], 'len': L, 'qty': q, 'angles': '', 'role': 'огънат' if b else 'прав'} for (s, L, b), q in sorted(rows.items(), key=lambda r: (r[0][0], -r[0][1])) if L > 0]
    for (n, L, W) in o.extra: cut.append({'profile': n, 'len': round(L), 'width': round(W), 'qty': 1, 'angles': '', 'role': 'изрязана плоча'})
    tot = {}
    for P, w, d, rnd, L in o.log: k = section(w, d, rnd); tot[k] = tot.get(k, 0) + L
    main = [k for k, _ in sorted(tot.items(), key=lambda r: -r[1])[:4]]; mats = [m for m in o.k.parts if m in NAMES]; mm = [round(v / 5) * 5 for v in size]; mm[0] = 0 if it['cut'] else mm[0]
    lines = []
    for i, x in enumerate((' мм', ' mm')):
        t = [('Комплект: 2 еднакви конзоли', 'Set: 2 equal brackets')[i]] if it['pair'] else []; t += [(('Размери (височина × дълбочина): ', 'Size (height × depth): ') if it['cut'] else ('Размери на една конзола (ширина × височина × дълбочина): ', 'Size of one bracket (width × height × depth): ') if it['pair'] else ('Размери (ширина × височина × дълбочина): ', 'Size (width × height × depth): '))[i] + ' × '.join(str(v) for v in mm if v) + x]
        if main: t.append(('Ковано желязо: ', 'Wrought iron: ')[i] + ', '.join(k[i].lower() if i == 0 else k[i] for k in main))
        if mats: t.append(('Други материали: ', 'Other materials: ')[i] + ', '.join(NAMES[m][i] for m in mats))
        lines.append(t + [n[i] for n in it['note']])
    def thin(P):   # as few points as keep the line within 1 mm
        keep = [0]; 
        def rec(a, b):
            if b - a < 2: return
            v = P[b] - P[a]; q = P[a + 1:b] - P[a]; l2 = v @ v; e = np.linalg.norm(q - (np.outer(q @ v / l2, v) if l2 > 1e-9 else 0), axis=1); i = int(e.argmax())
            if e[i] > 1: rec(a, a + 1 + i); keep.append(a + 1 + i); rec(a + 1 + i, b)
        rec(0, len(P) - 1); keep.append(len(P) - 1); return [[round(float(c)) for c in P[i]] for i in keep]
    bars = [{'w': round(w, 1), 'd': round(d, 1), **({'r': 1} if rnd else {}), 'p': thin(P)} for P, w, d, rnd, L in o.log]
    m = float(max(size)); off = max(25, m * .09); x0, y0, z0 = map(float, lo); x1, y1, z1 = map(float, hi); g = lambda *v: [round(c) for c in v]
    low = (y0 - off, z1) if y0 > 50 else (y0, z1 + off)      # the width: under what hangs, in front of what stands
    dims = [{'a': g(x0, *low), 'b': g(x1, *low), 'mm': mm[0]}, {'a': g(x1 + off, y0, z0), 'b': g(x1 + off, y1, z0), 'mm': mm[1]}]
    if it['cut'] or it['pair']: dims.pop(0)
    if size[2] > max(30, m * .07): dims.append({'a': g(x1 + off * 1.3, y0, z0), 'b': g(x1 + off * 1.3, y0, z1), 'mm': mm[2]})
    if it['pair']: x0 = -x1; m = 3.2 * x1
    env = [{'type': 'roomwall', 'min': g(min(x0 - max(400, m * .7), -600), 0, z0 - 60), 'max': g(max(x1 + max(400, m * .7), 600), max(2300, y1 + 400), z0 - .5)}] if np.isscalar(it['wall']) and it['wall'] is not None else [{'type': 'roomwall', 'min': g(x0 - 60, 0, z0 - max(500, m)), 'max': g(x0 - .5, max(2300, y1 + 400), z1 + max(500, m))}] if it['wall'] else []
    return {'id': it['id'], 'size': mm, 'kg': round(kg, 1), 'scene': it['scene'], 'env': env, 'dims': dims, 'text': lines, 'cutList': cut, 'welds': o.welds * 2, 'steel': round(kg / 7.85e-6 / 1e6, 4), 'bars': bars, 'cut': [thin(P) for P in o.cut], 'view': list(it['view']), 'tex': it['tex'], **({'rub': list(it['patina'])} if it['patina'] else {}), **({'pair': 1} if it['pair'] else {})}

# ---- helpers shared by the designs ----------------------------------------------------------------------------------------------------
def px(cx, cy, k):
    """Points read off a photo (pixels) -> mm in the drawing plane; (cx, cy) = the pixel that becomes 0, 0; k = mm per pixel."""
    return lambda *p: np.array([[(x - cx) * k, (cy - y) * k] for x, y in p], float)
def pane(o, w, h, z=0, bevel=22, mat='mirror', col=None, oval_=False, t=4):
    """Mirror or window glass with a ground edge, face towards the viewer; its back at z."""
    f = (lambda e, z_: np.c_[oval(w / 2 - e, h / 2 - e, o.k.lod(72, 28))[:-1], np.full(o.k.lod(72, 28), z_)]) if oval_ else (lambda e, z_: np.c_[rect(w - 2 * e, h - 2 * e)[:-1], np.full(4, z_)])
    o.k.loft([f(0, z), f(0, z + t * .4), f(bevel, z + t)] if bevel else [f(0, z), f(0, z + t)], mat, 5 if bevel else 30, col)
def frame(o, w, h, bw=20, bd=14, z=0):
    """A mitred rectangular frame of flat bar; w × h = outer size."""
    x, y = (w - bw) / 2, (h - bw) / 2; o.rod([[-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z], [-x, -y, z]], bw, bd)
def grate(o, w, d, y, n=8, bw=14, bar=7, along='x', bd=None):
    """A shelf or seat of thin bars in a flat frame, upper face at y, centred on the frame."""
    h = bd or bw; x, z = (w - bw) / 2, (d - bw) / 2; Y = y - h / 2; o.rod([[-x, Y, -z], [x, Y, -z], [x, Y, z], [-x, Y, z], [-x, Y, -z]], bw, h, n=(0, 1, 0))
    for i in range(n):
        t = (i + 1) / (n + 1) * 2 - 1; o.bar((-x, y - bar / 2, t * z), (x, y - bar / 2, t * z), bar, rnd=True) if along == 'x' else o.bar((t * x, y - bar / 2, -z), (t * x, y - bar / 2, z), bar, rnd=True)
def posts(o, w, d, h, bw=14, rnd=False, y=0, foot=True):
    for x in (1, -1):
        for z in (1, -1):
            o.bar((x * w / 2, y, z * d / 2), (x * w / 2, h, z * d / 2), bw, rnd=rnd)
            if foot: o.foot(x * w / 2, z * d / 2, bw * .85, 8)
def sect(R_, n=12, back=0):
    """Outline of a quarter-round corner shelf (x, away from the viewer): its corner at the back, arc in front."""
    q = np.radians(np.linspace(225, 315, n + 1)); return np.r_[[[0, 0]], np.c_[np.cos(q) * R_, np.sin(q) * R_], [[0, 0]]]
def hammered(o, a, b, w, d, flare=0, step=9, amp=1.6, seed=1, fl=60, n=(0, 0, 1)):
    """A bar with hammer marks and, if flare > 0, ends beaten out that much wider."""
    a, b = (A(*p) if len(p) == 3 else A(*p, 0) for p in (a, b)); L = np.linalg.norm(b - a); u = (b - a) / L; n = A(*n); v = np.cross(n, u); m = max(4, int(L / o.k.lod(step, step * 4))); r = np.random.RandomState(seed); R_ = []
    for i in range(m + 1):
        t = L * i / m; e = min(t, L - t); W = w / 2 + flare * max(0, 1 - e / fl) ** 1.6; D_ = d / 2 * (1 - .35 * max(0, 1 - e / fl) * (flare > 0)); j = (amp if i % 2 else -amp * .3) * (0 if o.phone else r.uniform(.5, 1.3)); c = min(2.5, d * .2)
        R_.append([a + u * t + v * x + n * y for x, y in ((-W, -D_), (W, -D_), (W + j * .4, D_ - c - j), (W - c, D_ - j), (0, D_ - j * r.uniform(.2, 1.2)), (-W + c, D_ - j), (-W - j * .4, D_ - c - j))])
    if o.k.fine:      # many short marks across the bar, as the hammer's edge leaves them
        R_ = []; m = int(L / 4.2); xs = np.linspace(-1, 1, 11); g = r.rand(m + 1, 4)
        for i in range(m + 1):
            t = L * i / m; e = min(t, L - t); q = max(0, 1 - e / fl); W = w / 2 + flare * q ** 1.6; D_ = d / 2 * (1 - .35 * q * (flare > 0)); c = min(2.5, d * .2); h = (np.interp(xs, np.linspace(-1, 1, 4), g[i]) * .75 + r.rand(11) * .45) * amp; ex, fx = (g[i, 0] - .5) * amp, (g[i, 3] - .5) * amp
            R_.append([a + u * t + v * x + n * y for x, y in [(-W, -D_), (W, -D_), (W + ex, D_ - c - .3)] + [(x * (W - c), D_ - y) for x, y in zip(xs[::-1], h)] + [(-W - fx, D_ - c - .3)]])
    else:
        R_ = []; m = max(3, int(L / 12)); g = r.rand(m + 1, 5)
        for i in range(m + 1):
            t = L * i / m; e = min(t, L - t); q = max(0, 1 - e / fl); W = w / 2 + flare * q ** 1.6; D_ = d / 2 * (1 - .35 * q * (flare > 0)); c = min(2.5, d * .2); h = g[i] * amp * 1.5
            R_.append([a + u * t + v * x + n * y for x, y in ((-W, -D_), (W, -D_), (W + h[3] * .5, D_ - c - .3), (W - c, D_ - h[0]), (0, D_ - h[1]), (-W + c, D_ - h[2]), (-W - h[4] * .5, D_ - c - .3))])
    o._log([a, b], w, d, False); o.k.loft(R_, ang=24)
def twistbar(o, a, b, w, turns):
    """A square bar turned slowly, by less than one full turn."""
    a, b = (A(*p) if len(p) == 3 else A(*p, 0) for p in (a, b)); m = max(2, int(o.k.lod(12, 4, 24) * turns * 2 + 1)); t = np.arange(m + 1) / m; o.k.sweep(a + np.outer(t, b - a), o.k.section(w, w, False), (0, 0, 1), roll=TAU * turns * t); o._log([a, b], w, w, False)
def gridsheet(o, P, t, mat='steel', ang=58, back=(0, 0, 1)):
    """A sheet t thick from a grid of points P[along, across] (thickness away from the viewer)."""
    nt, ns = P.shape[0] - 1, P.shape[1] - 1; m = ns + 1; N = P.shape[0] * m; i = (np.arange(nt)[:, None] * m + np.arange(ns)[None]).ravel(); F = np.stack([i, i + 1, i + m + 1, i + m], 1); b = np.array([*range(m), *[j * m + ns for j in range(1, nt + 1)], *[nt * m + j for j in range(ns - 1, -1, -1)], *[j * m for j in range(nt - 1, 0, -1)]]); j = np.roll(b, -1)
    o.k.add(np.r_[P.reshape(-1, 3), P.reshape(-1, 3) - A(*back) * t], [F, F[:, ::-1] + N, np.stack([b, b + N, j + N, j], 1)], mat, ang)
def strip(o, P, w, t=4, z=0, ridge=.25):
    """A forged strap along P that changes its width: w = widths spread evenly along it; ridge = height of its rounded face as a part of the width."""
    P = res(P, o.k.lod(24, 9, 40)); N = norms(P); v = np.linspace(-1, 1, o.k.lod(5, 3, 7)); h = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(w)), w) / 2
    G = np.stack([np.stack([P[:, 0] + N[:, 0] * h * x, P[:, 1] + N[:, 1] * h * x, z + h * 2 * ridge * (1 - x * x)], 1) for x in v], 1); gridsheet(o, G, t); o._log(np.c_[P, np.full(len(P), z)], max(w), t, False, ends=(0, 0))
def sheath(o, P, w, out, veins=9, t=2, mat='steel'):
    """A pointed acanthus leaf wrapped around the front of a bar: P = its path in space from the foot to the tip, out = the side it is seen from."""
    P = A(*P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; nt, ns = o.k.lod((20, 8), (7, 4), (46, 14)); u = np.linspace(0, 1, nt + 1); P = A(*[np.interp(u * l[-1], l, P[:, i]) for i in range(3)]).T
    for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S = np.cross(T, A(*out)); S /= np.linalg.norm(S, axis=1)[:, None]; N = np.cross(S, T); G = []
    for v in np.linspace(-1, 1, ns + 1):
        g = .5 - .5 * np.cos(TAU * (u * veins - abs(v) * 1.5)); g = g if o.k.fine else 0 * g + .5; fade = 1 - u ** 5
        h = np.interp(u, [0, .1, .28, .5, .75, .92, 1], [.55, .84, 1, .86, .5, .19, .01]) * w / 2 * (1 - .13 * (1 - g) * abs(v) ** 3 * fade)
        G.append(P + S * (v * h)[:, None] + N * (h * (-.62 * v * v + .16 * g * abs(v) ** .4 * fade + .13 * math.exp(-(v / .13) ** 2)))[:, None])
    gridsheet(o, np.stack(G, 1), t, mat, 50, out)
def acan(o, p, rot, L=70, W=46, bend=35, lobes=5, curl=.3, z=4, mat='steel', t=1.8):
    """A fluted acanthus leaf growing from p towards rot (degrees) and sweeping sideways by `bend`; its end is cut into rounded lobes that roll forward."""
    nu, nv = o.k.lod((12, lobes * 4), (6, lobes * 2), (int(np.clip(L / 3.4, 12, 26)), lobes * (6 if L > 40 else 4))); U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(-1, 1, nv + 1), indexing='ij'); lob = np.abs(np.cos(lobes * pi / 2 * V)); s = U * (1 - .16 * V ** 2) * (.86 + .14 * lob ** .55) * (1 - .20 * V * np.sign(bend))
    g = np.linspace(0, 1, 60); a = rad(rot) + rad(bend) * g ** 1.4; C = np.r_[[[0, 0]], np.cumsum(np.c_[np.cos(a), np.sin(a)][:-1] * L / 59, axis=0)]; ca = np.interp(s, g, a); hw = W / 2 * (.12 + .88 * np.sin(np.minimum(1, s * 1.2) * pi / 2) ** 1.7) * (1 - .07 * (1 - lob) * s)
    Z = W * (.075 * lob ** .8 * np.minimum(1, s * 2.2) - .20 * V ** 2 * s) + L * curl * (1.3 * s ** 2 - 1.15 * s ** 4.5); x, y = p[0], p[1]
    gridsheet(o, np.stack([x + np.interp(s, g, C[:, 0]) - np.sin(ca) * V * hw, y + np.interp(s, g, C[:, 1]) + np.cos(ca) * V * hw, (p[2] if len(p) > 2 else 0) + z + Z], 2), t, mat, 50)

def bracketpair(o, f, w=26, L=900, D=310, T=30, inset=130, col='#8a5a33'):
    """Two equal brackets f(o) (drawn sideways: wall at x = 0, their upper face at y = 0) with a wooden board on them that is only an example."""
    for _ in o.both():
        with o.at(L / 2 - inset, 0, 0, ry=-90): f()
    with o.sample():
        c = np.array(lin(col)); n = 3; b = D / n
        for i in range(n): o.box((-L / 2, .3, i * b + .3), (L / 2, T, (i + 1) * b - .3), 'wood', c * (1 + .12 * sin(i * 2.4 + 1)), 3 if not o.phone else 0)
GLASS = {'#17251b': '#20260f', '#a9a13a': '#7d7420', '#1a1216': '#241309', '#15161a': '#1b1310', '#17151a': '#1b1310', '#1f4a2a': '#1d4a20', '#3f7a24': '#47801c'}      # the same glass for computers, where light passes through it
KIND = {'bordeaux': [(37.2, 60), (37.2, 182), (36, 194), (31.5, 206), (24, 218), (18, 229), (15.2, 241), (14.3, 256)], 'burgundy': [(39, 40), (39.2, 150), (37.5, 168), (32, 190), (25, 210), (19, 229), (15.6, 245), (14.4, 258)], 'hock': [(35.5, 50), (35.6, 160), (33.5, 182), (28.5, 206), (22, 230), (17, 250), (14.6, 266), (14.3, 272)]}
KLOW = {'bordeaux': [(37, 5), (37, 185), (31.5, 206), (18, 229), (14.4, 250)], 'burgundy': [(39, 5), (39.2, 150), (32, 190), (19, 229), (14.6, 256)], 'hock': [(35.4, 5), (35.6, 160), (28.5, 206), (17, 250), (14.4, 270)]}      # for phones
def bottle(o, at, to, col='#17251b', cap='#6d1420', label='#e8dfc8', kind='bordeaux', cork=False, art=None):
    """A wine bottle from the middle of its base towards the point `to` (optional part). kind = its shape; cork: no capsule, the cork shows; art = colour of a vine leaf printed on the label."""
    a, b = A(*at), A(*to); u = b - a; u /= np.linalg.norm(u)
    many = getattr(o, 'many', False)      # dozens of bottles: fewer faces each
    def L(prof, *k, seg=None, ang=42): fine = o.k.fine; o.k.fine = fine and not many; o.lathe(prof, *k, seg * 6 // 10 if many else seg, ang); o.k.fine = fine
    with o.optional():
        if not o.k.fine:
            o.k.raw = True; o.lathe([(.1, 6), (31, 0), *KLOW[kind], (14.2, 290)], a, u, 'bottle', GLASS.get(col, col), 9 if many else 12, 50)
            if cork: o.lathe([(16.4, 272), (16.4, 285), (10.5, 288), (10.5, 300), (.1, 300)], a, u, 'cloth', '#b48a5a', 7, 50)
            else: o.lathe([(15.2, 246), (15.4, 280), (16.8, 285), (16.4, 298), (.1, 300)] if not many else [(15.2, 246), (16.6, 298), (.1, 300)], a, u, 'gloss', cap, 7 if many else 9, 50); many or o.lathe([(16.2, 262), (16.2, 267)], a, u, 'metal', '#c9a65a', 9)
            o.k.raw = False
        else: q = KIND[kind]; L([(.1, 16), (14, 11), (26, 2.5), (31, 0), (34.5, 1.2), (q[0][0] - .2, 5), *q, (14.2, 288), (.1, 288)], a, u, 'bottle', GLASS.get(col, col), seg=44, ang=60)
        if o.k.fine and cork: L([(14.4, 272), (16.4, 273), (16.6, 284), (15.4, 287), (14.2, 288)], a, u, 'bottle', GLASS.get(col, col), seg=30); L([(10, 287), (10.6, 288), (10.6, 299), (10, 300), (.1, 300)], a, u, 'cloth', '#b48a5a', seg=22)
        elif o.k.fine: L([(15.1, 246), (15.6, 247), (15.4, 280), (16.6, 283), (16.8, 294), (16, 298), (13.5, 299.5), (.1, 300)], a, u, 'gloss', cap, seg=34); L([(15.8, 262), (15.9, 266)], a, u, 'metal', '#c9a65a', seg=34)
        # the paper: front label with a frame, a crest and lines of print, a small one on the back
        up = A(0, 1, 0) if abs(u[1]) < .8 else A(0, 0, 1); f = up - u * (u @ up); f /= np.linalg.norm(f); f = f * .82 + np.cross(u, f) * .57 * (1 if np.cross(u, f)[2] > 0 else -1) if abs(u[1]) < .8 else f; g = np.cross(u, f); ink = np.array(lin(cap)) * .8
        def patch(x0, x1, w0, w1, c, r, n=18): t = np.linspace(w0, w1, n + 1); R_ = lambda x: a + u * x + (np.outer(np.cos(t), f) + np.outer(np.sin(t), g)) * r; q = np.arange(n); o.k.add(np.r_[R_(x0), R_(x1)], [np.stack([q, q + 1, q + n + 2, q + n + 1], 1)], 'cloth', 80, c, solid=False)
        if o.phone:
            r_ = {'bordeaux': 38.6, 'burgundy': 40.7, 'hock': 37}[kind]; patch(58, 152 if kind != 'burgundy' else 146, -1.25, 1.25, label, r_, 4 if many else 6)
            if art: t = np.linspace(0, TAU, 21)[:-1]; k = 24 * np.where(np.arange(20) % 4 == 0, 1.1, np.where(np.arange(20) % 4 == 2, .55, .85)); x_, w_ = 112 + k * np.cos(t), k * np.sin(t) / r_; i = np.arange(20); o.k.add(np.r_[[a + u * 112 + f * (r_ + 1)], a + np.outer(x_, u) + (np.outer(np.cos(w_), f) + np.outer(np.sin(w_), g)) * (r_ + .9)], [np.stack([0 * i, 1 + i, 1 + (i + 1) % 20], 1)], 'cloth', 80, art, solid=False)
            elif many: patch(100, 112, -.8, .8, ink, r_ + .6, 3)
            else: patch(120, 138, -.24, .24, ink, r_ + .8, 1); patch(100, 110, -.8, .8, '#2a2320', r_ + .6, 4)
            patch(76, 80, -.6, .6, '#6a5f54', r_ + .6, 3) if not many else None; return
        rl = q[0][0] + .3
        if art:      # a printed leaf instead of the crest and the title
            t = np.linspace(0, TAU, 61)[:-1]; k = 25 * (.62 + .30 * np.abs(np.cos(t * 2.5)) ** .7 + .05 * np.cos(t * 25)); x_, w_ = 112 + k * np.cos(t), k * np.sin(t) / rl; pt = np.r_[[a + u * 112 + f * (rl + .5)], a + np.outer(x_, u) + (np.outer(np.cos(w_), f) + np.outer(np.sin(w_), g)) * (rl + .4)]
            patch(58, 152, -1.25, 1.25, label, rl); i = np.arange(60); o.k.add(np.r_[pt, pt], [np.stack([0 * i, 1 + i, 1 + (i + 1) % 60], 1), np.stack([0 * i, 1 + (i + 1) % 60, 1 + i], 1) + 61], 'cloth', 80, art, solid=False)
            [patch(x, x + 2.4, -w, w, '#5a4a40', rl + .2) for x, w in ((82, .55), (77, .8), (72, .6), (65, .9))]; patch(143, 146, -.9, .9, art, rl + .2); return
        patch(58, 152, -1.25, 1.25, label, rl); patch(148, 149.5, -1.17, 1.17, ink, rl + .2); patch(60.5, 62, -1.17, 1.17, ink, rl + .2)
        for w in (-1.17, 1.13): patch(60.5, 149.5, w, w + .04, ink, rl + .2, 2)
        patch(120, 138, -.24, .24, ink, rl + .2, 6); patch(104, 111, -.85, .85, '#2a2320', rl + .2); [patch(x, x + 2.2, -w, w, '#6a5f54', rl + .2) for x, w in ((94, .6), (87, .5), (76, .7), (71, .7), (66.5, .4))]; patch(80, 130, 2.5, 3.8, label, rl)
def grapes(o, at, s=1, n=4, r=9, lean=0):
    """A hanging bunch: rows of n, n-1 … berries."""
    x, y = at[0], at[1]; z = at[2] if len(at) > 2 else 0
    for j in range(n):
        for i in range(n - j): o.ball((x + (i - (n - 1 - j) / 2) * r * 1.75 * s + lean * j * r, y - j * r * 1.5 * s, z + (3 if (i + j) % 2 else -2) * s), r * s)
    if o.k.fine:      # a second layer in front and the stalk
        for j in range(n - 1):
            for i in range(n - 1 - j): o.ball((x + (i - (n - 2 - j) / 2) * r * 1.75 * s + lean * j * r, y - (j + .45) * r * 1.5 * s, z + r * .75 * s), r * .92 * s)
        o.rod(spl([(x, y + r * 2.6 * s, z), (x + r * .3 * s, y + r * 1.6 * s, z), (x, y, z)]), max(3, r * .42 * s))
def logs(o, P, L=420, r=48, along='z'):
    """Firewood lying at the points P = (x, y[, radius]) of a cross-section, some of it split (optional part)."""
    with o.optional():
        for i, p in enumerate(P):
            R_ = p[2] if len(p) > 2 else r; l = L * (.92 + .08 * sin(i * 2.1)); ax = (0, 0, 1) if along == 'z' else (1, 0, 0); at = (p[0], p[1], -l / 2 + 10 * sin(i * 3.3)) if along == 'z' else (-l / 2 + 10 * sin(i * 3.3), p[1], p[0]); bark = ('#6b4b34', '#7a573c', '#5c4030')[i % 3]
            (log if o.k.fine else loglow)(o, at, ax, l, R_, bark, i)
def loglow(o, at, ax, l, r, bark, seed):
    """The same piece for phones: a dozen sides, the split face and a few year rings."""
    g = np.random.RandomState(seed * 7 + 1); at, ax = A(*at), A(*ax); u = A(1, 0, 0) if abs(ax[0]) < .9 else A(0, 0, 1); v = np.cross(ax, u); split = seed % 3 == 1; a0 = g.uniform(0, TAU); B, W_ = np.array(lin(bark)), np.array(lin('#d8b078'))
    th = a0 + (np.r_[-1.2, 1.2, np.linspace(1.2, TAU - 1.2, 11)] if split else np.arange(12) * TAU / 12); n = len(th); wood = np.arange(n) < (2 if split else 0); prof = r * (1 + .05 * np.sin(2 * th + g.rand() * 6) + g.uniform(-.03, .03, n)); m = 4; P_, C_ = [], []
    if split: prof[2], prof[-1] = prof[1], prof[0]
    for i in range(m + 1): c = at + ax * l * i / m; q = prof * (1 + np.where(wood, 0, g.uniform(-.025, .025, n))); P_.append(c + np.outer(np.cos(th) * q, u) + np.outer(np.sin(th) * q, v)); C_.append(np.where(wood[:, None], W_ * g.uniform(.86, 1.02, (n, 1)), B * g.uniform(.6, 1.45, (n, 1))))
    i = np.arange(m)[:, None] * n + np.arange(n)[None]; j = np.arange(m)[:, None] * n + (np.arange(n)[None] + 1) % n; o.k.add(np.concatenate(P_), [np.stack([i.ravel(), j.ravel(), (j + n).ravel(), (i + n).ravel()], 1)], 'wood', 48, np.concatenate(C_), solid=False)
    for e in (0, 1):
        V, C = [], []; K = 5; q0 = np.arange(n); q1 = (q0 + 1) % n
        for k in range(K + 1): f = 1 - k / K; q = prof * (1 if k == 0 else f * 1.08); V.append(at + ax * (l if e else 0) + ax * (1 if e else -1) * (.8 if k else 0) + np.outer(np.cos(th) * q, u) + np.outer(np.sin(th) * q, v)); C.append(np.broadcast_to(B * .8 if k == 0 else W_ * (1.04 if k % 2 else .76), (n, 3)))
        F = np.concatenate([np.stack([a * n + q0, a * n + q1, (a + 1) * n + q1, (a + 1) * n + q0], 1) for a in range(K)]); o.k.add(np.concatenate(V), [F if e else F[:, ::-1]], 'wood', 30, np.concatenate(C), solid=False)
def log(o, at, ax, l, r, bark, seed):
    """One piece of firewood: ridged bark, year rings on the sawn ends; every third one is split."""
    g = np.random.RandomState(seed * 7 + 1); at, ax = A(*at), A(*ax); u = A(1, 0, 0) if abs(ax[0]) < .9 else A(0, 0, 1); v = np.cross(ax, u); n = 60; m = 22; th = np.arange(n) * TAU / n; split = seed % 3 == 1; a0 = g.uniform(0, TAU); d = np.angle(np.exp(1j * (th - a0)))
    base = r * (1 + .05 * np.sin(2 * th + g.rand() * 6) + .03 * np.sin(3 * th + g.rand() * 6)); cutr = np.where(np.abs(d) < 1.05, r * .34 / np.maximum(np.cos(d), .3), 1e9) if split else np.full(n, 1e9); wood = cutr < base; prof = np.minimum(base, cutr); B, W_, P_, C_ = np.array(lin(bark)), np.array(lin('#d8b078')), [], []
    ridge = g.uniform(-1, 1, (m + 1, n)); ridge = (ridge + np.roll(ridge, 1, 0) * .8) * np.where(np.arange(n) % 2, 1, -.6); bow = r * .06 * np.sin(np.linspace(0, pi, m + 1) + g.rand())
    for i in range(m + 1):
        q = prof * (.985 if i in (0, m) else 1) + np.where(wood, .35 * ridge[i], r * .038 * ridge[i]); c = at + ax * l * i / m + u * bow[i]; P_.append(c + np.outer(np.cos(th) * q, u) + np.outer(np.sin(th) * q, v)); C_.append(np.where(wood[:, None], W_ * g.uniform(.86, 1.02, (n, 1)), B * np.clip(1 + .5 * ridge[i] + g.uniform(-.12, .12, n), .45, 1.7)[:, None]))
    i = (np.arange(m)[:, None] * n + np.arange(n)[None]); j = (np.arange(m)[:, None] * n + (np.arange(n)[None] + 1) % n); o.k.add(np.concatenate(P_), [np.stack([i.ravel(), j.ravel(), (j + n).ravel(), (i + n).ravel()], 1)], 'wood', 48, np.concatenate(C_), solid=False)
    for e in (0, 1):      # the ends: bark rim, then rings lighter and darker
        c = at + ax * (l if e else 0) + u * bow[-e]; K = 15; V, C = [], []
        for k in range(K + 1): f = 1 - k / K; q = prof * (.985 if k == 0 else f * .955 + .0); V.append(c + ax * (1 if e else -1) * (.8 if k else 0) + np.outer(np.cos(th) * q, u) + np.outer(np.sin(th) * q, v)); C.append(np.broadcast_to(B * .8 if k == 0 else W_ * (1.04 if k % 2 else .80) * (.86 + .16 * f), (n, 3)))
        F = [np.stack([a * n + np.arange(n), a * n + (np.arange(n) + 1) % n, (a + 1) * n + (np.arange(n) + 1) % n, (a + 1) * n + np.arange(n)], 1) for a in range(K)]; F = np.concatenate(F); o.k.add(np.concatenate(V), [F if e else F[:, ::-1]], 'wood', 30, np.concatenate(C), solid=False)
def pot(o, at, r=80, h=120, col='#b5653f', plant=True):
    x, y, z = at; o.lathe([(r * .66, 0), (r * .92, h * .78), (r, h * .78), (r, h), (r * .9, h), (r * .84, h * .85), (.1, h * .85)] if not o.k.fine else [(r * .6, 0), (r * .66, h * .02), (r * .905, h * .75), (r * .915, h * .77), (r * .985, h * .775), (r, h * .795), (r * 1.005, h * .97), (r * .985, h), (r * .915, h), (r * .895, h * .975), (r * .84, h * .85), (.1, h * .87)], (x, y, z), mat='stone', col=col, seg=o.k.lod(32, 14), ang=30)
    o.lathe([(r * .85, 0), (r * .5, h * .035), (.1, h * .03)], (x, y + h * .855, z), mat='stone', col='#33261c', seg=30 if o.k.fine else 9)      # soil
    if plant: tuft(o, (x, y + h * .84, z), r * 1.5)
def tuft(o, at, L=100, W=None, n=None, col='#4f7a35', seed=0):
    """A plant: leaves growing from one point, the outer ones hanging over."""
    n = n or o.k.lod(34, 14, 58); g = np.random.RandomState(int(abs(at[0]) * 3 + abs(at[2]) + L) + seed); c = np.array(lin(col)); o.k.leaf_e = .3
    for i in range(n):
        a = i * 2.4 + g.uniform(-.2, .2); e = rad(12 + 70 * (i / n) + g.uniform(-6, 6)); l = L * g.uniform(.75, 1.15); d = A(cos(a) * cos(e), sin(e), sin(a) * cos(e)); q = np.cross(A(0, 1, 0), d); q /= np.linalg.norm(q); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d, q, np.cross(d, q), A(*at) + d * l * .52
        with o.tf(M): o.k.mat = ('cloth', c * g.uniform(.7, 1.35) * A(g.uniform(.85, 1.25), 1, g.uniform(.8, 1.1))); forge.leaf(o.k, A(0, 0, 0), l, W or l * .3, 0, (0, 0, 1), 0, -.34, 'steel'); o.k.mat = None
    o.k.leaf_e = 1
def meander(o, L, w, z=0, bar=4, h=3):
    """A raised Greek key running along x (length L, w high), centred on 0; z = the surface it lies on."""
    n = max(1, round(L / (w * 1.12))); p = L / n; u = p / 5; v = w / 4
    if o.phone and n > 30: return
    with o.at(-L / 2, 0, z + h / 2):
        P = []
        for i in range(n):
            x = i * p + u * .5; P += [(x, -2 * v), (x, 2 * v), (x + 4 * u, 2 * v), (x + 4 * u, -2 * v)]
            o.k.curve(A(*[(x + a * u, b * v, 0) for a, b in ((4, -.7), (1.5, -.7), (1.5, .75), (2.7, .75))]), bar, h, corner=20)
        o.k.curve(np.c_[P2(P), np.zeros(len(P))], bar, h, corner=20)
def cells(o, nu, nv):
    """How many squares a phone needs where a computer gets nu × nv."""
    if not o.phone or nu * nv <= 160: return nu, nv
    k = math.sqrt((160 / (nu * nv)) ** .7); return max(3, round(nu * k)), max(1, round(nv * k))
def sheetgrid(o, f, nu, nv, t=2, mat='steel', col=None, dent=0, seed=2, ang=30, exact=False):
    """A bent sheet: f(u, v) -> point for u, v in 0..1; dent = depth of the hammer marks; exact: a phone gets nu × nv squares too."""
    if not exact and np.ndim(col) < 2: nu, nv = cells(o, nu, nv)
    U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); P = np.array([f(u, v) for u, v in zip(U.ravel(), V.ravel())], float); G = P.reshape(nv + 1, nu + 1, 3); N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N = N.reshape(-1, 3)
    if dent: P = P + N * (np.random.RandomState(seed).rand(len(P)) * dent)[:, None]
    m = nu + 1; i = (np.arange(nv)[:, None] * m + np.arange(nu)[None]).ravel(); f_ = np.stack([i, i + 1, i + m + 1, i + m], 1); K = len(P); b = np.r_[np.arange(nu), np.arange(nv) * m + nu, (nv * m + np.arange(nu))[::-1] + 1, (np.arange(nv) * m + m)[::-1]]; e = np.r_[b[1:], b[:1]]; b = [*range(0, nu + 1), *[j * m + nu for j in range(1, nv + 1)], *[nv * m + j for j in range(nu - 1, -1, -1)], *[j * m for j in range(nv - 1, 0, -1)]]; b = np.array(b); e = np.roll(b, -1)
    o.k.add(np.r_[P + N * t / 2, P - N * t / 2], [f_, f_[:, ::-1] + K, np.stack([b, b + K, e + K, e], 1)], mat, ang, col, solid=False)
def loops(o, W, H, n=2, w=11, balls=6):
    """The shop's crest of linked loops with balls, W wide, standing on y = 0."""
    x = np.linspace(-W / 2, W / 2, 97); t = (x / W + .5) * n * TAU; y = H / 2 - np.cos(t) * H * .42; k = W / n * .30
    for s in (1, -1): o.rod(np.c_[x + s * k * np.sin(t * 2) * .55, H / 2 - s * np.cos(t) * H * .42], w)
    if balls:
        for i in range(2 * n + 1):
            for s in (1, -1): o.ball(((i / (2 * n) - .5) * W, H / 2 + s * H * .16, 0), balls)
def acanth(o, p, rot, L=70, W=40, z=4, mat='steel', bend=35):
    """A curling acanthus leaf with a small one behind it, growing from p."""
    acan(o, p, rot, L * 1.12, W * 1.45, bend, z=z, mat=mat)
    if not o.phone: acan(o, p, rot - bend * .9, L * .55, W * .7, -bend * .6, 3, z=z - 2, mat=mat)
def res(P, m):
    """m points at equal distances along the line P."""
    P = P2(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, L[-1], m); return np.stack([np.interp(t, L, P[:, j]) for j in range(P.shape[1])], 1)
def norms(P): d = np.gradient(P2(P), axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; return np.c_[-d[:, 1], d[:, 0]]
def weave(o, P, W, n, m, sw=50, t=2.5):
    """Straps woven over the side profile P (x, y), W wide across z: n along it, m across."""
    Q = res(P, 2 * m + 1); N = norms(Q)
    for i in range(n):
        with o.at(z=((i + .5) / n - .5) * W):
            if o.k.fine: k = 6; G = res(P, k * m + 1); K = norms(G); x = np.arange(k * m + 1) / k - .5; o.rod(G + K * (t * np.sin(pi * (x + .5)) * (1 if i % 2 == 0 else -1) * -1 * np.minimum(1, np.minimum(x + .5, m - .5 - x) * 3))[:, None], t, sw, corner=60)
            else: o.rod([Q[0], *[Q[2 * j + 1] + N[2 * j + 1] * t * (1 if (i + j) % 2 else -1) for j in range(m)], Q[-1]], t, sw, corner=20)
    for j in range(m): q = Q[2 * j + 1]; o.bar((*q, -W / 2), (*q, W / 2), sw, t, n=(*N[2 * j + 1], 0))
def sling(o, P, W, t=3, mat='cloth', col='#efe9db', sag=0, m=None):
    """Canvas stretched along the side profile P, W wide."""
    m = m or o.k.lod(30, 12, 64); Q = res(P, m + 1); N = norms(Q); sheetgrid(o, lambda u, v: (lambda i: (*(Q[i] - N[i] * sag * sin(pi * v) * sin(pi * u)), (v - .5) * W))(int(round(u * m))), m, o.k.lod(8, 4, 24), t, mat, col, ang=60)
def cushion(o, a, b, W, t=80, **k):
    """A pad lying on the line a-b of the side profile (its underside there), W wide."""
    a, b = A(*a), A(*b); u = b - a; L = np.linalg.norm(u)
    with o.at(*(a + b) / 2, rz=math.degrees(math.atan2(u[1], u[0]))):
        with o.hor(t / 2): o.pad(L, W, t, **k)
def wheel(o, x, y, z, r, n=6, w=20):
    with o.at(x, y, z): o.hoop(r - 6, 12, w); o.lathe([(16, -w * .8), (18, -w * .6), (18, w * .6), (16, w * .8)], axis=(0, 0, 1)); [o.bar((14, 0, 0), (r - 8, 0, 0), 9) for _ in o.spin(n)]
