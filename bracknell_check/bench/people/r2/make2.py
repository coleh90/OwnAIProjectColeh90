"""The eight once more (job 42, second round): MakeHuman's heads, hands, skin, eyes and hair (CC0, see mh.py) in the clothes of the first round.     Claude, 1 January 2027, for Project Bracknell.
    python make2.py sit|stand [names]     -> pictures/<name>_<how>_colour.jpg, _normal.jpg, pictures/<name>_hair.png
    python make2.py pack [sit] [stand]    -> out/drivers.json.gz, out/walkers.json.gz, materials.json
As in ../make_people.py everything is first made fine, then a thin net is laid over it and the fine one is painted on it.  The hair keeps its own net and its own picture with holes in it: a masked, two-sided material.
Python 3.11, pip install bpy "numpy<2" scipy scikit-image shapely Pillow;  MH_SRC, MH_ASSETS: see mh.py"""
import gzip, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
from kit import *
import people2, mh, body, wear, paint, make_people as MP
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
say = MP.say; A = mh.ASSETS; EYE0 = np.array([.027, 0, .026])          # where the middle of the eyes lies in a head's own frame (as in ../face.py)
WANT = dict(sit=dict(head=1950, hair=1650, top=1500, legs=500, hands=430, shoes=80), stand=dict(head=1800, hair=1550, top=1400, legs=840, hands=270, shoes=200))
MP.PLACE = dict(head=(0, .44, .70, .56), handL=(.70, .72, .30, .28), handR=(.70, .44, .30, .28), top=(0, 0, .62, .44), legs=(.62, 0, .38, .30), shoeL=(.62, .30, .10, .14), shoeR=(.72, .30, .10, .14), eyeL=(.82, .345, .09, .09), eyeR=(.91, .345, .09, .09), extra=(.83, .305, .06, .03))
def round_head(P, hair=False): a = np.arctan2(P[:, 1], P[:, 0] + .035) / np.pi; u = np.sign(a) * np.abs(a) ** .80 * .5; return np.c_[u, np.interp(P[:, 2], [-.30, -.175, -.110, -.092, .085, .155], [0, .09, .17, .205, .89, 1.])], np.hypot(P[:, 0] + .035, P[:, 1])
MP.round_head = round_head
# ---------------------------------------------------------------- nets
def net(V, F, T=None, FT=None):
    """a Blender net of these faces (three or four corners)"""
    fs = [f if f[3] >= 0 else f[:3] for f in np.asarray(F).tolist()]; fl = np.array([x for f in fs for x in f]); u, i = np.unique(fl, return_inverse=True); G, k = [], 0
    for f in fs: G.append(i[k:k + len(f)].tolist()); k += len(f)
    bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('m'); m.from_pydata(np.asarray(V)[u].tolist(), [], G); m.polygons.foreach_set('use_smooth', [True] * len(G))
    if T is not None: ft = np.array([x for f in [f if f[3] >= 0 else f[:3] for f in np.asarray(FT).tolist()] for x in f]); m.uv_layers.new().data.foreach_set('uv', np.asarray(T)[ft].astype(np.float32).ravel())
    o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o); return o
def read(o):
    """-> corners, triangles, UV for every corner of every triangle, how each corner looks"""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); n = len(e.vertices); v = np.empty(n * 3); e.vertices.foreach_get('co', v); k = len(e.loop_triangles); t = np.empty(k * 3, np.int32); e.loop_triangles.foreach_get('vertices', t); l = np.empty(k * 3, np.int32); e.loop_triangles.foreach_get('loops', l); nn = np.empty(n * 3); e.vertices.foreach_get('normal', nn); U = None
    if e.uv_layers: u = np.empty(len(e.loops) * 2); e.uv_layers[0].data.foreach_get('uv', u); U = u.reshape(-1, 2)[l].reshape(-1, 3, 2)
    return v.reshape(-1, 3), t.reshape(-1, 3), U, nn.reshape(-1, 3)
def finer(V, F, T, FT, level=1): o = net(V, F, T, FT); d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = level; return read(o)
def fewer(V, T, U, want):
    """fewer triangles that keep their places on the picture"""
    o = net(V, np.c_[T, np.full(len(T), -1)]); m = o.data; m.uv_layers.new().data.foreach_set('uv', U.astype(np.float32).ravel()); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1., want / len(T)); return read(o)
class Fine:
    """the fine net of a piece of a body: the nearest place on it, which way it looks there, and its place on MakeHuman's picture"""
    h = .001
    def __init__(s, V, T, U, N): s.V, s.T, s.U, s.N = V, T, U, N; s.tree = BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True); s.ao = np.ones(len(V)); s.last = None
    def find(s, Q):
        if s.last is not None and s.last[0] is Q: return s.last[1:]
        i = np.zeros(len(Q), int); X = np.array(Q, float)
        for k, q in enumerate(Q): h = s.tree.find_nearest(Vector(q)); i[k] = h[2]; X[k] = h[0]
        a, b, c = (s.V[s.T[i, k]] for k in range(3)); e, f, g = b - a, c - a, X - a; d00, d01, d11, d20, d21 = (e * e).sum(1), (e * f).sum(1), (f * f).sum(1), (g * e).sum(1), (g * f).sum(1); d = np.maximum(d00 * d11 - d01 * d01, 1e-18); w1 = (d11 * d20 - d01 * d21) / d; w2 = (d00 * d21 - d01 * d20) / d; W = np.clip(np.c_[1 - w1 - w2, w1, w2], 0, 1); W /= W.sum(1, keepdims=True); s.last = (Q, i, W, X); return i, W, X
    def slope(s, Q, h=None): i, W, _ = s.find(Q); return MP.unit_((s.N[s.T[i]] * W[..., None]).sum(1))
    def uv(s, Q): i, W, _ = s.find(Q); return (s.U[i] * W[..., None]).sum(1)
    def open(s, Q): i, W, _ = s.find(Q); return (s.ao[s.T[i]] * W).sum(1)
    def at(s, Q): i, W, X = s.find(Q); return ((np.asarray(Q) - X) * (s.N[s.T[i]] * W[..., None]).sum(1)).sum(1)
def image(path):
    k = '_' + path
    if k not in image.__dict__: image.__dict__[k] = np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255
    return image.__dict__[k]
def look_up(I, uv):
    """the colour of a picture at places 0 to 1, y up, softly"""
    h, w = I.shape[:2]; x = np.clip(uv[:, 0] * w - .5, 0, w - 1.001); y = np.clip((1 - uv[:, 1]) * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; return (I[j, i] * (1 - a) + I[j, i + 1] * a) * (1 - b) + (I[j + 1, i] * (1 - a) + I[j + 1, i + 1] * a) * b
def tinted(C, t):
    if t is None: return C
    k, c, grey = t; g = C @ np.array([.30, .59, .11]); return np.clip((C * (1 - grey) + g[:, None] * grey) * k * np.array(c), 0, 1)
RAYS = None; FACTOR = float(os.environ.get('FACTOR', 3e-4))          # how much the weights count against the true shape when a net is thinned
def openness(V, N, trees, far=.07, n=40):
    """how much of the sky each corner sees: 1 all, 0 nothing; trees: [(tree, how dense)]"""
    global RAYS
    if RAYS is None: k = np.arange(n) + .5; z = 1 - k / n * .96; a = np.pi * (1 + 5 ** .5) * k; r = np.sqrt(1 - z * z); RAYS = np.c_[r * np.cos(a), r * np.sin(a), z]
    out = np.ones(len(V)); t = np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); t = MP.unit_(np.cross(N, t)); b = np.cross(N, t); D = RAYS[None, :, 0, None] * t[:, None] + RAYS[None, :, 1, None] * b[:, None] + RAYS[None, :, 2, None] * N[:, None]; wz = RAYS[:, 2] ** .5; wz = wz / wz.sum()
    for i in range(len(V)):
        o = Vector(V[i] + N[i] * .0008); s = 0.
        for j in range(len(RAYS)):
            d = Vector(D[i, j]); k = 0.
            for tree, dense in trees:
                h = tree.ray_cast(o, d, far)
                if h[0] is not None: k = max(k, dense * (1 - h[3] / far) ** .6)
            s += wz[j] * k
        out[i] = 1 - s
    return out
def even(a, T, n=3):
    """shade without spots: each corner takes half of what its neighbours have"""
    import scipy.sparse as sp
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); M = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(a),) * 2).tocsr(); d = np.maximum(np.asarray(M.sum(1)).ravel(), 1)
    for _ in range(n): a = .4 * a + .6 * (M @ a) / d
    return a
# ---------------------------------------------------------------- hands
def fingers(H, side, W, names, grip, rim=.0165, to_hub=None, ring=.180):
    """one of MakeHuman's hands in a frame of its own (0 the wrist, x along the fingers, y to the thumb, z out of its back), its fingers round a rim or hanging; to_hub: where the middle of the wheel lies, seen from this hand, because the rim is bent -> corners, where the rim runs, which faces"""
    b, J, V = H.b, H.J, H.V; j = lambda k, i: J['%s-finger-%d-%d' % (side, k, i)]; o = J[side + '-hand']; x = unit(j(3, 1) - o); y = j(2, 1) - j(5, 1); y = unit(y - x * (y @ x)); z = np.cross(x, y) * (-1 if side == 'l' else 1); R = np.array([x, y, z]); loc = lambda P: (P - o) @ R.T; S = side.upper(); w = W[:, [names.index(n) for n in names if n.endswith('.' + S) and (n.startswith(('finger', 'metacarpal', 'wrist', 'lowerarm02')))]].sum(1); P = loc(V); F = b.F[b.body]; use = (w[F] > .5).all(1) & (P[F][:, :, 0].min(1) > -.085); i = np.unique(F[use]); pal = np.isin(np.arange(len(V)), i); X = P.copy(); C = None
    hard = W[:, [names.index(n) for n in names if n in ['wrist.' + S] + ['metacarpal%d.%s' % (k, S) for k in range(1, 5)]]].sum(1)
    if grip: cx = np.mean([loc(j(k, 1))[0] for k in (2, 3, 4, 5)]) - .006; q = P[pal & (hard > .6) & (np.abs(P[:, 0] - cx) < .011) & (np.abs(P[:, 1]) < .030)]; C = np.array([cx, 0., np.percentile(q[:, 2], 4) - rim - .0006])
    move = []
    at = lambda y: C if to_hub is None else C + np.asarray(to_hub) * y * y / (2 * ring)
    for k in range(1, 6):
        p = np.array([loc(j(k, i)) for i in (1, 2, 3, 4)]); L = np.linalg.norm(np.diff(p, axis=0), axis=1); q = [p[0]]; rad = []
        for i in (1, 2, 3):
            m = W[:, names.index('finger%d-%d.%s' % (k, i, S))] > .7; c, d = p[i - 1], unit(p[i] - p[i - 1]); v = P[m] - c; u = v @ d; e = v - u[:, None] * d; e = np.linalg.norm(e, axis=1) if k == 1 else -e[:, 2]; rad.append(np.percentile(e, 84 if k == 1 else 93) if m.any() else .008)          # how thick it is on the side of the rim
        rad = np.array([rad[0], (rad[0] + rad[1]) / 2, (rad[1] + rad[2]) / 2, rad[2] * .92])
        if k == 1 and grip:
            q.append(p[0] + L[0] * unit((.033, .0235, -.016)))
            for i, (ux, uz) in ((1, (-.985, .08)), (2, (-.99, -.10))): Cy = at(q[-1][1] + L[i] * .9); t = Cy[[0, 2]] + (rim + rad[i + 1] + .0006) * np.array([ux, uz]) / np.hypot(ux, uz); d = t - q[-1][[0, 2]]; l = np.linalg.norm(d); d = d * min(1, .92 * L[i] / l); q.append(q[-1] + [d[0], np.sqrt(L[i] ** 2 - d @ d), d[1]])
        elif k == 1: d = [unit(p[i + 1] - p[i]) for i in range(3)]; [q.append(q[-1] + L[i] * unit(d[i] * [1, .62, 1] + [.25, 0, -.14 - .10 * i])) for i in range(3)]
        else:
            if grip: bend = body.round_rim(p[0], L, rad * 1.02, most=(80, 105, 65), C=tuple(at(p[0][1])[[0, 2]]), Rr=rim + .0003)
            else: bend = np.radians([14 + 3 * k, 22 + 2 * k, 14])
            a = 0.; dy = (p[1] - p[0])[1] / L[0] * (.35 if grip else .55)
            for i in range(3): a += bend[i]; q.append(q[-1] + L[i] * unit((np.cos(a), dy, -np.sin(a))))
        for i in range(3): move.append(('finger%d-%d.%s' % (k, i + 1, S), p[i], q[i], onto(p[i + 1] - p[i], q[i + 1] - q[i])))
    left = np.ones(len(V)); X = np.zeros_like(P)
    for n, p0, q0, M in move: w_ = W[:, names.index(n)]; X += w_[:, None] * ((P - p0) @ M.T + q0); left -= w_
    X += left[:, None] * P; return X, C, use, o, R
def onto(a, b): a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def slim_neck(V, nk, ax, fem):
    """inside a collar a neck goes straight down: MakeHuman's shoulder muscles rise high, clothes would stand off like a funnel.  -> corners, what ../wear.py has to know about this neck"""
    g = V - nk; u = g @ ax; q = g - u[:, None] * ax; ph = np.abs(np.arctan2(q[:, 1], q[:, 0])); r = np.hypot(q[:, 0] * .92, q[:, 1]); a = np.radians(np.arange(0, 181, 15)); up = .088 if not fem else .072; ring = np.array([np.median(r[(np.abs(ph - b) < .2) & (np.abs(u - (up if b > .9 else .040)) < .010)]) for b in a]); w = np.array([.25, .5, .25]); [ring.__setitem__(slice(1, -1), np.convolve(ring, w, 'valid')) for _ in range(2)]
    most = np.interp(ph, a, ring) + .10 * np.maximum(up - u, 0); k = (u < up) & (u > -.25) & (r > most); V = V.copy(); V[k] = V[k] - q[k] * (1 - most[k] / r[k])[:, None]; lev = .010 + (.050 - .010) * (1 - np.cos(a)) / 2; return V, dict(a=a, lev=lev, add=ring + .10 * np.maximum(up - lev, 0) + .0010 - .0600 * (.93 if fem else 1.03))
# ---------------------------------------------------------------- one person
def make(name, how):
    p = dict(people2.BY[name]); q = p['mh']; H = mh.Human(p); b = H.b; names, W = H.weights(); sit = how == 'sit'; E = (H.J['l-eye'] + H.J['r-eye']) / 2; want = WANT[how]; hands = {s.upper(): fingers(H, s, W, names, sit) for s in 'lr'}
    if sit: p['grip'] = hands['L'][1] + [0, .004, 0]
    J = body.sitting(p) if sit else body.standing(p, 28.); hands = {s.upper(): fingers(H, s, W, names, True, to_hub=J['hand' + s.upper()] @ -unit(J['rim' + s.upper()])) for s in 'lr'} if sit else hands; F, FT = b.F[b.body], b.FT[b.body]; say(name, how, 'MakeHuman, height %.2f' % H.height)
    # the head: it nods and turns about the top of the neck, the foot of the neck stays
    tip, turn = np.radians(p.get('nod', 3 if sit else 1)), np.radians(p.get('look', 0)); Ry = np.array([[np.cos(tip), 0, np.sin(tip)], [0, 1, 0], [-np.sin(tip), 0, np.cos(tip)]]); Rz = np.array([[np.cos(turn), -np.sin(turn), 0], [np.sin(turn), np.cos(turn), 0], [0, 0, 1]]); piv = np.array([-.090, 0, -.085]); nod = lambda V: (lambda Q, w: Q + w[:, None] * (((Q - piv) @ (Rz @ Ry).T + piv) - Q))(V - E, step(V[:, 2] - E[2], -.175, -.07)); hv = nod(H.V) + EYE0; d0 = nod(E[None])[0]; o = J['eye'] - EYE0 - d0; zf = H.V[F][:, :, 2].mean(1) - E[2]; yf = np.abs(H.V[F][:, :, 1].mean(1)); use = (zf > -.34) & (yf < .20); V, T, U, N = finer(hv, F[use], b.T, FT[use]); head = MP.Part('head', Fine(V, T, U, N), np.eye(3), o); head.reach = .006
    # what one can't see: the pocket of the mouth, the backs of the eyes' holes
    f = head.f; c = V[T].mean(1); n = MP.unit_(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])); near = (c[:, 0] > .02) & (np.abs(c[:, 1]) < .06) & (c[:, 2] > -.10) & (c[:, 2] < .06); seen = np.ones(len(T), bool); k = np.arange(60) + .5; z = 1 - k / 60; a = np.pi * (1 + 5 ** .5) * k; D = np.c_[z, np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a)]
    for i in np.flatnonzero(near): u = D[(D @ n[i]) > .08]; seen[i] = any(f.tree.ray_cast(Vector(c[i] + n[i] * .0004), Vector(d), .2)[0] is None for d in u)
    # the clothes, their collar as wide as this neck
    nk = J['neck'] + np.array([.007, 0, 0]); ax = unit(J['eye'] + np.array([-.085, 0, -.05]) - nk); V, p['neckline'] = slim_neck(V + o, nk, ax, p['sex'] == 'f'); V = V - o; head.f = Fine(V, T, U, normals(V, T)); f = head.f; say('   the collar stands off by', np.round(p['neckline']['add'][::3], 4).tolist())
    P, M, Hf = [head], {}, {}; tf, M['top'] = wear.top(p, J, .0036); P.append(MP.Part('top', tf)); lf, M['legs'] = wear.legs(p, J, .0042); P.append(MP.Part('legs', lf))
    for n_ in 'LR': sf, M['shoe' + n_] = wear.shoe(p, J, n_, .0030); P.append(MP.Part('shoe' + n_, sf))
    for n_ in 'LR':
        X, C, hu, _, _ = hands[n_]; v, t, uu, nn = finer(X, F[hu], b.T, FT[hu]); R = J['hand' + n_]
        if np.linalg.det(R) < 0: t, uu, nn = t[:, ::-1], uu[:, ::-1], nn          # its own frame is a mirror
        cc = MP.unit_(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])); nn = nn * np.sign((nn[t[:, 0]] * cc).sum(1).mean()); q_ = MP.Part('hand' + n_, Fine(v, t, uu, nn), R, J['wr' + n_]); q_.reach = .004; P.append(q_)
    by = {x.name: x for x in P}
    for x in P: v, t = (x.f.V, x.f.T) if isinstance(x.f, Fine) else x.f.mesh(); Hf[x.name] = (v, t) if isinstance(x.f, Fine) else MP.biggest(v, t)
    say('   fine', {k: len(v[1]) for k, v in Hf.items()}); top = by['top']; mt = M['top']
    # the hair, where the clothes let it be
    hair = None
    if q.get('hair'):
        path = os.path.join(A, 'hair', q['hair'], q['hair'] + '.mhclo'); v, ht, hf_, hft = H.put_on(path); v = nod(v) + EYE0 + o
        for _ in range(3): d = top.at(v); k = (d < .007) & (d > -.07); v[k] += MP.unit_(tf.slope(v[k], .006)) * (.0075 - d[k])[:, None]
        v, t, uu, _ = (lambda o_: read(o_))(net(v, hf_, ht, hft)); c = v[t].mean(1) - o
        if q.get('bald'): k = c[:, 2] < .030 + .050 * step(-c[:, 0], .02, .09) + .5 * np.maximum(-c[:, 0] - .09, 0); v, t, uu = v, t[k], uu[k]
        hv_, t_, u_2, n2 = fewer(v, t, uu, want['hair']); hair = dict(v=hv_, f=t_, uv=u_2, n=n2, full=len(t))
    # eyes: the front of MakeHuman's small ones
    v, et, ef, eft = H.put_on(os.path.join(mh.SRC, 'eyes', 'low-poly', 'low-poly.mhclo')); v = nod(v) + EYE0
    for n_, s in (('eyeL', 1), ('eyeR', -1)):
        k = (v[ef][:, :, 1].mean(1) * s > 0); fv, ft, fu, fn = finer(v, ef[k], et, eft[k]); x = MP.Part(n_, Fine(fv, ft, fu, fn), np.eye(3), o); x.reach = .003; x.c = v[np.unique(ef[k])].mean(0); P.append(x); by[n_] = x; Hf[n_] = (fv, ft); tv, tt, tu, tn = read(net(v, ef[k], et, eft[k])); c = tv[tt].mean(1); k = MP.unit_(np.cross(tv[tt[:, 1]] - tv[tt[:, 0]], tv[tt[:, 2]] - tv[tt[:, 0]]))[:, 0] > .18; x.thin = (tv, tt[k], tu[k])
    # shade: how much sky each place of the skin sees
    thin_top = BVHTree.FromPolygons(*[a.tolist() for a in MP.thinner(*Hf['top'], 4000)], all_triangles=True); trees = {x.name: BVHTree.FromPolygons(x.out(x.f.V).tolist(), x.f.T.tolist(), all_triangles=True) for x in P if isinstance(x.f, Fine)}; ht_ = [(BVHTree.FromPolygons(hair['v'].tolist(), hair['f'].tolist(), all_triangles=True), .40)] if hair else []
    for x in P:
        if isinstance(x.f, Fine): sh = [(trees[x.name], 1.), (thin_top, 1.)] + (ht_ if x.name[:4] != 'hand' else []) + ([(trees['head'], 1.)] if x.name[:3] == 'eye' else []); x.f.ao = even(openness(x.out(x.f.V), x.turn(x.f.N), sh), x.f.T, 4 if x.name == 'head' else 1)
    say('   shade')
    L = []
    for x in P:
        n_ = x.name; kind = 'hands' if n_[:4] == 'hand' else 'shoes' if n_[:4] == 'shoe' else n_; v, t = Hf[n_]; w = None; X = x
        if n_[:3] == 'eye':
            v, t, uu = x.thin; i = np.unique(t); m = np.zeros(len(v), int); m[i] = np.arange(len(i)); v, t = v[i], m[t]; a_, b_, c_, d_ = MP.PLACE[n_]; lo, hi = uu.reshape(-1, 2).min(0), uu.reshape(-1, 2).max(0); u = (uu - lo) / (hi - lo).max() * [c_ - .008, d_ - .008] + [a_ + .004, b_ + .004]; L.append((x, v, t, u, np.zeros((len(t), 3)))); continue
        if n_ == 'head':
            g = v[t].mean(1) + o - nk; uu, r, ph = mt['around'](v[t].mean(1) + o); vis = seen & ((uu > mt['lev'](ph) - .004) | ((r < mt['wide'] + .0015) & (uu > -.055))); v, t = MP.tidy(v, t[vis]); w = np.clip(.34 + .45 * step(-v[:, 0], -.03, .03) + .25 * step(v[:, 2], .07, .10) + .25 * step(-v[:, 2], .10, .13), 0, .9); ey = np.hypot(np.abs(v[:, 1]) - abs(by['eyeL'].c[1]), v[:, 2] - EYE0[2]); fr = v[:, 0] > .015; w = np.where(fr & (ey < .022), .11, w); w = np.where(fr & (np.hypot((np.abs(v[:, 1]) - abs(by['eyeL'].c[1])) * .75, (v[:, 2] - EYE0[2]) * 1.15) < .0125), .035, w); mo = np.hypot(v[:, 1] * .62, v[:, 2] + .045); w = np.where(fr & (mo < .018), .17, w); ear = (np.abs(v[:, 1]) > .068) & (v[:, 0] < .01) & (np.abs(v[:, 2] - .005) < .045); w = np.where(ear, .42, w)
        elif n_[:4] == 'hand': c = v[t].mean(1); v, t = MP.tidy(v, t[c[:, 0] > -.060]); w = np.where(v[:, 0] < .0, .8, .2)
        elif n_ == 'top': c = v[t].mean(1); v, t = MP.tidy(v, t[by['legs'].f.at(c) > -.010])
        elif n_ == 'legs': c = v[t].mean(1); v, t = MP.tidy(v, t[top.f.at(c) > -.012])
        v, t = MP.thinner(v, t, want[kind], w, 100, FACTOR) if n_ == 'head' or n_[:4] == 'hand' else MP.thinner(v, t, want[kind], w); v, t = MP.biggest(v, t, .01); a_, b_, c_, d_ = MP.PLACE[n_]; m = .005; u, off = MP.lay(p, J, n_, v, t, normals(v, t), M); L.append((x, v, t, np.clip(u * [c_ - 2 * m, d_ - 2 * m] + [a_ + m, b_ + m], 0, 1), off))
    # paint
    sk = image(os.path.join(A, 'skins', 'textures', q['skin'])); bv, bt, bf, bft = H.put_on(os.path.join(A, 'eyebrows', q['brow'], q['brow'] + '.mhclo')); lv, lt, lf_, lft = H.put_on(os.path.join(A, 'eyelashes', q['lash'], q['lash'] + '.mhclo')); over = []
    for v_, tt_, f_, ft_, pic, col, k in ((bv, bt, bf, bft, os.path.join(A, 'eyebrows', q['brow'], q['brow'] + '.png'), np.array(p['brows']) / 255., .92), (lv, lt, lf_, lft, os.path.join(A, 'eyelashes', q['lash'], q['lash'] + '.png'), np.array(p['brows']) / 255. * .45, .55 if p['sex'] == 'm' else .9)): a, t, uu, _ = read(net(nod(v_) + EYE0, f_, tt_, ft_)); over.append((BVHTree.FromPolygons(a.tolist(), t.tolist(), all_triangles=True), a, t, uu, image(pic), col, k, a.min(0) - .004, a.max(0) + .004))
    def skin(x):
        def f(Q, N):
            C = tinted(look_up(sk, x.f.uv(Q))[:, :3], q.get('tint')); h = (C @ [.3, .59, .11]) * .0007
            if x.name == 'head':
                for tree, a, t, uu, I, col, k, lo, hi in over:
                    for i in np.flatnonzero(((Q > lo) & (Q < hi)).all(1)):
                        for s in (1, -1):
                            z = tree.ray_cast(Vector(Q[i] + N[i] * .0015 * -s), Vector(N[i] * s), .0085)
                            if z[0] is not None: break
                        if z[0] is None: continue
                        j = t[z[2]]; A_, B_, C_ = a[j]; e, g, w = B_ - A_, C_ - A_, np.array(z[0]) - A_; d00, d01, d11, d20, d21 = e @ e, e @ g, g @ g, w @ e, w @ g; d = max(d00 * d11 - d01 * d01, 1e-18); w1, w2 = (d11 * d20 - d01 * d21) / d, (d00 * d21 - d01 * d20) / d; al = look_up(I, (uu[z[2]] * np.array([1 - w1 - w2, w1, w2])[:, None]).sum(0)[None])[0, 3] * k; C[i] = C[i] * (1 - al) + col * al
            s = x.f.open(Q); s = np.clip(1.10 * s, 0, 1); return C * np.c_[(.40 + .60 * s) ** .80, .40 + .60 * s, (.40 + .60 * s) ** 1.08], h, np.full(len(Q), .55), np.ones(len(Q))
        return f
    ei = image(os.path.join(A, 'eyes', 'materials', q['eye'] + '_eye.png'))
    def eye(x):
        def f(Q, N):
            I = look_up(ei, x.f.uv(Q)); C = I[:, :3]; g = C @ [.3, .59, .11]; C = C * .38 + g[:, None] * .62; d = MP.unit_(Q - x.c); white = step(-d[:, 0], -.91, -.87); C = C * (white[:, None] * .98 + (1 - white[:, None]) * .74); s = np.clip(1.15 * x.f.open(Q), 0, 1); C = C * (.30 + .70 * s)[:, None]; spot = MP.unit_(np.array([[.945, .10, .24]])); C = C + (.75 * np.exp(-(np.linalg.norm(d - spot, axis=1) / .060) ** 2))[:, None]; return np.clip(C, 0, 1), np.zeros(len(Q)), np.full(len(Q), .2), np.ones(len(Q))
        return f
    class Near:          # the head, as far as the clothes' shade goes
        def at(s, X): X = X - o; a = np.linalg.norm((X - [-.045, 0, .035]) / [.098, .078, .105], axis=1); return np.minimum((a - 1) * .085, paint.seg(X, np.array([-.055, 0, -.07]), nk - o)[0] - .055)
    D = {x.name: skin(x) for x in P if x.name == 'head' or x.name[:4] == 'hand'}; D.update(eyeL=eye(by['eyeL']), eyeR=eye(by['eyeR']), top=lambda Q, N: paint.cloth(p, Q, N, 'top', J, M['top']), legs=lambda Q, N: paint.cloth(p, Q, N, 'legs', J, M['legs'])); [D.update({'shoe' + s: (lambda Q, N, s=s: paint.cloth(p, Q, N, 'shoes', J, M['shoe' + s]))}) for s in 'LR']
    C, N_, _ = MP.bake([(x, v, t, u, off, D[x.name]) for x, v, t, u, off in L], Hf, [by['top'], by['legs'], by['shoeL'], by['shoeR'], Near()]); d = os.path.join(HERE, 'pictures'); os.makedirs(d, exist_ok=True)
    nas = f.tree.ray_cast(Vector((.2, 0, EYE0[2] + .004)), Vector((-1., 0, 0)), .3)[0]; el = np.array([hv[b.joint['l-eye']].mean(0)]); z = V[(V[:, 1] > .066) & (V[:, 0] < .0) & (np.abs(V[:, 2] - EYE0[2]) < .03)]; ear = z[np.argmax(z[:, 2] - .6 * np.abs(z[:, 0] - np.percentile(z[:, 0], 75)))] if len(z) else np.array([-.03, .078, .03]); G = {6: np.array(nas)}; M['head'] = dict(V=G, lid=[dict(mid=EYE0)], ears=[np.array([ear[0] - .004, ear[1] - .006, EYE0[2] - .020]), np.array([ear[0] - .004, -ear[1] + .006, EYE0[2] - .020])])
    if p.get('glasses'): x, y, a, c = [int(w * MP.SIZE) for w in MP.PLACE['extra']]; C[y:y + c, x:x + a] = np.array(p['glasses']) / 255; N_[y:y + c, x:x + a] = (.5, .5, 1)
    MP.picture(C, os.path.join(d, '%s_%s_colour.jpg' % (name, how))); MP.picture(N_, os.path.join(d, '%s_%s_normal.jpg' % (name, how))); V, T, U, NN, W_ = MP.join_up(dict(p, _sit=sit), L, M, P)
    if hair: hair_picture(name, q, d); u = hair['uv']; key = np.c_[hair['f'].ravel(), np.round(u.reshape(-1, 2) * 16384)].astype(int); k, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); hair = dict(v=hair['v'][k[:, 0]], f=inv.reshape(-1, 3), uv=u.reshape(-1, 2)[i], n=hair['n'][k[:, 0]])
    say(name, how, len(T) + (len(hair['f']) if hair else 0), 'triangles', {k: int((W_ == k).sum()) for k in dict.fromkeys(W_.tolist())}, 'hair', len(hair['f']) if hair else 0); return dict(v=V, f=T, uv=U, n=NN, part=W_, hair=hair, J=J, p=p)
def hair_picture(name, q, d, size=1024):
    """the hair's picture in its colour; where there is no hair the colour of the nearest strand goes on, so that no dark edge shows"""
    from scipy.ndimage import distance_transform_edt
    I = np.asarray(Image.open(mh.colour_of(os.path.join(A, 'hair', q['hair'], q['hair'] + '.mhclo'))).convert('RGBA').resize((size, size), Image.LANCZOS), np.float32) / 255; C = tinted(I[..., :3].reshape(-1, 3), q.get('hairtint')).reshape(size, size, 3); a = I[..., 3]; k = distance_transform_edt(a < .5, return_distances=False, return_indices=True); C = np.where((a < .5)[..., None], C[k[0], k[1]], C); Image.fromarray((np.dstack([C, a]) * 255).round().astype('uint8'), 'RGBA').save(os.path.join(d, name + '_hair.png'), optimize=True)
WORK = os.environ.get('WORK', '/tmp/people2')
def keep(r, name, how):
    os.makedirs(WORK, exist_ok=True); J = r['J'] if how == 'sit' else body.standing(r['p']); m = dict(neck=J['neck'] + [.0, 0, .02], wristL=J['wrL'], wristR=J['wrR'], hips=J['hip'] + J['spine'] * .10, ankleL=J['anL'], ankleR=J['anR']); h = r['hair']; np.savez(os.path.join(WORK, '%s_%s.npz' % (name, how)), marks=json.dumps({k: np.round(v, 4).tolist() for k, v in m.items()}), J=json.dumps({k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in r['J'].items()}), **{k: r[k] for k in ('v', 'f', 'uv', 'n', 'part')}, **({'h' + k: h[k] for k in ('v', 'f', 'uv', 'n')} if h else {}))
if __name__ == '__main__':
    how = sys.argv[1]
    for n in sys.argv[2:] or list(people2.BY): r = make(n, how); keep(r, n, how); r = None
