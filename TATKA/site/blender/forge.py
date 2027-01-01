"""Forged-iron parts for the Blender models (used by make.py). Site axes in mm: x along the run, y up, z towards the viewer.

Every part is added to a Kit as smooth-shaded triangles; `k.phone` asks for the light version (fewer sides, no bevels, longer steps),
`k.fine` for the finest one (items/: rounder bars, rounded edges, veined leaves).
"""
import math, numpy as np
A = lambda *v: np.array(v, float)
TAU = 2 * math.pi

class Kit:
    fine = False; soft = False; raw = False      # soft: the phone version of the item designs, rounder than that of the fences and beds
    def __init__(s, phone=False): s.phone = phone; s.parts = {}
    thrift = False      # set by designs with hundreds of bars: their phone version gets by with fewer faces
    def lod(s, full, phone, fine=None): return phone if s.phone else fine if s.fine and fine is not None else full
    def tris(s): return {m: sum(len(p[2]) for p in ps) for m, ps in s.parts.items()}

    def add(s, V, F, mat='steel', ang=50, col=None, solid=True):
        """V: points, F: list of face arrays (triangles or quads); edges sharper than ang degrees stay sharp."""
        V = np.asarray(V, float); T = []
        for f in F:
            f = np.asarray(f, int)
            if not len(f): continue
            T.append(f if f.shape[1] == 3 else f[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3))      # the two halves of a square one after the other: packs better
        T = np.concatenate(T); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-7
        T, fn, ar = T[ok], fn[ok], ar[ok]
        if solid:
            o = V.mean(0); vol = np.einsum('ij,ij->', V[T[:, 0]] - o, np.cross(V[T[:, 1]] - o, V[T[:, 2]] - o))
            if vol < 0: T = T[:, ::-1]; fn = -fn
        u = fn / ar[:, None]; K = len(T) * 3; vid = T.ravel(); fid = np.repeat(np.arange(len(T)), 3)
        order = np.argsort(vid, kind='stable'); vs = vid[order]; cnt = np.bincount(vid, minlength=len(V)); st = np.r_[0, np.cumsum(cnt)[:-1]]
        rep = cnt[vs]; I = np.repeat(np.arange(K), rep); J = np.repeat(st[vs], rep) + np.arange(len(I)) - np.repeat(np.r_[0, np.cumsum(rep)[:-1]], rep)
        fi, fj = fid[order][I], fid[order][J]; w = np.einsum('ij,ij->i', u[fi], u[fj]) > math.cos(math.radians(ang)); I, fj = I[w], fj[w]
        N = np.stack([np.bincount(I, fn[fj, k], K) for k in range(3)], 1); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
        key = np.c_[vs, np.round(N * 60).astype(int)]; _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        back = np.empty(K, int); back[order] = inv
        C = None if col is None else np.broadcast_to(np.asarray(col, float), (len(V), 3))[vs[ix]]
        s.parts.setdefault(mat, []).append((V[vs[ix]], N[ix], back.reshape(-1, 3), C))

    # ---- sections: K x 2 points (across the bar in the panel plane, depth) ------------------------------------------------
    def rect(s, w, d, c=None):
        x, y = w / 2, d / 2
        if s.phone: return A([x, -y], [x, y], [-x, y], [-x, -y])
        if s.fine and min(w, d) >= 5:   # rounded edges
            c = min(max(1.3, .13 * min(w, d)) if c is None else c, .3 * min(w, d)); a = .2929 * c; q = [(0, c), (a, a), (c, 0)]   # distance from the two faces along the quarter circle
            return A(*[[x - i, y - j] for i, j in q], *[[-x + i, y - j] for i, j in q[::-1]], *[[-x + i, -y + j] for i, j in q], *[[x - i, -y + j] for i, j in q[::-1]])
        c = min(c if c is not None else 1.6, .22 * min(w, d)); return A([x, -y + c], [x, y - c], [x - c, y], [-x + c, y], [-x, y - c], [-x, -y + c], [-x + c, -y], [x - c, -y])
    def circ(s, r, n=None):
        n = n or s.lod(14 if r > 12 else 10, 4 if s.thrift and r < 9 else 7 if r > 12 else 5, int(min(max(10 + r * .9, 12), 36))); q = np.arange(n) * TAU / n; return np.c_[np.cos(q), np.sin(q)] * r
    def section(s, w, d, rnd): return s.circ(w / 2) if rnd else s.rect(w, d)
    def chamfer(s, w, d): x, y = w / 2, d / 2; c = min(1.6, .18 * min(w, d)); return A([x, -y + c], [x, y - c], [x - c, y], [-x + c, y], [-x, y - c], [-x, -y + c], [-x + c, -y], [x - c, -y])

    # ---- a section run along a path ----------------------------------------------------------------------------------------
    def sweep(s, P, sec, n=(0, 0, 1), mat='steel', scale=None, roll=None, cap='bevel', closed=False, ang=None, col=None):
        P = np.asarray(P, float); sec = np.asarray(sec, float)
        if closed and np.linalg.norm(P[0] - P[-1]) < 1e-6: P = P[:-1]
        N = len(P); K = sec.shape[-2]; ang = ang or (62 if K in (5, 6) else 50 if K != 7 else 55)
        d = (np.roll(P, -1, 0) - P) if closed else np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12
        din = np.roll(d, 1, 0) if closed else np.r_[d[:1], d]; dout = d if closed else np.r_[d, d[-1:]]
        T = din + dout; T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; mit = 1 / np.clip(np.einsum('ij,ij->i', T, din), .42, 1)
        nn = np.broadcast_to(np.asarray(n, float), (N, 3)); Y = nn - T * np.einsum('ij,ij->i', nn, T)[:, None]; l = np.linalg.norm(Y, axis=1)
        if l.min() < .1: nn = np.broadcast_to(A(1, 0, 0), (N, 3)); Y = nn - T * np.einsum('ij,ij->i', nn, T)[:, None]; l = np.linalg.norm(Y, axis=1)
        Y /= l[:, None]; X = np.cross(T, Y); S = np.broadcast_to(sec, (N, K, 2)).copy()
        if scale is not None: S = S * np.broadcast_to(np.asarray(scale, float).reshape(N, -1), (N, 2))[:, None, :]
        if roll is not None: c, q = np.cos(roll)[:, None], np.sin(roll)[:, None]; S = np.stack([S[..., 0] * c - S[..., 1] * q, S[..., 0] * q + S[..., 1] * c], -1)
        R = P[:, None] + X[:, None] * (S[..., 0] * mit[:, None])[..., None] + Y[:, None] * S[..., 1][..., None]
        rows = [r for r in R]
        if not closed and cap and (not s.phone or s.soft and cap == 'round'):
            hw = np.abs(S[0]).max(), np.abs(S[-1]).max(); steps = ([(.3, .92), (.6, .72), (.82, .45), (.94, .2)] if s.fine else [(.7, .6)] if s.phone else [(.55, .72), (.92, .3)]) if cap == 'round' else [(.05, .95), (.13, .84)] if s.fine else [(.12, .88)]
            for f, k in steps: rows.insert(0, P[0] - T[0] * hw[0] * f * (.8 if cap == 'round' else 1) + (R[0] - P[0]) * k); rows.append(P[-1] + T[-1] * hw[1] * f * (.8 if cap == 'round' else 1) + (R[-1] - P[-1]) * k)
        V = np.concatenate(rows); M = len(rows); i = np.arange(M if closed else M - 1)[:, None] * K; j = np.arange(K)[None]; j2 = (j + 1) % K; i2 = (i + K) % (M * K)
        F = [np.stack([i + j, i + j2, i2 + j2, i2 + j], -1).reshape(-1, 4)]
        if not closed and cap: q = np.arange(1, K - 1); F += [np.c_[0 * q, q + 1, q], np.c_[0 * q, q, q + 1] + (M - 1) * K]
        s.add(V, F, mat, ang, col, solid=not closed or True)

    def loft(s, rings, mat='steel', ang=50, col=None, caps=True):
        R = np.asarray(rings, float); M, K = R.shape[:2]; i = np.arange(M - 1)[:, None] * K; j = np.arange(K)[None]; j2 = (j + 1) % K
        F = [np.stack([i + j, i + j2, i + K + j2, i + K + j], -1).reshape(-1, 4)]
        if caps: q = np.arange(1, K - 1); F += [np.c_[0 * q, q + 1, q], np.c_[0 * q, q, q + 1] + (M - 1) * K]
        s.add(R.reshape(-1, 3), F, mat, ang, col)

    def lathe(s, prof, at, axis=(0, 1, 0), seg=None, square=0, mat='steel', ang=42, col=None, caps=True):
        """prof: (radius, height) pairs from the bottom up; square > 0 gives a rounded-square section turned to face the viewer."""
        prof = np.asarray(prof, float); caps = caps and not np.allclose(prof[0], prof[-1]); rm = prof[:, 0].max(); seg = seg or s.lod(14 if rm > 14 else 11 if rm > 9 else 9, 7 if rm > 12 else 5)
        if s.soft:
            if seg > 4: seg = max(seg, int(min(26, 6 + rm * .12)))      # 4 = meant to be square
            if len(prof) > 5 and not s.raw: prof = rdp(prof, min(2, max(.4, .03 * rm)))
        elif s.phone and len(prof) > 5: prof = rdp(prof, .09 * prof[:, 0].max())
        if s.fine and seg > 8: seg = max(seg, int(min(10 + rm * 1.1, 44 + rm * .2))); prof = refine(prof, ang)
        q = np.arange(seg) * TAU / seg + (TAU / 8 if seg == 4 else 0); c, z = np.cos(q), np.sin(q); m = (np.abs(c) ** 6 + np.abs(z) ** 6) ** (-1 / 6) * square + (1 - square)
        if seg == 4: m = m * 0 + 1
        ax = A(*axis); ax /= np.linalg.norm(ax); u = A(1, 0, 0) if abs(ax[0]) < .9 else A(0, 0, 1); u = u - ax * (u @ ax); u /= np.linalg.norm(u); v = np.cross(ax, u)
        ring = (u[None] * (c * m)[:, None] + v[None] * (z * m)[:, None]); s.loft([A(*at) + ax * h + ring * max(r, .05) for r, h in prof], mat, (ang if seg == 4 else max(ang, 360 / seg + 4)) if s.soft else 62 if s.phone else ang, col, caps)

    def box(s, lo, hi, mat='steel', c=1.5, col=None):
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float); m = (lo + hi) / 2; h = (hi - lo) / 2; c = 0 if s.phone else min(c, h.min() * .5)
        if not c:
            V = A(*[[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); return s.add(V, [A([0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3])], mat, 50, col)
        r = lambda x, z, y: [[m[0] + sx * x + dx, y, m[2] + sz * z + dz] for sx, sz, dx, dz in ((1, -1, 0, c), (1, 1, 0, -c), (1, 1, -c, 0), (-1, 1, c, 0), (-1, 1, 0, -c), (-1, -1, 0, c), (-1, -1, c, 0), (1, -1, -c, 0))]
        s.loft([r(h[0] - c, h[2] - c, lo[1]), r(h[0], h[2], lo[1] + c), r(h[0], h[2], hi[1] - c), r(h[0] - c, h[2] - c, hi[1])], mat, 50, col)

    def ball(s, at, r, ry=None, mat='steel', n=None):
        m = n or s.lod(8, 5); q = np.linspace(0, math.pi, m + 1); s.lathe(np.c_[np.sin(q) * r, -np.cos(q) * (ry or r)], at, seg=s.lod(14, 7), mat=mat, ang=70)

    # ---- bars ----------------------------------------------------------------------------------------------------------------
    def bar(s, segs, w, d, rnd=False, n=(0, 0, 1), hammer=0, cap='bevel', mat='steel'):
        """segs: [(a, b, twisted), ...] end to end on one line. A twisted piece makes one full turn."""
        P, roll, r = [], [], 0.
        for a, b, tw in segs:
            a, b = A(*a), A(*b); m = (10 if s.soft else s.lod(10, 5, 22)) if tw else 1
            if hammer and not tw and not s.phone: m = max(1, int(np.linalg.norm(b - a) / hammer))
            t = np.arange(m + 1) / m
            if P: t = t[1:]
            P += [a + (b - a) * q for q in t]; roll += [r + (TAU * q if tw else 0) for q in t]; r += TAU if tw else 0
        sec = s.section(w, d, rnd)
        if r and not rnd and not s.fine: sec = A([w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2], [-w / 2, -d / 2])
        if hammer and not s.phone and not rnd and len(P) > 3:   # hammer marks: the edges bitten in at every other step
            lo, hi = s.rect(w, d, 1.2), s.rect(w * .97, d * .97, .2 * min(w, d)); sec = np.stack([hi if i % 2 else lo for i in range(len(P))])
        if s.soft and not rnd and not r and len(P) == 2 and min(w, d) >= 6: sec = s.chamfer(w, d)
        s.sweep(P, sec, n, mat, roll=np.array(roll) if r else None, cap=cap, ang=100 if r and s.phone and not s.soft else None)

    def curve(s, P, w, d, rnd=False, n=(0, 0, 1), end=(None, None), hammer=0, mat='steel', twist=0, thin=None, corner=48):
        """A bent bar through the points P (3D). end: None = cut, 'taper' or 'snub' (the rolled end of a scroll) at either end."""
        P = np.asarray(P, float); closed = np.linalg.norm(P[0] - P[-1]) < .01 and len(P) > 3; Q, sharp = s.smooth(P, closed, hammer=(0 if not (s.soft and twist) else 130 / 7) if s.phone else hammer or twist and 130 / s.lod(14, 14, 24), sharp=corner)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; f = np.ones((len(Q), 2)); cap = 'bevel'
        for e, dist in ((end[0], L), (end[1], L[-1] - L)):
            if not e: continue
            if e == 'taper': f *= np.interp(dist, [0, min(90, L[-1] * .3)], [.62, 1])[:, None]; cap = 'round'
            if e == 'snub': f[:, 0] *= np.interp(dist, [0, w * .9, w * 2.6], [1.75, 1.6, 1]); cap = 'round'
            if e == 'flare': f *= np.interp(dist, [0, w * .6, w * 2.2, w * 8], [.7, 1.45, 1.5, 1])[:, None]; cap = 'round'   # hammered out broad before it rolls in
            if e == 'knob': f *= np.interp(dist, [0, w * .5, w * 1.6], [1.35, 1.35, 1])[:, None]; cap = 'round'
        sec = s.section(w, d, rnd) if rnd or max(w, d) > 12.5 or s.phone or s.fine else A([w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2], [-w / 2, -d / 2])
        if s.soft and not rnd and min(w, d) >= 9: sec = s.chamfer(w, d)
        if hammer and not s.phone and not rnd: lo, hi = s.rect(w, d, 1.2), s.rect(w * .97, d * .97, .2 * min(w, d)); sec = np.stack([hi if i % 2 else lo for i in range(len(Q))])
        s.sweep(Q, sec, n, mat, scale=f if (f != 1).any() else None, roll=L / 130 * TAU if twist and (not s.phone or s.soft) else None, cap=cap, closed=closed, ang=100 if s.phone and not s.soft and not rnd and max(w, d) < 14 else None)

    def smooth(s, P, closed, hammer=0, sharp=48):
        """Rounds a coarse polyline into a curve (keeping real corners) and keeps only as many points as the bend needs."""
        keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .05]; P = P[keep]
        if len(P) < 3: 
            if hammer: m = max(1, int(np.linalg.norm(P[-1] - P[0]) / hammer)); P = P[0] + (P[-1] - P[0]) * (np.arange(m + 1) / m)[:, None]
            return P, []
        d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); d /= l[:, None]; turn = np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i', d[:-1], d[1:]), -1, 1)))
        corner = [i + 1 for i in np.where(turn > sharp)[0]]; wrap = closed and math.degrees(math.acos(np.clip(d[-1] @ d[0], -1, 1))) > 48
        cuts = [0] + corner + [len(P) - 1]; out = [P[:1]]; tol, mx = (.8, math.radians(21)) if s.soft else s.lod((.45, math.radians(18)), (3.4, math.radians(50)) if s.thrift else (1.9, math.radians(36)), (.12, math.radians(10)))
        for a, b in zip(cuts[:-1], cuts[1:]):
            q = P[a:b + 1]
            if len(q) == 2:
                if hammer: m = max(1, int(np.linalg.norm(q[1] - q[0]) / hammer)); q = q[0] + (q[1] - q[0]) * (np.arange(m + 1) / m)[:, None]
                out.append(q[1:]); continue
            loop = closed and not wrap and len(cuts) == 2
            if loop: q = np.r_[q[-4:-1], q, q[1:4]]
            t = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(q, axis=0), axis=1)))]; Tn = np.gradient(q, t, axis=0, edge_order=2 if len(q) > 2 else 1); g = np.linspace(0, 1, 13)[:-1]
            h = np.diff(t); H = lambda i: (np.outer(2 * g ** 3 - 3 * g ** 2 + 1, q[i]) + np.outer(g ** 3 - 2 * g ** 2 + g, h[i] * Tn[i]) + np.outer(-2 * g ** 3 + 3 * g ** 2, q[i + 1]) + np.outer(g ** 3 - g ** 2, h[i] * Tn[i + 1]))
            D = np.concatenate([H(i) for i in range(3 if loop else 0, len(q) - 1 - (3 if loop else 0))] + [q[-1:] if not loop else q[-4:-3]])
            ds = np.linalg.norm(np.diff(D, axis=0), axis=1); D = D[np.r_[True, ds > 1e-6]]; ds = np.linalg.norm(np.diff(D, axis=0), axis=1); tt = np.diff(D, axis=0) / ds[:, None]; L = np.r_[0, np.cumsum(ds)]
            k = np.r_[0, 2 * np.linalg.norm(np.diff(tt, axis=0), axis=1) / (ds[1:] + ds[:-1]), 0]; k = np.convolve(np.pad(k, 6, 'edge'), np.ones(13) / 13, 'valid'); rho = np.maximum(np.maximum(k / mx, np.sqrt(k / (8 * tol))), 1 / hammer if hammer else 1e-6)
            c = np.r_[0, np.cumsum((rho[1:] + rho[:-1]) / 2 * ds)]; m = max(3 if loop else 1, math.ceil(c[-1])); u = np.interp(np.linspace(0, c[-1], m + 1), c, L); out.append(np.stack([np.interp(u, L, D[:, i]) for i in range(3)], 1)[1:])
        Q = np.concatenate(out)
        if closed and not wrap and not corner: Q[0] = Q[-1]
        return Q, corner

def refine(P, ang=42):
    """More points on the soft parts of a turned profile; what bends more than `ang` degrees stays an edge."""
    P = np.asarray(P, float); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1)
    if len(P) < 4 or l.min() < 1e-6: return P
    u = d / l[:, None]; t = np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i', u[:-1], u[1:]), -1, 1))); t = np.r_[0, t, 0]; soft = (t < ang) & (t > .5); out = [P[:1]]
    T = np.zeros_like(P); w = 1 / l; T[1:-1] = (u[:-1] * w[:-1, None] + u[1:] * w[1:, None]) / (w[:-1] + w[1:])[:, None]
    for i in range(len(l)):
        a, b = soft[i], soft[i + 1]
        if not a and not b or l[i] < .8: out.append(P[i + 1:i + 2]); continue
        n = int(min(max(math.ceil((t[i] * a + t[i + 1] * b) / 2 / 9), 1), 6, max(1, l[i] / .5))); g = (np.arange(n) + 1)[:, None] / n; h = 1.0 * l[i]; m1 = (T[i] if a else u[i]) * h; m2 = (T[i + 1] if b else u[i]) * h
        out.append((2 * g ** 3 - 3 * g ** 2 + 1) * P[i] + (g ** 3 - 2 * g ** 2 + g) * m1 + (3 * g ** 2 - 2 * g ** 3) * P[i + 1] + (g ** 3 - g ** 2) * m2)
    Q = np.concatenate(out); Q[:, 0] = np.maximum(Q[:, 0], min(.05, P[:, 0].min())); return Q

def rdp(P, eps):
    d = P[-1] - P[0]; l = np.linalg.norm(d); v = P - P[0]; e = np.abs(v[:, 0] * d[1] - v[:, 1] * d[0]) / l if l > 1e-9 else np.linalg.norm(v, axis=1); i = int(e.argmax())
    return np.r_[rdp(P[:i + 1], eps)[:-1], rdp(P[i:], eps)] if e[i] > eps and len(P) > 2 else P[[0, -1]]

# ==== weld seams ================================================================================================================
def bead(k, c, u, e, l, a, b, seed=0, n=9, m=8):
    """A short weld bead at c along u: a rippled half-round, a high towards e and b wide."""
    s = np.cross(u, e); g = np.random.RandomState(seed); t = np.linspace(-1, 1, n); q = np.arange(m) * TAU / m; R = []
    for i, x in enumerate(t): r = (1 - abs(x) ** 2.6) ** .5 * (1 + (.11 if i % 2 else -.05) + g.uniform(-.05, .05)) if 0 < i < n - 1 else .12; R.append(c + u * l * x + np.outer(np.cos(q) * b * r, s) + np.outer(np.sin(q) * a * r, e))
    k.loft(R, ang=75)

def touches(k, L, most=700):
    """Beads in the groove, in front and behind, where a bent bar runs along another one and touches it. L: [(points, w, d, round, normal), ...]"""
    own, A_, B_ = [], [], []
    for i, (P, *_) in enumerate(L): A_.append(P[:-1]); B_.append(P[1:]); own += [i] * (len(P) - 1)
    if not own: return 0
    A_, B_, own = np.concatenate(A_), np.concatenate(B_), np.array(own); D_ = B_ - A_; l2 = np.maximum((D_ ** 2).sum(1), 1e-9); lo, hi = np.minimum(A_, B_), np.maximum(A_, B_); W = np.array([q[1] for q in L], float); Dp = np.array([q[2] for q in L], float); Rn = np.array([q[3] for q in L], bool); Nn = np.array([q[4] for q in L], float); out = []; done = set()
    for i, (P, w, d, rnd, n) in enumerate(L):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if len(P) < 4 or l[-1] < 60 or min(w, d) < 4: continue
        m = max(4, int(l[-1] / 4)); t = np.linspace(0, l[-1], m + 1)[1:-1]; Q = np.stack([np.interp(t, l, P[:, j]) for j in range(3)], 1); U = np.gradient(Q, axis=0); U /= np.linalg.norm(U, axis=1)[:, None] + 1e-9
        c = np.where((own != i) & (lo < Q.max(0) + 40).all(1) & (hi > Q.min(0) - 40).all(1))[0]
        if not len(c): continue
        h = np.clip(np.einsum('ijk,jk->ij', Q[:, None] - A_[c][None], D_[c]) / l2[c], 0, 1); V = A_[c] + D_[c] * h[..., None] - Q[:, None]; r = np.linalg.norm(V, axis=2); s = V / (r[..., None] + 1e-9); j = own[c]
        def half(s_, w_, d_, r_, n_): q = np.abs((s_ * n_).sum(-1)); return np.where(r_, w_ / 2, q * d_ / 2 + np.sqrt(np.maximum(0, 1 - q * q)) * w_ / 2)      # how far a bar reaches towards s_
        hi_ = half(s, w, d, rnd, A(*n)); hj = half(s, W[j], Dp[j], Rn[j], Nn[j][None]); gap = r - hi_ - hj; par = np.abs(np.einsum('ik,jk->ij', U, D_[c] / np.sqrt(l2[c])[:, None])); ok = (gap > -1.3) & (gap < 1.1) & (par > .86) & (r > 3)
        for o in np.unique(j[ok.any(0)]):
            if (o, i) in done: continue
            done.add((i, o)); cols = j == o; g = np.where(ok[:, cols], gap[:, cols], 9); on = g.min(1) < 9; e = np.flatnonzero(np.diff(np.r_[0, on.astype(int), 0]))
            for a, b in zip(e[::2], e[1::2]):
                x = (a + b - 1) // 2; y = int(np.argmin(np.where(ok[x, cols], r[x, cols], 1e9))); y = np.flatnonzero(cols)[y]; u, s_ = U[x], s[x, y]; f = np.cross(u, s_); nf = np.linalg.norm(f)
                if nf < .7: continue
                f /= nf; ha = float(half(f, w, d, rnd, A(*n))); hb = float(half(f, W[o], Dp[o], Rn[o], Nn[o])); out.append((Q[x] + s_ * (hi_[x, y] + gap[x, y] / 2), u, f, min(ha, hb), min(w, W[o]), rnd or Rn[o], min((b - a) * 4 * .35, 9.)))
    for z, (c, u, f, h, w, rnd, l) in enumerate(out[:most]):
        b = float(np.clip(w * .24, 1.3, 3.2)); l = max(l, b * 1.8); fine = (9, 8) if len(out) < 260 else (7, 6)
        for sg in (1, -1): bead(k, c + f * sg * (h * .62 if rnd else h - .4), u, f * sg, l, max(b * .62, h * .16 if rnd else 0), b, z * 2 + (sg > 0), *fine)
    return min(len(out), most)

# ==== castings and forged ends ====================================================================================================
def blade_on(k, a, b, R, w, n=(0, 0, 1)):
    """The same spear head pointing any way, from a (its root) to b (its tip)."""
    a, b, n = A(*a), A(*b), A(*n); L = np.linalg.norm(b - a); u = (b - a) / L; x = np.cross(u, n); t = Kit(k.phone); t.fine = k.fine; t.soft = k.soft; blade(t, 0, 0, 0, L, R, w, wide=.45); M = np.stack([x, u, n])
    for V, N, T, C in t.parts['steel']: k.parts.setdefault('steel', []).append((V @ M + a, N @ M, T, C))

def blade(k, x, y, z, L, R, w, thick=.42, neck=.10, wide=.33, veins=False):
    """A forged leaf-shaped spear head on a bar w thick: square neck, swelling blade with a ridge, drawn out to a point."""
    yy = [0, neck * .5, neck, (neck + wide) / 2, wide, wide + .14, wide + .32, .86, .97, 1] if not k.phone else [0, neck, wide, .7, 1]
    a = np.interp(yy, [0, neck, (neck + wide) / 2, wide, wide + .14, wide + .32, .86, 1], [w / 2 * 1.05, w / 2 * .8, R * .82, R, R * .9, R * .56, R * .2, .4]); b = np.interp(yy, [0, neck, wide, .75, 1], [w / 2 * 1.05, w / 2 * .85, R * thick, R * thick * .55, .4])
    rings = []; K = 4 if k.phone else 8
    if k.fine: q = np.array(yy); a, b = (refine(np.c_[q * 100, v], 60) for v in (a / R * 40, b / R * 40)); z_ = np.unique(np.r_[np.linspace(0, 1, 34), q]); a, b = (np.interp(z_ * 100, v[:, 0], v[:, 1]) * R / 40 for v in (a, b)); yy = z_
    for i, t in enumerate(yy):
        sq = max(0, 1 - t / neck) if t < neck else 0; dia = A([1, 0], [.44, .44], [0, 1], [-.44, .44], [-1, 0], [-.44, -.44], [0, -1], [.44, -.44]) if K == 8 else A([1, 0], [0, 1], [-1, 0], [0, -1]); box = A([1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]) if K == 8 else A([1, 1], [-1, 1], [-1, -1], [1, -1])
        q = dia * (1 - sq) + box * sq if K == 8 else dia
        rings.append([[x + p[0] * a[i], y + t * L, z + p[1] * b[i]] for p in q])
    k.loft(rings, ang=40)
    if veins and not k.phone:
        for j in range(4):
            t = wide * .55 + j * .115; hw = float(np.interp(t, yy, a)) * .8
            for sg in (1, -1):
                for f in (1, -1): k.sweep([[x, y + (t - .05) * L, z + f * R * thick * .98], [x + sg * hw, y + (t + .10) * L, z + f * R * thick * .28]], k.circ(1.5, 5), cap=None)

def pyramid(k, x, y, z, L, R, w):
    """The cast spike of photo 993: turned collar, then a four-sided spike with a flared, turned-up skirt."""
    c = .36 * L
    if k.phone: return k.loft([[[x + q[0] * r, y + h, z + q[1] * r * f] for q in ([1, 0], [0, 1], [-1, 0], [0, -1])] for h, r, f in ((0, w * .7, 1), (c * .45, w * 1.05, 1), (c * .9, w * .7, 1), (c, R, .72), (c + .2 * (L - c), R * .5, .72), (L, .3, 1))], ang=70)
    k.lathe([(w * .62, 0), (w * .95, c * .06), (w * .95, c * .16), (w * .55, c * .26), (w * .8, c * .42), (w * .86, c * .52), (w * .5, c * .66), (w * .72, c * .82), (w * .6, c * 1.02)], (x, y, z))
    H = L - c; t = [0, .015, .05, .11, .2, .5, 1]; a = np.interp(t, [0, .015, .05, .11, .2, 1], [.80, 1.0, .93, .66, .50, .012]) * R
    k.loft([[[x + q[0] * r, y + c * .93 + u * H, z + q[1] * r * .72] for q in ([1, 0], [0, 1], [-1, 0], [0, -1])] for u, r in zip(t, a)], ang=35)

def lily(k, x, y, z, L, w):
    """Cast fleur-de-lis: ringed neck, pointed middle petal, two side petals rolling over."""
    m = L / 100
    if k.phone:   # a plain neck, a flat middle petal and two bent ones
        k.lathe([(w * .6, 0), (w * .95, 9 * m), (w * .6, 18 * m), (w * .95, 30 * m), (w * .6, 36 * m)], (x, y, z), seg=5)
        k.loft([[[x + r * c, y + h * m, z + r * .6 * s] for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1))] for h, r in ((34, 5 * m), (58, 13.5 * m), (80, 7 * m), (101, .4))], ang=100)
        for s in (1, -1): k.sweep([[x + s * a * m, y + b * m, z] for a, b in ((5, 30), (14, 48), (26, 50), (30, 34))], k.circ(1, 4), scale=[[4 * m, 4 * m], [6 * m, 6 * m], [5 * m, 5 * m], [2.4 * m, 2.4 * m]], cap=True, ang=100)
        return
    k.lathe([(w * .55, 0), (w * .8, 3 * m), (w * .95, 7 * m), (w * .8, 11 * m), (w * .55, 14 * m), (w * .7, 20 * m), (w * .55, 26 * m)], (x, y, z))
    yy = np.array([18, 30, 44, 58, 68, 80, 92, 101]); a = np.interp(yy, [18, 30, 44, 58, 68, 80, 92, 101], [6, 5.5, 9, 13.5, 12, 7, 3, .5]) * m; b = np.interp(yy, [18, 58, 80, 101], [6, 8, 4.5, .5]) * m
    k.loft([[[x + r * c, y + h * m, z + q * s] for c, s in ((1, 0), (.5, .6), (0, 1), (-.5, .6), (-1, 0), (-.5, -.6), (0, -1), (.5, -.6))] for h, r, q in zip(yy, a, b)], ang=48)
    for s in (1, -1):
        P = A([4, 22], [6, 32], [11, 43], [18, 50], [26, 50], [32, 44], [32, 36], [28, 32]) * m; q, _ = k.smooth(np.c_[P[:, 0] * s + x, P[:, 1] + y, 0 * P[:, 0] + z], False); t = np.linspace(0, 1, len(q))
        k.sweep(q, k.circ(1, k.lod(8, 5)), scale=np.c_[np.interp(t, [0, .4, .8, 1], [3.6, 5.6, 4.6, 2.6]) * m, np.interp(t, [0, .5, 1], [4.5, 6.5, 3]) * m], cap='round', ang=75)
    k.lathe([(w * .62, 0), (w * .98, 2.5 * m), (w * .98, 6 * m), (w * .62, 8.5 * m)], (x, y + 26 * m, z), square=.4)

COLLARS = {   # (radius, height) of a half or whole turned collar: radius 1 = r, height -1..1 = the half height
    'ball': [(.55, -1), (.72, -.86), (.72, -.72), (.5, -.62), (.82, -.42), (1, 0), (.82, .42), (.5, .62), (.72, .72), (.72, .86), (.55, 1)],
    'bells': [(.5, -1), (.62, -.88), (.92, -.52), (1.0, -.38), (.62, -.26), (.66, -.14), (1.3, -.06), (1.3, .06), (.66, .14), (.62, .26), (1.0, .38), (.92, .52), (.62, .88), (.5, 1)],
    'vase': [(.72, -1), (1.05, -.95), (1.05, -.86), (.74, -.80), (.9, -.62), (1.0, -.42), (.8, -.18), (1.1, -.10), (1.1, .02), (.78, .08), (1.0, .34), (1.04, .52), (.82, .78), (1.02, .86), (1.02, .95), (.72, 1)],
    'baluster': [(.44, -1), (.72, -.96), (.72, -.88), (.46, -.82), (.56, -.66), (.86, -.46), (.94, -.34), (.80, -.16), (.50, -.05), (.82, 0), (.82, .08), (.50, .13), (.84, .30), (1.0, .42), (.92, .56), (.60, .76), (.46, .84), (.72, .89), (.72, .97), (.44, 1)],
    'neck': [(.62, -1), (.95, -.92), (.95, -.62), (.66, -.5), (1.0, -.38), (1.05, -.1), (.72, .02), (1.05, .16), (1.0, .46), (.66, .58), (.9, .72), (.6, 1)],
    'spindle': [(.55, -1), (.8, -.94), (.8, -.86), (.55, -.8), (.78, -.55), (.62, -.24), (1, -.14), (1, .02), (.62, .12), (.95, .42), (.6, .78), (.8, .86), (.8, .94), (.55, 1)],
}
def collar(k, at, r, h, w, style='ball', square=0):
    if k.phone and not k.soft: return k.lathe([(max(a * r, w * .6), b * h) for a, b in ([(.6, -1), (1, -.25), (1, .25), (.6, 1)] if style == 'ball' else [(.7, -1), (1, -.45), (.7, -.15), (1.15, 0), (.7, .15), (1, .45), (.7, 1)])], at, square=square, seg=6)
    k.lathe([(max(a * r, w * .56), b * h) for a, b in COLLARS[style]], at, square=square, seg=k.lod(12, 6))

def clamp(k, at, hx, hy, hz, rings=3):
    """A band forged around a joint: a flat wrap with raised edges."""
    x, y, z = at
    if k.phone and not k.soft: return k.box((x - hx, y - hy, z - hz), (x + hx, y + hy, z + hz))
    if k.fine:      # half-round wire wrapped side by side
        side = hx < hy * .9; L, a, b = (hx, hy, hz) if side else (hy, hx, hz); r = L / rings; q = [(a + r * .2, b + r * .2 - 2.2), (a + r * .2 - 2.2, b + r * .2)]; q = [(-q[1][0], q[1][1]), (q[1][0], q[1][1]), q[0], (q[0][0], -q[0][1]), (q[1][0], -q[1][1]), (-q[1][0], -q[1][1]), (-q[0][0], -q[0][1]), (-q[0][0], q[0][1])]
        k.box((x - hx * .96, y - hy + (r * .3 if side else 0), z - hz + r * .3) if side else (x - hx + r * .3, y - hy * .96, z - hz + r * .3), (x + hx * .96, y + hy - r * .3, z + hz - r * .3) if side else (x + hx - r * .3, y + hy * .96, z + hz - r * .3))
        for i in range(rings): c = L * (2 * i - rings + 1) / rings; k.sweep([(x + c, y + u, z + v) if side else (x + u, y + c, z + v) for u, v in q], k.circ(r * 1.02, 12), (1, 0, 0) if side else (0, 1, 0), closed=True, ang=75)
        return
    if hx < hy * .9:   # the bars it holds run sideways
        for i in range(rings): c = x + hx * (2 * i - rings + 1) / rings; e = 0 if i % 2 else 1.3; k.box((c - hx / rings, y - hy - e, z - hz - e), (c + hx / rings, y + hy + e, z + hz + e), c=1.6)
        return
    for i in range(rings): c = y + hy * (2 * i - rings + 1) / rings; e = 0 if i % 2 else 1.3; k.box((x - hx - e, c - hy / rings, z - hz - e), (x + hx + e, c + hy / rings, z + hz + e), c=1.6)

def rosette(k, at, R, n=(0, 0, 1), petals=10, mat='steel', both=True):
    """Cast flower: a boss, a groove and rounded petals with creases between them."""
    if k.phone and R < 18: return [k.lathe([(R, 0), (R * .75, R * .3), (.1, R * .42)], at, A(*n) * s, seg=6, mat=mat) for s in ((1, -1) if both else (1,))]
    small = R < 18   # rivets
    nr = [.22, .36, .8, 1.0] if k.phone or small else [.10, .22, .30, .38, .62, .84, .95, 1.0]; hh = np.interp(nr, [0, .22, .30, .38, .62, .84, .95, 1], [.40, .33, .19, .17, .26, .25, .17, .06]) * R; M = petals * (4 if k.soft else k.lod(4 if small else 6, 4 if small else 2, 6 if small else 12)); q = np.arange(M) * TAU / M; g = np.abs(np.cos(petals / 2 * q)) if not k.phone or k.soft else (np.arange(M) % 2 == 0).astype(float)
    n = A(*n); n /= np.linalg.norm(n); u = A(1, 0, 0) - n * n[0] if abs(n[0]) < .9 else A(0, 1, 0); u /= np.linalg.norm(u); v = np.cross(n, u); at = A(*at); V = []; F = []
    for sg in ((1, -1) if both else (1,)):
        b0 = sum(len(a) for a in V); rows = [np.array([at + n * sg * .42 * R])]
        for r, h in zip(nr, hh):
            f = (.45 + .55 * g ** .55) if r > .3 else 1.; rr = R * r * (1 if r < .9 else .86 + .14 * g ** .5); rows.append(at + (u[None] * (np.cos(q) * rr)[:, None] + v[None] * (np.sin(q) * rr)[:, None]) + n[None] * (sg * h * f * np.ones(M))[:, None])
        rows.append(at + (rows[-1] - at) * 1 - n[None] * np.einsum('ij,j->i', rows[-1] - at, n)[:, None]); V += rows; a = np.arange(M); b = (a + 1) % M; t = [np.c_[b0 + 0 * a, b0 + 1 + a, b0 + 1 + b]]; Q = []
        for i in range(len(nr)): p = b0 + 1 + i * M; Q.append(np.c_[p + a, p + M + a, p + M + b, p + b])
        F += [f if sg > 0 else f[:, ::-1] for f in t + Q]
    k.add(np.concatenate(V), F, mat, 55, solid=False)

def petal(k, a, b, w, t, n=(0, 0, 1), mat='steel', bend=0, point=.12):
    """A cast teardrop leaf from a (root) to b (tip), w wide, t high above the plate, with a groove down the middle."""
    a, b, n = A(*a), A(*b), A(*n); d = b - a; L = np.linalg.norm(d); d /= L; x = np.cross(d, n); st = np.linspace(0, 1, k.lod(8, 4, 16)); rings = []
    for u in st:
        h = np.interp(u, [0, .25, .55, .82, 1], [.42, .85, 1, .72, point]); c = a + d * L * u + x * bend * math.sin(math.pi * u * .9) + n * t * .25 * math.sin(u * math.pi); f = .55 + .45 * h
        rings.append([c - x * w / 2 * h, c - x * w * .27 * h + n * t * f, c + n * t * .62 * f, c + x * w * .27 * h + n * t * f, c + x * w / 2 * h, c - n * 1.5] if not k.phone else [c - x * w / 2 * h, c + n * t * f, c + x * w / 2 * h, c - n * 1.5])
    k.loft(rings, mat, 46)

def bigrose(k, at, R, n=(0, 0, 1), mat='bronze'):
    """Full cast rose: pointed leaves behind, round petals in front, a boss (photo 964)."""
    at = A(*at); n = A(*n); u = A(1, 0, 0) if abs(n[0]) < .9 else A(0, 0, 1); v = np.cross(n, u)
    for i in range(k.lod(16, 8)): q = i * TAU / k.lod(16, 8); e = u * math.cos(q) + v * math.sin(q); petal(k, at + e * R * .3, at + e * R * (1.0 if i % 2 == 0 else .86), R * .32, R * .11, n, mat)
    rosette(k, at + n * R * .10, R * .62, n, 6, mat, both=False); rosette(k, at + n * R * .24, R * .32, n, 5, mat, both=False)

def longcast(k, at, W, H, mat='bronze'):
    """Long applique: a rose in an oval with acanthus sprays to both sides (photos 902, 955)."""
    x, y, z = at; rosette(k, (x, y, z + 3), H * .30, petals=8, mat=mat, both=False)
    if not k.phone: q = np.linspace(0, TAU, 25); k.sweep(np.c_[x + np.cos(q) * H * .42, y + np.sin(q) * H * .40, 0 * q + z + 2], k.circ(H * .055, 6), mat=mat, closed=True)
    for s in (1, -1):
        for a, b, w, bd in (((.34, .16), (.62, .46), .22, .05), ((.34, -.16), (.62, -.46), .22, -.05), ((.42, .06), (.92, .30), .20, .06), ((.42, -.06), (.92, -.30), .20, -.06), ((.5, 0), (1.55, 0), .24, 0), ((1.0, .05), (1.32, .24), .15, .03), ((1.0, -.05), (1.32, -.24), .15, -.03), ((.05, .36), (.34, .5), .18, .04), ((.05, -.36), (.34, -.5), .18, -.04)):
            f = W / (H * 3.1); petal(k, (x + s * a[0] * H * f, y + a[1] * H, z), (x + s * b[0] * H * f, y + b[1] * H, z), w * H, H * .12, mat=mat, bend=bd * H * -s)

def cornercast(k, at, S, sx, sy, mat='bronze'):
    """Acanthus corner of size S filling the corner at `at`, growing towards (sx, sy)."""
    x, y, z = at; q = lambda u, v: (x + sx * u * S, y + sy * v * S, z)
    for a, b, w, bd in (((.05, .05), (.62, .62), .26, 0), ((.10, .02), (.98, .12), .22, -.06), ((.02, .10), (.12, .98), .22, .06), ((.2, .08), (.80, .40), .20, -.05), ((.08, .2), (.40, .80), .20, .05), ((.45, .05), (.72, .24), .14, 0), ((.05, .45), (.24, .72), .14, 0)): petal(k, q(*a), q(*b), w * S, S * .10, mat=mat, bend=bd * S * sx * sy)
    if not k.phone: k.ball((x + sx * .16 * S, y + sy * .16 * S, z + S * .06), S * .09, mat=mat)

def leaf(k, at, L, W, rot, n=(0, 0, 1), lobes=0, curl=.18, mat='steel'):
    """Cut and hammered sheet leaf with a raised rib; at = its middle, rot = direction of the tip; lobes: ivy outline."""
    if k.fine: return veined(k, at, L, W, rot, n, lobes, curl, mat)
    at, n = A(*at), A(*n); u0 = A(1, 0, 0) if abs(n[0]) < .9 else A(0, 0, -1); v0 = np.cross(n, u0); u = u0 * math.cos(rot) + v0 * math.sin(rot); v = np.cross(n, u); st = np.linspace(0, 1, k.lod(17 if lobes else 9, 7 if lobes else 5)) if not k.soft else [0, .3, .68, 1] if getattr(k, 'leaf_e', 1) < 1 else [0, .06, .22, .30, .42, .52, .62, .72, .85, 1] if lobes else [0, .08, .26, .5, .75, .92, 1]; rings = []
    for t in st:
        h = np.interp(t, [0, .06, .22, .30, .42, .52, .62, .72, .85, 1], [.10, .5, 1, .62, .74, .50, .60, .40, .2, .02]) if lobes else np.interp(t, [0, .08, .3, .5, .75, .92, 1], [.12, .45, .95, 1, .62, .22, .03])
        c = at + u * L * (t - .5) + n * L * curl * (4 * (t - .5) ** 2 - .4) * .5; e = v * W / 2 * h
        if k.phone: rings.append([c - e, c + n * W * .12, c + e, c - n * 2]); continue
        rings.append([c - e + n * W * .10 * h, c - e * .5 + n * W * .03, c + n * W * .10, c + e * .5 + n * W * .03, c + e + n * W * .10 * h, c - n * 2.2])
    k.loft(rings, mat, k.lod(40, 100))

def veined(k, at, L, W, rot, n=(0, 0, 1), lobes=0, curl=.18, mat='steel', t=1.6):
    """The leaf of the fine version: a hammered sheet with a raised rib, side veins and, if it has lobes, a toothed edge."""
    at, n = A(*at), A(*n); u0 = A(1, 0, 0) if abs(n[0]) < .9 else A(0, 0, -1); v0 = np.cross(n, u0); u = u0 * math.cos(rot) + v0 * math.sin(rot); v = np.cross(n, u); e = getattr(k, 'leaf_e', 1)
    nt = int(np.clip(L / 2.2 * e, 14 if e == 1 else 9, 60)); ns = int(np.clip(W / 2.6 * e, 8 if e == 1 else 4, 30)) // 2 * 2; tt = np.linspace(0, 1, nt + 1); ss = np.linspace(-1, 1, ns + 1); T_, S_ = np.meshgrid(tt, ss, indexing='ij'); q = np.abs(S_)
    key = ([0, .06, .22, .30, .42, .52, .62, .72, .85, 1], [.10, .5, 1, .62, .74, .50, .60, .40, .2, .02]) if lobes else ([0, .08, .3, .5, .75, .92, 1], [.12, .45, .95, 1, .62, .22, .03]); f = refine(np.c_[np.array(key[0]) * 100, np.array(key[1]) * 40], 80); h = np.interp(tt * 100, f[:, 0], f[:, 1]) / 40
    if lobes: h = h * (1 + .07 * np.where(np.arange(nt + 1) % 2, 1, -1) * (tt < .95) * (tt > .05))
    nv = max(4, min(9, round(L / max(7, W * .22)))); ph = T_ * nv - q * (.55 * W / L * nv); fr = ph - np.floor(ph); vein = np.exp(-((fr - .5) / .13) ** 2) * (1 - q) ** .35 * (1 - T_) ** .3 * (T_ > .04); rib = np.exp(-(S_ / .11) ** 2)
    z = W * (.10 * h[:, None] * q ** 1.5 + .085 * rib * (1 - T_ * .6) + .030 * vein * h[:, None] - .02 * np.sin(q * math.pi) * h[:, None])
    c = at + np.outer(L * (tt - .5), u) + np.outer(L * curl * (4 * (tt - .5) ** 2 - .4) * .5, n); P = c[:, None] + v[None, None] * (S_ * W / 2 * h[:, None])[..., None] + n[None, None] * z[..., None]; P = P + u[None, None] * (.05 * L * q * (1 - T_) * h[:, None])[..., None]
    m = ns + 1; N = P.shape[0] * m; i = (np.arange(nt)[:, None] * m + np.arange(ns)[None]).ravel(); F = np.stack([i, i + 1, i + m + 1, i + m], 1); b = np.array([*range(m), *[j * m + ns for j in range(1, nt + 1)], *[nt * m + j for j in range(ns - 1, -1, -1)], *[j * m for j in range(nt - 1, 0, -1)]]); j = np.roll(b, -1)
    k.add(np.r_[P.reshape(-1, 3), P.reshape(-1, 3) - n * t], [F, F[:, ::-1] + N, np.stack([b, b + N, j + N, j], 1)], mat, 58)

def plume(k, P, W, n=(0, 0, 1), mat='steel'):
    """A long feathered leaf (acanthus) bent along the line P from its stalk to its tip, W wide, with teeth pointing to the tip."""
    P, n = np.asarray(P, float), A(*n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = 0 if k.phone else max(5, round(L[-1] / (W * (.26 if k.fine else .42)))); at = lambda t: A(*[np.interp(t * L[-1], L, P[:, i]) for i in range(3)])
    ts = np.linspace(0, 1, 7) if k.phone else np.sort(np.r_[0, [(i + f) / m for i in range(m) for f in (.02, .5, .98)], 1]); R = []
    for t in ts:
        c = at(t); u = at(min(1, t + .02)) - at(max(0, t - .02)); u /= np.linalg.norm(u) + 1e-9; v = np.cross(n, u); q = (t * m) % 1 if m else 1; h = np.interp(t, [0, .1, .4, .75, 1], [.34, .8, 1, .74, .06]) * (.62 + .38 * q); e = v * W / 2 * h; b = n * W * .16
        R.append([c - e, c + b * .9, c + e, c - n * 2] if k.phone else [c - e - n * 1, c - e * .55 + b * .75, c - e * .16 + b * .35, c + b * .8, c + e * .16 + b * .35, c + e * .55 + b * .75, c + e - n * 1, c - n * 2.5])
    k.loft(R, mat, 34 if not k.phone else 100)

def plate_foot(k, lo, hi, w, shoe=False):
    """Base plate of a post with four bolts, or a cast flared shoe."""
    lo, hi = A(*lo), A(*hi); m = (lo + hi) / 2; h = (hi - lo) / 2
    if shoe:
        q = [(1, 0), (1, .28), (.86, .4), (.66, .62), (.6, 1)]; H = 26
        return k.loft([[[m[0] + sx * h[0] * r, lo[1] + t * H, m[2] + sz * h[2] * r] for sx, sz in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for r, t in q], ang=30)
    k.box(lo, hi)
    if not k.phone and h[0] > w * .62:
        for sx in (1, -1):
            for sz in (1, -1): k.lathe([(5.2, 0), (5.2, 5), (3.6, 6.2)], (m[0] + sx * (h[0] - 11), hi[1], m[2] + sz * (h[2] - 11)), seg=6)

LOCK = A([0, 1], [.34, .985], [.5, .9], [.72, .95], [1, .86], [.9, .70], [1.0, .56], [.82, .40], [.92, .22], [.80, .0], [.92, -.22], [.82, -.40], [1.0, -.56], [.9, -.70], [1, -.86], [.72, -.95], [.5, -.9], [.34, -.985], [0, -1])
def lock(k, at, hw, hh, side, ornate=True, both=True):
    """Lock plate with a wavy cut edge and a raised rim, a lever handle pointing to `side` and the key cylinder."""
    x, y, z = at
    for f in ((1, -1) if both else (1,)):
        zf = z if f > 0 else -z; out = np.r_[LOCK, (LOCK * [-1, 1])[::-1][1:-1]] if ornate else A([0, 1], [.9, 1], [1, .97], [1, -.97], [.9, -1], [-.9, -1], [-1, -.97], [-1, .97], [-.9, 1])
        if k.phone and ornate: out = out[::2]
        r = lambda s_, t: [[x + p[0] * hw * s_, y + p[1] * (hh * (1 if s_ == 1 else s_ + (1 - s_) * .5)), zf + f * t] for p in out]
        rings = [r(1, -3), r(1, 3), r(.93, 5), r(.84, 2.6)] if ornate and not k.phone else [r(1, -3), r(1, 4)]
        cen = np.array([[x, y, zf + f * (2.6 if ornate and not k.phone else 4)]]); R = np.array(rings); M, K = R.shape[:2]; i = np.arange(M - 1)[:, None] * K; j = np.arange(K)[None]; j2 = (j + 1) % K
        Fs = [np.stack([i + j, i + j2, i + K + j2, i + K + j], -1).reshape(-1, 4), np.c_[np.arange(K) + (M - 1) * K, (np.arange(K) + 1) % K + (M - 1) * K, np.full(K, M * K)]]
        if f > 0: Fs = [q[:, ::-1] for q in Fs]
        V = np.r_[R.reshape(-1, 3), cen]; a, b, c = V[Fs[1][0]]; 
        if np.cross(b - a, c - a)[2] * f < 0: Fs = [q[:, ::-1] for q in Fs]
        k.add(V, Fs, 'steel', 32, solid=False)
        hx, hy = x, y + hh * .16; k.lathe([(11, 0), (11, 4), (8, 7), (7, 30)], (hx, hy, zf + f * 2), (0, 0, f)); P = A([0, 0], [side * 30, 3], [side * 70, 4], [side * 104, -4], [side * 118, -14]); q, _ = k.smooth(np.c_[P[:, 0] + hx, P[:, 1] + hy, np.full(5, zf + f * 30.)], False); t = np.linspace(0, 1, len(q)); k.sweep(q, k.circ(1, k.lod(8, 5)), scale=np.c_[np.interp(t, [0, .3, .8, 1], [8, 6.5, 8.5, 5]), np.interp(t, [0, .3, 1], [6, 4.5, 4])], cap='round', ang=75)
        k.lathe([(8.5, 0), (8.5, 6), (7, 8)], (x, y - hh * .34, zf + f * 2), (0, 0, f)); k.box((x - 4, y - hh * .34 - 21, zf + f * 1), (x + 4, y - hh * .34, zf + f * 8))

def hinge(k, x, y, z, w, side):
    """Barrel hinge between a leaf's stile (its outer edge at x) and the pillar on `side`."""
    k.lathe([(9, -42), (11, -40), (11, -2), (9.5, 0), (11, 2), (11, 40), (9, 42)], (x + side * 11, y, z), seg=k.lod(12, 6))
    k.box((x + side * 11, y + 6, z - 4), (x + side * 42, y + 36, z + 4)); k.ball((x + side * 11, y + 45, z), 8)
