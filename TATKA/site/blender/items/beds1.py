"""Single beds (Легла): a head end, a lower foot end and two side rails. The mattress and pillows can be switched on."""
from .core import *

def bedframe(o, W, L, Hh, Hf, head, foot, post=28, knob='#b8913c', col='#e7e0d2', round_=False):
    """knob: colour of the finials (None = the end draws its own top); round_: tapered posts with small balls instead of urns."""
    for z, H, fn in ((-L / 2, Hh, head), (L / 2, Hf, foot)):
        with o.at(0, 0, z):
            for s in (1, -1):
                x = s * W / 2; r = post / 2
                if round_: o.lathe([(r * .92, 0), (r * 1.12, 300), (r * 1.1, 420), (r * .62, H - 8), (r * .62, H)], (x, 0, 0)); o._log([(x, 0, 0), (x, H, 0)], post, post, True); o.lathe([(r * .6, 0), (r * .95, 3), (r * .95, 7), (r * .5, 10)], (x, H - 6, 0)); o.ball((x, H + 17, 0), r * 1.15, mat='metal', col=knob)
                else:
                    o.bar((x, 30, 0), (x, H, 0), post, rnd=True)
                    if knob: o.lathe([(r * .9, 0), (r * 1.25, 3), (r * 1.25, 8), (r * .8, 11), (r * .62, 15), (r * .95, 20), (r * 1.3, 28), (r * 1.38, 36), (r * 1.2, 45), (r * .72, 52), (r * .5, 56), (r * .62, 60), (r * .42, 67), (.1, 70)], (x, H - 2, 0), mat='metal', col=knob)
                o.lathe([(r * 1.3, 0), (r * 1.42, 2), (r * 1.42, 7), (r * 1.1, 11), (r * 1.02, 24), (r * 1.2, 27), (r * 1.2, 32), (r, 35)], (x, 0, 0)); o.lathe([(r, 0), (r * 1.2, 2), (r * 1.2, 7), (r, 9)], (x, 322, 0))
            fn(o, W, H)
    for s in (1, -1): o.bar((s * (W / 2 - 18), 300, -L / 2), (s * (W / 2 - 18), 300, L / 2), 40, 5, n=(1, 0, 0)); o.bar((s * (W / 2 - 36), 280, -L / 2), (s * (W / 2 - 36), 280, L / 2), 40, 5, n=(0, 1, 0))
    if o.rich:
        for i in range(o.n(13, 7)): z = -L / 2 + 120 + i * (L - 240) / (o.n(13, 7) - 1); o.box((-W / 2 + 50, 300, z - 30), (W / 2 - 50, 312, z + 30), 'slats', None, 2)
    with o.optional():
        o.box((-W / 2 + 40, 312, -L / 2 + 30), (W / 2 - 40, 500, L / 2 - 20), 'mattress', None, 30)
        with o.at(0, 506, 160): 
            with o.hor(0): o.pad(W + 30, L - 420, 26, mat='linen', col=col, puff=.5, pipe=False)
        with o.at(0, 590, -L / 2 + 170, rx=-60): o.pad(W - 200, 420, 140, mat='pillow', col='#f4f1ea', puff=.8)

@item('bs-cross', 'd1427', 'beds', 'Единично легло с кръст в табла за краката', 'Single bed with a cross in the foot end', '9005', view=(-34, 14), opt='bed', tex=0.2)
def f(o):
    def top_(o, W, H):      # the top rail lies over the posts and ends in bronze caps
        o.bar((-W / 2 - 22, H, 0), (W / 2 + 22, H, 0), 24, rnd=True)
        for s in (1, -1): o.lathe([(12, 0), (17, 2), (18, 6), (16, 11), (8, 15), (.1, 16)], (s * (W / 2 + 22), H, 0), (s, 0, 0), mat='metal', col='#a9763f'); o.lathe([(14, 0), (17, 2), (17, 8), (14, 10)], (s * (W / 2), H - 24, 0)); o.lathe([(12, -5), (15, -3), (15, 3), (12, 5)], (s * (W / 2 - 26), H, 0), (1, 0, 0))
    def head(o, W, H):
        top_(o, W, H)
        for y in (H - 90, 400): o.bar((-W / 2, y, 0), (W / 2, y, 0), 18, rnd=True)
        for s in (1, -1): o.bar((s * (W / 2 - 120), 400, 0), (s * (W / 2 - 120), H - 90, 0), 14, rnd=True)
    def foot(o, W, H):
        top_(o, W, H); x = W / 2 - 120; yt, yb = H - 88, 250
        for y in (yt, yb): o.bar((-W / 2, y, 0), (W / 2, y, 0), 18, rnd=True)
        for s in (1, -1):
            o.bar((s * x, yb, 0), (s * x, yt, 0), 14, rnd=True); [o.lathe([(7, 0), (11, 2), (11, 7), (7, 9)], (s * x, y, 0)) for y in (yb + 8, yt - 17)]
            for t in (1, -1): o.bar((s * 15, (yt + yb) / 2 + t * 12, 0), (s * x, yt if t > 0 else yb, 0), 12, rnd=True)
        o.lathe([(.1, -14), (13, -12), (17, -6), (17, 6), (13, 12), (.1, 14)], (0, (yt + yb) / 2, 0), (0, 0, 1)); o.rose((0, (yt + yb) / 2, 13), 15, 6)
    bedframe(o, 960, 2050, 1200, 820, head, foot, knob=None)

@item('bs-loops', 'd1425', 'beds', 'Единично легло с дъга, халка и разклонени пръти', 'Single bed with an arch, a ring and forked bars', '9005', view=(-34, 14), opt='bed', tex=0.2)
def f(o):
    def crest(o, W, H):
        y = H - 96; o.bar((-W / 2, y, 0), (W / 2, y, 0), 16, rnd=True); o.rod(spl([(-W / 2, y + 42), (-W / 2 + 70, y + 46), (-W * .27, y + 84), (-W * .12, y + 114), (0, y + 122), (W * .12, y + 114), (W * .27, y + 84), (W / 2 - 70, y + 46), (W / 2, y + 42)]), 15); o.hoop(44, 12, at=(0, y + 61, 0), ry=50)
        for s in (1, -1): o.lathe([(14, 0), (18, 3), (18, 11), (14, 14)], (s * W / 2, y - 7, 0)); o.lathe([(8, 0), (11, 2), (11, 6), (8, 8)], (s * (W / 2 - 22), y, 0), (1, 0, 0))
        return y
    def head(o, W, H):
        y = crest(o, W, H); q = (92, y - 255)
        for s in (1, -1):
            o.rod(spl([(0, y), (s * 8, y - 70), (s * 30, y - 150), (s * 62, y - 215), (s * q[0], q[1])]), 13); o.rod(spl([(s * q[0], q[1]), (s * 130, y - 212), (s * 215, y - 186), (s * 320, y - 206), (s * 410, y - 262), (s * (W / 2), y - 336)]), 13); o.bar((s * q[0], q[1], 0), (s * q[0], 430, 0), 12, rnd=True); o.ball((s * q[0], q[1], 0), 10)
        o.ball((0, y - 6, 0), 11); o.bar((-W / 2, 430, 0), (W / 2, 430, 0), 16, rnd=True)
    def foot(o, W, H):
        y = crest(o, W, H); yb = 245; o.bar((-W / 2, yb, 0), (W / 2, yb, 0), 16, rnd=True)
        for s in (1, -1): o.rod(spl([(s * W / 2, y - 14), (s * 390, y - 42), (s * 270, y - 120), (s * 150, y - 250), (s * 62, y - 400), (s * 10, yb + 36), (0, yb + 4)]), 14)
        o.lathe([(7, 0), (13, 4), (15, 11), (10, 20), (6, 26)], (0, yb + 4, 0))
    bedframe(o, 960, 2050, 1150, 880, head, foot)

@item('bs-twist', 'd1423', 'beds', 'Единично легло с извит усукан горен прът и халки', 'Single bed with a bowed twisted top rail and rings', '9005', view=(-34, 14), opt='bed', tex=0.3)
def f(o):
    def end(o, W, H, head=False):
        top = H - 62; x = np.linspace(-W / 2, W / 2, 41); q = (2 * x / W) ** 2; y1 = top - 138; o.rod(np.c_[x, top - 78 + 78 * q, 0 * x], 13, 13, twist=9)
        o.bar((-W / 2, y1, 0), (W / 2, y1, 0), 15, rnd=True); o.hoop(23, 8, at=(0, (top - 78 + y1) / 2, 0), ry=27); o.bar((-W / 2, 330, 0), (W / 2, 330, 0), 15, rnd=True)
        for y in (y1, 330): [o.lathe([(7, 0), (11, 2), (11, 6), (7, 8)], (s * (W / 2 - 24), y, 0), (1, 0, 0)) for s in (1, -1)]
        for s in (1, -1):
            x0 = s * W / 6; o.bar((x0, 330, 0), (x0, y1 - 16, 0), 11, rnd=True); m = (330 + y1) / 2; o.lathe([(6, -16), (9, -13), (9, -8), (7, -6), (11, -3), (11, 3), (7, 6), (9, 8), (9, 13), (6, 16)], (x0, m, 0))
            with o.at(x0, y1, 0, ry=90): o.hoop(13, 7)      # the small eyes that hang on the rail
            o.ball((x0, y1 - 17, 0), 8); o.lathe([(6, 0), (9, 2), (9, 6), (6, 8)], (x0, 334, 0))
        if head:
            with o.optional():
                with o.at(0, y1 - 232, 30): o.pad(W - 60, 430, 60, mat='linen', col='#efe7d8', puff=.35, r=24)
                for s in (1, -1): [o.rod(spl([(s * (W / 2 - 40), y, 26), (s * (W / 2 - 2), y + 6, 14), (s * (W / 2 + 12), y - 2, -4), (s * (W / 2 - 6), y - 24, -12)]), 3, 14) for y in (y1 - 120, y1 - 320)]
    bedframe(o, 960, 2050, 1260, 1000, lambda *a: end(*a, True), end, 24, '#b4683a', round_=True)
