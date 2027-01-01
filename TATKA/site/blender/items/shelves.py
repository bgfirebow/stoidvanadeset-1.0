"""Shelves, shelf brackets and étagères."""
from .props import *

@item('s-hooks', 'd1603', 'shelves', 'Стенна етажерка със стъкла и куки', 'Wall rack with glass shelves and hooks', wall=1500, view=(24, 10))
def f(o):
    W, H = 600, 470
    o.bar((-W / 2, H, 0), (W / 2, H, 0), 20, 8); o.bar((-W / 2, 20, 0), (W / 2, 20, 0), 20, 8)
    for _ in o.both(): o.bar((W / 2, 10, 0), (W / 2, H + 10, 0), 20, 8)
    for x in (-150, 0, 150): o.rod([[x, H, 0], [x, -30, 0], [x, -62, 6], [x, -74, 22], [x, -66, 38], [x, -50, 40]], 16, 7, n=(1, 0, 0), e='-t')
    for x in (-W / 2 - 14, W / 2 + 14):
        with o.at(x, ry=-90): o.rod(curls(spl([(168, 400), (150, 320), (112, 230), (98, 150), (112, 85)]), (66, 1.35, 1), (46, 1.2, 1)), 16, 8, e='s')
    for y in (285, 40):
        with o.at(z=98): o.top((W + 20, 184, 26), y + 8, 8)
        for _ in o.both(): o.bar((W / 2 + 6, y - 5, 4), (W / 2 + 6, y - 5, 150), 10)

def ell(o, w, h, bw=20, t=6):
    """The right-angled strap of a bracket; its corner at 0, 0, the wall on the left."""
    o.bar((t / 2, 0, 0), (t / 2, -h, 0), t, bw); o.bar((0, -t / 2, 0), (w, -t / 2, 0), t, bw)
    for y in (.12, .88): o.lathe([(6, 0), (5, 2.5), (.1, 3.5)], (t, -h * y, 0), (1, 0, 0))
PAIR = dict(wall=1600, view=(50, -9), pair=True, note=[('Дървеният рафт в 3D модела НЕ е включен: показан е само за пример', 'The wooden shelf in the 3D model is NOT included: it is shown only as an example')])

@item('s-leaves', 'd1605', 'shelves', 'Конзоли за рафт с клонка и листа, 2 броя', 'Shelf brackets with a leafy branch, set of 2', tex=1, **PAIR)
def f(o):
    def one():
        k = 1.2; ell(o, 250 * k, 246 * k, 22); X = lambda *p: np.array([((x - 38) * k, (40 - y) * k) for x, y in p]); Y = lambda *p: np.array([((y - 40) * k, (38 - x) * k) for x, y in p])
        for F in (X, Y):
            o.rod(spl(F((268, 42), (232, 52), (206, 80), (198, 114), (178, 138), (150, 142), (126, 126), (116, 102), (126, 76), (148, 64))), 10, 12, e='-t')
            o.rod(spl(F((200, 108), (210, 94), (224, 88))), 7, 9, e='-t'); o.rod(spl(F((130, 128), (116, 108), (104, 92))), 7, 9, e='-t')
            for a, b, w in (((146, 64), (200, 66), 34), ((222, 90), (264, 64), 32), ((106, 96), (100, 42), 31)): p, q = F(a, b); v = q - p; o.leafat((*p, 0), math.degrees(math.atan2(v[1], v[0])), float(np.linalg.norm(v)), w * k, curl=.1)
    bracketpair(o, one)

@item('s-rope', 'd1606', 'shelves', 'Конзоли за рафт с усукано въже, 2 броя', 'Shelf brackets with a twisted rope, set of 2', **PAIR)
def f(o):
    def one():
        ell(o, 280, 280, 22, 7); a, b = A(6, -270, 0), A(262, -8, 0); u = (b - a) / np.linalg.norm(b - a); v = A(-u[1], u[0], 0); t = np.linspace(0, 1, 45)
        for s in (0, pi): h = TAU * 3.2 * t + s; o.rod(a + np.outer(t, b - a) + 7.5 * (np.outer(np.cos(h), v) + np.outer(np.sin(h), A(0, 0, 1))), 14)
    bracketpair(o, one)

@item('s-bud', 'd1607', 'shelves', 'Конзоли за рафт с листенца и пристяга, 2 броя', 'Shelf brackets with leaves and a collar, set of 2', **PAIR)
def f(o):
    def one():
        k = 2; ell(o, 280, 280, 22, 7); X = lambda *p: np.array([((x - 5) * k, (5 - y) * k) for x, y in p]); Y = lambda *p: np.array([((y - 5) * k, (5 - x) * k) for x, y in p])
        for F in (X, Y):
            o.rod(spl(F((128, 8), (98, 18), (74, 40), (67, 62), (73, 78), (90, 85), (106, 80), (111, 64))), 12, e='-t'); p, q = F((111, 64), (97, 28)); v = q - p; o.leafat((*p, 0), math.degrees(math.atan2(v[1], v[0])), float(np.linalg.norm(v)), 46, curl=.35)
        with o.at(*X((75, 75))[0], rz=45): o.band((0, 0, 0), 12, 17, 10)
    bracketpair(o, one)

@item('s-volute', 'd1608', 'shelves', 'Конзоли за рафт с преплетени волути, 2 броя', 'Shelf brackets with interlaced scrolls, set of 2', **PAIR)
def f(o):
    def one():
        k = 1.45; ell(o, 252 * k, 250 * k, 26, 9); X = lambda *p: np.array([(u * k, -v * k) for u, v in p]); Y = lambda *p: np.array([(v * k, -u * k) for u, v in p])
        for F, s in ((X, 1), (Y, -1)):
            o.rod(curls(spl(F((52, 14), (38, 40), (46, 78), (72, 108), (108, 120), (148, 110), (178, 78), (180, 42), (164, 16))), (17 * k, 1.05, -s), (29 * k, 1.3, s)), 11, e='t')
            o.rod(curl(spl(F((180, 46), (196, 18), (214, 12))), 15 * k, 1.05, -s), 10, e='-t')
    bracketpair(o, one, D=375)

@item('s-cart', 'd1611', 'shelves', 'Етажерка на колелца с четири рафта', 'Four-shelf rack on wheels', view=(30, 14))
def f(o):
    W, D = 380, 300
    for z in (D / 2, -D / 2):
        for _ in o.both(): o.bar((W / 2, 80, z), (W / 2, 1400, z), 13, rnd=True)
    for x in (W / 2, -W / 2):
        with o.at(x, 1392, ry=-90): [o.rod(spl([(s * D / 2, 0), (s * D / 2, 46), (s * (D / 2 - 18), 82), (s * (D / 2 - 62), 96), (s * (D / 2 - 106), 82), (s * (D / 2 - 124), 46), (s * (D / 2 - 124), 0)]), 13) for s in (1, -1)]      # two round handles side by side, each grown out of a post
        for z in (D / 2, -D / 2):
            with o.at(x, 0, z): o.box((-14, 62, -16), (14, 82, 16)); o.bar((-13, 70, 0), (-13, 30, 14), 5, 24); o.bar((13, 70, 0), (13, 30, 14), 5, 24); o.lathe([(12, -11), (39, -11), (43, -7), (43, 7), (39, 11), (12, 11)], (0, 43, 18), (1, 0, 0), 'gloss', '#6b6a66', o.k.lod(28, 14)); o.lathe([(.1, -17), (9, -16), (9, 16), (.1, 17)], (0, 43, 18), (1, 0, 0), 'metal', '#b9b9b4', 16)
    for y in (140, 640, 1010, 1392):
        for s in (1, -1): o.bar((-W / 2, y, s * D / 2), (W / 2, y, s * D / 2), 6, 30, n=(0, 1, 0)); o.bar((s * W / 2, y, -D / 2), (s * W / 2, y, D / 2), 6, 30, n=(0, 1, 0))
        n = o.k.lod(26, 16)
        for i in range(1, n): t = i / n - .5; o.k.bar([(A(t * W, y - 9, -D / 2), A(t * W, y - 9, D / 2), False)], 5, 3, n=(0, 1, 0))
        n = o.k.lod(20, 12)
        for i in range(1, n): t = i / n - .5; o.k.bar([(A(-W / 2, y - 6, t * D), A(W / 2, y - 6, t * D), False)], 5, 3, n=(0, 1, 0))

@item('s-planks', 'd1623', 'shelves', 'Стелаж с дървени рафтове и извити крака', 'Shelving with wooden boards on arched feet', view=(26, 12))
def f(o):
    W, D = 1500, 340
    for x in (-540, 540):
        for z in (-D / 2 + 45, D / 2 - 45):
            o.bar((x, 46, z), (x, 1500, z), 14, rnd=True)
            with o.at(x, 0, z): o.rod(spl([(-125, 6), (-95, 14), (-50, 38), (0, 48), (50, 38), (95, 14), (125, 6)]), 9, 24, e='f')
        for y in (330, 710, 1090, 1460): o.bar((x, y - 34, -D / 2 + 45), (x, y - 34, D / 2 - 45), 12, 8, n=(0, 1, 0))
    for y in (330, 710, 1090, 1460):
        o.planks(W, D, y, 28, 2, 0, '#5c3520')
        for z in (-60, 60): o.box((-90, y - 34, z - 14), (90, y - 28, z + 14))

@item('s-glass', 'd1626', 'shelves', 'Етажерка със стъкла и къдрави страни', 'Étagère with glass shelves and scroll sides', view=(26, 14))
def f(o):
    W, D, T, top = 680, 320, 1310, 1690; k = W / 250
    for s in (1, -1):
        o.bar((s * W / 2, 0, D / 2), (s * W / 2, T, D / 2), 16); o.bar((s * W / 2, 0, -D / 2), (s * W / 2, top, -D / 2), 16)
        with o.at(s * W / 2, 0, 0, ry=-90):      # one long S on every tier; above the top shelf it leans on the back post alone
            for y in (130, 520, 910): o.rod(spl([(6, y + 284), (30, y + 276), (64, y + 290), (62, y + 330), (14, y + 350), (-58, y + 334), (-92, y + 280), (-46, y + 212), (40, y + 142), (66, y + 86), (26, y + 48), (-44, y + 54), (-70, y + 96), (-36, y + 124), (-4, y + 104)]), 9, 9, e='k')
            o.rod(spl([(-132, T + 300), (-112, T + 302), (-108, T + 326), (-130, T + 342), (-148, T + 326), (-148, T + 280), (-96, T + 200), (-4, T + 132), (48, T + 72), (28, T + 20), (-40, T + 10), (-84, T + 48), (-62, T + 84), (-26, T + 70), (-36, T + 46)]), 9, 9, e='k')
    o.bar((-W / 2, top, -D / 2), (W / 2, top, -D / 2), 16)
    for y in (130, 520, 910, T):
        for s in (1, -1): o.bar((-W / 2, y - 8, s * D / 2), (W / 2, y - 8, s * D / 2), 16); o.bar((s * W / 2, y - 8, -D / 2), (s * W / 2, y - 8, D / 2), 16)
        o.top((W - 20, D - 20), y + 2, 8)
    with o.at(0, top + 6, -D / 2):
        for s in (1, -1): o.rod(spl([(s * x * k, y * k) for x, y in ((116, 18), (109, 19), (106, 32), (117, 41), (128, 31), (125, 13), (109, 4), (90, 13), (73, 42), (54, 62), (32, 66), (10, 53), (2, 28), (9, 7), (26, 4), (38, 17), (34, 33), (21, 32), (20, 22))]), 11, 11, e='k')

@item('s-corner', 'd1621', 'shelves', 'Ъглова етажерка с къдрави подпори', 'Corner étagère with scroll braces', view=(0, 14))
def f(o):
    dirs = (-45, -135)        # the two walls run forwards from the corner post (0, 0) to the right and to the left
    def shelf(R_, y, n, rim=12):
        q = sect(R_)
        with o.hor(y): o.rod(q[1:-1], rim, rim); [o.bar((0, 0), tuple(q[i]), rim) for i in (1, -2)]; [o.rod(np.c_[np.cos(np.radians(np.linspace(227, 313, 12))), np.sin(np.radians(np.linspace(227, 313, 12)))] * R_ * i / n, 6) for i in range(2, n)]
    shelf(560, 230, 10, 14); shelf(560, 790, 10, 14); shelf(330, 1250, 7); shelf(185, 1560, 4); o.bar((0, 0, 0), (0, 1780, 0), 16); o.foot(0, 0, 13)
    with o.at(0, 0, 0):
        for a in (45, 135):
            with o.at(ry=-a):          # local x runs along the wall
                o.bar((560, 0, 0), (560, 795, 0), 16); o.foot(560, 0, 13); o.bar((185, 230, 0), (185, 1780, 0), 14); o.bar((0, 1774, 0), (185, 1774, 0), 12)
                for i in range(12): o.bar((0, 300 + i * 118, 0), (185, 300 + i * 118, 0), 5, rnd=True)
                for y, h, x1, r in ((790, 430, 500, 58), (1250, 270, 345, 46), (230, 500, 505, 60)):      # a straight brace that ends in a scroll on the shelf, a second scroll riding on it, small ones below the rim
                    o.rod(curls(spl([(194, y + h), (230, y + h * .70), (x1 - r * 1.55, y + r * 1.5), (x1 - r * .55, y + 12)]), None, (r, 1.35, 1)), 10, e='-t')
                    T = A(x1 - r * 1.55, y + r * 1.5); u = T - A(230, y + h * .70); u /= np.linalg.norm(u); v = A(-u[1], u[0]); o.rod(curls(spl([T + u * r * .3 + v * 3, T - u * r * .7 + v * r * .14, T - u * r * 1.5 + v * r * .42]), None, (r * .6, 1.2, -1)), 9, e='-t')
                    if y > 300: x2 = 552 if y < 900 else 322; o.rod(curls(spl([(x2 - 6, y - 92), (x2 - 14, y - 50), (x2 - 48, y - 18), (x2 - 96, y - 14)]), (20, 1.1, -1), (24, 1.1, 1)), 8, e='t')
                o.rod(curls(spl([(204, 1700), (214, 1670), (225, 1640)]), (30, 1.1, -1), (34, 1.1, -1)), 8, e='t')
                with o.at(0, 1780): o.rod(curls(spl([(10, 60), (48, 96), (92, 66), (128, 20), (176, 12), (206, 40)]), (34, 1.15, 1), (28, 1.15, 1)), 10, e='t')
    o.bar((0, 0, 560), (0, 230, 560), 14); o.foot(0, 560, 12)

@item('s-baker', 'd1619', 'shelves', 'Висок рафт с арка и цветни мотиви', 'Tall baker’s rack with an arch', '8017', view=(26, 12), tex=.4, patina=('#a58a55', .7, .8))
def f(o):
    W, D, T = 700, 330, 1450
    for y in (150, 560, 1000, T): grate(o, W, D, y, 9, 14, 6)
    for s in (1, -1):
        for z in (-D / 2, D / 2): o.bar((s * W / 2, 0, z), (s * W / 2, T + (384 if z < 0 else 120), z), 15, rnd=True); o.foot(s * W / 2, z, 13)
        o.bar((s * W / 2, 0, -D / 2 + 26), (s * W / 2, T + 340, -D / 2 + 26), 9, rnd=True); o.ball((s * W / 2, T + 390, -D / 2), 10)
        with o.at(s * W / 2, 0, 0, ry=-90):
            o.bar((16, 150, 0), (16, T + 150, 0), 8, rnd=True)
            for y in (355, 780, 1225):      # a four-leaf of two C-scrolls on the middle rod
                for t in (1, -1): cee(o, (16 + t * 46, y + 54), (16 + t * 46, y - 54), 46, -20 * t, 8)
                o.band((16, y, 0), 14, 7, 7)
            o.rod(spl([(D / 2, T + 110), (D / 2, T + 150), (D / 2 - 20, T + 186), (D / 2 - 62, T + 190), (D / 2 - 84, T + 156), (D / 2 - 66, T + 126), (D / 2 - 40, T + 138), (D / 2 - 46, T + 158)]), 11, 11, e='-k'); ess(o, (-D / 2 + 76, T + 334), (D / 2 - 130, T + 232), 44, 9, -1, 36); o.rod(spl([(-D / 2, T + 380), (-D / 2 + 50, T + 392), (-D / 2 + 110, T + 360), (-D / 2 + 150, T + 296), (D / 2 - 90, T + 216), (D / 2 - 30, T + 192)]), 9, 9)
    with o.at(0, T, -D / 2):
        o.rod(spl([(-W / 2, 350), (-W / 2 + 14, 384), (-226, 436), (-110, 464), (0, 472), (110, 464), (226, 436), (W / 2 - 14, 384), (W / 2, 350)]), 13)
        for x in (-182, 0, 182): o.bar((x, -1300, 0), (x, 206 if x else 330, 0), 9, rnd=True)
        for s in (1, -1): cee(o, (s * 62, 386), (s * 62, 262), 58, -24 * s, 10); ess(o, (s * 176, 258), (s * 282, 190), 44, 10, -s, 56); o.rod(spl([(s * 232, 272), (s * 290, 262), (s * (W / 2 - 4), 236)]), 8)
        o.band((0, 324, 0), 18, 9, 9)
def scroll(o, c1, r1, d1, c2, r2, d2, mid=(), w=9, turns=1.3, e='s', q=.24):
    """A line between two spirals: out of the one around c1, through the points `mid`, into the one around c2; it touches both circles. d = the way it turns there (1 = anticlockwise)."""
    c1, c2 = A(*c1), A(*c2); mid = [A(*m) for m in mid]
    def touch(c, r, m, d): v = m - c; L = np.linalg.norm(v); return math.atan2(v[1], v[0]) - d * math.acos(min(.999, r / L))
    at = lambda c, r, h: c + A(cos(h), sin(h)) * r; p2 = mid[-1] if mid else c2; p1 = c1
    for _ in range(12): h1 = touch(c1, r1, mid[0] if mid else p2, d1); p1 = at(c1, r1, h1); h2 = touch(c2, r2, mid[-1] if mid else p1, -d2); p2 = at(c2, r2, h2)
    k = np.linspace(0, 1, max(8, int(turns * 13))); s1 = [at(c1, r1 * q ** ((1 - t) ** 1.1), h1 - d1 * TAU * turns * (1 - t)) for t in k]; s2 = [at(c2, r2 * q ** (t ** 1.1), h2 + d2 * TAU * turns * t) for t in k]
    o.rod(spl(np.r_[s1, A(*mid) if mid else np.zeros((0, 2)), s2], 3), w, e=e)
def ess(o, a, b, r, w=9, s=1, r2=None, **k):
    """An S-scroll whose two spirals lie around a and b; s = which way round."""
    L = float(np.linalg.norm(A(*b) - A(*a))); r2 = r2 or r; f = min(1, .94 * L / (r + r2)); scroll(o, a, r * f, s, b, r2 * f, -s, (), w, **k)
def cee(o, a, b, r, bow, w=9, r2=None, **k):
    """A C-scroll whose spirals lie around a and b; bow > 0: its back is on the left of the way from a to b."""
    a, b = A(*a), A(*b); u = b - a; n = A(-u[1], u[0]) / np.linalg.norm(u); s = 1 if bow > 0 else -1; scroll(o, a, r, -s, b, r2 or r, -s, [(a + b) / 2 + n * s * ((r + (r2 or r)) / 2 + abs(bow) * .4)], w, **k)
def crest(o, W, y, h, r1, r2, w=12, up=True):
    """The top of a rack: two scrolls that lean on each other in the middle and run down to the sides; up: their outer ends roll upwards."""
    for _ in o.both(): c1, c2 = (r1 + w * .6, y + r1 + w * .8), (W / 2 - r2, y + r2 + w / 2); scroll(o, c1, r1, -1, c2, r2, 1 if up else -1, [(r1 * 1.1 + W * .03, y + h), (W * .27, y + h * .72)] if up else [(r1 * 1.1 + W * .03, y + h), (W * .27, y + h * .80), (W / 2 - r2 * 1.3, y + r2 * 2.06)], w)
def acorn(o, x, y, z=0, s=1): o.lathe([(q * s, h * s) for q, h in ((6, 0), (12, 2), (12, 7), (7, 10), (8, 14), (15, 19), (16, 28), (12, 42), (5, 54), (.1, 58))], (x, y, z), seg=o.k.lod(20, 9))
def book(o, x, y, z, n=5, h=200, d=150, seed=0):
    g = np.random.RandomState(seed)
    for i in range(n): w = g.uniform(22, 40); q = h * g.uniform(.82, 1); o.box((x, y, z - d / 2), (x + w - 1, y + q, z + d / 2), 'cloth', ('#5d2a22', '#2f4a63', '#6d5a35', '#3c4a34', '#7a3b2a')[(i + seed) % 5], 2); o.box((x + 3, y + 2, z + d / 2 - 2), (x + w - 4, y + q - 4, z + d / 2 - .4), 'cloth', '#efe6d0', 0); x += w
def oak(o, p, rot, L, W, bend):
    """A deeply cut acanthus leaf: pointed lobes on both sides of a raised rib, its tip bending over."""
    nu, nv, lb = o.n((40, 24, 4.6), (13, 6, 2.6)); U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(-1, 1, nv + 1), indexing='ij'); g = np.linspace(0, 1, 80); a = rad(rot) + rad(bend) * g ** 1.3; C = np.r_[[[0, 0]], np.cumsum(np.c_[np.cos(a), np.sin(a)][:-1] * L / 79, axis=0)]
    k = (U * lb) % 1; cut = .52 + .48 * np.clip(k * 1.7, 0, 1) ** .8 * np.clip((1 - k) * 5, 0, 1); hw = W / 2 * np.sin(np.clip(U * 1.02 + .06, 0, 1) * pi) ** .62 * np.where(U > .93, 1, cut); s = np.clip(U + .13 * np.abs(V) ** 1.3 * (1 - U) - .0 * V, 0, 1); ca = np.interp(s, g, a)
    z = p[2] + W * (.16 * (1 - np.abs(V)) ** 2 + .07 * np.cos(V * 9) * np.abs(V) - .10 * V ** 2) + L * .34 * (1.4 * U ** 2 - 1.5 * U ** 4.2); gridsheet(o, np.stack([p[0] + np.interp(s, g, C[:, 0]) - np.sin(ca) * V * hw, p[1] + np.interp(s, g, C[:, 1]) + np.cos(ca) * V * hw, z], 2), 2, 'steel', 40)
def reed(o, P, w, e=''):
    """Two round bars side by side that look like one grooved bar (computers); one bar on phones."""
    if o.phone: return o.rod(P, w, e=e)
    P = P2(P)[:, :2]; N = norms(P); [o.rod(np.c_[P + N * q * w * .27, np.full(len(P), 0.)], w * .62, rnd=True, e=e) for q in (1, -1)]; o.rod(np.c_[P, np.full(len(P), 0.)], w * .55, w * .5, e=e)
def wicker(o, w, h, d, x=0, y=0, z=0, col='#d9bd77'):
    """A woven drawer standing at x, y (its bottom), z (its middle); shown on request."""
    if not o.phone:
        with o.optional(): return drawer(o, w, h, d, x, y, z, col)
    c = np.array(lin(col)); q = o.k.lod(1, 2)
    def face(p, u, v, W, H):
        p, u, v = A(*p), A(*u), A(*v); n = np.cross(u, v); nx, ny = max(4, int(W / 15 / q)), max(4, int(H / 10 / q)); V, F, C = [], [], []
        for j in range(ny):
            for i in range(nx):
                b = (i + j) % 2; k = len(V); V += [p + u * W * s_ + v * H * t + n * (2.6 if b else .4) for s_, t in ((i / nx, j / ny), ((i + 1) / nx, j / ny), ((i + 1) / nx, (j + 1) / ny), (i / nx, (j + 1) / ny))]; F.append([k, k + 1, k + 2, k + 3]); C += [c * (1.04 if b else .80)] * 4
        o.k.add(np.array(V), [np.array(F)], 'wood', 30, np.array(C), solid=False)
    with o.optional(), o.at(x, y, z):
        o.box((-w / 2 + 3, 3, -d / 2 + 3), (w / 2 - 3, h - 14, d / 2 - 3), 'wood', c * .55)
        face((-w / 2, 8, d / 2), (1, 0, 0), (0, 1, 0), w, h - 18); face((w / 2, 8, -d / 2), (-1, 0, 0), (0, 1, 0), w, h - 18); face((w / 2, 8, d / 2), (0, 0, -1), (0, 1, 0), d, h - 18); face((-w / 2, 8, -d / 2), (0, 0, 1), (0, 1, 0), d, h - 18)
        with o.mat('wood', '#e2c988'):
            for y_, r in ((h - 8, 17), (7, 13)): o.rod([(-w / 2, y_, -d / 2), (w / 2, y_, -d / 2), (w / 2, y_, d / 2), (-w / 2, y_, d / 2), (-w / 2, y_, -d / 2)], r, r, rnd=True, n=(0, 1, 0))
            for a in (1, -1): [o.bar((a * w / 2, 6, b * d / 2), (a * w / 2, h - 8, b * d / 2), 13, rnd=True) for b in (1, -1)]
            o.rod(rect(118, 46, 14) @ np.eye(2, 3) + A(0, h - 54, d / 2 + 4), 10)
        o.box((-55, h - 74, d / 2), (55, h - 34, d / 2 + 3.4), 'gloss', '#24190e')

@item('s-three', 'd1602', 'shelves', 'Три малки поставки на преплетени шини', 'Three small slabs on interwoven straps', wall=1400, view=(-26, 16), tex=0.8, patina=('#9a9a98', 0.6))
def f(o):
    for y in (0, -62): o.bar((-262, y, 44), (262, y, 44), 20, rnd=True)
    with o.at(-262, 0, 0, ry=-90): o.rod(spl([(44, -66), (62, -40), (50, 10), (30, 54), (6, 62), (4, 24), (18, 6)]), 9, 34)
    if o.rich:      # rivets and a second, tighter turn on the big wall scroll
        with o.at(262, 0, 0, ry=-90): o.rod(curl(spl([(80, -40), (104, -30), (112, -6)]), 26, 1.1, 1), 8, 30, e='-t'); [o.lathe([(9, 0), (8, 4), (.1, 7)], (44, q, 18), (0, 0, 1)) for q in (0, -62)]
        [o.lathe([(9, 0), (8, 4), (.1, 7)], (-280, q, 44), (-1, 0, 0)) for q in (0, -62)]
    with o.at(262, 0, 0, ry=-90): o.rod(spl([(44, -76), (30, -30), (44, 24), (86, 44), (124, 20), (118, -26), (80, -40), (30, -34), (4, -30)]), 9, 34)
    for x, top, w, d, t in ((-168, 236, 230, 190, 330), (0, 300, 230, 190, 330), (176, 372, 256, 210, 240)):
        o.box((x - w / 2 - 14, top - 22, 60), (x + w / 2 - 14, top, 60 + d), 'stone', '#8b8c89', 9); o.box((x - w / 2 - 4, top - 32, 70), (x + w / 2 - 24, top - 21, 50 + d), c=4)
        if o.rich:      # the arm weaves around both rods, its tail ends in wide waves
            y = np.arange(-112, -t - 30, -9.); T_ = [(46 + 30 * sin((q + 112) / 96 * TAU) * min(1, .6 + (-112 - q) / 160), q) for q in y]; P = spl([(152, top - 26), (150, top - 56), (130, top - 118), (96, 92), (72, 46), (64, 8), (58, -20), (40, -34), (24, -54), (24, -80), (38, -98), *T_], 4);
            with o.at(x, ry=-90): o.rod(P, 8, 34, e='-t')
            [o.lathe([(5, 0), (4, 2), (.1, 3)], (x + s_ * 34, top - 32, 60 + d / 2), (0, -1, 0)) for s_ in (1, -1)]

@item('s-set', 'd1604', 'shelves', 'Комплект: библиотека, нисък стелаж и маса на два етажа', 'Set: bookcase, low rack and two-tier table', view=(-10, 12), tex=0.5, opt='decor')
def f(o):
    def unit(W, D, H, ys, x, z, ry=0):
        with o.at(x, 0, z, ry=ry):
            for _ in o.four(): o.bar((W / 2, 0, D / 2), (W / 2, H, D / 2), 26, rnd=True); o.foot(W / 2, D / 2, 18, 8); o.lathe([(16, -8), (20, -4), (20, 4), (16, 8)], (W / 2, H, D / 2)); acorn(o, W / 2, H + 4, D / 2, 1.35)
            for y in ys: o.planks(W + 4, D + 4, y, 26, 3, col='#523019'); [o.lathe([(13, -5), (18, -2), (18, 2), (13, 5)], (a * W / 2, y - 30, b * D / 2)) for a in (1, -1) for b in (1, -1)]
    unit(960, 330, 1760, (330, 740, 1150, 1560), 260, -420); unit(860, 330, 820, (330, 600, 790), 760, 120)
    with o.at(-640, 0, 60, ry=38):
        W, D = 940, 860; o.planks(W, D, 330, 28, 5, col='#523019')
        for a, b, H in ((1, 1, 330), (-1, 1, 330), (1, -1, 330), (-1, -1, 800)): o.bar((a * W / 2, 0, b * D / 2), (a * W / 2, H + 20, b * D / 2), 26, rnd=True); o.foot(a * W / 2, b * D / 2, 18); acorn(o, a * W / 2, H + 22, b * D / 2, 1.35)
        with o.at(-W / 2 + 280, 0, -D / 2 + 280): o.planks(560, 560, 780, 26, 3, col='#523019'); [(o.bar((a * 280, 330, b * 280), (a * 280, 800, b * 280), 24, rnd=True), acorn(o, a * 280, 802, b * 280, 1.35)) for a, b in ((1, 1), (-1, 1), (1, -1))]
    if o.rich:
        with o.optional():
            with o.at(260, 0, -420): book(o, -330, 1150, 10, 4, 215, 160, 1); openbook(o, (0, 1150, 20), 300, 200, 10)
            with o.at(760, 0, 120): flat_books(o, (170, 600, 0), 4, 240, 170, 3, ('#4a2016', '#5d3a20', '#6d4a28', '#3a2418', '#54301c')); book(o, -60, 600, -10, 3, 170, 130, 4)
            with o.at(-640, 0, 60, ry=38):
                o.box((60, 330, 60), (380, 338, 300), 'metal', '#24211f', 2)
                with o.mat('metal', '#24211f'): o.rod([(60, 362, 60), (380, 362, 60), (380, 362, 300), (60, 362, 300), (60, 362, 60)], 9, n=(0, 1, 0)); [o.bar((x, 336, z), (x, 362, z), 7) for x in (60, 220, 380) for z in (60, 300)]
                tumbler(o, (150, 338, 160), 90, 32); tumbler(o, (240, 338, 210), 90, 32)

@item('s-porch', 'd1609', 'shelves', 'Кован навес за врата с ажурни конзоли', 'Wrought door canopy with openwork consoles', scene='yard', hang=1950, view=(-24, -12), tex=0.4)
def f(o):
    W, H = 1500, 860; a = np.radians(np.linspace(180, 0, o.k.lod(40, 20) + 1)); E = np.r_[[(-W / 2, 0)], np.c_[np.cos(a) * W / 2, 470 + np.sin(a) * 330], [(W / 2, 0)]]
    ed = lambda y: np.c_[E[:, 0], np.full(len(E), float(y)), E[:, 1]]
    for y, w in ((H, 20), (H + 74, 12)): o.rod(ed(y), w, w, n=(0, 1, 0))
    o.bar((-W / 2, H, 6), (W / 2, H, 6), 20, 12); Q = res(ed(H + 8), 33)
    for i in range(1, 32):      # the crown of palmettes
        d = Q[i + 1] - Q[i - 1]; an = -math.degrees(math.atan2(d[2], d[0]))
        with o.at(*Q[i], ry=an): o.leafat((0, 0, 0), 90, 122, 34, curl=.12); [o.leafat((s * 5, 34, 2), 90 - s * 34, 52, 20, curl=.2) for s in (1, -1)]
    for t in np.linspace(12, 168, 9): c, s = cos(rad(t)), sin(rad(t)); q = E[np.argmin(np.abs(np.degrees(np.arctan2(E[:, 1], E[:, 0])) - t))]; o.rod(spl([(0, H + 96, 10), (q[0] * .5, H + 78, q[1] * .5), (q[0], H + 8, q[1])]), 11)
    o.lathe([(44, 0), (50, 6), (30, 16), (.1, 20)], (0, H + 96, 8), (0, 0, 1))
    with o.hor(H + 30): o.plate(np.c_[E[:, 0] * .985, -E[:, 1] * .985], 4, 'glass')
    for x in (-W / 2, W / 2):
        with o.at(x, 0, 0, ry=-90):
            o.bar((8, -30, 0), (8, H, 0), 18, 14); o.bar((0, H - 6, 0), (470, H - 6, 0), 14); o.rod(curl(spl([(476, H - 10), (470, 620), (410, 430), (290, 250), (150, 110), (60, 20), (24, -24)]), 20, 1, -1), 16, e='-s')
            ess(o, (120, 760), (330, 520), 70, 10, 1); cee(o, (420, 780), (400, 600), 34, 24, 9); ess(o, (70, 600), (190, 370), 56, 10, 1); cee(o, (300, 440), (180, 290), 30, 20, 8); ess(o, (50, 360), (80, 170), 38, 9, 1); o.rod(curl(spl([(20, 60), (50, 90), (70, 130)]), 34, 1.2, 1), 9, e='-s'); cee(o, (230, 800), (360, 800), 28, -34, 8)
            for p, r in (((214, 700), 30), ((104, 470), 26), ((336, 640), 26)): o.rose((*p, 8), r, 8)

    with o.at(0, H - 10, 474 + 326):
        for _ in o.both(): cee(o, (30, -20), (250, -20), 40, -70, 9); ess(o, (300, -26), (500, 20), 24, 8, 1)
    if o.rich:      # collars where the scrolls touch, rivets along the edge of the canopy
        for x in (-W / 2, W / 2):
            with o.at(x, 0, 0, ry=-90): [o.band((*q, 0), 12, 10, 10) for q in ((92, 604), (346, 690), (196, 372), (60, 354), (412, 786))]
        for i in range(4, 156, 4): q = res(ed(H), 161)[i]; o.ball((q[0] * 1.006, H, q[2] * 1.006), 5)

@item('s-stone', 'd1610', 'shelves', 'Кухненски стелаж с каменни плотове и извити крака', 'Kitchen rack with stone tops and cabriole legs', view=(-24, 10), tex=0.5, patina=('#6d7a6e', 0.35))
def f(o):
    W, D, st = 960, 420, '#d8ccb0'; o.box((-W / 2, 838, -D / 2), (W / 2, 866, D / 2), 'stone', st, 5); o.box((-W / 2 + 14, 818, -D / 2 + 12), (W / 2 - 14, 838, D / 2 - 12))
    for w, d, y in ((900, 330, 1330), (860, 270, 1610)): o.box((-w / 2, y - 22, -D / 2), (w / 2, y, -D / 2 + d), 'stone', st, 4); o.rod([(-w / 2, y - 30, -D / 2 + 6), (-w / 2, y - 30, -D / 2 + d - 6), (w / 2, y - 30, -D / 2 + d - 6), (w / 2, y - 30, -D / 2 + 6)], 14, 14, n=(0, 1, 0))
    for _ in o.both():
        for z, m in ((D / 2 - 16, 1), (-D / 2 + 16, -1)):
            P = spl([(W / 2 - 34, 826, 0), (W / 2 + 44, 752, 0), (W / 2 + 86, 612, 0), (W / 2 + 62, 450, 0), (W / 2 - 2, 308, 0), (W / 2 - 52, 172, 0), (W / 2 - 56, 72, 0), (W / 2 - 28, 14, 0), (W / 2 + 12, 5, 0)]); P[:, 2] = z + m * np.interp(P[:, 1], (0, 50, 160, 560, 820), (26, 0, -18, 14, 0)); o.rod(P, 18, e='-k')
        with o.at(z=D / 2 - 14): o.rod(curl(spl([(W / 2 - 40, 600), (W / 2 - 110, 740), (W / 2 - 220, 806), (W / 2 - 300, 800)]), 32, 1.2, 1), 11, e='-s'); o.rod(curls(spl([(150, 806), (96, 780), (50, 806)]), (16, 1.1, 1), (16, 1.1, -1)), 8, e='s')
        with o.at(W / 2 - 40, 0, 0, ry=-90): o.rod(curl(spl([(-D / 2 + 324, 1306), (D / 2 - 120, 1200), (D / 2 - 110, 1040), (D / 2 - 90, 920)]), 30, 1.1, 1), 11, e='-s'); o.rod(curl(spl([(-D / 2 + 262, 1588), (-D / 2 + 290, 1520), (-D / 2 + 296, 1440), (-D / 2 + 310, 1380)]), 20, 1.1, 1), 10, e='-s'); o.rod(curl(spl([(-D / 2 + 262, 1614), (-D / 2 + 200, 1690), (-D / 2 + 60, 1730), (-D / 2, 1760)]), 1, .01), 10)
    sh = np.r_[[(-W / 2 + 90, D / 2 - 90)], spl([(-W / 2 + 90, D / 2 - 90), (-W / 2 + 60, 0), (-W / 2 + 90, -D / 2 + 90)])[1:], spl([(-W / 2 + 90, -D / 2 + 90), (-160, -D / 2 + 70), (0, -D / 2 + 40), (160, -D / 2 + 70), (W / 2 - 90, -D / 2 + 90)])[1:], spl([(W / 2 - 90, -D / 2 + 90), (W / 2 - 60, 0), (W / 2 - 90, D / 2 - 90)])[1:]]
    with o.hor(300): o.plate(sh, 22, 'stone', st); o.rod(np.c_[np.r_[sh, sh[:1]], np.full(len(sh) + 1, -16.)], 12)
    for a in (1, -1): [o.bar((a * (W / 2 - 84), 286, b * (D / 2 - 92)), (a * (W / 2 - 8), 300, b * (D / 2 - 18)), 12, rnd=True) for b in (1, -1)]
    with o.at(0, 0, -D / 2 + 8):
        for i in range(-3, 4): b = i / 3; o.rod(spl([(b * 330, 866), (b * 372, 1010), (b * 400, 1200), (b * 392, 1400), (b * 372, 1580), (b * 396, 1700), (b * 410, 1800 + 34 * (1 - b * b))]), 10)
        o.rod(spl([(-440, 1790), (-220, 1826), (0, 1838), (220, 1826), (440, 1790)]), 13)
        for s in (1, -1): o.rod(spl([(s * (x - 333) * 2.05, 1838 + (100 - y) * 2.05) for x, y in ((377, 76), (364, 74), (361, 56), (381, 45), (400, 60), (398, 86), (372, 98), (345, 90), (332, 64), (335, 32), (354, 12), (388, 12), (432, 30), (484, 46), (530, 40), (562, 54), (566, 84), (545, 104), (516, 95), (510, 70), (526, 53), (545, 61), (542, 77))]), 13, 13, e='k')      # one line from spiral to spiral
        o.band((0, 1838 + 40, 0), 13, 9, 9)
    if o.rich:      # speckled stone, wrapped joints, a fuller apron
        g = np.random.RandomState(2)
        for w, d, y in ((W, D, 866), (900, 330, 1330), (860, 270, 1610)):
            V, F_, C = [], [], []
            for i in range(420): x, z, q, a = g.uniform(-w / 2 + 8, w / 2 - 8), -D / 2 + g.uniform(8, d - 8), g.uniform(1.5, 5), g.uniform(0, 3); K = len(V); V += [(x + q * cos(a + t), y + .3, z - q * .7 * sin(a + t)) for t in (0, 1.6, 3.1, 4.7)]; F_.append([K, K + 1, K + 2, K + 3]); C += [np.array(lin(('#8f8468', '#b5a888', '#6f675a', '#efe8d6')[i % 4]))] * 4
            o.k.add(np.array(V), [np.array(F_)], 'stone', 30, np.array(C), solid=False)
        with o.at(z=D / 2 - 14):
            for _ in o.both(): o.rod(curl(spl([(W / 2 - 120, 806), (W / 2 - 170, 770), (W / 2 - 240, 762)]), 26, 1.2, 1), 9, e='-s'); o.band((W / 2 - 210, 802, 0), 9, 12, 9)
        [o.ball((x, 1846, -D / 2 + 8), 9) for x in (0,)]

@item('s-slim', 'd1612', 'shelves', 'Тясна етажерка с три дървени рафта и арка', 'Slim étagère with three wooden shelves and an arch', view=(-22, 10), opt='decor', tex=0.6)
def f(o):
    W, D, H = 500, 280, 1720; wd = '#75401f'
    for _ in o.both():
        o.bar((W / 2, 0, -D / 2), (W / 2, H, -D / 2), 16); o.bar((W / 2, 0, D / 2), (W / 2, 1350, D / 2), 16); o.foot(W / 2, D / 2); o.foot(W / 2, -D / 2)
        with o.at(W / 2, 0, 0, ry=-90): o.rod(spl([(D / 2, 1346), (D / 2 - 6, 1440), (D / 2 - 50, 1560), (-D / 2 + 60, 1650), (-D / 2, H)]), 12); o.rod(spl([(D / 2, 720), (D / 2 - 10, 800), (D / 2 - 60, 900), (-D / 2 + 50, 980), (-D / 2, 1050)]), 10)
        o.rod(np.r_[[(W / 2 - 110, 1350, -D / 2)], np.c_[arc(W / 2 - 60, 1560, 50, 180, 0, 10), np.full(11, -D / 2)]], 8)
    for y in (150, 760, 1350): o.planks(W + 24, D + 24, y, 24, 2, col=wd); o.rod([(-W / 2, y - 34, D / 2), (W / 2, y - 34, D / 2), (W / 2, y - 34, -D / 2), (-W / 2, y - 34, -D / 2), (-W / 2, y - 34, D / 2)], 14, 14, n=(0, 1, 0))
    with o.at(z=-D / 2):
        o.rod(spl([(-W / 2, H - 4), (-W / 4, H + 58), (0, H + 78), (W / 4, H + 58), (W / 2, H - 4)]), 14); o.rod(spl([(-W / 2, 1040), (-W / 4, 1112), (0, 1134), (W / 4, 1112), (W / 2, 1040)]), 11)
        for x in (-110, 0, 110): o.bar((x, 126, 0), (x, H + (76 if x == 0 else 62), 0), 9, rnd=True)
        for y in (1450, 1640): o.bar((-W / 2, y, 0), (W / 2, y, 0), 9, rnd=True)
    if o.rich:
        with o.optional():
            with o.at(0, 1512, -D / 2 + 60, rx=-10):      # a painted plate: dark rim with dots, flowers in the middle
                g = np.random.RandomState(4); o.lathe([(.1, 0), (90, 2), (104, 8), (150, 20), (154, 24), (150, 26), (100, 14), (.1, 8)], axis=(0, 0, 1), mat='gloss', col='#2f2f52'); o.lathe([(98, 14.8), (.1, 9.6)], axis=(0, 0, 1), mat='gloss', col='#b5735c'); hoopring(o, [(108, 16.4), (112, 17.6), (116, 18.4), (112, 16)], axis=(0, 0, 1), mat='gloss', col='#d8a83c'); hoopring(o, [(96, 14), (99, 16), (103, 16), (100, 13)], axis=(0, 0, 1), mat='gloss', col='#d8a83c')
                [o.lathe([(3.4, 0), (.1, 1)], (131 * cos(a), 131 * sin(a), 22.6), (0, 0, 1), 'gloss', ('#d8a83c', '#b5432f')[i % 2]) for i, a in enumerate(np.arange(0, TAU, TAU / 36))]; leaves(o, [((q * cos(a), q * sin(a), 13 + q * .03), (cos(b), sin(b), 0), (0, 0, 1), 24, 14, ('#7a2f3a', '#4a5a34', '#e0b090', '#8f3a2a')[i % 4]) for i, (q, a, b) in enumerate(zip(g.uniform(0, 76, 70), g.uniform(0, TAU, 70), g.uniform(0, TAU, 70)))], 'oval', 'gloss')
            bowl(o, (30, 760, 10), 138, 142, '#e6d9b4', stripe='#8a9a6a'); hoopring(o, [(134, 116), (138, 122), (138, 134), (134, 132)], (30, 760, 10), mat='gloss', col='#c98a7a'); [fruit(o, (30 + q * cos(a), 760 + y, 10 + q * sin(a)), 52, '#e0762a') for q, a, y in ((66, .4, 150), (66, 2.5, 150), (66, 4.6, 150), (0, 0, 214))]
            [(o.box((x, 150, -50 - t), (x + w, 150 + h, 110), 'cloth', c, 2), o.box((x + 3, 149 + h, -46 - t), (x + w - 3, 150.6 + h, 104), 'cloth', '#e9dfc8', 0), [o.box((x + 2, 150 + h * q, 110), (x + w - 2, 153 + h * q, 111), 'cloth', '#c9a65a', 0) for q in (.14, .72, .86)]) for x, w, h, t, c in ((-236, 34, 265, 0, '#7a2f22'), (-200, 30, 280, 20, '#5a2a1c'), (-168, 24, 240, 10, '#8f7a4a'), (-142, 30, 262, 0, '#6d1f1c'), (-110, 22, 226, 10, '#3a4a3c'))]
        return
    with o.optional():
        with o.at(0, 1512, -D / 2 + 60, rx=-10): o.lathe([(.1, 0), (90, 2), (104, 8), (150, 20), (154, 24), (150, 26), (100, 14), (.1, 8)], axis=(0, 0, 1), mat='gloss', col='#3b3f6b', seg=o.k.lod(48, 20)); o.lathe([(96, 14.6), (.1, 9.4)], axis=(0, 0, 1), mat='gloss', col='#c9806a', seg=o.k.lod(48, 20))
        o.lathe([(50, 0), (58, 8), (120, 100), (124, 116), (116, 116), (54, 20), (.1, 18)], (20, 760, 0), mat='gloss', col='#e6ddc3', seg=o.k.lod(40, 18)); [o.ball((20 + 52 * cos(a), 850 + (22 if i == 3 else 0), 52 * sin(a)), 46, mat='cloth', col='#e2701e') for i, a in enumerate((0.3, 2.4, 4.4))]; book(o, -230, 150, 10, 5, 210)

@item('s-arches', 'd1613', 'shelves', 'Голяма етажерка с арки и места за вино', 'Large étagère with arches and wine racks', '7035', view=(-26, 8), opt='decor', tex=0.3, patina=('#7d7066', 0.95, 0.55))
def f(o):
    from .wineracks import plain
    W, D, H, w = 1300, 380, 2100, 470; R_, r = W / 2, w / 2; st = '#8f8778'
    for z in (D / 2, -D / 2):
        o.rod(np.c_[np.r_[[(-R_, 0)], arc(0, H - R_, R_, 180, 0, 26), [(R_, 0)]], np.full(29, z)], 24); o.rod(np.c_[np.r_[[(-r, 0)], arc(0, 1460 - r, r, 180, 0, 16), [(r, 0)]], np.full(19, z)], 20); [o.foot(x, z, 18) for x in (-R_, R_, -r, r)]
    for x0, x1, y in ((-R_, -r, 1180), (r, R_, 1180), (-R_, -r, 610), (r, R_, 610), (-r, r, 1010), (-r, r, 690), (-r, r, 170)): o.box((x0, y - 20, -D / 2), (x1, y, D / 2), 'stone', st, 4); [o.bar((x0, y - 28, z), (x1, y - 28, z), 16) for z in (D / 2, -D / 2)]; [o.bar((x, y - 28, -D / 2), (x, y - 28, D / 2), 16) for x in (x0, x1)]
    for s in (1, -1):      # waving bars for bottles below the side shelves
        for y in (140, 260, 380, 500):
            x = np.linspace(r, R_, o.k.lod(26, 14)); [o.rod(np.c_[s * x, y - 16 * np.cos((x - r) / (R_ - r) * TAU * 3), np.full(len(x), z)], 8) for z in (D / 2, -D / 2)]
        for i, (k, y) in enumerate(((0, 382), (1, 382), (1, 262), (2, 262), (0, 142), (2, 502))): x = s * (r + (R_ - r) * (k + .5) / 3 + (0)); plain(o, (x, y + 26, -170), (x, y + 26, 130), i)
    for x in (-150, 150): o.bar((x, 1444, -D / 2), (x, H - R_ + (R_ ** 2 - x * x) ** .5, -D / 2), 10); o.bar((x, 1640, -D / 2), (x, 1640, 20), 8); o.bar((x, 1800, -D / 2), (x, 1800, 20), 8)
    for y in (1640, 1720, 1800, 1880): x = np.linspace(-150, 150, o.k.lod(26, 14)); [o.rod(np.c_[x, y - 14 * np.cos((x + 150) / 300 * TAU * 3), np.full(len(x), z)], 7) for z in (-D / 2, 20)]
    for i, (x, y) in enumerate(((-100, 1640), (0, 1640), (100, 1640), (0, 1800), (-100, 1880))): plain(o, (x, y + 26, -200), (x, y + 26, 100), i + 1)
    if o.rich:      # what the photo shows on it
        with o.optional():
            pot(o, (-440, 1180, 0), 74, 110, '#6d5a48', plant=False); bush(o, (-440, 1280, 0), 150, 190, 150, 3, '#4a6b3a', 46, 'ivy', .95); ivy(o, (-440, 1290, 0), 230, 300, 15, 7, '#4f7340', 46, up=.4)
            vase(o, (390, 1180, 10), 390, 80, '#9c1f24', 'slim', 'bottle'); vase(o, (520, 1180, -40), 350, 52, '#a82428', 'slim', 'bottle')
            vase(o, (-20, 1010, 0), 230, 118, '#b5701c', 'flute', 'bottle'); wineglass(o, (170, 1010, 60), 190, 34)
            vase(o, (-500, 610, 0), 400, 92, '#4a2018', 'urn'); [hoopring(o, [(q, y), (q + 2, y + 5), (q, y + 10)], (-500, 610, 0), mat='gloss', col='#b98a3c') for q, y in ((72, 136), (88, 180), (92, 236), (80, 288), (50, 330))]; o.lathe([(40, 0), (52, 8), (34, 34), (12, 48), (14, 62), (.1, 70)], (-500, 1008, 0), mat='gloss', col='#4a2018')
            basketry(o, (-330, 610, 60), 190, 160, 80, '#5a4a30', 1.2, 60, True); heap(o, (-330, 676, 60), 74, 9, 32, ('#e6c62a', '#dcb820', '#eed44a'))
            carton(o, (-10, 690, 0), 210, 250, 170, '#2a1f18', True, 'gloss'); leaves(o, [((-10 + 46 * cos(i * 2.4) * (i / 14), 780 + 46 * sin(i * 2.4) * (i / 14), 87.4), (cos(i), sin(i), 0), (0, 0, 1), 26, 15, ('#b98a3c', '#8f6a2c')[i % 2]) for i in range(14)], 'oval')
            o.lathe([(78, 0), (82, 6), (76, 12), (76, 236), (82, 242), (78, 250), (30, 262), (.1, 264)], (440, 610, 0), mat='metal', col='#4a4540'); [hoopring(o, [(77, y), (80, y + 5), (77, y + 10)], (440, 610, 0), mat='metal', col='#6d665c') for y in range(28, 230, 24)]
            carton(o, (0, 170, 0), 330, 300, 230, '#4a3018', True, 'wood'); [o.box((-140 + 146 * i, 200, 116), (-10 + 146 * i, 370, 120), 'wood', '#8f6a3c', 4) for i in (0, 1)]
        bottle(o, (-30, 1040, 0), (90, 1320, 0), '#15180e', '#1d1d22', '#e8dfc8')

@item('s-bath', 'd1614', 'shelves', 'Стойка за баня с арка и клонки с листа', 'Bathroom stand with an arch and leafy twigs', view=(-30, 10), tex=0.6, patina=('#a8834e', 0.25), opt='decor')
def f(o):
    W, D = 560, 230; H = 1500; BL = dict(mat='brass'); o.k.brass = '#8f7a4c'      # the leaves are bronze in the photo
    for _ in o.both():
        o.bar((W / 2, 0, -D / 2), (W / 2, H, -D / 2), 17, rnd=True); o.rod(spl([(W / 2, 0, D / 2 + 34), (W / 2, 60, D / 2 + 34), (W / 2, 300, D / 2 + 30), (W / 2, 420, D / 2), (W / 2, 520, D / 2), (W / 2, H + 70, D / 2)]), 17); o.ball((W / 2, H + 78, D / 2), 12); o.foot(W / 2, -D / 2); o.foot(W / 2, D / 2 + 34)
        with o.at(W / 2, 0, 0, ry=-90):
            for y0, y1 in ((900, 1500), (420, 900)):
                L, m = y1 - y0, (y0 + y1) / 2; ess(o, (6, y1 - 104), (-6, y0 + 104), 88, 9, 1, turns=.8, q=.7)
                for a, y in ((60, m + L * .20), (-30, m + L * .34), (30, m - L * .34), (-60, m - L * .20)): o.leafat((a * .9, y, 0), 90 + (40 if a > 0 else -40), 66, 34, curl=.2, **BL)
            for y in (900, 1500, 420): o.bar((-D / 2, y, 0), (D / 2, y, 0), 11, rnd=True)
    o.rod(np.c_[arc(0, H, W / 2, 180, 0, 20), np.full(21, -D / 2)], 17)
    for y in (900, 1190): grate(o, W, D, y, 7, 14, 6)
    for z in (D / 2, -D / 2): o.bar((-W / 2, H, z), (W / 2, H, z), 13, rnd=True)
    o.top((W - 16, D - 14, 4), H + 12, 6)
    with o.at(0, 0, -D / 2):
        o.rod(spl([(0, 904), (10, 1040), (-14, 1200), (8, 1400), (0, 1580), (14, 1690)]), 9, e='-t')
        for P, a in ((((4, 1000), (70, 1080), (120, 1180)), 60), (((-6, 1130), (-70, 1200), (-150, 1330)), 120), (((-4, 1300), (60, 1370), (130, 1430)), 40), (((2, 1450), (-90, 1520), (-180, 1590)), 140), (((4, 1480), (70, 1580), (100, 1690)), 60), (((4, 1500), (100, 1550), (200, 1600)), 30)):
            o.rod(spl(P), 7, e='-t'); p = A(*P[2]); o.leafat((*p, 2), a, 74, 40, curl=.25, **BL); q = A(*P[1]); o.leafat((*q, 2), a - 50, 56, 30, curl=.25, **BL)
        o.leafat((14, 1690, 2), 84, 74, 40, **BL)
    if o.rich:
        with o.optional():
            towels(o, (-120, 902, 0), 270, 190, 6, ('#ece8de', '#d3cbbb', '#ece8de', '#b5aa98'), 27); vase(o, (150, 902, 20), 90, 34, '#efe9dc', 'jar'); plates(o, (90, 1192, 0), 4, 92, '#ece6da'); mug(o, (90, 1222, 0), 66, 34, '#ece6da', 200); plates(o, (-120, 1192, 0), 5, 78, '#ece6da')
            pitcher(o, (-120, 1515, 0), 180, 48, '#ece6da', turn=200); flask(o, (220, 1192, 40), 120, 24)

@item('s-mugs', 'd1615', 'shelves', 'Кухненски стелаж с арка и куки за чаши', 'Kitchen rack with an arch and mug hooks', view=(26, 8), opt='decor', tex=0.4)
def f(o):
    W, D, H = 1020, 430, 1900; dz = 260
    for _ in o.both():
        o.bar((W / 2, 0, -D / 2), (W / 2, H, -D / 2), 34); o.bar((W / 2, 0, D / 2), (W / 2, 990, D / 2), 34); o.box((W / 2 - 20, 988, D / 2 - 20), (W / 2 + 20, 998, D / 2 + 20))
        with o.at(W / 2, 0, 0, ry=-90): o.rod(spl([(D / 2 - 14, 960), (D / 2 - 34, 1010), (-D / 2 + dz + 10, 1090), (-D / 2 + dz, 1200), (-D / 2 + dz, 1700)]), 22, 22); o.rod(spl([(-D / 2 + dz, 1690), (-D / 2 + dz - 20, 1790), (-D / 2 + 110, 1850), (-D / 2, 1880)]), 16, 16); ess(o, (-D / 2 + 60, 1800), (-D / 2 + 200, 1730), 26, 9, 1)
        for i in range(1, 4): o.bar((W / 2, 130, -D / 2 + D * i / 4), (W / 2, 880, -D / 2 + D * i / 4), 14)
        for y in (870, 130): o.bar((W / 2, y, -D / 2), (W / 2, y, D / 2), 24)
    o.planks(W + 30, D + 20, 910, 28, 4, col='#9a5f30')
    for z in (D / 2, -D / 2): [o.bar((-W / 2, y, z), (W / 2, y, z), 26) for y in (868, 130)]
    grate(o, W - 20, D - 20, 146, 10, 16, 8)
    for y in (1280, 1690):
        with o.at(z=-D / 2 + dz / 2): grate(o, W, dz, y, 7, 20, 8)
    with o.at(z=-D / 2):
        for k in (0, 1): q = 96 * k; o.rod(spl([(-W / 2, H - 60 - q), (-W * .36, H + 10 - q), (-W * .18, H + 70 - q), (0, H + 90 - q), (W * .18, H + 70 - q), (W * .36, H + 10 - q), (W / 2, H - 60 - q)]), 20, 20)
        for i in range(-3, 4): x = i * 126; t = x / (W / 2); y = H + 42 - 150 * t * t; cee(o, (x - 34, y - 20), (x + 34, y - 20), 19, 36, 8)
        for i in range(-3, 4): x = i * W / 8; o.bar((x, 910, 0), (x, H - 20 - 130 * (x / (W / 2)) ** 2, 0), 12)
        o.bar((-W / 2, 1690, 0), (W / 2, 1690, 0), 16)
    for i in range(6): x = -300 + 120 * i; o.rod(spl([(x, 860, 40), (x, 826, 40), (x, 800, 54), (x, 806, 74), (x, 822, 76)]), 6, e='-k')
    if o.rich:
        with o.optional():
            [mug(o, (-300 + 120 * i, 724, 64), 86, 42, '#ece8df', 90 - 12 * (i % 2)) for i in range(5)]
            pitcher(o, (170, 1280, -80), 200, 60, '#c98a2c', turn=20); plates(o, (170, 1274, -80), 1, 92, '#e9e4d6'); pitcher(o, (20, 1280, -90), 210, 58, '#6d7a52', turn=160); basketry(o, (-160, 1280, -80), 240, 150, 74, '#d8c27a', 1.06); towels(o, (-160, 1330, -80), 210, 120, 1, ('#e6d79a',), 30)
            basketry(o, (300, 926, -20), 320, 240, 190, '#c2a468', 1.03); o.box((150, 1104, -132), (452, 1126, 96), 'wicker', '#b89a5e', 6); plates(o, (-60, 924, -20), 12, 122, '#4f5660')
            basketry(o, (-150, 154, 0), 540, 340, 300, '#cdb585', 1.02); o.box((-424, 448, -176), (124, 470, 176), 'wicker', '#c2a874', 6); flat_books(o, (-190, 472, 0), 4, 330, 230, 2, ('#e2ddd0', '#b9b3a4', '#6d6a62', '#cfc8b6', '#8a4a3a')); basketry(o, (330, 154, 0), 260, 300, 190, '#8a8174', 1.02); flat_books(o, (330, 340, 0), 3, 220, 190, 6)
            plates(o, (30, 1690, -110), 5, 80, '#ece8df'); vase(o, (260, 1690, -100), 210, 108, '#c98a2c', 'round'); bush(o, (260, 1880, -100), 220, 250, 210, 4, '#4f7a34', 40); ivy(o, (260, 1880, -100), 260, 110, 14, 3, '#5a8440', 32, up=.7)
        return
    with o.optional():
        for i in range(4):
            x = -300 + 120 * i
            with o.mat('gloss', '#f2f0ea'): o.rod(np.c_[arc(x + 40, 770, 25, -84, 84, 10), np.full(11, 64.)], 7)
            o.lathe([(26, 0), (34, 4), (40, 40), (42, 84), (38, 84), (34, 10), (.1, 8)], (x, 726, 64), mat='gloss', col='#f2f0ea', seg=o.k.lod(26, 12))
        o.lathe([(40, 0), (64, 30), (78, 90), (50, 150), (44, 190), (52, 200), (46, 200), (38, 186), (.1, 180)], (90, 1280, -80), mat='gloss', col='#d59a2b', seg=o.k.lod(36, 16)); o.lathe([(40, 0), (60, 40), (64, 90), (40, 140), (46, 160), (40, 160), (34, 140), (.1, 136)], (-60, 1280, -80), mat='gloss', col='#6d7f58', seg=o.k.lod(36, 16))

@item('s-volutes', 'd1616', 'shelves', 'Чифт етажерки с големи спирали отстрани', 'Pair of étagères with large side spirals', view=(52, 10), tex=0.7)
def f(o):
    k = 3.15; W = 560
    def unit(cx, lines, leg, ys, tilt):
        X = px(cx, 687, k)
        for x in (-W / 2, W / 2):
            with o.at(x, 0, 0, ry=-90):
                o.bar((0, 0, 0), (0, 1960, 0), 16); o.foot(0, 0); [o.rod(spl(X(*P), 6), 14, 10, e='t') for P in lines]; o.rod(spl(X(*leg)), 16, 12, e='-k')
                for y in ys: a, b = X((cx, y), (cx + 106, y + tilt)); o.bar(a, b, 16); o.bar((a[0], a[1] + 74), (b[0] + (0 if not tilt else 6), b[1] + 74), 7, rnd=True)
        for y in ys:
            a, b = X((cx, y), (cx + 106, y + tilt)); an = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            with o.at(0, (a[1] + b[1]) / 2, (a[0] + b[0]) / 2, rx=-an): o.planks(W - 18, 326, 14, 18, 2, col='#a06a3a'); o.bar((-W / 2, 0, 160), (W / 2, 0, 160), 14); o.bar((-W / 2, 74, 160), (W / 2, 74, 160), 7, rnd=True)
        for y in (656,): a, b = X((cx, y), (cx + 88, y)); [o.bar((x, a[1], a[0]), (x, b[1], b[0]), 9, rnd=True) for x in (-W / 2, W / 2)]
    with o.at(-430, 0, 0): unit(1327, (((1372, 116), (1362, 122), (1356, 110), (1368, 100), (1384, 104), (1390, 118), (1380, 134), (1362, 136), (1340, 126), (1332, 106), (1340, 134), (1366, 170), (1410, 206), (1434, 240), (1430, 274), (1406, 298), (1376, 302), (1344, 286), (1333, 254), (1344, 226), (1370, 216), (1392, 226), (1394, 246), (1380, 252), (1374, 244)), ((1332, 268), (1340, 300), (1384, 334), (1420, 366), (1432, 406), (1418, 440), (1384, 456), (1350, 444), (1332, 412), (1338, 384), (1362, 370), (1388, 378), (1394, 396), (1384, 408), (1372, 402))), ((1408, 464), (1430, 500), (1434, 550), (1420, 610), (1412, 650), (1418, 682), (1432, 684)), (112, 230, 345, 461), 0)
    with o.at(430, 0, 0): unit(1565, (((1596, 120), (1588, 110), (1604, 104), (1608, 122), (1594, 136), (1576, 128), (1570, 108), (1586, 90), (1614, 92), (1632, 116), (1622, 150), (1592, 186), (1570, 226), (1588, 262), (1630, 268), (1660, 244), (1662, 214), (1644, 194), (1620, 200), (1610, 222), (1622, 236), (1634, 226)), ((1574, 240), (1606, 278), (1644, 308), (1656, 342), (1634, 372), (1602, 378), (1574, 358), (1572, 330), (1592, 314), (1612, 322), (1610, 338), (1598, 334)), ((1654, 330), (1640, 370), (1606, 404), (1596, 436), (1614, 464), (1644, 464), (1666, 440), (1660, 414), (1636, 410), (1626, 426), (1636, 438))), ((1650, 476), (1666, 520), (1660, 570), (1648, 620), (1646, 664), (1656, 684), (1666, 678)), (116, 232, 345, 461), 14)

@item('s-waves', 'd1617', 'shelves', 'Стелаж с арка и вълни за бутилки', 'Rack with an arch and waves for bottles', '7016', view=(-20, 10), opt='decor', tex=0.6, patina=('#7d8a88', 0.4))
def f(o):
    from .wineracks import plain
    W, D, H = 620, 330, 1750
    for _ in o.both():
        o.bar((W / 2, 0, -D / 2), (W / 2, H, -D / 2), 15, rnd=True); o.bar((W / 2, 0, D / 2), (W / 2, 1590, D / 2), 15, rnd=True); o.ball((W / 2, 1600, D / 2), 13); o.foot(W / 2, D / 2, 13); o.foot(W / 2, -D / 2, 13)
        with o.at(W / 2, 0, 0, ry=-90):
            for y0, y1 in ((1400, 1570), (170, 470)): m = (y0 + y1) / 2; h = (y1 - y0) / 2; t = np.linspace(0, TAU, o.k.lod(40, 20) + 1); o.rod(np.c_[(D / 2 - 26) * np.sin(2 * t) * .9, m + h * np.cos(t)], 8)
            for y in (1360, 860, 740, 640): o.bar((-D / 2, y, 0), (D / 2, y, 0), 10, rnd=True)
    for y in (150, 880, 1380): grate(o, W, D, y, 8, 13, 6)
    with o.at(z=-D / 2):
        o.rod(spl([(-W / 2, H), (-W * .42, H + 60), (-W * .22, H + 118), (0, H + 134), (W * .22, H + 118), (W * .42, H + 60), (W / 2, H)]), 15); o.bar((0, 150, 0), (0, H + 134, 0), 7, rnd=True)
        for x in (-155, 155): o.bar((x, 150, 0), (x, 1660, 0), 7, rnd=True)
        for y in (H, 1660, 1500, 1010, 330): o.bar((-W / 2, y, 0), (W / 2, y, 0), 8, rnd=True)
        x = np.linspace(-W / 2, W / 2, o.k.lod(60, 30)); o.rod(np.c_[x, 1590 + 34 * np.sin((x / W + .5) * TAU * 4)], 9)
    for y in (740, 640):
        x = np.linspace(-W / 2, W / 2, o.k.lod(60, 30)); [o.rod(np.c_[x, y - 20 * np.cos((x / W + .5) * TAU * 5), np.full(len(x), z)], 9) for z in (D / 2, -D / 2)]
    for i, (c, y) in enumerate(((1, 740), (3, 740), (2, 640), (4, 640))): q = -W / 2 + W * c / 5; plain(o, (q, y + 22, -160), (q, y + 22, 140), i)
    if o.rich:
        with o.optional():
            for y0, x, h, q in ((1380, 150, 250, 56), (880, -120, 200, 58)):      # two striped vases, roses in the lower one
                o.shade([(q * .66, 0), (q * .70, 3), (q, h)], (x, y0, 10), 3, 'gloss', '#e6b43c')
                for i in range(12): a, b = TAU * i / 12, TAU * (i + .45) / 12; o.k.add(np.array([(x + cos(t) * (r_ + .7), y, 10 + sin(t) * (r_ + .7)) for y, r_ in ((y0 + 3, q * .70), (y0 + h - 1, q)) for t in (b, (a + b) / 2, a)]), [np.array([[0, 1, 4, 3], [1, 2, 5, 4]])], 'gloss', 60, '#f5ead0', solid=False)
            flowers(o, (-120, 1070, 10), 200, 125, 17, ('#c2405a', '#d8607a', '#a82f4a'), 34, seed=3); bush(o, (-120, 1070, 10), 90, 110, 60, 5, '#4a6b34', 40)
            flat_books(o, (120, 880, 20), 2, 220, 160, 2, ('#a84a34', '#d8c9a0', '#8a6a3a', '#b5523c', '#5d2a22')); flat_books(o, (-60, 150, 20), 4, 280, 200, 1, ('#a83a2c', '#c9a65a', '#7a2f26', '#3f5a63', '#b5523c'))

@item('s-steps', 'd1618', 'shelves', 'Дълъг стелаж на три стойки с пет рафта', 'Long rack on three uprights with five shelves', view=(34, 14), tex=0.4)
def f(o):
    W, D = 1900, 400
    for x in (-W / 2 + 14, 0, W / 2 - 14): o.bar((x, 0, -D / 2), (x, 2140, -D / 2), 28); o.box((x - 20, 2140, -D / 2 - 20), (x + 20, 2148, -D / 2 + 20)); o.ball((x, 2170, -D / 2), 22)
    for y in (330, 730, 1130, 1530, 1920): o.rod([(-W / 2, y - 14, -D / 2 + 24), (W / 2, y - 14, -D / 2 + 24), (W / 2, y - 14, D / 2), (-W / 2, y - 14, D / 2), (-W / 2, y - 14, -D / 2 + 24)], 14, 28, n=(0, 1, 0)); o.box((-W / 2 + 8, y - 8, -D / 2 + 32), (W / 2 - 8, y, D / 2 - 8), 'glass'); [o.rod([(x, y - 30, -D / 2 + 10), (x, y - 30, D / 2 - 130), (x, y - 20, D / 2 - 8)], 8, 22, n=(0, 1, 0)) for x in (-W / 2 + 14, 0, W / 2 - 14)]
    for x in (-W / 2 + 12, W / 2 - 12): o.bar((x, 0, D / 2 - 12), (x, 316, D / 2 - 12), 24)

@item('s-vino', 'd1620', 'shelves', 'Кула за дванадесет бутилки с волути и листа', 'Tower for twelve bottles with scrolls and leaves', '8017', view=(-38, 10), opt='bottles', tex=0.7, patina=('#b07c5a', 0.45, 0.6))
def f(o):
    from .wineracks import plain, ringat
    W, D, H = 270, 270, 1010
    for _ in o.four(): o.rod(spl([(W / 2, H, D / 2), (W / 2, 600, D / 2), (W / 2, 170, D / 2), (W / 2 + 14, 90, D / 2 + 14), (W / 2 + 90, 0, D / 2 + 90)]), 13, e='-t')
    for z in (D / 2, -D / 2):
        for j in range(6):
            for x in (-66, 66): ringat(o, x, 228 + 132 * j, z, 58, 7)
        o.bar((-W / 2, 160, z), (W / 2, 160, z), 9, rnd=True)
        with o.at(z=z):
            o.rod(spl([(-W / 2, H - 20), (-70, H + 32), (0, H + 46), (70, H + 32), (W / 2, H - 20)]), 10); [cee(o, (s * 118, H - 26), (s * 30, H + 26), 24, -s * 6, 7) for s in (1, -1)]; [o.ball((x, H + 54, 0), 9) for x in (-52, 52)]
            [o.rod(curl(spl([(s * (W / 2 - 4), 60 + 40), (s * 90, 150), (s * 40, 124), (s * 18, 100)]), 16, 1.1, s), 8, e='-s') for s in (1, -1)]; o.ball((0, 88, 0), 9)
    for x in (W / 2, -W / 2):
        with o.at(x, 0, 0, ry=90):
            for s in (1, -1): o.rod(spl([(s * D / 2, H - 30), (s * 60, 860), (s * 10, 690), (s * 10, 560), (s * 50, 400), (s * D / 2, 180)]), 9); cee(o, (s * 16, 690), (s * 16, 560), 28, s * 30, 8); cee(o, (s * 26, 250), (s * 26, 210), 20, s * 18, 7); cee(o, (s * 122, H - 26), (s * 34, H + 20), 24, -s * 6, 7)
            acan(o, (0, 560, 8), 90, 110, 52, 6, z=8); acan(o, (0, 690, 8), 270, 110, 52, 6, z=8); o.rose((0, 625, 12), 20, 6); o.rod(spl([(-D / 2, H - 20), (-70, H + 32), (0, H + 46), (70, H + 32), (D / 2, H - 20)]), 10); o.bar((-D / 2, 160, 0), (D / 2, 160, 0), 9, rnd=True)

    for _ in o.ring(4, 45): R_ = W / 2 * 1.414; o.rod(curls(spl([(8, H + 210), (24, H + 150), (90, H + 106), (180, H + 78), (R_ + 40, H + 30), (R_ + 46, H - 30)]), None, (40, 1.2, -1)), 13, e='-s'); cee(o, (R_ + 6, H - 44), (R_ + 6, H - 100), 16, -22, 8); acan(o, (120, H + 100, 0), -20, 84, 30, 8, z=5); o.rod(curl(spl([(6, H + 150), (8, H + 214), (22, H + 262)]), 22, 1.2, -1), 11, e='-s')
    o.lathe([(10, 0), (20, 30), (16, 90), (8, 120), (4, 160), (.1, 176)], (0, H + 116, 0))
    if o.rich:      # cast grape ornaments on the sides and on the front, bottles as in the photo
        for x in (W / 2, -W / 2):
            with o.at(x, 0, 0, ry=90 if x > 0 else -90):
                for k_, a in ((1, 90), (-1, 270)): acan(o, (0, 625 + k_ * 34, 12), a + 26, 120, 58, 34, z=9); acan(o, (0, 625 + k_ * 34, 12), a - 26, 120, 58, -34, z=9); grapes(o, (0, 625 + k_ * 96, 20), .9, 4, 8)
                o.leaf((0, 628, 22), 84, 80, 90, 5, .35)
        for z, a in ((D / 2, 0), (-D / 2, 180)):
            with o.at(0, 0, z, ry=a): o.leaf((0, H + 14, 6), 62, 58, 270, 5, .3); [o.rod(curl(spl([(q * 14, 78), (q * 60, 92), (q * 104, 60)]), 20, 1.15, q), 8, e='-s') for q in (1, -1)]
        for _ in o.ring(4, 45): acan(o, (30, H + 142, 0), -24, 104, 40, 18, z=7); acan(o, (206, H + 66, 0), -46, 60, 30, 14, z=7)
        o.leaf((0, H + 190, 14), 70, 62, 270, 5, .3); o.leaf((0, H + 190, -14), 70, 62, 270, 5, .3, n=(0, 0, -1))
        A_ = (('#7d6416', '#3a2440', '#efe6cd', 'hock'), ('#1c1410', '#5a1420', '#e0d2ac', 'bordeaux'), ('#15180e', '#2a2f52', '#d9cba6', 'burgundy'), ('#8f7420', '#4a2a4a', '#f0e8d2', 'hock'))
        for i in range(12):
            if i in (1, 9): continue
            x, y = (-66, 66)[i % 2], 228 + 132 * (i // 2); bottle(o, (x, y - 18, -190), (x, y - 18, 110), *A_[(3, 0, 1, 0, 0, 3, 3, 0, 2, 1, 0, 1)[i]])
    else:
     for i in range(12): x, y = (-66, 66)[i % 2], 228 + 132 * (i // 2); plain(o, (x, y - 18, -190), (x, y - 18, 110 + 60), (2, 0, 3, 4, 2, 0, 2, 2, 1, 1, 2, 0)[i]) if i not in (1, 9) else None

@item('s-pagoda', 'd1622', 'shelves', 'Етажерка „Пагода“ с изпъкнали ребра', 'Pagoda étagère with bulging ribs', view=(-18, 12), tex=0.4, opt='decor')
def f(o):
    Y = (110, 610, 1050, 1450, 1820); w = (780, 680, 600, 520, 470); d = (400, 360, 320, 290, 270)
    for y, a, b in zip(Y[:4], w, d):      # shelves of crossing thin bars
        o.rod([(-a / 2, y - 14, -b / 2), (a / 2, y - 14, -b / 2), (a / 2, y - 14, b / 2), (-a / 2, y - 14, b / 2), (-a / 2, y - 14, -b / 2)], 12, 28, n=(0, 1, 0)); n = o.k.lod(int(a / 42), int(a / 60)); m = o.k.lod(int(b / 42), int(b / 60))
        for i in range(1, n): x = -a / 2 + a * i / n; o.k.bar([(A(x, y - 4, -b / 2), A(x, y - 4, b / 2), False)], 14, 3, n=(0, 1, 0))
        for i in range(1, m): z = -b / 2 + b * i / m; o.k.bar([(A(-a / 2, y - 7, z), A(a / 2, y - 7, z), False)], 14, 3, n=(0, 1, 0))
    y, a, b = Y[4], w[4], d[4]; o.rod([(-a / 2, y, -b / 2), (a / 2, y, -b / 2), (a / 2, y, b / 2), (-a / 2, y, b / 2), (-a / 2, y, -b / 2)], 14, 14, n=(0, 1, 0))
    for _ in o.both():
        for j in range(4):
            h = Y[j + 1] - Y[j]
            for i in range(4): t = i / 3 - .5; z0, z1 = t * d[j], t * d[j + 1]; P = spl([(w[j] / 2, Y[j] - 8), (w[j] / 2 + 34, Y[j] + h * .2), (w[j] / 2 + 38, Y[j] + h * .42), (w[j + 1] / 2 + 22, Y[j] + h * .74), (w[j + 1] / 2 - 2, Y[j + 1] - 8)]); o.rod(np.c_[P, np.interp(P[:, 1], (Y[j], Y[j + 1]), (z0, z1))], 9)
            if j < 2:
                for z in (d[j] / 2, -d[j] / 2): o.rod(np.c_[curl(spl([(w[j] / 2 - 6, Y[j] - 2), (w[j] / 2 + 34, Y[j] + (34 if j else -26)), (w[j] / 2 + 60, Y[j] + (20 if j else -40))]), 28, 1.1, -1), np.full(len(curl(spl([(0, 0), (1, 1), (2, 1)]), 28, 1.1, -1)), z)], 9, e='-s')
        for z in (b / 2, -b / 2): o.rod(curl(spl([(a / 2, y), (a / 2 + 24, y + 6), (a / 2 + 30, y + 20)]), 16, 1, 1) @ np.eye(2, 3) + A(0, 0, z), 8, e='-s')
    for _ in o.four(): P = spl([(a / 2, y, b / 2), (a / 2 - 40, y + 40, b / 2 - 20), (90, y + 66, 40), (30, y + 84, 10), (10, y + 96, 4)]); o.rod(P, 9)
    for q in o.ring(6): o.rod(spl([(4, y + 92), (26, y + 120), (28, y + 156), (12, y + 184), (2, y + 190)]), 8)
    o.ball((0, y + 194, 0), 9)
    for j in range(4):      # a slender scroll behind every shelf
        h = Y[j + 1] - Y[j] - 20
        with o.at(0, Y[j], -d[j] / 2):
            for _ in o.both(): o.rod(curls(spl([(0, h * .98), (44, h * .84), (74, h * .62), (46, h * .36), (58, h * .16), (96, h * .06)]), None, (28, 1.2, 1)), 9, e='-s')
    if o.rich:
        with o.optional():
            for y0, w_, h_, dx in ((106, 330, 190, 170), (300, 280, 120, 180)):      # two hampers with lids
                basketry(o, (dx, y0, 20), w_, 230, h_ * .72, '#a8582e', 1.02); o.box((dx - w_ / 2 - 8, y0 + h_ * .72, -100), (dx + w_ / 2 + 8, y0 + h_, 142), 'wicker', '#9c4f28', 10); [o.box((dx + q * w_ * .3 - 9, y0 + h_ * .45, 134), (dx + q * w_ * .3 + 9, y0 + h_, 147), 'cloth', '#3a2016', 1) for q in (1, -1)]
                with o.mat('cloth', '#3a2016'): o.rod(spl([(dx - 50, y0 + h_ + 2, 60), (dx - 34, y0 + h_ + 26, 66), (dx + 34, y0 + h_ + 26, 66), (dx + 50, y0 + h_ + 2, 60)]), 9)
            with o.at(-200, 116, 60, rx=-28): hat(o, (0, 0, 0), 150, '#1f1c1e', '#3a3436')
            bucket(o, (-90, 606, 0), 96, 190, '#4a4a60', False); lavender(o, (-90, 770, 0), 260, 54); vase(o, (-240, 606, 60), 110, 40, '#d8c39a', 'round')
            flat_books(o, (130, 1046, 0), 3, 220, 160, 2, ('#26241f', '#3a2a20', '#2f3436', '#4a2a20', '#26241f')); o.lathe([(.1, 0), (62, 0), (66, 6), (40, 12), (.1, 12)], (130, 1130, 0), mat='metal', col='#5d5548'); o.lathe([(.1, 0), (36, 0), (36, 150), (30, 154), (.1, 146)], (130, 1142, 0), mat='cloth', col='#e08a2c')
            book(o, -190, 1446, 0, 3, 190, 130, 2); vase(o, (-30, 1446, 20), 110, 52, '#8a8f98', 'jar', 'metal'); flowers(o, (-30, 1550, 20), 90, 54, 9, ('#8f86a8', '#b5a8c4'), 16, 'daisy', 3); squash(o, (90, 1446, 30), 46, '#c9862c')

def chest(o, W, D, Hs, bar=15):
    """The frame for woven drawers: Hs = the heights of the compartments, from the floor up."""
    y = 60; Y = [y] + [y := y + h for h in Hs]; T_ = Y[-1]
    for _ in o.four(): o.bar((W / 2, 0, D / 2), (W / 2, T_, D / 2), bar); o.foot(W / 2, D / 2, 12, 6)
    for y in Y:
        for z in (D / 2, -D / 2): o.bar((-W / 2, y - bar / 2, z), (W / 2, y - bar / 2, z), bar)
        for x in (W / 2, -W / 2): o.bar((x, y - bar / 2, -D / 2), (x, y - bar / 2, D / 2), bar)
        if y < T_: [o.bar((s * (W / 2 - 46), y - 6, -D / 2), (s * (W / 2 - 46), y - 6, D / 2), 24, 5, n=(0, 1, 0)) for s in (1, -1)]
    for x in (W / 2, -W / 2):
        for z in (-D / 6, D / 6): o.bar((x, Y[0], z), (x, T_ - 60, z), 10, rnd=True); s = 1 if z > 0 else -1
        with o.at(x, 0, 0, ry=-90): [o.rod(curl(spl([(s * D / 6, T_ - 70), (s * (D / 6 + 4), T_ - 40), (s * (D / 6 + 26), T_ - 16)]), 20, 1.05, -s), 9, e='-s') for s in (1, -1)]
    return Y
@item('s-drawers3', 'd1624', 'shelves', 'Шкафче с три плетени чекмеджета', 'Stand for three woven drawers', view=(24, 12), opt='baskets', tex=0.5)
def f(o):
    W, D = 480, 400; Y = chest(o, W, D, (275, 275, 275))
    for i, y in enumerate(Y[:-1]): wicker(o, W - 34, 246, D - 24, 0, y + 2, (70, 34, 4)[i])
    o.planks(W + 16, D + 16, Y[-1] + 18, 18, 1, col='#d0b06a')
    if o.rich:
        o.box((-W / 2 - 12, Y[-1] + 2, -D / 2 - 12), (W / 2 + 12, Y[-1] + 14, D / 2 + 12), 'wood', '#b8964e', 5)
        with o.optional(): basketry(o, (60, Y[-1] + 18, 10), 300, 200, 84, '#3a2616', 1.12, 60, sides=True); heap(o, (60, Y[-1] + 88, 10), 118, 11, 40, ('#e0a02a', '#d8782a', '#8fa03a', '#e8b83a', '#6d3a4a')); grass(o, (-130, Y[-1] + 60, 0), 260, 170, 60, 4, '#b09a4a', 4); bush(o, (-130, Y[-1] + 70, 0), 110, 190, 130, 6, '#a8924a', 30, 'olive', .3)
@item('s-drawers5', 'd1625', 'shelves', 'Висок стелаж с пет плетени чекмеджета', 'Tall stand for five woven drawers', view=(26, 10), opt='baskets', tex=0.5)
def f(o):
    W, D = 420, 390; Y = chest(o, W, D, (250,) * 5)
    for i, y in enumerate(Y[:-1]): wicker(o, W - 34, 222, D - 24, 0, y + 2, (90, 66, 40, 20, 4)[i])
    o.planks(W + 16, D + 16, Y[-1] + 18, 18, 1, col='#d0b06a')
    if o.rich:
        o.box((-W / 2 - 12, Y[-1] + 2, -D / 2 - 12), (W / 2 + 12, Y[-1] + 14, D / 2 + 12), 'wood', '#b8964e', 5)
        with o.optional():
            y = Y[-1] + 18; pot(o, (0, y, 0), 88, 120, '#8a6a4a', False); bush(o, (0, y + 105, 0), 170, 230, 230, 4, '#5a8a34', 36); ivy(o, (-60, y + 120, 40), 210, 430, 13, 5, '#5f8f3a', 32, (100, 260), up=.5)
            g = np.random.RandomState(3); [bloom(o, (q * cos(a), y + 150 + 170 * sin(e), q * sin(a)), (cos(a), .8, sin(a)), 21, ('#e6d44a', '#f0e68a', '#d8c23a')[i % 3], 'daisy', i) for i, (a, e, q) in enumerate(zip(g.uniform(0, TAU, 34), g.uniform(0, 1.3, 34), g.uniform(110, 175, 34)))]

@item('s-umbrella', 'd1627', 'shelves', 'Стойка за чадъри и списания с големи волути', 'Umbrella and magazine stand with large scrolls', '8017', view=(-24, 14), tex=1, patina=('#a89c8e', 0.5, 0.45))
def f(o):
    k = 1.25; X = px(300, 1352, k); D = 210
    with o.at(z=0):
        o.bar((*X((138, 1352))[0], 0), (*X((138, 880))[0], 0), 18, rnd=True); acan(o, (*X((138, 884))[0], 0), 118, 100, 44, 40, z=0)
        reed(o, spl(X((294, 922), (330, 902), (347, 870), (336, 822), (292, 789), (230, 786), (174, 818), (150, 872), (150, 940), (184, 1010), (240, 1058), (310, 1084), (358, 1086), (382, 1072))), 17, e='k')
        reed(o, spl(X((310, 1094), (380, 1100), (440, 1140), (480, 1204), (488, 1270), (470, 1328), (424, 1364), (360, 1374), (308, 1354), (284, 1310), (290, 1266), (322, 1244), (356, 1252), (374, 1276))), 17, e='-t')
        o.rod(curl(spl(X((312, 1092), (276, 1100), (262, 1122))), 18, 1.1, 1), 12, e='-k'); o.rod(curl(spl(X((140, 1206), (152, 1236), (176, 1242))), 22, 1.2, 1), 12, e='-k')
        reed(o, curl(spl(X((144, 1184), (196, 1168), (246, 1188), (274, 1232), (278, 1282), (254, 1316), (222, 1326))), 46, 1.3, -1), 14, e='-k')
        for x, y in ((138, 896), (312, 1090), (280, 1282), (140, 1196)): o.band((*X((x, y))[0], 0), 15, 13, 13)
        acan(o, (*X((374, 1070))[0], 9), 66, 72, 42, 40, z=9); acan(o, (*X((470, 1180))[0], 9), 210, 76, 40, 30, z=9); acan(o, (*X((200, 1002))[0], 9), -6, 100, 34, 18, z=9)
    x0 = X((138, 0))[0][0]
    for y, x1 in ((1010, 420), (1165, 500)): Y = X((0, y))[0][1]; x1 = X((x1, 0))[0][0]; o.rod([(x0, Y - 34, 0), (x0 + 50, Y, -D * .5), (x1, Y, -D * .5), (x1, Y, D * .5), (x0 + 50, Y, D * .5), (x0, Y - 34, 0)], 11, 11, n=(0, 1, 0))
    a, b = X((140, 0), (500, 0)); a, b = a[0], b[0]
    o.box((a, 22, -D / 2 - 10), (b, 28, D / 2 + 10)); o.rod([(a, 42, -D / 2 - 10), (b, 42, -D / 2 - 10), (b, 42, D / 2 + 10), (a, 42, D / 2 + 10), (a, 42, -D / 2 - 10)], 6, 44, n=(0, 1, 0)); [o.ball((x, 12, z), 14, 12) for x in (a, b) for z in (-D / 2 - 6, D / 2 + 6)]
    if o.rich:      # a second layer on the big leaves, deeply cut and rolled at the tip; hammered tray
        for (x, y), a, L_, w, b in (((292, 908), 118, 120, 90, 30), ((330, 1254), 286, 134, 96, -24), ((470, 1180), 210, 84, 52, 30)):
            oak(o, (*X((x, y))[0], 16), a, L_ * 1.12, w * 1.05, b)
        [o.lathe([(6, 0), (5, 3), (.1, 5)], (x, 42, z), (0, 0, 1 if z > 0 else -1)) for x in np.linspace(a + 20, b - 20, 9) for z in (D / 2 + 13, -D / 2 - 13)]

@item('s-display', 'd1628', 'shelves', 'Търговски стелаж със седем рафта и табели', 'Shop display with seven shelves and boards', view=(-14, 8), tex=0.3, note=[('Надписът върху табелите е пример: правим го по избор', 'The text on the boards is an example: we make it to your choice')], opt='decor')
def f(o):
    W, D, H = 720, 340, 1640; Y = (190, 440, 650, 860, 1070, 1280, 1490)
    for _ in o.both():
        for z in (D / 2, -D / 2): o.rod(spl([(W / 2 + 14, 0, z * 1.15), (W / 2 + 10, 90, z * 1.08), (W / 2, 240, z), (W / 2, 900, z), (W / 2, H - 40, z), (W / 2 - 4, H + 10, z * .6), (W / 2 - 6, H + 30, 0)]), 13)
        o.ball((W / 2 - 6, H + 36, 0), 20)
        for z in (D / 2 * 1.15, -D / 2 * 1.15): o.foot(W / 2 + 14, z, 12, 6)
    for y in Y: grate(o, W, D, y, 9, 12, 6); o.bar((-W / 2, y + 60, -D / 2), (W / 2, y + 60, -D / 2), 6, rnd=True)
    o.rod(spl([(-W / 2 + 6, H + 34), (-W * .40, H + 86), (-W * .24, H + 140), (0, H + 164), (W * .24, H + 140), (W * .40, H + 86), (W / 2 - 6, H + 34)]), 12)
    def board(x, y, z, w, h, *t):
        with o.at(x, y, z): o.box((-w / 2, -h / 2, -6), (w / 2, h / 2, 4), 'cloth', '#1b1c1e', 1); q = 14 if w < 200 else 20; [o.box(a, b, 'wood', '#7d5a3a', 3) for a, b in (((-w / 2 - q, h / 2, -9), (w / 2 + q, h / 2 + q, 9)), ((-w / 2 - q, -h / 2 - q, -9), (w / 2 + q, -h / 2, 9)), ((-w / 2 - q, -h / 2, -9), (-w / 2, h / 2, 9)), ((w / 2, -h / 2, -9), (w / 2 + q, h / 2, 9)))]; [o.text(s_, k, (0, dy, 4.4), 1, 'cloth', '#f3efe4') for s_, k, dy in t]
    board(0, H + 170, 10, 250, 170, ('Магазин', 52, 8), ('вашият надпис', 21, -42))
    for y, t in ((1490, 'лавандула'), (1070, 'зелен чай'), (650, 'върбинка')): board(0, y - 14, D / 2 + 14, 110, 70, (t, 19, -6))
    if o.rich:      # bottles of bath oil, lotions and soaps on every shelf
        with o.optional():
            for j, y in enumerate(Y):
                big = j == 0; n = 5 if big else 9
                for i in range(n):
                    x = (i - (n - 1) / 2) * (W - 90) / (n - 1); z = 40 + 40 * sin(i * 2.1 + j); q = (i * 5 + j * 3) % 7
                    if big and i == 2: carton(o, (x, y, 60), 150, 60, 90, '#efece6'); continue
                    if j in (1, 3, 5) and q in (1, 4): carton(o, (x, y, z), 58, 34, 50, ('#efe9dc', '#d8cbb8', '#cfc4d6')[(i + j) % 3], label='#8a7a68'); continue
                    flask(o, (x, y, z), 190 if big else 132 + 16 * (q % 3), 38 if big else 25, ('#c08838', '#d0a050', '#c9b46a', '#b87f34')[(i + j) % 4], (0, 0, 1, 0, 2, 0, 0)[q] if not big else 0)
                    if not big and i % 2: flask(o, (x + 24, y, z - 90), 150, 24, '#c98f3f', 0)

def scrollback(o, W, y, h, w=11):
    """Two big scrolls side by side that finish a rack's back; W wide, from y upwards."""
    crest(o, W, y, h, h * .28, h * .24, w)
@item('s-trio', 'd1629', 'shelves', 'Три етажерки: две с арка и една ъглова', 'Three étagères: two for a wall and one for a corner', '6005', view=(-12, 10), tex=0.5, patina=('#8aa08f', 0.3), opt='decor')
def f(o):
    def rack(W, col, mat):
        D, d = 380, 240; tp = lambda w, dd, y, z: o.box((-w / 2, y - 18, z - dd / 2), (w / 2, y, z + dd / 2), mat, col, 5)
        for _ in o.both():
            o.bar((W / 2, 0, -D / 2), (W / 2, 1840, -D / 2), 16, rnd=True); o.ball((W / 2, 1850, -D / 2), 12); o.bar((W / 2, 0, D / 2), (W / 2, 900, D / 2), 16, rnd=True); o.ball((W / 2, 910, D / 2), 12); o.foot(W / 2, D / 2, 12); o.foot(W / 2, -D / 2, 12)
            with o.at(W / 2, 0, 0, ry=-90): z = -D / 2; o.rod(curls(spl([(z + d - 26, 1300), (z + d + 8, 1200), (z + d + 24, 1080), (z + D - 50, 960)]), (32, 1.1, -1), (26, 1.05, 1)), 9, e='s'); ess(o, (z + 60, 1520), (z + d - 40, 1410), 34, 9, 1); cee(o, (z + 30, 1700), (z + d - 60, 1650), 30, 40, 9)
            for y in (150, 860): o.bar((W / 2, y - 24, -D / 2), (W / 2, y - 24, D / 2), 12)
            for y in (1330, 1640): o.bar((W / 2, y - 24, -D / 2), (W / 2, y - 24, -D / 2 + d), 12)
        tp(W + 30, D + 20, 160, 0); tp(W + 30, D + 20, 870, 0); tp(W + 30, d, 1340, -D / 2 + d / 2 - 8); tp(W + 30, d, 1650, -D / 2 + d / 2 - 8)
        with o.at(z=-D / 2):
            o.bar((-W / 2, 170, 0), (W / 2, 840, 0), 10, rnd=True); o.bar((W / 2, 170, 0), (-W / 2, 840, 0), 10, rnd=True); [o.bar((-W / 2, y, 0), (W / 2, y, 0), 9, rnd=True) for y in (980, 1090, 1200, 1430, 1530, 1740)]
            scrollback(o, W, 1740, 170, 10)
    with o.at(-860, 0, 0, ry=14): rack(500, '#ece7dc', 'stone')
    with o.at(840, 0, 0, ry=-14): rack(640, '#754627', 'wood')
    with o.at(0, 0, -330):
        for y, R_ in ((160, 640), (700, 600), (1130, 540), (1560, 330)):
            with o.hor(y - 9): o.plate(sect(R_, 14), 18, 'stone', '#ece7dc')
            q = sect(R_, 14)
            with o.hor(y - 26): o.rod(q[1:-1], 10); [o.bar((0, 0), tuple(q[i]), 10) for i in (1, -2)]
        o.bar((0, 0, 0), (0, 2000, 0), 15, rnd=True); o.ball((0, 2010, 0), 13); o.foot(0, 0)
        for a in (45, 135):
            with o.at(ry=-a):
                o.bar((536, 0, 0), (536, 1130, 0), 14, rnd=True); o.foot(536, 0); o.ball((536, 1140, 0), 11); o.rod(curls(spl([(300, 1520), (330, 1400), (420, 1300), (510, 1220), (528, 1150)]), (34, 1.1, -1), None), 10, e='s-'); cee(o, (60, 1190), (250, 1190), 34, 90, 9); o.rod(curl(spl([(8, 1660), (60, 1760), (150, 1730), (250, 1640), (310, 1600)]), 34, 1.2, 1), 10, e='-s'); o.rod(curl(spl([(6, 1800), (20, 1880), (60, 1930)]), 32, 1.25, -1), 9, e='-s')
    if o.rich:
        with o.optional():
            with o.at(-860, 0, 0, ry=14): vase(o, (30, 160, 20), 300, 120, '#8f6238', 'urn', 'stone', True); pot(o, (-60, 870, -60), 62, 100, '#b5653f', False); bush(o, (-60, 960, -60), 80, 110, 80, 3, '#4a6b3a', 30); vase(o, (110, 1340, -90), 170, 44, '#d8d2c4', 'flute'); flat_books(o, (-90, 1340, -90), 2, 170, 130, 1, ('#b9b3a4', '#8a8174', '#d8d2c4', '#6d6a62', '#b9b3a4'))
            with o.at(840, 0, 0, ry=-14): bowl(o, (60, 160, 20), 170, 80, '#7a3f22'); heap(o, (60, 214, 20), 138, 9, 52, ('#e6b82a', '#dca422', '#eac84a')); basketry(o, (-60, 870, 10), 330, 230, 90, '#a8703a', 1.12, 60); heap(o, (-60, 944, 10), 120, 9, 42, ('#c98a3c', '#d8b04a', '#a85a2c')); book(o, 40, 1340, -90, 6, 200, 150, 3); pot(o, (-170, 1340, -90), 48, 80, '#efe9dc', False); bush(o, (-170, 1405, -90), 60, 100, 70, 6, '#5a7a3a', 26); vase(o, (150, 1650, -90), 120, 48, '#c98a2c', 'round'); flat_books(o, (-110, 1650, -90), 2, 190, 140, 4)
            with o.at(0, 0, -330): basketry(o, (0, 160, 260), 230, 170, 110, '#b98a5a', 1.02); o.box((-124, 268, 170), (124, 288, 350), 'wicker', '#a87a4a', 6); flat_books(o, (-60, 700, 300), 2, 230, 170, 5, ('#d8d2c4', '#8a8f98', '#b9b3a4', '#5d6a72', '#e2ddd0')); vase(o, (30, 700, 160), 230, 84, '#efeae0', 'round'); basketry(o, (0, 1130, 230), 240, 170, 90, '#b98a5a', 1.04); flat_books(o, (0, 1222, 230), 2, 210, 150, 3, ('#cfc8b6', '#efe9dc', '#b9b3a4', '#8a8174', '#d8d2c4')); vase(o, (0, 1560, 150), 150, 74, '#e9e4d8', 'urn', 'stone'); bush(o, (0, 1690, 150), 96, 130, 130, 2, '#5a7f3a', 26)

@item('s-yard', 'd1630', 'shelves', 'Стелаж с пет дървени рафта и волути отстрани', 'Rack with five wooden shelves and side scrolls', '8017', scene='yard', view=(-28, 12), tex=0.4, patina=('#8f7358', 0.4))
def f(o):
    W, D, H = 1500, 330, 1900; Y = (330, 690, 1050, 1390, 1690)
    for x in (-W / 2, 0, W / 2): o.bar((x, 0, -D / 2), (x, H + 60, -D / 2), 24, rnd=True); o.ball((x, H + 78, -D / 2), 22); o.foot(x, -D / 2, 18)
    for x in (-W / 2, W / 2):
        o.bar((x, 0, D / 2 - 10), (x, 312, D / 2 - 10), 22, rnd=True); o.foot(x, D / 2 - 10, 16)
        with o.at(x, 0, 0, ry=-90):
            for a, b in zip(Y[:-1], Y[1:]): h = b - a; cee(o, (70, a + 62), (10, b - 100), 48, -110, 12, 40); cee(o, (-D / 2 + 44, a + 50), (-D / 2 + 40, a + h * .56), 28, -20, 9)
            ess(o, (70, Y[-1] + 58), (-80, Y[-1] + 210), 48, 12, 1)
    for y in Y:
        o.planks(W + 40, D, y, 30, 2, col='#7f4a33'); o.rod([(-W / 2, y - 40, -D / 2 + 14), (W / 2, y - 40, -D / 2 + 14), (W / 2, y - 40, D / 2 - 10), (-W / 2, y - 40, D / 2 - 10), (-W / 2, y - 40, -D / 2 + 14)], 18, 18, n=(0, 1, 0))
    if o.rich:      # collars on the side scrolls, screws in the boards
        for x in (-W / 2, W / 2):
            with o.at(x, 0, 0, ry=-90): [o.band((-D / 2 + 30, a + 180, 0), 14, 9, 11) for a in Y[:-1]]
        for y in Y:
            for x in (-W / 2 + 20, 0, W / 2 - 20): [o.lathe([(6, 0), (5, 1.4), (.1, 2)], (x, y, z), mat='metal', col='#4a443c') for z in (-D / 2 + 50, D / 2 - 50)]

@item('s-garden', 'd1631', 'shelves', 'Широк бял стелаж за градина с парапет', 'Wide white garden rack with a railing', '9010', scene='yard', view=(-20, 10), opt='pots', tex=0.4, patina=('#b9a888', 0.4))
def f(o):
    W, D = 2000, 360; Y = (900, 1290, 1650)
    for x in (-W / 2, 0, W / 2):
        o.bar((x, 0, -D / 2), (x, Y[-1], -D / 2), 22); o.rod(spl([(x, 0, D / 2 + 200), (x, 300, D / 2 + 150), (x, 620, D / 2 + 60), (x, Y[0] - 20, D / 2 - 20)]), 20, 20); o.foot(x, D / 2 + 200, 16); o.foot(x, -D / 2, 16)
        with o.at(x, 0, 0, ry=-90):
            for a, b in zip(Y[:-1], Y[1:]): cee(o, (30, a + 74), (30, b - 90), 74, -70, 16); o.rod(spl([(-D / 2, b - 30), (-60, b - 70), (-30, (a + b) / 2), (-60, a + 60), (-D / 2, a + 20)]), 12)
            cee(o, (20, Y[-1] + 60), (20, Y[-1] + 200), 44, -46, 13); o.bar((-D / 2, 330, 0), (D / 2 + 140, 330, 0), 14)
    for y in Y: o.rod([(-W / 2 - 20, y - 9, -D / 2), (W / 2 + 20, y - 9, -D / 2), (W / 2 + 20, y - 9, D / 2), (-W / 2 - 20, y - 9, D / 2), (-W / 2 - 20, y - 9, -D / 2)], 18, 18, n=(0, 1, 0)); [o.bar((-W / 2 - 20, y - 6, -D / 2 + D * i / 9), (W / 2 + 20, y - 6, -D / 2 + D * i / 9), 24, 5, n=(0, 1, 0)) for i in range(1, 9)]
    with o.at(0, 0, D / 2 + 210):      # the low railing in front
        for y, w in ((640, 20), (120, 14)): o.bar((-W / 2, y, 0), (W / 2, y, 0), w)
        n = 22
        for i in range(n + 1):
            x = -W / 2 + W * i / n; o.bar((x, 0 if i % 11 == 0 else 120, 0), (x, 640, 0), 18 if i % 11 == 0 else 11, rnd=True)
            if i % 11: o.lathe([(6, -22), (12, -12), (7, 0), (12, 12), (6, 22)], (x, 400, 0), seg=o.k.lod(14, 8)); o.ball((x, 200, 0), 10)
        for s in (1, -1): o.bar((s * W / 2, 640, 0), (s * W / 2, 640, -190), 16)
    for i, (x, j, r, c) in enumerate(((-820, 2, 90, '#4f6b46'), (-560, 2, 110, '#b5653f'), (-180, 2, 100, '#3c4a34'), (330, 2, 100, '#a3391f'), (760, 2, 110, '#39463a'), (-800, 1, 90, '#b5653f'), (420, 1, 80, '#b5653f'), (800, 1, 80, '#b5653f'), (-420, 0, 80, '#39463a'), (560, 0, 90, '#c07a4e'))):
        with o.optional(): pot(o, (x, Y[j], 0), r, r * 1.5, c, plant=i in ((3, 7, 9)))
    if o.rich:      # the whole display from the photo
        with o.optional():
            tc = ('#b0623c', '#a85a38', '#bd7048', '#9c5236'); wateringcan(o, (-930, Y[2], 10), '#2f4a3c', 160); wreath(o, (100, Y[2] + 120, 0)); pot(o, (100, Y[2], 0), 84, 126, '#8f2f24', False); bush(o, (-180, Y[2] + 140, 0), 150, 230, 170, 5, '#4f7040', 34, 'olive', .3); ivy(o, (330, Y[2] + 130, 0), 170, 170, 12, 4, '#4a6b3a', 34); bucket(o, (560, Y[2], 0), 64, 120, '#6d7a70')
            stackpots(o, (-930, Y[1], 40), 70, 4, tc[0]); stackpots(o, (-640, Y[1], 0), 84, 3, tc[1]); basketry(o, (-460, Y[1], 0), 190, 170, 130, '#8a6a42', 1.1, 70, True); book(o, -210, Y[1], 0, 6, 210, 150, 2); bucket(o, (110, Y[1], 0), 70, 140, '#4f5a50', False); lavender(o, (110, Y[1] + 110, 0), 220, 46, 3); pot(o, (260, Y[1], 30), 66, 100, tc[2], False); bush(o, (260, Y[1] + 90, 30), 90, 120, 90, 8, '#5a7a4a', 28); stackpots(o, (620, Y[1], 20), 72, 3, tc[3]); tins(o, (880, Y[1], 40), 1, 2)
            with o.at(-880, Y[0], -40): plateup(o, (0, 4, -60), 130, '#3f4a34', '#5d6a48'); 
            vase(o, (-740, Y[0], 30), 150, 74, '#3f5a3c', 'jar'); plates(o, (-560, Y[0], 20), 9, 110, '#6d7a4a'); plateup(o, (-250, Y[0] + 4, -80), 120, '#3a4432', '#5a6644'); plates(o, (-240, Y[0], 60), 6, 72, '#ece6da'); mug(o, (-150, Y[0], 90), 78, 38, '#ece6da', 20); bush(o, (60, Y[0] + 110, 0), 120, 150, 120, 9, '#56764a', 30); pot(o, (60, Y[0], 0), 76, 116, '#6d4a34', False); plateup(o, (300, Y[0] + 4, -60), 116, '#b5704a', '#c98a5e'); vase(o, (760, Y[0], 20), 190, 92, '#a85a38', 'urn', 'stone', True); basketry(o, (380, Y[0], 40), 190, 150, 90, '#8f7048', 1.08, 50)
            z = 60      # on the ground behind the railing
            for i, (x, w, h, c) in enumerate(((-760, 300, 220, '#5a4028'), (-380, 340, 260, '#4a3422'), (20, 320, 230, '#6d5030'), (420, 340, 250, '#4f3824'), (780, 260, 210, '#6a4c2e'))): basketry(o, (x, 0, z), w, 240, h, c, 1.1, 60, i % 2 == 0)
            z = D / 2 + 400      # and in front of it
            stackpots(o, (-60, 0, z), 104, 6, tc[1]); stackpots(o, (170, 0, z + 30), 92, 5, tc[2]); stackpots(o, (330, 0, z - 40), 80, 3, tc[0]); pot(o, (-560, 0, z - 30), 130, 190, '#6d3a26', False); bush(o, (-560, 170, z - 30), 210, 330, 260, 7, '#3f5a34', 44); basketry(o, (20, 0, z + 270), 460, 300, 70, '#c9b48a', 1.12, 120, sides=True); stackpots(o, (-60, 20, z + 270), 58, 2, tc[3]); stackpots(o, (100, 20, z + 260), 52, 3, tc[1])
            for x, k_ in ((520, 0), (660, 1), (800, 0), (920, 1)):      # white stone finials
                o.lathe([(.1, 0), (52, 0), (52, 26), (30, 40), (24, 56), (40, 66), (66, 110), (70, 140), (60, 178), (30, 206), (12, 220), (.1, 224)] if not k_ else [(.1, 0), (58, 0), (58, 30), (26, 44), (26, 62), (56, 84), (44, 130), (26, 190), (12, 250), (.1, 290)], (x, 0, z + 20 * (k_ * 2 - 1)), mat='stone', col='#e6e1d6')

@item('s-cellar', 'd1632', 'shelves', 'Винарна с меден покрив и две врати', 'Wine cellar cabinet with a copper roof and two doors', view=(-32, 8), opt='bottles', tex=0.4, patina=('#b3a890', 0.6))
def f(o):
    from .wineracks import plain, ringat
    W, D, y0, H = 640, 430, 170, 1560; cp = '#5c4428'
    pr = lambda x: H + 250 * max(0, 1 - (abs(x) / (W / 2 - 24)) ** 2.3) ** .62
    for _ in o.four(): o.bar((W / 2, y0, D / 2), (W / 2, H + 20, D / 2), 24); o.lathe([(8, 0), (17, 3), (17, 9), (8, 14), (12, 24), (10, 44), (3, 74), (.1, 80)], (W / 2, H + 26, D / 2), seg=o.k.lod(18, 9)); o.rod(spl([(W / 2 - 6, y0 - 10, D / 2 - 6), (W / 2 - 2, 90, D / 2 - 2), (W / 2 + 14, 30, D / 2 + 14), (W / 2 + 54, 8, D / 2 + 54), (W / 2 + 74, 28, D / 2 + 74)]), 26, 14, e='-t')
    for s in (1, -1): o.box((-W / 2 - 18, y0 - 40, s * D / 2 - 14), (W / 2 + 18, y0 + 24, s * D / 2 + 14)); o.box((s * W / 2 - 14, y0 - 40, -D / 2), (s * W / 2 + 14, y0 + 24, D / 2)); o.box((s * W / 2 - 14, H - 6, -D / 2 - 14), (s * W / 2 + 14, H + 26, D / 2 + 14))
    for z in (D / 2 + 15,): m = o.k.lod(44, 0); [o.box((-W / 2 + i * W / m, y0 - 30, z), (-W / 2 + (i + .5) * W / m, y0 + 14, z + 3), c=0) for i in range(m)]
    o.planks(W - 20, D - 20, y0 + 30, 10, 3, col='#8d6a34')
    for x in (W / 2, -W / 2):      # the lattice sides
        for j in range(1, 10): y = y0 + 24 + (H - y0 - 24) * j / 10; o.bar((x, y, -D / 2), (x, y, D / 2), 18, 8, n=(1, 0, 0))
        for i in (1, 2): z = -D / 2 + D * i / 3; o.bar((x, y0, z), (x, H, z), 18, 8, n=(1, 0, 0))
    for i in range(5): x = -W / 2 + W * i / 4; o.bar((x, y0, -D / 2), (x, max(H, pr(x)) - 8, -D / 2), 12);
    for j in range(1, 10): y = y0 + 24 + (H - y0 - 24) * j / 10; o.bar((-W / 2, y, -D / 2), (W / 2, y, -D / 2), 10)
    sheetgrid(o, lambda u, v: ((u - .5) * (W - 4), pr((u - .5) * (W - 48)) + 16, D / 2 + 22 - (D + 44) * v), o.k.lod(40, 16), o.k.lod(12, 3), 4, 'metal', cp, dent=1.5, seed=4)
    for z in (D / 2 + 22, -D / 2 - 22):      # the scalloped edge of the roof
        x = np.linspace(-W / 2 + 26, W / 2 - 26, o.k.lod(90, 44)); top = np.array([pr(q * .93) + 26 + 34 * abs(cos(q / (W - 52) * pi * 3.5)) for q in x])
        with o.at(z=z): o.plate(np.r_[np.c_[x, top], np.c_[x[::-1], [pr(q * .93) + 6 for q in x[::-1]]]], 4, 'metal', '#b8965e')
    with o.at(z=D / 2 + 4):
        x = np.linspace(-W / 2 + 20, W / 2 - 20, 45); o.rod(np.r_[[(-W / 2 + 20, y0 + 30)], np.c_[x, [pr(q) - 6 for q in x]], [(W / 2 - 20, y0 + 30)]], 22, 12); [o.bar((s * 15, y0 + 30, 0), (s * 15, pr(0) - 8, 0), 20, 12) for s in (1, -1)]; o.bar((-W / 2 + 20, y0 + 40, 0), (W / 2 - 20, y0 + 40, 0), 16, 10)
        for _ in o.both():
            m = W / 4 + 2; o.rod(spl([(40, y0 + 60), (60, 330), (250, 470), (262, 640), (140, 760), (50, 880), (60, 1060), (230, 1160), (258, 1330), (160, 1460), (60, 1500)]), 11, e='t')
            for y, r, s in ((300, 88, 1), (560, 92, -1), (830, 92, 1), (1110, 92, -1), (1370, 92, 1), (1620, 74, -1)): x0 = m - 4 if y < 1500 else 118; o.rod(curl(arc(x0, y, r, 20, 330 * s, 26) if s > 0 else mir(arc(x0, y, r, 20, 330, 26), x0), r * .72, 1.2, s, .25), 9, e='t')
            for x, y, a in ((90, 420, 40), (220, 690, 150), (100, 960, 60), (220, 1240, 200), (110, 1480, 100), (240, 420, 300)): o.leaf((x, y, 10), 66, 60, a, 5, .4)
            for x, y in ((180, 700), (90, 1200), (230, 990)): grapes(o, (x, y, 12), .8, 4, 7)
        o.box((-16, 930, 8), (30, 940, 22), 'metal', '#b9bdbf'); o.lathe([(28, 0), (30, 3), (30, 11), (28, 14)], (4, 900, 10), (0, 0, 1), 'metal', '#b9bdbf'); o.lathe([(.1, 0), (29, 0)], (4, 900, 24), (0, 0, 1), 'metal', '#c9cdcf')
        with o.mat('metal', '#c9cdcf'): o.rod(np.c_[arc(4, 926, 18, 0, 180, 10), np.full(11, 17.)], 7)
    for j in range(10):
        for i in range(4):
            if (i * 3 + j * 5) % 7 < 3: plain(o, (-W / 2 + W * (i + .5) / 4, y0 + 90 + 139 * j, -D / 2 + 20), (-W / 2 + W * (i + .5) / 4, y0 + 90 + 139 * j, D / 2 - 60), i + j)
    if o.rich:      # beaded edges on the doors and the roof, ribs on the copper, hinges, plaited sides
        x = np.linspace(-W / 2 + 20, W / 2 - 20, 60); E = np.c_[x, [pr(q) - 6 for q in x], np.full(60, D / 2 + 12.)]; beads(o, np.r_[[(-W / 2 + 20, y0 + 36, D / 2 + 12)], E, [(W / 2 - 20, y0 + 36, D / 2 + 12)]], 6.5, 15); [beads(o, [(s * 15, y0 + 40, D / 2 + 12), (s * 15, pr(0) - 14, D / 2 + 12)], 6.5, 15) for s in (1, -1)]; beads(o, [(-W / 2 + 26, y0 + 42, D / 2 + 11), (W / 2 - 26, y0 + 42, D / 2 + 11)], 5.5, 13)
        x = np.linspace(-W / 2 + 20, W / 2 - 20, 60)
        for z in np.linspace(-D / 2 - 8, D / 2 + 8, 5):
            with o.mat('metal', '#6d5230'): o.rod(np.c_[x, [pr(q * (W - 48) / (W - 40)) + 19 for q in x], np.full(60, z)], 7)
        for z in (D / 2 + 25, -D / 2 - 25): beads(o, np.c_[x, [pr(q * .93) + 12 for q in x], np.full(60, z)], 4.5, 12, 'metal', '#8a6c40')
        for s in (1, -1): [o.lathe([(7, -30), (12, -26), (8, -20), (8, 20), (12, 26), (7, 30)], (s * (W / 2 - 4), y, D / 2 + 14)) for y in (320, 860, 1400)]
        for x in (W / 2, -W / 2):
            for j in range(1, 10): y = y0 + 24 + (H - y0 - 24) * j / 10; [o.lathe([(6, 0), (5, 3), (.1, 5)], (x + (5 if x > 0 else -5), y, -D / 2 + D * i / 3), (1 if x > 0 else -1, 0, 0)) for i in (1, 2)]

@item('s-bar', 'd1633', 'shelves', 'Бар шкаф с врати, волути и дървен плот', 'Bar cabinet with doors, scrolls and a wooden top', view=(-20, 8), opt='decor', tex=0.7)
def f(o):
    from .wineracks import plain, ringat
    W, D, H = 860, 400, 1960
    for _ in o.four(): o.bar((W / 2, 0, D / 2), (W / 2, H, D / 2), 26); acorn(o, W / 2, H, D / 2, 1.3); o.foot(W / 2, D / 2, 20, 12)
    for y in (H - 20, H - 90, 1380, 850, 300, 130):
        for z in (D / 2, -D / 2): o.bar((-W / 2, y, z), (W / 2, y, z), 18)
        for x in (W / 2, -W / 2): o.bar((x, y, -D / 2), (x, y, D / 2), 18)
    for z in (D / 2, -D / 2): [ringat(o, x, H - 55, z, 24, 8) for x in (-215, 0, 215)]
    grate(o, W, D, 1392, 9, 16, 7); grate(o, W, D, 140, 9, 16, 7); [ringat(o, x, 215, D / 2, 44, 10) for x in (-200, 0, 200)]; o.planks(W + 24, D + 24, 884, 26, 4, col='#a8692c')
    def door(w, h, low):
        frame(o, w, h, 16, 14)
        for t in (1, -1):
            if low and t > 0: [ringat(o, (i - 1.5) * w / 4.3, h / 2 - 58 - 62 * (i % 2), 0, 46, 8) for i in range(4)]; [ringat(o, (i - 1) * w / 4.3, h / 2 - 58 - 62 * ((i + 1) % 2), 0, 46, 8) for i in range(3)]; continue
            ringat(o, 0, t * (h / 2 - 58), 0, 44, 10)
            for s in (1, -1): o.rod(curl(spl([(s * 44, t * (h / 2 - 60)), (s * 66, t * (h / 2 - 104)), (s * 122, t * (h / 2 - 112)), (s * (w / 2 - 20), t * (h / 2 - 70))]), 30, 1.15, s * t), 10, e='-s')
        for i in range(5): x = (i - 2) * w / 5.4; q = h / 2 - 108; o.bar((x, -q, 0), (x, (q if not low else h / 2 - 190), 0), 9, rnd=True); o.lathe([(5, -20), (10, -14), (6, 0), (10, 14), (5, 20)], (x, -10, 0), mat='brass', seg=o.k.lod(14, 7))
        o.bar((-w / 2, 40, 0), (w / 2, 40, 0), 8, rnd=True) if not low else None
    for y, h, low in ((1630, 460, False), (585, 500, True)):
        for s in (1, -1):
            with o.at(s * (W / 4 - 5), y, D / 2): door(W / 2 - 26, h, low)
        o.box((-14, y - 26, D / 2 + 4), (22, y + 26, D / 2 + 16)); o.ball((-24, y, D / 2 + 14), 9, mat='brass')
    for x in (W / 2, -W / 2):
        with o.at(x, 0, 0, ry=-90): ess(o, (70, 1290), (-40, 990), 44, 10, 1); [o.bar((z, 300, 0), (z, 850, 0), 9, rnd=True) for z in (-100, 0, 100)]; [o.bar((z, 1392, 0), (z, H - 90, 0), 9, rnd=True) for z in (-100, 0, 100)]; cee(o, (120, 960), (120, 1180), 30, 34, 9)
    for y in (980, 1080, 1180, 1280, 1480, 1580, 1680, 1780, 420, 540, 660): o.bar((-W / 2, y, -D / 2), (W / 2, y, -D / 2), 7, rnd=True)
    o.bar((0, 850, -D / 2), (0, H - 90, -D / 2), 12)
    for x in (-250, -170, -90, -10): o.bar((x, 1366, -D / 2), (x, 1366, D / 2 - 30), 7, rnd=True)
    with o.optional():      # the little wine house on the top, two bottles and three glasses
        with o.at(200, 884, 0):
            for z in (80, -80):
                for x in (-150, 150): o.bar((x, 0, z), (x, 300, z), 12)
                o.rod([(-160, 296, z), (0, 370, z), (160, 296, z)], 12, 12); o.bar((-150, 296, z), (150, 296, z), 9); [ringat(o, (i - 1) * 96, 52 + 96 * j, z, 46, 7) for i in range(3) for j in range(3)]
            for t in (0, .5, 1): o.bar((160 * t, 370 - 74 * t, -80), (160 * t, 370 - 74 * t, 80), 9); o.bar((-160 * t, 370 - 74 * t, -80), (-160 * t, 370 - 74 * t, 80), 9)
        for x in (-210, -130, -50): o.lathe([(34, 0), (32, 2), (4, 6), (3.4, 84), (18, 96), (36, 130), (34, 176), (32.6, 176), (34, 130), (.1, 100)], (x, 1360, 20), (0, -1, 0), 'glass', '#e8f1f2', seg=o.k.lod(26, 12))
    if o.rich:
        with o.optional(): o.shade([(60, 0), (64, 8), (70, 22), (130, 62), (164, 104), (170, 112)], (-230, 884, 30), 5, 'gloss', '#efece4'); [squash(o, (-230 + x, 884 + y, 30 + z), r_, c, r_ * 1.15, 9) for x, y, z, r_, c in ((-78, 78, 10, 66, '#c97a24'), (62, 80, 36, 64, '#4a5a2a'), (10, 82, -64, 62, '#c98f2c'), (-20, 150, 14, 62, '#5a6630'), (70, 146, -30, 52, '#b5621c'))]
        for x, c, h in ((90, '#5a1e0c', 1), (200, '#2a1208', .86)): bottle(o, (x, 1392, 40), (x, 1392 + 300 * h, 40), c, '#8a5a24', '#d8b05a', 'burgundy')
        bottle(o, (296, 1120, -110), (296, 1120, 190), '#15180e', '#1d1d22', '#efe8d6'); bottle(o, (-290, 690, -100), (-290, 690, 200), '#3a1a10', '#c9a65a', '#d8b98a'); bottle(o, (110, 752, -100), (110, 752, 200), '#15180e', '#6d1420', '#e8dfc8'); return
    plain(o, (296, 1120, -110), (296, 1120, 190), 1); plain(o, (90, 1392, 40), (90, 1692, 40), 0); plain(o, (200, 1392, 30), (200, 1692, 30), 4); plain(o, (-290, 690, -100), (-290, 690, 200 + 60), 0); plain(o, (110, 752, -100), (110, 752, 260), 1)

@item('s-wardrobe', 'd1634', 'shelves', 'Гардероб с рафтове, лост и лозови листа', 'Open wardrobe with shelves, a rail and vine leaves', view=(-26, 12), opt='decor', tex=0.4)
def f(o):
    W, D, H, xm = 1060, 460, 1780, -110
    for _ in o.four(): o.bar((W / 2, 0, D / 2), (W / 2, H + 60, D / 2), 26, rnd=True); o.ball((W / 2, H + 78, D / 2), 21); o.foot(W / 2, D / 2, 22, 16)
    for z in (D / 2, -D / 2): o.bar((xm, 110, z), (xm, H, z), 20, rnd=True)
    for y in (120, H): grate(o, W, D, y, 10, 18, 8)
    for y in (540, 950, 1360):
        with o.at((xm - W / 2) / 2, 0, 0): grate(o, xm + W / 2, D, y, 9, 16, 7)
    o.bar((-W / 2, H + 44, -D / 2), (W / 2, H + 44, -D / 2), 12, rnd=True); [o.bar((x, H + 44, -D / 2), (x, H + 44, D / 2), 12, rnd=True) for x in (-W / 2, W / 2)]
    o.rod([(xm + 40, H - 10, 0), (xm + 40, H - 70, 0), (W / 2 - 60, H - 70, 0), (W / 2 - 60, H - 10, 0)], 18, corner=30)
    o.bar((xm, 130, -D / 2), (W / 2, 900, -D / 2), 12); o.bar((W / 2, 130, -D / 2), (xm, 900, -D / 2), 12); o.bar((xm, 900, -D / 2), (W / 2, 900, -D / 2), 12)
    for x in (-W / 2, W / 2):
        with o.at(x, 0, 0, ry=-90):
            t = np.linspace(0, 1, o.k.lod(50, 24)); y = 130 + (H - 160) * t
            for s in (1, -1): o.rod(np.c_[s * (D / 2 - 40) * .62 * np.sin(t * TAU * 1.5 + .4) , y], 9)
            for i in range(9): q = (i + .7) / 9.4; s = 1 if i % 2 else -1; z = s * (D / 2 - 40) * .62 * sin(q * TAU * 1.5 + .4); o.leaf((z + 16 * s, 130 + (H - 160) * q, 6), 104, 94, 90 + s * 50, 5, .35)
    w = xm + W / 2; [wicker(o, w - 50, 300, D - 60, (xm - W / 2) / 2, y, 0, '#b87f48') for y in (542, 952)]
    if o.rich:      # crossing bars make the shelves woven; hats, a box, a crate and a jacket with a collar and buttons
        for y in (120, H): [o.bar((x, y - 6, -D / 2), (x, y - 6, D / 2), 12, 4, n=(0, 1, 0)) for x in np.arange(-W / 2 + 60, W / 2 - 20, 62)]
        for y in (540, 950, 1360): [o.bar((x, y - 6, -D / 2), (x, y - 6, D / 2), 12, 4, n=(0, 1, 0)) for x in np.arange(-W / 2 + 50, xm - 20, 60)]
        with o.optional():
            for x, z, h, c in ((-400, 20, 1, '#8a4c2c'), (-230, 40, 1, '#a8784a')): o.lathe([(.1, 0), (58, 0), (74, 30), (90, 90), (86, 160), (62, 226), (30, 262), (14, 276), (16, 292), (.1, 296)], (x, 1360, z), mat='wicker', col=c, ang=70)
            hat(o, (60, H + 4, 0), 170, '#d8b878', '#5a4030'); hat(o, (70, H + 74, 0), 158, '#cfa962', '#8a2f24', 3); hat(o, (330, H + 4, 20), 140, '#c98f52', '#5a2f20'); o.box((-400, H + 4, -60), (-250, H + 50, 90), 'cloth', '#3a3f5a', 8)
            carton(o, (-320, 124, 20), 270, 290, 250, '#b8763a', False, 'wood'); o.box((-430, 160, 145), (-210, 380, 148), 'cloth', '#3f6b7a', 0); squash(o, (-320, 220, 140), 62, '#e0a02a', 90, 8); o.text('Плодове', 34, (-320, 342, 149), 2, 'cloth', '#f0d27a')
            hatbox(o, (180, 124, 30), 190, 190, '#d8c9a0', '#8a6f4a'); hat(o, (190, 318, 40), 165, '#d8925a', '#b5623c')
            yb, x0 = H - 1010, 200; c1, c2 = np.array(lin('#cfc2a4')), np.array(lin('#b8a987'))
            with o.mat('wood', '#8a5a33'): o.rod(spl([(x0 - 190, H - 162, 0), (x0 - 90, H - 128, 0), (x0, H - 116, 0), (x0 + 90, H - 128, 0), (x0 + 190, H - 162, 0)]), 14, 20)
            with o.mat('metal', '#b9b4aa'): o.rod(spl([(188, H - 74, 0), (200, H - 56, 0), (213, H - 72, 0), (201, H - 92, 0), (200, H - 118, 0)]), 5)
            half = lambda v: np.interp(v, (0, .35, .78, .92, .97, 1), (236, 214, 206, 190, 110, 62))
            def body(u, v, s_, e=0): a = pi * u; w_ = half(v); q = np.interp(v, (0, .8, .95, 1), (92, 78, 60, 44)); f_ = (9 * sin(u * 34 + 2 * v) + 5 * sin(u * 71)) * (1 - v) ** .8; return (x0 - cos(a) * (w_ + e), yb + 884 * v - (18 * sin(a) if v < .02 else 0), s_ * (sin(a) ** .7 * (q + e) + f_ * sin(a)))
            for s_ in (1, -1): sheetgrid(o, lambda u, v, s_=s_: body(u, v, s_), 64, 60, 2.4, 'cloth', c1, ang=70)
            sheetgrid(o, lambda u, v: (lambda p: (p[0], p[1], p[2] + 3))(body(.485 + .10 * u, v * .90, 1, 1)), 6, 50, 3, 'cloth', c1 * .94, ang=60)      # the overlapping front edge
            [o.lathe([(11, 0), (11, 3), (8, 4), (.1, 3)], (lambda p: (p[0], p[1], p[2] + 5))(body(.53, v, 1, 2)), (0, 0, 1), 'gloss', '#5a4632') for v in (.16, .32, .48, .64, .80)]
            for s_ in (1, -1):
                sheetgrid(o, lambda u, v, s_=s_: (x0 + s_ * (8 + u * 84 + 26 * v * (1 - u)), yb + 884 - 40 - 104 * v * (1 - .45 * u) + 34 * (1 - v) * (1 - u * .4), 62 + 26 * sin(pi * min(1, v + .25)) - 34 * u * (1 - v)), 10, 10, 4, 'cloth', c2, ang=70)      # collar
                o.box((x0 + s_ * 110 - 62, yb + 236, 88), (x0 + s_ * 110 + 62, yb + 264, 97), 'cloth', c2, 3)      # pocket flaps
                P = spl([(x0 + s_ * 186, H - 178, 0), (x0 + s_ * 244, H - 330, 6), (x0 + s_ * 262, H - 540, 22), (x0 + s_ * 252, H - 760, 44)], 8); a = np.arange(28) * TAU / 28
                rr = np.interp(np.linspace(0, 1, len(P)), (0, .15, .6, 1), (62, 66, 56, 50)); R_ = [np.c_[p[0] + np.cos(a) * q * (1 + .05 * np.sin(a * 3 + i)), np.full(28, p[1]) - s_ * 0 + np.cos(a) * s_ * -16 * (1 - i / len(P)), p[2] + np.sin(a) * q * .82 * (1 + .06 * np.sin(a * 2 + i * .9))] for i, (p, q) in enumerate(zip(P, rr))]; o.k.loft((R_ + [R_[-1] * A(1, 1, 1) * .0 + (R_[-1] - R_[-1].mean(0)) * .86 + R_[-1].mean(0)])[::-1] if s_ > 0 else (R_ + [(R_[-1] - R_[-1].mean(0)) * .86 + R_[-1].mean(0)])[::-1], 'cloth', 70, c1 * .97)
        return
    with o.optional():      # a coat on a hanger
        o.rod(spl([(188, H - 74, 0), (200, H - 58, 0), (212, H - 74, 0), (200, H - 100, 0), (200, H - 124, 0)]), 5)

        for s in (1, -1): sheetgrid(o, lambda u, v: (200 + s * (1 - 2 * u) * np.interp(v, (0, .8, .93, 1), (225, 200, 150, 34)), H - 1010 + 884 * v, s * (54 * (1 - (1 - 2 * u) ** 2) ** .5 * np.interp(v, (0, .8, 1), (1.2, 1, .5)) + 6 * sin(u * 26) * (1 - v)) + s * 1), o.k.lod(30, 14), o.k.lod(18, 8), 2, 'cloth', '#d9cfba', ang=75)
        for s in (1, -1): o.lathe([(44, 0), (52, 60), (62, 300), (64, 620), (56, 624), (.1, 610)], (200 + s * 172, H - 190, 0), (s * .16, -1, 0), 'cloth', '#d3c8b2', seg=o.k.lod(26, 12), ang=70)

@item('s-spa', 'd1635', 'shelves', 'Бял комплект за баня: етажерка, рафт с куки и конзола', 'White bathroom set: étagère, shelf with hooks and console', '9010', view=(-14, 8), opt='decor', tex=0.4, patina=('#c9b48a', 0.35))
def f(o):
    with o.at(-780, 0, 0, ry=20):      # the étagère with five shelves
        W, D = 520, 330; Y = (110, 420, 740, 1040, 1290); dp = (330, 330, 300, 250, 200)
        for _ in o.both():
            o.bar((W / 2, 0, -D / 2), (W / 2, 1460, -D / 2), 17, rnd=True); o.ball((W / 2, 1474, -D / 2), 18); o.bar((W / 2, 0, D / 2), (W / 2, 740, D / 2), 17, rnd=True); o.ball((W / 2, 752, D / 2), 14); o.foot(W / 2, D / 2); o.foot(W / 2, -D / 2)
            with o.at(W / 2, 0, 0, ry=-90):
                for j, r in ((0, 70), (1, 72)): h = Y[j + 1] - Y[j]; ess(o, (60, Y[j] + h - 92), (-60, Y[j] + 92), r, 11, 1)
                for j, r in ((2, 54), (3, 44)): ess(o, (-D / 2 + dp[j + 1] - 46, Y[j + 1] - r - 18), (-D / 2 + dp[j] - 60, Y[j] + r + 8), r, 11, 1); cee(o, (-D / 2 + 26, Y[j] + 50), (-D / 2 + 26, Y[j + 1] - 60), 28, -30, 9)
        for y, d in zip(Y, dp):
            with o.at(z=-D / 2 + d / 2): grate(o, W, d, y, 6, 14, 10)
        with o.at(0, 0, -D / 2):
            o.bar((-W / 2, 1440, 0), (W / 2, 1440, 0), 13, rnd=True); [ess(o, (s * 60, 1480), (s * 190, 1470), 32, 10, s) for s in (1, -1)]; [o.leafat((0, 1450, 6), a, 110, 34, curl=.3) for a in (90, 62, 118, 36, 144)]
    with o.at(420, 1500, -165):      # the wall shelf with hooks
        W = 820
        with o.at(z=110): grate(o, W, 200, 0, 6, 16, 10)
        for _ in o.both():
            o.bar((W / 2, -190, 6), (W / 2, 180, 6), 17, rnd=True); o.ball((W / 2, 196, 6), 24); o.bar((W / 2, 120, 200), (W / 2, -8, 200), 13, rnd=True); o.ball((W / 2, 132, 200), 17); o.rod(curls(spl([(30, 110), (110, 190), (190, 120), (270, 108), (350, 120)]), (36, 1.2, 1), (26, 1.2, 1)) @ np.eye(2, 3) + A(0, 0, 6), 14, e='s')
            with o.at(W / 2, 0, 0, ry=-90): cee(o, (150, -20), (70, -170), 34, 30, 13)
            for x in (330, 290): o.rod(spl([(x, -160, 60), (x, -210, 60), (x, -262, 70), (x, -276, 96), (x, -252, 112)]), 9, e='-k')
        for y, z in ((120, 200), (120, 6)): o.bar((-W / 2, y, z), (W / 2, y, z), 12, rnd=True)
        o.bar((-W / 2, -160, 60), (W / 2, -160, 60), 13, rnd=True); o.lathe([(8, 0), (20, 10), (8, 24), (14, 40), (.1, 60)], (0, 190, 6)); o.bar((0, 0, 6), (0, 190, 6), 12, rnd=True)
        if o.rich:
            with o.optional(): towels(o, (-190, 4, 110), 290, 170, 4, ('#f4f1ea', '#e6e0d2'), 32); flask(o, (120, 4, 110), 170, 46, '#d8952c', 0); drape(o, 130, -160, 60, 170, 300, '#efe6d0', stripe='#c9b48a'); drape(o, -150, -160, 60, 120, 210, '#d8c39a', seed=4)
    with o.at(420, 0, 60):      # the rounded console
        W, D = 860, 380; a = np.linspace(-90, 90, 15); e = np.r_[np.c_[W / 2 - 190 + 190 * np.cos(np.radians(a)), 190 * np.sin(np.radians(a))], np.c_[-W / 2 + 190 - 190 * np.cos(np.radians(a[::-1])), 190 * np.sin(np.radians(a[::-1]))]]; e = np.r_[e, e[:1]]
        for y in (220, 760):
            with o.hor(y - 10): o.rod(e, 12, 24)
            for i in range(-4, 5): z = i * 40; hw = W / 2 - 190 + (190 ** 2 - z * z) ** .5 - 6; o.bar((-hw, y - 4, z), (hw, y - 4, z), 26, 7, n=(0, 1, 0))
        for x in (-W / 2 + 190, W / 2 - 190):
            for z, h in ((D / 2, 840), (-D / 2, 1010)): o.lathe([(12, 0), (22, 6), (22, 26), (15, 34), (17, 90), (15, h - 40), (22, h - 30), (22, h - 14), (12, h - 4), (12, h), (24, h + 12), (26, h + 28), (16, h + 48), (.1, h + 56)] if z > 0 else [(12, 0), (22, 6), (22, 26), (15, 34), (17, 90), (15, h - 40), (24, h - 30), (24, h - 14), (12, h - 4), (22, h + 20), (16, h + 60), (6, h + 90), (.1, h + 100)], (x, 0, z), seg=o.k.lod(26, 12))
        q = np.radians(np.linspace(-90, 90, 13))
        for s in (1, -1): o.rod(np.c_[s * (W / 2 - 190 + 200 * np.cos(q)), np.full(13, 840.), 200 * np.sin(q) * .95], 13); [o.rod(spl([(s * (W / 2 - 190 + 190 * cos(t)), 220, 190 * sin(t)), (s * (W / 2 - 186 + 200 * cos(t)), 500, 200 * sin(t)), (s * (W / 2 - 190 + 200 * cos(t)), 840, 190 * sin(t))]), 11) for t in (0, -.8, .8)]
        with o.at(0, 0, -D / 2):
            o.bar((-W / 2 + 190, 900, 0), (W / 2 - 190, 900, 0), 24, 12); [o.bar((x, 220, 0), (x, 900, 0), 14, 9) for x in (-120, -40, 40, 120)]
            for _ in o.both(): o.rod(curls(spl([(24, 950), (80, 1010), (140, 950), (190, 930)]), (34, 1.2, 1), (24, 1.2, 1)), 13, e='s')
        if o.rich:
            with o.optional(): towels(o, (-30, 222, 0), 340, 230, 4, ('#f0eadc', '#e6dcc4'), 46); pot(o, (-60, 760, 0), 92, 130, '#cdb27a', False); bush(o, (-60, 870, 0), 190, 220, 170, 5, '#4a7a3a', 62, 'ivy', .85); ivy(o, (-60, 880, 0), 230, 130, 12, 6, '#4f8040', 54); flowers(o, (-190, 760, 40), 330, 60, 4, ('#f4efe6', '#efe6da'), 44, seed=2); vase(o, (-190, 760, 40), 150, 34, '#dfe6e2', 'slim', 'glass'); o.lathe([(44, 0), (46, 8), (40, 14), (40, 18), (34, 40), (36, 90), (10, 118), (36, 146), (34, 196), (40, 218), (40, 222), (46, 228), (44, 236), (.1, 236)], (230, 222, 60), mat='wood', col='#8a5a33')
    if o.rich:
        with o.at(-780, 0, 0, ry=20), o.optional():
            towels(o, (-10, 110, 0), 380, 250, 5, ('#f6f4ee', '#ece6da'), 34); towels(o, (0, 420, 0), 340, 240, 3, ('#f6f4ee', '#e9e2d2'), 38); vase(o, (-140, 740, 0), 120, 54, '#b5621c', 'round', 'bottle'); photo(o, (0, 740, 0), 150, 120, '#8a3a24', '#d8c39a'); flask(o, (150, 740, 20), 190, 40, '#c9762c'); [flask(o, (x, 742, 80), 110, 22, c, k_) for x, c, k_ in ((-70, '#d8a23c', 0), (90, '#c98f3f', 1))]; towels(o, (-10, 1040, -40), 300, 160, 2, ('#f6f4ee', '#efe9dc'), 34); vase(o, (60, 1290, -70), 150, 46, '#b5521c', 'slim', 'bottle'); flask(o, (150, 1290, -60), 120, 28, '#d89a3c')

@item('s-carved', 'd1636', 'shelves', 'Стелаж с резбовани дъски и извити крака', 'Rack with carved boards and scrolled legs', view=(-14, 8), tex=0.5, patina=('#6f8a78', 0.3), opt='decor')
def f(o):
    W, D, H, wd = 1010, 420, 1830, '#5f361c'
    half = lambda w, d, r: np.r_[[(-w / 2, D / 2)], [(-w / 2, D / 2 - d + r)], arc(-w / 2 + r, D / 2 - d + r, r, 180, 270, 8), arc(w / 2 - r, D / 2 - d + r, r, 270, 360, 8), [(w / 2, D / 2)]]
    for _ in o.both():
        o.bar((W / 2, 60, -D / 2), (W / 2, H - 30, -D / 2), 18, rnd=True); o.rod(curl(spl([(W / 2, 90), (W / 2 + 4, 50), (W / 2 + 24, 16)]), 24, 1.1, 1) @ np.eye(2, 3) + A(0, 0, -D / 2), 16, e='-s')
        P = spl([(W / 2 - 90, 780, D / 2 - 40), (W / 2 - 44, 700, D / 2 + 10), (W / 2 - 60, 520, D / 2 + 4), (W / 2 - 100, 300, D / 2 - 50), (W / 2 - 110, 130, D / 2 - 40), (W / 2 - 92, 50, D / 2)]); o.rod(P, 20)
        with o.at(W / 2 - 92, 0, D / 2, ry=-45): o.rod(curl(spl([(-6, 60), (0, 40), (14, 16)]), 20, 1.1, 1), 17, e='-s')
        with o.at(W / 2 - 56, 640, D / 2 + 14, rx=8): o.plate(spl([(0, 100), (54, 60), (48, -30), (0, -130), (-48, -30), (-54, 60), (0, 100)]), 16, 'wood', wd); [o.leafat((0, -90 + 40 * i, 9), 90 + s * 38, 62, 20, mat='wood') for i in range(4) for s in (1, -1)]
        with o.at(W / 2, 0, 0, ry=-90): z = -D / 2; ess(o, (z + 190, 1226), (z + 190, 908), 44, 12, -1); ess(o, (z + 160, 1536), (z + 170, 1360), 34, 11, -1); cee(o, (z + 40, 1360), (z + 40, 1540), 24, -26, 9); cee(o, (z + 40, 960), (z + 40, 1220), 30, -30, 9)
    for d, y in ((D + 60, 830),):
        with o.hor(y - 14): o.plate(half(W + 50, d, 150), 28, 'wood', wd)
    with o.hor(120): o.plate(half(W - 20, D - 10, 120), 14);
    for y, d in ((1310, 260), (1610, 220)):
        with o.at(z=-D / 2 + d / 2 - 4): o.planks(W + 50, d, y, 26, 2, col=wd)
    with o.at(0, 0, D / 2 - 30): o.box((-150, 728, -10), (150, 800, 12), 'wood', wd, 4); [o.box((s * (W / 2 - 60) - 50, 728, -10), (s * (W / 2 - 60) + 50, 800, 12), 'wood', wd, 4) for s in (1, -1)]; o.bar((-W / 2 + 60, 806, 0), (W / 2 - 60, 806, 0), 12); [ess(o, (s * 200, 768), (s * 330, 762), 24, 9, s) for s in (1, -1)]; [o.leafat((0, 764, 13), a, 74, 20, mat='wood', curl=.1) for a in (0, 180)]; o.ball((0, 764, 12), 13, mat='brass')
    with o.at(0, 0, -D / 2 + 6):
        o.box((-W / 2 + 10, H - 130, -10), (W / 2 - 10, H - 30, 10), 'wood', wd, 4); o.bar((-W / 2, H - 24, 0), (W / 2, H - 24, 0), 14); [o.leafat((s * 24, H - 80, 11), a, 80, 26, mat='wood', curl=.1) for s, a in ((1, 0), (-1, 180), (1, 32), (-1, 148), (1, -32), (-1, 212))]; [o.leafat((s * (W / 2 - 40), H - 80, 11), 90 + s * 90 + q, 70, 22, mat='wood', curl=.1) for s in (1, -1) for q in (0, 34, -34)]
        for x in (-170, 0, 170): o.bar((x, 830, 0), (x, H - 130, 0), 14, 6)
        crest(o, W - 10, H - 16, 190, 54, 44, 14)
    if o.rich:      # carving on the edges, brass knob on the drawer, what stands on the shelves
        c = '#6d4224'
        with o.at(0, 0, D / 2 - 30): o.box((-138, 740, 12), (138, 788, 16), 'wood', '#4a2a16', 3); [o.leafat((s * 14, 764, 17), 90 - s * 90 + q, 96, 26, mat='wood', curl=.15) for s in (1, -1) for q in (0, 16, -16)]
        for s in (1, -1):
            for i in range(3): o.leafat((s * (W / 2 - 56) + 0, 560 + 40 * i, D / 2 + 26), 90 + s * 20 * (i - 1), 84, 34, mat='wood', curl=.3)
        [o.leafat((s * (30 + 62 * i), H - 80, 20 - D / 2), 90 - s * 90 + (24 if i % 2 else -24), 66, 22, mat='wood', curl=.15) for s in (1, -1) for i in range(1, 6)]
        with o.optional():
            z = -D / 2 + 110; [(o.box((190 + 30 * i, 1310, z - 70), (217 + 30 * i, 1488 + 6 * (i % 3), z + 60), 'cloth', '#26407a', 2), o.box((192 + 30 * i, 1312, z + 59), (215 + 30 * i, 1484, z + 60.6), 'cloth', '#3a5596', 0)) for i in range(6)]
            vase(o, (-320, 1310, z), 110, 62, '#4a2f20', 'round', 'wood'); o.box((-70, 1310, z - 30), (60, 1410, z + 30), 'glass', None, 3); vase(o, (-360, 1610, z), 130, 44, '#2f5aa0', 'round'); vase(o, (-250, 1610, z), 100, 36, '#e0a82c', 'round'); o.box((-60, 1610, z - 26), (90, 1660, z + 30), 'glass', None, 3); vase(o, (320, 1610, z), 90, 48, '#5a3018', 'round', 'wood')
            photo(o, (320, 830, 20), 160, 210, '#4a2010', '#c9b49a', -14); [tumbler(o, (x, 830, q), 84, 32) for x, q in ((-330, 60), (-250, 110), (-180, 40))]; o.box((-60, 830, 0), (60, 900, 60), 'glass', None, 3)
            pot(o, (0, 120, 20), 120, 140, '#7a5a3a', False); bush(o, (0, 240, 20), 210, 260, 170, 3, '#3f6b30', 56, 'olive', .28); flowers(o, (0, 240, 20), 230, 150, 18, ('#e6c62a', '#efe6c8', '#7a5fa0', '#e0b020'), 30, 'daisy', 2)

@item('s-cones', 'd1637', 'shelves', 'Три ъглови етажерки със стъкла и вити крака', 'Three corner étagères with glass and wavy legs', '7016', view=(-8, 12), tex=0.4, patina=('#7fa39c', 0.5))
def f(o):
    def cone(H, Y, r0, r1, wavy, wire, seed):
        rr = lambda y: r0 + (r1 - r0) * y / H; o.bar((0, 0, 0), (0, H, 0), 18, rnd=True); o.ball((0, H + 14, 0), 20); o.foot(0, 0, 12)
        for a in (45, 135):
            with o.at(ry=-a):
                y = np.linspace(0, H - 20, o.k.lod(40, 20)); w = 11 * wavy * np.sin(y / H * TAU * 2.6 + a); o.rod(np.c_[rr(y) + w, y, 9 * wavy * np.sin(y / H * TAU * 3.1 + seed)], 17); o.ball((rr(H), H - 6, 0), 20); o.foot(rr(0) + 11 * wavy * sin(a), 0, 12)
                for t in Y: o.bar((0, t - 12, 0), (rr(t), t - 12, 0), 11, rnd=True)
        for t in Y:
            q = sect(rr(t), 14)
            with o.hor(t - 12): o.rod(q[1:-1], 12)
            with o.hor(t - 2): o.plate(q * .985, 7, 'glass')
        if wire:      # a thin wire that wanders between the shelves and loops on its way
            for (a, b), s in zip(zip((0,) + Y, Y + (H,)), (1, -1, 1, -1, 1)):
                if b - a < 90: continue
                with o.at(ry=-(45 if s > 0 else 135)): R_ = rr((a + b) / 2); m = A(R_ * .52, (a + b) / 2 + 8); o.rod(np.r_[spl([(4, a + 26), (R_ * .2, a + (b - a) * .30), (m[0] - 24, m[1] - 34)])[:-1], arc(m[0], m[1], 34, 225, 225 + 400, 26), spl([(m[0] + 4, m[1] + 36), (R_ * .8, a + (b - a) * .78), (rr(b) - 4, b - 30)])[1:]], 7)
    with o.at(-900, 0, -100): cone(1960, (180, 830, 1330, 1720), 640, 250, 1, 0, 0)
    with o.at(60, 0, -100): cone(1960, (180, 830, 1330, 1720), 640, 250, 1, 1, 2)
    with o.at(860, 0, 160): cone(1360, (170, 700, 1110), 560, 270, 1.2, 1, 4)
    if o.rich:      # knots on the twig-like legs, thin wire wound around them
        for X_, Z_, H, r0, r1, wavy, seed in ((-900, -100, 1960, 640, 250, 1, 0), (60, -100, 1960, 640, 250, 1, 2), (860, 160, 1360, 560, 270, 1.2, 4)):
            for a in (45, 135):
                with o.at(X_, 0, Z_), o.at(ry=-a):
                    y = np.linspace(20, H - 40, 140); P = np.c_[r0 + (r1 - r0) * y / H + 11 * wavy * np.sin(y / H * TAU * 2.6 + a), y, 9 * wavy * np.sin(y / H * TAU * 3.1 + seed)]; g = np.random.RandomState(seed + a)
                    for i in g.choice(np.arange(4, 136), 15, False): d = P[i + 1] - P[i - 1]; o.lathe([(8.4, -16), (10.5, -5), (12.5, 1), (10, 7), (8.4, 15)], P[i], d)
                    i0 = int(g.randint(10, 60)); q = P[i0:i0 + 44]; t = np.linspace(0, 1, o.n(240, 43)); Q = np.stack([np.interp(t, np.linspace(0, 1, 44), q[:, j]) for j in range(3)], 1); h = t * TAU * 7; o.rod(Q + np.c_[np.cos(h) * 12, 0 * h, np.sin(h) * 12], 4.5, e='tt')

@item('s-crescent', 'd1638', 'shelves', 'Етажерка „Полумесец“ със стъклени рафтове', 'Crescent étagère with glass shelves', '7035', view=(58, 10), tex=0.4, patina=('#7f838a', 0.9, 0.62), opt='decor')
def f(o):
    W, H, D = 520, 2000, 460; z = lambda y: 12 + D * max(0, 1 - ((y - 1040) / 920) ** 2) ** .62; Y = (470, 850, 1230, 1610)
    for x in (-W / 2, W / 2):
        o.foot(x, 0, 14); y = np.linspace(121, 1959, o.k.lod(50, 26))
        with o.at(x, 0, 0, ry=-90):
            o.bar((0, 0, 0), (0, H, 0), 16, rnd=True); o.rod(np.r_[[(0, 118)], np.c_[[z(t) for t in y], y], [(0, 1962)]], 16)
            for t, u in zip(Y, Y[1:] + (1900,)):
                o.bar((0, t - 12, 0), (z(t), t - 12, 0), 12, rnd=True)
                if u < 1800: h = u - t; d = min(z(t), z(u)); ess(o, (62, u - 76), (d - 92, t + 74), 52, 11, 1, 62)
            cee(o, (60, 1800), (60, 1880), 20, -22, 9)
    for y in Y: o.box((-W / 2 + 8, y - 6, 4), (W / 2 - 8, y + 2, z(y) - 12), 'glass'); o.bar((-W / 2, y - 12, 0), (W / 2, y - 12, 0), 12, rnd=True); o.bar((-W / 2, y - 12, z(y)), (W / 2, y - 12, z(y)), 12, rnd=True)
    o.bar((-W / 2, 1960, 0), (W / 2, 1960, 0), 13, rnd=True); o.bar((-W / 2, 118, 0), (W / 2, 118, 0), 13, rnd=True)
    with o.at(0, 1960, 0):
        for _ in o.both(): cee(o, (W / 2 - 56, -62), (54, -62), 44, -10, 10)
    if o.rich:
        with o.optional():
            towels(o, (-90, 852, 190), 250, 190, 3, ('#b9c4c9', '#dfe4e4', '#a8b8bd'), 34); vase(o, (130, 852, 200), 110, 46, '#8fc0ac', 'jar', 'bottle'); [flask(o, (x, 1232, z_), h, r_, c, k_) for x, z_, h, r_, c, k_ in ((-160, 170, 170, 34, '#d8d2c4', 1), (-70, 220, 150, 30, '#c9b46a', 0), (30, 170, 180, 34, '#d8a8a0', 0), (120, 210, 130, 28, '#e2ddd0', 1))]
            vase(o, (0, 1612, 120), 190, 52, '#a8c4cf', 'slim', 'bottle'); flask(o, (110, 1612, 110), 120, 26, '#c9d2b0'); vase(o, (-140, 472, 120), 250, 34, '#d8d890', 'slim', 'bottle'); [fruit(o, (30 + 50 * i, 496, 130 + 20 * (i % 2)), 24, ('#7a3f24', '#c9862c', '#5a2a1c')[i % 3]) for i in range(4)]; [scent(o, (x, 852, 280), i) for i, x in enumerate((-60, 30))]

@item('s-oven', 'd1639', 'shelves', 'Кухненски стелаж с дървен плот и място за вино', 'Kitchen rack with a wooden top and wine rings', '8017', view=(-28, 10), opt='bottles', tex=0.6, patina=('#8a7062', 0.3, 0.6))
def f(o):
    from .wineracks import plain
    W, D, H, d = 800, 420, 1760, 220
    for _ in o.both():
        o.bar((W / 2, 0, -D / 2), (W / 2, H, -D / 2), 20); o.bar((W / 2, 0, D / 2), (W / 2, 890, D / 2), 20); [o.ball((W / 2, 12, z), 16, 12) for z in (D / 2, -D / 2)]
        with o.at(W / 2, 0, 0, ry=-90):
            z = -D / 2; ess(o, (z + 100, 1560), (z + 214, 988), 40, 11, 1, 58)
            for a, b in ((620, 850), (300, 560)): ess(o, (z + 86, b - 58), (z + 130, a + 64), 52, 11, 1)
            [o.rod(curl(spl([(z + 104 + s * 6, 1636), (z + 104 + s * 14, 1676), (z + 104 + s * 40, 1712)]), 36, 1.3, -s, .24), 9, e='-s') for s in (1, -1)]
    o.planks(W + 26, D + 24, 916, 24, 4, col='#a5673a'); o.rod([(-W / 2, 882, D / 2), (W / 2, 882, D / 2), (W / 2, 882, -D / 2), (-W / 2, 882, -D / 2), (-W / 2, 882, D / 2)], 18, 18, n=(0, 1, 0))
    for y in (250, 590): grate(o, W, D, y, 9, 20, 9)
    with o.at(z=-D / 2 + d / 2): grate(o, W, d, 1630, 5, 22, 8)
    with o.at(z=-D / 2):
        o.bar((-W / 2, H - 10, 0), (W / 2, H - 10, 0), 20); [o.bar((-W / 2, y, 0), (W / 2, y, 0), 7, rnd=True) for y in (1060, 1240, 1420, 710, 400)]
        crest(o, W + 20, H, 150, 46, 42, 12)
    for z in (D / 2 - 20, -D / 2 + 60):
        for i in range(5): q = -W / 2 + 90 + 132 * i; o.rod(np.c_[np.r_[[(q - 60, 872)], arc(q, 806, 60, 180, 360, 14), [(q + 60, 872)]], np.full(17, z)], 8)
    if o.rich: bottle(o, (174, 788, -110), (174, 788, 190), '#2c4a16', '#3f6b2c', '#e9dfa8'); bottle(o, (306, 788, -110), (306, 788, 190), '#26420f', '#3f6b2c', '#e9dfa8'); bottle(o, (240, 916, -60), (240, 1216, -60), '#8f8a24', '#d8b43c', '#f0e2a0', 'hock', art='#5a7a2c'); return
    plain(o, (174, 788, -110), (174, 788, 190 + 60), 2); plain(o, (306, 788, -110), (306, 788, 190 + 60), 0); plain(o, (240, 916, -60), (240, 1216, -60), 2)

@item('s-corner4', 'd1640', 'shelves', 'Ъглова етажерка с четири тъмни рафта', 'Corner étagère with four dark shelves', view=(-6, 12), tex=0.3, patina=('#7a5a48', 0.3), opt='decor')
def f(o):
    R_, Y, wd = 640, (190, 760, 1310, 1800), '#35201a'; fin = lambda x, y, z=0: o.lathe([(9, 0), (15, 4), (9, 10), (7, 18), (13, 30), (12, 46), (5, 60), (7, 66), (.1, 74)], (x, y, z), seg=o.k.lod(20, 9))
    for y in Y:
        q = sect(R_, 18)
        with o.hor(y - 12): o.plate(q, 24, 'wood', wd)
        with o.hor(y - 30): o.rod(q[1:-1], 13); [o.bar((0, 0), tuple(q[i]), 13) for i in (1, -2)]
    o.bar((0, 0, 0), (0, 2250, 0), 20, rnd=True); fin(0, 2250); o.foot(0, 0)
    for a in (45, 135):
        with o.at(ry=-a):
            o.bar((R_ - 8, 0, 0), (R_ - 8, 2010, 0), 18, rnd=True); fin(R_ - 8, 2010); o.foot(R_ - 8, 0)
            o.rod(spl([(R_ - 8, 1960), (R_ * .8, 1972), (R_ * .56, 2040), (R_ * .30, 2170), (R_ * .12, 2230), (0, 2210)]), 15)
            for i in range(1, 6): x = R_ * i / 6; o.bar((x, 178, 0), (x, float(np.interp(x, (0, R_ * .12, R_ * .3, R_ * .56, R_ * .8, R_), (2210, 2230, 2170, 2040, 1972, 1960))), 0), 7, rnd=True)
    for a in (72, 108): c, s = cos(rad(a)) * (R_ + 8), sin(rad(a)) * (R_ + 8); o.bar((c, 0, s), (c, 1400, s), 18, rnd=True); fin(c, 1400, s); o.foot(c, s)
    if o.rich:      # a beaded lower edge, the copper jug and the rest from the photo
        for y in Y:
            q = sect(R_ + 3, 30)[1:-1]
            with o.hor(y - 12): o.mat('wood', '#4a2c20').__enter__(); o.k.curve(np.c_[q, np.full(len(q), 0.)], 8, 8, True, corner=60); o.k.mat = None
        with o.optional():
            mottled(o, spl([(58, 0), (64, 6), (96, 90), (92, 170), (52, 250), (44, 290), (62, 338)], 5), (150, 1800, 230), '#8a4a30', '#c98a68', 'metal', dent=2); 
            with o.mat('metal', '#a5664a'): o.rod(spl([(204, 2130, 230), (262, 2140, 230), (278, 2060, 230), (238, 1950, 230)]), 12)
            [wineglass(o, (x, 1800, z), 210, 42, '#8a9a8a') for x, z in ((-170, 200), (-90, 270), (-30, 180))]
            pot(o, (-90, 1310, 270), 88, 120, '#6d3a26', False); bush(o, (-90, 1420, 270), 170, 190, 160, 3, '#4a6340', 44, 'ivy', .95); ivy(o, (-90, 1420, 270), 220, 150, 13, 5, '#50694a', 42); o.lathe([(.1, 0), (40, 0), (42, 6), (14, 16), (12, 60), (18, 70), (.1, 74)], (190, 1310, 290), mat='wood', col='#4a2016'); o.ball((190, 1432, 290), 58, mat='gloss', col='#6d2a18')
            for x, z, w, h in ((-80, 260, 170, 210), (110, 330, 120, 140)): carton(o, (x, 760, z), w, h, w * .8, '#2a1a12', True, 'gloss'); leaves(o, [((x + w * .28 * cos(i * 2.4) * (i / 16), 760 + h * .34 + h * .22 * sin(i * 2.4) * (i / 16), z + w * .4 + 1.5), (cos(i), sin(i), 0), (0, 0, 1), 24, 14, ('#b98a3c', '#a83a24', '#6d7a3a')[i % 3]) for i in range(16)], 'oval')
            plateup(o, (170, 194, 260), 150, '#a8762c', '#7a2f1c', -12, -16); [o.lathe([(150 * .1, 0), (.1, 1)], (170 + 96 * cos(a), 344 + 96 * sin(a), 268), (0, 0, 1), 'gloss', ('#c9a03a', '#8f2f1c', '#4a5a2a')[i % 3]) for i, a in enumerate(np.arange(0, TAU, TAU / 12))]
            bowl(o, (-120, 190, 330), 130, 46, '#c9b48a'); heap(o, (-120, 226, 330), 104, 11, 38, ('#8a4a24', '#b5762c', '#6d5a2c', '#a83a24'))
