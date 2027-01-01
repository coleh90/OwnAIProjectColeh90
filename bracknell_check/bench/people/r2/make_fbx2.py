"""The eight who walk as FBX with a skeleton (job 42, second round), beside out/walkers.json.gz, which holds the same as 24 sets of corners.     python make_fbx2.py [names]   -> out/fbx/SK_Walker_<name>.fbx
Two materials: person_<name>, and person_<name>_hair (masked, two-sided).  15 bones under one root, at most four bones a corner, made with the arms held 20 degrees away from the body; one animation "walk", 24 pictures and the first again, on the spot: the game moves him by `stride` metres in `seconds` (out/fbx/walk.json).
A second animation in the same file, "stand": 8 seconds of waiting, to be repeated.   Since 1 January 2027 three more, "stop", "halt" and "go" (../stops.py): from walking to the first picture of "stand" (with the one foot first or with the other) and back, each to be played in .8 s while the game slows him down or sets him going evenly; walk.json says at which moment of a step they begin and end.
Centimetres, z up, he looks along +x.  Read back at the end and measured against the 24 sets of corners.   Never imported into Unreal."""
import gzip, json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]; import walk, body, people2, stops
SLOW = {'man_71': .86, 'woman_62': .95}          # so much of their pace they walk in the town (walkers/make_walkers.py)
WORK = os.environ.get('WORK', '/tmp/people2'); OUT = os.path.join(HERE, 'out', 'fbx'); os.makedirs(OUT, exist_ok=True)
TREE = dict(hips='root', chest='hips', head='chest', armL='chest', armR='chest', foreL='armL', foreR='armR', thighL='hips', thighR='hips', shinL='thighL', shinR='thighR', footL='shinL', footR='shinR', toesL='footL', toesR='footR'); END = dict(hips='chest', chest='head', armL='foreL', armR='foreR', thighL='shinL', thighR='shinR', shinL='footL', shinR='footR', footL='toesL', footR='toesR')
def four(W): i = np.argsort(-W, axis=1)[:, 4:]; W = W.copy(); np.put_along_axis(W, i, 0, 1); W[W < .01] = 0; return W / W.sum(1, keepdims=True)
def at_ease(Z, V, W, J):
    """where the 15 bones are when he stands at ease: the turn and the shift that bring each bone's corners from the made pose to that one"""
    E = np.r_[Z['e'].astype(float), Z['he'].astype(float)] if 'hv' in Z.files else Z['e'].astype(float); G, O, p = {}, {}, walk.pivots(J)
    for i, n in enumerate(walk.BONES):
        w = np.where(W[:, i] > .55, W[:, i] ** 2, 0); w = w / w.sum(); a, b = w @ V, w @ E; u, _, v = np.linalg.svd(((V - a) * w[:, None]).T @ (E - b)); R = v.T @ np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))]) @ u.T; G[n], O[n] = R, R @ (p[n] - a) + b
    return G, O, E
def waiting(G, O, t):
    """t from 0 to 1 in 8 seconds: he breathes twice, looks a little to both sides, the arms hang and move a little; hips and legs stay"""
    c, s = np.cos, np.sin; ry = lambda a: np.array([[c(a), 0, s(a)], [0, 1, 0], [-s(a), 0, c(a)]]); rz = lambda a: np.array([[c(a), -s(a), 0], [s(a), c(a), 0], [0, 0, 1]]); rx = lambda a: np.array([[1, 0, 0], [0, c(a), -s(a)], [0, s(a), c(a)]]); d = np.radians; G, O = dict(G), dict(O); up = s(4 * np.pi * t)
    def go(M, at, bones):
        for n in bones: G[n], O[n] = M @ G[n], M @ (O[n] - at) + at
    go(ry(d(-.55 * up)) @ rz(d(.8 * s(2 * np.pi * t))), O['chest'].copy(), ['chest', 'head', 'armL', 'armR', 'foreL', 'foreR']); go(rz(d(5. * s(2 * np.pi * t) + 2. * s(4 * np.pi * t + .7))) @ ry(d(.5 * up)), O['head'].copy(), ['head'])
    for n, q in (('L', 1), ('R', -1)): go(rx(d(q * .45 * up)) @ ry(d(.7 * s(2 * np.pi * t + q))), O['arm' + n].copy(), ['arm' + n, 'fore' + n])
    return G, O
def keys(A, a, P, G, O, f):
    for n in walk.BONES:
        pb = A.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; R = np.eye(4); R[:3, :3] = G[n]; R[:3, 3] = O[n] * 100 - G[n] @ (P[n] * 100); pb.matrix = Matrix(R.tolist()) @ a.bones[n].matrix_local; bpy.context.view_layer.update(); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_quaternion', frame=f)
def write(path): bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Y', axis_up='Z', add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0., mesh_smooth_type='FACE', use_tspace=False, path_mode='STRIP')
def one(name):
    p = people2.BY[name]; Z = np.load(os.path.join(WORK, name + '.npz')); J = {k: (np.array(v) if isinstance(v, list) else v) for k, v in json.loads(str(Z['J'])).items()}; hair = 'hv' in Z.files; V, N, U, T, W = Z['v'].astype(float), Z['n'].astype(float), Z['uv'], Z['f'], four(Z['w'].astype(float)); nb = len(T); S = .775 * J['H']; P = walk.pivots(J)
    if hair: W = np.r_[W, four(Z['hw'].astype(float))]; T = np.r_[T, Z['hf'] + len(V)]; V, N, U = np.r_[V, Z['hv'].astype(float)], np.r_[N, Z['hn'].astype(float)], np.r_[U, Z['huv']]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .01; sc.render.fps = 24
    m = bpy.data.meshes.new(name); m.from_pydata((V * 100).tolist(), [], T.tolist()); l = m.uv_layers.new(name='UV'); l.data.foreach_set('uv', U.astype(np.float32)[T.ravel()].ravel()); m.polygons.foreach_set('use_smooth', [True] * len(T)); m.normals_split_custom_set_from_vertices(N.tolist()); m.materials.append(bpy.data.materials.new('person_%s' % name))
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
        keys(A, a, P, G, O, f)
    for q in bpy.data.objects: q.select_set(q in (o, A))
    # standing and waiting
    G0, O0, E_ = at_ease(Z, V, W, J); far = np.linalg.norm(walk.put(V, N, W, J, G0, O0)[0] - E_, axis=1) * 1e3; A.animation_data.action = bpy.data.actions.new('stand'); sc.frame_end = 192
    for f in range(0, 193, 4): sc.frame_set(f); keys(A, a, P, *waiting(G0, O0, (f % 192) / 192.), f)
    # coming to a stand, setting off
    pose = lambda G, O: {n: np.r_[np.c_[G[n], O[n]], [[0, 0, 0, 1]]] for n in walk.BONES}; st = stops.Steps(walk.BONES, {k: None if v == 'root' else v for k, v in TREE.items()}, {k: ('thigh' + k, 'shin' + k, 'foot' + k, 'toes' + k) for k in 'LR'}, [pose(*walk.turns(J, S, (f % 24) / 24.)) for f in range(25)], pose(*waiting(G0, O0, 0.)), S, S / 1.32, 1.32 * SLOW.get(name, 1.)); short = round(stops.SECONDS * 24); MOVES = {}; POSES = {}
    for kind in ('stop', 'halt', 'go'):
        L, t, info = getattr(st, kind)(short); c = st.check(L, t, kind, info); print('   %-4s %s' % (kind, '; '.join('%s %.1f' % q for q in c.items()))); assert c['begin'] < 12 and c['end'] < 12 and c['slide'] < 12 and c['quick'] < 1.6 and c['miss'] < 5, c; A.animation_data.action = bpy.data.actions.new(kind); MOVES[kind] = stops.told(t, info, kind, st.v, short, 24); POSES[kind] = L
        for f, M in enumerate(L): sc.frame_set(f); keys(A, a, P, {n: M[n][:3, :3] for n in walk.BONES}, {n: M[n][:3, 3] for n in walk.BONES}, f)
    path = os.path.join(OUT, 'SK_Walker_%s.fbx' % name); write(path)
    # read it back
    of = lambda M: ({n: M[n][:3, :3] for n in walk.BONES}, {n: M[n][:3, 3] for n in walk.BONES}); want = [('walk', f, walk.put(V, N, W, J, *walk.turns(J, S, f / 24.))[0]) for f in (0, 5, 11, 18)] + [('stand', f, walk.put(V, N, W, J, *waiting(G0, O0, f / 192.))[0]) for f in (0, 48, 100, 148)] + [(k, f, walk.put(V, N, W, J, *of(POSES[k][f]))[0]) for k in ('stop', 'halt', 'go') for f in (0, 6, 12, short)]; low = {k: min(walk.put(V, N, W, J, *of(M))[0][:, 2].min() for M in L) for k, L in POSES.items()}; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24; bpy.ops.import_scene.fbx(filepath=path); o = next(q for q in bpy.data.objects if q.type == 'MESH'); worst = 0; a = next(q for q in bpy.data.objects if q.type == 'ARMATURE'); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for b in a.data.edit_bones: b.use_connect = False          # Blender ties bones together when it reads a file; a tied bone can't move
    bpy.ops.object.mode_set(mode='OBJECT'); acts = {k: x for x in bpy.data.actions for k in ('walk', 'stand', 'stop', 'halt', 'go') if x.name.split('|')[-1].split('.')[0] == k or '|%s|' % k in x.name}; n_ = {k: int(round(x.frame_range[1] - x.frame_range[0])) + 1 for k, x in acts.items()}; assert n_ == dict(walk=25, stand=193, stop=short + 1, halt=short + 1, go=short + 1), (n_, [x.name for x in bpy.data.actions])
    for long, f, w in want:
        x = acts[long]; first = int(x.frame_range[0]); a.animation_data.action = x
        if len(x.slots): a.animation_data.action_slot = x.slots[0]
        bpy.context.scene.frame_set(first + f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q = e.to_mesh(); X = np.empty(len(q.vertices) * 3, np.float32); q.vertices.foreach_get('co', X); X = X.reshape(-1, 3); Mx = np.array(e.matrix_world); X = X @ Mx[:3, :3].T + Mx[:3, 3]; k = 1. if abs(X[:, 2]).max() < 10 else .01; worst = max(worst, np.linalg.norm(X * k - w, axis=1).max() if len(X) == len(w) else 9e9)
    print('SK_Walker_%-9s %5d corners, %5d triangles, %d kB; read back: at most %.2f mm from what it should be, in all five movements; lowest corner while stopping %.0f mm, setting off %.0f mm; at ease: %.0f mm from the shape in walkers.json.gz on average, %.0f at most' % (name, len(V), len(T), os.path.getsize(path) // 1024, worst * 1000, min(low['stop'], low['halt']) * 1000, low['go'] * 1000, far.mean(), far.max()), flush=True); return dict(stride=round(S, 3), seconds=round(S / 1.32, 2), tall=p['tall'], materials=['person_%s' % name] + ['person_%s_hair' % name] * hair, moves=MOVES)
if __name__ == '__main__': R = {n: one(n) for n in sys.argv[1:] or [q['name'] for q in people2.P] if os.path.isfile(os.path.join(WORK, n + '.npz'))}; f = os.path.join(OUT, 'walk.json'); old = json.load(open(f)) if os.path.isfile(f) else {}; old.update(R); json.dump(old, open(f, 'w'), indent=1)
