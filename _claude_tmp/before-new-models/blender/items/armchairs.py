"""Armchairs (Фотьойли)."""
from .core import *
from .seating import side, rim, straps

@item('c-heartarm', 'd1791', 'seating', 'Фотьойл със сърце от волути и навити подлакътници', 'Armchair with a scroll heart and rolled arms', view=(160, 10), opt='cushions', tex=0.4)
def f(o):
    W, D, Y, H = 640, 580, 420, 960
    rim(o, W, D, Y, 16); straps(o, W - 20, D - 20, Y + 3, 6, 5, 30, 3); rim(o, W, D, 130, 12)
    for x in (1, -1):
        for z in (1, -1): o.bar((x * W / 2, 0, z * D / 2), (x * W / 2, H if z < 0 else Y + 20, z * D / 2), 16); o.foot(x * W / 2, z * D / 2, 13, 8)
        o.ball((x * W / 2, H + 12, -D / 2), 13)
    with o.at(0, 0, -D / 2):
        o.rod(spl([(-W / 2, H - 40), (-200, H - 6), (0, H + 10), (200, H - 6), (W / 2, H - 40)]), 14)
        for s in (1, -1):
            o.rod(spl([(0, Y + 10), (s * 80, Y + 120), (s * 200, Y + 290), (s * 240, H - 130), (s * 180, H - 40), (s * 90, H - 50), (s * 30, H - 120), (0, H - 200)]), 13)
            o.rod(curl(spl([(s * 4, H - 200), (s * 50, H - 190), (s * 96, H - 210), (s * 100, H - 260), (s * 70, H - 280)]), 26, 1.3, -s), 10, e='-t')
            o.rod(curl(spl([(s * 4, Y + 230), (s * 40, Y + 280), (s * 70, Y + 280)]), 24, 1.25, s), 10, e='-t'); o.rod(curl(spl([(s * 200, Y + 200), (s * 250, Y + 260)]), 26, 1.2, -s), 10, e='-t')
        for y in (H - 200, Y + 230): o.band((0, y, 0), 12, 16, 10)
    for s in (1, -1):
        with side(o, s * W / 2):
            o.rod(curl(spl([(-D / 2, 700), (-60, 670), (D / 2 - 40, 640), (D / 2 + 20, 600)]), 64, 1.3, -1, .3), 18, 10, e='-t')
            for c in (-150, 120): o.rod(curls(spl([(c - 40, 150), (c, 230), (c + 40, 150)]), (22, 1.2, 1), (22, 1.2, -1)), 10, e='t')
        with o.at(0, 0, D / 2):
            for c in (-160, 160): o.rod(curls(spl([(c - 50, 150), (c, 240), (c + 50, 150)]), (24, 1.2, 1), (24, 1.2, -1)), 10, e='t')
    with o.optional():
        o.seat(W - 10, D - 10, Y + 6, 130, col='#f2c9a2', tuft=(2, 2)); 
        with o.at(0, Y + 330, -D / 2 + 90, rx=-10): o.pad(W - 40, 420, 170, col='#f2c9a2', tuft=(2, 2))

@item('c-sling', 'd1789', 'seating', 'Шезлонг-кресло с платнище и волути', 'Sling armchair with canvas and scrolls', view=(-30, 10), tex=0.2)
def f(o):
    W = 600
    for s in (1, -1):
        with side(o, s * W / 2):
            o.rod(curl(spl([(-260, 30), (-300, 400), (-330, 800), (-350, 1080)]), 22, 1.2, 1), 14, e='-t')
            o.rod(curls(spl([(-300, 560), (-120, 470), (60, 420), (220, 470), (250, 520)]), None, (26, 1.3, 1)), 13, e='-t')
            o.rod(curls(spl([(-250, 60), (-120, 180), (60, 330), (180, 420), (230, 420)]), (20, 1.1, -1), (20, 1.1, 1)), 13, e='t')
            o.rod(curls(spl([(240, 30), (210, 180), (170, 300), (190, 420)]), (20, 1.2, 1), None), 13, e='t-')
            o.rod(curl(spl([(-300, 140), (-220, 180), (-200, 250)]), 18, 1.1, 1), 10, e='-t')
    for z, y in ((-350, 1060), (240, 40), (-260, 40), (170, 380)): o.bar((-W / 2, y, z), (W / 2, y, z), 14, rnd=True)
    with side(o, 0):
        P = [(-340, 1050), (-300, 820), (-230, 560), (-120, 380), (40, 340), (170, 380)]; sling(o, spl(P, 6), W - 40, 3, sag=40)
        with o.at(-340, 1010, 0, rz=-75): o.pad(120, W - 80, 60, col='#f2efe6')

@item('c-club', 'd1786', 'seating', 'Фотьойл от квадратна тръба с възглавници', 'Square-tube armchair with cushions', view=(-28, 10), tex=0)
def f(o):
    W, D, Y = 700, 680, 360
    for x in (1, -1):
        with side(o, x * W / 2):
            o.rod([(D / 2, 0), (D / 2, 620), (D / 2 - 40, 640), (-D / 2 + 60, 600), (-D / 2, 560)], 30, 30, corner=30); o.bar((-D / 2, 0), (-D / 2 - 30, 820), 30, 30)
            o.bar((D / 2, Y - 60), (-D / 2, Y - 60), 30, 30); o.foot(D / 2, 0, 18, 6); o.foot(-D / 2, 0, 18, 6)
    for z, y in ((D / 2, Y - 60), (-D / 2 - 26, 800)): o.bar((-W / 2, y, z), (W / 2, y, z), 30, 30)
    o.seat(W - 30, D - 20, Y - 40, 140, col='#efe2c4', puff=.25)
    with o.at(0, Y + 260, -D / 2 + 50, rx=-12): o.pad(W - 50, 520, 150, col='#efe2c4', puff=.3)
    with o.optional():
        with o.at(W / 2 - 160, Y + 230, -D / 2 + 160, rx=-30, rz=-10): o.pad(380, 300, 120, col='#f6f1e2', puff=.6)
