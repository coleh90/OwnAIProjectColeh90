"""The player's parts: the body of one of Rocketbox' men with the player's head, hair, glasses; 1.89 m tall.  Used by make_player.py and paint_clothes.py."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('ROCKETBOX', '/home/claude/rocketbox/repo'); WORK = os.environ.get('WORK', '/tmp/player'); os.makedirs(WORK, exist_ok=True); sys.path[:0] = [os.path.join(HERE, '..', 'rocketbox'), os.path.join(HERE, '..', 'r2'), os.path.join(HERE, '..')]
import bpy, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import make_rb as RB, player as PL
from kit import normals
TALL = 1.89; HS = .97          # the head is made smaller than the fit by this much: 24 cm from chin to crown
Zf = np.load(os.path.join(HERE, 'face.npz')); FV, FF, FU, FB, bn, eyeP = Zf['V'].astype(float), Zf['F'].astype(int), Zf['U'].astype(float), Zf['B'].astype(float), list(Zf['bn']), Zf['eye']
LINE = ([0, .6, 1.0, 1.17, 1.31, 1.45, 1.56, 1.61, 1.66, 1.71, 1.86, 2.02, 2.20, 2.38, 2.56, np.pi], [.0915, .0900, .0865, .0830, .0775, .0700, .0580, .0390, .0160, -.0060, -.0060, -.0060, -.0350, -.0620, -.0740, -.0780])
px_ = np.c_[FU[:, 0] * 2048, (1 - FU[:, 1]) * 2048]; lx_ = np.clip(1 - (np.abs(px_[:, 0] - 1023.5) / 104.) ** 3, 0, 1); row = lambda a, b: ((px_[:, 1] > a) & (px_[:, 1] < b)) * lx_          # lips closed: the lower one comes up
FV[:, 2] += .0023 * row(829, 835) + .0009 * row(835, 845); FV[:, 0] -= .0006 * row(829, 835)
def sample(uv):
    """places in the face picture -> points of the fitted head"""
    T = FF[(~eyeP[FF]).all(1)]; a, b, c = FU[T[:, 0]], FU[T[:, 1]], FU[T[:, 2]]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); ok = abs(d) > 1e-12; T, a, b, c, d = T[ok], a[ok], b[ok], c[ok], d[ok]; out = np.zeros((len(uv), 3)); off = np.zeros(len(uv))
    for i, (x, y) in enumerate(uv): u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (y - a[:, 1])) / d; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; w = np.minimum(np.minimum(u, v), 1 - u - v); j = np.argmax(w); off[i] = w[j]; q = np.clip([1 - u[j] - v[j], u[j], v[j]], 0, 1); q /= q.sum(); out[i] = q @ FV[T[j]]
    return out, off
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def body(src):
    o, B, up, order, long, _ = RB.person(LIB, src); m = o.data; V = np.array([v.co for v in m.vertices]); m.calc_loop_triangles(); k = TALL / (V[:, 2].max() - V[:, 2].min()); V[:, 2] *= k          # taller, not wider
    B = {n: Matrix.Translation(Vector((M.translation.x, M.translation.y, M.translation.z * k))) @ M.to_3x3().to_4x4() for n, M in B.items()}; h = next(i for i, q in enumerate(m.materials) if 'head' in q.name); E = (np.array(B['Bip01 LEye'].translation) + np.array(B['Bip01 REye'].translation)) / 2
    T = np.array([t.vertices for t in m.loop_triangles]); L = np.array([t.loops for t in m.loop_triangles]); mi = np.array([t.material_index for t in m.loop_triangles]); uv = np.array([q.uv for q in m.uv_layers.active.data]); N = np.array([q.vector for q in m.corner_normals]); hv = np.unique(T[mi == h]); corner = {}
    for t, l in zip(T[mi == h], L[mi == h]):
        for a, b in zip(t, l): corner.setdefault(int(a), {})[tuple(np.round(uv[b], 5))] = 1
    isball = {v: all(.20 < u[0] < .36 and u[1] < .165 for u in corner[v]) for v in corner}; skin = [v for v in hv if not isball[v]]; Q = [(v, u) for v in skin for u in corner[v]]; S, off = sample(np.array([u for _, u in Q])); acc = np.zeros((len(V), 3)); cnt = np.zeros(len(V)); low = np.zeros(len(V), bool)
    for (v, _), p, f_ in zip(Q, S, off): acc[v] += p; cnt[v] += 1; low[v] |= f_ < -.2          # the neck goes further down than the fitted head
    old = V.copy(); sk = np.array(skin); new = acc[sk] / cnt[sk][:, None]; w = (step(new[:, 2], -.178, -.112) * ~low[sk])[:, None]; V[sk] = (E + HS * new) * w + old[sk] * (1 - w); print('   %d corners of the neck kept from the body' % low.sum())
    for s in ('Bip01 LEye', 'Bip01 REye'):
        b0 = np.array(B[s].translation); b1 = E + HS * FB[bn.index(s)]; v = [q for q in hv if isball[q] and (old[q][1] - 0) * b0[1] > 0]; V[v] = b1 + (old[v] - b0) * [1, 1, 1 / k] * HS
    for n in bn:
        if n not in ('Bip01 Head', 'Bip01 Neck') and n in B: B[n] = Matrix.Translation(Vector((E + HS * FB[bn.index(n)]).tolist())) @ B[n].to_3x3().to_4x4()
    W = np.zeros((len(V), len(o.vertex_groups)), np.float32); names = [g.name for g in o.vertex_groups]
    for v in m.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    return dict(V=V, T=T, L=L, mi=mi, uv=uv, h=h, E=E, B=B, up=up, order=order, long=long, W=W, names=names, old=old, k=k)
def scalp():
    """the fitted head as one closed skin: corners, triangles, normals (eyes at 0)"""
    one = np.unique(np.round(FV, 6), axis=0, return_index=True, return_inverse=True); inv = one[2].ravel(); V = FV[one[1]]; T = inv[FF[(~eyeP[FF]).all(1) & (FU[FF][:, :, 1] > .40).all(1)]]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]; u = np.unique(T); m = np.full(len(V), -1); m[u] = np.arange(len(u)); V, T = V[u], m[T]; N = normals(V, T); return V, T, N * np.sign(np.einsum('ij,ij->i', N, V - [-.07, 0, .03]).mean())
def finer(V, T, times=1):
    for _ in range(times):
        E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); e, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel() + len(V); n = len(T); a, b, c = inv[:n], inv[n:2 * n], inv[2 * n:]; V = np.r_[V, (V[e[:, 0]] + V[e[:, 1]]) / 2]; T = np.r_[np.c_[T[:, 0], a, c], np.c_[a, T[:, 1], b], np.c_[c, b, T[:, 2]], np.c_[a, b, c]]
    return V, T
def curly(seed=5): V, T, N = scalp(); V, T = finer(V, T, 2); N = normals(V, T); PL.LINE = LINE; return PL.curls(V, T, N, np.zeros(3), seed=seed)
def cropped(seed=8, n=4300):
    """short hair: many small tufts of the same curls, a few millimetres high on top, shorter at the sides, next to nothing at the edge -> corners, triangles, UV, normals"""
    from scipy.spatial import cKDTree
    V, T, N = scalp(); V, T = finer(V, T, 3); N = normals(V, T); PL.LINE = LINE; rng = np.random.default_rng(seed); d = PL.inside(V); ears = (np.abs(V[:, 1]) > .066) & (V[:, 2] < .004) & (V[:, 2] > -.075) & (V[:, 0] > -.120) & (V[:, 0] < -.050); on = (d > 0) & ~ears; f = T[on[T].all(1)]; A = V[f]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); i = rng.choice(len(f), 30000, p=ar / ar.sum()); w = rng.dirichlet([1, 1, 1], 30000); P = (A[i] * w[..., None]).sum(1); Q = PL.unit_((N[f[i]] * w[..., None]).sum(1)); t = cKDTree(P); gone = np.zeros(len(P), bool); keep = []; r = math.sqrt(ar.sum() / 2 / n) * .80
    for j in rng.permutation(len(P)):
        if not gone[j]: keep.append(j); gone[t.query_ball_point(P[j], r)] = True
    P, Q = P[keep], Q[keep]; bare = cKDTree(V[~on & (V[:, 2] > -.11)]); edge = bare.query(P)[0]; high = np.interp(P[:, 2], [-.06, .0, .03, .06, .09, .13], [.0012, .0018, .0026, .0042, .0062, .0070]) * step(edge, np.where(P[:, 2] > .045, -.006, -.002), np.where(P[:, 2] > .045, .012, .022)); vs, fs, us, ns = [], [], [], []; nx, ny = PL.TILES; ctr = np.array([-.075, 0, .02])
    for p, q, h in zip(P, Q, high):
        if h < .0010 or p[2] < .050 + .016 * rng.random(): continue          # the sides are cropped so short that paint is enough
        side = PL.unit(np.cross(q, rng.normal(size=3))); lean = rng.uniform(.25, .95); up = PL.unit(q * (1.1 - lean * .5) + np.cross(side, q) * lean); size = h * rng.uniform(1.5, 2.1) + .0034; o = p - q * .0008; b = len(vs) * 4; ti, tj = rng.integers(0, nx), rng.integers(ny // 2, ny); vs.append([o + side * x * size + up * y * size * .62 for y in (0, 1) for x in (-.5, .5)]); fs += [(b, b + 1, b + 3), (b, b + 3, b + 2)]; ro = PL.unit(p - ctr); ns.append([PL.unit(ro + .10 * side * x + .10 * up * y) for y in (0, 1) for x in (-1, 1)]); us += [[.5 + (ti + .03 + .94 * (x + .5)) * .5 / nx, 1 - (tj + .97 - .94 * y) / ny] for y in (0, 1) for x in (-.5, .5)]
    return np.array(vs).reshape(-1, 3), np.array(fs), np.array(us), np.array(ns).reshape(-1, 3), len(vs)
def glasses():
    V, T, N = scalp(); B = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(map(int, t)) for t in T]); hit = lambda o, d: B.ray_cast(Vector(o), Vector(d), .4)[0]
    f = lambda y, z: (lambda q: q.x if q is not None else -1.)(hit((.2, y, z), (-1., 0, 0))); s = lambda s_, x, z: max([abs(q.y) for q in [hit((x, s_ * .2, z + k), (0, -float(s_), 0)) for k in (-.003, 0, .003)] if q is not None and (x > -.055 or abs(q.y) < .078)] + [0.]); nas = np.array([f(0, .004), 0, .004]); return PL.halfrim(nas, .0018, f, s)          # the bar 15.6 mm over the eyes' middle, as on the photos
