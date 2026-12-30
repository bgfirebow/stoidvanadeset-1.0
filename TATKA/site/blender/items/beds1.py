"""Single beds (Легла): a head end, a lower foot end and two side rails. The mattress and pillows can be switched on."""
from .core import *

def bedframe(o, W, L, Hh, Hf, head, foot, post=28, knob='#b8913c', col='#e7e0d2'):
    for z, H, fn in ((-L / 2, Hh, head), (L / 2, Hf, foot)):
        with o.at(0, 0, z):
            for s in (1, -1): o.bar((s * W / 2, 30, 0), (s * W / 2, H, 0), post, rnd=True); o.lathe([(post * .5, 0), (post * .62, 8), (post * .6, 30)], (s * W / 2, 0, 0)); o.lathe([(post * .45, 0), (post * .55, 10), (post * .3, 18)], (s * W / 2, H, 0), mat='metal', col=knob); o.lathe([(.1, 0), (post * .55, 10), (post * .4, 40), (.1, 58)], (s * W / 2, H + 16, 0), mat='metal', col=knob)
            fn(o, W, H)
    for s in (1, -1): o.bar((s * (W / 2 - 18), 300, -L / 2), (s * (W / 2 - 18), 300, L / 2), 40, 5, n=(1, 0, 0)); o.bar((s * (W / 2 - 36), 280, -L / 2), (s * (W / 2 - 36), 280, L / 2), 40, 5, n=(0, 1, 0))
    if o.rich:
        for i in range(o.n(13, 7)): z = -L / 2 + 120 + i * (L - 240) / (o.n(13, 7) - 1); o.box((-W / 2 + 50, 300, z - 30), (W / 2 - 50, 312, z + 30), 'slats', None, 2)
    with o.optional():
        o.box((-W / 2 + 40, 312, -L / 2 + 30), (W / 2 - 40, 500, L / 2 - 20), 'mattress', None, 30)
        with o.hor(506): o.pad(W + 40, L - 380, 30, mat='linen', col=col, puff=.6, pipe=False) if False else None
        with o.at(0, 506, 160): 
            with o.hor(0): o.pad(W + 30, L - 420, 26, mat='linen', col=col, puff=.5, pipe=False)
        with o.at(0, 590, -L / 2 + 170, rx=-60): o.pad(W - 200, 420, 140, mat='pillow', col='#f4f1ea', puff=.8)

@item('bs-cross', 'd1427', 'beds', 'Единично легло с кръст в табла за краката', 'Single bed with a cross in the foot end', '9005', view=(-34, 14), opt='bed', tex=0.2)
def f(o):
    def head(o, W, H):
        for y in (H - 20, 380): o.bar((-W / 2, y, 0), (W / 2, y, 0), 20, rnd=True)
    def foot(o, W, H):
        for y in (H - 20, H - 90, 260): o.bar((-W / 2, y, 0), (W / 2, y, 0), 16 if y != H - 20 else 20, rnd=True)
        for s in (1, -1): o.bar((s * (W / 2 - 110), 260, 0), (s * (W / 2 - 110), H - 90, 0), 14, rnd=True)
        a, b = A(-(W / 2 - 110), 270, 0), A(W / 2 - 110, H - 100, 0); o.bar(a, b, 12, rnd=True); o.bar(A(-a[0], a[1], 0), A(-b[0], b[1], 0), 12, rnd=True); o.ball(((a + b) / 2)[:2], 16)
    bedframe(o, 960, 2050, 1200, 820, head, foot)

@item('bs-loops', 'd1425', 'beds', 'Единично легло с дъга, халка и разклонени пръти', 'Single bed with an arch, a ring and forked bars', '9005', view=(-34, 14), opt='bed', tex=0.2)
def f(o):
    def end(o, W, H):
        r = 40; top = H - 60
        o.rod(spl([(-W / 2, top - 30), (-W / 4, top + 10), (0, top + 20), (W / 4, top + 10), (W / 2, top - 30)]), 14); o.bar((-W / 2, top - 70, 0), (W / 2, top - 70, 0), 16, rnd=True)
        o.hoop(r, 12, at=(0, top - 20 - r * .0, 0)); o.bar((0, top - 70, 0), (0, top - 60 + 0, 0), 12)
        for s in (1, -1): o.rod(spl([(0, top - 70), (s * 30, H * .55), (s * 140, H * .38), (s * (W / 2 - 4), H * .34)]), 13)
        o.bar((-W / 2, 260, 0), (W / 2, 260, 0), 16, rnd=True)
    bedframe(o, 960, 2050, 1150, 900, end, end)

@item('bs-twist', 'd1423', 'beds', 'Единично легло с извит усукан горен прът и халки', 'Single bed with a bowed twisted top rail and rings', '9005', view=(-34, 14), opt='bed', tex=0.3)
def f(o):
    def end(o, W, H):
        top = H - 40; x = np.linspace(-W / 2, W / 2, 21); o.rod(np.c_[x, top - 70 + 50 * (2 * x / W) ** 2, 0 * x], 14, twist=8)
        o.bar((-W / 2, top - 120, 0), (W / 2, top - 120, 0), 14, rnd=True); o.hoop(18, 8, at=(0, top - 92, 0)); o.bar((-W / 2, 330, 0), (W / 2, 330, 0), 14, rnd=True)
        for s in (1, -1): o.bar((s * W / 6, 330, 0), (s * W / 6, top - 120, 0), 12, rnd=True); o.band((s * W / 6, (330 + top) / 2, 0), 10, 18, 10)
    bedframe(o, 960, 2050, 1260, 1000, end, end, 22, '#a06a3c')
