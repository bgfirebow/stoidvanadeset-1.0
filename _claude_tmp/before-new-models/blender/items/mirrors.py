"""Mirrors."""
from .core import *

@item('m-oval', 'd0714', 'mirrors', 'Овално огледало с две дъги', 'Oval mirror between two bows', '8017', wall=1550, view=(0, 0))
def f(o):
    k = 1.7; o.rod(oval(152 * k, 249 * k, 64), 26, 16); pane(o, 292 * k, 486 * k, -6, 24, oval_=True)
    for _ in o.both(): o.rod(curls(arc(0, 0, 200 * k, 263, 97, 40, ry=293 * k), (17 * k, .95, 1), (17 * k, .95, -1)), 12, e='t')
    for y in (1, -1): o.band((0, y * 283 * k, 0), 15, 9, 9); o.bar((0, y * 283 * k, -4), (0, y * 252 * k, -4), 10)

@item('m-leaf', 'd0712', 'mirrors', 'Овално огледало с венец от листа', 'Oval mirror with a wreath of leaves', '8017', wall=1550, view=(0, 0))
def f(o):
    k = 1.475; o.rod(oval(176 * k, 246 * k, 64), 24, 18); pane(o, 338 * k, 478 * k, -6, 22, oval_=True); o.rod(oval(226 * k, 300 * k, 64), 14, 14)
    n = 14; g = lambda a, t: ((190 + 26 * t) * k * cos(rad(a)), (260 + 32 * t) * k * sin(rad(a)))
    q = np.linspace(0, 360, 113); o.rod([g(a, .5 + .32 * sin(rad(a * 7))) for a in q], 5)
    for a in (90, 180, 270, 0): o.bar(g(a, -.2), g(a, 1.1), 7)
    for i in range(n * 2):
        a = i * 180 / n + 4; p = g(a, .5 + .32 * sin(rad(a * 7))); s = 1 if i % 2 else -1; h = math.degrees(math.atan2(300 * cos(rad(a)), -226 * sin(rad(a)))); r = h + s * 34
        o.leafat((*p, 3), r, 54, 24, curl=.25, mat='steel' if i % 3 else 'metal') if i % 3 or 1 else None
        if i % 3 == 1: u = A(cos(rad(h - s * 40)), sin(rad(h - s * 40))) * 22; o.rod([p, (p[0] + u[0] * .5, p[1] + u[1] * .7), (p[0] + u[0], p[1] + u[1])], 3); o.ball((p[0] + u[0], p[1] + u[1], 0), 5)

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

@item('m-rings', 'd0790', 'mirrors', 'Огледало с кръгове и преплетени дъги', 'Mirror with rings and crossing arcs', wall=1500, view=(0, 0))
def f(o):
    k = 3.83; W, H = 166 * k, 235 * k; w, h = 124 * k, 189 * k; frame(o, W, H, 14, 14); frame(o, w, h, 26, 20); pane(o, w - 40, h - 40, -6, 24); g = (W - w) / 4 - 3; r = (W - w) / 4 - 4
    for _ in o.quad(): o.hoop(r, 8, at=((W + w) / 4, (H + h) / 4, 0))
    def chain(L, n, c):
        p = L / n
        for i in range(n):
            t = np.linspace(-.5, .5, 13); b = g * (1 - (2 * t) ** 2)
            for s in (1, -1): o.rod(np.c_[(i + .5 - n / 2 + t) * p, c + s * b], 7)
    for _ in o.both('y'): chain(w + 16, 4, (H + h) / 4)
    for _ in o.spin(2, 90): chain(h + 16, 7, (W + w) / 4)

@item('m-crown', 'd0793', 'mirrors', 'Широко огледало с корона от волути', 'Wide mirror with a crown of scrolls', '8017', wall=1500, view=(0, 0))
def f(o):
    k = 1300 / 378; X = px(199, 189, k); a, b = X((36, 130))[0], X((362, 309))[0]; c = (a + b) / 2
    with o.at(c[0], c[1]): frame(o, b[0] - a[0], a[1] - b[1], 24, 20); pane(o, b[0] - a[0] - 36, a[1] - b[1] - 36, -6, 22)
    o.traced('m-crown', 9)
    for y, s in ((30, 1), (92, 1.1)): p = X((199, y))[0]; o.spear((p[0], p[1] - 40 * s), (p[0], p[1] + 38 * s), 11 * s, 8); [o.leafat((p[0], p[1] - 22 * s, 0), 90 + v, 40 * s, 14 * s) for v in (62, -62)]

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
