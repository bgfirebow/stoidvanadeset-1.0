"""Dressing tables and hall consoles with their mirror (Тоалетки)."""
from .core import *

def relief(o, L, h, y=0, z=0):
    """A pressed band: rosettes with leaves and small scrolls between them, on the face z."""
    n = max(1, round(L / (h * 1.5))); p = L / n; r = h * .34
    for i in range(n):
        x = -L / 2 + (i + .5) * p; o.rose((x, y, z + 2), r * .62, 7)
        for s in (1, -1): o.rod(curls(spl([(x + s * r * .8, y - s * r * .2), (x + s * p * .30, y + r * .55), (x + s * p * .44, y - r * .1)]), None, (r * .42, 1, -s)), 4, 4, e='t'); o.leafat((x + s * r * .5, y - r * .2, z + 1), -28 if s > 0 else 208, p * .34, r * .55, curl=.1); o.leafat((x + s * p * .2, y + r * .35, z + 1), 50 if s > 0 else 130, r * .8, r * .4, curl=.1)
def rimbox(o, W, D, y, h, r):
    """The deep rim under a top with a pressed band all around; upper edge at y."""
    with o.hor(y - h / 2): o.rod(rect(W - 6, D - 6, r), 4, h - 6)
    for v in (y - 5, y - h + 5):
        with o.hor(v): o.rod(rect(W, D, r), 9, 10)
    for a, L, d in ((0, W, D / 2), (180, W, D / 2), (90, D, W / 2), (270, D, W / 2)):
        with o.at(ry=a): relief(o, L - 2 * r + 10, h - 20, y - h / 2, d - 1)
def scrolleg(o, x, z, H, s=1, w=15):
    """A cabriole leg of two bars that meet above the floor, the longer one rolled up outside; s = the side it bows out to."""
    k = H / 690
    with o.at(x, 0, z): o.rod(spl([(-s * 16, H), (s * 26, H - 30 * k), (s * 58, H - 120 * k), (s * 56, H - 230 * k), (s * 30, H * .46), (s * 4, H * .24), (-s * 2, H * .12), (s * 4, 38), (s * 22, 14), (s * 46, 16), (s * 58, 38), (s * 44, 56), (s * 27, 46), (s * 30, 33)]), w, e='-k'); o.rod(spl([(-s * 30, H), (-s * 2, H - 46 * k), (s * 24, H - 140 * k), (s * 24, H - 240 * k), (s * 6, H * .44), (-s * 8, H * .25), (-s * 8, H * .13)]), w * .8, e='-t')

@item('m-vanity', 'd0816', 'mirrors', 'Тоалетка с въртящо се огледало и табуретка', 'Dressing table with a tilting mirror and a stool', '7016', view=(-20, 12), tex=0.4, patina=('#85898c', .45, .75))
def f(o):
    W, D, H = 900, 420, 760; rimbox(o, W, D, H, 74, 34)
    with o.hor(H - 9): o.plate(rect(W - 14, D - 14, 30), 4)
    o.top((W - 30, D - 30, 26), H, 6, mat='glass')
    for x in (1, -1):
        for z in (1, -1): scrolleg(o, x * (W / 2 - 36), z * (D / 2 - 34), H - 74, x, 15)
        o.bar((x * (W / 2 - 34), 196, -D / 2 + 34), (x * (W / 2 - 34), 196, D / 2 - 34), 12, rnd=True)
    o.bar((-W / 2 + 34, 196, 0), (W / 2 - 34, 196, 0), 13, rnd=True)
    with o.at(0, H, -D / 2 + 70):
        for s in (1, -1):
            o.bar((s * 224, 0, 0), (s * 224, 452, 0), 15, 15); o.lathe([(13, 0), (16, 4), (9, 10), (7, 14), (13, 24), (14, 30), (8, 42), (.1, 46)], (s * 224, 450, 0)); o.lathe([(18, 0), (20, 3), (20, 8), (12, 14)], (s * 224, 0, 0)); o.bar((s * 224, 400, 0), (s * 200, 400, 0), 10, rnd=True); o.lathe([(.1, -3), (13, 0), (13, 6), (6, 10)], (s * 232, 400, 0), (s, 0, 0))
        with o.at(0, 400, 0, rx=-5):
            frame(o, 400, 716, 17, 18); pane(o, 372, 540, -2, 16)
            for y in (314, -314): o.box((-184, y - 34, -6), (184, y + 34, -2)); relief(o, 366, 62, y, 2); o.bar((-184, y - math.copysign(40, y), 0), (184, y - math.copysign(40, y), 0), 9, 16)
            o.box((-190, -350, -12), (190, 350, -9))
    with o.at(-190, 0, 400):
        Ws, Ds, Ys = 560, 380, 440; rimbox(o, Ws, Ds, Ys - 40, 58, 40); o.seat(Ws + 8, Ds + 8, Ys - 42, 104, col='#e9ddc2', puff=.6, pipe=False, soft=2.4)
        for x in (1, -1):
            for z in (1, -1): scrolleg(o, x * (Ws / 2 - 34), z * (Ds / 2 - 34), Ys - 98, x, 14)
            o.bar((x * (Ws / 2 - 30), 118, -Ds / 2 + 34), (x * (Ws / 2 - 30), 118, Ds / 2 - 34), 12, rnd=True)
        for z in (1, -1): o.bar((-Ws / 2 + 30, 118, z * (Ds / 2 - 90)), (Ws / 2 - 30, 118, z * (Ds / 2 - 90)), 12, rnd=True)

@item('m-moon', 'd0829', 'mirrors', 'Кръгло огледало с корона и полукръгла конзола', 'Round mirror with a crest and a half-moon console', '7016', wall=990, view=(-18, 8), tex=0.5, patina=('#6f5a44', .45, .7))
def f(o):
    R_, d = 470, 330; q = np.linspace(0, pi, 49); half = lambda a, b: np.c_[np.cos(q) * a, -np.sin(q) * b]; m = half(R_, d); o.top(np.r_[m, m[:1]], 790, 12)
    for y, w, h in ((770, 12, 24), (690, 14, 14)):
        with o.hor(y): o.rod(half(R_ - 32, d - 26), w, h); o.bar((-R_ + 32, 4, 0), (R_ - 32, 4, 0), w, h)
    for a in (0, 90, 180):
        with o.at(cos(rad(a)) * (R_ - 38), 0, sin(rad(a)) * (d - 32), ry=-a):
            o.rod(spl([(2, 690), (-6, 610), (-2, 480), (18, 310), (44, 150), (68, 4)]), 15, e='-s'); o.rod(spl([(0, 688), (-44, 668), (-78, 620), (-76, 556), (-50, 460), (-16, 350), (20, 236)]), 13, e='-t'); o.lathe([(15, 0), (16, 3), (12, 8), (8, 14)], (68, 0, 0))
            with o.at(0, 690, 0, ry=90):      # the cast leaf that carries the top ring
                o.leafat((0, 4, 10), 90, 88, 38, lobes=3, curl=.2); o.band((0, 2, 0), 17, 10, 14); o.lathe([(.1, 0), (5, 2), (4, 8), (.1, 10)], (0, 72, 12), (0, 0, 1))
                for _ in o.both(): acan(o, (4, 10, 8), 36, 66, 36, -75, curl=.2, z=0); o.rod(curl(spl([(6, 14), (30, 30), (52, 22)]), 11, 1, -1), 8, e='tk')
    p = [A(cos(rad(a)) * (R_ - 38 + 47), sin(rad(a)) * (d - 32 + 47)) for a in (180, 90, 0)]
    o.bar((p[0][0], 150, p[0][1]), (p[2][0], 150, p[2][1]), 11, rnd=True); o.rod([(x, 150, z) for x, z in spl([(p[0][0], 0), (-250, 92), (-60, 232), (p[1][0], p[1][1]), (60, 232), (250, 92), (p[2][0], 0)])], 11)
    with o.at(0, 1500, 30):
        o.hoop(330, 24); n = o.k.lod(120, 48, 180); th = np.arange(n) * TAU / n; c, Ra = 446.7, 241.7
        def out(e):      # the round glass, hollowed on top along the crest bar
            u = np.c_[np.cos(th), np.sin(th)]; b = u[:, 1] * c; D_ = b * b - c * c + (Ra + 12 + e) ** 2; t = np.where((D_ > 0) & (b > 0), b - np.sqrt(np.maximum(D_, 0)), 1e9); return u * np.minimum(284 - e, t)[:, None]
        o.k.loft([np.c_[out(e), np.full(n, z)] for e, z in ((0, -6), (0, -4), (22, 0))], 'mirror', 5); o.plate(np.r_[out(1), out(1)[:1]], 3, z=-9)
        for a in (0, 180, 270): x, y = cos(rad(a)), sin(rad(a)); o.bar((x * 276, y * 276, -4), (x * 326, y * 326, 0), 9, rnd=True); o.ball((x * 307, y * 307, 2), 14)
        o.rod(arc(0, c, Ra, 223.6, 316.4, 30), 15); o.bar((0, 205, 0), (0, 330, 0), 12, rnd=True); o.leafat((0, 214, 8), 90, 128, 46, lobes=3, curl=.15); o.ball((0, 340, 6), 11); o.band((0, 226, 2), 17, 9, 12)
        for _ in o.both(): o.rod(spl([(8, 228), (36, 242), (62, 272), (94, 290), (126, 284), (138, 264), (124, 250), (108, 258), (110, 270)]), 13, 12, e='tk'); acan(o, (30, 240, 6), 74, 58, 34, -70); acan(o, (64, 270, 6), 10, 62, 34, -60); acan(o, (88, 288, 5), -40, 44, 26, 50)

@item('m-branch', 'd0812', 'mirrors', 'Овално огледало с клонки и стъклен рафт', 'Oval mirror with leafy twigs and a glass shelf', '9005', wall=1100, view=(-12, 4), tex=0.6, patina=('#5d4a38', .45, .8))
def f(o):
    k = 2.08; X = lambda *p: [((x - 297) * k, (217 - y) * k) for x, y in p]
    def twig(P, w, e='-t', bud=0, z=None, L=62):      # bud = at which end the bronze bud sits: 1 first, 2 last
        q = spl(X(*P)); zz = np.zeros(len(q)) if z is None else np.interp(np.linspace(0, 1, len(q)), np.linspace(0, 1, len(z)), z); q = np.c_[q, zz]; o.rod(q, w, e=e)
        if bud:
            a, b = (q[0], q[2]) if bud == 1 else (q[-1], q[-3]); r = math.degrees(math.atan2(*(a - b)[:2][::-1])); c = a - (a - b) * .5
            with o.mat('metal', '#80603a'): o.leafat(tuple(c + A(0, 0, 1)), r, L, 22, curl=.35); o.leafat(tuple(c - A(0, 0, 2)), r + 9, L * .8, 15, curl=-.1)
    with o.at(0, 1450, 34):
        o.rod(oval(111 * k, 176 * k, 72), 7, 9); pane(o, 222 * k, 352 * k, -3, 24, oval_=True)
        twig(((150, 218), (166, 232), (178, 264), (183, 302), (201, 346), (236, 384), (274, 405), (297, 424), (308, 438), (302, 449), (294, 444)), 13, 't-', 1, (30, 22, 14, 10, 10, 12, 14, 18, 18))
        twig(((159, 248), (166, 263), (180, 280)), 9, 't-', 1, (26, 12)); twig(((219, 345), (226, 364), (248, 386), (280, 401), (298, 420)), 10, 't-', 1, (30, 20, 16, 16))
        twig(((433, 220), (420, 236), (411, 280), (400, 320), (375, 360), (331, 391), (300, 416), (284, 436), (280, 448), (290, 450), (292, 441)), 13, 't-', 1, (30, 22, 14, 10, 10, 12, 20, 26, 26))
        twig(((420, 262), (416, 280), (406, 304)), 9, 't-', 1, (26, 12)); twig(((376, 352), (362, 373), (330, 389), (300, 412)), 10, 't-', 1, (30, 20, 18)); twig(((262, 41), (288, 29), (312, 30)), 9, 't-', 2, (6, 12, 16)); o.band((0, X((0, 413))[0][1], 20), 15, 6, 12)
    with o.at(0, 1450, 0):
        y = X((0, 540))[0][1]; q = np.linspace(0, pi, 41); m = np.c_[np.cos(q) * 325 , -np.sin(q) * 230]
        with o.at(0, 0, 0): o.top(np.r_[m, m[:1]], y + 6, 11)
        for x in (-300, 290): o.bar((x, y - 9, 0), (x, y - 9, 52), 13, 7, n=(0, 1, 0)); o.lathe([(11, 0), (11, 3), (7, 5)], (x, y - 9, 0), (0, 0, 1)); o.ball((x, y - 7, 50), 6)
        twig(((306, 580), (290, 577), (242, 560), (206, 551), (177, 568), (169, 604), (190, 640), (231, 662), (276, 673), (306, 697), (322, 728), (317, 756), (301, 772), (286, 769), (286, 758), (294, 758)), 14, 'tk', 1, (110, 104, 90, 70, 40, 24, 18, 14, 10, 8, 6, 6))
        twig(((355, 582), (370, 572), (392, 555), (414, 552), (427, 568), (409, 604), (370, 627), (320, 633), (286, 648), (276, 668), (290, 690), (312, 712), (321, 733)), 13, 'tt', 1, (110, 100, 86, 70, 46, 26, 18, 16, 20, 22, 18, 12, 8))
        twig(((230, 600), (232, 626), (250, 650), (276, 671)), 10, 't-', 1, (44, 26, 16)); twig(((275, 622), (256, 627), (241, 638)), 8, 't-', 1, (40, 26)); twig(((322, 672), (310, 685), (312, 702), (321, 725)), 8, 't-', 0, (30, 16, 8))
        o.box((20, X((0, 740))[0][1], -2), (76, X((0, 690))[0][1], 4))

@item('m-console', 'd0830', 'mirrors', 'Конзола с мраморен плот и огледало в арка от волути', 'Console with a marble top and a scrolled arched mirror', '9005', wall=1170, view=(-20, 6), tex=0.5)
def f(o):
    W, D, H = 1150, 420, 790; o.top((W, D, 5), H, 34, mat='stone', col='#e6e1d4'); G = '#9a7440'; x0, z0 = W / 2 - 70, D / 2 - 48
    with o.hor(H - 42): o.rod(rect(2 * x0 + 60, 2 * z0 + 44), 16, 14)
    def legs(s):      # s = the way the foot turns out
        k = 3.22; L = lambda *p: [(s * x * k, y * k) for x, y in p]
        o.rod(spl(L((-8, 150), (-13, 153), (-16, 147), (-9, 140), (0, 146), (4, 158), (14, 158), (21, 142), (21, 104), (9, 58), (2, 27), (7, 9), (18, 5), (24, 13), (18, 20), (13, 15))), 21, 18, e='k')
        with o.mat('metal', G): o.lathe([(19, 0), (23, 4), (23, 9), (17, 13), (15, 18), (24, 34), (27, 42), (24, 47)], (s * 10, 508, 0)); [o.bar((s * 10 + 15 * cos(a), 524, 15 * sin(a)), (s * 10 + 24 * cos(a), 541, 24 * sin(a)), 5, rnd=True) for a in np.arange(10) * TAU / 10 if o.rich]
        for x in (-16, 36): o.bar((s * x, 552, 0), (s * x, H - 46, 0), 15, 15)
        o.rod(curls(spl([(s * -8, 590), (s * 22, 636), (s * -4, 690)]), (9, 1, s), (9, 1, -s)), 8, e='t')
    for z in (1, -1):
        for s in (1, -1):
            with o.at(s * x0, 0, z * z0): legs(s)
    k = 3.7; Y = H - 48; P = lambda *p: [(x * k, Y + y * k) for x, y in p]
    for z in (z0, -z0):
        with o.at(0, 0, z):
            for _ in o.both():
                o.rod(spl(P((0, -50), (22, -61), (46, -60), (61, -45), (61, -24), (47, -14), (36, -23), (41, -33), (48, -28))), 12, 13, e='-k'); o.rod(spl(P((0, -28), (14, -21), (27, -28), (31, -42), (22, -47), (17, -40))), 10, 11, e='-k')
                o.rod(spl(P((80, -22), (76, -15), (69, -20), (72, -32), (84, -46), (100, -52), (116, -43), (117, -25), (106, -16), (98, -24), (103, -32))), 12, 13, e='k'); o.rod(spl(P((66, -44), (78, -60), (92, -62), (97, -74), (109, -80), (115, -96), (116, -112), (129, -113))), 12, 13, e='t-')
                with o.at(x0 * .44, Y - 6, 8): o.rose((0, -4, 0), 17, 7, mat='bronze')
    for s in (1, -1):      # the short sides
        with o.at(s * x0, 0, 0, ry=90):
            for _ in o.both(): o.rod(spl([(12, Y - 130), (40, Y - 70), (82, Y - 46), (104, Y - 80), (84, Y - 104), (66, Y - 88)]), 11, 12, e='tk'); o.rod(spl([(8, Y - 196), (48, Y - 168), (72, Y - 210), (100, Y - 224), (z0 - 30, Y - 300)]), 11, 12, e='t-')
    with o.at(0, 1620, 34):
        k = 3.04; M = lambda *p: [(x * k, y * k) for x, y in p]; h = M((0, -137), (75, -137), (92, -121), (92, 110), (84, 120), (62, 127), (35, 140), (0, 146)); ring = np.r_[h, A(*h)[::-1][1:] * A(-1, 1)]
        o.rod(ring, 28, 22, corner=20); o.rod(ring * A(1.075, 1.05), 9, 12, corner=20); c = ring.mean(0); inn = lambda e: (ring[:-1] * (1 - e / 260))      # the heavy moulded frame and its glass
        o.k.loft([np.c_[inn(e), np.full(len(ring) - 1, z)] for e, z in ((4, -6), (4, -4), (26, 0))], 'mirror', 5); o.plate(ring * .99, 3, z=-10)
        o.bar(M((-84, -163))[0], M((84, -163))[0], 11, 12)
        for _ in o.both():
            o.bar(M((115, -128))[0], M((115, 112))[0], 11, 12); o.rod(spl(M((84, -163), (88, -150), (100, -146), (112, -141), (115, -128))), 11, 12); o.rod(spl(M((88, -143), (82, -139), (78, -146), (84, -153), (96, -149), (106, -138), (109, -126), (102, -121), (98, -127), (102, -131))), 10, 11, e='k')
            o.rod(spl(M((115, 112), (110, 126), (96, 136), (72, 146), (42, 157), (0, 163))), 11, 12)
            o.rod(spl(M((0, 166), (1, 192), (17, 211), (43, 211), (60, 193), (66, 174), (82, 168), (95, 155), (98, 140))), 11, 12); o.rod(spl(M((30, 180), (36, 184), (33, 194), (22, 193), (19, 180), (30, 169), (50, 170), (70, 158), (86, 146))), 10, 11, e='kt'); o.rod(spl(M((54, 182), (49, 186), (44, 180), (50, 172), (60, 172), (68, 166))), 9, 10, e='k-')
            o.rod(spl(M((108, 142), (103, 145), (101, 137), (110, 130), (122, 136), (127, 118), (122, 92), (121, 74), (128, 65), (134, 72), (129, 78))), 11, 12, e='k'); o.rod(spl(M((112, 146), (118, 152), (112, 158), (104, 152), (100, 142))), 9, 10, e='k-')
            x = M((104, 0))[0][0]; o.rose((x, 0, 12), 24, 8, mat='bronze')
            for a in (90, -90): acan(o, (x, 12 * (1 if a > 0 else -1), 9), a, 128, 46, 0, 7, mat='bronze', curl=.12); [o.leafat((x, 14 * (1 if a > 0 else -1), 8), a + v, 64, 20, mat='bronze') for v in (28, -28)]
        for y in (156, -150):
            o.rose((0, y * k, 14), 26, 8, mat='bronze'); [(acan(o, (s * 12, y * k, 9), 0 if s > 0 else 180, 118, 44, 0, 7, mat='bronze', curl=.12), [o.leafat((s * 12, y * k, 8), (0 if s > 0 else 180) + v, 60, 20, mat='bronze') for v in (30, -30)]) for s in (1, -1)]
