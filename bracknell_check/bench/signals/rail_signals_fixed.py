"""The railway signals between Bracknell's west edge and Martins Heron change with the trains of the recorded day: red behind a train, then yellow, then green; the ones at the stations rest at red and clear a few minutes before their train.   Claude, 28 December 2026, for Project Bracknell.
Mended 29 December: a lamp that cannot be told the truth shows red (see RESULTS.md).
in walk_r7:  import rail_signals_fixed as RSIG   and once a picture   RSIG.tick(w, dt)"""
import bisect, json, os, sys
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'rail_signals.json'); PAINT = '/Game/Bracknell_v3/Town_v4_3/Rail_signals_20261228/MI_T43_rail_'; TAG = 'T5_rail_signal'
S = globals().get('S') or dict(w=None, day=None, a={}, paint={}, now={}, bad=0)
def _day():
    D = json.load(open(FILE, encoding='utf-8'))['day']; return {k: ([q[0] for q in v], [q[1] for q in v]) for k, v in D.items()}
def colour(name, t):
    """R, Y or G of a signal at second t of the day"""
    T, C = S['day'][name]; return C[max(0, bisect.bisect_right(T, t % 86400.0) - 1)]
def _begin(w):
    S.update(w=w.get_path_name(), world=w, a={}, now={}, bad=0); S['day'] = S['day'] or _day(); S['paint'] = {c: unreal.load_asset(PAINT + n) for c, n in (('R', 'red'), ('Y', 'yellow'), ('G', 'green'))}
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w, TAG):
        n = next((str(q) for q in a.get_editor_property('tags') if str(q) in S['day']), None)
        c = a.get_component_by_class(unreal.StaticMeshComponent) if n else None
        if c: S['a'][n] = c
def _clock(w):
    """the buses' player itself: sound_r2's copy of it stands still when the sound script does"""
    R = sys.modules.get('ride_r2'); return R._clock(w) if R else None
def _show(n, c, k):
    if not S['paint'].get(k): k = 'R'          # a missing yellow or green: stay at red
    if S['now'].get(n) != k and S['paint'].get(k): c.set_material(0, S['paint'][k]); S['now'][n] = k
def _all_red():
    for n, c in list(S['a'].items()):
        try: _show(n, c, 'R')
        except Exception: del S['a'][n]
def _warn(e):
    S['bad'] += 1
    if S['bad'] <= 6: unreal.log_warning('rail_signals: %r' % e)
def tick(w, dt):
    """every picture: a look is a few microseconds, and a lamp is never older than the picture"""
    try:
        if S['w'] != w.get_path_name() or S.get('world') != w: _begin(w)          # Play again has the same name
        if not S['a']: return
        if not S['paint'].get('R'): return          # without the red paint no lamp is ever changed from how it was built
        t = _clock(w)
    except Exception as e:
        _warn(e); _all_red(); return
    if t is None: _all_red(); return
    for n, c in list(S['a'].items()):
        try: _show(n, c, colour(n, t))
        except Exception as e: del S['a'][n]; _warn(e)          # this one is gone; the others go on
def forget(): S.update(w=None, world=None, a={}, now={})
def status(): return 'rail_signals: ' + (', '.join('%s %s' % q for q in sorted(S['now'].items())) or 'none found')
