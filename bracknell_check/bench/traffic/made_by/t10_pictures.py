"""t10: small Blender pictures from eye level with the simulated cars on our own ground (no houses, no trees: only to see how the cars sit on the road), and the seated driver from 3, 8 and 20 m.
Run (through the queue): /home/claude/bracknell/q.sh 5 trpic /home/claude/westway/venv/bin/python -I scripts/t10_pictures.py views 0800 600 | drivers"""
import sys, os, json, math, pickle, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np
import bpy
CARS = T.ROOT + '/../cars/out/cars3_data/'; CJ = json.load(open(T.ROOT + '/../cars/out/unreal2/cars3.json')); KINDS = ['hatch', 'mini', 'family', 'suv', 'bigsuv', 'estate', 'saloon', 'mpv', 'van', 'panelvan']
COLN = ['grey', 'dark grey', 'black', 'blue', 'white', 'silver', 'red', 'green']
GROUND = dict(g_road=(.045, .045, .048), g_service=(.05, .05, .052), g_parking=(.05, .05, .052), g_kerb=(.22, .22, .21), g_kerb_low=(.22, .22, .21), g_pavement=(.16, .16, .155), g_footpath=(.14, .14, .135), g_grass=(.05, .09, .025), g_lawn=(.06, .11, .03), g_soil=(.06, .045, .03), g_woodfloor=(.05, .04, .025),
              g_line=(.7, .7, .68), st_line_y=(.6, .45, .05), g_drive_tarmac=(.05, .05, .05), g_drive_block=(.2, .12, .09), g_drive_conc=(.3, .3, .28), g_path=(.25, .24, .22), g_patio=(.3, .28, .25), g_bed=(.04, .03, .02), g_edge=(.2, .2, .19), g_iron=(.03, .03, .03))
def mat(name, col, rough=.8, metal=0.0, alpha=1.0, emit=0.0):
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
        if alpha < 1: b.inputs['Alpha'].default_value = alpha; b.inputs['Transmission Weight'].default_value = 0.0
        if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def mesh_obj(name, V, F, mats, mi=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F.tolist()); me.update()
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def ground(cx, cy, R):
    for tx in {int((cx + d) // 1000) * 1000 for d in (-R, R)}:
        for ty in {int((cy + d) // 1000) * 1000 for d in (-R, R)}:
            f = '/home/claude/bracknell/houses_n/work/ground_tile_w1/g_%d_%d.pkl' % (tx, ty - 5000) if ty >= 5000 else '/home/claude/bracknell/houses/work/ground_tile_w2/g_%d_%d.pkl' % (tx, ty)
            if not os.path.exists(f): continue
            g = pickle.load(open(f, 'rb'))['layers']; dy = 5000.0 if ty >= 5000 else 0.0
            for k, (V, F) in g.items():
                V = np.asarray(V, float); F = np.asarray(F)
                if len(F) == 0 or k.startswith('g_iron_pit') or k in ('g_edge_plot',): continue
                c = V[F[:, 0]]; m = (np.abs(c[:, 0] - cx) < R) & (np.abs(c[:, 1] + dy - cy) < R)
                if not m.any(): continue
                F = F[m]; u, inv = np.unique(F, return_inverse=True); W = V[u].copy(); W[:, 1] += dy; mesh_obj('G_%s_%d_%d' % (k, tx, ty), W, inv.reshape(-1, 3), [mat('M_' + k, GROUND.get(k, (.15, .15, .15)), .9)])
            del g
_car = {}
def car(kind, col, x, y, z, yaw, drv=None):
    if kind not in _car:
        zf = np.load(CARS + kind + '.npz'); V = zf['v'].astype(float).copy(); V[:, 0] *= -1; V[:, 1] *= -1; ms = []          # nose to +x
        for n in zf['mats']:
            n = str(n); q = CJ['materials'].get(n, dict(colour=[.1, .1, .1], roughness=.5, metallic=0, opacity=1)); ms.append((n, q))
        _car[kind] = (V, zf['f'], zf['m'], ms)
    V, F, M, ms = _car[kind]; mats = []
    for n, q in ms:
        if n == 'cr_paint': c = CJ['colours'][COLN[col]]; mats.append(mat('paint_' + COLN[col], c['colour'], .4, c['metallic'] * .6))
        elif q.get('opacity', 1) < 1: mats.append(mat(n, [c * .25 for c in q['colour']], .02, 0.0, .22))          # glass: mostly clear, so that the driver shows as through real glass
        else: mats.append(mat(n, q['colour'], max(q['roughness'], .05), q['metallic'], q.get('opacity', 1)))
    o = mesh_obj('car', V, F, mats, M, True); o.location = (x, y, z); o.rotation_euler = (0, 0, yaw)
    if drv is not None:
        src = bpy.data.objects.get('SM_Traffic_driver%d_%s' % (drv, kind))
        if src: d = src.copy(); bpy.context.scene.collection.objects.link(d); d.location = (x, y, z); d.rotation_euler = (0, 0, yaw)
    return o
def world(sun_el=14.0, sun_az=200.0, strength=.35):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky')
    try: sky.sky_type = 'NISHITA'
    except Exception: pass
    for k, v in dict(sun_elevation=math.radians(sun_el), sun_rotation=math.radians(sun_az)).items():
        try: setattr(sky, k, v)
        except Exception: pass
    nt.links.new(sky.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
def setup(w=720, h=480, samples=16):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.view_settings.view_transform = 'Filmic' if 'Filmic' in [i.identifier for i in type(s.view_settings).bl_rna.properties['view_transform'].enum_items] else s.view_settings.view_transform
    s.view_settings.exposure = -1.7
    s.render.threads_mode = 'FIXED'; s.render.threads = 1; s.cycles.max_bounces = 4; s.cycles.transparent_max_bounces = 6
def shoot(path, eye, at, lens=28.0):
    c = bpy.data.cameras.new('c'); c.lens = lens; c.clip_end = 2000; o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o); o.location = eye
    d = np.array(at, float) - np.array(eye, float); o.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[1], d[0]) - math.pi / 2); bpy.context.scene.camera = o; bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); print('picture', path)
def load_drivers():
    p = T.WORK + '/traffic_parts.blend'
    if os.path.exists(p):
        with bpy.data.libraries.load(p) as (a, b): b.objects = [n for n in a.objects if n.startswith('SM_Traffic_driver')]
def views(label, t, V):
    import t8_plans as P8
    vehs = pickle.load(open(T.WORK + '/veh_%s.pkl' % label, 'rb')); L = P8.lanes()
    def z_at(q, sv):
        pcs = q['pieces']; k = max(j for j in range(len(pcs)) if pcs[j][2] <= sv + 1e-9 or j == 0); li, p0, s0, f = pcs[k]; la = L[li]; d = min(max(p0 + sv - s0, 0.0), la['glen']); return float(np.interp(d, la['cum'], la['P'][:, 2]))
    for name, ex, ey, ax, ay in V:
        bpy.ops.wm.read_factory_settings(use_empty=True); setup(); world(); load_drivers(); ground(ex, ey, 170.0); n = 0
        for i, q in enumerate(vehs):
            if not q['t'][0] <= t <= q['t'][-1]: continue
            s = float(np.interp(t, q['t'], q['s'])); f = P8.pos(q, s)
            if abs(f[0] - ex) > 170 or abs(f[1] - ey) > 170: continue
            Lc = P8.LEN[q['kind']]; r = P8.pos(q, s - Lc); m = (f + r) / 2; yaw = math.atan2(f[1] - r[1], f[0] - r[0]); zc = (z_at(q, s - .8) + z_at(q, s - Lc + .8)) / 2; car(KINDS[q['kind']], q['col'], m[0], m[1], zc, yaw, i % 3); n += 1
        ez = None
        import heights_local
        ez = heights_local.z(ex, ey); shoot(T.ROOT + '/look/eye_%s_%s.png' % (name, label), (ex, ey, ez + 1.65), (ax, ay, heights_local.z(ax, ay) + 1.0)); print(name, 'cars in the scene', n)
def drivers():
    bpy.ops.wm.read_factory_settings(use_empty=True); setup(480, 320, 20); world(20.0, 150.0, .5); load_drivers(); mesh_obj('floor', np.array([[-60, -60, 0], [60, -60, 0], [60, 60, 0], [-60, 60, 0]], float), np.array([[0, 1, 2], [0, 2, 3]]), [mat('M_g_road', GROUND['g_road'], .9)])
    for j, (k, c) in enumerate((('hatch', 3), ('suv', 0), ('van', 4))): car(k, c, 0.0, -4.5 * j, 0.0, 0.0, j)
    for d in (8, 20):
        a = math.radians(-30.0); shoot(T.ROOT + '/look/driver_%dm.png' % d, (0.6 + d * math.cos(a), -0.36 + d * math.sin(a), 1.65), (-0.2, -0.36, 1.15), lens=50.0 if d < 10 else 110.0)
    shoot(T.ROOT + '/look/driver_3m_front.png', (3.2, -1.3, 1.65), (-0.2, -0.36, 1.2), lens=35.0); shoot(T.ROOT + '/look/driver_3m_side.png', (-0.2, -3.4, 1.65), (-0.2, -0.36, 1.2), lens=35.0)
def auto(label, t):
    """the three views asked for: beside Bagshot Road (at DfT point 6910), beside the Twin Bridges roundabout, in a quiet street (Ringwood); the eye 2 m off the carriageway's edge, looking along the road"""
    info = pickle.load(open(T.WORK + '/net/edges.pkl', 'rb'))['info']; V = []
    def beside(P, w, back=25.0, side=1):
        k = len(P) // 2; d = P[min(k + 2, len(P) - 1)] - P[max(k - 2, 0)]; d = d / (np.hypot(*d) or 1); n = np.array([-d[1], d[0]]) * side; e = P[k] + n * (w / 2 + 2.0); a = P[k] + d * back; return e[0], e[1], a[0], a[1]
    def find(pred): return max((i for i in info.values() if pred(i)), key=lambda i: i['len'])
    i = min((i for i in info.values() if i['nm'] == 'Bagshot Road' and i['fwd']), key=lambda i: np.hypot(*(i['P'][len(i['P']) // 2] - np.array([3000.0, 1600.0])))); V.append(('Bagshot_Road', *beside(i['P'], i['w'], 40.0, -1)))
    i = min((i for i in info.values() if i['nm'] == 'Twin Bridges Roundabout'), key=lambda i: -i['len']); V.append(('Twin_Bridges', *beside(i['P'], i['w'], 12.0, -1)))
    i = find(lambda i: i['nm'] == 'Ringwood' and i['cls'] == 'residential' and i['fwd']); V.append(('quiet_street_Ringwood', *beside(i['P'], i['w'], 30.0, 1)))
    views(label, t, V)
if __name__ == '__main__':
    if sys.argv[1] == 'auto': auto(sys.argv[2], float(sys.argv[3])); sys.exit()
    if sys.argv[1] == 'drivers': drivers()
    else:
        label = sys.argv[2]; t = float(sys.argv[3]); a = sys.argv[4:]; views(label, t, [(a[k], *[float(v) for v in a[k + 1:k + 5]]) for k in range(0, len(a), 5)])
