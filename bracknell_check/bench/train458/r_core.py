"""Shapes for the insides and outsides of the vehicles, their baked light and quick look-pictures. numpy and the small C helper rt.so only (no Blender).
Geo: triangle soup with a UV (metres, or 0..1 on a picture sheet), a material name and a group per triangle.  finish(): arrays with corner normals.
Frame of the vehicles: x forward, y to the left, z up, metres."""
import numpy as np, math, ctypes, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = ctypes.CDLL(os.path.join(HERE, 'rt.so'))
_F = np.ctypeslib.ndpointer(np.float32, flags='C_CONTIGUOUS'); _I = np.ctypeslib.ndpointer(np.int32, flags='C_CONTIGUOUS'); _B = np.ctypeslib.ndpointer(np.uint8, flags='C_CONTIGUOUS'); c = ctypes
LIB.rt_new.restype = c.c_void_p; LIB.rt_new.argtypes = [c.c_int, _F]; LIB.rt_free.argtypes = [c.c_void_p]; LIB.rt_trace.argtypes = [c.c_void_p, c.c_int, _F, _F, c.c_float, _I, _F, _F, _F]; LIB.rt_shadow.argtypes = [c.c_void_p, c.c_int, _F, _F, c.c_float, _B]
LIB.rt_bake.argtypes = [c.c_void_p, c.c_int, _F, _F, _F, _B, c.c_int, _F, _F, c.c_int, c.c_int, c.c_uint32, _F]; LIB.rt_normals.argtypes = [c.c_int, c.c_int, _F, _I, c.c_float, _F]
f32 = lambda a: np.ascontiguousarray(a, np.float32)


def lin(*q):
    """sRGB 0..255 -> linear light"""
    q = np.array(q, float) / 255; return tuple(float(v) for v in np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4))
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)


# ------------------------------------------------------------------ small geometry
def arc_path(P, r, n=5):
    """a line of points with its corners rounded by the radius r (one number or one per inner point)"""
    P = [np.array(p, float) for p in P]; out = [P[0]]; R = np.broadcast_to(r, (max(len(P) - 2, 0),))
    for i in range(1, len(P) - 1):
        a, b, q = P[i - 1], P[i + 1], P[i]; u = (a - q) / np.linalg.norm(a - q); v = (b - q) / np.linalg.norm(b - q); cs = float(np.clip(u @ v, -1, 1)); th = math.acos(cs); t = min(R[i - 1] / math.tan(th / 2), .49 * np.linalg.norm(a - q), .49 * np.linalg.norm(b - q)); rr = t * math.tan(th / 2)
        if rr < 1e-5 or th > 3.1: out.append(q); continue
        m = q + (u + v) / np.linalg.norm(u + v) * (rr / math.sin(th / 2)); s, e = q + u * t - m, q + v * t - m; ph = math.pi - th
        for k in range(n + 1): w = k / n; out.append(m + (math.sin((1 - w) * ph) * s + math.sin(w * ph) * e) / math.sin(ph))
    out.append(P[-1]); return np.array(out)
def rrect(x0, x1, y0, y1, r, n=6, per=.0):
    """outline of a rectangle with round corners, counter-clockwise, starting at the lower right corner's foot; per: longest straight piece"""
    r = np.broadcast_to(r, (4,)); C = [(x1, y0, -90, r[0]), (x1, y1, 0, r[1]), (x0, y1, 90, r[2]), (x0, y0, 180, r[3])]; P = []
    for (x, y, a, q), (sx, sy) in zip(C, ((-1, 1), (-1, -1), (1, -1), (1, 1))):
        m = (x + sx * q, y + sy * q); P += [(m[0] + q * math.cos(math.radians(a + 90 * k / n)), m[1] + q * math.sin(math.radians(a + 90 * k / n))) for k in range(n + 1)] if q > 1e-6 else [(x, y)]
    if per:
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            k = max(1, int(math.ceil(math.dist(a, b) / per - 1e-6))); Q += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
        P = Q
    return np.array(P)
def rrect_n(x0, x1, y0, y1, r, n=6, k=(4, 6)):
    """like rrect, but always the same number of points: every upright side in k[1], every level side in k[0] pieces"""
    P = rrect(x0, x1, y0, y1, r, n); m = n + 1; Q = []
    for i in range(4):
        Q += [tuple(p) for p in P[i * m:(i + 1) * m]]; a, b = P[(i + 1) * m - 1], P[((i + 1) % 4) * m]; q = k[1] if i in (0, 2) else k[0]; Q += [tuple(a + (b - a) * j / q) for j in range(1, q)]
    return np.array(Q)
def ears(P):
    """triangles of a simple outline (ear cutting); indices, same turning sense as the outline"""
    P = np.asarray(P, float); n = len(P); I = list(range(n)); area = .5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])); s = 1 if area > 0 else -1; T = []; cr = lambda a, b, q: (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]); guard = 0
    while len(I) > 3 and guard < 20000:
        best = None
        for k in range(len(I)):
            guard += 1; a, b, q = P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]]; w = s * cr(a, b, q)
            if w <= 1e-14: continue
            O = P[[i for i in I if i not in (I[k - 1], I[k], I[(k + 1) % len(I)])]]
            if len(O) and ((s * cr_(a, b, O) > 1e-12) & (s * cr_(b, q, O) > 1e-12) & (s * cr_(q, a, O) > 1e-12)).any(): continue
            l = max(math.dist(a, b), math.dist(b, q), math.dist(q, a)); g = w / (l * l)
            if best is None or g > best[0]: best = (g, k)
        if best is None: I.pop(min(range(len(I)), key=lambda k: abs(cr(P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]])))); continue
        k = best[1]; T.append((I[k - 1], I[k], I[(k + 1) % len(I)])); I.pop(k)
    if len(I) == 3: T.append(tuple(I))
    return np.array(T, int).reshape(-1, 3)
def cr_(a, b, O): return (b[0] - a[0]) * (O[:, 1] - a[1]) - (b[1] - a[1]) * (O[:, 0] - a[0])
def rot(axis, deg):
    a = math.radians(deg); C, S = math.cos(a), math.sin(a); return np.array({'x': [[1, 0, 0], [0, C, -S], [0, S, C]], 'y': [[C, 0, S], [0, 1, 0], [-S, 0, C]], 'z': [[C, -S, 0], [S, C, 0], [0, 0, 1]]}[axis], float)
def frame(o, ux, uy, uz=None):
    """4 x 4 matrix: origin and the directions of the own x, y (and z)"""
    ux, uy = np.array(ux, float), np.array(uy, float); M = np.eye(4); M[:3, 0] = ux; M[:3, 1] = uy; M[:3, 2] = np.cross(ux, uy) if uz is None else uz; M[:3, 3] = o; return M


class Geo:
    def __init__(s): s.T, s.U, s.M, s.G = [], [], [], []; s.g = 0
    def soup(s, V, U, mat, grp=None):
        V = np.asarray(V, float).reshape(-1, 3, 3); U = np.asarray(U, float).reshape(-1, 3, 2)
        if len(V): s.T.append(V); s.U.append(U); s.M += [mat] * len(V); s.G.append(np.full(len(V), s.g if grp is None else grp, int))
        return s
    def new(s): s.g += 1; return s.g
    def grid(s, P, mat, out=None, uv=None, cu=False, cv=False, diag=0):
        """P[i, j]: a net of points.  out: direction (or a point 'from' = ('from', point)) the face looks to.  uv: None = metres along the net, or an array like P with 2 numbers"""
        P = np.asarray(P, float)
        if cu: P = np.concatenate([P, P[:1]], 0)
        if cv: P = np.concatenate([P, P[:, :1]], 1)
        nu, nv = P.shape[:2]
        if uv is None: a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]; uv = np.stack(np.meshgrid(a, b, indexing='ij'), -1)
        uv = np.asarray(uv, float); i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; A = np.stack([P[a] for a in q], 1); B = np.stack([uv[a] for a in q], 1)
        k = np.linalg.norm(A[:, 0] - A[:, 2], axis=1) > np.linalg.norm(A[:, 1] - A[:, 3], axis=1) + 1e-9; T = np.where(k[:, None, None, None], A[:, [[0, 1, 3], [1, 2, 3]]], A[:, [[0, 1, 2], [0, 2, 3]]]).reshape(-1, 3, 3); W = np.where(k[:, None, None, None], B[:, [[0, 1, 3], [1, 2, 3]]], B[:, [[0, 1, 2], [0, 2, 3]]]).reshape(-1, 3, 2)
        return s._put(T, W, mat, out)
    def _put(s, T, W, mat, out):
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); k = a > 1e-12; T, W, n = T[k], W[k], n[k]
        if out is not None and len(T):
            d = float((n * (T.mean(1) - np.array(out[1], float)) if isinstance(out[0], str) else n @ np.array(out, float)).sum()) if not isinstance(out[0], str) else float(((T.mean(1) - np.array(out[1], float)) * n).sum())
            if d < 0: T, W = T[:, ::-1], W[:, ::-1]
        return s.soup(T, W, mat)
    def quad(s, a, b, q, d, mat, out=None, n=(1, 1), uv=None):
        """a, b, q, d round the edge; n: pieces along a-b and b-q; uv: (u0, v0, u1, v1) for a..q"""
        a, b, q, d = (np.array(v, float) for v in (a, b, q, d)); u = np.linspace(0, 1, n[0] + 1)[:, None, None]; v = np.linspace(0, 1, n[1] + 1)[None, :, None]; P = (1 - u) * (1 - v) * a + u * (1 - v) * b + u * v * q + (1 - u) * v * d
        U = None if uv is None else np.concatenate([np.broadcast_to(uv[0] + (uv[2] - uv[0]) * u, P.shape[:2] + (1,)), np.broadcast_to(uv[1] + (uv[3] - uv[1]) * v, P.shape[:2] + (1,))], 2); return s.grid(P, mat, out, U)
    def sweep(s, prof, xs, mat, out=None, uv0=0.):
        """a section [(y, z), ...] drawn along x"""
        prof = np.asarray(prof, float); xs = np.asarray(xs, float); P = np.empty((len(xs), len(prof), 3)); P[..., 0] = xs[:, None]; P[..., 1:] = prof[None]; b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))] + uv0; return s.grid(P, mat, out, np.stack(np.meshgrid(xs, b, indexing='ij'), -1))
    def ring(s, A, B, mat, out=None, uv=None, steps=1, closed=True):
        """the strip between two outlines with the same number of points"""
        A, B = np.asarray(A, float), np.asarray(B, float); t = np.linspace(0, 1, steps + 1)[None, :, None]; P = A[:, None] * (1 - t) + B[:, None] * t
        if closed: P = np.concatenate([P, P[:1]], 0)
        U = uv(P) if callable(uv) else uv; return s.grid(P, mat, out, U)
    def face(s, P, mat, out=None, uv=None):
        """a flat simple outline, cut into triangles; uv(P) -> n x 2"""
        P = np.asarray(P, float); n = np.zeros(3)
        for a, b in zip(P, np.roll(P, -1, 0)): n += np.cross(a, b)
        n /= np.linalg.norm(n); a = np.array([1., 0, 0]) if abs(n[0]) < .9 else np.array([0, 1., 0]); u = a - n * (a @ n); u /= np.linalg.norm(u); v = np.cross(n, u); Q = np.c_[P @ u, P @ v]; T = ears(Q); W = Q if uv is None else np.asarray(uv(P) if callable(uv) else uv, float); return s._put(P[T], W[T], mat, out)
    def tube(s, P, r, mat, n=8, caps=True, flat=1., up=(0, 0, 1)):
        """a round bar along a line of points; flat < 1: pressed flat across `up`"""
        P = np.asarray(P, float); t = np.gradient(P, axis=0) if len(P) > 2 else np.repeat((P[1] - P[0])[None], 2, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); up = np.array(up, float); a = up - t[0] * (up @ t[0])
        if np.linalg.norm(a) < 1e-3: a = np.array([1., 0, 0]) - t[0] * t[0][0]
        if np.linalg.norm(a) < 1e-3: a = np.array([0, 1., 0]) - t[0] * t[0][1]
        a /= np.linalg.norm(a); R = np.broadcast_to(np.asarray(r, float), (len(P),)); an = np.linspace(0, 2 * math.pi, n + 1); Q = np.empty((len(P), n + 1, 3))
        for i in range(len(P)): a = a - t[i] * (a @ t[i]); a /= np.linalg.norm(a); b = np.cross(t[i], a); Q[i] = P[i] + R[i] * (np.cos(an)[:, None] * a * flat + np.sin(an)[:, None] * b)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; U = np.stack(np.meshgrid(L, an * float(R.mean()), indexing='ij'), -1); T = s.grid(Q[:, ::-1], mat, None, U[:, ::-1])
        if caps:
            for i, d in ((0, -1), (-1, 1)): s.face(Q[i][:-1], mat, out=d * t[i])
        return T
    def lathe(s, prof, M, mat, n=16, out=None):
        """prof [(radius, height), ...] turned round the own z axis of the matrix M"""
        p = np.asarray(prof, float); a = np.linspace(0, 2 * math.pi, n + 1); Q = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:2], n + 1, 1)], -1); o = M[:3, 3] + M[:3, :3] @ np.array([0, 0, p[:, 1].mean()]); return s.grid(Q @ M[:3, :3].T + M[:3, 3], mat, out if out is not None else ('from', o))
    def slab(s, O, z0, z1, M, mats, b=0., n=1, uv=None):
        """an outline (own x, y of the matrix M) as a plate from z0 to z1 with rounded edges of radius b at the top (z1) and, if b is a pair, at the bottom.  mats: name or (side, top, bottom); None = left out"""
        O = np.asarray(O, float); 
        if .5 * float(np.sum(O[:, 0] * np.roll(O[:, 1], -1) - np.roll(O[:, 0], -1) * O[:, 1])) < 0: O = O[::-1]
        ms, mt, mb = (mats,) * 3 if isinstance(mats, str) else mats; b1, b0 = (b if isinstance(b, (tuple, list)) else (b, 0.)); d = np.roll(O, -1, 0) - O; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12; nn = np.c_[d[:, 1], -d[:, 0]]; m = nn + np.roll(nn, 1, 0); m /= np.maximum((m * nn).sum(1, keepdims=True), .3)
        L = []; H = z1 - z0
        if b0: L += [(b0 * (1 - math.cos(a)) if False else b0 * (1 - math.sin(a)), z0 + b0 * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, n + 1)]
        else: L += [(0, z0)]
        if b1: L += [(b1 * (1 - math.cos(a)), z1 - b1 * (1 - math.sin(a))) for a in np.linspace(0, math.pi / 2, n + 1)]
        else: L += [(0, z1)]
        W = lambda i, z: np.c_[O - m * i, np.full(len(O), z)] @ M[:3, :3].T + M[:3, 3]; R = [W(i, z) for i, z in L]; per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[O, O[:1]], axis=0), axis=1))]; hh = np.r_[0, np.cumsum([math.dist(p, q) for p, q in zip(L[:-1], L[1:])])]
        mid = M[:3, 3] + M[:3, :3] @ np.r_[O.mean(0), (z0 + z1) / 2]
        if ms: P = np.stack(R, 1); P = np.concatenate([P, P[:1]], 0); s.grid(P, ms, ('from', mid) , np.stack(np.meshgrid(per, hh, indexing='ij'), -1))
        for mt_, i, d_ in ((mt, -1, 1), (mb, 0, -1)):
            if mt_: s.face(R[i], mt_, out=d_ * M[:3, 2], uv=(None if uv is None else (lambda P, i=i: uv((P - M[:3, 3]) @ M[:3, :3]))))
        return s
    def box(s, x0, x1, y0, y1, z0, z1, mat, b=.004, skip='', n=(1, 1, 1)):
        """a box with narrow slanted edges (the normals make them look round).  skip: faces left out, out of xXyYzZ (then also their edges)"""
        x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1); z0, z1 = min(z0, z1), max(z0, z1); b = min(b, .45 * (x1 - x0), .45 * (y1 - y0), .45 * (z1 - z0)); lo, hi = np.array([x0, y0, z0]), np.array([x1, y1, z1]); T = []; sk = {('xyz'.index(q.lower()), int(q.isupper())) for q in skip}
        def corner(sg, ax): p = np.where(np.array(sg) > 0, hi, lo).astype(float); q = p - np.array(sg) * b; q[ax] = p[ax]; return q          # the point of a corner that lies on the face `ax`
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for sd in (-1, 1):
                if (ax, int(sd > 0)) in sk: continue
                def P(a, c_): sg = [0, 0, 0]; sg[ax] = sd; sg[u] = a; sg[v] = c_; return corner(sg, ax)
                o = np.zeros(3); o[ax] = sd; s.quad(P(-1, -1), P(1, -1), P(1, 1), P(-1, 1), mat, out=o, n=(n[u], n[v]))
        if b > 0:
            for ax in range(3):          # edges along ax
                u, v = (ax + 1) % 3, (ax + 2) % 3
                for a in (-1, 1):
                    for c_ in (-1, 1):
                        if (u, int(a > 0)) in sk or (v, int(c_ > 0)) in sk: continue
                        S_ = lambda e, f: corner([{ax: e, u: a, v: c_}[k] for k in range(3)], f); o = np.zeros(3); o[u] = a; o[v] = c_; s.quad(S_(-1, u), S_(1, u), S_(1, v), S_(-1, v), mat, out=o, n=(n[ax], 1))
            for a in (-1, 1):
                for b_ in (-1, 1):
                    for c_ in (-1, 1):
                        if any((k, int(q > 0)) in sk for k, q in enumerate((a, b_, c_))): continue
                        sg = (a, b_, c_); s._put(np.array([[corner(sg, 0), corner(sg, 1), corner(sg, 2)]]), np.zeros((1, 3, 2)), mat, sg)
        return s
    def add(s, o, M=None, mirror=None, swap=None):
        """another shape, moved by a 4 x 4 matrix (or an (x, y, z) shift), first mirrored across an axis ('x', 'y', 'z')"""
        if not o.T: return s
        V = np.concatenate(o.T); U = np.concatenate(o.U); G = np.concatenate(o.G); 
        if mirror: V = V.copy(); V[..., 'xyz'.index(mirror)] *= -1; V = V[:, ::-1]; U = U[:, ::-1]
        if M is not None:
            M = np.asarray(M, float)
            if M.shape == (3,): V = V + M
            else:
                V = V @ M[:3, :3].T + M[:3, 3]
                if np.linalg.det(M[:3, :3]) < 0: V = V[:, ::-1]; U = U[:, ::-1]
        s.T.append(V); s.U.append(U); s.M += [swap.get(m, m) for m in o.M] if swap else list(o.M); s.G.append(G + s.g + 1); s.g += int(G.max()) + 1; return s
    def count(s): return len(s.M)
    def arrays(s): return np.concatenate(s.T), np.concatenate(s.U), np.array(s.M), np.concatenate(s.G)


def tess(V, U, M, G, lim):
    """cuts triangles whose edges are longer than lim (a number or a dict per material) so that baked light has points enough; edges are halved the same way on both sides"""
    for _ in range(9):
        L = np.array([lim.get(m, 1e9) for m in M]) if isinstance(lim, dict) else np.full(len(V), float(lim)); e = np.linalg.norm(V - np.roll(V, -1, 1), axis=2) > L[:, None] * 1.0001; k = e.sum(1)
        if not k.any(): break
        out = [(V[k == 0], U[k == 0], M[k == 0], G[k == 0])]; mV, mU = (V + np.roll(V, -1, 1)) / 2, (U + np.roll(U, -1, 1)) / 2
        for pat in range(1, 8):
            q = (e @ np.array([1, 2, 4])) == pat
            if not q.any(): continue
            v, u, w, x = V[q], U[q], mV[q], mU[q]; P = lambda i: (v[:, i], u[:, i]) if i < 3 else (w[:, i - 3], x[:, i - 3]); a = [bool(pat >> i & 1) for i in range(3)]
            if sum(a) == 3: T = [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)]
            elif sum(a) == 1: i = a.index(True); j, l = (i + 1) % 3, (i + 2) % 3; T = [(i, 3 + i, l), (3 + i, j, l)]
            else: i = a.index(False); j, l = (i + 1) % 3, (i + 2) % 3; T = [(3 + j, l, 3 + l), (i, j, 3 + j), (i, 3 + j, 3 + l)]          # edge i (i to j) stays whole
            for t in T: out.append((np.stack([P(i)[0] for i in t], 1), np.stack([P(i)[1] for i in t], 1), M[q], G[q]))
        V, U, M, G = (np.concatenate([o[i] for o in out]) for i in range(4))
    return V, U, M, G


def normals(V, G, deg=38., tol=2e-4):
    """corner normals: smooth inside a group where faces meet at less than deg"""
    q = np.round(V.reshape(-1, 3) / tol).astype(np.int64); key = np.c_[q, np.repeat(G, 3)]; _, W = np.unique(key, axis=0, return_inverse=True); W = W.ravel().astype(np.int32); N = np.empty(V.shape, np.float32); LIB.rt_normals(len(V), int(W.max()) + 1, f32(V), np.ascontiguousarray(W), math.cos(math.radians(deg)), N); return N


class Scene:
    def __init__(s, V): s.nt = len(V); s.V = f32(V); s.h = LIB.rt_new(len(V), s.V)
    def __del__(s):
        try: LIB.rt_free(s.h)
        except Exception: pass
    def trace(s, O, D, tmax=1e9):
        n = len(O); T = np.empty(n, np.int32); t = np.empty(n, np.float32); u = np.empty(n, np.float32); v = np.empty(n, np.float32); LIB.rt_trace(s.h, n, f32(O), f32(D), tmax, T, t, u, v); return T, t, u, v
    def shadow(s, O, D, tmax=1e9): n = len(O); S = np.empty(n, np.uint8); LIB.rt_shadow(s.h, n, f32(O), f32(D), tmax, S); return S.astype(bool)


def bake(V, N, alb, em, lamps, sky, rays=100, bounce=3, block=None, seed=7):
    """light factors per corner: (lamps, day).  alb: grey reflectance per triangle; em: True where a triangle is itself a lamp; lamps: rectangles (corner, edge a, edge b, normal, strength);
    block: more triangles (n x 3 x 3, reflectance) that stand in the light but are not baked, e.g. the neighbour coach"""
    nt = len(V); P = V.reshape(-1, 3); Q = N.reshape(-1, 3); key = np.c_[np.round(P / 2e-4), np.round(Q * 24)].astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); cen = np.repeat(V.mean(1), 3, 0); n = len(first); cnt = np.bincount(inv, minlength=n)[:, None]
    pc = np.stack([np.bincount(inv, cen[:, k], n) for k in range(3)], 1) / cnt; p = P[first]; d = pc - p; l = np.linalg.norm(d, axis=1, keepdims=True); q = p + d * np.minimum(.12, .012 / np.maximum(l, 1e-6)) + .0025 * Q[first]          # a little inwards and off the face, or edges in corners come out black
    A = V if block is None else np.concatenate([V, block[0]]); al = np.asarray(alb, np.float32) if block is None else np.concatenate([alb, block[1]]).astype(np.float32); e = np.asarray(em, np.uint8) if block is None else np.concatenate([em, np.zeros(len(block[0]), bool)]).astype(np.uint8); B = Scene(A)
    L = np.zeros((max(len(lamps), 1), 14), np.float32)
    for i, (c0, a, b, nn, st) in enumerate(lamps): L[i, :3] = c0; L[i, 3:6] = a; L[i, 6:9] = b; L[i, 9:12] = nn; L[i, 12] = st; L[i, 13] = np.linalg.norm(np.cross(a, b))
    out = np.empty((n, 2), np.float32); LIB.rt_bake(B.h, n, f32(q), f32(Q[first]), np.ascontiguousarray(al), np.ascontiguousarray(e), len(lamps), np.ascontiguousarray(L), f32(sky), rays, bounce, seed, out); return out[inv].reshape(nt, 3, 2), n


def even_bake(V, N, L, M, how, tol=2e-4):
    """long smooth panels: the light is averaged over a flat ellipsoid, how = {material: (reach along x, along y, along z)}, only between points that face the same way: no grain, no cloudy patches"""
    from scipy.spatial import cKDTree
    L = L.copy()
    for m, r in how.items():
        k = np.nonzero(M == m)[0]
        if not len(k): continue
        P = V[k].reshape(-1, 3); Q = N[k].reshape(-1, 3); _, first, inv = np.unique(np.c_[np.round(P / tol), np.round(Q * 6)].astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); n = len(first); cnt = np.bincount(inv, minlength=n); X = np.stack([np.bincount(inv, L[k].reshape(-1, 2)[:, i], n) / cnt for i in range(2)], 1); T = cKDTree(np.c_[P[first] / np.array(r, float), Q[first] * 2.2]); out = np.empty_like(X)
        for i in range(0, n, 4000):
            D = cKDTree(T.data[i:i + 4000]).sparse_distance_matrix(T, 2.2, output_type='coo_matrix'); w = np.exp(-D.data ** 2 * .9); w_ = np.bincount(D.row, w, min(4000, n - i)); near = np.arange(i, min(i + 4000, n)); s_ = np.ones(len(near)); out[i:i + 4000] = (np.stack([np.bincount(D.row, w * X[D.col, j], len(near)) for j in range(2)], 1) + X[near] * 1e-6) / (w_ + 1e-6)[:, None]
        L[k] = out[inv].reshape(-1, 3, 2)
    return L


def smooth_bake(V, N, L, M, times=2, tol=2e-4):
    """evens out the grain of the bake: every point takes part of the mean of its neighbours on the same smooth face"""
    P = V.reshape(-1, 3); Q = N.reshape(-1, 3); _, inv = np.unique(np.c_[np.round(P / tol), np.round(Q * 6)].astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n = int(inv.max()) + 1; cnt = np.bincount(inv, minlength=n); X = np.stack([np.bincount(inv, L.reshape(-1, 2)[:, k], n) / cnt for k in range(2)], 1); f = inv.reshape(-1, 3)
    a = np.r_[f[:, 0], f[:, 1], f[:, 2]]; b = np.r_[f[:, 1], f[:, 2], f[:, 0]]; w = 1. / np.maximum(np.linalg.norm(V - np.roll(V, -1, 1), axis=2).T.ravel(), .004); W = np.bincount(a, w, n) + np.bincount(b, w, n)
    for _ in range(times): Y = np.stack([(np.bincount(a, w * X[b, k], n) + np.bincount(b, w * X[a, k], n)) / np.maximum(W, 1e-9) for k in range(2)], 1); X = .45 * X + .55 * Y
    return X[inv].reshape(-1, 3, 2)
