"""The player as FBX with a skeleton, in the form of our other walkers.     python make_player.py [names]      needs Blender as a Python module (bpy), numpy, scipy, Pillow, and Rocketbox' folder in ROCKETBOX
1. paint_head.py, paint_clothes.py (pictures into WORK)   2. this: out/fbx/SK_Walker_<name>.fbx with `walk`, `stand`, `run`; out/drivers.json.gz (at the wheel); pictures/; materials.json; out/fbx/walk.json"""
import json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from PIL import Image
import parts
from parts import HERE, LIB, WORK, RB, HS, PL
import seat, people2
OUTFITS = [dict(name='player', body='Male_Adult_16', hair='curls', top='dye', cut='tee', what='curls, purple tie-dyed T-shirt, jeans'), dict(name='player_short', body='Male_Adult_16', hair='short', top='gold', cut='tee', what='cropped hair, yellow T-shirt, jeans'), dict(name='player_hoodie', body='Male_Adult_20', hair='curls', top='hoodie', cut='hoodie', what='curls, dark hoodie, dark jeans')]
MOVES = dict(walk='xy/m_walk_fast_01', stand='static/m_idle_waiting_01', run='xy/m_run_neutral'); PATCH = dict(dark=(1630, 1560), pale=(1810, 1560))
def smooth(V, T):
    """normals: corners that lie on one spot share theirs"""
    g, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); s = np.zeros((len(g), 3)); [np.add.at(s, inv[T[:, k]], c) for k in range(3)]; return (s / np.maximum(np.linalg.norm(s, axis=1), 1e-12)[:, None])[inv]
def pieces(o):
    """everything of one outfit in one net -> corners, triangles, UV per triangle corner, material of each triangle, weights, normals"""
    b = parts.body(o['body']); V, T, L, mi, uv, h, E, W, names = (b[k] for k in ('V', 'T', 'L', 'mi', 'uv', 'h', 'E', 'W', 'names')); q = uv[L]; keep = np.ones(len(T), bool)
    if o['cut'] == 'tee': keep = ~((mi != h) & (q[:, :, 0] > .36).all(1) & (q[:, :, 0] < .63).all(1) & (q[:, :, 1] < .130).all(1))          # no watch
    T, q, mi = T[keep], q[keep], (mi[keep] == h).astype(int); N = smooth(V, T); hd = names.index('Bip01 Head')
    def add(v, t, u, m, n):
        nonlocal V, T, q, mi, W, N
        w = np.zeros((len(v), W.shape[1]), np.float32); w[:, hd] = 1; T = np.r_[T, np.asarray(t) + len(V)]; V = np.r_[V, E + HS * np.asarray(v)]; q = np.r_[q, u]; mi = np.r_[mi, np.full(len(t), m)]; W = np.r_[W, w]; N = np.r_[N, n]
    g, gt, pale = parts.glasses(); own = gt.ravel(); add(g[own], np.arange(len(own)).reshape(-1, 3), np.array([[(PATCH['pale' if p else 'dark'][0] / 2048, 1 - PATCH['pale' if p else 'dark'][1] / 2048)] * 3 for p in pale]), 1, np.repeat((lambda c: c / np.maximum(np.linalg.norm(c, axis=1), 1e-12)[:, None])(np.cross(g[gt[:, 1]] - g[gt[:, 0]], g[gt[:, 2]] - g[gt[:, 0]])), 3, 0))
    if o['hair'] == 'short': v, t, u, n, k = parts.cropped(); add(v, t, u[t], 2, n)
    else: (cv, ct, cu), (rv, rt, ru, rn), c0, k = parts.curly(); cn = PL.unit_(cv - c0); add(cv, ct, cu.reshape(-1, 3, 2), 2, cn); add(rv, rt, ru.reshape(-1, 3, 2), 2, rn)
    used = np.unique(T); m = np.full(len(V), -1); m[used] = np.arange(len(used)); return dict(b, V=V[used], T=m[T], q=q, mi=mi, W=W[used], N=N[used], tufts=k)
def driver(o):
    bpy.ops.wm.read_factory_settings(use_empty=True); d = pieces(o); print(o['name']); X, N, _, _ = seat.drive(d, people2.ME); hd = [i for i, n in enumerate(d['names']) if 'Hand' in n or 'Finger' in n]; return seat.split(X, N, d['T'], d['q'], d['mi'], ['person_' + o['name'], 'person_player_head', 'person_player_hair'], d['W'][:, hd].sum(1) > .5)
def write(o):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = {k: RB.movement(LIB, v) for k, v in MOVES.items()}; d = pieces(o); [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]; [bpy.data.actions.remove(x) for x in list(bpy.data.actions)]; [bpy.data.meshes.remove(x) for x in list(bpy.data.meshes)]; n = o['name']; sc.render.fps = M['walk'][0]; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .01; V, T = d['V'] * 100, d['T']
    m = bpy.data.meshes.new(n); m.from_pydata(V.tolist(), [], T.tolist()); l = m.uv_layers.new(name='UV'); l.data.foreach_set('uv', d['q'].astype(np.float32).ravel()); m.polygons.foreach_set('use_smooth', [True] * len(T)); mats = ['person_' + n, 'person_player_head', 'person_player_hair']; [m.materials.append(bpy.data.materials.get(x) or bpy.data.materials.new(x)) for x in mats]; m.polygons.foreach_set('material_index', d['mi'].astype(np.int32)); assert len(m.polygons) == len(T); m.normals_split_custom_set_from_vertices(d['N'].tolist()); ob = bpy.data.objects.new('SK_Walker_' + n, m); sc.collection.objects.link(ob)
    a = bpy.data.armatures.new('skeleton'); A = bpy.data.objects.new('skeleton', a); sc.collection.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT'); r = a.edit_bones.new('root'); r.head, r.tail = (0, 0, 0), (0, 0, 20); B, up, order = d['B'], d['up'], d['order']
    for k in order: b = a.edit_bones.new(k); b.head, b.tail = (0, 0, 0), (0, d['long'][k] * 100, 0); b.matrix = Matrix.Translation(B[k].translation * 100) @ B[k].to_3x3().to_4x4(); b.parent = a.edit_bones[up[k] or 'root']
    bpy.ops.object.mode_set(mode='OBJECT'); ob.parent = A; ob.modifiers.new('skeleton', 'ARMATURE').object = A; A.animation_data_create()
    for i, k in enumerate(d['names']):
        w = d['W'][:, i]; g = ob.vertex_groups.new(name=k)
        for j in np.flatnonzero(w > 1e-4): g.add([int(j)], float(w[j]), 'REPLACE')
    for p in A.pose.bones: p.rotation_mode = 'QUATERNION'
    info, want = {}, {}
    for k, (fps, rest, L) in M.items(): P, go, t = RB.follow(B, up, order, fps, rest, L, k != 'stand'); act, slot = RB.curves(A, k, B, up, order, P); info[k] = (go, t, len(P)); want[k] = P
    A.animation_data.action = None
    for p in A.pose.bones: p.matrix_basis = Matrix.Identity(4)
    sc.frame_start, sc.frame_end = 0, max(v[2] for v in info.values()) - 1; [x.select_set(x in (ob, A)) for x in bpy.data.objects]; D = os.path.join(HERE, 'out', 'fbx'); os.makedirs(D, exist_ok=True); path = os.path.join(D, 'SK_Walker_%s.fbx' % n)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Y', axis_up='Z', add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=.1, mesh_smooth_type='FACE', use_tspace=False, path_mode='STRIP')
    c = np.bincount(d['mi'], minlength=3); print('%s: %d triangles (body %d, head and glasses %d, hair %d), %d kB; walk %.2f m in %.2f s, run %.2f m in %.2f s, stand %.0f s' % (n, len(T), *c, os.path.getsize(path) // 1024, *info['walk'][:2], *info['run'][:2], info['stand'][1]), flush=True)
    np.savez_compressed(os.path.join(WORK, n + '_want.npz'), order=order, rest=np.array([np.array(B[b]) for b in order], np.float32), **{k: np.array([[np.array(P[b]) for b in order] for P in v], np.float32) for k, v in want.items()}); np.savez_compressed(os.path.join(WORK, n + '_parts.npz'), **{k: d[k] for k in ('V', 'T', 'q', 'mi', 'W', 'N', 'names', 'E')}, order=order, rest=np.array([np.array(B[b]) for b in order]), up=np.array([up[b] or '' for b in order]))
    return dict(stride=round(info['walk'][0], 3), seconds=round(info['walk'][1], 3), run=dict(stride=round(info['run'][0], 3), seconds=round(info['run'][1], 3)), stand=round(info['stand'][1], 2), tall=parts.TALL, materials=mats)
def pictures():
    D = os.path.join(HERE, 'pictures'); os.makedirs(D, exist_ok=True); I = lambda n: Image.open(os.path.join(WORK, n + '.png')).convert('RGB'); out = []
    def relief(src, n): r = np.asarray(I(src)).copy(); r[..., 1] = 255 - r[..., 1]; Image.fromarray(r).save(os.path.join(D, n), quality=93, subsampling=0)
    def extra(src, n): x = np.zeros((1024, 1024, 3), np.uint8); x[..., 1] = np.asarray(I(src).resize((1024, 1024), Image.LANCZOS))[..., 0]; Image.fromarray(x).save(os.path.join(D, n), quality=92, subsampling=0)
    for c in ('tee', 'hoodie'): relief(c + '_normal', 'player_%s_normal.jpg' % c); extra(c + '_rough', 'player_%s_extra.jpg' % c)
    for o in OUTFITS: i = I(o['top'] + '_colour'); i.save(os.path.join(D, o['name'] + '_colour.jpg'), quality=92, subsampling=0); out.append(dict(name='person_' + o['name'], colour=[int(v) for v in np.asarray(i.resize((64, 64))).reshape(-1, 3).mean(0)], picture='pictures/%s_colour.jpg' % o['name'], normal='pictures/player_%s_normal.jpg' % o['cut'], extra='pictures/player_%s_extra.jpg' % o['cut'], roughness=.7, metallic=0, two_sided=1, what='the player, clothes and hands: ' + o['what']))
    i = I('head_colour'); i.save(os.path.join(D, 'player_head_colour.jpg'), quality=94, subsampling=0); relief('head_normal', 'player_head_normal.jpg'); extra('head_rough', 'player_head_extra.jpg'); out.append(dict(name='person_player_head', colour=[150, 98, 68], picture='pictures/player_head_colour.jpg', normal='pictures/player_head_normal.jpg', extra='pictures/player_head_extra.jpg', roughness=.7, metallic=0, two_sided=1, what='the player, head, eyes, mouth and glasses'))
    f = os.path.join(D, 'player_hair.png'); PL.curl_picture(f); out.append(dict(name='person_player_hair', colour=[46, 34, 28], picture='pictures/player_hair.png', roughness=.85, metallic=0, clip=.4, two_sided=1, what="the player's curls")); json.dump(out, open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); print(len(out), 'materials')
if __name__ == '__main__':
    f = os.path.join(HERE, 'out/fbx/walk.json'); J = json.load(open(f)) if os.path.isfile(f) and len(sys.argv) > 1 else {}
    for o in OUTFITS:
        if len(sys.argv) < 2 or o['name'] in sys.argv[1:]: J[o['name']] = write(o)
    json.dump(J, open(f, 'w'), indent=1)
    if len(sys.argv) < 2 or 'drivers' in sys.argv: p_ = os.path.join(HERE, 'out', 'drivers.json.gz'); seat.save(p_, {'SM_Driver_' + o['name']: driver(o) for o in OUTFITS}); seat.measure(p_)
    if len(sys.argv) < 2 or 'pictures' in sys.argv: pictures()
