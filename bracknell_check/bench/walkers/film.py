"""What the player would see of the people, picture after picture (job 47): the real walkers_r1.py decides, the stand-in for Unreal moves, Blender draws.  The ground is flat and empty: no houses, nothing of the game.
    python film.py <folder for the pictures> [1400] [--from -931.5 -1352 30] [--at 600] [--secs 10] [--fps 12] [--size 960] [--samples 10] [--share 0.5] [--two]
--from: metres east and south of the town's origin, and where he looks (degrees, as in Unreal).  --two: the two at the bus stop.  Then:  ffmpeg -framerate 12 -i %04d.jpg -pix_fmt yuv420p film.mp4
Needs bpy, numpy, shapely."""
import array, json, math, os, shutil, sys, tempfile
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); B = os.path.dirname(HERE); P = os.path.join(B, 'people')
import unreal as U, importlib.util
A = sys.argv[1:]; out = os.path.abspath(A[0]); os.makedirs(out, exist_ok=True); LAB = A[1] if len(A) > 1 and A[1].isdigit() else '1400'
def opt(n, d, k=1): i = A.index('--' + n) if '--' + n in A else None; return d if i is None else [float(v) for v in A[i + 1:i + 1 + k]] if k > 1 else type(d)(float(A[i + 1]))
X, Y, YAW = opt('from', [-931.5, -1352.0, 30.0], 3); AT, SECS, FPS, SIZE, SAMPLES, SHARE = opt('at', 600.0), opt('secs', 10.0), opt('fps', 12), opt('size', 960), opt('samples', 10), opt('share', .5); TWO = '--two' in A; FOV = 90.0
# ---------------------------------------------------------------- what the script does
T = tempfile.mkdtemp(); os.makedirs(T + '/traffic'); shutil.copy(os.path.join(HERE, 'walkers_r1.py'), T); shutil.copy(os.path.join(HERE, 'walkers_%s.bin' % LAB), T + '/traffic'); q = importlib.util.spec_from_file_location('walkers_r1', T + '/walkers_r1.py'); W = importlib.util.module_from_spec(q); q.loader.exec_module(W); WJ = {}
for d in ('rocketbox', 'r2'):
    for n, v in json.load(open(os.path.join(P, d, 'out/fbx/walk.json'))).items(): WJ[n] = d; U.SECONDS[n] = dict(walk=v['seconds'], stand=v.get('stand', 8.0), **{k: m['seconds'] for k, m in v['moves'].items()})
U.PLAYING[0] = False; W.bring_in(P); W.prepare(); U.PLAYING[0] = True; R = W.load(LAB); R['Z'] = array.array('f', [7600.0]) * len(R['X']); w, p = U.World(), U.Actor('player')
if TWO: a = W.CROWN['up'] / W.R2D; W.CROWN['z'] = 7600.0; X, Y = W.CROWN['spot'][0] / 100, W.CROWN['spot'][1] / 100; YAW = W.CROWN['up'] + 4
W.show('two' if TWO else 'all'); W.share(SHARE); shots = []
for k in range(int((SECS + 2) * 60)):
    U.NOW[0] += 1 / 60; p.loc = U.Vector(X * 100, Y * 100, 7765.0); p.rot = U.Rotator(0.0, 0.0, YAW); W.tick(w, p, AT - 2 + k / 60, LAB, 1 / 60)
    if k >= 120 and (k - 120) % round(60 / FPS) == 0: shots.append([(m.fig, m.c.anim.path.rsplit('_', 1)[1], m.c._now(), m.c.loc.x / 100 - X, -(m.c.loc.y / 100 - Y), m.c.loc.z / 100 - 76.0, -m.c.rot.yaw, m.a.scale) for m in list(W.S['shown'].values()) + list(W.S['two'] or ())])
shutil.rmtree(T); print('%d pictures, %.0f people in each' % (len(shots), sum(map(len, shots)) / len(shots)), flush=True)
# ---------------------------------------------------------------- how it looks
import bpy, numpy as np
from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; FIG = {}
def plain(n, c, r=.7): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
def paint(m, D):
    n = m.name.split('.')[0].replace('person_', ''); F = sorted(os.listdir(D)); f = next((os.path.join(D, q) for q in F if q.startswith(n + '_colour') or q.startswith(n + '.') or q.startswith(n + '_hair.') or (n.endswith('_hair') and q.startswith(n))), None); q = plain('p_' + n, (.5, .5, .5)); t = q.node_tree; b = t.nodes['Principled BSDF']
    if f:
        c = t.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(f); t.links.new(c.outputs[0], b.inputs['Base Color'])
        if n.endswith('_hair'): g = t.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .4; t.links.new(c.outputs[1], g.inputs[0]); t.links.new(g.outputs[0], b.inputs['Alpha'])
    return q
def figure(n):
    if n not in FIG:
        was = set(bpy.data.objects); acts = set(bpy.data.actions); D = os.path.join(P, WJ[n]); bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'out/fbx/SK_Walker_%s.fbx' % n)); new = [o for o in bpy.data.objects if o not in was]; a = next(o for o in new if o.type == 'ARMATURE'); o = next(o for o in new if o.type == 'MESH'); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
        for b in a.data.edit_bones: b.use_connect = False
        bpy.ops.object.mode_set(mode='OBJECT'); act = {k: x for x in bpy.data.actions if x not in acts for k in W.NAMES if '|%s|' % k in x.name or x.name.split('|')[-1].split('.')[0] == k}; o.hide_render = a.hide_render = True; FIG[n] = (a, o, act, [paint(m, os.path.join(D, 'pictures')) for m in o.data.materials], .01 if max(o.dimensions) > 10 else 1.0, {}); a.hide_viewport = True
    return FIG[n]
def pose(n, kind, t):
    """the figure at second t of a movement, as a mesh in metres; kept for who looks the same"""
    a, o, act, M, k, kept = figure(n); key = (kind, round(t * 30))
    if key not in kept:
        x = act[kind]; a.hide_viewport = False; a.animation_data.action = x
        if len(x.slots): a.animation_data.action_slot = x.slots[0]
        f0, f1 = x.frame_range; f = f0 + min(1.0, key[1] / 30 / U.SECONDS[n][kind]) * (f1 - f0); sc.frame_set(int(f), subframe=f - int(f)); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = bpy.data.meshes.new_from_object(e); big = max(v.co.length for v in list(m.vertices)[:50]) * e.matrix_world.to_scale()[0] > 10; m.transform(Matrix.Scale(k if big else 1.0, 4) @ e.matrix_world); [m.materials.__setitem__(j, q) for j, q in enumerate(M)]; m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); kept[key] = m; a.hide_viewport = True
    return kept[key]
g = bpy.data.meshes.new('g'); g.from_pydata([(-400, -400, 0), (400, -400, 0), (400, 400, 0), (-400, 400, 0)], [], [(0, 1, 2, 3)]); gm = plain('ground', (.42, .40, .37), .85); t = gm.node_tree; br = t.nodes.new('ShaderNodeTexBrick'); co = t.nodes.new('ShaderNodeTexCoord'); t.links.new(co.outputs['Object'], br.inputs['Vector']); t.links.new(br.outputs['Color'], t.nodes['Principled BSDF'].inputs['Base Color'])
for k, v in (('Color1', (.40, .38, .35, 1)), ('Color2', (.34, .33, .31, 1)), ('Mortar', (.20, .19, .18, 1)), ('Scale', 1.0), ('Mortar Size', .006), ('Brick Width', .6), ('Row Height', .4)): br.inputs[k].default_value = v
g.materials.append(gm); sc.collection.objects.link(bpy.data.objects.new('g', g)); wo = bpy.data.worlds.new('w'); sc.world = wo; wo.use_nodes = True; bg = wo.node_tree.nodes['Background']; bg.inputs[0].default_value = (.60, .68, .80, 1); bg.inputs[1].default_value = .9; s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.0; s.data.angle = .03; s.rotation_euler = (math.radians(50), 0, math.radians(200)); sc.collection.objects.link(s)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(FOV); cam.data.clip_end = 900; yaw = math.radians(-YAW); cam.location = (0, 0, 1.65); cam.rotation_euler = (Vector((math.cos(yaw), math.sin(yaw), -.06))).to_track_quat('-Z', 'Y').to_euler()
r = sc.render; r.resolution_x = SIZE; r.resolution_y = SIZE * 9 // 16; r.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 12; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88; sc.view_settings.view_transform = 'AgX'; r.use_persistent_data = True
for i, L in enumerate(shots):
    f = os.path.join(out, '%04d.jpg' % i)
    if os.path.exists(f): continue
    O = []
    for n, kind, t, x, y, z, a, scale in L:
        d = math.hypot(x, y); off = abs((math.degrees(math.atan2(y, x)) + YAW + 180) % 360 - 180)
        if d > 130 or off > FOV / 2 + 8 and d > 4: continue
        o = bpy.data.objects.new('p', pose(n, kind, t)); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Scale(scale, 4); sc.collection.objects.link(o); O.append(o)
    r.filepath = f; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in O]; print('picture %d: %d people' % (i, len(O)), flush=True)
