"""The eight (job 42, second round): MakeHuman's bodies, skin, eyes, hair, clothes and shoes (all CC0, see mh.py), shaped, coloured, posed and made light by our own code.     Claude, 1 January 2027, for Project Bracknell.
    python make2.py make [names]     -> pictures/<name>_colour.jpg, _normal.jpg, <name>_hair.png and WORK/<name>.npz
    python make2.py pack             -> out/drivers.json.gz, out/walkers.json.gz, materials.json
One person is one light net in three positions: standing with the arms a little out (that is how he is made, and what the bones move), at ease, and at the wheel.  So one picture serves them all.
Python 3.11, pip install bpy "numpy<2" scipy Pillow;  MH_SRC, MH_ASSETS: see mh.py"""
import gzip, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
from kit import step, normals
from paint import N1, N2
import people2, mh, rig, body, make_people as MP
from rig import unit
from drape import drape
import player
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
say = MP.say; A = mh.ASSETS; SIZE = int(os.environ.get('SIZE', 2048)); WORK = os.environ.get('WORK', '/tmp/people2'); BIND = 20.; HANG = 13.; TILT = 20.          # BIND: degrees the arms are held out, HANG: how far they come down from there; TILT: how far the fingers point up along the wheel's rim
WANT = dict(head=1800, hair=1500, top=1500, legs=900, arms=380, shoes=260); MOST = 7000; FACTOR = 3e-4
SCALE = dict(head=2000, neck=1000, hand=1500, arm=900, top=1000, legs=900, shoes=520, eye=620)          # dots of a 2048 picture for one whole width of MakeHuman's own pictures
EYE0 = np.array([.027, 0, .026])          # the middle of the eyes in a head's own frame, as in ../face.py
# ---------------------------------------------------------------- nets
def net(V, F, T=None, FT=None):
    """a Blender net of these faces (three or four corners); every corner is kept, in its order"""
    F = np.asarray(F); fs = [f if f[3] >= 0 else f[:3] for f in F.tolist()]; bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('m'); m.from_pydata(np.asarray(V, float).tolist(), [], fs); m.polygons.foreach_set('use_smooth', [True] * len(fs))
    if T is not None: ft = np.array([x for f in [f if f[3] >= 0 else f[:3] for f in np.asarray(FT).tolist()] for x in f]); m.uv_layers.new().data.foreach_set('uv', np.asarray(T)[ft].astype(np.float32).ravel())
    o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o); return o
def read(o):
    """-> corners, triangles, UV for every corner of every triangle, the face each triangle came from"""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); n = len(e.vertices); v = np.empty(n * 3); e.vertices.foreach_get('co', v); k = len(e.loop_triangles); t = np.empty(k * 3, np.int32); e.loop_triangles.foreach_get('vertices', t); l = np.empty(k * 3, np.int32); e.loop_triangles.foreach_get('loops', l); p = np.empty(k, np.int32); e.loop_triangles.foreach_get('polygon_index', p); U = None
    if e.uv_layers: u = np.empty(len(e.loops) * 2); e.uv_layers[0].data.foreach_get('uv', u); U = u.reshape(-1, 2)[l].reshape(-1, 3, 2)
    return v.reshape(-1, 3), t.reshape(-1, 3), U, p
def finer(V, F, T, FT):
    """once divided, round (Catmull and Clark); always the same order for the same faces"""
    o = net(V, F, T, FT); d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1; d.uv_smooth = 'PRESERVE_BOUNDARIES'; v, t, u, p = read(o); F = np.asarray(F); who = np.repeat(np.arange(len(F)), np.where(F[:, 3] >= 0, 4, 3)); assert p.max() + 1 == len(who); return v, t, u, who[p]
def fewer(V, T, U, want, weight=None):
    """fewer triangles that keep their places on the picture; weight: small where the shape matters most"""
    o = net(V, np.c_[T, np.full(len(T), -1)]); m = o.data; m.uv_layers.new().data.foreach_set('uv', U.astype(np.float32).ravel()); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1., want / len(T))
    if weight is not None: g = o.vertex_groups.new(name='w'); q = np.round(np.clip(weight, 0, 1) * 100).astype(int); [g.add(np.flatnonzero(q == v).tolist(), v / 100., 'REPLACE') for v in np.unique(q)]; d.vertex_group = 'w'; d.vertex_group_factor = FACTOR
    return read(o)[:3]
def tidy(V, T): u, i = np.unique(T, return_inverse=True); return u, i.reshape(-1, 3)
def tree(V, T): return BVHTree.FromPolygons(np.asarray(V, float).tolist(), np.asarray(T).tolist(), all_triangles=True)
def unit_(q): return q / np.maximum(np.linalg.norm(q, axis=1), 1e-12)[:, None]
def bary(X, a, b, c): e, f, g = b - a, c - a, X - a; d00, d01, d11, d20, d21 = (e * e).sum(1), (e * f).sum(1), (f * f).sum(1), (g * e).sum(1), (g * f).sum(1); d = np.maximum(d00 * d11 - d01 * d01, 1e-18); w1 = (d11 * d20 - d01 * d21) / d; w2 = (d00 * d21 - d01 * d20) / d; return np.c_[1 - w1 - w2, w1, w2]
def nearest(Q, V, T):
    """for each point the nearest triangle and where in it"""
    B = tree(V, T); i = np.array([B.find_nearest(Vector(q))[2] for q in Q]); a, b, c = (V[T[i, k]] for k in range(3)); W = np.clip(bary(Q, a, b, c), 0, 1); return i, W / W.sum(1, keepdims=True)
def islands(F, n): f = np.where(F >= 0, F, F[:, :1]); return connected_components(coo_matrix((np.ones(len(f) * 3), (np.r_[f[:, 0], f[:, 1], f[:, 2]], np.r_[f[:, 1], f[:, 2], f[:, 3]])), (n, n)), directed=False)[1][f[:, 0]]
def tangents(V, T, U, N):
    """as Unreal and Blender agree on them (MikkTSpace) -> for every corner of every triangle the direction of the picture's x, and the hand"""
    o = net(V, np.c_[T, np.full(len(T), -1)]); m = o.data; m.uv_layers.new(name='UV').data.foreach_set('uv', U.astype(np.float32).ravel()); m.normals_split_custom_set_from_vertices(N.tolist()); m.calc_tangents(uvmap='UV'); n = len(m.loops); t = np.empty(n * 3); m.loops.foreach_get('tangent', t); s = np.empty(n); m.loops.foreach_get('bitangent_sign', s); return t.reshape(-1, 3, 3), s.reshape(-1, 3)
# ---------------------------------------------------------------- pictures
def image(path, size=None, grey=False):
    k = (path, size)
    if k not in image.seen: I = Image.open(path).convert('RGBA'); I = I if size is None or I.size[0] <= size else I.resize((size, size), Image.BOX); image.seen[k] = np.asarray(I, np.float32) / 255
    return image.seen[k]
image.seen = {}
def look_up(I, uv):
    """the colour of a picture at places 0 to 1, y up, softly"""
    h, w = I.shape[:2]; x = np.clip(uv[:, 0] * w - .5, 0, w - 1.001); y = np.clip((1 - uv[:, 1]) * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); a, b = (x - i)[:, None], (y - j)[:, None]; return (I[j, i] * (1 - a) + I[j, i + 1] * a) * (1 - b) + (I[j + 1, i] * (1 - a) + I[j + 1, i + 1] * a) * b
def tinted(C, t):
    if t is None: return C
    k, c, grey = t; g = C @ np.array([.30, .59, .11]); return np.clip((C * (1 - grey) + g[:, None] * grey) * k * np.array(c), 0, 1)
def shelves(R, wide=1.):
    """rectangles on shelves -> places, height used"""
    o = np.argsort(-R[:, 1]); P = np.zeros_like(R); x = y = h = 0.
    for i in o:
        if x + R[i, 0] > wide + 1e-9: y += h; x = h = 0.
        P[i] = x, y; x += R[i, 0]; h = max(h, R[i, 1])
    return P, y + h
RAYS = None
def openness(V, N, trees, far=.07, n=40):
    """how much of the sky each corner sees: 1 all, 0 nothing; trees: [(tree, how dense)]"""
    global RAYS
    if RAYS is None: k = np.arange(n) + .5; z = 1 - k / n * .96; a = np.pi * (1 + 5 ** .5) * k; r = np.sqrt(1 - z * z); RAYS = np.c_[r * np.cos(a), r * np.sin(a), z]
    out = np.ones(len(V)); t = np.where(np.abs(N[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]); t = unit_(np.cross(N, t)); b = np.cross(N, t); D = RAYS[None, :, 0, None] * t[:, None] + RAYS[None, :, 1, None] * b[:, None] + RAYS[None, :, 2, None] * N[:, None]; wz = RAYS[:, 2] ** .5; wz = wz / wz.sum()
    for i in range(len(V)):
        o = Vector(V[i] + N[i] * .0012); s = 0.
        for j in range(len(RAYS)):
            d = Vector(D[i, j]); k = 0.
            for B, dense in trees:
                h = B.ray_cast(o, d, far)
                if h[0] is not None: k = max(k, dense * (1 - h[3] / far) ** .6)
            s += wz[j] * k
        out[i] = 1 - s
    return out
def even(a, T, n=3):
    """each corner takes half of what its neighbours have"""
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); M = coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(a),) * 2).tocsr(); d = np.maximum(np.asarray(M.sum(1)).ravel(), 1)
    for _ in range(n): a = .4 * a + .6 * (M @ a) / d
    return a
# ---------------------------------------------------------------- hands
def onto(a, b): a, b = unit(a), unit(b); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def fingers(H, S, n, grip, rim=.0165, to_hub=None, ring=.180, tilt=0.):
    """the fingers of one hand round a wheel's rim, or hanging.  The hand's own frame: 0 the wrist, x along the fingers, y to the thumb, z out of its back.  to_hub: where the middle of the wheel lies, seen from this hand, because the rim is bent; tilt: how far the fingers point up along the rim -> {bone: (turn, from, to)} in that frame, where the rim runs, the frame"""
    names, W = S.names, S.W; R = rig.palm(S, n); o = S.head['wrist.' + n]; loc = lambda P: (P - o) @ R.T; P = loc(H.V); j = lambda k, i: loc(H.J['%s-finger-%d-%d' % (n.lower(), k, i)]); C = None; col = lambda b: W[:, S.id[b]]
    if grip: hard = col('wrist.' + n) + sum(col('metacarpal%d.%s' % (k, n)) for k in range(1, 5)); cx = np.mean([j(k, 1)[0] for k in (2, 3, 4, 5)]) - .006; m = (hard > .6) & (np.arange(len(P)) < H.b.nbody) & (np.abs(P[:, 0] - cx) < .011) & (np.abs(P[:, 1]) < .030); C = np.array([cx, 0., np.percentile(P[m, 2], 4) - rim - .0006])
    at = lambda y: C + np.array([np.tan(tilt) * y, 0, 0]) + (0 if to_hub is None else np.asarray(to_hub) * y * y / (2 * ring)); out = {}
    for k in range(1, 6):
        p = np.array([j(k, i) for i in (1, 2, 3, 4)]); L = np.linalg.norm(np.diff(p, axis=0), axis=1); q = [p[0]]; rad = []
        for i in (1, 2, 3): m = (col('finger%d-%d.%s' % (k, i, n)) > .7) & (np.arange(len(P)) < H.b.nbody); c, d = p[i - 1], unit(p[i] - p[i - 1]); v = P[m] - c; u = v @ d; e = v - u[:, None] * d; e = np.linalg.norm(e, axis=1) if k == 1 else -e[:, 2]; rad.append(np.percentile(e, 84 if k == 1 else 93) if m.any() else .008)          # how thick it is on the side of the rim
        rad = np.array([rad[0], (rad[0] + rad[1]) / 2, (rad[1] + rad[2]) / 2, rad[2] * .92])
        if k == 1 and grip:
            q.append(p[0] + L[0] * unit((.033, .0235, -.016)))
            for i, (ux, uz) in ((1, (-.985, .08)), (2, (-.99, -.10))): Cy = at(q[-1][1] + L[i] * .9); t = Cy[[0, 2]] + (rim + rad[i + 1] + .0006) * np.array([ux, uz]) / np.hypot(ux, uz); d = t - q[-1][[0, 2]]; l = np.linalg.norm(d); d = d * min(1, .92 * L[i] / l); q.append(q[-1] + [d[0], np.sqrt(L[i] ** 2 - d @ d), d[1]])
        elif k == 1: d = [unit(p[i + 1] - p[i]) for i in range(3)]; [q.append(q[-1] + L[i] * unit(d[i] * [1, .55, 1] + [.35, 0, -.20 - .12 * i])) for i in range(3)]
        else:
            if grip: bend = body.round_rim(p[0], L, rad * 1.02, most=(80, 105, 65), C=tuple(at(p[0][1])[[0, 2]]), Rr=rim + .0003)
            else: bend = np.radians([12 + 5 * k, 24 + 4 * k, 15 + 2 * k])
            a = 0.; dy = (p[1] - p[0])[1] / L[0] * (.35 if grip else .30)
            for i in range(3): a += bend[i]; q.append(q[-1] + L[i] * unit((np.cos(a), dy, -np.sin(a))))
        for i in range(3): out['finger%d-%d.%s' % (k, i + 1, n)] = (onto(p[i + 1] - p[i], q[i + 1] - q[i]), p[i], q[i])
    return out, C, R
def in_room(F, R, o, Hm, w):
    """the fingers' turns in the room: Hm: the hand's frame there, w: the wrist"""
    return {b: (Hm.T @ M @ R, Hm.T @ (q - M @ (p + R @ o)) + w) for b, (M, p, q) in F.items()}
# ---------------------------------------------------------------- what somebody has on
class Piece:
    """one piece of a person: a net of fours on the body at rest, what follows what, and its own picture"""
    def __init__(s, name, kind, V, F, T, FT, W): s.name, s.kind = name, kind; u, i = np.unique(np.where(F >= 0, F, F[:, :1]), return_inverse=True); m = np.full(len(V), -1); m[u] = np.arange(len(u)); s.V, s.W, s.F, s.T, s.FT = V[u], W[u], np.where(F >= 0, m[F], -1), T.copy(), FT; s.round = True
    def fine(s, how): return s.pose[how][s.ft]          # corners of the fine triangles
def hidden(path):
    """which corners of the body a thing covers"""
    out, on = [], False
    for l in open(path, encoding='utf-8', errors='ignore'):
        w = l.split()
        if w and w[0] == 'delete_verts': on = True; continue
        if on and w and w[0].isdigit():
            i = 0
            while i < len(w):
                if i + 2 < len(w) and w[i + 1] == '-': out += range(int(w[i]), int(w[i + 2]) + 1); i += 3
                else: out.append(int(w[i])); i += 1
    return np.array(out, int)
def cloth_path(n): return os.path.join(A, 'clothes', n, n + '.mhclo')
def edges_of(x):
    """the open edges of a net of fours: for each its corners in order"""
    F = x.F; e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]), 1); e = e[(e >= 0).all(1)]; u, c = np.unique(e, axis=0, return_counts=True); to = {}
    for a, b in u[c == 1]: to.setdefault(a, []).append(b); to.setdefault(b, []).append(a)
    out, left = [], set(to)
    while left:
        a = left.pop(); L = [a]
        while True:
            n = [b for b in to[L[-1]] if b in left]
            if not n: break
            left.discard(n[0]); L.append(n[0])
        out.append(np.array(L))
    return out
def neckline(x, H, S, tight):
    """the round neck of a T-shirt: no corners, closer to the neck, lying on the shoulders; remembers its edges for the ribbed band"""
    sh = S.head['upperarm01.L']; L = edges_of(x); neck = max((l for l in L if x.V[l, 2].mean() > sh[2] - .06 and abs(x.V[l, 1]).max() < .16), key=len); p0 = x.V[neck]; p = p0.copy()
    for _ in range(14): p = .5 * p + .25 * (np.roll(p, 1, 0) + np.roll(p, -1, 0))
    c = p.mean(0); p = c + (p - c) * tight * (np.linalg.norm(p0 - p0.mean(0), axis=1).mean() / np.linalg.norm(p - c, axis=1).mean()); d, i = cKDTree(p0).query(x.V); x.V = x.V + (p - p0)[i] * np.exp(-(d / .045) ** 2)[:, None]; F = mh.quads(H.b.F[H.b.body])[0]; B = tree(H.V[:H.b.nbody], F)
    for j in np.flatnonzero(d < .12):
        z = B.find_nearest(Vector(x.V[j]), .05)
        if z[0] is not None: n = np.array(z[1]); s = (x.V[j] - np.array(z[0])) @ n; x.V[j] += n * max(0., .0045 - s)
    fill = lambda l: np.concatenate([x.V[l] * (1 - k) + np.roll(x.V[l], -1, 0) * k for k in np.linspace(0, 1, 12, endpoint=False)]); x.rim = cKDTree(fill(neck)); x.hems = [cKDTree(fill(l)) for l in L if l is not neck]; x.mid = x.V[neck].mean(0)
def ironed(v, x, n, skin):
    """without the sharpest folds, which the thin net would only tear, and nowhere nearer to the skin than 4 mm.  skin: the body in that position (corners, triangles)"""
    if not n: return v
    M = rig.near(np.c_[x.ft, np.full(len(x.ft), -1)], len(v)); B = tree(*skin); nb = normals(*skin)
    for k in range(n + 2):
        if k < n: v = v + .55 * (M @ v - v); v = v - .50 * (M @ v - v)
        go = np.zeros_like(v)
        for j, q in enumerate(v):
            z = B.find_nearest(Vector(q), .03)
            if z[0] is not None: s = (Vector(q) - z[0]).dot(z[1]); go[j] = np.array(z[1]) * max(0., .0042 - s)
        v = v + go
    return v
def tucked(v, t, cloths, least=.0065):
    """skin that lies under cloth sinks a little there, so that the light net of the cloth can't cut through it"""
    n = normals(v, t); need = np.zeros(len(v))
    for j in range(len(v)):
        for B in cloths:
            z = B.ray_cast(Vector(v[j] - n[j] * .020), Vector(n[j]), .050)
            if z[0] is not None and z[1].dot(Vector(n[j])) > .2: need[j] = max(need[j], least - (z[3] - .020))
    return v - n * np.clip(need, 0, .016)[:, None]
def dressed(H, S, wear):
    """-> pieces of clothes, which corners of the body they cover"""
    P, hide = [], np.zeros(len(H.V), bool); waist = S.head['spine05'][2]
    for kind in ('top', 'legs', 'shoes'):
        w = wear[kind]
        if w is None: continue
        f = cloth_path(w['from']); V, T, F, FT = H.put_on(f); W = H.follow(f); hid = hidden(f); hid = hid if kind == 'shoes' or w.get('belt') else hid[(H.V[hid, 2] > waist) == (kind == 'top')]; hide[hid] = True; l = islands(F, len(V)); z = {k: (np.median(V[F[l == k]][..., 2]), (l == k).sum()) for k in np.unique(l)}
        if kind == 'shoes':
            for n, q in (('L', 1), ('R', -1)):
                k = V[np.where(F >= 0, F, F[:, :1])][..., 1].mean(1) * q > 0; x = Piece('shoe' + n, 'shoes', V, F[k], T, FT[k], W); x.look = w; x.sock = np.zeros(len(x.V), bool); i = islands(x.F, len(x.V))
                for c in np.unique(i):
                    v = np.unique(x.F[i == c])
                    if x.V[v, 2].max() > .17: x.sock[v] = True
                an = S.head['foot.' + n]; kn = S.head['lowerleg01.' + n]; d = unit(kn - an); r = x.V - an; u = (r @ d)[:, None] * d; x.V = np.where(x.sock[:, None], an + u + (r - u) * (1 - .22 * step(x.V[:, 2:3], .06, .13)), x.V); P.append(x)          # the sock goes up inside the trousers, closer to the leg
            continue
        low = np.array([z[k][0] < S.head['upperleg01.L'][2] * 1.02 for k in l]); k = np.ones(len(F), bool) if w.get('belt') else (low if kind == 'legs' else ~low); x = Piece(kind, kind, V, F[k], T, FT[k], W); x.look = w; x.comp = l[k]; x.fit = dict(arms=[(S.head['wrist.' + n], S.head['lowerarm01.' + n]) for n in 'LR'], hem=x.V[:, 2].min()); x.belt = w.get('belt', 0) * H.V[:H.b.nbody, 2].max(); w.get('neck') and neckline(x, H, S, w['neck']); P.append(x)          # belt: shirt and trousers in one net
    by = {x.name: x for x in P}
    # trousers go up inside what hangs over them; what lies far up in there is left out
    if 'legs' in by and 'top' in by:
        a, l = by['top'], by['legs']; B = tree(a.V, mh.quads(a.F)[0]); hem = np.percentile(a.V[np.unique(a.F)][:, 2], 1); up = np.flatnonzero(l.V[:, 2] > hem + .004); n = rig.normals4(l.V, l.F); d = np.zeros(len(l.V))
        for j in up:
            z = B.ray_cast(Vector(l.V[j] - n[j] * .045), Vector(n[j]), .050)          # from inside outwards: where the cloth over it lies
            if z[0] is not None: d[j] = max(0., .006 - (z[3] - .045))
        M = rig.near(l.F, len(l.V)); e = d.copy()
        for _ in range(4): e = np.maximum(d, .8 * (M @ e))
        l.V = l.V - n * e[:, None]; k = (l.V[l.F][..., 2].min(1) < hem + .075); l.F, l.FT, l.comp = l.F[k], l.FT[k], l.comp[k]
    # skin that lies under cloth isn't needed, and would come through
    b = H.b; F = b.F[b.body]; n = rig.normals4(H.V[:b.nbody], F); under = np.zeros(b.nbody, bool); T_ = [tree(x.V, mh.quads(x.F)[0]) for x in P if x.kind != 'shoes']; todo = np.flatnonzero(~hide[:b.nbody] & (H.V[:b.nbody, 2] < S.head['neck02'][2]))
    for j in todo: under[j] = any(B.ray_cast(Vector(H.V[j] - n[j] * .003), Vector(n[j]), .045)[0] is not None for B in T_)
    M = rig.near(F, b.nbody); free = ~(under | hide[:b.nbody])
    for _ in range(4): free = free | ((M @ free.astype(float)) > 1e-6)
    hide[:b.nbody] |= under & ~free; return P, hide
# ---------------------------------------------------------------- one person
def make(name):
    p = dict(people2.BY[name]); q = p['mh']; H = mh.Human(p); b = H.b; S = rig.Rig(H); E = (H.J['l-eye'] + H.J['r-eye']) / 2; nb = b.nbody; say(name, 'MakeHuman, height %.2f' % H.height); P, hide = dressed(H, S, p['wear'])
    # the skin that shows
    F, FT = b.F[b.body], b.FT[b.body]; k = ~hide[F].any(1); arm = {n: S.W[:, [i for i, x in enumerate(S.names) if x.endswith('.' + n) and x.startswith(('upperarm', 'lowerarm', 'wrist', 'metacarpal', 'finger', 'shoulder'))]].sum(1) for n in 'LR'}; on = {n: (arm[n][F] > .5).all(1) for n in 'LR'}; isl = islands(FT, len(b.T)); use = k & ~on['L'] & ~on['R'] & (H.V[F][..., 2].min(1) > S.head['spine02'][2] - .10)
    h = Piece('head', 'head', H.V, F[use], b.T, FT[use], S.W); h.isl = isl[use]; P.append(h)
    for n in 'LR':
        m = k & on[n]; x = Piece('hand' + n, 'arms', H.V, F[m], b.T, FT[m], S.W); x.isl = isl[m]
        if n == 'R': t = b.T[x.FT]; top_ = t[..., 1].mean(1) > .5; x.T = np.concatenate([b.T * [-1, 1] + [.761, 0], b.T * [-1, 1] + [1.124, 0]]); x.FT = x.FT + np.where(top_, 0, len(b.T))[:, None]          # the right arm uses the left one's picture
        P.append(x)
    ef = os.path.join(mh.SRC, 'eyes', 'low-poly', 'low-poly.mhclo'); V, T, F2, FT2 = H.put_on(ef); We = H.follow(ef)
    for n, s in (('eyeL', 1), ('eyeR', -1)): k = V[F2][..., 1].mean(1) * s > 0; x = Piece(n, 'eye', V, F2[k], T, FT2[k], We); x.c = x.V.mean(0); P.append(x)
    by = {x.name: x for x in P}
    # three positions: as he is made, at ease, at the wheel
    pose, way = {}, {}; way['bind'] = rig.standing(S, BIND); i_ = people2.P.index(next(z for z in people2.P if z['name'] == name)); way['idle'] = rig.idle(S, 1 if i_ % 2 else -1, (8, -6, 5, -8)[i_ % 4], ((8., 10.), (10., 8.))[i_ % 2], ((17., 11.), (12., 19.))[i_ % 2]); G = {n: fingers(H, S, n, True) for n in 'LR'}; ps = dict(p, grip=G['L'][1] + [0, .004, 0], tilt=np.radians(TILT)); J = body.sitting(ps); J['elbow'] = p.get('elbow', .30); way['sit'] = rig.seated(S, J)
    for how, (turn, shift, K) in way.items():
        fix = {}
        for n in 'LR': sit = how == 'sit'; Fi, _, R = fingers(H, S, n, True, to_hub=J['hand' + n] @ -unit(J['rim' + n]), tilt=np.radians(TILT)) if sit else fingers(H, S, n, False); fix.update(in_room(Fi, R, S.head['wrist.' + n], J['hand' + n] if sit else K['frame' + n], K['wr' + n]))
        pose[how] = S.go(turn, shift, fix)
    for x in P:
        x.pose = {}
        for how in ('rest', 'bind', 'idle', 'sit'):
            v = x.V if how == 'rest' else rig.skin(x.V, x.W, *pose[how][:2])
            if how != 'rest' and x.kind != 'eye': v = rig.mush(x.V, v, x.F, 10 if x.kind in ('arms', 'shoes') else 16)
            if x.round: v, x.ft, x.fu, x.ff = finer(v, x.F, x.T, x.FT)
            else: v, x.ft, x.fu, x.ff = read(net(v, x.F, x.T, x.FT))
            x.pose[how] = v
        nw = x.W.shape[1]; x.fw = np.zeros((len(x.pose['rest']), nw), np.float32); x.fw[:len(x.V)] = x.W          # the first corners of the fine net are the coarse ones; the rest lie between: take the nearest
        if len(x.fw) > len(x.V): i, w = nearest(x.pose['rest'][len(x.V):], x.V, mh.quads(x.F)[0]); c = mh.quads(x.F)[0][i]; x.fw[len(x.V):] = (x.W[c] * w[..., None]).sum(1)
    for x in P:          # plain cloth falls by itself; where creases are painted it goes with the body
        w = getattr(x, 'look', {}).get('drape')
        if not w: continue
        u = [by['legs']] if x.name == 'top' and 'legs' in by else []; x.draped = True; body_ = lambda how: (rig.skin(H.V[:b.nbody], S.W[:b.nbody], *pose[how][:2]), mh.quads(b.F[b.body])[0]); x.pose['bind'] = ironed(drape(x, H, S, *way['bind'][:2], w['as'], under=u, ease=w.get('ease', 0), grip=w.get('grip', .18)), x, w.get('iron', 0), body_('bind')); x.pose['sit'] = ironed(drape(x, H, S, *way['sit'][:2], w['as'], under=u, ease=w.get('ease', 0), grip=w.get('grip', .18), cuffs=True, move=40, steps=16), x, w.get('iron', 0), body_('sit')) if w.get('sit', 1) else ironed(x.pose['sit'], x, 2, body_('sit')); x.draped = bool(w.get('sit', 1)); (A0, t0), (A1, t1) = pose['bind'][:2], pose['idle'][:2]; Rb = np.einsum('bij,bkj->bik', A1, A0); x.pose['idle'] = rig.skin(x.pose['bind'], x.fw, Rb, t1 - np.einsum('bij,bj->bi', Rb, t0))
    if p['wear'].get('hood'):
        for x in hooded(p, S, pose, by): P.append(x); by[x.name] = x
    if 'legs' in by:
        a, l = by['top'], by['legs']; hem = a.pose['rest'][:, 2].min(); J_ = np.flatnonzero(a.pose['rest'][:, 2] < hem + .16); Mn = rig.near(np.c_[a.ft, np.full(len(a.ft), -1)], len(a.pose['rest']))
        for how in ('bind', 'idle', 'sit'):
            for _ in range(2):
                v = a.pose[how]; B = tree(l.pose[how], l.ft); d = np.zeros_like(v)
                for j in J_:
                    z = B.find_nearest(Vector(v[j]), .07)
                    if z[0] is not None: s = (Vector(v[j]) - z[0]).dot(z[1]); d[j] = np.array(z[1]) * max(0., .0045 - s) if s > -.05 else 0
                e = d.copy()
                for _ in range(5): m = .85 * (Mn @ e); k = np.linalg.norm(m, axis=1) > np.linalg.norm(d, axis=1); e = np.where(k[:, None], m, d)
                a.pose[how] = v + e
    for how in ('bind', 'idle'):
        low = min(by['shoe' + n].pose[how][:, 2].min() for n in 'LR')
        for x in P: x.pose[how] = x.pose[how] - [0, 0, low]
        pose[how] = (pose[how][0], pose[how][1] - [0, 0, low], {k: v - [0, 0, low] for k, v in pose[how][2].items()}, pose[how][3])
    say('   posed; the soles were %.0f mm under the feet' % (-low * 1e3))
    # what nobody can see of the head: the pocket of the mouth, the backs of the eyes' holes
    B = tree(h.pose['rest'], h.ft); c = h.pose['rest'][h.ft].mean(1); n_ = unit_(np.cross(*(h.pose['rest'][h.ft[:, i]] - h.pose['rest'][h.ft[:, 0]] for i in (1, 2)))); r = c - E + EYE0; near = (r[:, 0] > .02) & (np.abs(r[:, 1]) < .06) & (r[:, 2] > -.10) & (r[:, 2] < .06); seen = np.ones(len(c), bool); kk = np.arange(60) + .5; z = 1 - kk / 60; a = np.pi * (1 + 5 ** .5) * kk; D = np.c_[z, np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a)]
    for i in np.flatnonzero(near): u = D[(D @ n_[i]) > .08]; seen[i] = any(B.ray_cast(Vector(c[i] + n_[i] * .0004), Vector(d), .2)[0] is None for d in u)
    gone = {i for i in np.unique(h.isl) if seen[h.isl[h.ff] == i].mean() < .30}; h.keep = seen & ~np.isin(h.isl[h.ff], list(gone))
    for x in P:
        if x is not h: x.keep = np.ones(len(x.ft), bool)
        if x.kind == 'eye': c = x.pose['rest'][x.ft].mean(1); x.keep = unit_(c - x.c)[:, 0] > .10
    # every island of MakeHuman's pictures gets its place on the one picture
    I = []
    for x in P:
        f = x.ff[x.keep]; l = islands(x.FT, len(x.T))[x.ff]; x.il = l
        for i in np.unique(l[x.keep]):
            u = x.fu[x.keep & (l == i)].reshape(-1, 2); lo, hi = u.min(0), u.max(0); kind = x.kind if x.kind != 'head' or lo[0] > .6 else 'neck'; kind = ('hand' if hi[1] < .4 else 'arm') if x.kind == 'arms' else kind; key = getattr(x, 'look', {}).get('from', '') + (x.kind if x.kind != 'eye' else x.name); j = next((j for j, (a, c, _, k) in enumerate(I) if k == key and np.abs(np.r_[a - lo, c - hi]).max() < .012), None)
            if j is None: j = len(I); I.append([lo, hi, SCALE[kind] * (getattr(x, 'look', {}).get('big', 1.)), key]); x.__dict__.setdefault('own', set()).add(j)
            x.__dict__.setdefault('place', {})[i] = j
    lo, hi = np.array([i[0] for i in I]), np.array([i[1] for i in I]); sc = np.array([i[2] for i in I]) / 2048.; pad = 5 / 2048.
    for g in np.geomspace(1.6, .3, 120):
        R_ = (hi - lo) * (sc * g)[:, None] + 2 * pad; X, top_ = shelves(R_)
        if top_ <= 1 and R_[:, 0].max() <= 1: break
    say('   %d islands, %.2f of the size asked for' % (len(I), g))
    for x in P: i = np.array([x.place.get(k, 0) for k in x.il]); x.mine = np.isin(i, list(x.__dict__.get('own', ()))); x.au = (x.fu - lo[i][:, None]) * (sc[i] * g)[:, None, None] + (X[i] + pad)[:, None]
    # hair at rest, and how much sky every place sees
    hair = None; sk = image(os.path.join(A, 'skins', 'textures', q['skin']))
    if q.get('hair'): hair = comb(H, S, p, P, E)
    if q.get('curls'):
        hr = h.pose['rest']; cap, rib, c0, nc = player.curls(hr, h.ft[h.keep], normals(hr, h.ft), E, **q['curls']); cv, cf, cu = fewer(*cap, 1500); cn = normals(cv, cf); hair = dict(v=np.r_[cv, rib[0]], f=np.r_[cf, rib[1] + len(cv)], uv=np.r_[cu, rib[2]], n=np.r_[unit_(.6 * unit_(cv - E - c0) + .4 * cn), rib[3]], keep=1); d = os.path.join(HERE, 'pictures'); os.makedirs(d, exist_ok=True); f_ = os.path.join(d, people2.hair_of(name) + '_hair.png'); CURL[name] = player.curl_picture(f_) if name == people2.hair_of(name) or not os.path.isfile(f_) else 0; say('   %d curls, %d triangles' % (nc, len(hair['f'])))
    for x in P: v = x.pose['bind']; x.nb = normals(v, x.ft)
    clothes = [x for x in P if x.kind in ('top', 'legs')]; T_ = {x.name: tree(x.pose['bind'], x.ft) for x in P}; hb = None
    if hair: hA, ht = pose['bind'][0][S.id['head']], pose['bind'][1][S.id['head']]; hb = tree(hair['v'] @ hA.T + ht, hair['f'])
    for x in P:
        if x.kind == 'shoes': x.ao = np.ones(len(x.pose['bind'])); continue
        if x.kind in ('top', 'legs'):
            k = len(x.V); o = np.ones(len(x.pose['bind'])); o[:k] = openness(x.pose['bind'][:k], x.nb[:k], [(T_[y.name], 1.) for y in clothes + [by['handL'], by['handR']]], .09)
            if len(o) > k: i, w = nearest(x.pose['rest'][k:], x.V, mh.quads(x.F)[0]); o[k:] = (o[mh.quads(x.F)[0][i]] * w).sum(1)
            x.ao = even(o, x.ft, 3); continue
        sh = [(T_[x.name], 1.), (T_['top'], 1.)] + ([(hb, .40)] if hb and x.kind != 'arms' else []) + ([(T_['head'], 1.)] if x.kind == 'eye' else []); x.ao = even(openness(x.pose['bind'], x.nb, sh), x.ft, 9 if x.kind == 'head' else 1)
    say('   shade')
    # the light net, laid over the one he was made with
    glass = 332 if p.get('glasses') else 0; want = dict(dict(WANT, hair=WANT['hair'] - glass), **p.get('want', {})); L = []
    for x in P:
        v, t, uu = x.pose['bind'], x.ft[x.keep], x.au[x.keep]; u_, t = tidy(v, t); v = v[u_]; rest = x.pose['rest'][u_]; w = None; kind = x.kind
        if kind == 'eye': nv, nt, nu = (lambda o: read(o)[:3])(net(x.V, x.F, x.T, x.FT)); c = nv[nt].mean(1); k = unit_(c - x.c)[:, 0] > .16; i_ = np.unique(nt[k]); m = np.full(len(nv), -1); m[i_] = np.arange(len(i_)); pl = list(x.place.values())[0]; nu = (nu[k] - lo[pl]) * (sc[pl] * g) + X[pl] + pad; V_ = nv[i_]; i, w = nearest(V_, x.pose['rest'], x.ft); L.append((x, V_ @ pose['bind'][0][S.id['head']].T + pose['bind'][1][S.id['head']], m[nt[k]], nu, i, w)); continue
        if kind == 'head':
            r = rest - E + EYE0; w = np.clip(.34 + .45 * step(-r[:, 0], -.03, .03) + .25 * step(r[:, 2], .07, .10) + .25 * step(-r[:, 2], .10, .13), 0, .9); ec = abs(by['eyeL'].c[1] - E[1]); fr = r[:, 0] > .015; ey = np.hypot(np.abs(r[:, 1]) - ec, r[:, 2] - EYE0[2]); w = np.where(fr & (ey < .022), .11, w); w = np.where(fr & (np.hypot((np.abs(r[:, 1]) - ec) * .75, (r[:, 2] - EYE0[2]) * 1.15) < .0125), .035, w); mo = np.hypot(r[:, 1] * .62, r[:, 2] + .045); w = np.where(fr & (mo < .018), .17, w); w = np.where((np.abs(r[:, 1]) > .068) & (r[:, 0] < .01) & (np.abs(r[:, 2] - .005) < .045), .42, w); n = want['head']
        elif kind == 'arms': s_ = x.name[-1]; d = np.linalg.norm(rest - S.head['wrist.' + s_], axis=1); long_ = (rest[:, 2].max() - S.head['wrist.' + s_][2]) > .12; w = np.where(d > .045, np.where(rest @ unit(S.head['finger3-1.' + s_] - S.head['wrist.' + s_]) > S.head['wrist.' + s_] @ unit(S.head['finger3-1.' + s_] - S.head['wrist.' + s_]), .2, .85), .7); n = want['arms'] + 90 * long_
        elif kind == 'shoes': n = want['shoes']
        else:
            w = np.full(len(rest), .8)          # finer where it bends, and at collar, cuffs and hem
            for j, r_ in (('lowerarm01.L', .10), ('lowerarm01.R', .10), ('upperarm01.L', .11), ('upperarm01.R', .11), ('lowerleg01.L', .11), ('lowerleg01.R', .11), ('upperleg01.L', .12), ('upperleg01.R', .12)): w = np.minimum(w, .30 + .5 * step(np.linalg.norm(rest - S.head[j], axis=1), r_ * .5, r_))
            e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); k, cn = np.unique(e, axis=0, return_counts=True); edge = np.zeros(len(rest), bool); edge[k[cn == 1].ravel()] = True; w = np.where(edge, .22, w); fn = unit_(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])); s_ = np.zeros((len(v), 3)); cnt = np.zeros(len(v)); [(np.add.at(s_, t[:, j_], fn), np.add.at(cnt, t[:, j_], 1)) for j_ in range(3)]; bent = np.linalg.norm(s_, axis=1) / np.maximum(cnt, 1); w = np.where(bent < .86, np.minimum(w, .28), w); n = int((want[x.name if x.name in want else kind] + (want['legs'] if getattr(x, 'belt', 0) else 0)) * x.look.get('fine', 1.))
        nv, nt, nu = fewer(v, t, uu, n, w); i, bw = nearest(nv, x.pose['bind'], x.ft); nu = np.clip(nu, .0005, .9995)
        gn = np.cross(nv[nt[:, 1]] - nv[nt[:, 0]], nv[nt[:, 2]] - nv[nt[:, 0]]); ar = np.linalg.norm(gn, axis=1); fn = normals(x.pose['bind'], x.ft); c = nv[nt].mean(1); ic, wc = nearest(c, x.pose['bind'], x.ft); to = unit_((fn[x.ft[ic]] * wc[..., None]).sum(1)) + unit_((fn[x.ft[i]] * bw[..., None]).sum(1)[nt].mean(1)); back = (gn * to).sum(1) < 0; nt[back] = nt[back][:, ::-1]; nu[back] = nu[back][:, ::-1]; ok = ar > 1e-9; nt, nu = nt[ok], nu[ok]          # a sliver that was turned over when the net got lighter looks out again
        L.append((x, nv, nt, nu, i, bw))
    # the picture
    skin = painter(H, S, p, h, E, hair, sk); C = np.zeros((SIZE, SIZE, 3), np.float32); full = np.zeros((SIZE, SIZE), bool); dots = {}
    for x in P:
        k = np.flatnonzero(x.keep & x.mine)          # the right arm and the right shoe share the left ones' picture
        if not len(k): continue
        I_, J_, K_, W_ = MP.raster(x.au[k], SIZE); t = k[K_]; f = x.ft[t]; uv = (x.fu[t] * W_[..., None]).sum(1); ao = (x.ao[f] * W_).sum(1); Pr = (x.pose['rest'][f] * W_[..., None]).sum(1); nr = None
        if x.kind in ('head', 'arms'): c, nr = skin(x, uv, Pr, unit_((normals(x.pose['rest'], x.ft)[f] * W_[..., None]).sum(1)), f, W_); s = .46 + .54 * np.clip(1.10 * ao, 0, 1); c = c * np.c_[s ** .92, s, s ** 1.03]
        elif x.kind == 'eye': c = eye(x, q, uv, Pr, ao)
        else: c, nr = fabric(x, uv, Pr, t); s = np.clip(ao * 1.08, 0, 1); c = c * (.42 + .58 * s)[:, None]
        C[J_, I_] = np.clip(c, 0, 1); full[J_, I_] = True; dots[x.name] = (I_, J_, W_, t, nr)
    k0 = distance_transform_edt(~full, return_distances=False, return_indices=True); C = C[k0[0], k0[1]]
    def relief(how):
        """the picture of the relief for one position: what the fine net has and the light one hasn't"""
        M = np.zeros((SIZE, SIZE, 3), np.float32); Q = np.zeros((SIZE, SIZE, 3), np.float32); have = np.zeros((SIZE, SIZE), bool)
        for x in P:
            if x.name not in dots: continue
            I_, J_, W_, t, nr = dots[x.name]; f = x.ft[t]; nb = normals(x.pose[how], x.ft); N = unit_((nb[f] * W_[..., None]).sum(1))
            if nr is not None: tn, hs = tangents(x.pose[how], x.ft, x.fu, nb); tt = (tn[t] * W_[..., None]).sum(1); bb = np.cross(N, tt) * hs[t][:, :1]; N = unit_(tt * nr[:, :1] + bb * nr[:, 1:2] + N * nr[:, 2:])
            M[J_, I_] = N
        M = M[k0[0], k0[1]]
        for x, v, t, u, i, bw in L:
            k = np.flatnonzero(x.mine[i[t[:, 0]]])
            if not len(k): continue
            v = v if how == 'bind' else (x.pose[how][x.ft[i]] * bw[..., None]).sum(1); n = normals(v, t); tn, hs = tangents(v, t, u, n); I_, J_, K_, W_ = MP.raster(u[k], SIZE); K_ = k[K_]; nn = (n[t[K_]] * W_[..., None]).sum(1); tt = (tn[K_] * W_[..., None]).sum(1); bb = np.cross(nn, tt) * hs[K_][:, :1]; m = M[J_, I_]; G_ = np.stack([tt, bb, nn], 2); d = np.linalg.det(G_); ok = np.abs(d) > 1e-3; z = np.tile([0, 0, 1.], (len(m), 1)); z[ok] = np.linalg.solve(G_[ok], m[ok][..., None])[..., 0]; z[(m * unit_(nn)).sum(1) < .25] = (0, 0, 1); z[:, 2] = np.maximum(z[:, 2], .12); z = unit_(z); Q[J_, I_] = np.c_[z[:, 0] * .5 + .5, .5 - z[:, 1] * .5, z[:, 2] * .5 + .5]; have[J_, I_] = True          # green down, as Unreal wants it
        k_ = distance_transform_edt(~have, return_distances=False, return_indices=True); return Q[k_[0], k_[1]], k_, have
    Q, k_, have = relief('bind'); ex = None; draped = any(getattr(x, 'draped', 0) for x in P); Q2 = relief('sit')[0] if draped else None
    if p.get('glasses'): free = distance_transform_edt(~full & ~have); j, i = np.unravel_index(np.argmax(free), free.shape); r = int(min(12, free[j, i] - 2)); C[j - r:j + r, i - r:i + r] = np.array(p['glasses']) / 255; Q[j - r:j + r, i - r:i + r] = (.5, .5, 1)
    if p.get('glasses') and draped: Q2[j - r:j + r, i - r:i + r] = (.5, .5, 1)
    if p.get('glasses'): ex = ((i + .5) / SIZE, (j + .5) / SIZE); ex2 = ((i - r / 2 + .5) / SIZE, (j + .5) / SIZE); C[j - r:j + r, i - r:i] = np.array(p.get('halfrim', p['glasses'])) / 255; ex = ((i + r / 2 + .5) / SIZE, (j + .5) / SIZE)
    d = os.path.join(HERE, 'pictures'); os.makedirs(d, exist_ok=True); W3 = np.zeros((SIZE, SIZE, 3), np.float32); W3[..., 1] = .6
    for x, v, t, u, i, bw in L:
        k = np.flatnonzero(x.mine[i[t[:, 0]]])
        if not len(k): continue
        I_, J_, K_, _ = MP.raster(u[k], SIZE); c = C[J_, I_]; g = c @ [.3, .59, .11]; r = dict(head=.60, arms=.60, eye=.12, shoes=.45, top=.85, legs=.88)[x.kind]; r = np.full(len(c), r)
        if x.kind == 'head': r = np.where((c[:, 0] - c[:, 1] > .22) & (g > .2), .40, r); r = r + (.84 - r) * (1 - step(g, .10, .20))          # lips shine a little, hair painted on the skin doesn't

        below = (rest_z(x, i, bw, t)[k[K_]] < x.belt) if getattr(x, 'belt', 0) else np.zeros(len(c), bool); top_ = (x.kind == 'top') & ~below; W3[J_, I_] = np.c_[top_ & ~under_jacket(x, i, t)[k[K_]], r, (x.kind == 'legs') | below]
    W3 = W3[k_[0], k_[1]]; Image.fromarray((np.clip(W3[::-1], 0, 1) * 255).round().astype('uint8')).resize((SIZE // 2,) * 2, Image.BOX).save(os.path.join(d, name + '_extra.jpg'), quality=90); MP.picture(C, os.path.join(d, name + '_colour.jpg')); MP.picture(Q, os.path.join(d, name + '_normal.jpg')); say('   painted')
    f_ = os.path.join(d, name + '_sit_normal.jpg'); MP.picture(Q2, f_) if draped else (os.path.isfile(f_) and os.remove(f_))
    # all together: one net, three positions, what follows which bone
    O = pose['bind'][2]; out = {k: [] for k in KEYS}; n0 = 0; f15 = fifteen(S)
    at = lambda how, x, v, i, bw: v if how == 'bind' else (x.pose[how][x.ft[i]] * bw[..., None]).sum(1); cloths_ = [[tree(at(how, x, v, i, bw), t) for x, v, t, u, i, bw in L if x.kind == 'top'] for how in ('bind', 'sit', 'idle')]
    for x, v, t, u, i, bw in L:
        c = x.ft[i]; s, e = ((x.pose[how][c] * bw[..., None]).sum(1) for how in ('sit', 'idle')); s = MP.off_rim(s) if x.kind == 'arms' else s; w = (x.fw[c] * bw[..., None]).sum(1) @ f15; name_ = (x.name if x.name in PARTS else 'top') if not getattr(x, 'belt', 0) else np.where((x.pose['rest'][c] * bw[..., None]).sum(1)[t][..., 2].mean(1) > x.belt, 'top', 'legs'); ns = [normals(z, t) for z in (v, s, e)]; (v, s, e) = (tucked(z, t, cl, .0065 if x.kind == 'arms' else .0045) for z, cl in zip((v, s, e), cloths_)) if x.kind in ('arms', 'head') else (v, s, e); add(out, name_, (v, s, e), ns, t, u, w)
    hA, ht = [pose[k][0][S.id['head']] for k in ('bind', 'sit', 'idle')], [pose[k][1][S.id['head']] for k in ('bind', 'sit', 'idle')]; top = by['top']
    if p.get('glasses'): v, t, pale = glasses(p, H, S, E, h); v = v + E - EYE0; n = normals(v, t); add(out, 'glasses', [v @ A_.T + t_ for A_, t_ in zip(hA, ht)], [n @ A_.T for A_ in hA], t, np.where(pale[:, None, None], np.array(ex2), np.array(ex)) * np.ones((len(t), 3, 1)), np.tile(np.eye(15)[2], (len(v), 1)))
    Z = {k: np.concatenate(out[k]) for k in KEYS if k != 'part'}; Z['part'] = np.array(out['part']); hz = {}
    if hair:
        hv, hf, hu = (hair['v'], hair['f'], hair['uv']) if hair.get('keep') else fewer(hair['v'], hair['f'], hair['uv'], min(want['hair'], p.get('most', MOST) - 20 - len(Z['f'])), 1 - .70 * step((hair['v'] - E + EYE0)[:, 2], .035, .085)); w = np.zeros((len(hv), 15)); nk = O['neck01'][2]; hz = {}
        long_ = np.flatnonzero((hv[:, 2] < S.head['neck02'][2]) & (hv[:, 0] < S.head['neck02'][0] + .03)) if hair['v'][:, 2].min() < S.head['neck01'][2] - .04 else []
        for how, i in (('bind', 0), ('sit', 1), ('idle', 2)):
            v = hv @ hA[i].T + ht[i]; TT = tree(top.pose[how], top.ft)
            for _ in range(3):          # long hair lies on the back of what is worn
                for j in long_:
                    x = v[j]
                    z = TT.find_nearest(Vector(x), .07)
                    if z[0] is not None and (Vector(x) - z[0]).dot(z[1]) < .007: v[j] = np.array(z[0]) + np.array(z[1]) * .0078
            hz[how] = v
        t_ = step(hz['bind'][:, 2], nk - .01, nk + .07); w[:, 2] = t_; w[:, 1] = 1 - t_; o2 = {k: [] for k in KEYS}; c0 = E - EYE0 + [-.045, 0, .030]; ro = hv - c0; ro[:, 2] = np.where(ro[:, 2] < 0, ro[:, 2] * .15, ro[:, 2]); ro = unit_(ro); hn = [unit_(.75 * ro @ hA[i].T + .25 * normals(hz[k_], hf)) if not hair.get('keep') else hair['n'] @ hA[i].T for i, k_ in enumerate(('bind', 'sit', 'idle'))]; add(o2, 'hair', (hz['bind'], hz['sit'], hz['idle']), hn, hf, hu, w); hz = {'h' + k: np.concatenate(o2[k]) for k in KEYS if k != 'part'}; None if hair.get('keep') else hair_picture(name, q, d)
    Jw = bones_for_walk(S, pose['bind'], by, p, H); mk = lambda O_, sit: dict(neck=(O_['neck01'] + [0, 0, .03]).tolist(), wristL=O_['wrist.L'].tolist(), wristR=O_['wrist.R'].tolist(), hips=(O_['spine05'] + [0, 0, .03]).tolist(), ankleL=O_['foot.L'].tolist(), ankleR=O_['foot.R'].tolist()); Os = pose['sit'][2]; Oe = pose['idle'][2]
    os.makedirs(WORK, exist_ok=True); np.savez(os.path.join(WORK, name + '.npz'), J=json.dumps({k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in Jw.items()}), marks=json.dumps(mk(Oe, 0)), marks_sit=json.dumps(mk(Os, 1)), own_sit=int(draped), **Z, **hz); cn = {k: int((Z['part'] == k).sum()) for k in dict.fromkeys(Z['part'].tolist())}; say(name, len(Z['f']) + len(hz.get('hf', [])), 'triangles', cn, 'hair', len(hz.get('hf', [])))
def rest_z(x, i, bw, t): return (x.pose['rest'][x.ft[i]] * bw[..., None]).sum(1)[t][..., 2].mean(1)
def under_jacket(x, i, t):
    """faces of what is worn below the jacket, and of a shirt and a tie: they keep their colour"""
    return np.isin(x.comp[x.ff[i[t[:, 0]]]], getattr(x, 'below', [])) if x.kind == 'top' else np.zeros(len(t), bool)
KEYS = ('v', 's', 'e', 'n', 'm', 'g', 'f', 'uv', 'w', 'part')          # corners as made, at the wheel, at ease; the same for which way they look
def carried(name, v, t, S, pose, bone, top, want, look):
    """a piece that is made in the standing position and goes with one bone"""
    v, t = MP.thinner(v, t, want) if want < len(t) else (v, t); u = player.ring_uv(v, t, top.nk, top.ax) .reshape(-1, 2); T, FT = np.unique(np.round(u, 5), axis=0, return_inverse=True); x = Piece(name, 'top', v, np.c_[t, np.full(len(t), -1)], T, np.c_[FT.reshape(-1, 3), np.full(len(t), -1)], np.tile(np.eye(len(S.names))[S.id[bone]], (len(v), 1))); x.round = False; x.look = look; x.comp = np.zeros(len(t), int); x.draped = True; x.pose = {}; b = S.id[bone]; A0, t0 = pose['bind'][0][b], pose['bind'][1][b]; r = (x.V - t0) @ A0; x.pose['bind'] = x.V; x.V = r; x.pose['rest'] = r
    for how in ('idle', 'sit'):
        A1, t1 = pose[how][0][b], pose[how][1][b]; w = r @ A1.T + t1; B = tree(top.pose[how], top.ft); d = np.zeros_like(w)
        for j, q in enumerate(w):
            z = B.find_nearest(Vector(q), .05)
            if z[0] is not None: s = (Vector(q) - z[0]).dot(z[1]); d[j] = np.array(z[1]) * max(0., look.get('over', .003) - s) if s > -.03 else 0
        M = rig.near(x.F, len(w)); e = d.copy()
        for _ in range(8): m = .88 * (M @ e); k = np.linalg.norm(m, axis=1) > np.linalg.norm(d, axis=1); e = np.where(k[:, None], m, d)
        x.pose[how] = w + e
        if look.get('lies'):          # where it touches the cloth under it when he stands, it goes on touching it; the rest gives way softly
            v0 = x.pose['bind']; i, bw = nearest(v0, top.pose['bind'], top.ft); c = top.ft[i]; n0, n1 = (normals(top.pose[q], top.ft) for q in ('bind', how)); foot = (top.pose['bind'][c] * bw[..., None]).sum(1); a0 = unit_((n0[c] * bw[..., None]).sum(1)); off = ((v0 - foot) * a0).sum(1); near_ = (np.linalg.norm(v0 - foot, axis=1) < .016); goal = (top.pose[how][c] * bw[..., None]).sum(1) + unit_((n1[c] * bw[..., None]).sum(1)) * np.maximum(off, .002)[:, None]; go = np.where(near_[:, None], goal - w, 0.)
            for _ in range(400): go = np.where(near_[:, None], goal - w, M @ go)
            for _ in range(6): go = .5 * go + .5 * (M @ go)
            x.pose[how] = w + go
    _, x.ft, x.fu, x.ff = read(net(x.V, x.F, x.T, x.FT)); x.fw = x.W.astype(np.float32); return x
def hooded(p, S, pose, by):
    O, top = pose['bind'][2], by['top']; top.nk, top.ax = O['neck01'], unit(O['neck03'] - O['neck01']); nk = O['neck01'] + [.004, 0, .004]; ax = unit(O['neck03'] - O['neck01']); B = tree(top.pose['bind'], top.ft); v, t = player.hood(nk, ax, B); v, t = MP.biggest(v, t, .05); M = rig.near(np.c_[t, np.full(len(t), -1)], len(v)); f = p['wear']['top']['flat']
    for _ in range(14): v = v + .55 * (M @ v - v); v = v - .565 * (M @ v - v)          # no steps from the grid it was made on
    out = [carried('hood', v, t, S, pose, 'spine01', top, 5200, dict(flat=f, knit=1, over=.002, lies=1))]
    # the edge of the collar, in order
    e = np.sort(np.concatenate([top.ft[:, [0, 1]], top.ft[:, [1, 2]], top.ft[:, [2, 0]]]), 1); k, c = np.unique(e, axis=0, return_counts=True); k = k[c == 1]; r = top.pose['rest']; k = k[(r[k][..., 2].mean(1) > S.head['upperarm01.L'][2] - .02) & (np.abs(r[k][..., 1]).max(1) < .13)]; to = {}
    for a, b in k.tolist(): to.setdefault(a, []).append(b); to.setdefault(b, []).append(a)
    a = k[0, 0]; loop = [a]
    while True:
        n = [q for q in to[loop[-1]] if q not in loop[-2:] and q not in loop[:1]]
        if not n or len(loop) > len(to): break
        loop.append(n[0])
    L_ = top.pose['bind'][loop]; L_ = L_[::max(1, len(L_) // 48)]; v, t = player.band(L_, ax, nk); n = normals(v, t); t = t if ((n * (v - v.mean(0))).sum(1)).mean() > 0 else t[:, ::-1]; out.append(carried('tee', v, t, S, pose, 'neck01', top, 9999, dict(flat=p['wear']['hood'], over=-.02))); return out
def add(out, name, vs, ns, t, u, w):
    """into one net: a corner for every place on the picture"""
    u = np.clip(u, 0, 1); key = np.c_[t.ravel(), np.round(u.reshape(-1, 2) * 16384)].astype(int); k, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); n0 = sum(len(x) for x in out['v']); c = k[:, 0]; fx = lambda q: np.where(np.linalg.norm(q, axis=1)[:, None] < .5, [0, 0, 1.], q)
    for key_, a in zip(('v', 's', 'e', 'n', 'm', 'g', 'w'), [*vs, *(fx(q) for q in ns), w]): out[key_].append(a[c])
    out['uv'].append(u.reshape(-1, 2)[i]); out['f'].append(inv.reshape(-1, 3) + n0); out['part'] += [name] * len(t) if isinstance(name, str) else list(name)
def fifteen(S):
    """MakeHuman's 163 bones -> the fifteen of ../walk.py"""
    B = ['hips', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'toesL', 'toesR']; M = np.zeros((len(S.names), 15)); up = {}
    for i, n in enumerate(S.names):
        b = n
        while True:
            k = b.split('.')[-1] if b[-2:] in ('.L', '.R') else ''; w = b.split('.')[0]
            to = {'root': 'hips', 'pelvis': 'hips', 'spine05': 'hips', 'spine04': 'chest', 'spine03': 'chest', 'spine02': 'chest', 'spine01': 'chest', 'neck01': 'chest', 'neck02': 'head', 'neck03': 'head', 'head': 'head', 'clavicle': 'chest', 'upperarm01': 'arm' + k, 'upperarm02': 'arm' + k, 'lowerarm01': 'fore' + k, 'lowerarm02': 'fore' + k, 'wrist': 'fore' + k, 'upperleg01': 'thigh' + k, 'upperleg02': 'thigh' + k, 'lowerleg01': 'shin' + k, 'lowerleg02': 'shin' + k, 'foot': 'foot' + k}.get(w)
            if w == 'shoulder01': M[i, B.index('chest')] += .6; M[i, B.index('arm' + k)] += .4; break
            if w.startswith('toe'): to = 'toes' + k
            if to: M[i, B.index(to)] += 1; break
            b = S.parent[b]
    return M
def bones_for_walk(S, P, by, p, H):
    """the joints as ../walk.py wants them, and the shape of the feet"""
    O, R = P[2], P[3]; J = dict(H=p['tall'], up=HANG, sit=False); hip = (O['upperleg01.L'] + O['upperleg01.R']) / 2; J['hip'] = hip; J['spine'] = unit(O['neck01'] - hip); J['neck'] = O['neck01'] + [0, 0, -.01]; J['chest'] = O['spine01']; J['eye'] = P[0][S.id['head']] @ ((H.J['l-eye'] + H.J['r-eye']) / 2) + P[1][S.id['head']]
    for n in 'LR': J.update({'sh' + n: O['upperarm01.' + n], 'el' + n: O['lowerarm01.' + n], 'wr' + n: O['wrist.' + n], 'hj' + n: O['upperleg01.' + n], 'kn' + n: O['lowerleg01.' + n], 'an' + n: O['foot.' + n]}); J['toe' + n] = O['toe2-1.' + n] * [1, 1, 0] + O['foot.' + n] * [0, 0, 1]
    v = by['shoeL'].pose['bind']; a = J['anL']; d = unit((J['toeL'] - a) * [1, 1, 0]); u = (v - a) @ d; low = v[:, 2] < .030; J['foot'] = dict(bx=float(np.linalg.norm((J['toeL'] - a)[:2])), bz=float(max(.020, O['toe2-1.L'][2])), heel=float(u[low].min() + .006), tip=float(u[low].max())); return J
# ---------------------------------------------------------------- colours
def comb(H, S, p, P, E):
    """the hair at rest, off the face and out of the skin"""
    q = p['mh']; path = os.path.join(A, 'hair', q['hair'], q['hair'] + '.mhclo'); v, t, f, ft = H.put_on(path); h = next(x for x in P if x.name == 'head'); r = v - E + EYE0
    if q.get('comb'): z0, k_ = q['comb']; w_ = step(r[:, 0], .010, .045) * (r[:, 2] < z0); v[:, 2] += w_ * (1 - k_) * (z0 - r[:, 2])          # a fringe that would hide an eye is combed up
    if q.get('short'): z0, k_ = q['short']; r = v - E + EYE0; v[:, 2] += np.where(r[:, 2] < z0, (1 - k_) * (z0 - r[:, 2]), 0)          # long hair, shorter
    B = tree(h.pose['rest'], h.ft); r = v - E + EYE0; d = np.full(len(v), 9.); foot = np.zeros_like(v)
    for j in np.flatnonzero(r[:, 2] > -.06):
        z = B.find_nearest(Vector(v[j]), .04)
        if z[0] is not None: d[j] = (Vector(v[j]) - z[0]).dot(z[1]); foot[j] = np.array(z[0]) + np.array(z[1]) * .0016
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], np.where(f[:, 3:] >= 0, f[:, [2, 3]], f[:, [2, 0]]), np.where(f[:, 3:] >= 0, f[:, [3, 0]], f[:, [2, 0]])]), 1); k, c = np.unique(e[e[:, 0] != e[:, 1]], axis=0, return_counts=True); rim = np.zeros(len(v), bool); rim[k[c == 1].ravel()] = True; I, _, _ = hair_colour(q); m = f >= 0; al, cn = np.zeros(len(v)), np.zeros(len(v)); np.add.at(al, f[m], look_up(I, t[ft[m]])[:, 3]); np.add.at(cn, f[m], 1); rim |= al / np.maximum(cn, 1) < .45; rim &= (d < .022) & (r[:, 2] > -.05) & (r[:, 0] > -.055); M = rig.near(f, len(v)); go = np.where(rim[:, None], foot - v, 0)          # the rim of the hair lies on the skin, or one would look under it
    for _ in range(6): go = np.where(rim[:, None], go, .82 * (M @ go))
    v = v + go; inside = d < .0015; v[inside] = foot[inside]; r = v - E + EYE0; side = (d < .018) & (d > .0015) & ~rim; w = q.get('flat', .0) * step(r[:, 0], -.055, -.030) * step(-r[:, 2], -.085, -.060) * step(np.abs(r[:, 1]), .038, .052) * side; v = v + (foot - v) * w[:, None]          # short hair lies close at the temples
    v, t, u, _ = finer(v, f, t, ft); return dict(v=v, f=t, uv=u)
CURL = {}
def hair_colour(q, size=1024):
    """the hair's picture in its colour, small gaps between the strands filled (they show the dark inside), and its mean colour"""
    if q.get('curls'): I = np.asarray(Image.open(os.path.join(HERE, 'pictures', 'player_hair.png')), np.float32) / 255; return I, I[..., :3][I[..., 3] > .6].mean(0), I[..., 3]
    from scipy.ndimage import grey_closing
    I = np.asarray(Image.open(mh.colour_of(os.path.join(A, 'hair', q['hair'], q['hair'] + '.mhclo'))).convert('RGBA').resize((size, size), Image.LANCZOS), np.float32) / 255; C = tinted(I[..., :3].reshape(-1, 3), q.get('hairtint')).reshape(size, size, 3); a = I[..., 3]; raw = a; a = np.maximum(a, grey_closing(a, size=(q.get('close', 9),) * 2)); return np.dstack([C, a]), C[raw > .6].mean(0), raw
def hair_picture(name, q, d, size=1024):
    """where there is no hair the colour of the nearest strand goes on, so that no dark edge shows"""
    I, _, raw = hair_colour(q, size); k = distance_transform_edt(raw < .5, return_distances=False, return_indices=True); C = np.where((raw < .5)[..., None], I[..., :3][k[0], k[1]], I[..., :3]); Image.fromarray((np.dstack([C, I[..., 3]]) * 255).round().astype('uint8'), 'RGBA').save(os.path.join(d, name + '_hair.png'), optimize=True)
def cards(H, kind, n, up=0.):
    """brows or lashes (only the upper ones): their strips at rest and the picture on them"""
    v, t, f, ft = H.put_on(os.path.join(A, kind, n, n + '.mhclo')); f_ = os.path.join(A, kind, n, n + '.png')
    if kind == 'eyelashes': z = (H.J['l-eye'][2] + H.J['r-eye'][2]) / 2; k = v[np.where(f >= 0, f, f[:, :1])][..., 2].mean(1) > z - .0005; f, ft = f[k], ft[k]
    v, t, u, _ = read(net(v, f, t, ft))
    if up: B = tree(H.V[:H.b.nbody], mh.quads(H.b.F[H.b.body])[0]); hit = lambda y, z: B.ray_cast(Vector((.4, y, z)), Vector((-1., 0, 0)), .5)[0]; v = np.array([[q[0] + hit(q[1], q[2] + up)[0] - hit(q[1], q[2])[0], q[1], q[2] + up] for q in v])
    return tree(v, t), v, t, u, image(f_, 160 if kind == 'eyelashes' else None), v.min(0) - .004, v.max(0) + .004
def painter(H, S, p, h, E, hair, sk):
    """-> the colour of the skin (places on MakeHuman's picture, places at rest, which way it looks there)"""
    q = p['mh']; dark = np.array(p['brows']) / 255.; over = ([] if q.get('browdraw') else [(cards(H, 'eyebrows', q['brow']), dark, q.get('browk', .92))]) + [ (cards(H, 'eyelashes', q['lash']), dark * .45, q.get('lashk', .50 if p['sex'] == 'm' else .80))]; cover = None
    if hair:          # the scalp below the hair has the hair's colour, so that nothing bare shows between the strands
        I, hc, _ = hair_colour(q); X = h.pose['rest']; N = normals(X, h.ft); cover = np.zeros(len(X)); B = tree(hair['v'], hair['f']); r = X - E + EYE0
        for i in np.flatnonzero((r[:, 2] > -.10) & (r[:, 0] < .09)):
            a = unit(np.cross(N[i], (0, 0, 1.) if abs(N[i][2]) < .8 else (1., 0, 0))); c = np.cross(N[i], a)
            for k_ in range(7):
                n = Vector(N[i] if k_ == 0 else N[i] * .74 + (a * np.cos(k_ * np.pi / 3) + c * np.sin(k_ * np.pi / 3)) * .67); o = Vector(X[i]) - n * .003; left = .045
                for _ in range(6):
                    z = B.ray_cast(o, n, left)
                    if z[0] is None: break
                    w = bary(np.array(z[0])[None], *(hair['v'][hair['f'][z[2], k]][None] for k in range(3)))[0]
                    if look_up(I, (hair['uv'][z[2]] * w[:, None]).sum(0)[None])[0, 3] > .4: cover[i] += 1 / 7; break
                    o = z[0] + n * .0003; left -= z[3]
                    if left <= 0: break
        cover = even(cover, h.ft, 3); root = even(cover, h.ft, 6)          # hair doesn't end like a cap: short roots go on a few millimetres, thinner and thinner
    def f(x, uv, Q, N, at, wt):
        C = tinted(look_up(sk, uv)[:, :3], q.get('tint')) * (1 + .030 * N2(Q, .0011) + .022 * N1(Q, .0060))[:, None]; g = C @ [.3, .59, .11]
        if x.kind != 'head': return C, None
        r = Q - E + EYE0
        for (B, v, t, u, I, lo, hi), col, k in over:
            for i in np.flatnonzero(((Q > lo) & (Q < hi)).all(1)):
                for s in (1, -1):
                    z = B.ray_cast(Vector(Q[i] + N[i] * .0015 * -s), Vector(N[i] * s), .0085)
                    if z[0] is not None: break
                if z[0] is None: continue
                j = t[z[2]]; w = bary(np.array(z[0])[None], v[j[0]][None], v[j[1]][None], v[j[2]][None])[0]; al = look_up(I, (u[z[2]] * w[:, None]).sum(0)[None])[0, 3] * k; C[i] = C[i] * (1 - al) + col * al
        if cover is not None: k = np.clip(step((root[at] * wt).sum(1), .10, .62) * (.50 + .36 * N2(Q * [1, 1, .6], .0009) + .15 * N1(Q, .004)), 0, .62)[:, None]; C = C * (1 - k) + (hc * .8 + C * .2) * k; k = step((cover[at] * wt).sum(1), .58, .95)[:, None] * .92; C = C * (1 - k) + hc * .8 * (.9 + .1 * N2(Q, .0012))[:, None] * k
        if q.get('browdraw'): k = player.brow(r - EYE0)[:, None]; C = C * (1 - k) + dark * k
        if p.get('liptint'): zz = r[:, 2] - EYE0[2]; k = np.exp(-np.hypot(r[:, 1] / .0275, (zz + p['lips'][1]) / .0118) ** 6) * (r[:, 0] - EYE0[0] > .005) * step(C[:, 0] - C[:, 1], .09, .17); C = C * (1 - k[:, None] + k[:, None] * np.array(p['liptint']))
        if p.get('stubble2'): zl = p['lips']; z = r[:, 2] - EYE0[2]; fx = r[:, 0] - EYE0[0]; ay = np.abs(r[:, 1]); jaw = step(-.052 + .85 * np.maximum(ay - .034, 0) - z, 0, .036) * step(fx, -.062, -.030) * step(z, -.140, -.108); up = np.exp(-((z + zl[0]) / .0075) ** 2) * (1 - step(ay, .016, .034)) * step(fx, .010, .022); lip = np.exp(-(np.hypot(ay / .027, (z + zl[1]) / .0115)) ** 4) * (fx > .005); k = np.clip(jaw + .72 * up, 0, 1) * (1 - lip) * p['stubble2'] * np.clip(.74 + .24 * N2(Q, .0007) + .08 * N1(Q, .009), 0, 1); C = C * (1 - k[:, None]) + (dark * .62 + C * .14) * k[:, None]
        if q.get('ring'):          # what an old man still has: short hair round the sides and the back, bare skin above it
            b = np.median(tinted(look_up(sk, uv[(r[:, 0] > .04) & (np.abs(r[:, 1]) < .025) & (np.abs(r[:, 2] - .066) < .010)])[:, :3], q.get('tint')), 0); o_ = H.V[:H.b.nbody] - E; o_ = o_[(np.abs(o_[:, 1]) > .0745) & (np.abs(o_[:, 2] + .02) < .05)].mean(0) + EYE0; ear = np.maximum(step(np.abs(r[:, 1]), .0728, .0745) * step(-r[:, 2], -.050, -.046), np.exp(-np.hypot((r[:, 0] - o_[0] - .003) / .0150, (r[:, 2] - o_[2]) / .0190) ** 8));          # the ear, and the hollow in it
            a = np.abs(np.arctan2(r[:, 1], r[:, 0] + .035)); k = np.maximum(step(r[:, 2], .052, .070), step(a, 1.16, 1.36) * step(r[:, 2], -.02, .0))[:, None] * (1 - ear)[:, None] * .86; C = C * (1 - k) + b * (1 + .020 * N1(Q, .006) + .015 * N2(Q, .0016))[:, None] * k
            top_ = np.interp(a, [1.35, 1.62, 2.1, np.pi], [.030, .052, .062, .040]); low_ = np.interp(a, [1.30, 1.55, 1.75, 2.1, np.pi], [.000, -.005, .010, -.060, -.075]); k = step(a, 1.28, 1.42) * step(top_ - r[:, 2] + .006 * N1(Q, .006), -.010, .012) * step(r[:, 2] - low_, -.010, .008) * (1 - ear); nz = N2(Q * [1, 1, .45], .0011); k = (k * np.clip(.80 + .22 * nz, 0, .97))[:, None]; C = C * (1 - k) + np.array(q['ring']) / 255 * (.93 + .09 * nz)[:, None] * k
        return C, None
    return f
EYES = dict(brown=1.45)          # a dark iris is lit a little more, or there is only a black hole from a few steps on
def eye(x, q, uv, Q, ao):
    d = unit_(Q - x.c); m = uv[d[:, 0] > np.percentile(d[:, 0], 99)].mean(0); uv = m + (uv - m) * 1.2          # MakeHuman's irises are 14 to 15 mm wide, real ones 12
    C = look_up(image(os.path.join(A, 'eyes', 'materials', q['eye'] + '_eye.png')), uv)[:, :3]; g = C @ [.3, .59, .11]; C = (C * .38 + g[:, None] * .62) * q.get('eyelit', EYES.get(q['eye'], 1.)); white = step(-d[:, 0], -.938, -.905); C = C * (white[:, None] * q.get('white', .98) + (1 - white[:, None]) * .74 * np.array(q.get('iris', (1, 1, 1)))); s = np.clip(1.15 * ao, 0, 1); C = C * (.45 + .55 * s)[:, None]; spot = unit_(np.array([[.945, .10, .24]])); return C + (.75 * np.exp(-(np.linalg.norm(d - spot, axis=1) / .060) ** 2))[:, None]
def fabric(x, uv, Q, tri):
    """a cloth's or a shoe's colour from MakeHuman's picture, dyed, and its relief.  look: flat = a plain colour instead of the print; cloth = another colour for the dark cloth, shirt and tie stay; tint = dyed as it is"""
    w = x.look
    if 'from' not in w: return hoodie(w, Q, x, None) if w.get('knit') else (np.tile(np.array(w['flat']) / 255., (len(Q), 1)) * (1 + .03 * N2(Q, .0016))[:, None], None)
    n = w['from']; d = os.path.join(A, 'clothes', n, n); C = look_up(image(d + '_diffuse.png'), uv)[:, :3].astype(float)
    lum = C @ [.30, .59, .11]; sat = C.max(1) - C.min(1)
    sock = x.sock[x.F[x.ff[tri]][:, 0]] if x.kind == 'shoes' else None
    if 'flat' in w: but = (lum > .36) & (C[:, 2] - C[:, 0] > .035) if w.get('buttons') else np.zeros(len(C), bool); m = C.copy(); k = np.array(w['flat']) / 255.; C = np.tile(k, (len(C), 1)) * (1 + .035 * N2(Q, .0016) + .03 * N1(Q, .005))[:, None]; C[but] = m[but] * .9
    if w.get('knit'): C = hoodie(w, Q, x, x.fit)[0]
    if 'batik' in w: a, b, c = (np.array(k) / 255. for k in w['batik']); n_ = N1.sum(Q * [1, 1, .8], .052, 4, .60); n_ = (n_ - n_.mean()) / n_.std(); edge = .30 * N2(Q, .0042); C = a * (1 + .10 * np.clip(n_, -1, 1))[:, None]; C = C + (b - C) * step(n_ + edge, .20, .75)[:, None]; C = C + (c - C) * (step(n_ + edge, .80, 1.60) * .95)[:, None]; C = C * (1 + .05 * N2(Q, .0016) + .05 * N1(Q, .004))[:, None]          # tie-dyed: plum, pink, pale
    if w.get('neck'):          # a ribbed band round the neck, a row of stitches at every hem
        e = x.rim.query(Q)[0]; q_ = Q - x.mid; an = np.arctan2(q_[:, 1], q_[:, 0]); k = e < .0165; C = np.where(k[:, None], C * (.86 + .09 * np.cos(an * 150))[:, None], C); C = C * (1 - .42 * np.exp(-((e - .0172) / .0007) ** 2))[:, None]
        for h_ in x.hems: e = h_.query(Q)[0]; C = C * (1 - .30 * np.exp(-((e - .0185) / .0006) ** 2) - .22 * np.exp(-((e - .0215) / .0006) ** 2))[:, None]
    if 'cloth' in w: k = (sat < .10) & (lum < .36); C = np.where(k[:, None], np.clip(lum / .235, .25, 1.6)[:, None] * np.array(w['cloth']) / 255., C)
    if 'inner' in w: C = np.where(inner(x, tri)[:, None], np.array(w['inner']) / 255. * (1 + .03 * N2(Q, .0016))[:, None], C)
    if 'tint' in w: C = tinted(C, w['tint'])
    if 'dye' in w: k = np.array(w['dye'][1]) / 255.; lum = C @ [.30, .59, .11]; D = np.clip(k * (lum / w['dye'][0])[:, None] ** w['dye'][2], 0, 1); C = np.where(inner(x, tri)[:, None], C, D) if 'inner' in w else D
    if sock is not None: C = np.where(sock[:, None], np.array(w.get('sock', (38, 38, 42))) / 255. * (.9 + .1 * np.sin(Q @ [2200., 2200., 0]))[:, None], C)
    f = d + '_ao.png'
    if os.path.isfile(f) and w.get('ao', .55): a = look_up(image(f, 1024), uv)[:, 0]; a = np.clip(a * 1.05, .35, 1); C = C * (1 - w.get('ao', .55) * (1 - a))[:, None]
    f = d + '_normal.png'; nr = None
    if os.path.isfile(f): nr = look_up(image(f, 2048), uv)[:, :3] * 2. - 1; bad = (np.linalg.norm(nr, axis=1) < .6) | (nr[:, 2] < .1); nr[bad] = (0, 0, 1); nr[:, :2] *= w.get('deep', 1.)
    return C, nr
def hoodie(w, Q, x, fit):
    """sweatshirt cloth: a little mottled, ribbed at hem and cuffs, a pocket in front.  fit: wrists, elbows, hem, hips"""
    c = np.array(w['flat']) / 255.; C = np.tile(c, (len(Q), 1)) * (1 + .05 * N2(Q, .0015) + .04 * N1(Q, .004) + .03 * N1(Q, .03))[:, None]
    if fit:
        rib = np.zeros(len(Q))
        for a, e in fit['arms']: d = unit(e - a); u = (Q - a) @ d; k = (u > -.03) & (u < .050) & (np.linalg.norm(Q - a, axis=1) < .09); y = np.cross(d, (0, 0, 1.)); y = unit(y); z = np.cross(d, y); an = np.arctan2((Q - a) @ z, (Q - a) @ y); rib = np.where(k, 1 + .5 * np.cos(an * 34), rib); C = np.where((np.abs(u - .051) < .0012)[:, None] & (np.linalg.norm(Q - a, axis=1) < .1)[:, None], c * .55, C)
        an = np.arctan2(Q[:, 1], Q[:, 0]); low = Q[:, 2] - fit['hem']; k = (low < .052) & (np.abs(Q[:, 1]) < .26); rib = np.where(k, 1 + .5 * np.cos(an * 120), rib); C = np.where(((np.abs(low - .053) < .0013) & (np.abs(Q[:, 1]) < .26))[:, None], c * .55, C); C = np.where((rib > 0)[:, None], c * (.76 + .18 * rib)[:, None], C)
        y, z = np.abs(Q[:, 1]), low; side = .118 - .045 * np.clip((z - .115) / .085, 0, 1); front = Q[:, 0] > .02; e = np.minimum(np.abs(z - .205) + 9 * (y > side), np.abs(y - side) + 9 * ((z < .055) | (z > .205))); C = np.where((front & (e < .0011))[:, None], c * .50, C); C = np.where((front & (np.abs(e - .006) < .0006))[:, None], c * .72, C)
    return C, None
def inner(x, tri):
    """what is worn below the jacket: the pieces with the red stripes"""
    if not hasattr(x, 'below'): n = x.look['from']; C = look_up(image(os.path.join(A, 'clothes', n, n) + '_diffuse.png'), x.T[x.FT].mean(1)); red = C[:, 0] - C[:, 1]; x.below = [k for k in np.unique(x.comp) if red[x.comp == k].mean() > .04]
    return np.isin(x.comp[x.ff[tri]], x.below)
def glasses(p, H, S, E, h):
    V = h.pose['rest'] - E + EYE0; B = tree(V, h.ft); nas = B.ray_cast(Vector((.2, 0, EYE0[2] + .004)), Vector((-1., 0, 0)), .3)[0]; z = V[(V[:, 1] > .066) & (V[:, 0] < .0) & (np.abs(V[:, 2] - EYE0[2]) < .03)]; ear = z[np.argmax(z[:, 2] - .6 * np.abs(z[:, 0] - np.percentile(z[:, 0], 75)))] if len(z) else np.array([-.03, .078, .03]); E_ = [np.array([ear[0] - .004, ear[1] - .006, EYE0[2] - .020]), np.array([ear[0] - .004, -ear[1] + .006, EYE0[2] - .020])]
    if p.get('halfrim'): hit = lambda o, d: (lambda q: q[0] if q[0] is not None else None)(B.ray_cast(Vector(o), Vector(d), .4)); f_ = lambda y, z: (lambda q: q.x if q is not None else -1.)(hit((.2, y, z), (-1., 0, 0))); s_ = lambda s, x, z: max([abs(q.y) for q in [hit((x, s * .2, z + k), (0, -float(s), 0)) for k in (-.003, 0, .003)] if q is not None] + [0.]); return player.halfrim(np.array(nas), EYE0[2], f_, s_)
    v, t = MP.spectacles(p, dict(V={6: np.array(nas)}, lid=[dict(mid=EYE0)], ears=[np.array([ear[0] - .004, ear[1] - .006, EYE0[2] - .020]), np.array([ear[0] - .004, -ear[1] + .006, EYE0[2] - .020])]), None); return v, t, np.zeros(len(t), bool)
# ---------------------------------------------------------------- out
PARTS = MP.PARTS + ['eyeL', 'eyeR']
def four(W): i = np.argsort(-W, axis=1)[:, 4:]; W = W.copy(); np.put_along_axis(W, i, 0, 1); W[W < .01] = 0; return W / W.sum(1, keepdims=True)
def moved(Z):
    """standing at ease, and the 24 poses -> [(corners, normals, poses)] of the body and of the hair, metres of a step"""
    import walk
    J = bones(Z); out = []
    for h in ('', 'h') if 'hv' in Z.files else ('',): V, N, W = Z[h + 'v'].astype(float), Z[h + 'n'].astype(float), four(Z[h + 'w'].astype(float)); P, go = walk.walk(V, N, W, J); out.append((Z[h + 'e'].astype(float), Z[h + 'g'].astype(float), P))
    return out, go
def bones(Z): return {k: (np.array(v) if isinstance(v, list) else v) for k, v in json.loads(str(Z['J'])).items()}
def pack(names=None, files=('drivers', 'walkers')):
    """-> out/drivers.json.gz, out/walkers.json.gz, materials.json: each person a piece of two materials, the body and the hair"""
    R = lambda a, k: np.round(np.asarray(a, float), k).tolist(); D, W, mats = {}, {}, []
    for p in people2.P:
        n = p['name']; f = os.path.join(WORK, n + '.npz')
        if not os.path.isfile(f) or (names and n not in names) or (not names and p.get('alone')): continue
        Z = np.load(f); hair = 'hv' in Z.files; part = [PARTS.index(k) for k in Z['part'].tolist()]; one = lambda v, n_, h: dict(v=R(v, 4), f=Z[h + 'f'].tolist(), uv=R(Z[h + 'uv'], 5), n=R(n_, 3)); a, b = 'person_' + n, 'person_%s_hair' % n; own = int(Z['own_sit']); a2 = a + '_sit' if own else a
        D['SM_Driver_' + n] = {a2: dict(one(Z['s'], Z['m'], ''), part=part, marks=json.loads(str(Z['marks_sit']))), **({b: one(Z['hs'], Z['hm'], 'h')} if hair else {})}; S, go = moved(Z); q = {a: dict(one(S[0][0], S[0][1], ''), part=part, marks=json.loads(str(Z['marks'])), stride=round(go, 3), seconds=round(go / 1.32, 2), tall=p['tall']), **({b: one(S[1][0], S[1][1], 'h')} if hair else {})}
        for k, s in zip((a, b), S): q[k]['poses'] = [np.round(x * 1e4).astype(int).ravel().tolist() for x in s[2]]
        W['SM_Walker_' + n] = q; mats.append(dict(name=a, colour=[int(c) for c in np.asarray(Image.open(os.path.join(HERE, 'pictures', n + '_colour.jpg')).resize((1, 1), Image.BOX)).ravel()], picture='pictures/%s_colour.jpg' % n, normal='pictures/%s_normal.jpg' % n, extra='pictures/%s_extra.jpg' % n, roughness=.62, metallic=0, two_sided=1, what=p['what']))
        if own: mats.append(dict(mats[-1], name=a2, normal='pictures/%s_sit_normal.jpg' % n, what='the same at the wheel: only the folds are others'))
        if hair: mats.append(dict(name=b, colour=[int(x * 255) for x in hair_colour(p['mh'])[1]], picture='pictures/%s_hair.png' % people2.hair_of(n), roughness=.85 if p['mh'].get('curls') else .58, metallic=0, specular=.3, two_sided=1, mask="the picture's alpha", clip=.40, what='the hair of ' + n))
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); fr = 'metres, x forward, y to the left, z up; '; T = (' 0 is the middle of the steering wheel', ' 0 is the ground between the feet; poses: 24 moments of one whole step, corners in tenths of a millimetre, stride: how far it goes, seconds: how long it takes')
    for f, P, t in zip(files, (D, W), T) if len(files) > 1 else ((files[0], {**D, **W}, 'SM_Driver:' + T[0] + '; SM_Walker:' + T[1]),):
        with open(os.path.join(HERE, 'out', f + '.json.gz'), 'wb') as g: g.write(gzip.compress(json.dumps(dict(origin=[0, 0, 0], frame=fr + t.strip(), parts=PARTS, pieces=P), separators=(',', ':')).encode(), 9, mtime=0))
        say(f, len(P), 'pieces', os.path.getsize(os.path.join(HERE, 'out', f + '.json.gz')) // 1024, 'kB')
    F_ = os.path.join(HERE, 'materials.json'); old = json.load(open(F_)) if os.path.isfile(F_) else []; mine = {'person_' + k.split('_', 2)[2] + e for k in D for e in ('', '_sit', '_hair')}; json.dump([m for m in old if m['name'] not in mine and all(os.path.isfile(os.path.join(HERE, m[k])) for k in ('picture', 'normal', 'extra') if m.get(k))] + mats, open(F_, 'w'), indent=1)          # nothing in the list without its pictures
if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'pack': pack()
    elif what == 'player': pack(['player', 'player_hoodie'], ('player',))
    elif what == 'ease':          # to look at: who stands, with his arms down, and who sits
        for n in sys.argv[2:] or [p['name'] for p in people2.P]:
            f = os.path.join(WORK, n + '.npz')
            if not os.path.isfile(f): continue
            Z = np.load(f); S, _ = moved(Z); h = 'hv' in Z.files
            for how, a, b, c, d in (('ease', S[0][0], S[0][1], *(S[1][:2] if h else (0, 0))), ('sit', Z['s'], Z['m'], *((Z['hs'], Z['hm']) if h else (0, 0)))): np.savez(os.path.join(WORK, '%s_%s.npz' % (n, how)), v=a, n=b, f=Z['f'], uv=Z['uv'], part=Z['part'], **(dict(hv=c, hn=d, hf=Z['hf'], huv=Z['huv']) if h else {}))
    else: [make(n) for n in sys.argv[2:] or [p['name'] for p in people2.P]]
