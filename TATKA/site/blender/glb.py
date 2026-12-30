"""The last step for every model: works out how much light reaches each point (joints, creases, the underside of a seat) and writes the file.

  bake(parts, ...)   -> the same parts with an occlusion value per point; long bars get extra points where the shade changes
  contact(...)       -> the soft shadow the piece leaves on the floor or wall it touches (material `contact`, black with its own transparency)
  write(path, parts) -> .glb: 16-bit positions, 8-bit normals, packed with EXT_meshopt_compression (about a quarter of the size; phones and
                        computers get the same file; the reader is three's meshopt_decoder, see js/builder/view3d.js)
Parts are those of forge.Kit: {material: [(points mm, normals, triangles, colours or None), ...]}, site axes (x along, y up, z to the viewer).
"""
import ctypes, json, math, os, struct, numpy as np
A = lambda *v: np.array(v, float)
CLEAR = {'glass', 'mesh', 'edge', 'glow'}                              # light goes through these
SOFT = {'mattress', 'linen', 'pillow', 'slats', 'upholstery'}          # shown on request, like everything that begins with x-
base = lambda m: m[2:] if m[:2] in ('x-', 'p-') else m
loose = lambda m: m[:2] == 'x-' or m in SOFT

# ---- rays --------------------------------------------------------------------------------------------------------------------------
def hemi(n):
    """n directions around +z, more of them near the axis (as much as each one lights a surface)."""
    i = np.arange(n) + .5; r = np.sqrt(i / n); a = i * 2.399963; return np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(np.maximum(0, 1 - i / n))]
def frames(N): s = np.where(N[:, 2] < 0, -1., 1.); a = -1 / (s + N[:, 2]); b = N[:, 0] * N[:, 1] * a; return np.stack([np.c_[1 + s * N[:, 0] ** 2 * a, s * b, -s * N[:, 0]], np.c_[b, s + N[:, 1] ** 2 * a, -N[:, 1]], N], 1)

_emb = None
def embree():
    """The ray caster that comes with Blender (blender.shared/embree4.dll), 16 rays per call."""
    global _emb
    if _emb is None:
        import bpy; e = ctypes.CDLL(os.path.join(os.path.dirname(bpy.app.binary_path), 'blender.shared', 'embree4.dll')); p, u, z = ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t
        for n, a, r in (('rtcNewDevice', [ctypes.c_char_p], p), ('rtcNewScene', [p], p), ('rtcNewGeometry', [p, ctypes.c_int], p), ('rtcSetSharedGeometryBuffer', [p, ctypes.c_int, u, ctypes.c_int, p, z, z, z], None), ('rtcCommitGeometry', [p], None), ('rtcAttachGeometry', [p, p], u), ('rtcReleaseGeometry', [p], None), ('rtcCommitScene', [p], None), ('rtcReleaseScene', [p], None), ('rtcIntersect16', [p, p, p, p], None), ('rtcGetDeviceError', [p], ctypes.c_int)): f = getattr(e, n); f.argtypes = a; f.restype = r
        e.dev = e.rtcNewDevice(b'threads=1'); _emb = e
    return _emb

class Shade:
    """Occlusion 0 (open) .. 1 (closed) at points on a surface; -1 = the point lies inside another part."""
    def __init__(s, parts, planes=(), rays=24):
        V, T, n = [], [], 0
        for v, t in parts: V.append(v); T.append(t + n); n += len(v)
        s.solid = sum(len(t) for t in T)
        for lo, hi in planes: V.append(A(lo, [hi[0], lo[1], lo[2]] if lo[1] == hi[1] or lo[2] == hi[2] else [lo[0], lo[1], hi[2]], hi, [lo[0], hi[1], hi[2]] if lo[1] == hi[1] else [lo[0], hi[1], lo[2]])); T.append(np.array([[0, 1, 2], [0, 2, 3]]) + n); n += 4
        s.V = np.ascontiguousarray(np.r_[np.concatenate(V), [[0, 0, 0]]], '<f4'); s.T = np.ascontiguousarray(np.concatenate(T), '<u4')      # Embree reads one point past the end
        e = embree(); s.scene = e.rtcNewScene(e.dev); g = e.rtcNewGeometry(e.dev, 0); e.rtcSetSharedGeometryBuffer(g, 0, 0, 0x5003, ptr(s.T), 0, 12, len(s.T)); e.rtcSetSharedGeometryBuffer(g, 1, 0, 0x9003, ptr(s.V), 0, 12, len(s.V) - 1); e.rtcCommitGeometry(g); e.rtcAttachGeometry(s.scene, g); e.rtcReleaseGeometry(g); e.rtcCommitScene(s.scene)
        assert e.rtcGetDeviceError(e.dev) == 0, 'Embree'; s.H = hemi(rays); s.cast = 0
        raw = np.zeros(4096 * 32 // 16 * 24 * 16 * 4 + 64, 'u1'); s.buf = raw[(-raw.ctypes.data) % 64:]; s.ok = np.full(16, -1, '<i4')
    def __del__(s):
        if _emb and getattr(s, 'scene', None): _emb.rtcReleaseScene(s.scene)
    def at(s, P, N, D, H=None):
        H = s.H if H is None else H; K = len(H); out = np.empty(len(P)); f = embree().rtcIntersect16; s.cast += len(P) * K; step = 4096 * 32 // K // 16 * 16; ok = ptr(s.ok)
        for c in range(0, len(P), step):
            p, n = P[c:c + step], N[c:c + step]; W = np.einsum('kj,ijx->ikx', H, frames(n)).reshape(-1, 3); O = np.repeat(p + n * .25, K, 0); m = len(W); k = -(-m // 16); R = s.buf[:k * 1536].view('<f4').reshape(k, 24, 16); U = R.view('<u4')
            put = lambda row, v: _fill(R, row, v, k, m)
            for a in range(3): put(a, O[:, a]); put(4 + a, W[:, a])
            R[:, 3] = 0; R[:, 7] = 0; put(8, np.full(m, D)); U[:, 9] = 0xffffffff; U[:, 10:12] = 0; U[:, 12:] = 0xffffffff; q = R.ctypes.data; sc = s.scene
            for i in range(k): f(ok, sc, q + i * 1536, None)
            t = R[:, 8].reshape(-1)[:m]; hit = U[:, 18].reshape(-1)[:m] != 0xffffffff; prim = U[:, 17].reshape(-1)[:m]
            Ng = np.stack([R[:, 12 + a].reshape(-1)[:m] for a in range(3)], 1); s_ = np.einsum('ij,ij->i', Ng, W); L = np.linalg.norm(Ng, axis=1); back = hit & (prim < s.solid) & (s_ > .02 * L); sh = np.where(hit & ~back, 1 - t / D, 0).reshape(-1, K).sum(1) / K; out[c:c + step] = np.where(back.reshape(-1, K).sum(1) * 2.2 > K, -1, sh)
        return out
def _fill(R, row, v, k, m): x = np.zeros(k * 16, '<f4'); x[:m] = v; x[m:] = -1 if row == 8 else 0; R[:, row] = x.reshape(k, 16)

def refine(V, N, T, C, L):
    """Cuts every edge longer than L in half until none is left (no gaps: the cut depends on the edge alone)."""
    for _ in range(9):
        e = np.stack([T, np.roll(T, -1, 1)], -1); far = np.linalg.norm(V[e[..., 0]] - V[e[..., 1]], axis=2) > L
        if not far.any(): break
        q = np.sort(e[far], 1); u, inv = np.unique(q, axis=0, return_inverse=True); mid = np.full(far.shape, -1); mid[far] = len(V) + inv.ravel(); a, b = u.T; n = N[a] + N[b]
        V = np.r_[V, (V[a] + V[b]) / 2]; N = np.r_[N, n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9)]; C = None if C is None else np.r_[C, (C[a] + C[b]) / 2]; out = [T[~far.any(1)]]
        for cnt in (1, 2, 3):
            f = np.where(far.sum(1) == cnt)[0]; t, m = T[f], mid[f]
            r = np.zeros(len(f), int) if cnt == 3 else np.argmax(m >= 0, 1) if cnt == 1 else (np.argmax(m < 0, 1) + 1) % 3; ix = (r[:, None] + np.arange(3)) % 3; a, b, d = np.take_along_axis(t, ix, 1).T; x, y, z = np.take_along_axis(m, ix, 1).T
            out += [np.c_[a, x, d], np.c_[x, b, d]] if cnt == 1 else [np.c_[a, x, d], np.c_[x, y, d], np.c_[x, b, y]] if cnt == 2 else [np.c_[a, x, z], np.c_[x, b, y], np.c_[z, y, d], np.c_[x, y, z]]
        T = np.concatenate(out)
    return V, N, T, C

# ---- more points where the shade changes ---------------------------------------------------------------------------------------------
def bake(parts, planes=(), size=None, tol=.07, grow=1.9, rays=28, log=None):
    """parts -> {material: (V, N, T, C, occlusion)}. planes: [(corner, opposite corner), ...] of the floor and the wall behind."""
    M = {}
    for m, ps in parts.items():
        off = np.r_[0, np.cumsum([len(p[0]) for p in ps])]; M[m] = [np.concatenate([p[0] for p in ps]), np.concatenate([p[1] for p in ps]), np.concatenate([p[2] + o for p, o in zip(ps, off)]), None if ps[0][3] is None else np.concatenate([p[3] for p in ps])]
    hard = [(v[0], v[2]) for m, v in M.items() if base(m) not in CLEAR and not loose(m)]; every = [(v[0], v[2]) for m, v in M.items() if base(m) not in CLEAR]
    P = np.concatenate([v[0] for m, v in M.items() if not loose(m)]); size = size or float(np.ptp(P, axis=0).max()); D = float(np.clip(size * .075, 22, 170)); sh = Shade(hard, planes, rays); sx = Shade(every, planes, rays) if len(every) > len(hard) else sh; out = {}
    total = sum(len(v[2]) for v in M.values()); start = total
    for m, (V, N, T, C) in sorted(M.items(), key=lambda q: -len(q[1][2])):
        s = sx if loose(m) else sh; N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
        if base(m) == 'glow': out[m] = (V, N, T, C, np.zeros(len(V))); continue
        ao = s.at(V, N, D); ao, extra = split(s, V, N, T, C, ao, D, tol, max(0, start * grow - total)) if base(m) not in ('glass', 'mesh', 'mirror') else (ao, None)
        if extra: V, N, T, C = extra; total += len(T) - len(M[m][2])
        out[m] = (V, N, T, C, np.clip(ao, 0, 1))
    if log is not None: log.update(rays=sh.cast + (sx.cast if sx is not sh else 0), before=start, after=total)
    return out

def split(s, V, N, T, C, ao, D, tol, room, levels=9, short=14.):
    """Cuts an edge at the place where a straight blend of its two ends is most wrong, until it is right everywhere (or `room` triangles are used)."""
    n0 = len(T); src = np.arange(n0); done = set(); fresh = np.ones(len(T), bool); full = {}      # full: points inside other parts take the shade found next to them
    gid = lambda V: np.unique(np.round(V * 25).astype('i8'), axis=0, return_inverse=True)[1].ravel()
    for lv in range(levels):
        E = np.concatenate([T[fresh][:, [0, 1]], T[fresh][:, [1, 2]], T[fresh][:, [2, 0]]]); E = np.unique(np.sort(E, 1), axis=0); L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); E = E[L > short]; L = L[L > short]
        if done: k = np.array([(a, b) not in done for a, b in E.tolist()], bool); E, L = E[k], L[k]
        if not len(E): break
        done.update(map(tuple, E.tolist())); m = np.clip(np.ceil(L / max(11, D * .16)), 2, 40).astype(int) - 1; ei = np.repeat(np.arange(len(E)), m); t = (np.arange(len(ei)) - np.repeat(np.r_[0, np.cumsum(m)[:-1]], m) + 1) / (np.repeat(m, m) + 1)
        a, b = E[ei, 0], E[ei, 1]; n = N[a] * (1 - t)[:, None] + N[b] * t[:, None]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; y = s.at(V[a] * (1 - t)[:, None] + V[b] * t[:, None], n, D)
        best = {}; st = np.r_[0, np.cumsum(m)]; g = gid(V); aoE = ao[E]
        # edges with nothing to see are passed over at once
        lo = np.minimum.reduceat(y, st[:-1]); hi = np.maximum.reduceat(y, st[:-1]); need = np.maximum(hi, aoE.max(1)) - np.minimum(lo, aoE.min(1)) > tol
        for i in np.where(need)[0]:
            x = np.r_[0, t[st[i]:st[i + 1]], 1]; f = np.r_[aoE[i, 0], y[st[i]:st[i + 1]], aoE[i, 1]]; ok = f >= 0
            if not ok.any(): continue
            f = np.interp(x, x[ok], f[ok]); p, q = E[i]
            for v, e in ((p, 0), (q, -1)):
                if ao[v] < 0: full.setdefault(v, []).append(f[e])
            err = np.abs(f - (f[0] + (f[-1] - f[0]) * x)); j = int(err.argmax())
            if err[j] < tol: continue
            key = (g[p], g[q]) if g[p] < g[q] else (g[q], g[p]); tt = float(np.clip(round(x[j] * 16) / 16, .0625, .9375)) if L[i] < 220 else x[j]; tt = tt if g[p] < g[q] else 1 - tt      # neighbouring edges are cut at the same height
            if key not in best or best[key][0] < err[j]: best[key] = (err[j], tt)
        if not best or len(T) - n0 > room: break
        # the same cut on every copy of an edge, so that no gaps open between neighbouring faces
        k1 = np.array(list(best.keys())); G = int(g.max()) + 1; kk = k1[:, 0] * G + k1[:, 1]; od = np.argsort(kk); kk = kk[od]; kt = np.array([v[1] for v in best.values()])[od]
        e3 = np.stack([T, np.roll(T, -1, 1)], -1); ge = g[e3]; key = np.minimum(ge[..., 0], ge[..., 1]) * G + np.maximum(ge[..., 0], ge[..., 1]); at = np.clip(np.searchsorted(kk, key), 0, len(kk) - 1); hit = kk[at] == key
        if not hit.any(): break
        q = np.sort(e3[hit], 1); swap = g[q[:, 0]] > g[q[:, 1]]; uq, ix, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); tt = np.where(swap, 1 - kt[at[hit]], kt[at[hit]])[ix][:, None]; p, r = uq[:, 0], uq[:, 1]; new = len(V) + np.arange(len(uq))
        Vn = V[p] * (1 - tt) + V[r] * tt; Nn = N[p] * (1 - tt) + N[r] * tt; Nn /= np.linalg.norm(Nn, axis=1)[:, None] + 1e-9; an = s.at(Vn, Nn, D); V = np.r_[V, Vn]; N = np.r_[N, Nn]; ao = np.r_[ao, an]; C = None if C is None else np.r_[C, C[p] * (1 - tt) + C[r] * tt]
        mid = np.full(hit.shape, -1); mid[hit] = new[inv]; c = hit.sum(1); out = [T[c == 0]]; keep = len(out[0]); so = [src[c == 0]]
        for cnt in (1, 2, 3):
            f = np.where(c == cnt)[0]
            if not len(f): continue
            t3, m3 = T[f], mid[f]; so += [src[f]] * (cnt + 1); r_ = np.zeros(len(f), int) if cnt == 3 else np.argmax(m3 >= 0, 1) if cnt == 1 else (np.argmax(m3 < 0, 1) + 1) % 3; idx = (r_[:, None] + np.arange(3)) % 3; t3 = np.take_along_axis(t3, idx, 1); m3 = np.take_along_axis(m3, idx, 1); a, b, d = t3.T; x, y_, z = m3.T
            if cnt == 1: out += [np.c_[a, x, d], np.c_[x, b, d]]
            elif cnt == 3: out += [np.c_[a, x, z], np.c_[x, b, y_], np.c_[z, y_, d], np.c_[x, y_, z]]
            else: w = np.linalg.norm(V[a] - V[y_], axis=1) < np.linalg.norm(V[x] - V[d], axis=1); out += [np.c_[x, b, y_], np.where(w[:, None], np.c_[a, x, y_], np.c_[a, x, d]), np.where(w[:, None], np.c_[a, y_, d], np.c_[x, y_, d])]
        T = np.concatenate(out); src = np.concatenate(so); fresh = np.arange(len(T)) >= keep
    for v, f in full.items():
        if ao[v] < 0: ao[v] = float(np.mean(f))
    # what is still unknown lies inside: as dark as the darkest point it is joined to
    for _ in range(6):
        bad = ao < 0
        if not bad.any(): break
        e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]], T[:, [1, 0]], T[:, [2, 1]], T[:, [0, 2]]]); e = e[bad[e[:, 0]] & ~bad[e[:, 1]]]
        if not len(e): break
        w = np.full(len(ao), -1.); np.maximum.at(w, e[:, 0], ao[e[:, 1]]); ao = np.where(bad, w, ao)
    return np.where(ao < 0, .6, ao), (V, N, T[np.argsort(src, kind='stable')], C)

def blur(o):
    for _ in range(2):
        for ax in (0, 1): p = np.pad(o, [(1, 1) if ax == i else (0, 0) for i in (0, 1)], 'edge'); o = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4 if ax == 0 else (p[:, :-2] + 2 * p[:, 1:-1] + p[:, 2:]) / 4
    return o.ravel()
def contact(parts, planes, size=None, strength=.7, cells=6500):
    """The shadow close to the floor / wall: a thin sheet of squares, each point as dark as the piece above it makes it.
    On a wall it reaches less far: thin bars a few cm in front of it would only make the wall look dirty."""
    hard = [(v[0], v[2]) for m, v in parts.items() if base(m) not in CLEAR and not loose(m)]; P = np.concatenate([v for v, _ in hard]); lo, hi = P.min(0), P.max(0); size = size or float((hi - lo).max()); s = Shade(hard); H = hemi(64); out = []
    for a, b in planes:
        ax = int(np.argmin(np.abs(np.subtract(b, a)))); u, v = [i for i in range(3) if i != ax]; w = a[ax]; D = float(np.clip(size * .16, 45, 320) if ax == 1 else np.clip(size * .05, 25, 90)); near = P[np.abs(P[:, ax] - w) < D * .8]
        if len(near) < 3: continue
        l, h = np.maximum(near.min(0) - D * .55, a), np.minimum(near.max(0) + D * .55, b); su, sv = h[u] - l[u], h[v] - l[v]; c = max(5., math.sqrt(su * sv / cells)); nu, nv = max(2, math.ceil(su / c)), max(2, math.ceil(sv / c)); U, W = np.meshgrid(np.linspace(l[u], h[u], nu + 1), np.linspace(l[v], h[v], nv + 1), indexing='ij'); Q = np.empty((U.size, 3)); Q[:, u] = U.ravel(); Q[:, v] = W.ravel(); Q[:, ax] = w
        n = np.zeros(3); n[ax] = 1.; o = s.at(Q, np.broadcast_to(n, Q.shape), D, H); o = np.where(o < 0, .9, o); o = blur(o.reshape(U.shape)); e = np.minimum(np.minimum(U - l[u], h[u] - U), np.minimum(W - l[v], h[v] - W)).ravel() / (D * .3); o = np.clip(o * 1.25, 0, 1) * np.clip(e, 0, 1); Q[:, ax] += .8
        i = (np.arange(nu)[:, None] * (nv + 1) + np.arange(nv)[None]).ravel(); F = np.stack([i, i + nv + 1, i + nv + 2, i + 1], 1); F = F[o[F].max(1) > .02]; F = F if np.cross(np.eye(3)[u], np.eye(3)[v])[ax] > 0 else F[:, ::-1]
        if len(F): out.append((Q, np.broadcast_to(n, Q.shape), F[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3), np.c_[np.zeros((len(Q), 3)), o * strength * (1 if ax == 1 else .8)]))
    if not out: return None
    off = np.r_[0, np.cumsum([len(q[0]) for q in out])]; return np.concatenate([q[0] for q in out]), np.concatenate([q[1] for q in out]), np.concatenate([q[2] + k for q, k in zip(out, off)]), np.concatenate([q[3] for q in out]), None

# ---- the file ------------------------------------------------------------------------------------------------------------------------
_lib = None
def lib():
    """The packer that comes with Blender (blender.shared/bf_intern_meshopt_bridge.dll)."""
    global _lib
    if _lib is None:
        import bpy; _lib = ctypes.CDLL(os.path.join(os.path.dirname(bpy.app.binary_path), 'blender.shared', 'bf_intern_meshopt_bridge.dll')); z, p = ctypes.c_size_t, ctypes.c_void_p
        for n, a, r in (('encodeIndexBufferBound', [z, z], z), ('encodeIndexBuffer', [p, z, p, z], z), ('encodeVertexBufferBound', [z, z], z), ('encodeVertexBuffer', [p, z, p, z, z], z), ('encodeFilterOct', [p, z, z, ctypes.c_int, p], None), ('encodeIndexVersion', [ctypes.c_int], None), ('encodeVertexVersion', [ctypes.c_int], None)): f = getattr(_lib, n); f.argtypes = a; f.restype = r
        _lib.encodeIndexVersion(1); _lib.encodeVertexVersion(0)
    return _lib
ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def pack_points(a): a = np.ascontiguousarray(a); n, st = len(a), a.strides[0]; b = np.empty(lib().encodeVertexBufferBound(n, st), 'u1'); return b[:lib().encodeVertexBuffer(ptr(b), len(b), ptr(a), n, st)].tobytes()
def pack_faces(i, n): i = np.ascontiguousarray(i, 'u4'); b = np.empty(lib().encodeIndexBufferBound(len(i), n), 'u1'); return b[:lib().encodeIndexBuffer(ptr(b), len(b), ptr(i), len(i))].tobytes()
def pack_normals(N, bits=8): f = np.ascontiguousarray(np.c_[N, np.zeros(len(N))], 'f4'); o = np.empty((len(N), 4), 'i1' if bits <= 8 else 'i2'); lib().encodeFilterOct(ptr(o), len(N), o.strides[0], bits, ptr(f)); return pack_points(o), o.strides[0]

def write(path, parts, mats, limit=65000, grain=.015):
    """parts: {material: (V mm, N, T, C (n×3 or n×4) or None, occlusion or None)}; mats: {name: ((r, g, b), metallic, roughness)}. Returns (KB, triangles)."""
    buf = bytearray(); views, accs, nodes, meshes, names = [], [], [], [], []; raw = 0; tri = 0
    def view(data, count, stride, mode, target, filt=None):
        nonlocal raw
        while len(buf) % 4: buf.append(0)
        raw = (raw + 3) // 4 * 4; views.append({'buffer': 1, 'byteOffset': raw, 'byteLength': count * stride, **({'byteStride': stride} if mode == 'ATTRIBUTES' else {}), 'target': target, 'extensions': {'EXT_meshopt_compression': {'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(data), 'byteStride': stride, 'count': count, 'mode': mode, **({'filter': filt} if filt else {})}}}); raw += count * stride; buf.extend(data); return len(views) - 1
    def acc(v, ct, n, ty, norm=True, **k): accs.append({'bufferView': v, 'componentType': ct, **({'normalized': True} if norm else {}), 'count': n, 'type': ty, **k}); return len(accs) - 1
    for m, (V, N, T, C, occ) in parts.items():
        if m not in names: names.append(m)
        lots = [T]      # a mesh of more than 65 000 points is cut into several with small indices
        if len(V) > limit: lots = pieces(T, len(V), limit)
        for T_ in lots:
            u, I = np.unique(T_.ravel(), return_inverse=True); I = I.ravel(); P = V[u] / 1000; lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; s = max(float((hi - lo).max() / 2), grain / 1000 * 32767); q = np.round((P - c) / s * 32767).astype('i2'); n8 = np.round(N[u] * 127).astype('i2'); cols = [q, n8]
            c8 = None if C is None else np.round(np.clip(C[u] if C.shape[1] == 4 else np.c_[C[u], np.ones(len(u))], 0, 1) * 255).astype('i2'); o8 = None if occ is None else np.round(np.clip(occ[u], 0, 1) * 255).astype('i2')[:, None]; cols += [x for x in (c8, o8) if x is not None]
            _, ix, inv = np.unique(np.concatenate(cols, 1), axis=0, return_index=True, return_inverse=True); F = inv.ravel()[I].reshape(-1, 3); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
            if not len(F): continue
            w, first = np.unique(F.ravel(), return_index=True); od = w[np.argsort(first)]; rk = np.empty(len(ix), int); rk[od] = np.arange(len(od)); F = rk[F]; ix = ix[od]; n = len(ix); tri += len(F)      # points in the order they are used
            at = {'POSITION': acc(view(pack_points(np.c_[q[ix], np.zeros(n, 'i2')].astype('<i2')), n, 8, 'ATTRIBUTES', 34962), 5122, n, 'VEC3', min=q[ix].min(0).tolist(), max=q[ix].max(0).tolist())}
            if m != 'contact': d, st = pack_normals(N[u][ix]); at['NORMAL'] = acc(view(d, n, st, 'ATTRIBUTES', 34962, 'OCTAHEDRAL'), 5120, n, 'VEC3')
            if c8 is not None: at['COLOR_0'] = acc(view(pack_points(c8[ix].astype('u1')), n, 4, 'ATTRIBUTES', 34962), 5121, n, 'VEC4')
            if o8 is not None: at['_OCC'] = acc(view(pack_points(np.c_[o8[ix], np.zeros((n, 3), 'i2')].astype('u1')), n, 4, 'ATTRIBUTES', 34962), 5121, n, 'SCALAR')
            small = n < 65536; iv = acc(view(pack_faces(F.ravel(), n), F.size, 2 if small else 4, 'TRIANGLES', 34963), 5123 if small else 5125, F.size, 'SCALAR', norm=False)
            meshes.append({'name': m, 'primitives': [{'attributes': at, 'indices': iv, 'material': names.index(m)}]}); nodes.append({'name': m, 'mesh': len(meshes) - 1, 'translation': c.astype(float).tolist(), 'scale': [s] * 3})
    while len(buf) % 4: buf.append(0)
    ext = ['KHR_mesh_quantization', 'EXT_meshopt_compression']; G = {'asset': {'version': '2.0', 'generator': 'Blender + glb.py'}, 'extensionsUsed': ext, 'extensionsRequired': ext, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes, 'materials': [{'name': m, 'pbrMetallicRoughness': {'baseColorFactor': [*mats[m][0], 1], 'metallicFactor': mats[m][1], 'roughnessFactor': mats[m][2]}} for m in names], 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}, {'byteLength': (raw + 3) // 4 * 4, 'extensions': {'EXT_meshopt_compression': {'fallback': True}}}]}
    j = json.dumps(G, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)
    return os.path.getsize(path) // 1024, tri

def planes(env, P, ground=True):
    """The floor and the walls of the scene that are near enough to the points P to matter: [(corner, opposite corner), ...]."""
    lo, hi = P.min(0), P.max(0); m = float((hi - lo).max()); out = []
    if ground and lo[1] < max(40, m * .1): out.append(([lo[0] - m, 0., lo[2] - m], [hi[0] + m, 0., hi[2] + m]))
    for e in env:
        if e['type'] != 'roomwall': continue
        a, b = A(*e['min']), A(*e['max']); ax = 2 if b[0] - a[0] > b[2] - a[2] else 0; a[ax] = b[ax]; out.append((a.tolist(), b.tolist()))
    return out

def finish(path, parts, env, mats, ground=True, shade=True):
    """Everything from the forged parts to the file."""
    hard = [q[0] for m, ps in parts.items() if not loose(m) for q in ps]; pl = planes(env, np.concatenate(hard), ground); info = {}
    if shade:
        done = bake(parts, pl, log=info); c = contact(done, pl)
        if c: done['contact'] = c
    else: done = {m: (np.concatenate([p[0] for p in ps]), np.concatenate([p[1] for p in ps]), np.concatenate([p[2] + o for p, o in zip(ps, np.r_[0, np.cumsum([len(p[0]) for p in ps])])]), None if ps[0][3] is None else np.concatenate([p[3] for p in ps]), None) for m, ps in parts.items()}
    return (*write(path, done, {**mats, 'contact': ((0, 0, 0), 0, 1)}), info)

def pieces(T, n, limit):
    """Cuts a list of triangles into runs that each use at most `limit` points."""
    out = []; a = 0
    while a < len(T):
        b = min(len(T), a + limit // 3 if a + limit // 3 < len(T) else len(T)); step = limit // 6
        while b < len(T) and len(np.unique(T[a:b + step])) <= limit: b += step
        out.append(T[a:b]); a = b
    return out
