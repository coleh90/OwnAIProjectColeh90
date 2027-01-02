"""Starts the game's real walk_r7.py from the two folders on the PC, with a stand-in for Unreal, and plays for some seconds: does anything fail, does the picture stay black?     (job 37)

    python start_game.py <folder with the game's scripts> <folder with the traffic> [seconds 20] [--keys] [--again]

For testing only; it needs no Unreal and changes nothing.  It loads the scripts as Unreal does (drive_new first), calls walk_r7's tick 60 times a second, walks, presses keys (--keys: T to the next times of day, Q, Tab, H, C, N) and writes down every warning.
--again: Play is stopped and pressed again, twice, without closing Unreal.  The first game has no traffic lights yet, the others have them.  What belonged to a game that is over can't be touched any more, as in Unreal, and the world has the same name each time.
What no stand-in is needed for is swallowed by a mock, so some scripts give up here that wouldn't in Unreal: compare the log before and after a step.  test_install.py does that."""
import json, math, os, sys, time, types
from unittest.mock import MagicMock
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
class Gone:
    """what is left of an actor or a part when its game is over"""
    def __getattribute__(s, n): raise Exception('this object belonged to a game that is over')
def stand_in():
    import importlib.util
    q = importlib.util.spec_from_file_location('unreal', os.path.join(ROOT, 'bench', 'traffic', 'unreal.py')); U = importlib.util.module_from_spec(q); sys.modules['unreal'] = U; q.loader.exec_module(U); M = {}; now = [0.0]; text = []
    class Any(type):          # an unknown class of Unreal: it can be asked for with isinstance, called, and has whatever is wanted of it
        def __getattr__(c, n):
            if n.startswith('__'): raise AttributeError(n)
            return M.setdefault((c.__name__, n), MagicMock(name='%s.%s' % (c.__name__, n)))
        def __call__(c, *a, **k): return MagicMock(name=c.__name__)
    def other(n):
        if n.startswith('__'): raise AttributeError(n)
        return M.setdefault(n, Any(n, (), {}) if n[:1].isupper() else MagicMock(name=n))
    U.__getattr__ = other; U.CHECK = False; U.LOG.clear(); U.log_warning = lambda s: U.LOG.append(str(s))
    class Key:
        k = ''
        def set_editor_property(s, n, v): s.k = v
        def get_editor_property(s, n): return s.k
    class Props:
        def __init__(s, **k): s.__dict__.update(k)
        def set_editor_property(s, n, v): setattr(s, n, v)
        def get_editor_property(s, n): return getattr(s, n)
    class Pawn(U.Actor):
        moved = 0
        def __init__(s): super().__init__('him'); s.loc = U.Vector(-113781.0, -95373.0, 7765.0)
        def get_name(s): return 'pawn'
        def set_actor_location(s, v, *a): assert isinstance(v, U.Vector); s.loc = v; Pawn.moved += 1
        def add_actor_world_offset(s, *a): pass
        def get_component_by_class(s, c): return None
    class PC:
        def __init__(s): s.keys = set(); s.just = set(); s.pawn = Pawn()
        def is_input_key_down(s, k): return k.k in s.keys
        def was_input_key_just_pressed(s, k): return k.k in s.just
        def get_controlled_pawn(s): return s.pawn
        def get_control_rotation(s): return s.pawn.rot
        def set_control_rotation(s, r): s.pawn.rot = r
        def get_world(s): return W[0]
        def __getattr__(s, n): return MagicMock()
    class Hit:
        def __init__(s, a, b): f = (a.z - 7600.0) / max(a.z - b.z, 1.0); s.z = 7600.0
        def to_tuple(s): z = U.Vector(0.0, 0.0, s.z); return (True, True, 0.0, 0.0, z, z, z, U.Vector(0.0, 0.0, 1.0), None, None, None, None)
    W = [U.World()]; pc = PC(); U.Key = Key; U.MovieSceneSequencePlaybackParams = Props; U.LevelSequenceActor = type('LevelSequenceActor', (U.Actor,), {}); U.StaticMeshActor = type('StaticMeshActor', (U.Actor,), {})
    trace = lambda w, a, b, *r: Hit(a, b) if a.z > 7600.0 >= b.z else None
    L = U.SystemLibrary = MagicMock(name='SystemLibrary'); L.print_string = lambda w, s, a, b, c, secs, key: text.append((now[0], key, s)); L.line_trace_single = trace; L.is_valid = lambda a: type(a) is not Gone; L.get_console_variable_float_value = lambda n: 1.0; G = U.GameplayStatics
    G.get_time_seconds = staticmethod(lambda w: now[0]); G.get_player_controller = staticmethod(lambda w, i: pc); G.get_all_actors_with_tag = staticmethod(lambda w, t: [a for a in U.ACTORS if t in getattr(a, 'tags', ())]); G.get_all_actors_of_class_with_tag = staticmethod(lambda w, c, t: []); G.spawn_sound2d = G.spawn_sound_at_location = staticmethod(lambda *a: MagicMock())
    U.get_editor_subsystem = lambda c: types.SimpleNamespace(get_game_world=lambda: W[0], get_all_level_actors=lambda: []); return U, pc, now, text, Pawn, W
def actors(U, log, lights=True):
    """the cars' and the traffic lights' own actors, as prepare() of the two makes them in the editor"""
    TR, LI = sys.modules.get('traffic_r1'), sys.modules.get('lights_r1'); A = []
    class Lamps(U.InstancedStaticMeshComponent):
        n = 0
        def update_instance_transform(s, *a): s.n += 1; return super().update_instance_transform(*a)
    if TR:
        a = U.Actor(TR.LABEL)
        try:
            for n, (path, paint, count) in sorted(TR.comp_names().items()): a._comps.append(U.InstancedStaticMeshComponent('TR_' + n, path.split('/')[-1], 'MI_House_cr_paint_' + paint if paint else None, count))
            A.append(a)
        except Exception as e: log.append('stand-in: no cars: %r' % e)
    if LI and lights:
        a = U.Actor(LI.LABEL); a.tags = [LI.TAG]; n = {}
        try:
            for q in LI.heads(): n[q[4]] = n.get(q[4], 0) + 1
            a._comps = [Lamps('%s_%s' % (c, k), 'SM_Light_%s_%s' % (c, k), None, m) for k, m in sorted((k, m) for k, m in n.items() if k) for c in LI.LENS]; A.append(a)
        except Exception as e: log.append('stand-in: no traffic lights: %r' % e)
    U.ACTORS[:] = A; return A
def play(game, traffic, secs=20.0, keys=False, again=False, late=True):
    U, pc, now, text, Pawn, W = stand_in(); sys.path[:0] = [p for p in (os.path.join(game, 'drive_new'), game) if os.path.isdir(p)]; t0 = time.perf_counter(); import walk_r7 as W7; loaded = time.perf_counter() - t0
    names = {n: getattr(W7, n, None) for n in ('SKY', 'CAR', 'RAIN', 'SOUND', 'RSIG', 'RIDE', 'TRAFFIC', 'LIGHTS', 'TOUR', 'ARRIVE', 'WINTER', 'GRASS', 'CW', 'BOARD', 'LOOK', 'PLACES', 'NOW', 'BUSES', 'OPEN', 'WALKERS')}; W7.on(); ms = []; press = {}
    TR = sys.modules.get('traffic_r1'); games = []
    if keys: press = {3.0: 'H', 4.0: 'T', 6.0: 'T', 8.0: 'T', 9.0: 'Tab', 10.0: 'Tab', 11.0: 'Q', 12.0: 'Q', 13.0: 'C', 14.0: 'C', 15.0: 'N', 16.0: 'N', 17.0: 'Five'}
    first = None; dt = 1 / 60
    def game(lights=True):
        nonlocal first
        A = actors(U, U.LOG, lights); was, n = len(U.LOG), Pawn.moved
        for i in range(int(secs * 60)): one()
        games.append(dict(log=U.LOG[was:], moved=Pawn.moved - n, cars=len(TR.S.get('shown') or ()) if TR else 0, lamps=sum(getattr(c, 'n', 0) for a in A for c in a._comps), asked='lights_r1' in sys.modules and lights))
        return A
    def over(A):
        """Play is stopped: a moment without a game, and nothing of it can be touched any more"""
        W[0] = None; U.ACTORS[:] = []
        for a in A:
            for c in a._comps: c.__class__ = Gone
            a.__class__ = Gone
        for _ in range(30): W7._tick(dt)
        now[0] = 0.0; W[0] = U.World(); pc.__init__()
    def one():
        nonlocal first
        now[0] += dt; k = next((v for t, v in press.items() if t <= now[0] < t + .1), None); pc.keys = {k} if k else set(); pc.just = {k} if k and not any(t <= now[0] - dt < t + .1 for t in press) else set(); a = time.perf_counter(); W7._tick(dt); ms.append((time.perf_counter() - a) * 1000.0)
        if W7.S.get('bad') and first is None: first = now[0]
    A = game(lights=not (again and late))
    for _ in range(2 if again else 0): over(A); A = game()
    return dict(games=games, loaded=round(loaded, 2), there=sorted(n for n, m in names.items() if m), missing=sorted(n for n, m in names.items() if m is None), log=list(U.LOG), faults=[l for l in U.LOG if l.startswith('walk, fault') or 'walk stopped' in l], moved=Pawn.moved, pictures=len(ms), ms=round(sum(ms) / len(ms), 3), worst=round(max(ms[60:]), 1), text=sorted({k for _, k, _ in text}), spoken=[s for _, k, s in text if k in ('walknext', 'walkplaces')][:6], traffic=TR.status() if TR and hasattr(TR, 'status') else None, first=first)
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; r = play(os.path.abspath(a[0]), os.path.abspath(a[1]), float(a[2]) if len(a) > 2 else 20.0, '--keys' in sys.argv, '--again' in sys.argv)
    if '--json' in sys.argv: print(json.dumps(r)); sys.exit(bool(r['faults']))
    print('loaded in %.2f s: %s%s' % (r['loaded'], ', '.join(r['there']), '; not there: ' + ', '.join(r['missing']) if r['missing'] else '')); print('%d pictures, %.2f ms on average, the longest after the first second %.1f ms; he was moved %d times; %s' % (r['pictures'], r['ms'], r['worst'], r['moved'], r['traffic']))
    [print('   Play no. %d: %d cars round him, %d changes of a traffic light%s, warnings: %s' % (i + 1, g['cars'], g['lamps'], '' if g['asked'] else ' (there are none yet)', '; '.join(g['log'])[:400] or 'none')) for i, g in enumerate(r['games']) if len(r['games']) > 1]; print('log:' if r['log'] else 'log: empty'); [print('   ' + l[:200]) for l in r['log']]; print('BLACK SCREEN: %s' % r['faults'] if r['faults'] or not r['moved'] else 'the walk goes on: no fault in it'); sys.exit(bool(r['faults'] or not r['moved']))
