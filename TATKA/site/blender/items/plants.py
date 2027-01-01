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
    from .planters import basin, soil, bedding
    W, D = 560, 190; z = D / 2 + 10; m = lambda P, s=1: [(s * x, y) for x, y in P]
    with o.at(z=8):
        for c, y in ((-113, 0), (113, 0), (0, 198)):
            with o.at(c, y, 0 if y else 1):
                for s in (1, -1):
                    low = [(112, 0), (112, 426)] if not y else [(119, 368), (116, 400)]; o.rod(np.r_[m(low[:1], s), spl(m([low[1], (105, 462), (82, 506), (48, 541), (0, 566)], s))], 8, 8)
                    o.rod(np.r_[m([(94, 20 if not y else 300), (94, 396)], s), spl(m([(94, 400), (86, 450), (64, 494), (32, 526), (0, 537)], s))], 6.5, 6.5); o.rod(spl(m([(112, 428), (66, 404), (30, 362), (10, 320), (0, 284)], s)), 6.5, 6.5, e='-t')
                o.bar((0, 536, 0), (0, 276, 0), 6.5, rnd=True); o.ball((0, 272, 0), 6.5); o.ball((0, 538, 0), 6)
    pr = [(74, 0), (50, 22), (28, 58), (12, 104), (2, 150), (0, 168)]
    with o.optional(): basin(o, W, D, pr, (0, 6, z), 0, 'copper', '#d79a72', 2)
    with o.hor(146): o.rod(rect(W + 6, D + 6) + A(0, -z), 5, 15)
    with o.hor(2): o.rod(rect(W - 148, D - 132) + A(0, -z + 8), 5, 15)
    for x in (-W * .23, 0, W * .23):
        with o.at(x, 6, z, ry=-90): o.rod(spl([(D / 2 - 66, -14), (D / 2 - 66, 2), (D / 2 - 44, 24), (D / 2 - 22, 60), (D / 2 - 6, 106), (D / 2 + 6, 152), (D / 2 + 7, 164)]), 8); o.ball((D / 2 - 66, -18, 0), 6.5); o.ball((D / 2 + 7, 166, 0), 5)
    for s in (1, -1): o.rod(spl([(s * (W / 2 - 70), -10, z + 26), (s * (W / 2 - 46), 28, z + 44), (s * (W / 2 - 20), 78, z + 72), (s * (W / 2 + 2), 158, z + D / 2 + 3)]), 8); o.ball((s * (W / 2 - 70), -14, z + 26), 6.5); o.rod(spl([(s * (W / 2 - 70), -10, 12), (s * (W / 2 - 46), 28, 12), (s * (W / 2 - 20), 78, 12), (s * (W / 2 + 2), 158, 12)]), 8)
    with o.optional(): soil(o, W - 40, D - 36, 156, 0, z); bedding(o, W - 30, D - 30, (0, 158, z), 120, '#6b9440', (), 0, hang=170, leaf=44, kind='ivy', w=1., dens=1.4)

@item('p-shelves', 'd1815', 'plant-stands', 'Три полукръгли рафта за цветя', 'Three half-round flower shelves', '9010', scene='yard', wall=1300, view=(20, 10), opt='pots', tex=0.6, patina=('#d9cfb4', .3))
def f(o):
    for y, R_ in ((0, 290), (350, 240), (690, 190)):
        d = R_ * .62; E = lambda t: (R_ * cos(rad(t)), d * sin(rad(t))); K = (R_ / 290) ** .35
        with o.at(0, y, 0):
            a = np.linspace(0, 180, 48); o.rod(np.array([(E(t)[0], 0, E(t)[1]) for t in a]), 6, 30, n=(0, 1, 0)); o.bar((-R_, 0, 4), (R_, 0, 4), 26, 6)
            for i in range(int(R_ / 32)): x = -R_ + 2 * R_ * (i + 1) / (int(R_ / 32) + 1); z = d * math.sqrt(1 - (x / R_) ** 2); o.bar((x, 4, 4), (x, 4, z), 26, 3, n=(0, 1, 0))
            for z in np.arange(34, d - 10, 38): x = R_ * math.sqrt(1 - (z / d) ** 2); o.bar((-x, 2, z), (x, 2, z), 24, 3, n=(0, 1, 0))
            for s in (1, -1):
                # one round bar: a curl at the post, up and over, a long S to the front and a C against its twin
                P = spl([(11, 30), (13, 42), (19, 38), (19, 22), (11, 13), (4, 24), (2, 60), (5, 96), (13, 110), (25, 96), (39, 66), (53, 36), (66, 14), (75, 9), (82, 16), (86.5, 38), (88.3, 64), (86, 96), (80.5, 116), (74, 112), (72, 95), (76.5, 86), (79.5, 95)], 9)
                o.rod([(s * E(t)[0], h * K, E(t)[1]) for t, h in P], 9, 9, e='k')
                o.bar((s * R_, 0, 7), (s * R_, 118, 7), 15, rnd=True); o.ball((s * R_, 128, 7), 13); [o.lathe([(9, -4), (11, 0), (9, 4)], (s * R_, h, 7)) for h in (12, 54, 112)]
            o.band((0, 64 * K, E(90)[1]), 9, 8, 7)
    with o.optional():
        for x, y, z, r in ((-90, 690, 56, 52), (70, 350, 70, 56), (-150, 0, 80, 58), (120, 0, 84, 62)): pot(o, (x, y + 6, z), r, r * 1.7, '#9c3a2c')

@item('p-basket', 'd1822', 'plant-stands', 'Стойка с кошница за цветя', 'Stand with a flower basket', scene='yard', view=(14, 10), opt='pots')
def f(o):
    from .planters import umbel; from .props import bush, leaves, ivy as trail
    R_, y = 190, 560
    with o.hor(y): o.hoop(R_, 7, 34)
    for i in o.ring(14): o.rod(spl([(R_ - 3, y - 6), (R_ - 10, y - 70), (R_ * .8, y - 128), (R_ * .5, y - 172), (24, y - 192)]), 4, 13); o.lathe([(5, 0), (4, 2), (.1, 3)], (R_ + 3.5, y, 0), (1, 0, 0))
    o.lathe([(.1, -4), (34, -4), (34, 3), (.1, 3)], (0, y - 192, 0))
    for i in o.ring(3, 90): o.rod(spl([(R_ + 7, y + 16), (R_ + 7, 300), (R_ + 7, 60), (R_ + 15, 22), (R_ + 38, 6), (R_ + 62, 18), (R_ + 68, 44), (R_ + 52, 62), (R_ + 34, 54), (R_ + 34, 38)]), 8, 30, e='-s'); [o.lathe([(6, 0), (5, 3), (.1, 4)], (R_ + 11, h, 0), (1, 0, 0)) for h in (y + 7, y - 8)]
    with o.optional():
        o.lathe([(.1, y - 188), (60, y - 184), (R_ * .5, y - 168), (R_ * .79, y - 124), (R_ - 15, y - 68), (R_ - 8, y - 4), (R_ - 10, y + 12), (R_ - 24, y + 10), (R_ - 30, y - 12), (.1, y - 14)], mat='wicker', col='#9a5a2c', seg=o.k.lod(48, 20))
        bush(o, (0, y, 0), 170, 170, 230, 3, '#47803a', 52, 'oval', .9); trail(o, (0, y + 10, 0), 240, 330, 17, 5, '#4a7f38', 38, None, .35)
        F = []; g = np.random.RandomState(5)
        for a, r, h in ((80, 20, 430), (150, 130, 270), (200, 60, 330), (20, 120, 320), (-60, 110, 290), (60, 130, 240)):
            p = (r * cos(rad(a)), y + h, r * sin(rad(a))); umbel(F, p, 50, '#d23aa6', g, 34)
            with o.mat('cloth', '#5a8a3c'): o.rod(spl([(p[0] * .4, y + 40, p[2] * .4), (p[0] * .8, y + h * .6, p[2] * .8), (p[0], p[1] - 14, p[2])]), 5)
        leaves(o, F, 'oval')

@item('p-bowl', 'd1825', 'plant-stands', 'Купа на три крака с халки', 'Bowl on three legs with rings', '7016', view=(20, 12), tex=0.9)
def f(o):
    y = 640      # a turned bowl: grooves under the rim, steps below the collar
    o.lathe([(.1, y - 212), (118, y - 212), (124, y - 204), (128, y - 172), (136, y - 160), (152, y - 156), (154, y - 148), (168, y - 142), (170, y - 134), (186, y - 128), (190, y - 112), (204, y - 78), (212, y - 64), (217, y - 62), (217, y - 54), (222, y - 52), (222, y - 44), (227, y - 42), (227, y - 34), (232, y - 32), (236, y - 14), (246, y - 6), (248, y + 4), (240, y + 10), (228, y + 2), (212, y - 40), (180, y - 100), (130, y - 150), (70, y - 172), (.1, y - 178)], mat='gloss', col='#542412', seg=o.k.lod(72, 26), ang=28)
    with o.hor(y - 92): o.hoop(212, 7, 32)
    with o.hor(y - 77): o.hoop(215, 9)
    with o.hor(286): o.hoop(97, 8, 40)
    for i in o.ring(3, 100):
        o.rod(spl([(352, 6), (262, 26), (172, 96), (116, 206), (100, 300), (124, 404), (184, 486), (216, 540), (224, 590)]), 11, 48, e='f-'); [o.lathe([(10, 0), (9, 6), (4, 9), (.1, 9)], (102, 286 + q, 0), (1, 0, 0)) for q in (0,)]
        for j in range(4):      # the strap is split into four round strands that roll outwards together
            with o.at(0, 0, (j - 1.5) * 12): o.rod(spl([(222, 578), (224, 634), (238, 672), (272, 688), (306, 670), (316, 634), (298, 604), (268, 602), (256, 622), (266, 638)]), 10.5, 10.5, e='-k')
        with o.at(316, 592, 0, ry=90): o.hoop(50, 10)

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

@item('p-copper', 'd1832', 'plant-stands', 'Меден сандък за цветя на ковани крака', 'Copper planter on forged legs', '7016', scene='yard', view=(28, 14), opt='pots')
def f(o):
    from .planters import basin
    W, D, H = 1050, 400, 262; y = 430
    basin(o, W, D, [(102, 0), (101, 46), (94, 100), (76, 156), (44, 202), (14, 228), (2, 238), (0, 242), (0, H)], (0, y, 0), 0, 'copper', '#d98d70', 2, ang=26)
    with o.hor(y + 238): frame(o, W + 14, D + 14, 7, 26)
    with o.hor(y + 2): frame(o, W - 186, D - 186, 8, 46)
    strap = lambda s0: np.r_[spl([(s0 + 11, 248), (s0 + 10, 214), (s0 + 2, 166), (s0 - 22, 112), (s0 - 58, 58), (s0 - 84, 18)]), [(s0 - 86, -14)]]
    def rivet(x, h, z, n): o.lathe([(7.5, 0), (6.5, 3.5), (.1, 5)], (x, h, z), n)
    for zs in (1, -1):
        for x in (-W * .3, -W * .1, W * .1, W * .3):
            with o.at(x, y, 0, ry=-90 * zs): o.rod(strap(D / 2), 6, 32)
            o.lathe([(16, 0), (16, 6)], (x, y + 248, zs * (D / 2 + 8)), (0, 0, zs)); rivet(x, y + 248, zs * (D / 2 + 14), (0, 0, zs)); o.lathe([(16, 0), (16, 6)], (x, y - 14, zs * (D / 2 - 89)), (0, 0, zs)); rivet(x, y - 10, zs * (D / 2 - 83), (0, 0, zs))
    for xs in (1, -1):
        with o.at(0, y, 0, ry=0 if xs > 0 else 180): o.rod(strap(W / 2), 6, 32)
        rivet(xs * (W / 2 + 14), y + 246, 0, (xs, 0, 0)); rivet(xs * (W / 2 - 83), y - 6, 0, (xs, 0, 0))
        for zs in (1, -1):
            x = xs * W * .3; z0 = D / 2 - 86
            with o.at(x, y - 10, zs * (z0 + 6)): o.rod(np.r_[[(-32, 20)], arc(0, -4, 32, 180, 360, 14), [(32, 20)]], 20, 6); [o.lathe([(10, -3), (10, 3)], (q * 32, 20, 0), (0, 0, 1)) for q in (1, -1)]      # the horseshoe that carries the leg
            [rivet(x + q * 32, y + 8, zs * (z0 + 9), (0, 0, zs)) for q in (1, -1)]
            o.rod(spl([(x, y - 34, zs * z0), (x, y - 160, zs * z0), (x + xs * 2, 170, zs * (z0 + 2)), (x + xs * 8, 70, zs * (z0 + 26)), (x + xs * 16, 2, zs * (z0 + 68))]), 9, 36, n=(1, 0, 0))
        with o.at(xs * (W / 2 - 92), y - 10, 0, ry=90): o.rod(np.r_[[(-30, 20)], arc(0, -4, 30, 180, 360, 12), [(30, 20)]], 18, 6)
        o.rod(spl([(xs * (W / 2 - 94), y - 34, 0), (xs * (W / 2 - 94), y - 160, 0), (xs * (W / 2 - 92), 170, 0), (xs * (W / 2 - 68), 70, 0), (xs * (W / 2 - 26), 2, 0)]), 9, 36, n=(0, 0, 1))
    with o.optional(): o.box((-W / 2 + 84, y + 170, -D / 2 + 84), (W / 2 - 84, y + 184, D / 2 - 84), 'stone', '#3b2a1e')
    greens(o, [(-380 + i * 190, y + 180, 0) for i in range(5)], 130)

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
