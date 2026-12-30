"""More for the hall, the kitchen and the hearth: magazine racks, pot racks, a clothes rail, andirons, log holders, fireplace screens."""
from .core import *
from .props import *
from .fireplace import net, wings

# ---- loose things that may stand or hang on them ---------------------------------------------------------------------------------------
def pan(o, at, r=95, h=70, L=170, col='#b9bdc0', turn=0, lean=0):
    """A pot or pan hanging by the eye of its handle at `at`; its open side towards the viewer."""
    with o.at(*at, ry=turn, rz=lean):
        with o.mat('gloss', '#2a2a2c'): o.hoop(9, 5, at=(0, -9, 0)); o.rod(spl([(0, -18, 0), (0, -L * .6, 5), (0, -L, 2)]), 17, 5)
        o.lathe([(.1, -h / 2), (r * .86, -h / 2), (r * .95, -h / 2 + 8), (r, h / 2 - 3), (r + 3, h / 2), (r - 1, h / 2), (r - 4, h / 2 - 5), (r * .93, -h / 2 + 11), (r * .84, -h / 2 + 4), (.1, -h / 2 + 4)], (0, -L - r + 6, 0), (0, 0, 1), 'metal', col, o.n(44, 18), 40)
        with o.mat('gloss', '#2a2a2c'): [o.ball((x, -L + 14, 4), 3.4) for x in (-5, 5)]
def shook(o, at, h=60, w=5, turn=0, r=11):
    """An S-shaped pot hook lying over a bar at `at`; what hangs on it hangs at y - h."""
    with o.at(*at, ry=turn): o.rod(np.r_[arc(-r * .6, 0, r * .6, 200, 0, 8), [(0, -h + r)], arc(r, -h + r, r, 180, 372, 12)], w, e='-k')
def press(o, at, w, h, d, tilt, cols):
    """Magazines leaning in a rack."""
    with o.at(*at, rx=tilt):
        z = 0
        for i, c in enumerate(cols): t = d / len(cols); q = i % 3 * 9; o.box((-w / 2 + q, 0, z), (w / 2 + q - 14, h - q * 2, z + t - 1.5), 'cloth', c, 1); o.box((-w / 2 + q + 3, 3, z + 1.2), (w / 2 + q - 11.5, h - q * 2 - 2, z + t - 2.6), 'cloth', '#efece4', .3); z += t
def garment(o, at, w, L, col, turn=70, sleeve=0, flare=1.1, seed=1):
    """Clothes on a wooden hanger that hangs on a rail at `at`."""
    g = np.random.RandomState(seed)
    with o.at(*at, ry=turn):
        with o.mat('metal', '#c9ccd0'): o.rod(np.r_[arc(0, 10, 12, 200, -60, 12), [(0, -22), (0, -44)]], 3.4)
        with o.mat('wood', '#8a5f3a'): o.rod(spl([(-w * .46, -92, 0), (-w * .25, -62, 0), (0, -44, 0), (w * .25, -62, 0), (w * .46, -92, 0)]), 16, 11, e='k')
        nu, nv = o.n((48, 16), (26, 9)); ph = g.rand(4) * 6
        def ring(t):
            y = -66 - (L - 66) * t; top = min(1, t / .07); a = w * (.17 + .33 * top ** .6) * (1 + (flare - 1) * max(0, t - .15) - .10 * sin(pi * min(1, t * 1.8))); b = 24 + 34 * min(1, t * 3); q = np.arange(nu) * TAU / nu; f = 9 * min(1, t * 1.6) * (np.sin(q * 5 + ph[0]) + .6 * np.sin(q * 9 + ph[1] + t * 2)); c, s = np.cos(q), np.sin(q)
            return np.c_[c * (a + f * .5), y - 26 * np.abs(c) ** 2 * (1 - top) - (0 if t else 12 * (np.abs(c) < .4)), s * (b + f)]
        o.k.loft([ring(t) for t in np.r_[0, .02, .045, .08, np.linspace(.13, 1, nv)]], 'cloth', 60, col, caps=False); o.k.loft([ring(t)[::-1] * A(.985, 1, .95) for t in np.r_[.02, .08, np.linspace(.13, 1, nv)]], 'cloth', 60, np.array(lin(col)) * .7, caps=False)
        if sleeve:
            for s in (1, -1):
                P = res(spl([(s * w * .44, -96), (s * w * .53, -190), (s * w * .55, -300), (s * w * .52, -96 - sleeve)]), nv); m = o.n(16, 8); q = np.arange(m) * TAU / m; R_ = [np.c_[x + np.cos(q) * (46 - 16 * i / nv) , np.full(m, y) + s * np.cos(q) * 10 * (i < 2) * -2, np.sin(q) * (34 - 8 * i / nv) + 6 * sin(i * .8)] for i, (x, y) in enumerate(P)]; o.k.loft(R_, 'cloth', 60, col)
def moulded(o, W, D, y, T_=30, mat='wood', col='#4a2e20', z=0, back=True):
    """A top with a moulded edge; its upper face at y."""
    f = lambda e, h: np.c_[rect(W - 2 * e, D - 2 * e)[:-1][:, 0], np.full(4, h), rect(W - 2 * e, D - 2 * e)[:-1][:, 1] + z]
    prof = [(16, 0), (12, .04), (12, .22), (7, .30), (4, .44), (3, .56), (0, .60), (0, .92), (2, 1)] if o.k.fine else [(16, 0), (12, .25), (0, .6), (0, 1)]
    o.k.loft([f(e, y - T_ + T_ * h) for e, h in prof], mat, 30, col)

# ---- hall and kitchen ------------------------------------------------------------------------------------------------------------------
@item('h-press', 'd0049', 'hooks', 'Стойка за списания с дървен плот', 'Magazine stand with a wooden shelf', view=(26, 12), opt='decor', tex=.4)
def f(o):
    W, H, yb = 400, 900, 150
    for s in (1, -1):
        x = s * W / 2; o.bar((x, yb, 0), (x, 745, 0), 17, twist=9); o.bar((x, 740, 0), (x, H - 34, 0), 16, rnd=True); o.lathe([(8, -44), (13, -38), (13, -30), (8, -24), (9, -17), (17, -8), (19, 2), (16, 13), (8, 19), (.1, 20)], (x, H - 16, 0)); o.lathe([(8, -8), (13, -4), (13, 4), (8, 8)], (x, 742, 0))
        with o.at(x, 0, 0, ry=90): o.hoop(38, 8, at=(0, 802, 0), ry=62); [o.rod(spl([(0, yb + 14), (t * 44, yb - 4), (t * 86, 84), (t * 118, 9)]), 16, e='-f') for t in (1, -1)]
        for z in (42, -42): o.lathe([(.1, 0), (22, 0), (23, 4), (18, 10), (9, 13)], (x, 0, z / 42 * 124))
    for z in (-56, 56): o.bar((-W / 2, yb, z), (W / 2, yb, z), 12, rnd=True)
    for s in (1, -1): o.bar((s * W / 2, yb, -56), (s * W / 2, yb, 56), 12, rnd=True)
    for i in range(6): x = -W / 2 + W * (i + 1) / 7; o.bar((x, yb, -56), (x, yb, 56), 16, 5, n=(0, 1, 0))
    for q in (0, 180):      # the two leaning sides
        with o.at(0, 0, 0, ry=q), o.at(0, yb, 56, rx=17):
            w, h = W - 26, 286; o.rod([(-w / 2, 0), (-w / 2 - 6, h), (w / 2 + 6, h), (w / 2, 0)], 11, corner=20)
            for t in (1, -1):
                o.rod(curls(spl([(t * 52, h - 74), (t * 88, h - 26), (t * 140, h - 34), (t * 150, h - 92), (t * 96, h - 142), (t * 34, h - 186), (t * 40, h - 246), (t * 96, h - 258)]), (30, 1.2, t), (30, 1.25, t)), 9.5, e='t')
                o.rod(curls(spl([(t * 162, h - 150), (t * 128, h - 196), (t * 150, h - 244)]), (16, 1.2, t), (14, 1.1, -t)), 8, e='t'); o.rod(curl(spl([(t * 5, h - 8), (t * 12, h - 52), (t * 34, h - 86)]), 17, 1.25, -t), 8.5, e='-t')
            o.box((-9, h - 96, -6), (9, h - 82, 7))
    moulded(o, W + 60, 236, 832, 24, col='#5a3320'); [o.bar((x, 802, -88), (x, 802, 88), 20, 6, n=(0, 1, 0)) for x in (-W / 2, W / 2)]
    with o.optional(): press(o, (0, yb + 8, -46), 270, 330, 30, -11, ('#a83a2c', '#2f5f7a', '#d9b24a')); press(o, (10, yb + 8, 14), 262, 312, 34, 9, ('#3f6b4a', '#e8e0d0', '#7a3a5a')); mug(o, (110, 832, 10)); openbook(o, (-60, 832, 6), 240, 170, 8)

@item('h-sling', 'd0055', 'hooks', 'Поставка за списания с платнено легло', 'Magazine holder with a canvas sling', view=(40, 16), opt='decor', color='7016', tex=.2)
def f(o):
    L, r, yc = 430, 150, 400; leg = spl([(192, 5), (176, 9), (160, 44), (134, 130), (124, 210), (134, 300), (r, yc)]); P = np.r_[leg, arc(0, yc, r, 0, 180, 26)[1:], (leg * A(-1, 1))[::-1][1:]]
    for s in (1, -1):
        with o.at(s * L / 2, 0, 0, ry=90): o.rod(P, 6, 30, corner=60); [o.box((t * 176 if t > 0 else -214, 0, -17), (214 if t > 0 else -176, 7, 17)) for t in (1, -1)]
        for t in (1, -1): o.box((s * L / 2 - 13, yc - 24, t * 138 - 9), (s * L / 2 + 13, yc + 2, t * 138 + 9)); o.lathe([(7, 0), (7, 4), (4, 6), (.1, 6)], (s * (L / 2 + 14), yc - 11, t * 138), (s, 0, 0))
    for t in (1, -1): o.bar((-L / 2, yc - 11, t * 138), (L / 2, yc - 11, t * 138), 11, rnd=True); o.bar((-L / 2, 200, t * 122), (L / 2, 200, t * 122), 9, rnd=True)
    S_ = spl([(-139, yc - 4), (-139, yc - 20), (-137, 300), (-112, 200), (-60, 152), (0, 140), (60, 152), (112, 200), (137, 300), (139, yc - 20), (139, yc - 4)])
    with o.at(0, 0, 0, ry=90): sling(o, S_, L - 40, 3.5, col='#6fa592', sag=3)
    for t in (1, -1):
        with o.mat('cloth', '#5e9582'): o.bar((-L / 2 + 20, yc - 11, t * 138), (L / 2 - 20, yc - 11, t * 138), 28, rnd=True)      # the hem that runs over the rod
        o.box((-L / 2 + 22, yc - 34, t * 142 - 2), (L / 2 - 22, yc - 31, t * 142 + 2), 'cloth', '#4d7d6c', .5)
    with o.optional(): press(o, (30, 156, -40), 290, 250, 40, -14, ('#e8e4da', '#b8402e', '#d8d2c4', '#31506a')); press(o, (-20, 156, 22), 280, 230, 34, 12, ('#f0ece2', '#5a4a7a', '#c9a14a'))

@item('h-oval', 'd0089', 'hooks', 'Окачена релса за тенджери с два овала', 'Hanging pot rail of two ovals', hang=1650, view=(-40, -6), opt='pans', tex=.2)
def f(o):
    W, D, h = 640, 250, 46; lp = lambda x, y, z: [(a + x, y, b + z) for a, b in rect(W, D, D / 2 - 1, o.n(18, 8))]
    LO, UP = (-70, 70, 34), (70, 140, -34)
    for c in (LO, UP): o.rod(lp(*c), 6, h, n=(0, 1, 0), corner=70)
    for s, c in ((-1, LO), (1, UP)):      # each strap comes down and sweeps out to the end of its oval
        e = c[0] + s * W / 2; o.rod(spl([(s * 95, 470), (s * 95, 330), (s * 97, 250), (s * 118, c[1] + 62), (s * 190, c[1] + 14), (e - s * 70, c[1] + 2), (e - s * 4, c[1])]) @ A([1, 0, 0], [0, 1, 0]) + A(0, 0, c[2] * .5), 6, 50); o.bar((s * 95, LO[1], LO[2] + D / 2), (s * 95, LO[1], LO[2] - D / 2), 6, 30); o.bar((s * 95, UP[1], UP[2] + D / 2), (s * 95, UP[1], UP[2] - D / 2), 6, 30)
        z = c[2] * .5
        for y in (250, 285, 440): o.lathe([(7, 0), (6.4, 2.6), (.1, 4)], (s * 95, y, z + 3), (0, 0, 1))
        o.hoop(9, 4, at=(s * 95, 458, z)); 
        with o.at(s * 95, 462, z, ry=90): o.rod(np.r_[arc(10, 0, 10, 340, 170, 10), [(0, 52)], arc(-10, 60, 10, 0, 190, 10)], 7, e='k'); o.rod(np.r_[arc(-10, 70, 10, 200, 380, 10), [(0, 130)]], 7, e='k-'); o.bar((0, 128, 0), (0, 250, 0), 7, rnd=True)
        o.lathe([(26, 0), (26, 3), (18, 9), (6, 13)][::-1], (s * 95, 700, z)); 
    H_ = [(-250, LO, 1), (-90, LO, 1), (110, LO, 1), (20, UP, 1), (250, UP, 1), (-200, LO, -1), (60, UP, -1), (330, UP, 0)]
    for i, (x, c, t) in enumerate(H_): shook(o, (x, c[1] + h / 2 + 3, c[2] + t * D / 2) if t else (c[0] + W / 2, c[1] + h / 2 + 3, c[2]), 104, 5.5, 90 if t else 0)
    with o.optional():
        pan(o, (-250, LO[1] - 76, LO[2] + D / 2 + 8), 96, 92, 60, '#b8bcc0', 24, 6); pan(o, (-90, LO[1] - 76, LO[2] + D / 2 + 8), 100, 74, 190, '#c9855c', 32, -8); pan(o, (250, UP[1] - 76, UP[2] + D / 2 + 8), 84, 60, 150, '#c2c5c8', -20, 4)
        with o.at(396, UP[1] - 78, UP[2], ry=10), o.mat('metal', '#c9ccd0'):      # a whisk and a ladle
            o.bar((0, 0, 0), (0, -120, 0), 9, rnd=True); [o.rod([(0, -120, 0), *spl([(cos(a) * 12, -150, sin(a) * 12), (cos(a) * 30, -230, sin(a) * 30), (cos(a) * 20, -272, sin(a) * 20), (0, -284, 0)])], 2.2) for a in np.arange(o.n(10, 6)) * TAU / o.n(10, 6)]
        with o.at(110, LO[1] - 76, LO[2] + D / 2 + 8, ry=-30), o.mat('metal', '#c9ccd0'): o.rod(spl([(0, 0, 0), (0, -120, 6), (0, -220, 0)]), 13, 4); o.lathe([(.1, -26), (22, -20), (33, -4), (35, 6), (33, 6), (30, -3), (20, -17), (.1, -23)], (0, -240, 14), (0, .35, 1))

@item('h-knot', 'd0090', 'hooks', 'Окачена решетка за тенджери с плетеница', 'Hanging pot rack with a knotwork centre', hang=1500, view=(42, 22), opt='pans', color='8017', tex=.3)
def f(o):
    W, y0, y1 = 640, 90, 150
    for y in (y0, y1):
        with o.hor(y): o.rod(rect(W, W), 12, 12, corner=20)
    for _ in o.ring(4):
        for t in (-1, 0, 1):
            with o.at(W / 2, 0, t * 200): o.bar((0, y0, 0), (0, y1, 0), 9, rnd=True); o.rod(np.r_[[(0, y0)], [(0, 34)], arc(24, 24, 24, 180, 372, 14)], 8, e='-k'); o.ball((0, y1, 0), 8)
        with o.at(W / 2, 0, W / 2): o.bar((0, y0, 0), (0, y1, 0), 12)
    lp = rect(330, 40, 19.9, o.n(10, 5)); wv = lambda x, s: 4.4 * s * cos(x / 27. * pi) * (abs(x) < 96)
    with o.hor(y0):      # three long loops each way, woven over and under one another
        for a, s in ((0, 1), (90, -1)):
            with o.at(0, 0, 0, rz=a):
                for j in (-1, 0, 1): L = res(np.r_[lp, lp[:1]], o.n(110, 50)); o.rod([(x, y + j * 54, wv(x, s if (round((y + j * 54) / 27) % 2) else -s)) for x, y in L], 9, corner=60)
                for j in (-27, 27): [o.bar((t * 160, j * 2, 0), (t * W / 2, j * 2, 0), 9, rnd=True) for t in (1, -1)]
                for t in (1, -1): [o.rod(curl(spl([(t * 166, u * 54), (t * 178, u * 66), (t * 176, u * 82)]), 12, 1.2, t * u), 7, e='-t') for u in (1, -1)]
        for a in (45, 135, 225, 315):
            with o.at(0, 0, 0, rz=a): o.rod(oval(64, 40) + A(178, 0), 9); o.bar((242, 0, 0), (W / 2 * 1.4142 - 8, 0, 0), 9, rnd=True); o.ball((114, 0, 0), 9)
    top_ = 640
    for a in (1, -1):
        for b in (1, -1): o.hoop(11, 5, at=(a * W / 2, y1 + 14, b * W / 2)); o.chain((a * W / 2, y1 + 22, b * W / 2), (a * 14, top_ - 14, b * 14), 11, 4.2)
    o.hoop(24, 8, at=(0, top_, 0)); o.rod(np.r_[arc(0, top_ + 34, 14, -100, 90, 10), spl([(0, top_ + 48), (-12, top_ + 60), (0, top_ + 80), (0, top_ + 120)])[1:]], 8, e='k-'); o.lathe([(6, 0), (18, 4), (26, 10), (26, 13)], (0, top_ + 112, 0))
    with o.optional(): pan(o, (0, 2, W / 2 + 24), 92, 64, 150, '#c9855c', 20); pan(o, (200, 2, W / 2 + 24), 74, 80, 110, '#b9bdc0', -14); pan(o, (W / 2 + 24, 2, 0), 104, 46, 180, '#3a3b3d', 74); pan(o, (-200, 2, W / 2 + 24), 82, 50, 170, '#c2a24a', 28)

@item('h-heart', 'd0073', 'hooks', 'Стояща закачалка за кърпи със сърце', 'Freestanding towel tree with a heart', view=(-16, 8), opt='towel', tex=.2)
def f(o):
    H = 830; o.bar((0, 52, 0), (0, H, 0), 14, rnd=True)
    for s in (1, -1):
        o.rod(curl(spl([(0, H - 4), (s * 22, H + 26), (s * 56, H + 76), (s * 60, H + 118), (s * 34, H + 140)]), 22, .92, s), 11, e='-t')      # the heart
        o.rod(curl(spl([(0, 742), (s * 120, 742), (s * 196, 742)]), 17, .84, s, .85), 11, e='-t'); q = curl(spl([(0, 54), (s * 110, 42), (s * 206, 34)]), 26, .88, -s, .9); o.rod(np.c_[q, np.minimum(1, np.abs(q[:, 0]) / 206) * 74], 14, e='-t')
    with o.at(0, 0, 0, ry=90): o.rod(curl(spl([(0, 54), (110, 42), (186, 34)]), 26, .88, -1, .9), 14, e='-t')
    with o.at(0, 0, 0, ry=-26): [o.rod(curl(spl([(0, 520), (s * 90, 520), (s * 150, 520)]), 15, .84, s, .85), 10, e='-t') for s in (1, -1)]
    with o.at(0, 0, 0, ry=-30): o.rod(curl(spl([(0, 300), (20, 286), (50, 280)]), 15, .8, 1, .85), 10, e='-t')
    for y in (742, 520, 300, 56): o.lathe([(7, -10), (12, -6), (12, 6), (7, 10)], (0, y, 0))
    with o.optional():
        drape(o, -100, 742, 0, 172, 330, '#1f5a4c', 300, 7, '#e6e2d2', 1); drape(o, 102, 742, 0, 172, 270, '#1f5a4c', 250, 7, '#e6e2d2', 2)
        with o.at(0, 0, 0, ry=-26): drape(o, -78, 520, 0, 120, 270, '#1f5a4c', 210, 7, '#e6e2d2', 3)

@item('h-lilies', 'd0110', 'hooks', 'Чифт стенни куки с лилии', 'Pair of wall hooks with scrolled lilies', wall=1600, view=(20, 6), opt='decor', tex=.3)
def f(o):
    X = px(822, 900, .92)
    for i, (dx, dy) in enumerate(((-112, 40), (112, -30))):
        with o.at(dx, dy, 9):
            for s in (1, -1):
                m = lambda *p: X(*p) * A(s, 1); o.rod(curl(spl(m((850, 834), (832, 806), (825, 778), (840, 757), (862, 756), (878, 772))), 15, 1.1, -s), 8, e='-t'); o.rod(curl(spl(m((822, 902), (826, 868), (846, 842), (878, 838), (903, 858))), 21, 1.15, -s), 8.5, e='-t')
            o.rod(X((822, 729), (836, 750), (822, 772), (808, 750), (822, 729)), 7.5, corner=30); o.ball((*X((822, 774))[0], 0), 6)
            [o.ball((*X((822, y))[0], 0), 7) for y in (898,)]
            with o.at(0, 0, 0, ry=-90): o.rod(np.r_[[(0, 2)], spl([(0, -20), (-3, -44)]), arc(15, -62, 17, 180, 340, 12), spl([(32, -66), (37, -44), (44, -34)])[1:]], 8.5, e='-k')
            [o.lathe([(6, 0), (5.4, 2.4), (.1, 4)], (0, y, 4), (0, 0, 1)) for y in (-12,)]; o.bar((0, 2, -9), (0, 2, 0), 7, rnd=True); o.bar((*X((822, 776))[0], -9), (*X((822, 776))[0], 0), 7, rnd=True)
    with o.optional():
        with o.at(-112, 40 - 74, 24):
            with o.mat('cloth', '#2a2622'): [o.rod(spl([(s * 38, -128, z), (s * 14, -50, z * .5), (0, 0, 0)]), 3.4) for s in (1, -1) for z in (16, -16)]
            o.box((-92, -300, -34), (92, -128, 34), 'cloth', '#23211f', 1); o.box((-88, -140, -30), (88, -127, 30), 'cloth', '#3a3733', 1)

@item('h-hall', 'd0122', 'hooks', 'Огледало с рафт и три куки', 'Oval mirror with a shelf and three hooks', wall=1600, view=(22, 6), opt='decor', color='8017', tex=.4)
def f(o):
    X = px(1158, 990, 1.36); xb = 212; mc = X((1158, 810))[0]; ytop = X((0, 668))[0][1]
    moulded(o, 640, 170, ytop + 30, 30, col='#3d2219', z=86)
    for s in (1, -1):
        x = s * xb; o.bar((x, 6, 6), (x, ytop, 6), 28, 7); 
        with o.at(x, 0, 0, ry=-90): o.rod(curl(spl([(6, 20), (6, 0), (10, -8)]), 9, 1.0, 1), 7, 28, e='-s'); o.rod(curls(spl([(146, ytop - 14), (110, ytop - 5), (74, ytop - 26), (46, ytop - 74), (34, ytop - 132), (17, ytop - 168)]), (13, 1.05, 1), (11, 1.0, 1)), 7, 26, e='s'); o.bar((8, ytop - 3), (158, ytop - 3), 6, 26)
        [o.lathe([(6.5, 0), (5.6, 2.8), (.1, 4.4)], (x, y, 9.5), (0, 0, 1)) for y in (30, 96, 150, ytop - 60)]
        o.bar((s * 192, mc[1], 9), (x, mc[1], 9), 22, 6)
    y = X((0, 945))[0][1]; o.bar((-xb - 14, y, 17), (xb + 14, y, 17), 13, rnd=True); [o.lathe([(6, -2), (12, 3), (13, 9), (9, 15), (.1, 17)], (s * (xb + 14), y, 17), (s, 0, 0)) for s in (1, -1)]
    with o.at(mc[0], mc[1], 14): 
        rx, ry = 196, 152; o.rod(oval(rx, ry, 72), 19, 15); beads(o, [(a, b, 9) for a, b in oval(rx + 1, ry + 1, 90)], 3.6, 11); o.rod(np.c_[oval(rx - 11, ry - 11, 72), np.full(73, 3)], 5, 8); pane(o, 2 * rx - 18, 2 * ry - 18, -5, 20, oval_=True)
    for x in (-142, 6, 146):
        with o.at(x, y, 17): o.lathe([(8, -8), (11, -5), (11, 5), (8, 8)], axis=(1, 0, 0)); o.rod(spl([(0, 0, 0), (0, -22, 2), (0, -34, 12)]), 10); 
        with o.at(x, y - 36, 30): o.rod(curl(spl([(0, 4), (-14, -4), (-24, -22)]), 24, 1.45, 1, .3), 9, e='-k')
    with o.optional(): hat(o, (-130, ytop + 30, 86), 118); vase(o, (170, ytop + 30, 80), 170, 44, '#5f7f8a'); photo(o, (50, ytop + 30, 70), 110, 140)

@item('h-wardrobe', 'd0135', 'hooks', 'Стоящ релсов гардероб', 'Freestanding clothes rail', view=(20, 6), opt='decor', color='7016', tex=.2)
def f(o):
    W, H, D = 1000, 1620, 380; r = 46
    for s in (1, -1):
        z = s * D / 2; P = np.r_[spl([(-W / 2 - 46, 7, z + s * 34), (-W / 2 - 24, 14, z + s * 18), (-W / 2 - 5, 60, z + s * 4), (-W / 2, 140, z)]), [(x, y, z) for x, y in np.r_[arc(-W / 2 + r, H - r, r, 180, 90, 8), arc(W / 2 - r, H - r, r, 90, 0, 8)]], spl([(W / 2, 140, z), (W / 2 + 5, 60, z + s * 4), (W / 2 + 24, 14, z + s * 18), (W / 2 + 46, 7, z + s * 34)])]
        o.rod(P, 19, rnd=True, e='f'); o.bar((-W / 2, 150, z), (W / 2, 150, z), 15, rnd=True); o.bar((-W / 2, 205, z), (W / 2, 205, z), 11, rnd=True)
        for x in (-W / 2, W / 2): [o.lathe([(10, -11), (14, -7), (14, 7), (10, 11)], (x, y, z)) for y in (150, 205, H - 60)]
    for i in range(9): x = -W / 2 + W * i / 8 if 0 < i < 8 else (-W / 2 + r) * (1 if i == 0 else -1); o.bar((x, H - 2, -D / 2), (x, H - 2, D / 2), 12, rnd=True)
    for i in range(12): x = -W / 2 + W * (i + .5) / 12; o.bar((x, 150, -D / 2), (x, 150, D / 2), 10, rnd=True)
    for x in (-W / 2, W / 2): o.bar((x, 150, -D / 2), (x, 150, D / 2), 15, rnd=True); o.bar((x, 205, -D / 2), (x, 205, D / 2), 11, rnd=True)
    o.bar((-W / 2 + r, H - 2, 0), (W / 2 - r, H - 2, 0), 16, rnd=True)
    with o.optional():
        garment(o, (-330, H - 6, 0), 400, 900, '#ece6da', 62, 520, 1.05, 1); garment(o, (-150, H - 6, 0), 400, 1250, '#4a1f2c', 66, 0, 1.25, 2); garment(o, (30, H - 6, 0), 400, 760, '#d9cfbf', 64, 520, 1.05, 3); garment(o, (200, H - 6, 0), 440, 800, '#b8916a', 60, 560, 1.02, 4)
        shoebox(o, (-250, 158, 0), '#7a5a3a'); boot(o, (120, 158, -40), 250); boot(o, (230, 158, -40), 250)

# ---- the hearth ------------------------------------------------------------------------------------------------------------------------
@item('f-keys', 'd1322', 'fireplace', 'Чифт пирустии с усукани халки', 'Pair of andirons with twisted ring tops', view=(-18, 12), opt='logs', tex=1)
def f(o):
    X = px(312, 457, 1.12)
    for c in (-190, 190):
        with o.at(c, 0, 0):
            for s in (1, -1):
                m = lambda *p: X(*p) * A(s, 1); o.rod(curl(spl(m((312, 338), (344, 343), (366, 358), (384, 396), (404, 438), (432, 455))), 33, 1.2, s, .34), 11, 36, e='-s')
                o.rod(curls(spl(m((324, 338), (348, 334), (360, 314), (344, 286), (326, 262), (330, 244))), None, (11, 1.3, -s)), 9, 9, e='-t'); o.rod(curl(spl(m((316, 118), (320, 134), (328, 146))), 9, 1.1, s), 8, 13, e='-t')
            y = lambda q: (457 - q) * 1.12
            for (a, w0, d0), (b, w1, d1) in zip([(340, 40, 22), (300, 36, 24), (262, 32, 25)], [(300, 36, 24), (262, 32, 25), (242, 30, 26)]): o.k.loft([[A(p * w / 2, y(q), r * d / 2) for p, r in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for q, w, d in ((a, w0, d0), (b, w1, d1))], ang=35)
            twistbar(o, (0, y(243), 0), (0, y(196), 0), 28, .5); o.k.loft([[A(p * w / 2, y(q), r * d / 2) for p, r in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))] for q, w, d in ((197, 27, 27), (160, 24, 24), (118, 21, 20), (106, 24, 18))], ang=35); o._log([(0, y(340), 0), (0, y(106), 0)], 32, 24, False)
            R_ = spl(X((306, 108), (292, 100), (268, 88), (260, 66), (280, 46), (312, 38), (344, 46), (364, 66), (356, 88), (332, 100), (318, 108))); o.rod(np.c_[R_, np.zeros(len(R_))], 15, 15, twist=o.n(3, 2)); [o.lathe([(12, -5), (15, -2), (15, 2), (12, 5)], (0, y(q), 0)) for q in (112, 156)]
            o.box((-29, y(362), -23), (29, y(326), 23), c=5); [o.box((-31, y(q) - 3.4, -25), (31, y(q) + 3.4, 25), c=2.4) for q in (356, 344, 332)]
            o.rod([(0, y(345), -10), (0, y(345), -450), (0, 0, -450)], 28, 28, n=(1, 0, 0), corner=34)
    logs(o, [(-120, 196, 54), (-250, 194, 50), (-360, 192, 48), (-190, 288, 50), (-300, 284, 46)], 620, along='x')

@item('f-claws', 'd1331', 'fireplace', 'Скара за камина с пепелник и ковани лапи', 'Fireplace grate with an ash pan and forged claws', view=(-26, 26), opt='logs', tex=.5)
def f(o):
    W, y = 640, 170
    for z, h, w in ((150, y - 14, 20), (-60, y - 14, 20), (-196, y + 74, 20)): o.bar((-W / 2 - 30, h, z), (W / 2 + 30, h, z), w)
    for i in range(7):
        with o.at(-W / 2 + 28 + i * (W - 56) / 6, 0, 0, ry=-90): o.rod(spl([(168, y + 4), (60, y + 2), (-60, y + 4), (-130, y + 26), (-196, y + 90), (-226, y + 168), (-232, y + 200)]), 22, 22)
    for i in range(6):      # between the bars, along the front: claws of three ribs
        with o.at(-W / 2 + 28 + (i + .5) * (W - 56) / 6, 0, 0, ry=-90): 
            for dz, lean in ((-16, -.16), (0, 0), (16, .16)): P = spl([(150, y - 26), (172, y - 12), (188, y + 18), (190, y + 56), (182, y + 92), (196, y + 114), (214, y + 108)]); o.rod([(a, b, dz * (.7 + .6 * max(0, (b - y + 26) / 134))) for a, b in P], 14, 14, e='tk')
            o.box((162, y - 8, -20), (184, y + 8, 20), c=3)
    for s in (1, -1):
        for z in (150, -60, -196):
            h = y - 14 + (88 if z == -196 else 0); o.rod(spl([(s * (W / 2 + 26), h), (s * (W / 2 + 60), h + 16), (s * (W / 2 + 86), h + 66), (s * (W / 2 + 104), h + 128)]) @ A([1, 0, 0], [0, 1, 0]) + A(0, 0, z), 20, 20, e='-s')
        for z in (120, -170): o.rod(spl([(s * (W / 2 - 20), y - 20 + (74 if z < 0 else 0), z), (s * (W / 2 - 6), 70, z), (s * (W / 2 + 10), 0, z)]), 22, 22)
    # the ash pan, pulled out a little
    o.k.loft([np.c_[rect(w, d)[:-1][:, 0], np.full(4, h), rect(w, d)[:-1][:, 1] + 60] for w, d, h in ((560, 360, 10), (564, 364, 14), (572, 372, 74), (580, 380, 78), (580, 380, 82), (566, 366, 82), (556, 356, 20))], 'steel', 30); o._log([(-280, 40, 250), (280, 40, 250)], 70, 4, False)
    with o.at(0, 46, 250):
        o.rod(spl([(-128, 0, 0), (-120, 0, 24), (-98, 0, 36), (98, 0, 36), (120, 0, 24), (128, 0, 0)]), 13, 13, twist=o.n(5, 3))
        for s in (1, -1): hammered(o, (s * 112, 0, 2), (s * 176, 0, 2), 34, 6, flare=6, seed=3); [o.lathe([(6, 0), (5, 3), (.1, 4)], (s * x, 0, 5), (0, 0, 1)) for x in (140, 162)]
    with o.optional(): o.box((-262, 20, -104), (262, 30, 226), 'stone', '#8d8a86', 6)
    logs(o, [(90, y + 66, 50), (-20, y + 64, 48), (-120, y + 84, 46), (36, y + 154, 48), (-70, y + 158, 44)], 560, along='x')

@item('f-nest', 'd1338', 'fireplace', 'Овална поставка за дърва с прибори', 'Oval log holder with fireside tools', view=(-24, 10), opt='logs', tex=.5)
def f(o):
    D = 300; arcL = spl([(26, 872), (-60, 838), (-140, 756), (-196, 640), (-216, 520), (-208, 390), (-164, 262), (-84, 160), (10, 112), (120, 98), (206, 78), (262, 40), (292, 6)])
    for z in (D / 2, -D / 2):
        for s in (1, -1): o.rod([(x * s, y, z + s * 6) for x, y in arcL], 15, e='-t')
        for s in (1, -1):
            o.rod([(x * s, y, z) for x, y in spl([(292, 6), (240, 60), (218, 140), (224, 200)])], 12, e='t-'); o.rod([(x * s, y, z) for x, y in spl([(292, 6), (276, 70), (252, 120), (222, 172)])], 9, e='t-')      # the leaf at the foot
            o.bar((s * 226, 190, z), (s * 226, 590, z), 15, rnd=True); t = np.linspace(0, 1, o.n(41, 15)); [o.rod(np.c_[s * 226 + 8 * np.cos(t * 13 + q), 588 + 116 * t, z + 8 * np.sin(t * 13 + q)], 10) for q in (0, pi)]; [o.lathe([(8, -9), (14, -5), (14, 5), (8, 9)], (s * 226, y, z)) for y in (588, 706)]
            o.rod([(x * s, y, z) for x, y in np.r_[spl([(226, 704), (214, 742), (236, 772), (258, 752), (226, 704)])]], 9); o.rod([(x * s, y, z) for x, y in curl(spl([(30, 872), (110, 826), (180, 776), (236, 768), (276, 788)]), 22, 1.15, s)], 13, e='-t')
            o.rod([(x * s, y, z) for x, y in curls(spl([(176, 772), (150, 744), (120, 752), (70, 812)]), (14, 1.2, -s), None)], 8, e='t-'); o.rod([(x * s, y, z) for x, y in curls(spl([(150, 52), (112, 30), (74, 60), (30, 76), (6, 54)]), (18, 1.2, s), (15, 1.2, s))], 9, e='t'); o.rod([(x * s, y, z) for x, y in curl(spl([(232, 74), (190, 60), (172, 84)]), 14, 1.2, -s)], 8, e='-t')
        o.rod([(x, y, z) for x, y in spl([(-214, 470), (-150, 418), (0, 384), (150, 418), (214, 470)])], 15)
    for s in (1, -1): [o.bar((s * x, y, -D / 2), (s * x, y, D / 2), w, rnd=True) for x, y, w in ((292, 10, 11), (226, 190, 12), (226, 588, 11), (180, 440, 12), (92, 400, 12))]
    o.bar((0, 384, -D / 2), (0, 384, D / 2), 12, rnd=True); o.bar((0, 866, -D / 2 - 6), (0, 866, D / 2 + 6), 17, twist=5); [o.ball((0, 866, s * (D / 2 + 10)), 13) for s in (1, -1)]
    lo_ = spl([(-206, 380), (-160, 262), (-84, 168), (0, 128), (84, 168), (160, 262), (206, 380)]); q = lo_[(lo_[:, 1] < 300)]; Q = res(q, 41); sheetgrid(o, lambda u, v: (*(Q[int(round(u * 40))] + A(0, 6)), (v - .5) * (D - 4)), 40, 2, 3)
    # the tools on the posts
    def handle(x, z, y1): o.rod(np.r_[arc(x, 738, 13, 210, 0, 9), [(x + 13, 716)], [(x, 690)], [(x, y1)]] @ A([1, 0, 0], [0, 1, 0]) + A(0, 0, z), 9, e='k-'); o.lathe([(5, -30), (9, -20), (10, 0), (9, 20), (5, 30)], (x, 640, z)); o.lathe([(5, -6), (9, 0), (5, 6)], (x, 596, z))
    handle(-262, 0, 250); handle(262, 60, 200); handle(262, -60, 300)
    with o.at(-262, 0, 0, ry=70): sheetgrid(o, lambda u, v: ((u - .5) * 120 * (1 if v < .8 else 1 - (v - .8) * 1.6), 70 + 190 * v, 22 * (2 * u - 1) ** 2 - 4), o.n(16, 6), o.n(12, 5), 3)
    with o.at(262, 0, 60): o.rod(spl([(0, 210), (0, 130), (0, 104)]), 10, e='-t'); o.rod(spl([(0, 190), (24, 176), (34, 140), (22, 118)]), 9, e='-t')
    with o.at(262, 0, -60): o.lathe([(8, 310), (14, 300), (20, 268), (18, 256)][::-1]); o.lathe([(17, 262), (19, 240), (34, 110), (30, 104), (.1, 110)][::-1], mat='cloth', col='#c9a24a'); [o.lathe([(20.5 + i * 2, y), (21.5 + i * 2, y + 5)], mat='cloth', col='#7a2a22') for i, y in enumerate((236, 224))]
    logs(o, [(-70, 456, 50), (34, 446, 52), (126, 478, 40), (-22, 540, 50), (78, 538, 46), (22, 628, 46)], 400)

@item('f-rack', 'd1341', 'fireplace', 'Дълга поставка за дърва с кош за подпалки', 'Long log rack with a kindling cradle', view=(-30, 14), opt='logs', tex=.5)
def f(o):
    W, H, D = 960, 740, 330
    for z in (D / 2, -D / 2):
        P = np.r_[curl([(-W / 2, H - 60), (-W / 2, H)], 17, 1.05, 1)[::-1], [(-W / 2, H - 60), (-W / 2, 66), (W / 2, 66), (W / 2, H - 60)], curl([(W / 2, H - 60), (W / 2, H)], 17, 1.05, -1)[1:]]; o.rod([(x, y, z) for x, y in P], 8, 32, e='s', corner=40)
        for x in (-W / 2, W / 2): o.lathe([(8, 0), (7, 3), (.1, 5)], (x + (5 if x > 0 else -5), 110, z), (1 if x > 0 else -1, 0, 0))
        # the cradle for kindling, bolted to the right-hand posts
        o.rod([(x + W / 2, y, z * .92) for x, y in np.r_[[(8, 560), (8, 470)], spl([(8, 470), (24, 418), (90, 384), (164, 398), (204, 450), (214, 520)])[1:], curl([(214, 500), (214, 526)], 15, 1.0, -1)[2:]]], 7, 28, e='-s', corner=50)
        for y in (546, 500): o.lathe([(8, 0), (8, 5), (5, 7), (.1, 7)], (W / 2 + 12, y, z * .92), (1, 0, 0), seg=6, ang=20)
        o.box((W / 2 - 8, 484, z * .92 - 18), (W / 2 + 13, 566, z * .92 + 18), c=2)
    for x in (-W / 2 + 90, W / 2 - 90):      # the feet: straps across, their ends turned down into rubber shoes
        with o.at(x, 0, 0, ry=90): o.rod([(-D / 2 - 46, 14), (-D / 2 - 46, 56), (D / 2 + 46, 56), (D / 2 + 46, 14)], 8, 34, corner=40); [o.box((s * (D / 2 + 46) - 10, 0, -21), (s * (D / 2 + 46) + 10, 24, 21), 'gloss', '#17181a', 3) for s in (1, -1)]
        for z in (D / 2, -D / 2): o.lathe([(8, 0), (7, 3), (.1, 5)], (x, 70, z))
    for x, y in ((W / 2 + 90, 386), (W / 2 + 206, 470), (0, 60), (-W / 2, 420)): o.bar((x, y, -D / 2 * .92), (x, y, D / 2 * .92), 10, rnd=True)
    logs(o, [(-400, 124, 52), (-296, 124, 50), (-190, 126, 54), (-84, 122, 50), (20, 124, 52), (-348, 216, 50), (-240, 218, 52), (-134, 216, 48), (-34, 214, 50), (-290, 306, 48), (-186, 308, 50)], 470)
    with o.optional(): [(log if o.k.fine else loglow)(o, (W / 2 + x, y, -190), (0, 0, 1), 380, r, '#7a5138', 20 + i) for i, (x, y, r) in enumerate(((60, 426, 26), (112, 418, 27), (164, 438, 25), (86, 470, 25), (138, 474, 26)))]

@item('f-carry', 'd1350', 'fireplace', 'Кош за дърва с дървена дръжка', 'Log carrier with a wooden grip', view=(-52, 16), opt='logs', tex=.6)
def f(o):
    rib = spl([(-236, 300), (-222, 280), (-206, 236), (-198, 170), (-172, 110), (-120, 82), (0, 74), (120, 82), (172, 110), (198, 170), (206, 236), (222, 280), (236, 300)])
    for z in (-198, -66, 66, 198):
        with o.at(z=z): o.rod(rib, 6, 28, e='s'); [o.lathe([(6.5, 0), (5.6, 2.8), (.1, 4.4)], (s * 212, 224, 0), (s, 0, 0)) for s in (1, -1)]
    for s in (1, -1):
        o.bar((s * 210, 224, -300), (s * 210, 224, 300), 42, 7, n=(1, 0, 0)); o.rod([(s * 128, 90, -306), (s * 130, 80, -262), (s * 130, 78, 262), (s * 128, 90, 306)], 6, 34, n=(1, 0, 0), corner=70)
        P = np.r_[curl(spl([(s * 216, 260), (s * 219, 210), (s * 214, 176)]), 20, 1.1, s)[::-1], spl([(s * 216, 260), (s * 232, 340), (s * 214, 424), (s * 150, 486), (s * 98, 506), (s * 84, 540), (s * 86, 590)])[1:], curl([(s * 86, 570), (s * 87, 594)], 22, .95, -s)[2:]]; o.rod(P, 7, 32, e='s'); o.lathe([(9, 0), (7.6, 4), (.1, 6)], (s * 223, 224, 0), (s, 0, 0))
        o.lathe([(12, 0), (12, 5), (7, 7)], (s * 90, 556, 0), (s, 0, 0))
    o.lathe([(12, -80), (17, -78), (18, -64), (15, -58), (18, -50), (20, -20), (20.5, 0), (20, 20), (18, 50), (15, 58), (18, 64), (17, 78), (12, 80)], (0, 556, 0), (1, 0, 0), 'wood', '#d9ad74', o.n(30, 14))
    for z in (-150, 150):
        with o.at(z=z): o.rod(np.r_[curl(spl([(0, 66), (-110, 66), (-176, 52), (-206, 40)]), 27, .95, 1, .45)[::-1], curl(spl([(0, 66), (110, 66), (176, 52), (206, 40)]), 27, .95, -1, .45)[1:]], 7, 34, e='s')
    logs(o, [(-118, 142, 50), (-10, 134, 54), (102, 142, 50), (-66, 232, 50), (46, 232, 52), (-6, 320, 46)], 560)

@item('f-console', 'd1403', 'fireplace', 'Решетка за радиатор с мраморен плот', 'Radiator cover with a marble top', view=(26, 8), tex=.6)
def f(o):
    W, H, D = 660, 930, 210; X = px(697, 1048, 1.97); X0 = lambda *p: X(*p) + A(0, 142)
    for x in (W / 2, -W / 2):
        for z in (0, D): o.bar((x, 0, z), (x, H, z), 24); o.foot(x, z, 16, 8)
    for y in (H - 12, 118):
        for z in (0, D): o.bar((-W / 2, y, z), (W / 2, y, z), 24, 20)
        for x in (W / 2, -W / 2): o.bar((x, y, 0), (x, y, D), 24, 20)
    w, h = W - 40, H - 170; yc = (H - 12 + 118) / 2      # the door
    with o.at(0, yc, D): frame(o, w, h, 16, 16); net(o, rect(w - 16, h - 16), -5)
    for y in (yc + h / 2 - 90, yc - h / 2 + 90): o.lathe([(8, -26), (8, 26), (4, 32), (.1, 33)], (W / 2 - 15, y, D + 14)); 
    o.lathe([(5, 0), (5, 8), (12, 14), (12, 20), (5, 25), (.1, 26)], (-w / 2 + 8, yc, D + 8), (0, 0, 1))
    with o.at(0, 0, D + 6):
        for s in (1, -1):
            m = lambda *p: X0(*p) * A(s, 1); r = lambda P, d, e='t': o.rod(P, d, e=e)
            r(curl(spl(m((699, 950), (712, 880), (735, 800), (748, 752), (740, 720))), 24, 1.35, s), 12, '-t')      # the heart in the middle
            r(curl(spl(m((702, 950), (722, 885), (756, 836), (796, 820), (822, 842), (816, 868))), 24, 1.3, -s), 11, '-t'); r(curl(spl(m((820, 852), (814, 832), (796, 826))), .1, .01, 1), 8, '-t')
            r(curl(spl(m((704, 952), (738, 928), (760, 908), (758, 884))), 17, 1.25, s), 9, '-t'); r(curl(spl(m((752, 918), (776, 930), (800, 918))), 17, 1.25, s), 9, '-t')
            r(curls(spl(m((718, 690), (736, 674), (764, 694), (794, 726), (826, 732), (842, 712))), (18, 1.2, s), (20, 1.25, s)), 11)      # the wave at the top
            r(curls(spl(m((700, 702), (720, 694), (750, 704), (772, 730), (772, 752))), None, (20, 1.25, -s)), 10, '-t')
            r(curls(spl(m((786, 772), (804, 756), (830, 782), (842, 850), (834, 920), (806, 966), (772, 976), (748, 962))), (18, 1.25, s), (22, 1.25, -s)), 13)      # the great C at the side
            r(curls(spl(m((718, 1000), (742, 982), (770, 998), (800, 1030), (836, 1036), (848, 1016))), (20, 1.25, s), (17, 1.2, s)), 10); r(curls(spl(m((792, 988), (812, 996), (824, 980), (838, 960))), (15, 1.2, s), None), 8, 't-'); r(curl(spl(m((697, 1046), (728, 1044), (758, 1028))), 15, 1.2, s), 9, '-t')
            r(curls(spl(m((838, 668), (850, 688), (846, 712))), (11, 1.1, s), None), 7, 't-')
            for q, L in ((22, 74), (48, 84), (76, 80)): o.leafat((*X0((697 + s * 2, 962))[0], 8), 90 - s * (90 - q), L, 24, curl=.4)
        c = X0((697, 990))[0]; o.hoop(40, 10, at=(0, c[1], 0)); o.leafat((*X0((697, 962))[0], 10), 90, 92, 28, curl=.3); o.ball((*X0((697, 960))[0], 12), 13); o.ball((0, c[1], 2), 10); o.band((*X0((700, 690))[0] * A(0, 1), 0), 15, 9, 9)
    for s in (1, -1):      # the narrow sides: three S-scrolls one above the other
        with o.at(s * W / 2, 0, D / 2, ry=90):
            net(o, rect(D - 22, H - 150) + A(0, yc), -3)
            for i in range(3): y = 118 + (H - 130) * (i + .5) / 3; q = 1 if i % 2 else -1; o.rod(curls(spl([(q * 26, y - 88), (q * 62, y - 96), (q * 56, y - 40), (0, y), (-q * 56, y + 40), (-q * 62, y + 96), (-q * 26, y + 88)]), (22, 1.2, -q), (22, 1.2, -q)), 11, e='t'); i and o.lathe([(7, -8), (12, -4), (12, 4), (7, 8)], (0, y - (H - 130) / 6, 0))
    moulded(o, W + 90, D + 74, H + 34, 34, 'stone', '#3a3734', z=D / 2 + 6)
    if o.k.fine:      # veins in the marble
        g = np.random.RandomState(4)
        with o.mat('stone', '#8f8a84'): [o.rod([(x + (k_ * 34 + g.uniform(-14, 14)) * d, H + 34.2, z + k_ * 13 + g.uniform(-9, 9)) for k_ in range(6) if abs(x + k_ * 34 * d) < W / 2 + 22 and z + k_ * 13 < D + 18], 1.4, .5, n=(0, 1, 0)) for x, z, d in ((-300, 0, 1), (-180, 60, 1), (-20, 10, 1), (120, 70, -1), (260, 20, -1), (60, 120, 1), (300, 110, -1))]

@item('f-corners', 'd1409', 'fireplace', 'Изчистен параван за камина с ъглови волути', 'Plain fireplace screen with corner scrolls', view=(-16, 8), opt=None, tex=.3)
def f(o):
    W, H = 840, 600
    with o.at(0, H / 2 + 34):
        frame(o, W, H, 20, 16); net(o, rect(W - 20, H - 20), -4); frame(o, W - 34, H - 34, 6, 8, 5)
        for _ in o.quad():
            c = A(W / 2 - 14, H / 2 - 14); o.rod(curl([tuple(c - A(86, 2)), *spl([c - A(86, 2), c - A(110, 26), c - A(92, 50)])[1:]], 19, 1.2, 1), 8, e='-t'); o.rod(curl(spl([c - A(2, 86), c - A(26, 110), c - A(50, 92)]), 19, 1.2, -1), 8, e='-t'); o.rod(curls(spl([c - A(64, 18), c - A(30, 14), c - A(14, 30), c - A(18, 64)]), (15, 1.2, 1), (15, 1.2, -1)), 7, e='t')
    for s in (1, -1): o.box((s * 300 - 13, 26, -9), (s * 300 + 13, 48, 9)); 
    for s in (1, -1):
        with o.at(s * 300, 0, 0, ry=90): o.rod(spl([(-104, 6), (-74, 12), (-40, 30), (0, 36), (40, 30), (74, 12), (104, 6)]), 9, 26, e='s')

@item('f-spirals', 'd1411', 'fireplace', 'Троен параван за камина със спирали', 'Three-leaf fireplace screen with spirals', view=(0, 6), tex=.3)
def f(o):
    k = 2.3; X = px(1692, 1015, k); W = 636; H = X((0, 718))[0][1]; T_ = spl(X((1553, 718), (1600, 698), (1650, 684), (1692, 680), (1734, 684), (1784, 698), (1831, 718))); T_[:, 0] *= W / 2 / T_[-1, 0]; P = np.r_[[(-W / 2, 6), (W / 2, 6)], T_[::-1], [(-W / 2, 6)]]
    o.rod(P, 16, 16, corner=30); net(o, P, -3)
    with o.at(z=8):
        for _ in o.both():
            m = X; r = lambda Q, d=9, e='t': o.rod(Q, d, e=e)
            r(curls(spl(m((1712, 712), (1726, 692), (1750, 704), (1758, 736), (1738, 764))), (17, 1.2, 1), (17, 1.2, -1)))      # the small heart on top
            r(curl(spl(m((1692, 861), (1702, 822), (1732, 806), (1758, 826))), 50, 1.75, -1, .16), 10, '-t'); r(curl(spl(m((1692, 861), (1702, 900), (1732, 916), (1758, 896))), 50, 1.75, 1, .16), 10, '-t')      # the four great spirals
            r(curls(spl(m((1742, 786), (1762, 772), (1796, 782), (1812, 816), (1794, 846))), (16, 1.2, 1), (18, 1.25, -1))); r(curls(spl(m((1774, 862), (1794, 854), (1812, 880), (1800, 916), (1764, 930))), (14, 1.2, 1), (15, 1.2, -1)))
            r(curls(spl(m((1704, 950), (1730, 941), (1760, 956), (1770, 984), (1748, 1000))), (12, 1.2, 1), (10, 1.2, -1)), 8); r(curl(spl(m((1692, 940), (1706, 966), (1730, 984))), 32, 1.4, -1, .22), 9, '-t')
            r(spl(m((1692, 690), (1740, 698), (1790, 716), (1822, 730))), 7, '-'); r(spl(m((1822, 730), (1806, 800), (1806, 930), (1824, 1004))), 7, '-')
            for x, y in ((1692, 861), (1762, 772), (1794, 854)): o.ball((*m((x, y))[0], 0), 8)
        o.ball((*X((1692, 684))[0], 0), 9)
    for _ in wings(o, W, 42):
        w = 262; T2 = spl([(0, H), (w * .4, H + 26), (w * .75, H + 74), (w, H + 132)]); Q = np.r_[[(0, 6), (w, 6)], T2[::-1], [(0, 6)]]; o.rod(Q, 16, 16, corner=30); net(o, Q, -3); [o.lathe([(9, -24), (9, 24), (5, 30), (.1, 31)], (-6, y, 6)) for y in (130, 420, H - 40)]
        with o.at(z=8):
            o.rod(curls(spl([(120, H - 80), (92, H - 20), (150, H + 10), (212, H + 40), (232, H - 10)]), (28, 1.2, 1), (30, 1.2, -1)), 8, e='t'); o.rod(curl(spl([(20, 360), (60, 470), (130, 500), (190, 456)]), 46, 1.7, -1, .18), 9, e='-t'); o.rod(curl(spl([(20, 360), (60, 250), (130, 220), (190, 264)]), 46, 1.7, 1, .18), 9, e='-t')
            o.rod(curls(spl([(206, 560), (236, 500), (240, 430), (206, 372)]), (20, 1.2, 1), (20, 1.2, -1)), 8, e='t'); o.rod(curl(spl([(20, 160), (70, 120), (130, 130)]), 34, 1.4, 1, .22), 8, e='-t'); o.rod(curl(spl([(244, 330), (240, 200), (200, 130)]), 26, 1.3, 1, .25), 8, e='-t')
