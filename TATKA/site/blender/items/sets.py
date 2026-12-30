"""Tables sold with their chairs or stools (Маси със столове): the whole set is one design."""
from .core import *
from .seating import side, rim, straps, round_legs

def heartchair(o, Y=455, r=200):
    with o.hor(Y - 6): o.hoop(r, 16)
    with o.hor(Y - 120): o.hoop(r - 22, 10)
    o.seat(2 * r + 30, 2 * r + 30, Y, 80, col='#efe8d6', round_=True, puff=.4)
    for i in o.ring(4, 45): o.rod(spl([(r - 10, Y - 10), (r + 4, Y - 160), (r + 30, 230), (r + 56, 10)]), 15); o.foot(r + 56, 0, 13, 8)
    with o.at(0, Y, -r + 30, rx=-9):
        for s in (1, -1):
            o.rod(spl([(s * 6, 20), (s * 70, 150), (s * 150, 290), (s * 176, 400), (s * 140, 480), (s * 76, 490), (s * 24, 440), (0, 380)]), 13)
            o.rod(curl(spl([(s * 6, 380), (s * 40, 330), (s * 86, 340), (s * 96, 390), (s * 66, 420)]), 26, 1.25, s), 10, e='-t')
            o.rod(curl(spl([(s * 6, 60), (s * 36, 130), (s * 90, 150), (s * 106, 110)]), 24, 1.2, -s), 10, e='-t')
        o.band((0, 380, 0), 12, 16, 10); o.bar((0, 20, 0), (0, -30, 0), 14, rnd=True)

@item('ts-hearts', 'd0546', 'tables', 'Бистро комплект: кръгла стъклена маса и два стола със сърца', 'Bistro set: round glass table and two heart-back chairs', view=(0, 16), tex=0.2)
def f(o):
    o.top(420, 742, 10)
    with o.hor(728): o.hoop(408, 16)
    for i in o.ring(4, 45):
        o.rod(spl([(406, 726), (360, 690), (220, 640), (150, 590), (150, 520), (168, 430), (200, 300), (250, 140), (272, 16)]), 16); o.foot(272, 0, 14, 8)
        o.rod(curl(spl([(150, 560), (110, 620), (60, 640), (34, 610)]), 22, 1.2, 1), 11, e='-t')
    for y in (470, 330):
        with o.hor(y): o.hoop(150, 13)
    o.bar((0, 300, 0), (0, 700, 0), 14, rnd=True)
    for x, a in ((-720, 68), (720, -68)):
        with o.at(x, 0, 120, ry=a): heartchair(o)

def barstool(o, W=420, Y=760, H=1150):
    rim(o, W, W, Y, 22, 14); o.seat(W + 20, W + 20, Y + 8, 70, col='#efeadf', puff=.35)
    for x in (1, -1):
        for z in (1, -1):
            top = H if z < 0 else Y; o.rod(spl([(x * W / 2, 30, z * W / 2), (x * (W / 2 + 6), 300, z * (W / 2 + 4)), (x * W / 2, Y * .7, z * W / 2), (x * W / 2, top, z * W / 2)]), 20); o.ball((x * W / 2, 18, z * W / 2), 17)
            if z < 0: o.ball((x * W / 2, H + 18, z * W / 2), 15)
            for y in (300, Y - 40): o.lathe([(13, -8), (16, -5), (16, 5), (13, 8)], (x * W / 2, y, z * W / 2))
    with o.hor(300): o.rod(rect(W, W), 16)
    with o.at(0, 0, -W / 2):
        for y in (H - 30, Y + 140): o.bar((-W / 2, y, 0), (W / 2, y, 0), 16)
        for s in (1, -1): o.bar((s * (W / 2 - 10), Y + 150, 0), (s * 30, (Y + 150 + H - 40) / 2, 0), 12); o.bar((s * (W / 2 - 10), H - 40, 0), (s * 30, (Y + 150 + H - 40) / 2, 0), 12)
        c = (Y + 150 + H - 40) / 2
        for a in (90, 210, 330): o.hoop(22, 7, at=(cos(rad(a)) * 18, c + sin(rad(a)) * 18, 2))

@item('ts-bar', 'd0552', 'tables', 'Бар комплект: висока маса с мраморен плот и два бар стола', 'Bar set: tall table with a marble top and two bar stools', '8017', view=(0, 12), tex=0.4, patina=('#a8683a', .5))
def f(o):
    o.top(390, 1060, 30, mat='stone', col='#ece5d4')
    with o.hor(1015): o.hoop(300, 16)
    for i in o.ring(4, 45):
        o.rod(spl([(300, 1015), (150, 960), (120, 860), (120, 300), (150, 160), (230, 60), (290, 10)]), 22); o.ball((292, 14, 0), 17)
        for y in (860, 180): o.lathe([(16, -12), (22, -8), (22, 8), (16, 12)], (120 if y > 500 else 140, y, 0))
    for y in (860, 180):
        with o.hor(y): o.hoop(118 if y > 500 else 138, 14)
    o.rose((0, 870, 0), 36, 8, n=(0, 1, 0))
    for x, a in ((-760, 60), (760, -60)):
        with o.at(x, 0, 120, ry=a): barstool(o)

def curulechair(o, W=440, D=440, Y=450):
    rim(o, W, D, Y, 16, 12); straps(o, W - 20, D - 20, Y + 2, 8, 0, 34, 3)
    for s in (1, -1):
        with side(o, s * W / 2):
            for k in (1, -1): o.rod(spl([(k * D / 2, Y), (k * D * .38, Y - 120), (0, Y * .48), (-k * D * .38, 120), (-k * D / 2 - 20, 0)]), 16)
            o.band((0, Y * .48, 0), 14, 20, 12)
            o.rod(spl([(-D / 2, Y), (-D / 2 - 10, 700), (-D / 2 - 30, 1000)]), 16); o.ball((-D / 2 - 30, 1012, 0), 13)
    with o.at(0, 0, -D / 2 - 20):
        for y in (980, 760): o.bar((-W / 2, y, 0), (W / 2, y, 0), 12)
        for s in (1, -1): o.bar((s * (W / 2 - 10), 770, 0), (-s * 26, 862, 0), 10); o.bar((s * (W / 2 - 10), 970, 0), (-s * 26, 878, 0), 10)
        o.hoop(26, 8, at=(0, 870, 0))
    with o.hor(Y * .48): o.bar((-W / 2, 0, 0), (W / 2, 0, 0), 14, rnd=True) if False else o.bar((-W / 2, Y * .48, 0), (W / 2, Y * .48, 0), 14, rnd=True)

@item('ts-curule', 'd0549', 'tables', 'Трапезен комплект: стъклена маса на кръстосани дъги и столове', 'Dining set: glass table on crossed arcs with matching chairs', '6005', view=(-24, 14), tex=0.3)
def f(o):
    L, D = 1600, 900; o.top((L, D, 4), 762, 12)
    for x in (-560, 560):
        with side(o, x):
            for k in (1, -1): o.rod(spl([(k * 330, 740), (k * 250, 560), (0, 330), (-k * 250, 130), (-k * 380, 0)]), 26, 18)
            o.bar((-330, 740, 0), (330, 740, 0), 26, 14); o.band((0, 330, 0), 30, 34, 22); [o.foot(k * 380, 0, 18, 10) for k in (1, -1)]
    o.bar((-560, 330, 0), (560, 330, 0), 24, rnd=True)
    for s in (1, -1): o.rod(curls(spl([(s * 200, 330), (s * 300, 400), (s * 400, 380), (s * 470, 340)]), (24, 1.1, -s), (24, 1.1, s)), 11, e='t')
    for x, z, a in ((-380, -720, 0), (380, -720, 0), (980, 0, -90)):
        with o.at(x, 0, z, ry=a): curulechair(o)
