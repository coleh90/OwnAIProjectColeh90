"""Runs w9_mem_standins_run.py again and again until every mesh of mem\\standins.json has its small stand-in.  On the PC's own Python (not Unreal's), with Unreal CLOSED.      Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
    sys.path.insert(0, B + r'\\w3'); import w9_mem_standins_night as n; n.night()          n.night(back=True) puts the old share back      n.state()
Expected (guess): 1 to 2 seconds a mesh, so 30 to 60 minutes for all, 1 to 2 minutes for the trial square.  Stop file: mem\\stop_standins.txt"""
import json, os, re, sys, time
P = os.environ.get('BRK_P') or r'C:\Town'; W = os.path.join(P, 'Saved', 'Claude_2026-12-24'); B = os.path.join(P, 'Data', 'Incoming', 'Claude_2026-12-24'); LOG = os.path.join(W, 'workers', 'w9si.txt'); PLAN = os.path.join(W, 'mem', 'standins.json'); DONE = os.path.join(W, 'mem', 'standins_done.json'); STOP = os.path.join(W, 'mem', 'stop_standins.txt')
def closed():
    """Unreal keeps its log open, nobody else may write to it while it lives (the test of render_jobs\\second.py)"""
    f = os.path.join(P, 'Saved', 'Logs', 'Bracknell.log')
    if not os.path.exists(f): return True
    try: open(f, 'r+b').close(); return True
    except OSError: return False
def free():
    if os.name != 'nt': return 99.0
    import ctypes; F = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('tp', 'ap', 'tc', 'ac', 'tv', 'av', 'x')]; M = type('M', (ctypes.Structure,), {'_fields_': F}); m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ac / 2 ** 30
def text(): return open(LOG, encoding='utf-8', errors='replace').read() if os.path.exists(LOG) else ''
def night(back=False, rounds=40):
    if not closed(): print('Unreal is open: close it first, it holds these files'); return False
    J = json.load(open(PLAN)); J['back'] = bool(back); json.dump(J, open(PLAN, 'w'), indent=0); sys.path[:0] = [q for q in (os.path.join(B, 'render_jobs'),) if q not in sys.path]; import windowless as wl; last = None
    for i in range(rounds):
        if os.path.exists(STOP): print('stop file: ended'); return False
        if not closed(): print('Unreal was opened meanwhile: stopped, the rest later'); return False
        if free() < 12.0: print('only %.1f GB left: not started' % free()); return False
        if os.path.exists(LOG): os.replace(LOG, LOG[:-4] + '_before.txt')
        ok = wl.run(os.path.join(B, 'w3', 'w9_mem_standins_run.py'), 'x', 'w9si', limit=1200, cores=8); s = text(); q = re.search(r'LEFT (\d+)', s); print(time.strftime('%H:%M:%S'), ' | '.join(s.strip().splitlines()[-3:])[-400:], flush=True)
        if not ok or 'STOPPED' in s or not q: print('STOPPED: look at ' + LOG); return False
        if int(q.group(1)) == 0: print('all done'); return True
        if last == int(q.group(1)): print('no progress any more: look at ' + LOG); return False
        last = int(q.group(1))
    return False
def state(): print(text()[-900:]); D = json.load(open(DONE)) if os.path.exists(DONE) else {}; print({k: sum(v[0] == k for v in D.values()) for k in ('small', 'back', 'no')})
