"""More lamps: sets, modern lights, tall lamp posts and hanging lanterns (subcategories that had no model)."""
from .core import *
from .lamps import rose, lantern
def dish(o, at, r=78, col='#f5f1e8'):
    """A frosted glass dish under a candle bulb."""
    x, y, z = at; o.shade([(16, y), (r * .55, y + 10), (r * .92, y + 26), (r, y + 38)], (x, 0, z), mat='shade', col=col)

@item('la-spiral', 'd0261', 'lamps', 'Полилей „Спирала“ с шест свещи и стъклени чинийки', 'Spiral chandelier with six candles and glass dishes', '8017', hang=1750, view=(14, 4), tex=0.8)
def f(o):
    k = 1.55; u = np.linspace(0, 3.72, o.k.lod(200, 84)); ux = [0, .25, .5, 1, 1.5, 2, 2.5, 3, 3.2, 3.5, 3.72]      # turns from the top
    from numpy import interp
    sm = lambda v: np.convolve(np.pad(v, 9, 'edge'), np.ones(19) / 19, 'valid'); r = sm(interp(u, ux, [18, 34, 44, 84, 118, 168, 194, 212, 190, 78, 40])) * k; y = sm(interp(u, ux, [436, 452, 462, 498, 534, 578, 624, 668, 684, 710, 726])); y = (726 - y) * k; a = u * TAU
    P = np.c_[np.cos(a) * r, y, np.sin(a) * r]; o.rod(P, 17, e='-f'); top = P[0][1]
    o.rod([tuple(P[0]), (6, top + 14, 0), (0, top + 30, 0)], 17); o.lathe([(10, 0), (22, 4), (24, 12), (16, 20), (9, 26)], (0, top + 18, 0)); o.hoop(34, 9, at=(0, top + 76, 0)); o.chain((0, top + 106, 0), (0, top + 560, 0), 14, 5); rose(o, top + 594, 70)
    for uu, lift in ((1.18, 26), (1.56, 60), (1.92, 20), (2.22, 92), (2.60, 40), (2.93, 24)):
        i = int(np.argmin(np.abs(u - uu))); p = P[i]; d = A(cos(a[i]), 0, sin(a[i])); up = A(0, 1, 0)
        o.rod(spl([tuple(v) for v in (p + up * 6 + d * 2, p + up * 12 + d * 12, p + up * 4 + d * 24, p - up * 34 + d * 30, p - up * 62 + d * 58, p - up * 40 + d * 92, p + up * lift * .4 + d * 98, p + up * lift + d * 98)], 6), 12); c = p + up * lift + d * 98
        o.lathe([(7, -12), (11, -8), (11, -3), (18, 0), (22, 5), (14, 9)], tuple(c)); o.shade([(14, 6), (46, 12), (78, 28), (96, 48), (101, 56)], tuple(c), mat='shade', col='#f7f4ee'); o.lathe([(18, 0), (19, 2), (19, 46), (16, 48), (.1, 48)], (c[0], c[1] + 14, c[2])); o.flame((c[0], c[1] + 60, c[2]), 104)

@item('la-ring', 'd0267', 'lamps', 'Полилей „Обръч“ с осем ковани свещника и вериги', 'Hoop chandelier with eight forged candle spikes and chains', hang=1500, view=(10, 8), tex=1, patina=('#77727a', .7, .8))
def f(o):
    R_, H = 450, 92; o.tube(R_, H, (0, 0, 0), 8, seg=o.k.lod(96, 36))
    for i in o.ring(8, 0): o.lathe([(15, 0), (14, 4), (.1, 17)], (R_ + 1, H / 2, 0), (1, 0, 0), seg=4, ang=20)      # pyramid nails between the spikes
    for i in o.ring(8, 22.5):
        x = R_ + 42; o.bar((R_ - 2, H / 2, 0), (x, H / 2, 0), 24, 16); o.lathe([(13, 0), (12, 3), (.1, 8)], (x + 11, H / 2, 0), (1, 0, 0), seg=6, ang=20)
        W = ((-158, 7, 5), (-150, 15, 7), (-138, 17, 7), (-122, 10, 7), (-100, 11, 9), (-40, 17, 15), (40, 23, 21), (100, 26, 24), (134, 25, 23)); g = np.random.RandomState(i); o.k.loft([A((x - d / 2, y, -w / 2), (x + d / 2, y, -w / 2), (x + d / 2 + g.rand(), y, w / 2), (x - d / 2, y, w / 2))[::-1] for y, w, d in W], ang=24); o._log([(x, -158, 0), (x, 134, 0)], 22, 20, False)
        q = np.linspace(0, TAU, 21)[:-1]; e = 1 + .05 * np.sin(q * 5 + i); rim_ = lambda r, y: np.c_[x + np.cos(q) * r * e, np.full(20, y) + np.sin(q * 3 + i) * (r / 50) * 2, -np.sin(q) * r * e]; o.k.loft([rim_(13, 130), rim_(46, 138), rim_(58, 146), rim_(57, 149), rim_(44, 142), rim_(15, 138)], ang=40)      # the beaten drip pan, its edge a little uneven
        o.lathe([(17, 0), (17, 62), (15, 64), (.1, 64)], (x, 140, 0)); o.flame((x, 203, 0), 84)
    for x in (1, -1):
        for z in (1, -1):
            a = rad(38); p = A(x * (R_ - 10) * cos(a), H, z * (R_ - 10) * sin(a)); o.rod(spl([tuple(p - A(0, 40, 0)), tuple(p + A(0, 6, 0)), tuple(p + A(-x * 6, 18, 0)), tuple(p + A(-x * 12, 6, 0))]), 7); o.chain(tuple(p + A(-x * 5, 10, 0)), (x * 78, 1030, z * 9), 13, 5); o.hoop(11, 5, at=(x * 78, 1040, z * 9))
    o.box((-112, 1052, -26), (112, 1068, 26)); o.lathe([(.1, 0), (38, 0), (38, 22), (.1, 22)], (0, 1066, 0)); [o.lathe([(7, 0), (7, -3), (3, -6)][::-1], (s * 46, 1052, 0)) for s in (1, -1)]

@item('la-amphora', 'd0268', 'lamps', 'Лампион с амфора в кована стойка', 'Floor lamp with an amphora in a forged stand', view=(10, 4), tex=0.4)
def f(o):
    k = 2.55; X = lambda *p: [((x - 1597) * k, (705 - y) * k) for x, y in p]; Y = lambda y: (705 - y) * k
    for i in o.ring(3, 90):
        o.rod(spl(X((1680, 438), (1671, 431), (1665, 441), (1675, 452), (1684, 441), (1676, 428), (1660, 431), (1648, 452), (1634, 505), (1623, 556), (1625, 612), (1642, 659), (1660, 674), (1672, 662), (1664, 650), (1653, 657), (1658, 666))) if i else spl(X((1680, 438), (1671, 431), (1665, 441), (1675, 452), (1684, 441), (1676, 428), (1660, 431), (1648, 452), (1634, 505), (1623, 556), (1625, 612), (1642, 659), (1660, 674), (1672, 662), (1664, 650), (1653, 657), (1658, 666))), 14, e='k')
        o.rod(spl(X((1622, 545), (1612, 538), (1606, 546), (1613, 552))), 9, e='-k')
    with o.hor(Y(458)): o.hoop(51 * k, 13)
    with o.hor(Y(540)): o.hoop(25 * k, 11)
    V = [(.1, 546), (4, 544), (16, 522), (27, 494), (37, 464), (47, 434), (49.5, 412), (45, 391), (33, 376), (22, 368), (19, 356), (21, 345), (24, 338)]
    o.lathe([(r * k if r > 1 else r, Y(y)) for r, y in V] + [(22.5 * k, Y(338)), (17 * k, Y(356))], mat='glass', col='#6a5c3c', seg=o.k.lod(56, 22))
    if o.k.fine: o.lathe([(max(.1, r * k - 4), Y(y) + 1) for r, y in V[:-3]], mat='stone', col='#5f5336', seg=40); o.lathe([((49.7 + .4 * s) * k, Y(412 + s * 2)) for s in (-1, 0, 1)], mat='glass', col='#5f563f', seg=40)
    o.rod(spl(X((1672, 410), (1680, 418), (1672, 426), (1657, 424), (1647, 408), (1645, 370), (1652, 318), (1667, 268), (1671, 232), (1659, 206), (1634, 193), (1606, 190), (1597, 183), (1597, 150))), 16, e='k-')      # the stem rises from the stand and leans over to the shade
    y = Y(185); h = 143 * k; r0, r1 = 110 * k, 84 * k; R = lambda t: r0 + (r1 - r0) * t; o.shade([(r0, y), (r1, y + h)], mat='shade', col='#f8f4ea'); b = .195
    o.lathe([(R(0) + 1, y - 1), (R(b) + 1, y + h * b)], mat='cloth', col='#a48f7c', seg=o.k.lod(72, 24)); [o.lathe([(R(t) - 2, y + h * t - 3), (R(t) + 2.5, y + h * t - 3), (R(t) + 2.5, y + h * t + 3), (R(t) - 2, y + h * t + 3), (R(t) - 2, y + h * t - 3)], mat='cloth', col='#77604f', seg=o.k.lod(72, 24)) for t in (0, b)]
    if o.rich:      # printed leaves and flowers on the band
        g = np.random.RandomState(5)
        for i in o.ring(34, 3):
            t = b * g.uniform(.3, .7); c = ('#3d3a44', '#5b4a44', '#51524a', '#6e5a48')[i % 4]
            with o.mat('cloth', c), o.at(R(t) + 2.2, y + h * t, 0, ry=90): o.leaf((0, 0, 0), g.uniform(26, 40), g.uniform(16, 24), g.uniform(0, 360), lobes=3 if i % 2 else 0, curl=.02, mat='cloth') if False else o.k.loft([np.c_[np.cos(q := np.linspace(0, TAU, 15)[:-1]) * (w_ := g.uniform(8, 17)) * (1 + .35 * np.cos(q * (3 + i % 3))), np.sin(q) * w_ * (1 + .35 * np.cos(q * (3 + i % 3))), np.full(14, zz)] for zz in (0, .8)], 'cloth', 30, c)
    o.bulb((0, y + 120, 0), 30); o.bar((0, y + 60, 0), (0, y + h - 10, 0), 8, rnd=True); [o.bar((0, y + h - 14, 0), (r1, y + h - 14, 0), 5, rnd=True) for i in o.ring(3)]; o.ball((0, y + h - 2, 0), 9)

@item('la-hex', 'd0299', 'lamps', 'Шестоъгълен висящ полилей с филигранен пояс и алабастър', 'Hexagonal pendant with a filigree band and alabaster', '8017', hang=1900, view=(16, -14), tex=0.5)
def f(o):
    R_, h = 300, 64; c = R_ * cos(pi / 6); AM = '#ecd2a0'; gh = 84
    def coil(x, y, r, a=0, side=1, w=5, mat=None, z=0):
        t = np.linspace(0, 1, 28); q = rad(a) + side * TAU * 2.1 * t; fine, o.k.fine = o.k.fine, False; Q = np.c_[x + (.14 + .86 * t) * r * np.cos(q), y + (.14 + .86 * t) * r * np.sin(q), np.full(28, z)]
        if mat: o.k.sweep(Q, o.k.circ(w / 2, 6), mat=mat[0], col=mat[1])
        else: o.rod(Q, w, 6, e='t-')
        o.k.fine = fine
    for y in (0, h):
        with o.hor(y): o.rod(np.r_[[(R_ * cos(rad(a)), R_ * sin(rad(a))) for a in range(0, 361, 60)]], 15, 11, n=(0, 0, 1))
    for i in o.ring(6): o.bar((R_, -6, 0), (R_, h + gh + 6, 0), 20, 16); o.lathe([(12, 0), (14, 3), (.1, 9)], (R_, h + gh + 4, 0), seg=4, ang=20); o.bar((40, h + 4, 0), (R_ - 8, h + 4, 0), 12, 8, n=(0, 1, 0)); o.bar((52, h, 0), (30, 1060, 0), 12, rnd=True)
    for i in o.ring(6, 30):
        with o.at(c, 0, 0, ry=90):
            for j in range(6): coil((j - 2.5) * 45, h / 2, 22, 90 if j % 2 else -90, 1 if j % 2 else -1)
            for x in (-90, 0, 90): o.bar((x, 5, 0), (x, h - 5, 0), 5, 5)
            o.box((-R_ / 2 + 14, 5, -14), (R_ / 2 - 14, h - 5, -11), 'shade', AM, .5)      # amber glass behind the filigree
            g = lambda e, z: np.c_[rect(R_ - 40 - 2 * e, gh - 2 * e, max(2, 26 - e), 6)[:-1] + A(0, h + 8 + gh / 2), np.full(len(rect(R_ - 40 - 2 * e, gh - 2 * e, max(2, 26 - e), 6)) - 1, z)]
            o.k.loft([g(6, -24), g(0, -16), g(0, -4), g(4, 4), g(12, 9), g(22, 11)], 'shade', 50, AM)      # the pressed-glass petal with its roses
            for x, s in ((-84, 1), (-28, -1), (28, 1), (84, -1)): coil(x, h + 8 + gh / 2, 25, 90, s, 5.5, ('shade', '#f7e6c2'), 11)
            for x in (-56, 0, 56): [o.k.loft([np.c_[x + np.cos(q := np.linspace(0, TAU, 11)[:-1]) * 5 * f_, h + 8 + gh / 2 + s * 24 + np.sin(q) * 8 * f_, np.full(10, z)] for f_, z in ((1, 10), (.5, 14))], 'shade', 50, '#f7e6c2') for s in (1, -1)]
    with o.hor(0):      # the underside: filigree between the hexagon and the bowl
        o.hoop(200, 13, 10); m = 24
        for i in range(m): a = (i + .5) * 360 / m; d = c / cos(rad(a % 60 - 30)) - 7; r = (d - 206) / 2; b = rad(a); coil((206 + r) * cos(b), (206 + r) * sin(b), min(r, 29), a + (0 if i % 2 else 180), 1 if i % 2 else -1, 5.5)
    o.lathe([(194, 7), (252, 7), (252, 9.5), (194, 9.5), (194, 7)], mat='shade', col=AM, seg=72)
    B = spl([(199, -2), (195, -26), (178, -54), (142, -80), (86, -98), (8, -104)], 5); o.shade([tuple(p) for p in B], mat='shade', col='#ffdc93', seg=72); o.bulb((0, 14, 0), 30)
    for i in o.ring(20): o.k.sweep(np.c_[B[4:-2] + A(0, -1.5), np.zeros(len(B) - 6)], o.k.circ(2.6, 6), mat='shade', col='#ffe6b0')      # pressed rays
    o.lathe([(.1, -14), (40, -14), (62, -4), (62, 8), (30, 16), (.1, 16)], (0, h, 0)); o.lathe([(.1, 0), (82, 0), (90, 8), (90, 76), (.1, 76)], (0, 1046, 0), seg=6, ang=30)

@item('la-spots', 'd0305', 'lamps', 'Таванна шина с четири спота', 'Ceiling bar with four spotlights', '7035', hang=2300, view=(18, -12), tex=0, patina=('#74797d', .95, .5))
def f(o):
    L = 1150; w = lambda x: 34 * math.sin(x / L * TAU); x = np.linspace(-L / 2, L / 2, o.k.lod(60, 24)); o.rod(np.c_[x, [w(v) for v in x], 0 * x], 20)
    for s in (1, -1): o.lathe([(10, 0), (12, 1), (12, 9), (9, 11)], (s * L / 2 - (0 if s > 0 else 0), w(s * L / 2), 0), (s, 0, 0)); o.bar((s * 58, w(s * 58), 0), (s * 58, 300, 0), 13, rnd=True); o.lathe([(7, 0), (13, 2), (13, 22), (7, 26)], (s * 58, w(s * 58) + 4, 0)); o.lathe([(7, 0), (12, -3), (12, -12), (7, -15)][::-1], (s * 58, 302, 0))
    E = lambda a, b: np.array([(a * cos(t) * (1 - .10 * abs(sin(2 * t))), b * sin(t) * (1 + .10 * abs(sin(2 * t)))) for t in np.linspace(0, TAU, 33)])
    with o.hor(300): o.k.loft([np.c_[E(150, 68)[:-1], np.full(32, 0)], np.c_[E(156, 74)[:-1], np.full(32, 4)], np.c_[E(146, 64)[:-1], np.full(32, 20)], np.c_[E(140, 58)[:-1], np.full(32, 24)]], 'steel', 30)
    for xx, t, q in ((-505, 30, 24), (-170, 34, 20), (200, -34, 20), (510, -30, 24)):
        y = w(xx); o.lathe([(11, -12), (14, -9), (14, 9), (11, 12)], (xx, y, 0), (1, 0, 0)); o.bar((xx, y, 0), (xx, y - 78, 0), 11, rnd=True); o.ball((xx, y - 82, 0), 10)
        with o.at(xx, y - 84, 0, rz=-t, rx=q * .5):
            o.lathe([(.1, 6), (24, 4), (28, 0), (28, -60), (26, -62), (28, -64), (28, -92), (25, -96), (20, -96)][::-1], seg=o.k.lod(36, 14)); o.ball((28, -28, 0), 5); o.shade([(24, -92), (34, -98), (50, -116), (55, -136), (53, -152), (46, -158)], mat='shade', col='#f7f6f2'); o.bulb((0, -128, 0), 20, True)

@item('la-posttwin', 'd0411', 'lamps', 'Градински стълб с два квадратни фенера', 'Garden post with two square lanterns', '8017', scene='yard', view=(20, 6), tex=0.3)
def f(o):
    H = 2300
    with o.at(ry=45): o.tube(78, H, t=4, seg=4); o.tube(113, 100, (0, H - 520, 0), 4, seg=4); o.tube(127, 20, (0, H - 520, 0), 4, seg=4)
    o._log([(0, 0, 0), (0, H, 0)], 110, 110, False, ends=(0, 0)); o.box((-130, 0, -130), (130, 30, 130), 'stone', '#5a5852')
    o.bar((-420, H - 30, 0), (420, H - 30, 0), 60, 30); o.box((-70, H - 60, -70), (70, H + 20, 70))
    for s in (1, -1):
        with o.at(s * 300, H - 70, 0):
            a, h = 120, 520; o.box((-a, -h, -a), (a, -20, a), 'shade', '#f0d9a8', 2)
            for d in (1, -1):
                for e in (1, -1): o.bar((d * (a + 6), -h - 10, e * (a + 6)), (d * (a + 6), -10, e * (a + 6)), 14, 14)
            for y in (-h + 40, -60):
                for i in o.ring(4): o.bar((a + 8, y, -a - 30), (a + 8, y, a + 30), 22, 8, n=(1, 0, 0))
            for i in o.ring(4): o.bar((a + 10, -h + 30, 0), (a + 10, -40, 0), 16, 6, n=(1, 0, 0))
            o.box((-a - 40, -30, -a - 40), (a + 40, -10, a + 40)); o.box((-a + 10, -10, -a + 10), (a - 10, 10, a - 10)); o.box((-a - 20, -h - 20, -a - 20), (a + 20, -h, a + 20))

@item('la-crook', 'd0414', 'lamps', 'Градински стълб с извита кука и висящ фенер', 'Garden lamp post with a crook and a hanging lantern', '8017', scene='yard', view=(26, 4), tex=0.6, patina=('#9c6a34', .55, .5))
def f(o):
    sg = o.k.lod(40, 16); o.lathe([(172, 0), (172, 6), (120, 14), (86, 22), (78, 30), (74, 32), (74, 46), (80, 50), (80, 62), (74, 68), (74, 690), (84, 696), (88, 706), (88, 720), (80, 728), (76, 740), (66, 748), (50, 756), (44, 768), (41, 770)], seg=sg)
    o.tube(41, 660, (0, 765, 0), 4, seg=sg); o._log([(0, 0, 0), (0, 1430, 0)], 88, 88, True, ends=(0, 0)); o.lathe([(41, 0), (47, 4), (47, 14), (42, 18), (42, 24), (46, 28), (46, 36), (30, 44), (21, 60)], (0, 1400, 0), seg=sg)
    o.rod(spl([(0, 1440), (0, 1700), (1, 1965), (2, 2131), (27, 2264), (93, 2356), (193, 2398), (305, 2381), (381, 2314), (400, 2256), (362, 2208), (312, 2230), (306, 2272), (338, 2284)]), 40, e='-t'); [o.ball((x, y, 0), 7) for x, y in ((172, 0),) if False]
    for a in range(4): o.lathe([(9, 0), (9, 6), (5, 10)], (146 * cos(rad(45 + 90 * a)), 9, 146 * sin(rad(45 + 90 * a))))
    x, y = 352, 2206
    o.rod(spl([(x - 12, y - 4), (x - 2, y + 24), (x + 12, y + 8), (x + 2, y - 14), (x, y - 34)]), 8)
    with o.at(x, y - 34, 0):
        o.lathe([(6, 4), (14, -6), (20, -24), (40, -48), (84, -80), (136, -104), (162, -112), (163, -120), (150, -118), (110, -112)][::-1], seg=o.k.lod(44, 14)); G = spl([(146, -120), (143, -210), (128, -310), (98, -410), (58, -490), (26, -540)], 5)
        for i in o.ring(6): o.rod(np.c_[G, np.zeros(len(G))], 14, 9)
        o.lathe([(103, -118), (103, -392)], mat='shade', col='#f1efe6', seg=o.k.lod(44, 16)) if False else o.shade([(96, -410), (103, -396), (103, -122)], mat='shade', col='#f1efe6'); o.bulb((0, -250, 0), 34)
        o.lathe([(30, -528), (34, -536), (24, -560), (13, -584), (9, -592)][::-1]); o.ball((0, -606, 0), 21, mat='metal', col='#d6a04a')

@item('la-taper', 'd0418', 'lamps', 'Висящ фенер-клетка със стъклен цилиндър', 'Hanging tapered cage lantern with a glass cylinder', '7016', hang=1700, view=(20, 6), tex=0.3, patina=('#8f9296', .5))
def f(o):
    a, b, H, T_ = 240, 140, 513, 256
    for i in o.ring(4, 45): o.bar((a - 4, 0, 0), (b - 2, -H, 0), 13, rnd=True); o.bar((a - 4, 2, 0), (12, T_, 0), 13, rnd=True); o.ball((a - 4, 1, 0), 9); o.ball((b - 2, -H, 0), 8.5)
    with o.hor(0): o.hoop(a, 20, 9)
    with o.hor(-H): o.hoop(b, 17, 9)
    o.lathe([(8, -24), (19, -14), (21, 0), (13, 12), (7, 18)], (0, T_, 0)); o.hoop(31, 8, at=(0, T_ + 46, 0)); o.chain((0, T_ + 74, 0), (0, T_ + 196, 0), 12, 5); o.bar((0, T_ + 190, 0), (0, T_ + 250, 0), 10, rnd=True)
    o.lathe([(9, 0), (16, 4), (22, 14), (40, 34), (68, 58), (84, 74), (88, 80), (86, 84), (.1, 84)], (0, T_ + 236, 0), seg=o.k.lod(44, 16))
    o.bar((0, T_, 0), (0, -66, 0), 11, rnd=True); o.lathe([(.1, 0), (60, 0), (60, 4), (.1, 4)], (0, -66, 0)); o.tube(64, 262, (0, -312, 0), 3, mat='shade', col='#f6f4ee'); o.bulb((0, -180, 0), 30)
    for i in o.ring(3, 60): o.lathe([(6, 0), (6, 3), (3, 6)], (64, -72, 0), (1, 0, 0))

@item('la-gothic', 'd0416', 'lamps', 'Висящ готически фенер с три свещи', 'Hanging Gothic lantern with three candles', hang=1800, view=(20, 6), tex=0.5)
def f(o):
    a, H = 170, 500; c = a * 1.414
    for i in o.ring(4, 45):      # four posts that bend in to the crown
        o.rod(spl([(c, 0), (c, 180), (c, H - 60), (c - 4, H + 30), (212, H + 110), (160, H + 180), (96, H + 228), (50, H + 272), (28, H + 330), (22, H + 372)]), 10, 16); o.ball((c, -20, 0), 20)
    for i in o.ring(4):
        o.bar((a, 0, -a), (a, 0, a), 18, 12)
        for s in (1, -1): o.rod(spl([(a, H - 90, s * a), (a, H - 20, s * a * .93), (a - 1, H + 50, s * a * .62), (a - 8, H + 98, s * a * .12), (a - 20, H + 122, -s * a * .34), (138, H + 138, -s * 138)]), 12, 9, n=(1, 0, 0))      # the pointed arch: each half runs on to the next post
        with o.at(a, 0, 0, ry=90):
            for _ in o.both(): o.rod(curl(spl([(-a + 8, 300), (-a + 44, 300), (-a + 62, 312)]), 12, 1.2, 1), 6, e='-t')      # they hold the glass
            with o.at(0, 0, -5): o.k.add(np.array([[-a + 8, 8, 0], [a - 8, 8, 0], [a - 8, H - 40, 0], [-a + 8, H - 40, 0]]), [np.array([[0, 1, 2, 3]]), np.array([[3, 2, 1, 0]])], 'glass', 30, solid=False)
    o.box((-a, -6, -a), (a, 5, a)); o.lathe([(20, 0), (30, 6), (31, 40), (24, 48), (12, 54), (.1, 56)], (0, H + 332, 0)); o.hoop(24, 9, at=(0, H + 410, 0)); o.rod(spl([(-20, H + 486), (-26, H + 470), (-14, H + 446), (0, H + 432), (15, H + 446), (15, H + 474), (0, H + 494), (-14, H + 500)]), 8, n=(1, 0, 0) if False else (0, 0, 1), e='t')
    o.lathe([(26, 0), (30, 4), (12, 14), (10, 26), (36, 44), (62, 64), (72, 90), (75, 104), (66, 106), (.1, 100)], (0, 5, 0))
    for i in o.ring(3, 90): o.candle((34, 106, 0), 130, 15, '#efd9a6')

