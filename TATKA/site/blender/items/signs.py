"""Signs: plaques, hanging signs, cut lettering, street signs."""
from .props import *
from . import core
FONT = 'C:/Windows/Fonts/'; COR, SER, SERB, SAN = (FONT + f for f in ('MTCORSVA.TTF', 'times.ttf', 'timesbd.ttf', 'arialbd.ttf'))
GOLD, IVORY = '#b9a05c', '#e9dfc4'
import os as _os
if not _os.path.exists(COR): COR = FONT + 'timesbi.ttf'
OWN_TEXT = [('Надписът се изработва по ваш текст', 'The lettering is made to your own text')]
def raw(name): return json.load(open(f'{HERE}/traces/{name}.json'))['polys']

@item('sg-plaque', 'd1793', 'signs', 'Табела с адрес и ъглови орнаменти', 'Address plaque with corner ornaments', '7016', wall=1650, view=(-12, 6), note=OWN_TEXT, tex=0.15)
def f(o):
    W = 500; o.box((-W / 2, -W / 2, 0), (W / 2, W / 2, 6))
    for s, b, z, m in ((W, 20, 14, None), (W - 34, 9, 18, '#8a743f'), (W - 56, 12, 12, None), (W - 78, 5, 10, '#8a743f')):
        if m:
            with o.mat('metal', m): frame(o, s, s, b, z, z / 2 + 4)
        else: frame(o, s, s, b, z, z / 2 + 4)
    with o.mat('gloss', '#e9dcae'):
        for y, t in ((86, 'ОБОРИЩЕ  N 63'), (-68, 'OBORISHTE N 63')):
            with o.tf(T(0, y, 8) @ S(.74, 1, 1)): o.text(t, 74, depth=5, font=SER, width=1.12)
    with o.mat('metal', '#a8904e'):
        o.rose((0, 10, 8), 27, 14, 'metal'); o.rose((0, 10, 12), 19, 14, 'metal'); o.lathe([(9, 0), (8, 4), (4, 7), (.1, 8)], (0, 10, 14), (0, 0, 1), 'metal')
        for _ in o.quad():
            with o.at(-203, 203, 8):      # a cast corner: two arms with little leaves, scrolls rolled in between them and a lily on the diagonal
                for F in (lambda x, y: (x, -y), lambda x, y: (y, -x)):
                    m = lambda *P: [F(*p) for p in P]; d = 1 if F(1, 0)[0] else -1; core.strip(o, m((0, 3), (40, 3), (92, 2)), [9, 7, 2], 3, 1, .3)
                    for pts, w in ((((14, 8), (34, 9), (50, 19), (48, 35), (34, 40), (25, 31), (31, 23), (38, 27)), 5), (((44, 10), (60, 8), (70, 14), (66, 22), (58, 19)), 4), (((22, 42), (34, 52), (47, 48), (46, 40)), 4)): o.rod(np.array([(*p, 4) for p in spl(m(*pts))]), w, 5, e='-k')
                    for q, L in ((56, 20), (68, 17), (80, 13)): acan(o, (*F(q, 5), 1), (-28 if d > 0 else -62), L, L * .55, -24 * d, 3, .2, 1)
                for r, L in ((-45, 36), (-16, 27), (-74, 27)): acan(o, (33, -33, 2), r, L, L * .6, (r + 45) * .9, 3, .25, 2)
                o.ball((33, -33, 5), 5); o.ball((7, -7, 4), 6)

@item('sg-hotel', 'd1795', 'signs', 'Висяща табела на кована конзола', 'Hanging sign on a wrought-iron bracket', wall=('side', 2300), view=(16, 4), note=OWN_TEXT, tex=0.2)
def f(o):
    x0, x1, y0, y1 = 150, 800, 0, 420
    o.box((x0, y0, -4), (x1, y1, 4)); 
    with o.at((x0 + x1) / 2, (y0 + y1) / 2): frame(o, x1 - x0 + 16, y1 - y0 + 16, 18, 22)
    for s in (1, -1):
        with o.at((x0 + x1) / 2, 0, s * 4.5, ry=0 if s > 0 else 180):
            with o.mat('gloss', IVORY):
                o.text('Семеен Хотел', 112, (0, 326, 0), 4, font=COR); o.text('Агонцев', 176, (0, 132, 0), 4, font=COR)
                for x in (-90, 0, 90): o.plate([(x + sin(i * pi / 5) * (13 if i % 2 == 0 else 5.4), 232 + cos(i * pi / 5) * (13 if i % 2 == 0 else 5.4)) for i in range(11)], 3)
    # the bracket: a tapering lattice of three bars at the wall and a swept arm
    o.box((0, -300, -50), (10, -270, 50)); o.box((0, 600, -40), (10, 640, 40)); o.bar((8, -300, 0), (8, 640, 0), 16, 30)
    o.rod(spl([(16, -290), (60, -120), (78, 100), (96, 330), (110, 610)]), 14, 14); o.rod(spl([(110, -290), (86, -100), (70, 160), (40, 420), (16, 620)]), 14, 14); o.bar((0, -290, 0), (120, -290, 0), 14, 24); o.bar((0, 610, 0), (118, 610, 0), 14)
    for y in (-150, 50, 250, 450): o.bar((14, y, 0), (92, y, 0), 8)
    o.rod(spl([(-0, 640), (110, 640), (260, 600), (400, 530), (490, 436)]), 16, 14, e='-t'); o.rod(curl(spl([(480, 432), (590, 480), (700, 510), (760, 500)]), 48, 1.2, -1), 12, e='-t'); o.rod(curl(spl([(130, 560), (240, 540), (330, 480), (380, 436)]), 26, 1, 1), 11, e='-t')
    for x, r, s in ((330, 46, 1), (560, 44, 1), (770, 36, 1)): o.rod(curls(spl([(x - 150, -14), (x - 90, -70), (x - 30, -100), (x + 6, -70)]), None, (r, 1.2, 1)), 11, e='-t')
    o.rod(spl([(100, -200), (150, -130), (180, -60), (200, -8)]), 11)
    for y, r in ((430, 26), (330, 24), (120, 24), (30, 24)): o.rod(curl(spl([(98, y - 40), (108, y + 14), (124, y + 26)]), r, 1, -1), 8, e='-t')

@item('sg-oval', 'd1797', 'signs', 'Овална табела върху кована дъга', 'Oval sign on a swept arch', '6005', scene='yard', wall=None, hang=2100, view=(0, 0), note=OWN_TEXT, tex=0.12)
def f(o):
    k = 1.9; X = px(705, 215, k)
    q = np.linspace(0, 360, 97); P = np.array([(cos(rad(a)) * 222 * k * (1 + .035 * cos(rad(a * 6)) * (abs(sin(rad(a))) > .5)), sin(rad(a)) * 92 * k * (1 + .06 * cos(rad(a * 6)))) for a in q]); o.plate(P, 6); o.rod(P, 11, 14)
    for s in (1, -1):
        with o.at(0, 0, s * 4.5, ry=0 if s > 0 else 180):
            with o.mat('gloss', IVORY): o.text('Starobrno', 205, (0, 0, 0), 4, font=SERB, width=.92); o.rod(spl([(-250, 118), (-140, 128), (-20, 108), (70, 130)]), 14, 4, e='tt'); o.rod(spl([(10, -112), (90, -96), (200, -116), (290, -98), (300, -70)]), 14, 4, e='tt')
    a, b = X((78, 100), (1335, 100)); [o.bar((x, 128 * k * 1.7 - 20, 0), (x, -300 * k, 0), 60, 60) for x in (a[0], b[0])]; o.bar((a[0], a[1], 0), (b[0], b[1], 0), 34)
    for _ in o.both():
        o.rod(spl(X((705, 330), (820, 322), (940, 296), (1030, 262), (1068, 232), (1120, 252), (1200, 308), (1280, 390), (1330, 440))), 20, 16); o.rod(curl(spl(X((1330, 195), (1220, 235), (1120, 220), (1030, 170), (985, 160), (960, 195))), 34 * k, .8, 1), 15, e='-t')
        o.rod(spl(X((1330, 170), (1250, 192), (1170, 170), (1112, 128), (1095, 150), (1106, 182))), 14, e='-t'); o.rod(curl(spl(X((1300, 405), (1262, 340), (1262, 270), (1296, 215))), 30 * k, .9, -1), 13, e='-t'); [o.leafat((*X(p)[0], 0), r, 90, 34) for p, r in (((964, 200), 260), ((1106, 176), 280))]

@item('sg-esquere', 'd1799', 'signs', 'Изрязан ръкописен надпис', 'Cut handwritten lettering', '7035', wall=1900, view=(10, 4), note=OWN_TEXT, tex=0.2, patina=('#85888b', .9, .8))
def f(o):
    cutsheet(o, 'sg-esquere', 8, z=16); [o.bar((x, y, 0), (x, y, 14), 8, rnd=True) for x, y in ((-335, 130), (-345, -40), (-185, -42), (-100, -50), (10, -48), (125, -48), (222, -40), (320, -40))]

@item('sg-toscana', 'd1800', 'signs', 'Фирмена табела с релефни букви и две лампи', 'Shop sign with raised letters and two lamps', '8017', wall=2300, view=(-22, -4), note=OWN_TEXT, tex=0.12)
def f(o):
    W, H = 1450, 330; o.box((-W / 2, -H / 2, 20), (W / 2, H / 2, 34)); frame(o, W, H, 26, 40, 22)
    with o.mat('metal', '#a8874f'): o.text('TOSCANA', 250, (0, 0, 44), 16, font=SER, width=1.25); frame(o, W - 90, H - 80, 7, 6, 37)
    for x in (-430, 430):
        o.lathe([(26, 0), (26, 5), (10, 12)], (x, H / 2 + 60, 0), (0, 0, 1)); o.rod(spl([(x, H / 2 + 60, 6), (x, H / 2 + 110, 80), (x, H / 2 + 120, 200), (x, H / 2 + 84, 270)]), 14)
        with o.at(x, H / 2 + 74, 282, rx=30): o.lathe([(14, 34), (34, 26), (40, 0), (58, -36), (54, -36), (34, 0), (10, 22)], seg=o.k.lod(28, 12)); o.bulb((0, -4, 0), 24, True)

@item('sg-block', 'd1801', 'signs', 'Табела за вход на блок', 'Entrance sign for a block of flats', '9010', wall=2300, view=(-14, -4), note=OWN_TEXT, tex=0)
def f(o):
    W, H = 1500, 300; o.box((-W / 2, -H / 2, 12), (W / 2, H / 2, 16)); frame(o, W, H, 8, 14, 8)
    for x in (-W / 2 + 40, W / 2 - 40):
        for y in (-H / 2 + 40, H / 2 - 40): o.lathe([(9, 0), (9, 3), (4, 6), (.1, 6.5)], (x, y, 16), (0, 0, 1)); o.bar((x, y, 0), (x, y, 12), 14)
    with o.mat('gloss', '#17181a'): o.text('Блок', 150, (-480, -14, 18), 4, font=SAN); o.text('108', 250, (-60, 0, 18), 4, font=SAN); o.text('Вход', 150, (340, -14, 18), 4, font=SAN); o.text('А', 250, (610, 0, 18), 4, font=SAN)

@item('sg-street', 'd1802', 'signs', 'Изрязана табела за улица с къдрици', 'Cut street sign with scrolls', wall=1700, view=(10, 5), note=OWN_TEXT, tex=0.12)
def f(o):
    for q in raw('sg-street'):
        big = [h for h in q['holes'] if max(abs(P2(h)[:, 1])) > 95]; o.plate(slim(q['out'], .7 if o.phone else 0), 5, z=12)
    with o.mat('gloss', '#d9cdb6'): o.text('ул. Свиленица', 116, (0, 28, 15), 1.6, font=COR, width=1.02); o.text('№12', 116, (212, -90, 15), 1.6, font=COR)
    for x, y in ((-320, 120), (-320, -60), (320, -130), (150, 40)): o.bar((x, y, 0), (x, y, 10), 10, rnd=True)

@item('sg-cafe', 'd1804', 'signs', 'Стояща табела за кафене', 'Free-standing café sign', scene='yard', view=(-24, 8), note=OWN_TEXT, tex=0.12)
def f(o):
    W, H = 620, 930; y0 = 130
    for _ in o.both():
        o.bar((W / 2, y0, 0), (W / 2, y0 + H, 0), 26)
        with o.at(W / 2, 0, 0, ry=-90): [o.rod(curl(spl([(0, y0 - 6), (s * 70, y0 - 14), (s * 150, y0 - 50), (s * 205, 62), (s * 250, 34)]), 32, .95, s), 20, 14, rnd=False, e='-s') for s in (1, -1)]
    o.bar((-W / 2, y0, 0), (W / 2, y0, 0), 34, rnd=True); o.bar((-W / 2 - 14, y0 + H, 0), (W / 2 + 14, y0 + H, 0), 26)
    w = W / 2 - 15; top = y0 + H - 16; P = np.r_[[(-w, y0 + 22), (w, y0 + 22), (w, top - 150)], spl([(w, top - 150), (w - 40, top - 138), (w - 80, top - 80), (120, top - 12), (0, top), (-120, top - 12), (-w + 80, top - 80), (-w + 40, top - 138), (-w, top - 150)]), [(-w, y0 + 22)]]
    o.plate(P, 6, 'gloss', '#f1efe8'); o.rod(P, 10, 16, corner=30)
    for s in (1, -1):
        with o.at(0, 0, s * 4, ry=0 if s > 0 else 180):
            with o.mat('gloss', '#1c1a19'): o.text('CAFÉ', 74, (0, top - 92, 0), 2, font=SAN)
            with o.mat('gloss', '#5b1d1a'):
                with o.at(0, top - 172, 0, rz=8): o.text('Matinée', 128, (0, 0, 0), 2, font=COR)
            with o.mat('gloss', '#8a6a4a'): o.text('Заповядайте на кафе', 58, (0, top - 370, 0), 2, font=COR); o.hoop(46, 6, 2, at=(0, top - 272, 0)); o.hoop(30, 4, 2, at=(0, top - 272, 0)); o.ball((0, top - 272, 0), 14)
    with o.at(0, y0 + H + 12, 0):
        for _ in o.both(): o.rod(curls(spl([(8, 128), (20, 60), (70, 12), (130, 24), (150, 70)]), (44, 1.2, 1), (38, 1.1, 1)), 13, e='t')
        o.bar((0, 0, 0), (0, 128, 0), 11); o.ball((0, 134, 0), 12)

@item('sg-varosha', 'd1807', 'signs', 'Кована емблема с лента и надпис', 'Forged emblem with a lettered ribbon', wall=2200, view=(10, -4), note=OWN_TEXT, tex=0.35)
def f(o):
    cutsheet(o, 'sg-varosha', 7, z=24); 
    H = 145
    with o.at(0, -262, 34): 
        o.box((-318, -H / 2, -10), (318, H / 2, -2))
        for s in (1, -1): o.lathe([(20, -H / 2 - 8), (26, -H / 2 - 4), (26, H / 2 + 4), (20, H / 2 + 8)], (s * 326, 0, -4))
        with o.mat('metal', GOLD): o.text('ВАРОША', 150, (0, 0, 0), 6, font=SERB, width=1.0)
    [o.bar((x, y, 0), (x, y, 22), 10) for x, y in ((-240, -262), (240, -262), (0, 120))]

@item('sg-bay', 'd1806', 'signs', 'Навес с табела, арка и мрежест парапет', 'Terrace bay with a sign, an arch and a mesh screen', '6005', scene='yard', view=(12, 4), note=OWN_TEXT, tex=0.15)
def f(o):
    W, H = 2400, 2500
    for _ in o.both():
        for d in (0, 90): o.bar((W / 2 + d - 45, 0, 0), (W / 2 + d - 45, H, 0), 42, rnd=True)
        for y in (40, 420, 1050, 1800, 2380): o.box((W / 2 - 74, y, -30), (W / 2 + 74, y + 16, 30))
        o.rod(spl([(W / 2 - 60, 1760), (W / 2 - 160, 1960), (W / 2 - 420, 2140), (520, 2190), (330, 2140), (0, 2075)]), 22, 18); o.rod(curl(spl([(W / 2 - 60, 2180), (W / 2 - 220, 2260), (W / 2 - 420, 2250), (W / 2 - 520, 2300)]), 70, 1.1, -1), 15, e='-t')
        o.rod(curl(spl([(W / 2 - 60, 1250), (W / 2 - 160, 1150), (W / 2 - 420, 1190), (W / 2 - 640, 1290), (380, 1300), (300, 1240)]), 80, 1.1, 1), 15, e='-t')
    o.bar((-W / 2, H - 30, 0), (W / 2, H - 30, 0), 40); o.bar((-W / 2, 1060, 0), (W / 2, 1060, 0), 30); o.bar((-W / 2, 170, 0), (W / 2, 170, 0), 30)
    q = np.linspace(0, 360, 81); P = np.array([(cos(rad(a)) * 360 * (1 + .03 * cos(rad(a * 6)) * (abs(sin(rad(a))) > .5)), 2260 + sin(rad(a)) * 160 * (1 + .06 * cos(rad(a * 6)))) for a in q]); o.plate(P, 6); o.rod(P, 12, 14)
    for s in (1, -1):
        with o.at(0, 2262, s * 4.5, ry=0 if s > 0 else 180):
            with o.mat('gloss', IVORY): o.text('Starobrno', 168, (0, 0, 0), 4, font=SERB, width=.92); o.rod(spl([(-200, 96), (-110, 104), (-16, 88), (56, 106)]), 12, 4, e='tt'); o.rod(spl([(8, -92), (74, -78), (164, -94), (236, -80)]), 12, 4, e='tt')
    n = o.k.lod(46, 26); m = o.k.lod(17, 8); w, y0, y1 = W / 2 - 80, 190, 1045         # the woven screen: diagonal strips
    st = 2 * w / n; ht = y1 - y0
    for d in (1, -1):
        for i in range(-int(ht / st) - 1, n + 1):
            xa = -w + i * st; a, b = (xa, y0), (xa + ht, y1); lo, hi = max(0, -w - xa), min(ht, w - xa)
            if hi - lo > 20: o.k.bar([(A(d * (xa + lo), y0 + lo, d * 2), A(d * (xa + hi), y0 + hi, d * 2), False)], 13, 2.5)
    for i in range(o.k.lod(60, 24)): x = -w + 2 * w * i / (o.k.lod(60, 24) - 1); o.k.curve(np.c_[P2(arc(0, 0, 52, -90, 170, 9)), np.zeros(10)][:, [2, 1, 0]] + A(x, 110, 0), 16, 5, n=(1, 0, 0))

def cloud(o, s=1, back=True):
    """The brewery's oval sign with a waved edge, white letters on both faces; 840 mm wide at s = 1."""
    P = np.array([(cos(rad(a)) * 422 * (1 + .035 * cos(rad(a * 6)) * (abs(sin(rad(a))) > .5)), sin(rad(a)) * 175 * (1 + .06 * cos(rad(a * 6)))) for a in np.linspace(0, 360, 97)])
    with o.tf(S(s, s, 1)):
        o.plate(P, 6); o.rod(P, 11, 14)
        for m in (1, -1) if back else (1,):
            with o.at(0, 0, m * 4.5, ry=0 if m > 0 else 180):
                with o.mat('gloss', IVORY): o.text('Starobrno', 205, (0, 0, 0), 4, font=SERB, width=.92); o.rod(spl([(-250, 118), (-140, 128), (-20, 108), (70, 130)]), 14, 4, e='tt'); o.rod(spl([(10, -112), (90, -96), (200, -116), (290, -98), (300, -70)]), 14, 4, e='tt')
@item('sg-terrace', 'd1798', 'signs', 'Тераса на заведение: табели, арки и ограда', 'Café terrace: signs, arches and a railing', '6005', scene='yard', view=(38, 8), opt='pots', note=OWN_TEXT, tex=0.12, patina=('#2f6f68', 0.45))
def f(o):
    L, H = 2600, 2650; o.k.thrift = True
    def post(x, z):
        for a in (-26, 26):
            for b in (-26, 26): o.bar((x + a, 0, z + b), (x + a, H, z + b), 20)
        for y in (30, 900, 1750, 2050, H - 30): o.box((x - 42, y - 12, z - 42), (x + 42, y + 12, z + 42))
        o.box((x - 70, 0, z - 70), (x + 70, 8, z + 70))
    def arch():      # from x = 0 to L, hanging under the beam
        o.bar((0, H - 10, 0), (L, H - 10, 0), 40, 30); o.bar((0, H - 130, 0), (L, H - 130, 0), 16)
        with o.at(L / 2, 0, 0):
            for _ in o.both():
                o.rod(spl([(0, 2290), (170, 2300), (330, 2345), (560, 2470), (640, 2500), (760, 2440), (940, 2290), (1120, 2120), (L / 2 - 30, 1880)]), 18, 14); o.rod(curl(spl([(L / 2 - 30, 2500), (1080, 2420), (900, 2460), (760, 2530)]), 44, .9, -1), 12, e='-t'); o.rod(curl(spl([(L / 2 - 40, 2060), (1200, 2230), (1210, 2360)]), 50, .95, 1), 12, e='-t'); o.rod(curl(spl([(640, 2500), (540, 2530), (470, 2480)]), 36, .9, 1), 11, e='-t')
    def basket_(x, y, z):
        for i in range(3): a = TAU * i / 3 + .4; o.chain((x, y + 560, z), (x + 170 * cos(a), y + 150, z + 170 * sin(a)), 15, 4)
        with o.at(x, y, z):
            for r, h in ((172, 150), (140, 70), (84, 16)):
                with o.hor(h): o.hoop(r, 7)
            for _ in o.ring(8): o.rod(spl([(172, 150), (156, 96), (120, 44), (60, 6), (0, 0)]), 5)
        if o.rich:      # a lining of straw and moss, plants that hang over the rim
            with o.optional(): o.shade([(20, 6), (74, 12), (134, 58), (166, 146)], (x, y, z), 9, 'wicker', '#b08a4c', seg=o.n(48, 17)); straw(o, (x, y + 118, z), 270, 270, 190, '#c9a761', 3, 40); o.lathe([(150, 132), (.1, 140)], (x, y, z), mat='stone', col='#4a3420'); ivy(o, (x, y + 140, z), 210, 190, 13, int(abs(x)) % 7, '#55753a', 46); bush(o, (x, y + 140, z), 110, 120, 90, 3, '#5f8440', 40)
            return
        with o.optional(): o.lathe([(.1, 8), (70, 14), (130, 60), (160, 140), (.1, 146)], (x, y, z), mat='stone', col='#6b4a2c', seg=o.k.lod(26, 12)); [tuft(o, (x + 70 * cos(a), y + 146, z + 70 * sin(a)), 170, None, o.k.lod(26, 9), '#567a38', i) for i, a in enumerate((0, 2.1, 4.2))]
    post(0, 0); post(-L, 0); post(0, -L)
    with o.at(-L, 0, 0):
        arch()
        with o.at(L / 2, H - 230, 26): cloud(o, .8)
        # the railing: mesh in a frame, two waving bars above, a planter of wide coils in front of it
        with o.at(L / 2, 560): frame(o, L - 110, 800, 30, 20); o.plate(rect(L - 150, 760), 1.2, 'mesh', '#1c4539')
        o.bar((L / 2, 160, 0), (L / 2, 960, 0), 16)
        x = np.linspace(0, 1, 60)
        o.rod(np.c_[56 + (L - 112) * x, 1290 - 270 * np.abs(np.cos(x * TAU)) ** .8], 16, 14); o.rod(np.c_[56 + (L - 112) * x, 1080 + 90 * np.cos(x * TAU * 2)], 13)
        for i in range(5): u = (i + .5) / 5; o.rod(curl(spl([(56 + (L - 112) * u, 970), (80 + (L - 112) * u, 1040), (130 + (L - 112) * u, 1070)]), 26, 1, -1), 9, e='-t')
        m = o.k.lod(44, 20, 44); q = oval(66, 92, o.k.lod(22, 10, 24))[:-1]; sec = o.k.circ(4.5, o.k.lod(6, 3, 6))
        for i in range(m + 1):
            x = 80 + (L - 160) * i / m; o.k.sweep(np.c_[np.full(len(q), x), 72 + q[:, 0], 120 + q[:, 1]], sec, (1, 0, 0), closed=True); o._log([(x, 72, 32), (x, 72, 208)], 9, 9, True)
        for y, z in ((10, 120), (100, 36), (100, 204)): o.bar((60, y, z), (L - 60, y, z), 10)
        basket_(L / 2, 1560, 0); o.bar((L / 2, 2120, 0), (L / 2, 2290, 0), 8, rnd=True)
    with o.at(0, 0, 0, ry=90):
        arch(); basket_(L / 2 - 500, 1560, 0); o.bar((L / 2 - 500, 2120, 0), (L / 2 - 500, 2430, 0), 8, rnd=True)
        with o.at(L / 2, H - 230, 0): o.plate(oval(185, n=o.k.lod(60, 26)), 6); o.hoop(188, 12, 16); [o.plate(oval(160, n=o.k.lod(60, 26)), 2, 'gloss', IVORY, s * 4.5) for s in (1, -1)]
    for i in range(5):      # bars that carry the canvas
        t = (i + .5) / 5; o.bar((-L * t, H + 6, 0), (-L * t, H + 6, -L), 16, 24)
        o.bar((0, H + 6, -L * t), (-L, H + 6, -L * t), 14, 20)
    with o.at(-L / 2, H + 20, -L / 2): o.box((-L / 2 - 60, 0, -L / 2 - 60), (L / 2 + 60, 4, L / 2 + 60), 'cloth', '#efe7d2')
    if o.rich:      # the white edge of the canvas that hangs down on the two open sides, ribbed shades of the lamps under it
        for ry, x0 in ((0, -L), (90, 0)):
            with o.at(0, 0, 0, ry=ry): sheetgrid(o, lambda u, v: (x0 - 62 + u * (L + 124), H + 24 - 62 * v - (14 * abs(sin(u * 40)) if v > .99 else 0), 62 + 5 * sin(u * 31) * v), 160, 5, 3, 'cloth', '#f4efe2', ang=60)
        for x, z in ((-L * .28, -L * .3), (-L * .7, -L * .3), (-L * .28, -L * .7), (-L * .7, -L * .7)):
            o.bar((x, H, z), (x, H - 420, z), 6, rnd=True); a = np.arange(49) * TAU / 48
            o.k.loft([np.c_[x + np.cos(a[:-1]) * r * (1 + .05 * np.cos(a[:-1] * 12) * (r > 40)), np.full(48, H - 420 - h), z + np.sin(a[:-1]) * r * (1 + .05 * np.cos(a[:-1] * 12) * (r > 40))] for r, h in ((16, 0), (30, 12), (120, 60), (176, 120), (190, 160), (188.4, 160), (174.4, 121), (118.8, 61.6), (29, 13.8), (15, 2))], 'steel', 40); o.bulb((x, H - 520, z), 38, dn=True)
        for x, z in ((0, 0), (-L, 0), (0, -L)):      # collars and the turned foot of each post
            for y in (1500, 2300): o.box((x - 40, y - 7, z - 40), (x + 40, y + 7, z + 40))
            for s, t in ((1, 1), (1, -1), (-1, 1), (-1, -1)): o.lathe([(9, 0), (8, 5), (.1, 9)], (x + s * 54, 8, z + t * 54))

@item('sg-canopy', 'd1805', 'signs', 'Навес на заведение с табела и вълнисти клонки', 'Café canopy with a sign and waving branches', '6005', scene='yard', hang=2250, view=(8, -14), note=OWN_TEXT, tex=0.12, patina=('#2f6a66', 0.35))
def f(o):
    k = 4.1; X = px(1385, 1018, k); W, D = 3500, 1700; top = 260
    with o.at(z=20): cloud(o)
    if o.rich:      # the painted face of the sign with its light edge, seen from the street
        with o.at(z=20):
            P = np.array([(cos(rad(a)) * 422 * (1 + .035 * cos(rad(a * 6)) * (abs(sin(rad(a))) > .5)), sin(rad(a)) * 175 * (1 + .06 * cos(rad(a * 6)))) for a in np.linspace(0, 360, 97)]); o.plate(P * .985, 1, 'gloss', '#34344a', 3.6)
            with o.mat('gloss', IVORY): o.rod(np.c_[P * 1.012, np.full(97, 5.)], 9, 6)
    with o.at(z=-6):
        for y, w in ((top, 40), (top - 70, 20)): o.bar((-W / 2, y, 0), (W / 2, y, 0), w, 30)
        for x in (-W / 2, W / 2): o.bar((x, top + 20, 0), (x, -560, 0), 50)
        for s in (1, -1):
            f_ = lambda *P: X(*P) * A(s, 1); o.rod(spl(f_((1385, 1062), (1450, 1058), (1510, 1036), (1575, 1014), (1640, 1030), (1720, 1072), (1810, 1128))), 22, 16)
            for P, r, a in ((((1500, 1040), (1530, 985), (1580, 975), (1620, 995)), 11, -1), (((1575, 1014), (1640, 985), (1700, 1000), (1730, 1030)), 10, -1), (((1800, 975), (1740, 962), (1690, 985), (1660, 970)), 10, 1), (((1800, 1000), (1770, 1030), (1720, 1030), (1690, 1050)), 9, -1), (((1470, 1052), (1500, 1004), (1520, 972)), 9, 1)): o.rod(curl(spl(f_(*P)), r * k, .9, a * s), 13, e='-t')
            for x, y, a in ((1622, 1000, -70), (1734, 1034, -80), (1656, 966, 120), (1520, 966, 70)): o.leafat((*f_((x, y))[0], 4), a if s > 0 else 180 - a, 96, 36, curl=.4)
    Y = lambda t: top + 24 + 150 * sin(t * pi * .55); z = np.linspace(0, 1, 13)
    for i in range(8): x = -W / 2 + W * i / 7; o.rod([(x, Y(t), -D * t) for t in z], 26, 16, n=(1, 0, 0))
    for t in (.2, .42, .64, .86, 1): o.bar((-W / 2, Y(t), -D * t), (W / 2, Y(t), -D * t), 16, 20)
    sheetgrid(o, lambda u, v: ((u - .5) * (W + 80), Y(v) + 18, -D * v + 30 * (1 - v)), o.k.lod(14, 7), o.k.lod(16, 8), 3, 'cloth', '#efe5cc')
    o.box((-W / 2 - 40, top + 8, 26), (W / 2 + 40, top + 110, 32), 'cloth', '#f7f3e8')
