"""Coat stands, hooks, towel and paper holders."""
from .core import *
def hook(o, x, y, z=0, r=16, up=26, w=9, drop=60):
    """A hanging hook of round bar: a stem down from (x, y, z), then up again towards the viewer with a ball."""
    with o.at(x, y, z, ry=-90): o.rod(np.r_[[(0, 0), (0, -drop)], arc(r, -drop, r, 180, 360, 12), spl([(2 * r, -drop), (2 * r + 3, -drop + up * .6), (2 * r + 9, -drop + up)])[1:]], w, e='-k')

@item('h-stand', 'd0061', 'hooks', 'Стояща закачалка с волути', 'Coat stand with scrolls', view=(10, 4))
def f(o):
    H = 1780; o.bar((0, 60, 0), (0, H, 0), 32, rnd=True); o.lathe([(16, 0), (22, 6), (18, 16), (24, 28), (16, 44), (6, 56), (.1, 60)], (0, H, 0))
    for i in o.ring(4, 45):
        o.rod(curls(spl([(18, H - 130), (90, H - 160), (170, H - 150), (220, H - 104)]), None, (34, 1.15, 1)), 15, e='-k'); o.rod(curl(spl([(18, H - 60), (60, H - 40), (96, H - 60)]), 34, 1.2, -1), 12, e='-t'); o.rod(curl(spl([(18, H - 390), (70, H - 420), (100, H - 400)]), 32, 1.1, 1), 13, e='-k'); o.rod(curl(spl([(18, H - 320), (50, H - 290), (70, H - 300)]), 24, 1.1, -1), 11, e='-t')
        o.rod(curls(spl([(44, 310), (18, 240), (30, 130), (110, 74), (190, 90), (226, 140)]), (30, 1.15, 1), (50, 1.2, 1)), 17, e='tt'); o.ball((120, 14, 0), 15); o.bar((120, 20, 0), (120, 76, 0), 14, rnd=True)
    for y in (H - 130, H - 60, H - 390, H - 320, 240, 100): o.lathe([(16, -9), (24, -5), (24, 5), (16, 9)], (0, y, 0))
    o.lathe([(16, 20), (26, 30), (26, 60), (16, 70)])

@item('h-pots', 'd0094', 'hooks', 'Кухненска висяща решетка за тенджери', 'Hanging kitchen pot rack', hang=1750, view=(-20, 8), tex=0.3)
def f(o):
    W, D, h = 920, 460, 120; y = 120
    for v in (y, y + h):
        with o.hor(v): o.rod(rect(W, D, 14), 13)
    for i in range(8): z = -D / 2 + D * (i + 1) / 9; o.bar((-W / 2, y, z), (W / 2, y, z), 10, rnd=True)
    for x in (-W / 6, W / 6): o.bar((x, y - 8, -D / 2), (x, y - 8, D / 2), 10, rnd=True)
    for a, L, n in ((0, W, 4), (90, D, 2)):
        for q in (0, 180):
            with o.at(0, y + h / 2, 0, ry=a + q):
                with o.at(z=(D if a == 0 else W) / 2):
                    p = (L - 40) / n
                    for i in range(n):
                        with o.at(-L / 2 + 20 + p * (i + .5), 0, 0): s = 1 if i % 2 else -1; o.rod(curls(spl([(-p * .24, s * 50), (-p * .07, s * 34), (p * .07, -s * 34), (p * .24, -s * 50)]), (44, 1.15, s), (44, 1.15, s)), 10, e='t')
    for _ in o.four(): o.hoop(16, 6, at=(W / 2 - 90, y + h + 12, D / 2)); o.bar((W / 2 - 90, y + h + 24, D / 2 - 4), (14, 640, 8), 9, rnd=True)
    with o.at(0, 640, 0): o.hoop(26, 9, at=(0, 24, 0)); o.lathe([(16, -10), (22, 0), (16, 10)])
    for i, (x, z) in enumerate([(-360 + j * 145, D / 2) for j in range(6)] + [(-290 + j * 145, -D / 2) for j in range(5)] + [(-W / 2, 0), (W / 2, 0)]):
        with o.at(x, y, z, ry=30 * sin(i * 2.3)): o.rod(np.r_[arc(-2, 0, 15, 190, 0, 9), [(13, -20)], arc(-4, -62, 17, 20, -190, 12)], 8, e='kk')

def P3(p, z): p = P2(p); return np.c_[p, np.full(len(p), float(z))]
@item('h-crest', 'd0101', 'hooks', 'Закачалка с кована корона и два крака', 'Coat hook board with a forged crest', wall=1700, view=(12, 6), tex=0.8)
def f(o):
    with o.tf(S(1.127, 1.127, 1)):
        for s in (1, -1):      # one half: an arm that turns up into the stem and opens into the crown
            m = lambda P: [(s * x, y, 5) for x, y in P]
            o.rod(m(spl([(170, 0), (140, 0), (100, 0), (62, 0), (34, 7), (17, 28), (10, 60), (9, 96), (11, 112)])), 17, 6); o.rod(m(curl(spl([(9, 94), (13, 118), (28, 138), (48, 154), (60, 175), (55, 197), (38, 211), (18, 221), (8, 229)]), 7, 1.1, -1)), 10, 6, e='-t')
            o.rod(m(curl(spl([(5, 98), (5, 128), (10, 156), (22, 178)]), 15, 1.35, -1)), 8, 6, e='-t')
            for t in (1, -1): o.rod(m([(x, t * y) for x, y in curl(spl([(162, 3), (178, 5), (190, 12)]), 9, 1.1, 1)]), 9, 6, e='-t')
            with o.at(s * 118, 0, 9):      # a strap across the arm, with the hook on it
                o.box((-10, -42, -1), (10, 50, 5), c=1); o.hoop(6.5, 4.5, at=(0, 60, 2)); o.box((-12.5, 40, -1.5), (12.5, 46, 6.5), c=1.5); o.lathe([(5.5, 0), (5, 2.5), (2.8, 4.4), (.1, 5)], (0, 0, 5), (0, 0, 1))
                for _ in o.both(): o.rod(P3(curl(spl([(4, 46), (11, 54), (18, 57)]), 7, 1.1, -1), 2), 6, 5, e='-t'); o.rod(P3(spl([(3, -34), (9, -46), (20, -47), (29, -33)]), 2), 7, 5, e='-t')
                with o.at(0, 0, 4, ry=-90): o.rod(spl([(0, -16), (3, -36), (12, -53), (33, -61), (53, -47), (60, -20)]), 8, 13, e='-f')
        o.bar((0, 96, 5), (0, 190, 5), 7, 6); o.ball((0, 195, 5), 7); [o.lathe([(6, 0), (5.4, 2.6), (3, 4.6), (.1, 5.4)], (x, y, 7.5), (0, 0, 1)) for x, y in ((0, 62), (0, 20))]

@item('h-mirror', 'd0111', 'hooks', 'Закачалка с огледало и пет куки', 'Mirror rack with five hooks', wall=1650, view=(0, 0), color='8017')
def f(o):
    k = 1.5; X = px(240, 225, k)
    for x in (48, 432): a, b = X((x, 72), (x, 344)); o.bar((*a, 6), (*b, 6), 28, 8)
    for y in (100, 316): a, b = X((14, y), (466, y)); o.bar((*a, 14), (*b, 14), 28, 8)
    [o.lathe([(7, 0), (6, 3), (.1, 5)], (*X((x, y))[0], 18), (0, 0, 1)) for x in (48, 432) for y in (100, 316)]
    for x in (66, 412): 
        for y in (170, 244): a, b = X((x - 24, y), (x + 24, y)); o.bar((*a, 10), (*b, 10), 24, 6)
    c = X((240, 206))[0]
    with o.at(c[0], c[1], 14): frame(o, 312 * k, 134 * k, 16, 14); pane(o, 292 * k, 114 * k, -4, 0)
    for _ in o.both(): o.rod(curl(spl(X((248, 104), (262, 128), (300, 134), (344, 128), (366, 104))), 28 * k, 1.05, 1), 12, e='-t'); o.rod(curl(spl(X((244, 108), (252, 70), (270, 42))), 22 * k, 1.15, -1), 11, e='-t'); p = X((330, 112))[0]; o.leaf((p[0], p[1], 16), 46, 42, 200, 5, .4)
    a, b = X((240, 130), (240, 60)); o.spear((a[0], a[1], 20), (b[0], b[1] + 74, 20), 18, 14, .2); o.box((-9, a[1], 8), (9, a[1] + 60, 20))
    for i in range(5): p = X((48 + i * 86, 262))[0]; o.ball((p[0], p[1] + 0, 26), 9); o.bar((p[0], p[1], 24), (p[0], p[1] - 78, 24), 9, rnd=True); hook(o, p[0], p[1] - 76, 24, 15, 24, 9, 18)

@item('h-single', 'd0115', 'hooks', 'Единична кована кука с усукано тяло', 'Single forged hook with a twisted shank', wall=1600, view=(38, 12), tex=0.9, color='8017', patina=('#b9836a', .55))
def f(o):
    o.k.loft([[A(x * w, y, z0 + z * t) for x, z in ((-1, -1), (1, -1), (1, .4), (.5, 1), (-.5, 1), (-1, .4))] for y, w, t, z0 in ((112, 12, 1.6, 2), (109, 22, 1.9, 2.1), (100, 30, 2.2, 2.3), (86, 33, 2.6, 2.7), (70, 29, 3.1, 3.4), (54, 20, 4, 4.4), (42, 13, 5.2, 6), (30, 9, 7, 8))], ang=40); o._log([(0, 30, 6), (0, 112, 3)], 60, 5, False)
    o.lathe([(10.5, -3), (11.5, 1.6), (10, 2.6), (7.5, 1.2), (6, -2.5)], (0, 50, 9), (0, 0, 1), ang=50); o.lathe([(7, 0), (.1, 0)], (0, 50, 8.4), (0, 0, 1), mat='gloss', col='#1b1512', seg=18); twistbar(o, (0, 34, 8), (0, -54, 10), 15.5, 1.15)
    with o.at(ry=-90): o.rod(curl(spl([(10, -50), (11, -76), (24, -100), (48, -106), (67, -93), (78, -72)]), 7.5, 1.35, -1), 13, e='-t')

@item('h-twist', 'd0120', 'hooks', 'Усукана закачалка с три куки', 'Twisted rack with three hooks', wall=1650, view=(10, 6), tex=0.9)
def f(o):
    L = 620; o.bar((-L / 2 + 40, 0, 26), (L / 2 - 50, 0, 26), 21, twist=8); o.rod(spl([(L / 2 - 52, 0, 26), (L / 2 - 10, -4, 26), (L / 2 + 20, -26, 26), (L / 2 + 46, -46, 26)]), 20, e='-t'); o.rod([(-L / 2 + 42, 0, 26), (-L / 2, 4, 26)], 20)
    for d, t in ((-8, -26), (8, 8)): o.rod(spl([(-L / 2 + 2, 4, 26 + d * .4), (-L / 2 - 8, -24, 26 + d), (-L / 2 - 16, 0, 26 + d), (-L / 2 + t, 60, 26 + d * 2), (-L / 2 + t - 2, 100, 26 + d * 2.4)]), 11, e='-t')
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
            o.rod(curl(spl([(-64, 70), (-60, 260), (-34, 460), (-66, 640), (-104, 790), (-84, 910), (-20, 960), (44, 910), (54, 830)]), 42, 1.0, -1), 15, e='-k'); o.rod(spl([(-210, 6), (-180, 50), (-120, 80), (-30, 76), (50, 50), (96, 6)]), 15, e='f')
    for y, z in ((956, -20), (842, -100), (820, 34), (74, -62)): o.bar((-W / 2, y, z), (W / 2, y, z), 13, rnd=True)
    with o.optional(): sheetgrid(o, lambda u, v: ((v - .5) * 330 + 4 * sin(u * 9), *(lambda t: (836 - 560 * (1 - t / .45), 26 + 0 * t) if t < .45 else (836 - 420 * ((t - .5) / .5), 44) if t > .5 else (836 + 6 * sin((t - .45) / .05 * pi), 26 + 18 * (t - .45) / .05))(u)), o.k.lod(60, 24), o.k.lod(10, 4), 5, 'cloth', '#b9b3a2', exact=True)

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
