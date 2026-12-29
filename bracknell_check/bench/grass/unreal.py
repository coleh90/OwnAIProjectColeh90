"""Stand-in for Unreal with only the calls grass_r1 uses."""
import types

ACTORS = []
WARN = []
CALLS = {'move': 0, 'hide': 0, 'material': 0}


class Vector:
    def __init__(s, x=0.0, y=0.0, z=0.0): s.x, s.y, s.z = x, y, z


class LinearColor:
    def __init__(s, *a): s.a = a


class Key:
    def set_editor_property(s, n, v): s.name = v


class StaticMeshComponent:
    def set_material(s, i, m): CALLS['material'] += 1
    def set_force_disable_nanite(s, v): pass


class StaticMeshActor:
    def __init__(s, label, world):
        s.label, s.world, s.hidden, s.at = label, world, False, (0.0, 0.0, 0.0)
        s.static_mesh_component = StaticMeshComponent()
    def get_actor_label(s): return s.label
    def get_world(s): return s.world
    def set_actor_hidden_in_game(s, v): s.hidden = v; CALLS['hide'] += 1
    def set_actor_location(s, v, a, b): s.at = (v.x, v.y, v.z); CALLS['move'] += 1


class _Asset:
    def set_force_mip_levels_to_be_resident(s, t): pass
    def set_texture_parameter_value(s, n, v): pass
    def set_vector_parameter_value(s, n, v): pass


_ASSET = _Asset()


def load_asset(path): return _ASSET


class GameplayStatics:
    @staticmethod
    def get_all_actors_of_class(w, c): return ACTORS


class MaterialLibrary:
    @staticmethod
    def create_dynamic_material_instance(w, parent): return _Asset()
    @staticmethod
    def set_vector_parameter_value(*a): pass


class SystemLibrary:
    @staticmethod
    def print_string(*a): pass


Paths = types.SimpleNamespace(project_content_dir=lambda: '/nowhere/', convert_relative_path_to_full=lambda p: p)


def log(s): pass
def log_warning(s): WARN.append(s)
