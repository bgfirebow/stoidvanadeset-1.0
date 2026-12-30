"""More lamps: sets, modern lights, tall lamp posts and hanging lanterns (subcategories that had no model)."""
from .core import *
from .lamps import rose, lantern
def dish(o, at, r=78, col='#f5f1e8'):
    """A frosted glass dish under a candle bulb."""
    x, y, z = at; o.shade([(16, y), (r * .55, y + 10), (r * .92, y + 26), (r, y + 38)], (x, 0, z), mat='shade', col=col)

@item('la-spiral', 'd0261', 'lamps', 'Полилей „Спирала“ с шест свещи и стъклени чинийки', 'Spiral chandelier with six candles and glass dishes', '8017', hang=1750, view=(14, 4), tex=0.8)
def f(o):
    m = o.k.lod(160, 70); t = np.linspace(0, 1, m); a = rad(-30) + t * TAU * 2.15; r = 470 - 330 * t ** .9; y = 0 + 300 * t ** 1.2
    P = np.c_[np.cos(a) * r, y, np.sin(a) * r]; o.rod(P, 20, 12, e='t-', n=(0, 1, 0))
    o.rod([(0, 300, 0), (0, 340, 0), (0, 380, 0)], 16); o.hoop(42, 12, at=(0, 425, 0)); o.chain((0, 470, 0), (0, 1100, 0), 16, 6); rose(o, 1130, 70)
    for i, tt in enumerate(np.linspace(.08, .82, 6)):
        k = int(tt * (m - 1)); p = P[k]; out = A(cos(a[k]), 0, sin(a[k]))
        q = [p, p + A(0, -70, 0) + out * 10, p + A(0, -60, 0) + out * 60, p + A(0, 20, 0) + out * 80]; o.rod(spl([tuple(v) for v in q], 6), 13)
        c = p + A(0, 30, 0) + out * 82; dish(o, (c[0], c[1], c[2])); o.lathe([(14, 0), (16, 4), (16, 34), (13, 36)], (c[0], c[1] + 30, c[2]), mat='steel'); o.flame((c[0], c[1] + 68, c[2]), 92)

@item('la-ring', 'd0267', 'lamps', 'Полилей „Обръч“ с осем ковани свещника и вериги', 'Hoop chandelier with eight forged candle spikes and chains', hang=1500, view=(10, 8), tex=1, patina=('#5a5650', .5))
def f(o):
    R_, H = 450, 70; o.tube(R_, H, (0, 0, 0), 8, seg=o.k.lod(96, 36))
    if o.rich:
        for i in o.ring(16, 11): o.lathe([(9, 0), (8, 3), (.1, 5)], (R_ + 1, H / 2, 0), (1, 0, 0), seg=o.k.lod(10, 6))
    for i in o.ring(8, 22.5):
        x = R_ + 16; o.k.mat = None; hammered(o, (x, -150, 0), (x, 130, 0), 22, 18, 9, 9, 1.4, seed=i, n=(1, 0, 0)); o.ball((x, -160, 0), 13); o.bar((R_ - 4, H / 2, 0), (x, H / 2, 0), 20, 12)
        o.lathe([(10, 0), (46, 4), (48, 9), (14, 12)], (x, 130, 0)); o.lathe([(15, 0), (15, 54), (12, 56)], (x, 140, 0), mat='gloss', col='#20201f'); o.flame((x, 200, 0), 88)
    for i in o.ring(4, 0): o.chain((R_ - 10, H, 0), (60, 1040, 0), 15, 5)
    o.box((-130, 1040, -40), (130, 1062, 40)); o.lathe([(14, 0), (14, 60)], (0, 1060, 0))

@item('la-amphora', 'd0268', 'lamps', 'Лампион с амфора в кована стойка', 'Floor lamp with an amphora in a forged stand', view=(10, 4), tex=0.4)
def f(o):
    Y = 380
    for i in o.ring(3, 90):
        o.rod(curl(spl([(150, 560), (178, 470), (130, 380), (96, 250), (130, 120), (170, 40)]), 30, 1.3, 1), 15, e='-t'); o.rod(curl(spl([(150, 560), (186, 590), (196, 640)]), 22, 1.2, -1), 12, e='-t')
        o.rod(curl(spl([(98, 250), (60, 212), (40, 170)]), 18, 1.1, 1), 10, e='-t')
    with o.hor(560): o.hoop(150, 14)
    with o.hor(250): o.hoop(98, 12)
    o.lathe([(.1, 120), (42, 124), (88, 200), (128, 330), (140, 430), (126, 560), (88, 640), (60, 680), (66, 720), (74, 730), (60, 734)], (0, 0, 0), mat='glass', col='#7d735a', seg=o.k.lod(48, 20))
    if o.k.fine: o.lathe([(.1, 126), (40, 130), (86, 204), (125, 332), (137, 430), (123, 556), (85, 636), (57, 676), (.1, 676)], (0, 0, 0), mat='stone', col='#8a7f62', seg=40)
    P = spl([(150, 560), (186, 900), (158, 1300), (150, 1520), (92, 1630), (0, 1650)], 12, tight=.5); o.rod(P, 18, e='-')
    y = 1600; o.shade([(250, y), (175, y + 280)], (0, 0, 0), mat='shade', col='#f6f1e6'); o.lathe([(252, y - 2), (256, y - 2), (256, y + 46), (248, y + 46)], mat='cloth', col='#9b7f6c', seg=o.k.lod(64, 24)); o.bulb((0, y + 120, 0), 30); [o.bar((0, y + 262, 0), (174, y + 262, 0), 5, rnd=True) for i in o.ring(3)]

@item('la-hex', 'd0299', 'lamps', 'Шестоъгълен висящ полилей с филигранен пояс и алабастър', 'Hexagonal pendant with a filigree band and alabaster', '8017', hang=1900, view=(16, -14), tex=0.5)
def f(o):
    R_, h = 300, 60; c = R_ * cos(pi / 6); AM = '#e9c98f'
    def coil(x, y, r, a=0, side=1, w=5): t = np.linspace(0, 1, 28); q = rad(a) + side * TAU * 2.1 * t; fine, o.k.fine = o.k.fine, False; o.rod(np.c_[x + (.14 + .86 * t) * r * np.cos(q), y + (.14 + .86 * t) * r * np.sin(q)], w, 6, e='t-'); o.k.fine = fine
    for y in (0, h):
        with o.hor(y): o.rod(np.r_[[(R_ * cos(rad(a)), R_ * sin(rad(a))) for a in range(0, 361, 60)]], 14, 10, n=(0, 0, 1))
    for i in o.ring(6): o.bar((R_, -6, 0), (R_, h + 58, 0), 12, 22); o.bar((20, h, 0), (R_ - 8, h, 0), 12, 8, n=(0, 1, 0)); o.bar((50, h, 0), (20, 1050, 0), 11, rnd=True)
    for i in o.ring(6, 30):
        with o.at(c, 0, 0, ry=90):
            for j in range(6): coil((j - 2.5) * 45, h / 2, 21, 90 if j % 2 else -90, 1 if j % 2 else -1)
            for x in (-90, 0, 90): o.bar((x, 5, 0), (x, h - 5, 0), 5, 5)
            o.box((-R_ / 2 + 14, 5, -14), (R_ / 2 - 14, h - 5, -11), 'shade', AM, .5)      # amber glass behind the filigree
            with o.at(0, h + 30, -6):
                with o.tf(S(1, 1.05, 1)): o.lathe([(5, -126), (20, -125), (28, -119), (31, -108), (31, 108), (28, 119), (20, 125), (5, 126)], axis=(1, 0, 0), mat='shade', col=AM, seg=40, ang=70)
    with o.hor(0):      # the underside: filigree between the hexagon and the bowl
        o.hoop(200, 12, 10); m = 24
        for i in range(m): a = (i + .5) * 360 / m; d = c / cos(rad(a % 60 - 30)) - 7; r = (d - 206) / 2; b = rad(a); coil((206 + r) * cos(b), (206 + r) * sin(b), min(r, 29), a + (0 if i % 2 else 180), 1 if i % 2 else -1, 5.5)
    o.lathe([(194, 7), (252, 7), (252, 9.5), (194, 9.5), (194, 7)], mat='shade', col=AM, seg=72)
    o.shade([(199, -2), (195, -26), (178, -54), (142, -80), (86, -98), (8, -104)], mat='shade', col='#ffdc93', seg=72); o.bulb((0, 14, 0), 30)
    o.lathe([(.1, -14), (40, -14), (58, -4), (58, 8), (30, 16), (.1, 16)], (0, h, 0)); o.lathe([(.1, 0), (74, 0), (80, 6), (80, 54), (.1, 54)], (0, 1046, 0), seg=6, ang=30)

@item('la-spots', 'd0305', 'lamps', 'Таванна шина с четири спота', 'Ceiling bar with four spotlights', '7035', hang=2300, view=(18, -12), tex=0)
def f(o):
    L = 1150; x = np.linspace(-L / 2, L / 2, o.k.lod(60, 24)); o.rod(np.c_[x, 32 * np.sin(x / L * TAU), 0 * x], 18)
    for s in (1, -1): o.bar((s * 80, 32 * sin(s * 80 / L * TAU), 0), (s * 80, 420, 0), 12, rnd=True)
    with o.hor(420): o.lathe([(.1, 0), (300, 0)], axis=(0, 0, 1)) if False else None
    with o.at(0, 424, 0):
        with o.tf(S(1, 1, .42)): o.lathe([(150, 0), (150, 12), (140, 22), (.1, 24)], seg=o.k.lod(48, 16))
    for i, xx in enumerate((-470, -160, 160, 470)):
        y = 32 * sin(xx / L * TAU); a = rad(-35 if xx < 0 else 35)
        o.bar((xx, y, 0), (xx, y - 70, 0), 10, rnd=True)
        with o.at(xx, y - 70, 0, rz=math.degrees(a) * .6, rx=-20):
            o.lathe([(26, 0), (26, -70), (30, -78)], mat='metal', col='#b4b2ad', seg=o.k.lod(28, 12)); o.shade([(30, -78), (48, -118), (58, -150)], mat='shade', col='#f7f6f2')

@item('la-posttwin', 'd0411', 'lamps', 'Градински стълб с два квадратни фенера', 'Garden post with two square lanterns', '8017', scene='yard', view=(20, 6), tex=0.3)
def f(o):
    H = 2300
    with o.at(ry=45): o.tube(78, H, t=4, seg=4); o.tube(113, 100, (0, H - 520, 0), 4, seg=4); o.tube(127, 20, (0, H - 520, 0), 4, seg=4)
    o._log([(0, 0, 0), (0, H, 0)], 110, 110, False, ends=(0, 0)); o.box((-130, 0, -130), (130, 30, 130), 'stone', '#5a5852')
    o.bar((-420, H - 30, 0), (420, H - 30, 0), 60, 30); o.box((-70, H - 60, -70), (70, H + 20, 70))
    for s in (1, -1):
        with o.at(s * 300, H - 70, 0):
            a, h = 120, 520; o.box((-a, -h, -a), (a, -20, a), 'shade', '#f0d9a8', 2)
            for d in (1, -1):
                for e in (1, -1): o.bar((d * (a + 6), -h - 10, e * (a + 6)), (d * (a + 6), -10, e * (a + 6)), 14, 14)
            for y in (-h + 40, -60):
                for i in o.ring(4): o.bar((a + 8, y, -a - 30), (a + 8, y, a + 30), 22, 8, n=(1, 0, 0))
            for i in o.ring(4): o.bar((a + 10, -h + 30, 0), (a + 10, -40, 0), 16, 6, n=(1, 0, 0))
            o.box((-a - 40, -30, -a - 40), (a + 40, -10, a + 40)); o.box((-a + 10, -10, -a + 10), (a - 10, 10, a - 10)); o.box((-a - 20, -h - 20, -a - 20), (a + 20, -h, a + 20))

@item('la-crook', 'd0414', 'lamps', 'Градински стълб с извита кука и висящ фенер', 'Garden lamp post with a crook and a hanging lantern', '8017', scene='yard', view=(26, 4), tex=0.2, patina=('#9b7b4a', .6))
def f(o):
    o.shade([(150, 0), (150, 20), (110, 40), (100, 60), (90, 70), (90, 520), (100, 540), (100, 560), (70, 600), (60, 620), (60, 650), (70, 670), (48, 700)], t=5, mat='steel', seg=o.k.lod(40, 16))
    o.tube(44, 1130, (0, 700, 0), 4, r2=36, seg=o.k.lod(32, 12)); o._log([(0, 0, 0), (0, 1830, 0)], 88, 88, True, ends=(0, 0)); y = 1830
    P = spl([(0, 1800), (2, 2150), (30, 2300), (120, 2370), (230, 2370), (330, 2310), (380, 2230)]); o.rod(curl(P, 34, 1.4, -1), 32, e='-t')
    o.lathe([(40, 0), (46, 10), (46, 30), (40, 40)], (0, 1820, 0)); x = 390; o.hoop(16, 7, at=(x, 2160, 0)); o.chain((x, 2140, 0), (x, 2080, 0), 10, 4)
    with o.at(x, 2060, 0):
        o.lathe([(10, 0), (30, -20), (120, -60), (150, -90), (140, -96)], seg=o.k.lod(36, 12)); o.lathe([(10, -96), (12, -120)])
        q = np.linspace(0, 1, 12); prof = [(120 * (1 - t) ** .4 * (.85 + .5 * t * (1 - t)) + 8, -100 - 340 * t) for t in q]
        o.shade(prof, mat='glass', col='#e6e2d2')
        for i in o.ring(6): o.rod([(p[0] + 4, p[1], 0) for p in prof], 9)
        o.ball((0, -450, 0), 18, mat='metal', col='#c8a14d'); o.bulb((0, -230, 0), 34)

@item('la-taper', 'd0418', 'lamps', 'Висящ фенер-клетка със стъклен цилиндър', 'Hanging tapered cage lantern with a glass cylinder', '7016', hang=1700, view=(20, 6), tex=0.1)
def f(o):
    a, b, H = 240, 130, 560
    for i in o.ring(4, 45):
        o.bar((a * 1.41 / 1.41, 0, 0), (b, -H, 0), 12, rnd=True); o.bar((a, 0, 0), (14, 330, 0), 12, rnd=True)
    with o.hor(0): o.rod(rect(2 * a * .707 * 1.41, 2 * a * .707 * 1.41, 0), 12) if False else None
    with o.at(ry=45):
        with o.hor(0): o.hoop(a, 12)
        with o.hor(-H): o.hoop(b, 12)
    o.hoop(26, 10, at=(0, 360, 0)); o.chain((0, 390, 0), (0, 520, 0), 12, 5); o.lathe([(10, 0), (70, 10), (70, 26), (20, 40)], (0, 540, 0))
    o.bar((0, -H, 0), (0, 320, 0), 12, rnd=True) if False else o.bar((0, -H + 10, 0), (0, -320, 0), 12, rnd=True)
    o.tube(48, 280, (0, -330, 0), 3, mat='shade', col='#f6f4ee'); o.bulb((0, -180, 0), 30)

@item('la-gothic', 'd0416', 'lamps', 'Висящ готически фенер с три свещи', 'Hanging Gothic lantern with three candles', hang=1800, view=(20, 6), tex=0.5)
def f(o):
    a, H = 170, 500; c = a * 1.414
    for i in o.ring(4, 45):      # four posts that bend in to the crown
        o.rod(spl([(c, 0), (c, 180), (c, H - 60), (c - 4, H + 30), (212, H + 110), (160, H + 180), (96, H + 228), (50, H + 272), (28, H + 330), (22, H + 372)]), 10, 16); o.ball((c, -20, 0), 20)
    for i in o.ring(4):
        o.bar((a, 0, -a), (a, 0, a), 18, 12)
        for s in (1, -1): o.rod(spl([(a, H - 90, s * a), (a, H - 20, s * a * .93), (a - 1, H + 50, s * a * .62), (a - 8, H + 98, s * a * .12), (a - 20, H + 122, -s * a * .34), (138, H + 138, -s * 138)]), 12, 9, n=(1, 0, 0))      # the pointed arch: each half runs on to the next post
        with o.at(a, 0, 0, ry=90):
            for _ in o.both(): o.rod(curl(spl([(-a + 8, 300), (-a + 44, 300), (-a + 62, 312)]), 12, 1.2, 1), 6, e='-t')      # they hold the glass
            with o.at(0, 0, -5): o.k.add(np.array([[-a + 8, 8, 0], [a - 8, 8, 0], [a - 8, H - 40, 0], [-a + 8, H - 40, 0]]), [np.array([[0, 1, 2, 3]]), np.array([[3, 2, 1, 0]])], 'glass', 30, solid=False)
    o.box((-a, -6, -a), (a, 5, a)); o.lathe([(20, 0), (30, 6), (31, 40), (24, 48), (12, 54), (.1, 56)], (0, H + 332, 0)); o.hoop(24, 9, at=(0, H + 410, 0)); o.rod(spl([(-20, H + 486), (-26, H + 470), (-14, H + 446), (0, H + 432), (15, H + 446), (15, H + 474), (0, H + 494), (-14, H + 500)]), 8, n=(1, 0, 0) if False else (0, 0, 1), e='t')
    o.lathe([(26, 0), (30, 4), (12, 14), (10, 26), (36, 44), (62, 64), (72, 90), (75, 104), (66, 106), (.1, 100)], (0, 5, 0))
    for i in o.ring(3, 90): o.candle((34, 106, 0), 130, 15, '#efd9a6')

