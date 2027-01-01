"""Three people of Microsoft's Rocketbox library (MIT licence, LICENSE_rocketbox.txt), brought into the form of our own walkers (../r2/out/fbx): one FBX each with a skeleton and five movements (walk, stand, and since 1 January 2027 stop, halt and go: ../stops.py), pictures, materials.json, walk.json.
    python make_rb.py <folder of the library> [names]          needs Blender as a Python module (bpy), numpy, Pillow
What it changes: centimetres, z up, he looks along +x; the walk on the spot; hair strips once instead of twice; relief with green down, as Unreal wants it; the old shine picture turned into roughness; a sign on the back pockets painted over.
More of the library: one line in WHO.  More movements: one more entry in `moves`."""
import json, math, os, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); import stops
WHO = [dict(name='rb_woman_40', src='Female_Adult_09', moves=dict(walk='xy/f_walk_neutral', stand='static/f_idle_waiting_01'), what='a woman of about 40, brown hair in a knot, long cardigan, dark trousers'),
       dict(name='rb_man_60', src='Male_Adult_03', moves=dict(walk='xy/m_walk_neutral_01', stand='static/m_idle_waiting_01'), what='a man of about 60, thin grey hair, checked jacket, dark red shirt'),
       dict(name='rb_man_35', src='Male_Adult_12', moves=dict(walk='xy/m_walk_fast_01', stand='static/m_idle_waiting_01'), what='a man of about 35, short black hair, denim jacket, white T-shirt, jeans', signs=[(1800, 138, 1948, 224), (128, 126, 272, 212)])]
FACE = ('Eye', 'Jaw', 'Lip', 'Tongue', 'Mouth', 'Masseter', 'Caninus', 'lip', 'Cheek', 'eyebrow', 'Nose')
TURN = Matrix.Rotation(math.radians(90), 4, 'Z')          # the library's people look along -y

def load(f):
    old, olda = set(bpy.data.objects), set(bpy.data.actions); bpy.ops.import_scene.fbx(filepath=f); return [o for o in bpy.data.objects if o not in old]

def rigid(M): r = M.to_3x3().normalized(); return Matrix.Translation(M.translation) @ r.to_4x4()

def movement(lib, name):
    """-> pictures a second, rest places, and for every picture the place of every bone (metres, turned to +x)"""
    new = load(os.path.join(lib, 'Assets', 'Animations', 'all_animations_max_motextr_%s.max.fbx' % name)); a = next(o for o in new if o.type == 'ARMATURE'); first, last = map(int, a.animation_data.action.frame_range); sc = bpy.context.scene; L = []
    for f in range(first, last + 1): sc.frame_set(f); W = TURN @ a.matrix_world; L.append({b.name: rigid(W @ b.matrix) for b in a.pose.bones if 'Nub' not in b.name})
    sc.frame_set(first); W = TURN @ a.matrix_world; rest = {b.name: rigid(W @ b.matrix_local) for b in a.data.bones}; fps = sc.render.fps; [bpy.data.objects.remove(o) for o in new]; return fps, rest, L

def person(lib, src):
    """-> the mesh in metres (looking along +x), bones at rest, who hangs on whom"""
    import bmesh
    new = load(os.path.join(lib, 'Assets', 'Avatars', 'Adults', src, 'Export', src + '.fbx')); a = next(o for o in new if o.type == 'ARMATURE'); o = next(q for q in new if q.type == 'MESH'); W = TURN @ a.matrix_world; B = {b.name: rigid(W @ b.matrix_local) for b in a.data.bones}; up = {b.name: b.parent.name if b.parent else None for b in a.data.bones}; order = [b.name for b in a.data.bones]; long = {b.name: max(.01, (W.to_3x3() @ (b.tail_local - b.head_local)).length) for b in a.data.bones}
    o.modifiers.clear(); m = o.data; m.transform(TURN @ o.matrix_world); H = B['Bip01 Head'].translation; b = bmesh.new(); b.from_mesh(m); seen = {}; hair = {i for i, q in enumerate(m.materials) if 'opacity' in q.name}
    for f in b.faces:
        if f.material_index in hair: seen.setdefault(tuple(sorted(tuple(round(c, 5) for c in v.co) for v in f.verts)), []).append(f)
    gone = []
    for L in seen.values(): L.sort(key=lambda f: -f.normal.dot((f.calc_center_median() - H).normalized())); gone += L[1:]
    bmesh.ops.delete(b, geom=gone, context='FACES_ONLY'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(m); b.free(); o.parent = None; o.matrix_world = Matrix.Identity(4); bpy.data.objects.remove(a); return o, B, up, order, long, len(gone)

def follow(B, up, order, fps, rest, L, walking):
    """his own bones, led by the movement: every bone takes the movement's direction and keeps his own length; the face moves as much as there, from his own face"""
    leg = lambda R: (R['Bip01 L Thigh'].translation - R['Bip01 L Calf'].translation).length + (R['Bip01 L Calf'].translation - R['Bip01 L Foot'].translation).length; k = leg(B) / leg(rest); N = len(L) - 1; go = (L[N]['Bip01 Pelvis'].translation - L[0]['Bip01 Pelvis'].translation) * k if walking else Vector((0, 0, 0)); mid = Vector(np.mean([[*(A['Bip01 Pelvis'].translation * k - go * f / N)] for f, A in enumerate(L)], axis=0).tolist()); mid.z = 0; out = []
    for f, A in enumerate(L):
        P = {}
        for n in order:
            u = up[n]
            if u is None: P[n] = Matrix.Translation(A[n].translation * k - go * f / N - mid) @ A[n].to_3x3().to_4x4(); continue
            at = P[u] @ B[u].inverted() @ B[n]
            if any(q in n for q in FACE): P[n] = at @ ((rest[u].inverted() @ rest[n]).inverted() @ (A[u].inverted() @ A[n]))
            else: P[n] = Matrix.Translation(at.translation) @ A[n].to_3x3().to_4x4()
        out.append(P)
    # the last picture has to be the first again: what is missing is spread over the last eight
    for n in order:
        a, z = out[0][n], out[N][n]; dt = a.translation - z.translation; dq = a.to_quaternion() @ z.to_quaternion().inverted()
        for j in range(8): w = 1 - j / 8; M = out[N - j][n]; out[N - j][n] = Matrix.Translation(M.translation + dt * w) @ (dq.slerp(dq.__class__(), 1 - w) @ M.to_quaternion()).to_matrix().to_4x4()
    if walking: planted(out, go, B, up, order)
    return out, go.length, N / fps

def planted(P, go, B, up, order):
    """while a foot stands, it stays on its spot although the game moves him on evenly: the leg gives way at hip and knee.  P: one whole step on the spot, first picture = last"""
    N = len(P) - 1; kids = {}
    for n in order: kids.setdefault(up[n], []).append(n)
    def below(n): return [n] + [q for k in kids.get(n, []) for q in below(k)]
    for s in 'LR':
        hip, knee, foot, toe = ('Bip01 %s %s' % (s, q) for q in ('Thigh', 'Calf', 'Foot', 'Toe0')); W = np.array([[*(P[f][toe].translation + go * f / N)] for f in range(N)]); T = np.r_[W, W + np.array(go)]; v = np.linalg.norm(np.diff(np.r_[T, T[:1] + 2 * np.array(go)], axis=0), axis=1)[:2 * N]; down = (W[:, 2] < W[:, 2].min() + .016) & (v[:N] < .45 * go.length / N * 1.); D = np.zeros((N, 3)); w = np.zeros(N)
        if not down.any() or down.all(): continue
        a = next(i for i in range(N) if down[i] and not down[i - 1]); run = [a + i for i in range(N) if all(down[(a + j) % N] for j in range(i + 1))]; mid = np.median(T[run], axis=0) if run[-1] < 2 * N else T[run[0]]
        for i in run: D[i % N] = (mid - T[i]) * [1, 1, 0]; w[i % N] = 1
        for j in range(1, 5):          # the swinging foot takes over little by little
            for i, e in ((run[0] - j, run[0]), (run[-1] + j, run[-1])):
                if not w[i % N]: D[i % N] = D[e % N] * (1 - j / 5); w[i % N] = .5
        for f in range(N + 1):
            d = Vector(D[f % N].tolist()); Q = P[f]
            if d.length < 1e-5: continue
            H, K, A = (Q[q].translation.copy() for q in (hip, knee, foot)); A1 = A + d; a_, b_ = (K - H).length, (A - K).length; c = A1 - H; L = min(c.length, (a_ + b_) * .9995); c = c.normalized() * L; A1 = H + c; x = (a_ * a_ - b_ * b_ + L * L) / (2 * L); y = math.sqrt(max(a_ * a_ - x * x, 0)); e = (K - H) - c.normalized() * (K - H).dot(c.normalized()); K1 = H + c.normalized() * x + e.normalized() * y; r1 = (K - H).rotation_difference(K1 - H).to_matrix().to_4x4(); r2 = (A - K).rotation_difference(A1 - K1).to_matrix().to_4x4(); turn = lambda q, at, to, r: Matrix.Translation(to) @ r @ Matrix.Translation(-at) @ q; low = below(foot)
            Q[hip] = turn(Q[hip], H, H, r1); Q[knee] = turn(Q[knee], K, K1, r2)
            for q in low: Q[q] = Matrix.Translation(A1 - A) @ Q[q]
    return P

def curves(A, name, B, up, order, P):
    act = bpy.data.actions.new(name); slot = act.slots.new(id_type='OBJECT', name=A.name); bag = act.layers.new('all').strips.new(type='KEYFRAME').channelbag(slot, ensure=True); n_ = len(P); T = np.arange(n_, dtype=np.float32); cm = lambda M: Matrix.Translation(M.translation * 100) @ M.to_3x3().to_4x4(); C = {n: cm(B[n]) for n in order}
    for n in order:
        u = up[n]; loc = np.empty((n_, 3)); rot = np.empty((n_, 4))
        for f, p in enumerate(P): base = cm(p[u]) @ C[u].inverted() @ C[n] if u else C[n]; d = base.inverted() @ cm(p[n]); loc[f] = d.translation; rot[f] = d.to_quaternion()
        for f in range(1, n_): rot[f] *= 1 if rot[f] @ rot[f - 1] >= 0 else -1          # no turning the long way round
        for path, V in (('location', loc), ('rotation_quaternion', rot)):
            for i in range(V.shape[1]): c = bag.fcurves.new('pose.bones["%s"].%s' % (n, path), index=i); c.keyframe_points.add(n_); c.keyframe_points.foreach_set('co', np.c_[T, V[:, i].astype(np.float32)].ravel()); c.update()
    return act, slot

def write(lib, w):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = {k: movement(lib, v) for k, v in w['moves'].items()}; o, B, up, order, long, twice = person(lib, w['src']); n = w['name']; [bpy.data.actions.remove(x) for x in list(bpy.data.actions)]; fps = M['walk'][0]; sc.render.fps = fps; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = .01; o.data.transform(Matrix.Scale(100, 4)); o.name = 'SK_Walker_' + n; mats = []
    for i, m in enumerate(o.data.materials): e = '' if '_body' in m.name else '_head' if '_head' in m.name else '_hair'; q = bpy.data.materials.new('person_' + n + e); o.data.materials[i] = q; mats.append((e, m.name.split('.')[0]))
    a = bpy.data.armatures.new('skeleton'); A = bpy.data.objects.new('skeleton', a); sc.collection.objects.link(A); bpy.context.view_layer.objects.active = A; bpy.ops.object.mode_set(mode='EDIT'); r = a.edit_bones.new('root'); r.head, r.tail = (0, 0, 0), (0, 0, 20)
    for k in order: b = a.edit_bones.new(k); b.head, b.tail = (0, 0, 0), (0, long[k] * 100, 0); b.matrix = Matrix.Translation(B[k].translation * 100) @ B[k].to_3x3().to_4x4(); b.parent = a.edit_bones[up[k] or 'root']
    bpy.ops.object.mode_set(mode='OBJECT'); o.parent = A; o.modifiers.new('skeleton', 'ARMATURE').object = A; A.animation_data_create(); info = {}; want = {}
    for p in A.pose.bones: p.rotation_mode = 'QUATERNION'
    for k, (f_, rest, L) in M.items(): P, go, t = follow(B, up, order, f_, rest, L, k == 'walk'); act, slot = curves(A, k, B, up, order, P); A.animation_data.action = act; A.animation_data.action_slot = slot; info[k] = (go, t, len(P)); want[k] = P
    # coming to a stand, setting off (../stops.py): made out of his own walk and the first picture of his waiting
    arr = lambda P: {b: np.array(P[b]) for b in order}; go, t_ = info['walk'][:2]; st = stops.Steps(order, up, {s: tuple('Bip01 %s %s' % (s, q) for q in ('Thigh', 'Calf', 'Foot', 'Toe0')) for s in 'LR'}, [arr(P) for P in want['walk']], arr(want['stand'][0]), go, t_); short = round(stops.SECONDS * fps); moves = {}
    for k in ('stop', 'halt', 'go'):
        L, t, told = getattr(st, k)(short); c = st.check(L, t, k, told); print('   %s %-4s %s' % (n, k, '; '.join('%s %.1f' % q for q in c.items())), flush=True); P = [{b: Matrix(M[b].tolist()) for b in order} for M in L]; act, slot = curves(A, k, B, up, order, P); A.animation_data.action = act; A.animation_data.action_slot = slot; info[k] = (0, short / fps, len(P)); want[k] = P; moves[k] = stops.told(t, told, k, st.v, short, fps)
    A.animation_data.action = None
    for p in A.pose.bones: p.matrix_basis = Matrix.Identity(4)          # written in the made pose, so that the file's rest is that pose
    sc.frame_start, sc.frame_end = 0, max(v[2] for v in info.values()) - 1; [q.select_set(q in (o, A)) for q in bpy.data.objects]; D = os.path.join(HERE, 'out', 'fbx'); os.makedirs(D, exist_ok=True); path = os.path.join(D, 'SK_Walker_%s.fbx' % n)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'}, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Y', axis_up='Z', add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_simplify_factor=.1, mesh_smooth_type='FACE', use_tspace=False, path_mode='STRIP')
    z = np.array([v.co.z for v in o.data.vertices]); o.data.calc_loop_triangles(); print('%s: %d triangles (%d strips that lay there twice are gone), %d bones, %.2f m tall, %d kB; walk %.2f m in %.2f s, stand %.1f s' % (n, len(o.data.loop_triangles), twice, len(order), z.max() / 100, os.path.getsize(path) // 1024, *info['walk'][:2], info['stand'][1]), flush=True)
    np.savez_compressed(os.path.join(os.environ.get('WORK', '/tmp'), n + '_want.npz'), order=order, **{k: np.array([[np.array(P[b]) for b in order] for P in v], np.float32) for k, v in want.items()}, rest=np.array([np.array(B[b]) for b in order], np.float32))
    return dict(stride=round(info['walk'][0], 3), seconds=round(info['walk'][1], 3), stand=round(info['stand'][1], 2), tall=round(float(z.max()) / 100, 2), materials=['person_' + n + e for e, _ in mats], moves=moves), mats

SEAT = dict(rb_woman_40=('woman_42', 1.74), rb_man_60=('man_55', 1.81), rb_man_35=('man_36', 1.81))          # at the wheel: whose measures they take (../r2/people2.py), and how tall they are
def driver(lib, w):
    import seat
    bpy.ops.wm.read_factory_settings(use_empty=True); o, B, up, order, long, _ = person(lib, w['src']); m = o.data; m.calc_loop_triangles(); V = np.array([v.co for v in m.vertices]); T = np.array([t.vertices for t in m.loop_triangles]); L = np.array([t.loops for t in m.loop_triangles]); mi = np.array([t.material_index for t in m.loop_triangles]); uv = np.array([q.uv for q in m.uv_layers.active.data]); cn = np.array([q.vector for q in m.corner_normals]); N = np.zeros((len(V), 3)); np.add.at(N, T.ravel(), cn[L.ravel()]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; names = [g.name for g in o.vertex_groups]; W = np.zeros((len(V), len(names)))
    for v in m.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    like, tall = SEAT[w['name']]; print(w['name']); X, N1, _, _ = seat.drive(dict(V=V, N=N, W=W, names=names, B=B, up=up, order=order), dict(seat.people2.BY[like], tall=tall)); hd = [i for i, n in enumerate(names) if 'Hand' in n or 'Finger' in n]; mats = ['person_' + w['name'] + ('' if '_body' in q.name else '_head' if '_head' in q.name else '_hair') for q in m.materials]; return seat.split(X, N1, T, uv[L], mi, mats, W[:, hd].sum(1) > .5)

def without(i, shine, boxes):
    """threads of a sign on a pocket: the shine picture shows where they run; the cloth round them closes the gap -> colour, shine"""
    a = np.asarray(i).astype(float).copy(); s = np.asarray(shine.convert('L')).astype(float).copy(); im = lambda q, f: np.asarray(Image.fromarray(q.astype(np.uint8)).filter(f)).astype(float)
    for x0, y0, x1, y1 in boxes:
        q = s[y0:y1, x0:x1]; m = im((q - im(q, ImageFilter.MedianFilter(15)) > 12) * 255, ImageFilter.MaxFilter(7)) > 0; m[[0, -1]] = m[:, [0, -1]] = False; yy, xx = np.nonzero(m); h, w = m.shape
        for A in (a, s[..., None]):
            p = A[y0:y1, x0:x1].copy(); soft = np.stack([im(p[..., k], ImageFilter.GaussianBlur(3)) for k in range(p.shape[2])], -1); fine = p - soft; p[m] = np.median(p[~m], axis=0)
            for _ in range(400): p[yy, xx] = (p[yy - 1, xx] + p[yy + 1, xx] + p[yy, xx - 1] + p[yy, xx + 1]) / 4          # smooth from the edges inwards
            for y, x in zip(yy, xx):          # and the weave of a spot close by
                for dy, dx in ((13, 0), (-13, 0), (0, 17), (0, -17), (19, 9), (-19, -9), (23, -15)):
                    if 0 <= y + dy < h and 0 <= x + dx < w and not m[y + dy, x + dx]: p[y, x] += fine[y + dy, x + dx]; break
            A[y0:y1, x0:x1][m] = p[m]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), Image.fromarray(np.clip(s, 0, 255).astype(np.uint8))

def pictures(lib, w, mats):
    D = os.path.join(HERE, 'pictures'); os.makedirs(D, exist_ok=True); T = os.path.join(lib, 'Assets', 'Avatars', 'Adults', w['src'], 'Textures'); out = []
    for e, src in mats:
        n = w['name'] + e; g = lambda q: Image.open(os.path.join(T, src + q + '.tga')); c = g('_color'); m = dict(name='person_' + n)
        if e == '_hair': c.save(os.path.join(D, n + '.png'), optimize=True); z = np.asarray(c).astype(float); out.append(dict(m, colour=[int(v) for v in z[z[..., 3] > 200][:, :3].mean(0)], picture='pictures/%s.png' % n, roughness=.7, metallic=0, clip=.4, two_sided=1, what='hair and lashes of ' + w['what'].split(',')[0])); continue
        c = c.convert('RGB'); s = g('_specular').convert('L')
        if e == '' and w.get('signs'): c, s = without(c, s, w['signs'])
        c.save(os.path.join(D, n + '_colour.jpg'), quality=92, subsampling=0); r = np.asarray(g('_normal').convert('RGB')).copy(); r[..., 1] = 255 - r[..., 1]; Image.fromarray(r).save(os.path.join(D, n + '_normal.jpg'), quality=93, subsampling=0); q = np.asarray(s.resize((1024, 1024), Image.LANCZOS)).astype(float) / 255; x = np.zeros((1024, 1024, 3), np.uint8); x[..., 1] = np.round((.78 - .5 * q) * 255); Image.fromarray(x).save(os.path.join(D, n + '_extra.jpg'), quality=92, subsampling=0)
        out.append(dict(m, colour=[int(v) for v in np.asarray(c.resize((64, 64))).reshape(-1, 3).mean(0)], picture='pictures/%s_colour.jpg' % n, normal='pictures/%s_normal.jpg' % n, extra='pictures/%s_extra.jpg' % n, roughness=.7, metallic=0, two_sided=1, what=('head, eyes and mouth of ' if e else 'clothes, hands and shoes of ') + w['what']))
    return out

if __name__ == '__main__':
    sys.path.insert(0, HERE); lib = os.path.abspath(sys.argv[1]); N = sys.argv[2:]; walk, mats = {}, []
    for f, old in (('out/fbx/walk.json', walk), ('materials.json', None)):
        if N and os.path.isfile(os.path.join(HERE, f)): J = json.load(open(os.path.join(HERE, f))); (walk.update(J) if old is not None else mats.extend(m for m in J if not any(m['name'] in ('person_' + n, 'person_' + n + '_head', 'person_' + n + '_hair') for n in N)))
    for w in WHO:
        if N and w['name'] not in N: continue
        walk[w['name']], m = write(lib, w); mats += pictures(lib, w, m)
    json.dump(walk, open(os.path.join(HERE, 'out/fbx/walk.json'), 'w'), indent=1); json.dump(mats, open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); print(len(mats), 'materials')
    if not N: import seat; p = os.path.join(HERE, 'out', 'drivers.json.gz'); seat.save(p, {'SM_Driver_' + w['name']: driver(lib, w) for w in WHO}); seat.measure(p)
