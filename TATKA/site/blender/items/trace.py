"""Turns the dark lines of a straight-on photo into bent bars: traces/<name>.json, used by Obj.traced(). Needs numpy, scipy, opencv and scikit-image.
  trace(name, photo, box=(x0, y0, x1, y1) or quad=[4 corners], mm=width of that box in mm, ...)  ->  strokes in mm, centred on the box, y up."""
import json, math, os, cv2, numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from skimage.morphology import skeletonize
HERE = os.path.dirname(os.path.abspath(__file__)); WWW = os.path.join(HERE, '..', '..', 'wwwroot')
def photo_file(i):
    D = json.load(open(os.path.join(HERE, '..', '..', 'data', 'designs.json'), encoding='utf-8-sig')); return os.path.join(WWW, next(d['img'] for d in D if d['id'] == i))

def trace(name, photo, box=None, quad=None, ratio=None, mm=1000, thr=None, light=False, sym='', drop=(), keep=None, bg=.12, smooth=.8, minlen=2.2, up=1700, spur=1.3, join_=42, show=None, close=0, chan=None, blobs=0, cut=False, soft=0):
    im = cv2.imdecode(np.fromfile(photo_file(photo), np.uint8), 1); h, w = im.shape[:2]
    if quad is None: x0, y0, x1, y1 = box or (0, 0, w, h); quad = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; ratio = ratio or (y1 - y0) / (x1 - x0)
    q = np.float32(quad); W = up; H = int(up * ratio)
    if H > up: W, H = int(W * up / H), up
    X = cv2.getPerspectiveTransform(q, np.float32([(0, 0), (W, 0), (W, H), (0, H)])); im = cv2.warpPerspective(im, X, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); k = mm / W
    g = (im[..., chan] if chan is not None else cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)).astype(np.float32); g = 255 - g if light else g; s = min(1, 420 / max(W, H)); r = int(max(W, H) * s * bg) // 2 * 2 + 1
    small = cv2.resize(g, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); b = cv2.dilate(small, np.ones((r, r))); b = cv2.GaussianBlur(cv2.erode(b, np.ones((r, r))), (0, 0), r / 3); d = cv2.GaussianBlur(cv2.resize(b, (W, H)) - g, (0, 0), 1.6)
    t = thr if thr is not None else cv2.threshold(np.clip(d, 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_OTSU)[0] * .85; m = (d > t).astype(np.uint8)
    def poly(p): p = np.float32(p); p = p if len(p) > 2 else np.float32([p[0], (p[1][0], p[0][1]), p[1], (p[0][0], p[1][1])]); return cv2.perspectiveTransform(p[None], X)[0].astype(np.int32)
    if keep: z = np.zeros_like(m); [cv2.fillPoly(z, [poly(p)], 1) for p in keep]; m &= z
    for p in drop: cv2.fillPoly(m, [poly(p)], 0)
    if 'L' in sym: m[:, W - W // 2:] = m[:, :W // 2][:, ::-1]
    if 'R' in sym: m[:, :W // 2] = m[:, W - W // 2:][:, ::-1]
    if 'T' in sym: m[H - H // 2:] = m[:H // 2][::-1]
    if 'B' in sym: m[:H // 2] = m[H - H // 2:][::-1]
    if close: m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close)))
    if cut: return cutout(name, photo, m, k, W, H, soft, im, show)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8); dt0 = distance_transform_edt(m); width = 2 * np.median(dt0[skeletonize(m > 0)]) if m.any() else 6
    for i in range(1, n):
        if st[i, 4] < width * width * 5: m[lab == i] = 0
    B_ = []
    if blobs:      # leaves, flowers and rosettes: whatever is more than `blobs` times as thick as the bars
        r_ = int(width * blobs) // 2 * 2 + 1; e = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r_, r_))); nb_, lb = cv2.connectedComponents(e)
        for i in range(1, nb_):
            c = np.argwhere(lb == i)[:, ::-1].astype(float); o = c.mean(0); u, sv, vt = np.linalg.svd(c - o, full_matrices=False); a_ = c - o; L_, W_ = np.ptp(a_ @ vt[0]), np.ptp(a_ @ vt[1]); d_ = vt[0]
            if (((a_ @ d_) ** 3).mean()) < 0: d_ = -d_      # the thinner end is the tip
            B_.append({'at': [round((o[0] - W / 2) * k, 1), round((H / 2 - o[1]) * k, 1)], 'L': round(L_ * k), 'W': round(W_ * k), 'a': round(math.degrees(math.atan2(-d_[1], d_[0])))})
        m[cv2.dilate(e, np.ones((3, 3), np.uint8)) > 0] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - m, connectivity=4)
    for i in range(1, n):
        if st[i, 4] < width * width * .8: m[lab == i] = 1
    m = np.pad(m, 2); dt = distance_transform_edt(m); sk = skeletonize(m > 0); pts = set(map(tuple, np.argwhere(sk))); N8 = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]
    def nb(p):
        o = [(p[0] + a, p[1] + b_) for a, b_ in N8 if (p[0] + a, p[1] + b_) in pts]; c = [x for x in o if x[0] == p[0] or x[1] == p[1]]
        return [x for x in o if x in c or not any(abs(x[0] - y[0]) + abs(x[1] - y[1]) == 1 for y in c)]     # no diagonal short cuts
    NB = {p: nb(p) for p in pts}; nodes = {p for p in pts if len(NB[p]) != 2}; E = []; used = set()
    for a in nodes:
        for b_ in NB[a]:
            if (a, b_) in used: continue
            path = [a, b_]; used.add((a, b_))
            while path[-1] not in nodes:
                nx = [x for x in NB[path[-1]] if x != path[-2]]
                if not nx: break
                path.append(nx[0])
            used.add((path[-1], path[-2])); E.append(path)
    seen = {p for e in E for p in e} | nodes
    for p in pts - seen:      # plain rings
        if p in seen: continue
        path = [p, NB[p][0]]; seen |= set(path)
        while True:
            nx = [x for x in NB[path[-1]] if x != path[-2]]
            if not nx or nx[0] == p: path.append(p); break
            path.append(nx[0]); seen.add(nx[0])
        E.append(path)
    L = lambda e: sum(math.dist(a, b_) for a, b_ in zip(e, e[1:]))
    # drop spurs, contract the short links inside thick crossings, then join pieces that run on through a crossing
    for _ in range(3):
        deg = {}; [deg.__setitem__(p, deg.get(p, 0) + 1) for e in E for p in (e[0], e[-1]) if e[0] != e[-1] or p is e[0]]; F = []
        for e in E:
            free = [p for p in (e[0], e[-1]) if deg.get(p, 0) == 1]
            if len(free) == 1 and e[0] != e[-1] and L(e) < spur * 2 * max(dt[p] for p in (e[0], e[-1]) if p not in free) + 1: continue
            F.append(e)
        if len(F) == len(E): break
        E = F
    par = {}
    def root(p):
        while par.get(p, p) != p: p = par[p]
        return p
    K = []
    for e in sorted(E, key=L):
        if e[0] != e[-1] and L(e) < 1.15 * (dt[e[0]] + dt[e[-1]]) and all(sum(x in (f[0], f[-1]) for f in E) >= 3 for x in (e[0], e[-1])): par[root(e[0])] = root(e[-1])
        else: K.append(e)
    grp = {}; [grp.setdefault(root(p), set()).add(p) for e in E for p in (e[0], e[-1])]; cen = {r_: np.mean(list(v), 0) for r_, v in grp.items()}
    S = [{'p': np.array(e, float), 'n': [root(e[0]), root(e[-1])]} for e in K]
    for s_ in S:
        if len(s_['p']) > 2: s_['p'][0], s_['p'][-1] = cen[s_['n'][0]], cen[s_['n'][1]]
    def direction(s_, end):
        p = s_['p'] if end == 0 else s_['p'][::-1]; c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; r_ = max(4, dt[tuple(np.int32(p[0]))] * 1.1); f = lambda u: np.array([np.interp(u, c, p[:, j]) for j in (0, 1)]); v = f(min(c[-1], r_ * 3.2)) - f(min(c[-1] * .4, r_)); return v / (np.linalg.norm(v) + 1e-9)
    link = {}
    for r_ in cen:
        H_ = [(i, e, direction(s_, e)) for i, s_ in enumerate(S) for e in (0, 1) if s_['n'][e] == r_]; C = sorted((math.degrees(math.acos(np.clip(-u @ v, -1, 1))), i, e, j, f) for a, (i, e, u) in enumerate(H_) for (j, f, v) in H_[a + 1:] if (i, e) != (j, f))
        for ang, i, e, j, f in C:
            if ang < (join_ if len(H_) > 2 else 70) and (i, e) not in link and (j, f) not in link: link[(i, e)] = (j, f); link[(j, f)] = (i, e)
    done = set(); out = []
    for i in range(len(S)):
        if i in done: continue
        a, e = i, 0; vis = {i}                 # walk back to where this bar begins
        while (a, e) in link:
            j, f = link[(a, e)]
            if j in vis: break
            vis.add(j); a, e = j, 1 - f
        cur, st_ = a, e; P = []; ring = False
        while True:
            done.add(cur); p = S[cur]['p'] if st_ == 0 else S[cur]['p'][::-1]; P += list(p if not P else p[1:]); o = (cur, 1 - st_)
            if o not in link: break
            j, f = link[o]
            if j in done: ring = j == a; break
            cur, st_ = j, f
        out.append((np.array(P), ring or np.allclose(P[0], P[-1])))
    R = []
    for P, ring in out:
        l = np.linalg.norm(np.diff(P, axis=0), axis=1); P = P[np.r_[True, l > 0]]; c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if c[-1] < width * minlen: continue
        n_ = max(8, int(c[-1] / 2)); u = np.linspace(0, c[-1], n_); Q = np.stack([np.interp(u, c, P[:, j]) for j in (0, 1)], 1); wd = 2 * np.array([dt[tuple(np.int32(np.round(p)))] for p in Q]); wm = float(np.median(wd)); sg = max(1.5, wm * smooth) / 2
        if ring: Q = gaussian_filter1d(Q[:-1], sg, axis=0, mode='wrap'); Q = np.r_[Q, Q[:1]]
        else:
            A0 = 2 * Q[0] - Q[1:int(4 * sg) + 2][::-1]; A1 = 2 * Q[-1] - Q[-int(4 * sg) - 2:-1][::-1]; G = gaussian_filter1d(np.r_[A0, Q, A1], sg, axis=0); Q = G[len(A0):len(A0) + n_]
        e = ''
        if not ring:      # a free end reaches half a width further than its centre line; swollen ends are knobs
            for z, a_, b_ in ((0, Q[0], Q[min(3, n_ - 1)]), (1, Q[-1], Q[-min(4, n_)])):
                m_ = max(2, int(wm * .6)); big = wd[:m_].max() if z == 0 else wd[-m_:].max(); e += 'k' if big > 1.45 * wm else '-'
        x = (Q[:, 1] - 2 - W / 2) * k; y = (H / 2 - Q[:, 0] + 2) * k; Z = np.c_[x, y]; keep_ = [0]
        def rec(a_, b_):
            if b_ - a_ < 2: return
            v = Z[b_] - Z[a_]; q_ = Z[a_ + 1:b_] - Z[a_]; ll = np.linalg.norm(v); er = np.abs(q_[:, 0] * v[1] - q_[:, 1] * v[0]) / ll if ll > 1e-6 else np.linalg.norm(q_, axis=1); i_ = int(er.argmax())
            if er[i_] > max(.12, wm * k * .03): rec(a_, a_ + 1 + i_); keep_.append(a_ + 1 + i_); rec(a_ + 1 + i_, b_)
        rec(0, len(Z) - 1); keep_.append(len(Z) - 1); R.append({'w': round(wm * k, 1), 'e': e if 'k' in e else '', 'p': [[round(float(v), 1) for v in p] for p in Z[keep_]]})
    R.sort(key=lambda s_: -len(s_['p'])); os.makedirs(HERE + '/traces', exist_ok=True); json.dump({'photo': photo, 'size': [round(W * k), round(H * k)], 'strokes': R, **({'blobs': B_} if blobs else {})}, open(f'{HERE}/traces/{name}.json', 'w'), separators=(',', ':'))
    if show:
        v = cv2.addWeighted(im, .45, np.full_like(im, 255), .55, 0); rng = np.random.RandomState(3)
        for i, s_ in enumerate(R):
            c = tuple(int(x) for x in rng.randint(0, 200, 3)); p = np.array(s_['p']); z = np.int32(np.c_[p[:, 0] / k + W / 2, H / 2 - p[:, 1] / k]); cv2.polylines(v, [z], False, c, 4, cv2.LINE_AA); mid = z[len(z) // 2]; cv2.putText(v, str(i), (int(mid[0]), int(mid[1])), 0, 1.0, c, 3)
        for i, b_ in enumerate(B_): c = (int(b_['at'][0] / k + W / 2), int(H / 2 - b_['at'][1] / k)); q_ = math.radians(b_['a']); cv2.arrowedLine(v, c, (int(c[0] + math.cos(q_) * b_['L'] / k / 2), int(c[1] - math.sin(q_) * b_['L'] / k / 2)), (0, 0, 255), 5); cv2.putText(v, str(i), c, 0, 1, (0, 0, 160), 3)
        cv2.imwrite(show, cv2.resize(v, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [1, 82])
    print(name, len(R), 'bars, widths', sorted({round(s_['w']) for s_ in R}), 'size mm', round(W * k), round(H * k)); return R

def cutout(name, photo, m, k, W, H, soft, im, show):
    """The dark shape as sheets cut along their outlines (with holes)."""
    m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), soft or 2.5) > .5).astype(np.uint8); cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); P = []; big = max(cv2.contourArea(c) for c in cs)
    f = lambda c: [[round((float(x) - W / 2) * k, 1), round((H / 2 - float(y)) * k, 1)] for x, y in cv2.approxPolyDP(c, .35 / k if k > .35 else 1.0, True)[:, 0]]
    for i, c in enumerate(cs):
        if hi[0][i][3] >= 0 or cv2.contourArea(c) < big * .0012: continue
        h = []; j = hi[0][i][2]
        while j >= 0:
            if cv2.contourArea(cs[j]) > big * .0004: h.append(f(cs[j]))
            j = hi[0][j][0]
        P.append({'out': f(c), 'holes': h})
    json.dump({'photo': photo, 'size': [round(W * k), round(H * k)], 'polys': P}, open(f'{HERE}/traces/{name}.json', 'w'), separators=(',', ':'))
    if show: v = cv2.addWeighted(im, .5, np.full_like(im, 255), .5, 0); cv2.drawContours(v, cs, -1, (0, 0, 255), 3); cv2.imwrite(show, cv2.resize(v, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA), [1, 82])
    print(name, len(P), 'sheets', sum(len(p['out']) + sum(map(len, p['holes'])) for p in P), 'points, size mm', round(W * k), round(H * k)); return P
