"""A running game for rehearsing drive_r1.py (added to my copy of the strict stand-in; not Unreal).
Town(cx, cy, half): the piece of Bracknell round a point (metres from E 485000, N 165000): our own ground triangles, the outlines of the homes as walls, and every instance of the placement tables (parked cars, fences, lamps, trees) as the PCG volumes hold them.
Flat(): an endless flat road.   Names, order of arguments and return values follow Epic's Python pages for 5.8 as read on 25 Dec 2026 (InstancedStaticMeshComponent, PlayerController, Controller, Actor, PrimitiveComponent, SystemLibrary, HitResult)."""
import os, sys, csv, json, glob, math, pickle, re, time
import numpy as np, shapely
from shapely.geometry import Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import unreal as U
SET = '/not/here/houses/out/unreal_town12/'; TILES = '/not/here/houses/work/ground_tile_v9t/'; HOMES = '/not/here/houses/work/houses_tile.pkl'; PARTS = os.path.join(HERE, 'unreal_drive', 'drive_parts.json')
CALLS = {}
def count(n): CALLS[n] = CALLS.get(n, 0) + 1
def need(ok, what):
    if not ok: raise TypeError('STAND-IN: ' + what)
U._enum('CollisionEnabled', 'NO_COLLISION QUERY_ONLY PHYSICS_ONLY QUERY_AND_PHYSICS')


class Quat:
    def __init__(s, r): s.x, s.y, s.z, s.w = _quat(r); s._r = r
    def rotator(s): return s._r
def _quat(r):
    a, b, c = [math.radians(v) / 2 for v in (r.pitch, r.yaw, r.roll)]; sp, cp, sy, cy, sr, cr = math.sin(a), math.cos(a), math.sin(b), math.cos(b), math.sin(c), math.cos(c)          # FRotator::Quaternion
    return cr * sp * sy - sr * cp * cy, -cr * sp * cy - sr * cp * sy, cr * cp * sy - sr * sp * cy, cr * cp * cy + sr * sp * sy


class HitResult:
    def __init__(s, time_, point, normal, start, end, initial=False): s._t = (True, initial, time_, 0.0, U.Vector(*point), U.Vector(*point), U.Vector(*normal), U.Vector(*normal), None, None, None, 'None', 'None', 0, 0, 0, start, end)
    def to_tuple(s): return s._t


class Ism(U.InstancedStaticMeshComponent):
    def __init__(s, mesh, rows, name): super().__init__(len(rows), mesh); object.__setattr__(s, '_T', [list(r) for r in rows]); object.__setattr__(s, '_name', name); object.__setattr__(s, '_xyz', np.array([r[:3] for r in rows], float).reshape(-1, 3)); object.__setattr__(s, '_R', 0.5 * float(np.linalg.norm(np.subtract(mesh._box[1], mesh._box[0]))))
    def get_instance_transform(s, instance_index, world_space=False):
        count('get_instance_transform'); need(isinstance(instance_index, int) and isinstance(world_space, bool), 'get_instance_transform(int, bool)')
        if not 0 <= instance_index < len(s._T): return None
        x, y, z, yaw, sx, sy, sz, pi, ro = s._T[instance_index]; t = U.Transform(U.Vector(x, y, z), Quat(U.Rotator(roll=ro, pitch=pi, yaw=yaw)), U.Vector(sx, sy, sz)); return t
    def get_instances_overlapping_sphere(s, center, radius, sphere_in_world_space=True):
        count('get_instances_overlapping_sphere'); need(isinstance(center, U.Vector) and isinstance(radius, float), 'get_instances_overlapping_sphere(Vector, float, bool)'); d = np.linalg.norm(s._xyz - (center.x, center.y, center.z), axis=1); return [int(i) for i in np.flatnonzero(d < radius + s._R)]
    def update_instance_transform(s, instance_index, new_instance_transform, world_space=False, mark_render_state_dirty=False, teleport=False):
        count('update_instance_transform'); t = new_instance_transform; need(isinstance(t, U.Transform) and isinstance(t.rotation, U.Rotator), 'update_instance_transform wants a Transform')
        if not 0 <= instance_index < len(s._T): return False
        p, r, k = t.translation, t.rotation, t.scale3d; s._T[instance_index] = [p.x, p.y, p.z, r.yaw, k.x, k.y, k.z, r.pitch, r.roll]; s._xyz[instance_index] = (p.x, p.y, p.z); return True


class FloatingPawnMovement(U._Comp): P = dict(max_speed=1200.0, acceleration=4000.0, deceleration=8000.0, velocity=None)
class SphereComponent(U._Comp):
    def set_sphere_radius(s, r, update=True): float(r)
class Pawn(U.Actor):
    C = (FloatingPawnMovement, SphereComponent)
class PlayerController(U.Actor):
    def __init__(s): super().__init__(); object.__setattr__(s, '_down', set()); object.__setattr__(s, '_cr', U.Rotator()); object.__setattr__(s, '_pawn', None)
    def is_input_key_down(s, key):
        count('is_input_key_down'); need(isinstance(key, U.Key), 'is_input_key_down wants a Key'); need(key._p['key_name'] in KEYS, 'no key called %r' % key._p['key_name']); return key._p['key_name'] in s._down
    def get_controlled_pawn(s): return s._pawn
    def get_control_rotation(s): count('get_control_rotation'); r = s._cr; return U.Rotator(roll=r.roll % 360, pitch=r.pitch % 360, yaw=r.yaw % 360)
    def set_control_rotation(s, new_rotation): count('set_control_rotation'); need(isinstance(new_rotation, U.Rotator), 'set_control_rotation wants a Rotator'); object.__setattr__(s, '_cr', new_rotation)
    def get_world(s): return GAME['w']
KEYS = 'W A S D F V H Up Down Left Right SpaceBar LeftShift LeftControl One Two Three Four Five Six Seven Eight Nine Zero Escape E Q R C'.split()
class Key(U._Obj): P = dict(key_name='None')
U.Key = Key; U.FloatingPawnMovement = FloatingPawnMovement; U.SphereComponent = SphereComponent; U.Pawn = Pawn; U.PlayerController = PlayerController; U.HitResult = HitResult; U.Quat = Quat
GAME = dict(w=None, pc=None, t=0.0, actors=[], town=None, screen={}, said=[])


def _loc_rot(s, new_location, new_rotation, sweep, teleport): count('set_actor_location_and_rotation'); need(isinstance(new_location, U.Vector) and isinstance(new_rotation, U.Rotator) and isinstance(sweep, bool) and isinstance(teleport, bool), 'set_actor_location_and_rotation'); object.__setattr__(s, '_loc', new_location); object.__setattr__(s, '_rot', new_rotation)
def _loc(s, new_location, sweep, teleport): count('set_actor_location'); need(isinstance(new_location, U.Vector) and isinstance(sweep, bool) and isinstance(teleport, bool), 'set_actor_location'); object.__setattr__(s, '_loc', new_location)
def _coll(s, new_actor_enable_collision): need(isinstance(new_actor_enable_collision, bool), 'set_actor_enable_collision wants a bool'); object.__setattr__(s, '_solid', new_actor_enable_collision)
U.Actor.set_actor_location_and_rotation = _loc_rot; U.Actor.set_actor_location = _loc; U.Actor.set_actor_enable_collision = _coll
U.Actor.get_path_name = lambda s: getattr(s, '_pn', None) or s._label or s._name
_ce = lambda s, new_type: need(isinstance(new_type, U._EnumV) and new_type._cls == 'CollisionEnabled', 'set_collision_enabled'); U.StaticMeshComponent.set_collision_enabled = _ce
def _setmat(s, element_index, material): need(isinstance(element_index, int) and isinstance(material, U.MaterialInterface), 'set_material(int, MaterialInterface)'); object.__setattr__(s, '_mat', material); count('set_material')
U.StaticMeshComponent.set_material = _setmat


class GameplayStatics:
    @staticmethod
    def get_all_actors_of_class(world_context_object, actor_class): count('get_all_actors_of_class'); need(isinstance(world_context_object, U.World), 'get_all_actors_of_class wants a world'); return [a for a in GAME['actors'] if isinstance(a, actor_class)]
    @staticmethod
    def get_player_controller(world_context_object, player_index): return GAME['pc']
    @staticmethod
    def get_time_seconds(world_context_object): count('get_time_seconds'); return GAME['t']
U.GameplayStatics = GameplayStatics


def _line(world_context_object, start, end, trace_channel, trace_complex, actors_to_ignore, draw_debug_type, ignore_self=True, trace_color=None, trace_hit_color=None, draw_time=5.0):
    count('line_trace_single'); need(isinstance(world_context_object, U.World) and isinstance(start, U.Vector) and isinstance(end, U.Vector) and isinstance(trace_complex, bool) and isinstance(actors_to_ignore, list), 'line_trace_single'); need(abs(start.x - end.x) + abs(start.y - end.y) < 1e-6, 'the stand-in only knows lines straight down')
    z = GAME['town'].height(start.x, start.y, start.z, end.z); return None if z is None else HitResult((start.z - z) / max(start.z - end.z, 1e-6), (start.x, start.y, z), (0, 0, 1), start, end)
def _box(world_context_object, start, end, half_size, orientation, trace_channel, trace_complex, actors_to_ignore, draw_debug_type, ignore_self=True, trace_color=None, trace_hit_color=None, draw_time=5.0):
    count('box_trace_single'); need(isinstance(world_context_object, U.World) and isinstance(start, U.Vector) and isinstance(end, U.Vector) and isinstance(half_size, U.Vector) and isinstance(orientation, U.Rotator) and isinstance(trace_complex, bool) and isinstance(actors_to_ignore, list), 'box_trace_single'); return GAME['town'].box(start, end, half_size, orientation)
def _print(world_context_object, string='Hello', print_to_screen=True, print_to_log=True, text_color=None, duration=2.0, key='None'):
    need(isinstance(string, str) and isinstance(duration, float) and isinstance(key, str), 'print_string'); GAME['screen'][key] = (string, GAME['t'] + duration)
    if key != 'drivemph': GAME['said'].append((round(GAME['t'], 2), string))
U.SystemLibrary.line_trace_single = staticmethod(_line); U.SystemLibrary.box_trace_single = staticmethod(_box); U.SystemLibrary.print_string = staticmethod(_print)


def load_object(outer, name):
    if name.split('.')[0] in U.ASSETS: return U.ASSETS[name.split('.')[0]]['obj']
    n = name.split('.')[-1]
    if n not in DRIVE: return None
    m = U.StaticMesh(); object.__setattr__(m, '_name', n); b = DRIVE[n]['box_cm']; object.__setattr__(m, '_box', (tuple(b[:3]), tuple(b[3:]))); object.__setattr__(m, '_path', name); U.ASSETS[name.split('.')[0]] = dict(obj=m, dirty=False, saved=True); return m
U.load_object = load_object; DRIVE = json.load(open(PARTS))['parts']


# ------------------------------------------------------------------ the town
def _paint(name): m = U.MaterialInstanceConstant(); object.__setattr__(m, '_name', name); return m
class Flat:
    """endless flat road at height 0"""
    def height(s, x, y, top, low): return 0.0 if low <= 0.0 <= top else None
    def box(s, a, b, h, r): return None
class Town:
    CELL = 200.0
    def __init__(s, cx, cy, half=300.0, only_homes_and_ground=False):
        """cx, cy in metres from E 485000, N 165000"""
        t0 = time.time(); s.half = half; s.x0, s.y0 = (cx - half - 3000) * 100, (3000 - cy - half) * 100; T = []
        for f in glob.glob(TILES + 'g_*.pkl'):
            tx, ty = [int(v) for v in re.match(r'g_(\d+)_(\d+)', os.path.basename(f)).groups()]
            if tx > cx + half or tx + 1000 < cx - half or ty > cy + half or ty + 1000 < cy - half: continue
            L = pickle.load(open(f, 'rb'))['layers']
            for k in sorted(L):
                if not k.startswith('g_') or not len(L[k][1]): continue
                P = np.asarray(L[k][0], float)[np.asarray(L[k][1])]; c = P.mean(1); m = (abs(c[:, 0] - cx) < half) & (abs(c[:, 1] - cy) < half)
                if m.any(): T.append(P[m])
            del L
        T = np.vstack(T); T = np.stack([(T[..., 0] - 3000) * 100, (3000 - T[..., 1]) * 100, T[..., 2] * 100], -1); s.T = T; lo = np.floor((T[..., :2].min(1) - (s.x0, s.y0)) / s.CELL).astype(int); hi = np.floor((T[..., :2].max(1) - (s.x0, s.y0)) / s.CELL).astype(int); s.N = int(half * 200 / s.CELL) + 8; lo = np.clip(lo, 0, s.N - 1); hi = np.clip(hi, 0, s.N - 1); nv = hi[:, 1] - lo[:, 1] + 1; n = (hi[:, 0] - lo[:, 0] + 1) * nv; k = np.repeat(np.arange(len(T)), n); o = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); cell = (lo[k, 0] + o // nv[k]) * s.N + lo[k, 1] + o % nv[k]; q = np.argsort(cell, kind='stable'); s.ids = k[q].astype(np.int32); s.at = np.r_[0, np.cumsum(np.bincount(cell, minlength=s.N * s.N))]; del k, o, cell, q; s.T = T.astype(np.float32)
        H = pickle.load(open(HOMES, 'rb'))['houses']; s.homes = []
        for h in H:
            g = h['g']; a, b, c, d = g.bounds
            if a < cx + half and c > cx - half and b < cy + half and d > cy - half: s.homes.append(shapely.transform(g, lambda q: np.c_[(q[:, 0] - 3000) * 100, (3000 - q[:, 1]) * 100]))
        s.tree = shapely.STRtree(s.homes); s.vol = [] if only_homes_and_ground else s.volumes(cx, cy, half); print('town: %d ground triangles, %d homes, %d volumes with %d instances, %.1f s' % (len(T), len(s.homes), len(s.vol), sum(c._n for v in s.vol for c in v._comps if isinstance(c, Ism)), time.time() - t0))

    def height(s, x, y, top, low):
        u, v = int((x - s.x0) // s.CELL), int((y - s.y0) // s.CELL)
        if not (0 <= u < s.N and 0 <= v < s.N): return None
        k = u * s.N + v; i = s.ids[s.at[k]:s.at[k + 1]]
        if not len(i): return None
        P = s.T[i].astype(float); A, B, C = P[:, 0], P[:, 1], P[:, 2]; d = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1]); d = np.where(abs(d) < 1e-9, np.nan, d); u = ((B[:, 1] - C[:, 1]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (y - C[:, 1])) / d; v = ((C[:, 1] - A[:, 1]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (y - C[:, 1])) / d
        with np.errstate(invalid='ignore'): k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        z = (u * A[:, 2] + v * B[:, 2] + (1 - u - v) * C[:, 2])[k]; z = z[(z <= top) & (z >= low)]; return float(z.max()) if len(z) else None

    def rect(s, x, y, h, yaw): a = math.radians(yaw); c, q = math.cos(a), math.sin(a); return Polygon([(x + c * u - q * v, y + q * u + c * v) for u, v in ((h.x, h.y), (-h.x, h.y), (-h.x, -h.y), (h.x, -h.y))])
    def box(s, a, b, h, r):
        far = math.hypot(b.x - a.x, b.y - a.y); hit = lambda f: len(s.tree.query(s.rect(a.x + (b.x - a.x) * f, a.y + (b.y - a.y) * f, h, r.yaw), 'intersects')) > 0
        if hit(0.0): return HitResult(0.0, (a.x, a.y, a.z), (1, 0, 0), a, b, True)
        n = max(1, int(far / 30)); f0 = next((k / n for k in range(1, n + 1) if hit(k / n)), None)
        if f0 is not None:
            lo, hi = f0 - 1 / n, f0
            for _ in range(8): m = (lo + hi) / 2; lo, hi = (lo, m) if hit(m) else (m, hi)
            return HitResult(lo, (b.x, b.y, b.z), (1, 0, 0), a, b)
        if h.x > 60:          # the car's box: does the ground reach up into it (steep bank, sharp crest)
            ca, sa = math.cos(math.radians(r.yaw)), math.sin(math.radians(r.yaw)); tp, tr = math.tan(math.radians(r.pitch)), math.tan(math.radians(r.roll))
            for u, v in ((h.x, 0), (h.x, h.y), (h.x, -h.y), (-h.x, 0), (0, 0)):
                x, y, z = b.x + ca * u - sa * v, b.y + sa * u + ca * v, b.z - h.z + u * tp - v * tr; g = s.height(x, y, z + 120.0, z - 1.0)
                if g is not None and g > z: g2 = s.height(x + ca * 20, y + sa * 20, g + 60, g - 60); sl = (g2 - g) / 20 if g2 is not None else 0; k = 1 / math.sqrt(1 + sl * sl); return HitResult(.5, (x, y, g), (-sl * k * ca, -sl * k * sa, k), a, b)
        return None

    def volumes(s, cx, cy, half):
        B = json.load(open(os.path.join(HERE, 'bounds.json'))) if os.path.exists(os.path.join(HERE, 'bounds.json')) else {}; R = {}; s.missing = set(); X0, X1, Y0, Y1 = (cx - half - 3000) * 100, (cx + half - 3000) * 100, (3000 - cy - half) * 100, (3000 - cy + half) * 100
        for f in sorted(glob.glob(SET + 'placements/*.csv')):
            n = os.path.basename(f)
            if n.startswith(('lights', 'cars_', 'plots_lawn')): continue
            m = re.search(r'_E(\d+)_N(\d+)', n)
            if m and n.startswith('kit') and not (abs(int(m.group(1)) - 485000 - cx) < half + 600 and abs(int(m.group(2)) - 165000 - cy) < half + 600): continue
            if m and n.startswith('plots') and not (abs(int(m.group(1)) + 500 - 485000 - cx) < half + 1100 and abs(int(m.group(2)) + 500 - 165000 - cy) < half + 1100): continue
            with open(f, newline='') as h:
                H = h.readline().strip().split(','); ip, ix, iy = H.index('part'), H.index('x_ue_cm'), H.index('y_ue_cm'); c = [H.index(q) for q in ('z_ue_cm', 'yaw_deg', 'scale_x', 'scale_y', 'scale_z')]; pi, ro = (H.index('pitch_deg') if 'pitch_deg' in H else -1), (H.index('roll_deg') if 'roll_deg' in H else -1)
                for l in h:
                    q = l.rstrip('\n').split(','); x, y = float(q[ix]), float(q[iy])
                    if X0 < x < X1 and Y0 < y < Y1: k = 'T4 trees' if q[ip].startswith('SM_Tree_') else 'T4 kit E%d N%d' % (488000 + 250 * int(x // 25000), 168000 - 250 * int(y // 25000) - 250); R.setdefault(k, {}).setdefault(q[ip], []).append((x, y, float(q[c[0]]), float(q[c[1]]), float(q[c[2]]), float(q[c[3]]), float(q[c[4]]), float(q[pi] or 0) if pi >= 0 else 0.0, float(q[ro] or 0) if ro >= 0 else 0.0))
        out = []; M = {}
        for k, P in sorted(R.items()):
            v = U.PCGVolume(); v.set_actor_label(k); a = np.array([r[:2] for L in P.values() for r in L]); lo, hi = a.min(0), a.max(0); object.__setattr__(v, '_loc', U.Vector((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, 8000.0)); object.__setattr__(v, '_ext', U.Vector((hi[0] - lo[0]) / 2 + 100, (hi[1] - lo[1]) / 2 + 100, 6000.0)); object.__setattr__(v, 'get_actor_bounds', (lambda vv: lambda only, inc=False: (vv._loc, vv._ext))(v))
            for part, L in sorted(P.items()):
                b = B.get(part) or B.get(part.split('__')[0]) or (B.get('SM_Tree_') if part.startswith('SM_Tree_') else None)
                if b is None: s.missing.add(part); b = [-50, -50, 0, 50, 50, 100]
                if part not in M:
                    m = M[part] = U.StaticMesh(); object.__setattr__(m, '_name', part); object.__setattr__(m, '_box', (tuple(map(float, b[:3])), tuple(map(float, b[3:])))); sl = U.StaticMaterial(); sl._p.update(material_slot_name='cr_paint' if part.startswith('SM_Car_') and '_glass' not in part else 'other', material_interface=_paint('MI_House_cr_paint_' + part.split('__')[-1])); m._p['static_materials'] = [sl]
                v._comps.append(Ism(M[part], L, 'ISM_%s_%d' % (k.replace(' ', '_'), len(v._comps))))
            out.append(v)
        return out


def play(town, x, y, z, yaw=0.0):
    """starts the game: the actors of the map, a player at a place (cm)"""
    w = U.World(); object.__setattr__(w, '_name', 'UEDPIE_0_Bracknell_v4_0'); object.__setattr__(w, '_path', '/Temp/UEDPIE_0_Bracknell_v4_0'); object.__setattr__(w, '_game', True); L = []
    for a in U.ACTORS:          # Play works on a copy
        b = type(a)(); [object.__setattr__(b, k, getattr(a, k)) for k in ('_loc', '_rot', '_sc', '_label')]; object.__setattr__(b, '_hidden', getattr(a, '_hidden', False)); L.append(b)
        if isinstance(a, U.SpotLight): b._comps[0]._p.update(a._comps[0]._p); object.__setattr__(b._comps[0], '_vis', a._comps[0].is_visible())
    p = Pawn(); object.__setattr__(p, '_name', 'DefaultPawn_0'); object.__setattr__(p, '_loc', U.Vector(x, y, z)); pc = PlayerController(); object.__setattr__(pc, '_pawn', p); object.__setattr__(pc, '_cr', U.Rotator(yaw=yaw)); GAME.update(w=w, pc=pc, t=0.0, town=town, actors=L + list(getattr(town, 'vol', [])) + [p, pc], screen={}, said=[]); return w, pc, p


if __name__ == '__main__':          # sizes of the kit parts, read once from their FBX files:  python -I world.py bounds
    import bpy; D = {}; C = set()
    for f in glob.glob(SET + 'placements/*.csv'):
        if 'lights' in f or '/cars_' in f: continue
        with open(f) as h:
            next(h)
            for l in h: C.add(l.split(',', 1)[0])
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'scripts')); import drive_r1 as DR; files = {}
    for f in sorted(glob.glob('/not/here/houses/out/*/fbx/kit/*.fbx') + glob.glob('/not/here/trees_v2/**/SM_Tree_*.fbx', recursive=True), key=os.path.getmtime): files[os.path.basename(f)[:-4]] = f
    want = sorted(c for c in C if (DR.rule(c) or c.startswith('SM_Car_')) and not c.startswith('SM_Tree_')); done = 0; D['SM_Tree_'] = [-300.0, -300.0, 0.0, 300.0, 300.0, 1200.0]
    for c in want:
        f = files.get(c) or files.get(c.split('__')[0])
        k = c if c in files else c.split('__')[0]
        if not f or k in D or os.path.getsize(f) > 25e6: continue
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); lo, hi = np.full(3, 1e9), np.full(3, -1e9)
        for o in bpy.data.objects:
            if o.type == 'MESH': v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; lo, hi = np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0))
        D[k] = [round(float(q) * 100, 1) for q in (lo[0], -hi[1], lo[2], hi[0], -lo[1], hi[2])]; done += 1
    json.dump(D, open(os.path.join(HERE, 'bounds.json'), 'w'), indent=0); print(done, 'sizes; without a file:', [c for c in want if c not in D and c.split('__')[0] not in D][:20])
