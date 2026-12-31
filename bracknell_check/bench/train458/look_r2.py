"""Pictures of the inside of the 458 from the same six spots, today's and the new one (job 41).   Python 3.11, pip install bpy
    python look_r2.py today|new <folder for the pictures> [seat aisle ...] [--size 960] [--samples 32] [--night]
today: work/today_M.npz, today_mats.json, doors.npz, doors_mats.json, made from today's own scripts (NOTES_r2.md says how); new: out/train458_in.json.gz and materials.json beside this script.  The same daylight and the same lamps for both."""
import gzip, json, math, os, sys
import bpy, numpy as np
from mathutils import Vector
A = [a for a in sys.argv[1:] if not a.startswith('--')]; opt = {sys.argv[i][2:]: (sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--') else '1') for i in range(len(sys.argv)) if sys.argv[i].startswith('--')}; A = [a for a in A if a not in opt.values()]
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('TODAY', '/home/claude/tr458/work'); WHICH, OUT = A[0], A[1]; night = 'night' in opt
CAMS = dict(seat=((-2.05, .62, 2.36), (2.0, -.6, 2.15), 78), aisle=((-3.7, -.21, 2.74), (4, -.21, 2.25), 74), door=((-2.9, -.18, 2.74), (-6.6, .5, 2.15), 82), end=((5.7, -.21, 2.74), (9.4, -.21, 2.35), 80), two=((-2.0, -.85, 2.36), (1.6, -1.6, 2.1), 78), window=((-2.05, 1.02, 2.36), (1.2, 2.6, 2.15), 78),
            table=((1.9, -.21, 2.62), (-.5, -1.0, 1.9), 66), way=((8.0, -.05, 2.78), (12.0, 0, 2.55), 76), sit=((-1.45, .29, 2.33), (3.0, .1, 2.1), 80), floor=((3.0, -.21, 2.75), (-1.0, -.1, 1.2), 74))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def material(n, col, rough=.5, metal=0.0, pic=None, glow=0.0, size=.24, glass=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = [*col, 1]; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if pic: t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(pic); u = T.nodes.new('ShaderNodeUVMap'); s = T.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs['Scale'].default_value = 1.0 / size; T.links.new(u.outputs['UV'], s.inputs[0]); T.links.new(s.outputs[0], t.inputs['Vector']); T.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if glow: b.inputs['Emission Color'].default_value = [1, .95, .86, 1]; b.inputs['Emission Strength'].default_value = glow
    if glass: b.inputs['Alpha'].default_value = .16; b.inputs['Roughness'].default_value = .02
    return m
def add(name, V, F, mat, UV=None, smooth=False):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    if smooth: m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))          # corners that faces share are round, the others stay sharp
    if UV is not None: l = m.uv_layers.new(); l.data.foreach_set('uv', np.asarray(UV, np.float32).ravel())
    m.materials.append(mat); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
if WHICH == 'today':
    C = json.load(open(WORK + '/today_mats.json'))['M']; C.update(json.load(open(WORK + '/doors_mats.json'))); Z = np.load(WORK + '/today_M.npz'); D = np.load(WORK + '/doors.npz'); MT = {}; ROUGH = dict(ri_gloss=.1, ri_alu=.35, ri_metalgrey=.4, ro_pole=.35, ro_floor=.6, ro_red=.9, ro_blue=.9)
    def soup(tag, V, M, UV=None, turn=False):
        for m in np.unique(M):
            k = M == m; v = V[k].reshape(-1, 3) * ([-1, -1, 1] if turn else [1, 1, 1]); MT.setdefault(m, material(m, C.get(m, [.5, .5, .5]), ROUGH.get(m, .6), .7 if m in ('ri_alu', 'ri_metalgrey') else 0.0, glow=float(opt.get('lamp', 9)) if m == 'ri_light' else 0.0, glass='glass' in m, pic=os.path.join(WORK, 'cloth_today.png') if m == 'ro_red' and os.path.isfile(os.path.join(WORK, 'cloth_today.png')) else None)); add(tag + m, v, np.arange(len(v)).reshape(-1, 3), MT[m], None if UV is None else UV[k].reshape(-1, 2))
    soup('in ', Z['V'], Z['M'], Z['UV']); soup('glass ', Z['gV'], Z['gM'])
    for w in 'AB':
        for t in (0, 1): soup('door%d ' % t, D['Doors%s_V' % w], D['Doors%s_M' % w], None, t); soup('doorglass%d ' % t, D['Doors%s_gV' % w], D['Doors%s_gM' % w], None, t)
else:
    J = json.load(gzip.open(os.path.join(HERE, 'out', 'train458_in.json.gz'), 'rt')); M = {m['name']: m for m in json.load(open(os.path.join(HERE, 'materials.json')))}; lin = lambda c: c / 3294.6 if c <= 10.31 else ((c / 255 + .055) / 1.055) ** 2.4; MT = {}
    show = opt.get('pieces', 'SM_In_train458,SM_In_train458_glass,SM_Train458_DoorsA,SM_Train458_DoorsB').split(',')
    for p, q in J['pieces'].items():
        if p not in show: continue
        for n, d in q.items():
            m = M[n]; MT.setdefault(n, material(n, [lin(c) for c in m['colour']], m['roughness'], m.get('metal', 0.0), os.path.join(HERE, 'pictures', m['picture']) if m.get('picture') else None, float(opt.get('lamp', 9)) if m.get('glows') else 0.0, m.get('size', 1.0), bool(m.get('glass'))))
            v = np.array(d['v']); f = np.array(d['f']); u = np.array(d['uv'])[f].reshape(-1, 2)
            for t in ((0, 1) if 'Doors' in p else (0,)): add(p + n, v * ([-1, -1, 1] if t else [1, 1, 1]), f, MT[n], u, True)
# outside: a platform on one side, grass and a sky; the coach's own side walls keep the light out
g = material('green', (.10, .16, .06), .9); s = material('stone', (.32, .31, .29), .9); add('g', [(-60, -60, -.4), (60, -60, -.4), (60, 60, -.4), (-60, 60, -.4)], [(0, 1, 2, 3)], g); add('p', [(-60, 1.6, .9), (60, 1.6, .9), (60, 5, .9), (-60, 5, .9)], [(0, 1, 2, 3)], s); add('h', [(-60, 14, -.4), (60, 14, -.4), (60, 14, 4.5), (-60, 14, 4.5)], [(0, 1, 2, 3)], g); add('h2', [(-60, -9, -.4), (60, -9, -.4), (60, -9, 3.6), (-60, -9, 3.6)], [(0, 1, 2, 3)], g)
k = material('shell', (.4, .4, .4), .9)
for y in (-1.43, 1.43): add('low', [(-12, y, .2), (12, y, .2), (12, y, 1.0), (-12, y, 1.0)], [(0, 1, 2, 3)], k)
add('roof', [(-14, -1.5, 3.72), (14, -1.5, 3.72), (14, 1.5, 3.72), (-14, 1.5, 3.72)], [(0, 1, 2, 3)], k)
for y in (-1, 1): add('side', [(-14, y * 1.5, 3.72), (14, y * 1.5, 3.72), (14, y * 1.44, 3.25), (-14, y * 1.44, 3.25)], [(0, 1, 2, 3)], k)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.62, .74, .92, 1); bg.inputs[1].default_value = .004 if night else 1.1; sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 0 if night else 2.2; sun.data.angle = .03; sun.rotation_euler = (math.radians(52), 0, math.radians(155))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = int(opt.get('samples', 32)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 7; sc.cycles.diffuse_bounces = 4; sc.cycles.transparent_max_bounces = 12; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(opt.get('exposure', .35)); W = int(opt.get('size', 960)); sc.render.resolution_x, sc.render.resolution_y = W, W * 5 // 8; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
os.makedirs(OUT, exist_ok=True)
for c in A[2:] or list(CAMS)[:6]:
    e, t, fov = CAMS[c]; cam.location = e; cam.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov); cam.data.clip_start = .03; sc.render.filepath = os.path.join(OUT, '%s_%s%s.jpg' % (c, WHICH, '_night' if night else '')); bpy.ops.render.render(write_still=True); print('picture', c, flush=True)
