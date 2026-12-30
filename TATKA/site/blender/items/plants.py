"""Plant stands, planters and balcony boxes."""
from .core import *
def trough(o, W, H, D, y=0, z=0, col='#c98f62', flare=0, mat='stone'):
    a = lambda w, d, y_: A((-w / 2, y_, z - d / 2), (w / 2, y_, z - d / 2), (w / 2, y_, z + d / 2), (-w / 2, y_, z + d / 2)); f = flare; t = 1.5 if mat == 'metal' else 8
    o.k.loft([a(W - 2 * f, D - 2 * f, y), a(W - 1.3 * f, D - 1.3 * f, y + H * .5), a(W, D, y + H), a(W - 2 * t, D - 2 * t, y + H), a(W - 1.3 * f - 2 * t, D - 1.3 * f - 2 * t, y + H * .5), a(W - 2 * f - 2 * t, D - 2 * f - 2 * t, y + t)], mat, 25, col)
def greens(o, P, r=60, col='#4f7a35'):
    """Tufts of leaves at the points P (optional)."""
    with o.optional(): [tuft(o, p, r * 1.5, None, o.k.lod(30, 12), col, j) for j, p in enumerate(P)]
def bloom(o, p, d, r):
    """One small five-petalled flower at p looking along d."""
    a = np.cross(d, A(.3, .9, .2)); a /= np.linalg.norm(a); b = np.cross(d, a); t = np.arange(20) * TAU / 20; q = r * (.42 + .58 * np.abs(np.cos(2.5 * t)) ** .5); i = np.arange(20); j = (i + 1) % 20; V = np.r_[[p], p + np.outer(np.cos(t) * q, a) + np.outer(np.sin(t) * q, b) + np.outer(q * .32, d)]; F = np.stack([0 * i, 1 + i, 1 + j], 1); o.k.add(np.r_[V, V - d * .5], [F, F[:, ::-1] + 21], 'steel', 60, solid=False)
def ivy(o, C, R_, n, size=46, trails=8, L=230, box=None, col='#4c7c33', blooms=0):
    """A round mound of leaves over the point C with shoots hanging down around it and, if wanted, flower heads (optional part, fine version). box: half width and depth of a long planter."""
    g = np.random.RandomState(5); c = np.array(lin(col)); C = A(*C); bx = A(box[0], 0, box[1]) if box else A(0, 0, 0); tint = lambda: ('cloth', c * g.uniform(.65, 1.45) * A(g.uniform(.85, 1.3), 1, g.uniform(.8, 1.1)))
    def leaf(p, d, s, up): d = d / np.linalg.norm(d); o.k.leaf_e = .3; o.k.mat = tint(); forge.leaf(o.k, p, s, s * .92, up, tuple(d), 0, -.2, 'steel'); o.k.mat = None; o.k.leaf_e = 1
    with o.optional():
        for i in range(n):
            y = (i + .5) / n; a = i * 2.4; q = math.sqrt(1 - y * y); d = A(cos(a) * q, y * .8 + .1, sin(a) * q); leaf(C + bx * A(g.uniform(-1, 1), 0, g.uniform(-1, 1)) + d * R_ * g.uniform(.72, 1.05), d + g.uniform(-.35, .35, 3), size * g.uniform(.75, 1.25), g.uniform(0, 6.3))
        for i in range(trails):
            a = TAU * i / trails + g.uniform(-.2, .2); a = a if not box else pi * (i + .5) / trails; e = A(cos(a), 0, sin(a)); l = L * g.uniform(.55, 1.15); q = C + (bx * A((i + .5) / trails * 2 - 1, 0, 1) if box else e * R_ * .8); h = A(0, 0, 1) if box else e; t = np.linspace(0, 1, 9); P = A(*[q + h * (R_ * .34 * min(1, 3 * v)) + A(0, 26 * sin(min(1, v * 3) * pi) - l * v ** 1.2, 0) + np.cross(h, A(0, 1, 0)) * 10 * sin(v * 9 + i) for v in t])
            o.k.mat = tint(); o.k.curve(P, 2.4, 2.4, True); o.k.mat = None; m = int(l / 24)
            for j in range(m): v = (j + .6) / m; p = A(*[np.interp(v, t, P[:, x]) for x in range(3)]); leaf(p + h * 5, h + A(0, .5, 0) + g.uniform(-.4, .4, 3), size * g.uniform(.5, .85), g.uniform(-2.6, -.5))
        for i in range(blooms):      # round flower heads on stalks
            a = i * 2.2 + .4; p = C + A(cos(a) * R_ * .5 * (i > 0), R_ * (1.5 if i else 2.1) + g.uniform(-14, 14), sin(a) * R_ * .5 * (i > 0)); o.k.mat = ('cloth', c); o.k.curve(A(C, (C + p) / 2 + A(6, 0, 4), p), 4, 4, True); o.k.mat = None
            for j in range(44): y = 1 - 2 * (j + .5) / 44; q = math.sqrt(1 - y * y); d = A(cos(j * 2.4) * q, y * .8, sin(j * 2.4) * q); o.k.mat = ('cloth', np.array(lin('#d1469c')) * g.uniform(.6, 1.45)); bloom(o, p + d * 27, d, 15); o.k.mat = None
def ivylow(o, C, R_, n, size=46, trails=8, L=230, box=None, col='#4c7c33', blooms=0):
    """The same plant for phones: fewer and larger leaves, whole flower heads."""
    g = np.random.RandomState(5); c = np.array(lin(col)); C = A(*C); bx = A(box[0], 0, box[1]) if box else A(0, 0, 0); tint = lambda: ('cloth', c * g.uniform(.65, 1.4) * A(g.uniform(.85, 1.3), 1, g.uniform(.8, 1.1))); n = int(n * .42); size *= 1.5
    def leaf(p, d, s, up): d = d / np.linalg.norm(d); o.k.leaf_e = .3; o.k.mat = tint(); forge.leaf(o.k, p, s, s * .92, up, tuple(d), 0, -.2, 'steel'); o.k.mat = None; o.k.leaf_e = 1
    with o.optional():
        for i in range(n):
            y = (i + .5) / n; a = i * 2.4; q = math.sqrt(1 - y * y); d = A(cos(a) * q, y * .8 + .1, sin(a) * q); leaf(C + bx * A(g.uniform(-1, 1), 0, g.uniform(-1, 1)) + d * R_ * g.uniform(.72, 1), d + g.uniform(-.35, .35, 3), size * g.uniform(.8, 1.2), g.uniform(0, 6.3))
        for i in range(trails):
            a = TAU * i / trails + g.uniform(-.2, .2); e = A(cos(a), 0, sin(a)); l = L * g.uniform(.6, 1.1); q = C + (bx * A((i + .5) / trails * 2 - 1, 0, 1) if box else e * R_ * .8); h = A(0, 0, 1) if box else e; m = max(2, int(l / 36))
            for j in range(m): v = (j + .6) / m; leaf(q + h * (R_ * .34 * min(1, 3 * v) + 5) + A(0, 26 * sin(min(1, v * 3) * pi) - l * v ** 1.2, 0), h + A(0, .5, 0) + g.uniform(-.3, .3, 3), size * g.uniform(.55, .85), g.uniform(-2.4, -.7))
        for i in range(blooms):
            a = i * 2.2 + .4; p = C + A(cos(a) * R_ * .5 * (i > 0), R_ * (1.5 if i else 2.1) + g.uniform(-14, 14), sin(a) * R_ * .5 * (i > 0)); o.k.mat = ('cloth', c); o.k.curve(A(C, (C + p) / 2 + A(6, 0, 4), p), 4, 4, True); o.k.mat = None; P = np.array(lin('#d1469c'))
            for j in range(26): y = 1 - 2 * (j + .5) / 26; q = math.sqrt(1 - y * y); d = A(cos(j * 2.4) * q, y, sin(j * 2.4) * q); u = np.cross(d, A(.3, .9, .2)); u /= np.linalg.norm(u); v = np.cross(d, u); w = p + d * 30; o.k.add(np.r_[[w + d * 5], [w + (u * cos(t) + v * sin(t)) * 17 - d * 5 for t in np.arange(5) * TAU / 5 + j]], [[[0, t + 1, (t + 1) % 5 + 1] for t in range(5)]], 'cloth', 60, P * g.uniform(.6, 1.4), solid=False)
def gothic(w, h): return np.r_[[(-w / 2, 0)], spl([(-w / 2, h * .45), (-w * .46, h * .62), (-w * .3, h * .82), (0, h)]), spl([(0, h), (w * .3, h * .82), (w * .46, h * .62), (w / 2, h * .45)])[1:], [(w / 2, 0)]]

@item('p-gothic', 'd1809', 'plant-stands', 'Стенна кашпа с готически арки', 'Wall planter with gothic arches', scene='yard', wall=1300, view=(-14, 8), opt='pots')
def f(o):
    W = 560; D = 190
    for x, y, h in ((-118, 150, 330), (118, 150, 330), (0, 400, 300)):
        with o.at(x, y, 8):
            w = 228; P = gothic(w, h) if y < 300 else gothic(w, h)
            o.rod(P, 9); Q = gothic(w - 34, h - 26); o.bar((0, h - 4, 0), (0, h * .28, 0), 7, rnd=True); [o.rod(spl([(s * w * .5, h * .5), (s * w * .24, h * .52), (0, h * .74)]), 6) for s in (1, -1)]; [o.rod(spl([(0, h * .1), (s * w * .2, h * .3), (s * w * .33, h * .62)]), 6) for s in (1, -1)]
    [o.bar((x, 0, 8), (x, 300, 8), 9, rnd=True) for x in (-232, -4, 4, 232)]
    for y, d in ((4, D - 40), (144, D)):
        with o.hor(y): o.rod(rect(W, d) + A(0, -d / 2 - 6), 14, 5)
    for x in (-W * .36, -W * .12, W * .12, W * .36):
        with o.at(x, 0, 0, ry=-90): o.rod(spl([(10, 0), (D - 44, 0), (D - 24, 40), (D - 4, 100), (D + 4, 150)]), 4, 14, e='-s')
    with o.optional(): trough(o, W - 14, 132, D - 12, 8, D / 2 + 6, '#cb9a72', 16)
    (ivylow if o.phone else ivy)(o, (0, 134, D / 2), 74, 170, 46, 11, 170, (W / 2 - 60, D / 2 - 40), '#5f8a3a')

@item('p-shelves', 'd1815', 'plant-stands', 'Три полукръгли рафта за цветя', 'Three half-round flower shelves', '9010', scene='yard', wall=1300, view=(20, 10), opt='pots', tex=0.6)
def f(o):
    for y, R_ in ((0, 290), (330, 235), (640, 180)):
        d = R_ * .62; E = lambda t: (R_ * cos(rad(t)), d * sin(rad(t)))
        with o.at(0, y, 0):
            a = np.linspace(0, 180, 40); q = np.array([(E(t)[0], 0, E(t)[1]) for t in a]); o.rod(q, 6, 26, n=(0, 1, 0)); o.bar((-R_, 0, 4), (R_, 0, 4), 22, 6)
            for i in range(int(R_ / 32)):
                x = -R_ + 2 * R_ * (i + 1) / (int(R_ / 32) + 1); z = d * math.sqrt(1 - (x / R_) ** 2); o.bar((x, 4, 4), (x, 4, z), 24, 3, n=(0, 1, 0))
            for z in np.arange(34, d - 10, 38): x = R_ * math.sqrt(1 - (z / d) ** 2); o.bar((-x, 2, z), (x, 2, z), 22, 3, n=(0, 1, 0))
            w = lambda P: [(E(180 - t)[0], h, E(180 - t)[1]) for t, h in P]
            for m in (0, 1):
                g = (lambda P: w(P)) if m == 0 else (lambda P: [(-x, y_, z_) for x, y_, z_ in w(P)])
                o.bar((-R_ if m == 0 else R_, 0, 6), (-R_ if m == 0 else R_, 100, 6), 14, rnd=True); o.ball((-R_ if m == 0 else R_, 106, 6), 11)
                o.rod(g([(t, h) for t, h in spl([(0, 84), (10, 96), (18, 74), (30, 34), (52, 22), (68, 36), (76, 62), (70, 84), (60, 84), (56, 68), (62, 58), (67, 64)])]), 8, e='tt'); o.rod(g([(t, h) for t, h in spl([(90, 12), (84, 30), (82, 60), (88, 86), (97, 80), (98, 64), (93, 60)])]), 8, e='-t') 
    with o.optional():
        for x, y, z, r in ((-90, 640, 56, 52), (60, 330, 70, 56), (-130, 0, 90, 58), (110, 0, 90, 62)): pot(o, (x, y + 6, z), r, r * 1.7)

@item('p-basket', 'd1822', 'plant-stands', 'Стойка с кошница за цветя', 'Stand with a flower basket', scene='yard', view=(14, 10), opt='pots')
def f(o):
    R_, y = 190, 560; 
    with o.hor(y): o.hoop(R_, 7, 30)
    n = 12
    for i in o.ring(n): o.rod(spl([(R_ - 2, y - 10), (R_ - 12, y - 80), (R_ * .66, y - 150), (30, y - 186)]), 5, 14)
    o.lathe([(36, 0), (36, 5)], (0, y - 190, 0))
    for i in o.ring(3, 90): o.rod(curl(spl([(R_ + 6, y + 10), (R_ + 6, 200), (R_ + 8, 70), (R_ + 26, 24)]), 34, 1.15, 1), 8, 30, e='-s')
    with o.optional(): o.lathe([(.1, y - 180), (60, y - 178), (R_ * .64, y - 146), (R_ - 16, y - 78), (R_ - 8, y - 6), (R_ - 24, y - 10), (.1, y - 16)], mat='stone', col='#8a5a34', seg=o.k.lod(40, 18))
    (ivylow if o.phone else ivy)(o, (0, y - 6, 0), 150, 150, 54, 11, 250, blooms=5)

@item('p-bowl', 'd1825', 'plant-stands', 'Купа на три крака с халки', 'Bowl on three legs with rings', view=(20, 10), tex=0.9)
def f(o):
    y = 640; o.lathe([(.1, y - 150), (90, y - 150), (150, y - 120), (196, y - 60), (222, y - 10), (240, y), (240, y + 12), (222, y + 12), (180, y - 50), (130, y - 96), (.1, y - 110)], mat='stone', col='#8a4a2c', seg=o.k.lod(56, 22)); 
    with o.hor(y - 46): o.hoop(214, 8, 40)
    with o.hor(290): o.hoop(96, 9, 40)
    for i in o.ring(3, 100):
        o.rod(curl(spl([(340, 8), (240, 34), (150, 120), (106, 240), (100, 330), (130, 440), (200, 540), (226, 620), (250, 676)]), 44, .75, -1), 12, 46, e='f-') ; o.lathe([(9, 0), (8, 5), (.1, 7)], (106, 290, 0), (1, 0, 0))
        with o.at(300, 612, 0, ry=90): o.hoop(52, 11)
        [o.lathe([(24, -2), (24, 2)], (276 + j * 9, 668, 0), (1, 0, 0)) for j in range(4)]

@item('p-bike', 'd1827', 'plant-stands', 'Цветарник „Велосипед“', 'Penny-farthing plant stand', scene='yard', view=(12, 6), opt='pots')
def f(o):
    k = 2.9; X = px(200, 344, k); c = X((103, 244))[0]; r = 100 * k; c[1] = r + 8
    with o.at(*c): o.hoop(r, 16); o.lathe([(14, -40), (24, -34), (24, 34), (14, 40)], axis=(0, 0, 1)); [o.bar((20, 0, 0), (r - 6, 0, 0), 7, rnd=True) for _ in o.spin(18, 5)]
    d = X((309, 270))[0]; R2 = 47 * k; d[1] = R2 + 8
    for z in (0,):
        with o.at(d[0], d[1], z): o.hoop(R2, 13); o.lathe([(10, -30), (18, -26), (18, 26), (10, 30)], axis=(0, 0, 1)); [o.bar((14, 0, 0), (R2 - 5, 0, 0), 6, rnd=True) for _ in o.spin(14)]
    for z in (34, -34): o.rod(spl([(c[0], c[1], z), (c[0] - 4, c[1] + 120, z), (c[0], X((0, 118))[0][1], z * .5), (c[0], X((0, 100))[0][1], 0)]), 13); o.rod(spl([(*X((205, 176))[0], 0), (*X((206, 230))[0], z * .7), (*X((214, 268))[0], z), (*X((240, 272))[0], z), (d[0], d[1], z)]), 14)
    o.rod(spl(X((103, 110), (140, 116), (180, 140), (200, 172), (206, 184))), 18); o.bar((*X((103, 104))[0], 0), (*X((103, 46))[0], 0), 15, rnd=True); y = X((0, 47))[0][1]
    o.rod(spl([(c[0] + 50, y + 6, 190), (c[0] + 34, y, 150), (c[0], y, 60), (c[0], y, -60), (c[0] + 34, y, -150), (c[0] + 50, y + 6, -190)]), 12, e='k'); o.bar((c[0] - 200, X((0, 62))[0][1], 0), (c[0] + 20, X((0, 62))[0][1], 0), 12, rnd=True)
    with o.hor(X((0, 62))[0][1], c[0] - 120): o.hoop(76, 9)
    a, b = X((158, 128), (215, 128)); o.bar((a[0], a[1], 0), (b[0] + 40, b[1], 0), 12, rnd=True); o.rod(spl(X((206, 178), (220, 160), (232, 130))), 11)
    with o.hor(a[1], b[0]): o.hoop(70, 9)
    for s in (1, -1): o.rod([(c[0], c[1], s * 40), (c[0] + s * 90, c[1] + s * 26, s * 46)], 10); o.box((c[0] + s * 90 - 46, c[1] + s * 26 - 9, s * 46 - (0 if s > 0 else 44)), (c[0] + s * 90 + 46, c[1] + s * 26 + 9, s * 46 + (44 if s > 0 else 0)))
    a, b = X((212, 218), (374, 218)); 
    for y in (a[1],):
        with o.at((a[0] + b[0]) / 2, 0, 0):
            grate(o, b[0] - a[0], 250, y, 7, 13, 8)
            for z in (125, -125):
                n = 5; p = (b[0] - a[0]) / n
                for i in range(n):
                    with o.at(-(b[0] - a[0]) / 2 + p * (i + .5), y, z): [o.rod(curls(spl([(s * p * .10, 30), (s * p * .16, 62), (s * p * .32, 70), (s * p * .46, 40), (s * p * .5, 6)]), (18, 1, s), None), 7, e='t-') for s in (1, -1)]
    for z in (60, -60): o.rod([(*X((222, 268))[0], z * .5), (*X((240 if z > 0 else 206, 344))[0], z * 2)], 11, e='-f'); o.bar((d[0], d[1], z * .5), (d[0] + 110, a[1] - 10, z * 1.8), 10, rnd=True)
    with o.optional():
        for x, y, z, r_ in ((c[0] - 120, X((0, 62))[0][1] - 66, 0, 66), (b[0] - 40 - (374 - 215) * k, X((0, 128))[0][1] - 60, 0, 62)): pot(o, (x if r_ == 66 else X((215, 0))[0][0], y, z), r_, 120)
        for i in (0, 1, 2): pot(o, (a[0] + 80 + i * 150, a[1] + 2, 0), 60, 100)

@item('p-fire', 'd1828', 'plant-stands', 'Кована купа от ленти на три крака', 'Strap bowl on three legs', scene='yard', view=(24, 24), tex=0.7)
def f(o):
    R_, y = 330, 420
    with o.hor(y): o.hoop(R_, 8, 40)
    n = 36
    for i in o.ring(n): o.rod(spl([(R_ - 6, y + 10), (R_ - 14, y - 60), (R_ * .8, y - 150), (R_ * .5, y - 212), (60, y - 232)]), 5, 20)
    for i in o.ring(n): o.leaf((R_ - 13, y - 26, 0), 44, 22, 90, n=(-1, 0, 0), curl=.2)
    with o.hor(y - 128): o.hoop(R_ * .87, 6, 24)
    o.lathe([(96, 0), (96, 6), (10, 8)], (0, y - 240, 0))
    for i in o.ring(3, 80): o.rod(spl([(70, y - 240), (160, y - 220), (236, 130), (262, 40), (292, 8), (330, 8)]), 10, 44, e='-s')

@item('p-copper', 'd1832', 'plant-stands', 'Меден сандък за цветя на ковани крака', 'Copper planter on forged legs', scene='yard', view=(28, 14), opt='pots')
def f(o):
    W, D, H = 1050, 400, 260; y = 430
    trough(o, W, H - 16, D, y, 0, '#c4714f', 78, 'metal'); 
    with o.hor(y + H - 16): frame(o, W + 14, D + 14, 10, 24)
    with o.hor(y + 6): frame(o, W - 140, D - 140, 10, 34)
    side_ = lambda s0: [(s0 + 72, H + 0), (s0 + 78, H - 16), (s0 + 74, H - 50), (s0 + 34, H * .56), (s0 + 8, H * .28), (s0 + 4, -20)]
    for zs in (1, -1):
        for x in (-W * .33, -W * .11, W * .11, W * .33):
            with o.at(x, y, 0, ry=-90 * zs): o.rod(spl(side_(D / 2 - 78)), 6, 30)
            o.lathe([(7, 0), (6, 3), (.1, 4)], (x, y + H - 18, zs * (D / 2 + 10)), (0, 0, zs))
    for xs in (1, -1):
        with o.at(0, y, 0, ry=0 if xs > 0 else 180): o.rod(spl(side_(W / 2 - 78)), 6, 30)
        for zs in (1, -1): o.rod(spl([(xs * (W * .33), y - 6, zs * (D / 2 - 68)), (xs * (W * .33), y - 120, zs * (D / 2 - 66)), (xs * (W * .33 + 4), 160, zs * (D / 2 - 60)), (xs * (W * .33 + 14), 50, zs * (D / 2 - 34)), (xs * (W * .33 + 20), 0, zs * (D / 2 - 6))]), 10, 40, n=(1, 0, 0)); 
        for zs in (1, -1):
            with o.at(xs * W * .33, y - 8, zs * (D / 2 - 60)): o.lathe([(34, 0), (34, 7)], axis=(0, 0, zs)); [o.lathe([(7, 0), (6, 3), (.1, 4)], (q * 16, 6, zs * 7), (0, 0, zs)) for q in (1, -1)]
    with o.optional(): o.box((-W / 2 + 40, y + H - 60, -D / 2 + 40), (W / 2 - 40, y + H - 46, D / 2 - 40), 'stone', '#3b2a1e')
    greens(o, [(-380 + i * 190, y + H - 50, 0) for i in range(5)], 130)

@item('p-stand', 'd1843', 'plant-stands', 'Висока стойка за саксия с волути', 'Tall pot stand with scrolls', view=(16, 8), opt='pots')
def f(o):
    k = 1.75; H = 940
    for y, r in ((800, 122), (200, 92)):
        with o.hor(y): o.hoop(r, 7, 26)
    for i in o.ring(4, 45):
        o.rod(curl(spl([(36, 652), (104, 656), (118, 690), (120, 800), (138, 862), (184, 890)]), 26, 1.0, -1), 13, e='-k'); o.rod(curl(spl([(34, 668), (34, 500), (52, 340), (92, 200), (150, 90), (196, 40)]), 28, .8, 1), 14, e='-k'); o.lathe([(9, 0), (15, 3), (15, 12), (9, 16)], (190, 0, 0)); o.basket((118, 700, 0), (118, 780, 0), 15, 4, 5)
    o.lathe([(38, -10), (46, -6), (46, 6), (38, 10)], (0, 656, 0)); o.lathe([(48, 0), (48, 5)], (0, 660, 0))
    with o.optional(): pot(o, (0, 668, 0), 104, 170)

@item('p-window', 'd1856', 'plant-stands', 'Балконски цветарник от извити ленти', 'Window box of curved straps', scene='yard', wall=1100, view=(-16, 12), opt='pots')
def f(o):
    W, D, H = 1050, 250, 210; r = 110
    prof = np.r_[curl([(D * 0 + 6, 30), (4, 18)], 22, 1.05, 1)[::-1], spl([(6, 30), (26, 60), (30, 96), (4, 142), (-8, 176), (2, 200)]), curl([(-4, 192), (2, 204)], 21, 1.05, -1)[2:]]
    line = np.r_[[(-W / 2, 4)], [(-W / 2, D - r)], arc(-W / 2 + r, D - r, r, 180, 90, 8), arc(W / 2 - r, D - r, r, 90, 0, 8), [(W / 2, D - r)], [(W / 2, 4)]]
    for y, e in ((196, 0), (26, 0)): o.rod([(x, y, z) for x, z in line], 12, 8, n=(0, 1, 0)); o.bar((-W / 2, y, 6), (W / 2, y, 6), 12)
    for x in np.linspace(-W / 2 + 90, W / 2 - 90, 6): o.bar((x, 22, 6), (x, 22, D - 6), 16, 5, n=(0, 1, 0))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; n = 31; N = norms(line)
    for i in range(n):
        t = L[-1] * (i + .5) / n; p = [np.interp(t, L, line[:, j]) for j in (0, 1)]; d = [np.interp(t, L, line[:, j]) - np.interp(t - 2, L, line[:, j]) for j in (0, 1)]; a = math.degrees(math.atan2(d[1], d[0]))
        with o.at(p[0], 0, p[1], ry=90 - a - 180): o.rod(prof, 4, 18, e='s')
    for x in (-W * .24, W * .24):
        with o.at(x, 0, 10, ry=-90): o.rod(curl(spl([(0, 200), (0, 0), (4, -70), (40, -104)]), 26, 1.0, 1), 8, 22, e='-s'); o.rod(curl(spl([(2, -10), (24, -44), (50, -46)]), 20, 1, 1), 7, 18, e='-s')
    with o.optional(): [pot(o, (x, 28, D / 2 + 6), 84, 150) for x in (-380, -190, 0, 190, 380)]

@item('p-balcony', 'd1864', 'plant-stands', 'Балконски цветарник с акантови листа', 'Balcony planter with acanthus leaves', scene='yard', wall=1100, view=(28, 10), opt='pots')
def f(o):
    W, D, H = 1100, 270, 300
    for y in (0, H): o.bar((-W / 2, y, 8), (W / 2, y, 8), 16)
    for x in (-W / 2, W / 2): o.bar((x, 0, 8), (x, H, 8), 16); o.bar((x, 0, 8), (x, 0, D - 40), 16)
    o.bar((-W / 2, H - 8, D - 62), (W / 2, H - 8, D - 62), 14); [o.bar((x, H - 8, 8), (x, H - 8, D - 62), 14) for x in (-W / 2, W / 2)]
    [o.bar((-W / 2, 0, z), (W / 2, 0, z), 12) for z in (74, 140, 206)]
    n = 9
    for i in range(n):
        x = -W / 2 + W * i / (n - 1)
        with o.at(x, 0, 0, ry=-90):
            o.rod(curl(spl([(8, 0), (D - 90, -4), (D - 24, 14), (D + 14, 70), (D - 4, 150), (D - 46, 230), (D - 58, 300), (D - 40, 352)]), 32, .95, -1), 16, 14, e='-s'); 
            # (the foot of every bar is wrapped in an acanthus leaf whose tip leans away from it)
        with o.at(x): sheath(o, [(0, -15, D - 66), (0, -3, D - 26), (0, 26, D + 8), (0, 72, D + 24), (0, 120, D + 26), (0, 152, D + 32), (0, 186, D + 52)], 74, (0, -.6, .8))
    for s in (1, -1):
        with o.at(s * W / 2, 0, 0, ry=-90): o.rod(curls(spl([(60, 60), (110, 100), (150, 160), (170, 220)]), (40, 1.2, -1), (40, 1.2, -1)), 12, e='t'); o.rod(curl(spl([(110, 100), (170, 90), (200, 60)]), 26, 1.1, -1), 10, e='-t')
    for x in (-W / 2 + 90, W / 2 - 90): o.lathe([(16, 0), (16, 6), (8, 10)], (x, H, 16), (0, 0, 1)); o.box((x - 14, H - 34, 0), (x + 14, H + 14, 4))
    with o.optional(): [pot(o, (x, 8, 130), 88, 160) for x in (-400, -200, 0, 200, 400)]
