"""Chairs, bar stools, benches. The seat faces the viewer (+z)."""
from .core import *
def side(o, x): return o.at(x, 0, 0, ry=-90)                       # drawing plane seen from the side: its x points forwards
def straps(o, W, D, y, nx, nz, sw=26, t=4):
    for i in range(nx): x = ((i + .5) / nx - .5) * W; o.bar((x, y + t / 2, -D / 2), (x, y + t / 2, D / 2), sw, t, n=(0, 1, 0))
    for i in range(nz): z = ((i + .5) / nz - .5) * D; o.bar((-W / 2, y - t / 2, z), (W / 2, y - t / 2, z), sw, t, n=(0, 1, 0))
def rim(o, W, D, y, w=18, d=None, r=0):
    with o.hor(y): o.rod(rect(W, D, r), w, d)

def dome(o, w, d, y, h, col, mat='gloss', **k):
    """A tight upholstered seat with a flat underside at y and a crowned top, h high in the middle."""
    k = {'puff': .6, 'soft': .35, **k}
    with o.hor(y): o.pad(w, d, 2 * h, mat, col, fn=lambda P: np.c_[P[:, :2], np.where(P[:, 2] < 0, P[:, 2] * .04, P[:, 2])], r=h * .9, **k)

@item('c-barsq', 'd1643', 'seating', 'Бар стол с тапицирана седалка', 'Bar stool with a padded seat', '6005', view=(-24, 12), tex=0.15)
def f(o):
    W, H = 400, 700; rim(o, W, W, H, 20)
    for _ in o.four(): o.bar((W / 2, 14, W / 2), (W / 2 + 0, H, W / 2), 20, rnd=True); o.lathe([(12, 0), (19, 3), (20, 10), (17, 15), (11, 18), (11, 24)], (W / 2, 0, W / 2)); o.ball((W / 2, H, W / 2), 10.6); o.lathe([(11, 0), (12.5, 2), (12.5, 8), (11, 10)], (W / 2, 184, W / 2))
    rim(o, W, W, 190, 17)
    for s in (1, -1): o.bar((-W / 2, H - 3, s * 70), (W / 2, H - 3, s * 70), 24, 4, n=(0, 1, 0))      # the straps that carry the seat
    for _ in o.four(): o.lathe([(6, 0), (6, 3), (3.5, 5)], (130, H - 5, 70), (0, -1, 0))
    dome(o, W + 14, W + 14, H + 8, 92, '#1f5a49', puff=.72)

@item('c-barback', 'd1649', 'seating', 'Въртящ се бар стол с облегалка', 'Swivel bar stool with a back', '8017', view=(24, 10), tex=0.3)
def f(o):
    dome(o, 420, 420, 694, 78, '#4a2c22', 'cloth', round_=True, puff=.55); o.lathe([(188, 0), (196, 3), (196, 20), (188, 24), (60, 24)], (0, 670, 0)); o.lathe([(70, 0), (70, 5), (48, 9), (48, 22)], (0, 648, 0)); o.lathe([(118, 0), (122, 3), (122, 9), (118, 12), (40, 12)], (0, 640, 0))
    for i in o.ring(8, 22): o.lathe([(7, 0), (7, 4), (4, 6.5)], (100, 640, 0), (0, -1, 0), seg=18)
    for i in o.ring(4, 45): o.rod(spl([(104, 646), (140, 440), (186, 220), (232, 8)]), 23); o.lathe([(15, 0), (18, 3), (18, 12), (14.5, 17), (13, 26)], (232, 0, 0))
    with o.hor(244): o.hoop(192, 15)
    with o.at(0, 720, -196, rx=-9):
        for s in (1, -1): o.rod(curl(spl([(s * 128, -46), (s * 166, -26), (s * 174, 16), (s * 160, 90), (s * 146, 190), (s * 158, 290), (s * 188, 362)]), 25, 1.15, -s, .4), 18, e='-k'); o.rod(spl([(s * 62, 64), (s * 54, 120), (s * 52, 190), (s * 58, 260), (s * 68, 320)]), 12)
        o.rod(spl([(-162, 62), (-80, 72), (0, 76), (80, 72), (162, 62)]), 13); o.rod(spl([(-170, 24), (-80, 38), (0, 43), (80, 38), (170, 24)]), 13); o.rod(spl([(-166, 332), (-80, 312), (0, 305), (80, 312), (166, 332)]), 13); o.rod(spl([(-180, 358), (-80, 335), (0, 327), (80, 335), (180, 358)]), 13)
    [o.rod(spl([(s * 128, 674, -189), (s * 118, 667, -150), (s * 96, 664, -70)]), 17) for s in (1, -1)]; [o.ball((s * 128, 674, -189), 9) for s in (1, -1)]

@item('c-bench', 'd1677', 'seating', 'Метална пейка с дъги в облегалката', 'Metal bench with arcs in the back', '6005', scene='yard', view=(-28, 16))
def f(o):
    W, D = 1250, 480; Y = 430
    for i in range(11): z = -D / 2 + 14 + i * (D - 28) / 10; o.bar((-W / 2, Y, z), (W / 2, Y, z), 26, 8, n=(0, 1, 0))
    for z in (D / 2, -D / 2): o.bar((-W / 2, Y - 14, z), (W / 2, Y - 14, z), 8, 36, n=(0, 1, 0)); o.bar((-W / 2 + 8, Y - 62, z), (W / 2 - 8, Y - 62, z), 8, 26, n=(0, 1, 0))      # two flat bars, one under the other
    for x in (0, W / 2 - 4, -W / 2 + 4): o.bar((x, Y - 10, -D / 2), (x, Y - 10, D / 2), 34, 8, n=(0, 1, 0))
    for x in (-W / 4, 0, W / 4):
        for z in (D / 2, -D / 2): o.bar((x, Y - 66, z), (x, Y - 20, z), 26, 7)
    with o.at(0, Y, -D / 2 - 6, rx=-11):
        o.bar((-W / 2, 440, 0), (W / 2, 440, 0), 40, 10); o.rod(spl([(-W / 2, 424), (-500, 350), (-360, 280), (-200, 232), (0, 212), (200, 232), (360, 280), (500, 350), (W / 2, 424)]), 30, 9); o.rod(spl([(-W / 2, 20), (-500, 88), (-360, 142), (-200, 184), (0, 200), (200, 184), (360, 142), (500, 88), (W / 2, 20)]), 30, 9); o.bar((0, 0, -7), (0, 440, -7), 34, 8)
        o.lathe([(12, 0), (12, 3), (9, 7), (4, 9)], (0, 206, 4), (0, 0, 1)); [o.lathe([(7, 0), (7, 2), (3.5, 5)], (s * (W / 2 - 40), 440, 5), (0, 0, 1)) for s in (1, -1)]; o.lathe([(7, 0), (7, 2), (3.5, 5)], (0, 440, 5), (0, 0, 1))
    for x in (W / 2, -W / 2):
        with side(o, x):
            o.rod(curl(spl([(-352, 24), (-300, 90), (-250, 260), (-246, 430), (-282, 660), (-326, 880), (-336, 926)]), 20, .95, 1, .6), 10, 46); o.rod(curl(spl([(-300, 92), (-336, 30)]), 20, .9, -1, .6), 10, 46)
            o.rod(curl(spl([(-322, 872), (-262, 770), (-150, 680), (20, 622), (196, 600)]), 72, 1.35, -1, .42), 8, 46); o.rod(curl(spl([(246, 436), (240, 300), (262, 170), (318, 40)]), 20, .95, 1, .6), 10, 46)
            o.rod(spl([(292, 92), (200, 190), (90, 262), (0, 284), (-90, 262), (-200, 190), (-300, 92)]), 8, 34); o.bar((-262, 190), (256, 190), 30, 8, n=(0, 1, 0)); o.lathe([(7, -20), (7, 20)], (0, 276, 0), (0, 0, 1)); o.bar((0, 284, 0), (0, Y - 14, 0), 8, 30)
            for p in ((246, 418), (-246, 418), (252, 190), (-258, 190)): o.lathe([(7, 0), (7, 2), (3.5, 5)], (p[0], p[1], 23 if x < 0 else -23), (0, 0, 1 if x < 0 else -1))

@item('c-woodbench', 'd1675', 'seating', 'Пейка с дървени летви и ковани страници', 'Bench with wooden slats and forged sides', '8017', scene='yard', view=(-30, 14))
def f(o):
    W = 1600; Y = 440
    for x in (-W / 2 + 50, 0, W / 2 - 50):
        with side(o, x):
            o.rod(curl(spl([(-226, 0), (-226, 250), (-214, 430), (-250, 620), (-308, 830)]), 26, 1.05, 1), 10, 44, e='-s'); o.rod(spl([(-214, 424), (0, 420), (180, 430), (252, 420)]), 10, 44); o.rod(curl(spl([(250, 424), (252, 320), (210, 190), (214, 70), (244, 14)]), 24, 1.05, 1), 10, 44, e='-s')
            o.rod(curls(spl([(200, 300), (90, 360), (-60, 350), (-190, 250)]), (30, 1.1, 1), None), 9, 36, e='s-')
            if x: o.rod(curl(spl([(-246, 610), (-120, 660), (60, 676), (200, 650), (262, 570)]), 44, .8, -1), 9, 44, e='-s'); o.rod(spl([(252, 424), (276, 500), (262, 590)]), 9, 40)
    [o.bar((-W / 2 + 50, 150, z), (W / 2 - 50, 150, z), 10, 36) for z in (212,)]
    c = '#c07a35'
    for i in range(6):
        z = -190 + i * 84; q = np.array(lin(c)) * (1 + .1 * sin(i * 2.2)); o.box((-W / 2, Y - 8, z - 36), (W / 2, Y + 18, z + 36), 'wood', q, 4)
    with o.at(0, Y, -222, rx=-13):
        for i in range(6): q = np.array(lin(c)) * (1 + .1 * sin(i * 1.7 + 1)); o.box((-W / 2, 50 + i * 66, 4), (W / 2, 104 + i * 66, 28), 'wood', q, 4)
        for x in (-W / 2 + 50, 0, W / 2 - 50):
            for i in range(6): o.lathe([(9, 0), (8, 3), (.1, 5)], (x, 77 + i * 66, 28), (0, 0, 1), seg=o.k.lod(12, 6))
    for x in (-W / 2 + 50, 0, W / 2 - 50): [o.lathe([(9, 0), (8, 3), (.1, 5)], (x, Y + 18, -190 + i * 84), seg=o.k.lod(12, 6)) for i in range(6)]

@item('c-diamond', 'd1703', 'seating', 'Стол с подлакътници и ромбове', 'Armchair with diamonds in the back', view=(-14, 10), opt='cushions')
def f(o):
    W, D, Y = 470, 440, 440; rim(o, W, D, Y, 16); straps(o, W - 14, D - 14, Y + 4, 6, 6, 32, 3)
    for s in (1, -1):
        with side(o, s * W / 2):
            o.rod(spl([(-300, 0), (-262, 200), (-D / 2, Y), (-246, 700), (-300, 1010)]), 18); o.lathe([(16, 0), (16, 8), (10, 12)], (-300, 0, 0)); o.ball((-303, 1024, 0), 13); o.rod(spl([(D / 2, Y), (D / 2 + 22, 240), (D / 2 + 6, 0)]), 18); o.lathe([(16, 0), (16, 8), (10, 12)], (D / 2 + 6, 0, 0))
        with side(o, s * (W / 2 + 14)): o.rod(curl(spl([(-270, 800), (-206, 690), (-60, 640), (110, 640), (208, 632)]), 52, 1.3, -1), 15, 13, e='-t'); o.rod(spl([(D / 2, Y), (D / 2 + 8, 520), (226, 590)]), 14)
    with o.at(0, Y, -D / 2, rx=-9):
        for y in (430, 350, 0): o.bar((-W / 2, y, 0), (W / 2, y, 0), 14)
        o.rod(spl([(-W / 2, 510), (-150, 524), (0, 566), (150, 524), (W / 2, 510)]), 15)
        for x in (-100, 0, 100): o.rod([(x, 354), (x + 34, 390), (x, 426), (x - 34, 390), (x, 354)], 11, 11, corner=20); o.bar((x, 0, 0), (x, 350, 0), 12)
    with o.optional(): o.seat(W - 10, D - 10, Y + 6, 50, col='#d9cdb4')

@item('c-scroll', 'd1713', 'seating', 'Кресло с волути и кожена седалка', 'Armchair with scrolls and a leather seat', view=(26, 10), tex=0.3)
def f(o):
    W, D, Y = 500, 470, 400; rim(o, W, D, Y, 16); [o.bar((-W / 2, Y + 2, z), (W / 2, Y + 2, z), 28, 4, n=(0, 1, 0)) for z in (-90, 90)]
    with o.hor(Y + 56): o.pad(W + 18, D + 18, 104, 'gloss', '#17171a', puff=.3, soft=.5)
    for s in (1, -1):
        g = lambda P, f_: np.c_[P, -s * np.interp(np.linspace(0, 1, len(P)), [0, .3, 1], f_)]
        with side(o, s * W / 2):
            o.rod(curl(spl([(-250, 700), (-D / 2, Y), (-252, 180), (-300, 26)]), 16, 1, 1 * -1, .5), 17, e='-k'); o.rod(curl(spl([(-250, 690), (-276, 860), (-312, 1006)]), 15, 1.1, 1, .45), 17, e='-k')
            o.rod(curl(spl([(D / 2 - 6, Y), (D / 2 + 30, 350), (D / 2 + 36, 262), (D / 2 - 6, 130), (D / 2 - 14, 74), (D / 2 + 10, 22)]), 18, 1.05, 1, .45), 18, e='-k')
            o.rod(g(curl(spl([(-250, 712), (-170, 690), (-60, 676), (80, 676), (196, 668)]), 50, 1.45, -1, .24), [0, 26, 40]), 14, e='-k')
            o.rod(g(spl([(214, Y + 4), (222, 470), (240, 560), (232, 630), (190, 668)]), [0, 30, 40]), 14)
    for z, b in ((-262, -1), (D / 2 - 2, 1)): o.rod(spl([(-W / 2, 170 if b < 0 else 140, z), (-W / 4, 222, z - b * 70), (0, 238, z - b * 96), (W / 4, 222, z - b * 70), (W / 2, 170 if b < 0 else 140, z)]), 12)      # bowed stretchers between the legs
    with o.at(0, Y, -D / 2 + 12, rx=-9):
        for y in (604, 462): o.bar((-W / 2, y, 0), (W / 2, y, 0), 15)
        P = [((x - 577) * .615, 597 - (y - (x - 385) * .04 - 238) * .735) for x, y in ((268, 326), (290, 336), (303, 368), (282, 399), (246, 401), (207, 367), (195, 320), (220, 262), (280, 237), (338, 264), (385, 335), (430, 391), (485, 413), (541, 387), (573, 327), (555, 273), (500, 249), (462, 270), (457, 310), (480, 334), (491, 321))]
        for _ in o.both(): o.rod(spl(P), 11, e='k')      # an S lying on its side in each half

@item('c-lattice', 'd1739', 'seating', 'Стол с кръстосани дъги и решетка', 'Chair on crossed arcs with a lattice back', '8017', view=(24, 12), tex=0.3)
def f(o):
    W, D, Y = 440, 430, 440; rim(o, W, D, Y, 14, 14); o.seat(W + 4, D + 4, Y + 6, 60, col='#efe6cd', puff=.3)
    for z in (D / 2, -D / 2):
        with o.at(z=z):
            o.rod(spl([(-W / 2, Y), (-190, 330), (-100, 246), (0, 220), (100, 246), (190, 330), (W / 2, Y)]), 15); o.rod(spl([(-W / 2 - 4, 0), (-190, 110), (-100, 190), (0, 214), (100, 190), (190, 110), (W / 2 + 4, 0)]), 15); o.lathe([(16, -10), (20, -6), (20, 6), (16, 10)], (0, 217, 0), (0, 0, 1)); [o.foot(s * (W / 2 + 4), 0, 12, 10) for s in (1, -1)]
    o.bar((0, 217, -D / 2), (0, 217, D / 2), 13, rnd=True)
    with o.at(0, Y, -D / 2, rx=-8):
        for s in (1, -1): o.bar((s * W / 2, 0, 0), (s * W / 2, 590, 0), 17, rnd=True); o.ball((s * W / 2, 602, 0), 15)
        for y in (560, 380): o.bar((-W / 2, y, 0), (W / 2, y, 0), 13)
        w, h = W - 90, 180; [o.bar((s * w / 2, 380, 0), (s * w / 2, 560, 0), 12) for s in (1, -1)]; st = w / 6
        for d in (1, -1):
            for i in range(-4, 7):
                xa = -w / 2 + i * st; lo, hi = max(0, -w / 2 - xa), min(h, w / 2 - xa)
                if hi - lo > 8: o.bar((d * (xa + lo), 380 + lo, d * 2), (d * (xa + hi), 380 + hi, d * 2), 14, 4)

def round_legs(o, r0, r1, Y, w=18, a0=45):
    for i in o.ring(4, a0): o.rod(spl([(r0, Y), (r0 + 4, Y * .6), ((r0 + r1) / 2 + 4, Y * .25), (r1, 8)]), w); o.lathe([(12, 0), (17, 3), (17, 14), (11, 18)], (r1, 0, 0))
@item('c-fan', 'd1753', 'seating', 'Бистро стол с ветрило', 'Bistro chair with a fan back', view=(20, 12), color='9005', tex=0.2)
def f(o):
    Y, r = 455, 205
    with o.hor(Y - 8): o.hoop(r, 22)
    with o.hor(Y - 1): o.hoop(r - 15, 9, 5)
    with o.hor(Y - 78): o.hoop(r - 12, 13)
    q = np.linspace(-r + 10, r - 10, o.k.lod(34, 16, 46))
    for v in q:
        h = math.sqrt(max(0, (r - 12) ** 2 - v * v))
        if h > 12: o.k.bar([(A(v, Y - 3, -h), A(v, Y - 3, h), False)], 6.2, 2, n=(0, 1, 0)); o.k.bar([(A(-h, Y - .6, v), A(h, Y - .6, v), False)], 6.2, 2, n=(0, 1, 0))
    for i in o.ring(4, 45): o.rod(spl([(r - 10, Y - 12), (r - 4, Y * .6), (r + 8, Y * .25), (232, 20)]), 21); o.lathe([(13, 0), (19, 3), (20, 9), (17, 15), (12, 20), (12, 26)], (232, 0, 0)); o.lathe([(12, 0), (13.5, 2), (13.5, 10), (12, 12)], (r - 7, Y - 84, 0))
    with o.at(0, Y, -150, rx=-8):
        o.rod(spl([(-150, -40), (-164, 60), (-184, 190), (-198, 300), (-184, 400), (-118, 482), (0, 512), (118, 482), (184, 400), (198, 300), (184, 190), (164, 60), (150, -40)]), 21)
        for s in (1, -1):      # three bars to each side, tied into one stem
            for x, P in ((16, [(20, 190), (70, 262), (196, 292)]), (10, [(12, 230), (62, 330), (190, 366)]), (4, [(5, 270), (40, 390), (128, 474)])): o.rod(spl([(s * x, -46, 2 if x == 10 else 0), (s * x, 90, 2 if x == 10 else 0), *[(s * a, b, 0) for a, b in P]]), 10.5)
        o.band((0, 14, 0), 24, 9, 8)

@item('c-heart', 'd1755', 'seating', 'Стол с кръгла облегалка и сърце', 'Chair with a round back and a heart', view=(16, 12))
def f(o):
    Y, r = 455, 210
    with o.hor(Y): o.hoop(r, 8, 34)
    for i in range(4):
        v = -r + 2 * r * (i + 1) / 5; h = math.sqrt((r - 3) ** 2 - v * v)
        with o.at(ry=45):
            for a in (0, 1):      # woven straps, riveted to the ring
                t = np.linspace(-1, 1, 41); z = Y + 6 + 2.4 * np.cos((t * h + r) / (2 * r) * 5 * pi) * (1 if (i + a) % 2 else -1); P = np.c_[np.full(41, v), z, t * h] if a else np.c_[t * h, z, np.full(41, v)]; o.rod(P, 30, 3, n=(0, 1, 0), corner=90)
                for s in (1, -1): d = A(v, 0, s * h) if a else A(s * h, 0, v); o.lathe([(5, 0), (5, 2), (2.5, 4)], d / np.linalg.norm(d) * (r + 4) + A(0, Y + 2, 0), d, seg=16)
    for i in o.ring(4, 45):
        o.rod(spl([(r - 2, Y - 14), (r + 30, 300), (r + 46, 150), (r + 52, 6)]), 14); o.band((r + 47, 142, 0), 13, 17, 13); o.lathe([(7, 0), (9, 2), (9, 8), (7, 10)], (r + 52, 0, 0))
    for i in range(4):      # an arch between every two legs, tied to them
        t = np.linspace(-1, 1, 33); a = np.radians(90 * i + 45 * t); R_ = r + 2 + 42 * np.abs(t) ** 2.2; o.rod(np.c_[np.cos(a) * R_, Y - 24 - (Y - 168) * np.abs(t) ** 2.4, np.sin(a) * R_], 11)
    with o.at(0, Y + 6, -178, rx=-8):
        P = spl([(-112, 0), (-140, 90), (-190, 230), (-204, 330), (-164, 440), (-80, 500), (0, 516), (80, 500), (164, 440), (204, 330), (190, 230), (140, 90), (112, 0)]); o.rod(P, 17)
        for s in (1, -1):
            H = lambda *p: [(s * (x - 1342) * 1.06, (600 - y) * 1.01) for x, y in p]      # read off the photo: the heart rolls in at the top, two more rolls at the foot
            o.rod(spl(H((1346, 532), (1385, 390), (1430, 240), (1443, 170), (1425, 122), (1390, 111), (1361, 129), (1348, 165), (1360, 195), (1385, 201), (1407, 182), (1403, 158), (1386, 154))), 12, e='-k'); o.rod(spl(H((1346, 538), (1351, 575), (1380, 602), (1411, 590), (1418, 561), (1401, 537), (1376, 545), (1379, 562))), 11, e='-k')
        o.band((0, 441, 0), 11, 9, 9); o.band((0, 62, 0), 12, 10, 9); o.bar((-116, 8, 0), (116, 8, 0), 13)

@item('c-stool', 'd1770', 'seating', 'Табуретка с волути', 'Scrolled stool', view=(0, 20), color='7016', opt='cushions', tex=.25, patina=('#b9a56f', .4, .8))
def f(o):
    D = 360; y = 372; W = 510
    for z in (D / 2, -D / 2):
        with o.at(z=z):
            for s in (1, -1): o.rod(curl(spl([(0, 184), (s * 104, 189), (s * 182, 221), (s * 234, 283), (s * 255, 356), (s * 274, 446), (s * 304, 508), (s * 340, 526)]), 46, 1.5, -s, .27), 20, e='-k')
            o.rod(spl([(-276, 10), (-234, 92), (-166, 142), (-83, 164), (0, 168), (83, 164), (166, 142), (234, 92), (276, 10)]), 20); [o.lathe([(12, 0), (20, 3), (21, 8), (15, 13), (11, 20)], (s * 276, 0, 0)) for s in (1, -1)]
            with o.mat('metal', '#c9a24a'): o.lathe([(7, -9), (10, -7), (10, 7), (7, 9)], (0, 176, 9 if z > 0 else -9), (0, 1, 0)); o.hoop(21, 7, at=(0, 176, 0), ry=24)
            o.bar((0, 190, 0), (0, y - 6, 0), 11, rnd=True); o.lathe([(9, 0), (9, 5), (6, 9)], (0, y - 20, 0)); o.bar((-W / 2, y - 2, 0), (W / 2, y - 2, 0), 18, rnd=True)
    for i in range(9): z = -D / 2 + 36 + i * (D - 72) / 8; o.bar((-W / 2 + 4, y, z), (W / 2 - 4, y, z), 13, 11)
    [o.bar((x, y - 8, -D / 2), (x, y - 8, D / 2), 16, 10, n=(0, 1, 0)) for x in (-W / 2, 0, W / 2)]
    for s in (1, -1): o.bar((s * 338, 478, -D / 2), (s * 338, 478, D / 2), 9, rnd=True); [o.ball((s * 338, 478, z), 10) for z in (D / 2, -D / 2)]
    with o.optional(): o.seat(W - 10, D - 10, y + 8, 60, col='#e6d8b8')
