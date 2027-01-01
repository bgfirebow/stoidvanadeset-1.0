"""Decorations: candle stands, hanging frames, shop displays."""
from .props import *

def hanging(o):
    W, H = 900, 1450; y0 = 210
    with o.at(0, y0 + H / 2, 0):
        frame(o, W, H, 46, 30)
        for s in (1, -1):
            with o.at(0, s * (H - 46) / 2, 15): meander(o, W - 100, 26, 0, 5, 4.6)
            with o.at(s * (W - 46) / 2, 0, 15, rz=90): meander(o, H - 100, 26, 0, 5, 4.6)
        if o.rich:      # a raised edge on both sides of the key, rosettes in the corners
            for e in (3, 43): o.rod(rect(W - 2 * e, H - 2 * e) @ np.eye(2, 3) + A(0, 0, 16.5), 4, 5)
            for _ in o.quad(): o.rose((W / 2 - 23, H / 2 - 23, 17), 16, 6)
        for s in (1, -1):
            with o.at(rz=0 if s > 0 else 180):
                x0, y1 = -W / 2 + 30, H / 2 - 30; a, b = 700, 640      # the concave sheet in the corner
                def g(u, v): q = u * pi / 2; ex, ey = x0 + a * (1 - sin(q)), y1 - b * (1 - cos(q)); cx, cy = x0 + a * (1 - u), y1 - b * u; return ((1 - v) * max(x0, x0 + a * (1 - 2 * u)) + v * ex, (1 - v) * min(y1, y1 - b * (2 * u - 1)) + v * ey, 0)
                sheetgrid(o, g, o.k.lod(40, 12, 96), o.k.lod(16, 4, 60), 3, dent=2.2 if o.phone else 4.2, ang=30 if o.phone else 65); o.rod([(x0 + a * (1 - sin(q)), y1 - b * (1 - cos(q)), 0) for q in np.linspace(0, pi / 2, 20)], 9)
    for y in (430, 730, 1010, 1330):
        with o.tf(S(1, 1, .38)): o.top(416, y, 8)
        with o.hor(y - 4): o.rod(oval(418, 160, 56), 8)
    for _ in o.both():
        o.bar((W / 2 - 60, 0, 0), (W / 2 - 60, y0, 0), 24); o.foot(W / 2 - 60, 0, 26, 10); o.chain((W / 2 - 70, y0 + H, 0), (W / 2 - 70, y0 + H + 300, 0), 11, 5); o.lathe([(30, 0), (30, 4), (8, 14)], (W / 2 - 70, y0 + H + 314, 0), (0, -1, 0))
@item('d-frame', 'd0031', 'decorations', 'Висяща рамка с извити листове и стъклени рафтове', 'Hanging frame with curved sheets and glass shelves', view=(14, 6), tex=0.9)
def f(o): hanging(o)
def goblet(o, x, y, z, col='#c79a3f'):
    """A round gilded glass for a tea light (shown on request)."""
    if o.rich:
        with o.optional(): red = col.startswith('#a'); mottled(o, [(.1, 1), (20, 0), (27, 3), (36, 14), (42, 32), (40.5, 52), (33, 70), (31, 70), (38.5, 52), (40, 32), (34, 15), (24, 6), (.1, 5)], (x, y, z), '#8a5a14' if not red else '#6d1410', '#e0b23f' if not red else '#d8402a', seed=int(abs(x) + y) % 9, dent=1.6); o.lathe([(19, 6), (19, 24), (16, 26), (.1, 24)], (x, y, z), mat='gloss', col='#f3ead2', seg=o.n(24, 9)); o.flame((x, y + 25, z), 26)
        return
    with o.optional(): o.shade([(20, 0), (34, 10), (42, 32), (40, 56), (31, 74)], (x, y, z), 2, 'metal', col); o.lathe([(19, 2), (19, 16), (.1, 16)], (x, y, z), mat='gloss', col='#f3ead2', seg=o.k.lod(18, 8)); o.flame((x, y + 17, z), 24)
@item('d-frame2', 'd0039', 'decorations', 'Висяща рамка с меандър, обърната, с чашки за свещи', 'Hanging Greek-key frame, mirrored, with candle glasses', view=(-22, 2), opt='decor', tex=0.9, patina=('#8f8a80', 0.4))
def f(o):
    with o.tf(S(-1, 1, 1)): hanging(o)
    for x, y, z in ((-190, 1330, 40), (30, 1330, -20), (-230, 1010, 50), (-40, 1010, -60), (170, 1010, 30), (30, 730, 40), (270, 730, 0), (150, 430, 20), (310, 430, -10)): goblet(o, x, y, z)
@item('d-frame3', 'd0044', 'decorations', 'Рамка с меандър и четири стъклени рафта, отблизо', 'Greek-key frame with four glass shelves, close view', view=(26, 12), opt='decor', tex=0.9, patina=('#8f8a80', 0.4))
def f(o):
    hanging(o)
    for x, y, z, c in ((200, 1330, 30, 0), (330, 1330, -10, 0), (-170, 1010, 60, 0), (60, 1010, -40, 0), (250, 1010, 20, 0), (-230, 730, 40, 0), (10, 730, -30, 0), (-190, 430, 50, 1), (60, 430, -60, 1)): goblet(o, x, y, z, '#a3221c' if c else '#c79a3f')

def pillar(o, x, y0, y1, w=64, z=0):
    """A square candle pillar with a Greek key on its sides, flanges and a drip pan."""
    with o.at(x, 0, z):
        o.box((-w / 2, y0, -w / 2), (w / 2, y1, w / 2)); o.lathe([(2, -46), (9, -40), (9, -20), (w * .5, 0)], (0, y0, 0), seg=4); h = w * .74
        for y in (y0 + 6, y0 + 130): o.box((-w / 2 - 9, y, -w / 2 - 9), (w / 2 + 9, y + 9, w / 2 + 9))
        o.lathe([(w * .7, 0), (w * .98, 14), (w * 1.02, 16), (w * .9, 14), (w * .6, 5), (.1, 5)], (0, y1, 0), seg=4)
        for a in (0, 90, -90):
            with o.at(ry=a):
                with o.at(0, (y0 + 139 + y1) / 2, w / 2, rz=90): meander(o, y1 - y0 - 160, h, 0, 5, 3)
                with o.at(0, y0 + 72, w / 2, rz=90): meander(o, 106, h, 0, 5, 3)
def wax(o, x, y, z=0, r=38, h=100, col='#a01420'): o.lathe([(r, 0), (r, h - 5), (r - 5, h), (6, h - 3), (.1, h - 3)], (x, y, z), mat='gloss', col=col, seg=o.k.lod(30, 12)); o.rod([(x, y + h - 4, z), (x + 1, y + h + 8, z), (x + 4, y + h + 14, z)], 2.4)

@item('d-altar', 'd0032', 'decorations', 'Стенен свещник с три колони и меандър', 'Wall candle panel with three pillars and a Greek key', wall=1300, view=(30, 12), tex=0.9)
def f(o):
    W, H = 760, 760
    for y in (90, 690):
        for s in (1, -1): o.bar((-W / 2, y + s * 42, 0), (W / 2, y + s * 42, 0), 14, 20)
        with o.at(0, y, 0): meander(o, W - 20, 66, -6, 11, 12)
    for _ in o.both(): o.bar((W / 2, -20, 0), (W / 2, H + 40, 0), 26, 26)
    o.bar((-W / 2 - 20, H + 40, 0), (W / 2 + 20, H + 40, 0), 34, 34); o.bar((-W / 2, 0, 0), (W / 2, 0, 0), 22, 22)
    for i in range(9):
        x = -W / 2 + W * (i + 1) / 10; o.bar((x, 132, 0), (x, 648, 0), 11, twist=5 if i % 2 else 0)
        if i == 7: o.box((x - 22, 330, -10), (x + 22, 380, 14)); o.rose((x, 355, 14), 16, 6)
    for x, y1 in ((-250, 610), (-100, 470), (50, 340)): pillar(o, x, -50, y1, 68, 62); [o.bar((x, y, 0), (x, y, 40), 14) for y in (40, 240)]; wax(o, x, y1 + 6, 62, 40, 112)

@item('d-shoes', 'd0033', 'decorations', 'Търговска стойка за обувки с кована корона', 'Shop shoe tower with a forged crest', view=(24, 8))
def f(o):
    W, D, H = 640, 400, 1800
    for x in (-W / 2, 0, W / 2):
        for z in ((D / 2, -D / 2) if x else (D / 2,)): o.bar((x, 0, z), (x, H, z), 24)
    for x in (-W / 2, W / 2):
        for z in (D / 2, -D / 2): o.ball((x, H + 16, z), 18)
    for y in (12, 150, H - 12):
        for z in (D / 2, -D / 2): o.bar((-W / 2, y, z), (W / 2, y, z), 20)
        for x in (-W / 2, W / 2): o.bar((x, y, -D / 2), (x, y, D / 2), 20)
    for i in range(8):
        y = 190 + i * 200
        for x in (-W / 4, W / 4): o.box((x - 132, y, D / 2 - 4), (x + 132, y + 5, D / 2 + 70)); o.bar((x - 132, y + 12, D / 2 + 70), (x + 132, y + 12, D / 2 + 70), 8)
        o.bar((-W / 2, y - 10, D / 2), (W / 2, y - 10, D / 2), 14)
        for s in (1, -1): o.box((s * W / 2, y, -120), (s * (W / 2 + 70), y + 5, 120)); o.bar((s * (W / 2 + 70), y + 12, -120), (s * (W / 2 + 70), y + 12, 120), 8, n=(0, 1, 0))
        for x in (-W / 2, 0, W / 2): o.lathe([(12, 0), (12, 3), (7, 8), (.1, 9)], (x, y - 10, D / 2 + 12), (0, 0, 1))
    for x in (-W / 4, W / 4): sheetgrid(o, lambda u, v: (x - 145 + 290 * u, 160 + (H - 180) * v, D / 2 - 8), o.k.lod(12, 1), o.k.lod(64, 1), 2, dent=9)
    for s in (1, -1): sheetgrid(o, lambda u, v: (s * (W / 2 - 8), 160 + (H - 180) * v, s * (D / 2 - 15 - (D - 30) * u)), o.k.lod(16, 1), o.k.lod(64, 1), 2, dent=9)
    with o.at(0, H, D / 2): loops(o, 380, 150, 2, 12); [o.rod(spl([(s * (W / 2 - 6), 34), (s * 250, 12), (s * 190, 70)]), 11) for s in (1, -1)]
    with o.at(0, 20, D / 2): loops(o, 420, 120, 2, 10, 0)

@item('d-display', 'd0034', 'decorations', 'Витринна маса на две нива', 'Two-level display table', view=(34, 24))
def f(o):
    def table(W, D, y0, y1, w, x0=0, z0=0):
        with o.at(x0, y0, z0):
            h = y1 - y0
            for _ in o.four(): o.bar((W / 2 - w / 2, 0, D / 2 - w / 2), (W / 2 - w / 2, h - 4, D / 2 - w / 2), w); o.box((W / 2 - w, 0, D / 2 - w), (W / 2 + 6, 5, D / 2 + 6)) if y0 == 0 else None
            for s in (1, -1): o.bar((-W / 2, h - w / 2, s * (D - w) / 2), (W / 2, h - w / 2, s * (D - w) / 2), w); o.bar((s * (W - w) / 2, h - w / 2, -D / 2), (s * (W - w) / 2, h - w / 2, D / 2), w)
            nx, nz = o.k.lod((int(W / 26), int(D / 26)), (int(W / 38), int(D / 38)))
            for i in range(1, nx): x = -W / 2 + W * i / nx; o.k.bar([(A(x, h - 3, -D / 2 + w), A(x, h - 3, D / 2 - w), False)], 13, 3, n=(0, 1, 0))
            for i in range(1, nz): z = -D / 2 + D * i / nz; o.k.bar([(A(-W / 2 + w, h - 2, z), A(W / 2 - w, h - 2, z), False)], 13, 3, n=(0, 1, 0))
    table(1100, 480, 0, 460, 34); table(460, 380, 460, 760, 24, -230, -20)
    for y in (90,):
        for s in (1, -1): o.bar((s * 533, y, -223), (s * 533, y, 223), 20)
        o.bar((-533, y, 0), (533, y, 0), 20)

@item('d-mirror', 'd0035', 'decorations', 'Ниско огледало за обувки с кована корона', 'Low shoe-shop mirror with a forged crest', view=(16, 8))
def f(o):
    k = 1.27; W, H = 300 * k, 480 * k
    for _ in o.both():
        o.bar((W / 2, 0, 0), (W / 2, H, 0), 22); o.ball((W / 2, H + 14, 0), 16)
        with o.at(W / 2, 0, 0, ry=90): o.rod(spl([(8, 210), (60, 200), (120, 140), (150, 60), (156, 0)]), 20, 12)
    for y in (H - 14, H - 175): o.bar((-W / 2, y, 0), (W / 2, y, 0), 18)
    with o.at(0, H - 166, 0): loops(o, 250, 146, 2, 13, 11)
    o.bar((-W / 2, 100, 0), (W / 2, 100, 0), 18)
    with o.at(0, 278, 4): frame(o, W - 34, 330, 22, 18); pane(o, W - 78, 290, -3, 0)
    for y in (H - 175, H - 320, 130):
        for x in (-W / 2, W / 2): o.lathe([(11, 0), (11, 3), (6, 8), (.1, 9)], (x, y, 11), (0, 0, 1))
    for x in (-60, 60): o.lathe([(10, 0), (10, 3), (5, 7), (.1, 8)], (x, H - 175, 9), (0, 0, 1))

@item('d-wings', 'd0038', 'decorations', 'Рафт за витрина с халки и две волути', 'Window display rack with loops and two scrolls', view=(18, 14))
def f(o):
    W, D, H = 760, 340, 1500
    for x in (-W / 2, W / 2):
        for z in (D / 2, -D / 2): o.bar((x, 0, z), (x, H if z > 0 else H - 160, z), 24); o.foot(x, z, 18)
        o.ball((x, H + 14, D / 2), 19)
        for y in (120, 520, 920, 1300): o.bar((x, y, -D / 2), (x, y, D / 2), 16)
    for y in (H - 16, H - 176): o.bar((-W / 2, y, D / 2), (W / 2, y, D / 2), 18)
    with o.at(0, H - 168, D / 2): loops(o, W - 150, 146, 3, 13, 12); [o.rod(spl([(s * (W / 2 - 10), 134), (s * (W / 2 - 60), 134), (s * (W / 2 - 100), 90)]), 13) for s in (1, -1)]
    for y in (130, 530, 930, 1300):
        for z in (D / 2, -D / 2): o.bar((-W / 2, y - 10, z), (W / 2, y - 10, z), 16)
        nx, nz = o.k.lod((40, 18), (27, 12))
        for i in range(1, nx): x = -W / 2 + W * i / nx; o.k.bar([(A(x, y - 2, -D / 2), A(x, y - 2, D / 2), False)], 7, 2.5, n=(0, 1, 0))
        for i in range(1, nz): z = -D / 2 + D * i / nz; o.k.bar([(A(-W / 2, y - 1, z), A(W / 2, y - 1, z), False)], 7, 2.5, n=(0, 1, 0))
    for _ in o.both():
        with o.at(W / 2, 0, D / 2): o.rod(curl(spl([(330, 900), (300, 1060), (230, 1210), (150, 1290), (70, 1290)]), 62, 1.35, 1, .3), 22, 18, e='-s'); o.rod(curl(spl([(6, 620), (90, 700), (240, 720), (330, 780)]), 60, 1.2, 1, .35), 16, e='-s')
        for z in (D / 2, -D / 2): o.bar((W / 2, 905, z), (W / 2 + 340, 905, z), 16)
        o.bar((W / 2 + 340, 905, -D / 2), (W / 2 + 340, 905, D / 2), 16)
        for i in range(1, 12): x = W / 2 + 340 * i / 12; o.bar((x, 908, -D / 2), (x, 908, D / 2), 8, 4, n=(0, 1, 0))

@item('d-four', 'd0041', 'decorations', 'Висок свещник за четири свещи с меандър', 'Tall four-candle stand with a Greek key', view=(0, 5), tex=0.8)
def f(o):
    k = 1.5; X = px(550, 1300, k)
    a, b = X((520, 1230), (585, 352)); o.box((a[0], a[1], -9), (b[0], b[1], 9))
    for s in (1, -1):
        with o.at(0, (a[1] + b[1]) / 2, s * 9, ry=0 if s > 0 else 180, rz=0):
            with o.at(rz=90): meander(o, b[1] - a[1] - 20, 72, 0, 7, 3)
    for x in (466, 632): p, q = X((x, 1230), (x, 345)); o.bar((*p, 0), (*q, 0), 14, 14)
    p, q = X((466, 905), (632, 905)); o.bar((*p, 0), (*q, 0), 11)
    o.rod(spl(X((288, 290), (302, 370), (350, 445), (440, 510), (550, 535), (660, 510), (750, 445), (800, 370), (816, 290))), 15); o.rod(spl(X((288, 296), (330, 312), (386, 330), (460, 352), (550, 356), (640, 352), (716, 330), (772, 312), (816, 296))), 13)
    for _ in o.both(): o.rod(X((664, 356), (752, 440), (782, 330), (694, 352), (744, 402), (756, 352), (724, 362)), 11, 11, corner=20)
    for x, y in ((288, 285), (466, 338), (632, 338), (816, 285)): p = X((x, y))[0]; o.ball((p[0], p[1] + 8, 0), 14); o.lathe([(9, 0), (30, 8), (46, 12), (46, 16), (12, 12), (.1, 12)], (p[0], p[1] + 18, 0), seg=o.k.lod(28, 12)); wax(o, p[0], p[1] + 32, 0, 40, 130, '#8e1220')
    for i in o.ring(3, 90): o.rod(curl(spl([(0, 105), (90, 108), (190, 72), (258, 12)]), 18, .8, 1), 15, e='-t')

def lyre(o):
    k = 1.35; X = px(510, 1290, k)
    for _ in o.both():
        P = curl(spl(X((760, 1290), (705, 1210), (668, 1080), (690, 960), (750, 840), (775, 720), (756, 610), (716, 525), (704, 446))), 50, 1.15, -1, .5); g = A(-.62, 0, .785); o.rod(P, 7, 74, n=tuple(g))
        for z in (38, -38): o.rod(np.c_[P, 0 * P[:, 0]] + g * z, 10)
        d = np.gradient(P, axis=0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if o.rich:
            for s in np.arange(30, L[-1] * .82, 46):      # Greek key pressed into the outside of the band
                q = lambda t, v, e=5: (lambda x, y, u: (x + u[1] * e * .785 + g[0] * v, y - u[0] * e, g[2] * v + u[1] * e * .62))(np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1]), (lambda g: g / np.linalg.norm(g))(np.array([np.interp(t, L, d[:, 0]), np.interp(t, L, d[:, 1])])))
                for pts in (((0, -22), (0, 22), (36, 22), (36, -22), (46, -22)), ((36, -8), (13, -8), (13, 9), (25, 9))): o.k.curve(A(*[q(s + a, b) for a, b in pts]), 5.5, 4.6, corner=20)
    o.bar((*X((290, 442))[0], 0), (*X((800, 442))[0], 0), 17, rnd=True); o.bar((*X((400, 1060))[0], 0), (*X((620, 1060))[0], 0), 13, rnd=True)
    for x, y, s in ((350, 345, 1), (510, 175, 1), (670, 345, 1)):
        p = X((x, y))[0]; low = X((x, 1220 if x == 510 else 1060))[0]; o.bar((p[0], low[1], 0), (p[0], p[1], 0), 15)
        n = o.n(72, 28); h = np.arange(n) * TAU / n; o.k.loft([np.c_[p[0] + np.cos(h) * q, p[1] + y + w * np.cos(h * 7), np.sin(h) * q] for q, y, w in ((10, 0, 0), (40, 5, 0), (62, 10, 1.5), (82, 17, 5), (81, 19.5, 5), (60, 13, 1.5), (40, 9, 0), (.1, 9, 0))], 'steel', 60); o.lathe([(16, -26), (12, -18), (20, -10), (13, -2), (15, 4)], (*p, 0))      # the wavy dish
        mottled(o, [(.1, 0), (49, 0), (50, 2), (50, 122), (47, 128), (40, 129), (30, 123), (.1, 121)], (p[0], p[1] + 9, 0), '#efe2c0', '#c98f4c', 'gloss', 56, 34, int(x) % 9, (.45, .85)); o.rod([(p[0], p[1] + 128, 0), (p[0] + 1, p[1] + 142, 0), (p[0] + 5, p[1] + 148, 0)], 2.6)
    o.ball((*X((510, 442))[0], 0), 18)
    for s in (1, -1): p, q, r = X((668, 1080), (655, 1190), (640, 1290)) * A(s, 1); o.rod(spl([(*p, s * 10), (*q, s * 70), (*r, s * 190)]), 13, e='-t')      # a thin leg to the front and one to the back
@item('d-lyre', 'd0042', 'decorations', 'Свещник „Лира“ за три свещи', 'Lyre candle stand for three candles', view=(-14, 8), tex=0.7)
def f(o): lyre(o)
@item('d-lyre2', 'd0043', 'decorations', 'Подов свещник с две извити ленти и меандър', 'Floor candle stand with two curved Greek-key bands', view=(16, 12), tex=0.7, patina=('#a39c92', 0.5))
def f(o): lyre(o)

def vinepanel(o):
    k = 1.95; X = px(530, 680, k)
    def flower(p, rot, s=1):
        with o.at(*X(p)[0], 4, rz=rot - 90, s_=s):
            for a, L in ((0, 74), (34, 66), (-34, 66), (66, 52), (-66, 52)): o.leafat((0, 0, 0), 90 + a, L, 22, curl=.5)
            o.ball((0, 4, 6), 9); o.leafat((0, -8, 0), 90 + 130, 46, 20); o.leafat((0, -8, 0), 90 - 130, 46, 20)
    main = spl(X((548, 1262), (532, 1150), (520, 1020), (505, 930), (520, 840), (560, 760), (610, 660), (620, 560), (580, 450), (520, 370), (480, 290), (470, 200), (500, 110), (560, 60), (622, 72), (655, 130), (640, 195), (590, 225), (555, 200)), 6); o.rod(main, 14, e='-t'); flower((560, 170), 90, 1.25)
    o.rod(curl(spl(X((545, 1240), (505, 1150), (480, 1090), (430, 1062), (385, 1075), (365, 1115))), 62, 1.1, 1), 11, e='-t'); o.rod(spl(X((538, 1210), (560, 1180), (590, 1140))), 9); flower((588, 1142), 60, .9); o.rod(spl(X((540, 1230), (575, 1215), (612, 1200))), 8, e='-t')
    o.leafat((*X((512, 975))[0], 2), 112, 150, 30, curl=.3); o.leafat((*X((516, 1000))[0], 2), 64, 120, 26, curl=.3)
    o.rod(curl(spl(X((512, 850), (570, 815), (635, 820), (680, 860), (672, 915))), 66, 1.1, -1), 11, e='-t'); flower((618, 905), 200, .7)
    o.rod(curl(spl(X((612, 640), (560, 612), (470, 620), (395, 600), (362, 540), (385, 470))), 100, 1.05, -1, .4), 12, e='-t'); flower((450, 530), 60, 1); o.rod(spl(X((370, 580), (376, 660), (410, 720), (430, 770), (395, 775))), 9, e='-t')
    o.rod(spl(X((618, 590), (650, 520), (640, 420), (625, 350))), 11); flower((622, 345), 100, 1.05); o.rod(curl(spl(X((585, 455), (640, 440), (690, 480))), 60, 1, -1), 10, e='-t')
    o.rod(spl(X((560, 420), (470, 420), (410, 330), (380, 240), (372, 160))), 10, e='-t'); o.rod(spl(X((500, 330), (450, 250), (425, 170), (440, 90))), 9, e='-t'); [o.leafat((*X(p)[0], 2), a, 120, 26, curl=.3) for p, a in (((380, 240), 100), ((440, 230), 95), ((405, 320), 130), ((575, 780), 50), ((612, 700), 40), ((545, 820), 150))]
    for p in ((530, 1268), (560, 48)): q = X(p)[0]; o.lathe([(26, -3), (26, 3)], (q[0], q[1], 0), (0, 1, 0)); 
@item('d-vine', 'd0045', 'decorations', 'Високо пано с лоза и цветя за ниша', 'Tall vine and flower panel for a niche', wall=1330, view=(0, 0))
def f(o): vinepanel(o)
@item('d-vine2', 'd0046', 'decorations', 'Пано с лоза за ниша, огледално', 'Vine panel for a niche, mirrored', wall=1330, view=(-14, 0), patina=('#8f8a84', 0.25))
def f(o):
    with o.tf(S(-1, 1, 1)): vinepanel(o)
@item('d-tiers', 'd0047', 'decorations', 'Етажерка за антре с волути и акант', 'Hall stand with scrolls and acanthus', view=(-14, 14), patina=('#a5884a', .3, .85))
def f(o):
    k = .74; X = px(500, 1320, k); D = 210
    def tray(x0, x1, y):
        a, b = X((x0, y), (x1, y))
        for z in (-D / 2, D / 2): o.bar((a[0], a[1], z), (b[0], a[1], z), 16, 9, n=(0, 1, 0))
        for x in (a[0], b[0]): o.bar((x, a[1], -D / 2), (x, a[1], D / 2), 16, 9, n=(0, 1, 0))
        with o.hor(a[1] - 2): o.rod(np.r_[P2(rect(b[0] - a[0] - 12, D - 12)) + A((a[0] + b[0]) / 2, 0)], 5)
    tray(500, 890, 318); tray(250, 870, 650); tray(140, 840, 1040)
    a, b = X((120, 1230), (830, 1230)); o.box((a[0], a[1] - 34, -D / 2 - 20), (b[0], a[1] - 28, D / 2 + 20))
    for z in (-D / 2 - 20, D / 2 + 20): o.bar((a[0], a[1], z), (b[0], a[1], z), 16, 14); o.box((a[0], a[1] - 34, z - 3), (b[0], a[1], z + 3))
    for x in (a[0], b[0]): o.box((x - 3, a[1] - 34, -D / 2 - 20), (x + 3, a[1], D / 2 + 20)); o.bar((x, a[1], -D / 2 - 20), (x, a[1], D / 2 + 20), 16, 14, n=(0, 1, 0))
    for x in (a[0], b[0]):
        for z in (-D / 2 - 14, D / 2 + 14): o.lathe([(10, 0), (20, 6), (22, 16), (14, 28), (12, 34)], (x, -2, z))
    with o.at(z=-D / 2 + 8):
        p = X((838, 1230), (838, 160)); o.rod(spl([(*p[0], 0), (p[0][0], 300, 0), (p[0][0], 600, 0), (*p[1], 0), (p[1][0] + 10, p[1][1] + 60, 0), (p[1][0] + 40, p[1][1] + 88, 0)]), 16, 14, e='-t')
        o.rod(spl(X((540, 292), (498, 215), (520, 120), (600, 66), (700, 74), (780, 140), (828, 260), (826, 380), (770, 480), (650, 576), (500, 622), (360, 600), (278, 510), (262, 420), (310, 352), (388, 360), (418, 410))), 15, 14, e='tt')
        o.rod(spl(X((500, 640), (400, 660), (280, 770), (205, 900), (190, 1000), (232, 1080), (330, 1126), (432, 1106), (512, 1030), (590, 940), (690, 890), (775, 916), (806, 966), (780, 1016), (722, 1006), (708, 960))), 14, 13, e='tt')
        o.rod(spl(X((420, 652), (560, 652), (636, 690), (660, 762), (616, 832), (540, 846), (486, 806))), 13, 12, e='-t'); o.rod(spl(X((516, 1030), (552, 1104), (616, 1122), (654, 1072), (606, 1040))), 12, 11, e='-t'); o.rod(spl(X((250, 1000), (262, 900), (360, 870), (450, 940), (512, 1026))), 12, 11, e='t-')
        for p in ((480, 612), (520, 1030), (834, 300), (836, 966)): o.band((*X(p)[0], 0), 14, 11, 12)
        o.rod(spl(X((640, 318), (690, 292), (712, 236), (690, 184), (630, 164), (580, 186), (572, 218))), 11, 10, e='tt')      # the leafy sprig that grows from the top tray
        for p, a, L in (((704, 206), 62, 84), ((711, 246), 8, 78), ((672, 304), 218, 88), ((425, 408), 235, 100), ((505, 740), 260, 0), ((490, 800), 40, 100), ((290, 1010), 70, 110), ((300, 1000), 200, 70), ((712, 965), 120, 60)):
            with o.mat('metal', '#1e3d3e'): acanth(o, X(p)[0], a, L * 1.1, L * .7, 6) if L else None

def torn(o, x0, y0, sx, sy, a, b, z, seed):
    """A hammered sheet in the corner (x0, y0) of a door, its long edge torn. a, b: how far it reaches along the two sides."""
    g = np.random.RandomState(seed); q = np.linspace(0, 1, 15); j = np.interp(np.linspace(0, 1, 60), q, g.uniform(-14, 14, 15))
    sheetgrid(o, lambda u, v: (x0 + sx * u * max(4, a * (1 - v ** 1.5) + j[int(v * 59)]), y0 + sy * v * b, z), o.k.lod(12, 4), o.k.lod(28, 10), 2.5, dent=2.4, seed=seed)
def shopgoods(o, H):
    """What stood on it in the photo: shoe boxes, bags and boots."""
    B, W_, R_ = '#8a4526', '#e6eadb', '#b3181c'
    with o.optional():
        for x, y, c, t in ((-170, 0, B, 2), (170, 0, B, -2), (-168, 116, B, -2), (172, 116, B, 3), (0, 232, B, 1)): shoebox(o, (x, H + 1 + y, -240), c, t)
        for x in (-330, 0, 330): [shoebox(o, (x, 1691 + i * 100, -290 + 16 * (x == 0)), W_, 2 * sin(i + x), h=99, w=300) for i in range(3 + (x == 0))]
        bag(o, (0, 1691, -70), 250, 210, 100, '#e9dfe2', 4, True)
        for x in (-330, 0, 330): [shoebox(o, (x, 1301 + i * 100, -290), W_, 2 * sin(i * 2 + x), h=99, w=300) for i in range(3)]
        bag(o, (-150, 1301, -60), 230, 220, 110, '#5d2c1c', 8, True); bag(o, (110, 1301, -70), 230, 230, 110, '#8a4320', -6, True)
        for x in (-170, 170): [shoebox(o, (x, 901 + i * 116, -200), R_, 1.5 * sin(i + x), R_) for i in range(3)]
        for x in (-170, 170): [shoebox(o, (x, 501 + i * 116, -200), B, 2 * sin(i + x)) for i in range(2)]; [shoebox(o, (x, 111 + i * 116, -200), B, 2 * sin(i + x)) for i in range(3)]
        for m in o.both():
            with o.at(320, 0, 0, ry=-39):
                for y, c in ((1530, '#4f3a26'), (1760, '#6d4a2c'), (1990, '#a8804c')): bag(o, (275, y, -95), 230, 190, 110, c, 6)
                boot(o, (280, 1040, -120), 330, '#4a2f22', 14); boot(o, (370, 1040, -110), 330, '#8a5426', 24)
def shopunit(o):
    """The wall of a shoe shop: a tall middle rack with hollowed shelves between two cabinets, and an S-shaped rack on each cabinet."""
    H = 2100
    for _ in o.both(): o.bar((320, 0, 0), (320, H + 150, 0), 24); o.ball((320, H + 166, 0), 18); o.bar((500, 0, -450), (500, H, -450), 20); o.bar((320, H, 0), (500, H, -450), 14, n=(0, 1, 0)); [o.lathe([(11, 0), (11, 3), (6, 8), (.1, 9)], (320, y - 14, 12), (0, 0, 1)) for y in (H, 1690, 1300, 900)]
    for y in (H, 1690, 1300, 900, 500, 110):
        c = np.array([(320 * (1 - 2 * t), 70 * sin(pi * t)) for t in np.linspace(0, 1, 15)])
        with o.hor(y): o.plate(np.r_[[(-500, 450), (500, 450)], c], 3); o.rod(np.c_[c, np.full(15, -9)], 16, 16)
    if o.rich:      # the crest: three rings of one interlaced bar between two long scrolls, on a rail with bosses
        with o.at(0, H + 8, 0):
            t = np.linspace(-1.5 * pi, 1.5 * pi, 121); x = t / (1.5 * pi) * 150
            for s in (1, -1): o.rod(np.c_[x + s * 34 * np.sin(2 * t), 78 + s * 58 * np.cos(t + pi / 2 * 0) * 1, s * 5 * np.sin(t)], 13)
            for s in (1, -1): o.rod(curl(spl([(s * 150, 78), (s * 196, 34), (s * 246, 30), (s * 288, 72)]), 26, 1.15, s), 12, e='-s'); o.rod(spl([(s * 150, 78), (s * 190, 116), (s * 236, 104), (s * 262, 78)]), 10, e='-t')
            for x_ in (-200, -100, 0, 100, 200): o.lathe([(12, 0), (11, 4), (5, 8), (.1, 9)], (x_, -14, 11), (0, 0, 1))
            for s in (1, -1): o.band((s * 150, 78, 0), 11, 11, 8)
        shopgoods(o, H)
    else:
        with o.at(0, H, 0): loops(o, 330, 140, 2, 11, 9); [o.rod(spl([(s * 314, 30), (s * 262, 14), (s * 210, 66)]), 10) for s in (1, -1)]
    for m in o.both():
        with o.at(320, 0, 0, ry=-39):      # the cabinet: its door looks towards the middle
            for x in (12, 438):
                for z in (-12, -438): o.bar((x, 0, z), (x, 880, z), 24)
            for y in (14, 868):
                for z in (-12, -438): o.bar((12, y, z), (438, y, z), 22)
                for x in (12, 438): o.bar((x, y, -12), (x, y, -438), 22)
            o.box((-8, 880, -458), (458, 890, 8))
            with o.at(225, 440, 6): frame(o, 404, 836, 34, 10); o.plate(rect(340, 772), 1.2, 'mesh', None, -3)
            torn(o, 60, 826, 1, -1, 250, 470, 6, 3); torn(o, 390, 54, -1, 1, 230, 400, 6, 4)
            for i in range(9):
                for x in (40, 410): o.lathe([(8, 0), (8, 2), (4, 6), (.1, 7)], (x, 50 + i * 97, 11), (0, 0, 1), seg=o.k.lod(10, 6))
            for y in (150, 730): o.lathe([(3, -44), (7, -36), (9, -30), (9, 30), (7, 36), (3, 44)], (18, y, 18))
            sheetgrid(o, lambda u, v: (449, 30 + 820 * v, -30 - 390 * u), o.k.lod(18, 3, 40), o.k.lod(38, 5, 84), 2, dent=7 if o.phone else 6, seed=5, ang=30 if o.phone else 65)
            for i in range(8):
                for z in (-20, -430): o.lathe([(8, 0), (8, 2), (4, 6), (.1, 7)], (450, 60 + i * 108, z), (1, 0, 0), seg=o.k.lod(10, 6))
        for z in (30, -230):      # the S-shaped rack that stands on it
            with o.at(320, 0, z): o.rod(curls(spl([(56, 2050), (92, 2096), (132, 2060), (140, 1960), (140, 1700), (140, 1420), (160, 1230), (240, 1080), (350, 1010), (420, 960)]), (34, 1.2, 1), (44, 1.2, -1)), 18, 12, e='s'); o.bar((400, 960, 0), (400, 1990, 0), 14)
        for y in (1990, 1760, 1530):
            with o.at(320 + 270, 0, -100): grate(o, 260, 260, y, 6, 14, 7)
        o.bar((320 + 140, 1300, 30), (320 + 140, 1300, -230), 12)
        with o.at(320 + 330, 0, -100): grate(o, 260, 260, 1040, 6, 14, 7)
@item('d-shop', 'd0036', 'decorations', 'Обзавеждане за магазин: стелаж с два шкафа', 'Shop fitting: a rack between two cabinets', view=(0, 8), opt='decor', tex=0.9, patina=('#8d8474', 0.4))
def f(o): shopunit(o)
@item('d-shop2', 'd0037', 'decorations', 'Магазинен стелаж с ковани шкафове, поглед отстрани', 'Shop rack with forged cabinets, seen from the side', view=(-34, 14), opt='decor', tex=0.9, patina=('#8d8474', 0.4))
def f(o): shopunit(o)
