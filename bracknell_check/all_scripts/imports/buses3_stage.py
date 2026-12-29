"""Stages of next/goall/go_all.py for the buses' day c3 and the one net of moving cars c3 (it reads this file by itself; functions without arguments are the stages).   Claude, 27 December 2026.   NOT RUN YET (tried with the driver itself in the strict pretend editor).
buses3        after opladen, r27route2, r27islands (and signals, where it is to go in); then r27route2_later may follow.  Takes the place of buses2, of traffic_net_islands and of traffic_net_signals.  About 20 to 60 minutes, nearly all of it a windowless Unreal that needs 5 GB.  May be stopped and run again.
buses3_back   the day, the car files, the scripts and the parked cars as they were before"""
def buses3():
    need = [q for q in ('opladen', 'r27route2', 'r27islands') if not done().get(q)]
    if need: raise Stop('buses3: first the stages %s: their kerbs and islands are what the new lines go round' % ', '.join(need))
    L = 'import w9_buses3 as b3; '; ue('buses3 check', L + 'b3.check()', 300, want=(r'missing or broken: \[\]', r'not there on this computer: \[\]'))
    ue('buses3 files', L + 'b3.files()', 300, want=r'hour files brought')
    k = 'buses3:made:' + json.load(open(os.path.join(W3, 'buses_c3', 'list.json')))['live/live_buses.json'][0][:8]          # (other data: made afresh)
    if not done().get(k): room('r27'); win('buses_worker_c3.py', 'buses_c3', want=r'bus parts missing: \[\]|complete already', limit=6600); mark(k)
    ue('buses3 on', L + 'b3.on()', 900, want=r'plays /Game/Bracknell_v3/Town_v4_3/Buses_day_c3/LS_Buses_Day'); ue('buses3 scripts', L + 'b3.script()', want=r'scripts without c3: 0'); save()
    ue('buses3 cars', L + 'b3.cars()', 300, want=r'right now 11 of 11'); ue('buses3 parked cars', L + 'b3.parked()', 1200, want=r'out in all'); save(); ue('buses3 state', L + 'b3.state()', 300, want=r'ALL RIGHT'); d = done(); d.pop('buses3_back', None); json.dump(d, open(DONE, 'w'))
def buses3_back():
    ue('buses3 back', 'import w9_buses3 as b3; b3.back()', 1200, want=r'back: scripts'); save(); d = done(); [d.pop(k, None) for k in ('buses3', 'buses3_back')]; json.dump(d, open(DONE, 'w'))
