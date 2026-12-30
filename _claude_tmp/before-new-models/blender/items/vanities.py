"""Dressing tables and hall consoles with their mirror (Тоалетки)."""
from .core import *

def cabriole(o, x, z, H, s=1, w=16):
    """An S-shaped leg ending in a curl at the floor; s = the side it bows out to."""
    with o.at(x, 0, z): o.rod(curl(spl([(0, H), (s * 50, H - 120), (s * 30, H * .55), (-s * 10, H * .25), (s * 10, 80), (s * 50, 34)]), 26, 1.2, -s), w, e='-t')
def band(o, w, d, y, h=50):
    """The decorated rim under a top: flat bars above and below and a row of small S-curls between them."""
    for k, (L, z) in enumerate(((w, d / 2), (w, -d / 2), (d, w / 2), (d, -w / 2))):
        with o.at(0, 0, z) if k < 2 else o.at(z, 0, 0, ry=90):
            for yy in (y, y - h): o.bar((-L / 2, yy, 0), (L / 2, yy, 0), 14, 6, n=(0, 0, 1))
            n = int(L / 46); m = o.n(n, max(2, n // 4))
            for i in range(m): c = -L / 2 + (i + .5) * L / m; o.rod(curls(spl([(c - 14, y - h + 8), (c, y - h / 2), (c + 14, y - 8)]), (9, 1.1, 1), (9, 1.1, 1)), 5, 5, e='t')

@item('m-vanity', 'd0816', 'mirrors', 'Тоалетка с въртящо се огледало и табуретка', 'Dressing table with a tilting mirror and a stool', '7016', view=(-20, 12), tex=0.4)
def f(o):
    W, D, H = 900, 420, 760; o.top((W, D, 10), H, 10, mat='glass'); band(o, W - 10, D - 10, H - 12)
    for x in (1, -1):
        for z in (1, -1): cabriole(o, x * (W / 2 - 40), z * (D / 2 - 30), H - 60, x)
    o.bar((-W / 2 + 60, 200, 0), (W / 2 - 60, 200, 0), 14, rnd=True)
    with o.at(0, H, -D / 2 + 80):
        for s in (1, -1): o.bar((s * 260, 0, 0), (s * 260, 560, 0), 16, rnd=True); o.ball((s * 260, 572, 0), 12); o.foot(s * 260, 0, 30, 10)
        with o.at(0, 380, 0, rx=-6):
            frame(o, 460, 640, 50, 10); pane(o, 380, 560, -4, 20)
            if o.rich:
                for _ in o.both(): o.lathe([(14, -6), (14, 6)], (240, 0, 0), (1, 0, 0))
    with o.at(0, 0, 380):
        Ws, Ds, Ys = 560, 400, 450; rim(o, Ws, Ds, Ys - 40); o.seat(Ws, Ds, Ys - 30, 110, col='#eee3c7', puff=.4); band(o, Ws, Ds, Ys - 42, 40)
        for x in (1, -1):
            for z in (1, -1): cabriole(o, x * (Ws / 2 - 20), z * (Ds / 2 - 20), Ys - 80, x, 14)
        with o.hor(140): o.rod(rect(Ws - 60, Ds - 40), 12)
def rim(o, W, D, y, w=14):
    with o.hor(y): o.rod(rect(W, D), w)

@item('m-moon', 'd0829', 'mirrors', 'Кръгло огледало с корона и полукръгла конзола', 'Round mirror with a crest and a half-moon console', '7016', wall=990, view=(-18, 8), tex=0.5)
def f(o):
    R_ = 470; d = 330; q = np.linspace(0, pi, 41); moon = np.c_[np.cos(q) * R_, -np.sin(q) * d]
    with o.at(0, 0, 0): o.top(np.r_[moon, moon[:1]], 790, 10)
    with o.hor(750): o.rod(np.c_[np.cos(q) * (R_ - 40), -np.sin(q) * (d - 30)], 14)
    for a in (35, 145):
        x, z = cos(rad(a)) * (R_ - 60), sin(rad(a)) * (d - 50)
        with o.at(x, 0, z):
            for k in (1, -1): o.rod(spl([(k * 12, 746), (k * 40, 640), (k * 20, 450), (k * -10, 250), (k * 10, 60), (k * 30, 0)]), 13)
            o.leafat((0, 752, 6), 90, 40, 30, lobes=3) ; o.foot(20, 0, 12, 8) if False else None
    for x in (-R_ + 80, R_ - 80): o.bar((x, 0, 8), (x, 750, 8), 14, rnd=True)
    o.rod(spl([(-R_ + 80, 140, 8), (cos(rad(145)) * (R_ - 60), 140, sin(rad(145)) * (d - 50)), (0, 150, d - 120), (cos(rad(35)) * (R_ - 60), 140, sin(rad(35)) * (d - 50)), (R_ - 80, 140, 8)]), 11)
    with o.at(0, 1500, 30):
        o.hoop(330, 28, 12); pane(o, 600, 600, -6, 24, oval_=True)
        for a in (0, 90, 180, 270): o.ball((cos(rad(a)) * 330, sin(rad(a)) * 330, 8), 10)
        for s in (1, -1): o.rod(curl(spl([(0, 300), (s * 50, 320), (s * 100, 310), (s * 110, 280)]), 18, 1.2, -s), 10, e='-t')
        o.leafat((0, 300, 8), 90, 70, 34, lobes=3); [o.leafat((s * 30, 306, 6), 90 - s * 60, 50, 22) for s in (1, -1)]

@item('m-branch', 'd0812', 'mirrors', 'Овално огледало с клонки и стъклен рафт', 'Oval mirror with leafy twigs and a glass shelf', '9005', wall=1100, view=(-12, 4), tex=0.6)
def f(o):
    with o.at(0, 1450, 40):
        pane(o, 470, 740, 0, 26, oval_=True)
        for s in (1, -1):
            q = np.linspace(-110, 70, 30); o.rod([(s * 250 * cos(rad(a)), 385 * sin(rad(a)), 4) for a in q], 9)
            for a, r in ((-40, 20), (10, 60), (50, 80)): x, y = s * 255 * cos(rad(a)), 390 * sin(rad(a)); o.leafat((x, y, 6), 90 + s * (r - 90) * -1, 54, 18, mat='metal', curl=.4)
        o.rod(curls(spl([(-40, -380), (0, -410), (40, -380)]), (18, 1.2, 1), (18, 1.2, -1)), 8, e='t'); o.leafat((0, 392, 6), 20, 60, 18, mat='metal')
    q = np.linspace(0, pi, 33); moon = np.c_[np.cos(q) * 380, -np.sin(q) * 250]; o.top(np.r_[moon, moon[:1]], 820, 10)
    with o.at(0, 0, 40):
        P = [spl([(0, 300), (-20, 420), (-110, 560), (-240, 680), (-300, 790)]), spl([(0, 300), (40, 460), (150, 600), (230, 700), (280, 790)]), spl([(0, 300), (-30, 260), (-10, 200), (40, 200), (40, 240)])]
        for i, p in enumerate(P): o.rod(curl(p, 14, 1.1, 1) if i == 2 else p, 12 if i < 2 else 9, e='t')
        for x, y, r in ((-140, 580, 140), (120, 560, 40), (-60, 450, 200), (200, 660, 20)): o.leafat((x, y, 4), r, 60, 20, mat='metal', curl=.3)
    o.bar((-300, 810, 0), (300, 810, 0), 20, 8, n=(0, 1, 0)); o.box((-60, 280, -2), (60, 340, 6))

@item('m-console', 'd0830', 'mirrors', 'Конзола с мраморен плот и огледало в арка от волути', 'Console with a marble top and a scrolled arched mirror', '9005', wall=1170, view=(-20, 6), tex=0.6, patina=('#b48a3e', .5))
def f(o):
    W, D, H = 1150, 420, 790; o.top((W, D, 6), H, 34, mat='stone', col='#e9e3d4')
    with o.hor(H - 40): o.rod(rect(W - 60, D - 60), 18, 10)
    for x in (1, -1):
        for z in (1, -1):
            with o.at(x * (W / 2 - 60), 0, z * (D / 2 - 50)): o.rod(curl(spl([(0, H - 40), (x * 40, H - 180), (x * 10, 440), (-x * 30, 220), (-x * 10, 80), (x * 30, 30)]), 30, 1.2, x), 20, e='-t'); o.lathe([(14, -14), (20, -6), (20, 6), (14, 14)], (0, H - 120, 0), mat='metal', col='#a8843f')
    with o.at(0, 0, D / 2 - 30):
        o.bar((-W / 2 + 60, H - 160, 0), (W / 2 - 60, H - 160, 0), 12)
        for _ in o.both():
            o.rod(curls(spl([(20, H - 150), (120, H - 70), (220, H - 120), (300, H - 70)]), (26, 1.2, 1), (26, 1.2, -1)), 11, e='t'); o.rod(curls(spl([(340, H - 160), (420, H - 70), (500, H - 140)]), (24, 1.1, 1), (22, 1.1, 1)), 11, e='t')
        o.leafat((0, H - 100, 4), 90, 40, 40, lobes=3, mat='bronze')
    with o.at(0, 1600, 40):
        w, h = 620, 880; arch = np.r_[[(-w / 2, -h / 2), (w / 2, -h / 2)], [(cos(rad(a)) * w / 2, h / 2 - 120 + sin(rad(a)) * 160) for a in np.linspace(0, 180, 25)], [(-w / 2, -h / 2)]]
        o.rod(arch, 26, 14, corner=30); pane(o, w - 80, h - 120, -6, 20)
        for _ in o.both():
            o.rod(curls(spl([(20, h / 2 + 60), (90, h / 2 + 150), (190, h / 2 + 140), (250, h / 2 + 80), (300, h / 2 + 10)]), (30, 1.2, 1), (26, 1.2, -1)), 11, e='t')
            o.rod(curls(spl([(w / 2 + 10, h / 2 - 100), (w / 2 + 70, 0), (w / 2 + 10, -h / 2 + 100)]), (28, 1.2, -1), (28, 1.2, 1)), 11, e='t')
            o.leafat((w / 2 + 2, 30, 6), 90, 90, 30, mat='bronze'); o.leafat((w / 2 + 2, -30, 6), -90, 90, 30, mat='bronze'); o.rose((w / 2 + 2, 0, 10), 16, 8, mat='bronze')
        for y, a in ((h / 2 + 40, 0), (-h / 2 - 10, 0)):
            o.rose((0, y, 10), 20, 8, mat='bronze'); [o.leafat((s * 24, y, 6), 90 - s * 90, 80, 26, mat='bronze') for s in (1, -1)]
