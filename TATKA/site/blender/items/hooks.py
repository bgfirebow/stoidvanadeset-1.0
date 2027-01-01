"""Coat stands, hooks, towel and paper holders."""
from .core import *
def hook(o, x, y, z=0, r=16, up=26, w=9, drop=60):
    """A hanging hook of round bar: a stem down from (x, y, z), then up again towards the viewer with a ball."""
    with o.at(x, y, z, ry=-90): o.rod(np.r_[[(0, 0), (0, -drop)], arc(r, -drop, r, 180, 360, 12), spl([(2 * r, -drop), (2 * r + 3, -drop + up * .6), (2 * r + 9, -drop + up)])[1:]], w, e='-k')

@item('h-stand', 'd0061', 'hooks', 'Стояща закачалка с конска глава и волути', 'Coat stand with a horse head and scrolls', view=(10, 4), tex=0.5)
def f(o):
    k = 2.47; H = 1740; X = lambda y0, *p: [((165 - x) * k, (y0 - y) * k) for x, y in p]
    o.bar((0, 40, 0), (0, H, 0), 30, rnd=True); o.rod(spl([(0, H - 6, 0), (1, H + 26, 0), (8, H + 50, 0), (26, H + 62, 0), (46, H + 56, 0), (62, H + 40, 0), (78, H + 20, 0)]), 30, 24, True, e='-t')      # the neck and head of a horse
    for s in (1, -1): o.leafat((26, H + 66, s * 7), 112, 30, 11, n=(0, 0, 1), curl=.1); o.ball((46, H + 60, s * 9), 4.5); o.ball((72, H + 31, s * 5), 3)
    for a, x, y in ((150, 14, H + 66), (165, 4, H + 56), (180, -6, H + 42), (190, -11, H + 26), (200, -13, H + 8)):
        for s in (1, -1): o.leafat((x, y, s * 3), a, 34, 13, curl=.35 * s)      # the mane
    for i in o.ring(4):
        o.rod(spl(X(745, (163, 74), (152, 66), (130, 64), (112, 75), (96, 90), (72, 102), (48, 93), (45, 74), (60, 64), (72, 73), (68, 83))), 14, e='-k')      # the long arms for the coats
        o.rod(spl(X(745, (160, 72), (144, 74), (134, 86), (138, 100), (150, 101), (154, 91), (147, 86))), 11, e='-k'); o.rod(spl(X(745, (163, 60), (156, 48), (147, 50), (146, 60), (152, 62))), 9, e='-k')
        o.rod(spl(X(745, (162, 168), (156, 190), (147, 208), (134, 212), (126, 200), (130, 184), (142, 181), (147, 190), (141, 196))), 12, e='-k'); o.rod(spl(X(745, (162, 176), (155, 162), (147, 164), (147, 173), (153, 174))), 9, e='-k')
        o.rod(spl(X(697, (122, 612), (114, 613), (109, 604), (116, 594), (130, 594), (144, 608), (150, 632), (146, 662), (128, 686), (98, 692), (72, 675), (69, 648), (84, 635), (101, 645), (102, 660), (92, 664))), 19, e='k')
        o.bar((28, (697 - 640) * k, 0), (10, (697 - 640) * k, 0), 12, rnd=True)
    for y in (H - 75, H - 96, H - 316, H - 340, 205, 120): o.lathe([(15, -8), (21, -4), (21, 4), (15, 8)], (0, y, 0))
    o.lathe([(10, 0), (19, 6), (21, 24), (18, 60), (15, 70)], (0, 30, 0))

@item('h-pots', 'd0094', 'hooks', 'Кухненска висяща решетка за тенджери', 'Hanging kitchen pot rack', hang=1750, view=(-28, -8), tex=0.3)
def f(o):
    W, D, h, y = 960, 470, 136, 120
    for v in (y, y + h):
        with o.hor(v): o.rod(rect(W, D, 16), 13)
    for i in range(7): z = -D / 2 + D * (i + 1) / 8; o.bar((-W / 2, y, z), (W / 2, y, z), 10, rnd=True)
    for x in (-W / 3, 0, W / 3): o.bar((x, y - 10, -D / 2), (x, y - 10, D / 2), 10, rnd=True)
    Q = A((-107, 16), (-100, -6), (-114, -42), (-150, -54), (-184, -26), (-191, 20), (-164, 64), (-114, 72), (-62, 40), (38, -32), (104, -70), (164, -64), (191, -22), (183, 28), (150, 54), (114, 48), (100, 14), (112, -15))      # one S of round bar, its ends rolled as wide as the rim is high
    for a, L, n in ((0, W, 3), (90, D, 2)):
        for q in (0, 180):
            with o.at(0, y + h / 2, 0, ry=a + q):
                with o.at(z=(D if a == 0 else W) / 2): p = (L - 22) / n; [o.rod(spl(Q * A(p / 388, (h - 22) / 145) + A(-L / 2 + 11 + p * (i + .5), 0)), 10.5) for i in range(n)]
    for s in (1, -1):
        for t in (1, -1):
            a, b = A(s * (W / 2 - 150), y + h + 20, t * D / 2), A(s * 10, 632, t * 6); u = (b - a) / np.linalg.norm(b - a)
            o.hoop(19, 8, at=tuple(a)); o.bar(tuple(a + u * 34), tuple(b), 9.5, rnd=True)
            with o.at(*(a + u * 20), ry=90 - s * t * 20): o.hoop(16, 8)
            with o.at(*b, ry=90): o.hoop(11, 7)
    o.hoop(27, 9, at=(0, 652, 0)); o.lathe([(17, -8), (20, 0), (17, 8)], (0, 626, 0))
    for i, (x, z) in enumerate([(-400 + j * 158, D / 2) for j in range(6)] + [(-310 + j * 158, -D / 2) for j in range(5)] + [(-150 + 200 * j, -D / 8 * (1 if j else -1)) for j in range(3)] + [(-W / 2, 30), (W / 2, -20)]):
        with o.at(x, y, z, ry=46 * sin(i * 2.3)): o.rod(np.r_[arc(-2, 0, 15, 200, 0, 10), [(13, -34)], spl([(13, -50), (12, -62)])[1:], arc(-8, -78, 22, 20, -195, 16)], 8.5)

def P3(p, z): p = P2(p); return np.c_[p, np.full(len(p), float(z))]
@item('h-crest', 'd0101', 'hooks', 'Закачалка с кована корона и два крака', 'Coat hook board with a forged crest', wall=1700, view=(12, 6), tex=0.8)
def f(o):
    with o.tf(S(1.127, 1.127, 1)):
        for s in (1, -1):      # one half: an arm that turns up into the stem and opens into the crown
            m = lambda P: [(s * x, y, 5) for x, y in P]
            o.rod(m(spl([(170, 0), (140, 0), (100, 0), (62, 0), (34, 7), (17, 28), (10, 60), (9, 96), (11, 112)])), 17, 6);
            o.rod(m(spl([(11, 104), (23, 120), (47, 146), (60, 168), (53, 180), (33, 189), (12, 197), (-4, 203), (-12, 208), (-11, 214), (-4, 214), (-3, 208)])), 9.5, 6, e='-t')      # crosses the other one at the top and rolls outwards
            o.rod(m(spl([(5, 104), (9, 146), (22, 168), (39, 174), (51, 164), (50, 150), (37, 145), (29, 154), (35, 161)])), 8.5, 6, e='-t'); o.rod(m(spl([(8, 190), (5, 180), (-3, 172), (-9, 178)])), 5, 5, e='-t')
            for t in (1, -1): o.rod(m([(x, t * y) for x, y in curl(spl([(162, 3), (178, 5), (190, 12)]), 9, 1.1, 1)]), 9, 6, e='-t')
            with o.at(s * 118, 0, 9):      # a strap across the arm, with the hook on it
                o.box((-10, -42, -1), (10, 50, 5), c=1); o.hoop(6.5, 4.5, at=(0, 60, 2)); o.box((-12.5, 40, -1.5), (12.5, 46, 6.5), c=1.5); o.lathe([(5.5, 0), (5, 2.5), (2.8, 4.4), (.1, 5)], (0, 0, 5), (0, 0, 1))
                for _ in o.both(): o.rod(P3(curl(spl([(4, 46), (11, 54), (18, 57)]), 7, 1.1, -1), 2), 6, 5, e='-t'); o.rod(P3(spl([(3, -34), (9, -46), (20, -47), (29, -33)]), 2), 7, 5, e='-t')
                with o.at(0, 0, 4, ry=-90): o.rod(spl([(0, -16), (3, -36), (12, -53), (33, -61), (53, -47), (60, -20)]), 8, 13, e='-f')
        o.bar((0, 96, 5), (0, 150, 5), 7, 6); o.lathe([(3, -3), (3, 14), (7, 15), (6, 18), (.1, 19)], (0, 219, 4), (0, 0, 1)); o.band((0, 104, 5), 15, 5, 6); [o.lathe([(6, 0), (5.4, 2.6), (3, 4.6), (.1, 5.4)], (x, y, 7.5), (0, 0, 1)) for x, y in ((0, 62), (0, 20))]

@item('h-mirror', 'd0111', 'hooks', 'Закачалка с огледало и пет куки', 'Mirror rack with five hooks', wall=1650, view=(0, 0), color='8017', tex=0.5, patina=('#4a3428', .5))
def f(o):
    k = 1.5; X = px(240, 225, k)
    for x in (48, 432): a, b = X((x, 72), (x, 344)); o.bar((*a, 6), (*b, 6), 28, 8)
    for y in (100, 316): a, b = X((14, y), (466, y)); o.bar((*a, 14), (*b, 14), 28, 8)
    [o.lathe([(7, 0), (6, 3), (.1, 5)], (*X((x, y))[0], 18), (0, 0, 1)) for x in (48, 432) for y in (100, 316)]
    for x in (66, 412):
        for y in (170, 244): a, b = X((x - 24, y), (x + 24, y)); o.bar((*a, 10), (*b, 10), 24, 6)
    c = X((240, 206))[0]
    with o.at(c[0], c[1], 14): frame(o, 312 * k, 134 * k, 16, 14); frame(o, 286 * k, 108 * k, 5, 18); pane(o, 292 * k, 114 * k, -4, 16)
    Z = lambda P, z: np.c_[P, np.full(len(P), float(z))]
    for _ in o.both():
        o.rod(Z(spl(X((247, 92), (258, 116), (296, 137), (338, 138), (365, 117), (369, 91), (352, 76), (329, 78), (318, 92), (322, 104))), 25), 11, 12, e='-s')      # the wide ring scroll with a leaf in it
        o.rod(Z(spl(X((243, 100), (245, 68), (256, 48), (275, 41), (291, 50), (294, 68), (282, 78), (270, 71), (273, 62))), 25), 10, 11, e='-k'); p = X((333, 108))[0]; o.leaf((p[0], p[1], 30), 54, 48, 215, 5, .4); o.rod([(*X((322, 104))[0], 25), (p[0] - 4, p[1] + 2, 28)], 5)
    with o.at(0, 0, 24):      # the cut spear in the middle
        q = A((0, 5), (9, 24), (4.6, 44), (3.2, 72), (5.5, 98), (9, 118), (8, 128), (0, 131)); R_ = np.r_[q, (q * A(-1, 1))[::-1][1:]]; V = A(*X(*[(240 + x, y) for x, y in R_]))[:-1]; m = V.mean(0); cx = np.c_[V[:, 0] * .25, V[:, 1]]; o.k.loft([np.c_[V, np.full(len(V), -6)], np.c_[V, np.full(len(V), 2.)], np.c_[V[:, 0] * .2, np.clip(V[:, 1], V[:, 1].min() + 6, V[:, 1].max() - 12), np.full(len(V), 9.)]][::-1], ang=20); o._log([(0, V[:, 1].min(), 0), (0, V[:, 1].max(), 0)], 24, 8, False)
    o.band((0, X((0, 96))[0][1], 24), 15, 7, 12)
    for i in range(5): p = X((48 + i * 96, 262))[0]; o.ball((p[0], p[1] + 2, 26), 10); o.rod(spl([(p[0], p[1], 26), (p[0], p[1] - 30, 31), (p[0], p[1] - 64, 26), (p[0], p[1] - 82, 26)]), 9); o.ball((p[0], p[1] - 86, 27), 10); hook(o, p[0], p[1] - 88, 24, 17, 26, 10, 26)

@item('h-single', 'd0115', 'hooks', 'Единична кована кука с усукано тяло', 'Single forged hook with a twisted shank', wall=1600, view=(38, 12), tex=0.7, color='8017', patina=('#8f5340', .7, .55))
def f(o):
    o.k.loft([[A(x * w, y, z0 + z * t) for x, z in ((-1, -1), (1, -1), (1, .4), (.5, 1), (-.5, 1), (-1, .4))] for y, w, t, z0 in ((114, 9, 1.5, 2), (111, 21, 1.8, 2.1), (102, 30, 2.2, 2.3), (87, 33.5, 2.6, 2.7), (70, 29, 3.1, 3.4), (56, 19, 4, 4.4), (42, 14, 5.2, 6), (28, 9, 7.4, 8))], ang=40); o._log([(0, 30, 6), (0, 112, 3)], 60, 5, False)
    o.lathe([(11.5, -3), (12.5, 1.8), (11, 2.8), (8, 1.2), (6, -2.5)], (0, 47, 9), (0, 0, 1), ang=50); o.lathe([(7, 0), (.1, 0)], (0, 47, 8.4), (0, 0, 1), mat='gloss', col='#1b1512', seg=18); twistbar(o, (0, 32, 8), (0, -58, 10), 17, 1.35)
    with o.at(ry=-90): o.rod(curl(spl([(10, -54), (11, -78), (23, -103), (47, -111), (69, -99), (80, -78), (84, -64)]), 15, 1.15, -1, .62), 15, e='-t')

@item('h-twist', 'd0120', 'hooks', 'Усукана закачалка с три куки', 'Twisted rack with three hooks', wall=1650, view=(10, 6), tex=0.9)
def f(o):
    L = 620; o.bar((-L / 2 + 40, 0, 26), (L / 2 - 50, 0, 26), 21, twist=8); o.rod(spl([(L / 2 - 52, 0, 26), (L / 2 - 10, -4, 26), (L / 2 + 20, -26, 26), (L / 2 + 46, -46, 26)]), 20, e='-t'); o.rod([(-L / 2 + 42, 0, 26), (-L / 2, 4, 26)], 20)
    o.rod(spl([(-L / 2 + 4, 3, 26), (-L / 2 - 8, -6, 28), (-L / 2 - 13, -26, 32), (-L / 2 - 13, -48, 35), (-L / 2 - 11, -68, 36)]), 25, 21, True, e='-t'); [o.ball((-L / 2 - 14 + s * 9, -18, 34), 3.6) for s in (1, -1)]; o.leafat((-L / 2 - 8, 8, 34), 60, 24, 12, curl=.2)      # the head, bent down
    for d, t in ((-9, -24), (9, 4)): o.rod(spl([(-L / 2 - 10 + d * .5, -6, 26 + d), (-L / 2 - 14 + d * .5, 24, 24 + d * 1.5), (-L / 2 - 16 + t * .45, 62, 26 + d * 1.9), (-L / 2 - 12 + t, 112, 30 + d * 2)]), 13, 7, e='-t', twist=.5)      # two long ears
    for x in (-150, 110): o.rod(np.r_[[(x - 11, 2, 8)], [(x - 11, 24, 8)], [(x + 11, 24, 8)], [(x + 11, 2, 8)]], 8, 6, corner=20); o.box((x - 13, 0, 0), (x + 13, 34, 5)); o.bar((x, 10, 4), (x, 6, 26), 9, rnd=True)
    for x in (-150, -10, 130): hook(o, x, -6, 26, 19, 40, 13, 92); o.lathe([(12, -5), (15, 0), (12, 5)], (x, -10, 26))

def fleur(o):
    """A wall plate: a hammered strap, at both ends a waist, two rolled side leaves and a tip drawn out like a flame."""
    hammered(o, (0, -68, 5), (0, 68, 5), 27, 6, step=7, amp=1.2, seed=4)
    for _ in o.both('y'):
        strip(o, [(0, 64), (0, 78), (0, 92)], [22, 15, 22], 4, 5, .10)
        strip(o, spl([(0, 84), (3, 98), (7, 112), (3, 128), (-4, 142), (-2, 156)]), [17, 21, 15, 10, 6, 1.5], 3.5, 6, .22)
        for _ in o.both(): strip(o, curl(spl([(2, 76), (14, 92), (30, 101)]), 15, .82, -1, .5), [16, 17, 15, 12, 9, 6, 2.5], 3.5, 6, .22)

@item('h-paper', 'd0127', 'hooks', 'Поставка за тоалетна хартия с ковани лилии', 'Toilet paper holder with forged lilies', wall=900, view=(18, 6), opt='decor', tex=0.9)
def f(o):
    for s in (1, -1):
        with o.at(s * 82, 0, 0):
            fleur(o); [o.lathe([(5, 0), (4.4, 2.6), (.1, 4)], (0, y, 8 if abs(y) < 70 else 9), (0, 0, 1)) for y in (84, 52, 24, -24, -52, -84)]
            o.bar((0, 0, 6), (0, 0, 74), 13, rnd=True); o.lathe([(9, -26), (13, -20), (9, -14), (16, -6), (16, 6), (9, 12), (17, 22), (11, 38), (2, 48)], (0, 0, 74), (s, 0, 0))
    o.bar((-66, 0, 74), (66, 0, 74), 11, rnd=True)
    with o.optional(): o.lathe([(20, -52), (54, -52), (54, 52), (20, 52), (20, -52)], (0, 0, 74), (1, 0, 0), 'cloth', '#f4f1ea', o.k.lod(40, 18))

@item('h-towels', 'd0130', 'hooks', 'Стояща поставка за кърпи с волути', 'Freestanding towel stand with scrolls', view=(-24, 8), opt='towel', tex=0.25)
def f(o):
    W = 560
    for s in (1, -1):
        with o.at(s * W / 2, 0, 0, ry=-90):
            o.rod(spl([(-58, 84), (-60, 260), (-40, 440), (-66, 620), (-100, 780), (-98, 880), (-62, 944), (-6, 962), (46, 930), (68, 866), (58, 806), (24, 782), (-2, 804), (2, 836), (22, 838), (24, 824)]), 15, e='-s'); o.rod(spl([(-206, 7), (-186, 44), (-130, 80), (-58, 88), (14, 70), (66, 36), (92, 7)]), 15)
            for x, a in ((-206, 180), (92, 0)):      # the forged-out feet
                with o.hor(0): o.k.loft([np.c_[x + cos(rad(a)) * (X_ * 22 + 10), Y_ * np.full(1, 13) * (1 + .25 * X_), np.full(1, 0.)].repeat(1, 0) for X_, Y_ in ()] or [np.c_[x + cos(rad(a)) * 6 + np.cos(q := np.arange(14) * TAU / 14) * 23 * f_, np.sin(q) * 14 * f_, np.full(14, zz)] for f_, zz in ((.9, 0), (1, 1.5), (1, 4), (.55, 9), (.3, 12))], ang=40)
    for y, z in ((956, -14), (846, -101), (88, -58)): o.bar((-W / 2, y, z), (W / 2, y, z), 13, rnd=True)
    o.bar((-W / 2, 830, 12), (W / 2, 830, 12), 12, rnd=True)
    with o.optional():
        w = 330; fold = lambda u: (838 - 560 * (1 - u / .45), 4) if u < .45 else (838 - 420 * ((u - .5) / .5), 24) if u > .5 else (838 + 7 * sin((u - .45) / .05 * pi), 4 + 20 * (u - .45) / .05)
        sheetgrid(o, lambda u, v: ((v - .5) * w + 4 * sin(u * 9), *fold(u)), o.k.lod(60, 24), o.k.lod(10, 4), 6, 'cloth', '#b5b0a2', exact=True)
        for y in (500, 540): o.box((-w / 2 - 1, y, 26), (w / 2 + 1, y + 9, 29), 'cloth', '#c9c5b8')      # the woven border

@item('h-tree', 'd0132', 'hooks', 'Стойка за кухненска хартия „Елха“', 'Paper towel holder with a fir tree', view=(-20, 14), opt='decor', tex=0.3)
def f(o):
    with o.hor(4): o.plate(np.r_[[(-105, -90), (105, -90)], arc(0, -12, 105, 0, 180, 20, 100), [(-105, -90)]], 8)
    with o.at(0, 154, 80): cutsheet(o, 'h-tree', 4)
    o.box((-26, 4, 74), (26, 14, 90)); o.bar((0, 8, 0), (0, 320, 0), 12, rnd=True); o.ball((0, 326, 0), 11); 
    with o.optional(): o.lathe([(19, 10), (64, 10), (64, 286), (19, 286), (19, 10)], mat='cloth', col='#f4f1ea', seg=o.k.lod(44, 20))

def screw(o, x, y, z):
    """A slotted screw in a square countersink."""
    o.box((x - 9, y - 9, z - .2), (x + 9, y + 9, z + .15), 'gloss', '#17181a'); o.lathe([(7.6, 0), (7.2, 2), (4.5, 3.6), (.1, 4.2)], (x, y, z), (0, 0, 1)); o.box((x - 7.4, y - .9, z + 1), (x + 7.4, y + .9, z + 4.3), 'gloss', '#121314')
@item('h-ring', 'd0133', 'hooks', 'Халка за кърпа с двойна планка', 'Towel ring with a stepped plate', wall=1300, view=(22, 8), color='7016', opt='towel', tex=1)
def f(o):
    o.box((-36, -10, 0), (36, 150, 5)); o.box((-26, 0, 5), (26, 140, 11)); [screw(o, 0, y, 11) for y in (24, 118)]
    o.box((-14, 58, 8), (14, 86, 44), c=3); o.hoop(94, 10, at=(0, -16, 36))
    with o.optional(): sheetgrid(o, lambda u, v: ((v - .5) * (126 + 60 * abs(u - .5) * 2) * (1 + .03 * sin(v * 25)), -108 - 260 * abs(u - .5) * 2 if abs(u - .5) > .06 else -102, 36 + (26 if u > .5 else -14) * min(1, abs(u - .5) / .06) + 5 * sin(v * 19)), o.k.lod(40, 16, 110), o.k.lod(26, 10, 60), 6, 'cloth', '#46453c', exact=True, dent=3.2)
