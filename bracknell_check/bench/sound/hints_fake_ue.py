"""A strict pretend `unreal` for sound_r2 (helper sound2): only names that are in next/stage_test/known.json (they have run on the owner's PC) or that stand on Epic's 5.8 pages (CONFIRMED below, read 27 December 2026); every other name raises, as the real one does.
It keeps a diary of what is played (LOG) and counts the calls into the engine (CALLS)."""
import json, math, types, collections
KNOWN = json.load(open('/not/here/next/stage_test/known.json'))
CONFIRMED = {          # name: page class/<X>?application_version=5.8
 'GameplayStatics': ('spawn_sound_at_location', 'spawn_sound2d'), 'AudioComponent': ('stop', 'play', 'set_volume_multiplier', 'set_pitch_multiplier', 'set_low_pass_filter_enabled', 'set_low_pass_filter_frequency', 'set_world_location', 'destroy_component', 'is_playing'),
 'SoundAttenuation': ('attenuation',), 'SoundAttenuationSettings': ('attenuate', 'spatialize', 'enable_reverb_send'), 'SoundAttenuationFactory': (), 'SoundAssetCompressionType': ('PCM',), 'SoundWave': ('looping', 'sound_asset_compression_type'), 'Pawn': ('get_control_rotation',)}
CALLS = collections.Counter(); LOG = []; NOW = [0.0]; EAR = [0.0, 0.0, 0.0]; TRACE = [lambda a, b: False]; WARN = []; ASSETS = {}; PRINTS = []
class Vector:
    __slots__ = ('x', 'y', 'z')
    def __init__(s, x=0.0, y=0.0, z=0.0): s.x, s.y, s.z = float(x), float(y), float(z)
class Rotator:
    def __init__(s, roll=0.0, pitch=0.0, yaw=0.0): s.roll, s.pitch, s.yaw = float(roll), float(pitch), float(yaw)
class LinearColor:
    def __init__(s, *a): s.a = a
def _num(v, what):
    if isinstance(v, bool) or not isinstance(v, (int, float)): raise TypeError('%s: Cannot nativize %r as float' % (what, type(v).__name__))
    if not math.isfinite(v): raise ValueError('%s: %r' % (what, v))
    return float(v)
class Comp:
    """an AudioComponent: remembers volume, pitch, direction against time"""
    n = 0
    def __init__(s, sound, vol, pitch, start, loc, auto):
        Comp.n += 1; s.id = Comp.n; s.sound = sound; s.auto = auto; s.loc = loc; s.dead = False; s.f = 0.0; s.d = [(NOW[0], vol, pitch, s._az(), 0.0)]; s.t0 = NOW[0]; s.t1 = None; LOG.append(s)
    def _az(s): return None if s.loc is None else (math.degrees(math.atan2(s.loc.y - EAR[1], s.loc.x - EAR[0])) - EAR[2] + 180.0) % 360.0 - 180.0          # degrees to the right of where he looks
    def _note(s, vol=None, pitch=None): t, v, p, l, f = s.d[-1]; q = (NOW[0], v if vol is None else vol, p if pitch is None else pitch, s._az(), s.f); s.d[-1:] = [q] if t == NOW[0] else [s.d[-1], q]
    def _ok(s, n):
        CALLS[n] += 1
        if s.dead: raise RuntimeError('%s: Object is gone (destroyed)' % n)
    def set_volume_multiplier(s, v): s._ok('set_volume_multiplier'); v = _num(v, 'volume'); assert 0 < v <= 1.0001, v; s._note(vol=v)
    def set_pitch_multiplier(s, v): s._ok('set_pitch_multiplier'); v = _num(v, 'pitch'); assert .399 <= v <= 2.001, v; s._note(pitch=v)
    def set_world_location(s, l, sweep, teleport): s._ok('set_world_location'); assert isinstance(l, Vector) and isinstance(sweep, bool) and isinstance(teleport, bool); s.loc = l; s._note()
    def set_low_pass_filter_enabled(s, b): s._ok('set_low_pass_filter_enabled'); assert isinstance(b, bool); s.on = b
    def set_low_pass_filter_frequency(s, f): s._ok('set_low_pass_filter_frequency'); s.f = _num(f, 'lpf') if s.on else 0.0; s._note()
    def stop(s): s._ok('stop'); s.t1 = NOW[0]
    def destroy_component(s, o): s._ok('destroy_component'); assert o is s; s.dead = True
class Asset:
    def __init__(s, path, **k): s.path = path; s.p = dict(looping=False, **k)
    def set_editor_property(s, k, v):
        if k not in s.p: raise Exception("Failed to find property '%s'" % k)
        s.p[k] = v
    def get_editor_property(s, k):
        if k not in s.p: raise Exception("Failed to find property '%s'" % k)
        return s.p[k]
def _sound(a):
    if not isinstance(a, Asset): raise TypeError('Cannot nativize %r as SoundBase' % type(a).__name__)
    return a
class GameplayStatics:
    @staticmethod
    def spawn_sound2d(w, sound, volume_multiplier=1.0, pitch_multiplier=1.0, start_time=0.0, concurrency_settings=None, persist_across_level_transition=False, auto_destroy=True): CALLS['spawn_sound2d'] += 1; return Comp(_sound(sound), _num(volume_multiplier, 'v'), _num(pitch_multiplier, 'p'), start_time, None, auto_destroy)
    @staticmethod
    def spawn_sound_at_location(w, sound, location, rotation=None, volume_multiplier=1.0, pitch_multiplier=1.0, start_time=0.0, attenuation_settings=None, concurrency_settings=None, auto_destroy=True): CALLS['spawn_sound_at_location'] += 1; assert isinstance(location, Vector) and isinstance(rotation, Rotator) and isinstance(attenuation_settings, Asset); return Comp(_sound(sound), _num(volume_multiplier, 'v'), _num(pitch_multiplier, 'p'), start_time, location, auto_destroy)
    @staticmethod
    def get_all_actors_of_class(w, c): CALLS['get_all_actors_of_class'] += 1; return [a for a in w.actors if isinstance(a, c)]
class SystemLibrary:
    @staticmethod
    def line_trace_single(w, a, b, ch, cx, ign, dbg, self_): CALLS['line_trace_single'] += 1; return object() if TRACE[0]((a.x, a.y, a.z), (b.x, b.y, b.z)) else None
    @staticmethod
    def print_string(w, s, *a): PRINTS.append(s)
    @staticmethod
    def is_valid(a): return True
class _E:
    def __init__(s, *n): s.__dict__.update({k: k for k in n})
class LevelSequenceActor:
    def __init__(s, label, P): s.l, s.P = label, P
    def get_actor_label(s): return s.l
    def get_sequence_player(s): return s.P
class StaticMeshActor: pass
class SpotLight: pass
class World:
    def __init__(s, name='/Memory/UEDPIE_0_Town'): s.name = name; s.actors = []
    def get_path_name(s): return s.name
class Pawn:
    def __init__(s): s.x, s.y, s.z, s.yaw = 0.0, 0.0, 0.0, 0.0
    def get_actor_location(s): CALLS['get_actor_location'] += 1; return Vector(s.x, s.y, s.z)
    def get_control_rotation(s): CALLS['get_control_rotation'] += 1; return Rotator(0.0, 0.0, s.yaw)
class _Prop:
    def __init__(s, **k): s.p = k
    def get_editor_property(s, k): CALLS['get_editor_property'] += 1; return s.p[k]
class Player:
    """the buses' player: hours[] one after the other"""
    def __init__(s, hours, t): s.h = [int(q) for q in hours]; s.t = t
    def get_current_time(s): CALLS['get_current_time'] += 1; i = s.h.index(int(s.t // 3600)); return _Prop(rate=_Prop(numerator=24000, denominator=1), time=_Prop(frame_number=_Prop(value=int((i * 3600 + s.t % 3600) * 24000))))
MISSING = set()
class _Mod(types.ModuleType):
    def __getattr__(s, k):
        if k.startswith('__'): raise AttributeError(k)
        MISSING.add(k); raise AttributeError("module 'unreal' has no attribute '%s'" % k)
def load_asset(path): CALLS['load_asset'] += 1; return ASSETS.get(path)
# ---- the editor part, for prepare()
class AssetImportTask(Asset):
    def __init__(s): s.path = ''; s.p = dict.fromkeys(('filename', 'destination_path', 'destination_name', 'automated', 'save', 'replace_existing', 'factory'))
class _Tools:
    def import_asset_tasks(s, L):
        import os, wave
        for t in L: f = t.p['filename']; assert os.path.isfile(f), f; w = wave.open(f, 'rb'); assert (w.getnchannels(), w.getsampwidth(), 44100 if w.getframerate() in (16000, 8000) else w.getframerate()) == (1, 2, 44100); p = t.p['destination_path'] + '/' + t.p['destination_name']; ASSETS[p] = Asset(p, sound_asset_compression_type='PROJECT_DEFINED', saved=False, file=f)
    def create_asset(s, name, folder, cls, fac): assert cls is SoundAttenuation and isinstance(fac, SoundAttenuationFactory); p = folder + '/' + name; q = Asset(p, attenuation=Asset('', attenuate=True, spatialize=True, enable_reverb_send=True)); ASSETS[p] = q; return q
class SoundFactory: pass
class SoundAttenuation: pass
class SoundAttenuationFactory: pass
class UnrealEditorSubsystem: pass
class _Sub:
    game = None
    def get_game_world(s): return s.game
class AssetToolsHelpers:
    @staticmethod
    def get_asset_tools(): return _Tools()
class EditorAssetLibrary:
    @staticmethod
    def does_asset_exist(p): return p in ASSETS
    @staticmethod
    def save_loaded_asset(a, only_if_is_dirty=True): a.p['saved'] = True; return True
def module():
    m = _Mod('unreal'); g = globals()
    for k in ('Vector', 'Rotator', 'LinearColor', 'GameplayStatics', 'SystemLibrary', 'LevelSequenceActor', 'StaticMeshActor', 'SpotLight', 'load_asset', 'AssetImportTask', 'SoundFactory', 'SoundAttenuation', 'SoundAttenuationFactory', 'UnrealEditorSubsystem', 'AssetToolsHelpers', 'EditorAssetLibrary'): setattr(m, k, g[k])
    m.TraceTypeQuery = _E('TRACE_TYPE_QUERY1'); m.DrawDebugTrace = _E('NONE'); m.AttachmentRule = _E('KEEP_WORLD', 'KEEP_RELATIVE', 'SNAP_TO_TARGET'); m.DetachmentRule = _E('KEEP_WORLD'); m.SoundAssetCompressionType = _E('PCM'); m.log_warning = lambda s: WARN.append((round(NOW[0], 2), s)); m.log = lambda s: None; m.get_editor_subsystem = lambda c: _Sub(); return m
