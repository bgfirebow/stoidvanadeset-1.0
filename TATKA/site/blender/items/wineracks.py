"""Wine racks. A bottle is 75 mm thick and 300 mm long; it lies along z."""
from .props import *

@item('w-fan', 'd0005', 'wine-racks', 'Настолна стойка „Ветрило“ за шест бутилки', 'Table-top fan for six bottles', view=(12, 14), opt='bottles', tex=0.1)
def f(o):
    with o.hor(5): o.hoop(112, 8); o.hoop(62, 7)
    for i in o.ring(3, 30): o.bar((60, 5, 0), (112, 5, 0), 6, rnd=True)
    with o.hor(124): o.hoop(106, 7)
    t = 21
    for i in o.ring(6, 90):
        for s in (1, -1): o.bar((62, 8, s * 5), (106, 124, s * 15), 5.5, rnd=True)
        with o.at(44, 62, 0, rz=-t):      # local y = the axis of the bottle, neck down
            for y, r in ((66, 25), (148, 42), (184, 43.5), (222, 43.5)):
                with o.at(0, y, 0, rx=90): o.hoop(r, 5.5)
            for a in (90, 210, 330): c, s_ = cos(rad(a)), sin(rad(a)); o.rod(spl([(c * 25, 66, s_ * 25), (c * 34, 106, s_ * 34), (c * 42, 148, s_ * 42), (c * 43.5, 184, s_ * 43.5), (c * 43.5, 222, s_ * 43.5)]), 5)
        a = A(44, 62, 0); u = A(sin(rad(t)), cos(rad(t)), 0); bottle(o, a + u * 318, a, label='#d8c98a')
    with o.hor(250): o.hoop(73, 5)

@item('w-arch', 'd0009', 'wine-racks', 'Арка с лозови листа и дръжка', 'Arched rack with vine leaves and a handle', view=(-28, 12), opt='bottles', tex=0.7, patina=('#5d5a50', .35))
def f(o):
    R_ = 47; rows = [(4, 92), (3, 176), (2, 260)]
    for z in (85, -85):
        k = 1 if z > 0 else -1
        with o.at(z=z):
            H = [(0, 398), (70, 384), (134, 340), (178, 268), (200, 180), (206, 90), (208, 42), (222, 14), (246, 8), (264, 24), (260, 46), (242, 50), (235, 38)]; o.rod(spl([(-x, y) for x, y in H[::-1]] + H[1:]), 15, 11, e='f')
            for n, y in rows:
                for i in range(n): o.hoop(R_, 7, at=((i - (n - 1) / 2) * 96, y, 0))
            for s in (1, -1):      # tendrils between the rings and the arch
                o.rod(spl([(s * 200, 170), (s * 178, 152), (s * 160, 164), (s * 160, 184), (s * 176, 186), (s * 178, 174)]), 6, e='-k'); o.rod(spl([(s * 172, 282), (s * 150, 240), (s * 120, 236), (s * 104, 256), (s * 116, 274), (s * 130, 264), (s * 122, 255)]), 6, e='-k'); o.rod(spl([(s * 138, 338), (s * 118, 318), (s * 112, 290), (s * 96, 306)]), 6, e='-t')
            for s, L in ((-1, 104), (1, 84)):      # big vine leaves and grapes on the left, smaller ones on the right
                o.leaf((s * 150, 224, k * 7), L, L * .88, 200 if s < 0 else -40, 5, .35); o.leaf((s * 104, 322, k * 7), L * .92, L * .8, 150 if s < 0 else 20, 5, .35)
                if s * k < 0: grapes(o, (s * 184, 196, k * 12), .72, 4, 8, -.08); grapes(o, (s * 84, 308, k * 12), .62, 4, 8)
        o.bar((-204, 44, z), (204, 44, z), 8)
    for x in (-204, -70, 70, 204): o.bar((x, 44, -85), (x, 44, 85), 9, rnd=True)
    for x in (-86, 86): o.bar((x, 388, -108), (x, 388, 108), 24, 8, n=(0, 1, 0), twist=.12); [o.lathe([(6, 0), (5, 3), (.1, 5)], (x, 392, z)) for z in (-85, 85)]
    o.rod(spl([(-86, 392, 0), (-66, 402, 0), (-56, 440, 0), (-36, 462, 0), (0, 468, 0), (36, 462, 0), (56, 440, 0), (66, 402, 0), (86, 392, 0)]), 9, 17)
    for n, y in rows:
        for i in range(1 if n > 2 else 0, n): x = (i - (n - 1) / 2) * 96; bottle(o, (x, y - 8, -150), (x, y - 8, 150))

@item('w-tower', 'd0010', 'wine-racks', 'Висока арка за десет бутилки', 'Tall arch for ten bottles', view=(-38, 10), opt='bottles', tex=0.3)
def f(o):
    W, H = 220, 960
    for z in (80, -80):
        k = 1 if z > 0 else -1
        with o.at(z=z):
            o.rod(np.r_[[[-W / 2, 40]], arc(0, H, W / 2, 180, 0, 16), [[W / 2, 40]]], 15)
            for j in range(5):
                for x in (-52, 52): o.hoop(49, 8, at=(x, 150 + j * 176, 0))
            o.rod(spl([(-100, 984), (-76, 966), (-52, 984), (-44, 1012), (-64, 1022), (-72, 1004)]), 6, e='-k'); o.rod(spl([(100, 984), (76, 966), (52, 984), (44, 1012), (64, 1022), (72, 1004)]), 6, e='-k')
            for j in range(5): x = -52 * k; o.leaf((x + 4, 158 + j * 176, k * 7), 116, 104, 100 + 24 * (-1) ** j, 5, .35); o.rod(spl([(x - 46 * k, 196 + j * 176, 0), (x - 26 * k, 216 + j * 176, 3), (x, 200 + j * 176, 5)]), 5, e='-t')
    for x in (-W / 2, W / 2):
        with o.at(x, 0, 0, ry=-90): o.rod([(-186, 3), (-164, 5), (-118, 44), (118, 44), (164, 5), (186, 3)], 8, 26, corner=20); o.bar((-80, 78, 0), (80, 78, 0), 8, 22)      # the double foot
        for j in range(6): o.bar((x, 90 + j * 176, -80), (x, 90 + j * 176, 80), 8, rnd=True)
    with o.at(0, H + W / 2 + 6, 0, ry=-90):      # one twisted bar rolled into an S joins the tops of both arches
        o.rod(spl([((x - 2109) * 1.75, (98 - y) * 1.5) for x, y in ((2076, 60), (2085, 64), (2084, 80), (2068, 85), (2057, 64), (2064, 36), (2086, 21), (2108, 32), (2128, 62), (2146, 86), (2166, 78), (2174, 52), (2164, 30), (2150, 36), (2152, 50))]), 12, 12, e='k', twist=5)
        for s in (1, -1): o.band((s * 76, 2, 0), 12, 8, 10)
    for j, x in ((0, 52), (1, -52), (2, 52), (3, -52), (4, 52)): bottle(o, (x, 142 + j * 176, -150), (x, 142 + j * 176, 150))

@item('w-wave', 'd0012', 'wine-racks', 'Кула от вълнообразни пръти', 'Tower of waving rods', '6005', view=(24, 10), opt='bottles', tex=0.3, patina=('#35605a', .5, .8))
def f(o):
    top = (1250, 1180, 1390, 1265, 1240, 1500, 1330, 1225); n = 0; T_, am, y0 = 267, 42.5, 415      # neighbours swing against each other and touch, like a net
    for z in (62, -62):
        for i in range(4):
            x = -150 + 100 * i; s = 1 if i % 2 else -1; h = top[n]; n += 1; leg = i in (0, 3); lo = y0 if leg else (262 if (i == 1) == (z > 0) else 330); y = np.arange(lo, h - 60, 16); P = np.c_[x + s * am * np.sin((y - y0) / T_ * TAU), y, np.full(len(y), z)]
            if leg: q = 1 if i else -1; x0 = P[0, 0]; P = np.r_[spl([(x0 + q * 205, 0, z * 2.5), (x0 + q * 204, 70, z * 2.48), (x0 + q * 190, 160, z * 2.3), (x0 + q * 150, 252, z * 1.95), (x0 + q * 88, 326, z * 1.5), (x0 + q * 28, 378, z * 1.12), tuple(P[0])])[:-1], P[1:]]; o.lathe([(28, 0), (28, 4), (22, 6), (9, 8), (9, 16)], (x0 + q * 205, 0, z * 2.5))
            def tail(p, v, k, c, up):      # the thin end: one last swing, then a tight curl out of the plane
                return [p + A(c * a * k, v * b * k, up * g * k) for a, b, g in ((10, 24, 0), (24, 48, 0), (26, 72, 4), (10, 90, 12), (-10, 88, 18), (-16, 70, 16), (-4, 60, 10), (6, 68, 6))]
            d = np.sign(P[-1, 0] - P[-3, 0]) or 1; E_ = tail(P[-1], 1, .72 + .1 * (n % 3), d, 1 if n % 2 else -1)
            if leg: Q = np.r_[P, E_]
            else: d = np.sign(P[0, 0] - P[2, 0]) or 1; Q = np.r_[tail(P[0], -1, .8, d, 1 if z > 0 else -1)[::-1], P, E_]
            o.rod(spl(Q, 3), 15, 15, rnd=True, e='-t' if leg else 't')
    for y in (y0 + T_ / 2, y0 + T_ * 2.5):
        for x in (-150, -50, 50, 150): o.bar((x, y, -62), (x, y, 62), 11, rnd=True)
    for x, y in ((-100, 482), (100, 749), (0, 615), (-100, 1016), (0, 882)): bottle(o, (x, y - 52, -150), (x, y - 52, 150))

@item('w-grape', 'd0013', 'wine-racks', 'Стойка с пръстени и лозови листа', 'Rack of rings with vine leaves', view=(-52, 16), opt='bottles', tex=0.3)
def f(o):
    Y = 88; C = ((-50, Y + 52), (50, Y + 52), (0, Y + 138))
    for z in (72, -72):
        k = 1 if z > 0 else -1
        for x, y in C: o.hoop(48, 5, 34, at=(x, y, z))
        for s in (1, -1): o.rod([(x, y, z) for x, y in spl([(s * 97, Y + 66), (s * 108, Y + 44), (s * 100, Y + 20), (s * 82, Y + 16)])], 5, 20, e='t'); o.rod([(x, y, z) for x, y in spl([(s * 46, Y + 150), (s * 60, Y + 128), (s * 60, Y + 106)])], 5, 20, e='t')
    for s in (1, -1):      # two twisted flat rails along the bottles: a great spiral in front, a small one at the back
        with o.at(s * 50, 0, 0, ry=-90):
            o.rod(spl([(142, 40), (150, 46), (158, 38), (150, 26), (134, 30), (128, 48), (140, 64), (162, 62), (178, 42), (170, 16), (144, 5), (114, 16), (96, 46), (84, 74), (66, Y), (40, Y + 1)]), 6, 17, e='k-'); o.bar((40, Y + 1, 0), (-70, Y + 1, 0), 6, 17, twist=2, n=(0, 0, 1)); o.rod(spl([(-70, Y + 1), (-104, Y - 2), (-128, 64), (-126, 24), (-104, 6), (-82, 18), (-84, 38), (-100, 40), (-102, 28)]), 6, 17, e='-k')
    with o.at(0, Y + 186, 0, ry=90): o.rod(spl([(-62, 20), (-54, 28), (-44, 20), (-50, 6), (-70, 3), (-90, 18), (-98, 48), (-80, 78), (-40, 92), (0, 95), (40, 92), (80, 78), (98, 48), (90, 18), (70, 3), (50, 6), (44, 20), (54, 28), (62, 20)]), 6, 26, e='s')
    for z in (72, -72): o.bar((-26, Y + 92, z), (26, Y + 92, z), 24, 5, n=(0, 1, 0))
    for x, y, z, a, L in ((-52, Y + 60, 56, 200, 104), (46, Y + 52, 54, 300, 96), (2, Y + 132, 54, 250, 100), (-50, Y + 50, -56, 120, 92), (48, Y + 60, -56, 40, 98), (0, Y + 140, -56, 90, 92), (18, Y + 196, 90, 20, 84), (-26, Y + 188, 88, 200, 66)): o.leaf((x, y, z), L, L * .86, a, 5, .35)
    for x, y in C: bottle(o, (x, y - 8, -140), (x, y - 8, 160))

@item('w-gate', 'd0017', 'wine-racks', 'Стойка с арка и гроздови листа', 'Rack with an arch and grape leaves', '6005', view=(-36, 12), opt='bottles', tex=0.6, patina=('#3f5f52', .4))
def f(o):
    R_, a = 48, 158; rows = (68, 190)
    o.rod(np.r_[spl([(-182, 20), (-176, 28), (-168, 20), (-178, 8), (-196, 10), (-200, 30), (-184, 46), (-166, 44), (-a, 66)]), arc(0, 314, a, 180, 0, 22), spl([(a, 66), (166, 44), (184, 46), (200, 30), (196, 10), (178, 8), (168, 20), (176, 28), (182, 20)])], 7, 40, e='t')
    for z in (-15, 0, 15): o.rod(np.r_[[(-a - 3.5, 70, z)], [(x, y, z) for x, y in arc(0, 314, a + 3.5, 180, 0, 22)], [(a + 3.5, 70, z)]], 5, rnd=True)      # the ribs of the rolled profile
    for y in rows:
        for z in (76, -76):
            for x in (-100, 0, 100): o.hoop(R_, 5, 34, at=(x, y, z))
        for x in (-100, 0, 100): o.bar((x, y - R_ - 3, -76), (x, y - R_ - 3, 76), 20, 5, n=(0, 1, 0)); o.leaf((x, y, -88), 104, 100, 250 + 30 * sin(x), 5, .12)      # a flat leaf closes each ring at the back
        for x in (-50, 50):
            for z in (76, -76): o.bar((x, y - 12, z), (x, y + 12, z), 5, 28)
        o.bar((-a, y + R_ + 5, 0), (a, y + R_ + 5, 0), 7, 26); [o.rod(spl([(x - 46, y + R_ + 10), (x - 14, y + R_ + 11), (x + 8, y + R_ + 20), (x + 6, y + R_ + 34), (x - 8, y + R_ + 34), (x - 8, y + R_ + 24)]), 5, 18, e='tk') for x in (-90, 10, 112)]
    for s in (1, -1):
        o.leaf((s * 54, 366, 4 * s), 148, 138, 96 - s * 20, 5, .12); o.rod(spl([(s * 156, 334), (s * 150, 300), (s * 128, 284), (s * 106, 296), (s * 110, 318), (s * 126, 314), (s * 122, 304)]), 8, e='-k'); o.rod(spl([(s * 142, 384), (s * 122, 404), (s * 100, 400), (s * 84, 384)]), 7, e='-t')
    o.bar((-22, 356, 0), (22, 356, 0), 6, rnd=True)
    for x, y in ((0, 68), (100, 68), (0, 190)): bottle(o, (x, y - 8, -145), (x, y - 8, 165))

@item('w-carriage', 'd0019', 'wine-racks', 'Каручка за една бутилка с грозде', 'Single-bottle carriage with grapes', '8017', view=(-13, 14), opt='bottles', tex=0.6, patina=('#8f8590', .4))
def f(o):
    k = .29; X = px(1400, 955, k)
    for z in (46, -46):
        with o.at(z=z):      # one long bar on each side: small curl, front wheel, over the rail, rear wheel, small curl
            o.rod(spl(X((1078, 758), (1062, 788), (1036, 788), (1018, 756), (1040, 716), (1092, 704), (1150, 722), (1182, 780), (1172, 850), (1112, 922), (1020, 950), (938, 928), (880, 858), (862, 762), (888, 664), (958, 582), (1078, 532), (1200, 534), (1300, 576), (1374, 630), (1450, 702), (1530, 780), (1616, 834), (1700, 846), (1778, 810), (1828, 732), (1834, 660), (1792, 606), (1722, 592), (1668, 614), (1650, 660), (1676, 696), (1706, 682))), 9.5, 9.5, e='k')
            o.rod(spl(X((884, 516), (1000, 522), (1130, 540), (1280, 572), (1400, 596), (1620, 614), (1842, 640))), 9, 13, e='-')
    o.rod(spl(X((910, 556), (990, 566), (1070, 590), (1140, 636), (1210, 668), (1330, 684), (1480, 692), (1620, 702), (1760, 716), (1822, 690), (1844, 644))), 10, 12)      # the bar the bottle lies on
    for x, y in ((890, 516), (912, 552), (1842, 642)): p = X((x, y))[0]; o.bar((*p, -50), (*p, 50), 12, 9)
    for x, y in ((1182, 668), (1480, 704)): p = X((x, y))[0]; o.bar((*p, -46), (*p, 46), 8, rnd=True)
    H = spl(X((1138, 524), (1104, 430), (1090, 330), (1108, 232), (1168, 134), (1270, 72), (1390, 50), (1500, 66), (1620, 118), (1710, 162), (1804, 216), (1872, 290), (1918, 372), (1912, 436), (1874, 530), (1846, 636)), 9); t = np.linspace(0, 1, len(H)); q = np.clip((t - .40) / .5, 0, 1); a = q * 2.6 * TAU; r = 4.4 * np.clip((t - .36) / .06, 0, 1); g = np.gradient(P2(H)[:, :2], axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; N_ = np.c_[-g[:, 1], g[:, 0]]
    C = P2(H)[:, :2]; fz = 46 * np.clip(1 - t / .16, 0, 1) ** 1.5; o.rod(np.c_[C + N_ * (r * np.cos(a))[:, None], r * np.sin(a) + fz], 9, 9, rnd=True); m = t > .36; o.rod(np.c_[C - N_ * (r * np.cos(a))[:, None], -r * np.sin(a)][m], 8.5, 8.5, rnd=True, e='t-')
    o.rod(np.c_[C, -fz][t < .2], 9, 9, rnd=True, e='-t')
    o.rod(spl(np.c_[X((1418, 72), (1356, 104), (1326, 156), (1322, 214), (1310, 262)), [4, 14, 30, 42, 48]]), 9, 6, e='ft'); o.rod(spl(np.c_[X((1340, 84), (1304, 130), (1286, 190), (1276, 232)), [0, -12, -24, -30]]), 7, e='-t')
    for x, y, L, a, z in ((1216, 322, 66, 205, 52), (1398, 300, 66, 335, 50), (1196, 208, 46, 140, -30), (1246, 190, 40, 80, -32), (1430, 226, 44, 30, 42)): o.leaf((*X((x, y))[0], z), L, L * .96, a, 5, .4)
    grapes(o, (*X((1356, 392))[0], 54), 1, 6, 4.9, -.35)
    (x0, y0), (x1, y1) = X((1826, 592), (760, 322)); bottle(o, (x0, y0, 0), (x1, y1, 0), col='#3b3413', cork=True)

@item('w-duo', 'd0024', 'wine-racks', 'Бяла стойка от преплетени дъги', 'White rack of interlaced arcs', '9010', view=(-34, 12), opt='bottles', tex=0.3, patina=('#cfc4ab', .35))
def f(o):
    for z in (80, -80):
        with o.at(z=z):
            for _ in o.both():
                o.rod(np.r_[arc(54, 142, 50, 232, -28, 26), spl([(94, 108), (80, 84), (76, 56), (86, 26), (110, 9), (136, 18), (144, 42), (130, 58), (112, 52), (113, 38)])[1:]], 7, 9, e='-k')      # a ring for one bottle that runs on into the outer foot
                o.rod(spl([(92, 112), (66, 94), (36, 88), (14, 70), (8, 42), (22, 16), (48, 8), (68, 22), (66, 44), (48, 50), (42, 38)]), 7, 9, e='-k')
                o.rod(spl([(0, 288), (30, 280), (50, 250), (54, 216), (60, 196), (76, 188), (92, 198), (92, 216), (78, 220), (75, 210)]), 7, 9, e='-k'); o.band((3, 142, 0), 5, 6, 6)
    for x, y in ((-58, 92), (58, 92), (-79, 62), (79, 62), (-56, 196), (56, 196)): o.bar((x, y, -80), (x, y, 80), 7, rnd=True)
    bottle(o, (54, 134, 150), (54, 134, -150), '#1a1216', '#2a1533'); bottle(o, (0, 234, 150), (0, 234, -150), '#1a1216', '#3a2422')

@item('w-tri', 'd0026', 'wine-racks', 'Триъгълна стойка с примки', 'Triangular rack with loops', '7016', view=(-32, 10), opt='bottles', tex=0.6, patina=('#8a7466', .55, .7))
def f(o):
    for z in (68, -68):
        with o.at(z=z):
            for _ in o.both(): o.rod(curl(spl([(0, 402), (22, 384), (26, 356), (8, 312), (34, 250), (76, 160), (114, 74), (116, 40), (96, 20)]), 21, .95, -1), 13, 8, e='-t')
            for x, y in ((-50, 78), (50, 78), (0, 164)): o.hoop(48, 8, 8, at=(x, y, 0))
    for x, y in ((0, 306), (-108, 52), (108, 52)): o.bar((x, y, -68), (x, y, 68), 14, 7, n=(0, 1, 0) if x == 0 else (1, .3, 0))
    for x, y in ((-50, 78), (50, 78), (0, 164)): bottle(o, (x, y - 8, -140), (x, y - 8, 160), '#15161a', '#3b2030')

@item('w-pyramid', 'd0028', 'wine-racks', 'Пирамида за десет бутилки', 'Pyramid for ten bottles', view=(14, 8), opt='bottles')
def f(o):
    C = [((i - (n - 1) / 2) * 96, 74 + j * 83) for j, n in enumerate((4, 3, 2, 1)) for i in range(n)]
    for z in (75, -75):
        with o.at(z=z):
            for x, y in C: o.hoop(47, 7, at=(x, y, 0))
            for _ in o.both(): o.rod(curl(spl([(4, 398), (44, 372), (84, 300), (140, 198), (196, 98), (212, 40), (238, 14)]), 24, .95, 1), 11, 11, e='-s', twist=1)
    for x, y in ((-200, 92), (200, 92), (-110, 250), (110, 250), (0, 396)): o.bar((x, y, -75), (x, y, 75), 10)
    for x in (-144, -48, 48, 144): o.bar((x, 27, -75), (x, 27, 75), 7, rnd=True)
    with o.at(0, 420, 0): o.rod(oval(17, 26, 24), 10)
    for i in (0, 2, 4, 6, 8): bottle(o, (C[i][0], C[i][1] - 8, -140), (C[i][0], C[i][1] - 8, 160))

# ---- the rest of the catalogue -----------------------------------------------------------------------------------------------------
WINES = (('#17251b', '#6d1420', '#e8dfc8'), ('#1a1216', '#2a1533', '#d9c48f'), ('#6f7a2a', '#c9a44a', '#f1ead6'), ('#15161a', '#111111', '#f3efe6'), ('#17251b', '#8c1d1d', '#c9b27c'))
def plain(o, at, to, i=0, r=1):
    """A bottle with fewer faces, for the shelves that hold dozens (optional part)."""
    a, b = A(*at), A(*to); u = b - a; u /= np.linalg.norm(u); col, cap, label = WINES[i % len(WINES)]
    if o.rich: return wine(o, at, to, i)
    with o.optional():
        o.k.raw = True; n = o.k.lod(22, 9, 22); o.lathe([(.1, 8), (30, 0), (37, 5), (37, 185), (31.5, 206), (18, 229), (14.4, 250), (14.2, 290)], a, u, 'gloss', col, n, 50); o.lathe([(15.2, 246), (15.4, 280), (16.8, 285), (16.4, 298), (.1, 300)], a, u, 'gloss', cap, n - 2, 50); o.lathe([(37.7, 58), (37.7, 148)], a, u, 'cloth', label, n, 50); o.k.raw = False
def ringat(o, x, y, z, r=47, w=7, d=None):
    """A ring for a bottle; racks hold dozens of them, so it is made of few faces."""
    n = 10 if o.phone and o.k.thrift else o.k.lod(26, 12, 36); q = np.c_[oval(r, n=n)[:-1] + A(x, y), np.full(n, float(z))]
    if d: return o.rod(np.r_[q, q[:1]], w, d)
    o.k.sweep(q, o.k.circ(w / 2, 3 if o.phone and o.k.thrift else o.k.lod(7, 4, 8)), (0, 0, 1), closed=True); o._log(np.r_[q, q[:1]], w, w, True, ends=(0, 0))
def coil(o, a, b, r0, r1, turns, w=6, h0=0):
    """An open spiral of wire around the line a – b: it holds a bottle."""
    a, b = A(*a), A(*b); u = (b - a) / np.linalg.norm(b - a); v = np.cross(u, A(0, 0, 1) if abs(u[2]) < .9 else A(1, 0, 0)); v /= np.linalg.norm(v); q = np.cross(u, v); t = np.linspace(0, 1, int(turns * o.k.lod(18, 10, 22)) + 1); h = h0 + t * turns * TAU; r = r0 + (r1 - r0) * t
    o.rod(a + np.outer(t, b - a) + r[:, None] * (np.outer(np.cos(h), v) + np.outer(np.sin(h), q)), w, e='t')
def twine(o, P, w=4, turns=5, r=9):
    """A thin tendril curling around the line P (2D points)."""
    Q = res(spl(P), o.k.lod(turns * 9, turns * 5)); t = np.linspace(0, 1, len(Q)); N = norms(Q); h = t * turns * TAU; o.rod(np.c_[Q + N * (np.sin(h) * r * (1 - .4 * t))[:, None], np.cos(h) * r * .8 + 6], w, e='-t')

def barwall(o, W, xs, ys, H, D=280):
    for x in xs:
        for z in (D / 2 + 6, -D / 2 - 6): o.bar((x, 0, z), (x, H, z), 60, 12)
        for y in (H - 6, 8): o.bar((x, y, -D / 2), (x, y, D / 2), 60, 12, n=(0, 1, 0))
        for y in ys: o.bar((x, y - 51, -D / 2), (x, y - 51, D / 2), 40, 10, n=(0, 1, 0))
    for y in ys:
        o.planks(W, D, y, 45, 1, col='#8a6f4d'); q = curls([(-W / 2 + 42, y + 225), (W / 2 - 42, y + 225)], (24, .95, 1), (24, .95, -1)); o.rod(np.c_[q, np.full(len(q), D / 2 + 20)], 12, e='s')
@item('w-bar', 'd0001', 'wine-racks', 'Висок рафт за бар с четири дървени плота', 'Tall bar shelving with four wooden boards', view=(16, -2), opt='bottles', tex=0.3)
def f(o):
    ys = (520, 960, 1400, 1840); barwall(o, 860, (-250, 250), ys, 2260)
    if o.rich:      # row by row as in the photo: water below, coloured labels, wine on top
        for j, y in enumerate(ys):
            for i in range(10):
                if (i * 3 + j) % 11 == 7: continue
                x = -385 + 85 * i; z = -30 + 34 * ((i * 5 + j) % 4); at, to = (x, y, z), (x, y + 300, z)
                if j == 0: bottle(o, at, to, ('#1c7a45', '#8fb6bd', '#2a8a52', '#7fa8b8')[i % 4], ('#d9d9d4', '#2f5f9a')[i % 2], ('#e9f0ee', '#4f8fc0', '#e8e0c8')[i % 3], 'hock')
                elif j == 1: bottle(o, at, to, '#15180e' if i % 3 else '#241309', ('#1d1d22', '#8c1d1d', '#c9a65a')[i % 3], ('#f0ead8', '#c2305a', '#e0b030', '#efe8dc')[i % 4], ('bordeaux', 'burgundy')[i % 2])
                else: wine(o, at, to, i * 3 + j * 2)
        return
    for j, y in enumerate(ys):
        for i in range(7): x = -370 + 122 * i + (9 if j % 2 else 0); plain(o, (x, y, -20 + 45 * ((i * 3 + j) % 3)), (x, y + 300, -20 + 45 * ((i * 3 + j) % 3)), i // 2 + j)
@item('w-bar2', 'd0002', 'wine-racks', 'Широк рафт за бар с рамки и предпазни пръти', 'Wide bar shelving with frames and guard rails', view=(-24, 2), opt='bottles', tex=0.3)
def f(o):
    ys = (560, 980, 1400, 1820); barwall(o, 2100, (-930, -310, 310, 930), ys, 2240, 300)
    if o.rich:
        for j, y in enumerate(ys):
            for i in range(20):
                o.many = True; x = -985 + 103.5 * i; z = -36 + 36 * ((i * 5 + j) % 3)
                if min(abs(x - q) for q in (-930, -310, 310, 930)) < 24: x += 30
                if j == 3 and i in (8, 10, 12, 14, 16) or j == 2 and i in (13, 15, 17):
                    with o.optional(): bucket(o, (x, y, 10), 62, 128, '#b4b9bc', False); flowers(o, (x, y + 104, 10), 165, 84, 8, ('#c2375a', '#d8688a', '#a82848'), 21, seed=i); bush(o, (x, y + 118, 10), 64, 70, 46, i, '#4f7a3a', 34)
                elif j == 3 and i in (9, 11, 13, 15, 17) or j == 2 and i in (12, 14, 16): continue
                elif j == 3 and i > 17:
                    with o.optional(): vase(o, (x, y, 0), 210, 56, ('#c98a2e', '#7d8a34')[i % 2], 'jar', 'bottle'); hoopring(o, [(38, 208), (42, 210), (42, 226), (38, 228)], (x, y, 0), mat='metal', col='#c9b48a')
                elif j == 0 and i % 4 == 1: bottle(o, (x, y, z), (x, y + 300, z), '#a8772e', '#c9a65a', '#efe6cd', 'hock')
                elif j == 1 and i in (8, 9, 10): bottle(o, (x, y, z), (x, y + 300, z), '#c98f7a', '#e2d8c8', '#f4efe4', 'burgundy')
                else: wine(o, (x, y, z), (x, y + 300, z), i * 3 + j)
        return
    for j, y in enumerate(ys):
        for i in range(12):
            x = -960 + 174 * i
            if j > 1 and i in ((1, 6, 8, 10) if j == 3 else (7, 9, 11)):
                with o.optional(): o.lathe([(48, 0), (52, 4), (70, 140), (74, 144), (70, 148), (64, 130), (.1, 128)], (x, y, 20), mat='metal', col='#b9bdc0', seg=o.k.lod(26, 12)); tuft(o, (x, y + 130, 20), 130, None, o.k.lod(16, 8), '#5d8a45', i); [o.ball((x + 46 * cos(a + i), y + 232 + 18 * sin(a * 3), 20 + 46 * sin(a + i)), 26, 20, 'cloth', '#d8688a') for a in np.arange(0, TAU, TAU / o.k.lod(5, 4))]
            else: plain(o, (x, y, 30 * ((i + j) % 3) - 20), (x, y + 300, 30 * ((i + j) % 3) - 20), i // 3 + j)

@item('w-climb', 'd0003', 'wine-racks', 'Висока лоза за стена с място за бутилка', 'Tall climbing vine with a place for a bottle', '8017', wall=1300, view=(-10, 2), opt='bottles', tex=0.8, patina=('#7a6252', 0.4))
def f(o):
    X = px(430, 470, 1.9); V = lambda P, w, e='-t', z=0: o.rod(np.c_[spl(X(*P)), np.linspace(z, z + 14, len(spl(X(*P))))], w, e=e)
    V(((400, 78), (385, 118), (362, 150), (350, 190), (356, 235), (378, 268), (430, 250), (463, 252), (462, 275), (425, 286), (388, 280), (370, 312), (366, 360), (382, 402), (422, 440), (465, 470), (486, 508), (470, 545), (430, 562), (395, 557), (388, 540), (420, 535), (460, 560), (485, 600), (493, 650), (470, 710), (430, 778), (408, 815), (404, 850)), 15)
    V(((372, 135), (360, 165), (372, 200), (358, 228), (388, 268), (384, 300), (392, 340), (386, 372), (404, 400), (400, 440), (410, 500), (410, 555), (422, 600), (430, 640), (424, 690), (418, 722), (430, 748), (424, 790), (436, 818), (430, 850)), 11, z=-14)
    o.rod(spl(X((402, 846), (420, 880), (460, 893), (498, 872), (510, 838), (490, 812), (460, 808), (445, 828), (450, 848), (468, 853), (481, 842), (478, 830), (468, 832)), 6), 14, e='-k')
    for P in (((372, 148), (376, 185), (400, 198)), ((400, 105), (420, 125), (436, 132)), ((440, 250), (472, 238), (478, 212)), ((440, 285), (475, 292), (486, 308)), ((372, 262), (366, 280), (357, 290)), ((372, 330), (420, 385), (450, 382)), ((390, 395), (430, 418), (456, 420)), ((400, 440), (385, 455), (377, 455)), ((406, 480), (392, 498), (384, 497)), ((462, 468), (468, 490), (461, 505)), ((474, 540), (482, 562), (499, 572)), ((478, 588), (470, 608), (459, 614)), ((482, 675), (484, 715), (500, 732)), ((440, 740), (415, 745), (402, 764)), ((372, 128), (352, 118), (347, 100))): V(P, 6)
    for x, y, s_, a in ((347, 97, 74, 150), (441, 133, 74, -60), (410, 198, 112, -30), (476, 206, 56, 80), (355, 293, 72, 220), (487, 312, 58, -70), (452, 378, 74, 10), (459, 421, 58, 20), (377, 453, 58, 200), (384, 497, 74, 230), (461, 505, 58, 250), (499, 572, 56, -20), (459, 614, 56, 230), (427, 665, 104, 250), (503, 735, 106, -50), (401, 766, 72, 200), (402, 850, 66, 170)): o.leaf((*X((x, y))[0], 16), s_, s_ * .92, a, 5, .35)
    for x, y in ((400, 78), (428, 440), (432, 866)): o.rose((*X((x, y))[0], 14), 48 if y != 440 else 40, 10); o.rose((*X((x, y))[0], 22), 28, 7)
    for x, y, s_ in ((413, 296, 1.25), (427, 452, 1), (404, 576, 1.2), (450, 768, .9)): grapes(o, (*X((x, y))[0], 24), s_, 5, 8)
    for P in (((424, 95), (446, 88), (467, 78)), ((393, 726), (430, 700), (475, 690)), ((455, 742), (468, 775), (480, 800))): twine(o, X(*P), 5, 3, 6)
    a, b = X((500, 322), (362, 392)); a, b = A(*a, 62), A(*b, 62); coil(o, a + (b - a) * .56, a + (b - a) * .74, 43, 34, 1.4, 7); c = a + (b - a) * .25
    o.rod(spl([X((388, 340))[0].tolist() + [0], (c[0] - 60, c[1] - 78, 30), (c[0], c[1] - 46, 66), (c[0] + 24, c[1] + 10, 106)]), 8, e='-k'); bottle(o, a, b, '#a9a13a', '#1d2a6b', '#efe6cd')

def vinedoor(o, W, H):
    """A door filled with a climbing vine; its lower left corner at 0, 0."""
    sx, sy = W / 200, H / 655; Q = lambda *P: [((x - 590) * sx, (692 - y) * sy) for x, y in P]
    with o.at(W / 2, H / 2): frame(o, W, H, 20, 16)
    o.rod(spl(Q((672, 600), (686, 552), (726, 556), (764, 612), (762, 652), (728, 676), (694, 656), (672, 600), (640, 490), (600, 425), (604, 360), (650, 300), (704, 232), (752, 180), (774, 128), (758, 74), (708, 50), (654, 70), (624, 132), (640, 200), (672, 252), (692, 292), (666, 350), (650, 412), (668, 474), (704, 540))), 18, e='t'); o.rod(spl(Q((600, 306), (650, 300), (700, 296), (752, 262), (776, 212), (752, 180))), 10)
    for x, y, s_, a in ((610, 72, 74, 130), (712, 92, 116, 60), (728, 144, 112, -40), (640, 172, 108, 200), (677, 196, 64, 280), (727, 216, 76, 20), (612, 252, 80, 200), (652, 268, 74, 80), (708, 288, 74, 330), (620, 328, 72, 160), (690, 345, 118, 20), (730, 332, 72, 60), (632, 452, 96, 220), (738, 434, 84, 20), (746, 508, 116, 320), (653, 534, 72, 250), (645, 598, 116, 220), (728, 624, 84, 330)): o.leaf((*Q((x, y))[0], 14), s_ * 1.3, s_ * 1.24, a, 5, .4)
    for x, y in ((680, 104), (628, 360), (712, 378), (602, 514)): grapes(o, (*Q((x, y))[0], 20), 1, 5, 8)
    twine(o, Q((690, 562), (694, 590), (698, 622)), 5, 6, 11)
@item('w-cabinet', 'd0006', 'wine-racks', 'Винарна с две врати от ковани лози', 'Wine cabinet with two doors of forged vines', '8017', view=(-14, 6), opt='bottles', tex=1, patina=('#b98a80', 0.55))
def f(o):
    W, H, D, y0 = 920, 1170, 330, 280; o.k.big = 999; o.k.thrift = True
    with o.at(0, y0, 0):
        for x in (-W / 2, W / 2):
            for z in (-D / 2, D / 2): o.bar((x, 0, z), (x, H, z), 20)
        for y in (10, H - 10):
            for z in (-D / 2, D / 2): o.bar((-W / 2, y, z), (W / 2, y, z), 20)
            for x in (-W / 2, W / 2): o.bar((x, y, -D / 2), (x, y, D / 2), 20)
        o.bar((0, 0, -D / 2), (0, H, -D / 2), 14); m = o.k.lod(9, 6)
        for x in (-W / 2, W / 2):      # expanded metal on the sides, the floor and the roof
            for i in range(m - 1): y0_, y1_ = 10 + (H - 20) * (i + .3) / m, 10 + (H - 20) * (i + 1.7) / m; o.bar((x, y0_, -D / 2), (x, y1_, D / 2), 4); o.bar((x, y1_, -D / 2), (x, y0_, D / 2), 4)
        for y in (10, H - 10):
            for i in range(m): x0, x1 = -W / 2 + W * i / m, -W / 2 + W * (i + 1) / m; o.bar((x0, y, -D / 2), (x1, y, D / 2), 4); o.bar((x1, y, -D / 2), (x0, y, D / 2), 4)
        nx, ny = 9, 11; p, q = (W - 24) / nx, (H - 40) / ny
        for j in range(ny):
            for i in range(nx): ringat(o, -W / 2 + 12 + p * (i + .5), 20 + q * (j + .5), D / 2 - 50, 47, 6)
        for z in (-D / 2,):
            for i in range(-ny, nx, 2 if o.phone else 1):      # crossing bars behind the rings
                t0, t1 = max(0, -i), min(ny, nx - i)
                if t1 > t0: X_ = lambda t: -W / 2 + 12 + p * (i + t); o.bar((X_(t0), 20 + q * t0, z), (X_(t1), 20 + q * t1, z), 5); o.bar((-X_(t0), 20 + q * t0, z), (-X_(t1), 20 + q * t1, z), 5)
        with o.at(-W / 2, 0, D / 2 + 14): vinedoor(o, W / 2, H)
        with o.at(W / 2, 0, D / 2 + 14, ry=-72): vinedoor(o, W / 2, H); o.box((W / 2 - 46, 520, 6), (W / 2 + 6, 620, 18)); o.lathe([(9, 0), (9, 6), (4, 8), (4, 22), (14, 30), (.1, 36)], (W / 2 - 20, 590, 18), (0, 0, 1))
        for i, j in ((5, 2), (6, 2), (7, 4), (5, 6), (6, 8), (8, 9), (7, 0), (8, 5)): x, y = -W / 2 + 12 + p * (i + .5), 20 + q * (j + .5) - 8; plain(o, (x, y, -150), (x, y, 150), i + j)
        for y in (120, H / 2, H - 120): [o.lathe([(6, -26), (12, -22), (12, 22), (6, 26)], (s * W / 2, y, D / 2 + 14)) for s in (1, -1)]
    X = lambda *P: [(x * 1.86, y0 + y * 1.86) for x, y in P]
    for z in (-D / 2, D / 2):
        with o.at(z=z):
            for _ in o.both(): o.rod(curl(spl(X((0, 0), (52, -14), (84, -52), (102, -104), (134, -138), (172, -140), (200, -108), (190, -74))), 46, 1, 1), 15, e='-k'); o.rod(curls(spl(X((112, -66), (142, -72), (172, -66), (184, -34), (206, -14))), (28, 1.05, 1), (30, 1.05, -1)), 12, e='s'); o.rod(spl(X((165, 2), (176, -30), (190, -60))), 12)
    for x, y in ((0, 0), (172, -140), (-172, -140)): p_ = X((x, y))[0]; o.bar((*p_, -D / 2), (*p_, D / 2), 12)

def pear(o, H, a, b, r0, r1, w=12, top=None):
    """One side of a pear-shaped frame, half of it: a = half-width at the neck, b = at the belly; the ends rolled, the upper one outwards, the lower one inwards."""
    o.rod(curls(spl([(top or a + r0 * 1.5, H - 6), (a + r0 * .35, H - r0 * .8), (a, H - r0 * 2.6), (a + (b - a) * .28, H * .52), (a + (b - a) * .78, H * .31), (b, H * .16), (b - (b - a) * .12, r1 * .35), (b - r1 * 1.1, 6)]), (r0, 1.25, -1), (r1, 1.25, -1)), w, e='k')
@item('w-table', 'd0007', 'wine-racks', 'Масичка за вино със стъклен плот', 'Wine table with a glass top', view=(-30, 14), opt='bottles', tex=0.4, patina=('#8a7a68', 0.3))
def f(o):
    H = 770; o.top((680, 460, 8), H + 10, 10)
    if o.rich:      # the wide bevel of the glass, rubber pads under it, what stands on it
        with o.hor(H + 10): o.k.curve(np.c_[rect(634, 414, 5), np.zeros(len(rect(634, 414, 5)))], 1.2, .5, mat='edge', corner=30)
        for x in (150, -150):
            for z in (150, -150): o.lathe([(11, -4), (11, 0)], (x, H, z), mat='gloss', col='#1b1b1b')
        with o.optional(): bowl(o, (200, H + 10, 20), 92, 58, '#4a2f1c'); heap(o, (200, H + 48, 20), 80, 8, 29, ('#c9782a', '#b5301f', '#d8a02c')); wineglass(o, (-20, H + 10, 60), 195, 36, wine='#c9a23a'); wineglass(o, (60, H + 10, -70), 195, 36, wine='#c9a23a')
        bottle(o, (-170, H + 10, -20), (-170, H + 310, -20), '#7d6a1e', '#d8c68a', '#efe8d4', 'hock')
    for z in (150, -150):
        with o.at(z=z):
            for _ in o.both(): pear(o, H, 110, 285, 34, 66, 15)
            for j, y in enumerate((150, 262, 374, 486)):
                b = (268, 222, 160, 118)[j]; x = np.linspace(-b, b, o.k.lod(40, 20)); n = (4, 4, 3, 2)[j]; o.rod(np.c_[x, y + 20 - 34 * np.abs(np.cos((x / b) * pi * n / 2)) ** .8], 7)
    for x, y in ((214, 78), (-214, 78), (161, H - 40), (-161, H - 40)): o.bar((x, y, -150), (x, y, 150), 12, rnd=True)
    for i, (x, y) in enumerate(((-100, 180), (34, 180), (110, 292), (0, 292), (-104, 292), (52, 404), (-56, 404), (0, 516))): plain(o, (x, y, -150), (x, y, 150), i)

@item('w-dome', 'd0008', 'wine-racks', 'Купол със седем пръстена и дръжка', 'Dome of seven rings with a handle', view=(-34, 12), opt='bottles', tex=0.8, patina=('#bdb8ae', 0.42))
def f(o):
    C = [(x, y) for y in (104, 204) for x in (-100, 0, 100)] + [(0, 304)]
    for z in (76, -76):
        with o.at(z=z):
            for x, y in C: ringat(o, x, y, 0, 49, 8)
            for _ in o.both(): o.rod(spl([(146, 226), (138, 282), (104, 326), (56, 352), (0, 358)]), 9); o.rod(curl(spl([(58, 322), (92, 300), (108, 262)]), 18, .9, -1), 7, e='-s')
            o.rod(curls(spl([(-196, 46), (-150, 56), (-60, 48), (60, 48), (150, 56), (196, 46)]), (24, 1.05, 1), (24, 1.05, -1)), 13, e='k')
    for x, y in ((-150, 104), (150, 104), (-150, 204), (150, 204), (0, 358), (-50, 52), (50, 52)): o.bar((x, y, -76), (x, y, 76), 9, rnd=True)
    with o.at(0, 356, 0): o.rod(curls(spl([(-62, 14), (-86, 46), (-70, 88), (0, 104), (70, 88), (86, 46), (62, 14)]), (14, 1, 1), (14, 1, -1)), 8, 26, e='s')
    for x, y, a, s_ in ((-52, 336, 200, 100), (30, 352, 20, 84), (70, 330, -40, 66), (-112, 116, 240, 96)): o.leaf((x, y, 88), s_, s_ * .9, a, 5, .4)
    grapes(o, (-66, 246, 92), 1, 4, 9); [bottle(o, (x, y - 8, -150), (x, y - 8, 150), **(dict(col=('#3a2009', '#2b2a0c', '#3a2009')[i], label='#efe8d6', kind='burgundy' if i else 'bordeaux', cork=True))) for i, (x, y) in enumerate((C[1], C[2], C[6]))]

@item('w-cart', 'd0011', 'wine-racks', 'Винена количка с дървен плот и колела', 'Wine cart with a wooden top and wheels', '8017', view=(-24, 12), opt='bottles', tex=0.5, patina=('#a08a7c', 0.42, 0.7))
def f(o):
    X = px(413, 798, 2.07); W, D, y1, y2 = 950, 440, 326, 850; o.k.thrift = True; o.planks(W + 60, D + 50, 900, 34, 5, col='#6d5136')
    for z in (D / 2, -D / 2):
        with o.at(z=z):
            for x in (-W / 2, W / 2): o.bar((x, y1 - 14, 0), (x, 866, 0), 26)
            for y in (y1, y2): o.bar((-W / 2, y, 0), (W / 2, y, 0), 26, 18)
            for i in range(6):      # the scalloped rail that holds the necks
                x = -W / 2 + 40 + 158 * i
                if i < 5: o.rod(curls(np.r_[[(x + 14, 800)], arc(x + 79, 742, 48, 200, 340, 10), [(x + 144, 800)]], (14, .9, -1), (14, .9, 1)), 7, e='s')
            for x in (-310, -160, 0, 150, 300): o.bar((x, y1, 0), (x, 694, 0), 8, rnd=True)
            with o.at(*X((328, 655))[0], 24 if z > 0 else -24):      # the wheel, scrolls between its crossed spokes
                o.hoop(296, 16, 24); o.lathe([(22, -18), (26, -12), (26, 12), (22, 18)], axis=(0, 0, 1)); [o.bar((20, 0, 0), (290, 0, 0), 14, 18) for _ in o.spin(6, 24)]
                for _ in o.spin(6, 54):
                    for _ in o.both('y'): o.rod(curls(spl([(276, 26), (216, 50), (170, 40), (96, 22)]), (16, 1, -1), (15, 1, 1)), 7, e='s')
            o.rod(curl(spl(X((592, 640), (622, 590), (650, 540), (640, 490), (612, 450), (626, 405), (672, 372), (684, 326), (700, 296), (740, 280))), 62, 1.3, -1), 17, e='-k')
            o.rod(curl(spl(X((592, 640), (620, 690), (636, 735), (610, 775), (576, 778))), 50, 1.3, -1), 17, e='-k')
            for x in (-250, 0, 250): o.rod(curls(spl([(x - 90, y1 + 22), (x - 40, y1 + 60), (x + 40, y1 + 60), (x + 90, y1 + 22)]), (20, 1.1, 1), (20, 1.1, -1)), 7, e='s')
    o.bar((X((328, 655))[0][0], X((328, 655))[0][1], -D / 2 - 30), (X((328, 655))[0][0], X((328, 655))[0][1], D / 2 + 30), 18, rnd=True)
    for x in (-W / 2, W / 2):
        for y in (y1, y2): o.bar((x, y, -D / 2), (x, y, D / 2), 24, 18)
        with o.at(x, 0, 0, ry=90):
            for _ in o.both(): o.rod(curls(spl([(190, 806), (120, 790), (60, 760), (20, 806)]), (22, 1, -1), (18, 1, -1)), 8, e='s'); o.rod(curls(spl([(190, 350), (130, 392), (70, 386), (16, 350)]), (22, 1, 1), (18, 1, 1)), 8, e='s')
    for i in range(9): x = -W / 2 + 40 + i * (W - 80) / 8; o.bar((x, y1 + 6, -D / 2), (x, y1 + 6, D / 2), 10, 6, n=(0, 1, 0))
    for p in ((741, 330), (582, 740)): q = X(p)[0]; o.bar((*q, -D / 2), (*q, D / 2), 14, rnd=True)
    with o.at(W / 2 + 60, 640, 0):      # the basket for three upright bottles at the end
        for y in (0, 90, 170): o.rod([(-46, y, -170), (46, y, -170), (46, y, 170), (-46, y, 170), (-46, y, -170)], 8, n=(0, 1, 0))
        for z in (-170, -57, 57, 170): o.bar((46, 0, z), (46, 170, z), 7); o.bar((-46, 0, z), (46, 0, z), 7)
        [plain(o, (0, 6, z), (0, 306, z), i) for i, z in enumerate((-112, 0, 112))]
    for i in range(5): plain(o, (-W / 2 + 119 + 158 * i, 742, -130), (-W / 2 + 119 + 158 * i, 742, 190), i)
    for i, x in enumerate((60, 200)): plain(o, (x, y1 + 50, -110), (x, y1 + 50, 190), i)
    if o.rich:      # ivy and grass in a glazed pot, two glasses with blue stems, nails in the boards
        with o.optional(): vase(o, (-330, 900, 20), 130, 92, '#77803a', 'flute'); ivy(o, (-330, 1026, 20), 250, 300, 12, 5, '#3f6b2c', 50, (10, 200), up=.35); ivy(o, (-250, 1010, 110), 150, 420, 4, 9, '#456f30', 46, (40, 110), up=.3); bush(o, (-330, 1010, 20), 170, 200, 150, 2, '#44702f', 52, 'ivy', .95); grass(o, (-330, 1020, 20), 420, 30, 60, 2, '#6d8f4a', 6); wineglass(o, (70, 900, 70), 215, 38, '#3a62b8', '#7f9fd8'); wineglass(o, (180, 900, -30), 215, 38, '#3a62b8', '#7f9fd8')
        for x in (-W / 2 - 8, W / 2 + 8):
            for i in range(5): [o.lathe([(3.5, 0), (3, 1), (.1, 1.4)], (x, 900, -D / 2 - 25 + (D + 50) * (i + e) / 5), mat='metal', col='#4a443c') for e in (.25, .75)]
        return
    with o.optional(): o.lathe([(46, 0), (62, 10), (88, 90), (92, 130), (84, 128), (80, 96), (.1, 94)], (-330, 900, 0), mat='gloss', col='#7d8a34', seg=o.k.lod(30, 14)); tuft(o, (-330, 1000, 0), 230, None, o.k.lod(60, 16), '#4c7a3a', 2)

@item('w-stake', 'd0014', 'wine-racks', 'Спирала за бутилка със стяга за парапет', 'Bottle spiral with a clamp for a railing', hang=900, view=(-24, 6), opt='bottles', tex=0.6)
def f(o):
    y = 560; coil(o, (0, y + 8, 0), (0, y + 170, 0), 44, 44, 3.2, 8); o.rod(spl([(44, y + 170, 0), (62, y + 210, 10), (56, y + 252, 20)]), 7, e='-t'); o.leafat((56, y + 238, 20), 70, 64, 30)
    for a in (0, 120, 240): o.rod(spl([(0, y - 12, 0), (30 * cos(rad(a)), y - 8, 30 * sin(rad(a))), (44 * cos(rad(a)), y + 10, 44 * sin(rad(a)))]), 7)
    o.bar((0, 74, 0), (0, y - 6, 0), 13, rnd=True); o.lathe([(16, 0), (16, 8), (8, 14)], (0, 72, 0))
    o.rod(spl([(78, 70), (20, 70), (-34, 68), (-66, 44), (-68, 0), (-44, -26), (-10, -22)]), 8, 40); o.lathe([(7, -40), (7, 18)], (-10, 0, 0), seg=o.k.lod(18, 8)); o.lathe([(16, 0), (16, 5), (4, 8)], (-10, 18, 0)); o.bar((-32, -40, 0), (12, -40, 0), 8, rnd=True)
    bottle(o, (0, y, 0), (0, y + 300, 0), '#1f4a2a', '#d8d4c8', '#1f4a2a')
    with o.at(56, y + 150, 34), o.optional(): o.lathe([(.1, -52), (6, -44), (24, -14), (26, 6), (14, 26), (5, 32), (.1, 40)], mat='bottle', col='#b52848', seg=o.k.lod(24, 10))

@item('w-braid', 'd0015', 'wine-racks', 'Стойка от усукано желязо за осемнадесет бутилки', 'Twisted-iron rack for eighteen bottles', view=(-32, 14), opt='bottles', tex=0.8, patina=('#c4b8a8', 0.42))
def f(o):
    W, H, D = 330, 760, 210; t = lambda a, b, n: o.bar(a, b, 13, twist=n)
    for x in (-W / 2, W / 2):
        with o.at(x, 0, 0, ry=90):
            for s in (1, -1): o.rod(spl([(s * (D / 2 + 34), 0), (s * (D / 2 + 26), 34), (s * D / 2, 90), (s * D / 2, 150)]), 13, 13); t((s * D / 2, 146, 0), (s * D / 2, H, 0), 7)
            o.rod(arc(0, H, D / 2, 0, 180, 18), 13, 13, twist=4)
            t((-D / 2, H, 0), (D / 2, H, 0), 3); o.bar((-D / 2, 104, 0), (D / 2, 104, 0), 10)
    for z in (-D / 2, D / 2):
        t((-W / 2, H, z), (W / 2, H, z), 4); o.bar((-W / 2, 104, z), (W / 2, 104, z), 10)
        for j in range(6):
            for i in range(3): ringat(o, -106 + 106 * i, 160 + 108 * j, z, 52, 8)
    for x in (-53, 53):
        for y in (214, 430, 646): o.bar((x, y, -D / 2), (x, y, D / 2), 7, rnd=True)
    with o.at(-W / 2 - 8, 0, 0, ry=-90):
        for y, x, a, s_ in ((650, 40, 60, 92), (560, -50, 200, 88), (450, 30, 320, 92), (350, -40, 170, 84), (240, 40, 20, 88), (170, -40, 250, 80)): o.leaf((x, y, 8), s_, s_ * .9, a, 5, .4)
        if o.rich: [o.leaf((x, y, 6), s_, s_ * .9, a, 5, .4) for y, x, a, s_ in ((700, -30, 120, 74), (610, -20, 260, 66), (505, 44, 60, 70), (400, 46, 350, 66), (300, 10, 210, 72), (215, -10, 130, 66), (140, 20, 300, 60))]; grapes(o, (30, 270, 16), .85, 4, 8); twine(o, [(34, 720), (60, 700), (76, 664)], 4, 4, 7); twine(o, [(-20, 330), (-60, 310), (-74, 280)], 4, 4, 7)
        o.rod(spl([(10, 120), (-34, 220), (28, 330), (-20, 440), (30, 550), (-10, 660), (20, 730)]), 9, e='-t'); grapes(o, (6, 620, 14), .9, 4, 8); grapes(o, (0, 400, 14), .9, 4, 8)
    for i, (x, j) in enumerate(((0, 4), (106, 5), (-106, 3), (0, 1), (106, 2))): bottle(o, (x, 154 + 108 * j, -150), (x, 154 + 108 * j, 150)) if i < 3 else plain(o, (x, 154 + 108 * j, -150), (x, 154 + 108 * j, 150), i)

@item('w-tile', 'd0016', 'wine-racks', 'Стара керемида с кована лоза за една бутилка', 'Old roof tile held by a forged vine, for one bottle', '8017', view=(-6, 12), opt='bottles', tex=0.9, patina=('#8a7458', 0.4, 0.6))
def f(o):
    X = px(1330, 790, .72); L = lambda *P: spl([(*X((x, y))[0], z) for x, y, z in P]); g = np.random.RandomState(3); n1, n2 = o.k.lod(26, 10), o.k.lod(30, 12)
    with o.at(*X((1338, 640))[0], -30, rx=-24, rz=-17):      # the tile: half a tapering pipe, open towards the viewer
        def f_(u, v, k=1): a = rad(-98 + 196 * u); r = (118 - 22 * v) * k * .92; return (r * sin(a), -40 + 440 * v + (18 * sin(u * 9) + 26 * abs(u - .5) if v > .97 else 0), 60 - r * cos(a))
        if o.rich:      # weathered clay: grey crust over the red, chipped edges
            nu, nv = o.n((64, 84), (18, 22)); U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); U, V = U.ravel(), V.ravel(); q = .6 * noise2(U * 9, V * 16, 3) + .4 * noise2(U * 30, V * 52, 4); t = np.clip((q - .20) / .26 - 1.1 * (np.minimum(U, 1 - U) < .03) - 1.2 * (V < .05), 0, 1)[:, None]; C = np.array(lin('#94532f')) * (1 - t) + np.array(lin('#6b5f52')) * t * (.8 + .5 * noise2(U * 60, V * 90, 5))[:, None]
            chip = lambda u, v: (noise2(np.array([u * 26]), np.array([v * 40]), 9)[0] - .3) * 1.0
            sheetgrid(o, lambda u, v: f_(.5 + (u - .5) * (1 - .055 * max(0, chip(0, v))), v * (1 - .035 * max(0, chip(u, 1))) + .02 * max(0, chip(u, 0)) * (1 - v)), nu, nv, 15, 'stone', np.r_[C, C * .92], dent=o.n(3.2, 2.2), seed=6, ang=60)
    W_ = 15; o.rod(L((1168, 470, 0), (1205, 486, 60), (1262, 490, 96), (1300, 540, 112), (1355, 556, 116), (1410, 530, 112), (1430, 490, 96), (1480, 510, 80), (1503, 562, 64), (1470, 622, 70), (1420, 684, 78), (1370, 728, 70)), W_, e='t')
    o.rod(L((1172, 410, -10), (1146, 490, 10), (1124, 560, 30), (1132, 632, 40), (1172, 668, 50), (1250, 690, 62), (1330, 736, 70), (1392, 752, 60), (1380, 774, 80), (1300, 768, 120), (1216, 768, 130), (1206, 780, 150), (1262, 782, 160)), 17, e='t')
    o.rod(L((1400, 640, 60), (1470, 668, 40), (1546, 652, 0), (1574, 590, -30), (1612, 504, -54), (1626, 436, -70), (1602, 390, -84), (1540, 410, -110), (1500, 440, -140)), 19, e='t')
    o.rod(L((1602, 392, -84), (1636, 338, -80), (1650, 256, -80), (1634, 220, -70), (1622, 210, -84), (1648, 196, -92), (1662, 180, -78), (1650, 172, -70), (1684, 176, -76), (1688, 156, -80), (1672, 148, -80)), 11, e='-t')
    o.rod(L((1630, 356, -76), (1646, 440, -70), (1634, 530, -60), (1660, 606, -40), (1672, 580, -30), (1640, 545, -30)), 10, e='-t'); o.rod(L((1490, 606, 60), (1540, 590, 20), (1610, 580, -20), (1664, 600, -40)), 9, e='-t')
    o.rod(L((1176, 420, -10), (1196, 350, -50), (1206, 290, -70), (1228, 232, -80), (1246, 176, -90)), 13, e='-t'); o.rod(L((1186, 372, -30), (1168, 340, -20), (1196, 320, -10), (1210, 350, -10)), 8, e='-t'); o.rod(L((1174, 470, -40), (1178, 600, -70), (1176, 788, -84)), 13)
    o.rod(L((1572, 596, -30), (1556, 540, -20), (1548, 520, -14)), 9, e='-k'); o.rod(L((1230, 486, 80), (1180, 440, 60), (1130, 430, 50)), 9)
    o.leaf((*X((1136, 420))[0], 52), 118, 112, 190, 5, .4); o.leaf((*X((1650, 470))[0], -58), 72, 60, 250, 5, .4); o.leaf((*X((1212, 256))[0], -62), 62, 50, 120, 5, .4); grapes(o, (*X((1080, 500))[0], 44), 1.4, 3, 11); o.rod(L((1130, 440, 50), (1096, 460, 46), (1080, 486, 44)), 7)
    a, b = L((1350, 520, 70), (1474, 176, -70))[[0, -1]]; bottle(o, a, a + (b - a) / np.linalg.norm(b - a) * 300, col='#17130f', cap='#7a4a48', label='#ddd3b8', art='#a3301f')

def scrollgroup(o, W, H):
    """Four C-scrolls that face each other around small ones, W × H over all."""
    for _ in o.both(): o.rod(curls(arc(W * .24, 0, H * .20, 118, -118, 18, H * .22), (H * .085, 1.25, 1), (H * .085, 1.25, -1)), 9, e='s'); o.rod(curls(spl([(W * .09, H * .06), (W * .045, H * .02), (W * .045, -H * .02), (W * .09, -H * .06)]), (H * .035, 1, -1), (H * .035, 1, 1)), 7, e='s')
    for _ in o.both('y'): o.rod(curls(arc(0, H * .29, W * .24, -28, 208, 18, H * .19), (W * .085, 1.25, -1), (W * .085, 1.25, 1)), 9, e='s')
@item('w-tallcage', 'd0018', 'wine-racks', 'Висок шкаф с арка и врата за 44 бутилки', 'Tall arched cabinet with a door for 44 bottles', view=(-20, 6), opt='bottles', tex=0.7, patina=('#8a7568', 0.35))
def f(o):
    W, D, y0, H = 500, 330, 60, 1500; R_ = W / 2; n = 5; o.k.thrift = True
    A_ = np.r_[[(-R_, 0)], arc(0, H, R_, 180, 0, 18), [(R_, 0)]]
    for i in range(n): z = D / 2 - D * i / (n - 1); o.rod(np.c_[A_, np.full(len(A_), z)], 14 if i in (0, n - 1) else 8)
    for z in (D / 2, -D / 2): o.bar((-R_, y0, z), (R_, y0, z), 14); [o.foot(x, z, 20, 14) for x in (-R_, R_)]
    for x in (-R_, R_):
        for y in (y0, 420, 800, 1180, H): o.bar((x, y, -D / 2), (x, y, D / 2), 9)
    for a in (45, 90, 135): c, s = R_ * cos(rad(a)), H + R_ * sin(rad(a)); o.bar((c, s, -D / 2), (c, s, D / 2), 9)
    C = [(-R_ + 62.5 + 125 * i, y0 + 66 + 128 * j) for j in range(12) for i in range(4)] + [(x, y0 + 66 + 128 * 12) for x in (-62, 62)]
    for z in (D / 2 - 30, -D / 2 + 10):
        for x, y in C:
            if y < H + 60 or abs(x) < 100: ringat(o, x, y, z, 50, 6)
        for x in (-125, 0, 125): o.bar((x, y0, z), (x, H + max(0, R_ ** 2 - x ** 2) ** .5, z), 7)
        for j in (3, 6, 9): o.bar((-R_, y0 + 128 * j, z), (R_, y0 + 128 * j, z), 7)
    with o.at(R_ + 4, 0, D / 2 + 14, ry=-34), o.at(R_, 0, 0):      # the door, open
        o.rod(np.r_[[(-R_ + 14, y0), (-R_ + 14, y0 + 20)], arc(0, H, R_ - 14, 180, 0, 18), [(R_ - 14, y0 + 20), (R_ - 14, y0), (-R_ + 14, y0)]], 14, 14, corner=20)
        for y in (590, 1140):
            for q in (0, 96): o.bar((-R_ + 14, y + q, 0), (R_ - 14, y + q, 0), 12)
            hs = [oval(17, 24, 14) + A(-200 + 50 * i, 0) for i in range(9)]
            with o.at(0, y + 48): o.plate(rect(W - 30, 86), 3, holes=hs) if o.k.fine else o.plate(rect(W - 30, 86), 3, holes=hs[::2])
        for y, h in ((y0 + 265, 500), (912, 430), (1236 + 245, 500)):
            with o.at(0, y): scrollgroup(o, 430, h)
        for y, s in ((y0 + 14, 1), (690 + 6, 1), (1240, 1), (578, -1), (1128, -1)):
            for _ in o.both(): o.rod(curl(spl([(20, y), (110, y + s * 14), (180, y + s * 44)]), 26, 1, s), 7, e='-s')
        o.box((R_ - 10, 780, -14), (R_ + 26, 832, 14), 'metal', '#3a3a3a'); o.rod(arc(R_ + 8, 832, 13, 0, 180, 10), 6)
    for y in (300, 1240): o.lathe([(9, -30), (9, 30)], (R_ + 6, y, D / 2 + 14))
    if o.rich: o.planks(W - 20, D - 16, y0 + 14, 14, 4, col='#6d4a2c')
    for i, k in enumerate([k for k in range(46) if k not in (3, 13, 37, 39, 40, 42, 43, 44)]): x, y = C[k]; plain(o, (x, y - 10, -140), (x, y - 10, 160), i)

@item('w-strap', 'd0020', 'wine-racks', 'Извита лента, която държи една бутилка в равновесие', 'Curved strap that balances a single bottle', view=(34, 12), opt='bottles', tex=0.4)
def f(o):
    P = spl([(-92, 214), (-84, 160), (-62, 104), (-22, 52), (34, 18), (92, 10), (142, 22), (168, 34)]); Q = res(P, 25); N = norms(Q); o.rod(P, 14, 92)
    i = int(np.argmin(np.abs(Q[:, 1] - 146))); c, m = Q[i], N[i]; ax = A(m[0], m[1], 0) * (1 if m[0] > 0 else -1)
    with o.mat('metal', '#cfd4d8'): o.lathe([(19, -10), (26, -10), (27, -8), (27, 8), (26, 10), (19, 10), (19, -10)], (*c, 0), ax, seg=o.k.lod(40, 18))
    for s in (1, -1):      # two rows of white stitches along each edge, on both faces
        for z in (18, 24):
            for q in (1, -1):
                L_ = res(P, o.k.lod(46, 14, 60)); M_ = norms(L_)
                for a, b in zip(range(0, len(L_) - 1, 2), range(1, len(L_), 2)):
                    if np.linalg.norm(L_[a] - c) > 34: u, v = L_[a] + M_[a] * 7.4 * q, L_[b] + M_[b] * 7.4 * q; o.k.raw = True; o.k.bar([(A(*u, s * z), A(*v, s * z), False)], 1.7, 1.7, True, (0, 0, 1), mat='thread'); o.k.raw = False
    a = A(*c, 0) - ax * 52; bottle(o, a + ax * 300, a, '#3f7a24', '#24421c', '#efeee6')

@item('w-twopiece', 'd0021', 'wine-racks', 'Стенна стълбичка и настолна стойка за вино', 'Wall ladder and table rack for wine', view=(-18, 8), opt='bottles', note=[('Дървеният сандък в 3D е само за показване', 'The wooden chest in 3D is only for display')], tex=0.8)
def f(o):
    with o.sample():
        if o.rich:      # an old painted chest with its lid and iron corners, a white cloth hanging over the edge, dried pods
            for i in range(4): o.box((-520, 4 + i * 88, -190), (-40, 4 + i * 88 + 86.5, 190), 'wood', np.array(lin('#4a5358')) * (.86, 1.08, .94, 1.02)[i], 2)
            o.box((-530, 358, -200), (-30, 420, 200), 'wood', '#525b5e', 4); o.box((-524, 350, -194), (-36, 358, 194), 'wood', '#2f3436', 0)
            for x in (-520, -40):
                for y in (0, 300, 372): o.box((x - (6 if x < -100 else 34), y, 189), (x + (34 if x < -100 else 6), y + 46, 201 if y > 350 else 193), 'metal', '#5a5348', 1); o.lathe([(4, 0), (3, 2), (.1, 3)], (x + (16 if x < -100 else -16), y + 23, 201 if y > 350 else 193), (0, 0, 1), mat='metal', col='#77705f')
            c = lambda u, v: (-285 + (u - .5) * (300 - 40 * v), 422 + 2 * sin(u * 23) * (v < .5) + (0 if v < .42 else -(v - .42) * 560 * (1 - .28 * sin(u * 5 + .6))), (-120 + 322 * v / .42 if v < .42 else 204 + 7) + (0 if v < .42 else (12 * sin(u * 19 + v * 3) + 7 * sin(u * 41)) * min(1, (v - .42) * 5) + 8))
            sheetgrid(o, c, 70, 60, 2, 'cloth', '#f2eee6', ang=70); [driedpod(o, (x, y, z), r_, i) for i, (x, y, z, r_) in enumerate(((60, 0, 90, 46), (132, 0, 120, 40), (102, 0, 40, 38), (190, 0, 78, 34)))]
    with o.at(-280, 420, 0):
        for z in (70, -70):
            with o.at(z=z):
                for _ in o.both(): o.rod(curl(spl([(0, 6), (70, 10), (128, 44), (156, 116), (140, 200), (92, 286), (44, 350), (24, 396), (34, 426)]), 25, 1.2, -1), 12, e='-k')
                for x, y in ((-94, 72), (0, 62), (94, 72), (-48, 156), (48, 156), (0, 242)): ringat(o, x, y, 0, 48, 8)
                o.spear((0, 388, 0), (0, 470, 0), 13, 10, .5); [o.ball((x, 0, 0), 11) for x in (0, 96, -96)]
        for x, y in ((-150, 90), (150, 90), (-60, 330), (60, 330), (0, 410)): o.bar((x, y, -70), (x, y, 70), 9, rnd=True)
        bottle(o, (-48, 148, -150), (-48, 148, 150)); bottle(o, (94, 64, -150), (94, 64, 150))
    with o.at(210, 320, -180):
        for _ in o.both():
            o.bar((92, 146, 0), (92, 1014, 0), 13, rnd=True)
            for y, s in ((1010, 1), (150, -1)): o.rod(curls(spl([(92, y - s * 6), (118, y + s * 24), (110, y + s * 66), (60, y + s * 96), (22, y + s * 126), (14, y + s * 156)]), (24, 1.1, -s), (24, 1.15, -s)), 12, e='k')
        o.spear((0, 1146, 0), (0, 1236, 0), 14, 10, .5); o.spear((0, 14, 0), (0, -76, 0), 14, 10, .5); [o.band((0, y, 0), 16, 8, 8) for y in (1142, 18)]
        for i in range(5):      # each place: a ring for the neck on the right, a cradle on the left
            y = 230 + 176 * i; o.bar((-92, y, 0), (92, y + 30, 0), 9)
            with o.at(92, y + 30, 62, ry=90): ringat(o, 0, 0, 0, 24, 8); o.bar((24, 0, 0), (62, 0, 0), 8)
            with o.at(-92, y + 30, 62, ry=90): o.rod(arc(0, 0, 46, -170, 20, 16), 8, e='k')
            if i in (2, 4): bottle(o, (-190, y + 30, 62), (110, y + 28, 62))

@item('w-honey', 'd0022', 'wine-racks', 'Маса с овален плот и пчелна пита за бутилки', 'Oval table with a honeycomb of rings', view=(-16, 10), opt='bottles', tex=0.5, patina=('#8a7a68', 0.2))
def f(o):
    H = 800; o.top(oval(520, 270, o.k.lod(72, 30)), H + 22, 22, 'stone', '#6f6a58')
    with o.hor(H - 12): o.rod(oval(400, 180, 60), 16, 8)
    for z in (120, -120):
        with o.at(z=z):
            for _ in o.both(): pear(o, H - 8, 236, 420, 44, 78, 15); o.rod(curls(spl([(246, 520), (290, 440), (352, 330), (372, 250), (350, 200)]), (22, 1, 1), (26, 1.1, -1)), 9, e='s')
            for j, m in enumerate((1, 2, 3, 4, 5, 4, 3)):
                for i in range(m): ringat(o, (i - (m - 1) / 2) * 98, 226 + 85 * j, 0, 48, 6)
    for x, y in ((-262, 560), (262, 560), (-196, 566), (196, 566), (0, 178), (-90, 778), (90, 778)): o.bar((x, y, -120), (x, y, 120), 9, rnd=True)
    for z in (120, -120): [o.bar((s * 196, 566, z), (s * 244, 566, z), 9) for s in (1, -1)]
    with o.hor(108): o.rod(oval(330, 170, 60), 12)
    if o.rich:
        with o.optional(): vase(o, (-150, H + 22, 0), 210, 46, '#d8e8e6', 'flute', 'glass'); [wineglass(o, (x, H + 22, z), 170, 32) for x, z in ((-60, 40), (0, -30), (60, 30))]
    for i, (x, y) in enumerate(((-98, 566), (0, 566), (49, 311), (-147, 651), (98, 566))): plain(o, (x, y - 8, -150), (x, y - 8, 150), (2, 2, 0, 1, 3)[i])

@item('w-branch', 'd0023', 'wine-racks', 'Клонка с листа и шест спирали за бутилки', 'Vine branch with six bottle spirals', '8017', wall=1450, view=(0, 0), opt='bottles', tex=0.4, patina=('#b8955e', 0.65))
def f(o):
    X = px(1345, 325, 1.24)
    for w, z, P in ((15, 0, ((905, 282), (960, 280), (1000, 300), (1030, 350), (1055, 405), (1080, 450), (1130, 425), (1160, 370), (1215, 345), (1270, 332))), (15, 8, ((985, 400), (1020, 370), (1045, 330), (1085, 300), (1140, 285), (1195, 290), (1220, 330), (1235, 380), (1270, 408), (1310, 395), (1335, 350), (1355, 310), (1390, 290), (1430, 310), (1450, 350), (1490, 370), (1550, 375), (1600, 395), (1640, 395))), (14, -6, ((1320, 312), (1345, 332), (1390, 342), (1420, 325), (1455, 275), (1500, 255), (1545, 265), (1590, 295), (1595, 330), (1565, 360), (1550, 400), (1520, 445), (1512, 470))), (12, 0, ((1512, 470), (1560, 484), (1585, 505), (1620, 520), (1660, 495))), (12, 0, ((915, 455), (950, 452), (985, 400)))): p = spl(X(*P)); o.rod(np.c_[p, np.full(len(p), float(z))], w, e='t')
    for a, b in (((1027, 60), (994, 288)), ((1165, 165), (1320, 318)), ((1378, 75), (1478, 268)), ((1765, 150), (1575, 280)), ((960, 415), (1080, 600)), ((1530, 480), (1330, 590))):
        a, b = X(a)[0], X(b)[0]; u = (b - a) / np.linalg.norm(b - a); a, b = A(*(b - u * 300), 56), A(*b, 56); coil(o, a + (b - a) * .34, a + (b - a) * .74, 42, 33, 3.6, 7); q = a + (b - a) * .74; bottle(o, a, b, *(WINES[2] if abs(a[0] + 224) < 40 else WINES[0]), cork=a[1] < 0)
        o.rod(spl([q + A(0, 0, -34), A(q[0] + u[0] * 26, q[1] + u[1] * 26, 8), A(b[0] + u[0] * 6, b[1] + u[1] * 6, 0)]) if a[1] > -60 else spl([a + (b - a) * .34 + A(0, 0, -42), A(*(a + (b - a) * .16)[:2], 0), A(*(a - (b - a) * .02)[:2], 0)]), 9)
    for x, y, s_, a in ((1075, 275, 84, 30), (1143, 275, 84, 60), (985, 350, 72, 230), (1065, 402, 66, 280), (1135, 395, 84, 200), (1088, 470, 72, 270), (1283, 332, 72, 0), (1298, 428, 88, 280), (1383, 265, 72, 100), (1440, 305, 84, 300), (1533, 258, 72, 60), (1612, 395, 72, 0), (1545, 400, 84, 260), (1603, 452, 72, 290)): o.leaf((*X((x, y))[0], 18), s_, s_ * .92, a, 5, .35)
    for x, y in ((942, 290), (1197, 362), (1482, 380), (1583, 522)): grapes(o, (*X((x, y))[0], 14), .9, 4, 8)
    for P, n in ((((1004, 288), (1020, 270), (1034, 258)), 4), (((1318, 296), (1328, 278), (1340, 262)), 4), (((1590, 500), (1615, 494), (1642, 486)), 5), (((1512, 330), (1526, 344), (1540, 358)), 4)): twine(o, X(*P), 4, n, 8)
    for P in (((1040, 330), (1000, 332), (985, 345)), ((1140, 300), (1150, 335), (1160, 355)), ((1345, 336), (1320, 372), (1300, 410)), ((1225, 300), (1262, 308), (1283, 328)), ((1560, 392), (1580, 420), (1600, 448)), ((990, 404), (1030, 410), (1062, 412)), ((1420, 300), (1400, 285), (1383, 270)), ((1590, 330), (1600, 365), (1612, 392))): o.rod(spl(X(*P)), 5)

@item('w-console', 'd0025', 'wine-racks', 'Конзола за вино с крушовидни страни и табелка', 'Wine console with pear-shaped sides and a name plate', view=(-30, 10), opt='bottles', tex=0.6, patina=('#8a7a66', 0.3))
def f(o):
    H = 830; o.planks(1010, 380, H + 26, 26, 1, col='#3a2a20')
    if o.rich:
        o.box((-497, H - 10, -182), (497, H, 182), 'wood', '#2f221a', 4)      # the moulding under the top
        with o.optional(): openbook(o, (120, H + 26, 40), 360, 240, 14); wineglass(o, (-250, H + 26, 30), 205, 40, wine='#4a0d16')
        bottle(o, (-150, H + 26, -80), (-150, H + 326, -80), '#11150c', '#1d1d22', '#e6dcc2')
    for z in (125, -125):
        with o.at(z=z):
            for _ in o.both(): pear(o, H, 236, 440, 56, 82, 17); o.rod(curls(spl([(238, 690), (214, 676), (196, 690)]), (12, 1, 1), (12, 1, -1)), 7, e='s')
            for j, (m, y) in enumerate(((2, 330), (3, 432), (4, 534))):
                for i in range(m): ringat(o, (i - (m - 1) / 2) * 116, y, 0, 55, 9)
            for _ in o.both(): o.bar((229, 534, 0), (262, 520, 0), 9); o.bar((171, 432, 0), (300, 400, 0), 9)
            with o.at(0, 680, 6 if z > 0 else -6, ry=0 if z > 0 else 180): frame(o, 350, 140, 14, 12); o.plate(rect(326, 116), 3, 'gloss', '#8e1f22')
            if o.rich:      # a gilt vine on the red plate
                with o.at(0, 680, 8 if z > 0 else -8, ry=0 if z > 0 else 180), o.mat('metal', '#d9b25f'):
                    o.leaf((0, 4, 2), 62, 58, 90, 5, .3)
                    for _ in o.both(): o.rod(curl(spl([(14, -4), (52, 14), (92, -8)]), 20, 1.2, -1), 5, e='-s'); o.leafat((60, 8, 1), 40, 40, 18); o.leafat((96, -14, 1), -30, 34, 16); [o.ball((36 + dx, -22 + dy, 2), 5.5) for dx, dy in ((0, 0), (10, 0), (5, -8))]
                    o.rod(rect(308, 98, 6) @ np.eye(2, 3), 2.4)
            [o.bar((s * 175, 684, 0), (s * 196, 690, 0), 8) for s in (1, -1)]
    for s in (1, -1):
        for x, y in ((236 + 56 * 1.5 + 16, H - 62), (440 - 82 * 1.1 - 10, 92)):
            o.bar((s * x, y, -125), (s * x, y, 125), 14, rnd=True); [o.ball((s * x, y, z), 15) for z in (125, -125)]
    for i, (x, y) in enumerate(((-174, 534), (-58, 534), (-116, 432), (0, 432))): bottle(o, (x, y - 14, -120), (x, y - 14, 180), *WINES[(0, 0, 3, 2)[i]])

@item('w-suite', 'd0027', 'wine-racks', 'Две конзоли за вино и стенно пано', 'Two wine consoles and a wall panel', '8017', view=(-16, 6), opt='bottles', tex=0.4, patina=('#96785e', 0.4, 0.6))
def f(o):
    def console(W, H, D, top, lattice):
        for x in (-W / 2 + 20, W / 2 - 20):
            for z in (-D / 2 + 20, D / 2 - 20):
                o.bar((x, 0, z), (x, H - 30, z), 26); [o.box((x - 18, y, z - 18), (x + 18, y + 14, z + 18)) for y in (0, 170, H - 250)]
            for y in (H - 40, H - 180, 200): o.bar((x, y, -D / 2 + 20), (x, y, D / 2 - 20), 16)
        for z in (-D / 2 + 20, D / 2 - 20):
            for y in (H - 40, H - 180, 200): o.bar((-W / 2 + 20, y, z), (W / 2 - 20, y, z), 16)
            n = 8; p = (W - 40) / n
            for i in range(n): x = -W / 2 + 20 + p * i; o.bar((x, H - 172, z), (x + p, H - 48, z), 8); o.bar((x, H - 48, z), (x + p, H - 172, z), 8)
            for s in (1, -1): o.rod(arc(s * (W / 2 - 124), 100, 92, 90, 0 if s > 0 else 180, 10), 9)
        o.box((-W / 2 - 10, H - 30, -D / 2 - 6), (W / 2 + 10, H + 10, D / 2 + 6), *top, c=6); o.planks(W - 60, D - 40, 222, 18, 5, col='#5b4636')
    with o.at(0, 0, -170): console(1330, 900, 330, ('wood', '#7a5a3c'), True)
    with o.at(60, 0, 190): console(1200, 800, 330, ('stone', '#d6c7a6'), True); [plain(o, (x, 690, -150), (x, 650, 150), i) for i, x in enumerate((-140, 10, 160))]
    with o.at(20, 1560, -360):
        frame(o, 760, 1000, 22, 14)
        for _ in o.both():
            o.bar((300, -490, 0), (300, 490, 0), 14); o.bar((300, 0, 0), (369, 0, 0), 10); o.bar((300, 260, 0), (369, 260, 0), 10); o.bar((300, -260, 0), (369, -260, 0), 10)
            o.rod(curls(spl([(290, 390), (240, 440), (150, 380), (60, 410), (24, 440)]), (30, 1.1, -1), (44, 1.2, -1)), 13, e='s'); o.rod(spl([(16, 380), (120, 330), (220, 300), (270, 270)]), 11, e='-t')
            o.rod(join([(190, 250), (190, -150)], spl([(190, -150), (150, -210), (60, -290), (22, -350)])), 13); o.bar((60, 250, 0), (190, 250, 0), 11); o.rod(curl(spl([(8, -330), (50, -372), (92, -400)]), 42, 1.25, -1), 13, e='-s')
            for y in (190, 40): o.rod(curl(spl([(6, y - 110), (30, y - 50), (70, y - 24)]), 34, 1.2, 1), 11, e='-s'); o.rod(curl(spl([(6, y - 60), (24, y), (54, y + 30)]), 26, 1.2, -1), 10, e='-s')
        o.bar((0, -200, 0), (0, 420, 0), 14); o.spear((0, -190, 0), (0, -320, 0), 18, 12, .5); o.box((-26, 400, -8), (26, 470, 8))
    if o.rich:      # everything that stands on them in the photo
        with o.optional():
            vase(o, (-300, 222, 190), 290, 122, '#c08a34', 'urn', 'stone', True); flat_books(o, (40, 222, 190), 3, 230, 170, 2)
            pot(o, (350, 222, 200), 84, 130, '#4a3527', plant=False); ivy(o, (350, 345, 200), 260, 250, 20, 3, '#3f6b2c', 52, up=.6); bush(o, (350, 330, 200), 130, 170, 130, 8, '#456f30', 48, 'ivy', .95)
            bowl(o, (250, 810, 190), 170, 62, '#5a4632'); heap(o, (250, 850, 190), 128, 12, 38, ('#8fae3c', '#a3bd4a', '#7d9c34'))
            wineglass(o, (-210, 810, 200), 210, 40); wineglass(o, (-110, 810, 140), 210, 40); topiary(o, (420, 910, -190), 460, 92)
        bottle(o, (-330, 910, -190), (-330, 1210, -190), '#1a1f10', '#6d1420', '#e8dfc8'); bottle(o, (-430, 910, -170), (-430, 1210, -170), '#a08a3a', '#c9a65a', '#efe8d6', 'hock')
        return
    with o.optional(): o.lathe([(50, 0), (62, 6), (120, 110), (124, 170), (84, 240), (66, 262), (80, 280), (72, 280), (58, 262), (.1, 250)], (-300, 222, 190), mat='stone', col='#c8963f', seg=o.k.lod(36, 16)); pot(o, (340, 222, 200), 80, 120, '#4a3527')

@item('w-nine', 'd0029', 'wine-racks', 'Пирамида от девет пръстена с дръжка', 'Pyramid of nine rings with a handle', view=(-32, 18), opt='bottles', tex=0.8, patina=('#9a8468', 0.35))
def f(o):
    C = [((i - (n - 1) / 2) * 98, 72 + j * 86) for j, n in enumerate((4, 3, 2)) for i in range(n)]
    for z in (72, -72):
        with o.at(z=z):
            for x, y in C: ringat(o, x, y, 0, 48, 5, 26)
            q = curls([(-210, 20), (210, 20)], (17, 1.1, 1), (17, 1.1, -1)); o.rod(q, 6, 28, e='s')
    for x, y in ((-49, 20), (49, 20), (-147, 20), (147, 20), (-98, 114), (98, 114), (0, 114), (0, 200)): o.bar((x, y, -72), (x, y, 72), 22, 5, n=(0, 1, 0))
    with o.at(0, 290, 0): o.rod(curls(spl([(-34, 24), (-62, 40), (-76, 84), (-46, 128), (0, 140), (46, 128), (76, 84), (62, 40), (34, 24)]), (15, 1.2, 1), (15, 1.2, -1)), 6, 32, e='s')
    for x in (-49, 49): o.bar((x, 291, -72), (x, 291, 72), 24, 5, n=(0, 1, 0))
    for x, y, a, s_ in ((-98, 152, 215, 104), (0, 168, 280, 100), (108, 252, 20, 84), (-150, 96, 160, 74)): o.leaf((x, y, 92), s_, s_ * .92, a, 5, .4)
    o.rod(spl([(60, 268, 88), (96, 290, 92), (124, 262, 94), (112, 236, 94)]), 6, e='-t'); twine(o, [(70, 240), (92, 226), (116, 208)], 4, 4, 7)
    for i, k in enumerate((2, 4, 6, 8)): x, y = C[k]; bottle(o, (x, y - 8, -150), (x, y - 8, 150), *WINES[(3, 2, 0, 0)[i]])

@item('w-cannon', 'd0030', 'wine-racks', 'Каручка за една бутилка с лозово листо', 'Bottle carriage with a vine leaf', view=(-36, 14), opt='bottles', tex=0.6, patina=('#5f6b5c', 0.5))
def f(o):
    X = px(300, 415, .86)
    for s in (1, -1):
        with o.at(z=s * 62):
            with o.at(*X((300, 348))[0]): o.hoop(56, 10); o.lathe([(10, -8), (12, -5), (12, 5), (10, 8)], axis=(0, 0, 1)); [o.bar((8, 0, 0), (52, 0, 0), 9, rnd=True) for _ in o.spin(5, 18)]
        with o.at(z=s * 46): o.rod(curl(spl(X((380, 246), (330, 262), (290, 282), (220, 312), (160, 330), (150, 356), (146, 384))), 15, .95, -1), 10, e='-s')
    p = X((300, 348))[0]; o.bar((*p, -70), (*p, 70), 10, rnd=True)
    for x, y, r in ((172, 288, 44), (300, 272, 44), (388, 256, 26)):
        q = X((x, y))[0]
        with o.at(*q, 0, ry=90): ringat(o, 0, 0, 0, r + 5, 9)
    for s in (1, -1): o.rod(spl([(*X((300, 316))[0], s * 46), (*X((300, 340))[0], s * 54), (*p, s * 60)]), 9)
    o.rod(curl(spl(X((388, 224), (372, 190), (330, 168), (280, 166), (232, 152), (200, 172), (180, 204), (156, 212))), 14, 1, 1), 11, e='-s'); o.rod(spl(X((156, 236), (150, 222), (156, 212))), 9)
    for x, y, s_, a, z in ((272, 178, 104, 200, 20), (352, 192, 84, 300, 16), (312, 160, 58, 60, 10)): o.leaf((*X((x, y))[0], z), s_, s_ * .9, a, 5, .5)
    grapes(o, (*X((322, 190))[0], 34), .8, 4, 7); a, b = X((142, 292), (478, 246)); bottle(o, (*a, 0), (*b, 0), '#17151a', '#4a2a22')
