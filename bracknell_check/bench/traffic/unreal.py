"""A small stand-in for the running game, only what traffic_r1's tick uses (traffic helper, 25 Dec 2026; not Unreal).
Names and argument order as on Epic's Python pages for 5.8 as far as I know them (InstancedStaticMeshComponent.batch_update_instances_transforms(start_instance_index, new_instances_transforms, world_space, mark_render_state_dirty, teleport),
update_instance_transform(instance_index, new_instance_transform, world_space, mark_render_state_dirty, teleport), get_instance_count; Actor.get_actor_label, get_components_by_class, set_actor_location_and_rotation(new_location, new_rotation, sweep, teleport)).
Arguments are checked for their types; every call is counted in CALLS."""
CALLS = {}; ACTORS = []; LOG = []
def _c(n): CALLS[n] = CALLS.get(n, 0) + 1
class Vector:
    __slots__ = ('x', 'y', 'z')
    def __init__(s, x=0.0, y=0.0, z=0.0):
        if x != x or y != y or z != z: raise ValueError('NaN in Vector')
        s.x = x; s.y = y; s.z = z
class Rotator:
    __slots__ = ('roll', 'pitch', 'yaw')
    def __init__(s, roll=0.0, pitch=0.0, yaw=0.0):
        if roll != roll or pitch != pitch or yaw != yaw: raise ValueError('NaN in Rotator')
        s.roll = roll; s.pitch = pitch; s.yaw = yaw
class Transform:
    __slots__ = ('translation', 'rotation', 'scale3d')
    def __init__(s, location=None, rotation=None, scale=None): s.translation = location; s.rotation = rotation; s.scale3d = scale
class LinearColor:
    def __init__(s, r=0.0, g=0.0, b=0.0, a=1.0): s.r, s.g, s.b, s.a = r, g, b, a
class _Named:
    def __init__(s, name): s._n = name
    def get_name(s): return s._n
class InstancedStaticMeshComponent:
    def __init__(s, name, mesh, paint, count): s._name = name; s._mesh = _Named(mesh); s._paint = _Named(paint) if paint else None; s.inst = [None] * count; s.sent = 0
    def get_name(s): return s._name
    def get_instance_count(s): return len(s.inst)
    def get_editor_property(s, n):
        if n != 'static_mesh': raise Exception('Failed to find property ' + n)
        return s._mesh
    def get_material(s, i): return s._paint
    def batch_update_instances_transforms(s, start_instance_index, new_instances_transforms, world_space=False, mark_render_state_dirty=False, teleport=False):
        _c('batch'); n = len(new_instances_transforms)
        if not isinstance(start_instance_index, int) or start_instance_index < 0 or start_instance_index + n > len(s.inst): raise IndexError('batch_update_instances_transforms: %d + %d of %d' % (start_instance_index, n, len(s.inst)))
        if CHECK:
            for t in new_instances_transforms:
                if not isinstance(t, Transform) or not isinstance(t.translation, Vector) or not isinstance(t.rotation, Rotator): raise TypeError('wants Transforms')
        s.inst[start_instance_index:start_instance_index + n] = new_instances_transforms; s.sent += n; CALLS['transforms'] = CALLS.get('transforms', 0) + n; return True
    def update_instance_transform(s, instance_index, new_instance_transform, world_space=False, mark_render_state_dirty=False, teleport=False):
        _c('update_one')
        if not 0 <= instance_index < len(s.inst) or not isinstance(new_instance_transform, Transform): raise IndexError('update_instance_transform')
        s.inst[instance_index] = new_instance_transform; return True
class SpotLightComponent:
    def __init__(s): s.vis = True; s.val = 0.0
    def set_visibility(s, v, propagate_to_children=False): assert isinstance(v, bool); s.vis = v; _c('light_vis')
    def set_intensity(s, v): assert isinstance(v, float) and v >= 0; s.val = v; _c('light_val')
class Actor:
    def __init__(s, label=''): s._label = label; s._comps = []; s.loc = Vector(); s.rot = Rotator()
    def get_actor_label(s): return s._label
    def get_components_by_class(s, c): return [q for q in s._comps if isinstance(q, c)]
    def get_actor_location(s): return s.loc
    def get_control_rotation(s): return s.rot
    def get_actor_rotation(s): return s.rot
    def set_actor_location_and_rotation(s, new_location, new_rotation, sweep, teleport):
        assert isinstance(new_location, Vector) and isinstance(new_rotation, Rotator) and isinstance(sweep, bool) and isinstance(teleport, bool); s.loc = new_location; s.rot = new_rotation; _c('move_actor'); return True
class SpotLight(Actor):
    def __init__(s, label=''): super().__init__(label); s.light_component = SpotLightComponent()
class World:
    def get_path_name(s): return '/Game/Maps/UEDPIE_0_Bracknell.Bracknell'
class GameplayStatics:
    @staticmethod
    def get_all_actors_of_class(w, c): assert isinstance(w, World); _c('all_actors'); return [a for a in ACTORS if isinstance(a, c)]
def log_warning(s): LOG.append(str(s)); print('[warning] ' + str(s))
def log(s): LOG.append(str(s))
CHECK = True
