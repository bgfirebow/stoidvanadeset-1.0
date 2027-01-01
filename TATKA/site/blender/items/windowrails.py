"""French-window railings and window guards (Френски прозорци), and ready-made railing panels (Междинни / готов елемент).
The wall is behind the piece (z = 0); z points out of the wall towards the viewer."""
from .core import *

def bent(P, zf):
    """2D points (x, y) -> 3D, standing off the wall by zf(y)."""
    P = P2(P); return np.c_[P, [zf(y) for y in P[:, 1]]]
def bracket(o, x, y, z0, w=40, t=8, n=(0, 1, 0)):
    """A flat bar from the wall to the piece with a fixing plate and two bolts on the wall."""
    o.bar((x, y, 0), (x, y, z0), w, t, n=n); o.box((x - w * .7, y - w * .9, -2), (x + w * .7, y + w * .9, 5))
    if o.rich:
        for d in (-1, 1): o.lathe([(7, 0), (7, 3), (5, 5)], (x, y + d * w * .55, 5), (0, 0, 1), seg=o.k.lod(8, 6))

@item('fr-belly', 'd1298', 'railings', 'Френски балкон с издут корем и S-волути', 'French balcony with a bowed belly and S-scrolls', '9005', scene='yard', wall=700, view=(-26, 10), tex=0.35)
def f(o):
    W, H, z0, B = 1900, 1000, 70, 210; n = 21; sp = (W - 140) / (n - 1)
    def zb(y):
        t = (y - 40) / 600
        return z0 + (B * math.sin(pi * max(0, min(1, t)) ** .75) if 0 < t < 1 else 0)
    o.bar((-W / 2, H, z0), (W / 2, H, z0), 44, 10, n=(0, 1, 0)); o.bar((-W / 2 + 40, H - 170, z0), (W / 2 - 40, H - 170, z0), 12)
    o.bar((-W / 2 + 40, 40, z0), (W / 2 - 40, 40, z0), 30, 8, n=(0, 1, 0))
    ys = np.linspace(40, H, o.k.lod(26, 12))
    for i in range(n):
        x = -W / 2 + 70 + i * sp; o.rod([(x, y, zb(y)) for y in ys], 14, 14)
        o.rod(bent(curl(spl([(x, H - 175), (x + sp * .3, H - 150), (x + sp * .42, H - 112)], o.n(8, 3)), 18, o.n(1.15, 1), 1, n=o.n(22, 9)), zb), o.n(9, 8.5), o.n(9, 8.5), e='-t')     # the hook under the top rail
        if i < n - 1:
            c = x + sp / 2; o.rod(bent(curls(spl([(c - 6, 430), (c + sp * .28, 392), (c + sp * .2, 300), (c - sp * .22, 232), (c - sp * .3, 150), (c + 2, 110)], o.n(8, 4)), (24, 1.2, 1, .28, o.n(22, 10)), (24, 1.2, 1, .28, o.n(22, 10))), zb), o.n(10, 8.5), o.n(10, 8.5), e='t')
    for s in (1, -1):
        with o.at(s * (W / 2 - 4), 0, 0, ry=-90):
            P = [(zb(y), y) for y in ys]; o.rod(P, 16, 16)
            o.rod(curls(spl([(z0 + 20, H - 60), (z0 + 50, H - 220), (z0 + 40, 600), (zb(330) + 40, 330), (zb(160) + 30, 170), (z0 + 70, 90)]), (30, 1.1, -1), (36, 1.3, 1)), 12, 12, e='t')
            o.rod(curl(spl([(z0 + 8, 520), (z0 + 70, 470), (z0 + 110, 420)]), 26, 1.2, 1), 10, 10, e='-t')
        for y in (H, 40): bracket(o, s * (W / 2 - 4), y, z0, 44 if y == H else 30)
        o.ball((s * (W / 2 - 4), H + 4, z0), 13)
    if o.rich:
        for x in (-W / 6, W / 6): bracket(o, x, 40, z0, 30)

@item('fr-guard', 'd1303', 'railings', 'Предпазна решетка за прозорец с кръстосани копия и розетка', 'Window guard with crossed spears and a rosette', '7035', wall=1150, view=(-14, 6), tex=0.3, patina=('#7f9480', .8, .78))
def f(o):
    from .rods import frond, blade
    from . import core
    z = 70; k = .68; X = lambda *P: [(x * k, y * k) for x, y in P]
    with o.at(0, 0, z):
        for a in range(4):      # one eighth of the pattern, read off the photo, eight times around the rosette
            with o.at(rz=90 * a):
                for s in (1, -1):
                    with o.tf(S(s, 1, 1)):
                        o.rod(spl(X((6, 332), (9, 372), (36, 420), (85, 444), (150, 434), (240, 395), (312, 366), (360, 373), (386, 400), (376, 436), (345, 452), (321, 436), (327, 416), (345, 416))), 11, 11, e='-k')
                        o.rod(spl(X((6, 344), (13, 300), (40, 262), (80, 228), (105, 180), (102, 130), (88, 99), (58, 91), (27, 104), (8, 128), (7, 150), (18, 168), (35, 168), (42, 152), (34, 143))), 11, 11, e='-k')
                        o.rod(spl(X((34, 268), (70, 262), (108, 278), (134, 312), (138, 346))), 9, 9, e='st'); frond(o, X((126, 296), (139, 335), (134, 372), (106, 392), (76, 382), (56, 362)), 30, 4)
                o.band((0, 340 * k, 0), 13, 9, 8); o.band((0, 139 * k, 0), 12, 9, 8)
            with o.at(rz=45 + 90 * a):
                core.strip(o, [(50 * k, 0), (350 * k, 0)], [22, 22, 20], 7, 5, .3); o.rod([(60 * k, 0, 9), (345 * k, 0, 9)], 4); blade(o, [(338 * k, 6), (344 * k, 11), (352 * k, 11), (360 * k, 8), (372 * k, 15), (388 * k, 19), (404 * k, 15), (424 * k, 7), (444 * k, 1)], 8)
                o.box((139 * k - 8, -26, -7), (139 * k + 8, 26, 12)); o.box((139 * k - 3, -26.6, -7.6), (139 * k + 3, 26.6, 13))
            sx, sy = ((1, 1), (-1, 1), (-1, -1), (1, -1))[a]; x, y = sx * 478 * k, sy * 344 * k
            o.bar((sx * 372 * k, y + sy * 22, 0), (x, y, 0), 10, 10); o.bar((x, y, 4), (x, y, -z), 30, 7, n=(1, 0, 0)); o.box((x - 22, y - 16, -z), (x + 22, y + 16, -z + 6)); o.lathe([(7, 0), (6, 3), (.1, 4)], (x, y, 8), (0, 0, 1))
            with o.at(sx * 372 * k, sy * 372 * k, 0, rz=sx * sy * 45): o.box((-9, -14, -8), (9, 14, 9))
        o.rose((0, 0, 11), 43, 14); o.lathe([(38, -2), (40, 4), (20, 8)], (0, 0, 6), (0, 0, 1), seg=o.k.lod(36, 14)); o.lathe([(11, 0), (10, 5), (6, 8), (.1, 9)], (0, 0, 17), (0, 0, 1), seg=o.k.lod(18, 8))

@item('fr-grille', 'd1311', 'railings', 'Решетка за прозорец с издута долна част и волути', 'Window grille with a bowed lower part and scrolls', '8017', wall=1300, view=(-34, 6), tex=0.4, patina=('#8a5a40', .3))
def f(o):
    W, H, M = 620, 1400, 880; Z = lambda y: 205 * float(np.interp(y, *np.array(BOW).T))
    BOW = spl([(150, 0), (190, .16), (260, .52), (340, .84), (430, .99), (500, .98), (590, .80), (680, .47), (750, .2), (810, .05), (850, 0)]); BOW = [(0, 0), *[(a, max(0, b)) for a, b in P2(BOW)[:, :2]], (M, 0)]
    for s in (1, -1): o.bar((s * (W / 2 - 13), 0, 0), (s * (W / 2 - 13), H, 0), 26, 26)
    for y in (13, H - 13): o.bar((-W / 2 + 20, y, 0), (W / 2 - 20, y, 0), 26, 26)
    o.bar((-W / 2 + 20, M, 0), (W / 2 - 20, M, 0), 24, 14); xs = np.linspace(-W / 2 + 13, W / 2 - 13, 5)
    for i, x in enumerate(xs):      # straight above the middle rail, bowed out towards the viewer below it, a sharp kink above the sill
        if 0 < i < 4: o.bar((x, M, 0), (x, H - 20, 0), 15)
        ys = np.r_[np.linspace(150, 850, o.k.lod(48, 20))]; z0 = 14 if i in (0, 4) else 0; o.rod(np.r_[[(x, 20 if z0 == 0 else 120, z0)], [(x, y, Z(y) + z0) for y in ys], [(x, M if z0 == 0 else 900, z0)]], 15)
    for x in (xs[1], xs[3]):      # two C-scrolls, back to back, held by a three-ring collar
        for s in (1, -1): o.rod(bent(spl([(x + s * a * .9, 455 + b * .6) for a, b in ((72, 62), (62, 34), (84, 12), (112, 30), (118, 74), (88, 108), (50, 96), (24, 54), (15, 0), (24, -54), (50, -96), (88, -108), (118, -74), (112, -30), (84, -12), (62, -34), (72, -62))]), lambda y: Z(y) + 1), 10, 16, e='k')
        for d in (-11, 0, 11): o.band((x, 455 + d, Z(455 + d) + 1), 21, 4.6, 12)
    for s in (1, -1):
        for y in (1130, 215): o.bar((s * (W / 2 - 4), y, -4), (s * (W / 2 + 52), y, -4), 20, 20); o.box((s * (W / 2 + 64) - 14, y - 34, -38), (s * (W / 2 + 64) + 14, y + 34, 30)); o.box((s * (W / 2 + 46) - 8, y - 22, -26), (s * (W / 2 + 46) + 8, y + 22, 18))

@item('fr-meander', 'd1307', 'railings', 'Прав френски балкон с меандър и топки', 'Straight French balcony with a Greek key and beads', '7016', scene='yard', wall=650, view=(-24, 8), tex=0.15)
def f(o):
    W, H, z0 = 1700, 900, 90; L = W - 60
    for s in (1, -1): o.bar((s * W / 2, -20, z0), (s * W / 2, H + 10, z0), 32, rnd=False); o.ball((s * W / 2, -34, z0), 20); o.lathe([(20, 0), (22, 6), (10, 16)], (s * W / 2, H + 10, z0))
    o.bar((-W / 2, H, z0), (W / 2, H, z0), 44, 10, n=(0, 1, 0))
    for y0 in (H - 150, 30):
        with o.at(0, 0, z0):
            for y in (y0, y0 + 110): o.bar((-W / 2, y, 0), (W / 2, y, 0), 14)
            with o.at(0, y0 + 55): meander(o, L - 40, 90, 0, 10, 10)
    for i in range(1, int(L / 92)):
        x = -L / 2 + i * L / int(L / 92); o.bar((x, 140, z0), (x, H - 150, z0), 12)
        if i % 2 and not o.phone: o.basket((x, 420, z0), (x, 510, z0), 20, 4, 5)
        elif i % 2: o.lathe([(7, -45), (16, -30), (20, 0), (16, 30), (7, 45)], (x, 465, z0), seg=6)      # the twisted cage, as a plain bulb on phones
        else: o.ball((x, 465, z0), 14)
    for s in (1, -1):
        with o.at(s * W / 2, 0, 0, ry=-90):
            for y in (H - 40, 90): o.rod(curl(spl([(z0, y), (z0 * .55, y - 8), (6, y - 40)]), 26, 1.1, 1 if y > 400 else -1), 12, e='-t'); o.bar((0, y - 40, 0), (z0, y - 40, 0), 30, 8, n=(0, 1, 0))

# ---- ready-made panels: they stand on the ground between posts --------------------------------------------------------------------------
def post(o, x, H, w=40, gold='#b8913c', top='ball'):
    o.bar((x, 0, 0), (x, H, 0), w); o.lathe([(w * 1.4, 0), (w * 1.4, 6), (w * .8, 14), (w * .6, 22)], (x, 0, 0), mat='metal', col=gold, seg=o.k.lod(28, 12))
    o.lathe([(w * .55, -18), (w * .72, -10), (w * .72, 10), (w * .55, 18)], (x, H * .52, 0), mat='metal', col=gold)
    if top == 'ball': o.lathe([(w * .55, 0), (w * .55, 8), (w * .3, 14)], (x, H, 0), mat='metal', col=gold); o.ball((x, H + 34, 0), w * .62, mat='metal', col=gold); o.lathe([(w * .3, 0), (w * .45, 6), (.1, 14)], (x, H + 58, 0), mat='metal', col=gold)
    else: o.lathe([(w * .5, 0), (w * .7, 20), (w * .62, 60), (w * .35, 90), (w * .45, 110), (.1, 160)], (x, H, 0), mat='metal', col=gold)

@item('ri-ogee', 'd1129', 'railings', 'Готов парапетен елемент с остри овали и златни акценти', 'Ready-made railing panel with pointed ovals and gold accents', '9010', scene='yard', view=(-18, 8), tex=0.05, patina=('#c29a4c', .4))
def f(o):
    W, H, n = 1500, 860, 14; u = W / n; kx = u / 84; Y = lambda y: 80 + (785 - y) * (H - 80) / 595
    for y in (H, 80): o.bar((-W / 2, y, 0), (W / 2, y, 0), 26, 9, n=(0, 1, 0))
    for j in range(n + 1):
        b = -W / 2 + j * u; t_ = 1 if j % 2 else -1      # the long bars swing around the pointed ovals, one way above and the other below
        o.rod(spl([(b + t_ * q * kx, Y(y)) for q, y in ((2, 190), (14, 250), (19, 330), (14, 400), (0, 474), (-12, 540), (-20, 600), (-15, 680), (2, 785))]), 13, 11)
    for j in range(n):      # pointed ovals, alternately hanging above and standing below; each ends in a step that meets its neighbour
        c = -W / 2 + (j + .5) * u; up = j % 2 == 0
        for s in (1, -1):
            P = ((0, 232), (29, 290), (44, 345), (47, 398), (36, 452), (24, 487)) if up else ((0, 745), (35, 675), (47, 605), (43, 545), (25, 487)); Q = spl([(c + s * q * kx, Y(y)) for q, y in P]); o.rod(np.r_[Q, [(c + s * 42 * kx, Y(487))]], 11, 9, e='n-')
            h = Y(382 if up else 580); o.bar((c + s * 46 * kx, h, 0), (c + s * 61 * kx, h, 0), 8, 8)
    x = W / 2 + 24; o.bar((x, 0, 0), (x, H + 30, 0), 34); G = dict(mat='metal', col='#a8793a')
    o.lathe([(18, -40), (26, -34), (26, -28), (20, -24), (29, -10), (30, 2), (27, 16), (20, 24), (26, 28), (26, 34), (18, 40)], (x, Y(445), 0), seg=8, **G); o.lathe([(32, 0), (32, 7), (20, 12), (18, 22), (34, 32), (43, 50), (44, 66), (38, 82), (20, 92), (.1, 95)], (x, H + 30, 0), seg=8, **G)
    with o.at(x, 3, 0):
        for i in o.ring(10): o.leafat((22, 0, 0), 0, 44, 26, curl=.1, mat='brass')
        o.lathe([(50, 0), (44, 6), (24, 10)], seg=o.k.lod(30, 12), **G)

@item('ri-bells', 'd1139', 'railings', 'Готов парапетен елемент с камбанки', 'Ready-made railing panel with bell arches', '8017', scene='yard', view=(-20, 10), tex=0.7, patina=('#8f7a4a', .5, .75))
def f(o):
    from .rods import beaten
    W, H, n = 1500, 780, 12; u = W / n; h = u / 2
    o.bar((-W / 2, H, 0), (W / 2 + 20, H, 0), 15); o.bar((-W / 2, 20, 0), (W / 2 + 20, 20, 0), 15)
    for i in range(n):
        x = -W / 2 + (i + .5) * u
        for s in (1, -1):      # from the top: a short bar opens into a hanging scallop, an ogee closes on the long bar; below the same the other way up
            m = lambda *P: [(x + s * q * h / 62, y) for q, y in P]
            o.rod(np.r_[m((s * .5, H), (s * .5, 700)), spl(m((1, 690), (8, 664), (28, 647), (62, 639)))], 11, 11, e='-t'); o.rod(spl(m((62, 641), (50, 612), (24, 580), (7, 552), (1, 515))), 11, 11)
            o.rod(spl(m((1, 252), (7, 224), (26, 198), (50, 176), (62, 158))), 11, 11); o.rod(np.r_[spl(m((62, 160), (32, 152), (9, 134), (1, 104))), m((s * .5, 94), (s * .5, 20))], 11, 11, e='t-')
        beaten(o, [(x, 250), (x, 516)], 12.5, 12.5, i); [o.ball((x, y, 0), 8) for y in (H - 100, 516, 250, 100)]
    x = W / 2 + 44; beaten(o, [(x, 0), (x, H + 30)], 41, 41, 5); G = dict(ang=24, seg=12)
    o.lathe([(21, -60), (30, -56), (30, -46), (24, -42), (36, -22), (40, 0), (37, 20), (25, 40), (30, 44), (30, 54), (21, 58)], (x, 330, 0), **G); o.lathe([(21, 0), (29, 4), (29, 14), (21, 20), (21, 30), (28, 34), (28, 42), (22, 46), (38, 62), (45, 84), (42, 104), (28, 120), (.1, 127)], (x, H + 24, 0), **G); o.lathe([(62, 0), (62, 7), (32, 13), (24, 26)], (x, 0, 0), seg=o.k.lod(36, 14))

@item('ri-lyres', 'd1130', 'railings', 'Готов парапетен елемент с лири от волути', 'Ready-made railing panel with scroll lyres', '9005', scene='yard', view=(-16, 6), tex=0.6, patina=('#8a5238', .35))
def f(o):
    W, H, n = 1500, 900, 5; u = W / n; k = 1.5; c0 = 465
    o.bar((-W / 2, H, 0), (W / 2, H, 0), 30, 9, n=(0, 1, 0)); o.bar((-W / 2, 30, 0), (W / 2, 30, 0), 30, 9, n=(0, 1, 0))
    for i in range(n + 1):      # the bars between: two long leaf-shaped swellings around a small flower
        x = -W / 2 + i * u; o.bar((x, 30, 0), (x, H, 0), 14)
        for t in (1, -1):
            o.lathe([(8, 20), (6.5, 32), (9, 46), (13, 74), (14, 104), (12, 134), (9, 160), (8, 172), (11, 176), (11, 184), (8, 188)], (x, c0, 0), (0, t, 0), seg=o.k.lod(20, 9))
            for a in (0, 90, 180, 270):
                with o.at(x, c0, 0, ry=a):
                    for q in range(o.n(9, 4)): g = 52 + q * (96 / o.n(9, 4)); r = 12.6 if 66 < g < 128 else 10.6; [o.rod([(0, t * g, r + 1.4), (s * 7, t * (g + 9), r - 2)], 2.6, e='-t') for s in (1, -1)]
        for d in (1, -1):
            with o.at(x, c0, 0, ry=0 if d > 0 else 180): o.rose((0, 0, 8), 15, 8); o.ball((0, 0, 11), 4)
    for i in range(n):
        c = -W / 2 + (i + .5) * u; o.bar((c, 30, 0), (c, H, 0), 13)
        for s in (1, -1):
            for t in (1, -1): o.rod(spl([(c + s * x * k, c0 + t * y * k) for x, y in ((4, 2), (20, 14), (46, 32), (70, 68), (68, 96), (44, 126), (18, 148), (8, 162), (14, 182), (32, 196), (56, 196), (74, 180), (74, 156), (56, 143), (38, 150), (36, 168), (50, 174), (54, 165))]), 13, 13, e='-k')
        o.lathe([(33, 0), (33, 6), (.1, 27)], (c, c0, 4), (0, 0, 1), seg=4, ang=10); o.lathe([(33, 0), (33, 6), (.1, 27)], (c, c0, -4), (0, 0, -1), seg=4, ang=10)
        with o.mat('metal', '#7d4a36'): [o.band((c, c0 + t * 160 * k, 0), 21, 9, 11) for t in (1, -1)]
