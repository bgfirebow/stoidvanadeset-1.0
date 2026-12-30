"""Fireplace screens, log holders and tools."""
from .core import *
def net(o, P, z=0): o.plate(P, 1.2, 'mesh', None, z)
def panel(o, w, h, bw=18, bd=14):                                    # one leaf of a screen: from x = 0 to w, standing on y = 0
    with o.at(w / 2, h / 2): frame(o, w, h, bw, bd); net(o, rect(w - bw, h - bw), -3)
def wings(o, W, a=38):
    """The two folding side leaves: draws in x from 0 (hinge) outwards."""
    for _ in o.both():
        with o.at(W / 2 + 7, 0, 0, ry=-a): yield _

@item('f-heart', 'd1404', 'fireplace', 'Параван за камина с преплетени волути', 'Fireplace screen with interlaced scrolls', view=(0, 6), tex=0.2)
def f(o):
    k = 2.3; W, H = 725, 680; X = px(248, 316, k)
    with o.at(-W / 2): panel(o, W, H, 22, 18)
    for s, z in ((1, 6), (-1, 13)):
        with o.tf(S(s, 1, 1)), o.at(z=z):
            o.rod(curls(spl(X((172, 100), (150, 133), (112, 122), (97, 85), (120, 45), (180, 29), (250, 40), (310, 85), (338, 150), (335, 215), (312, 262))), (26 * k, 1.2, 1), (17 * k, 1.1, -1)), 9, e='t')
            o.rod(curl(spl(X((248, 270), (262, 300), (302, 312), (345, 280), (371, 200), (360, 130), (314, 72), (250, 34))), .1, .01, 1), 9); o.rod(curl(spl(X((248, 270), (258, 248), (282, 236))), 17 * k, 1.15, -1), 8, e='-t')
    o.band((0, X((0, 270))[0][1], 9), 14, 10, 12)
    for _ in wings(o, W):
        w = 290; panel(o, w, H, 22, 18)
        with o.at(z=8): 
            o.rod(curls(spl([(120, 590), (180, 560), (150, 420), (110, 330), (110, 200), (180, 100)]), (50, 1.2, 1), None), 9, e='t-')
            o.rod(curls(spl([(60, 40), (180, 110), (236, 220), (190, 330), (110, 430), (60, 560), (110, 646), (190, 610)]), None, (54, 1.2, -1)), 9, e='-t'); o.rod(curl(spl([(60, 40), (70, 150), (110, 214), (160, 200)]), 40, 1.1, -1), 8, e='-t'); [o.rod(curl(spl([(176, 350), (206, 372 + d * .4), (222, 392 + d)]), 26, 1.1, 1 if d > 0 else -1), 8, e='-t') for d in (24, -60)]

@item('f-crown', 'd1405', 'fireplace', 'Параван за камина с кована корона', 'Fireplace screen with a scrolled crest', view=(0, 6), tex=0.2)
def f(o):
    W, H = 700, 590
    with o.at(-W / 2): panel(o, W, H, 10, 12)
    with o.at(0, H + 90, 0): o.traced('f-crest', 10, skip=(12, 15, 16))
    for s in (1, -1):
        for d in (0, 22): o.bar((s * (W / 2 + 4 + d * .7), 0, d * .5), (s * (W / 2 + 4 + d * .7), H + 130, d * .5), 14, rnd=True); o.ball((s * (W / 2 + 4 + d * .7), H + 138, d * .5), 10)
    for _ in wings(o, W + 34, 48):
        w = 260; panel(o, w, H, 10, 12); o.bar((w, 0, 0), (w, H + 150, 0), 13, rnd=True); o.ball((w, H + 160, 0), 11)
        o.rod(curls(spl([(60, H + 70), (110, H + 116), (170, H + 96), (206, H + 40), (236, H + 20)]), (30, 1.2, 1), None), 9, e='t-'); o.rod(curls(spl([(14, H + 120), (60, H + 118), (110, H + 60), (150, H + 18)]), (18, 1, 1), (32, 1.15, 1)), 9, e='tt'); o.rod(curl(spl([(196, H + 60), (232, H + 104), (w - 8, H + 130)]), 16, 1, 1), 8, e='-t')

@item('f-vines', 'd1406', 'fireplace', 'Параван за камина с кълнове', 'Arched fireplace screen with sprouting scrolls', view=(0, 6), tex=0.2)
def f(o):
    W, H = 715, 640; T_ = spl([(-W / 2, H), (-W / 4, H + 62), (0, H + 84), (W / 4, H + 62), (W / 2, H)]); P = np.r_[[(-W / 2, 0), (W / 2, 0)], T_[::-1], [(-W / 2, 0)]]
    o.rod(P, 16, 16, corner=30); net(o, P, -3)
    with o.at(0, 358, 7): o.traced('f-vines', 10, skip=[i for i, q in enumerate(json.load(open(HERE + '/traces/f-vines.json'))['strokes']) if np.ptp(P2(q['p'])[:, 0]) > 500])
    for _ in wings(o, W, 40):
        w = 270; T2 = spl([(0, H), (w * .5, H + 22), (w, H + 6)]); P = np.r_[[(0, 0), (w, 0)], T2[::-1], [(0, 0)]]; o.rod(P, 16, 16, corner=30); net(o, P, -3)
        with o.at(z=7):
            o.rod(curls(spl([(92, 78), (170, 40), (236, 110), (222, 250), (130, 380), (52, 500), (60, 596), (130, 616)]), (62, 1.25, 1), (50, 1.25, -1)), 10, e='t')
            for x, y, d in ((206, 280, 1), (180, 316, -1), (86, 446, 1), (72, 470, -1)): o.rod(spl([(x, y), (x + d * 34, y + 20), (x + d * 56, y + 58 if d > 0 else y + 8)]), 7, e='-t')

@item('f-arches', 'd1343', 'fireplace', 'Поставка за дърва с две арки', 'Log holder with two arches', view=(-34, 16), opt='logs')
def f(o):
    W, H, D = 340, 620, 520
    for z in (D / 2, -D / 2):
        with o.at(z=z): o.rod(np.r_[[(-W / 2, 0)], arc(0, H - W / 2, W / 2, 180, 0, 20), [(W / 2, 0)]], 12, 34); o.bar((-W / 2, 100, 0), (W / 2, 100, 0), 30, 10); [o.box((s * W / 2 - 9, -4, -20), (s * W / 2 + 9, 26, 20), 'gloss', '#1a1a1a') for s in (1, -1)]
    for x in (-W / 2 + 12, -56, 56, W / 2 - 12): o.bar((x, 112, -D / 2), (x, 112, D / 2), 28, 10, n=(0, 1, 0))
    logs(o, [(-108, 176, 58), (10, 170, 54), (118, 172, 52), (-52, 268, 50), (56, 264, 56), (4, 358, 46)], 640)

@item('f-cradle', 'd1344', 'fireplace', 'Поставка за дърва „Люлка“', 'Cradle log holder', view=(38, 20), opt='logs', tex=0.8)
def f(o):
    for z in (130, -130):
        with o.at(z=z):
            P = spl([(-300, 400), (-262, 320), (-222, 190), (-140, 112), (0, 92), (140, 112), (222, 190), (262, 320), (300, 400)]); o.rod(curls(P, (26, 1.1, 1), (26, 1.1, -1)), 9, 42, e='s')
            for s in (1, -1): o.rod([(s * 150, 116), (s * 178, 6), (s * 206, 6)], 9, 42, corner=14); o.box((s * 160 if s > 0 else -212, 0, -23), (212 if s > 0 else -160, 8, 23))
    for x in (-120, 120): o.bar((x, 100, -150), (x, 100, 150), 34, 8, n=(0, 1, 0))
    logs(o, [(-120, 178, 60), (4, 160, 64), (128, 180, 58), (-60, 288, 56), (62, 282, 60), (190, 280, 48), (0, 392, 52)], 560)

@item('f-cross', 'd1349', 'fireplace', 'Поставка за дърва с кръстосани крака', 'Crossed-leg log holder', view=(14, 14), opt='logs', tex=0.1)
def f(o):
    for z in (150, -150):
        with o.at(z=z):
            for s in (1, -1): 
                with o.at(z=s * 8): o.rod([(s * 290, 610), (s * 300, 400), (s * 262, 290), (0, 140), (-s * 250, 12), (-s * 300, 12)], 20, 20, rnd=True, corner=40); o.lathe([(12, -14), (13, 0), (12, 14)], (-s * 300, 12, 0), (1, 0, 0), mat='gloss', col='#1a1a1a')
    for x, y in ((290, 610), (-290, 610), (268, 300), (-268, 300), (0, 152)): o.bar((x, y, -160), (x, y, 160), 16, rnd=True)
    logs(o, [(0, 228, 62), (-118, 290, 58), (118, 290, 58), (0, 356, 60), (-200, 392, 54), (200, 394, 54), (-104, 414, 56), (108, 418, 54), (0, 484, 58)], 420)

@item('f-ring', 'd1339', 'fireplace', 'Кръгла поставка за дърва с меден лист', 'Round log holder with a copper sheet', view=(-28, 14), opt='logs', tex=0.8)
def f(o):
    R_ = 300; y = 380; P = arc(0, y, R_, 0, 360, 60)
    o.rod(P, 20); q = arc(0, y, R_ + 2, 60, 120, 15)
    for i, (a, b) in enumerate(zip(q[:-1], q[1:])): o.ball(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0), 15, 12)
    for z in (-190, -125, -62, 62, 125, 190):
        with o.at(z=z):
            o.rod(arc(0, y, R_, 162, 378, 34), 14)
            for s in (1, -1):
                p = (-R_ * .951 * s, y + R_ * .309); 
                with o.at(*p): o.rod(curl(spl([(0, 0), (s * 8, 30), (s * 22, 52)]), 20, 1.05, -s), 11, e='-t'); o.rod(curl(spl([(0, 0), (-s * 8, 26), (-s * 26, 40)]), 15, 1, s), 9, e='-t'); o.leafat((0, 0, 0), 90, 78, 34, lobes=3, curl=.5)
    a0, a1 = rad(205), rad(335); sheetgrid(o, lambda u, v: (cos(a0 + (a1 - a0) * u) * (R_ - 11), y + sin(a0 + (a1 - a0) * u) * (R_ - 11), -205 + 410 * v), o.k.lod(36, 16), 2, 2, 'metal', '#b4552e')
    for t in (228, 312): c = (cos(rad(t)) * R_, y + sin(rad(t)) * R_); o.bar((*c, -196), (*c, 196), 14, rnd=True)
    for z in (150, -150):
        with o.at(z=z): [o.rod(curl(spl([(s * 60, 92), (s * 130, 60), (s * 200, 24)]), 26, 1.1, s), 18, 12, e='-t') for s in (1, -1)]
    logs(o, [(-96, 176, 62), (40, 160, 66), (156, 210, 50), (-30, 288, 58), (92, 290, 54)], 400)

@item('f-tools', 'd1360', 'fireplace', 'Комплект прибори за камина на стойка', 'Set of fireplace tools on a stand', view=(14, 8))
def f(o):
    W, H = 380, 900
    for s in (1, -1):
        x = s * W / 2; o.bar((x, 170, 0), (x, H, 0), 17, rnd=True); o.lathe([(8, 0), (14, 4), (14, 12), (8, 16)], (x, H - 34, 0)); o.ball((x, H + 12, 0), 14); o.ball((x, 170, 0), 14)
        with o.at(x, 0, 0, ry=90): [o.rod(spl([(0, 176), (t * 40, 150), (t * 70, 84), (t * 96, 8)]), 14, e='-f') for t in (1, -1)]
    o.bar((-W / 2, 170, 0), (W / 2, 170, 0), 16, rnd=True); o.bar((-W / 2, H - 40, 0), (W / 2, H - 40, 0), 15, rnd=True); top_ = H - 30
    def tool(x, y1):
        with o.at(x, 0, 16): o.rod(np.r_[arc(0, top_ - 8, 18, 200, 0, 9), spl([(18, top_ - 24), (4, top_ - 60), (0, top_ - 100), (0, y1)])], 9, e='t-'); o.lathe([(5, -14), (11, -8), (6, 0), (11, 8), (5, 14)], (0, top_ - 128, 0)); o.lathe([(5, -8), (10, 0), (5, 8)], (0, top_ - 158, 0))
    for x, y1 in ((-20, 400), (80, 300), (130, 380)): tool(x, y1)
    with o.at(-20, 0, 16): o.lathe([(7, 0), (11, 10), (11, 60)], (0, 372, 0)); sheetgrid(o, lambda u, v: ((u - .5) * 118 * (1 if v < .8 else 1 - (v - .8) * 1.4), 214 + 176 * v, 26 * (2 * u - 1) ** 2 - 4), o.k.lod(14, 6), o.k.lod(12, 5), 3)
    with o.at(130, 0, 16): o.lathe([(10, 390), (16, 380), (24, 356), (28, 330), (28, 306), (22, 300)][::-1]); o.lathe([(20, 206), (34, 200), (30, 300), (.1, 300)], mat='cloth', col='#4a3a2a')
    with o.at(80, 0, 16): o.rod(spl([(0, 320), (0, 236), (0, 208)]), 11, e='-t'); o.rod(spl([(0, 296), (-26, 284), (-34, 252), (-28, 226)]), 9, e='-t')
    with o.at(-110, 0, 16):
        for s in (1, -1): o.rod(spl([(s * 6, top_ - 60), (s * 10, 620), (s * 22, 440), (s * 6, 396), (s * 44, 330), (s * 36, 262), (s * 6, 236)]), 9, e='-f')
        o.rod(np.r_[arc(0, top_ - 8, 18, 200, 0, 9), spl([(18, top_ - 24), (4, top_ - 60)])], 9, e='t-'); o.ball((0, top_ - 62, 0), 13)

@item('f-grate', 'd1332', 'fireplace', 'Скара за камина от дебели прътове', 'Heavy bar fireplace grate', view=(-26, 24), opt='logs', tex=0.9)
def f(o):
    W = 640
    for z in (130, -110): None
    for z in (130, -110):
        with o.at(z=z): o.rod(np.r_[spl([(-W / 2 - 56, 0), (-W / 2 - 44, 80), (-W / 2 + 10, 124), (-W / 2 + 60, 128)]), spl([(W / 2 - 60, 128), (W / 2 - 10, 124), (W / 2 + 44, 80), (W / 2 + 56, 0)])], 27, 27)
    for i in range(7):
        with o.at(-W / 2 + 10 + i * (W - 20) / 6, 0, 0, ry=-90): o.rod(spl([(212, 236), (176, 176), (130, 154), (0, 150), (-110, 154), (-176, 200), (-206, 300)]), 27, 27)
    logs(o, [(-100, 222, 56), (18, 226, 58), (120, 224, 48), (-44, 326, 54), (68, 326, 50)], 560, along='x')

@item('f-dogs', 'd1324', 'fireplace', 'Чифт пирустии с усукани колони', 'Pair of andirons with twisted columns', view=(-20, 18), tex=0.35)
def f(o):
    for x in (-150, 150):
        with o.at(x, 0, 0):
            o.rod(np.r_[[(-76, 0)], arc(-46, 88, 30, 180, 90, 7), arc(46, 88, 30, 90, 0, 7), [(76, 0)]], 26, 30); twistbar(o, (0, 128, 0), (0, 262, 0), 42, .25); twistbar(o, (0, 308, 0), (0, 460, 0), 42, .25)
            o.lathe([(21, -30), (24, -22), (20, -17), (23, -13), (23, -9), (19, -6), (23, -3), (23, 3), (19, 6), (23, 9), (23, 13), (20, 17), (24, 22), (21, 30)], (0, 285, 0), ang=60); o.rod(oval(24, n=20), 5) if False else None
            o.k.loft([A((-21, y_, -21), (21, y_, -21), (21, y_, 21), (-21, y_, 21)) * A(s, 1, s) for y_, s in ((458, 1), (478, .86), (500, 1.3), (508, 1.34), (512, 1.1))], ang=20)
            o.k.curve(A(*[(0, 112, -10), (0, 112, -470), (0, 0, -470)]), 26, 26, n=(1, 0, 0), corner=34); o._log([(0, 112, -10), (0, 112, -470), (0, 0, -470)], 26, 26, False)
