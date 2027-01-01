"""Pictures of the car parks' insides, at eye height (jobs 38 to 40), with Blender's Cycles.   Python 3.11, pip install bpy
    python kit_look.py <folder of the car park> [names of views] [--size 960] [--samples 40] [--hour 14] [--dark]

views.json in that folder: {name: {"eye": [E, N, z], "to": [E, N, z], "hide": [pieces], "fov": 80, "hour": 14}}.  The pictures go into look/<name>.jpg.
The cars in them are plain blocks of this script's own, only to see the size of things; the colours get a little dirt and grain, which the files don't have."""
import gzip, json, math, os, random, sys
import bpy
from mathutils import Vector
A = [a for a in sys.argv[1:] if not a.startswith('--')]; opt = {sys.argv[i][2:]: (sys.argv[i + 1] if i + 1 < len(sys.argv) and not sys.argv[i + 1].startswith('--') else '1') for i in range(len(sys.argv)) if sys.argv[i].startswith('--')}; A = [a for a in A if a not in opt.values()]
D = os.path.abspath(A[0]); V = json.load(open(os.path.join(D, 'views.json'))); W, S = int(opt.get('size', 960)), int(opt.get('samples', 40)); NAME = next(f for f in sorted(os.listdir(os.path.join(D, 'out'))) if f.endswith('.json.gz') and 'cars' not in f and 'outside' not in f)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = {m['name']: m for m in json.load(open(os.path.join(D, 'materials.json')))}
def lin(c): c = c / 255.0; return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
def material(n, day=True):
    if n in bpy.data.materials: return bpy.data.materials[n]
    q = M.get(n) or dict(colour=[120, 120, 125], roughness=.4); m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; col = [lin(c) for c in q['colour']] + [1.0]; b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = q['roughness']
    if n in ('deck', 'frame', 'ceiling', 'top_deck', 'tiles', 'kerb', 'step', 'line', 'louvre', 'brick', 'brick_dark', 'white_tray', 'timber', 'timber_grey', 'timber_dark', 'wall_white', 'panel_white'):          # a little dirt
        co = T.nodes.new('ShaderNodeTexCoord'); a = T.nodes.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = .55; a.inputs['Detail'].default_value = 9; f = T.nodes.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value = 38; f.inputs['Detail'].default_value = 3; r = T.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = .72; r.inputs['To Max'].default_value = 1.12; mu = T.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; r2 = T.nodes.new('ShaderNodeMapRange'); r2.inputs['To Min'].default_value = .82; r2.inputs['To Max'].default_value = 1.16
        mix = T.nodes.new('ShaderNodeVectorMath'); mix.operation = 'SCALE'; mix.inputs[0].default_value = col[:3]; L = T.links.new; L(co.outputs['Object'], a.inputs['Vector']); L(co.outputs['Object'], f.inputs['Vector']); L(a.outputs['Fac'], r.inputs['Value']); L(f.outputs['Fac'], r2.inputs['Value']); L(r.outputs['Result'], mu.inputs[0]); L(r2.outputs['Result'], mu.inputs[1]); L(mu.outputs['Value'], mix.inputs['Scale']); L(mix.outputs['Vector'], b.inputs['Base Color'])
        if n == 'tiles':
            br = T.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = .10; br.inputs['Row Height'].default_value = .10; br.inputs['Mortar Size'].default_value = .004; br.offset = 0; uv = T.nodes.new('ShaderNodeUVMap'); L(uv.outputs['UV'], br.inputs['Vector']); br.inputs['Color1'].default_value = br.inputs['Color2'].default_value = col; br.inputs['Mortar'].default_value = [c * .45 for c in col[:3]] + [1]; L(br.outputs['Color'], b.inputs['Base Color'])
        if n in ('brick', 'brick_dark'):
            br = T.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = .225; br.inputs['Row Height'].default_value = .075; br.inputs['Mortar Size'].default_value = .009; uv = T.nodes.new('ShaderNodeUVMap'); L(uv.outputs['UV'], br.inputs['Vector']); br.inputs['Color1'].default_value = col; br.inputs['Color2'].default_value = [c * .72 for c in col[:3]] + [1]; br.inputs['Mortar'].default_value = [.32, .29, .25, 1]; L(br.outputs['Color'], b.inputs['Base Color'])
    if n in ('galvanised', 'lift_steel', 'fence', 'dark_steel'): b.inputs['Metallic'].default_value = .75
    if n in ('tower_metal', 'tower_strip', 'band', 'louvre'): b.inputs['Metallic'].default_value = .25
    if q.get('picture') or q.get('mask'):          # a picture that lies in the car park's own folder: u, v in metres, a tile of tile_m
        uv = T.nodes.new('ShaderNodeUVMap'); s_ = T.nodes.new('ShaderNodeVectorMath'); s_.operation = 'SCALE'; s_.inputs['Scale'].default_value = 1 / q['tile_m']; P_ = lambda f, raw=False: (lambda i: (setattr(i, 'image', bpy.data.images.load(os.path.join(D, f))), setattr(i.image.colorspace_settings, 'name', 'Non-Color' if raw else 'sRGB'), i)[2])(T.nodes.new('ShaderNodeTexImage')); L = T.links.new; L(uv.outputs['UV'], s_.inputs[0]); q_ = P_(q.get('picture') or q['mask'], 'mask' in q); L(s_.outputs['Vector'], q_.inputs['Vector'])
        if 'mask' in q: L(q_.outputs['Color'], b.inputs['Alpha'])
        else: r_ = P_(q['normal'], True); L(s_.outputs['Vector'], r_.inputs['Vector']); k_ = T.nodes.new('ShaderNodeNormalMap'); L(r_.outputs['Color'], k_.inputs['Color']); L(q_.outputs['Color'], b.inputs['Base Color']); L(k_.outputs['Normal'], b.inputs['Normal'])
    if n in ('grille', 'bars'):          # upright bars: solid where (u modulo 0.10) < 0.018, else nothing
        uv = T.nodes.new('ShaderNodeUVMap'); x = T.nodes.new('ShaderNodeSeparateXYZ'); k = T.nodes.new('ShaderNodeMath'); k.operation = 'MODULO'; k.inputs[1].default_value = .10; c = T.nodes.new('ShaderNodeMath'); c.operation = 'LESS_THAN'; c.inputs[1].default_value = .018; L = T.links.new; L(uv.outputs['UV'], x.inputs[0]); L(x.outputs[0], k.inputs[0]); L(k.outputs[0], c.inputs[0]); L(c.outputs[0], b.inputs['Alpha'])
    if n == 'lamp': b.inputs['Emission Color'].default_value = [1.0, .93, .80, 1]; b.inputs['Emission Strength'].default_value = float(opt.get('lamp', 60))
    if n == 'glass': b.inputs['Transmission Weight'].default_value = .9; b.inputs['Alpha'].default_value = .35
    return m
def mesh(name, v, f, mat, uv=None):
    m = bpy.data.meshes.new(name); m.from_pydata(v, [], f)
    if uv: l = m.uv_layers.new(); [setattr(l.data[i], 'uv', uv[j]) for i, j in enumerate(k for t in f for k in t)]
    m.materials.append(material(mat)); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o
J = json.load(gzip.open(os.path.join(D, 'out', NAME), 'rt')); O = J['origin']; PIECES = {}
for p, q in J['pieces'].items(): PIECES[p] = [mesh(p + '/' + n, m['v'], m['f'], n, m['uv']) for n, m in q.items()]
for extra in V.get('_also', []):          # pieces out of other files, for instance another dress
    for p, q in json.load(gzip.open(os.path.join(D, 'out', extra), 'rt'))['pieces'].items(): PIECES[p] = [mesh(p + '/' + n, m['v'], m['f'], n, m['uv']) for n, m in q.items()]
def cars(hour):
    C = json.load(open(os.path.join(D, 'cars.json'))); s = C['share'].get(str(hour)) or [0] * 9; q = random.Random(3); paint = [(176, 178, 181), (58, 60, 64), (22, 22, 24), (198, 198, 196), (120, 26, 28), (34, 58, 104), (92, 98, 104)]
    for i, c in enumerate(paint): M['car%d' % i] = dict(colour=c, roughness=.28)
    M['car_glass'] = dict(colour=(24, 28, 32), roughness=.08); M['car_tyre'] = dict(colour=(24, 24, 24), roughness=.8); out = []; ALL = {}
    for c in C['places']:
        if c['take'] >= s[c['deck'] - 1]: continue
        h = math.radians(c['heading'] + q.choice((0, 0, 180)) + q.uniform(-1.5, 1.5)); L, B = q.uniform(3.9, 4.5), q.uniform(1.70, 1.80); u = (math.sin(h), math.cos(h)); r = (u[1], -u[0]); k = q.uniform(-.12, .12); P = lambda a, b, z: (c['E'] - O[0] + u[0] * (a + k) + r[0] * b, c['N'] - O[1] + u[1] * (a + k) + r[1] * b, c['z'] + z); n = 'car%d' % q.randrange(len(paint)); H = B / 2
        def put(v, f, mat): V_, F_ = ALL.setdefault(mat, ([], [])); k0 = len(V_); V_.extend(v); F_.extend(tuple(k0 + i for i in g) for g in f)
        def loft(R, mat):          # rings of (a, b, z) from back to front, left half; closed by its mirror
            v = []; f = []; m = len(R[0])
            for ring in R: v += [P(a, -b, z) for a, b, z in ring] + [P(a, b, z) for a, b, z in ring[::-1]]
            w = 2 * m; f = [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(len(R) - 1) for j in range(w)] + [tuple(range(w))[::-1], tuple((len(R) - 1) * w + j for j in range(w))]; put(v, f, mat)
        h2 = L / 2; loft([[(-h2, H * .84, .34), (-h2, H * .88, .62), (-h2 + .02, H * .84, .86)], [(-h2 + .25, H * .97, .22), (-h2 + .22, H, .60), (-h2 + .24, H * .94, .93)], [(-.4, H, .20), (-.4, H, .58), (-.4, H * .95, .90)], [(h2 - 1.1, H, .20), (h2 - 1.1, H, .58), (h2 - 1.1, H * .93, .84)], [(h2 - .22, H * .94, .22), (h2 - .22, H * .96, .52), (h2 - .3, H * .88, .72)], [(h2, H * .74, .30), (h2, H * .78, .50), (h2 - .03, H * .72, .60)]], n)
        loft([[(-h2 + .30, H * .90, .86), (-h2 + .55, H * .74, 1.36)], [(-h2 + .9, H * .92, .86), (-h2 + 1.0, H * .72, 1.45)], [(.1, H * .92, .84), (-.1, H * .72, 1.44)], [(h2 - 1.15, H * .90, .80), (h2 - 1.95, H * .70, 1.36)]], 'car_glass'); loft([[(-h2 + .60, H * .70, 1.345), (-h2 + .62, H * .66, 1.39)], [(-h2 + 1.0, H * .72, 1.44), (-h2 + 1.0, H * .66, 1.475)], [(-.1, H * .72, 1.43), (-.1, H * .66, 1.465)], [(h2 - 1.90, H * .69, 1.35), (h2 - 1.92, H * .64, 1.385)]], n)
        for a in (-h2 + .78, h2 - .82):
            for b in (-H + .10, H - .10): R = [(.31 * math.cos(x * math.pi / 8), .31 * math.sin(x * math.pi / 8)) for x in range(16)]; put([P(a + p, b - .10, .31 + z) for p, z in R] + [P(a + p, b + .10, .31 + z) for p, z in R], [(x, (x + 1) % 16, 16 + (x + 1) % 16, 16 + x) for x in range(16)] + [tuple(range(16))[::-1], tuple(range(16, 32))], 'car_tyre')
    return [mesh('cars ' + n, v, f, n) for n, (v, f) in ALL.items()]
def terrain(path, out=None, roads=None):
    """the ground round it: a 2 m grid (E, N, height), lower inside the outlines 'out' [(points, height)]; grass, and asphalt along the mapped roads"""
    import numpy as np
    from mathutils.geometry import intersect_point_line as near
    G = np.loadtxt(gzip.open(os.path.join(D, path), 'rt'), delimiter=',', skiprows=1); xs, ys = sorted(set(G[:, 0])), sorted(set(G[:, 1])); ix, iy = {x: i for i, x in enumerate(xs)}, {y: i for i, y in enumerate(ys)}; Z = np.full((len(xs), len(ys)), float(np.median(G[:, 2])))
    for x, y, z in G: Z[ix[x], iy[y]] = z
    def inside(P, x, y): return sum((P[i][1] > y) != (P[i - 1][1] > y) and x < (P[i - 1][0] - P[i][0]) * (y - P[i][1]) / (P[i - 1][1] - P[i][1]) + P[i][0] for i in range(len(P))) % 2
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            for P, h in out or []:
                if inside(P, x, y): Z[i, j] = min(Z[i, j], h)
    W = [] if not roads else [(w['points'], 4.2 if w['tags'].get('highway') in ('primary', 'secondary') else 3.0) for w in json.load(gzip.open(os.path.join(D, roads), 'rt'))['ways'] if any(xs[0] - 30 < q[0] < xs[-1] + 30 and ys[0] - 30 < q[1] < ys[-1] + 30 for q in w['points'])]; S = [(Vector((*a, 0)), Vector((*b, 0)), r) for P, r in W for a, b in zip(P, P[1:])]
    def road(x, y):
        for a, b, r in S:
            q, t = near(Vector((x, y, 0)), a, b); q = a if t < 0 else b if t > 1 else q
            if (q - Vector((x, y, 0))).length < r: return True
    V_ = [(x - O[0], y - O[1], float(Z[i, j])) for i, x in enumerate(xs) for j, y in enumerate(ys)]; n = len(ys); F_ = {'grass': [], 'road_out': []}; M.setdefault('grass', dict(colour=[92, 104, 66], roughness=.95)); M.setdefault('road_out', dict(colour=[86, 86, 88], roughness=.92))
    for i in range(len(xs) - 1):
        for j in range(n - 1): F_['road_out' if road((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2) else 'grass'].append((i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1))
    for m, f in F_.items(): f and mesh('terrain ' + m, V_, f, m)
if V.get('_terrain'): terrain(**V['_terrain'])
# ground and sky
g = mesh('ground', [(-400, -400, -9), (400, -400, -9), (400, 400, -9), (-400, 400, -9)], [(0, 1, 2, 3)], 'grass' if V.get('_terrain') else 'kerb') if 'ground' not in opt else None
if g: g.location.z = float(json.load(open(os.path.join(D, 'views.json'))).get('_ground', 60.0)) + 9
[mesh('patch', [tuple(p[i] - O[i] for i in range(3)) for p in q['P']], [tuple(range(len(q['P'])))], q['mat']) for q in V.get('_patches', [])]          # bits of street, only for the picture
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.60, .72, .92, 1); sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun); sun.data.angle = .02
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.use_adaptive_sampling = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(opt.get('threads', 2)); sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = W, W * 9 // 16; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 82; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
now = None; stand = []
for n in A[1:] or [k for k in V if k[0] != '_']:
    v = V[n]; h = v.get('hour', 14)
    if h != now: [bpy.data.objects.remove(o) for o in stand]; stand = cars(h) if h and os.path.isfile(os.path.join(D, 'cars.json')) else []; now = h
    for p, L in PIECES.items():
        for o in L: o.hide_render = p in v.get('hide', ['closed', 'arms_down'])
    night = h in (18, 22); bg.inputs[1].default_value = .012 if night else float(v.get('sky', 1.0)); sun.data.energy = 0.0 if night else float(v.get('sun', 3.0)); sun.rotation_euler = (math.radians(58), 0, math.radians(v.get('sun_from', 200) * -1 + 180))
    e, t = Vector(v['eye']) - Vector(O), Vector(v['to']) - Vector(O); cam.location = e; cam.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(v.get('fov', 80)); cam.data.clip_start = .05; sc.view_settings.exposure = v.get('exposure', 1.5 if not night else 1.7); os.makedirs(os.path.join(D, 'look'), exist_ok=True); sc.render.filepath = os.path.join(D, 'look', n + '.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
