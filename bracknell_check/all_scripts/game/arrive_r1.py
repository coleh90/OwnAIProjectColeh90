"""A new place stays black until it is complete.  After a jump the houses stand there at once, but their windows, doors, fences and plants come in over the next seconds (they are read as you come near): one saw houses with empty holes.     Claude, 26 December 2026, for Project Bracknell.
walk_r7 calls go() after a jump, at the start and at a change of season, and tick() in every frame; the tour asks busy()."""
import unreal
S = globals().get('S') or dict(t=None, ok=None, sub=None, w='', was={}, more=None, fade=True, log=[])
WIDE = {'s.LevelStreamingActorsUpdateTimeLimit': 30.0, 's.LevelStreamingComponentsRegistrationGranularity': 60.0, 's.AsyncLoadingTimeLimit': 30.0, 's.PriorityLevelStreamingActorsUpdateExtraTime': 30.0, 's.PriorityAsyncLoadingExtraTime': 30.0, 's.UnregisterComponentsTimeLimit': 10.0}          # while it is black the frames may be slow
MOST = 20.0; SETTLE = .9; FADE = .8; BLACK = unreal.LinearColor(0.0, 0.0, 0.0, 1.0)
def _fade(pc, a, b, s, hold):
    try: pc.get_editor_property('player_camera_manager').start_camera_fade(a, b, s, BLACK, False, hold)
    except Exception as e: S['nofade'] = repr(e)
def _sub(w):
    try: good = S['sub'] is not None and S['w'] == w.get_path_name() and S['sub'].get_world() == w
    except Exception: good = False          # it belonged to the game before (the world has the same name every time)
    if not good: S['w'] = w.get_path_name(); S['sub'] = next((s for s in unreal.ObjectIterator(unreal.WorldPartitionSubsystem) if s.get_world() == w), None)
    return S['sub']
def complete(w):
    s = _sub(w); return True if s is None else bool(s.is_all_streaming_completed())
def _speed(w, on):
    X = unreal.SystemLibrary
    for k, v in WIDE.items():
        if on and k not in S['was']: S['was'][k] = X.get_console_variable_float_value(k)
        if on or k in S['was']: X.execute_console_command(w, '%s %g' % (k, v if on else S['was'][k]))
def go(w, pc, more=None, fade=True):
    """black from now on until everything near is there; more: a function that must also say yes"""
    if S['t'] is None: _speed(w, True)
    S.update(t=0.0, ok=None, more=more, fade=fade, told=False); fade and _fade(pc, 1.0, 1.0, .05, True)
def busy(): return S['t'] is not None
def stop(w, pc):
    if S['t'] is None: return
    _speed(w, False); S['log'].append(round(S['t'], 1)); S['fade'] and _fade(pc, 1.0, 0.0, FADE, False); S['t'] = None
def reset(): S.update(t=None, ok=None, sub=None, w='', more=None)
def tick(w, pc, dt):
    if S['t'] is None: return False
    S['t'] += dt
    if S['t'] > 2.5 and not S['told'] and S['fade']: S['told'] = True; unreal.SystemLibrary.print_string(w, 'one moment: windows, doors and trees are coming in', True, False, unreal.LinearColor(.8, .8, .8, 1.0), 3.0, 'walkwait')
    there = S['t'] > .6 and complete(w) and (S['more'] is None or bool(S['more']()))
    if not there: S['ok'] = None
    elif S['ok'] is None: S['ok'] = S['t']
    if (S['ok'] is not None and S['t'] - S['ok'] > SETTLE) or S['t'] > MOST: stop(w, pc); return False
    return True
