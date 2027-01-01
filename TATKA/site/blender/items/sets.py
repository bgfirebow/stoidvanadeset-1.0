"""Tables sold with their chairs or stools (Маси със столове): the whole set is one design."""
from .core import *
from .seating import side, rim, straps, round_legs

def heartchair(o, Y=455, r=200):
    with o.hor(Y - 8): o.hoop(r, 5, 24)
    with o.hor(Y - 78): o.hoop(r - 6, 10)
    o.seat(2 * r + 26, 2 * r + 26, Y + 2, 86, col='#e9dfcf', round_=True, puff=.2, cord='#cfc2ac')
    for a in (45, 135): 
        for i in o.ring(1, a): o.rod(spl([(r - 2, Y - 4), (r + 2, Y - 120), (r + 18, 230), (r + 48, 6)]), 14); o.lathe([(7, 22), (9, 14), (17, 8), (18, 2), (15, 0)][::-1], (r + 48, 0, 0))
    for s in (1, -1):      # the back legs run on into the heart
        o.rod(spl([(s * 104, Y + 20, -r + 24), (s * 112, Y - 60, -r + 24), (s * 130, 240, -r - 2), (s * 158, 6, -r - 46)]), 14); o.lathe([(7, 22), (9, 14), (17, 8), (18, 2), (15, 0)][::-1], (s * 158, 0, -r - 46))
    with o.at(0, Y + 18, -r + 24, rx=-10):
        H = spl([(0, 372), (38, 414), (95, 434), (154, 420), (190, 368), (195, 310), (184, 225), (142, 90), (104, 0)]); o.rod(np.r_[mir(H)[::-1], H[1:]], 14, corner=30)
        P = spl([(70, 330), (61, 345), (80, 358), (93, 329), (69, 300), (34, 307), (28, 350), (57, 392), (107, 410), (152, 392), (163, 326), (142, 254), (84, 180), (0, 124), (-47, 130), (-88, 108), (-104, 70), (-88, 38), (-58, 32), (-45, 54), (-61, 72), (-71, 61)])
        for s in (1, -1): o.rod(np.c_[P * A(s, 1), np.full(len(P), s * 3.)], 9, e='k')

@item('ts-hearts', 'd0546', 'tables', 'Бистро комплект: кръгла стъклена маса и два стола със сърца', 'Bistro set: round glass table and two heart-back chairs', view=(0, 16), tex=0.1)
def f(o):
    with o.hor(728): o.hoop(402, 6, 30)
    with o.hor(716): o.hoop(394, 12)
    o.top(398, 730, 10)
    for i in o.ring(4, 45): o.rod(spl([(398, 726), (393, 672), (368, 624), (318, 600), (252, 584), (204, 556), (171, 500), (160, 440), (160, 360), (170, 300), (200, 258), (262, 238), (322, 224), (354, 186), (362, 120), (362, 4)]), 16); o.lathe([(8, 24), (10, 16), (19, 9), (20, 2), (17, 0)][::-1], (362, 0, 0))
    for y in (500, 330):
        with o.hor(y): o.hoop(153, 5, 22)
    for x, a in ((-720, 68), (720, -68)):
        with o.at(x, 0, 120, ry=a): heartchair(o)

def medal(o, r=24, w=7):
    """The cast quatrefoil in the middle of the crosses: four linked rings with a smaller one in the centre."""
    for a in range(4): o.hoop(r * .72, w, at=(cos(rad(45 + 90 * a)) * r * .74, sin(rad(45 + 90 * a)) * r * .74, (a % 2) * 2 - 1))
    o.hoop(r * .42, w * .85); o.hoop(r * 1.42, w * .8)

def barstool(o, W=420, Y=760, H=1150):
    o.seat(W + 20, W + 20, Y + 10, 74, col='#f0e8dc', puff=.45, r=70); h = W / 2
    for z in (h, -h): o.bar((-h, Y - 6, z), (h, Y - 6, z), 20, 14)
    for x in (-h, h): o.bar((x, Y - 6, -h), (x, Y - 6, h), 18, 12)
    for x in (1, -1):
        o.bar((x * h, 24, h), (x * h, Y + 6, h), 21, rnd=True); o.rod(spl([(x * h, 20, -h - 26), (x * h, 210, -h - 20), (x * h, 360, -h + 10), (x * h, 470, -h + 34), (x * h, 590, -h + 26), (x * h, 700, -h), (x * h, Y + 40, -h - 6), (x * h, H - 120, -h - 34), (x * h, H, -h - 62)]), 21)
        o.ball((x * h, 16, h), 17); o.ball((x * h, 16, -h - 26), 17); o.ball((x * h, H + 10, -h - 64), 16); o.ball((x * h, Y + 8, h), 15)
        for y, z in ((262, h), (Y - 8, h), (262, -h - 10), (Y - 8, -h - 2)): o.lathe([(11, -14), (15, -10), (17, 0), (15, 10), (11, 14)], (x * h, y, z), ang=60)
        o.rod(spl([(x * (h + 4), Y + 96, -h - 12), (x * (h + 10), Y + 44, -h + 30), (x * (h + 12), Y + 6, -h + 130), (x * (h + 10), Y - 8, 0), (x * (h + 4), Y + 2, h)]), 17)      # the low arm that sweeps down along the seat
        o.bar((x * h, 262, -h - 10), (x * h, 262, h), 16, rnd=True)
    o.bar((-h, 590, -h + 26), (h, 590, -h + 26), 15, rnd=True); o.bar((-h, 430, h), (h, 430, h), 15, rnd=True)
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): o.bar((a * h, 262, b * h), (a * 30, 262, b * 30), 13, rnd=True)
    with o.hor(262): medal(o, 26, 8)
    with o.at(0, Y + 74, -h - 22, rx=-10):
        for y in (300,): o.bar((-h, y, 0), (h, y, 0), 16, rnd=True)
        for s in (1, -1): o.bar((s * h, 284, 0), (s * 30, 168, 0), 12, rnd=True); o.bar((s * h, 30, 0), (s * 30, 128, 0), 12, rnd=True)
        with o.at(0, 148, 0): medal(o, 30, 8)

@item('ts-bar', 'd0552', 'tables', 'Бар комплект: висока маса с мраморен плот и два бар стола', 'Bar set: tall table with a marble top and two bar stools', '8017', view=(0, 12), tex=0.8, patina=('#8a4a36', .6, .7))
def f(o):
    o.top(390, 1060, 34, mat='stone', col='#ece5d4')
    with o.hor(1020): o.hoop(215, 14)
    for i in o.ring(4, 45):
        o.rod(spl([(226, 1024), (196, 990), (160, 930), (148, 880), (143, 740), (145, 560), (142, 380), (146, 290), (160, 226), (196, 150), (234, 84), (252, 22)]), 24); o.ball((253, 16, 0), 18, 16)
        for y, r in ((886, 148), (268, 150)): o.lathe([(13, -20), (19, -15), (21, -6), (20, 6), (18, 15), (13, 20)], (r, y, 0), ang=60); o.bar((52, y, 0), (r, y, 0), 15, rnd=True)
    for y in (886, 268):
        with o.hor(y): medal(o, 30, 10)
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
