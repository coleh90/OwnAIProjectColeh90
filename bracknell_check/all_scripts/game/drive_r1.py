"""Get into any parked car and drive through Bracknell.   Claude, 25 December 2026, for Project Bracknell.
Once, in the editor (not while playing), with the town's map open:
    import drive_r1; drive_r1.import_parts()      the cars' parts come in as new assets (folder MESHES), nothing else is touched
    drive_r1.prepare()                            puts SETS ready-made cars out of sight, 50 m under the ground, folder 'Town v4/Driving'; then save the map
While playing, walk_r4 calls  drive_r1.tick(w, pc, p, dt)  every picture: True while he drives (then walking does nothing).
    F  get in / get out     W  go    S  brake, then backwards    A D  steer    Space  handbrake    V  driver's seat / from behind    H  this list    mouse  look round
Only the running game's own copy of the world is changed (one parked car is taken away and a drivable one stands in its place); it is all gone when Play stops. Nothing is saved.
How it moves: two axles at their real distance, a tyre's grip, engine, brakes and air of an ordinary car of that class (drive_kinds.json); four wheels feel the ground; walls are felt with a box, parked cars, trees, posts and fences by their places."""
import json, math, os, re, sys, zlib
import unreal

SETS = 2                          # so many cars can be driven and left somewhere; the oldest one becomes a parked car again where it stands
MESHES = '/Game/Bracknell_v3/Vehicles/Drive_20261225'
LABEL = 'T4 drive '
FOLDER = 'Town v4/Driving'
REACH = 350.0                     # this near a car (cm) F gets him in
EYE = 165.0
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = next((d for d in (os.path.join(HERE, 'unreal_drive'), os.path.join(os.path.dirname(HERE), 'out', 'unreal_drive'), HERE) if os.path.isfile(os.path.join(d, 'drive_kinds.json'))), HERE)
PARTS = ('body', 'glass', 'wheel fl', 'wheel fr', 'wheel rl', 'wheel rr', 'steering', 'needle revs', 'needle mph')
G, MPH, R2D, D2R = 9.81, 2.236936, 180.0 / math.pi, math.pi / 180.0
GRIP, GRIP_GRASS = 0.76, 0.36     # share of the weight that the tyres hold sideways (dry road, grass)
BRAKE, BRAKE_GRASS, HAND = 6.1, 3.4, 3.3          # m/s2: a firm stop as in the Highway Code's distances, on grass, handbrake alone
WET = 0.54                         # so much of brakes and grip goes on a road wet from the rain of rain_r1: twice the braking distance (Highway Code, rule 227: "at least double")
UNDERSTEER = 0.0053               # rad of extra steering for 1 m/s2 sideways (3 degrees for 1 g)
KERB, WALL = 4.0, 16.5            # cm: from here a step is a kerb, from here it is a wall
VERSION = 'drive_r1, 25 Dec 2026'

# what stands about without a collision of its own: first match wins.  box = the mesh's own box, made smaller by so many cm on every side (and its width times .82: without the mirrors); post = radius in cm; bush = share of its width; None = can be driven over
SOLID = (('SM_Car_', '_glass', None), ('SM_Car_', '', ('box', 2, .82)), ('SM_Bus_', '__', ('box', 2, .84)), ('SM_Bus_', '', None), ('SM_Lorry_', '_glass', None), ('SM_Lorry_', '', ('box', 2)), ('SM_Bicycle_', '', ('box', 4)),
         ('SM_Street_Lamp', '', ('post', 10)), ('SM_Street_Bollard_KeepLeft', '', ('post', 16)), ('SM_Street_Bollard', '', ('post', 9)), ('SM_Street_Belisha', '', ('post', 6)), ('SM_Street_BusStop', '', ('post', 6)), ('SM_Street_Signal', '', ('post', 8)), ('SM_Street_Sign', '', ('post', 6)), ('SM_Street_', '_glass', None), ('SM_Street_', '', ('box', 1)),
         ('SM_Garden_Grass', '', None), ('SM_Garden_FencePost', '', ('post', 7)), ('SM_Garden_Fence', '', ('box', 0)), ('SM_Garden_Hedge', '', ('box', 12)), ('SM_Garden_BrickWall', '', ('box', 0)), ('SM_Garden_LowWall', '', ('box', 0)), ('SM_Garden_Gate', '', ('box', 0)), ('SM_Garden_Bin', '', ('box', 3)), ('SM_Garden_Conifer', '', ('bush', .30)), ('SM_Garden_Shrub', '', ('bush', .24)),
         ('SM_House_GarageDoor', '', ('box', 0)), ('SM_House_Door', '', ('box', 0)), ('SM_House_Patio', '_glass', None), ('SM_House_Patio', '', ('box', 0)), ('SM_House_Bay', '_glass', None), ('SM_House_Bay', '', ('box', 0)), ('SM_House_', '', None),
         ('SM_Forest_Snags', '', ('post', 14)), ('SM_Forest_Log', '', ('box', 4)), ('SM_Forest_Stump', '', ('post', 18)), ('SM_Forest_W_Stump', '', ('post', 16)), ('SM_Forest_W_Holly', '', ('bush', .15)), ('SM_Forest_W_Hawthorn', '', ('bush', .15)), ('SM_Forest_W_Hazel', '', ('bush', .15)), ('SM_Forest_W_Rhododendron', '', ('bush', .20)), ('SM_Forest_Rhododendron', '', ('bush', .20)), ('SM_Forest_', '', None),
         ('SM_Tree_Garden_Bush', '', ('post', 22)), ('SM_Tree_Garden_Small', '', ('post', 9)), ('SM_Tree_Birch', '', ('post', 13)), ('SM_Tree_Pine_Young', '', ('post', 9)), ('SM_Tree_Oak_Broad', '', ('post', 42)), ('SM_Tree_Oak_Medium', '', ('post', 32)), ('SM_Tree_Oak_Narrow', '', ('post', 24)), ('SM_Tree_Cedar', '', ('post', 60)), ('SM_Tree_Yew', '', ('post', 40)), ('SM_Tree_', '', ('post', 24)))

S = dict(game=None, car=None, sets=None, vols={}, scan=0.0, queue=[], down=None, view=0, look=[0.0, 0.0], ctrl=None, idle=0.0, taken=[], kinds=None, ground=None, t=0.0, say=None, mesh={}, log=[], tell=0.0, fail=0)


# ------------------------------------------------------------------ small sums
def norm(a): return (a + 180.0) % 360.0 - 180.0
def clamp(v, a, b): return a if v < a else b if v > b else v
def towards(v, to, step): return min(to, v + step) if v < to else max(to, v - step)
def axes(pitch, yaw, roll):
    """the three directions of a thing turned like this, as Unreal turns it: forwards, right, up"""
    p, y, r = pitch * D2R, yaw * D2R, roll * D2R; cp, sp, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    return ((cp * cy, cp * sy, sp), (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp), (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp))
def at(A, o, v): return (o[0] + A[0][0] * v[0] + A[1][0] * v[1] + A[2][0] * v[2], o[1] + A[0][1] * v[0] + A[1][1] * v[1] + A[2][1] * v[2], o[2] + A[0][2] * v[0] + A[1][2] * v[1] + A[2][2] * v[2])
def turned(A, pitch, yaw, roll):
    """directions of a part that is turned like this on the thing with the directions A"""
    B = axes(pitch, yaw, roll); return tuple(tuple(b[0] * A[0][k] + b[1] * A[1][k] + b[2] * A[2][k] for k in range(3)) for b in B)
def angles(A):
    """pitch, yaw, roll of three directions (the opposite of axes)"""
    X, Y, Z = A; pitch = math.atan2(X[2], math.hypot(X[0], X[1])); yaw = math.atan2(X[1], X[0]); s = (-math.sin(yaw), math.cos(yaw)); return pitch * R2D, yaw * R2D, math.atan2(Z[0] * s[0] + Z[1] * s[1], Y[0] * s[0] + Y[1] * s[1]) * R2D
def rot(A): p, y, r = angles(A); return unreal.Rotator(roll=r, pitch=p, yaw=y)
def vec(v): return unreal.Vector(v[0], v[1], v[2])
def yaw_of(q): return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z)) * R2D
def turn_of(q): return math.asin(clamp(2.0 * (q.z * q.x - q.w * q.y), -1.0, 1.0)) * R2D, yaw_of(q), math.atan2(-2.0 * (q.w * q.x + q.y * q.z), 1.0 - 2.0 * (q.x * q.x + q.y * q.y)) * R2D          # pitch, yaw, roll as Unreal works them out
def key(n):
    k = S['keys'].get(n) if 'keys' in S else None
    if k is None: k = unreal.Key(); k.set_editor_property('key_name', n); S.setdefault('keys', {})[n] = k
    return k
def say(w, text, secs=3.0, name='drive', colour=(1.0, .95, .75, 1.0)): unreal.SystemLibrary.print_string(w, text, True, False, unreal.LinearColor(*colour), secs, name)
def kinds():
    if S['kinds'] is None: S['kinds'] = json.load(open(os.path.join(DATA, 'drive_kinds.json'), encoding='utf-8'))['kinds']
    return S['kinds']
def mesh(name):
    if name not in S['mesh']: S['mesh'][name] = unreal.load_object(None, '%s/%s.%s' % (MESHES, name, name))
    return S['mesh'][name]


# ------------------------------------------------------------------ once, in the editor
def _editor_only():
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('drive_r1: stop Play first')
def _labels(i): return [LABEL + n + ('' if i == 0 else ' %d' % (i + 1)) for n in PARTS]
def prepare():
    """The ready-made cars: Python cannot make things in the running game, so they stand in the map, hidden, and are fetched when he gets in. Can be called again: what is there stays."""
    _editor_only(); K = kinds(); k = 'hatch' if 'hatch' in K else sorted(K)[0]; eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); there = {a.get_actor_label() for a in eas.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor)}; n = 0; miss = [m for m in _meshes(k) if mesh(m) is None]
    if miss: raise RuntimeError('drive_r1: not imported yet: %s; call import_parts() first' % miss)
    for i in range(SETS):
        for part, lab, m in zip(PARTS, _labels(i), _meshes(k)):
            if lab in there: continue
            a = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(600.0 * i, 0.0, 3000.0)); a.set_actor_label(lab); a.set_folder_path(FOLDER); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(mesh(m)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_actor_enable_collision(False)
            a.set_actor_hidden_in_game(True); a.set_editor_property('is_spatially_loaded', False); n += 1
    print('drive_r1: %d parts put ready (%d sets of %d); save the map now' % (n, SETS, len(PARTS))); return n
def unprepare():
    """Takes the ready-made cars out of the map again."""
    _editor_only(); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = [a for a in eas.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and a.get_actor_label().startswith(LABEL)]
    for a in L: eas.destroy_actor(a)
    print('drive_r1: %d parts taken away; save the map' % len(L)); return len(L)
def _meshes(k, bars=False): s = 'SM_Drive_%s_' % k; return [s + 'body', s + ('glass_bars' if bars else 'glass'), s + 'wheel_l', s + 'wheel_r', s + 'wheel_l', s + 'wheel_r', 'SM_Drive_steering', 'SM_Drive_needle', 'SM_Drive_needle']
INSTEAD = {'cr_decal_orange': 'cr_amber', 'cr_decal_red': 'cr_lamp_red', 'cr_decal_white': 'cr_drl', 'cr_board': 'cr_black', 'cr_slate': 'cr_trim', 'cr_mirror': 'cr_chrome', 'cr_drl': 'cr_plate_w', 'cr_lining': 'cr_trim'}          # if the town has no such material
def import_parts(town='import_town_into_unreal_2026-12-25_r10', again=False):
    """Brings the parts in with the town's own importer and gives them the town's own materials (MI_House_cr_...). New assets only, in MESHES. again=True: files that came in before are brought in anew."""
    import importlib
    _editor_only(); t = importlib.import_module(town); EAL = unreal.EditorAssetLibrary; P = json.load(open(os.path.join(DATA, 'drive_parts.json'), encoding='utf-8'))['parts']; mats = {}
    age = lambda p: (int((re.findall(r'/Houses_town(\d+)', p) or ['0'])[0]), p)          # town11 is newer than town8
    for a in EAL.list_assets('/Game/Bracknell_v3/Houses', recursive=True, include_folder=False):
        a = str(a).split('.')[0]; n = a.split('/')[-1]
        if n.startswith('MI_House_cr_') and (n[9:] not in mats or age(a) > age(mats[n[9:]])): mats[n[9:]] = a
    if 'cr_trim' not in mats: raise RuntimeError('drive_r1: the town has no car materials (MI_House_cr_trim)')
    ui = t.fbx_options(True); made, lack = 0, set()
    for name, q in sorted(P.items()):
        path = MESHES + '/' + name; there = EAL.does_asset_exist(path)
        if there and again: EAL.delete_asset(path); there = False
        if there and all('MI_House_' in (s.get_editor_property('material_interface').get_name() if s.get_editor_property('material_interface') else '') for s in unreal.load_asset(path).get_editor_property('static_materials')): continue          # finished before
        if not there: t.import_fbx(os.path.join(DATA, q['file'].replace('/', os.sep)), MESHES, name, ui)
        sm = unreal.load_asset(path); L = []; b = sm.get_bounding_box(); e = q['box_cm']; got = (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)
        if max(abs(x - y) for x, y in zip(got, e)) > 1.0: raise RuntimeError('drive_r1: %s came in the wrong size or the wrong way round: %s, wanted %s' % (name, [round(v, 1) for v in got], e))
        for s in sm.get_editor_property('static_materials'):
            s = s.copy(); m = str(s.get_editor_property('material_slot_name')); a = mats.get(m) or mats.get(INSTEAD.get(m, ''))
            if not a: lack.add(m)
            else: s.set_editor_property('material_interface', unreal.load_asset(a))
            L.append(s)
        sm.set_editor_property('static_materials', L); EAL.save_asset(path, only_if_is_dirty=False); made += 1; S['mesh'].pop(name, None)
    print('drive_r1: %d parts brought in, %d were there; no material for %s' % (made, len(P) - made, sorted(lack) or 'none')); return made


# ------------------------------------------------------------------ the ground's kind, from a file
def _ground():
    if S['ground'] is None:
        try: b = open(os.path.join(DATA, 'drive_ground.bin'), 'rb').read(); h = [int(v) for v in b[:64].split()]; S['ground'] = (*h, zlib.decompress(b[64:]))
        except Exception as e: unreal.log_warning('drive_r1: no map of the ground (%s): every ground counts as hard' % str(e)[:80]); S['ground'] = (0, 0, 0, 0, b'')
    return S['ground']
def surface(x, y):
    """1 hard, 2 grass and soil, 3 water, 0 not known"""
    x0, y0, nx, ny, b = _ground(); i, j = int((x - x0) // 100.0), int((y - y0) // 100.0); return b[j * nx + i] if 0 <= i < nx and 0 <= j < ny else 0


# ------------------------------------------------------------------ what stands about: the instances of the town's volumes
def rule(name):
    for a, b, r in SOLID:
        if name.startswith(a) and b in name: return r
    return None
def volumes(w, x, y, far=6000.0, now=True):
    """the town's volumes within so many cm; new ones are looked through once: now, or a few parts each picture"""
    out = []; seen = set()
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PCGVolume):
        n = a.get_path_name(); seen.add(n); v = S['vols'].get(n)
        if v is None: o, e = a.get_actor_bounds(False); v = S['vols'][n] = dict(a=a, box=(o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y), parts=None)
        b = v['box']
        if b[0] - far < x < b[2] + far and b[1] - far < y < b[3] + far: out.append(v)
    for n in [n for n in S['vols'] if n not in seen]: del S['vols'][n]          # gone with the part of the town that was left behind
    for v in out:
        if v['parts'] is None: v['parts'] = []; v['todo'] = list(v['a'].get_components_by_class(unreal.InstancedStaticMeshComponent))
        if now: _fill(v, 1 << 20)
    return out
def _fill(v, n):
    L = v['parts']
    for _ in range(min(n, len(v['todo']))):
        c = v['todo'].pop(); m = c.get_editor_property('static_mesh')
        if m is None: continue
        n = m.get_name(); r = rule(n); g = n.startswith('SM_Car_') and n.endswith('_glass')
        if r is None and not g: continue
        b = m.get_bounding_box(); L.append(dict(c=c, m=m, name=n, r=r, box=(b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z), got={}, near=[], last=None))
def obstacle(q, i):
    """one instance as (x, y, reach, kind, data, low, high, id); boxes: middle, half sizes, cos and sin of the turn"""
    if i in q['got']: return q['got'][i]
    t = q['c'].get_instance_transform(i, True); o = None
    if t is not None:
        p, s, b, r = t.translation, t.scale3d, q['box'], q['r']; k = (q['c'].get_name(), q['name'], i)
        if abs(s.x) > .05:
            z0, z1 = p.z + b[2] * s.z, p.z + b[5] * s.z
            if r[0] == 'post': R = r[1] * max(s.x, s.y) if q['name'].startswith('SM_Tree_') else r[1]; o = (p.x, p.y, R, 0, None, z0, max(z1, z0 + 60.0), k)
            elif r[0] == 'bush': R = r[1] * max((b[3] - b[0]) * s.x, (b[4] - b[1]) * s.y); o = (p.x, p.y, R, 0, None, z0, z1, k) if z1 - z0 > 70.0 else None
            else:
                a = yaw_of(t.rotation) * D2R; cs, sn = math.cos(a), math.sin(a); hx, hy = max((b[3] - b[0]) / 2 * abs(s.x) - r[1], 2.0), max((b[4] - b[1]) / 2 * abs(s.y) * (r[2] if len(r) > 2 else 1.0) - r[1], 2.0); mx, my = (b[0] + b[3]) / 2 * s.x, (b[1] + b[4]) / 2 * s.y
                o = (p.x + cs * mx - sn * my, p.y + sn * mx + cs * my, math.hypot(hx, hy), 1, (hx, hy, cs, sn), z0, z1, k) if z1 - z0 > 22.0 else None
    q['got'][i] = o; return o
def scan(w, x, y, vx=0.0, vy=0.0, n=14):
    """a few parts each tick; every one is asked again when the car has gone 8 m since"""
    if S['t'] >= S['scan']:
        S['scan'] = S['t'] + 1.0; S['round'] = volumes(w, x, y, 6000.0, n == 0); _sort()
    todo = next((v for v in S['round'] if v['todo']), None)
    if todo:
        _fill(todo, 40)
        if not todo['todo']: _sort()
    L = S.get('near') or []; cx, cy = x + clamp(vx * .7, -2000, 2000), y + clamp(vy * .7, -2000, 2000)
    for _ in range(min(n, len(L))):
        S['next'] = (S.get('next', -1) + 1) % len(L); q = L[S['next']]
        if q['last'] is None or abs(q['last'][0] - cx) + abs(q['last'][1] - cy) > 800.0: _ask(q, cx, cy, x_z(S))
def _sort(): S['near'] = [q for v in S['round'] for q in v['parts'] if q['r']]; _again([v for v in S['round'] if not v['todo']])
def x_z(s): c = s['car']; return c['z'] if c else s.get('pz', 0.0)
def _ask(q, x, y, z, far=3600.0):
    q['last'] = (x, y); q['near'] = [o for o in (obstacle(q, i) for i in q['c'].get_instances_overlapping_sphere(unreal.Vector(x, y, z), far, True)) if o]
def _again(V):
    """a car that was taken stands there again when its part of the town was unloaded and came back: take it away again"""
    for t in S['taken']:
        for v in V:
            if v['a'].get_path_name() != t['vol'] or t['c'] in [q['c'] for q in v['parts']]: continue
            _hide(t, v)
def _hide(t, v, off=True):
    """takes the parked car (paint and glass) out of its volume, or puts it at t['at']"""
    n = 0
    for q in v['parts']:
        if q['name'] == t['name'] or q['name'] == t['glass']:
            x, y, z = t['home']; L = q['c'].get_instances_overlapping_sphere(unreal.Vector(x, y, z), 60.0, True) if off else [t['i'].get(q['name'], -1)]
            for i in L:
                if i < 0: continue
                k = q['c'].get_instance_transform(i, True); p = k.translation
                if off and abs(p.x - x) + abs(p.y - y) > 8.0: continue
                a = turn_of(k.rotation); T = unreal.Transform(location=p, rotation=unreal.Rotator(roll=a[2], pitch=a[0], yaw=a[1]), scale=unreal.Vector(.0005, .0005, .0005)) if off else unreal.Transform(location=vec(t['at'][0]), rotation=unreal.Rotator(roll=t['at'][3], pitch=t['at'][2], yaw=t['at'][1]), scale=unreal.Vector(1.0, 1.0, 1.0))
                q['c'].update_instance_transform(i, T, True, True, True); t['i'][q['name']] = i; q['got'].pop(i, None); q['last'] = None; n += 1
            if q['name'] == t['name']: t['c'] = q['c']
    return n


# ------------------------------------------------------------------ does the car fit there
def touches(c, x, y, yaw, z, grow=0.0, skip=()):
    """the first thing with a known place that the car would stand in, or None"""
    cs, sn = math.cos(yaw * D2R), math.sin(yaw * D2R); b = c['K']['box']; hl, hw = b['length'] / 2 - 3.0 + grow, b['width'] / 2 - 3.0 + grow; R = math.hypot(hl, hw)
    for q in S.get('near') or ():
        for o in q['near']:
            dx, dy = o[0] - x, o[1] - y
            if dx * dx + dy * dy > (R + o[2]) ** 2 or o[5] > z + 130.0 or o[6] < z + 20.0 or o[7] in skip: continue
            if _hit(dx, dy, cs, sn, hl, hw, o): return o
    for e in S['sets'] or ():          # the other cars he has driven
        if e is not c and e.get('K') and e['out']:
            f = e['K']['box']; a = e['yaw'] * D2R; o = (e['x'], e['y'], math.hypot(f['length'] / 2, f['width'] / 2), 1, (f['length'] / 2 - 2, f['width'] / 2 - 2, math.cos(a), math.sin(a)), e['z'], e['z'] + f['height'], ('left', e['n'], 0)); dx, dy = o[0] - x, o[1] - y
            if dx * dx + dy * dy < (R + o[2]) ** 2 and abs(e['z'] - z) < 150.0 and _hit(dx, dy, cs, sn, hl, hw, o): return o
    return None
def _hit(dx, dy, cs, sn, hl, hw, o):
    u, v = dx * cs + dy * sn, -dx * sn + dy * cs          # its middle as seen from the car
    if o[3] == 0: a, b = u - clamp(u, -hl, hl), v - clamp(v, -hw, hw); return a * a + b * b < o[2] * o[2]
    hx, hy, c2, s2 = o[4]; c, s = abs(cs * c2 + sn * s2), abs(cs * s2 - sn * c2)
    if abs(u) > hl + hx * c + hy * s or abs(v) > hw + hx * s + hy * c: return False
    p, q = dx * c2 + dy * s2, -dx * s2 + dy * c2; return abs(p) < hx + hl * c + hw * s and abs(q) < hy + hl * s + hw * c
def sweep(w, c, a, b, yaw, pitch, roll, low, slim=1.0):
    """a box of the car's size goes from a to b (points on the ground plane): share of the way that is free, and whether it was stuck from the start"""
    B = c['K']['box']; top = B['height'] - 14.0; A = axes(pitch, yaw, roll); h = (low + top) / 2; up = (0.0, 0.0, h); p0, p1 = at(A, a, up), at(A, b, up)
    r = unreal.SystemLibrary.box_trace_single(w, vec(p0), vec(p1), unreal.Vector((B['length'] / 2 - 5.0) * slim, (B['width'] / 2 - 4.0) * slim, (top - low) / 2), unreal.Rotator(roll=roll, pitch=pitch, yaw=yaw), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, S['mine'], unreal.DrawDebugTrace.NONE, True)
    if not r: return 1.0, False, 0.0
    t = r.to_tuple()
    if not t[0]: return 1.0, False, 0.0
    return float(t[2]), bool(t[1]) or t[2] <= 0.0, float(t[7].z)
def free(w, c, a, b, yaw, pitch, roll):
    """walls: a slope that the box brushes against is no wall"""
    f, stuck, nz = sweep(w, c, a, b, yaw, pitch, roll, 30.0, c['slim'])
    if f < 1.0 and nz > .62: f, stuck, nz = sweep(w, c, a, b, yaw, pitch, roll, 62.0, c['slim'])
    return (0.0 if stuck else f) if f < 1.0 else 1.0
def feel(w, x, y, z, up=45.0, down=170.0):
    """height of the ground there, or None"""
    r = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, z + up), unreal.Vector(x, y, z - down), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, S['mine'], unreal.DrawDebugTrace.NONE, True); return r.to_tuple()[5].z if r else None


# ------------------------------------------------------------------ one car
def _new(i, actors): return dict(n=i, a=actors, K=None, kind=None, out=False, when=0.0, x=0.0, y=0.0, z=0.0, yaw=0.0)
def _stand(c, kind, x, y, z, yaw, pitch=0.0, roll=0.0):
    K = kinds()[kind]; W = K['wheels']; c.update(K=K, kind=kind, x=x, y=y, z=z, yaw=yaw, v=0.0, d=0.0, r=0.0, thr=0.0, brk=0.0, bk=0.0, way=0.0, acc=0.0, lat=0.0, gp=pitch, gr=roll, pitch=pitch, roll=roll, pv=0.0, rv=0.0, zb=z, zv=0.0, hz=z, hv=0.0, jolt=0.0, slim=1.0, skip=set(), wait=0.0, why='', leaving=0.0, out=True, revs=.8, soft=0.0)
    A = axes(pitch, yaw, roll); c['w'] = [at(A, (x, y, z), (W[n][0], W[n][1], 0.0))[2] for n in ('fl', 'fr', 'rl', 'rr')]; c['ws'] = list(c['w'])
def plane(c, w):
    """height at the middle, pitch and roll of the ground under four wheels"""
    K = c['K']; W = K['wheels']; f, b, l, r = (w[0] + w[1]) / 2, (w[2] + w[3]) / 2, (w[0] + w[2]) / 2, (w[1] + w[3]) / 2; L = K['wheelbase']; xb = W['rl'][0]; return b + (f - b) * (-xb / L), math.atan2(f - b, L) * R2D, math.atan2(l - r, K['track'][0]) * R2D
def wet():
    """how wet the road is, 0 to 1, if the weather script runs beside this one"""
    m = sys.modules.get('rain_r1')
    try: return clamp(float(m.factors().get('wet', 0.0)), 0.0, 1.0) if m else 0.0
    except Exception: return 0.0
def drive(w, c, go, stop, left, right, hand, dt):
    """one step of the car: pedals and steering in, new place out"""
    K = c['K']; P = K['pull']; L = K['wheelbase'] / 100.0; v = c['v']; s = abs(v); W = K['wheels']; soft = c['soft']; dry = 1.0 - WET * wet(); mu = (GRIP + (GRIP_GRASS - GRIP) * soft) * G * dry
    # pedals: a foot needs a moment
    c['thr'] = towards(c['thr'], 1.0 if go else 0.0, dt * (3.0 if go else 7.0)); c['wait'] = 0.0 if s > .3 else c['wait'] + dt; back = stop and not go and v < .3 and (c['wait'] > .30 or v < -.1); braking = stop and v > .1 or go and v < -.1
    c['brk'] = towards(c['brk'], 1.0 if braking else 0.0, dt * (5.0 if braking else 9.0)); pull = 0.0
    if go and v > -.1: pull = c['thr'] * min(P['a0'], P['pw'] / max(s, .5))
    c['bk'] = towards(c['bk'], 1.0 if back else 0.0, dt * 2.5)
    if back and s < 5.4: pull = -1.7 * c['bk']
    pull = clamp(pull, -mu * .55, mu * .62); lift = -G * math.sin(c['gp'] * D2R)
    drag = P['rr'] + P['k'] * v * v + (.55 * min(1.0, s / 4.0) if not go and not back else 0.0) + soft * (.75 + .085 * s) + c['brk'] * (BRAKE + (BRAKE_GRASS - BRAKE) * soft) * dry + (HAND * (1.0 - .4 * soft) * dry if hand else 0.0)
    if s < .12 and not pull: a = -v / max(dt, 1e-3); v = 0.0          # stands, also on a hill
    else:
        a = pull + (lift if s > .12 or abs(pull) > abs(lift) * .5 else 0.0); v1 = v + a * dt; d = drag * dt; v1 = 0.0 if (abs(v1) <= d and (braking or hand or not pull)) else v1 - math.copysign(min(d, abs(v1)), v1); a = (v1 - v) / dt; v = v1
    # steering: quick in a car park, gentle on the road
    lock = K['max_steer_deg'] * D2R; ay = (5.0 if soft < .5 else 2.4) * (1.0 - .3 * wet()); most = min(lock, math.atan(L * ay / max(v * v, .01)) + UNDERSTEER * ay); want = (float(right) - float(left)) * most; rate = lock / .72 / (1.0 + (s / 8.5) ** 2) + .05
    c['d'] = towards(c['d'], want, dt * rate * (1.7 if abs(want) < abs(c['d']) or want * c['d'] < 0 else 1.0)); k = math.tan(c['d']) / (L + UNDERSTEER * v * v); lim = mu / max(v * v, .5); slip = abs(k) > lim; k = clamp(k, -lim, lim)
    if slip and s > 3: v -= math.copysign(min(1.2 * dt, abs(v)), v)
    lag = min(.13, .015 + s * .012); c['r'] += (k * v - c['r']) * (1.0 - math.exp(-dt / lag)); c['r'] = 0.0 if v == 0.0 else c['r']
    c['acc'] += (a - c['acc']) * (1.0 - math.exp(-dt / .07)); c['lat'] += (c['r'] * v - c['lat']) * (1.0 - math.exp(-dt / .07))
    # the new place: the back axle goes where the car points
    way = v * dt * 100.0; dy = c['r'] * dt * R2D; c['v'] = v; c['why'] = ''
    if way or dy:
        xb = W['rl'][0]; a0, a1 = c['yaw'] * D2R, (c['yaw'] + dy) * D2R; am = (a0 + a1) / 2; rx, ry = c['x'] + math.cos(a0) * xb + math.cos(am) * way, c['y'] + math.sin(a0) * xb + math.sin(am) * way; x, y, yaw = rx - math.cos(a1) * xb, ry - math.sin(a1) * xb, norm(c['yaw'] + dy)
        f = _move(w, c, x, y, yaw, dt)
        if f < 1.0:          # against something: stand still there, no bounce
            if abs(c['v']) > 1.2: c['pv'] -= clamp(c['v'] * 6.0, -40.0, 40.0)
            c['v'] = 0.0; c['r'] = 0.0; c['acc'] = 0.0; c['lat'] = 0.0
        c['way'] += way * f
    _springs(c, dt); _gears(c, go, dt)
def _wheels(w, c, x, y, yaw):
    """the ground under the four wheels at a place; None where there is none"""
    cs, sn = math.cos(yaw * D2R), math.sin(yaw * D2R); out = []
    for n, z in zip(('fl', 'fr', 'rl', 'rr'), c['w']): p = c['K']['wheels'][n]; out.append(feel(w, x + cs * p[0] - sn * p[1], y + sn * p[0] + cs * p[1], z))
    return out
def _move(w, c, x, y, yaw, dt):
    """tries the new place; returns how much of the step was free (less than 1: something is in the way)"""
    x0, y0, yaw0 = c['x'], c['y'], c['yaw']; far = math.hypot(x - x0, y - y0); g = _wheels(w, c, x, y, yaw)
    if None in g: c['why'] = 'edge'; return 0.0
    up = [a - b for a, b in zip(g, c['w'])]
    if max(up) > WALL + far * .45: c['why'] = 'step'; return 0.0
    if min(up) < -45.0 - far * .45: c['why'] = 'drop'; return 0.0
    h, gp, gr = plane(c, g)
    if abs(gp) > 24.0 and abs(gp) > abs(c['gp']) or abs(gr) > 21.0 and abs(gr) > abs(c['gr']): c['why'] = 'steep'; return 0.0
    if surface(x + math.cos(yaw * D2R) * c['K']['wheels']['fl'][0], y + math.sin(yaw * D2R) * c['K']['wheels']['fl'][0]) == 3 and c['v'] > 0: c['why'] = 'water'; return 0.0
    # things with a known place
    o = touches(c, x, y, yaw, h, 0.0, c['skip'])
    if o is not None:
        lo, hi = 0.0, 1.0
        for _ in range(5):
            m = (lo + hi) / 2; lo, hi = (lo, m) if touches(c, x0 + (x - x0) * m, y0 + (y - y0) * m, yaw0 + norm(yaw - yaw0) * m, h, 0.0, c['skip']) else (m, hi)
        c['why'] = o[7][1]; f = lo
    else: f = 1.0
    # walls
    z0 = c['hz']; t = free(w, c, (x0, y0, z0), (x0 + (x - x0) * f, y0 + (y - y0) * f, z0 + (h - z0) * f), yaw0 + norm(yaw - yaw0) * f, gp, gr) if f > 0.0 else 1.0
    if t < 1.0: f *= max(0.0, t - .06); c['why'] = 'wall'
    if f <= 0.0: return 0.0
    if f < 1.0: x, y, yaw = x0 + (x - x0) * f, y0 + (y - y0) * f, yaw0 + norm(yaw - yaw0) * f; g = [b + (a - b) * f for a, b in zip(g, c['w'])]; h, gp, gr = plane(c, g)
    k = max(up[:2]) if c['v'] > 0 else max(up[2:])          # over a kerb: a thump, and some speed goes
    if k > KERB + far * .30 and c['jolt'] <= 0.0: c['v'] *= 1.0 - min(.45, .018 * abs(c['v']) * k / 6.0); c['jolt'] = .25
    c['jolt'] -= dt; c.update(x=x, y=y, yaw=yaw, w=g, gp=gp, gr=gr); c['hv'] = clamp((h - c['hz']) / max(dt, 1e-3), -350.0, 350.0); c['hz'] = h; n = sum(surface(*p) == 2 for p in _spots(c)); c['soft'] = towards(c['soft'], n / 4.0, dt * 4.0); return f
def _spots(c):
    cs, sn = math.cos(c['yaw'] * D2R), math.sin(c['yaw'] * D2R); return [(c['x'] + cs * p[0] - sn * p[1], c['y'] + sn * p[0] + cs * p[1]) for p in (c['K']['wheels'][n] for n in ('fl', 'fr', 'rl', 'rr'))]
def _springs(c, dt):
    """body on its springs: follows the ground under the wheels, dips when braking, leans in bends; wheels climb a kerb, they don't jump it"""
    lift = (abs(c['v']) * 90.0 + 30.0) * dt; c['ws'] = [towards(a, b, lift + abs(a - b) * min(1.0, dt * 6.0)) for a, b in zip(c['ws'], c['w'])]; h, gp, gr = plane(c, c['ws']); n = max(1, int(math.ceil(dt / .008))); e = dt / n
    tp, tr = gp + .19 * c['acc'], gr - .42 * c['lat']
    for _ in range(n):
        for a, b, to, f, z in (('zb', 'zv', h, 9.4, .45), ('pitch', 'pv', tp, 9.8, .42), ('roll', 'rv', tr, 10.2, .42)):
            go = c['hv'] if a == 'zb' else 0.0; c[b] += (-f * f * (c[a] - to) - 2 * z * f * (c[b] - go)) * e; c[a] += c[b] * e
    c['zb'] = clamp(c['zb'], h - 8.0, h + 9.0); c['pitch'] = clamp(c['pitch'], gp - 5.0, gp + 5.0); c['roll'] = clamp(c['roll'], gr - 6.0, gr + 6.0); c['z'] = c['hz']
def _gears(c, go, dt):
    """only for the needle: road speed at 1,000 turns a minute in six gears"""
    s = abs(c['v']) * MPH; gear = next((g for g, top in ((5.0, 13.), (9.0, 24.), (14., 36.), (19.5, 48.), (25.5, 60.)) if s < top), 32.); c['revs'] += (clamp(s / gear + (.5 * c['thr'] if s < 6 else 0.0), .8, 6.2) - c['revs']) * (1.0 - math.exp(-dt / .18))
def _show(c):
    """puts the parts where the car is"""
    K = c['K']; W = K['wheels']; A = axes(c['pitch'], c['yaw'], c['roll']); o = (c['x'], c['y'], c['zb']); a = c['a']; r = rot(A)
    a['body'].set_actor_location_and_rotation(vec(o), r, False, True); a['glass'].set_actor_location_and_rotation(vec(o), r, False, True); h, gp, gr = plane(c, c['ws']); B = axes(gp, c['yaw'], gr); roll_ = -(c['way'] / K['wheel_radius'] * R2D) % 360.0
    L = K['wheelbase']; t = math.tan(c['d']); hw = K['track'][0] / 2          # the inner wheel turns further in a bend
    for n, zw in zip(('fl', 'fr', 'rl', 'rr'), c['ws']):
        p = W[n]; q = at(B, (c['x'], c['y'], h), (p[0], p[1], 0.0)); st = math.atan2(L * t, L + (hw if n == 'fl' else -hw) * t) * R2D if n[0] == 'f' else 0.0; a['wheel ' + n].set_actor_location_and_rotation(unreal.Vector(q[0], q[1], zw + p[2]), rot(turned(B, roll_ if roll_ < 180 else roll_ - 360, st, 0.0)), False, True)
    q = K['steering']; a['steering'].set_actor_location_and_rotation(vec(at(A, o, q['middle'])), rot(turned(A, q['pitch'], 0.0, clamp(c['d'] * R2D / K['max_steer_deg'], -1.0, 1.0) * q['lock_to_lock_turns'] * 180.0)), False, True)
    for d, val in zip(K['dials'], (c['revs'], abs(c['v']) * MPH)): a['needle ' + ('revs' if d['what'] == 'revs_1000' else 'mph')].set_actor_location_and_rotation(vec(at(A, o, d['pivot'])), rot(turned(A, d['pitch'], 0.0, d['roll_at_0'] + d['roll_per_unit'] * clamp(val, 0.0, d['top']))), False, True)


# ------------------------------------------------------------------ in and out
def _find(w):
    """the ready-made cars in the running game"""
    D = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
        l = a.get_actor_label()
        if l.startswith(LABEL): D[l] = a
    S['sets'] = [_new(i, {n: D[l] for n, l in zip(PARTS, _labels(i))}) for i in range(8) if all(l in D for l in _labels(i))]
def _all_cars(w, x, y, z):
    """every parked or left car near him: (distance to its side, kind, what)"""
    L = []
    for v in volumes(w, x, y, 1200.0):
        for q in v['parts']:
            if not q['name'].startswith('SM_Car_') or q['name'].endswith('_glass'): continue
            for i in q['c'].get_instances_overlapping_sphere(unreal.Vector(x, y, z - 100.0), 900.0, True):
                o = obstacle(q, i)
                if o and abs((o[5] + 80.0) - (z - EYE + 80.0)) < 160.0: L.append((_away(x, y, o), q['name'][7:].split('__')[0].replace('_bars', ''), (v, q, i)))
    for e in S['sets'] or ():
        if e['out'] and e is not S['car']:
            f = e['K']['box']; a = e['yaw'] * D2R; L.append((_away(x, y, (e['x'], e['y'], 0, 1, (f['length'] / 2, f['width'] / 2, math.cos(a), math.sin(a)))), e['kind'], e)) if abs(e['z'] + EYE - z) < 200.0 else None
    return sorted(L, key=lambda q: q[0])
def _away(x, y, o): dx, dy = x - o[0], y - o[1]; hx, hy, c, s = o[4]; u, v = dx * c + dy * s, -dx * s + dy * c; return math.hypot(max(abs(u) - hx, 0.0), max(abs(v) - hy, 0.0))
def near(w, pc, p):
    """(distance in cm, kind) of the nearest car within reach that can be driven, or None"""
    _same_game(w)
    if S['sets'] is None: _find(w)
    a = p.get_actor_location(); L = [q for q in _all_cars(w, a.x, a.y, a.z) if q[0] <= REACH and q[1] in kinds()]; return (L[0][0], L[0][1]) if L else None
def _get_in(w, pc, p):
    if S['sets'] is None: _find(w)
    if not S['sets']: say(w, 'No car is ready for driving in this map (drive_r1.prepare() puts them there)', 5.0); return
    a = p.get_actor_location(); S['pz'] = a.z - EYE; L = _all_cars(w, a.x, a.y, a.z); L = [q for q in L if q[0] <= REACH]
    if not L: say(w, 'No car near enough: stand beside one and press F'); return
    ok = [q for q in L if q[1] in kinds() and (mesh('SM_Drive_%s_body' % q[1]) is not None)]
    if not ok: say(w, 'This one cannot be driven yet (%s)' % L[0][1]); return
    _, kind, what = ok[0]
    if isinstance(what, dict): c = what
    else:
        c = min(S['sets'], key=lambda e: (e['out'], e['when']))
        if c['out']: _give_back(w, c)
        v, q, i = what; t = q['c'].get_instance_transform(i, True); m = t.translation; A = axes(*turn_of(t.rotation)); B = ((-A[0][0], -A[0][1], -A[0][2]), (-A[1][0], -A[1][1], -A[1][2]), A[2]); pi, ya, ro = angles(B)          # the parked one looks along -X
        T = dict(vol=v['a'].get_path_name(), name=q['name'], glass='SM_Car_%s_glass' % q['name'][7:].split('__')[0], home=(m.x, m.y, m.z), i={}, c=q['c']); paint = None
        for s in q['m'].get_editor_property('static_materials'):
            if str(s.get_editor_property('material_slot_name')) == 'cr_paint': paint = s.get_editor_property('material_interface')
        for part, n in zip(PARTS, _meshes(kind, '_bars' in q['name'] and mesh('SM_Drive_%s_glass_bars' % kind) is not None)): c['a'][part].static_mesh_component.set_static_mesh(mesh(n))
        if paint is not None: c['a']['body'].static_mesh_component.set_material(0, paint)
        _hide(T, v); S['taken'].append(T); c['from'] = T; _stand(c, kind, m.x, m.y, m.z, ya, pi, ro)
        for part in PARTS: c['a'][part].set_actor_hidden_in_game(False)
    c['when'] = S['t']; S['car'] = c; S['mine'] = [p] + [e['a'][n] for e in S['sets'] for n in PARTS]; S['scan'] = 0.0; S['look'] = [0.0, 0.0]; S['ctrl'] = None; S['cam'] = None; S['tell'] = 0.0
    p.set_actor_enable_collision(False); _still(p); scan(w, c['x'], c['y'], n=0)
    for q in S['near']: _ask(q, c['x'], c['y'], c['z'])          # everything round him at once, this one time
    g = _wheels(w, c, c['x'], c['y'], c['yaw']); g = [b if a is None else a for a, b in zip(g, c['w'])]; c['w'] = g; c['hz'], c['gp'], c['gr'] = plane(c, g); c['ws'] = list(g); c['z'] = c['hz']
    c['skip'] = set()          # what the parked car already touches does not hold it back; a wall it stands against neither
    for _ in range(12):
        o = touches(c, c['x'], c['y'], c['yaw'], c['z'], 1.5, c['skip'])
        if o is None: break
        c['skip'].add(o[7])
    _slim(w, c); _show(c); help_(w); print('drive_r1: in a %s, %.0f cm away' % (kind, ok[0][0]))
def _slim(w, c):
    """parked with its side in a hedge or against a wall: a slimmer box until it is clear"""
    o = (c['x'], c['y'], c['z']); b = (o[0], o[1], o[2] + 1.0); c['slim'] = next((k for k in (1.0, .93, .86, .78, .68, .55) if not sweep(w, c, o, b, c['yaw'], c['gp'], c['gr'], 34.0, k)[1]), .45)
def _still(p):
    m = p.get_component_by_class(unreal.FloatingPawnMovement)
    if m: m.set_editor_property('max_speed', 0.0); m.set_editor_property('velocity', unreal.Vector(0.0, 0.0, 0.0))
def _get_out(w, pc, p):
    c = S['car']
    if abs(c['v']) > .25:          # still rolling: slowly, the car brakes by itself and he gets out when it stands
        if abs(c['v']) < 4.5: c['leaving'] = 2.5
        else: say(w, 'Slow down first (S), then F', 2.0)
        return
    c['leaving'] = 0.0
    b = c['K']['box']; hw, hl = b['width'] / 2, b['length'] / 2; A = axes(0.0, c['yaw'], 0.0); o = (c['x'], c['y'], c['z']); spot = None
    for u, v in ((5.0, hw + 48.0), (-70.0, hw + 48.0), (70.0, hw + 52.0), (5.0, hw + 85.0), (-10.0, -hw - 48.0), (-90.0, -hw - 48.0), (-hl - 65.0, 0.0), (hl + 65.0, 0.0)):
        q = at(A, o, (u, v, 0.0)); g = feel(w, q[0], q[1], c['z'], 90.0, 260.0)
        if g is None or surface(q[0], q[1]) == 3: continue
        r = unreal.SystemLibrary.box_trace_single(w, unreal.Vector(o[0], o[1], o[2] + 105.0), unreal.Vector(q[0], q[1], g + 105.0), unreal.Vector(20.0, 20.0, 55.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=c['yaw']), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, S['mine'], unreal.DrawDebugTrace.NONE, True)
        if r and r.to_tuple()[0]: continue
        if any(math.hypot(e[0] - q[0], e[1] - q[1]) < 24.0 if e[3] == 0 and math.hypot(e[0] - q[0], e[1] - q[1]) < e[2] + 24.0 else e[3] == 1 and _away(q[0], q[1], e) < 22.0 for n in S.get('near') or () for e in n['near'] if e[5] < g + 150.0 and e[6] > g + 30.0): continue
        spot = (q[0], q[1], g + EYE); break
    if spot is None: say(w, 'No room to get out here: move the car a little', 3.0); return
    p.set_actor_enable_collision(True); p.set_actor_location(vec(spot), False, True); cr = pc.get_control_rotation(); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=clamp(norm(cr.pitch), -20.0, 20.0), yaw=cr.yaw)); c['v'] = 0.0; c['when'] = S['t']; c['d'] *= .3; _show(c); S['car'] = None; say(w, '', 0.1, 'drivemph'); say(w, 'F  get in again', 3.0)
def _give_back(w, c):
    """the oldest car he left becomes a parked one again, where it stands; if its part of the town is not loaded it only goes"""
    t = c.get('from'); v = S['vols'].get(t['vol']) if t else None
    if v and v['parts']: A = axes(c['pitch'], c['yaw'], c['roll']); B = ((-A[0][0], -A[0][1], -A[0][2]), (-A[1][0], -A[1][1], -A[1][2]), A[2]); pi, ya, ro = angles(B); t['at'] = ((c['x'], c['y'], c['zb']), ya, pi, ro); _hide(t, v, False); S['taken'] = [q for q in S['taken'] if q is not t]
    for part in PARTS: c['a'][part].set_actor_hidden_in_game(True); c['a'][part].set_actor_location(unreal.Vector(600.0 * c['n'], 0.0, 3000.0), False, True)
    c['out'] = False; c['from'] = None
def help_(w):
    for i, l in enumerate(reversed(('F  get out      V  driver\'s seat or from behind      mouse  look round', 'W  go      S  brake, then backwards      A D  steer      Space  handbrake', 'H  this list      Esc  stop'))): say(w, l, 9.0, 'driveh%d' % i)


# ------------------------------------------------------------------ the view
def _view(w, pc, p, c, dt):
    cr = pc.get_control_rotation(); L = S['look']; my = norm(cr.yaw - S['ctrl'][1]) if S['ctrl'] else 0.0; mp = norm(cr.pitch - S['ctrl'][0]) if S['ctrl'] else 0.0; S['idle'] = 0.0 if abs(my) + abs(mp) > .02 else S['idle'] + dt; L[0] += my; L[1] += mp
    if S['view'] == 0:
        L[0] = clamp(L[0], -150.0, 150.0); L[1] = clamp(L[1], -55.0, 45.0); A = axes(c['pitch'], c['yaw'], c['roll'] * .7); e = c['K']['eye']; pos = at(axes(c['pitch'], c['yaw'], c['roll']), (c['x'], c['y'], c['zb']), (e[0], e[1] + .06 * L[0] * (L[0] < 0) * .5, e[2])); pi, ya, ro = angles(turned(A, L[1], L[0], 0.0))
    else:
        L[0] = norm(L[0]); L[1] = clamp(L[1], -45.0, 25.0)
        if S['idle'] > 1.3 and abs(c['v']) > 2.0: k = math.exp(-dt / .8); L[0] *= k; L[1] *= k          # looks ahead again by itself
        cam = S['cam'] = S['cam'] or [c['yaw'], c['zb']]; cam[0] += norm(c['yaw'] - cam[0]) * (1.0 - math.exp(-dt / .22)); cam[1] += (c['zb'] - cam[1]) * (1.0 - math.exp(-dt / .12)); b = c['K']['box']; f = axes(-9.0 + L[1], cam[0] + L[0], 0.0)[0]; o = (c['x'], c['y'], cam[1] + b['height'] * .82); far = b['length'] * .5 + 330.0; q = (o[0] - f[0] * far, o[1] - f[1] * far, o[2] - f[2] * far)
        r = unreal.SystemLibrary.box_trace_single(w, vec(o), vec(q), unreal.Vector(18.0, 18.0, 18.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, S['mine'], unreal.DrawDebugTrace.NONE, True); k = 1.0
        if r and r.to_tuple()[0]: k = max(.12, r.to_tuple()[2] * .97)
        S['pull'] = min(k, S.get('pull', 1.0) + dt * .9); k = S['pull']; pos = (o[0] - f[0] * far * k, o[1] - f[1] * far * k, o[2] - f[2] * far * k); pi, ya, ro = -9.0 + L[1], cam[0] + L[0], 0.0
    p.set_actor_location(vec(pos), False, True); pc.set_control_rotation(unreal.Rotator(roll=ro, pitch=pi, yaw=ya)); S['ctrl'] = (pi, ya)


# ------------------------------------------------------------------ every picture
def _same_game(w):
    """a new Play begins from nothing"""
    n = w.get_path_name(); t = unreal.GameplayStatics.get_time_seconds(w)
    if S['game'] != n or t < S['t'] - .5: reset(); S['game'] = n
    S['t'] = t
def reset():
    """forgets the last game (called when Play stops or starts)"""
    S.update(game=None, car=None, sets=None, vols={}, near=[], round=[], scan=0.0, down=None, view=S['view'], look=[0.0, 0.0], ctrl=None, taken=[], cam=None, t=0.0, tell=0.0, mine=[], pull=1.0, fail=0)
def tick(w, pc, p, dt):
    """to be called every picture while the game runs; True while he drives"""
    try:
        _same_game(w); dt = clamp(dt, .001, .05); now = {k for k in ('F', 'V', 'H') if pc.is_input_key_down(key(k))}; new = now - (S['down'] if S['down'] is not None else now); S['down'] = now; c = S['car']
        if c is None:
            if 'F' in new: _get_in(w, pc, p)
            return S['car'] is not None
        if 'F' in new: _get_out(w, pc, p)
        if S['car'] is None: return False
        if 'V' in new: S['view'] = 1 - S['view']; S['cam'] = None; S['look'] = [0.0, 0.0]; S['ctrl'] = None; pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=c['yaw']))
        if 'H' in new: help_(w)
        d = lambda *k: any(pc.is_input_key_down(key(n)) for n in k); a = c['yaw'] * D2R; vx, vy = math.cos(a) * c['v'] * 100, math.sin(a) * c['v'] * 100; scan(w, c['x'], c['y'], vx, vy)
        go, stop, hand = d('W', 'Up'), d('S', 'Down'), d('SpaceBar')
        if c['leaving'] > 0.0:
            c['leaving'] = 0.0 if go or stop else c['leaving'] - dt; go, stop, hand = go, stop or c['v'] > .1, True
            if abs(c['v']) < .05: _get_out(w, pc, p)
            if S['car'] is None: return False
        drive(w, c, go, stop, d('A', 'Left'), d('D', 'Right'), hand, dt)
        if c['skip'] and S['t'] > S['tell']: c['skip'] = {o for o in c['skip'] if any(e[7] == o and _near_box(c, e) for q in S['near'] for e in q['near'])}          # clear of the hedge it stood in: from now on it counts
        if c['slim'] < 1.0 and abs(c['v']) > .3 and S['t'] > S['tell']: _slim(w, c)
        _show(c); _still(p); _view(w, pc, p, c, dt)
        if S['t'] > S['tell']: S['tell'] = S['t'] + .12; say(w, '%d mph%s' % (round(abs(c['v']) * MPH), '  R' if c['v'] < -.2 else ''), .5, 'drivemph', (1.0, 1.0, 1.0, 1.0))
        S['fail'] = 0; return True
    except Exception as e:
        S['fail'] += 1; unreal.log_warning('drive_r1: %r' % e)
        if S['fail'] < 3: return S['car'] is not None
        import traceback; unreal.log_warning('drive_r1 gives up: ' + traceback.format_exc()[-900:]); S['car'] = None
        try: p.set_actor_enable_collision(True)
        except Exception: pass
        return False
def _near_box(c, o): return _hit(o[0] - c['x'], o[1] - c['y'], math.cos(c['yaw'] * D2R), math.sin(c['yaw'] * D2R), c['K']['box']['length'] / 2 + 2, c['K']['box']['width'] / 2 + 2, o)
