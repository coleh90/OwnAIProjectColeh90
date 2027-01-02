"""Pictures of Princess Square's inside with Blender's Cycles (job 51).     Claude, 1 January 2027, for Project Bracknell.     Python 3.11, pip install bpy
    python look_princess.py [names of views] [--size 1200] [--samples 96] [--to folder]
views.json: {name: {"eye": [x, y, z], "to": [x, y, z], "fov": 80, "time": "day" or "dusk", "exposure": 0, "hide": [pieces]}}, in the hall's own axes and units of 0.935 m (x east along the building, y north, z over the hall's floor).  The pictures go into look/<name>.jpg.
The light here is this script's own; the game has its own.  What glows, and how strongly, stands in materials.json."""
import gzip, json, math, os, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1:]; OPT = {}; NAMES = []
while A:
    a = A.pop(0)
    if a.startswith('--'): OPT[a[2:]] = A.pop(0) if A and not A[0].startswith('--') else '1'
    else: NAMES.append(a)
V = json.load(open(os.path.join(HERE, 'views.json'))); SIZE, SAMPLES, TO = int(OPT.get('size', 1200)), int(OPT.get('samples', 96)), OPT.get('to', os.path.join(HERE, 'look')); os.makedirs(TO, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = {m['name']: m for m in json.load(open(os.path.join(HERE, 'materials.json')))}; PL = json.load(open(os.path.join(HERE, 'places.json')))['axes']; T = math.radians(PL['turn']); C, S = math.sin(T), math.cos(T); K = PL.get('scale', 1.0)
def world(x, y, z): return PL['E'] + K * (x * C - y * S), PL['N'] + K * (x * S + y * C), PL['floor'] + K * z
def lin(c): c /= 255.0; return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
TINT = dict(day=((.66, .84, 1.0), (.92, .96, 1.0)), dusk=((1.0, .05, .36), (.24, .14, 1.0)), amber=((1.0, .22, .03), (1.0, .46, .14)))          # colour of the sheets at their lower edge, and further up
def material(n, time):
    q = M[n]; m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; L = t.links.new; col = [lin(c) for c in q['colour']] + [1.0]; b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = q['roughness']; b.inputs['Metallic'].default_value = .85 if q.get('metal') else 0.0
    N = lambda k: t.nodes.new('ShaderNode' + k); pic = None
    if q.get('picture') or q.get('normal'):
        uv = N('UVMap'); mp = N('Mapping'); mp.inputs['Scale'].default_value = (1 / q['tile_m'][0], 1 / q['tile_m'][1], 1); L(uv.outputs['UV'], mp.inputs['Vector'])
        def image(f, raw): i = N('TexImage'); i.image = bpy.data.images.load(os.path.join(HERE, f)); i.image.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; L(mp.outputs['Vector'], i.inputs['Vector']); return i
        if q.get('picture'): pic = image(q['picture'], False); L(pic.outputs['Color'], b.inputs['Base Color'])
        if q.get('normal'): i = image(q['normal'], True); sp = N('SeparateColor'); iv = N('Math'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; cb = N('CombineColor'); k = N('NormalMap'); k.inputs['Strength'].default_value = .8; L(i.outputs['Color'], sp.inputs[0]); L(sp.outputs[1], iv.inputs[1]); L(sp.outputs[0], cb.inputs[0]); L(iv.outputs[0], cb.inputs[1]); L(sp.outputs[2], cb.inputs[2]); L(cb.outputs[0], k.inputs['Color']); L(k.outputs['Normal'], b.inputs['Normal'])
    g = q.get('glow', 0.0)
    if n == 'sheets':          # lit from their lower edge: v = 0
        lo, hi = TINT[time]; uv = N('UVMap'); s = N('SeparateXYZ'); r = N('ValToRGB'); mr = N('MapRange'); mr.inputs['From Max'].default_value = 6.6; L(uv.outputs['UV'], s.inputs[0]); L(s.outputs[1], mr.inputs['Value']); L(mr.outputs['Result'], r.inputs['Fac']); e = r.color_ramp.elements; w = (lambda c, f: [x * f for x in c] + [1]); f = 1.0 if time != 'day' else .52; e[0].color = w([min(1, x + .35) for x in lo], 1.3 * f); e[1].position = 1.0; e[1].color = w(hi, .55 * f); x = e.new(.16); x.color = w(lo, 1.0 * f); x = e.new(.5); x.color = w([(a + b_) / 2 for a, b_ in zip(lo, hi)], .75 * f)
        mu = N('MixRGB'); mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1.0; L(pic.outputs['Color'], mu.inputs[1]); L(r.outputs['Color'], mu.inputs[2]); L(mu.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.25
    elif g:
        if pic: L(pic.outputs['Color'], b.inputs['Emission Color'])
        else: b.inputs['Emission Color'].default_value = [lin(c) for c in ((255, 120, 180) if n == 'led' and time == 'dusk' else (235, 240, 255) if n == 'led' else q['colour'])] + [1]
        b.inputs['Emission Strength'].default_value = g
    if q.get('see_through'):          # thin clear glass: mostly seen through, a mirror at a flat angle; it throws no shadow
        out = t.nodes['Material Output']; tr = N('BsdfTransparent'); tr.inputs[0].default_value = [.90, .96, .94, 1] if n == 'rail_glass' else [.96, .98, .98, 1]; gl = N('BsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = N('Fresnel'); fr.inputs['IOR'].default_value = 1.45; ge = N('NewGeometry'); ba = N('Math'); ba.operation = 'SUBTRACT'; ba.inputs[0].default_value = 1.0; mu = N('Math'); mu.operation = 'MULTIPLY'; mx = N('MixShader'); L(ge.outputs['Backfacing'], ba.inputs[1]); L(fr.outputs[0], mu.inputs[0]); L(ba.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface'])
    return m
J = json.load(gzip.open(os.path.join(HERE, 'out', 'princess_square.json.gz'), 'rt')); O = Vector(J['origin']); OBJ = {}
for p, q in J['pieces'].items():
    for n, d in q.items():
        m = bpy.data.meshes.new(p + '/' + n); m.from_pydata(d['v'], [], d['f']); l = m.uv_layers.new(); [setattr(l.data[i], 'uv', d['uv'][j]) for i, j in enumerate(k for t in d['f'] for k in t)]; o = bpy.data.objects.new(p + '/' + n, m); sc.collection.objects.link(o); OBJ[p, n] = o
def area(at, size, power, colour=(1, 1, 1)): d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = power; d.color = colour; o = bpy.data.objects.new('a', d); o.location = Vector(at) - O; o.rotation_euler = (0, 0, math.pi / 2 - T); sc.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = False; return o
LAMPS = json.load(open(os.path.join(HERE, 'lights.json')))['lights']; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 7; c.diffuse_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 3.0; c.caustics_reflective = c.caustics_refractive = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88; now = None; lit = []
bpy.ops.mesh.primitive_plane_add(size=160, location=Vector(world(164, 20, -.03)) - O, rotation=(0, 0, math.pi / 2 - T)); GROUND = bpy.context.object; g = bpy.data.materials.new('ground'); g.use_nodes = True; g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.33, .31, .29, 1); g.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85; GROUND.data.materials.append(g)          # only so that the front doesn't float: the street is the game's
for n in NAMES or [k for k in V if k[0] != '_']:
    v = V[n]; time = v.get('time', 'day')
    if time != now:
        [bpy.data.objects.remove(o) for o in lit]; lit = []; mats = {m: material(m, time) for m in {k[1] for k in OBJ}}
        for (p, m), o in OBJ.items(): o.data.materials.clear(); o.data.materials.append(mats[m])
        day = time == 'day'; bg.inputs[0].default_value = (.62, .76, 1.0, 1) if day else (.03, .05, .14, 1); bg.inputs[1].default_value = 1.3 if day else .5
        for l in LAMPS:
            if l['kind'] == 'lantern': k = l['size'][0] * l['size'][1]; lit.append(area(l['at'], l['size'], k * (38 if day else 10), (.95, .98, 1.0) if day else (1.0, .62, .78)))
            elif l['kind'] == 'shop': lit.append(area(l['at'], (l['size'][0] * .7, l['size'][1] * .6), 16 * l['size'][0] * l['size'][1] * .42, (1.0, .97, .92)))
        for x, y, sx, sy, z, e in ((18, -1.1, 30, 1.6, 3.3, 9), (35.2, 11, 1.8, 20, 3.3, 9), (56, 20.7, 36, 5, 3.3, 7), (-11, 1, 20, 4.5, 3.3, 7), (41, .8, 8, 4, 3.3, 7), (4.75, 57, 4.5, 54, 4.0, 7), (17, 27.6, 40, 4, 8.6, 7), (7.5, -2, 19, 2.5, 10.9, 9), (30, -2, 10, 2.5, 10.9, 9), (-2.8, 10, 4, 24, 10.9, 9), (42, .2, 7, 5, 7.85, 8), (8, 10.7, 12, 16, 11.0, 2)): lit.append(area(world(x, y, z), (sx * K, sy * K), sx * sy * e * K * K, (1.0, .97, .92)))
        now = time
    for (p, m), o in OBJ.items(): o.hide_render = p in v.get('hide', [])
    GROUND.hide_render = not v.get('ground')
    e, t = Vector(world(*v['eye'])) - O, Vector(world(*v['to'])) - O; cam.location = e; cam.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.angle = math.radians(v.get('fov', 80)); cam.data.clip_start = .05; cam.data.clip_end = 400; cam.data.shift_y = v.get('shift', 0.0); sc.view_settings.exposure = v.get('exposure', .95 if time == 'day' else .45); sc.render.resolution_x = SIZE; sc.render.resolution_y = int(SIZE * v.get('high', .5625)); sc.render.filepath = os.path.join(TO, n + '.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
