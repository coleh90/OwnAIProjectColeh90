"""Shapes from distances (job 42): bodies, heads, hands and clothes are sums of simple round forms, blended into one another, then cut into triangles.     numpy, scipy, scikit-image
Everything in metres: x forward, y to the person's left, z up."""
import numpy as np
from scipy.spatial import cKDTree
F = np.float32
class Box:
    """a piece of space cut into dice of the size h; .P are their corners' places"""
    def __init__(s, lo, hi, h): s.lo = np.asarray(lo, float); s.h = h; s.n = np.ceil((np.asarray(hi, float) - s.lo) / h).astype(int) + 1; a = [s.lo[i] + h * np.arange(s.n[i]) for i in range(3)]; s.P = np.stack(np.meshgrid(*a, indexing='ij'), -1).astype(F).reshape(-1, 3)
    def mesh(s, d, level=0.):
        """the surface where the distance is nought: corners, triangles (outside = the way they look)"""
        from skimage.measure import marching_cubes
        v, f, n, _ = marching_cubes(np.asarray(d, F).reshape(s.n), level, spacing=(s.h,) * 3); return v + s.lo, f          # (distances grow outwards)
class Field:
    """distances in a box, built up form by form; every form is only worked out in its own part of the box"""
    def __init__(s, lo, hi, h): s.lo = np.asarray(lo, float); s.h = h; s.n = np.ceil((np.asarray(hi, float) - s.lo) / h).astype(int) + 1; s.d = np.full(s.n, .5, F)
    def part(s, lo=None, hi=None):
        a = np.zeros(3, int) if lo is None else np.clip(np.floor((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n - 1); b = s.n if hi is None else np.clip(np.ceil((np.asarray(hi) - s.lo) / s.h).astype(int) + 1, a + 1, s.n); sl = tuple(slice(i, j) for i, j in zip(a, b)); ax = [(s.lo[i] + s.h * np.arange(a[i], b[i])).astype(F) for i in range(3)]; return sl, np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    def do(s, f, lo=None, hi=None, how='join', k=.01):
        """f(points) -> distances; how: join, cut, both, or a function (old, new) -> distances"""
        for sl, P in s.slices(lo, hi): old = s.d[sl].ravel(); e = f(P); s.d[sl] = (dict(join=join, cut=cut, both=both)[how](old, e, k) if isinstance(how, str) else how(old, e)).reshape(s.d[sl].shape).astype(F)
        return s
    def slices(s, lo=None, hi=None, most=1200000):
        """the same part of the box in slices, so that little memory is needed"""
        sl = s.where(lo, hi); n = max(1, most // max(1, (sl[1].stop - sl[1].start) * (sl[2].stop - sl[2].start))); ax = [(s.lo[i] + s.h * np.arange(sl[i].start, sl[i].stop)).astype(F) for i in range(3)]
        for a in range(sl[0].start, sl[0].stop, n): b = min(a + n, sl[0].stop); yield (slice(a, b), sl[1], sl[2]), np.stack(np.meshgrid(ax[0][a - sl[0].start:b - sl[0].start], ax[1], ax[2], indexing='ij'), -1).reshape(-1, 3)
    def where(s, lo=None, hi=None): a = np.zeros(3, int) if lo is None else np.clip(np.floor((np.asarray(lo) - s.lo) / s.h).astype(int), 0, s.n - 1); b = s.n if hi is None else np.clip(np.ceil((np.asarray(hi) - s.lo) / s.h).astype(int) + 1, a + 1, s.n); return tuple(slice(int(i), int(j)) for i, j in zip(a, b))
    def push(s, f, lo=None, hi=None, near=.03):
        """the surface moves outwards by f(points) metres, worked out only close to it"""
        for sl, P in s.slices(lo, hi):
            d = s.d[sl].ravel(); m = np.abs(d) < near
            if m.any(): d[m] -= f(P[m]).astype(F); s.d[sl] = d.reshape(s.d[sl].shape)
        return s
    def rod(s, a, b, ra, rb, k=.01, flat=None, side=None): m = max(ra, rb) / (min(flat, 1) if flat else 1) + 2 * k + .01; a, b = np.asarray(a, float), np.asarray(b, float); return s.do(lambda P: limb(P, a, b, ra, rb, flat, side), np.minimum(a, b) - m, np.maximum(a, b) + m, 'join', k)
    def egg(s, c, r, k=.01, R=None, how='join'): m = max(r) + 2 * k + .01; c = np.asarray(c, float); return s.do(lambda P: egg(P, c, r, R), c - m, c + m, how, k)
    def copy(s): c = object.__new__(Field); c.__dict__.update(s.__dict__); c.d = s.d.copy(); return c
    def mesh(s):
        from skimage.measure import marching_cubes
        v, f, n, _ = marching_cubes(s.d, 0., spacing=(s.h,) * 3); return v + s.lo, f          # (distances grow outwards)
    def at(s, P):
        from scipy.ndimage import map_coordinates
        P = np.asarray(P, float); Q = np.clip(P, s.lo, s.lo + s.h * (s.n - 1)); return map_coordinates(s.d, ((Q - s.lo) / s.h).T, order=1, mode='nearest') + np.linalg.norm(P - Q, axis=1)
    def slope(s, P, e=None): e = e or s.h; q = np.stack([s.at(P + e * np.eye(3)[i]) - s.at(P - e * np.eye(3)[i]) for i in range(3)], -1); return q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]
# ---------------------------------------------------------------- forms
def ball(P, c, r): return np.linalg.norm(P - np.asarray(c, F), axis=1) - r
def egg(P, c, r, R=None):
    """an ellipsoid; R: rows are its own axes"""
    q = P - np.asarray(c, F); q = q @ np.asarray(R, F).T if R is not None else q; r = np.asarray(r, F); a = np.linalg.norm(q / r, axis=1); b = np.linalg.norm(q / (r * r), axis=1); return a * (a - 1) / np.maximum(b, 1e-6)
def limb(P, a, b, ra, rb, flat=None, side=None):
    """a rod from a to b, ra thick at a and rb at b; flat: how much thinner it is across `side`"""
    a, b = np.asarray(a, F), np.asarray(b, F); d = b - a; L2 = float(d @ d) or 1e-9; t = np.clip((P - a) @ d / L2, 0, 1); q = P - a - t[:, None] * d
    if flat is not None: s = np.asarray(side, F); s = s - d * (s @ d) / L2; s /= np.linalg.norm(s); k = q @ s; q = q + (1 / flat - 1) * k[:, None] * s
    return np.linalg.norm(q, axis=1) - (ra + (rb - ra) * t)
def chain(P, pts, rs, k=.0): d = None; return _chain(P, pts, rs, k)
def _chain(P, pts, rs, k):
    d = None
    for a, b, ra, rb in zip(pts, pts[1:], rs, rs[1:]): e = limb(P, a, b, ra, rb); d = e if d is None else (np.minimum(d, e) if k <= 0 else join(d, e, k))
    return d
def ring(P, c, n, R, r):
    """a ring round c, its hole along n"""
    n = np.asarray(n, F) / np.linalg.norm(n); q = P - np.asarray(c, F); h = q @ n; return np.hypot(np.sqrt(np.maximum((q * q).sum(1) - h * h, 0)) - R, h) - r
def slab(P, c, half, r=0., R=None): q = P - np.asarray(c, F); q = q @ np.asarray(R, F).T if R is not None else q; e = np.abs(q) - (np.asarray(half, F) - r); return np.linalg.norm(np.maximum(e, 0), axis=1) + np.minimum(e.max(1), 0) - r
# ---------------------------------------------------------------- how they go together
def join(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cut(a, b, k=1e-4): return -join(-a, b, k)          # a without b
def both(a, b, k=1e-4): return -join(-a, -b, k)
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def axes(d, up=(0, 0, 1)):
    """three directions at right angles: d itself, one to its left, one up"""
    x = unit(d); y = np.cross(up, x); y = unit(y) if np.linalg.norm(y) > 1e-6 else np.array([0, 1., 0]); return np.array([x, y, np.cross(x, y)])
class Noise:
    """smooth random hills, the same every time for the same seed"""
    def __init__(s, seed, n=64): q = np.random.default_rng(seed); s.n = n; s.g = q.normal(0, 1, (n, n, n)).astype(F)
    def __call__(s, P, size):
        from scipy.ndimage import map_coordinates
        q = (np.asarray(P, float) / np.asarray(size, float)).T; return map_coordinates(s.g, q, order=2, mode='grid-wrap', prefilter=False).astype(F)
    def sum(s, P, size, n=3, f=.5): return sum(s(np.asarray(P) + 17.3 * i, np.asarray(size, float) * .5 ** i) * f ** i for i in range(n))
# ---------------------------------------------------------------- nets of triangles
def finer(V, Fc, sharp=()):
    """every triangle becomes four, and the net smoother (Loop's rule); the free edge stays a smooth line"""
    V = np.asarray(V, float); T = np.asarray(Fc); E = {}; n = len(V)
    for t in T.tolist():
        for i in range(3): a, b, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; E.setdefault((min(a, b), max(a, b)), []).append(c)
    K = list(E); idx = {k: n + i for i, k in enumerate(K)}; new = np.array([(3 / 8 * (V[a] + V[b]) + 1 / 8 * (V[E[a, b][0]] + V[E[a, b][1]])) if len(E[a, b]) == 2 else (V[a] + V[b]) / 2 for a, b in K]); N = [[] for _ in range(n)]; edge = [[] for _ in range(n)]
    for (a, b), c in E.items(): N[a].append(b); N[b].append(a); len(c) == 1 and (edge[a].append(b), edge[b].append(a))
    old = V.copy()
    for i in range(n):
        if edge[i]: old[i] = .75 * V[i] + .125 * V[edge[i][:2]].sum(0) if len(edge[i]) == 2 else V[i]
        elif N[i]: k = len(N[i]); be = 3 / 16 if k == 3 else 3 / (8 * k); old[i] = (1 - k * be) * V[i] + be * V[N[i]].sum(0)
    out = []
    for a, b, c in T.tolist(): ab, bc, ca = idx[min(a, b), max(a, b)], idx[min(b, c), max(b, c)], idx[min(c, a), max(c, a)]; out += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
    return np.r_[old, new], np.array(out)
def normals(V, T): V = np.asarray(V, float); q = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n = np.zeros_like(V); [np.add.at(n, T[:, i], q) for i in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
class Skin:
    """the distance to an open net, negative behind it; its free edge ends it"""
    def __init__(s, V, T): s.V = np.asarray(V, float); s.N = normals(V, T); s.t = cKDTree(s.V); E = {}; [E.__setitem__((min(a, b), max(a, b)), E.get((min(a, b), max(a, b)), 0) + 1) for t in np.asarray(T).tolist() for a, b in zip(t, t[1:] + t[:1])]; s.edge = np.zeros(len(V), bool); s.edge[[i for k, n in E.items() if n == 1 for i in k]] = True
    def __call__(s, P, far=.06, say=False):
        r, i = s.t.query(np.asarray(P), distance_upper_bound=far); ok = np.isfinite(r); out = np.full(len(P), far, F); q = np.asarray(P)[ok] - s.V[i[ok]]; h = (q * s.N[i[ok]]).sum(1); side = np.sqrt(np.maximum((q * q).sum(1) - h * h, 0)); e = s.edge[i[ok]]; out[ok] = np.where(e & (side > .003), np.sqrt(h * h + side * side), h); inner = np.zeros(len(P), bool); inner[ok] = ~e; return (out, inner) if say else out
