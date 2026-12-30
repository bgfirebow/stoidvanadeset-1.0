"""Ornamental panels and grilles."""
from .props import *

@item('p-lily', 'd1114', 'panels', 'Пано „Сецесион“ с издължени листа', 'Art-nouveau panel with long leaves', view=(-10, 6))
def f(o):
    k = 4.7; X = px(105, 388, k)
    for i, (x, e) in enumerate((((26), (152, 12)), ((32), (156, 30)), ((38), (154, 50)))): d = i * 10; o.rod(spl(X((x, 384), (x, 260), (x + 1, 150 + d), (x + 12, 100 + d), (60 + d * .4, 62 + d * .7), (108, 34 + d * .9), e)), 15, e='-t')
    for y0, y1 in ((206, 232), (340, 372)):
        for i in range(o.k.lod(9, 4)): y = y0 + (y1 - y0) * i / o.k.lod(8, 3); p = X((32, y))[0]; o.box((p[0] - 36, p[1] - 6, -14), (p[0] + 36, p[1] + 6, 14))
    c = X((106, 245))[0]; o.hoop(54 * k, 16, at=(*c, 0)); o.rod(np.r_[X((46, 384)), spl(X((46, 290), (48, 240), (66, 206), (106, 189), (148, 206), (163, 245), (158, 280), (140, 310), (136, 335)))], 16)
    o.rod(curl(spl(X((136, 335), (126, 362), (132, 380), (150, 382), (162, 368))), 14 * k, .5, 1), 15, e='-t'); o.leafat((*X((160, 366))[0], 0), 150, 150, 70, curl=.4)
    for pts, lf, r in ((((106, 298), (110, 262), (88, 246), (68, 230), (66, 214)), (66, 214), 60), (((112, 298), (128, 270), (104, 240), (92, 215), (104, 202)), (104, 204), 25), (((118, 296), (150, 278), (152, 262), (140, 254)), (142, 256), 140), (((98, 298), (86, 276), (120, 250), (140, 228)), (138, 232), 60)): o.rod(spl(X(*pts)), 9, e='-t'); o.leafat((*X(lf)[0], 0), r, 98, 40, curl=.35)
    for y in (350, 372): a, b = X((26, y), (126, y)); o.bar((*a, 0), (*b, 0), 14)
    for x in (66, 88, 110): a, b = X((x, 372), (x, 296)); o.bar((*a, 0), (*b, 0), 11)
    a, b = X((178, 382), (178, 232)); o.bar((*a, 0), (*b, 0), 34, rnd=True); o.lathe([(110, -2), (112, 6), (60, 14), (20, 20)], (*a, 0)); o.lathe([(18, 0), (30, 6), (40, 18), (22, 26)], (*b, 0))
    n = o.k.lod(26, 9); [o.lathe([(18, -6), (25, 0), (18, 6)], (a[0], a[1] + 40 + (b[1] - a[1] - 80) * i / n, 0), seg=o.k.lod(12, 6)) for i in range(n + 1)]; o.rod(spl(X((163, 300), (170, 296), (178, 296))), 12); o.bar((*X((20, 384))[0], 0), (*X((52, 384))[0], 0), 40, 90)

@item('p-balls', 'd1116', 'panels', 'Пано с волути, свързани с топчета', 'Panel of scrolls joined with balls', '7016', view=(0, 0), wall=1400, tex=0.25)
def f(o):
    k = 2.6; X = px(177, 118, k); frame(o, 356 * k, 238 * k, 26, 20)
    o.rod(spl(X((134, 92), (104, 100), (72, 88), (56, 54), (64, 22), (96, 3), (140, 4), (174, 26), (192, 64), (192, 104), (174, 146), (138, 176), (92, 188), (44, 176), (1, 146))), 32, e='t-')
    o.rod(spl(X((322, 118), (300, 90), (264, 76), (230, 84), (207, 112), (204, 146), (216, 172), (242, 184), (268, 172), (276, 150))), 24, e='-t'); o.leafat((*X((268, 168))[0], 0), 52, 105, 52, curl=.4)
    o.rod(spl(X((124, 237), (146, 206), (182, 190), (214, 198), (236, 222), (244, 237))), 26); o.rod(spl(X((226, 1), (270, 38), (312, 92), (336, 160), (342, 237))), 30); o.rod(spl(X((330, 1), (346, 24), (354, 56))), 22)
    for (x, y), a in (((198, 104), 60), ((212, 180), 130), ((142, 178), 40)):
        p = X((x, y))[0]
        with o.at(*p, rz=a): o.lathe([(13, -26), (22, -20), (22, 20), (13, 26)], (0, 0, 0), (1, 0, 0)); [o.ball((s * 10, t * 38, 0), 18) for s in (0,) for t in (1, -1)]

@item('p-transom', 'd1117', 'panels', 'Дъговидно пано с волути и листа', 'Arched transom with scrolls and leaves', view=(0, 0), wall=2300)
def f(o):
    cutsheet(o, 'p-transom', 9)
    for i, q in enumerate(json.load(open(HERE + '/traces/p-transom2.json'))['strokes']):
        if 9 <= q['w'] <= 21 and len(q['p']) > 9: o.rod(P2(q['p']), 13, 18, e='t')
    o.bar((-838, -318, 0), (850, -318, 0), 26, 20)
    for b in blobs('p-transom2'):
        if b['L'] > 220: continue
        if o.phone: L = min(95, max(44, b['L'])); o.leaf((*b['at'], 6), L, L * .55, b['a'], 3, .4); continue
        n = 1 if b['L'] < 70 else 3; u = A(cos(rad(b['a'])), sin(rad(b['a']))); L = max(40, min(62, b['L'] * (.95 if n == 1 else .42)))      # sprays of small fan-shaped leaves
        for i, (f, da) in enumerate(((.12, 0), (-.18, 48), (-.18, -48))[:n]): p = A(*b['at']) + u * b['L'] * (f if n > 1 else -.5); acan(o, p, b['a'] + da, L, L * .95, 14, 3, .22, 6)

@item('p-tall', 'd1118', 'panels', 'Високо пано с геометрични плетеници', 'Tall panel of geometric interlace', view=(0, 0), wall=1300)
def f(o):
    frame(o, 900, 1846, 24, 20); o.traced('p-tall', 18, 14)
    o.lathe([(6, -190), (14, -180), (10, -160), (16, -140), (13, 0), (16, 140), (10, 160), (14, 180), (6, 190)], (0, 0, 14))

@item('p-wide', 'd1119', 'panels', 'Широко пано с примки и правоъгълници', 'Wide panel of loops and rectangles', view=(0, 0), wall=1400)
def f(o):
    frame(o, 1500, 900, 22, 20); o.traced('p-wide', 20, 14, skip=(19, 22, 23, 24))
    for _ in o.quad(): o.rod([(-290, 315), (-660, 315), (-660, 48)], 36, 12)

@item('p-mono', 'd1121', 'panels', 'Квадратно пано с монограм', 'Square panel with a monogram', '8017', view=(0, 0), wall=1400, tex=0.8)
def f(o):
    frame(o, 1000, 1000, 40, 22); Q = [P2(q['p']) for q in json.load(open(HERE + '/traces/p-mono.json'))['strokes']]
    o.traced('p-mono', 10, 16, skip=[i for i, q in enumerate(Q) if abs(q[:, 0]).min() > 440 or (q[:, 1].max() < -300 and abs(q[:, 0]).min() > 280)])
    for _ in o.both(): o.rod([(-480, -440), (-322, -440), (-322, -345), (-405, -345), (-405, -400), (-362, -400)], 10, 16, corner=20)
    for x, y in ((-335, 445), (335, 445), (-445, 335), (445, 335)): o.lathe([(16, -3), (16, 5), (8, 9)], (x, y, 11), (0, 0, 1))

@item('p-lattice', 'd1122', 'panels', 'Пано с диагонална решетка и волути', 'Panel of diagonal lattice and scrolls', '8017', view=(0, 0), wall=1300, tex=0.8)
def f(o):
    W, h = 1800, 560; n = 13; p = W / n; y0, y1 = -h / 2, h / 2
    for y in (y0 - 16, y1 + 16, y1 + 118, y0 - 118): o.bar((-W / 2, y, 0), (W / 2, y, 0), 16, 22)
    for x in (-W / 2, W / 2): o.bar((x, y0 - 126, 0), (x, y1 + 126, 0), 20, 24)
    r = p * .30
    for i in range(-4, n + 1):
        for s in (1, -1):
            xa = -W / 2 + (i + .5) * p; run = h - 2 * r; a, b = A(s * xa, y0 + r), A(s * (xa + run), y1 - r); lo = max(0, (-W / 2 - xa) / run); hi = min(1, (W / 2 - xa) / run)
            if hi - lo < .06: continue
            P = [a + (b - a) * lo, a + (b - a) * hi]; q = P2(P)
            q = curls(q, (r * .72, .72, -s) if lo == 0 and abs(q[0][0]) < W / 2 - 60 else None, (r * .72, .72, -s) if hi == 1 and abs(q[-1][0]) < W / 2 - 60 else None); o.rod(np.c_[q, np.full(len(q), s * 4.)], 17, 8)
    m = int((h - 2 * r) / (p / 2))
    for j in range(m + 1):
        for i in range(-1, n + 1):
            x = -W / 2 + (i + .5 + j / 2) * p; y = y0 + r + j * p / 2; s = 1
            x = ((x + W / 2) % W) - W / 2
            if abs(x) < W / 2 - 10 and y < y1 - r + 2: o.lathe([(15, 0), (15, 5), (9, 9), (.1, 10)], (x, y, 7), (0, 0, 1), seg=o.k.lod(12, 6))
    for y, s in ((y1 + 67, 1), (y0 - 67, -1)):
        for i in range(24):
            x = -W / 2 + W * (i + .5) / 24
            if i in (4, 14, 23) and s > 0 or i in (0, 9, 19) and s < 0: o.hoop(34, 9, 16, at=(x, y, 0)); continue
            with o.at(x, y - 40 * s): o.rod(curl([(0, 0), (0, s * 34)], 19, 1, 1), 9, 14, e='')

@item('p-grapes', 'd1123', 'panels', 'Овално пано с лоза и грозде', 'Oval panel with vines and grapes', '6005', view=(0, 0), wall=1300)
def f(o):
    W, H = 900, 1700; r = W / 2 - 10; cy = H / 2 - r - 10; o.k.big = 120      # (its many small leaves in a lighter mesh)
    o.rod(np.r_[arc(0, cy, r, 180, 0, 24), arc(0, -cy, r, 0, -180, 24), [(-r, cy)]], 22, 16)
    vines = []
    def stem(x, y, w=5):      # a short curved stalk from the nearest vine to a leaf or bunch
        V = np.concatenate(vines); c = A(x, y); d = np.linalg.norm(V - c + A(0, 14), axis=1); q = V[d.argmin()]; v = c - q; l = np.linalg.norm(v)
        if l > 9: o.rod(spl([q, q + v * .45 + A(-v[1], v[0]) * .16, c]), w, w, e='-t')
    for _ in o.both():
        o.bar((12, -H / 2 - 40, 0), (12, H / 2 - 10, 0), 11, 14)
        for P in (((14, -740), (40, -560), (150, -380), (300, -220), (380, -40), (330, 140), (190, 300), (90, 440), (130, 600), (240, 650)), ((14, -500), (90, -330), (240, -60), (250, 120), (150, 260), (30, 400)), ((436, -520), (330, -440), (200, -200), (140, 0), (200, 230), (330, 330), (430, 420)), ((436, 60), (340, 180), (300, 330), (330, 480), (380, 540)), ((20, -760), (150, -700), (300, -620), (380, -520))): q = spl(P); vines.append(P2(q)[:, :2]); o.rod(q, 10, e='t')
        for x, y, a, s in ((90, 740, 60, 96), (180, 640, 20, 100), (290, 560, 330, 90), (70, 560, 120, 80), (380, 430, 20, 86), (250, 440, 200, 84), (110, 330, 150, 84), (350, 260, 300, 90), (200, 200, 60, 92), (410, 90, 90, 80), (100, 120, 200, 84), (300, 30, 340, 96), (170, -60, 110, 96), (390, -120, 300, 84), (80, -180, 60, 80), (270, -190, 210, 96), (380, -330, 20, 92), (170, -330, 140, 90), (300, -440, 330, 100), (90, -470, 100, 80), (210, -560, 250, 96), (360, -590, 350, 80), (110, -660, 200, 84), (240, -720, 300, 84)): o.leaf((x, y, 9), s, s * .94, a, 5, .3); stem(x, y)
        for x, y in ((190, 520), (330, 350), (120, 220), (300, 140), (210, -90), (330, -260), (140, -240), (240, -640), (400, -40)): grapes(o, (x, y, 8), 1.1, 4, 8, .1); stem(x, y + 20)
    for s in (1, -1): o.leaf((0, s * 26, 12), 190, 170, 90 * s, 5, .4)

@item('p-lace', 'd1124', 'panels', 'Дантелено пано, изрязано от плоча', 'Lace panel cut from plate', '8017', view=(0, 0), wall=1300)
def f(o):
    cutsheet(o, 'p-lace', 8); frame(o, 724, 1092, 18, 22)

@item('p-buds', 'd1126', 'panels', 'Пано с извити пръти и листа-пламъци', 'Panel of curved bars and flame-shaped leaves', view=(12, 6))
def f(o):
    n = 5; p = 210; H = 900; W = n * p
    o.bar((-W / 2 - 20, H, 0), (W / 2 + 20, H, 0), 40, 14); o.bar((-W / 2 - 20, 90, 0), (W / 2 + 20, 90, 0), 30, 12)
    for x in (-W / 2 - 10, W / 2 + 10): o.bar((x, 0, 0), (x, H, 0), 26)
    for i in range(n + 1):
        x = -W / 2 + i * p
        if 0 < i < n:
            o.bar((x, 560, 0), (x, H, 0), 12); o.band((x, 560, 0), 15, 9, 11)
            for _ in (0,):
                with o.at(x, 560): [o.rod(curl(spl([(s * 5, 0), (s * 12, 34), (s * 30, 62)]), 13, .8, -s), 8, e='-t') for s in (1, -1)]
        for s in (1, -1):
            if i == 0 and s < 0 or i == n and s > 0: continue
            o.rod(spl([(x + s * 6, 590), (x + s * 8, 560), (x + s * 20, 500), (x + s * 60, 440), (x + s * 92, 380), (x + s * 101, 330), (x + s * 112, 296)]), 12, e='')
    for i in range(n):
        x = -W / 2 + (i + .5) * p; o.bar((x, 90, 0), (x, 330, 0), 13); o.band((x, 328, 0), 21, 10, 12); [o.rod(spl([(x + s * 5, 330), (x + s * 8, 300), (x + s * 20, 268)]), 8, e='-t') for s in (1, -1)]
        P = spl([(x, 330), (x + 12, 390), (x + 18, 440), (x + 4, 500), (x - 14, 540), (x - 22, 590), (x - 14, 640)]); o.rod(P[:20], 10); t = np.linspace(0, 1, len(P)); w = np.interp(t, [0, .25, .45, .62, .8, 1], [5, 8, 24, 25, 13, 1.5])
        sheetgrid(o, lambda u, v: (np.interp(u, t, P[:, 0]) + (v - .5) * 2 * np.interp(u, t, w), np.interp(u, t, P[:, 1]), 6 * (1 - abs(2 * v - 1)) * np.interp(u, t, w) / 24 + 4), o.k.lod(26, 10), 4, 3)

@item('p-column', 'd1115', 'panels', 'Облицовка за колона: три рамки с дърво и аплик', 'Column cladding: three wood-filled frames and a sconce', view=(-16, 2), wall=1300, tex=0.1)
def f(o):
    W, col = 560, '#54371f'
    top = lambda e: np.r_[[(-W / 2 + e, 1010 + e), (W / 2 - e, 1010 + e), (W / 2 - e, 2120 - e), (W / 2 - 62 - e, 2120 - e), (W / 2 - 62 - e, 2190 - e * .6)], [(x, 2190 - e * .6 + 95 * (1 - (x / (W / 2 - 62 - e)) ** 2)) for x in np.linspace(W / 2 - 62 - e, -W / 2 + 62 + e, 21)[1:-1]], [(-W / 2 + 62 + e, 2190 - e * .6), (-W / 2 + 62 + e, 2120 - e), (-W / 2 + e, 2120 - e)]]
    q = top(11); o.rod(np.c_[np.r_[q, q[:1]], np.full(len(q) + 1, 12.)], 22, 14, corner=20); o.plate(top(16), 6, 'wood', col, 4)
    with o.at(0, 880): frame(o, W, 200, 22, 14, 12); o.hoop(38, 12, 10, at=(0, 0, 12)); [o.rod(spl([(s * 262, t * 84), (s * 150, t * 44), (s * 36, t * 14)]), 11, 10) for s in (1, -1) for t in (1, -1)]; o.bar((-W / 2 + 10, 0, 6), (-38, 0, 6), 6); o.bar((38, 0, 6), (W / 2 - 10, 0, 6), 6)
    with o.at(0, 390): frame(o, W, 700, 22, 14, 12); o.box((-W / 2 + 14, -336, 1), (W / 2 - 14, 336, 7), 'wood', col)
    with o.at(0, 1760, 7): o.lathe([(44, 0), (44, 5), (26, 12), (10, 16)], axis=(0, 0, 1)); o.rod(spl([(0, 0, 12), (0, -46, 40), (0, -40, 92), (0, 6, 104)]), 13); o.lathe([(8, 0), (30, 8), (34, 14), (20, 18)], (0, 0, 104)); o.shade([(22, 12), (48, 50), (56, 100), (50, 160), (62, 214)], (0, 0, 104), 2, 'shade', '#ffc26a')
    if o.rich:      # the small turned parts of the lamp, the mitred corners and the pins that hold the frames
        with o.at(0, 1760, 7): o.lathe([(5, 0), (9, 4), (6, 10), (11, 16), (4, 26), (.1, 30)], (0, -8, 104), (0, -1, 0)); hoopring(o, [(56.5, 96), (59, 100), (56.5, 104)], (0, 0, 104)); [o.lathe([(5, 0), (4, 3), (.1, 4)], (x, y, 5), (0, 0, 1)) for x, y in ((0, 34), (0, -34))]
        for x in (1, -1):
            for y in (70, 710, 800, 960, 1040, 1580, 2090): o.lathe([(6, 0), (5, 2.4), (.1, 3.4)], (x * (W / 2 - 11), y, 19), (0, 0, 1))
    with o.at(0, 1760, 7): o.bulb((0, 70, 104), 22)

def tulips(o, P, step=60, s=1, mat='brass'):
    """A garland of cast tulips, each growing out of the one before, along the line P (3D points)."""
    P = P2(P); L = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum()); n = max(1, int(L / step)); Q = res(P, n + 1)
    for a, b in zip(Q[:-1], Q[1:]):
        u = (b - a) / np.linalg.norm(b - a); o.k.raw = True; o.lathe([(4, 0), (13, 24), (12, 50), (4, 42)] if o.phone else [(3, 0), (6, 3), (11, 14), (13, 28), (10, 40), (12, 50), (8, 48), (4, 40)], a, u, mat, seg=5 if o.phone else 11); o.k.raw = False
        w = np.cross(u, A(0, 1, 0)) if abs(u[1]) < .8 else A(0, 0, 1); w /= np.linalg.norm(w); v = np.cross(w, u)
        for k in range(m := 2 if o.phone else 3): h = TAU * k / m + .8; d = v * cos(h) + w * sin(h); o.k.curve(A(a + u * 26 + d * 11, a + u * 42 + d * 11, a + u * 56 + d * 19), 6, 3, n=tuple(d), end=(None, 'taper'), mat=mat)
@item('p-wheels', 'd1120', 'panels', 'Парапетно пано с колела, гирлянди и заоблен край', 'Balustrade panel with wheels, garlands and a rounded end', '8017', view=(-34, 10), tex=0.8, patina=('#8f8270', 0.45, 0.6))
def f(o):
    W, H = 1500, 900; wx = (420, 1080); ys = (H - 8, H - 150, H - 236, 118, 34); o.k.thrift = True; o.k.brass = '#66594a'
    for y in ys: o.bar((0, y, 0), (W, y, 0), 16 if y != ys[1] else 24, 20)
    for x in (0, W): o.bar((x, 0, 0), (x, H, 0), 34 if x == 0 else 22)
    n = 4; p = W / n; bead = lambda q, z, r: (setattr(o.k, 'raw', True), o.lathe([(r * sin(a), -r * cos(a)) for a in np.linspace(.01, pi - .01, 4 if o.phone else 6)], (*q, z), mat='brass', seg=o.k.lod(8, 4, 9), ang=80), setattr(o.k, 'raw', False))
    for i in range(n):      # the frieze under the handrail
        with o.at((i + .5) * p, H - 138):
            for _ in o.both(): o.rod(curl(spl([(2, 6), (40, 20), (78, 66), (104, 102), (128, 114)]), 42, 1.35, -1), 12, 10, e='s-')
        o.bar(((i + 1) * p, H - 138, 0), ((i + 1) * p, H - 16, 0), 8) if i < n - 1 else None
    for y in (H - 193, 76): tulips(o, [(W, y, 0), (8, y, 0)], 70); [o.rose((x, y, 14), 42, 8, 'brass') for x in wx]
    cy, r = 391, 244
    for cx in wx:
        with o.at(cx, cy):
            o.hoop(r, 15, 14); o.hoop(r - 30, 8, 8); o.rose((0, 0, 12), 52, 10, 'brass'); o.k.lathe([(52, 0), (.1, 18)], (0, 0, -12), (0, 0, -1), seg=10, mat='brass') if o.phone else o.rose((0, 0, -12), 52, 10, 'brass')
            for i, _ in enumerate(o.spin(12, 15)): o.bar((36, 0, 0), (r - 6, 0, 0), 10)
            for _ in o.spin(8, 0):      # beaded swags inside the rim
                a = arc(r - 14, 0, 74, 118, 242, 10); o.rod(a, 7, e='t'); m = o.k.lod(9, 3, 11); [bead(q, 7, (7.5 if j % 2 else 9) if o.phone else 6.5 + 6 * sin(pi * (j + .5) / m)) for j, q in enumerate(res(arc(r - 20, 0, 62, 128, 232, 10), m))]
            for s in (1, -1): o.ball((0, s * r, 0), 15, mat='brass')
    def palm(x, y, s):
        with o.at(x, y, 6, rz=0 if s > 0 else 180):
            for a, L in ((0, 108), (24, 100), (-24, 100), (50, 84), (-50, 84), (78, 62), (-78, 62)): o.rod(spl([(0, 0), (sin(rad(a)) * L * .5, cos(rad(a)) * L * .6), (sin(rad(a * 1.12)) * L, cos(rad(a * 1.12)) * L)]), 13, 8, e='-k')
            o.band((0, 0, 0), 18, 9, 11)
            if o.rich:      # the cast fan in front of the bars, and the bud it grows from
                for a, L in ((0, 118), (19, 112), (-19, 112), (38, 100), (-38, 100), (58, 82), (-58, 82)): o.leafat((sin(rad(a)) * 10, cos(rad(a)) * 10, 9), 90 - a, L, 26, curl=.30, mat='brass')
                o.ball((0, 6, 12), 15, mat='brass'); o.rod(curls(spl([(-66, 74), (-40, 12), (0, -14), (40, 12), (66, 74)]), (17, 1.1, 1), (17, 1.1, -1)), 9)
    for x in (W / 2,):
        o.bar((x, 118, 0), (x, H - 236, 0), 12); o.rose((x, cy, 12), 46, 8, 'brass'); o.rose((x, cy, -12), 46, 8, 'brass'); palm(x, cy + 118, 1); palm(x, cy - 118, -1)
        for _ in o.quad(): None
        for s in (1, -1):
            for t in (1, -1): o.rod(curls(spl([(x + s * 14, cy + t * 60), (x + s * 52, cy + t * 108), (x + s * 74, cy + t * 190), (x + s * 120, cy + t * 236)]), None, (22, 1.1, -s * t)), 11, e='-t')
    for m, x0 in ((1, 18), (-1, W - 12)):
        for t in (1, -1):
            f = lambda *P: [(x0 + m * a, cy + t * b) for a, b in P]; o.rod(curls(spl(f((18, 40), (96, 74), (112, 150), (70, 214), (24, 250))), (30, 1.2, m * t), (30, 1.2, -m * t)), 14, 11, e='t'); acan(o, (x0 + m * 100, cy + t * 128), 90 * t if m > 0 else 90 * t, 150, 84, 44 * m * t, mat='brass', z=6)
            if o.rich:      # the big scroll in the corner with its two leaves
                o.rod(curls(spl(f((150, 250), (92, 236), (60, 190), (70, 140))), (24, 1.2, -m * t), (20, 1.1, -m * t)), 12, 11); acan(o, (x0 + m * 44, cy + t * 236), 90 - m * t * 60 if t > 0 else -90 + m * 60, 88, 48, -40 * m * t, mat='brass', z=8); acan(o, (x0 + m * 30, cy + t * 30), 90 * t, 80, 44, -30 * m * t, mat='brass', z=8); o.ball((x0 + m * 74, cy + t * 168, 9), 11, mat='brass')
            o.rod(curl(spl(f((10, 254), (110, 262), (190, 226))), 26, 1.1, -m * t), 11, e='-t')
    R_ = 330; C = lambda t, y: (-R_ * sin(t * pi / 2), y, -R_ + R_ * cos(t * pi / 2)); T_ = np.linspace(0, 1, 15)      # the rounded end: a quarter of a drum
    for y in ys: o.rod([C(t, y) for t in T_], 16 if y != ys[1] else 24, 18, n=(0, 1, 0))
    o.bar(C(1, 0), C(1, H), 24); o.bar(C(.5, H - 150), C(.5, H), 11)
    for y in (H - 193, 76): tulips(o, [C(t, y) for t in np.linspace(.03, .97, 12)], 62)
    v = np.linspace(0, 1, 33); y0, y1 = 118, H - 236
    w = lambda q: .022 + .216 * (.5 - .5 * cos(4 * pi * q))      # two pairs of waving bars; a ball wherever they touch
    for g in (lambda q: .5 - w(q), lambda q: .5 + w(q), w, lambda q: 1 - w(q)): o.rod([C(g(q), y0 + (y1 - y0) * q) for q in v], 12)
    for c, q in ((.25, .25), (.75, .25), (.25, .75), (.75, .75), (.5, 0), (.5, .5), (.5, 1)): o.ball(C(c, y0 + (y1 - y0) * min(.97, max(.03, q))), 14, mat='brass')

def relief(o, name, rx, ry, depth=1.5, t=5):
    """An oval plate whose embossing was read off the photo (traces/<name>.npy: heights in the rectangle around the oval)."""
    q = np.load(f'{HERE}/traces/{name}.npy').astype(float) / 127; H, W = q.shape; nr, na = o.n((118, 420), (46, 140)); r = np.linspace(0, 1, nr + 1)[1:]; a = np.arange(na) * TAU / na; X = np.outer(r, np.cos(a)); Y = np.outer(r, np.sin(a))
    i = ((X + 1) / 2 * (W - 1)).clip(0, W - 1.01); j = ((1 - Y) / 2 * (H - 1)).clip(0, H - 1.01); i0, j0 = i.astype(int), j.astype(int); u, v = i - i0, j - j0; h = (q[j0, i0] * (1 - u) + q[j0, i0 + 1] * u) * (1 - v) + (q[j0 + 1, i0] * (1 - u) + q[j0 + 1, i0 + 1] * u) * v
    P = np.stack([X * rx, Y * ry, t / 2 + h * depth], 2).reshape(-1, 3); m = len(P); k = np.arange(nr - 1)[:, None] * na + np.arange(na)[None]; k2 = np.arange(nr - 1)[:, None] * na + (np.arange(na)[None] + 1) % na; F = np.stack([k.ravel(), (k + na).ravel(), (k2 + na).ravel(), k2.ravel()], 1)
    e = np.arange(na) + (nr - 1) * na; w = (np.arange(na) + 1) % na; back = P[-na:] * A(1, 1, 0) - A(0, 0, t / 2); V = np.r_[P, [[0, 0, t / 2]], back, [[0, 0, -t / 2]]]; b = m + 1 + np.arange(na); b2 = m + 1 + w; c = np.array(lin('#cbc6c1')) * (1 + .55 * np.r_[h.ravel(), 0, np.zeros(na), 0])[:, None]
    o.k.add(V, [F, np.stack([0 * w + m, np.arange(na), w], 1), np.stack([e, b, b2, (nr - 1) * na + w], 1), np.stack([0 * w + m + 1 + na, b2, b], 1)], 'metal', 70, np.clip(c, 0, 1), solid=False)
@item('p-engraved', 'd1125', 'panels', 'Овално пано с гравирано дърво', 'Oval plaque engraved with a tree', '8017', view=(-10, 4), wall=1400, tex=0.3, patina=('#8a7560', 0.35))
def f(o):
    k = 1.55; X = px(961, 832, k); W, H = 1120, 800; frame(o, W, H, 22, 18, -26)
    for i in range(1, 12): x = -W / 2 + W * i / 12; o.bar((x, -H / 2 + 12, -26), (x, H / 2 - 12, -26), 16, 8)
    o.rod(np.c_[oval(296 * k, 206 * k, 72), np.zeros(73)], 14, 20)
    with o.mat('metal', '#cbc6c1'):
        relief(o, 'p-engraved', 290 * k, 200 * k)
        o.rod(np.c_[oval(270 * k, 182 * k, 72), np.full(73, 3.)], 5, 3)
    for x, y in ((765, 682), (1147, 672), (782, 992), (1153, 986)): p = X((x, y))[0]; a = math.degrees(math.atan2(p[1] / (206 ** 2), p[0] / (296 ** 2))); u = A(cos(rad(a)), sin(rad(a))); o.bar((*(p + u * 8), 8), (*(p - u * 20), 8), 22, 6)
    for _ in o.both():      # the branches in the lower corners
        with o.at(z=-14): o.rod(spl([(W / 2 - 30, -H / 2 + 10), (W / 2 - 60, -300), (W / 2 - 120, -220), (W / 2 - 40, -120)]), 12, e='-t'); o.rod(spl([(W / 2 - 70, -290), (W / 2 - 40, -200), (W / 2 - 26, -60), (W / 2 - 40, 20)]), 9, e='-t'); o.leafat((W / 2 - 42, -120, 2), 70, 80, 36); o.leafat((W / 2 - 40, 18, 2), 100, 76, 34)
