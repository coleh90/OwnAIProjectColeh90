"""Eight grown-ups for the cars and the street (job 42).     Claude, 31 December 2026, for Project Bracknell.
    python make_people.py sit [names]        behind the wheel; 0 = the middle of the steering wheel, x forward, y left, z up     -> out/drivers.json.gz, pictures/<name>_sit_*.jpg
    python make_people.py stand [names]      on their feet; 0 = the ground between the feet; walk.py makes 24 poses of one step   -> out/walkers.json.gz, pictures/<name>_stand_*.jpg
    python make_people.py pack               puts everybody who has been made into the two files
Python 3.11, pip install bpy numpy<2 scipy scikit-image shapely Pillow.   First everything is made fine (half a million triangles a person: kit, face, hair, body, wear), then a net of 4,000 to 7,000 triangles is laid over it, and colour and relief of the fine one are painted on it (paint)."""
import gzip, json, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kit import *
import people, face, hair, body, wear, paint
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SIZE = 1024; WANT = dict(sit=dict(head=1700, hair=1180, top=1860, legs=640, hands=440, shoes=130), stand=dict(head=1560, hair=1060, top=1700, legs=960, hands=330, shoes=260)); t0 = time.time(); say = lambda *a: print('%5.0f s %4d MB ' % (time.time() - t0, __import__('resource').getrusage(0).ru_maxrss // 1024), *a, flush=True)
# where each part lies on the picture: x, y, width, height (0 to 1, y up)
PLACE = dict(head=(0, .46, .58, .54), hair=(.58, .66, .42, .34), handL=(.58, .46, .21, .20), handR=(.79, .46, .21, .20), top=(0, 0, .62, .46), legs=(.62, 0, .38, .34), shoeL=(.62, .34, .15, .12), shoeR=(.77, .34, .15, .12), extra=(.92, .34, .08, .12))
class Part:
    """one piece of a person: its distances in a frame of its own, and how that frame stands in the pose"""
    def __init__(s, name, field, R=np.eye(3), o=(0, 0, 0), size=1.): s.name, s.f, s.R, s.o, s.k = name, field, np.asarray(R, float), np.asarray(o, float), size; s.flip = np.linalg.det(s.R) < 0
    def out(s, P): return np.asarray(P) * s.k @ s.R + s.o
    def into(s, P): return (np.asarray(P) - s.o) @ s.R.T / s.k
    def turn(s, N): return np.asarray(N) @ s.R
    def at(s, P): return s.f.at(s.into(P)) * s.k
def thinner(V, T, want, weight=None, fine=10, factor=1.):
    """fewer triangles, the shape kept as well as it goes (Blender's decimate)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('m'); m.vertices.add(len(V)); m.vertices.foreach_set('co', np.asarray(V, np.float32).ravel()); m.loops.add(len(T) * 3); m.loops.foreach_set('vertex_index', np.asarray(T, np.int32).ravel()); m.polygons.add(len(T)); m.polygons.foreach_set('loop_start', np.arange(0, len(T) * 3, 3, dtype=np.int32)); m.update(calc_edges=True); o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1., want / len(T)); d.use_collapse_triangulate = True
    if weight is not None:
        g = o.vertex_groups.new(name='w'); q = np.round(np.clip(weight, 0, 1) * fine).astype(int)
        for v in np.unique(q): g.add(np.flatnonzero(q == v).tolist(), float(v) / fine, 'REPLACE')
        d.vertex_group = 'w'; d.vertex_group_factor = factor
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', v); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get('vertices', t); return v.reshape(-1, 3), t.reshape(-1, 3)
def tidy(V, T):
    """without the corners nobody uses"""
    u, i = np.unique(T, return_inverse=True); return V[u], i.reshape(-1, 3)
def biggest(V, T, keep=.02):
    """only the pieces with more than that share of all corners"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n, l = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (len(V),) * 2), directed=False); c = np.bincount(l); return tidy(V, T[c[l[T[:, 0]]] > keep * len(V)])
def smart(V, T, margin=.02):
    """laid flat in islands (Blender's smart projection), 0 to 1 -> UV for every corner of every triangle"""
    bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('m'); m.from_pydata(V.tolist(), [], T.tolist()); o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(60), island_margin=margin, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT'); u = np.empty(len(m.loops) * 2); m.uv_layers[0].data.foreach_get('uv', u); return u.reshape(-1, 3, 2)
def round_head(P, hair=False):
    """the head laid flat round its upright axis, the face large, the seam behind"""
    a = np.arctan2(P[:, 1], P[:, 0] + (.035 if not hair else .055)) / np.pi; u = np.sign(a) * np.abs(a) ** (.80 if not hair else 1.) * .5
    if hair: q = P - [-.055, 0, .03]; v = .5 + np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1])) / np.pi; v = np.interp(v, [0, .12, .35, .97, 1], [0, .22, .42, 1, 1]); return np.c_[u, v], np.linalg.norm(q, axis=1)
    return np.c_[u, np.interp(P[:, 2], [-.205, -.110, -.095, .085, .150], [0, .155, .19, .88, 1.])], np.hypot(P[:, 0] + .035, P[:, 1])
def tube(P, a, b, seam):
    """rolled out from a tube round the line a-b, cut open at the side `seam` -> u (angle, 0 to 1), metres along, metres off the line"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); e = np.asarray(seam, float); e = unit(e - d * (e @ d)); f = np.cross(d, e); q = P - a; u = q @ d; v = q - u[:, None] * d; return (np.arctan2(v @ f, v @ e) / (2 * np.pi)) % 1., u, np.linalg.norm(v, axis=1)
def wrap(U, T_):
    """triangles that lie across the cut are put on one side of it"""
    j = U[..., 0].max(1) - U[..., 0].min(1) > .5; U[j, :, 0] = np.where(U[j, :, 0] < .5, U[j, :, 0] + 1, U[j, :, 0]); return U
def lay(p, J, name, V, T, N, M):
    """-> UV for every corner (0 to 1 in the part's own field), how far out each corner lies (what lies further out is painted last)"""
    c = V[T].mean(1); U = np.zeros((len(T), 3, 2)); off = np.zeros((len(T), 3)); boxes = []
    if name in ('head', 'hair'): u, r = round_head(V, name == 'hair'); u = u[T]; j = u[..., 0].max(1) - u[..., 0].min(1) > .5; u[j, :, 0] = np.where(u[j, :, 0] < 0, u[j, :, 0] + 1, u[j, :, 0]); u[..., 0] = (u[..., 0] + .515) / 1.06; return u, r[T]
    if name == 'top':
        d = {}; hx, st = J['hip'], J['spine']; tr = paint.seg(c, hx, J['neck'])[0] - .085
        for q in 'LR': d[q] = np.minimum(paint.seg(c, J['sh' + q] + (J['el' + q] - J['sh' + q]) * .18, J['el' + q])[0], paint.seg(c, J['el' + q], J['wr' + q])[0]); s = 1 if q == 'L' else -1; d[q] = np.where(s * (c[:, 1] - J['sh' + q][1]) > -.03, d[q], np.where(paint.seg(c, J['el' + q], J['wr' + q])[0] < .085, d[q], 9))
        w = np.argmin([tr, d['L'], d['R']], 0); jobs = [(w == 0, hx - st * .03, J['neck'] + st * .02, None, -np.array([st[2], 0, -st[0]]), (0, 0, .50, 1.))]
        for i, q in enumerate('LR'): jobs.append((w == i + 1, J['sh' + q], J['el' + q], J['wr' + q], np.array([0, 0, -1.]) + J['spine'] * 0, (.50, .5 * i, .50, .5)))
    elif name == 'legs': w = (c[:, 1] < J['hip'][1]).astype(int); jobs = [(w == i, J['hj' + q] + (J['hip'] + J['spine'] * .15 - J['hj' + q]) * (0 if J.get('sit') else 1) * [0, 0, 1], J['kn' + q], J['an' + q], np.array([0, -1. if q == 'L' else 1., 0]), (.5 * i, 0, .5, 1.)) for i, q in enumerate('LR')]
    elif name.startswith('shoe'): m = M[name]; jobs = [(np.ones(len(T), bool), m['an'] - m['R'][0] * .06, m['an'] + m['R'][0] * .22, None, -m['R'][2], (0, 0, 1, 1))]
    else:          # hands: the back above, the inside below
        nn = N[T].mean(1)[:, 2] > -.05
        for k, (f_, y0) in enumerate(((nn, .5), (~nn, 0.))): q = V[T[f_]]; U[f_] = np.stack([(q[..., 0] + .06) / .235, y0 + .01 + .48 * np.clip((q[..., 1] + .062) / .178, 0, 1)], -1); off[f_] = q[..., 2] * (1 if k == 0 else -1)
        return np.clip(U, 0, 1), off
    for f_, a, b, e, seam, (x, y, w_, h_) in jobs:
        if not f_.any(): continue
        i = np.unique(T[f_]); at = np.zeros(len(V), int); at[i] = np.arange(len(i)); P = V[i]; u, l, r = tube(P, a, b, seam)
        if e is not None:          # a second bone: whoever is nearer to it goes on from there
            u2, l2, r2 = tube(P, b, e, seam); L1 = np.linalg.norm(np.asarray(b) - a); two_ = paint.seg(P, b, e)[0] < paint.seg(P, a, b)[0]; t = step(l, L1 - .05, L1 + .05); u = np.where(two_, u2, u); l = np.where(two_, np.maximum(l2, -.02) + L1, np.minimum(l, L1 + .02)); r = np.where(two_, r2, r)
        if name == 'top': l = l - .75 * (r - .17) * step(l, .62 * np.linalg.norm(np.asarray(b) - a), .86 * np.linalg.norm(np.asarray(b) - a)) if e is None else l + .75 * (r - .07) * step(-l, -.10, -.02)          # what looks along the tube (shoulders, armpits) is spread out as well
        lo, hi = l.min(), l.max(); q = np.stack([u, (l - lo) / max(hi - lo, 1e-6)], -1)[at[T[f_]]]; q = wrap(q, None); top_ = q[..., 0].max(); q[..., 0] /= max(top_, 1.); U[f_] = q * [w_ - .012, h_ - .012] + [x + .006, y + .006]; off[f_] = r[at[T[f_]]]
    return U, off
def raster(U, size):
    """for every dot of the picture the triangle that covers it and where in it -> (dots, triangle, weights)"""
    I, J, K, W = [], [], [], []; X = U * size - .5
    for k in range(len(U)):
        a, b, c = X[k]; lo = np.maximum(np.floor(X[k].min(0)).astype(int), 0); hi = np.minimum(np.ceil(X[k].max(0)).astype(int), size - 1); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9 or (hi < lo).any(): continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1)); x, y = x.ravel(), y.ravel(); w1 = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d; w2 = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d; w0 = 1 - w1 - w2; m = (w0 > -.02) & (w1 > -.02) & (w2 > -.02)
        if m.any(): I.append(x[m]); J.append(y[m]); K.append(np.full(m.sum(), k)); W.append(np.c_[w0, w1, w2][m])
    return np.concatenate(I), np.concatenate(J), np.concatenate(K), np.concatenate(W)
def tangents(V, T, U, N):
    """the direction in which the picture's x runs, at every corner of every triangle"""
    e1, e2 = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; d1, d2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; r = np.where(np.abs(r) < 1e-12, 1e-12, r)[:, None]; t = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / r; b = (e2 * d1[:, :1] - e1 * d2[:, :1]) / r; key = np.c_[np.repeat(np.arange(len(T)) * 0, 3), T.ravel(), np.round(U.reshape(-1, 2) * 4096)].astype(int); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); q = np.zeros((inv.max() + 1, 3)); np.add.at(q, inv, np.repeat(t / np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None], 3, 0)); t = q[inv].reshape(-1, 3, 3); hand = np.sign((np.cross(N[T].mean(1), t.mean(1)) * b).sum(1)); return t, np.where(hand == 0, 1, hand)
def shade(P, N, parts, far=(.004, .010, .022, .045), w=(.30, .28, .24, .18)):
    """how open a place is, from the distances around it: 1 free, 0 deep in a fold"""
    s = np.zeros(len(P))
    for d, q in zip(far, w): Q = P + N * d; e = np.min([p.at(Q) for p in parts], 0); s += q * np.clip(1 - e / d, 0, 1)
    return np.clip(1 - 1.05 * s, .18, 1)
def bake(L, H, parts, size=SIZE):
    """L: low pieces [(part, V, T, U (0..1 on the whole picture), painter)], H: {name of the part: fine V, T} -> colour, normal (green down, as Unreal wants it)"""
    col = np.zeros((size, size, 3), np.float32); nor = np.zeros((size, size, 3), np.float32); nor[...] = (.5, .5, 1); rough = np.full((size, size), .7, np.float32); full = np.zeros((size, size), bool); order = np.full((size, size), -9., np.float32)
    for part, V, T, U, off, painter in L:
        N = normals(V, T); I, J, K, W = raster(U, size); P = (V[T[K]] * W[..., None]).sum(1); n = unit_(((N[T[K]]) * W[..., None]).sum(1)); tan, hand = tangents(V, T, U, N); t = (tan[K] * W[..., None]).sum(1); t = unit_(t - n * (t * n).sum(1)[:, None]); b = np.cross(n, t) * hand[K][:, None]
        hv, ht = H[part.name]; tree = BVHTree.FromPolygons([tuple(q) for q in hv.tolist()], [tuple(q) for q in ht.tolist()], all_triangles=True); Q = P.copy(); M = n.copy(); reach = getattr(part, 'reach', .022) / part.k
        for i in range(len(P)):
            o = Vector(P[i] + n[i] * reach * .6); h = tree.ray_cast(o, Vector(-n[i]), reach * 1.7); c = tree.find_nearest(Vector(P[i])) if h[0] is None else None; h = c if h[0] is None else h
            if h[0] is None: continue
            Q[i] = h[0]
        M = part.f.slope(Q, part.f.h * 1.1); away = (M * n).sum(1) < .25; M = np.where(away[:, None], n, M); C, h, R, *free = painter(Q, M); a = shade(part.out(Q), part.turn(M), parts); a = np.maximum(a, free[0]) if free else a; a = np.maximum(a, getattr(part, 'least', 0)); dens = part.k * np.sqrt(max(1e-12, np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum() / np.abs(np.cross(U[:, 1] - U[:, 0], U[:, 2] - U[:, 0])).sum())) / size          # metres for one dot
        hm = np.zeros((size, size), np.float32); have = np.zeros((size, size), bool); hm[J, I] = h * part.k; have[J, I] = True; gx = np.where(have & np.roll(have, 1, 1) & np.roll(have, -1, 1), (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) / (2 * dens), 0)[J, I]; gy = np.where(have & np.roll(have, 1, 0) & np.roll(have, -1, 0), (np.roll(hm, -1, 0) - np.roll(hm, 1, 0)) / (2 * dens), 0)[J, I]
        x, y, z = (M * t).sum(1) - gx, (M * b).sum(1) - gy, np.maximum((M * n).sum(1), .15); q = np.c_[x, y, z]; q /= np.linalg.norm(q, axis=1)[:, None]; r_ = (off[K] * W).sum(1); o_ = np.argsort(r_, kind='stable'); better = np.zeros(len(P), bool); last = np.full((size, size), -1); last[J[o_], I[o_]] = o_; better[last[last >= 0]] = True; j, i = J[better], I[better]; lit = .42 + .58 * a[better]; warm = np.c_[lit ** .82, lit, lit ** 1.06] if part.name in ('head', 'handL', 'handR') else np.repeat(lit[:, None], 3, 1); col[j, i] = C[better] * warm; nor[j, i] = np.c_[q[better, 0] * .5 + .5, .5 - q[better, 1] * .5, q[better, 2] * .5 + .5]; rough[j, i] = R[better]; full[j, i] = True
        say('   painted', part.name, len(P), 'dots, %.2f mm each' % (dens * 1e3))
    # beyond the islands' edges the nearest colour goes on
    from scipy.ndimage import distance_transform_edt
    k = distance_transform_edt(~full, return_distances=False, return_indices=True); return col[k[0], k[1]], nor[k[0], k[1]], rough[k[0], k[1]]
def unit_(q): return q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]
def spectacles(p, M, W):
    """frames, their arms lie on the ears; in the head's own frame"""
    V, T = [], []; V0 = M['V']
    def bar(pts, r, loop=False, wide=1.):
        pts = np.asarray(pts, float); n = len(pts); base = len(V); tn = np.roll(pts, -1, 0) - np.roll(pts, 1, 0) if loop else np.gradient(pts, axis=0); a = np.cross(tn, (1., 0, 0)); a = np.where(np.linalg.norm(a, axis=1)[:, None] < 1e-6, (0, 0, 1.), a); a = unit_(a); b = unit_(np.cross(tn, a))
        for q, u, w in zip(pts, a, b): V.extend([q + r * wide * u + r * w, q - r * wide * u + r * w, q - r * wide * u - r * w, q + r * wide * u - r * w])
        for i in range(n if loop else n - 1):
            for k in range(4): j = (i + 1) % n; x, y, z, w = base + 4 * i + k, base + 4 * i + (k + 1) % 4, base + 4 * j + (k + 1) % 4, base + 4 * j + k; T.extend([(x, y, z), (x, z, w)])
        if not loop: T.extend([(base, base + 2, base + 1), (base, base + 3, base + 2)]); e = base + 4 * (n - 1); T.extend([(e, e + 1, e + 2), (e, e + 2, e + 3)])
    r = .0011 if p['name'] == 'man_71' else .0016; rx, rz = .0245, .0175; x0 = V0[6][0] + .0035; ze = M['lid'][0]['mid'][2] - .0025
    for s in (1, -1): t = np.linspace(0, 2 * np.pi, 15)[:-1]; y = s * .0325 + rx * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .75; z = ze + rz * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .80; bar(np.c_[x0 - .9 * np.maximum(np.abs(y) - .012, 0) ** 1.35, y, z], r, True); e = M['ears'][0 if s > 0 else 1]; yo = s * (.0325 + rx); xh = x0 - .9 * .045 ** 1.35; bar([(xh, yo - s * .002, ze + .006), (xh - .001, s * .0640, ze + .007), (xh - .006, s * .0675, ze + .0075), ((xh + e[0]) / 2, s * (abs(e[1]) * .55 + .0675 * .45 + .0015), ze + .0085), (e[0] + .012, s * (abs(e[1]) + .0035), e[2] + .024), (e[0] - .010, s * (abs(e[1]) + .001), e[2] + .013)], r, False, 1.3)
    bar([(x0, -.0095, ze + .004), (x0 + .002, 0, ze + .0065), (x0, .0095, ze + .004)], r); V, T = np.array(V), np.array(T); q = V[T]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return V, T
def person(p, J, h=1.):
    """all parts, fine -> parts, {name: fine net}, marks"""
    P, H, M = [], {}, {}; k = p['tall'] ** .35 / 1.75 ** .35 * (.965 if p['sex'] == 'f' else 1.); hf, mk = face.head(dict(p['face'], age=p['age']), h=.0016 * h); tip = np.radians(p.get('nod', 4 if J.get('sit') else 2)); turn = np.radians(p.get('look', 0)); Ry = np.array([[np.cos(tip), 0, -np.sin(tip)], [0, 1, 0], [np.sin(tip), 0, np.cos(tip)]]); Rz = np.array([[np.cos(turn), np.sin(turn), 0], [-np.sin(turn), np.cos(turn), 0], [0, 0, 1]]); R = Ry @ Rz; piv = np.array([-.062, 0, -.055]); e = np.array([.027, 0, .026]); o = J['eye'] - (e - piv) * k - piv * k + (piv * k - piv * k @ R)          # nods and turns about the top of the neck
    hd = Part('head', hf, R, o, k); P.append(hd); M['head'] = mk; hh, crown = hair.make(p, hf, mk['bald'], h=.0019 * h); ha = Part('hair', hh, R, o, k); P.append(ha); M['crown'] = crown; mk['crown'] = crown; tf, tm = wear.top(p, J, .0036 * h); P.append(Part('top', tf)); M['top'] = tm; lf, lm = wear.legs(p, J, .0042 * h); P.append(Part('legs', lf)); M['legs'] = lm
    for n in 'LR':
        sf, sm = wear.shoe(p, J, n, .0030 * h); P.append(Part('shoe' + n, sf)); M['shoe' + n] = sm; R_ = J['hand' + n]; fore = R_ @ unit(J['el' + n] - J['wr' + n]); bf, bm = body.hand(size=p['hand'], grip=1 if J.get('sit') else 0, slim=p['slim'], old=p.get('old', 0) + .5 * (p['age'] > .7), h=.0015 * h, fore=fore); P.append(Part('hand' + n, bf, R_, J['wr' + n], p['hand'])); M['hand' + n] = bm
    for q in P: v, t = q.f.mesh(); H[q.name] = biggest(v, t)
    return P, H, M
def low(p, J, P, H, M):
    """the thin nets with their places on the picture"""
    out = []; hd = P[0]; ha = P[1]
    for q in P:
        V, T = H[q.name] if q.name != 'head' else biggest(*M['head']['plain'].mesh()); n = q.name; kind = 'hands' if 'hand' in n else 'shoes' if 'shoe' in n else n; w = None; want = WANT['sit' if J.get('sit') else 'stand'][kind]
        if n == 'head':          # what the hair hides, and the end of the neck, is not needed
            c = V[T].mean(1); hid = ha.f.at(c) < -.0035; low_ = c[:, 2] < -.168; V, T = tidy(V, T[~(hid | low_)]); w = np.clip(.10 + .55 * step(-V[:, 0], -.03, .02) + .35 * step(-V[:, 2], .085, .12) - 0, 0, 1); ear = np.min([np.linalg.norm(V - e, axis=1) for e in M['head']['ears']], 0); w = np.where(ear < .042, .22, w)
        if n in ('handL', 'handR'): c = V[T].mean(1); V, T = tidy(V, T[c[:, 0] > -.055])
        if n == 'hair': c = V[T].mean(1); V, T = tidy(V, T[hd.f.at(c) > -.006])
        if n == 'top': c = V[T].mean(1); V, T = tidy(V, T[P[3].f.at(c) > -.010])
        if n == 'legs': c = V[T].mean(1); V, T = tidy(V, T[P[2].f.at(c) > -.012])
        v, t = thinner(V, T, want, w); v, t = biggest(v, t, .01); x, y, a, b = PLACE[n]; m = .006
        u, off = lay(p, J, n, v, t, normals(v, t), M); u = u * [a - 2 * m, b - 2 * m] + [x + m, y + m]; out.append((q, v, t, np.clip(u, 0, 1), off))
    return out
def painters(p, J, P, M):
    ha = P[1]; hl = lambda Q: np.minimum(hair.line(p, Q), .0045 + 0 * Q[:, 0]) if True else None; d = dict(head=lambda Q, N: paint.skin(p, Q, N, M['head'], hair.line(p, Q)), hair=lambda Q, N: paint.hair(p, Q, N, M['crown']), top=lambda Q, N: paint.cloth(p, Q, N, 'top', J, M['top']), legs=lambda Q, N: paint.cloth(p, Q, N, 'legs', J, M['legs']))
    for n in 'LR': d['shoe' + n] = lambda Q, N, n=n: paint.cloth(p, Q, N, 'shoes', J, M['shoe' + n]); d['hand' + n] = lambda Q, N, n=n: paint.hands(p, Q, N, M['hand' + n])
    return d
def off_rim(X, ring=.180, thick=.0165):
    """the thin net's corners that lie inside the wheel's rim go out to its skin (the grip is made for a straight bar, and the rim is bent)"""
    a = np.radians(26.05); E = np.array([[np.sin(a), 0, np.cos(a)], [0, 1., 0], [np.cos(a), 0, -np.sin(a)]]); c = X @ E.T; r = np.hypot(c[:, 0], c[:, 1]); u, w = r - ring, c[:, 2]; d = np.maximum(np.hypot(u, w), 1e-6); k = np.where(d < thick, thick / d, 1.); s = (ring + u * k) / np.maximum(r, 1e-6); return np.c_[c[:, 0] * s, c[:, 1] * s, w * k] @ E
def join_up(p, L, M, P):
    """one net in the pose's frame -> corners, triangles, UV for every corner, normals, the part of every triangle"""
    V, T, U, N, W, n = [], [], [], [], [], 0
    for q, v, t, u, off in L:
        nn = q.turn(normals(v, t)); t = t[:, ::-1] if q.flip else t; u = u[:, ::-1] if q.flip else u; key = np.c_[t.ravel(), np.round(u.reshape(-1, 2) * 16384)].astype(int); k, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); V.append(q.out(v[k[:, 0]]) if q.name[:4] != 'hand' or not p.get('_sit') else off_rim(q.out(v[k[:, 0]]))); U.append(u.reshape(-1, 2)[i]); N.append(nn[k[:, 0]]); T.append(inv.reshape(-1, 3) + n); W += [q.name] * len(t); n += len(k)
    if p.get('glasses'):
        v, t = spectacles(p, M['head'], P[1]); f = P[0]; c = normals(v, t); x, y, a, b = PLACE['extra']; V.append(f.out(v)); N.append(f.turn(c)); U.append(np.tile([x + a / 2, y + b / 2], (len(v), 1))); T.append(t + n); W += ['glasses'] * len(t); n += len(v)
    return np.concatenate(V), np.concatenate(T), np.concatenate(U), np.concatenate(N), np.array(W)
def picture(a, path):
    from PIL import Image
    Image.fromarray((np.clip(a[::-1], 0, 1) * 255).round().astype('uint8')).save(path, quality=93, subsampling=0) if path.endswith('.jpg') else Image.fromarray((np.clip(a[::-1], 0, 1) * 255).round().astype('uint8')).save(path, optimize=True)
def make(name, how, out=None):
    p = people.BY[name]; J = body.sitting(p) if how == 'sit' else body.standing(p, 28.); P, H, M = person(p, J); say(name, how, 'fine:', {k: len(v[1]) for k, v in H.items()}); L = low(p, J, P, H, M); D = painters(p, J, P, M); C, N, R = bake([(q, v, t, u, off, D[q.name]) for q, v, t, u, off in L], H, P); d = os.path.join(HERE, 'pictures'); os.makedirs(d, exist_ok=True)
    if p.get('glasses'): x, y, a, b = [int(q * SIZE) for q in PLACE['extra']]; C[y:y + b, x:x + a] = np.array(p['glasses']) / 255; N[y:y + b, x:x + a] = (.5, .5, 1)
    picture(C, os.path.join(d, '%s_%s_colour.jpg' % (name, how))); picture(N, os.path.join(d, '%s_%s_normal.jpg' % (name, how))); V, T, U, NN, W = join_up(dict(p, _sit=how == 'sit'), L, M, P); say(name, how, len(T), 'triangles', {k: int((W == k).sum()) for k in dict.fromkeys(W.tolist())}); return dict(v=V, f=T, uv=U, n=NN, part=W, J=J, p=p, P=P, L=L, M=M, H=H)
WORK = os.environ.get('WORK', '/tmp/people'); PARTS = ['head', 'hair', 'top', 'legs', 'shoeL', 'handL', 'shoeR', 'handR', 'glasses']
def keep(r, name, how):
    """one person as he is, for pack()"""
    os.makedirs(WORK, exist_ok=True); J = r['J'] if how == 'sit' else body.standing(r['p']); m = dict(neck=J['neck'] + [.0, 0, .02], wristL=J['wrL'], wristR=J['wrR'], hips=J['hip'] + J['spine'] * .10, ankleL=J['anL'], ankleR=J['anR']); np.savez(os.path.join(WORK, '%s_%s.npz' % (name, how)), marks=json.dumps({k: np.round(v, 4).tolist() for k, v in m.items()}), J=json.dumps({k: (v.tolist() if isinstance(v, np.ndarray) else v) for k, v in r['J'].items()}), **{k: r[k] for k in ('v', 'f', 'uv', 'n', 'part')})
def moved(Z, p):
    """who was made with his arms held away: standing at ease, and his 24 poses -> corners, normals, poses, metres of a step"""
    import walk
    T = Z['f']; vp = np.empty(len(Z['v']), object); vp[T.ravel()] = np.repeat(Z['part'], 3); J = {k: (np.array(v) if isinstance(v, list) else v) for k, v in json.loads(str(Z['J'])).items()}; V, N = Z['v'].astype(float), Z['n'].astype(float); W = walk.weights(V, vp.astype(str), J, p['top'][0] == 'coat', T); a, b = walk.put(V, N, W, J, *walk.hang(J)); A, go = walk.walk(V, N, W, J); return a, b, A, go
def pack(how):
    """all that are there -> out/drivers.json.gz or out/walkers.json.gz, materials.json"""
    f = dict(sit='drivers', stand='walkers')[how]; P = {}; mats = []; R = lambda a, k: np.round(np.asarray(a, float), k).tolist()
    for p in people.P:
        q = os.path.join(WORK, '%s_%s.npz' % (p['name'], how))
        if not os.path.isfile(q): continue
        Z = np.load(q); n = p['name']; V, N = Z['v'].astype(float), Z['n'].astype(float)
        if how == 'stand': V, N, A, go = moved(Z, p)
        d = dict(v=R(V, 4), f=Z['f'].tolist(), uv=R(Z['uv'], 5), n=R(N, 3), part=[PARTS.index(k) for k in Z['part'].tolist()], marks=json.loads(str(Z['marks'])))
        if how == 'stand': d.update(poses=[np.round(a * 1e4).astype(int).ravel().tolist() for a in A], stride=round(go, 3), seconds=round(go / 1.32, 2), tall=p['tall'])
        P[('SM_Driver_' if how == 'sit' else 'SM_Walker_') + n] = {'person_%s_%s' % (n, how): d}; mats.append(dict(name='person_%s_%s' % (n, how), colour=list(people.BY[n]['top'][1]), picture='pictures/%s_%s_colour.jpg' % (n, how), normal='pictures/%s_%s_normal.jpg' % (n, how), roughness=.62, metallic=0, what=people.BY[n]['what']))
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); J = dict(origin=[0, 0, 0], frame='metres, x forward, y to the left, z up; ' + ('0 is the middle of the steering wheel' if how == 'sit' else '0 is the ground between the feet; poses: 24 moments of one whole step, corners in tenths of a millimetre, stride: how far it goes, seconds: how long it takes'), parts=PARTS, pieces=P)
    with open(os.path.join(HERE, 'out', f + '.json.gz'), 'wb') as g: g.write(gzip.compress(json.dumps(J, separators=(',', ':')).encode(), 9, mtime=0))
    F_ = os.path.join(HERE, 'materials.json'); old = json.load(open(F_)) if os.path.isfile(F_) else []; names = {m['name'] for m in mats}; json.dump([m for m in old if m['name'] not in names] + mats, open(F_, 'w'), indent=1); say(f, len(P), 'people', os.path.getsize(os.path.join(HERE, 'out', f + '.json.gz')) // 1024, 'kB')
if __name__ == '__main__':
    how = sys.argv[1]
    if how == 'pack': [pack(h) for h in sys.argv[2:] or ('sit', 'stand')]; sys.exit()
    for n in sys.argv[2:] or list(people.BY):
        r = make(n, how); keep(r, n, how); q = {k: r[k] for k in ('v', 'f', 'uv', 'n', 'part')}
        if how == 'stand': q['v'], q['n'], _, _ = moved(np.load(os.path.join(WORK, '%s_stand.npz' % n)), r['p'])
        np.savez('/tmp/pp_%s_%s.npz' % (n, how), **q); r = None
