"""French-window railings and window guards (Френски прозорци), and ready-made railing panels (Междинни / готов елемент).
The wall is behind the piece (z = 0); z points out of the wall towards the viewer."""
from .core import *

def bent(P, zf):
    """2D points (x, y) -> 3D, standing off the wall by zf(y)."""
    P = P2(P); return np.c_[P, [zf(y) for y in P[:, 1]]]
def bracket(o, x, y, z0, w=40, t=8, n=(0, 1, 0)):
    """A flat bar from the wall to the piece with a fixing plate and two bolts on the wall."""
    o.bar((x, y, 0), (x, y, z0), w, t, n=n); o.box((x - w * .7, y - w * .9, -2), (x + w * .7, y + w * .9, 5))
    if o.rich:
        for d in (-1, 1): o.lathe([(7, 0), (7, 3), (5, 5)], (x, y + d * w * .55, 5), (0, 0, 1), seg=o.k.lod(8, 6))

@item('fr-belly', 'd1298', 'railings', 'Френски балкон с издут корем и S-волути', 'French balcony with a bowed belly and S-scrolls', '9005', scene='yard', wall=700, view=(-26, 10), tex=0.35)
def f(o):
    W, H, z0, B = 1900, 1000, 70, 210; n = 21; sp = (W - 140) / (n - 1)
    def zb(y):
        t = (y - 40) / 600
        return z0 + (B * math.sin(pi * max(0, min(1, t)) ** .75) if 0 < t < 1 else 0)
    o.bar((-W / 2, H, z0), (W / 2, H, z0), 44, 10, n=(0, 1, 0)); o.bar((-W / 2 + 40, H - 170, z0), (W / 2 - 40, H - 170, z0), 12)
    o.bar((-W / 2 + 40, 40, z0), (W / 2 - 40, 40, z0), 30, 8, n=(0, 1, 0))
    ys = np.linspace(40, H, o.k.lod(26, 12))
    for i in range(n):
        x = -W / 2 + 70 + i * sp; o.rod([(x, y, zb(y)) for y in ys], 14, 14)
        o.rod(bent(curl(spl([(x, H - 175), (x + sp * .3, H - 150), (x + sp * .42, H - 112)], o.n(8, 3)), 18, o.n(1.15, 1), 1, n=o.n(22, 9)), zb), o.n(9, 8.5), o.n(9, 8.5), e='-t')     # the hook under the top rail
        if i < n - 1:
            c = x + sp / 2; o.rod(bent(curls(spl([(c - 6, 430), (c + sp * .28, 392), (c + sp * .2, 300), (c - sp * .22, 232), (c - sp * .3, 150), (c + 2, 110)], o.n(8, 4)), (24, 1.2, 1, .28, o.n(22, 10)), (24, 1.2, 1, .28, o.n(22, 10))), zb), o.n(10, 8.5), o.n(10, 8.5), e='t')
    for s in (1, -1):
        with o.at(s * (W / 2 - 4), 0, 0, ry=-90):
            P = [(zb(y), y) for y in ys]; o.rod(P, 16, 16)
            o.rod(curls(spl([(z0 + 20, H - 60), (z0 + 50, H - 220), (z0 + 40, 600), (zb(330) + 40, 330), (zb(160) + 30, 170), (z0 + 70, 90)]), (30, 1.1, -1), (36, 1.3, 1)), 12, 12, e='t')
            o.rod(curl(spl([(z0 + 8, 520), (z0 + 70, 470), (z0 + 110, 420)]), 26, 1.2, 1), 10, 10, e='-t')
        for y in (H, 40): bracket(o, s * (W / 2 - 4), y, z0, 44 if y == H else 30)
        o.ball((s * (W / 2 - 4), H + 4, z0), 13)
    if o.rich:
        for x in (-W / 6, W / 6): bracket(o, x, 40, z0, 30)

@item('fr-guard', 'd1303', 'railings', 'Предпазна решетка за прозорец с кръстосани копия и розетка', 'Window guard with crossed spears and a rosette', '7035', wall=1150, view=(-14, 6), tex=0.3)
def f(o):
    z = 70; S_ = 640; h = S_ / 2
    with o.at(0, 0, z):
        for s in (1, -1):
            o.rod(curls(spl([(s * 4, h - 70), (s * 70, h - 20), (s * 180, h - 4), (s * 268, h - 40), (s * 300, h - 120)]), None, (34, 1.25, -s)), 12, 12, e='-t')     # top: two scrolls from the middle
            o.rod(curls(spl([(s * 4, -h + 70), (s * 70, -h + 20), (s * 180, -h + 4), (s * 268, -h + 40), (s * 300, -h + 120)]), None, (34, 1.25, s)), 12, 12, e='-t')
            o.rod(curls(spl([(s * 296, h - 150), (s * 258, 140), (s * 236, 30), (s * 250, -80), (s * 300, -h + 150)]), (26, 1.1, s), (26, 1.1, -s)), 12, 12, e='t')     # the sides
            o.rod(curl(spl([(0, 60), (s * 46, 128), (s * 104, 150), (s * 140, 120)]), 30, 1.3, -s), 10, 10, e='-t'); o.rod(curl(spl([(0, -60), (s * 46, -128), (s * 104, -150), (s * 140, -120)]), 30, 1.3, s), 10, 10, e='-t')
            for y in (h - 72, -h + 72): o.band((0, y, 0), 14, 12, 14)
        for a in (45, 135):
            u = A(cos(rad(a)), sin(rad(a)), 0); L = 255; o.bar(-u * L, u * L, 12, rnd=True)
            for d in (1, -1): o.spear(u * d * L, u * d * (L + 56), 17, 9)
        o.rose((0, 0, 7), 40, 10); o.lathe([(14, 0), (10, 6), (.1, 8)], (0, 0, 9), (0, 0, 1), seg=o.k.lod(16, 8))
        for p, r in (((-196, 222), 160), ((196, 222), 20), ((-196, -222), 200), ((196, -222), -20), ((-262, 60), 100), ((262, 60), 80), ((-262, -60), 260), ((262, -60), -80)): o.leafat((*p, 3), r, 50, 26, curl=.3)
    for s in (1, -1):
        for y in (h - 140, -h + 140): o.bar((s * 296, y, z), (s * 372, y, z), 28, 6, n=(0, 0, 1)); o.bar((s * 372, y, z), (s * 372, y, 0), 28, 6, n=(1, 0, 0))

@item('fr-grille', 'd1311', 'railings', 'Решетка за прозорец с издута долна част и волути', 'Window grille with a bowed lower part and scrolls', '8017', wall=1300, view=(-34, 6), tex=0.4)
def f(o):
    W, H, B = 560, 1400, 190
    def zb(y): t = (y - 40) / 860; return B * math.sin(pi * t) ** 1.1 if 0 < t < 1 else 0
    ys = np.linspace(40, H - 30, o.k.lod(30, 12))
    for s in (1, -1): o.rod([(s * (W / 2 - 15), y, zb(y)) for y in ys], 30, 8, n=(1, 0, 0))
    o.bar((-W / 2, H - 15, 0), (W / 2, H - 15, 0), 30, 8, n=(0, 1, 0)); o.bar((-W / 2, 40, 0), (W / 2, 40, 0), 30, 8, n=(0, 1, 0)); o.bar((-W / 2 + 15, 960, 0), (W / 2 - 15, 960, 0), 26, 7, n=(0, 1, 0))
    for i in range(4): x = -W / 2 + 15 + (i + 1) * (W - 30) / 5; o.rod([(x, y, zb(y)) for y in ys], 14)
    for c in (-(W - 30) * .3, (W - 30) * .3):
        for s in (1, -1): o.rod(bent(curls(spl([(c + s * 4, 380), (c + s * 46, 410), (c + s * 52, 470), (c + s * 10, 520)]), (22, 1.2, s), (22, 1.2, -s)), lambda y: zb(y) + 2), 11, e='t')
        o.band((c, 450, zb(450) + 2), 10, 26, 10)
    for s in (1, -1):
        for y in (1180, 70): o.bar((s * W / 2, y, zb(y)), (s * (W / 2 + 80), y, zb(y)), 34, 8, n=(0, 0, 1)); o.box((s * (W / 2 + 70), y - 34, zb(y) - 40), (s * (W / 2 + 86), y + 34, zb(y) + 40))

@item('fr-meander', 'd1307', 'railings', 'Прав френски балкон с меандър и топки', 'Straight French balcony with a Greek key and beads', '7016', scene='yard', wall=650, view=(-24, 8), tex=0.15)
def f(o):
    W, H, z0 = 1700, 900, 90; L = W - 60
    for s in (1, -1): o.bar((s * W / 2, -20, z0), (s * W / 2, H + 10, z0), 32, rnd=False); o.ball((s * W / 2, -34, z0), 20); o.lathe([(20, 0), (22, 6), (10, 16)], (s * W / 2, H + 10, z0))
    o.bar((-W / 2, H, z0), (W / 2, H, z0), 44, 10, n=(0, 1, 0))
    for y0 in (H - 150, 30):
        with o.at(0, 0, z0):
            for y in (y0, y0 + 110): o.bar((-W / 2, y, 0), (W / 2, y, 0), 14)
            with o.at(0, y0 + 55): meander(o, L - 40, 90, 0, 10, 10)
    for i in range(1, int(L / 92)):
        x = -L / 2 + i * L / int(L / 92); o.bar((x, 140, z0), (x, H - 150, z0), 12)
        if i % 2 and not o.phone: o.basket((x, 420, z0), (x, 510, z0), 20, 4, 5)
        elif i % 2: o.lathe([(7, -45), (16, -30), (20, 0), (16, 30), (7, 45)], (x, 465, z0), seg=6)      # the twisted cage, as a plain bulb on phones
        else: o.ball((x, 465, z0), 14)
    for s in (1, -1):
        with o.at(s * W / 2, 0, 0, ry=-90):
            for y in (H - 40, 90): o.rod(curl(spl([(z0, y), (z0 * .55, y - 8), (6, y - 40)]), 26, 1.1, 1 if y > 400 else -1), 12, e='-t'); o.bar((0, y - 40, 0), (z0, y - 40, 0), 30, 8, n=(0, 1, 0))

# ---- ready-made panels: they stand on the ground between posts --------------------------------------------------------------------------
def post(o, x, H, w=40, gold='#b8913c', top='ball'):
    o.bar((x, 0, 0), (x, H, 0), w); o.lathe([(w * 1.4, 0), (w * 1.4, 6), (w * .8, 14), (w * .6, 22)], (x, 0, 0), mat='metal', col=gold, seg=o.k.lod(28, 12))
    o.lathe([(w * .55, -18), (w * .72, -10), (w * .72, 10), (w * .55, 18)], (x, H * .52, 0), mat='metal', col=gold)
    if top == 'ball': o.lathe([(w * .55, 0), (w * .55, 8), (w * .3, 14)], (x, H, 0), mat='metal', col=gold); o.ball((x, H + 34, 0), w * .62, mat='metal', col=gold); o.lathe([(w * .3, 0), (w * .45, 6), (.1, 14)], (x, H + 58, 0), mat='metal', col=gold)
    else: o.lathe([(w * .5, 0), (w * .7, 20), (w * .62, 60), (w * .35, 90), (w * .45, 110), (.1, 160)], (x, H, 0), mat='metal', col=gold)

@item('ri-ogee', 'd1129', 'railings', 'Готов парапетен елемент с остри овали и златни акценти', 'Ready-made railing panel with pointed ovals and gold accents', '9010', scene='yard', view=(-18, 8), tex=0.05)
def f(o):
    W, H, n = 1500, 860, 6; u = W / n
    o.bar((-W / 2, H, 0), (W / 2, H, 0), 30, 8, n=(0, 1, 0)); o.bar((-W / 2, 80, 0), (W / 2, 80, 0), 30, 8, n=(0, 1, 0))
    q = np.linspace(0, 1, o.k.lod(30, 14))
    for i in range(n):
        c = -W / 2 + (i + .5) * u
        for s in (1, -1):
            up = [(c + s * (u * .42 - u * .22 * math.sin(pi * t) ** .7), 470 + (H - 470) * t) for t in q]; dn = [(c + s * (u * .36 - u * .2 * math.sin(pi * t) ** .7), 80 + 400 * t) for t in q]
            o.rod(up, 14, 10); o.rod(dn, 14, 10); o.bar((c + s * u * .42, 470, 0), (c + s * u * .36, 480, 0), 14, 10)
        with o.mat('metal', '#c49a45'):
            for s in (1, -1): o.rod([(c + s * u * .2 * math.sin(pi * t) ** .8, 170 + 600 * t, 6) for t in q], 10, 6)
    post(o, W / 2 + 22, H + 40)

@item('ri-bells', 'd1139', 'railings', 'Готов парапетен елемент с камбанки', 'Ready-made railing panel with bell arches', '8017', scene='yard', view=(-20, 10), tex=0.3, patina=('#b07a3c', .5))
def f(o):
    W, H, n = 1500, 780, 12; u = W / n
    o.bar((-W / 2, H, 0), (W / 2, H, 0), 14); o.bar((-W / 2, 20, 0), (W / 2, 20, 0), 14)
    for i in range(n + 1): x = -W / 2 + i * u; o.bar((x, 20, 0), (x, H, 0), 12)
    for i in range(n):
        c = -W / 2 + (i + .5) * u
        for y in (H - 90, 400, 130):
            for s in (1, -1): o.rod(spl([(c - s * u / 2, y - 60), (c - s * u * .42, y - 20), (c - s * u * .16, y + 6), (c - s * u * .05, y + 32), (c, y + 60)]), 9)
    post(o, W / 2 + 22, H + 20, 44, '#8e6233', top='knob')

@item('ri-lyres', 'd1130', 'railings', 'Готов парапетен елемент с лири от волути', 'Ready-made railing panel with scroll lyres', '9005', scene='yard', view=(-16, 6), tex=0.6)
def f(o):
    W, H, n = 1500, 900, 4; u = W / n
    o.bar((-W / 2, H, 0), (W / 2, H, 0), 30, 8, n=(0, 1, 0)); o.bar((-W / 2, 30, 0), (W / 2, 30, 0), 30, 8, n=(0, 1, 0))
    for i in range(n + 1): x = -W / 2 + i * u; o.bar((x, 30, 0), (x, H, 0), 14, twist=0 if i in (0, n) else 0); (o.bar((x, 260, 0), (x, 680, 0), 15, twist=3) if 0 < i < n else None)
    for i in range(n):
        c = -W / 2 + (i + .5) * u; o.bar((c, 30, 0), (c, H, 0), 12)
        for s in (1, -1):
            o.rod(curls(spl([(c + s * 8, 470), (c + s * 70, 560), (c + s * 92, 660), (c + s * 70, 730), (c + s * 30, 760)]), None, (32, 1.3, -s)), 12, e='-t')
            o.rod(curls(spl([(c + s * 8, 470), (c + s * 70, 380), (c + s * 92, 280), (c + s * 70, 210), (c + s * 30, 180)]), None, (32, 1.3, s)), 12, e='-t')
        o.lathe([(26, 0), (.1, 30)], (c, 470, 0), (0, 0, 1), seg=4); o.lathe([(26, 0), (.1, 30)], (c, 470, 0), (0, 0, -1), seg=4)
        for y in (760, 180): o.band((c, y, 0), 24, 10, 12)
