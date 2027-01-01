"""The second half of the plant stands: wall planters, window boxes, flower carts, étagères."""
from .core import *
from .props import *

# ---- shared parts ------------------------------------------------------------------------------------------------------------------
def uline(W, D, r=0, z0=4):
    """The plan (x, z) of a box seen from above, open towards the wall, front corners rounded by r."""
    return A([-W / 2, z0], [-W / 2, D], [W / 2, D], [W / 2, z0]) if r <= 0 else np.r_[[(-W / 2, z0)], arc(-W / 2 + r, D - r, r, 180, 90, 8), arc(W / 2 - r, D - r, r, 90, 0, 8), [(W / 2, z0)]]
def around(line, n, a=0., b=1.):
    """n places at equal distances along a plan line: x, z and the turn that points local x outwards."""
    line = P2(line); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; q = lambda s: A(np.interp(s, L, line[:, 0]), np.interp(s, L, line[:, 1]))
    for i in range(n): t = L[-1] * (a + (b - a) * (i / (n - 1) if n > 1 else .5)); d = q(min(L[-1], t + 1)) - q(max(0, t - 1)); yield (*q(t), math.degrees(math.atan2(-d[0], -d[1])))
def ribs(o, line, n, prof, w, t, y=0, e='', a=0., b=1.):
    """Bars standing side by side along a plan line; prof = (outwards, up)."""
    for x, z, q in around(line, n, a, b):
        with o.at(x, y, z, ry=q): o.rod(prof, t, w, e=e)
def flat(o, line, y, w, d, closed=False): o.rod([(x, y, z) for x, z in line], w, d, n=(0, 1, 0))
def basin(o, W, D, prof, at=(0, 0, 0), r=0, mat='stone', col='#c98f62', t=4, seg=4, ang=30):
    """A box or tub with walls t thick: prof = (inset, height) of its outside from the bottom to the rim; r = corner radius."""
    p = P2(prof); top = p[-1][1]; q = np.r_[p, np.c_[p[::-1][:, 0] + t, np.maximum(p[::-1][:, 1], p[0][1] + t)]]
    def ring(e, y): w, d = W - 2 * e, D - 2 * e; c = rect(w, d, min(max(1, r - e * .5), min(w, d) / 2 - .5) if r else 0, o.n(seg, 2))[:-1]; return np.c_[c[:, 0], np.full(len(c), y), c[:, 1]] + A(*at)
    o.k.loft([ring(e, y) for e, y in q], mat, ang, col)
def soil(o, W, D, y, x=0, z=0): o.box((x - W / 2, y - 8, z - D / 2), (x + W / 2, y, z + D / 2), 'stone', '#33261c', 3)
def planter(o, W, H, D, at=(0, 0, 0), col='#9a4f38', ribbed=22):
    """A ribbed window box of clay or plastic."""
    with o.at(*at):
        basin(o, W, D, [(D * .13, 0), (D * .115, 5), (D * .04, H * .80), (0, H * .81), (0, H - 2), (2, H)], r=10, col=col, t=5); soil(o, W - 18, D - 18, H * .9)
        if ribbed:
            with o.mat('stone', col):
                n = int(W * .82 / (ribbed * o.n(1, 2.6))); k = lambda y: D * (.115 - .075 * y / (H * .8))
                for i in range(n + 1): x = (i / n - .5) * W * .84; o.bar((x, 8, D / 2 - k(8) + 1), (x, H * .78, D / 2 - k(H * .78) + 1), ribbed * .42, 4)
                for i in range(int(D / 40)): [o.bar((s * (W / 2 - k(8) + 1), 8, (i - int(D / 40) / 2 + .5) * 32), (s * (W / 2 - k(H * .78) + 1), H * .78, (i - int(D / 40) / 2 + .5) * 34), 4, ribbed * .42) for s in (1, -1)]
def umbel(L, at, r, col, g, n=20):
    """A round head of small petals (geranium, primula)."""
    at = A(*at)
    for i in range(n): y = 1 - 1.5 * (i + .5) / n; q = math.sqrt(1 - y * y); a = i * 2.39996; d = A(cos(a) * q, y, sin(a) * q); L.append((at + d * r * .6, np.cross(d, A(.3, 1, .2)) + g.uniform(-.5, .5, 3), d, r * .9, r * .8, tint(g, col, .22)))
def bedding(o, W, D, at, H=170, col='#4a7433', cols=('#c0263a',), heads=14, r=30, hang=0, seed=1, leaf=34, kind='oval', w=.75, dens=1.):
    """Plants filling a long box: leaves, round flower heads, shoots hanging over the front."""
    g = np.random.RandomState(seed); L, F = [], []; x0, y0, z0 = at
    for i in range(int(W * D / leaf ** 2 * 3 * dens)):
        x, z = g.uniform(-1, 1), g.uniform(-1, 1); h = H * g.uniform(.05, 1) * (1 - .35 * abs(x) ** 3) * (1 - .3 * z * z); L.append(((x0 + x * W * .52, y0 + h, z0 + z * D * .55), A(x * 1.1, .55, z * 1.2) + g.uniform(-.7, .7, 3), A(x * .4, 1, z * .6 + .3) + g.uniform(-.3, .3, 3), leaf * g.uniform(.7, 1.2), leaf * w, tint(g, col, .3)))
    for i in range(heads): x = (i + g.uniform(.2, .8)) / heads * 2 - 1; z = g.uniform(-.7, .9); p = A(x0 + x * W * .5, y0 + H * g.uniform(.75, 1.25) * (1 - .3 * abs(x) ** 3), z0 + z * D * .5); umbel(F, p, r * g.uniform(.8, 1.15), cols[i % len(cols)], g)
    with o.mat('cloth', '#55702f'):
        for i in range(o.n(14, 7)): x = (i + .5) / o.n(14, 7) * 2 - 1; stem(o, [(x0 + x * W * .45, y0, z0), (x0 + x * W * .47, y0 + H * .5, z0 + 8), (x0 + x * W * .5, y0 + H * .9, z0 + 14)], 3)
    if hang:
        for i in range(max(3, int(W / 90))):
            x = (i + g.uniform(.2, .8)) / max(3, int(W / 90)) * 2 - 1; l = hang * g.uniform(.45, 1.1); P = spl([(x0 + x * W * .48, y0 + 14, z0 + D * .3), (x0 + x * W * .5, y0 + 36, z0 + D * .6), (x0 + x * W * .51, y0 - l * .4, z0 + D * .74), (x0 + x * W * .5 + g.uniform(-20, 20), y0 - l, z0 + D * .72)], 5)
            with o.mat('cloth', '#55702f'): stem(o, P, 2.6)
            for j, p in enumerate(res(P, max(4, int(l / (leaf * .4))))): L.append((p, A(g.uniform(-1, 1), g.uniform(-.6, .2), .7), A(0, .5, 1) + g.uniform(-.3, .3, 3), leaf * g.uniform(.7, 1.05), leaf * w, tint(g, col, .3)))
            if heads and i % 2: umbel(F, P[-1], r * .8, cols[i % len(cols)], g, 16)
    leaves(o, L, kind); leaves(o, F, 'oval')
def fern(o, at, R_=170, n=18, seed=1, col='#3f7a34', leaf=30, drop=.5, up=.55):
    """Arching fronds with small leaves on both sides."""
    g = np.random.RandomState(seed); at = A(*at); L = []; m = o.n(26, 16)
    for i in range(n):
        a = i * 2.39996 + g.uniform(-.2, .2); d = A(cos(a), 0, sin(a)); r = R_ * g.uniform(.55, 1.12); u = up * g.uniform(.6, 1.5); P = spl([at, at + d * r * .4 + A(0, r * u, 0), at + d * r * .85 + A(0, r * u * .7, 0), at + d * r * 1.1 - A(0, r * drop * g.uniform(.3, 1.1), 0)], 6)
        with o.mat('cloth', '#4a6a2c'): stem(o, P, 2.4)
        q = res(P, m); t = np.gradient(q, axis=0)
        for j in range(2, m): s = np.cross(t[j], A(0, 1, 0)); s /= np.linalg.norm(s) + 1e-9; l = leaf * (1.1 - .85 * j / m); [L.append((q[j], s * k + t[j] / np.linalg.norm(t[j]) * .45 - A(0, .15, 0), A(0, 1, 0) + d * .3, l * 1.25, l * .5, tint(g, col, .24))) for k in (1, -1)]
    if o.phone: L = [x for q in L[::2] for x in (q, q)]
    leaves(o, L, 'olive')
def potted(o, at, r=80, kind='leafy', seed=1, s=1., col='#b5653f', h=None, cols=('#c0263a',), green='#4a7a33'):
    """A flower pot with one of a few plants: leafy, ivy, fern, geranium, bush."""
    h = h or r * 1.55; x, y, z = at; pot(o, at, r, h, col, False); c = (x, y + h * .9, z); g = np.random.RandomState(seed)
    if kind == 'leafy': tuft(o, c, r * 1.7 * s, seed=seed, col=green)
    elif kind == 'ivy': bush(o, c, r * 1.1 * s, r * 1.2 * s, 80, seed, green, r * .42, 'ivy', .95); ivy(o, c, r * 1.8 * s, r * 2 * s, 8, seed, green, r * .38)
    elif kind == 'fern': fern(o, c, r * 2.3 * s, 16, seed, green, r * .34)
    elif kind == 'bush': bush(o, c, r * 1.4 * s, r * 1.9 * s, 130, seed, green, r * .42)
    else:
        bush(o, c, r * 1.35 * s, r * 1.2 * s, 80, seed, green, r * .55, 'oval', .9); F = []
        for i in range(7): a = i * 2.4; q = r * .95 * s * math.sqrt((i + .2) / 7); umbel(F, (x + cos(a) * q, c[1] + r * s * g.uniform(1.15, 1.6) - q * .3, z + sin(a) * q), r * .36, cols[i % len(cols)], g, 18)
        leaves(o, F, 'oval')
def dish(o, at, r=80, h=16, t=2.5):
    """A round tray with a raised rim."""
    o.lathe([(.1, 0), (r * .8, 0), (r * .92, h * .35), (r, h), (r - t, h), (r * .9 - t, h * .35 + t), (r * .8, t), (.1, t)], at, seg=o.k.lod(44, 20), ang=40)
def cring(o, at, r, w=6, d=None):
    with o.hor(at[1], at[0], at[2]): o.hoop(r, w, d)
def vscroll(o, p, q, r1, r2, w=10, d=None, s=1, bow=.18, e='t', t1=1.2, t2=1.2):
    """An S-shaped scroll between two points."""
    p, q = A(*p), A(*q); u = q - p; n = A(-u[1], u[0]) * bow * s; o.rod(curls(spl([p, p + u * .28 + n, p + u * .5, p + u * .72 - n, q]), (r1, t1, s), (r2, t2, s)), w, d, e=e)
def cscroll(o, p, q, r=20, w=10, d=None, s=1, bow=.3, e='t', t=1.2):
    """A C-shaped scroll: bows to the left of p -> q for s = 1, both ends curl back inside."""
    p, q = A(*p), A(*q); u = q - p; n = A(-u[1], u[0]) * bow * s; o.rod(curls(bez(p, p + n * 1.3, q + n * 1.3, q), (r, t, s), (r, t, -s)), w, d, e=e)
def twigs(o, at, d, L=170, n=3, w=7, s=1):
    """A bare forged twig with side shoots."""
    a = rad(d); f = lambda t, b: (at[0] + cos(a) * L * t - sin(a) * L * b * s, at[1] + sin(a) * L * t + cos(a) * L * b * s, at[2] if len(at) > 2 else 0); o.rod(spl([f(0, 0), f(.4, .05), f(.75, 0), f(1, -.1)]), w, e='-t')
    for i in range(n): t = .25 + .22 * i; k = (1, -1)[i % 2]; o.rod(spl([f(t, .03), f(t + .12, .1 * k), f(t + .34, .3 * k)]), w * .7, e='-t')

# ---- wall planters and window boxes, first group ---------------------------------------------------------------------------------------
@item('pl-sill', 'd1808', 'plant-stands', 'Цветарник за перваз с извити пръчки', 'Window-sill planter with curved bars', scene='yard', wall=950, view=(-34, 12), opt='pots', tex=.3)
def f(o):
    W, D = 1700, 260; prof = curl(spl([(2, 262), (2, 214), (16, 150), (34, 92), (26, 36), (0, -4)]), 24, 1.05, -1)
    for y, z in ((262, D), (34, D - 14)): o.bar((-W / 2 - 40, y, z), (W / 2 + 40, y, z), 16, 10)
    for i in range(18):
        with o.at(-W / 2 + W * i / 17, 0, D, ry=-90): o.rod(prof, 12, e='-s')
    for s in (1, -1):
        x = s * (W / 2 + 34); o.bar((x, 300, 26), (x, -14, 26), 18, 10)
        for y in (262, 34): o.bar((x, y, 6), (x, y, D + 4), 16, 10); o.lathe([(46, 0), (46, 3), (30, 8), (12, 12), (.1, 13)], (x, y, 0), (0, 0, 1)); o.rose((x, y, 7), 40, 12); o.ball((x, y, 14), 9)
        with o.at(x, 0, 0, ry=-90): o.rod(curl(spl([(D - 10, 214), (D + 20, 90), (D - 30, 4)]), 26, 1, -1), 12, e='-s')
    for x in np.linspace(-W / 2 + 60, W / 2 - 60, 6): o.bar((x, 30, 4), (x, 30, D - 14), 20, 5, n=(0, 1, 0))
    for z in (80, 150): o.bar((-W / 2 - 30, 26, z), (W / 2 + 30, 26, z), 14, 5, n=(0, 1, 0))
    with o.optional():
        for x in (-560, 0, 560): planter(o, 530, 170, 180, (x, 34, 130), '#3a2a24')
        bedding(o, 1640, 190, (0, 190, 140), 230, '#56803c', ('#c81e46', '#b0183c', '#d93a5c'), 24, 34, 330, 3, 44, 'ivy', 1.)

@item('pl-bell', 'd1810', 'plant-stands', 'Стенна кашпа с камбана', 'Wall planter with a bell', scene='yard', wall=1300, view=(-12, 8), opt='pots')
def f(o):
    k = 1.44; D = 190; W = 640; Y = lambda P, s=1: [(s * x * k, (622 - y) * k + 2) for x, y in P]
    for s in (1, -1):      # the crest is drawn off the photo: two bellies with a step between them
        with o.at(z=s * .5):
            o.rod(np.r_[Y([(140, 560)], s), spl(Y([(155, 500), (168, 460), (160, 408), (122, 378), (63, 370)], s)), spl(Y([(63, 370), (66, 351), (77, 336), (91, 326)], s))[1:], spl(Y([(91, 326), (91, 262), (78, 212), (44, 181), (0, 172)], s))[1:]], 9)
            o.rod(spl(Y([(1, 200), (2, 168), (6, 146), (20, 126), (40, 121), (54, 136), (50, 152), (38, 151), (37, 143)], s)), 8, e='-k')
            o.rod(spl(Y([(52, 410), (57, 399), (65, 408), (60, 426), (42, 446), (20, 456), (0, 458)], s)), 8, e='k-')
            o.rod(spl(Y([(0, 474), (18, 484), (30, 480), (44, 458), (66, 441), (90, 448), (100, 470), (88, 491), (66, 490), (56, 472), (68, 460), (79, 468), (74, 477)], s)), 8, e='-k'); o.rod(spl(Y([(30, 480), (44, 510), (48, 560)], s)), 8)
    o.rod(Y([(0, 178), (0, 120)]), 8, e='-t'); o.ball((*Y([(0, 172)])[0], 2), 9); o.bar((*Y([(0, 172)])[0], 8), (*Y([(0, 244)])[0], 12), 7, twist=2.5)
    c = Y([(0, 345)])[0]; o.lathe([(45, 0), (47, 4), (41, 16), (31, 38), (26, 66), (28, 70), (26, 76), (24, 94), (26, 97), (23, 102), (13, 114), (.1, 117), (.1, 110), (18, 98), (24, 40), (40, 6), (45, 0)], (c[0], c[1], 14)); o.ball((c[0], c[1] - 4, 14), 9); [hoopring(o, [(r, h), (r + 2, h + 2), (r, h + 5)], (c[0], c[1], 14)) for r, h in ((41.5, 14), (27, 58))]
    with o.at(c[0], c[1] + 126, 14): o.hoop(10, 5)
    pr = lambda d: spl([(d - 86, -146), (d - 78, -134), (d - 44, -108), (d - 14, -60), (d - 2, 0), (d + 1, 22)])
    with o.hor(2): o.rod(rect(W, D) + A(0, -D / 2), 5, 20)
    for z in (D - 80, 30): o.bar((-215, -142, z), (215, -142, z), 7, 22)
    for x in (-180, 0, 180):
        with o.at(x, 0, 0, ry=-90): o.rod(pr(D + 3), 7, 14); o.ball((D - 83, -150, 0), 7); o.ball((D + 5, 24, 0), 6)
        o.bar((x, -146, D - 84), (x, -146, 6), 14, 6, n=(1, 0, 0))
    with o.optional(): basin(o, W - 14, D - 14, [(92, -134), (52, -112), (22, -66), (4, 0), (0, 26), (-4, 28), (-4, 38)], (0, 0, D / 2 + 1), 34, 'copper', '#d79a72', 2); soil(o, W - 40, D - 40, 26, 0, D / 2); bedding(o, W - 40, D - 40, (0, 28, D / 2), 120, '#6b9440', (), 0, hang=150, leaf=44, kind='ivy', w=1., dens=1.4); [ivy(o, (s * 280, 40, D / 2), 150, 190, 6, 3 + s, '#7aa04a', 42, (-60, 70) if s > 0 else (110, 240)) for s in (1, -1)]

@item('pl-lyre', 'd1811', 'plant-stands', 'Стенна лира за пет саксии', 'Lyre wall holder for five pots', scene='yard', wall=1300, view=(10, 6), opt='pots', tex=.35)
def f(o):
    X = px(314, 640, 2.25); k = 2.25
    for s in (1, -1):
        m = lambda *p: X(*p) * A(s, 1)
        o.rod(curl(spl(m((312, 545), (300, 470), (262, 392), (206, 320), (163, 258), (143, 180), (141, 104), (163, 42), (192, 21))), 62, 1.15, -s), 12, e='-t')
        o.rod(curl(spl(m((306, 520), (280, 440), (232, 372), (212, 300), (248, 222), (278, 168), (262, 130), (234, 121))), 56, 1.25, s), 11, e='-t')
        o.rod(curl(spl(m((286, 470), (240, 366), (190, 322), (128, 290), (92, 246), (94, 214), (118, 200))), 40, 1.1, -s), 10, e='-t'); o.rod(curl(spl(m((147, 212), (142, 166), (118, 147))), 32, 1.1, s), 8, e='-t')
        o.rod(curl(spl(m((300, 500), (268, 410), (212, 356), (150, 347), (112, 366))), 60, 1.2, s), 12, e='-t'); o.rod(spl(m((214, 306), (238, 268), (280, 260), (314, 262))), 10); o.rod(curl(spl(m((232, 292), (262, 286))), 30, 1.1, -s), 7, e='-t')
        o.rod(curl(spl(m((318, 540), (300, 596), (262, 636), (230, 638))), 46, 1.05, -s), 10, e='-t'); o.rod(spl(m((314, 548), (296, 516), (268, 512), (250, 540), (268, 569), (296, 566), (314, 536))), 9)
        o.rod(spl(m((312, 560), (276, 614), (206, 650), (142, 642), (110, 600), (108, 552), (124, 516))), 11, e='-t'); o.rod(curl(spl(m((120, 540), (132, 588), (172, 596), (204, 570))), 60, .5, s), 8, e='-t'); o.rod(curl(spl(m((128, 640), (100, 622), (84, 640))), 18, .9, s), 7, e='-t')
        for (x, y), h, r in (((200, 192), 118, 40), ((184, 240), 92, 32)):      # calla lilies
            p = X((x, y))[0] * A(s, 1); q = X((206, 322))[0] * A(s, 1); o.rod(spl([(*q, 4), ((p[0] + q[0]) / 2 + s * 6, (p[1] + q[1]) / 2, 22), (*(p - A(0, h * .4)), 26)]), 8)
            n = 20; a = np.arange(n) * TAU / n; R_ = [np.c_[p[0] + np.cos(a) * rr * (1 - .1 * np.sin(a)), p[1] + yy + np.sin(a) * rr * .35 * tt + np.maximum(0, np.cos(a - pi / 2)) ** 3 * 14 * tt, 28 - np.sin(a) * rr * (.9)] for rr, yy, tt in ((5, -h * .42, 0), (11, -h * .1, 0), (17, h * .2, .2), (r * .72, h * .44, .8), (r, h * .5, 1.4), (r * .94, h * .5, 1.4), (r * .6, h * .4, .8), (8, h * .1, 0))]; o.k.loft(R_, 'steel', 50)
            o.rod([(p[0], p[1], 28), (p[0] + 3, p[1] + h * .42, 32)], 5, e='-k')
        c = X((108, 616))[0] * A(s, 1); [o.leaf((c[0] + cos(rad(a)) * 22, c[1] + sin(rad(a)) * 22, 14), 58, 40, a, curl=.3) for a in (60, 120, 180, 0, 270)]; o.ball((*c, 18), 9)
        for (x, y) in ((206, 330), (122, 520)): c = X((x, y))[0] * A(s, 1); [o.leaf((c[0] - s * j * 10, c[1] + 16 + j * 8, 8), 56, 26, 90 + s * (30 + 30 * j), curl=.25) for j in (0, 1)]
    for y in (452, 541, 556): o.bar((X((288 if y == 452 else 300, y))[0][0], X((0, y))[0][1], 0), (X((340 if y == 452 else 328, y))[0][0], X((0, y))[0][1], 0), 14, 18)
    for i, (x, y) in enumerate(((314, 284), (232, 378), (396, 378), (158, 516), (470, 516))):
        c = X((x, y))[0]; z = 106; cring(o, (c[0], c[1], z), 80, 6, 14); o.bar((c[0], c[1], 0), (c[0], c[1], z - 78), 12, 6); [o.leaf((c[0] + cos(rad(a)) * 17, c[1] - 6 + sin(rad(a)) * 17, z + 84), 36, 24, a, curl=.35) for a in range(18, 360, 72)]; o.ball((c[0], c[1] - 6, z + 90), 8); o.rod([(c[0], c[1], 6), (c[0], c[1] - 60, 10), (c[0], c[1] - 96, z - 30)], 6)
        with o.optional(): potted(o, (c[0], c[1] - 88, z), 88, 'leafy', i, .75, '#a8502f', 124, green='#6d4a34' if i % 2 else '#7a5a38')

def flarebasket(o, W, D, H, ins, n, y=0, r=60, w=13, t=4, mesh=26):
    """A wall basket of straps that lean outwards, with a netted bottom."""
    U = uline(W, D, r); B = uline(W - 2 * ins, D - ins, max(10, r - ins * .4)); flat(o, U, y + H, 6, 14); o.bar((-W / 2, y + H, 5), (W / 2, y + H, 5), 12, 6); flat(o, U * A(1 - .1 * ins / W, 1 - .15 * ins / D), y + H * .82, 5, 5); flat(o, B, y, 8, 8); o.bar((-W / 2 + ins, y, 5), (W / 2 - ins, y, 5), 10, 8)
    P, Q = list(around(U, n)), list(around(B, n))
    for (x, z, a), (u, v, b) in zip(P, Q): c = cos(rad(a)), -sin(rad(a)); q = A(u, y, v); p = A(x, y + H, z); f = lambda s, h: q + (p - q) * A(s, h, s); o.rod(spl([q, f(.42, .24), f(.62, .5), f(.72, .78), p]), t, w, n=(-c[1], 0, c[0]))
    for i in range(1, 9): x = -W / 2 + W * i / 9; o.bar((x * (1 - 2 * ins / W), y, 5), (x, y + H, 5), 10, 4)
    bw, bd = W / 2 - ins, D - ins
    for i in range(int(2 * bw / mesh)): x = -bw + 2 * bw * (i + .5) / int(2 * bw / mesh); e = max(0, abs(x) - bw + r * .7); o.bar((x, y - 1, 5), (x, y - 1, bd - e * .8), 4 if o.phone else 5, 3)
    for i in range(1, int(bd / mesh)): z = bd * i / int(bd / mesh); e = max(0, z - bd + r * .7); o.bar((-bw + e * .8, y + 1, z), (bw - e * .8, y + 1, z), 4 if o.phone else 5, 3)

@item('pl-baskets', 'd1812', 'plant-stands', 'Два стенни коша от ленти с гребен', 'Two wall baskets with scroll crests', scene='yard', wall=1300, view=(-20, 12), opt='pots', tex=.4)
def f(o):
    for W, y, x, H in ((560, 470, -40, 200), (820, 0, 40, 230)):
        with o.at(x, y, 0):
            flarebasket(o, W, W * .34, H, W * .09, 21 if W < 600 else 27); k = W / 752
            for s in (1, -1):
                m = lambda *P: [(s * (485 - u) * k, H + 6 + (605 - v) * k, 5) for u, v in P]
                o.rod(spl(m((186, 562), (196, 568), (204, 554), (190, 538), (172, 546), (167, 570), (180, 591), (206, 598), (232, 587), (255, 560), (281, 542), (306, 546), (320, 571), (312, 595), (292, 599), (281, 586), (288, 574), (298, 579))), 9, 9, e='k')
                o.rod(spl(m((345, 578), (341, 588), (351, 597), (365, 588), (365, 570), (348, 561), (329, 572), (322, 590))), 9, 9, e='k-'); o.rod(spl(m((321, 604), (320, 570), (336, 542), (366, 531), (402, 541), (442, 569), (485, 606))), 9, 9); o.band(m((320, 582))[0], 11, 8, 8)
                if W > 600: o.rod(spl(m((336, 603), (392, 601), (444, 580), (480, 552), (500, 512), (496, 486), (484, 462))), 9, 9); o.box((s * 180 - 12, H - 60, 0), (s * 180 + 12, H + 20, 4))
            if W > 600: o.ball((0, H + 6 + 143 * k, 5), 7)
    with o.optional():
        bush(o, (-190, 640, 95), 150, 210, 210, 2, '#3f7a34', 46); F = []; g = np.random.RandomState(4); [umbel(F, (-190 + cos(i * 2.4) * 145 * math.sqrt(i / 16), 850 - i * 9, 100 + sin(i * 2.4) * 120 * math.sqrt(i / 16)), 24, '#f2f0ea', g, 14) for i in range(16)]; leaves(o, F, 'oval'); ivy(o, (-230, 660, 110), 170, 260, 9, 4, '#4a7f3a', 40, (60, 230)); [umbel(F, (-330 + i * 30, 520 - i * 22, 190), 20, '#f2f0ea', g, 12) for i in range(4)]
        planter(o, 360, 130, 150, (-60, 478, 92), '#4a3a30', 0)

@item('pl-melon', 'd1813', 'plant-stands', 'Две стенни вази от усукана тел', 'Two wall vases of twisted wire', wall=1350, view=(12, 8), opt='pots', color='8017', tex=.2)
def f(o):
    for x0, y0, k in ((-190, 0, 1.0), (190, 120, .92)):
        with o.at(x0, y0, 4):
            low = [(26, 0), (110, 26), (158, 92), (152, 160), (104, 218)] if k == 1 else [(6, 0), (60, 40), (110, 92), (118, 140), (92, 200)]; up = [(100, 218), (104, 262), (134, 300), (196, 316)] if k == 1 else [(92, 200), (100, 268), (126, 330), (170, 356)]
            for i in range(9):
                a = 180 * i / 8
                with o.at(0, 0, 0, ry=-a): P = spl(low, 6); o.rod(P, 5, 5, twist=o.n(26, 0)); Q = spl(up, 6); o.rod(Q, 4.5, 4.5, twist=o.n(12, 0))
                if i % 2 == 0 or not o.phone:
                    with o.at(cos(rad(a)) * (low[-1][0] + 4), low[-1][1], sin(rad(a)) * (low[-1][0] + 4), ry=90 - a): o.rod(spl([(0, 0), (-17, -34), (-9, -62), (0, -68), (9, -62), (17, -34), (0, 0)]), 3.6)
            for r, y, w in ((low[-1][0] + 2, low[-1][1], 7), (up[-1][0], up[-1][1], 6)): a = np.radians(np.linspace(0, 180, 33)); o.rod(np.c_[np.cos(a) * r, np.full(33, y), np.sin(a) * r], w, w, twist=o.n(30, 0), n=(0, 1, 0)); o.bar((-r, y, 0), (r, y, 0), w); [o.lathe([(9, 0), (9, 3), (.1, 5)], (s * r, y, 0), (0, 0, 1)) for s in (1, -1)]
            h = low[-1][1]
            for a in (30, 90, 150): o.rod([(cos(rad(a)) * low[-1][0], h, sin(rad(a)) * low[-1][0]), (cos(rad(a)) * 38, h - 26, 56 + sin(rad(a)) * 34)], 4)
            cring(o, (0, h - 26, 56), 37, 4)
            with o.optional():
                o.shade([(34, h - 130), (35, h - 126), (35, h + 110)], (0, 0, 56), 2.4, 'glass'); o.lathe([(.1, h - 128), (32, h - 128), (32, h - 20), (.1, h - 20)], (0, 0, 56), mat='bottle', col='#6d5a24'); g = np.random.RandomState(int(abs(x0))); L = []
                for i in range(15): a = i * 2.4; e = rad(g.uniform(35, 80)); d = A(cos(a) * cos(e), sin(e), abs(sin(a) * cos(e)) * .35 - .15); L.append((A(0, h + 90, 40) + d * g.uniform(20, 80), d, A(0, .5, 1), g.uniform(110, 190), 58, tint(g, '#33502a', .3)))
                leaves(o, L, 'oval'); bloom(o, (8, h + 170, 128), (.1, .25, 1), 52, '#e8b01c', 'daisy', 2); bloom(o, (8, h + 170, 131), (.1, .25, 1), 40, '#f0c02a', 'daisy', 3); o.lathe([(.1, 0), (20, 2), (18, 9), (.1, 12)], (9, h + 171, 135), (.1, .25, 1), mat='cloth', col='#2a1c12')
                with o.mat('cloth', '#6a4a30'): [o.rod(spl([(j * 8 - 12, h - 100, 56), (j * 22 - 30, h + 200, 60), (j * 40 - 60, h + 330, 50 + j * 8), (j * 34 - 40, h + 440, 60)]), 3.4, e='-t') for j in range(4)]

@item('pl-swing', 'd1814', 'plant-stands', 'Висяща стойка за саксия с волути', 'Hanging pot holder with scrolls', scene='yard', wall=1300, view=(-27, 6), opt='pots')
def f(o):
    R_ = 118; z = R_ + 12
    with o.at(0, 96, 14):
        o.bar((0, 30, 0), (0, 600, 0), 14, twist=6); o.rod(spl([(0, 596), (0, 690), (8, 712), (0, 730), (-12, 722)]), 11, e='-t'); o.band((0, 548, 0), 18, 11, 14)
        for s in (1, -1):      # flat straps in one plane: a scroll on top, a long slope and a round belly that carries the ring
            m = lambda *P: spl([(s * x, y) for x, y in P])
            o.rod(m((34, 572), (48, 558), (66, 574), (62, 606), (38, 622), (13, 614), (4, 588), (8, 530), (40, 438), (85, 322), (136, 184), (161, 110), (154, 52), (124, 16), (84, 2), (40, 4)), 6, 28, e='s-')
            o.rod(m((98, 408), (109, 426), (94, 446), (63, 442), (50, 414), (62, 370), (90, 312), (110, 276), (126, 272)), 5, 26, e='s'); o.rod(m((40, 118), (86, 131), (117, 106), (120, 70), (93, 48), (68, 64), (74, 82)), 5, 26, e='-s')
        cring(o, (0, 35, z), R_, 5, 32); o.bar((0, 20, 0), (0, 52, 0), 26, 8); o.rod([(-60, 35, 2), (60, 35, 2)], 32, 5)
        for s in (1, -1): o.lathe([(7, 0), (6, 3), (.1, 4)], (s * 46, 35, 5), (0, 0, 1))
    o.box((-16, 770, 0), (16, 900, 6)); [o.lathe([(7, 0), (6, 3), (.1, 4)], (0, y, 6), (0, 0, 1)) for y in (790, 884)]; o.rod(spl([(0, 866, 4), (0, 872, 20), (0, 852, 30), (0, 836, 18), (0, 842, 8)]), 10, e='-t', n=(1, 0, 0)); o.chain((0, 846, 18), (0, 812, 16), 12, 5)
    with o.optional():
        y = 96; pot(o, (0, y - 78, z + 14), 126, 196, '#b0583c', False); o.lathe([(.1, 0), (92, 0), (116, 24), (110, 26), (.1, 10)], (0, y - 92, z + 14), mat='stone', col='#b04a34'); bush(o, (0, y + 108, z + 14), 140, 280, 130, 3, '#4f8238', 78, 'oval', .72)
        with o.mat('cloth', '#5f8a3c'): o.rod(spl([(0, y + 110, z + 14), (20, y + 340, z + 30), (0, y + 540, z + 40), (40, y + 680, z + 44)]), 7, e='-t')
        g = np.random.RandomState(2); leaves(o, [(A(10 * sin(i), y + 320 + i * 20, z + 34), A(cos(i * 2.4), .3, sin(i * 2.4)), A(0, 1, .4), 74, 50, tint(g, '#5a8f3c')) for i in range(17)], 'oval')
        for p, c in (((60, y + 660, z + 84), '#b0208c'), ((-10, y + 440, z + 110), '#e060a0')): bloom(o, p, (.1, .2, 1), 46, c, 'daisy', 1); bloom(o, (p[0], p[1], p[2] + 3), (.1, .2, 1), 38, c, 'rose', 2)

def towers(o, full):
    """Three narrow shelf towers side by side in the corner of a glazed balcony."""
    T_ = ((-410, 430, 1880, (980, 1640)), (0, 380, 1740, (980,)), (415, 440, 2100, (980, 1660))); D = 350
    for x0, W, H, S_ in T_:
        with o.at(x0, 0, 0):
            for x in (1, -1):
                for z in (0, D): o.bar((x * W / 2, 0, z), (x * W / 2, H, z), 16); o.foot(x * W / 2, z, 12, 6)
                for y0, y1 in zip((0, *S_), (*S_, H)):      # scrolls between the front and the back post
                    with o.at(x * W / 2, 0, 0, ry=-90):
                        n = max(1, round((y1 - y0) / 620))
                        for j in range(n): c = y0 + (y1 - y0) * (j + .5) / n; h = min(520, (y1 - y0) / n - 50) / 2; [o.rod(curls(spl([(D / 2 + s * 96, c + t * h), (D / 2 + s * 150, c + t * h * .55), (D / 2 + s * 158, c + t * 12)]), (30, 1.2, -s * t), (24, 1.05, -s * t)), 7, e='t') for s in (1, -1) for t in (1, -1)]
            for y in (*S_, H, 60):
                if y == 60: [o.bar((-W / 2, y, z), (W / 2, y, z), 14) for z in (0, D)]; [o.bar((x * W / 2, y, 0), (x * W / 2, y, D), 14) for x in (1, -1)]
                else:
                    with o.at(0, 0, D / 2): grate(o, W + 14, D + 14, y + 8, 11, 14, 8)
            for s in (1, -1): o.rod(curls(spl([(s * 12, H + 24), (s * 52, H + 66), (s * 116, H + 56), (s * (W / 2 - 34), H + 22)]), (22, 1.2, s), (20, 1.1, s)), 8, e='t'); [o.rod(curls(spl([(s * 14, y - 16), (s * 60, y - 46), (s * (W / 2 - 40), y - 16)]) + A(0, 0), (16, 1.1, -s), (16, 1.1, -s)), 6, e='t') for y in S_[1:]]
            with o.at(0, 0, D): [o.rod(curls(spl([(s * 12, H + 20), (s * 52, H + 50), (s * (W / 2 - 40), H + 20)]), (18, 1.2, s), (18, 1.1, s)), 7, e='t') for s in (1, -1)]
    with o.optional():
        P = [(-410, 1888, 100, 'ivy'), (0, 1748, 110, 'fern'), (415, 2108, 110, 'fern'), (-410, 1648, 90, 'bush'), (415, 1668, 100, 'bush')] + ([(-520, 988, 70, 'leafy'), (-330, 988, 76, 'geranium'), (0, 988, 80, 'ivy'), (320, 988, 66, 'bush'), (510, 988, 66, 'leafy'), (-410, 0, 120, 'bush'), (0, 0, 110, 'leafy'), (415, 0, 110, 'geranium')] if full else [(0, 988, 80, 'geranium'), (-410, 988, 90, 'leafy'), (415, 988, 84, 'ivy')])
        for i, (x, y, r, kind) in enumerate(P): potted(o, (x, y, D / 2), r, kind, i, 1.05, ('#e6e2da', '#b0402c', '#a9b0a4', '#b5653f')[i % 4], cols=('#c0263a', '#d0508a'))

@item('pl-tower', 'd1816', 'plant-stands', 'Етажерка за цветя от три кули', 'Flower étagère of three towers', color='8017', view=(24, 10), opt='pots', tex=.3)
def f(o):
    with coarse(o), lean(o): towers(o, False)
@item('pl-tower2', 'd1817', 'plant-stands', 'Етажерка за цветя от три кули със саксии', 'Three-tower étagère for a balcony garden', color='8017', view=(-24, 10), opt='pots', tex=.3)
def f(o):
    with coarse(o), lean(o): towers(o, True)

@item('pl-tub', 'd1818', 'plant-stands', 'Кашпа с обръчи на четири волути', 'Banded tub on four scroll legs', color='7016', scene='yard', view=(26, 12), opt='pots', tex=.6, patina=('#8d9a7a', .5))
def f(o):
    y0, H = 120, 330; R_ = lambda y: 178 + (y - y0) / H * 40
    o.shade([(R_(y0) - 4, y0), (R_(y0 + H) - 4, y0 + H)], t=5, mat='metal', col='#a14a26', seg=o.k.lod(64, 26)); o.lathe([(.1, y0 + 4), (172, y0 + 4), (172, y0), (.1, y0)], mat='metal', col='#a14a26')
    for y, h in ((y0 + 6, 34), (y0 + H - 46, 42)): hoopring(o, [(R_(y) - 4, y), (R_(y) + 1, y), (R_(y + h) + 1, y + h), (R_(y + h) - 4, y + h)])
    cring(o, (0, y0 + H, 0), R_(y0 + H), 11); n = o.n(24, 12)
    for y in (y0 + 23, y0 + H - 25): [o.ball((R_(y), y, 0), 5) for _ in o.ring(n, 7)]
    for i in o.ring(4, 40): o.rod(np.r_[curl(spl([(R_(300) + 24, 300), (R_(420) + 22, 430), (R_(450) + 40, 478)]), 40, 1.35, -1)[::-1], curl(spl([(R_(300) + 24, 300), (R_(200) + 10, 190), (R_(130) + 20, 90), (R_(120) + 40, 40)]), 52, 1.5, 1)[1:]], 9, 40, e='s'); [o.lathe([(8, 0), (7, 4), (.1, 6)], (R_(y) + 20, y, 0), (1, 0, 0)) for y in (y0 + H - 25,)]
    w = lambda P: [(sin(x / (R_(y) + 3)) * (R_(y) + 4), y, cos(x / (R_(y) + 3)) * (R_(y) + 4)) for x, y in P]
    for i in range(4):      # the applied ornament on every side
        with o.at(ry=-5 + 90 * i):
            c = y0 + H / 2; o.lathe([(18, 0), (16, 6), (8, 9), (.1, 11)], (0, c, R_(c)), (0, 0, 1)); o.rod(w([(0, c - 86), (0, c), (0, c + 92)]), 8, 6, e='t')
            for s in (1, -1):
                for t in (1, -1): o.rod(w(curl(spl([(s * 4, c + t * 14), (s * 22, c + t * 58), (s * 48, c + t * 84)]), 22, 1.25, -s * t)), 7, 5, e='-t'); o.rod(w(curl(spl([(s * 10, c + t * 4), (s * 40, c + t * 26), (s * 66, c + t * 30)]), 15, 1.2, -s * t)), 6, 5, e='-t'); o.rod(w(spl([(s * 2, c + t * 60), (s * 10, c + t * 92), (s * 3, c + t * 112)])), 6, 4, e='t')
    with o.optional(): o.lathe([(.1, 0), (202, 0), (202, 8), (.1, 10)], (0, y0 + H - 26, 0), mat='stone', col='#33261c'); bush(o, (0, y0 + H - 20, 0), 270, 200, 330, 2, '#55703c', 40); F = []; g = np.random.RandomState(3); [umbel(F, (cos(i * 2.4) * 235 * math.sqrt((i + .5) / 22), y0 + H + 190 - 5 * i + 20 * sin(i * 5), sin(i * 2.4) * 235 * math.sqrt((i + .5) / 22)), 34, ('#d0507e', '#c03a50', '#dc7a9c')[i % 3], g) for i in range(22)]; leaves(o, F, 'oval'); lavender(o, (0, y0 + H, -20), 420, 34, 2, '#a89a80')

@item('pl-fern', 'd1819', 'plant-stands', 'Трикрака стойка за папрат', 'Tripod fern stand', view=(18, 6), opt='pots', tex=.7)
def f(o):
    H = 900
    with o.hor(H): o.hoop(150, 10)
    for i in o.ring(10): o.rod(spl([(150, H), (142, H - 60), (100, H - 116), (14, H - 142)]), 7, 12)
    cring(o, (0, H - 72, 0), 138, 7); o.lathe([(12, 0), (20, 8), (30, 12), (30, 18), (.1, 20)], (0, H - 158, 0)); hammered(o, (0, 420, 0), (0, H - 146, 0), 17, 17, seed=3); o.lathe([(11, -20), (20, -12), (23, 0), (20, 12), (11, 20)], (0, 430, 0))
    for i in o.ring(3, 70): o.rod(spl([(4, 440), (46, 442), (72, 420), (104, 340), (230, 30), (246, 8)]), 15, e='-'); o.rod(spl([(238, 18), (252, 7), (300, 8)]), 14, 16, e='-f')
    with o.optional(): o.lathe([(.1, H - 136), (96, H - 112), (136, H - 58), (144, H - 4), (128, H - 6), (.1, H - 12)], mat='stone', col='#8a4a2c'); fern(o, (0, H - 10, 0), 380, 54, 2, '#2f6a2c', 58, .62)

def roundshelf(o, r, y, n=6, w=9, h=18):
    """A round shelf: a flat hoop with bars across."""
    cring(o, (0, y - h / 2, 0), r, 6, h)
    for i in range(n): x = (i - (n - 1) / 2) * 2 * r / (n + .6); q = math.sqrt(max(0, r * r - x * x)) - 2; o.bar((x, y - 7, -q), (x, y - 7, q), w, 5, n=(0, 1, 0))
@item('pl-spire', 'd1820', 'plant-stands', 'Заострена етажерка с корона от волути', 'Tapered étagère with a scroll crown', color='8017', view=(20, 6), opt='pots')
def f(o):
    r = lambda y: 236 - (236 - 118) * y / 1420; Y = (210, 570, 890, 1210)
    for i in o.ring(4, 45): o.rod(spl([(r(0), 6), (r(700), 700), (r(1420), 1420), (92, 1530), (34, 1600), (26, 1640)]), 13); o.rod(curl(spl([(26, 1640), (34, 1690), (62, 1700)]), 24, 1.2, -1), 11, e='-t'); o.lathe([(14, 0), (17, 3), (16, 9), (9, 13)], (r(0), 0, 0)); o.rod(spl([(r(0) - 6, 40), (110, 150), (0, 198)]), 9); [o.ball((r(y) + 6, y - 9, 0), 6) for y in Y]
    for y in Y: roundshelf(o, r(y) - 7, y)
    cring(o, (0, 1420, 0), r(1420) - 8, 7, 14); o.lathe([(28, 0), (32, 5), (28, 10)], (0, 1604, 0)); o.lathe([(10, 0), (8, 40), (14, 48), (8, 56), (7, 66)], (0, 1610, 0)); o.spear((0, 1672, 0), (0, 1772, 0), 17, 8); [o.leaf((s * 17, 1690, 0), 48, 18, 90 - s * 48, curl=.35) for s in (1, -1)]
    with o.optional():
        potted(o, (0, 1212, 0), 84, 'geranium', 2, 1., '#c98566', 140, ('#f4f2ec',)); potted(o, (0, 572, 0), 92, 'geranium', 3, 1., '#c98566', 150, ('#c01e2e', '#d83244')); scent(o, (-60, 892, 20), 2); scent(o, (50, 892, -10), 5); towels(o, (0, 892, 70), 200, 120, 2, ('#7c9a96',), 24)
        towels(o, (0, 214, 0), 270, 190, 4, ('#6f908c', '#7f9f9a'), 34); [o.lathe([(.1, -120), (34, -120), (42, -112), (42, 112), (34, 120), (.1, 120)], (0, 392, z), (1, 0, .12), mat='cloth', col='#6f908c', ang=60) for z in (-46, 46)]

@item('pl-cascade', 'd1821', 'plant-stands', 'Каскада с пет кошници и лозови листа', 'Cascade of five baskets with vine leaves', color='8017', scene='yard', view=(-10, 12), opt='pots', patina=('#b0854a', .4))
def f(o):
    X = px(975, 590, 2.3)
    def nest(c, r, z=0, n=14):
        x, y = c
        with o.at(x, y, z):
            for h, w in ((0, 6), (74, 7)): cring(o, (0, h, 0), r, w)
            cring(o, (0, 12, 0), r, 4)
            for i in o.ring(n): o.bar((r, 0, 0), (r, 74, 0), 4, rnd=True)
            for i in o.ring(5, 20):
                with o.at(r + 5, 44, 0, ry=90): o.vine((0, 0, 0), 46, 42, 20 * (i % 3) + 70)
            o.lathe([(.1, 1), (r - 5, 1), (r - 4, 7), (.1, 9)], mat='wicker', col='#d9a94c', seg=o.k.lod(40, 18)); [o.bar((x_, -3, -math.sqrt(r * r - x_ * x_)), (x_, -3, math.sqrt(r * r - x_ * x_)), 6, 4, n=(0, 1, 0)) for x_ in (-r * .4, r * .4)]
            with o.optional(): potted(o, (0, 10, 0), r * .62, ('ivy', 'geranium', 'leafy')[int(abs(x + y)) % 3], int(y), .8)
    nest(X((982, 128))[0], 150); B = [X((896, 362))[0], X((1050, 366))[0]]; nest(B[0], 128, 60); nest(B[1], 128, 60); nest(X((836, 548))[0], 118, 90); nest(X((1112, 548))[0], 118, 90)
    for z in (26, -26):
        for s in (1, -1):
            m = lambda *p: np.c_[X(*p) * A(s, 1), np.full(len(p), z)]
            o.rod(spl(m((1012, 130), (990, 178), (962, 226), (926, 290), (930, 340), (968, 388), (1008, 440), (1000, 512), (944, 566), (908, 580))), 9); o.rod(spl(m((966, 226), (1002, 250), (1022, 290), (1014, 334), (980, 374), (946, 424), (938, 480), (968, 538), (1008, 566), (1050, 580))), 8)
            q = lambda P: np.c_[P, np.full(len(P), z)]; u = lambda *p: X(*p) * A(s, 1)
            o.rod(q(curl(spl(u((980, 372), (1002, 396), (1000, 424))), 26, 1.2, -s)), 6, e='-t'); o.rod(q(curl(spl(u((975, 552), (1000, 536), (1010, 556))), 18, 1.1, -s)), 6, e='-t'); o.rod(q(curl(spl(u((975, 240), (990, 262), (990, 284))), 20, 1.2, -s)), 6, e='-t'); o.rod(q(curl(spl(u((975, 584), (1070, 580), (1108, 588))), 22, 1.15, -s)), 10, e='-t'); o.rod(q(spl(u((1000, 512), (1060, 528), (1112, 556)))), 8)
    for x, y in ((982, 224), (975, 372), (975, 512), (900, 582), (1050, 582)): p = X((x, y))[0]; o.bar((*p, -26), (*p, 26), 8, rnd=True)
    for s in (1, -1): x, y = X((975 + 137, 556))[0] * A(s, 1); o.bar((x, y, -26), (x, y, 96), 8, rnd=True); x, y = X((975 + 77, 368))[0] * A(s, 1); o.bar((x, y - 2, -26), (x, y - 2, 66), 8, rnd=True); o.bar((x, X((0, 584))[0][1], -110), (x, X((0, 584))[0][1], 110), 9, rnd=True); [o.foot(x, z, 12, 10) for z in (-104, 104)]

@item('pl-chair', 'd1823', 'plant-stands', 'Стол-цветарник с цвят от месинг', 'Plant chair with a brass flower', color='7016', scene='yard', view=(-12, 10), opt='pots', tex=.7)
def f(o):
    W, D, S_, H = 400, 360, 400, 960
    for s in (1, -1): hammered(o, (s * W / 2, 0, -D / 2), (s * (W / 2 + 6), H, -D / 2 - 20), 17, 17, seed=2 + s); hammered(o, (s * (W / 2 - 40), 0, D / 2), (s * (W / 2 - 46), S_, D / 2 - 6), 17, 17, seed=5 + s); o.ball((s * (W / 2 + 6), H + 12, -D / 2 - 20), 15, mat='metal', col='#8a4f2e'); o.lathe([(11, 0), (13, 3), (9, 8)], (s * (W / 2 + 6), H - 4, -D / 2 - 20), mat='metal', col='#8a4f2e'); o.bar((s * W / 2, S_, -D / 2), (s * (W / 2 - 46), S_, D / 2 - 6), 14, 8)
    z = -D / 2 - 14; o.bar((-W / 2 - 4, H - 70, z - 4), (W / 2 + 4, H - 70, z - 4), 14, rnd=True); o.bar((-W / 2, S_, -D / 2), (W / 2, S_, -D / 2), 14, 8); o.bar((-W / 2 + 46, S_, D / 2 - 6), (W / 2 - 46, S_, D / 2 - 6), 14, 8); c = (0, 720, z)
    for x in (-W / 2 + 4, 0, W / 2 - 4): o.bar((x, H - 74, z - 3), c, 9, rnd=True); o.bar(c, (x * .9, S_ + 4, z + 10), 9, rnd=True)
    with o.at(*c):
        for i in o.spin(16): sheetgrid(o, lambda u, v: (14 + 44 * u, (v - .5) * 15 * (.5 + 1.2 * u - .9 * u ** 5), 8 + 8 * sin(pi * u) - 3 * abs(v - .5)), 6, 2, 1.6, 'metal', '#b5732c')
        o.lathe([(17, 4), (17, 12), (11, 17), (.1, 19)], axis=(0, 0, 1), mat='metal', col='#7a4a22'); [o.ball((11, 0, 16), 2.6, mat='metal', col='#c98a3c') for _ in o.spin(o.n(9, 5))]
    cring(o, (0, S_, 0), 156, 7, 16); [o.bar((s * 156, S_ - 2, 0), (s * (W / 2 - 22), S_ - 2, 0), 12, 6) for s in (1, -1)]
    with o.optional(): o.lathe([(.1, S_ - 104), (60, S_ - 104), (104, S_ - 82), (140, S_ - 30), (152, S_ + 12), (166, S_ + 16), (164, S_ + 22), (146, S_ + 20), (130, S_ - 24), (.1, S_ - 30)], mat='gloss', col='#eef0ee', seg=o.k.lod(56, 24)); bush(o, (0, S_ + 6, 0), 210, 250, 230, 2, '#7fa06a', 48, 'ivy', 1.); ivy(o, (0, S_ + 40, 20), 330, 330, 17, 3, '#9ab88a', 48)

@item('pl-arc', 'd1824', 'plant-stands', 'Стъпаловидна стойка с голяма дъга', 'Stepped stand under a great arc', scene='yard', view=(-14, 10), opt='pots', tex=.5)
def f(o):
    X = px(155, 1268, 2.66); g = lambda x, y, z: (*X((x, y))[0], z)
    o.rod(np.r_[curl(spl(X((157, 900), (157, 735), (166, 697), (190, 682))), 44, 1.1, -1)[::-1], X((157, 900), (155, 1205))[1:]], 16, e='t-'); o.rod(spl([(*X((178, 684))[0], 0), (*X((225, 680))[0], 0), (*X((300, 690))[0], 0), (*X((375, 735))[0], 0), (*X((440, 815))[0], 0), (*X((486, 915))[0], 10), (*X((506, 1040))[0], 40), (*X((508, 1150))[0], 90), (*X((500, 1262))[0], 130)]), 15)
    o.rod(np.r_[curl(spl([(X((325, 900))[0][0], 940), (X((325, 0))[0][0], 1290), (X((330, 0))[0][0] + 6, 1370), (X((346, 0))[0][0], 1410)]), 46, 1.15, -1)[::-1], A([X((325, 0))[0][0], 940], [X((325, 0))[0][0], 10])], 14, e='t-')
    o.rod(np.r_[curl(spl(X((465, 1000), (465, 930), (474, 902))), 34, 1.1, -1)[::-1], X((465, 1000), (463, 1262))[1:]] , 14, e='t-')
    F = (300, 270); o.bar((F[0], 0, F[1]), (F[0], X((0, 800))[0][1], F[1]), 15, rnd=True); o.foot(F[0], F[1], 20, 9)
    pl = [(0 - 60, 40), (100, 6), (350, -4), (620, 24), (830, 110), (905, 200), (918, 260)]; o.rod(spl([(x, 8, z) for x, z in pl]), 16, 10, n=(0, 1, 0)); o.rod(spl([(-60, 8, 40), (-98, 8, 62), (-100, 8, 96), (-70, 8, 100), (-62, 8, 80)]), 14, 10, n=(0, 1, 0), e='-t'); o.rod(spl([(918, 8, 260), (900, 8, 320), (840, 8, 340), (800, 8, 318), (812, 8, 290), (846, 8, 296)]), 14, 10, n=(0, 1, 0), e='-t')
    y1, y2, y3 = X((0, 800), (0, 962), (0, 1138))[:, 1]
    for y, T_ in ((y1, ((2, 0), (450, 0), F)), (y2, (F, (452, 0), (824, 6))), (y3, (F, (826, 4), (926, 110)))):
        P = [(x, y, z) for x, z in T_]; o.rod([*P, P[0]], 8, 28, n=(0, 1, 0)); a, b, c = (A(*p) for p in P); n = 9; v, r1, r2 = (c, a, b) if y == y1 else (a, b, c)
        for i in range(1, n): t = i / n; o.bar(v + (r1 - v) * t, v + (r2 - v) * t, 12, 5, n=(0, 1, 0))
    for p, d, L, s in ((g(205, 768, 0), 62, 200, 1), (g(300, 770, 0), 118, 170, -1), (g(205, 768, 0), 150, 90, 1), (g(470, 1010, 6), 60, 200, 1), (g(478, 1060, 20), 70, 160, -1), (g(436, 872, 0), 78, 150, 1), (g(440, 900, 0), 30, 90, 1)): twigs(o, p, d, L, 2, 8, s)
    o.rod(spl([g(160, 797, 0), g(178, 770, 0), g(205, 768, 0)]), 8); o.rod(spl([g(318, 797, 0), g(312, 775, 0), g(300, 770, 0)]), 8)
    with o.optional(): potted(o, (520, y2 + 4, 90), 84, 'geranium', 2, 1.25, '#5a3024', 130, ('#d8a0c0', '#e4bcd2')); potted(o, (610, y3 + 4, 110), 104, 'geranium', 4, 1.3, '#6d3526', 170, ('#d89cc0', '#e8c4d8'))

@item('pl-gable', 'd1826', 'plant-stands', 'Етажерка за цветя с фронтон', 'Flower shelves with a gable', scene='yard', view=(-20, 12), opt='pots', color='9005')
def f(o):
    W, D = 900, 330
    for s in (1, -1):
        o.bar((s * W / 2, 0, 0), (s * W / 2, 1500, 0), 16); o.foot(s * W / 2, 0, 14); o.foot(s * W / 2, D, 14); o.bar((s * W / 2, 0, D), (s * W / 2, 620, D), 16); o.rod(curl(spl([(s * W / 2, 1440), (s * (W / 2 + 4), 1530), (s * (W / 2 + 40), 1570)]), 36, 1.15, -s), 13, e='-t')
        with o.at(s * W / 2, 0, 0, ry=-90):      # the front upright swings in between the two shelves and ends in a scroll
            o.rod(spl([(D, 1080), (D - 4, 1010), (D - 54, 900), (D - 70, 800), (D - 10, 720), (D, 640)]), 14); o.rod(curl(spl([(D - 60, 860), (D - 90, 790), (D - 70, 740)]), 24, 1.1, 1), 9, e='-t'); o.rod(curl(spl([(D, 1080), (D - 6, 1150), (D - 40, 1180)]), 26, 1.2, 1), 12, e='-t'); o.bar((0, 1080), (D, 1080), 14); o.bar((0, 640), (D, 640), 14); o.rod(curl(spl([(D - 10, 600), (D - 70, 560), (D - 90, 500)]), 26, 1.1, -1), 9, e='-t')
    for y in (640, 1080):
        with o.at(0, 0, D / 2): o.bar((-W / 2, y, D / 2), (W / 2, y, D / 2), 16); o.bar((-W / 2, y, -D / 2), (W / 2, y, -D / 2), 16); [o.bar((-W / 2, y - 6, z), (W / 2, y - 6, z), 8) for z in (-60, 60)]; o.top((W - 14, D - 16), y + 12, 12, 'stone', '#e6ddd8'); [o.box((-W / 2 + 8 + i * (W - 16) / 6, y + 11.4, -D / 2 + 8), (-W / 2 + 10.5 + i * (W - 16) / 6, y + 12.6, D / 2 - 8), 'stone', '#b9aca6', 0) for i in range(1, 6)]
    o.bar((-W / 2, 1360, 0), (W / 2, 1360, 0), 12); o.rod([(-W / 2 + 8, 1490, 0), (-250, 1500, 0), (0, 1690, 0), (250, 1500, 0), (W / 2 - 8, 1490, 0)], 13); o.rod(spl([(-W / 2, 1280), (-280, 1250), (-140, 1300), (0, 1410), (140, 1300), (280, 1250), (W / 2, 1280)]), 10); o.bar((0, 1410, 0), (0, 1690, 0), 10); o.rose((0, 1410, 4), 24, 8)
    for s in (1, -1): cscroll(o, (s * 40, 1390), (s * 220, 1470), 18, 8, s=s, bow=.4)
    with o.optional(): potted(o, (-300, 1092, 170), 96, 'bush', 1, 1.25, h=140); planter(o, 300, 80, 130, (-10, 1092, 190), '#a8543a'); potted(o, (190, 1092, 200), 44, 'leafy', 2, .5); potted(o, (330, 1092, 170), 92, 'ivy', 3, 1.5, h=160); potted(o, (-300, 652, 170), 66, 'leafy', 4); basketry(o, (-60, 652, 170), 230, 160, 70, '#8a5a34'); bush(o, (-60, 700, 170), 90, 70, 60, 5, '#5a7a3a', 34); potted(o, (290, 652, 170), 88, 'bush', 6, 1.2, '#3a332e', 100)

@item('pl-pyramid', 'd1829', 'plant-stands', 'Пирамида за четири саксии', 'Pyramid stand for four pots', view=(24, 10), opt='pots', tex=.6)
def f(o):
    H = 1180; r = lambda y: 330 - 290 * y / H
    for i in o.ring(3, 90): o.bar((r(0), 8, 0), (r(H), H, 0), 14, twist=0 if o.phone else 16); o.rod(curl([(r(60), 60), (r(0) + 6, 14)], 24, 1.1, 1), 12, e='-t'); o.ball((r(H * .5) + 4, H * .5, 0), 9)
    def face(a):      # the scrolls between two legs
        p = lambda y, s: (r(y) * .5, y, s * r(y) * .866)
        with o.at(ry=a):
            for y, h in ((150, 150), (430, 130)):
                for s in (1, -1): q = lambda u, v: (r(y + v) * .5, y + v, u * r(y + v) * .866); o.rod(spl([q(s * .94, 0), q(s * .5, h * .5), q(s * .22, h * .1), q(s * .1, h * .42), q(s * .22, h * .72), q(s * .36, h * .5)]), 8, n=(1, .28, 0), e='-t'); o.rod(spl([q(s * .94, h * 1.4), q(s * .62, h * 1.1), q(s * .56, h * .8), q(s * .74, h * .74), q(s * .76, h * .94)]), 7, n=(1, .28, 0), e='-t')
            o.bar(p(120, 1), p(120, -1), 10, rnd=True); o.bar(p(660, 1), p(660, -1), 9, rnd=True)
    for i in range(3): face(-(150 + 120 * i))
    o.lathe([(50, 0), (54, 6), (40, 12), (.1, 14)], (0, H - 8, 0)); cring(o, (0, H + 40, 0), 92, 7); dish(o, (0, H, 0), 84, 16); [o.bar((82, H + 6, 0), (91, H + 40, 0), 7) for _ in o.ring(3)]
    for x, y, z, rr in ((0, 690, 160, 96), (0, 170, 60, 110), (330, 440, 30, 84)):
        dish(o, (x, y - 60, z), rr * .8, 14); cring(o, (x, y + 10, z), rr, 7); [o.rod([(x + rr * .74 * cos(a), y - 56, z + rr * .74 * sin(a)), (x + rr * cos(a), y + 8, z + rr * sin(a))], 7) for a in (0, 2.1, 4.2)]
        if x: o.rod(curl(spl([(x - rr, y + 10, z), (190, y + 34, z), (120, y - 40, 60)])[:, :2], 30, .9, 1), 10, e='-t'); o.bar((120, y - 20, 0), (x - rr, y + 10, z), 10, rnd=True)
        else: [o.bar((s * rr * .5, y + 6, z - rr * .85), (s * r(y) * .5, y + 4, -r(y) * .2 if y > 400 else r(y) * .25), 9, rnd=True) for s in (1, -1)]
    with o.optional(): potted(o, (0, H + 10, 0), 92, 'ivy', 1, 1.5, green='#7fa83a'); potted(o, (0, 640, 160), 86, 'geranium', 2, 1.05, cols=('#d23a34', '#e05a48')); potted(o, (0, 122, 60), 98, 'geranium', 3, 1.05, cols=('#d23a34', '#e05a48'))

# ---- stands, screens and carts -----------------------------------------------------------------------------------------------------------
def climb(o, P, seed=1, col='#2f6a34', leaf=46, dens=1.):
    """A vine climbing along P with leaves turned to the viewer."""
    g = np.random.RandomState(seed); P = spl(P, 6); L = []
    with o.mat('cloth', '#55642f'): stem(o, P, 4)
    for p in res(P, max(4, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / (leaf * .42) * dens))): L.append((p, A(g.uniform(-1, 1), g.uniform(-1, .5), .4), A(0, .3, 1) + g.uniform(-.4, .4, 3), leaf * g.uniform(.65, 1.2), leaf * .95, tint(g, col, .3)))
    leaves(o, L)

@item('pl-lady', 'd1830', 'plant-stands', 'Стройна стойка за цветя с волути', 'Slender flower stand with volutes', view=(14, 6), opt='pots', tex=.4)
def f(o):
    for i in o.ring(3, 90): o.rod(np.r_[curl(spl([(24, 640), (32, 740), (80, 830), (112, 860)]), 30, 1.15, -1)[::-1], curl(spl([(24, 640), (28, 520), (60, 360), (112, 200), (138, 100), (116, 30), (84, 8)]), 44, 1.25, -1)[1:]], 13, e='t'); o.foot(104, 0, 11, 8)
    cring(o, (0, 812, 0), 62, 9); cring(o, (0, 872, 0), 116, 8, 18); o.lathe([(30, -9), (36, -5), (36, 5), (30, 9)], (0, 600, 0)); cring(o, (0, 210, 0), 98, 8); [o.bar((62, 812, 0), (114, 868, 0), 8, rnd=True) for _ in o.ring(3, 30)]; [o.bar((0, 816, 0), (62, 816, 0), 9, 4, n=(0, 1, 0)) for _ in o.ring(3, 90)]
    with o.optional(): bowl(o, (0, 822, 0), 104, 110, '#e8e4da'); bush(o, (0, 920, 0), 130, 150, 130, 3, '#4a7a3a', 44); ivy(o, (0, 930, 0), 190, 190, 9, 4, '#5a8a44', 36); F = []; g = np.random.RandomState(1); [umbel(F, (cos(i * 2.4) * 120, 960 + 50 * sin(i * 5), sin(i * 2.4) * 120), 20, '#b02a3c', g, 12) for i in range(8)]; leaves(o, F, 'oval')

@item('pl-obelisk', 'd1831', 'plant-stands', 'Обелиск за увивни растения', 'Obelisk for climbing plants', scene='yard', view=(12, 6), opt='pots', tex=.25)
def f(o):
    r = [(104, 0), (112, 180), (121, 420), (124, 620), (116, 780), (92, 960), (60, 1100), (36, 1190)]; q = lambda y: float(np.interp(y, [b for _, b in r], [a for a, _ in r]))
    for _ in o.ring(10, 9): o.rod(spl(r), 4, 17); 
    for y in (0, 600): hoopring(o, [(q(y) + 2, y), (q(y) + 6, y), (q(y) + 6, y + 20), (q(y) + 2, y + 20)]); [o.lathe([(6, 0), (5, 3), (.1, 4)], (q(y) + 6, y + 10, 0), (1, 0, 0)) for _ in o.ring(10, 9)]
    for i in range(4): R_ = 50 - i * 6; o.lathe([(R_ - 6, 0), (R_, 3), (R_ + 2, 7), (R_, 11), (R_ - 6, 14)], (0, 1150 + i * 14, 0), mat='metal', col='#a8663a')
    o.lathe([(30, 0), (32, 10), (18, 16), (13, 24)], (0, 1206, 0)); o.ball((0, 1254, 0), 32)
    with o.optional():
        pot(o, (0, -6, 0), 176, 250, '#c0683c', False); bush(o, (0, 225, 0), 190, 200, 210, 3, '#8aa83a', 60, 'oval', .5); ivy(o, (0, 240, 0), 230, 260, 14, 5, '#5f8f34', 40); F = []; g = np.random.RandomState(1); [umbel(F, (-150 + i * 14, 330 + i % 3 * 24, 110), 22, '#f4f0e8', g, 12) for i in range(5)]; leaves(o, F, 'oval')
        climb(o, [(100, 260, 60), (60, 480, 110), (-90, 640, 90), (-40, 820, 90)], 3, '#6a9a3a', 42)

@item('pl-copperbowl', 'd1833', 'plant-stands', 'Висяща медна купа в кована клетка', 'Hanging copper bowl in a forged cage', scene='yard', hang=1450, view=(6, 4), opt='pots', tex=.35)
def f(o):
    R_ = 175; Y = 300; b = spl([(6, 34), (60, 40), (118, 74), (158, 140), (172, 230), (178, Y)])
    o.shade(b, t=2.4, mat='copper', col='#d08258', seg=o.k.lod(72, 30)); hoopring(o, [(176, Y - 4), (181, Y - 2), (181, Y + 3), (175, Y + 3)], mat='copper', col='#d08258')
    cring(o, (0, Y - 6, 0), R_ + 12, 8)
    for i in o.ring(4, 90):
        for z in (-11, 11):
            with o.at(0, 0, z): o.rod(spl([(16, 14), (74, 18), (148, 66), (194, 146), (206, 226), (191, Y - 8)]), 7)
        o.rod(curl(spl([(191, Y - 30), (196, Y + 30), (214, Y + 62)]), 32, 1.35, -1), 9, e='-t'); o.rod(curl(spl([(199, Y - 40), (214, Y - 10), (226, Y - 6)]), 15, 1.1, -1), 7, e='-t'); o.bar((190, Y - 40, -11), (190, Y - 40, 11), 7)
    o.lathe([(.1, 4), (24, 6), (30, 14), (24, 24), (.1, 26)]); o.lathe([(.1, -30), (10, -26), (14, -16), (9, -6), (8, 6)]); [o.rod(curl(spl([(4, -2), (24, -10), (38, -26)]), 14, 1.15, -1), 6, e='-t') for _ in o.ring(4, 45)]
    top = (0, 820, 0)
    for i in o.ring(4, 45): o.lathe([(7, -5), (10, 0), (7, 5)], (R_ + 14, Y - 4, 0)); o.chain((R_ + 14, Y + 6, 0), top, 9, 3.4)
    with o.at(0, 836, 0): o.hoop(20, 6)
    o.rod(spl([(0, 852, 0), (16, 866, 0), (14, 890, 0), (0, 900, 0), (0, 950, 0)]), 7)
    with o.optional():
        bush(o, (0, Y - 6, 0), 160, 60, 260, 2, '#6d6a30', 30, 'olive', .3); g = np.random.RandomState(6); L = []
        for i in range(34): a = i * 2.4; e = rad(-8 + 62 * i / 34); d = A(cos(a) * cos(e), sin(e), sin(a) * cos(e)); p = A(0, Y + 20, 0) + d * 60; l = g.uniform(110, 175); n = A(-d[0] * .3, 1, -d[2] * .3); L += [(p, d, n, l, l * .84, tint(g, '#8fae3c', .2)), (p + d * l * .1 + A(0, 5, 0), d, n, l * .72, l * .5, tint(g, '#7a2238', .2))]
        leaves(o, L, 'oval')

def potbasket(o, at, r=88, h=90, n=10):
    """A little basket of loops that takes a pot."""
    with o.at(*at):
        for y, k in ((h, 1), (h * .45, .93), (0, .62)): cring(o, (0, y, 0), r * k, 5)
        for _ in o.ring(n): o.rod(spl([(r, h), (r * .95, h * .5), (r * .62, 0), (0, -2)]), 4)
        for _ in o.ring(n, 180 / n): o.rod([(r * 1.0 * cos(rad(16)), h, r * sin(rad(16))), (r * .97, h * .5, 0), (r * 1.0 * cos(rad(16)), h, -r * sin(rad(16)))], 3.5)
@item('pl-screen', 'd1834', 'plant-stands', 'Параван за цветя с три крила', 'Three-panel plant screen', scene='room', view=(6, 6), opt='pots', tex=.4)
def f(o):
    W = 410; C = 140
    def leafrow(x, ys, s):
        for i, y in enumerate(ys): o.vine((x, y, 6), 50, 44, 90 + s * 50 * (-1) ** i); o.rod(spl([(x, y + 60), (x - s * 7, y + 36), (x, y + 8)]), 4)
    for side in (1, -1):
        with o.tf(S(side, 1, 1)), o.at(C + 10, 0, 0, ry=-34):
            for x in (0, W): o.bar((x, 0, 0), (x, 1560 if x == 0 else 1490, 0), 13, rnd=True); o.foot(x, 0, 12, 8)
            o.ball((W, 1500, 0), 12); o.spear((W, 1504, 0), (W, 1556, 0), 8, 7)
            for x in (44, W - 44): o.bar((x, 150, 0), (x, 1470 if x > 60 else 1590, 0), 8, rnd=True)
            leafrow(22, (1330, 1180, 420, 270), 1); leafrow(W - 22, (1330, 1180, 420, 270), -1)
            for d in (0, 26): o.rod(spl([(W, 1470 - d), (W - 44, 1436 - d), (W - 110, 1456 - d), (W - 180, 1560 - d), (W - 260, 1660 - d), (W - 340, 1690 - d), (W - 396, 1650 - d), (2, 1560 - d)]), 9 if d else 11)
            o.rod(curl(spl([(4, 1540), (30, 1620), (78, 1622)]), 34, 1.25, -1), 8, e='-t'); o.rod(curl(spl([(W - 6, 1440), (W - 30, 1500), (W - 62, 1506)]), 26, 1.2, 1), 8, e='-t'); [o.leaf((W - x, y, 6), 60, 26, r, curl=.3) for x, y, r in ((160, 1540, 30), (250, 1660, 150), (200, 1600, 70))]
            o.rod(spl([(0, 170), (46, 146), (110, 80), (180, 60), (250, 110), (320, 160), (370, 130), (W, 60)]), 11); o.rod(curl(spl([(6, 130), (50, 70), (66, 40)]), 30, 1.2, 1), 8, e='-t'); o.rod(curl(spl([(W - 6, 100), (W - 60, 50), (W - 90, 60)]), 26, 1.2, -1), 8, e='-t')
            for y0, y1, s in ((620, 1090, 1), (620, 1090, -1)): x = 0 if s > 0 else W; o.rod(curls(spl([(x + s * 20, 1060), (x + s * 70, 960), (x + s * 40, 850), (x + s * 16, 760)]), (22, 1.2, s), (16, 1.1, -s)), 7, e='t'); o.rod(curls(spl([(x + s * 20, 560), (x + s * 66, 640), (x + s * 40, 720), (x + s * 16, 760)]), (22, 1.2, -s), (16, 1.1, s)), 7, e='t')
            for y, r in ((980, 92), (380, 88)) if side < 0 else ((1170, 78), (560, 92)): potbasket(o, (W / 2, y, 60), r); o.bar((44, y + 90, 0), (W - 44, y + 90, 0), 8, rnd=True); [o.bar((W / 2 + s * r * .7, y + 90, 0), (W / 2 + s * r * .7, y + 90, 8), 7) for s in (1, -1)]
            with o.optional():
                for j, (y, r) in enumerate(((980, 92), (380, 88)) if side < 0 else ((1170, 78), (560, 92))):
                    if side > 0 and j == 0: o.candle((W / 2, y + 8, 60), 70, 34, lamp=False)
                    else: potted(o, (W / 2, y + 4, 60), r * .8, 'ivy', j + 2, 1.45, '#a8623a', green='#3f6a34')
    for s in (1, -1):
        for x in (C - 18, C + 6): o.bar((s * x, 0, 0), (s * x, 1640, 0), 9, rnd=True)
        n = o.n(38, 26); o.rod([(s * (C - 18 + 24 * (i % 2)), 90 + 1500 * i / n, 0) for i in range(n + 1)], 5); o.ball((s * (C - 6), 1660, 0), 13); o.box((min(s * (C - 24), s * (C + 12)), 1634, -8), (max(s * (C - 24), s * (C + 12)), 1646, 8)); o.foot(s * (C - 6), 0, 16, 9)
        o.rod(spl([(s * (C - 18), 1600), (s * 100, 1690), (s * 50, 1740), (s * 20, 1800), (0, 1870)]), 10); o.rod(curl(spl([(s * 16, 1800), (s * 44, 1830), (s * 40, 1870)]), 20, 1.2, s), 7, e='-t'); o.rod(curl(spl([(s * (C - 18), 1560), (s * 80, 1600), (s * 40, 1660)]), 26, 1.2, s), 8, e='-t')
        o.rod(curls(spl([(0, 80), (s * 60, 150), (s * 70, 220), (s * 30, 250)]), None, (26, 1.2, s)), 9, e='-t'); o.rod(curl(spl([(s * (C - 18), 120), (s * 70, 60), (s * 30, 50)]), 22, 1.2, -s), 8, e='-t')
    o.bar((-C + 18, 1600, 0), (C - 18, 1600, 0), 9, rnd=True); o.bar((-C + 18, 90, 0), (C - 18, 90, 0), 10, rnd=True); o.lathe([(10, 0), (14, 5), (9, 14), (16, 26), (9, 38), (6, 60)], (0, 1862, 0)); o.basket((0, 1918, 0), (0, 1980, 0), 14, 4, 5); o.spear((0, 1984, 0), (0, 2060, 0), 14, 7)
    for y, r in ((1300, 70), (720, 80)): potbasket(o, (0, y, 50), r, 80); o.bar((-C + 18, y + 80, 0), (C - 18, y + 80, 0), 8, rnd=True)
    with o.optional(): o.candle((0, 1308, 50), 80, 32, '#d8a050', lamp=False)

@item('pl-lancet', 'd1835', 'plant-stands', 'Кашпа с две островърхи арки', 'Planter between two lancet arches', color='8017', scene='yard', view=(-52, 14), opt='pots', tex=.6)
def f(o):
    L, B, H = 900, 520, 960
    for s in (1, -1):
        with o.at(s * L / 2, 0, 0, ry=90):
            P = np.r_[[(-B / 2, 60)], spl([(-B / 2, 60), (-B / 2 - 14, 300), (-B / 2 + 14, 560), (-B * .28, 800), (0, H)]), spl([(0, H), (B * .28, 800), (B / 2 - 14, 560), (B / 2 + 14, 300), (B / 2, 60)])[1:]]; o.rod(P, 16, 16)
            for x, h in ((0, 800), (-150, 610), (150, 610)): o.bar((x, 70, 0), (x, h - 60, 0), 11, rnd=True); o.spear((x, h - 24, 0), (x, h + 62, 0), 22, 10); [o.rod(curl(spl([(x, h - 40), (x + t * 14, h - 14), (x + t * 32, h - 20)]), 11, 1.1, -t), 6, e='-t') for t in (1, -1)]; o.box((x - 12, h - 44, -9), (x + 12, h - 30, 9))
            for y in (80, 190): o.bar((-B / 2, y, 0), (B / 2, y, 0), 13)
            for t in (1, -1): o.bar((t * B / 2, 330, 0), (t * 150, 330, 0), 9); o.rod(curls(spl([(t * 10, 520), (t * 70, 500), (t * 126, 410), (t * 60, 330), (t * 8, 260)]), (34, 1.3, t), (30, 1.3, -t)), 10, e='t'); o.rod(curls(spl([(t * 8, 260), (t * 40, 240), (t * 60, 216)]), None, (18, 1.1, -t)), 8, e='-t')
    for y, d in ((190, B / 2 - 30), (80, B / 2 - 90)): [o.bar((-L / 2, y, s * d), (L / 2, y, s * d), 13) for s in (1, -1)]
    o.bar((-L / 2, 74, 0), (L / 2, 74, 0), 13); [o.bar((s * L / 2, 190, t * (B / 2 - 30)), (s * L / 2, 190, t * B / 2), 11) for s in (1, -1) for t in (1, -1)]
    d = B / 2 - 30; S_ = spl([(d - 2, 200), (d - 22, 150), (d - 66, 92), (90, 66), (0, 62)])
    for i in range(17):
        with o.at(-L / 2 + L * (i + .5) / 17, 0, 0, ry=-90): o.rod(np.r_[curl(S_[::-1], 17, 1.1, -1)[::-1], curl(S_[::-1] * A(-1, 1), 17, 1.1, 1)[1:]], 4, 20, e='s')
    for s in (1, -1): [o.foot(s * L / 2, t * B / 2, 14, 60) for t in (1, -1)]
    with o.optional(): soil(o, 860, 300, 160); fern(o, (240, 160, 0), 360, 40, 2, '#7fae4a', 40, .4, .8); grass(o, (220, 160, 0), 430, 230, 90, 3, '#8fb45a', 8); grass(o, (-220, 160, 0), 380, 190, 90, 4, '#7fa850', 8); F = []; g = np.random.RandomState(1); [umbel(F, (240 + cos(i * 2.4) * 170, 480 + 40 * sin(i * 3), sin(i * 2.4) * 170), 24, '#f2f2ea', g, 12) for i in range(9)]; leaves(o, F, 'oval')

@item('pl-trellis', 'd1836', 'plant-stands', 'Сводеста решетка с два коша', 'Arched trellis with two baskets', scene='yard', view=(-12, 8), opt='pots', tex=.3)
def f(o):
    Y = 1700
    for r, w in ((450, 13), (290, 9), (130, 9)): o.rod(np.r_[[(-r, 20, 6)], np.c_[arc(0, Y, r, 180, 0, 36), np.full(37, 6)], [(r, 20, 6)]], w)
    for a in (35, 62, 90, 118, 145): o.bar((130 * cos(rad(a)), Y + 130 * sin(rad(a)), 6), (450 * cos(rad(a)), Y + 450 * sin(rad(a)), 6), 8, rnd=True)
    for i in range(10): y = 160 + 160 * i; o.bar((-450, y, 6), (450, y, 6), 8, rnd=True)
    for s in (1, -1): o.rod([(s * 450, 20, 6), (s * 450, 6, 40)], 13); o.box((s * 450 - 16, 1500, -2), (s * 450 + 16, 1520, 4))
    flarebasket(o, 1240, 330, 260, 110, 35, 20, 90, 10, 5, 34); flarebasket(o, 620, 210, 190, 50, 21, 900, 50, 9, 4, 30)
    with o.optional(): [climb(o, P, i, '#2f6a34', 60, .8) for i, P in enumerate(([(-300, 200, 60), (-330, 500, 30), (-440, 800, 26), (-380, 1100, 30), (-400, 1500, 26), (-300, 1860, 26)], [(380, 150, 60), (400, 500, 30), (440, 900, 26), (420, 1250, 30), (440, 1540, 26)], [(-60, 120, 80), (-100, 420, 40), (20, 640, 34), (200, 760, 40), (300, 980, 60)]))]; soil(o, 980, 200, 60, 0, 130); [potted(o, (x, 60, 150), 70, 'ivy', 3 + i, 1.1, green='#3a7038') for i, x in enumerate((-330, 0, 330))]

@item('pl-cart', 'd1837', 'plant-stands', 'Кована количка за цветя', 'Wrought-iron flower cart', scene='yard', view=(-14, 12), opt='pots', color='8017', tex=.3)
def f(o):
    ax, az = 290, 165; yb, yt = 520, 740; E = lambda a, k=1.: (ax * k * cos(rad(a)), az * k * sin(rad(a))); rg = lambda y, k, w, d=None: o.rod([(E(a, k)[0], y, E(a, k)[1]) for a in np.linspace(0, 360, 49)], w, d, n=(0, 1, 0))
    rg(yb, .92, 9); rg(yt, 1, 9); rg(yt + 44, 1.02, 7); rg(yb - 22, .9, 7); n = 20
    for i in range(n):
        a = 360 * i / n; b = 360 / n * 1.5
        for t in (1, -1): o.rod([(*(lambda q: (q[0], yb + (yt - yb) * u, q[1]))(E(a + t * b * u, .92 + .08 * u)),) for u in (0, .5, 1)], 5)
        if i % 2 == 0: q0, q1, m = E(a - 3.5, 1.02), E(a + 3.5, 1.02), E(a, 1.03); o.rod(spl([(q0[0], yt - 4, q0[1]), (q0[0], yt + 66, q0[1]), (m[0], yt + 84, m[1]), (q1[0], yt + 66, q1[1]), (q1[0], yt - 4, q1[1])]), 6)
    for i in range(6): x = -ax * .8 + ax * 1.6 * i / 5; z = az * .92 * math.sqrt(max(0, 1 - (x / (ax * .92)) ** 2)); o.bar((x, yb, -z), (x, yb, z), 7, rnd=True)
    for s in (1, -1):
        for t in (-46, 0, 46):      # fans of volutes over both ends
            q = E(t if s > 0 else 180 - t); 
            with o.at(q[0], yt, q[1], ry=-t if s > 0 else 180 + t): o.rod(curl(spl([(-4, -70), (0, 0), (10, 40), (44, 60)]), 44, 1.5, -1), 7, e='-t')
    for z in (95, -95): o.rod(curl(spl([(236, yb), (252, yt + 40), (290, yt + 150), (360, yt + 210), (420, yt + 176)]), 44, 1.1, -1) @ A([1, 0, 0], [0, 1, 0]) + A(0, 0, z), 11, e='-t')
    o.bar((372, yt + 208, -95), (372, yt + 208, 95), 11, rnd=True)
    for z in (100, -100): o.bar((230, 0, z), (230, yb, z), 11, rnd=True); o.foot(230, z, 10, 8); [o.bar((x, 165, z), (x, yb, z), 9, rnd=True) for x in (-172, -138)]
    lx = lambda k: [(E(a)[0] * k - 10, E(a)[1] * k * .92) for a in np.linspace(0, 360, 41)]
    for y, w in ((206, 9), (262, 7)): flat(o, lx(.95), y, w, w)
    for i in range(9): x = -10 + ax * .9 * (i / 4 - 1) * .92; z = az * .86 * math.sqrt(max(0, 1 - ((x + 10) / (ax * .95)) ** 2)); o.bar((x, 204, -z), (x, 204, z), 14, 4, n=(0, 1, 0))
    for a in range(0, 360, 36): 
        q = E(a, .93)
        with o.at(q[0] - 10, 262, q[1] * .93, ry=90 - a): o.rod(curls(bez((-44, 0), (-40, 60), (40, 60), (44, 0)), (13, 1.1, 1), (13, 1.1, -1)), 5, e='t')
    o.bar((-155, 165, -196), (-155, 165, 196), 13, rnd=True)
    for z in (188, -188):
        with o.at(-155, 165, z):
            o.hoop(158, 11, 13); o.lathe([(17, -14), (21, -9), (21, 9), (17, 14)], axis=(0, 0, 1))
            for _ in o.spin(5, 18): o.bar((16, 0), (152, 0), 7, rnd=True); [o.rod(curl(spl([(150 * cos(rad(36 * t)), 150 * sin(rad(36 * t))), (104, 58 * t), (70, 46 * t)]), 24, 1.2, t), 6, e='-t') for t in (1, -1)]
    with o.optional(): [potted(o, (x, yb + 6, z), 76, k, i, 1.1, cols=c) for i, (x, z, k, c) in enumerate(((-170, 0, 'geranium', ('#c0263a',)), (0, 30, 'fern', ('#c0263a',)), (170, -10, 'geranium', ('#e08ab0', '#f0c0d4'))))]; [potted(o, (x, 210, 0), 70, 'ivy', 5 + i, 1.) for i, x in enumerate((-60, 120))]

def stairs(o, T_, k=1., z=118):
    """Two scrolled sides that climb from pot to pot. T_ = height and place of the rings."""
    X = px(850, 1078, 2.35 * k)
    for t in (1, -1):
        with o.at(0, 0, t * z):
            o.rod(np.r_[curl(spl(X((900, 934), (840, 942), (772, 966), (734, 1010), (738, 1056), (772, 1076))), 58 * k, 1.05, 1)[::-1], curl(spl(X((900, 934), (938, 900), (958, 850), (956, 786), (968, 768))), 32 * k, 1.2, -1)[1:]], 15 * k + 1, e='t')
            o.rod(curls(spl(X((906, 930), (896, 960), (912, 982), (946, 972), (962, 920), (950, 868))), (24 * k, 1.1, 1), None), 13 * k + 1, e='t-'); o.rod(curls(spl(X((776, 976), (800, 1010), (826, 1014), (846, 984))), (36 * k, 1.2, 1), (20 * k, 1.1, 1)), 11 * k, e='t'); o.rod(curls(spl(X((846, 946), (858, 968), (880, 966), (890, 940))), (22 * k, 1.1, -1), (20 * k, 1.1, 1)), 10 * k, e='t'); o.rod(curl(spl(X((930, 905), (918, 880), (896, 884))), 24 * k, 1.2, 1), 10 * k, e='-t')
            o.rod(spl(X((956, 850), (976, 900), (968, 960), (962, 990), (974, 1020), (978, 1072))), 13 * k + 1); o.rod(curl(spl(X((978, 1060), (980, 1074), (996, 1076))), 14 * k, 1, 1), 11 * k, e='-t')
    for x, y, r in T_:
        c = X((x, y))[0]; cring(o, (*c, 0), r, 8, 16); cring(o, (c[0], c[1] - 80 * k, 0), r * .72, 7); [o.rod([(r * cos(rad(a)) + c[0], c[1], r * sin(rad(a))), (r * .72 * cos(rad(a)) + c[0], c[1] - 80 * k, r * .72 * sin(rad(a)))], 6) for a in (45, 135, 225, 315)]; [o.bar((c[0], c[1], t * r), (c[0], c[1] - 6, t * z), 9, rnd=True) for t in (1, -1)]
    for q in ((740, 1040), (850, 945), (957, 830), (977, 1030)): p = X(q)[0]; o.bar((*p, -z), (*p, z), 9, rnd=True)
@item('pl-stairs', 'd1838', 'plant-stands', 'Две стъпаловидни стойки с волути', 'Pair of stepped scroll stands', view=(-16, 10), opt='pots')
def f(o):
    A_, B_ = ((770, 948, 100), (858, 896, 100), (962, 752, 96)), ((790, 958, 98), (938, 846, 100))
    with o.at(-230, 0, 0, ry=8): stairs(o, A_)
    with o.at(560, 0, -40, ry=164): stairs(o, B_, .8, 110)
    with o.optional():
        for (x0, z0, ry, k, T_, cs) in ((-230, 0, 8, 1., A_, (('#e0564a', '#e87a68'), ('#e8a0bc', '#f0c4d6'), ('#e8c03a', '#f0d468'))), (560, -40, 164, .8, B_, (('#f0f0ea', '#e8d8a0'), ('#f4f2ec', '#8a7ab8')))):
            with o.at(x0, 0, z0, ry=ry):
                for i, ((x, y, r), c) in enumerate(zip(T_, cs)): p = px(850, 1078, 2.35 * k)((x, y))[0]; pot(o, (p[0], p[1] - 90 * k, 0), r * .86, 110, '#4a5a3c', False); bush(o, (p[0], p[1] + 6, 0), 120, 90, 90, i + 1, '#3f7038', 54); flowers(o, (p[0], p[1] + 10, 0), 150, 130, 22, c, 25, seed=i + 2)

@item('pl-terrace', 'd1842', 'plant-stands', 'Три стъпала с медни корита', 'Three steps with copper trays', scene='yard', view=(32, 14), opt='pots', tex=.3)
def f(o):
    W, D = 940, 190; T_ = ((250, 500), (530, 270), (820, 40))
    for y, z in T_:
        basin(o, W, D, [(10, 0), (4, 4), (0, 52), (-3, 56)], (0, y, z + D / 2), 12, 'metal', '#d08a5c', 3); [o.bar((-W / 2 + 6, y - 4, z + D / 2 + t * (D / 2 - 16)), (W / 2 - 6, y - 4, z + D / 2 + t * (D / 2 - 16)), 22, 5, n=(0, 1, 0)) for t in (1, -1)]
    for x in (-W / 2 + 70, -120, 120, W / 2 - 70):
        with o.at(x, 0, 0, ry=-90):
            if abs(x) > 200: o.rod(np.r_[curl(spl([(20, 860), (20, 980), (10, 1030), (-8, 1046)]), 24, 1.05, 1)[::-1], [(20, 850), (20, 0)]], 7, 36, e='s-'); o.rod([(20, 14), (540, 14)], 6, 30); o.bar((260, 14), (260, 526), 7, 34)
            for i, (y, z) in enumerate(T_):      # a hook over the front edge, and the curved strut below it
                o.rod(np.r_[[(20 if abs(x) > 200 else z + 10, y - 8), (z + D - 20, y - 8)], spl([(z + D - 4, y - 6), (z + D + 6, y + 20), (z + D + 8, y + 54)]), curl([(z + D + 8, y + 54), (z + D + 6, y + 66)], 19, .85, 1)[2:]], 6, 32, e='-s')
                b = (T_[i - 1][1] + D * .55, T_[i - 1][0] + 40) if i else (z + D - 60, 2); o.rod(spl([(z + D - 8, y - 14), (z + D - 10, y - 70), (z + D - 66, y - 130), (b[0] + (0 if i else 6), b[1] + 60), (b[0] + (24 if i else 70), b[1])]) if i else spl([(z + D - 8, y - 14), (z + D - 12, y - 80), (z + D - 70, y - 150), (z + D - 78, 60), (z + D - 40, 5), (z + D - 6, 4)]), 6, 32)
    with o.optional():
        potted(o, (-260, 828, 135), 78, 'leafy', 2, 1.7, '#c97a4c', 120, green='#5a8a3a'); potted(o, (-70, 828, 135), 62, 'ivy', 3, 1.3, green='#7fa03a'); potted(o, (-250, 538, 365), 70, 'bush', 4, 1.3, green='#7fae3c'); potted(o, (40, 538, 365), 60, 'leafy', 5, .8); potted(o, (-300, 258, 595), 78, 'ivy', 6, 1.5, green='#7f9f3a'); potted(o, (140, 258, 595), 80, 'geranium', 7, 1.1, cols=('#e07ab0',)); wateringcan(o, (520, 0, 760), '#d8cc98', 200); potted(o, (700, 0, 420), 130, 'bush', 8, 1.3, green='#5f963a'); pot(o, (330, 0, 800), 70, 100, '#c07a4c', False)

@item('pl-penny', 'd1844', 'plant-stands', 'Голямо градинско колело за цветя', 'Large garden penny-farthing planter', scene='yard', view=(-10, 6), opt='pots', tex=.3)
def f(o):
    X = px(633, 332, 4.1); p3 = lambda *p, z=0: np.c_[X(*p), np.full(len(p), z)]; c = X((633, 232))[0]; r = c[1]; d = X((870, 278))[0]; r2 = d[1]
    for (x, y), R_, n, w in ((c, r, 22, 20), (d, r2, 16, 18)):
        with o.at(x, y): o.hoop(R_ - w / 2, w); o.hoop(R_ - w - 5, 6, 12); o.lathe([(15, -46), (24, -40), (20, -10), (20, 10), (24, 40), (15, 46)], axis=(0, 0, 1)); [o.bar((18, 0, (-1) ** i * 14), (R_ - w - 4, 0, 0), 6, rnd=True) for i in o.spin(n)]
    for z in (30, -30): o.rod(spl([(*X((641, 232))[0], z * 1.2), (*X((643, 170))[0], z * 1.2), (*X((648, 128))[0], z), (*X((652, 112))[0], 0)]), 16)
    o.bar((*X((652, 116))[0], 0), (*X((656, 40))[0], 0), 26, rnd=True); o.lathe([(17, 0), (20, 6), (20, 30), (17, 36)], (*X((653, 104))[0], 0)); bb = ((650, 100), (690, 106), (726, 134), (752, 178), (766, 228), (786, 266), (826, 282), (870, 278))
    o.rod(spl(p3(*bb)), 24, e='-'); o.rod(spl(p3((656, 112), (692, 118), (720, 142), (744, 184), (758, 232), (774, 262))), 12)
    for z in (34, -34): o.rod(spl([(*X((800, 274))[0], 0), (*X((820, 292))[0], z), (*d, z)]), 12); o.rod(spl([(*d, z), (*X((900, 240))[0], z), (*X((908, 218))[0], z)]), 9); o.rod(spl([(*X((766, 222))[0], 0), (*X((800, 218))[0], z), (*X((906, 218))[0], z)]), 9); o.bar((*d, z), (*X((880, 222))[0], z), 9, rnd=True)
    y = X((0, 44))[0][1]; x = X((656, 0))[0][0]
    for s in (1, -1): o.rod(spl([(x, y, 0), (x - 20, y + 6, s * 60), (x + 10, y + 4, s * 150), (x + 120, y, s * 210), (x + 230, y - 10, s * 220)]), 15); o.rod([(x + 210, y - 8, s * 220), (x + 330, y - 14, s * 224)], 25, rnd=True); [hoopring(o, [(12, 0), (15, 2), (12, 5)], (x + 222 + j * 14, y - 9, s * 220), (1, -.05, 0)) for j in range(o.n(8, 0))]
    b = X((612, 84))[0]
    for h, k in ((0, .8), (70, .94), (122, 1.)): o.rod([(b[0] - 20 + 170 * k * cos(a), b[1] + h, 120 * k * sin(a)) for a in np.linspace(0, TAU, 41)], 9 if h != 70 else 6, n=(0, 1, 0))
    for i in range(10):      # the basket: hoops between two rings
        a = 36 * i; q = A(b[0] - 20 + 164 * cos(rad(a)), b[1] + 60, 116 * sin(rad(a)))
        with o.at(*q, ry=90 - a): o.rod(oval(44, 54, 20), 6)
        with o.at(*(q - A(4 * cos(rad(a)), 0, 4 * sin(rad(a)))), ry=90 - a): o.rod(curl([(30, 40), (10, -10)], 20, 1.1, 1), 5, e='-t')
    for z in np.linspace(-80, 80, 5): q = 136 * math.sqrt(1 - (z / 100) ** 2) if abs(z) < 100 else 0; o.bar((b[0] - 20 - q, b[1], z), (b[0] - 20 + q, b[1], z), 8, 5, n=(0, 1, 0))
    o.bar((b[0] - 20 + 130, b[1] + 60, 0), (*X((653, 80))[0], 0), 11, rnd=True); o.bar((b[0] + 110, b[1] + 4, 0), (*X((651, 104))[0], 0), 11, rnd=True)
    a = X((858, 214))[0]      # the carrier over the small wheel
    with o.at(a[0], 0, 0):
        grate(o, 370, 260, a[1] + 6, 6, 12, 7)
        for z in (124, -124):
            for t in (1, -1): o.rod(curls(spl([(t * 6, a[1] + 10), (t * 44, a[1] + 96), (t * 120, a[1] + 100), (t * 166, a[1] + 10)]), None, None), 8); o.rod(curl(spl([(t * 14, a[1] + 12), (t * 60, a[1] + 66), (t * 100, a[1] + 66)]), 24, 1.2, -t), 6, e='-t'); o.bar((t * 180, a[1], z), (t * 180, a[1] + 64, z), 9, rnd=True); o.ball((t * 180, a[1] + 70, z), 9)
        [o.rod(spl([(t * 180, a[1] + 60, -124), (t * 180, a[1] + 100, 0), (t * 180, a[1] + 60, 124)]), 8) for t in (1, -1)]
    for z in (46, -46): o.rod([(*X((764, 226))[0], z * .4), (*X((768, 332))[0], z * 2.2)], 13, e='-f'); o.rod([(*c, z * 1.1), (c[0] + z * 1.6, c[1] - z * .7, z * 1.2)], 10); o.box((c[0] + z * 1.6 - 50, c[1] - z * .7 - 9, min(z * 1.2, z * 2.2)), (c[0] + z * 1.6 + 50, c[1] - z * .7 + 9, max(z * 1.2, z * 2.2)))
    o.rod(spl(p3((742, 160), (752, 144), (758, 122))), 12); o.rod(spl(p3((752, 122), (758, 116), (768, 118))), 13, e='f')
    with o.optional(): potted(o, (b[0] - 20, b[1] + 6, 0), 100, 'geranium', 2, 1.2, cols=('#e8b03a', '#e09a2a')); [potted(o, (a[0] + x, a[1] + 10, 0), 80, 'geranium', 3 + i, 1.1, cols=('#d0508a', '#e8b03a')) for i, x in enumerate((-90, 90))]

@item('pl-tree', 'd1845', 'plant-stands', 'Стълб с шест чинии на волути', 'Post with six dishes on scroll arms', view=(0, 8), opt='pots', tex=.75)
def f(o):
    H = 1390; hammered(o, (0, 60, 0), (0, H - 70, 0), 30, 30, seed=4); o.lathe([(15, 0), (24, 6), (24, 12), (15, 18), (14, 24), (22, 30), (22, 36), (14, 42), (15, 48), (24, 60), (25, 72), (16, 86), (.1, 90)], (0, H - 74, 0))
    for h, L, a, r in ((1215, 220, -8, 92), (1010, 360, 14, 104), (820, 170, 168, 98), (800, 290, -52, 104), (600, 360, 186, 112), (330, 260, 156, 110)):
        for _ in o.ring(1, a):
            o.rod(spl([(L - 6, h - 6), (L * .74, h - 26), (L * .52, h + 8), (L * .30, h + 34), (52, h + 10), (18, h - 60)]), 9, 22, e='-'); o.rod(curls(spl([(L * .36, h + 28), (L * .22, h + 6), (L * .20, h - 22)]), None, (26, 1.35, 1)), 8, 20, e='-t'); o.rod(curl(spl([(L - 30, h - 12), (L - 62, h - 34), (L - 86, h - 30)]), 15, 1.1, -1), 7, 18, e='-t'); dish(o, (L, h - 2, 0), r, 18, 3); o.lathe([(8, 0), (6, 4), (.1, 5)], (L, h + 1, 0)); o.box((12, h - 74, -12), (19, h - 30, 12))
    for i in o.ring(3, 70): o.rod(spl([(8, 120), (40, 116), (90, 70), (150, 24), (210, 14)]), 16, 26, e='-f'); o.lathe([(.1, 0), (32, 0), (34, 6), (24, 14), (.1, 16)], (222, 0, 0))
    o.lathe([(18, 0), (26, 6), (26, 20), (18, 26)], (0, 112, 0))
    with o.optional(): a = rad(-52); potted(o, (290 * cos(a), 802, 290 * sin(a)), 84, 'ivy', 2, 1.7, green='#4a6a34'); a = rad(14); potted(o, (360 * cos(a), 1012, 360 * sin(a)), 72, 'leafy', 3, 1.); a = rad(186); potted(o, (360 * cos(a), 602, 360 * sin(a)), 80, 'geranium', 4, 1.); a = rad(156); potted(o, (260 * cos(a), 332, 260 * sin(a)), 80, 'bush', 5, 1.)

@item('pl-moon', 'd1846', 'plant-stands', 'Стенен кош от телени дъги', 'Wall basket of wire hoops', scene='yard', wall=1300, view=(-10, 14), opt='pots', tex=.2)
def f(o):
    W, D, H = 580, 230, 240; a_ = np.radians(np.linspace(180, 0, 41)); rim = np.c_[np.cos(a_) * W / 2, np.sin(a_) * D + 6]
    flat(o, rim, H, 9, 9); o.bar((-W / 2, H, 6), (W / 2, H, 6), 9, rnd=True); flat(o, rim * A(.62, .6), 6, 7, 7); o.bar((-W * .31, 6, 6), (W * .31, 6, 6), 8, rnd=True); flat(o, rim * A(1.1, 1.12), H * .52, 5, 5)
    for i in range(23): t = pi * (1 - i / 22); c = lambda k, y: (cos(t) * W / 2 * k, y, sin(t) * D * k + 6); o.rod(spl([c(1, H), c(1.1, H * .74), c(1.1, H * .42), c(.9, H * .14), c(.62, 6), c(.3, 0), (0, 0, 8)]), 5)
    for i in range(9): x = -W * .3 + W * .6 * i / 8; o.rod(spl([(x, 4, 8), (x * 1.5, H * .5, 4), (x * 1.55, H, 6)]), 5)
    for s in (1, -1): o.rod(curl(spl([(s * W / 2, H - 6), (s * (W / 2 + 20), H + 30), (s * (W / 2 + 4), H + 60)]), 26, 1.3, s), 7, e='-t'); o.rod(oval(17, 17, 20) + A(s * W * .28, H + 16), 6)
    with o.optional(): [pot(o, (x, 12, 112), 96, 190, '#8a2f34', False) for x in (-104, 104)]; bush(o, (-104, 190, 112), 120, 130, 110, 1, '#4a7438', 44); bush(o, (104, 190, 112), 130, 120, 110, 2, '#4a6438', 40); flowers(o, (-90, 200, 110), 240, 90, 26, ('#c8202c', '#d8303a'), 26, seed=2); flowers(o, (110, 200, 120), 160, 130, 30, ('#8a4a9a', '#a060b0'), 24, 'daisy', 5); lavender(o, (-210, 190, 120), 150, 40, 3, '#7a90c0')

def lattice(o, poly, step=66, w=38, t=3, z=0):
    """Straps woven over and under each other inside the outline `poly`."""
    q = P2(poly); lo, hi = q.min(0), q.max(0)
    for ax in (0, 1):
        n = int((hi[ax] - lo[ax]) / step); c0 = (hi[ax] + lo[ax]) / 2
        for i in range(-n // 2 - 1, n // 2 + 2):
            c = c0 + (i + .5) * step; a, b = q, np.roll(q, -1, 0); m = (a[:, ax] > c) != (b[:, ax] > c); u = np.sort(a[m, 1 - ax] + (c - a[m, ax]) / (b[m, ax] - a[m, ax]) * (b[m, 1 - ax] - a[m, 1 - ax])); c1 = (hi[1 - ax] + lo[1 - ax]) / 2
            for s0, s1 in zip(u[::2], u[1::2]):
                if s1 - s0 < 12: continue
                f = (lambda v, h: (c, v, z + h)) if ax == 0 else (lambda v, h: (v, c, z + h))
                if o.phone: o.bar(f(s0, t * .5 * (1 if ax else -1)), f(s1, t * .5 * (1 if ax else -1)), w, t); continue
                vs = np.arange(math.ceil((s0 - c1) / step * 2), math.floor((s1 - c1) / step * 2) + 1) * step / 2 + c1; P = [f(v, t * .62 * (1 if (int(round((v - c1) / step - .5)) + i + ax) % 2 else -1) if int(round((v - c1) / step * 2)) % 2 else 0) for v in [s0, *vs, s1]]; P = [p for j, p in enumerate(P) if j == 0 or np.linalg.norm(A(*p) - A(*P[j - 1])) > 1]; o.rod(P, w, t, corner=60)
@item('pl-lattice', 'd1847', 'plant-stands', 'Две стенни решетки с халки за саксии', 'Two wall lattices with pot rings', color='9010', scene='yard', wall=1250, view=(-16, 8), opt='pots', tex=.4)
def f(o):
    k = 2.45; X = px(952, 1262, k); Z = 10
    # the tall panel below
    L = spl(X((950, 946), (946, 922), (928, 911), (906, 918), (886, 940), (870, 968))); out = np.r_[L, X((842, 985), (842, 1262)), (np.r_[L, X((842, 985), (842, 1262))] * A(-1, 1))[::-1]]
    lattice(o, out, 62, 31, 3)
    for s in (1, -1):
        m = lambda P: np.c_[P * A(s, 1), np.full(len(P), Z)]
        o.rod(m(curl(L, 26, 1.3, 1)), 9, e='-t'); o.rod(m(np.r_[curl(spl(X((840, 1030), (840, 988), (850, 966), (864, 962))), 26, 1.25, -1)[::-1], X((840, 1040), (840, 1262))]), 11, e='t-'); o.rod(m(curl(spl(X((870, 968), (852, 954), (842, 934))), 22, 1.2, -1)), 8, e='-t')
        o.rod(m(curl(spl(X((950, 946), (950, 1100), (944, 1180), (920, 1236), (886, 1250), (868, 1226))), 60, 1.2, -1)), 9, e='-t')
    o.bar((*X((840, 1258))[0], Z), (*X((1064, 1258))[0], Z), 12, 12)
    R3 = (((868, 1066), 92, 0), ((990, 1086), 88, 1), ((922, 1200), 96, 0))
    for (x, y), r, _ in R3: c = X((x, y))[0]; cring(o, (c[0], c[1], r + 14), r, 8); o.bar((c[0] - 30, c[1], Z), (c[0] + 30, c[1], Z), 9); o.rod(curl(spl([(14, c[1]), (60, c[1] - 30), (90, c[1] - 70)]), 22, 1.2, -1)[:, ::1] @ A([0, 0, 1], [0, 1, 0]) + A(c[0], 0, 0), 7, n=(1, 0, 0), e='-t')
    # the crest above it
    with o.at(0, X((0, 890))[0][1]):
        Y = px(961, 880, k); M_ = spl(Y((958, 712), (944, 692), (922, 688), (900, 700), (882, 734), (862, 766), (836, 790), (806, 828), (788, 858))); B = spl(Y((792, 872), (830, 868), (880, 872), (930, 880), (961, 870))); out = np.r_[M_, B, (np.r_[M_, B] * A(-1, 1))[::-1]]; lattice(o, out, 62, 31, 3)
        for s in (1, -1): 
            m = lambda P: np.c_[P * A(s, 1), np.full(len(P), Z)]
            o.rod(m(curl(M_, 34, 1.3, 1)), 9, e='-t'); o.rod(m(curl(B, 34, 1.25, 1)), 9, e='-t'); [o.rod(m(curl(spl(Y(*q)), 24, 1.25, -1)), 8, e='-t') for q in (((882, 742), (858, 752), (840, 772)), ((836, 790), (820, 776), (816, 770)))]; o.rod(m(curl(spl(Y((958, 712), (956, 800), (950, 850))), 28, 1.25, s * s)), 8, e='-t')
        c = Y((864, 798))[0]; cring(o, (c[0], c[1], 118), 104, 8); o.bar((c[0] - 40, c[1], Z), (c[0] + 40, c[1], Z), 9)
        with o.optional(): pot(o, (c[0], c[1] - 150, 118), 112, 196, '#c0683c', False)
    with o.optional(): c = X((990, 1086))[0]; potted(o, (c[0], c[1] - 130, 102), 94, 'fern', 2, .7, '#b0603a', 160, green='#3f7a44'); bush(o, (c[0], c[1] + 20, 102), 150, 130, 190, 4, '#3f7a44', 34, 'olive', .3)

def bow(o, y, a, r=76, s=1.2):
    """A two-lobed fluted clasp around the bundle of bars."""
    with o.at(0, y, 0, ry=a), o.at(0, 0, r):
        for t in (1, -1): sheetgrid(o, lambda u, v: (t * (4 + 92 * s * u), (v - .5) * s * (20 + 62 * sin(pi * min(1, .12 + u * .72)) ** 1.2) * (1 - .25 * max(0, u - .8) * 5 * abs(v - .5) * 2), 10 + 26 * u * u - 6 * u ** 5 * 4 + 2.6 * cos((v - .5) * 9 * pi) * u - 16 * (u > .2) * (u - .2) * abs(v - .5)), o.n(12, 6), o.n(26, 8), 2.6, exact=True)
        o.lathe([(15, 0), (14, 5), (8, 9), (.1, 10)], (0, 0, 10), (0, 0, 1)); o.box((-12, -14, -4), (12, 14, 12))
def bouquet(o, H, jug, bowls, bows, branches, seed=1):
    """A column of square bars with a crown of loops, on which copper bowls and a jug hang."""
    r = 62
    for i in o.ring(8, 22.5): o.bar((r, 0, 0), (r, H - 120, 0), 18); o.rod(curl(spl([(r, H - 130), (r + 2, H - 40), (r + 26, H + 30), (r + 74, H + 44), (r + 104, H + 6)]), 40, .8, -1), 6, 28, e='-s')
    for i in o.ring(4): o.bar((26, 0, 0), (26, H - 110, 0), 14)
    o.spear((0, H - 60, 0), (0, H + 90, 0), 24, 14); [o.spear((s * 26, H - 80, 14), (s * 40, H + 60, 18), 17, 10) for s in (1, -1)]; o.lathe([(130, 0), (134, 4), (134, 10), (.1, 12)]); hoopring(o, [(r + 9, 12), (r + 16, 12), (r + 16, 60), (r + 9, 60)]); hoopring(o, [(r + 9, H - 150), (r + 14, H - 150), (r + 14, H - 118), (r + 9, H - 118)])
    for y, a in bows: bow(o, y, a)
    for y, a, L, b in branches:      # twisted twigs with a leaf at the tip
        with o.at(0, y, 0, ry=-a): P = spl([(r, 0, 0), (r + 40, L * .2, 10), (r + 60, L * .55, 20), (r + 60 + L * b, L, 26)]); o.rod(P, 13, 13, twist=o.n(9, 4)); o.leaf((*(P[-1][:2] + A(16 * b, 26)), 26), 90, 28, 90 - 50 * b, curl=.2); o.rod(spl([P[-6], P[-6] + A(40, 10, 10), P[-6] + A(90, 40, 0)]), 8, e='-t'); o.leaf((P[-6][0] + 108, P[-6][1] + 54, 20), 60, 20, 30, curl=.2)
    for y, a, d, R_, legs in bowls:
        with o.at(0, y, 0, ry=-a):
            o.shade([(.5, -34), (R_ * .4, -30), (R_ * .8, -10), (R_, 8)], (d, 0, 0), 2, 'metal', '#8a4f30', seg=o.k.lod(48, 22)); cring(o, (d, 6, 0), R_, 9, 12); o.bar((r - 4, 2, 0), (d - R_, 4, 0), 14, 12)
            for t in range(legs): b = rad(60 + 110 * t); q = (d + cos(b) * R_ * .7, sin(b) * R_ * .7); o.rod(spl([(q[0], -8, q[1]), (q[0], -legs * 150, q[1]), (q[0] + 6, -legs * 210, q[1] + 6), (q[0] + 2, -legs * 230, q[1] + 18)]), 7, 17, e='-f')
    if jug:
        y, a, t = jug; sd = -1 if a > 90 else 1; J = S(sd, 1, 1) @ T(44, y, r + 128) @ R('z', t)
        with o.tf(J):
            p = [(.5, -200), (92, -200), (98, -194), (100, -120), (92, 0), (70, 66), (48, 96), (46, 120), (58, 146), (62, 152)]; o.shade(spl(p[1:], 5), t=2, mat='metal', col='#8f5432', seg=o.k.lod(56, 24)); o.lathe([(.1, -200), (92, -200), (92, -196), (.1, -196)], mat='metal', col='#8f5432'); [hoopring(o, [(q, h), (q + 3, h + 2), (q, h + 5)], mat='metal', col='#a8683f') for q, h in ((99, -186), (99, -120), (72, 60), (47, 100))]
            with o.mat('metal', '#8f5432'): o.rod(spl([(84, 10, 0), (130, 90, 0), (190, 170, 0), (220, 190, 0)]), 26, rnd=True); o.rod(spl([(-52, 130, 0), (-110, 170, 0), (-150, 110, 0), (-136, 30, 0), (-94, -10, 0)]), 13, 17)
            hoopring(o, [(100, -62), (105, -62), (105, -36), (98, -36)]); o.bar((0, -50, -98), (0, -50, -134), 22, 14)
        ch = o.k.M[-1] @ (J @ np.r_[222., 190, 0, 1]); q = [b for b in bowls if abs(b[1] - a) < 40]; o.chain((ch[0], ch[1] - 6, ch[2]), (ch[0], (q[0][0] if q else y - 400) - 20, ch[2]), 6, 2.4)
    with o.optional():
        for i, a in enumerate((60, 100, 130)): climb(o, [(cos(rad(a + 40 * sin(j * 1.3 + i))) * (r + 34), 40 + H * .72 * j / 7, sin(rad(a + 40 * sin(j * 1.3 + i))) * (r + 34)) for j in range(8)], seed + i, '#3f7a38', 52, .75)
        F = []; g = np.random.RandomState(seed)
        for i in range(12): a = rad(g.uniform(30, 150)); umbel(F, (cos(a) * (r + 66), H * g.uniform(.1, .7), sin(a) * (r + 66)), 30, ('#f2eef0', '#d888b8', '#8a2038')[i % 3], g, 16)
        leaves(o, F, 'oval')
@item('pl-column', 'd1848', 'plant-stands', 'Кована колона-градина с медни купи', 'Forged garden column with copper bowls', view=(0, 4), opt='pots', tex=.4)
def f(o): bouquet(o, 2360, (1760, 170, -62), ((1300, 150, 300, 200, 2), (1130, 200, 220, 150, 1), (900, 20, 250, 140, 1), (640, -14, 360, 210, 1)), ((2200, 0), (2050, 50), (1930, -50), (1620, 40), (1420, -30), (1000, 20), (640, -20), (380, 50), (180, -10)), ((1500, 10, 420, .1), (880, 24, 300, .9), (1180, 160, 260, .5)))
@item('pl-jug', 'd1849', 'plant-stands', 'Кована колона с медна кана и купа', 'Forged column with a copper jug', view=(8, 2), opt='pots', tex=.4)
def f(o): bouquet(o, 2200, (1560, 140, -62), ((1040, 146, 300, 215, 2),), ((2060, 0), (1960, 36), (1860, -44), (1740, 60), (1320, -36), (900, 24), (560, -20), (240, 30)), ((1640, 6, 320, .5), (1380, 20, 220, 1.), (960, 172, 260, .6), (820, 200, 240, .5)), 4)

@item('pl-duo', 'd1850', 'plant-stands', 'Две стойки за саксии с извит връх', 'Pair of pot stands with a hooked back', scene='yard', view=(-14, 6), opt='pots', tex=.4)
def f(o):
    for x0, z0, H, R_ in ((90, -110, 800, 108), (-110, 120, 420, 104)):
        with o.at(x0, 0, z0):
            cring(o, (0, H, 0), R_, 8, 16); cring(o, (0, H - 34, 0), R_ * .8, 7); cring(o, (0, 130, 0), 74, 8)
            for i in o.ring(3, 330): 
                P = [(R_ * .98, H - 4), (R_ * .8, H - 50), (74, H - 130), (76, H * .5), (80, 130), (102, 44), (128, 8)]; o.rod(curl(spl(P), 20, 1.1, 1), 11, e='-t'); o.foot(118, 0, 10, 6)
                if i == 0: o.rod(np.r_[[(80, 130)], curl(spl([(82, 160), (98, H * .55), (R_ + 12, H - 60), (R_ + 16, H + 60), (R_ + 26, H + 108), (R_ + 50, H + 116)]), 19, .9, -1)], 10, e='-t'); o.bar((R_, H, 0), (R_ + 14, H, 0), 9)
            for _ in o.ring(3, 330): o.bar((0, H - 34, 0), (R_ * .8, H - 34, 0), 14, 4, n=(0, 1, 0))
            with o.optional(): o.lathe([(.1, 0), (R_ * .8, 0), (R_ * 1.02, 34), (R_ * .98, 36), (.1, 8)], (0, H - 28, 0), mat='stone', col='#c98a4c'); potted(o, (0, H - 18, 0), R_ * 1.02, 'bush' if H < 500 else 'geranium', int(H) % 7, 1.05, '#cf9150', 170, ('#f4f2ec',)) if H < 500 else pot(o, (0, H - 18, 0), R_ * 1.12, 170, '#cf9150', False)

# ---- window boxes and balcony planters -----------------------------------------------------------------------------------------------------
@item('pl-heart', 'd1851', 'plant-stands', 'Стол-поставка за саксия със сърце', 'Chair pot stand with a heart back', view=(26, 8), opt='pots', tex=.3)
def f(o):
    y, R_ = 330, 118; cring(o, (0, y, 0), R_, 9); cring(o, (0, y - 60, 0), R_ * .86, 7)
    for s in (1, -1):
        o.rod(np.r_[[(s * 92, 0, -120), (s * 86, y - 10, -84)], spl([(s * 86, y - 10, -84), (s * 100, y + 120, -92), (s * 142, y + 330, -112), (s * 168, y + 450, -126)])[1:]], 11)
        P = curl(spl([(s * 168, y + 450), (s * 160, y + 520), (s * 104, y + 556), (s * 36, y + 520), (s * 4, y + 450)]), 54, 1.45, -s); o.rod(np.c_[P, np.full(len(P), -126)], 11, e='-t')
        o.rod(spl([(s * 112, y + 190, -98), (s * 150, y + 196, -40), (s * 182, y + 160, 40), (s * 176, y + 60, 86), (s * 178, y - 30, 104), (s * 206, 0, 150)]), 10); o.bar((s * R_ * .9, y, 40), (s * 178, y + 6, 92), 8, rnd=True); o.foot(s * 92, -120, 9, 6); o.foot(s * 206, 150, 9, 6)
        o.bar((s * 86, y - 10, -84), (s * 84, y, -80), 9)
    o.box((-8, y + 440, -134), (8, y + 458, -118))
    o.rod(spl([(0, y, R_), (0, y - 40, R_ + 10), (0, 0, R_ + 34)]), 10); o.foot(0, R_ + 34, 9, 6); [o.bar((R_, y, 0), (R_ * .86, y - 60, 0), 7) for _ in o.ring(3, 90)]
    with o.optional(): potted(o, (0, y - 164, 0), 128, 'geranium', 2, .9, '#b0603f', 190, ('#d84a6a', '#e87a90'))

@item('pl-rail', 'd1852', 'plant-stands', 'Парапет с поставки за сандъчета', 'Low railing with planter trays', scene='yard', view=(-24, 12), opt='pots', tex=.2)
def f(o):
    W, H, D = 2700, 780, 250; n = 3; p = W / n
    for i in range(n + 1):
        x = -W / 2 + p * i; o.bar((x, 0, 0), (x, H, 0), 30); o.box((x - 45, 0, -45), (x + 45, 6, 45)); [o.lathe([(8, 0), (8, 5), (4, 8)], (x + a * 32, 6, b * 32)) for a in (1, -1) for b in (1, -1)]
        for s in (1, -1): o.bar((x, H - 175, s * 15), (x, H - 175, s * D / 2), 20); o.bar((x, H, s * 15), (x, H, s * D / 2), 20); o.bar((x, H - 260, s * 15), (x, H - 178, s * (D / 2 - 20)), 14)
    for z in (D / 2, -D / 2): o.bar((-W / 2 - 15, H, z), (W / 2 + 15, H, z), 30, 10); o.bar((-W / 2 - 15, H - 175, z), (W / 2 + 15, H - 175, z), 25, 25)
    for y in (330, 90): o.bar((-W / 2, y, 0), (W / 2, y, 0), 25)
    for i in range(n):
        for t in (.12, .37, .63, .88): o.bar((-W / 2 + p * (i + t), H - 172, -D / 2), (-W / 2 + p * (i + t), H - 172, D / 2), 30, 6, n=(0, 1, 0))
    for i in range(n): o.bar((-W / 2 + p * (i + .5), 90, 0), (-W / 2 + p * (i + .5), H - 175, 0), 16)
    with o.optional():
        for i in range(n):
            x = -W / 2 + p * (i + .5); planter(o, 780, 220, 225, (x, H - 164, 0), '#4a2a22', 26); g = np.random.RandomState(i); [bush(o, (x + j * 210 - 210, H + 40, 0), 90, 90 + 60 * g.rand(), 60, i * 3 + j, ('#6a8a3a', '#7f9a3c', '#4f7a38')[(i + j) % 3], 30, 'olive', .34) for j in range(3)]; bush(o, (x + 150, H + 60, 0), 90, 330, 110, 9 + i, '#3f6434', 28, 'olive', .3)

def slats(o, W, D, y, n, w=16, t=5, z0=8, cross=3):
    """The bottom of a window box: bars along the front, a few across under them."""
    for i in range(n): z = z0 + (D - z0) * (i + .5) / n; o.bar((-W / 2, y, z), (W / 2, y, z), w, t, n=(0, 1, 0))
    for i in range(cross): x = -W / 2 + W * (i + 1) / (cross + 1); o.bar((x, y - t, z0), (x, y - t, D), w, t, n=(0, 1, 0))
def boxframe(o, W, D, H, w=14, y=0, back=True):
    """The edges of a window box."""
    for h in (y, y + H): o.rod([(-W / 2, h, 6), (-W / 2, h, D), (W / 2, h, D), (W / 2, h, 6)], w, w, n=(0, 1, 0), corner=20); back and o.bar((-W / 2, h, 6), (W / 2, h, 6), w)
    for s in (1, -1): [o.bar((s * W / 2, y, z), (s * W / 2, y + H, z), w) for z in (6, D)]
def bracketstay(o, xs, y, D, L=190):
    for x in xs:
        with o.at(x, y, 0, ry=-90): o.rod([(4, 10), (4, -L)], 6, 24); o.rod(spl([(4, -L + 10), (D * .4, -L * .55), (D * .7, -6)]), 10); o.rod(curl(spl([(5, -L), (16, -L - 30), (40, -L - 36)]), 16, 1.1, 1), 6, 20, e='-s'); [o.lathe([(6, 0), (5, 3), (.1, 4)], (7, h, 0), (1, 0, 0)) for h in (-40, -L + 40)]

@item('pl-ledge', 'd1853', 'plant-stands', 'Цветарник за тераса с S-волути', 'Terrace planter with S-scrolls', scene='yard', wall=1000, view=(-32, 6), opt='pots', tex=.4)
def f(o):
    W, D, H = 1650, 240, 230; boxframe(o, W, D, H, 14); slats(o, W, D, 0, 4); n = 5; p = W / n; bracketstay(o, (-W * .36, 0, W * .36), 0, D)
    def field(x0, w, z, flip=1):
        m = lambda P: np.c_[P2(P) * A(flip, 1) + A(x0, H / 2), np.full(len(P), z)]; w = min(w, 330)
        o.rod(m(curls(spl([(-w * .36, -H * .02), (-w * .27, -H * .32), (-w * .10, -H * .30), (0, 0), (w * .10, H * .30), (w * .27, H * .32), (w * .36, H * .02)]), (34, 1.2, -1), (34, 1.2, -1))), 12, e='t')
        for t in (1, -1): o.rod(m(curl(spl([(-t * w * .06, t * -H * .14), (-t * w * .10, t * H * .14), (-t * w * .24, t * H * .30), (-t * w * .36, t * H * .24)]), 24, 1.3, 1)), 8, e='-t'); o.ball((x0 + flip * t * w * .06, H / 2 + t * H * .15, z + 4), 8)
    for i in range(n):
        field(-W / 2 + p * (i + .5), p, D, 1 if i % 2 else -1)
        if i: o.bar((-W / 2 + p * i, 0, D), (-W / 2 + p * i, H, D), 12)
    for s in (1, -1):
        with o.at(s * W / 2, 0, D / 2, ry=90): field(0, D, 0)
        o.rod(spl([(s * W / 2, H, 6), (s * (W / 2 + 6), H + 60, D * .5), (s * W / 2, H, D)]), 10); o.ball((s * W / 2, H + 12, D), 11)
    with o.optional(): [planter(o, 760, 190, 200, (x, 6, 124), '#4a3330', 24) for x in (-405, 405)]; bedding(o, 1560, 170, (0, 180, 124), 120, '#5f8a3f', ('#d84a5a', '#e8c040'), 12, 22, 0, 2, 32)

@item('pl-facade', 'd1854', 'plant-stands', 'Цветарник под прозорец с С-волути', 'Under-window planter with C-scrolls', scene='yard', wall=1000, view=(24, -4), opt='pots', tex=.4)
def f(o):
    W, D, H = 1900, 300, 330; boxframe(o, W, D, H, 13); slats(o, W, D, 0, 7, 12, 5, cross=5); o.bar((-W / 2, H - 46, D), (W / 2, H - 46, D), 9); bracketstay(o, (-W * .38, -W * .13, W * .13, W * .38), 0, D)
    n = 8; p = W / n
    for i in range(n):
        x = -W / 2 + p * (i + .5); o.bar((x - p / 2, 0, D), (x - p / 2, H, D), 12)
        with o.at(x, 0, D):
            if i % 2:      # a pair of C-scrolls back to back
                for s in (1, -1): o.rod(curls(bez((s * 60, 34), (s * 4, 70), (s * 4, H - 110), (s * 60, H - 76)), (30, 1.35, -s), (30, 1.35, s)), 10, e='t'); o.rod(curl(spl([(s * 8, H / 2 - 20), (s * 40, H / 2 - 8), (s * 66, H / 2 + 14)]), 18, 1.2, s), 7, e='-t')
                o.box((-13, H / 2 - 36, -9), (13, H / 2 - 16, 9))
            else:
                for s in (1, -1): o.rod(curls(spl([(s * 30, 30), (s * 92, 70), (s * 70, 140), (s * 22, 180), (s * 44, H - 66)]), (26, 1.3, -s), (22, 1.2, s)), 10, e='t')
                o.bar((0, 0, 0), (0, H - 46, 0), 10); o.leaf((0, 212, 8), 74, 34, 90, curl=.25); o.ball((0, 168, 6), 11)
    for s in (1, -1):
        with o.at(s * W / 2, 0, D / 2, ry=90): [o.rod(curls(bez((t * 26, 34), (t * 130, 60), (t * 130, H - 110), (t * 26, H - 76)), (30, 1.3, t), (30, 1.3, -t)), 10, e='t') for t in (1, -1)]
    with o.optional(): [planter(o, 560, 180, 230, (x, 6, 160), '#a8543a', 22) for x in (-600, 0, 600)]; bedding(o, 1780, 200, (0, 170, 160), 200, '#6a8f44', ('#d03a4a', '#e8d8c0', '#d86a8a'), 18, 26, 0, 4, 36)

@item('pl-basin', 'd1855', 'plant-stands', 'Медна вана за цветя с ковани обръчи', 'Copper tub planter with forged hoops', scene='yard', wall=1250, view=(6, 6), opt='pots', tex=.3)
def f(o):
    W, D, H = 780, 230, 190; r = 104
    with o.at(0, 0, D / 2 + 12): 
        basin(o, W, D, [(3, 0), (0, 3), (0, H - 3), (-2, H), (1, H + 3)], (0, 0, 0), r, 'copper', '#d99a78', 2.5, o.n(12, 5))
        for y in (22, H - 26): L = rect(W + 5, D + 5, r + 2, o.n(10, 5)); o.rod([(x, y + 8, z) for x, z in L], 4, 18, n=(0, 1, 0), corner=70)
        line = np.r_[[(-W / 2, -20)], uline(W, D / 2, r, -20)[1:-1], [(W / 2, -20)]]
        for x, z, a in around(line, 9, .13, .87):
            with o.at(x, 0, z, ry=a):
                for s in (1, -1): o.rod([(9, 14, s * 7), (8, 40, s * 9), (9, H / 2, s * 2), (8, H - 40, s * 9), (9, H - 6, s * 7)], 4)
                o.ball((10, H / 2, 0), 6.5); [o.rod(curl(spl([(8, y0), (10, y0 + t * 14), (16, y0 + t * 20)]), 8, 1.1, -t), 4.5, e='-t') for y0, t in ((H - 10, 1), (16, -1))]
        for s in (1, -1):
            for z in (-40, 40): o.rod(spl([(s * (W / 2 - 4), H - 16, z), (s * (W / 2 + 30), H - 18, z), (s * (W / 2 + 56), H * .62, z), (s * (W / 2 + 56), H * .42, z), (s * (W / 2 + 30), 34, z), (s * (W / 2 - 4), 32, z)]), 6); o.ball((s * (W / 2 + 58), H * .52, z), 7); [o.rod(curl(spl([(s * (W / 2 + 26), y0), (s * (W / 2 + 34), y0 + t * 14)]), 9, 1.2, -s * t) @ A([1, 0, 0], [0, 1, 0]) + A(0, 0, z), 5, e='-t') for y0, t in ((H - 16, 1), (32, -1))]
    [o.box((x - 14, H - 30, 0), (x + 14, H - 4, 14)) for x in (-250, 250)]; [o.box((x - 14, 20, 0), (x + 14, 44, 14)) for x in (-250, 250)]
    with o.optional(): soil(o, W - 60, D - 40, H - 14, 0, D / 2 + 12); bedding(o, 860, 260, (0, H - 6, D / 2 + 20), 290, '#6f8f62', (), 0, hang=70, leaf=32, seed=3, dens=1.3); g = np.random.RandomState(8); [bloom(o, (x := g.uniform(-440, 440), H + 60 + 230 * g.uniform(.1, 1) * (1 - .4 * abs(x / 440) ** 2), D / 2 + g.uniform(50, 150)), (x / 700, .4, 1), 25, ('#b01c22', '#c42a2c')[i % 2], 'daisy', i) for i in range(34)]

@item('pl-rings', 'd1857', 'plant-stands', 'Цветарник с овал и С-волути', 'Window box with an oval and C-scrolls', scene='yard', wall=1000, view=(-20, 14), opt='pots', tex=.3)
def f(o):
    W, D, H = 980, 260, 190; 
    for y, k in ((H, 0), (0, 0)): o.rod([(x, y, z) for x, z in uline(W, D, 34, 4)], 14 if y else 11, n=(0, 1, 0)); o.bar((-W / 2, y, 6), (W / 2, y, 6), 11, rnd=True)
    for x in (-170, 170): o.bar((x, 0, D), (x, H, D), 11, rnd=True); [o.lathe([(8, -9), (11, -6), (11, 6), (8, 9)], (x, y, D)) for y in (H / 2, H - 12, 12)]
    o.rod(np.c_[oval(158, H / 2 - 5) + A(0, H / 2), np.full(49, D)], 10)
    for s in (1, -1): o.rod(np.c_[(q := curls(spl([(s * 400, H - 32), (s * 300, H - 8), (s * 214, H - 34), (s * 180, H / 2), (s * 214, 34), (s * 300, 8), (s * 400, 32)]), (22, .9, s), (22, .9, -s))), np.full(len(q), D)], 10, e='k'); [o.lathe([(9, -6), (12, -3), (12, 3), (9, 6)], (s * 300, y, D), (1, 0, 0)) for y in (H - 4, 4)]
    [o.lathe([(9, -6), (12, -3), (12, 3), (9, 6)], (0, y, D), (1, 0, 0)) for y in (H - 2, 2)]
    for s in (1, -1):
        with o.at(s * W / 2, 0, D / 2 + 4, ry=90): o.rod(oval(D * .32, H / 2 - 6, 32) + A(0, H / 2), 9)
    slats(o, W - 10, D, 4, 4, 14, 4, cross=2); bracketstay(o, (-W * .32, W * .32), 0, D, 200)
    with o.optional(): planter(o, 900, 200, 220, (0, 10, 134), '#9a4a3a', 20); bedding(o, 940, 220, (0, 200, 140), 210, '#5f8a4a', ('#f4f2ee', '#e0708e', '#9a3a6a', '#c83a62', '#f0eee8'), 30, 34, 60, 5, 36)

def copperbox(o, W, D, H, prof, band, rods, col='#cf7f4e', lip=None, foot=(150, 5), t=3):
    """A copper trough between two flat hoops, held by bent rods that follow its belly."""
    z = D / 2 + 8; basin(o, W, D, prof, (0, 0, z), 0, 'copper', col, t, ang=26)
    y, h, e = band
    with o.hor(y): L = rect(W - 2 * e + 10, D - 2 * e + 10) + A(0, -z); o.rod(L, 5, h)
    fw = foot[0]; o.box((-W / 2 + prof[0][0] - 10, -6, z - fw / 2), (W / 2 - prof[0][0] + 10, 0, z + fw / 2)); [o.box((-W / 2 + prof[0][0] - 10, -6, z + s * fw / 2 - (5 if s > 0 else 0)), (W / 2 - prof[0][0] + 10, 24, z + s * fw / 2 + (0 if s > 0 else 5))) for s in (1, -1)]; [o.box((s * (W / 2 - prof[0][0] + 10) - (5 if s > 0 else 0), -6, z - fw / 2), (s * (W / 2 - prof[0][0] + 10) + (0 if s > 0 else 5), 24, z + fw / 2)) for s in (1, -1)]
    return z
@item('pl-mitre', 'd1858', 'plant-stands', 'Меден сандък със скосен борд', 'Copper trough with a mitred rim', scene='yard', view=(-34, 18), opt='pots', tex=.3)
def f(o):
    W, D, H = 950, 280, 250; pr = [(78, 0), (52, 26), (30, 62), (16, 108), (12, 160), (14, 204), (2, 212), (14, 250)]
    with o.at(0, 14, 0):
        z = copperbox(o, W, D, H, pr, (188, 26, 12), 0, '#d08048')
        S_ = np.r_[spl([(-66, 2), (-44, 24), (-20, 66), (-6, 112), (0, 160), (2, 196)]), curl([(2, 196), (3, 206)], 13, .8, -1)[2:]]
        for s in (1, -1):
            for x in np.linspace(-W / 2 + 120, W / 2 - 120, 5):
                with o.at(x, 0, z, ry=-90 * s): o.rod(np.r_[curl([(D / 2 - 52, 10), (D / 2 - 66, -4)], 8, .9, -1)[::-1], S_ + A(D / 2 - 4, 0)], 9, e='t')
            with o.at(0, 0, z, ry=0 if s > 0 else 180): o.rod(np.r_[curl([(W / 2 - 52, 10), (W / 2 - 66, -4)], 8, .9, -1)[::-1], S_ + A(W / 2 - 4, 0)], 9, e='t')
    with o.optional(): soil(o, W - 40, D - 40, 224, 0, z); bedding(o, W - 60, D - 60, (0, 226, z), 190, '#5a8640', ('#d03a4a', '#f0ece4'), 18, 30, 0, 6, 36)
@item('pl-ball', 'd1860', 'plant-stands', 'Меден сандък с пръти и топчета', 'Copper trough with ball-ended rods', scene='yard', view=(-34, 18), opt='pots', tex=.3)
def f(o):
    W, D, H = 950, 270, 250; pr = [(76, 0), (50, 24), (30, 60), (16, 106), (8, 160), (2, 220), (0, 244), (-2, 248), (0, 250)]
    with o.at(0, 40, 0):
        z = copperbox(o, W, D, H, pr, (206, 28, 4), 0, '#cd7a45')
        S_ = spl([(-60, -14), (-58, 6), (-38, 30), (-18, 66), (-4, 112), (4, 166), (10, 224), (11, 276)])
        def rib(a): o.rod(S_ + A(a, 0), 8); o.ball((a + 11, 280, 0), 9); o.lathe([(.1, -40), (7, -38), (9, -30), (7, -22), (5, -18), (6, -12)], (a - 60, 0, 0))
        for s in (1, -1):
            for x in np.linspace(-W / 2 + 90, W / 2 - 90, 5):
                with o.at(x, 0, z, ry=-90 * s): rib(D / 2)
            with o.at(0, 0, z, ry=0 if s > 0 else 180): rib(W / 2)
    with o.optional(): soil(o, W - 40, D - 40, 264, 0, z); bedding(o, W - 60, D - 60, (0, 266, z), 170, '#6a9040', ('#e8b83a', '#e08a3a'), 18, 28, 0, 7, 34)
@item('pl-ship', 'd1865', 'plant-stands', 'Меден сандък под прозорец с двойни пръти', 'Copper window box with paired rods', scene='yard', wall=1100, view=(-26, 6), opt='pots', tex=.3)
def f(o):
    W, D, H = 1100, 260, 230; pr = [(86, 0), (60, 22), (38, 58), (20, 104), (8, 156), (0, 200), (-2, 226), (0, 230)]
    with o.at(0, 0, 0):
        z = copperbox(o, W, D, H, pr, (180, 24, 4), 0, '#d99858')
        S_ = spl([(-70, -8), (-66, 8), (-44, 30), (-22, 66), (-6, 112), (4, 166), (8, 208)])
        for x in np.linspace(-W / 2 + 130, W / 2 - 130, 5):
            for dx in (-14, 14):
                with o.at(x + dx, 0, z, ry=-90): o.rod(S_ + A(D / 2, 0), 7, e='-k'); o.lathe([(.1, -26), (5, -24), (7, -17), (4, -9)], (D / 2 - 70, 0, 0))
        for s in (1, -1):
            o.rod(spl([(s * (W / 2 - 80), -8, z + D / 2 - 80), (s * (W / 2 - 56), 26, z + D / 2 - 56), (s * (W / 2 - 22), 88, z + D / 2 - 22), (s * (W / 2 - 2), 160, z + D / 2 - 2), (s * (W / 2 + 5), 236, z + D / 2 + 5)]), 8, e='-k'); o.lathe([(.1, -30), (6, -28), (8, -20), (4, -10)], (s * (W / 2 - 80), 0, z + D / 2 - 80))
            for dz in (-60, 30): 
                with o.at(0, 0, z + dz, ry=0 if s > 0 else 180): o.rod(S_ + A(W / 2, 0), 7, e='-k')
    bracketstay(o, (-W * .3, W * .3), -4, D, 150)
    with o.optional(): soil(o, W - 40, D - 40, 206, 0, z); bedding(o, W - 20, D - 20, (0, 208, z), 150, '#3f6a3a', (), 0, leaf=58, seed=3, w=.95, dens=1.5); F = []; g = np.random.RandomState(3); [umbel(F, (x := -W / 2 + 60 + i * 44, 208 + g.uniform(150, 270), z + g.uniform(-60, 90)), 30, '#f4f2ee' if 260 > x > -190 and i % 3 or x > 330 else '#d0301e', g, 14) for i in range(23)]; leaves(o, F, 'oval')

@item('pl-bow', 'd1859', 'plant-stands', 'Балконски кош от пет извити шини', 'Balcony cradle of five bowed straps', scene='yard', wall=1100, view=(30, -6), opt='pots', tex=.8)
def f(o):
    W, D, H = 940, 250, 240; prof = np.r_[[(6, -150), (6, -2), (D - 60, -4)], spl([(D - 60, -4), (D - 10, 14), (D + 34, 96), (D + 6, 176), (D - 4, 236), (D - 2, 270)])[1:], curl([(D - 3, 262), (D - 2, 272)], 24, 1.0, -1)[2:]]
    for x in np.linspace(-W / 2 + 40, W / 2 - 40, 5):
        with o.at(x, 0, 0, ry=-90): o.rod(prof, 6, 30, e='-s'); [o.lathe([(7, 0), (6, 3), (.1, 4)], (9, y, 0), (1, 0, 0)) for y in (-40, -120)]
    for s in (1, -1):
        with o.at(s * (W / 2 - 40), 0, D / 2 + 10, ry=0 if s > 0 else 180): o.rod(np.r_[[(0, 0), (40, 2)], spl([(40, 2), (80, 30), (112, 100), (80, 176), (64, 236), (68, 268)])[1:], curl([(66, 260), (68, 270)], 24, 1.0, -1)[2:]], 6, 28, e='-s')
    for y, z in ((196, D - 10), (0, D - 50)): o.bar((-W / 2 - 34, y, z), (W / 2 + 34, y, z), 28 if y else 6, 6 if y else 26)
    o.bar((-W / 2, 0, 20), (W / 2, 0, 20), 6, 26); [o.rod([(s * (W / 2 + 32), 196, D - 10), (s * (W / 2 + 32), 196, 8)], 28, 6, n=(1, 0, 0)) for s in (1, -1)]
    with o.optional(): planter(o, 800, 200, 210, (0, 6, 122), '#c8705c', 24); bedding(o, 760, 160, (0, 190, 122), 190, '#6f9a4c', ('#f0a0b0', '#e88ab0', '#b08ad0'), 9, 44, 0, 3, 48, 'oval', .95, .6)

@item('pl-ribbon', 'd1861', 'plant-stands', 'Стенен цветарник от S-ленти', 'Wall planter of S-shaped ribbons', color='8017', scene='yard', wall=1200, view=(12, 10), opt='pots', tex=.4)
def f(o):
    W, D, H = 1150, 250, 260; S_ = curls(spl([(-6, 26), (24, 60), (30, 110), (6, 170), (-6, 214), (0, 240)]), (19, 1.15, -1), (17, 1.15, -1))
    U = uline(W, D, 6)
    for y, w in ((H - 6, 7), (24, 7), (H * .55, 4)): flat(o, U * A(1, 1) if y != H * .55 else U * A(.995, .98), y, w, w); o.bar((-W / 2, y, 6), (W / 2, y, 6), w, rnd=True)
    for z in (70, 130, 190): o.bar((-W / 2, 22, z), (W / 2, 22, z), 6, rnd=True)
    for i in range(12):
        with o.at(-W / 2 + 30 + (W - 60) * i / 11, 0, D + 3, ry=-90): o.rod(S_, 4, 22, e='s')
    for s in (1, -1):
        for z in (40, 100, 160, 220):
            with o.at(s * (W / 2 + 3), 0, z, ry=0 if s > 0 else 180): o.rod(S_ * A(1.5, 1), 4, 20, e='s')
    for x in (-W * .2, W * .2):
        with o.at(x, 0, 0, ry=-90): o.rod(np.r_[[(4, H + 10), (4, 0)], curl(spl([(4, 0), (6, -26), (24, -46)]), 24, 1.1, 1)[1:]], 5, 26, e='-s'); o.bar((4, 20), (D, 20), 5, 22); [o.lathe([(6, 0), (5, 3), (.1, 4)], (7, y, 0), (1, 0, 0)) for y in (H - 10, 40)]
    with o.optional(): [planter(o, 520, 180, 200, (x, 30, 126), '#8a4a36', 22) for x in (-275, 275)]; bedding(o, 1080, 190, (0, 200, 130), 190, '#5f8c44', ('#e0506a', '#f0eae0'), 18, 30, 90, 4, 36)

@item('pl-zinc', 'd1862', 'plant-stands', 'Релефно корито на усукани шини', 'Embossed trough on twisted straps', scene='yard', wall=1300, view=(-6, 8), opt='pots', tex=.5)
def f(o):
    W, D, H = 640, 200, 176; col = '#a9b1b8'; ins = lambda v: 46 * (1 - v) ** .6 * (1 - .25 * v) if v < 1 else 0
    g = np.random.RandomState(7); C = [(x, y, g.uniform(15, 24), g.randint(5, 8)) for x, y in ((-200, 80), (-90, 100), (20, 70), (130, 96), (230, 74), (-280, 110), (290, 120), (-20, 132), (-150, 40), (80, 34))]; Lf = [(g.uniform(-W / 2, W / 2), g.uniform(8, H - 6), g.uniform(0, pi), g.uniform(9, 17)) for _ in range(150)]
    def relief(x, y):
        h = 0
        for a, b, r, n in C:
            d = math.hypot(x - a, y - b)
            if d < r * 1.7: t = math.atan2(y - b, x - a); h = max(h, 3.4 * math.exp(-((d - r * .95) / (r * .32)) ** 2) * (.45 + .55 * abs(math.cos(n * t / 2))), 3 * math.exp(-(d / (r * .3)) ** 2)); 
        if h < .4:
            for a, b, t, l in Lf:
                u = (x - a) * cos(t) + (y - b) * sin(t); v = -(x - a) * sin(t) + (y - b) * cos(t)
                if abs(u) < l and abs(v) < 7: h = max(h, 2.4 * math.exp(-(v / (2.6 * (1 - (u / l) ** 2) + .4)) ** 2))
        return h
    def side(f, nu, nv, w, off=0):
        U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); h = np.array([relief((u - .5) * w + off, v * H) for u, v in zip(U.ravel(), V.ravel())]); c = np.array(lin(col))[None] * (.50 + .20 * h[:, None]).clip(0, 1.15); q = iter(h * 1.5)
        sheetgrid(o, lambda u, v: f(u, v, next(q)), nu, nv, 2, 'metal', np.r_[c, c], ang=40, exact=True)
    nu, nv = o.n((170, 50), (56, 14))
    side(lambda u, v, h: ((u - .5) * (W - 2 * ins(v)), v * H, D - ins(v) * .8 + h), nu, nv, W); side(lambda u, v, h: ((.5 - u) * (W - 2 * ins(v)), v * H, ins(v) * .8 - h * .3), o.n(60, 24), o.n(20, 8), W)
    for s in (1, -1): side(lambda u, v, h: (s * (W / 2 - ins(v) + h), v * H, D / 2 - s * (u - .5) * (D - 1.6 * ins(v))), o.n(50, 16), nv, D, 90)
    o.box((-W / 2 + 46, 0, 38), (W / 2 - 46, 3, D - 38), 'metal', col, .5)
    with o.mat('metal', col), o.hor(H): o.rod(rect(W + 8, D + 8) + A(0, -D / 2), 10, 5)
    for s in (1, -1):
        for x in (W / 2 - 104,):
            with o.at(s * x, 0, 0, ry=-90): o.rod([(4, H - 20), (4, -4), (D - 40, -5), (D - 34, 6), (D - 26, 40)], 5, 26, e='-s'); o.rod(spl([(D - 34, 4), (D - 18, 50), (D - 8, 58)]), 5, 24, e='-s')
        P = A((s * (W / 2 - 130), H + 6, 12), (s * 14, H + 136, 12)); u = P[1] - P[0]; o.bar(P[0], P[1], 16, 4, twist=o.n(2.5, 2)); o.rod(np.pad(curl(spl([(s * 14, H + 136), (s * 1, H + 150), (-s * 12, H + 162)]), 18, 1.2, -s), ((0, 0), (0, 1)), constant_values=12), 5, 16, e='-s'); o.box((s * (W / 2 - 130) - 14, H - 24, 0), (s * (W / 2 - 130) + 14, H + 12, 14))
    o.lathe([(9, 0), (8, 4), (.1, 6)], (0, H + 148, 16), (0, 0, 1))
    with o.optional(): soil(o, W - 50, D - 50, H - 30, 0, D / 2); bedding(o, W - 40, D - 50, (0, H - 28, D / 2), 160, '#6f9450', ('#b48ad0', '#e8e4f0', '#8a6ab8'), 16, 26, 60, 5, 32)

@item('pl-tracery', 'd1863', 'plant-stands', 'Сандък за прозорец с преплетени дъги', 'Window box with interlaced tracery', scene='yard', wall=1100, view=(16, 6), opt='pots', tex=.2)
def f(o):
    W, D, H = 1080, 280, 290
    for y in (0, H): o.rod([(-W / 2, y, 6), (-W / 2, y, D), (W / 2, y, D), (W / 2, y, 6)], 26, 26, n=(0, 1, 0), corner=20); o.bar((-W / 2, y, 8), (W / 2, y, 8), 22)
    for y, k in ((H + 16, 14), (-16, 14)): o.rod([(-W / 2 - 6, y, 6), (-W / 2 - 6, y, D + 6), (W / 2 + 6, y, D + 6), (W / 2 + 6, y, 6)], 34, 8, n=(0, 1, 0), corner=20)
    for s in (1, -1): [o.bar((s * W / 2, 0, z), (s * W / 2, H, z), 26) for z in (10, D)]
    slats(o, W, D, 2, 4, 18, 5)
    def field(L, m, off):
        h = H / 2 - 12; n = max(24, int(L / 9)); x = np.linspace(-L / 2 + 10, L / 2 - 10, n + 1)
        for f_ in (np.sin, np.cos):
            for s in (1, -1): y = s * h * f_(pi * (x + off) / m); y = np.sign(y) * np.abs(y) ** .86 * h ** .14; o.rod(np.c_[x, H / 2 + y, np.full(n + 1, (3 if s > 0 else -3) * (1 if f_ is np.sin else -1))], 16, 13, corner=60)
        for i in range(-6, 7):
            for q in (0, .5):
                c = (i + q) * m - off
                if abs(c) < L / 2 - 30:
                    [o.leaf((c + cos(rad(a)) * 19, H / 2 + sin(rad(a)) * 19, 11), 40, 22, a, curl=.25) for a in (0, 90, 180, 270)]; o.ball((c, H / 2, 12), 9)
                    for t in (1, -1): o.leaf((c + m / 4, H / 2 + t * (h - 24), 10), 38, 24, -90 * t, curl=.2)
    with o.at(0, 0, D): field(W - 26, 360, 0)
    for s in (1, -1):
        with o.at(s * W / 2, 0, D / 2 + 4, ry=90 * s): field(D - 20, 360, 0)
    with o.optional(): basin(o, W - 50, D - 50, [(6, 0), (3, 4), (0, H - 14), (-3, H - 10)], (0, 8, D / 2), 0, 'gloss', '#f2f1ee', 4); soil(o, W - 70, D - 70, H - 30, 0, D / 2); [grass(o, (x, H - 24, D / 2), 330, 70, 60, 3 + i, '#2f3f2a', 8) for i, x in enumerate((-370, 340))]; bush(o, (0, H - 24, D / 2), 120, 330, 34, 3, '#a8b85a', 190, 'oval', .36); bedding(o, W - 90, D - 80, (0, H - 28, D / 2), 90, '#4f7a3c', ('#f6f4ee',), 12, 26, 0, 4, 32)

@item('pl-alpine', 'd1866', 'plant-stands', 'Цветарник от шини с кръгли краища', 'Strap window box with ringed ends', scene='yard', wall=1000, view=(18, 12), opt='pots', tex=.7, color='7016')
def f(o):
    W, D, H = 1500, 260, 270; prof = np.r_[[(6, 0), (D - 70, 0)], spl([(D - 70, 0), (D - 30, 6), (D - 4, 60), (D + 14, 150), (D - 2, 220), (D - 14, 262), (D - 12, 290)])[1:], curl([(D - 13, 284), (D - 12, 292)], 18, .95, -1)[2:]]
    for x in np.linspace(-W / 2, W / 2, 7):
        with o.at(x, 0, 0, ry=-90): o.rod(prof, 6, 24, e='-s')
        o.lathe([(7, 0), (6, 3), (.1, 4)], (x, 206, D + 6), (0, 0, 1))
    for y, z, a, b in ((206, D + 1, 6, 26), (3, D - 60, 26, 6), (3, 30, 26, 6), (206, 8, 6, 26)): o.bar((-W / 2 - 12, y, z), (W / 2 + 12, y, z), b if y < 50 else a, a if y < 50 else b) if y < 50 else o.bar((-W / 2 - 12, y, z), (W / 2 + 12, y, z), b, a)
    for s in (1, -1):
        with o.at(s * (W / 2 + 6), 0, D / 2, ry=90): o.hoop(76, 6, 22, (0, 104, 0)); o.rod(curl(spl([(70, 130), (30, 160), (-20, 140)]), 36, 1.3, 1), 6, 18, e='-s'); [o.leaf((cos(rad(a)) * 15, 104 + sin(rad(a)) * 15, 0), 32, 20, a, curl=.3) for a in range(0, 360, 72)]
        o.bar((s * (W / 2 + 6), 206, 8), (s * (W / 2 + 6), 206, D), 24, 6, n=(1, 0, 0)); o.bar((s * W / 2, 0, 9), (s * W / 2, 240, 9), 24, 6)
    with o.optional(): [planter(o, 690, 190, 200, (x, 8, 128), '#c98a4e', 24) for x in (-365, 365)]; bedding(o, 1440, 200, (0, 190, 132), 180, '#5f9440', ('#c03a78', '#d8508a', '#5a2a5a'), 16, 34, 50, 6, 38)

@item('pl-gondola', 'd1867', 'plant-stands', 'Ниска кована жардиниера „Гондола“', 'Low forged planter "Gondola"', scene='yard', view=(26, 20), opt='pots', tex=.7, patina=('#94765a', .42, .8))
def f(o):
    L, B, y0 = 1700, 460, 90
    o.rod([(-L / 2, y0, -B / 2), (L / 2, y0, -B / 2), (L / 2, y0, B / 2), (-L / 2, y0, B / 2), (-L / 2, y0, -B / 2)], 20, 20, n=(0, 1, 0), corner=20)
    for i in range(1, 6): o.bar((-L / 2, y0, -B / 2 + B * i / 6), (L / 2, y0, -B / 2 + B * i / 6), 14)
    for x in (-L / 4, 0, L / 4): o.bar((x, y0 - 12, -B / 2), (x, y0 - 12, B / 2), 18, 8, n=(0, 1, 0))
    for sx in (1, -1):
        for sz in (1, -1):
            with o.at(sx * L / 2, 0, sz * B / 2, ry=(-45 if sz > 0 else 45) if sx > 0 else (-135 if sz > 0 else 135)):      # the corner post leans out to the horn; a rolled foot below and a curl outside
                o.rod(spl([(0, y0), (6, y0 + 70), (20, y0 + 150), (34, y0 + 200)]), 16, 16); o.rod(spl([(0, y0), (18, 56), (46, 20), (74, 14), (88, 32), (76, 50), (60, 44), (62, 32)]), 9, 40, e='-s')
                o.rod(spl([(10, y0 + 96), (52, y0 + 130), (100, y0 + 124), (122, y0 + 84), (104, y0 + 46), (68, y0 + 44), (54, y0 + 72), (72, y0 + 94), (88, y0 + 82)]), 12, 12, e='-k'); o.ball((74, y0 + 72, 0), 11)
        o.rod(np.array([(sx * L / 2, h, z) for z, h in spl([(-B / 2, y0 + 130), (-B / 4, y0 + 74), (0, y0 + 56), (B / 4, y0 + 74), (B / 2, y0 + 130)], 10)]), 13)
        with o.at(sx * L / 2, 0, 0, ry=90): [o.rod(spl([(s * 14, y0 + 12), (s * 90, y0 + 16), (s * 142, y0 + 40), (s * 128, y0 + 74), (s * 92, y0 + 70), (s * 88, y0 + 48), (s * 104, y0 + 46)]), 10, 10, e='tk') for s in (1, -1)]; o.ball((0, y0 + 30, 0), 16)
    for sz in (1, -1):
        with o.at(0, 0, sz * B / 2):
            for s in (1, -1):
                m = lambda *P: spl([(s * x, y0 + h) for x, h in P])
                o.rod(m((60, 14), (180, 20), (300, 36), (430, 50), (560, 70), (690, 104), (800, 156), (866, 212), (876, 258), (846, 290), (804, 280), (794, 246), (816, 230), (834, 246)), 15, 15, e='tk')      # the long rail rises to a horn
                o.rod(m((146, 12), (148, 78), (186, 136), (244, 142), (290, 102), (324, 62), (362, 46), (398, 56), (408, 90), (384, 108), (360, 94), (366, 74), (384, 78)), 14, 14, e='-k')
                o.rod(m((262, 132), (274, 92), (250, 58), (210, 58), (192, 92), (212, 120), (240, 112), (244, 86), (224, 80)), 13, 13, e='tk')
                o.rod(m((352, 44), (420, 48), (466, 78), (486, 130), (482, 174)), 13, 13, e='-t'); o.band((s * 360, y0 + 42, 0), 10, 15, 13)
                o.rod(m((540, 64), (612, 84), (690, 86), (736, 56), (724, 20), (688, 14), (668, 38), (686, 58), (704, 46)), 12, 12, e='tk')
                o.ball((s * 462, y0 + 28, 4), 20); o.ball((s * 110, y0 + 24, 4), 16)
            for a in range(4):      # four ribbed pods around a leaf
                with o.at(0, y0 + 66, 14, rz=90 * a): o.lathe([(.1, 8), (11, 14), (21, 30), (22, 44), (14, 62), (5, 72), (.1, 76)], ang=80, seg=o.k.lod(24, 10)); [o.rod([(20.5 * cos(rad(q)) * f, h, 20.5 * sin(rad(q)) * f) for h, f in ((14, .58), (30, 1.06), (44, 1.1), (62, .74), (74, .2))], 4, e='t') for q in (30, 90, 150)]
            o.ball((0, y0 + 66, 24), 13); o.leaf((0, y0 + 116, 20), 84, 52, 90, 3, .35)
    with o.optional(): [planter(o, 760, 170, 340, (x, y0 + 10, 0), '#6d3f2c', 28) for x in (-400, 400)]; bedding(o, 1560, 330, (0, y0 + 164, 0), 210, '#5f8f42', ('#d8406a', '#f0e8e0', '#e88a3a'), 34, 32, 0, 8, 40)

@item('pl-vine', 'd1870', 'plant-stands', 'Кореместа балконска жардиниера с лоза', 'Bellied balcony planter with a vine', scene='yard', view=(28, 6), opt='pots', tex=.5, patina=('#a88a4a', .5, .8), color='7016')
def f(o):
    with lean(o): vineplanter(o)
def vineplanter(o):
    W, D, H = 1900, 620, 860; by = [0, .16, .42, .64, .84, 1]; bx = [8, 44, 128, 104, 26, 0]; belly = lambda y: float(np.interp(y / H, BY, BX)); q_ = spl(np.c_[np.array(by) * 100, bx], 8); BY, BX = q_[:, 0] / 100, q_[:, 1]
    U = np.r_[[(-W / 2, 6)], [(-W / 2, D)], [(W / 2, D)], [(W / 2, 6)]]
    o.rod([(x, 8, z) for x, z in U], 30, 16, n=(0, 1, 0), corner=20); o.rod([(x, H - 14, z) for x, z in U], 26, 10, n=(0, 1, 0), corner=20)
    with o.mat('wood', '#a87440'): o.rod([(x * 1.012, H + 8, z + (10 if z > 100 else 0)) for x, z in U], 74, 32, n=(0, 1, 0), corner=20)
    prof = np.array([(belly(y), y) for y in np.linspace(14, H - 18, o.n(19, 9))]); 
    def bars(n, L, x0):
        for i in range(n):
            x = x0 + L * (i / (n - 1) - .5)
            for dz in (-17, 17):
                with o.at(0, 0, x + dz): o.rod(prof, 14, 14)
            with o.at(0, 0, x):
                for y in (H * .3, H * .56): o.bar((belly(y), y, -17), (belly(y), y, 17), 10)
            for y, t in ((40, 1), (H - 44, -1)):      # an acanthus curl at the foot and at the head of every pair
                with coarse(o), o.at(belly(y) + 9, y, x + 8, ry=90): o.rod(curl(spl([(0, 0), (-14, t * 50), (-44, t * 84)]), 17, 1.25, t), 9, e='-t'); acan(o, (0, t * 6), 90 * t + 24, 74, 40, 40 * t, z=2)
    with coarse(o), o.at(0, 0, D, ry=-90): bars(13, W - 170, 0)
    for s in (1, -1):
        with coarse(o), o.at(s * W / 2, 0, D / 2, ry=0 if s > 0 else 180): bars(4, D - 170, 0)
        for y0, y1 in zip(np.linspace(14, H - 18, 13)[:-1], np.linspace(14, H - 18, 13)[1:]): o.bar((s * (W / 2 + belly(y0) * .72), y0, D + belly(y0) * .72), (s * (W / 2 + belly(y1) * .72), y1, D + belly(y1) * .72), 17)
    def vine(L, n, seed):      # runs over the bellies of the bars
        g = np.random.RandomState(seed); w = lambda P: [(x, y, belly(y) + 20) for x, y in P]; c = H * .47; xs = np.linspace(-L / 2, L / 2, n * o.n(12, 7) + 1); ph = pi * n; o.rod(w([(x, c + 84 * sin(ph * (x / L + .5))) for x in xs]), 15, e='t')
        for i in range(n):
            x = -L / 2 + L * (i + .5) / n; t = 1 if i % 2 == 0 else -1; y = c + 84 * t
            o.rod(w(curl(spl([(x - 60, y - 14 * t), (x + 10, y - 96 * t), (x + 60, y - 122 * t)]), 34, 1.4, t)), 9, e='-t'); o.rod(w(curl(spl([(x + 30, y), (x + 70, y + 60 * t), (x + 30, y + 92 * t)]), 24, 1.4, t)), 8, e='-t')
            yy = y - 6 if t < 0 else y - 30; 
            with coarse(o), o.at(0, 0, belly(yy) + 30): grapes(o, (x + 8, yy, 0), o.n(1.5, 1.9), o.n(5, 4), 9)
            for dx, dy, r in ((-74, 48 * t, 60), (86, -30 * t, -50)): p = (x + dx, y + dy); o.vine((*p, belly(p[1]) + 30), 92, 82, 90 + r)
    with o.at(0, 0, D): vine(W - 60, 7, 1)
    for s in (1, -1):
        with o.at(s * W / 2, 0, D / 2, ry=90 * s): vine(D - 60, 2, 2 + s)
    for i in range(5): o.bar((-W / 2, 14, 80 + 120 * i), (W / 2, 14, 80 + 120 * i), 24, 8, n=(0, 1, 0))
    with o.optional(): [planter(o, 860, 320, 380, (x, 24, D / 2), '#8a4a34', 34) for x in (-460, 460)]; bedding(o, 1760, 420, (0, 330, D / 2), 560, '#5a8840', ('#d03a56', '#e86a8a', '#f0e6dc'), 40, 40, 0, 8, 56)
