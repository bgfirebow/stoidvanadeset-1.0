"""Mirrors."""
from .core import *

@item('m-oval', 'd0714', 'mirrors', 'Овално огледало с две дъги', 'Oval mirror between two bows', '8017', wall=1550, view=(0, 0), tex=0.3, patina=('#7d4c38', .5))
def f(o):
    k = 1.42; X = px(248, 362, k); o.rod(oval(177 * k, 290 * k, 72), 20, 14); pane(o, 340 * k, 566 * k, -6, 20, oval_=True)
    for _ in o.both(): o.rod(spl(X((266, 54), (273, 50), (280, 57), (273, 68), (259, 63), (254, 46), (265, 29), *[(248 + 229 * cos(rad(a)), 361 - 338 * sin(rad(a))) for a in np.linspace(81, -81, 17)], (262, 690), (254, 668), (262, 656), (275, 657), (278, 667), (269, 672))), 11, e='s')      # open at the top and below, where both bows roll in
    for y in (52, 664): o.bar(X((246, y))[0], X((250, y))[0], 9, rnd=True)
    for y, s in ((70, 1), (652, -1)): o.lathe([(7, -5), (8, 0), (7, 5)], (0, (362 - y) * k + s * 3, 0))

@item('m-leaf', 'd0712', 'mirrors', 'Овално огледало с венец от листа и кристали', 'Oval mirror with a wreath of leaves and crystals', '8017', wall=1550, view=(0, 0), tex=0.5, patina=('#8a6a3c', .7, .7))
def f(o):
    k = 1.27; o.rod(oval(203 * k, 290 * k, 72), 17, 18); pane(o, 390 * k, 562 * k, -6, 24, oval_=True); o.rod(oval(259 * k, 348 * k, 72), 10, 15); g = lambda a, t: ((212 + 42 * t) * k * cos(rad(a)), (299 + 44 * t) * k * sin(rad(a)))
    def crystal(p, r, s=1):
        with o.at(p[0], p[1], 2, rz=r - 90):
            with o.tf(S(s, s, s * .62)): o.lathe([(.1, -2), (4, 4), (11.5, 18), (13, 26), (9, 36), (.1, 40)], mat='glass', col='#dcebf2', seg=8, ang=5); o.lathe([(.1, 4), (6, 14), (8, 25), (5, 32), (.1, 35)], mat='mirror', seg=6, ang=5)
            o.lathe([(3, -6), (4, -2), (2.5, 3)], mat='bronze')
    for i in range(8):
        a0 = 90 + 45 * i; rs = np.random.RandomState(i + 3); o.bar(g(a0, -.1), g(a0, 1.02), 5, 9); u = 1 if i % 2 else -1; ang = lambda t: a0 + 22.5 + u * (t - .5) * 43
        ts = [0, .2, .42, .64, .84, 1]; hs = [.35, .72, .42, .66, .3, .55]; L = spl([g(ang(t), h) for t, h in zip(ts, hs)], 7); o.rod(L, 4.5, e='-t')
        for j, (t, sd, what) in enumerate(((.12, 1, 'l'), (.24, -1, 'l'), (.36, 1, 'c'), (.5, 1, 'w'), (.58, -1, 'l'), (.72, 1, 'l'), (.86, -1, 'w'), (.97, 1, 'c' if i % 2 else 'l'))):
            m = int(t * (len(L) - 2)); p = L[m]; h = math.degrees(math.atan2(*(L[m + 1] - p)[::-1])); r = h + sd * rs.uniform(28, 46)
            if what == 'l':
                with o.mat('metal', '#8f7444'): o.leafat((p[0], p[1], 2), r, rs.uniform(40, 52), 15, curl=.3)
            elif what == 'c': crystal(p, r, 1.05)
            else:      # a bare twig with two or three tips
                v = A(cos(rad(r)), sin(rad(r))); q = p + v * 24; o.rod([p, p + v * 12 + 1, q], 3); [o.bar((*(p + v * 10), 0), (*(p + v * 10 + A(cos(rad(r + d)), sin(rad(r + d))) * 15), 0), 2.6, rnd=True) for d in (34, -30)]

@item('m-wreath', 'd0719', 'mirrors', 'Кръгло огледало с девет завъртулки', 'Round mirror ringed with scrolls', wall=1550, view=(0, 0))
def f(o):
    k = 2.1; o.rod(oval(187 * k, n=64), 14); o.rod(oval(90 * k, n=56), 14); pane(o, 178 * k, 178 * k, -8, 0, oval_=True); o.hoop(22 * k, 11, at=(0, 163 * k, 0)); o.hoop(11, 6, at=(0, 187 * k + 15, 0)); c = 139 * k
    for _ in o.both():
        for i in range(4):
            with o.at(rz=-36 - i * 41.5, s_=1):
                R_ = 47 * k; s = 1 if i % 2 else -1
                with o.tf(S(s, 1, 1)):
                    o.rod(curl(arc(0, c, R_, 268, -20, 34), 34 * k, 1.05, -1, .22), 11, e='-k'); o.rod(curl(arc(-R_ * .1, c - R_ * .35, R_ * .72, 215, 120, 12), 13 * k, .95, -1, .4), 9, e='tk')

@item('m-lines', 'd0784', 'mirrors', 'Квадратно огледало с дъги и волути', 'Square mirror with bows and scrolls', '8017', wall=1550, view=(0, 0))
def f(o):
    k = 1.6; X = px(308, 326, k); frame(o, 418 * k, 436 * k, 22, 18); pane(o, 396 * k, 414 * k, -7, 26)
    for i in o.spin(4):
        o.rod(curls(spl(X((150, 106), (148, 86), (172, 62), (230, 38), (308, 22), (386, 38), (444, 62), (468, 86), (466, 106))), (16 * k, .95, 1), (16 * k, .95, -1)), 14, e='s')
        o.rod(curls(spl(X((180, 72), (187, 95), (215, 107), (270, 106), (330, 88), (385, 60), (420, 54), (434, 78))), (17 * k, 1, -1), (15 * k, .9, -1)), 14, e='s')
        o.rod(curls(spl(X((140, 100), (132, 74), (108, 62), (76, 74), (57, 104), (60, 138), (76, 156))), (17 * k, .85, -1), (17 * k, .8, 1)), 14, e='s')

@item('m-bows', 'd0787', 'mirrors', 'Огледало с опънати дъги и топчета', 'Mirror with stretched bows and balls', '8017', wall=1550, view=(0, 0), tex=0.7)
def f(o):
    k = 2.03; W, H = 172 * k, 246 * k; frame(o, 270 * k, 412 * k, 30, 22, 4); pane(o, 244 * k, 386 * k, -2, 26); o.rod([[-W, -H, 0], [W, -H, 0], [W, H, 0], [-W, H, 0], [-W, -H, 0]], 10)
    for _ in o.both(): o.rod(spl([(W, -H, 0), (W - 22, -H * .62, 6), (143 * k, 0, 16), (W - 22, H * .62, 6), (W, H, 0)]), 16); o.ball((143 * k, 0, 24), 11, mat='metal', col='#c9b98a')
    for _ in o.both('y'): o.rod(spl([(-W, H, 0), (-W * .62, H - 34, 6), (0, 209 * k, 16), (W * .62, H - 34, 6), (W, H, 0)]), 16); o.ball((0, 209 * k, 24), 11, mat='metal', col='#c9b98a')
    for _ in o.quad(): o.ball((W, H, 0), 11, mat='metal', col='#c9b98a')

@item('m-square', 'd0789', 'mirrors', 'Огледало в рамка с S-волути', 'Mirror framed with S-scrolls', wall=1550, view=(0, 0))
def f(o):
    k = 1.5; X = px(309, 326, k); frame(o, 594 * k, 604 * k, 13, 13); frame(o, 456 * k, 462 * k, 26, 20); pane(o, 424 * k, 430 * k, -6, 26)
    for _ in o.quad():
        o.rod(curls(spl(X((304, 74), (292, 46), (262, 38), (225, 50), (180, 78), (140, 93), (108, 82), (97, 58))), (16 * k, 1, -1), (16 * k, 1, -1)), 13, e='s')
        o.rod(curls(spl(X((72, 322), (50, 311), (42, 280), (52, 235), (75, 185), (85, 150), (80, 115), (60, 97))), (15 * k, .95, 1), (16 * k, .95, 1)), 13, e='s')
        o.rod(curl(spl(X((92, 96), (80, 76), (66, 58), (64, 44))), 10 * k, .95, -1), 11, e='-s'); o.rod(curl(spl(X((86, 100), (74, 92), (56, 92), (42, 78))), 11 * k, .95, -1), 11, e='-s')

@item('m-rings', 'd0790', 'mirrors', 'Огледало с кръгове и допрени дъги', 'Mirror with rings and touching arcs', wall=1500, view=(0, 0), tex=0.4)
def f(o):
    k = 1.536; W, H = 414 * k, 577 * k; w, h = 306 * k, 456 * k; frame(o, W, H, 10, 15); frame(o, w, h, 23, 20); frame(o, w - 40, h - 40, 7, 26); pane(o, w - 46, h - 46, -6, 24); cx, cy = (W + w) / 4, (H + h) / 4; gx, gy = (W - w) / 4 - 4, (H - h) / 4 - 4
    for sx in (1, -1):
        for sy in (1, -1):
            with o.at(sx * (cx - 1), sy * (cy - 1)): o.hoop(min(gx, gy) - 1, 8, 13)
    def chain(L, n, c, g):      # arcs off the outer bar and off the frame that meet back to back
        p = L / n
        for i in range(n):
            t = np.linspace(-.5, .5, 17)
            for s in (1, -1): o.rod(np.c_[(i + .5 - n / 2 + t) * p, c + s * (3.6 + (g - 2) * (1 - np.sqrt(1 - (1.9 * t) ** 2)) / .688)], 7.5, 12)
    for _ in o.both('y'): chain(w - 2, 3, cy, gy)
    for _ in o.spin(2, 90): chain(h - 2, 5, cx, gx)

@item('m-crown', 'd0793', 'mirrors', 'Широко огледало с корона от волути', 'Wide mirror with a crown of scrolls', '8017', wall=1500, view=(0, 0), tex=0.6, patina=('#7a5228', .6, .8))
def f(o):
    k = 1300 / 378; X = px(199, 189, k); a, b = X((36, 130))[0], X((362, 309))[0]; c = (a + b) / 2; W, H = b[0] - a[0], a[1] - b[1]
    with o.at(c[0], c[1]):
        frame(o, W, H, 26, 16); frame(o, W - 2, H - 2, 7, 24); frame(o, W - 38, H - 38, 7, 24); pane(o, W - 46, H - 46, -6, 22)
        if o.rich:      # the beaded moulding between both edges
            for L, v, t in ((W - 26, H / 2 - 13, 0), (H - 26, W / 2 - 13, 90)):
                for s in (1, -1):
                    with o.at(rz=t): [o.k.lathe([(5.5, -1), (4.4, 2.6), (.1, 4.2)], (x, s * v, 7), (0, 0, 1), seg=6) for x in np.linspace(-L / 2, L / 2, int(L / 15))]
    o.traced('m-crown', 9)
    for y, s in ((30, 1), (92, 1.1)):      # the cast lilies
        p = X((199, y))[0]
        with o.at(p[0], p[1]):
            with o.tf(S(s, s, s)):
                o.leafat((0, -12, 3), 90, 54, 19, curl=.1); o.lathe([(.1, -5), (5, -3), (6, 0), (4, 4), (.1, 9)], (0, 44, 3)); o.band((0, -12, 0), 11, 5, 8); o.lathe([(4, -40), (7, -30), (5, -18), (7, -14)])
                for _ in o.both(): o.rod(spl([(3, -10), (9, 4), (19, 14), (28, 10), (28, 1), (21, 0)]), 8, 7, e='tk'); o.rod(spl([(3, -16), (10, -24), (18, -23), (20, -16)]), 7, 6, e='tk')

@item('m-hammer', 'd0785', 'mirrors', 'Огледало от кръстосани ковани шини', 'Mirror of crossed hammered bars', wall=1500, view=(0, 0), tex=0.5)
def f(o):
    k = 2.35; pane(o, 186 * k, 148 * k, -9, 0)
    for _ in o.both('y'): hammered(o, (-170 * k, 76 * k, 0), (170 * k, 76 * k, 0), 62, 11, 17, 7, 3, 3)
    for _ in o.both(): hammered(o, (99 * k, -154 * k, 11), (99 * k, 154 * k, 11), 62, 11, 17, 7, 3, 8)

@item('m-twigs', 'd0797', 'mirrors', 'Огледало в гнездо от клони', 'Mirror in a nest of twigs', wall=1500, view=(0, 0), tex=0.9)
def f(o):
    k = 1000 / 220; X = px(122, 117.5, k); c = X((120, 117))[0]
    with o.at(*c): frame(o, 150 * k, 150 * k, 16, 18, 4); pane(o, 146 * k, 146 * k, 0, 22)
    with o.at(*c):
        for j in o.spin(4):      # the nest: long twigs crossing each other at small angles, some of them forked
            g = np.random.RandomState(31 + j)
            for i in range(9):
                x0 = -335 + i * 80 + g.uniform(-22, 22); L = g.uniform(230, 330); a = rad(g.uniform(13, 30)) * (1 if i % 2 else -1); y0 = 402 + g.uniform(-26, 34); b = g.uniform(-34, 34); t = np.linspace(-.5, .5, 9)
                P = np.c_[x0 + t * L * cos(a), y0 + t * L * sin(a) + b * (4 * t * t - .4) + 5 * np.sin(t * 17 + i), np.full(9, (i % 3 - 1) * 11. + 4)]; P[:, 1] = np.maximum(P[:, 1], 350 + 6 * np.abs(P[:, 0] - x0) / L); o.rod(P, 15)
                if i % 3 == 1: q = P[6]; s = 1 if a > 0 else -1; o.rod([q, q + A(30, -s * 20, 2), q + A(62, -s * 52, 3)], 11)
