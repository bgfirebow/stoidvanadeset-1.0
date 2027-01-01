"""Curtain rods. Shown shortened, so that the ends can be seen; made to the length of the window."""
from .props import *
from . import core
LEN = [('Моделът е показан скъсен; дължината се изработва според прозореца', 'The model is shown shortened; the rod is made to the length of your window')]
def rail(o, L, w, y=0, z=85, twist=0): o.bar((-L / 2, y, z), (L / 2, y, z), w, rnd=not twist, twist=twist)
def shell(o, x, y=0, z=85, r=44, drop=0):
    """Bracket: a fan-ribbed round wall plate, an arm and a ring around the rod."""
    q = [(r, 0), (r, 4), (r * .8, 7), (r * .3, 10), (.1, 11)]; o.lathe(q, (x, y - drop, 0), (0, 0, 1), seg=o.k.lod(32, 12)); 
    for a in range(-150, 151, 30 if not o.phone else 50): u = A(sin(rad(a)), cos(rad(a)), 0); o.rod([A(x, y - drop, 9) + u * r * .2, A(x, y - drop, 6) + u * r * .95], 5, e='t')
    o.rod(spl([(x, y - drop, 8), (x, y - drop * .8, z * .5), (x, y - 14, z)]), 12); o.lathe([(12, -9), (16, -8), (16, 8), (12, 9)], (x, y, z), (1, 0, 0))
def rings_(o, L, y=0, z=85, n=5, r=20, w=4, dy=None):
    for i in range(n):
        with o.at(-L * .36 + L * .72 * i / (n - 1), y - (dy if dy is not None else r - 10), z, ry=90 + 8 * sin(i * 2.7)): o.hoop(r, w)
def ends(o, L, y=0, z=85):
    for _ in o.both():
        with o.at(L / 2, y, z): yield _

def blade(o, P, t):
    """A forged spear blade along +x with a ridge down both faces: P = (x, half width) from its foot to the tip, t = half its thickness."""
    X = P2(P); k = np.linspace(0, 1, len(X)); u = np.linspace(0, 1, o.n(34, 14)); x, w = (np.interp(u, k, X[:, j]) for j in (0, 1)); m = X[:, 1].max()
    o.k.loft([A(*((q, w_ * c, t * (.35 + .65 * min(1, w_ / m)) * s * min(1, w_ / 3)) for c, s in ((1, 0), (.5, .42), (0, 1), (-.5, .42), (-1, 0), (-.5, -.42), (0, -1), (.5, -.42)))) for q, w_ in zip(x, w)], 'steel', 24, None); o._log(np.array([[x[0], 0, 0], [x[-1], 0, 0]]), 2 * m, 2 * t, False, ends=(0, 0))
def beaten(o, P, w0, w1, seed=3):
    """A round bar beaten into facets along the line P, going from w0 to w1 thick."""
    P = A(*[(*p, 0) if len(p) == 2 else tuple(p) for p in P]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(3, int(L[-1] / 15)); t = np.linspace(0, L[-1], m + 1); C = np.stack([np.interp(t, L, P[:, j]) for j in range(3)], 1); g = np.random.RandomState(seed); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; n = A(0, 0, 1) if abs(T[:, 2]).max() < .8 else A(1, 0, 0); R_ = []
    for i, (c, d) in enumerate(zip(C, T)):
        b = np.cross(n, d); b /= np.linalg.norm(b); a = np.cross(d, b); r = (w0 + (w1 - w0) * i / m) / 2; R_.append(A(*(c + (b * cos(q) + a * sin(q)) * r * (1 + g.uniform(-.1, .12)) for q in np.arange(8) * TAU / 8 + .2 * sin(i * 1.7))))
    o.k.loft(R_, 'steel', 12, None); o._log(C, max(w0, w1), max(w0, w1), True, ends=(0, 0))
def frond(o, P, W, lobes=5, t=1.8):
    """An acanthus leaf that grows along the line P: a narrow stalk that opens into a fluted fan, its end cut into lobes that roll forward."""
    nu, nv = o.n(26, 10), lobes * o.n(7, 3); U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(-1, 1, nv + 1), indexing='ij'); lob = np.abs(np.cos(lobes * pi / 2 * V)) ** .6; s = U * (1 - .20 * V ** 2) * (.80 + .20 * lob)
    C = res(spl(P), 80); N = norms(C); g = np.linspace(0, 1, 80); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); hw = W * .62 * (.16 + .84 * s ** .95) * (1 - .06 * (1 - lob) * s); I = lambda M: np.interp(s, g, M)
    Z = W * (.13 * lob * np.minimum(1, s * 1.8) - .16 * V ** 2 * s) + L * .16 * s ** 2.2 - L * .9 * np.maximum(0, s - .76) ** 2; gridsheet(o, np.stack([I(C[:, 0]) + I(N[:, 0]) * V * hw, I(C[:, 1]) + I(N[:, 1]) * V * hw, Z + 3], 2), t)
def longleaf(o, P, W, z=0, t=2):
    """A long slender leaf along the line P with a raised middle rib and fine side veins."""
    nu, nv = o.n(64, 14), o.n(16, 6); U, V = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(-1, 1, nv + 1), indexing='ij'); C = res(spl(P), 90); N = norms(C); g = np.linspace(0, 1, 90); I = lambda M: np.interp(U, g, M); hw = W / 2 * (.10 * (1 - U) + np.sin(pi * np.minimum(1, U ** .9)) ** .85); q = np.abs(V)
    Z = W * .16 * (1 - (2 * q - 1) ** 2) * np.sin(pi * U) ** .5 + 2.6 * np.exp(-(V / .10) ** 2) + .7 * np.cos(70 * (U - .20 * q)) * np.sin(pi * q) + 10 * np.sin(pi * U); gridsheet(o, np.stack([I(C[:, 0]) + I(N[:, 0]) * V * hw, I(C[:, 1]) + I(N[:, 1]) * V * hw, Z + z], 2), t, ang=70)

@item('cr-spear', 'd0136', 'curtain-rods', 'Корниз с върхове „Копие“', 'Curtain rod with spear finials', '9010', wall=1900, view=(24, 6), note=LEN, cut=True, tex=0.5, patina=('#b8923e', .45))
def f(o):
    L = 430; rail(o, L, 20)
    for i in ends(o, L):
        o.lathe([(10, 0), (13, 2), (13, 8), (17, 10), (19, 14), (17, 18), (13, 20), (13, 24), (16, 26), (17, 29), (15, 32), (10, 35), (8, 44)], axis=(1, 0, 0))
        blade(o, [(36, 7), (52, 8), (62, 14), (74, 15.5), (88, 24), (104, 19), (126, 11), (146, 5.5), (164, 2.4), (176, .8)], 7)
        for s in (1, -1):      # the two halves of a lily that clasp the blade
            core.strip(o, spl([(44, s * 4), (62, s * 2), (82, s * 8), (91, s * 22), (84, s * 37), (68, s * 41), (64, s * 35)]), [7, 13, 17, 16, 13, 9, 3], 6, 6, .2); core.strip(o, spl([(44, s * 4), (62, s * 2), (82, s * 8), (91, s * 22), (84, s * 37), (68, s * 41), (64, s * 35)]), [5, 11, 15, 14, 11, 7, 2], 4, -4, 0)
            o.rod([(x, s * y, z) for x, y, z in ((80, 6, 8), (110, 5, 6.5), (146, 2, 3.5))], 2.2, e='tt')
    for x in (-L / 2 + 20, L / 2 - 20): shell(o, x, drop=36)

@item('cr-branch', 'd0138', 'curtain-rods', 'Корниз с клонки от акант', 'Curtain rod with acanthus branches', '9010', wall=1900, view=(12, 4), note=LEN, cut=True, tex=0.5, patina=('#a9a08c', .5))
def f(o):
    L = 380; rail(o, L, 18); X = lambda *P: [((x - 165) * .74, (162 - y) * .74) for x, y in P]
    for i in ends(o, L):
        for q in (-40, 0): o.lathe([(10, -5), (14, -4), (16, 0), (14, 4), (10, 5)], (q, 0, 0), (1, 0, 0))
        o.rod(spl(X((160, 160), (250, 165), (320, 184), (364, 218), (378, 255), (363, 291), (326, 311), (286, 312))), 12, 11, rnd=True, e='-t'); o.rod(spl(X((160, 167), (270, 172), (340, 200), (385, 240), (425, 262), (466, 268), (501, 250), (517, 215), (512, 186), (498, 170))), 11, 10, rnd=True, e='-t')
        for P, w in ((((180, 157), (230, 156), (262, 142), (284, 112), (302, 78)), 46), (((306, 311), (272, 300), (250, 268), (243, 235), (262, 204)), 48), (((294, 311), (256, 325), (231, 355), (216, 390), (222, 430)), 50), (((511, 196), (500, 162), (508, 125), (540, 90)), 48), (((508, 176), (476, 151), (440, 150), (411, 174), (404, 212)), 46)): frond(o, X(*P), w, 5)
    for x in (-L / 2 - 20, L / 2 + 20): shell(o, x, drop=44)

@item('cr-loop', 'd0139', 'curtain-rods', 'Два корниза: с примка и с вълна', 'Two rods: a loop and a wave', '8017', wall=1850, view=(8, 4), note=LEN, cut=True, tex=0.9)
def f(o):
    L = 400; k = .62
    def tile(x, y):
        with o.at(x, y, 0): o.plate([(-40, 0), (0, -46), (40, 0), (0, 46)], 5, z=2.5); o.bar((0, 0, 0), (0, 0, 80), 11); [o.ball((0, s * 32, 5), 4) for s in (1, -1)]
    rail(o, L, 14, 110); rail(o, L, 14, -110)
    for i in ends(o, L, 110):
        o.rod(spl([(0, 0, 0), (40, 0, 4), (66, 10, 7), (100, 30, 5), (138, 30, 0), (156, 0, -3), (138, -30, -4), (100, -28, -6), (66, -10, -8), (46, 6, -9), (36, 12, 0), (32, 0, 9), (38, -12, 0)], 6), 11, e='-t')
    for i in ends(o, L, -110):
        x = np.linspace(0, 190, 60); o.rod(np.r_[np.c_[x, 9 * np.sin(x / 190 * 2.2 * TAU) * np.minimum(1, x / 60)], curl([(188, 6), (190, 6.2)], 11, 1.1, 1)[2:]], 12, e='-t'); o.ball((203, 12, 0), 8)
    for y in (110, -110): tile(-L / 2 + 40, y); tile(L / 2 - 40, y)

@item('cr-scroll', 'd0141', 'curtain-rods', 'Корниз с голяма кована спирала', 'Curtain rod with a large forged scroll', '8017', wall=1850, view=(8, 4), note=LEN, cut=True, tex=0.9)
def f(o):
    L = 380; beaten(o, [(-L / 2 - 4, 0, 85), (L / 2 + 4, 0, 85)], 18, 18)
    for i in ends(o, L):
        P = spl([((2440 - x) * .5, (66 - y) * .5) for x, y in ((2440, 66), (2370, 68), (2280, 72), (2190, 96), (2110, 152), (2068, 226), (2064, 300), (2096, 366), (2160, 402), (2240, 408), (2304, 380), (2340, 322), (2330, 264), (2296, 234), (2256, 236), (2232, 262))]); beaten(o, P, 18, 8)
        o.lathe([(.1, -17), (8, -15), (14, -5), (15, 5), (9, 14), (.1, 17)], ((2440 - 2234) * .5, (66 - 288) * .5, 0), (-.35, 1, 0), ang=20, seg=7)
    for x in (-L / 2 + 60, L / 2 - 60): shell(o, x, r=36, drop=0)
    rings_(o, L, r=22)

@item('cr-hook', 'd0144', 'curtain-rods', 'Корниз с крак и висулка „Осмица“', 'Curtain rod with a figure-eight pendant', wall=1850, view=(8, 4), note=LEN, cut=True, tex=0.8)
def f(o):
    L = 380; k = 1.35; rail(o, L, 14, z=60)
    for i in ends(o, L, z=60):
        o.rod(spl([(0, 0), (60, 0), (120, -2), (134, 4), (142, 16)]), 14, e='-f')
        o.rod(spl([(64, -4), (88, -20), (92, -44), (78, -72), (70, -98), (84, -122), (102, -110), (98, -86), (78, -62), (66, -44), (66, -30)], 6), 9, e='-k')
    for x in (-L / 2 - 6, L / 2 + 6): hammered(o, (x, 30, 6), (x, -160, 6), 22, 9, 12, 8, 1.2, 5, 34); o.rod([(x, 0, 8), (x, 0, 40), (x, -10, 56)], 13, 13)
    rings_(o, L, z=60, n=5, r=16, w=3.5)

@item('cr-leaf', 'd0145', 'curtain-rods', 'Корниз с извити клонки и листа', 'Curtain rod with curling leafy branches', wall=1850, view=(8, 4), note=LEN, cut=True, tex=0.5, patina=('#aaa79c', .2))
def f(o):
    L = 380; rail(o, L, 24); X = lambda *P: [((1205 - x) * .5, (155 - y) * .5) for x, y in P]
    for i in ends(o, L):
        for q in (0, 16): o.lathe([(12, -7), (17, -6), (19, 0), (17, 6), (12, 7)], (q, 0, 0), (1, 0, 0))
        o.rod(spl(X((1190, 152), (1100, 148), (1020, 144), (1006, 132), (1016, 122))), 20, 18, rnd=True, e='-t')
        o.rod(spl(X((1180, 164), (1060, 165), (975, 190), (905, 245), (850, 282), (800, 292), (750, 270), (722, 232), (735, 204))), 13, 12, rnd=True, e='-t'); o.rod(spl(X((1150, 166), (1080, 178), (1030, 215), (1020, 262), (1045, 310), (1096, 340))), 13, 12, rnd=True, e='-t')
        for P, w, n in ((((728, 236), (737, 200), (768, 165), (778, 120), (752, 80), (712, 90)), 30, 3), (((733, 208), (775, 178), (822, 174), (856, 200), (858, 232)), 34, 4), (((1066, 326), (1120, 318), (1162, 290), (1170, 260), (1148, 234)), 30, 3), (((1084, 336), (1135, 350), (1172, 375), (1190, 422)), 34, 4), (((1024, 142), (985, 130), (955, 108), (936, 72)), 22, 3)): frond(o, X(*P), w, n)
    for x in (-L / 2 + 20, L / 2 - 20): shell(o, x, r=36)

@item('cr-double', 'd0148', 'curtain-rods', 'Двоен корниз с топки', 'Double curtain rod with ball finials', wall=1850, view=(24, 10), note=LEN, cut=True, tex=0.1)
def f(o):
    L = 430; xb = L / 2 - 30
    for z, reach, turns in ((170, 84, 3.6), (90, 40, 1.7)):
        rail(o, L, 20, 0, z)
        for i in ends(o, L, 0, z):
            o.bar((-4, 0, 0), (reach + 6, 0, 0), 18, rnd=True); t = np.linspace(0, 1, int(turns * 22)); o.rod(np.c_[4 + (reach - 6) * t, 13.5 * np.cos(t * turns * TAU), 13.5 * np.sin(t * turns * TAU)], 6.5, 6.5, rnd=True, e='tt')      # a spring of round wire wound around the neck
            o.lathe([(10, reach - 2), (14, reach), (14, reach + 5), (10, reach + 8)], axis=(1, 0, 0)); o.ball((reach + 29, 0, 0), 25)
        for s in (1, -1):
            for q in (-26, 26): o.lathe([(10, -4), (15, -3.5), (16, 0), (15, 3.5), (10, 4)], (s * xb + q, 0, z), (1, 0, 0))
            o.lathe([(13, -14), (13, 14)], (s * xb, 0, z), (1, 0, 0))
    for x in (-xb, xb):
        o.bar((x, 0, 6), (x, 0, 170), 17, rnd=True); o.lathe([(36, 0), (36, 3), (22, 9), (10, 14)], (x, 0, 0), (0, 0, 1), seg=o.k.lod(40, 12))
        for a in range(0, 360, 20): u = A(sin(rad(a)), cos(rad(a)), 0); o.rod([A(x, 0, 12) + u * 14, A(x, 0, 4) + u * 34], 3.4, e='t')

@item('cr-tulip', 'd0149', 'curtain-rods', 'Корниз с дълги листа и стойки от тавана', 'Curtain rod with long leaves and drop brackets', '7016', wall=1850, view=(8, 4), note=LEN, cut=True, tex=0.9, patina=('#9b9b84', .4))
def f(o):
    L = 380; rail(o, L, 15); X = lambda *P: [((x - 1560) * .83, (211 - y) * .83) for x, y in P]
    for i in ends(o, L):
        longleaf(o, X((1572, 211), (1620, 200), (1670, 176), (1730, 166), (1785, 166), (1822, 143)), 36, 0); longleaf(o, X((1590, 218), (1636, 240), (1690, 270), (1745, 284), (1785, 300), (1806, 332)), 37, 0); longleaf(o, X((1572, 212), (1650, 212), (1710, 222), (1765, 222), (1812, 213)), 40, 7)
        o.rod(spl([(0, 0), (20, 0), (46, -1)]), 15, e='-t')
    for x in (-L / 2 + 40, L / 2 - 40):
        o.lathe([(26, 0), (26.5, 3), (20, 7), (15, 5), (12, 8), (8, 7), (5, 11), (.1, 12)], (x, 8, 92), (0, 0, 1), seg=o.k.lod(40, 12))
        beaten(o, spl([(x, 6, 90), (x + 6, -70, 88), (x + 4, -170, 50), (x, -210, 8)]), 14, 14); o.lathe([(24, 0), (24, 4), (9, 8)], (x, -210, 0), (0, 0, 1))
        for q in (-38, 38):      # hooks of round wire for the curtain
            with o.at(x + q, 0, 85, ry=82): o.hoop(18, 4)
            with o.at(x + q, -26, 85, ry=20): o.hoop(9, 3.2)

@item('cr-snake', 'd0151', 'curtain-rods', 'Два корниза със змийски извивки', 'Two rods with snaking ends', wall=1850, view=(8, 4), note=LEN, cut=True)
def f(o):
    L = 380
    for y0 in (90, -90):
        rail(o, L, 16, y0)
        for i in ends(o, L, y0):
            s = 1 if y0 > 0 else -1; P = [(0, 0), (24, 2)]; x = 30
            for j, (h, dx) in enumerate(((40, 34), (36, 32), (27, 26), (20, 22), (14, 17), (9, 13))): u = 1 if j % 2 == 0 else -1; P += [(x + dx * .12, u * h * .6), (x + dx * .5, u * h), (x + dx * .9, u * h * .6)]; x += dx
            P += [(x + 6, 2), (x + 14, 6)]; o.rod(spl(P, 5), 12, e='-t'); 
        for x in (-L / 2 - 4, L / 2 + 4):
            with o.at(x, y0, 85): o.lathe([(16, 0), (22, 4), (22, 12), (15, 19), (7, 22), (.1, 23)], (0, 0, 4), (0, 0, 1), seg=o.k.lod(24, 10))
            o.box((x - 13, y0 - 70 if y0 > 0 else y0 - 50, 0), (x + 13, y0 + 14 if y0 > 0 else y0 + 38, 6)); o.rod([(x, y0 - 40, 6), (x, y0 - 30, 50), (x, y0, 82)], 12, 12); [o.ball((x, y, 6), 5) for y in (y0 - 56, y0 + 6)]

@item('cr-twist', 'd0152', 'curtain-rods', 'Усукан зелен корниз с копия', 'Twisted green rod with spears', '6005', wall=1850, view=(14, 5), note=LEN, cut=True, tex=0.6, patina=('#2f7d78', .5, .6))
def f(o):
    L = 430; o.bar((-L / 2, 0, 85), (L / 2, 0, 85), 17, twist=4.5)
    for i in ends(o, L):
        o.lathe([(11, -22), (15, -20), (16, -16), (15, -12), (11, -10), (11, 12), (15, 14), (17, 18), (15, 22), (12, 24), (16, 28), (19, 34), (17, 41), (11, 46), (9, 54)], axis=(1, 0, 0))
        blade(o, [(48, 8), (56, 9), (61, 23), (70, 21), (86, 15.5), (106, 10), (128, 4.5), (140, 1.2)], 8); o.rod([(56, 0, 8.5), (90, 0, 7.6), (136, 0, 2)], 3, e='tt')
    for x in (-L / 2 + 26, L / 2 - 26): shell(o, x, drop=26, r=40)
    rings_(o, L, r=20, n=4)

def strip(o, P, w, col, seed=0, n=(0, 0, 1), crumple=3, curl=0):
    """A soft band of thin cloth along the points P, as wide as w says at each of them; n: the way its width does not run."""
    P = A(*P) if not isinstance(P, np.ndarray) else P; k = np.linspace(0, 1, len(P)); Q = spl(P, 8) if len(P) < 20 else P; Q = np.asarray(Q, float); kq = np.linspace(0, 1, len(Q)); w = np.interp(kq, k, w)
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S_ = np.cross(T, A(*n)) if abs(n[0]) < .99 else np.tile(A(1, 0, 0), (len(Q), 1)); S_ /= np.linalg.norm(S_, axis=1)[:, None] + 1e-9; N = np.cross(S_, T); at = lambda M, v: A(*(np.interp(v, kq, M[:, c]) for c in range(3)))
    def f(u, v):
        ww = float(np.interp(v, kq, w)); q = u * 2 - 1; h = crumple * (.55 * sin(u * 14 + seed + 2.5 * v) + .35 * sin(u * 25 - 5 * v + seed * 2) + .3 * sin(v * 17 + u * 4 + seed)) + curl * ww * q * q
        return tuple(at(Q, v) + at(S_, v) * q * ww / 2 * (1 + .06 * sin(v * 23 + seed + (3 if u > .5 else 0))) + at(N, v) * h)
    sheetgrid(o, f, *o.n((14, max(16, len(Q))), (4, 9)), 1.1, 'cloth', col, ang=80, exact=True)

def curtain(o, x0, x1, H, z=85, y=-14, tie=None, folds=9, col='#efe7d6', seed=1, sheer=False, stripes=None, ruffle=0, tassel=None, bow=False, knots=None):
    """A curtain hanging from the rod between x0 and x1 (shown on request). tie = (height above its hem, x where it is gathered, width there).
    stripes = colours woven across, ruffle = height of a frilled edge above the rod, tassel = colour of the cord and tassels it is tied with, bow = tied with a bow, knots = where it is tied to the rod: drawn up there, sagging in between."""
    g = np.random.RandomState(seed); ph = g.uniform(0, 6, 3); nu, nv = o.k.lod(folds * 8, folds * 4, folds * 12), o.k.lod(18, 9, 26)
    def f(u, v):      # v = 0 at the hem, 1 at the rod
        a, b = x0, x1; d = 30.
        if tie:
            h, tx, tw = tie; q = v * H; k = math.exp(-((q - h) / (H * .30 if q > h else H * .16)) ** 2); a, b = a + (tx - tw / 2 - a) * k, b + (tx + tw / 2 - b) * k; d = 30 - 12 * k
        w = u * folds * TAU + .35 * sin(u * 5 + ph[0]) + .25 * sin(v * 4 + ph[1])
        if o.rich:      # folds of different depth that wander and merge on their way down
            w += .9 * sin(u * 11 + ph[1] + 1.2 * v) * (1 - .5 * v) + .5 * sin(u * 23 + ph[2]); d *= .62 + .38 * sin(u * 17 + ph[0]) + .22 * sin(v * 6 + u * 29); return (a + (b - a) * u + 9 * sin(w * .5 + v * 3) * (1 - .6 * v), y - H + H * v + (4 * sin(w) if v < .01 else 0), z + d * sin(w) + 5 * sin(u * 61 + v * 9) * (1 - .4 * v) + 2.2 * sin(v * 42 + w * 1.4) * (1 if tie and abs(v * H - tie[0]) < 260 else .3))
        return (a + (b - a) * u + 6 * sin(w * .5 + v * 3), y - H + H * v, z + d * sin(w) * (.75 + .25 * sin(u * 9 + ph[2])))
    with o.optional():
        if o.k.fine or stripes or ruffle or tassel or bow or knots:
            nu, nv = o.n((folds * 18, 44), (folds * 6, 12)); c = np.array(lin(col)); uu = np.tile(np.linspace(0, 1, nu + 1), nv + 1); C = np.repeat(c[None], len(uu), 0)
            if stripes: k = np.array([lin(q) for q in stripes]); C = k[(uu * folds * 5).astype(int) % len(k)]
            f0 = f
            if knots:
                kn = np.array(knots, float); gap = float(np.diff(kn).min()) / 2; nv = o.n(64, 22)
                def f0(u, v):
                    v = 1 - (1 - v) ** 1.5; p = f(u, v); d = p[0] - kn[np.abs(kn - p[0]).argmin()]; e = max(0., (v * H - H + 260) / 260); e = e * e * (3 - 2 * e); q = min(1., abs(d) / gap)
                    return (p[0] - d * .62 * e * (1 - .55 * q), p[1] - 46 * e * q ** 1.4 + 8 * e, z + (p[2] - z) * (1 - .55 * e) + 7 * e * sin(d * .32) * (1 - .4 * q))
            sheetgrid(o, f0, nu, nv, 1.6, 'cloth', np.r_[C, C] if len(C) == (nu + 1) * (nv + 1) else c, ang=80, exact=True)
            if ruffle: g_ = lambda u, v: (lambda p: (p[0] + 5 * sin(u * folds * 40) * v, y - 8 + (ruffle + 10) * v + 5 * v * sin(u * folds * 23), z + (p[2] - z) * (.75 - .2 * sin(pi * min(1, v * 1.6))) + 7 * v * sin(u * folds * 31)))(f(u, 1)); sheetgrid(o, g_, *o.n((folds * 26, 7), (folds * 6, 2)), 1.6, 'cloth', c, ang=80, exact=True); o.phone or [sheetgrid(o, lambda u, v, e=e: (lambda p: (p[0], p[1] + e, p[2] + 1.6))(g_(u, .22 + .03 * v)), folds * 26, 1, 1, 'cloth', c * .7, ang=80) for e in (0, 9)]
            if tie:
                h, tx, tw = tie; Y = y - H + h
                if tassel or bow:
                    ct = tassel or col; q = np.c_[np.cos(np.linspace(0, TAU, 33)) * tw * .56, 7 * np.sin(np.linspace(0, TAU, 33) * 2), np.sin(np.linspace(0, TAU, 33)) * tw * .42] + A(tx, Y, z)
                    if tassel: braid(o, q, 15, ct)
                    else: o.k.curve(q, 3, 46, False, (0, 1, 0), mat='cloth')
                if tassel:
                    for s_, dz in ((-.32, 0), (.16, 10)):
                        X, Z, y0 = tx + tw * s_, z + tw * .42 + dz, Y - 130 + 26 * s_
                        with o.mat('cloth', ct): o.rod(spl([(tx + tw * s_ * .4, Y, z + tw * .42), (X, Y - 40, Z + 6), (X, y0, Z)]), 6)
                        o.lathe([(4, 0), (15, -6), (17, -18), (12, -28), (18, -34), (20, -44), (14, -48), (.1, -46)][::-1], (X, y0, Z), mat='cloth', col=ct)
                        with o.mat('cloth', np.array(lin(ct)) * 1.1): [o.rod([(X + cos(a) * 14, y0 - 44, Z + sin(a) * 14), (X + cos(a) * 21, y0 - 80, Z + sin(a) * 21), (X + cos(a) * 17, y0 - 128, Z + sin(a) * 17)], o.n(5.5, 11)) for a in np.arange(0, TAU, TAU / o.n(14, 6))]
                if bow:
                    B = A(tx, Y, z + tw * .44)
                    for s_ in (1, -1): o.k.curve(A(*spl([B, B + A(s_ * 40, 34, 14), B + A(s_ * 84, 26, 8), B + A(s_ * 74, -14, 16), B])), 2.4, 40, False, (0, 0, 1), mat='cloth'); o.k.curve(A(*spl([B, B + A(s_ * 22, -60, 14), B + A(s_ * 46, -150, 8), B + A(s_ * 40, -236, 12)])), 36, 2.4, False, (0, 0, 1), mat='cloth')
                    o.lathe([(.1, -16), (13, -11), (17, 0), (13, 11), (.1, 16)], tuple(B + A(0, 0, 8)), (1, 0, 0), mat='cloth', col=col)
            return
        sheetgrid(o, f, nu, nv, 1.6, 'cloth', col, ang=80)
        if tie: o.lathe([(tie[2] * .52, -16), (tie[2] * .58, 0), (tie[2] * .52, 16)], (tie[1], y - H + tie[0], z), mat='cloth', col='#d9c9a4', seg=o.k.lod(24, 12))
def finial(o, kind, n=1):
    """The end of a rod: it starts at 0, 0 and points along +x."""
    neck = lambda x=0, r=1: o.lathe([(8 * r, 0), (14 * r, 2), (14 * r, 7), (9 * r, 10), (9 * r, 15), (13 * r, 18), (13 * r, 23), (8 * r, 27)], (x, 0, 0), (1, 0, 0), seg=o.k.lod(18, 8))
    if kind == 'spear': neck(); o.spear((26, 0, 0), (118, 0, 0), 26, 13, .24)
    elif kind == 'spear2':
        neck(); o.spear((40, 0, 0), (120, 0, 0), 22, 13, .28)
        for s in (1, -1): o.rod(curls(spl([(30, s * 5), (40, s * 18), (52, s * 26)]), None, (8, .9, s)), 7, 9, e='-t'); o.rod(curl(spl([(34, s * 5), (30, s * 20), (24, s * 28)]), 6, .8, -s), 6, 8, e='-s')
    elif kind == 'basket': neck(0, .9); o.basket((24, 0, 0), (112, 0, 0), 32, 6, 7, .8); o.ball((116, 0, 0), 9)
    elif kind == 'scroll': o.rod(curl(spl([(0, 0), (46, 3), (92, -10), (124, -44), (128, -92)]), 56, 1.45, -1, .22), 13, 11, rnd=True, e='-k')
    elif kind == 'acorn':      # a bud that stands upright on the plate, two leaves at its foot
        o.lathe([(5, 8), (12, 14), (9, 20), (20, 30), (25, 46), (22, 62), (12, 78), (4, 90), (.1, 94)], (0, 0, 0), seg=o.k.lod(20, 9)); [o.rod(spl([(cos(a) * 11, 22, sin(a) * 11), (cos(a) * 25, 44, sin(a) * 25), (cos(a) * 20, 66, sin(a) * 20), (cos(a) * 5, 88, sin(a) * 5)]), 6, e='tt') for a in np.arange(0, TAU, TAU / 6)]
        for s in (1, -1): o.leafat((s * 4, 4, 6), 90 - s * 64, 46, 26, curl=.35); o.leafat((s * 4, 0, 6), 90 - s * 118, 40, 24, curl=.35)
    elif kind in ('crown', 'flame'):      # a tulip with four rolled petals, a bud or a snaking tongue in the middle
        neck(0, .9)
        for a in np.arange(0, TAU, TAU / (5 if kind == 'crown' else 4)) + .5:
            c, s = cos(a), sin(a); L = 1 if kind == 'crown' else .8; o.rod([(24 + L * x, r * c, r * s) for x, r in spl([(0, 6), (12, 18), (32, 20), (52, 17), (68, 25), (74, 36), (68, 42)])], 13, 6, n=(0, -s, c), e='-t')
        if kind == 'crown': o.lathe([(6, 0), (13, 16), (12, 38), (8, 60), (12, 72), (8, 82), (.1, 88)], (24, 0, 0), (1, 0, 0), seg=o.k.lod(16, 8))
        else: o.rod(spl([(30, 0), (60, 1), (82, 10), (102, -9), (124, 10), (146, -6), (172, 2)]), 11, 8, e='-t')
    elif kind == 'quad':      # four scrolls around the plate, a twisted drop below
        for s in (1, -1):
            for t in (1, -1): o.rod(curls(spl([(s * 4, t * 8), (s * 22, t * 34), (s * 52, t * 42), (s * 70, t * 26)]), None, (22, 1.15, -s * t)), 11, 9, e='-t')
        o.hoop(10, 5, at=(0, -84, 0)); o.rod(spl([(0, -14), (-9, -36), (9, -54), (0, -74)]), 5); o.rod(spl([(0, -14), (9, -36), (-9, -54), (0, -74)]), 5); o.rod(spl([(0, -94), (7, -112), (-7, -132), (6, -150), (0, -172)]), 6, e='-t')
KINDS = (('acorn', 'K401'), ('crown', 'K402'), ('basket', 'K403'), ('flame', 'K404'), ('spear', 'K405'), ('scroll', 'K406'), ('quad', 'K407'))

@item('cr-lily', 'd0137', 'curtain-rods', 'Бял корниз с отлят връх „Лилия“ и златни пръстени', 'White curtain rod with a cast lily finial and gilt rings', '9010', wall=1900, view=(30, 8), note=LEN, cut=True, tex=0.6, patina=('#b39b6a', 0.5))
def f(o):
    L = 330; rail(o, L, 26); gold = '#b99a4e'
    for i in ends(o, L):
        o.lathe([(13, 0), (24, 2), (27, 6), (24, 10), (17, 14), (17, 52), (26, 56), (29, 62), (22, 67), (30, 73), (30, 80), (19, 85), (15, 96), (22, 101), (25, 107), (20, 113), (13, 118), (12, 130)], (-12, 0, 0), (1, 0, 0), seg=o.k.lod(30, 12))
        with o.mat('metal', gold): [o.lathe([(r - 2, -1.5), (r + 1.2, 0), (r - 2, 1.5)], (x, 0, 0), (1, 0, 0), seg=o.k.lod(30, 12)) for x, r in ((-6, 27), (50, 29), (64.5, 30.5), (95, 25))]
        P = [(116, 0, 0), (150, 0, 3), (200, 0, 7), (262, 0, 4), (330, 0, 0)]      # three long petals, their backs folded into a ridge
        for a in (0, 120, 240):
            with o.tf(R('x', a)): sheath(o, spl([(112, 2, 8), (140, 3, 17), (180, 2, 20), (240, 1, 12), (326, 0, 2)], 6), 46, (0, 0, 1), 3, 2.4)
        for a in (60, 180, 300):      # and between them three short ones that roll outwards
            with o.tf(R('x', a)): sheath(o, spl([(110, 0, 9), (142, 0, 17), (172, 0, 36), (178, 0, 62), (160, 0, 78), (144, 0, 72)], 6), 50, (-.4, 0, 1), 3, 2.4)
    for x in (-L / 2 + 36, L / 2 - 36):
        o.lathe([(52, 0), (52, 5), (44, 9), (12, 14), (.1, 15)], (x, -34, 0), (0, 0, 1), seg=o.k.lod(36, 14)); [o.rod([A(x + sin(rad(a)) * 14, -34 + cos(rad(a)) * 14, 13), A(x + sin(rad(a)) * 48, -34 + cos(rad(a)) * 48, 8)], 3.5) for a in range(0, 360, o.k.lod(24, 60, 20))]
        o.rod(spl([(x, -34, 12), (x, -32, 46), (x, -20, 74), (x, -6, 84)]), 19); o.lathe([(15, -10), (20, -8), (20, 8), (15, 10)], (x, 0, 85), (1, 0, 0))
        if o.rich:      # screws in the plate, gilt rims
            for a in (90, 210, 330): o.lathe([(8, 0), (8, 2.5), (5, 4), (.1, 4)], (x + cos(rad(a)) * 34, -34 + sin(rad(a)) * 34, 8), (0, 0, 1), mat='metal', col='#8d8874')
            with o.mat('metal', gold): o.rod(oval(51, n=40) @ np.eye(2, 3) + A(x, -34, 5), 2.6); o.rod(oval(17, n=30) @ np.eye(2, 3) + A(x, -34, 13.4), 2.2)

@item('cr-drape', 'd0140', 'curtain-rods', 'Чифт къси корнизи за прибрани завеси', 'Pair of short rods for tied-back curtains', '8017', wall=1290, view=(-14, 2), note=LEN, opt='curtain', cut=True, tex=0.2, patina=('#b06a48', 0.35))
def f(o):
    for m in o.both():
        with o.at(640, 0, 0):
            rail(o, 640, 18)
            for i in ends(o, 640): o.lathe([(9, 0), (13, 2), (13, 7), (8, 10)], axis=(1, 0, 0)); o.ball((27, 0, 0), 19)
            for x in (-270, 270): shell(o, x, r=32)
            for i in range(9):
                with o.at(-230 + 460 * i / 8, -8, 85, ry=84): o.hoop(19, 4)
            curtain(o, -280, 270, 2330, tie=(980, 236, 120), folds=8, col='#d8c7a2', seed=3, stripes=('#d3c39c', '#d3c39c', '#93a48c', '#d3c39c', '#b98d74', '#c4b28c', '#7f937f'), tassel='#8d6f3f', ruffle=20)

@item('cr-voile', 'd0142', 'curtain-rods', 'Състарен корниз със спирала и завеса на възли', 'Antiqued rod with a spiral and a knotted curtain', '8017', wall=1290, view=(16, -6), note=LEN, opt='curtain', cut=True, tex=1, patina=('#b5694a', 0.42, 0.2))
def f(o):
    L = 620; k = 1.55; X = px(1200, 132, k); rail(o, L, 21)
    for i in ends(o, L):
        o.rod(spl(X((1196, 134), (1240, 118), (1290, 97), (1325, 94), (1355, 112), (1360, 142), (1342, 172), (1306, 188), (1270, 180), (1258, 158), (1272, 138), (1294, 134), (1308, 148), (1301, 158)), 6), 21, 16, rnd=True, e='-k')
        for x in (-34, 4): o.lathe([(11, -7), (19, -5), (21, 0), (19, 5), (11, 7)], (x, 0, 0), (1, 0, 0)); [hoopring(o, [(13, e - 2), (16, e), (13, e + 2)], (x, 0, 0), (1, 0, 0)) for e in (-11, 11)]
        o.lathe([(12, -34), (12, 6)], (0, 0, 0), (1, 0, 0))
    for x in (-L / 2 + 15, L / 2 - 15): o.rod(spl([(x, 0, 85), (x + 4, -34, 62), (x + 8, -78, 30), (x + 8, -88, 8)]), 17); o.lathe([(42, 0), (42, 4), (30, 9), (14, 15), (.1, 16)], (x + 8, -88, 0), (0, 0, 1), seg=o.k.lod(32, 12)); [o.rod([A(x + 8 + sin(a) * 12, -88 + cos(a) * 12, 14), A(x + 8 + sin(a) * 39, -88 + cos(a) * 39, 6)], 4) for a in np.arange(0, TAU, TAU / o.k.lod(12, 6))]
    curtain(o, -250, 240, 2150, y=-52, folds=11, col='#f4f1ea', seed=5, knots=[-232 + i * 114 for i in range(5)])
    if o.rich:      # tabs of the same thin cloth tied in knots over the rod
        with o.optional():
            for i in range(5):
                x = -232 + i * 114; g = np.random.RandomState(i + 3); j = lambda q: g.uniform(-q, q); W = '#fbf9f4'
                strip(o, [(x, -44, 62), (x + 1, -14, 66), (x - 1, 9, 74), (x, 17, 88), (x, 12, 101), (x, -8, 106), (x, -34, 99), (x, -84, 80)], [30, 18, 15, 14, 15, 19, 30, 46], W, i, n=(1, 0, 0))
                a = np.linspace(0, TAU, 25); strip(o, np.c_[x + 13 * np.cos(a), 6 + 9 * np.sin(a) + 3 * np.cos(a), 109 + 8 * np.sin(a)], [15] * 25, W, i + 9, n=(.25, .9, -.35), crumple=2.4); o.lathe([(.1, -14), (9, -9), (12, 0), (9, 9), (.1, 14)], (x, 5, 107), (.4, 1, 0), mat='cloth', col=W, seg=o.n(20, 8))
                t = 1 if i % 3 else -1; strip(o, [(x, 6, 110), (x + t * 9, 22, 116), (x + t * (22 + j(5)), 50, 118 + j(6)), (x + t * (33 + j(8)), 80 + j(8), 112), (x + t * (40 + j(10)), 104 + j(12), 102)], [11, 24, 38, 40, 26], W, i + 20, crumple=5, curl=.22)
                strip(o, [(x, 6, 110), (x - t * 14, 16, 120), (x - t * (33 + j(5)), 10, 126), (x - t * (45 + j(8)), -18, 124), (x - t * (44 + j(9)), -52 + j(12), 116)], [11, 20, 31, 35, 27], W, i + 31, crumple=5, curl=-.2)
        return
    with o.optional():      # tabs tied in knots over the rod
        for i in range(5):
            x = -232 + i * 114
            for s in (1, -1): o.k.curve(A(*spl([(x, 13, 85), (x, 4, 85 + s * 15), (x, -28, 85 + s * 13), (x, -60, 85 + s * 8)])), 24, 2.4, n=(1, 0, 0), mat='cloth')
            o.lathe([(3, -16), (14, -10), (17, 0), (13, 10), (3, 15)], (x, 24, 85), (1, .3, 0), 'cloth', '#fbf9f4', seg=o.k.lod(14, 7)); o.k.curve(A(*spl([(x + 4, 26, 88), (x + 24, 46, 92), (x + 34, 78, 90)])), 22, 2.4, n=(0, 0, 1), mat='cloth'); o.k.curve(A(*spl([(x - 4, 24, 90), (x - 22, 10, 104), (x - 30, -26, 106)])), 20, 2.4, n=(0, 0, 1), mat='cloth')

@item('cr-seven', 'd0143', 'curtain-rods', 'Седем вида краища за корниз (К401 – К414)', 'Seven kinds of rod ends (K401 – K414)', wall=1500, view=(0, 0), note=LEN + [('В 3D са показани всички седем модела; поръчва се избраният', 'All seven models are shown in 3D; you order the one you choose')], cut=True, tex=0.6, patina=('#6d5c55', 0.35))
def f(o):
    for j, (kind, _) in enumerate(KINDS):
        y = (3 - j) * 215 + (20 if j in (0, 5) else 0) - (30 if j == 6 else 0); L = 640 if kind != 'quad' else 660
        o.bar((-L / 2, y, 85), (L / 2, y, 85), 13, rnd=kind != 'basket', twist=6 if kind == 'basket' else 0)
        for i in ends(o, L, y): finial(o, kind)
        for x in (-L / 2 + 4, L / 2 - 4): shell(o, x, y, r=30, drop=0 if kind != 'acorn' else 12)

@item('cr-bedroom', 'd0146', 'curtain-rods', 'Корниз с малки волути за спалня', 'Bedroom rod with small scrolls', wall=1290, view=(-18, 0), note=LEN, opt='curtain', cut=True, tex=0.6, patina=('#6d5c55', 0.2))
def f(o):
    L = 900; rail(o, L, 14)
    for i in ends(o, L): o.rod(curl(spl([(0, 0), (30, 6), (62, 2), (88, -22), (94, -52)]), 40, 1.35, -1, .25), 13, 10, rnd=True, e='-k')
    for x in (-L / 2 + 6, L / 2 - 6): shell(o, x, r=30)
    for i in range(9):
        with o.at(-390 + 60 * i, -9, 85, ry=88): o.hoop(18, 4)
    curtain(o, -430, 110, 2330, tie=(1000, -350, 110), folds=9, col='#dfd0b4', seed=7, bow=True, ruffle=34)

@item('cr-trio', 'd0147', 'curtain-rods', 'Три корниза: кръг, кошничка и слънце', 'Three rods: a ring, a birdcage and a sun', '8017', wall=1600, view=(10, 6), note=LEN + [('В 3D са показани и трите модела; поръчва се избраният', 'All three models are shown in 3D; you order the one you choose')], cut=True, tex=0.1, opt='curtain', patina=('#c79650', 0.6, 0.5))
def f(o):
    L = 460
    for y, w in ((230, 22), (0, 22), (-230, 34)):
        rail(o, L, w, y)
        for x in (-L / 2 + 30, L / 2 - 30): o.lathe([(30, 0), (30, 4), (18, 8), (9, 11)], (x, y - 26, 0), (0, 0, 1), seg=o.k.lod(28, 12)); o.rod(spl([(x, y - 26, 8), (x, y - 25, 60), (x, y - w / 2, 85)]), 11)
        rings_(o, L * .82, y, n=5, r=w / 2 + 12, w=5, dy=9)
    for i in ends(o, L, 230): o.lathe([(11, 0), (12, 6), (9, 30)], axis=(1, 0, 0)); o.rod(np.r_[spl([(20, 0), (44, 2), (66, 14)])[:-1], arc(110, 0, 48, 162, -162, 30), spl([(66, -14), (44, -2), (20, 0)])[1:]], 11, 11, rnd=True)
    for i in ends(o, L, 0): o.lathe([(11, 0), (15, 3), (15, 9), (11, 12), (9, 26), (14, 34), (9, 44), (6, 50)], axis=(1, 0, 0)); o.basket((46, 0, 0), (158, 0, 0), 50, 8, 7, .28); o.ball((162, 0, 0), 10)
    for i in ends(o, L, -230):
        o.lathe([(17, 0), (17, 14), (10, 17), (12, 22), (9, 28), (12, 33), (7, 40), (5, 58)], axis=(1, 0, 0))
        with o.at(112, 0, 0):
            o.lathe([(38, -3), (40, 0), (38, 3), (.1, 3)], axis=(0, 0, 1), seg=o.k.lod(40, 16)); o.lathe([(38, 0), (.1, 0)], (0, 0, -3), (0, 0, 1), seg=o.k.lod(40, 16)); t = np.linspace(0, 1, o.k.lod(40, 16)); a = t * TAU * 1.9; o.rod(np.c_[np.cos(a) * (4 + 26 * t), np.sin(a) * (4 + 26 * t), np.full(len(t), 4.)], 5, 4, e='t')
            for _ in o.spin(8, 10): o.rod(spl([(36, 0), (56, 3), (74, 1), (88, -10)]), 10, 6, e='-k')
    if o.rich:      # linen behind the rods, as in the photo
        for y, a, b, H_, c, sd in ((-230, -190, 60, 430, '#efe3c2', 4), (0, -30, 190, 640, '#c9ac78', 6), (230, -190, 10, 420, '#d9c294', 8)):
            curtain(o, a, b, H_, z=85 if y else 58, y=y - 44, folds=6, col=c, seed=sd, ruffle=26)
        for y, w in ((230, 22), (0, 22), (-230, 34)):      # small collars where the brackets hold the rod
            for x in (-L / 2 + 30, L / 2 - 30): hoopring(o, [(w / 2 - 1, -7), (w / 2 + 3.5, -5), (w / 2 + 3.5, 5), (w / 2 - 1, 7)], (x, y, 85), (1, 0, 0))

@item('cr-green7', 'd0150', 'curtain-rods', 'Усукани зелени корнизи: седем вида краища', 'Twisted green rods: seven kinds of ends', '6005', wall=1500, view=(0, 0), note=LEN + [('В 3D са показани всички седем модела; поръчва се избраният', 'All seven models are shown in 3D; you order the one you choose')], cut=True, tex=0.6, patina=('#1f8f86', 0.4, 0.55))
def f(o):
    for (kind, x0), y in zip((('acorn', 250), ('crown', 160), ('spear', 70), ('flame', -40), ('spear2', 70), ('scroll', 130), ('basket', 230)), (600, 400, 215, 40, -150, -330, -600)):
        t = kind != 'scroll'; L = 620 - x0; o.bar((x0 - 4, y, 85), (620, y, 85), 14, rnd=not t, twist=L / 90 if t else 0); shell(o, x0 + 20, y, r=32, drop=0 if kind != 'acorn' else 14)
        with o.at(x0, y, 85): o.k.M.append(o.k.M[-1] @ S(-1, 1, 1)); finial(o, kind); o.k.M.pop()
