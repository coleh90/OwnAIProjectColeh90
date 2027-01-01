"""Draping for make2.py (job 42, second round): a Piece of clothing (x.V, x.F, x.T, x.FT, x.W) falls on the body while the body goes from rest into a pose of rig.py (Blender's cloth, no window).     1 January 2027
    from drape import drape
    x.pose['bind'] = drape(x, H, S, turn, shift, 'jumper')          # turn, shift: what rig.standing() or rig.seated() gave
It returns the corners of make2.finer(x.V, x.F, x.T, x.FT) in the same order.  One subdivision (14 mm), about 40 to 60 s on one core.  It empties Blender's scene, as net() does."""
import time
import numpy as np
import bpy
import rig, mh
from scipy.spatial import cKDTree
# mass counts for each corner, so these hold for faces of about 14 mm
KIND = dict(shirt=dict(quality=8, mass=.15, tension_stiffness=15, compression_stiffness=15, shear_stiffness=5, bending_stiffness=.5, tension_damping=5, compression_damping=5, shear_damping=5, bending_damping=.5),
            jumper=dict(quality=8, mass=.35, tension_stiffness=8, compression_stiffness=8, shear_stiffness=3, bending_stiffness=12, tension_damping=10, compression_damping=10, shear_damping=10, bending_damping=1),
            denim=dict(quality=10, mass=.6, tension_stiffness=40, compression_stiffness=40, shear_stiffness=25, bending_stiffness=10, tension_damping=25, compression_damping=25, shear_damping=25, bending_damping=1))
def fine(V, F):
    """one round subdivision -> corners (MakeHuman's own first), faces"""
    bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new('m'); m.from_pydata(np.asarray(V, float).tolist(), [], [f if f[3] >= 0 else f[:3] for f in np.asarray(F).tolist()]); o = bpy.data.objects.new('o', m); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('s', 'SUBSURF'); d.levels = d.render_levels = 1
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', v); return v.reshape(-1, 3), np.array([p.vertices[:] for p in e.polygons])
def moving(name, K, F, move):
    """an object that goes through the sets of corners K, one after the other"""
    m = bpy.data.meshes.new(name); m.from_pydata(K[0].tolist(), [], [f for f in F.tolist()]); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='rest')
    at = np.linspace(1, move + 1, len(K))
    for i, k in enumerate(K[1:], 1):
        s = o.shape_key_add(name='k%d' % i); s.data.foreach_set('co', k.astype(np.float32).ravel())
        for j, w in ((i - 1, 0.), (i, 1.), (i + 1, 0.)):
            if j < len(K): s.value = w; s.keyframe_insert('value', frame=float(at[j]))
    a = m.shape_keys.animation_data.action; curves = a.fcurves if hasattr(a, 'fcurves') else [c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
    for c in curves:
        for p in c.keyframe_points: p.interpolation = 'LINEAR'
    return o
def group(o, name, w):
    g = o.vertex_groups.new(name=name); q = np.round(np.clip(w, 0, 1), 2)
    for v in np.unique(q[q > 0]): g.add(np.flatnonzero(q == v).tolist(), float(v), 'REPLACE')
def drape(x, H, S, turn, shift, kind='jumper', under=(), ease=0., move=28, rest=18, steps=10, grip=.18, band=.5, cuffs=False, told=True):
    """under: other Pieces that lie below (trousers); ease: cm of girth added evenly; grip: how much cuffs draw in; band: the hem's share of that; cuffs: they stay at the wrist (at the wheel, or the sleeves ride up and show a gap)"""
    t0 = time.time(); b = H.b; nb = b.nbody; V = x.V.copy()
    if ease: V = V + rig.normals4(V, x.F) * ease / 100 / (2 * np.pi)
    Fb = b.F[b.body]; B0 = H.V[:nb].copy(); M = rig.near(Fb, nb); z = B0[:, 2]; ch = np.clip((z - S.head['spine03'][2]) / .05, 0, 1) * np.clip((S.head['neck01'][2] - .03 - z) / .05, 0, 1) * (B0[:, 0] > .0) * (np.abs(B0[:, 1]) < .17); S0 = B0.copy()
    for _ in range(150): S0 = S0 + ch[:, None] * .5 * (M @ S0 - S0)          # a smoother chest: cloth goes straight across
    poses = []
    for w in np.linspace(0, 1, steps + 1): w = w * w * (3 - 2 * w); A, t, _, _ = S.go({k: rig.part(R, w) for k, R in turn.items()}, np.asarray(shift) * w); poses.append((A, t))
    K = []; f4 = None
    for A, t in poses: v, f4 = fine(rig.skin(V, x.W, A, t), x.F); K.append(v)
    U = [[fine(rig.skin(u.V, u.W, A, t), u.F) for A, t in poses] for u in under]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; end = move + rest; sc.frame_start, sc.frame_end = 1, end; sc.render.fps = 24
    keep = Fb[(H.V[Fb][..., 2].max(1) < S.head['neck03'][2]) & (H.V[Fb][..., 2].min(1) > S.head['lowerleg01.L'][2])]; u_, i_ = np.unique(keep, return_inverse=True); fb = i_.reshape(keep.shape); hit = [moving('body', [rig.skin(S0, S.W[:nb], A, t)[u_] for A, t in poses], fb, move)] + [moving('under', [k[0] for k in u], u[0][1], move) for u in U]
    g = moving('cloth', K, f4, move); v = K[0]; e = np.sort(np.concatenate([f4[:, [0, 1]], f4[:, [1, 2]], f4[:, [2, 3]], f4[:, [3, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); i = np.unique(u[c == 1]); sh = S.head['upperarm01.L']; el = S.head['lowerarm01.L']
    top = x.kind == 'top'; ring = i[(v[i, 2] > sh[2] - .06) & (np.abs(v[i, 1]) < .14)] if top else i[v[i, 2] > S.head['upperleg01.L'][2] - .02]; pin = np.clip(1 - cKDTree(v[ring]).query(v)[0] / (.030 if top else .045), 0, 1) ** .5; wr = i[np.abs(v[i, 1]) > abs(el[1]) * .8]; pin = np.maximum(pin, np.clip(1 - cKDTree(v[wr]).query(v)[0] / .025, 0, 1) ** .5) if top and cuffs and len(wr) else pin; group(g, 'pin', pin); s = np.zeros(len(v))
    if top:
        for q in (1, -1):
            k = i[v[i, 1] * q > abs(el[1]) * .8]
            if len(k): s = np.maximum(s, np.clip(1.6 - cKDTree(v[k]).query(v)[0] / .035, 0, 1))
        k = i[(v[i, 2] < S.head['spine05'][2] + .12) & (np.abs(v[i, 1]) < .30)]; s = np.maximum(s, band * np.clip(1.6 - cKDTree(v[k]).query(v)[0] / .045, 0, 1)) if len(k) else s
    group(g, 'shrink', s)
    free = np.setdiff1d(i, ring); group(g, 'stiff', np.clip(1.3 - cKDTree(v[free]).query(v)[0] / .020, 0, 1) if len(free) else np.zeros(len(v)))          # a hem is two layers sewn together: it doesn't crumple
    for o in hit: o.modifiers.new('hit', 'COLLISION'); o.collision.thickness_outer = .003; o.collision.thickness_inner = .01; o.collision.cloth_friction = 5; o.collision.use_culling = True
    m = g.modifiers.new('cloth', 'CLOTH'); st = m.settings; [setattr(st, k, q) for k, q in KIND[kind].items()]; st.vertex_group_mass = 'pin'; st.pin_stiffness = 1.
    st.vertex_group_bending = 'stiff'; st.bending_stiffness_max = max(40., 3 * st.bending_stiffness)
    if grip: st.vertex_group_shrink = 'shrink'; st.shrink_min, st.shrink_max = 0., grip
    c = m.collision_settings; c.distance_min = .004; c.collision_quality = 4; c.friction = 5; c.use_self_collision = False; m.point_cache.frame_start, m.point_cache.frame_end = 1, end
    for f in range(1, end + 1): sc.frame_set(f)
    e = g.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', r); r = r.reshape(-1, 3)
    if told: print('   draped %s as %s: %d corners, %.0f s, moved against plain skinning by %.0f mm in the middle' % (x.name, kind, len(r), time.time() - t0, 1e3 * np.median(np.linalg.norm(r - K[-1], axis=1))), flush=True)
    return r
