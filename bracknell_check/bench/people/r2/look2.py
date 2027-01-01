"""Pictures of the eight of the second round (job 42), made with Blender.     python look2.py <file.npz> <name> <pose> <folder> [views] [--size 700] [--samples 24] [--car]
--car: a plain cabin round the driver: seat, wheel, door, roof, glass, seen as one sees it from the street"""
import gzip, json, math, os, sys
import bpy, numpy as np
from mathutils import Vector
A = [a for a in sys.argv[1:] if not a.startswith('--')]; opt = {}; i = 1
for i, a in enumerate(sys.argv):
    if a.startswith('--'): opt[a[2:]] = sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--') else '1'
A = [a for a in A if a not in opt.values()]; HERE = os.path.dirname(os.path.abspath(__file__)); src, name, how, out = A[:4]
if src.endswith('.npz'): Z = np.load(src); V, T, U, N = Z['v'], Z['f'], Z['uv'], Z['n']; HA = [Z['h' + k] for k in ('v', 'f', 'uv', 'n')] if 'hv' in Z.files else None
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mesh(n, V, T, mat, U=None, N=None):
    m = bpy.data.meshes.new(n); m.from_pydata(np.asarray(V, float).tolist(), [], np.asarray(T).tolist())
    if U is not None: l = m.uv_layers.new(); l.data.foreach_set('uv', np.asarray(U, np.float32)[np.asarray(T).ravel()].ravel())
    if N is not None: m.polygons.foreach_set('use_smooth', [True] * len(m.polygons)); m.normals_split_custom_set_from_vertices(np.asarray(N, float).tolist())
    m.materials.append(mat); o = bpy.data.objects.new(n, m); sc.collection.objects.link(o); return o
def plain(n, c, r=.6, metal=0., alpha=1.): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha; return m
def person_mat(name, how):
    m = plain(name, (1, 1, 1), .62); T_ = m.node_tree; b = T_.nodes['Principled BSDF']; P = os.path.join(HERE, 'pictures', '%s_%s_' % (name, how)); c = T_.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(P + 'colour.jpg'); T_.links.new(c.outputs[0], b.inputs['Base Color']); n = T_.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(P + 'normal.jpg'); n.image.colorspace_settings.name = 'Non-Color'; s = T_.nodes.new('ShaderNodeSeparateColor'); k = T_.nodes.new('ShaderNodeCombineColor'); g = T_.nodes.new('ShaderNodeMath'); g.operation = 'SUBTRACT'; g.inputs[0].default_value = 1.
    T_.links.new(n.outputs[0], s.inputs[0]); T_.links.new(s.outputs[0], k.inputs[0]); T_.links.new(s.outputs[1], g.inputs[1]); T_.links.new(g.outputs[0], k.inputs[1]); T_.links.new(s.outputs[2], k.inputs[2]); w = T_.nodes.new('ShaderNodeNormalMap'); w.inputs['Strength'].default_value = 1.; T_.links.new(k.outputs[0], w.inputs['Color']); T_.links.new(w.outputs[0], b.inputs['Normal']); b.inputs['Subsurface Weight'].default_value = 0.; return m
mesh('person', V, T, person_mat(name, how), U, N)
if HA:
    m = plain('hair', (1, 1, 1), .58); T_ = m.node_tree; b = T_.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .3; c = T_.nodes.new('ShaderNodeTexImage'); c.image = bpy.data.images.load(os.path.join(HERE, 'pictures', name + '_hair.png')); T_.links.new(c.outputs[0], b.inputs['Base Color']); g = T_.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .40; T_.links.new(c.outputs[1], g.inputs[0]); T_.links.new(g.outputs[0], b.inputs['Alpha']); mesh('hair', HA[0], HA[1], m, HA[2], HA[3]); sc.cycles.transparent_max_bounces = 24          # a hole or hair, nothing between: as a masked material does it
sit = how == 'sit'
if sit:
    a = math.radians(26.05); R = []; F = []; u = np.array([math.sin(a), 0, math.cos(a)]); f = np.array([math.cos(a), 0, -math.sin(a)]); y = np.array([0, 1., 0]); n, k = 48, 10
    for i in range(n):
        t = 2 * math.pi * i / n; c = .180 * (math.cos(t) * y + math.sin(t) * u); r = math.cos(t) * y + math.sin(t) * u
        for j in range(k): s = 2 * math.pi * j / k; R.append(c + .0165 * (math.cos(s) * r + math.sin(s) * f)); F.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k))
    dk = plain('dark', (.02, .02, .022), .5); mesh('rim', R, F, dk, None, [r_ for r_ in np.zeros((len(R), 3)) + [0, 0, 1]] and None)
    def box(n, c, h, m, rot=0.): bpy.ops.mesh.primitive_cube_add(location=c); o = bpy.context.object; o.scale = h; o.rotation_euler = (0, rot, 0); o.data.materials.append(m); b = o.modifiers.new('b', 'BEVEL'); b.width = .03; b.segments = 4; bpy.ops.object.shade_smooth(); return o
    box('hub', (.03, 0, -.015), (.035, .075, .06), dk, a); [box('spoke', (.02, s * .115, 0), (.012, .06, .014), dk, a) for s in (1, -1)]
    if 'car' in opt or 'seat' in opt:
        se = plain('seat', (.035, .036, .040), .9); hipx, hipz = -.415, -.39; box('cushion', (hipx + .16, 0, hipz - .165), (.27, .255, .07), se, math.radians(-10)); t = math.radians(21); box('back', (hipx - .10 - .165 - .035, 0, hipz + .30), (.055, .245, .34), se, -t); box('rest', (-.485 - .20, 0, .27), (.045, .125, .10), se, -math.radians(12))
    if 'car' in opt:
        body = plain('paint', (.10, .16, .28), .25, .3); lin = plain('lining', (.05, .05, .055), .8); box('dash', (.42, .36, -.08), (.22, .74, .12), lin); W = np.array([(-.75, .34, -.20), (.55, .34, -.12), (.55, .34, -.75), (-.75, .34, -.75)]) * [1, 1, 1]; box('door', (-.15, -.385, -.42), (.85, .03, .30), body); box('door2', (-.15, 1.12, -.42), (.85, .03, .30), body); box('roof', (-.45, .36, .50), (.55, .62, .025), body); [box('pillar', (x, yy, .19), (.035, .025, .34), body, r) for x, yy, r in ((-.80, -.36, -.25), (-.80, 1.08, -.25), (.30, -.37, -.85), (.30, 1.09, -.85))]; box('bonnet', (1.15, .36, -.28), (.62, .72, .08), body); box('seat2', (-.72, .72, -.02), (.055, .245, .40), se, -t)
else: g = plain('ground', (.33, .33, .32), .9); mesh('g', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)], g)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.60, .68, .80, 1); bg.inputs[1].default_value = .9; s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3.0; s.data.angle = .03; s.rotation_euler = (math.radians(50), 0, math.radians(float(opt.get('sun', 60)))); sc.collection.objects.link(s)
hd = V[Z['part'] == 'head'].mean(0) if False else None; e = np.array([-.49, 0, .27]) if sit else np.array([.08, 0, V[:, 2].max() - .125]); c = np.array([-.34, 0, .02]) if sit else np.array([0, 0, .90])
CAMS = dict(face=(e + [.80, .10, .02], e + [-.03, 0, -.02], 24), three=(e + [.62, .60, .06], e + [-.05, 0, -.02], 24), side=(e + [-.03, .85, .02], e + [-.06, 0, -.02], 24), upper=(c + [1.5, -.55, .25], c + [0, 0, .02], 34), whole=(c + [1.6, 1.3, .45] if sit else c + [3.2, 1.6, .5], c + [.1, 0, -.12] if sit else c, 40 if sit else 36), back=(c + [-1.6, 1.1, .5] if sit else c + [-3.2, -1.3, .5], c + [0, 0, -.05] if sit else c, 38 if sit else 36), street=(np.array([2.6, -2.2, .28]), np.array([-.35, .2, .05]), 28), pavement=(np.array([.2, -2.6, .40]), np.array([-.35, .1, .02]), 26), ahead=(np.array([4.5, .3, .10]), np.array([-.3, .25, .05]), 16))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(opt.get('samples', 24)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; S = int(opt.get('size', 620)); sc.render.resolution_x, sc.render.resolution_y = S, int(S * float(opt.get('tall', 1.1))); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(opt.get('exposure', .2)); os.makedirs(out, exist_ok=True)
for v in A[4:] or ['face', 'three', 'side', 'upper']: a, b, f = CAMS[v]; cam.location = a; cam.rotation_euler = (Vector(b) - Vector(a)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(f); cam.data.clip_start = .02; sc.render.filepath = os.path.join(out, '%s_%s_%s.jpg' % (name, how, v)); bpy.ops.render.render(write_still=True); print('picture', v, flush=True)
