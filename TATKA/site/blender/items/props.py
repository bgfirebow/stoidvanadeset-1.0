"""Things that stand on the furniture in the photos: glasses, baskets, plants, books … A phone gets the same things with far fewer faces.
They are never part of the piece, so every design puts them inside `with o.optional():` (shown when the visitor asks for them).
`at` is always the middle of the underside."""
from .core import *

def leaves(o, L, kind='ivy', mat='cloth'):
    """Many small leaves in one go. L: (foot, direction of the tip, side it is seen from, length, width, colour)."""
    if not L: return
    if o.phone: return leaflow(o, L[::2], kind, mat)
    side = {'ivy': [(0, 0), (-.09, .38), (.13, 1), (.36, .52), (.52, .74), (.74, .30), (1, 0)], 'oval': [(0, 0), (.16, .55), (.42, 1), (.72, .72), (1, 0)], 'olive': [(0, 0), (.3, 1), (.7, .8), (1, 0)]}[kind]
    m = len(side); V, F, C = [], [], []
    for p, d, n, l, w, c in L:
        p, d, n = A(*p), A(*d), A(*n); d = d / (np.linalg.norm(d) + 1e-9); s = np.cross(n, d); s /= np.linalg.norm(s) + 1e-9; n = np.cross(d, s); c = np.array(lin(c) if isinstance(c, str) else c); g = lambda u, v: p + d * l * u + s * w / 2 * v + n * l * (.10 * abs(v) - .30 * (u - .35) ** 2)
        Q = [g(.38, 0)] + [g(u, v) for u, v in side] + [g(u, -v) for u, v in side[1:-1]]; col = [c * 1.12] + [c * (.86 + .22 * u) for u, _ in side] + [c * (.80 + .22 * u) for u, _ in side[1:-1]]; k = len(V)
        a = [(0, i + 1, i + 2) for i in range(m - 1)]; R_ = [1, *range(m + 1, 2 * m - 1), m]; b = [(0, R_[i + 1], R_[i]) for i in range(m - 1)]; T_ = np.array(a + b); V += Q; C += col; F.append(T_ + k)
    V, C, F = np.array(V), np.clip(np.array(C), 0, 1), np.concatenate(F); N = len(V); o.k.add(np.r_[V, V], [F, F[:, ::-1] + N], mat, 75, np.r_[C, C], solid=False)

def leaflow(o, L, kind, mat):
    """The same leaves for phones: one folded diamond each, half as many but larger."""
    p, d, n, l, w = (np.array([A(*q[i]) if i < 3 else [q[i]] for q in L], float) for i in range(5)); c = np.array([np.array(lin(q[5]) if isinstance(q[5], str) else q[5]) for q in L]); un = lambda v: v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9); d = un(d); s = un(np.cross(n, d)); n = np.cross(d, s); l = l * 1.32; w = w * (1.45 if kind != 'ivy' else 1.3); at = {'ivy': .30, 'oval': .42, 'olive': .4}[kind]
    V = np.stack([p, p + d * l * at + s * w / 2 + n * l * .07, p + d * l - n * l * .12, p + d * l * at - s * w / 2 + n * l * .07], 1).reshape(-1, 3); C = np.stack([c * .84, c * .98, c * 1.1, c * .92], 1).reshape(-1, 3).clip(0, 1); k = np.arange(len(L))[:, None] * 4; F = np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]); N = len(V); o.k.add(np.r_[V, V], [F, F[:, ::-1] + N], mat, 30, np.r_[C, C], solid=False)
def stem(o, P, w):
    """A thin stalk; three-sided on phones."""
    if o.phone: o.k.sweep(res(P, 5), o.k.circ(w * .6, 3), (0, 0, 1), cap=None)
    else: o.rod(P, w)
def hoopring(o, prof, at=(0, 0, 0), axis=(0, 1, 0), mat='steel', col=None):      # a turned band, open in the middle
    p = P2(prof); q = np.roll(p, -1, 0); p = p if (p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum() > 0 else p[::-1]; o.k.lathe(np.r_[p, p[:1]], at, axis, seg=o.n(48, int(min(20, 8 + p[:, 0].max() * .08))), mat=mat, col=col, caps=False)
class coarse:
    """Fewer faces, for things that stand in piles."""
    def __init__(s, o): s.k = o.k
    def __enter__(s): s.old = s.k.fine; s.k.fine = False
    def __exit__(s, *e): s.k.fine = s.old
class lean:
    """Many thin bars on a phone: the plainer curves of the big gates and railings. Changes nothing on a computer."""
    def __init__(s, o): s.k = o.k
    def __enter__(s): s.old = s.k.soft, s.k.thrift; s.k.soft = False; s.k.thrift = True
    def __exit__(s, *e): s.k.soft, s.k.thrift = s.old
def tint(g, c, a=.25): c = np.array(lin(c)); return np.clip(c * g.uniform(1 - a, 1 + a) * A(g.uniform(.9, 1.12), 1, g.uniform(.85, 1.1)), 0, 1)

def ivy(o, at, R_=130, H=160, vines=9, seed=1, col='#3f6b2c', leaf=34, face=None, up=.55):
    """A trailing plant: vines that rise from `at`, lean out as far as R_ and hang H below it. face = (first, last) direction in degrees, 90 = towards the viewer."""
    g = np.random.RandomState(seed); L = []; at = A(*at); f0, f1 = face or (0, 360)
    for i in range(vines):
        a = rad(f0 + (f1 - f0) * (i + g.uniform(.2, .8)) / vines); d = A(cos(a), 0, sin(a)); r = R_ * g.uniform(.38, 1.12); h = H * g.uniform(.2, 1.1); P = spl([at, at + d * r * .35 + A(0, R_ * up * g.uniform(.6, 1.1), 0), at + d * r * .8 + A(0, R_ * .22, 0), at + d * r + A(0, -h * .5, 0), at + d * r * g.uniform(.85, 1.1) + A(0, -h, 0)], 5)
        with o.mat('cloth', '#4a5a2a'): stem(o, P, 2.6) if o.phone else o.rod(P, 2.6, e='t')
        q = res(P, max(4, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / (leaf * .52)))); t = np.gradient(q, axis=0)
        for j in range(1, len(q)):
            s = np.cross(t[j], A(0, 1, 0) + d * .3); s /= np.linalg.norm(s) + 1e-9; k = 1 if j % 2 else -1; v = d * g.uniform(.3, .8) + s * k * g.uniform(.5, 1) + A(0, g.uniform(-.7, .1), 0); l = leaf * g.uniform(.65, 1.15); L.append((q[j], v, d + A(0, .8, 0) + g.uniform(-.3, .3, 3), l, l * .95, tint(g, col, .32)))
    leaves(o, L)

def bush(o, at, R_=90, H=120, n=110, seed=1, col='#4a7433', leaf=30, kind='oval', w=.55):
    """A dense plant: leaves pointing out of a dome."""
    g = np.random.RandomState(seed); at = A(*at); L = []
    for i in range(n): a = i * 2.39996; e = math.asin(1 - 1.05 * (i + .5) / n); d = A(cos(a) * cos(e), sin(e), sin(a) * cos(e)); r = g.uniform(.45, 1); l = leaf * g.uniform(.7, 1.2); L.append((at + A(0, H * .25, 0) + d * A(R_, H * .75, R_) * r, d + g.uniform(-.5, .5, 3) - A(0, .15, 0), d + A(0, .7, 0), l, l * w, tint(g, col)))
    leaves(o, L, kind)
    with o.mat('cloth', '#55602f'): [stem(o, [at, at + A(cos(i * 1.3) * R_ * .4, H * .5, sin(i * 1.3) * R_ * .4), at + A(cos(i * 1.3) * R_ * .7, H * .75, sin(i * 1.3) * R_ * .7)], 2.4) for i in range(o.n(9, 5))]

def bloom(o, at, d, r=26, col='#c0263a', kind='rose', seed=0):
    """One open flower at `at` that looks towards d."""
    g = np.random.RandomState(seed); d = A(*d) / np.linalg.norm(A(*d)); u = np.cross(d, A(0, 1, .01) if abs(d[1]) < .95 else A(1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); c0 = np.array(lin(col)); V, F, C = [], [], []; at = A(*at)
    for k, n in enumerate(o.n((3, 5, 6, 7), (3, 4, 6) if r > 25 else (3, 5)) if kind == 'rose' else o.n((13, 12), (9,))):
        for i in range(n):
            a0 = TAU * (i + .5 * (k % 2)) / n + g.uniform(-.12, .12); hw = TAU / n * (.72 if kind == 'rose' else .46); K = len(V); nu, nv = o.n((4, 3), (2, 1))
            for y in range(nv + 1):
                for x in range(nu + 1):
                    s = x / nu * 2 - 1; t = y / nv; a = a0 + s * hw * (.55 + .45 * t if kind == 'rose' else math.sin(pi * (.25 + .6 * t)))
                    if kind == 'rose': q = r * (.10 + .20 * k + t * (.10 + .10 * k)) * (1 + .10 * s * s * t); z = r * ((.62 - .13 * k) * t * (1 - .28 * s * s) - .05 * k)
                    else: q = r * (.16 + .84 * t); z = r * ((.20 - .12 * k) * t - .1 * t * t)
                    V.append(at + (u * cos(a) + v * sin(a)) * q + d * z); C.append(c0 * (.62 + .46 * t) * g.uniform(.95, 1.05))
            for y in range(nv):
                for x in range(nu): F.append([K + y * (nu + 1) + x, K + y * (nu + 1) + x + 1, K + (y + 1) * (nu + 1) + x + 1, K + (y + 1) * (nu + 1) + x])
    V, F, C = np.array(V), np.array(F), np.clip(np.array(C), 0, 1); N = len(V); o.k.add(np.r_[V, V], [F, F[:, ::-1] + N], 'cloth', 70, np.r_[C, C], solid=False)
    o.k.lathe([(.1, -r * .12), (r * .2, -r * .02), (r * (.16 if kind == 'rose' else .24), r * .12), (.1, r * .2)], at, d, mat='cloth', col=col if kind == 'rose' else '#d8a020', seg=o.n(9, 5), ang=70)

def flowers(o, at, h=170, R_=70, n=9, cols=('#c0263a',), r=24, kind='rose', seed=1, leaf='#3f6b2c'):
    """A bunch standing at `at` (the rim of the vase), h high."""
    g = np.random.RandomState(seed); at = A(*at); L = []
    for i in range(n):
        a = i * 2.39996; q = R_ * math.sqrt((i + .3) / n); top = at + A(cos(a) * q, h * g.uniform(.78, 1) - q * .35, sin(a) * q); P = spl([at + A(cos(a), 0, sin(a)) * 5, (at + top) / 2 + A(0, h * .08, 0), top], 5)
        with o.mat('cloth', '#4c6a2e'): stem(o, P, 3)
        bloom(o, top, top - P[-3] + A(0, 6, 5), r * g.uniform(.85, 1.1), cols[i % len(cols)], kind, i + seed)
        for j in (4, 6, 8): d = A(cos(a + j), .5, sin(a + j)); L.append((P[min(j, len(P) - 2)], d, A(0, 1, .4), r * 1.9, r * .95, tint(g, leaf)))
    leaves(o, L, 'oval')

def grass(o, at, L_=220, n=46, R_=60, seed=1, col='#5d8a3a', w=7):
    g = np.random.RandomState(seed); at = A(*at); V, F, C = [], [], []; n, w, m = o.n((n, w, 5), (int(n * .5), w * 1.7, 3))
    for i in range(n):
        a = i * 2.39996; d = A(cos(a), 0, sin(a)); s = A(-sin(a), 0, cos(a)); l = L_ * g.uniform(.6, 1.1); b = g.uniform(.15, .75); f = at + d * R_ * g.uniform(0, .5); c = tint(g, col); K = len(V)
        for j in range(m + 1): t = j / m; q = f + d * l * b * t ** 2 + A(0, l * (t - .38 * b * t ** 3), 0); h = w / 2 * (1 - t ** 2.2) + .15; V += [q - s * h, q + s * h]; C += [c * (.6 + .6 * t)] * 2
        F += [[K + 2 * j, K + 2 * j + 1, K + 2 * j + 3, K + 2 * j + 2] for j in range(m)]
    V, F, C = np.array(V), np.array(F), np.clip(np.array(C), 0, 1); N = len(V); o.k.add(np.r_[V, V], [F, F[:, ::-1] + N], 'cloth', 75, np.r_[C, C], solid=False)

# ---- glass and china ------------------------------------------------------------------------------------------------------------------
def wineglass(o, at, h=175, r=36, stem=None, wine=None):
    """A wine glass; stem = colour of a coloured foot; wine = colour of what is in it."""
    k = h / 175; q = r / 36; o.lathe([(3.4 * k, 78 * k), (20 * q, 87 * k), (33 * q, 104 * k), (37 * q, 124 * k), (35 * q, 150 * k), (31 * q, 175 * k), (30 * q, 175 * k), (34 * q, 150 * k), (36 * q, 124 * k), (32 * q, 105 * k), (19 * q, 89 * k), (.1, 84 * k)], at, mat='glass', ang=60)
    o.lathe([(.1, 0), (33 * q, 0), (33.5 * q, 1.6), (16 * q, 4.5), (5, 10 * k), (3.4, 18 * k), (3.3, 66 * k), (5, 74 * k), (3.4, 79 * k)], at, mat='bottle' if stem else 'glass', col=stem, ang=60)
    if not o.phone: o.k.curve(np.c_[oval(30.5 * q, n=30)[:, 0], np.full(31, 0.), oval(30.5 * q, n=30)[:, 1]] + A(*at) + A(0, 175 * k, 0), 1.1, 1.1, True, (0, 1, 0), mat='edge')
    else:
        with o.mat('edge'): o.k.sweep(np.c_[oval(30.5 * q, n=12)[:-1, 0], np.full(12, 0.), oval(30.5 * q, n=12)[:-1, 1]] + A(*at) + A(0, 175 * k, 0), o.k.circ(1.2, 3), (0, 1, 0), closed=True)
    if wine: o.lathe([(.1, 85 * k), (19 * q, 89.5 * k), (32 * q, 105.5 * k), (35 * q, 122 * k), (.1, 122 * k)], at, mat='bottle', col=wine, ang=50)
def tumbler(o, at, h=95, r=36, col=None):
    o.lathe([(.1, 0), (r * .8, 0), (r * .84, 2), (r, h), (r - 2, h), (r * .8, 7), (.1, 7)], at, mat='bottle' if col else 'glass', col=col, ang=40)
VASE = {'slim': [(.30, 0), (.34, .02), (.62, .22), (.66, .34), (.46, .56), (.20, .76), (.17, .90), (.27, 1)], 'round': [(.42, 0), (.46, .02), (.82, .22), (1, .46), (.86, .70), (.48, .87), (.42, .93), (.54, 1)], 'urn': [(.40, 0), (.44, .03), (.24, .09), (.30, .14), (.78, .34), (1, .56), (.92, .72), (.52, .84), (.44, .92), (.60, 1)],
        'jar': [(.72, 0), (.80, .03), (.92, .30), (.96, .62), (.84, .84), (.60, .92), (.62, 1)], 'flute': [(.62, 0), (.66, .02), (.42, .12), (.44, .35), (.62, .70), (1, 1)]}
def vase(o, at, h=260, r=70, col='#a3202c', kind='slim', mat='gloss', handles=None):
    p = spl(np.array(VASE[kind]) * (r, h), 5); o.lathe(np.r_[p, [(p[-1][0] - 3, h), (p[-6][0] - 3, p[-6][1]), (.1, p[-9][1])]], at, mat=mat, col=col, ang=60)
    if handles:
        with o.mat(mat if mat != 'bottle' else 'gloss', handles if isinstance(handles, str) else col), o.at(*at):
            for _ in o.both(): o.rod(spl([(r * .50, h * .93), (r * .95, h * .98), (r * 1.12, h * .82), (r * .90, h * .66)]), r * .13, r * .17)
def pitcher(o, at, h=210, r=62, col='#efe7d6', mat='gloss', turn=0):
    with o.at(*at, ry=turn):
        n = o.n(40, 14); R_ = []; p = spl([(r * .62, 0), (r * .66, h * .02), (r, h * .30), (r * .96, h * .48), (r * .60, h * .76), (r * .58, h * .86), (r * .74, h)], o.n(5, 2)); a = np.arange(n) * TAU / n
        for i, (q, y) in enumerate(p): s = max(0, (y / h - .72) / .28) ** 2; k = 1 + .42 * s * np.exp(-((((a + pi) % TAU) - pi) / .34) ** 2); R_.append(np.c_[np.cos(a) * q * k, y + h * .07 * s * (k - 1) / .42, -np.sin(a) * q * k])
        for s, y in ((.95, 0), (.92, h * .12), (.86, h * .3)): R_.append(np.c_[R_[len(p) - 1][:, 0] * s, R_[len(p) - 1][:, 1] - y, R_[len(p) - 1][:, 2] * s])
        o.k.loft(R_, mat, 60, col)
        with o.mat(mat, col): o.rod(spl([(-r * .62, h * .90), (-r * 1.05, h * .97), (-r * 1.45, h * .74), (-r * 1.32, h * .42), (-r * .96, h * .30)]), r * .20, r * .28)
def plates(o, at, n=6, r=95, col='#efeae0'):
    with coarse(o): [o.lathe([(.1, 0), (r * .55, 0), (r * .6, 1.5), (r, 11), (r, 13), (r * .58, 4.5), (.1, 4)], (at[0] + sin(i * 2.1) * 1.2, at[1] + i * 6.5, at[2] + cos(i * 1.7) * 1.2), mat='gloss', col=col, seg=o.n(44, 14)) for i in range(n)]
def plateup(o, at, r=95, col='#e9e3d6', rim='#4f6d8f', tilt=-14, turn=0):
    """A plate on show, leaning back."""
    with o.at(*at, rx=tilt, ry=turn): o.lathe([(.1, -3), (r * .6, -3), (r, 5), (r, 7), (r * .62, 0), (.1, 0)], (0, r, 0), (0, 0, 1), mat='gloss', col=col); hoopring(o, [(r * .80, 3.2), (r * .97, 6.8), (r * .96, 7.4), (r * .79, 3.8)], (0, r, 0), (0, 0, 1), mat='gloss', col=rim); o.lathe([(.1, .4), (r * .36, .4), (r * .30, 1.2), (.1, 1.2)], (0, r, 0), (0, 0, 1), mat='gloss', col=rim)
def bowl(o, at, r=110, h=70, col='#c9a35a', mat='gloss', stripe=None):
    p = spl([(r * .40, 0), (r * .42, h * .06), (r * .74, h * .34), (r * .93, h * .72), (r, h)], 5); o.shade(p, at, 3, mat, col)
    if stripe: [hoopring(o, [(np.interp(h * t, p[:, 1], p[:, 0]) + .4, h * t), (np.interp(h * t, p[:, 1], p[:, 0]) + 1.4, h * (t + .025)), (np.interp(h * (t + .07), p[:, 1], p[:, 0]) + .4, h * (t + .07))], at, mat=mat, col=stripe) for t in (.45, .65, .85)]
def fruit(o, at, r=36, col='#b5281f', lean=0):
    x, y, z = at; g = np.random.RandomState(int(abs(x) * 3 + abs(z) * 7 + r)); a = g.uniform(0, TAU); u = A(sin(a) * .5, 1, cos(a) * .5); o.k.lathe([(.1, -r * .84), (r * .3, -r * .92), (r * .72, -r * .72), (r * .98, -r * .1), (r * .95, r * .3), (r * .62, r * .78), (r * .28, r * .84), (.1, r * .66)], at, u, mat='gloss', col=col, ang=80); u = u / np.linalg.norm(u)
    with o.mat('wood', '#4a3018'): o.rod([A(*at) + u * r * .62, A(*at) + u * r * .95 + A(1, 0, 1), A(*at) + u * r * 1.15 + A(4, 0, 2)], r * .10)
def heap(o, at, R_=80, n=9, r=34, cols=('#b5281f', '#c9a03a', '#7d9a34')):
    """Fruit piled up in a bowl whose rim is at `at`."""
    k = 0; x, y, z = at
    for q, m, dy in ((R_ - r * .75, max(4, int(TAU * (R_ - r) / (r * 2))), 0), (R_ * .34, 3, r * .95), (0, 1, r * 1.7)):
        for i in range(m):
            if k >= n: return
            a = i * TAU / m + dy; fruit(o, (x + cos(a) * q, y + dy, z + sin(a) * q), r * (1 + .07 * sin(k * 2.3)), cols[k % len(cols)]); k += 1
def squash(o, at, r=60, col='#d07a22', h=None, ribs=10):
    n = o.n(60, 20); a = np.arange(n) * TAU / n; h = h or r * 1.3; w = 1 - .10 * np.abs(np.cos(a * ribs / 2)) ** 3 * 1.4; x, y, z = at; c = np.array(lin(col))
    R_ = [np.c_[x + np.cos(a) * r * s * (1 + (w - 1) * m), np.full(n, y + h * t), z + np.sin(a) * r * s * (1 + (w - 1) * m)] for s, t, m in ((.25, .03, .4), (.6, 0, .8), (.88, .16, 1), (1, .44, 1), (.93, .72, 1), (.68, .92, 1), (.36, .99, 1), (.12, .93, .6))]; o.k.loft(R_, 'gloss', 60, c)
    with o.mat('wood', '#6d6a3a'): o.rod([(x, y + h * .92, z), (x + 2, y + h * 1.08, z), (x + r * .2, y + h * 1.22, z)], r * .18, e='f-')
def mug(o, at, h=92, r=40, col='#efe8da', turn=30):
    with o.at(*at, ry=turn):
        o.shade([(r * .84, 0), (r * .92, 4), (r, h * .5), (r, h)], (0, 0, 0), 3.5, 'gloss', col); o.lathe([(.1, 3), (r * .9, 3)], mat='gloss', col=col)
        with o.mat('gloss', col): o.rod(spl([(r * .96, h * .80), (r * 1.45, h * .84), (r * 1.62, h * .52), (r * 1.35, h * .22), (r * .96, h * .18)]), 8, 11)
def scent(o, at, seed=0):
    """A small bottle of perfume or a jar of cream."""
    k = seed % 5; x, y, z = at; c = ('#c98a4a', '#d8c36a', '#8fb8c4', '#c98f9f', '#9fb07a')[(seed * 3) % 5]
    if k == 0: o.box((x - 24, y, z - 13), (x + 24, y + 62, z + 13), 'bottle', c, 4); o.lathe([(8, 0), (8, 8), (11, 8), (11, 28), (.1, 28)], (x, y + 62, z), mat='metal', col='#c9a65a')
    elif k == 1: o.lathe([(.1, 0), (25, 0), (27, 3), (27, 52), (18, 62), (8, 66), (8, 72), (.1, 72)], at, mat='bottle', col=c); o.ball((x, y + 82, z), 12, mat='metal', col='#d8d4cc')
    elif k == 2: o.lathe([(.1, 0), (29, 0), (30, 2), (30, 26), (.1, 26)], at, mat='gloss', col='#efe9e0'); o.lathe([(31, 26), (31, 42), (29, 44), (.1, 44)], at, mat='metal', col='#c9b48a')
    elif k == 3: o.lathe([(.1, 0), (16, 0), (17, 2), (17, 84), (.1, 84)], at, mat='bottle', col=c); o.lathe([(12, 84), (12, 112), (.1, 112)], at, mat='gloss', col='#26221f')
    else: o.lathe([(.1, 0), (18, 0), (30, 10), (34, 28), (28, 46), (12, 56), (8, 60), (8, 68), (.1, 68)], at, mat='bottle', col=c); o.lathe([(10, 66), (13, 74), (5, 88), (.1, 92)], at, mat='glass')
# ---- wicker, wood, cloth, paper ----------------------------------------------------------------------------------------------------------
def braid(o, P, w=9, col='#a9803f'):
    """A plaited rim along the closed line P."""
    P = P2(P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(24, int(l[-1] / (w * .8)))
    if o.phone:
        shut = np.linalg.norm(P[0] - P[-1]) < .01; q = res(P, int(np.clip(l[-1] / (w * 5), 8, 21)))
        with o.mat('wicker', col): o.k.sweep(q[:-1] if shut else q, o.k.circ(w * .5, 4), np.eye(3)[int(np.argmin(np.ptp(P, axis=0)))], closed=shut)
        return
    q = res(P, m + 1); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; s = np.cross(t, A(0, 1, 0)); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; n = max(4, round(l[-1] / (w * 4.4))); h = np.linspace(0, TAU * n, m + 1)
    shut = np.linalg.norm(P[0] - P[-1]) < .01; ax = np.eye(3)[int(np.argmin(np.ptp(P, axis=0)))]
    with o.mat('wicker', col): [o.k.sweep((q + s * (np.cos(h + a) * w * .30)[:, None] + A(0, 1, 0) * (np.sin(h + a) * w * .30)[:, None])[:m if shut else None], o.k.circ(w * .31, 6), ax, closed=shut, ang=75) for a in (0, pi)]
def basketry(o, at, w=300, d=220, h=150, col='#a9803f', flare=1.10, r=None, handle=False, sides=False, liner=None):
    """A woven basket, open on top. handle: a hoop over it; sides: a loop at each end; liner: colour of a cloth that hangs over the rim."""
    r = r or min(w, d) * .22; x, y, z = at; m = o.n(7, 2); K = 4 * m + 4; R_ = lambda k, yy, e=0: np.c_[rect((w - 2 * e) * k, (d - 2 * e) * k, max(4, (r - e) * k), m)[:-1, 0] + x, np.full(K, y + yy), rect((w - 2 * e) * k, (d - 2 * e) * k, max(4, (r - e) * k), m)[:-1, 1] + z]; f = lambda t: 1 + (flare - 1) * t ** .8; c = np.array(lin(col))
    o.k.loft([R_(f(0) * .97, 0), *[R_(f(t), h * t) for t in o.n((.02, .25, .5, .75, 1), (.02, .5, 1))], *[R_(f(t), h * t, 7) for t in o.n((1, .5, .06), (1, .06))]], 'wicker', 50, c); top = R_(f(1), h, 3); braid(o, np.r_[top, top[:1]], 12, col); bot = R_(f(0), 5, 1); braid(o, np.r_[bot, bot[:1]], 9, col)
    if handle: X = w * f(1) / 2; braid(o, np.c_[res(spl([(-X, h - 25), (-X * .92, h + w * .22), (0, h + w * .46), (X * .92, h + w * .22), (X, h - 25)]), 40), np.zeros(40)] + A(x, y, z), 13, col)
    if sides:
        for s in (1, -1): X = s * w * f(1) / 2; q = arc(0, h - 6, 38, 0, 180, 14, 40); braid(o, np.c_[X + 0 * q[:, 0], q[:, 1], q[:, 0]] + A(x, y, z), 9, col)
    if liner: e = [R_(f(1), h + 5, 6), R_(f(1), h + 9, 0), R_(f(1), h + 4, -9), R_(f(1), h * .72, -11)]; k = np.arange(K); e[-1][:, 1] += 9 * np.sin(k * 2.2); o.k.loft(e, 'cloth', 60, liner, caps=False); o.k.loft([q[::-1] for q in e], 'cloth', 60, liner, caps=False)
def straw(o, at, w, d, n=150, col='#d3b56a', seed=2, h=22):
    g = np.random.RandomState(seed); x, y, z = at; V, F, C = [], [], []; n, k = o.n((n, 1.6), (n // 3, 3.2))
    for i in range(n):
        p = A(x + g.uniform(-.46, .46) * w, y + g.uniform(-.3, 1) * h, z + g.uniform(-.46, .46) * d); a = g.uniform(0, TAU); v = A(cos(a), g.uniform(-.2, .5), sin(a)) * g.uniform(25, 60); s = A(-sin(a), 0, cos(a)) * k; K = len(V); V += [p - s, p + s, p + v + s, p + v - s]; F.append([K, K + 1, K + 2, K + 3]); C += [tint(g, col)] * 4
    V, F, C = np.array(V), np.array(F), np.array(C); N = len(V); o.k.add(np.r_[V, V], [F, F[:, ::-1] + N], 'cloth', 30, np.r_[C, C], solid=False)
def towels(o, at, w=280, d=190, n=4, cols=('#e8e2d4', '#b9a98c', '#8f7d63'), t=26):
    """Folded towels in a pile, the folds towards the viewer."""
    x, y, z = at
    for i in range(n):
        Y = y + i * (t + 1) + t / 2; e = t * .24; W = w * (1 - .02 * (i % 3)); P = spl([(z - d / 2, Y - e), (z + d / 2 - t * .5, Y - e), (z + d / 2 - 2, Y), (z + d / 2 - t * .5, Y + e), (z - d / 2, Y + e)], o.n(5, 3)); P = np.c_[np.full(len(P), x + 2 * sin(i * 2)), P[:, 1], P[:, 0]]; c = np.array(lin(cols[i % len(cols)]))
        if o.phone:
            P = A(*[(x + 2 * sin(i * 2), Y + b * e, z + a) for a, b in ((-d / 2, -1), (d / 2 - t * .5, -1), (d / 2 - t * .2, -.7), (d / 2 - 2, 0), (d / 2 - t * .2, .7), (d / 2 - t * .5, 1), (-d / 2, 1))]); sec = lambda h, w_: A([h, -w_], [h, w_], [-h, w_], [-h, -w_])
            with o.mat('cloth', c): o.k.sweep(P, sec(t * .25, W / 2), (1, 0, 0), ang=70)
            with o.mat('cloth', c * .8): o.k.sweep(P[1:-1] + A(0, 0, 1), sec(t * .27, W * .03), (1, 0, 0), ang=70)
            continue
        with o.mat('cloth', c): o.k.curve(P, t * .50, W, False, (1, 0, 0))
        with o.mat('cloth', c * .8): o.k.curve(P + A(0, 0, .8), t * .52, W * .06, False, (1, 0, 0))
def drape(o, x, y, z, w=260, L=420, col='#e8e2d4', back=None, r=9, stripe=None, seed=1):
    """A towel hung over a rail that runs along x at (x, y, z)."""
    g = np.random.RandomState(seed); back = back or L * .75; ph = g.rand(3) * 6; tot = L + back
    def f(u, v): s = v * tot; X = (u - .5) * w; q = s - L; fold = (sin(X / w * 13 + ph[0]) * 3.2 + sin(X / w * 29 + ph[1]) * 1.3) * min(1, abs(q) / 120); return (x + X * (1 - .05 * min(1, abs(q) / 200)), y + r - (0 if abs(q) < 14 else abs(q) - 14) - (q / 14) ** 2 * 2 * (abs(q) < 14) - 2 * (abs(q) >= 14), z + (r + 1.5) * max(-1, min(1, -q / 14)) + fold * (1 if q < 0 else -1))
    c = np.array(lin(col)); nu = o.n(34, 9); sheetgrid(o, f, nu, o.n(60, 18), 3.2, 'cloth', c, ang=60, exact=True)
    if stripe: [sheetgrid(o, lambda u, v, a=a: (lambda p: (p[0], p[1], p[2] + 1.9))(f(u, (a + v * .03) )), nu, o.n(3, 1), 1, 'cloth', np.array(lin(stripe)), ang=60) for a in (.06, .12)]
def hat(o, at, r=150, col='#cdb887', band='#4a3526', tilt=0):
    with o.at(*at, rz=tilt): o.lathe(spl([(r * .1, 0), (r * .6, 2), (r * .92, 10), (r, 20), (r * .96, 24), (r * .6, 10), (r * .54, 16), (r * .52, 80), (r * .44, 104), (r * .2, 108), (.1, 100)], 4), mat='wicker', col=col, ang=60); hoopring(o, [(r * .56, 14), (r * .555, 38), (r * .52, 40)], mat='cloth', col=band)
def hatbox(o, at, r=120, h=130, col='#b89f7d', band='#5a3a2a'):
    o.lathe([(.1, 0), (r, 0), (r, h * .8), (.1, h * .8)], at, mat='cloth', col=col); o.lathe([(r + 4, h * .74), (r + 5, h * .76), (r + 5, h), (r + 3, h + 2), (.1, h + 3)], at, mat='cloth', col=col); hoopring(o, [(r + 5.6, h * .80), (r + 5.6, h * .88), (r + 3, h * .84)], at, mat='cloth', col=band)
    with o.mat('cloth', band): o.box((at[0] - 9, at[1] + h + 2.5, at[2] - r), (at[0] + 9, at[1] + h + 4, at[2] + r), 'cloth', band, 0)
def carton(o, at, w=180, h=110, d=130, col='#c9b48f', lid=True, mat='cloth', label=None, turn=0):
    with o.at(*at, ry=turn):
        o.box((-w / 2, 0, -d / 2), (w / 2, h * (.78 if lid else 1), d / 2), mat, col, 2)
        if lid: o.box((-w / 2 - 3, h * .70, -d / 2 - 3), (w / 2 + 3, h, d / 2 + 3), mat, np.array(lin(col)) * .92, 2)
        if label: o.box((-w * .2, h * .22, d / 2), (w * .2, h * .52, d / 2 + 1), 'cloth', label, 0)
def flat_books(o, at, n=4, w=200, d=150, seed=0, cols=('#5d2a22', '#2f4a63', '#6d5a35', '#3c4a34', '#8a7a60')):
    """Books lying on top of each other."""
    g = np.random.RandomState(seed); x, y, z = at
    for i in range(n):
        t = g.uniform(18, 34); W, D_ = w * g.uniform(.82, 1), d * g.uniform(.85, 1)
        with o.at(x, y, z, ry=g.uniform(-9, 9)): o.box((-W / 2, 0, -D_ / 2), (W / 2, 3, D_ / 2), 'cloth', cols[(i + seed) % 5], 1); o.box((-W / 2, t - 3, -D_ / 2), (W / 2, t, D_ / 2), 'cloth', cols[(i + seed) % 5], 1); o.box((-W / 2, 0, -D_ / 2), (-W / 2 + 4, t, D_ / 2), 'cloth', cols[(i + seed) % 5], 1); o.box((-W / 2 + 4, 3, -D_ / 2 + 4), (W / 2 - 4, t - 3, D_ / 2 - 4), 'cloth', '#e9dfc8', 0)
        y += t + .3
def photo(o, at, w=130, h=170, col='#8a6a3a', pic='#b9b09c', turn=0, tilt=-12):
    """A picture in a stand-up frame."""
    with o.at(*at, ry=turn), o.at(rx=tilt):
        with o.mat('metal' if col.startswith('#c') else 'wood', col), o.at(0, h / 2): frame(o, w, h, 14, 11)
        o.box((-w / 2 + 10, 10, -4), (w / 2 - 10, h - 10, 1), 'cloth', '#efe9dc', 0); o.box((-w / 2 + 28, 30, 0), (w / 2 - 28, h - 30, 1.8), 'cloth', pic, 0); o.k.lathe([(.1, 0), (w * .13, 0), (w * .15, 1), (.1, 1.4)], (0, h * .58, 1.8), (0, 0, 1), mat='cloth', col='#6b4f3a')
def bucket(o, at, r=95, h=170, col='#a8adb0', handle=True):
    o.shade([(r * .74, 0), (r * .76, 3), (r * .97, h * .94), (r * 1.03, h * .955), (r * 1.03, h)], at, 2, 'metal', col); o.lathe([(.1, 4), (r * .75, 4)], at, mat='metal', col=col); hoopring(o, [(r * .82, h * .30), (r * .845, h * .32), (r * .83, h * .34)], at, mat='metal', col=col)
    if handle:
        with o.mat('metal', '#8f9498'), o.at(*at): o.rod(np.c_[arc(0, h * .9, r * 1.04, 0, 180, 20, r * .3), np.linspace(0, 1, 21) * 0 + r * .8 * np.sin(np.linspace(0, pi, 21))], 5)
def tins(o, at, n=3, seed=0):
    for i in range(n): x = at[0] + i * 92; o.lathe([(.1, 0), (40, 0), (41, 2), (41, 96 + 14 * (i % 2)), (.1, 97 + 14 * (i % 2))], (x, at[1], at[2]), mat='gloss', col=('#7a2f26', '#cbb78c', '#3f5a48', '#40536b')[(i + seed) % 4]); o.lathe([(42.5, 0), (42.5, 16), (12, 19), (9, 26), (.1, 27)], (x, at[1] + 94 + 14 * (i % 2), at[2]), mat='metal', col='#c2ab78')
def wine(o, at, to, i=0):
    """A bottle whose glass, label and cap change with i."""
    c, cap, lab, kind = (('#20260f', '#6d1420', '#e8dfc8', 'bordeaux'), ('#3a2009', '#b08a3a', '#efe8d6', 'burgundy'), ('#15190e', '#1d1d22', '#d9cba6', 'bordeaux'), ('#241309', '#5a1a1a', '#e6d8b4', 'burgundy'), ('#1b1310', '#7a1b24', '#cfc0a0', 'bordeaux'), ('#6d651a', '#c9a65a', '#f0ead8', 'hock'), ('#11150c', '#8c1d1d', '#f0ece0', 'bordeaux'),
        ('#223010', '#2a4a2c', '#efe9da', 'bordeaux'), ('#1a1216', '#2a1533', '#d9c48f', 'burgundy'), ('#17130c', '#1d1d22', '#b9a26a', 'bordeaux'), ('#2b1a0a', '#c9a65a', '#e9e0c8', 'bordeaux'))[i % 11]
    bottle(o, at, to, c, cap, lab, kind)
# ---- a shoe shop -----------------------------------------------------------------------------------------------------------------------
def noise2(a, b, seed=0):
    """Smooth random numbers 0..1 at the points (a, b)."""
    g = np.random.RandomState(seed).rand(64, 64); i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, v = a - i, b - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); q = lambda x, y: g[x % 64, y % 64]
    return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v
def mottled(o, prof, at, c1, c2, mat='metal', seg=48, size=9, seed=1, cut=(.42, .62), dent=0):
    """A turned part whose colour changes in blotches from c1 to c2 (gold leaf, marbled wax, old clay)."""
    p = P2(prof); q = [p[:1]]; seg = o.n(seg, 18)
    for a, b in zip(p[:-1], p[1:]): m = max(1, int(np.linalg.norm(b - a) / (size * o.n(.6, 2.2)))); q.append(a + (b - a) * (np.arange(1, m + 1) / m)[:, None])
    p = np.concatenate(q); a = np.arange(seg) * TAU / seg; r = np.repeat(p[:, 0], seg); h = np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))], seg); w = np.tile(a, len(p)); R0 = p[:, 0].max(); per = max(3, round(TAU * R0 / size)); s = w / TAU * per
    n = .65 * (noise2(s, h / size, seed) * (1 - w / TAU) + noise2(s - per, h / size, seed) * (w / TAU)) + .35 * noise2(s * 2.7, h / size * 2.7, seed + 1); t = np.clip((n - cut[0]) / (cut[1] - cut[0]), 0, 1)[:, None]; C = np.array(lin(c1)) * (1 - t) + np.array(lin(c2)) * t; r = r + dent * (n - .5) * (r > 1)
    V = np.c_[at[0] + np.cos(w) * np.maximum(r, .05), at[1] + np.repeat(p[:, 1], seg), at[2] - np.sin(w) * np.maximum(r, .05)].reshape(len(p), seg, 3); o.k.loft(V, mat, 60, C)
def shoebox(o, at, col='#7a3f24', turn=0, label='#efece4', w=320, h=115, d=190):
    with o.at(*at, ry=turn):
        o.box((-w / 2, 0, -d / 2), (w / 2, h * .80, d / 2), 'cloth', col, 1); o.box((-w / 2 - 3, h * .72, -d / 2 - 3), (w / 2 + 3, h, d / 2 + 3), 'cloth', np.array(lin(col)) * 1.12, 1.5); o.box((w * .16, h * .16, d / 2), (w * .40, h * .56, d / 2 + .8), 'cloth', label, 0)
        for y, k in ((.46, .20), (.38, .16), (.30, .12)): o.box((w * .19, h * y, d / 2 + .8), (w * (.19 + k), h * (y + .035), d / 2 + 1.1), 'cloth', '#3a3632', 0)
        o.box((-w * .38, h * .30, d / 2), (-w * .06, h * .44, d / 2 + .7), 'cloth', '#2f2a26' if label != col else '#f4efe6', 0)
def bag(o, at, w=260, h=210, d=110, col='#7a4a28', turn=0, fringe=False):
    """A soft leather bag with a flap, two straps and a handle."""
    c = np.array(lin(col))
    with o.at(*at, ry=turn), coarse(o):
        with o.at(0, h / 2): o.pad(w, h, d, 'cloth', c, .30, soft=1.6, pipe=not o.phone, m=o.n(None, 7))
        with o.at(0, h * .66, d * .30, rx=-7): o.pad(w * .98, h * .60, d * .42, 'cloth', c * 1.15, .22, soft=1.2, pipe=not o.phone, m=o.n(None, 6))
        for x in (-.26, .26):
            with o.mat('cloth', c * .62): o.rod(spl([(x * w, h * .98, d * .1), (x * w, h * .86, d * .53), (x * w, h * .5, d * .56), (x * w, h * .28, d * .53)]), 20, 5, n=(0, 0, 1))
            with o.mat('metal', '#c9c4b8'), o.at(x * w, h * .42, d * .58): frame(o, 34, 28, 5, 5)
        with o.mat('cloth', c * .7): o.rod(spl([(-w * .22, h * .96, 0), (-w * .17, h * 1.16, 0), (0, h * 1.24, 0), (w * .17, h * 1.16, 0), (w * .22, h * .96, 0)]), 13, 9)
        if fringe:
            with o.mat('cloth', c * 1.1): [o.rod(spl([(x * w, h * .42, d * .56), (x * w * 1.02, h * .22, d * .60), (x * w * 1.05 + 4 * sin(x * 60), -h * .06, d * .57)]), 8, 2.4, n=(0, 0, 1)) for x in np.linspace(-.44, .44, o.n(17, 8))]
def boot(o, at, h=330, col='#4a2f20', turn=0):
    """A cowboy boot looking along z."""
    c = np.array(lin(col)); n = o.n(28, 11); a = np.arange(n) * TAU / n; E = lambda y, rx, rz, z: np.c_[np.cos(a) * rx, y + 0 * a, z + np.sin(a) * rz]
    with o.at(*at, ry=turn):
        o.k.loft([E(30, 34, 44, -24), E(60, 36, 46, -22), E(95, 37, 44, -20), E(130, 38, 44, -26), E(190, 47, 56, -28), E(h * .8, 55, 64, -28), np.c_[np.cos(a) * 57, h - 22 * np.abs(np.cos(a)) ** 3 * 1 + 0 * a, -28 + np.sin(a) * 66], np.c_[np.cos(a) * 52, h - 22 * np.abs(np.cos(a)) ** 3 - 2, -28 + np.sin(a) * 61], E(h * .7, 48, 56, -28)], 'cloth', 60, c)
        F = lambda z, rx, y0, y1: np.c_[np.cos(a) * rx, y0 + (y1 - y0) * (.5 + .5 * np.sin(a)), z + 0 * a]; o.k.loft([F(-62, 20, 32, 60), F(-50, 32, 30, 80), F(-10, 36, 26, 110), F(40, 38, 14, 98), F(90, 41, 10, 66), F(135, 38, 10, 50), F(170, 25, 12, 38), F(188, 8, 16, 26)][::-1], 'cloth', 60, c)
        with o.mat('cloth', c * .35): o.k.loft([F(-64, 24, 24, 32), F(-10, 37, 20, 28), F(40, 41, 8, 16), F(95, 44, 3, 11), F(140, 41, 3, 11), F(176, 27, 5, 13), F(194, 9, 9, 15)][::-1], 'cloth', 40); o.k.loft([E(0, 24, 24, -40), E(26, 30, 30, -38)], 'cloth', 40)
        if not o.phone:
         with o.mat('cloth', c * 1.5):
            for s in (1, -1): o.rod(np.array([(s * (38 + 16 * t), 120 + (h - 170) * t, -28 + 30 * sin(t * 9)) for t in np.linspace(.12, .95, 22)]), 2.6)
def openbook(o, at, w=330, d=230, turn=12):
    with o.at(*at, ry=turn):
        o.box((-w / 2 - 5, 0, -d / 2 - 5), (w / 2 + 5, 3, d / 2 + 5), 'cloth', '#4a2a20', 1)
        for s in (1, -1):
            f = lambda u, v: (s * w / 2 * u, 4 + 26 * math.sin(pi * min(1, .12 + u * .88)) ** .8 * (1 - .35 * u), (v - .5) * d * (1 if s < 0 else -1)); sheetgrid(o, f, o.n(16, 6), o.n(3, 1), 2, 'cloth', '#efe6d0', ang=60); o.box((min(0, s * (w / 2 - 2)), 3, -d / 2 + 2), (max(0, s * (w / 2 - 2)), 7, d / 2 - 2), 'cloth', '#e2d8bf', 0)
            for i in range(0, 11, o.n(1, 2)):
                g = lambda u, v, z=(i / 10 - .5) * d * .74: (lambda p: (p[0], p[1] + 1.5, z + (v - .5) * 3 * (1 if s < 0 else -1)))(f(.14 + u * (.72 if i % 5 else .4), .5)); sheetgrid(o, g, o.n(10, 4), 1, .3, 'cloth', '#8a8172', ang=60)
def topiary(o, at, h=420, r=85, col='#5c7a35'):
    x, y, z = at; pot(o, at, r * .72, h * .26, '#7a5a3c', plant=False)
    with o.mat('wood', '#6a5a34'): [o.rod(spl([(x + cos(a) * r * .36, y + h * .22, z + sin(a) * r * .36), (x + cos(a + .5) * r * .12, y + h * .45, z + sin(a + .5) * r * .12), (x + cos(a + 1) * r * .30, y + h * .66, z + sin(a + 1) * r * .30)]), 5) for a in np.arange(0, TAU, TAU / o.n(12, 5))]
    g = np.random.RandomState(4); L = []
    N = o.n(420, 260)
    for i in range(N): a = i * 2.39996; e = math.asin(1 - 2 * (i + .5) / N); d = A(cos(a) * cos(e), sin(e), sin(a) * cos(e)); L.append((A(x, y + h * .78, z) + d * r * g.uniform(.72, .98), d + g.uniform(-.8, .8, 3), d, 21 * g.uniform(.7, 1.2), 12, tint(g, col)))
    leaves(o, L, 'oval'); o.ball((x, y + h * .78, z), r * .74, mat='cloth', col='#2f3f1c')
def driedpod(o, at, r=30, seed=0):
    a = seed * 1.7; squash(o, at, r, ('#5a2416', '#6d3018', '#4a1c14')[seed % 3], r * 1.5, 7)
def flask(o, at, h=120, r=26, col='#c98f3f', kind=0, label='#f2efe8'):
    """A bottle of bath oil or lotion with a paper label."""
    x, y, z = at
    if kind == 0: o.lathe([(.1, 0), (r * .94, 0), (r, 3), (r, h * .30), (r, h * .56), (r * .97, h * .60), (r * .86, h * .66), (r * .60, h * .71), (r * .36, h * .76), (r * .33, h * .86), (.1, h * .86)], at, mat='bottle', col=col, ang=24); o.lathe([(r * .40, h * .84), (r * .40, h * .94), (r * .30, h), (.1, h)], at, mat='gloss', col='#e9e4d8')
    elif kind == 1: o.lathe([(.1, 0), (r * .94, 0), (r, 3), (r * .98, h * .72), (r * .4, h * .78), (r * .4, h * .84), (.1, h * .84)], at, mat='gloss', col='#efece6', ang=24); o.lathe([(r * .34, h * .82), (r * .34, h * .92), (r * .7, h * .94), (r * .7, h), (.1, h)], at, mat='gloss', col='#d8d3c8')
    else: o.lathe([(.1, 0), (r * 1.1, 0), (r * 1.15, 2), (r * 1.15, h * .30), (.1, h * .30)], at, mat='gloss', col='#efece6'); o.lathe([(r * 1.18, h * .30), (r * 1.18, h * .42), (r * 1.1, h * .44), (.1, h * .44)], at, mat='metal', col='#cfcac0'); return
    t = np.linspace(-1.1, 1.1, 13); a, b = h * .14, h * .46; R_ = lambda yy, q: np.c_[x + np.sin(t) * q, np.full(13, y + yy), z + np.cos(t) * q]; i = np.arange(12); o.k.add(np.r_[R_(a, r + .7), R_(b, r + .7)], [np.stack([i, i + 1, i + 14, i + 13], 1)], 'cloth', 60, label, solid=False)
    t = np.linspace(-.7, .7, 13); o.k.add(np.r_[R_(h * .32, r + 1), R_(h * .36, r + 1)], [np.stack([i, i + 1, i + 14, i + 13], 1)], 'cloth', 60, '#6d6257', solid=False)
def beads(o, P, r=5, step=None, mat='steel', col=None):
    """A row of little balls along the line P (3D points): the beaded edges of doors and frames."""
    P = P2(P); L_ = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(2, int(L_ / (step or r * 2.1))); n, r = o.n((n, r), (max(2, int(n / 1.7)), r * 1.3)); q = res(P, n + 1); m, k = o.n((8, 5), (5, 2)); th = np.linspace(0, pi, k + 1); a = np.arange(m) * TAU / m; S_ = np.array([(np.sin(t) * np.cos(b), np.cos(t), np.sin(t) * np.sin(b)) for t in th for b in a]) * r; f = np.array([[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(k) for j in range(m)])
    N = len(S_); o.k.add((q[:, None] + S_[None]).reshape(-1, 3), [(f[None] + np.arange(len(q))[:, None, None] * N).reshape(-1, 4)], mat, 80, col, solid=False)
def drawer(o, w, h, d, x, y, z, col='#d9bd77'):
    """A woven drawer in full detail: upright canes with thin ones woven through them, a rounded rim, a grip cut into the front."""
    c = np.array(lin(col)); g = np.random.RandomState(int(h + z)); rim = np.array(lin('#e2c988'))
    def face(p, u, W, H, hole=False):
        p, u, v = A(*p), A(*u), A(0, 1, 0); n = np.cross(u, v); nx, ny = (int(W / 14.5), int(H / 6.2)) if u[2] or hole else (int(W / 26), int(H / 11)); X, Y_ = np.meshgrid(np.arange(nx * 2 + 1), np.arange(ny * 2 + 1)); s = X / 2; t = Y_ / 2; b = np.where((np.floor(s) + np.floor(t)) % 2 == 0, 1, -1)
        up = np.abs(np.sin(s * pi)); ro = np.abs(np.sin(t * pi)) ** .7; dz = 1.2 + 2.6 * up * ro * (b > 0) + 1.0 * up * (b < 0); q = p + (X / 2 / nx * W)[..., None] * u + (Y_ / 2 / ny * H)[..., None] * v + dz[..., None] * n; C = (c * (.58 + .52 * ro * np.where(b > 0, 1, .80) * (.55 + .45 * up))[..., None]) * (.92 + .16 * g.rand(ny * 2 + 1))[:, None, None]
        m = nx * 2 + 1; i = (np.arange(ny * 2)[:, None] * m + np.arange(nx * 2)[None]); keep = np.ones(i.shape, bool)
        if hole: xx, yy = (np.arange(nx * 2) + .5) / 2 / nx * W - W / 2, (np.arange(ny * 2) + .5) / 2 / ny * H; keep = ~((np.abs(xx)[None] < 58) & (np.abs(yy - (H - 46))[:, None] < 21))
        i = i[keep]; o.k.add(q.reshape(-1, 3), [np.stack([i, i + 1, i + m + 1, i + m], 1)], 'wood', 60, np.clip(C.reshape(-1, 3), 0, 1), solid=False)
    with o.at(x, y, z):
        o.box((-w / 2 + 3, 3, -d / 2 + 3), (w / 2 - 3, h - 14, d / 2 - 14), 'wood', c * .22)
        face((-w / 2, 8, d / 2), (1, 0, 0), w, h - 18, True); face((w / 2, 8, d / 2), (0, 0, -1), d, h - 18); face((-w / 2, 8, -d / 2), (0, 0, 1), d, h - 18); face((w / 2, 8, -d / 2), (-1, 0, 0), w, h - 18)
        with o.mat('wood', rim):
            R_ = rect(w, d, 14, 5)
            for y_, r in ((h - 6, 15), (h - 17, 9), (6, 13)): o.k.curve(np.c_[R_[:, 0], np.full(len(R_), y_), R_[:, 1]], r, r, True, (0, 1, 0))
            for a in (1, -1): [o.bar((a * (w / 2 - 2), 6, e * (d / 2 - 2)), (a * (w / 2 - 2), h - 10, e * (d / 2 - 2)), 12, rnd=True) for e in (1, -1)]
            o.rod(rect(120, 46, 14) @ np.eye(2, 3) + A(0, h - 56, d / 2 + 4), 9)
def lavender(o, at, h=220, n=40, seed=1, col='#5d5478'):
    n = o.n(n, n // 2)
    g = np.random.RandomState(seed); at = A(*at); L = []
    for i in range(n):
        a = i * 2.39996; d = A(cos(a), 0, sin(a)); l = h * g.uniform(.65, 1); b = g.uniform(.1, .5); top = at + d * l * b + A(0, l, 0); P = spl([at + d * 14, at + d * l * b * .35 + A(0, l * .5, 0), top], 5)
        with o.mat('cloth', '#5d6b45'): stem(o, P, 2.2)
        for j in range(o.n(12, 8)): t = .62 + .38 * j / o.n(11, 7); q = at + (top - at) * t + d * 3 * sin(j); e = j * 2.4; L.append((q, A(cos(e), .8, sin(e)), A(0, 1, .3), 13, 8, tint(g, col)))
    leaves(o, L, 'oval')
def wateringcan(o, at, col='#3f5a48', turn=0):
    with o.at(*at, ry=turn), o.mat('metal', col):
        o.lathe([(.1, 0), (84, 0), (86, 4), (80, 150), (84, 154), (76, 156), (70, 150), (.1, 146)], mat='metal', col=col); o.rod([(-74, 40, 0), (-170, 120, 0), (-262, 214, 0)], 20, rnd=True); o.lathe([(10, 0), (32, 34), (30, 38), (.1, 38)], (-256, 208, 0), (-.7, .7, 0), mat='metal', col=col); o.rod(spl([(78, 30, 0), (140, 70, 0), (150, 150, 0), (80, 230, 0), (0, 236, 0), (-50, 156, 0)]), 11)
def wreath(o, at, R_=130, col='#4a6b34'):
    g = np.random.RandomState(5); x, y, z = at; L = []
    N = o.n(360, 220)
    for i in range(N): a = i * TAU / N; f = g.uniform(0, TAU); u = A(cos(a), sin(a), 0); q = A(x, y + R_ + 60, z) + u * R_ + (u * cos(f) + A(0, 0, 1) * sin(f)) * 24; L.append((q, u * cos(f) * .7 + A(0, 0, sin(f)) + A(-sin(a), cos(a), 0) * .8, u * cos(f) + A(0, 0, sin(f)), 30, 17, tint(g, col, .3)))
    leaves(o, L, 'oval')
    with o.mat('cloth', '#3a4a26'): o.rod(np.c_[oval(R_, n=40) + A(x, y + R_ + 60), np.full(41, z)], 22, rnd=True); o.bar((x, y, z), (x, y + 70, z), 12, rnd=True)
def stackpots(o, at, r=80, n=5, col='#b0623c'):
    """Flower pots standing in each other, upside down."""
    x, y, z = at
    with coarse(o):
     for i in range(n): k = 1 - .025 * i; o.lathe([(r * k, 0), (r * k, r * .26), (r * .92 * k, r * .27), (r * .66 * k, r * 1.3), (.1, r * 1.3)] if i == n - 1 else [(r * k, 0), (r * k, r * .26), (r * .92 * k, r * .27), (r * .86 * k, r * .42), (.1, r * .42)], (x + 2 * sin(i * 2), y + i * r * .34, z), mat='stone', col=np.array(lin(col)) * (1 + .12 * sin(i * 2.7)), seg=o.n(40, 14))
