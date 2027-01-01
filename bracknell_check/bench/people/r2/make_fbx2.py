"""The eight who walk as FBX with a skeleton (job 42, second round), beside out/walkers.json.gz, which holds the same as 24 sets of corners.     python make_fbx2.py [names]   -> out/fbx/SK_Walker_<name>.fbx
Two materials: person_<name>_stand, and person_<name>_hair (masked, two-sided).  15 bones under one root, at most four bones a corner, made with the arms held 28 degrees away from the body; one animation "walk", 24 pictures and the first again, on the spot: the game moves him by `stride` metres in `seconds` (out/fbx/walk.json).
Centimetres, z up, he looks along +x.  Read back at the end and measured against the 24 sets of corners.   Never imported into Unreal."""
import gzip, json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]; import walk, body, people2
WORK = os.environ.get('WORK', '/tmp/people2'); OUT = os.path.join(HERE, 'out', 'fbx'); os.makedirs(OUT, exist_ok=True)
TREE = dict(hips='root', chest='hips', head='chest', armL='chest', armR='chest', foreL='armL', foreR='armR', thighL='hips', thighR='hips', shinL='thighL', shinR='thighR', footL='shinL', footR='shinR', toesL='footL', toesR='footR'); END = dict(hips='chest', chest='head', armL='foreL', armR='foreR', thighL='shinL', thighR='shinR', shinL='footL', shinR='footR', footL='toesL', footR='toesR')
def four(W): i = np.argsort(-W, axis=1)[:, 4:]; W = W.copy(); np.put_along_axis(W, i, 0, 1); W[W < .01] = 0; return W / W.sum(1, keepdims=True)
def one(name):
    p = people2.BY[name]; Z = np.load(os.path.join(WORK, name + '_stand.npz')); T = Z['f']; hair = 'hv' in Z.files; vp = np.empty(len(Z['v']), object); vp[T.ravel()] = np.repeat(Z['part'], 3); J = {k: (np.array(v) if isinstance(v, list) else v) for k, v in json.loads(str(Z['J'])).items()}; V, N, U = Z['v'].astype(float), Z['n'].astype(float), Z['uv']; W = four(walk.weights(V, vp.astype(str), J, p['top'][0] == 'coat', T)); nb = len(T)
    if hair: HV = Z['hv'].astype(float); W = np.r_[W, four(walk.weights(HV, np.full(len(HV), 'head'), J))]; T = np.r_[T, Z['hf'] + len(V)]; V, N, U = np.r_[V, HV], np.r_[N, Z['hn'].astype(float)], np.r_[U, Z['huv']]
    S = .775 * J['H']; P = walk.pivots(J)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .01; sc.render.fps = 24
    m = bpy.data.meshes.new(name); m.from_pydata((V * 100).tolist(), [], T.tolist()); l = m.uv_layers.new(name='UV'); l.data.foreach_set('uv', U.astype(np.float32)[T.ravel()].ravel()); m.polygons.foreach_set('use_smooth', [True] * len(T)); m.normals_split_custom_set_from_vertices(N.tolist()); m.materials.append(bpy.data.materials.new('person_%s_stand' % name))
    if hair: m.materials.append(bpy.data.materials.new('person_%s_hair' % name)); m.polygons.foreach_set('material_index', (np.arange(len(T)) >= nb).astype(np.int32))
    o = bpy.data.objects.new('SK_Walker_' + name, m); sc.collection.objects.link(o)
    a = bpy.data.armatures.new('skeleton'); A = bpy.data.objects.new('skeleton', a); sc.collection.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT'); b = a.edit_bones.new('root'); b.head, b.tail = (0, 0, 0), (0, 0, 20)
    for n in walk.BONES:
        b = a.edit_bones.new(n); h = P[n]; e = P[END[n]] if n in END else h + ({'head': (0, 0, .16), 'toesL': (.07, 0, 0), 'toesR': (.07, 0, 0)}.get(n) if n in ('head', 'toesL', 'toesR') else walk.unit(J['wr' + n[-1]] - J['el' + n[-1]]) * np.linalg.norm(J['wr' + n[-1]] - J['el' + n[-1]])); b.head, b.tail = (h * 100).tolist(), (np.asarray(e) * 100).tolist(); b.parent = a.edit_bones[TREE[n]]
    bpy.ops.object.mode_set(mode='OBJECT'); o.parent = A; md = o.modifiers.new('skeleton', 'ARMATURE'); md.object = A
    for i, n in enumerate(walk.BONES):
        g = o.vertex_groups.new(name=n); w = W[:, i]
        for k in np.flatnonzero(w): g.add([int(k)], float(w[k]), 'REPLACE')
    A.animation_data_create(); A.animation_data.action = bpy.data.actions.new('walk'); sc.frame_start, sc.frame_end = 0, 24; order = ['root'] + walk.BONES
    for f in range(25):
        G, O = walk.turns(J, S, (f % 24) / 24.); sc.frame_set(f)
        for n in walk.BONES:
            pb = A.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; R = np.eye(4); R[:3, :3] = G[n]; R[:3, 3] = O[n] * 100 - G[n] @ (P[n] * 100); pb.matrix = Matrix(R.tolist()) @ a.bones[n].matrix_local; bpy.context.view_layer.update(); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
    for q in bpy.data.objects: q.select_set(q in (o, A))
    path = os.path.join(OUT, 'SK_Walker_%s.fbx' % name); bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Y', axis_up='Z', add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0., mesh_smooth_type='FACE', use_tspace=False, path_mode='STRIP')
    # read it back
    want = np.array([walk.put(V, N, W, J, *walk.turns(J, S, f / 24.))[0] for f in (0, 5, 11, 18)]); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24; bpy.ops.import_scene.fbx(filepath=path); o = next(q for q in bpy.data.objects if q.type == 'MESH'); worst = 0; a = next(q for q in bpy.data.objects if q.type == 'ARMATURE'); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for b in a.data.edit_bones: b.use_connect = False          # Blender ties bones together when it reads a file; a tied bone can't move
    bpy.ops.object.mode_set(mode='OBJECT'); first = min(int(x.frame_range[0]) for x in bpy.data.actions)
    for f, w in zip((0, 5, 11, 18), want):
        bpy.context.scene.frame_set(first + f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); X = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get('co', X); X = X.reshape(-1, 3); Mx = np.array(e.matrix_world); X = X @ Mx[:3, :3].T + Mx[:3, 3]; k = 1. if abs(X[:, 2]).max() < 10 else .01; worst = max(worst, np.linalg.norm(X * k - w, axis=1).max() if len(X) == len(w) else 9e9)
    print('SK_Walker_%-9s %5d corners, %5d triangles, %d kB; read back: at most %.2f mm from the 24 sets of corners' % (name, len(V), len(T), os.path.getsize(path) // 1024, worst * 1000), flush=True); return dict(stride=round(S, 3), seconds=round(S / 1.32, 2), tall=p['tall'], materials=['person_%s_stand' % name] + ['person_%s_hair' % name] * hair)
if __name__ == '__main__': R = {n: one(n) for n in sys.argv[1:] or [q['name'] for q in people2.P] if os.path.isfile(os.path.join(WORK, n + '_stand.npz'))}; f = os.path.join(OUT, 'walk.json'); old = json.load(open(f)) if os.path.isfile(f) else {}; old.update(R); json.dump(old, open(f, 'w'), indent=1)
