"""Small sound-engine stand-in: calls and a diary of all component changes."""
from collections import Counter

NOW = [0.0]
LOG = []          # every sound ever started
TRACE = [False]          # what a look for a wall finds
WARN = []
CALLS = Counter()
LENGTHS = {}


def count(name): CALLS[name] += 1


class Vector:
    __slots__ = ('x', 'y', 'z')
    def __init__(s, x=0.0, y=0.0, z=0.0): s.x, s.y, s.z = x, y, z


class Rotator:
    def __init__(s, roll=0.0, pitch=0.0, yaw=0.0): s.roll, s.pitch, s.yaw = roll, pitch, yaw


class LinearColor:
    def __init__(s, *a): pass


class Sound:
    def __init__(s, name): s.name = name


class Comp:
    def __init__(s, sound, vol, pitch, loc):
        count('spawn')
        s.name, s.t0, s.t1 = sound.name, NOW[0], None
        s.vol, s.pitch, s.f, s.loc = vol, pitch, 0.0, loc
        s.events = [(NOW[0], vol, pitch, 0.0, loc)]
        LOG.append(s)
    def note(s): s.events.append((NOW[0], s.vol, s.pitch, s.f, s.loc))
    def set_volume_multiplier(s, v): count('volume'); s.vol = v; s.note()
    def set_pitch_multiplier(s, v): count('pitch'); s.pitch = v; s.note()
    def set_world_location(s, loc, sweep, teleport): count('location'); s.loc = loc; s.note()
    def set_low_pass_filter_enabled(s, on):
        count('filter_enabled')
        if not on: s.f = 0.0
    def set_low_pass_filter_frequency(s, f): count('filter_frequency'); s.f = f; s.note()
    def stop(s): count('stop'); s.t1 = NOW[0]
    def fade_out(s, secs, to): count('fade'); s.t1 = NOW[0] + secs
    def destroy_component(s, c): count('destroy')


def load_asset(path): count('load_asset'); return Sound(path.rsplit('/', 1)[-1])


class GameplayStatics:
    @staticmethod
    def spawn_sound2d(w, sound, vol=1.0, pitch=1.0, *a): return Comp(sound, vol, pitch, None)
    @staticmethod
    def spawn_sound_at_location(w, sound, loc, rot, vol, pitch, *a): return Comp(sound, vol, pitch, loc)


class SystemLibrary:
    @staticmethod
    def line_trace_single(*a): count('line_trace'); return TRACE[0] or None
    @staticmethod
    def print_string(*a): pass


class TraceTypeQuery: TRACE_TYPE_QUERY1 = 1
class DrawDebugTrace: NONE = 0
def log_warning(s): WARN.append(s)
