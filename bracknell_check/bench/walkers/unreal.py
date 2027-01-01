"""A small stand-in for Unreal, only what walkers_r1.py uses (job 47; not Unreal).   It stands on ../traffic/unreal.py and adds skeletal meshes with movements, rays against a made-up world, and as much of the editor as prepare() and look_over() need.
Names and the order of arguments as on Epic's Python pages for 5.8 as far as I know them, and as the scripts of this project use them that have run on the PC (line_trace_single, to_tuple()[5] and [7] and [10], spawn_actor_from_object, FbxImportUI).  Arguments are checked for their types."""
import importlib.util, math, os, types
_p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'traffic', 'unreal.py'); _q = importlib.util.spec_from_file_location('unreal_traffic', _p); _m = importlib.util.module_from_spec(_q); _q.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')}); CALLS, ACTORS, LOG = _m.CALLS, _m.ACTORS, _m.LOG
NOW = [0.0]; PLAYING = [True]; ASSETS = {}; TOLD = []
def log_warning(s): LOG.append(str(s)); TOLD.append(str(s))
# ------------------------------------------------ the made-up world
class Wall:
    """a box that stands on the ground: x0, y0, x1, y1, z0, z1; mesh: what it is called"""
    def __init__(s, x0, y0, x1, y1, z0, z1, mesh='SM_House'): s.b = (x0, y0, x1, y1, z0, z1); s.mesh = mesh
    def get_editor_property(s, n): assert n == 'static_mesh'; return _m._Named(s.mesh)
    def get_class(s): return _m._Named('StaticMeshComponent')
class Scene:
    def __init__(s): s.walls = {}; s.ground = lambda x, y: 7600.0; s.cell = 2000.0; s.all = []
    def add(s, w):
        x0, y0, x1, y1, _, _ = w.b; s.all.append(w)
        for i in range(int(x0 // s.cell), int(x1 // s.cell) + 1):
            for j in range(int(y0 // s.cell), int(y1 // s.cell) + 1): s.walls.setdefault((i, j), []).append(w)
    def near(s, a, b):
        x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1])); out = set()
        for i in range(int(x0 // s.cell), int(x1 // s.cell) + 1):
            for j in range(int(y0 // s.cell), int(y1 // s.cell) + 1): out.update(s.walls.get((i, j), ()))
        return out
    def ray(s, a, b):
        """(share of the way, point, normal, what) of the first thing in the way, or None"""
        d = [b[k] - a[k] for k in range(3)]; best = None
        for w in s.near(a, b):
            t0, t1, n = 0.0, 1.0, (0.0, 0.0, 1.0); B = w.b; lo, hi = (B[0], B[1], B[4]), (B[2], B[3], B[5])
            for k in range(3):
                if abs(d[k]) < 1e-9:
                    if not lo[k] <= a[k] <= hi[k]: t0 = 2.0; break
                    continue
                u, v = (lo[k] - a[k]) / d[k], (hi[k] - a[k]) / d[k]
                if u > v: u, v = v, u
                if u > t0: t0 = u; n = tuple((-1.0 if d[k] > 0 else 1.0) if q == k else 0.0 for q in range(3))
                t1 = min(t1, v)
            if t0 <= t1 and 0.0 < t0 <= 1.0 and (best is None or t0 < best[0]): best = (t0, n, w)
        if d[2] < -1e-6 and abs(d[0]) + abs(d[1]) < 1e-6:          # straight down: the ground
            g = s.ground(a[0], a[1]); t = (g - a[2]) / d[2]
            if 0.0 <= t <= 1.0 and (best is None or t < best[0]): best = (t, (0.0, 0.0, 1.0), GROUND)
        return best and (best[0], [a[k] + d[k] * best[0] for k in range(3)], best[1], best[2])
GROUND = Wall(0, 0, 0, 0, 0, 0, 'SM_Ground'); SCENE = Scene(); FLAT = [False]
class Hit:
    def __init__(s, q): s.q = q
    def to_tuple(s): t, p, n, w = s.q; P = Vector(*p); return (True, False, t, 0.0, P, P, Vector(*n), Vector(*n), None, None, w, None, None)
_flat = (.1, [0.0, 0.0, 7600.0], (0.0, 0.0, 1.0), GROUND); _fh = Hit(_flat)
class TraceTypeQuery: TRACE_TYPE_QUERY1 = 1
class DrawDebugTrace: NONE = 0
class SystemLibrary:
    @staticmethod
    def line_trace_single(w, a, b, channel, trace_complex, actors_to_ignore, draw, ignore_self):
        assert isinstance(a, Vector) and isinstance(b, Vector) and channel == 1 and isinstance(trace_complex, bool) and isinstance(actors_to_ignore, list); CALLS['rays'] = CALLS.get('rays', 0) + 1
        if FLAT[0]: return _fh if a.z > b.z + 200.0 else None          # for measuring the time: no reckoning in here
        q = SCENE.ray((a.x, a.y, a.z), (b.x, b.y, b.z)); return Hit(q) if q else None
    @staticmethod
    def sphere_trace_single(w, a, b, radius, channel, trace_complex, actors_to_ignore, draw, ignore_self):
        assert isinstance(a, Vector) and isinstance(b, Vector) and isinstance(radius, float) and channel == 1 and isinstance(actors_to_ignore, list) and a.x == b.x and a.y == b.y; CALLS['rays'] = CALLS.get('rays', 0) + 1; z0, z1 = sorted((a.z, b.z))
        for q in SCENE.near((a.x - radius, a.y - radius, 0), (a.x + radius, a.y + radius, 0)):
            x0, y0, x1, y1, u0, u1 = q.b; dx = max(x0 - a.x, 0.0, a.x - x1); dy = max(y0 - a.y, 0.0, a.y - y1)
            if dx * dx + dy * dy < radius * radius and u0 < z1 + radius and u1 > z0 - radius: return Hit((0.0, [a.x, a.y, a.z], (1.0, 0.0, 0.0), q))
        return None
# ------------------------------------------------ skeletons
class SkeletalMesh:
    def __init__(s, path): s.path = path
    def get_name(s): return s.path.split('/')[-1]
class AnimSequence:
    def __init__(s, path, seconds): s.path = path; s.seconds = seconds
    def get_name(s): return s.path.split('/')[-1]
    def get_play_length(s): return s.seconds
class ComponentMobility: MOVABLE = 2
class CollisionEnabled: NO_COLLISION = 0
class VisibilityBasedAnimTickOption: ALWAYS_TICK_POSE = 1; ONLY_TICK_POSE_WHEN_RENDERED = 3
class SkeletalMeshComponent:
    def __init__(s, mesh): s.mesh = mesh; s.loc = Vector(); s.rot = Rotator(); s.anim = None; s.loop = True; s.at = 0.0; s.since = 0.0; s.rate = 1.0; s.ticks = True; s.prop = {}; s.moves = 0
    def _now(s):
        t = s.at + (NOW[0] - s.since) * s.rate
        if s.anim is None: return 0.0
        return t % s.anim.seconds if s.loop else min(t, s.anim.seconds)
    def play_animation(s, new_anim_to_play, looping): assert isinstance(new_anim_to_play, AnimSequence) and isinstance(looping, bool); _m._c('play'); s.anim = new_anim_to_play; s.loop = looping; s.at = 0.0; s.since = NOW[0]; s.rate = 1.0
    def set_position(s, pos, fire_notifies=True): assert isinstance(pos, float) and -1e-6 <= pos <= s.anim.seconds + 1e-6, pos; s.at = pos; s.since = NOW[0]
    def get_position(s): return s._now()
    def set_play_rate(s, rate): assert isinstance(rate, float) and -1.0 <= rate < 5.0, rate; s.at = s._now(); s.since = NOW[0]; s.rate = rate; _m._c('rate')
    def set_world_location_and_rotation(s, new_location, new_rotation, sweep, teleport): assert isinstance(new_location, Vector) and isinstance(new_rotation, Rotator); s.loc = new_location; s.rot = new_rotation; s.moves += 1; _m._c('move')
    def set_component_tick_enabled(s, b): assert isinstance(b, bool); s.ticks = b
    def set_mobility(s, m): assert m == 2
    def set_collision_enabled(s, m): assert m == 0
    def set_editor_property(s, k, v): s.prop[k] = v
class SkeletalMeshActor(Actor):
    def __init__(s, mesh): super().__init__('SkeletalMeshActor'); s.c = SkeletalMeshComponent(mesh); s.hidden = False; s.tags = []; s.scale = 1.0; s.prop = {}
    def get_editor_property(s, k): return {'skeletal_mesh_component': s.c, 'tags': s.tags}[k]
    def set_editor_property(s, k, v):
        if k == 'tags': s.tags = list(v)
        else: assert k == 'is_spatially_loaded'; s.prop[k] = v
    def set_actor_label(s, l): s._label = l
    def set_folder_path(s, f): pass
    def set_actor_hidden_in_game(s, b): assert isinstance(b, bool); s.hidden = b; _m._c('hide' if b else 'unhide')
    def set_actor_scale3d(s, v): assert isinstance(v, Vector) and .9 < v.x < 1.1; s.scale = v.x
class GameplayStatics(_m.GameplayStatics):
    @staticmethod
    def get_all_actors_of_class_with_tag(w, c, tag): assert isinstance(w, World); return [a for a in ACTORS if isinstance(a, c) and tag in getattr(a, 'tags', ())]
def load_asset(path): return ASSETS.get(path)
# ------------------------------------------------ the editor
class EditorActorSubsystem:
    def get_all_level_actors(s): return list(ACTORS)
    def spawn_actor_from_object(s, o, location, rotation=None): assert isinstance(o, SkeletalMesh) and isinstance(location, Vector); a = SkeletalMeshActor(o); a.c.loc = location; ACTORS.append(a); return a
    def destroy_actor(s, a): ACTORS.remove(a); return True
class UnrealEditorSubsystem:
    def get_game_world(s): return World() if PLAYING[0] else None
    def get_editor_world(s): return World()
def get_editor_subsystem(c): return c()
class _Props:
    def __init__(s): s.p = {}
    def set_editor_property(s, k, v): s.p[k] = v
    def get_editor_property(s, k): return s.p[k]
class FbxImportUI(_Props): pass
class AssetImportTask(_Props): pass
class FBXImportType: FBXIT_SKELETAL_MESH = 1; FBXIT_STATIC_MESH = 0
SECONDS = {}          # figure -> {movement: seconds}: what the pretend importer finds in a file
class _Tools:
    def import_asset_tasks(s, L):
        for t in L:
            f, d, n = t.p['filename'], t.p['destination_path'], t.p['destination_name']; assert os.path.isfile(f), f; ui = t.p['options']; assert ui.p['import_as_skeletal'] and ui.p['import_animations'] and ui.p['mesh_type_to_import'] == 1; ASSETS['%s/%s' % (d, n)] = SkeletalMesh('%s/%s' % (d, n)); ASSETS['%s/%s_Skeleton' % (d, n)] = types.SimpleNamespace(path='')
            for k, v in SECONDS[n.replace('SK_Walker_', '')].items(): q = '%s/%s_Anim_skeleton_%s' % (d, n, k); ASSETS[q] = AnimSequence(q, v)
class AssetToolsHelpers:
    @staticmethod
    def get_asset_tools(): return _Tools()
class _Registry:
    def scan_paths_synchronous(s, paths, force_rescan=False): pass
    def get_assets_by_path(s, d, recursive=False): return [types.SimpleNamespace(package_name=k) for k in ASSETS if k.startswith(d + '/')]
class AssetRegistryHelpers:
    @staticmethod
    def get_asset_registry(): return _Registry()
class EditorAssetLibrary:
    @staticmethod
    def does_asset_exist(p): return p in ASSETS
def register_slate_post_tick_callback(f): TICKS.append(f); return f
def unregister_slate_post_tick_callback(f): TICKS.remove(f)
TICKS = []
