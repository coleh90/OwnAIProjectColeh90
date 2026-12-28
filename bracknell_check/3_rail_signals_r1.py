"""The railway signals between Bracknell's west edge and Martins Heron change with the trains of the recorded day: red behind a train, then yellow, then green; the ones at the stations rest at red and clear a few minutes before their train.   Claude, 28 December 2026, for Project Bracknell.
rail_signals.json says when each one changes (made from the very file that moves the trains); here the clock of the moving buses and trains is read a few times a second and the lamp gets another paint when it is time.  Nothing else happens, so it costs nothing one could measure.
in walk_r7:  import rail_signals_r1 as RSIG   and once a picture   RSIG.tick(w, dt)"""
import bisect, json, os, sys
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'rail_signals.json'); PAINT = '/Game/Bracknell_v3/Town_v4_3/Rail_signals_20261228/MI_T43_rail_'; TAG = 'T5_rail_signal'
STEP = .4          # s between two looks at the clock
S = globals().get('S') or dict(w=None, day=None, a={}, paint={}, now={}, t=0.0, bad=0)
def _day():
    D = json.load(open(FILE, encoding='utf-8'))['day']; return {k: ([q[0] for q in v], [q[1] for q in v]) for k, v in D.items()}
def colour(name, t):
    """R, Y or G of a signal at second t of the day"""
    T, C = S['day'][name]; return C[max(0, bisect.bisect_right(T, t % 86400.0) - 1)]
def _begin(w):
    S.update(w=w.get_path_name(), a={}, now={}, bad=0); S['day'] = S['day'] or _day(); S['paint'] = {c: unreal.load_asset(PAINT + n) for c, n in (('R', 'red'), ('Y', 'yellow'), ('G', 'green'))}
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w, TAG):
        n = next((str(q) for q in a.get_editor_property('tags') if str(q) in S['day']), None)
        if n: S['a'][n] = a.get_component_by_class(unreal.StaticMeshComponent)
def _clock(w):
    q = getattr(sys.modules.get('sound_r2'), 'S', {}).get('clk')
    if q is not None: return q
    R = sys.modules.get('ride_r2'); return R._clock(w) if R else None
def tick(w, dt):
    if S['bad'] > 5: return
    S['t'] -= dt
    if S['t'] > 0.0: return
    S['t'] = STEP
    try:
        if S['w'] != w.get_path_name(): _begin(w)
        if not S['a']: return
        t = _clock(w)
        if t is None: return
        for n, c in S['a'].items():
            k = colour(n, t)
            if S['now'].get(n) != k and S['paint'].get(k): c.set_material(0, S['paint'][k]); S['now'][n] = k
    except Exception as e:
        S['bad'] += 1; unreal.log_warning('rail_signals_r1: %r' % e)
def forget(): S.update(w=None, a={}, now={})
def status(): return 'rail_signals_r1: ' + (', '.join('%s %s' % q for q in sorted(S['now'].items())) or 'none found')
