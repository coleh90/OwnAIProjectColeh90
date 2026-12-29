"""Round three into the map, one step after the other: bridges, railway, Garth Hill's rooms (sets town13 and town_n3), lights of the cars, driving buses and trains.     Claude, 25 December 2026, for Project Bracknell.
In an editor that nobody uses (render_jobs/ueq2_session.py: without a window):   import round3 as r; r.run()    r.state()"""
import importlib, io, contextlib, os, sys, time, traceback, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(HERE)
for p in (os.path.join(BASE, 'trains_live'), os.path.join(BASE, 'buses_live'), HERE):
    if p not in sys.path: sys.path.insert(0, p)
import bracknell_map_r2 as m
S = dict(jobs=[], h=None, now='', t=0.0, err='')
def quiet(f, *a, **k):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): r = f(*a, **k)
    m.say('   ' + ' | '.join(b.getvalue().strip().split('\n')[-5:])[:900]); return r
def cars():
    p = os.path.join(HERE, 'drive_new')          # the second round of the cars lies in a folder of its own: the editor that is open keeps the first
    if p not in sys.path: sys.path.insert(0, p)
    import drive_r1 as d; importlib.reload(d); m.say('   cars from ' + d.__file__); quiet(d.prepare); m.save_some()
def buses():
    import live_buses_r1 as LB; importlib.reload(LB); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/Bracknell_v3/Town_v4_0/Buses_day'], True); LB.DRY_RUN = False; LB.DEST = '/Game/Bracknell_v3/Town_v4_0/Buses_day'; LB.MAP = m.NEW; quiet(LB.on, '08:00'); m.save_some()
def trains():
    import live_trains_r1 as LT; importlib.reload(LT); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([LT.DEST], True); LT.DRY_RUN = False; LT.MAP = m.NEW; quiet(LT.on, '08:00'); m.save_some()
def surfaces():
    """tarmac, brick, paving and concrete that stand a close look: new materials, put on the pieces of the new map only (ground_r2); a fault here does not stop the rest"""
    try:
        import ground_r2 as G; importlib.reload(G); quiet(G.remap); m.save_some()
    except Exception: m.say('   SURFACES NOT DONE: ' + traceback.format_exc()[-900:])
JOBS = [('town13', ('copy', 'load_some', 'update', 'drop', 'save', 'shells', 'places', 'save', 'trees', 'kit', 'buses', 'lamps', 'solid', 'old_bridges', 'save')), ('town_n3', ('update', 'drop', 'save', 'shells', 'trees', 'kit', 'lamps', 'solid', 'save')), cars, buses, trains, surfaces]
def _tick(dt):
    if m.S['handle'] is not None or m.S['busy']: return
    if m.S['err']: S['err'] = m.S['err']; m.say('ROUND THREE STOPPED at %s' % S['now']); stop(); return
    if not S['jobs']: m.say('ROUND THREE DONE in %.0f s' % (time.time() - S['t'])); stop(); return
    j = S['jobs'].pop(0); S['now'] = j[0] if isinstance(j, tuple) else j.__name__; m.say('=== ' + S['now'])
    try: m.go(j[0], only=j[1]) if isinstance(j, tuple) else j()
    except Exception: S['err'] = traceback.format_exc(); m.say('ROUND THREE STOPPED in %s: %s' % (S['now'], S['err'][-900:])); stop()
def run(jobs=None):
    m.north(); S.update(jobs=list(jobs or JOBS), t=time.time(), err=''); m.S['err'] = ''
    if S['h'] is None: S['h'] = unreal.register_slate_post_tick_callback(_tick)
    print('round three:', [q[0] if isinstance(q, tuple) else q.__name__ for q in S['jobs']])
def stop():
    if S['h'] is not None: unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
def state(): print('running' if S['h'] is not None else 'not running', S['now'], '| left', [q[0] if isinstance(q, tuple) else q.__name__ for q in S['jobs']]); m.state()
