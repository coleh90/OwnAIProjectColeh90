"""A small stand-in for Unreal, only what rail_signals_r1.py uses.  Not Unreal."""
PAINTS = {}          # path -> object; a path listed in MISSING does not load
MISSING = set()
ACTORS = []
WARNINGS = []


class Paint:
    def __init__(s, path): s.colour = {'red': 'R', 'yellow': 'Y', 'green': 'G'}[path.rsplit('_', 1)[1]]


def load_asset(path):
    return None if path in MISSING else PAINTS.setdefault(path, Paint(path))


class StaticMeshComponent:
    def __init__(s): s.shown = 'R'; s.dead = False          # as built: the lens wears the red paint
    def set_material(s, slot, paint):
        if s.dead: raise RuntimeError('the object is gone')
        s.shown = paint.colour


class Actor:
    def __init__(s, name, part=True):
        s.name = name; s.comp = StaticMeshComponent() if part else None
    def get_editor_property(s, n): return ['T5_rail_signal', s.name]
    def get_component_by_class(s, c): return s.comp


class World:
    def get_path_name(s): return '/Game/Map.UEDPIE_0_Map'


class GameplayStatics:
    @staticmethod
    def get_all_actors_with_tag(w, tag): return list(ACTORS)


def log_warning(s): WARNINGS.append(s)
