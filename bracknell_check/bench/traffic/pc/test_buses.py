"""Do the cars stop for the live buses?   (job 31)   python3 test_buses.py [step] [ride] [out] [old] [stuck] [strain] [time] [same]      without a word: everything (about 40 minutes)

The real near_buses_r1.py runs here, on made-up bus actors that drive as lights/bus_tracks.npz says, as late or early as wanted; the cars come from the script itself through the stand-in for Unreal, 60 pictures a second,
the player beside the road.  Before every picture near_buses_r1.tick(), then the cars, as walk_r7 does it.
 step     the buses in step with the recording: how many cars drive differently from traffic_r2.py?
 ride     he sits in a bus that is in step: do the cars behind it brake for him?
 out      the buses 10, 20 and 30 minutes on: seconds with a car in a bus (outlines 15 cm slimmer all round), in the 150 s that are the worst there if nobody minds the buses, traffic_r2.py and traffic_r3.py
 old      the same with the recordings of now/, and with the playback of before (traffic_r1.py, traffic_r1_new.py)
 stuck    12 minutes with the buses 10 minutes on: who stands for more than a minute, and why
 strain   everything odd/test_r2.py checks, without and with buses
 time     ms a picture against traffic_r2.py
 same     without near_buses_r1, or when it fails: picture for picture as traffic_r2.py, and one line in the log"""
import bisect, collections, contextlib, importlib.util, io, json, math, os, random, statistics, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); OD = os.path.join(UP, 'odd'); LI = os.path.join(UP, 'lights'); sys.path[:0] = [HERE, OD, UP, LI]
import numpy as np, unreal as U, play as PL, recording as RC
FPS = 60; NET = os.path.join(UP, 'now', 'traffic_net.bin'); R2 = os.path.join(OD, 'traffic_r2.py'); R3 = os.path.join(HERE, 'traffic_r3.py'); PLACES = {'Twin Bridges': (486265, 168935), 'the bus station': (486967, 169006), 'Sports Centre': (487330, 167640)}; bad = []
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what, flush=True)
    return ok
# ---------------------------------------------------------------- the buses
class _Mesh:
    def __init__(s, n): s.n = n
    def get_name(s): return s.n
class _Comp:
    def __init__(s, n): s.m = _Mesh(n)
    def get_editor_property(s, k): return s.m
class BusActor(U.Actor):
    """one bus of the timetable; its place is read off its track when somebody asks"""
    clock = 0.0
    def __init__(s, i, b, T, nose, shift=0.0): super().__init__('bus %d' % i); s.i = i; s.t = (T[:, 0] + shift).tolist(); s.X = ((T[:, 1] - 3000.0) * 100.0).tolist(); s.Y = ((3000.0 - T[:, 2]) * 100.0).tolist(); s.H = np.degrees(np.unwrap(np.radians(T[:, 3]))).tolist(); s.nose = nose; s.static_mesh_component = _Comp('SM_Bus_%s__%d' % (b['kind'], i))
    def get_name(s): return 'StaticMeshActor_%d' % s.i
    def on(s): return s.t[0] <= BusActor.clock <= s.t[-1]
    def _now(s):
        c = min(max(BusActor.clock, s.t[0]), s.t[-1]); k = min(max(bisect.bisect_right(s.t, c), 1), len(s.t) - 1); a, b = s.t[k - 1], s.t[k]; f = (c - a) / (b - a) if b > a else 0.0; return [q[k - 1] + (q[k] - q[k - 1]) * f for q in (s.X, s.Y, s.H)]
    def get_actor_location(s): x, y, h = s._now(); h = math.radians(h); return U.Vector(x - math.sin(h) * s.nose, y + math.cos(h) * s.nose, 7000.0)          # a track gives the nose, the actor stands on its rear axle
    def get_actor_rotation(s): return U.Rotator(0.0, 0.0, (s._now()[2] - 90.0 + 180.0) % 360.0 - 180.0)
    def get_editor_property(s, k): return False
class _Valid:
    @staticmethod
    def is_valid(a): return a.on()
_ALL = []
_CROWD = []
def near_buses(name='near_buses_r1', crowd=False):
    """the PC's own script with the buses of the timetable round it; crowd: ten times as many, each once more every so many minutes"""
    U.StaticMeshActor = BusActor; U.SystemLibrary = _Valid; U.GameplayStatics.get_all_actors_of_class_with_tag = staticmethod(lambda w, c, tag: [a for a in (_CROWD if crowd else _ALL) if a.on()])
    q = importlib.util.spec_from_file_location(name, os.path.join(HERE, 'near_buses_r1.py')); m = importlib.util.module_from_spec(q); sys.modules[name] = m; q.loader.exec_module(m)
    if not _ALL:
        B = json.load(open(os.path.join(LI, 'bus_tracks.json')))['buses']; Z = np.load(os.path.join(LI, 'bus_tracks.npz')); _ALL.extend(BusActor(i, b, Z['b%d' % i].astype(float), m.ENDS[b['kind']][1]) for i, b in enumerate(B))
    if crowd and not _CROWD:
        B = json.load(open(os.path.join(LI, 'bus_tracks.json')))['buses']; Z = np.load(os.path.join(LI, 'bus_tracks.npz')); r = random.Random(5); _CROWD.extend(BusActor(i + 1000 * k, b, Z['b%d' % i].astype(float), m.ENDS[b['kind']][1], r.uniform(-3600, 3600)) for k in range(10) for i, b in enumerate(B))
    return m
def outlines(NB):
    """(number, x, y, c, s, half length, half width) of the buses near him"""
    out = []
    for b in NB.near(): a, e = NB.ENDS[b.kind]; m = (a + e) / 2.0; out.append((b.a.i, b.x + b.c * m, b.y + b.s * m, b.c, b.s, (e - a) / 2.0, NB.WIDE))
    return np.array(out) if out else np.zeros((0, 7))
def shown(T):
    out = []
    for v in T.S['shown'].values():
        f = v.slot[0].c.inst[v.slot[1]]
        if f is not None and f.translation.z > -1e5: out.append((v.i, f.translation.x, f.translation.y, v.cy, v.sy, v.K['_hl'], v.K['_hw'], v.lag, v.v))
    return np.array(out) if out else np.zeros((0, 9))
def at(place): e, n = PLACES[place]; return (e - 488000) * 100.0, (168000 - n) * 100.0
# ---------------------------------------------------------------- a stretch of the game
class Game:
    """the cars of one script and one recording at one place, the buses so many seconds later than the recording's own clock"""
    def __init__(s, which, lab, place, off, t0, old=False, lights=True, buses=True):
        rec = os.path.join(UP, 'now', 'traffic_%s.bin' % lab) if old else os.path.join(LI, 'traffic_%s.bin' % lab); s.NB = near_buses() if buses else None
        if not buses: sys.modules.pop('near_buses_r1', None)
        s.T, s.lab = PL.cars(which, rec, NET, lights and not old); s.start = RC.read(rec)[0]['clock']; s.off = off; s.hour = int(lab[:2]) + int(lab[2:]) / 60.0; s.p = U.Actor('player'); x, y = beside(*(at(place) if isinstance(place, str) else place)); s.p.loc = U.Vector(float(x), float(y), 7000.0); s.w = PL.world(s.T); s.t0 = t0; s.k = 0; s.ms = []; s.tick(); s.T.S['t'] = t0; s.T._clear()
    def tick(s, dt=1 / FPS, night=0.0):
        BusActor.clock = s.start + s.T.S['t'] + dt + s.off
        if s.NB: s.NB.tick(s.w, s.p, dt)
        a = time.perf_counter(); n = s.T.tick(s.w, s.p, dt, s.hour, night); s.ms.append((time.perf_counter() - a) * 1000.0); s.k += 1; return n
def beside(x, y):
    """a place beside the road near x, y: 5 m or more from the middle of every lane (play.stand looks at the lanes' points only, and a straight road has few)"""
    N = NETS(); P = N.pts[:, :2]; m = N.of; i = np.nonzero((m[:-1] == m[1:]) & (np.abs(P[:-1, 0] - x) < 40000) & (np.abs(P[:-1, 1] - y) < 40000))[0]; A, B = P[i], P[i + 1]; d = B - A; l = np.maximum((d ** 2).sum(1), 1e-6)
    for r in range(0, 9000, 100):
        for a in range(0, 360, 15):
            q = np.array([x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))]); f = np.clip(((q - A) * d).sum(1) / l, 0, 1)[:, None]
            if np.hypot(*(A + d * f - q).T).min() > 500.0: return q
    raise SystemExit('no place beside the road')
_N = []
def NETS():
    if not _N: _N.append(RC.Net(NET))
    return _N[0]
def in_buses(G, secs, far=15000.0):
    """plays on and counts: seconds with a car in a bus, seconds of all these cars together, meetings by the place where they touch first, and how many of the meetings began with a bus that drove into a car"""
    any_ = 0; cars = 0; seen = {}; how = collections.Counter(); late = set(); n = int(secs * FPS); most = 0.0
    for k in range(n):
        G.tick()
        if k % 6: continue
        B = outlines(G.NB); C = shown(G.T); d = C[:, 1:3] - (G.p.loc.x, G.p.loc.y); C = C[np.hypot(*d.T) < far]; late.update(C[C[:, 7] > .3, 0].astype(int)); most = max(most, C[:, 7].max() if len(C) else 0.0)
        if not len(B) or not len(C): continue
        i, j = np.nonzero(np.hypot(C[:, None, 1] - B[None, :, 1], C[:, None, 2] - B[None, :, 2]) < 1000.0)
        if not len(i): continue
        h = RC.over(C[i, :7], B[j]); now = {(int(C[a, 0]), int(B[b, 0])): (C[a], B[b]) for a, b in zip(i[h], j[h])}; any_ += bool(now); cars += len(now)
        for q, (c, b) in now.items():
            if q not in seen:
                along = (c[1] - b[1]) * b[3] + (c[2] - b[2]) * b[4]; same = c[3] * b[3] + c[4] * b[4]; how['the bus came up behind it' if along > b[5] - 60.0 and same > .5 else 'it came up behind the bus' if along < -b[5] + 60.0 and same > .5 else 'they met head on' if same < -.5 else 'from the side'] += 1
            seen[q] = k
    return dict(any=any_ / 10.0, cars=cars / 10.0, how=how, late=len(late), most=most, ms=statistics.mean(G.ms), fail=G.T.S['fail'])
_W = {}
def clashes(lab, old, off):
    """where and when cars and buses are in one place if everybody drives as recorded and the buses are so late: rows (second, x, y), looked at every other second"""
    k = (lab, old, off)
    if k not in _W:
        R = RC.Rec(os.path.join(UP, 'now' if old else 'lights', 'traffic_%s.bin' % lab), NETS()); F, T = RC.film(R, 100.0, R.T - 5.0, 2.0); F = F[np.argsort(F[:, 1], kind='stable')]; cut = np.searchsorted(F[:, 1], np.arange(len(T) + 1)); out = []
        if 'B' not in _W: _W['B'] = RC.Buses()
        for n, s in enumerate(T):
            C = F[cut[n]:cut[n + 1]][:, [0, 2, 3, 5, 6, 7, 8]]; Q = _W['B'].at(R.clock + s + off)
            if not len(Q) or not len(C): continue
            a, b = np.nonzero(np.hypot(C[:, None, 1] - Q[None, :, 1], C[:, None, 2] - Q[None, :, 2]) < 1000.0)
            if len(a): h = RC.over(C[a], Q[b]); out += [(s, *C[q, 1:3]) for q in a[h]]
        _W[k] = np.array(out) if out else np.zeros((0, 3))
    return _W[k]
def worst(lab, old, off, place, secs):
    """the place and the second from which on this stretch is the worst one for a playback that doesn't know the buses; place None: the worst corner of the whole town"""
    O = clashes(lab, old, off); last = (1200 if old else 3600) - secs - 10; best = (-1, 0, 0, 0)
    if place: XY = [at(place)]
    else: q = collections.Counter((round(x / 10000), round(y / 10000)) for _, x, y in O); XY = [(a * 10000.0, b * 10000.0) for (a, b), _ in q.most_common(12)]
    for x, y in XY:
        s = O[np.hypot(O[:, 1] - x, O[:, 2] - y) < 14000.0, 0]; T0 = np.arange(110.0, last, 10.0); n = [((s >= a) & (s < a + secs)).sum() for a in T0]; k = int(np.argmax(n)); best = max(best, (int(n[k]), float(T0[k]), x, y))
    return best[1], best[2:]
def table(rows, runs, secs, old=False, hour=('1400', '1730'), places=('Twin Bridges', 'the bus station', None)):
    print('| | ' + ' | '.join('%s' % n for n, _ in runs) + ' |\n|---|' + '---|' * len(runs)); total = [0.0] * len(runs); every = [collections.Counter() for _ in runs]
    for lab in hour:
        for place in places:
            for off in rows:
                out = []; t0, xy = worst(lab, old, off, place, secs)
                for j, (n, f) in enumerate(runs): r = in_buses(Game(f, lab, xy, off, t0, old), secs); total[j] += r['any']; every[j].update(r['how']); out.append('%.0f s (%.0f), %d late' % (r['any'], r['cars'], r['late'])); must(not r['fail'], '%s has %d faults at %s, %s' % (n, r['fail'], place, lab))
                print('| %s:%s + %d s, %s, buses %d min on | %s |' % (lab[:2], lab[2:], t0, place or 'the worst corner of the town (E %d N %d)' % (488000 + xy[0] / 100, 168000 - xy[1] / 100), off // 60, ' | '.join(out)), flush=True)
    print('| **together** | ' + ' | '.join('**%.0f s**' % q for q in total) + ' |'); print('| how they met, times | ' + ' | '.join(', '.join('%s %d' % q for q in e.most_common()) or 'never' for e in every) + ' |'); return total
# ---------------------------------------------------------------- the steps
def step():
    print('\n1. the buses in step with the recording, 5 minutes at each place: cars that drive differently from traffic_r2.py, which is never late there'); cars = met = held = 0
    for lab in ('1400', '1730'):
        O = np.vstack([clashes(lab, False, q) for q in (600, 1200, 1800)]); C = collections.Counter((round(x / 20000), round(y / 20000)) for _, x, y in O); corners = [(a * 20000.0, b * 20000.0) for (a, b), _ in C.most_common(4)]          # where cars and buses share the road most
        for place in list(PLACES) + corners:
            G = Game(R3, lab, place, 0.0, 600.0); place = place if isinstance(place, str) else 'E %d N %d' % (488000 + place[0] / 100, 168000 - place[1] / 100); seen = set(); diff = {}; B = set(); near = set()
            for k in range(300 * FPS):
                G.tick()
                if k % 6 == 0:
                    for v in G.T.S['shown'].values():
                        seen.add(v.i); near.update((v.i,) if v.bl else ())
                        if v.lag > 0.0: diff[v.i] = max(diff.get(v.i, 0.0), v.lag)
                    B |= {b.a.i for b in G.NB.near()}
            L = sorted(diff.values(), reverse=True); cars += len(seen); met += len(near); held += len(L); print('   %s:%s %-20s %d buses near him, %d cars shown, %d of these near a bus; %d held up at some time%s' % (lab[:2], lab[2:], place, len(B), len(seen), len(near), len(L), ', the longest by %s s' % ', '.join('%.2f' % q for q in L[:5]) if L else ''), flush=True); must(not G.T.S['fail'], 'faults'); must(len(L) <= .03 * len(near) + 2, 'too many cars held up in step: %d of %d' % (len(L), len(near)))
    print('   together %d cars, %d of these near a bus, %d held up' % (cars, met, held))
def ride():
    print('\n1b. he rides 200 s in a bus that cars follow, in step: cars that were held up'); near_buses(); total = collections.Counter()
    for lab, start in (('1400', 50400), ('1730', 63000)):
        R = RC.Rec(os.path.join(LI, 'traffic_%s.bin' % lab), NETS()); F, T = RC.film(R, 120.0, 3400.0, 2.0); F = F[np.argsort(F[:, 1], kind='stable')]; cut = np.searchsorted(F[:, 1], np.arange(len(T) + 1)); H = collections.defaultdict(list); Q = RC.Buses(); last = {}
        for n, s in enumerate(T):          # which buses have a car close behind them while they drive?
            C = F[cut[n]:cut[n + 1]]
            for b in Q.at(start + s):
                k = int(-1 - b[0]); p = last.get(k); last[k] = b
                if p is None or math.hypot(b[1] - p[1], b[2] - p[2]) < 800.0: continue
                dx, dy = C[:, 2] - b[1], C[:, 3] - b[2]; al = dx * b[3] + dy * b[4]; si = np.abs(dy * b[3] - dx * b[4])
                if ((al < -b[5]) & (al > -b[5] - 2500.0) & (si < 180.0) & (C[:, 5] * b[3] + C[:, 6] * b[4] > .7)).any(): H[k].append(s)
        best = sorted(((sum(a <= q < a + 200.0 for q in L), a, k) for k, L in H.items() for a in L[:1] + L[len(L) // 2:len(L) // 2 + 1]), reverse=True); took = set()
        for _, t0, i in best:
            if i in took: continue
            took.add(i)
            if len(took) > 3: break
            out = []
            for f in (R2, R3):
                G = Game(f, lab, 'the bus station', 0.0, min(3390.0, max(60.0, t0 - 20.0))); bus = _ALL[i]; late = {}; seen = set()
                for k in range(200 * FPS):
                    BusActor.clock = start + G.T.S['t']; q = bus.get_actor_location(); h = math.radians(bus.get_actor_rotation().yaw); G.p.loc = U.Vector(q.x + 300.0 * math.cos(h), q.y + 300.0 * math.sin(h), 7000.0); G.tick()
                    if k == 5 * FPS: G.T._clear()          # (he has only just been put there: near_buses_r1 looks for new buses every 2 s)
                    if k % 6 == 0 and k > 5 * FPS: seen.update(G.T.S['shown']); late.update((v.i, max(v.lag, late.get(v.i, 0.0))) for v in G.T.S['shown'].values() if v.lag > .1)
                out += [len(late), max(late.values(), default=0.0)]; must(not G.T.S['fail'], 'faults')
            total.update(r2=out[0], r3=out[2], all=len(seen)); print('   %s:%s in %s: traffic_r2.py %d (at most %.1f s), traffic_r3.py %d (%.1f s) of %d cars' % (lab[:2], lab[2:], bus.get_actor_label(), *out, len(seen)), flush=True)
    must(total['r3'] <= .03 * total['all'], 'too many cars held up: %s' % dict(total))
def out(): print('\n2. the recordings of job 30, 150 s: seconds with a car in a bus (all such cars together), cars that were late'); a, b = table((600, 1200, 1800), (('traffic_r2.py', R2), ('traffic_r3.py', R3)), 150); must(b < .35 * a, 'not much better: %.0f and %.0f s' % (a, b))
def old(): print('\n3. the recordings of now/, 150 s'); r = table((600, 1200, 1800), (('traffic_r1.py', os.path.join(UP, 'traffic_r1.py')), ('traffic_r1_new.py', os.path.join(HERE, 'traffic_r1_new.py')), ('traffic_r2.py', R2), ('traffic_r3.py', R3)), 150, True); must(r[3] < .35 * r[2], 'not much better: %s' % r)
def _why(v):
    """what a standing car waits for: follows the cars that wait for each other to the first of them"""
    seen = {v.i}
    while True:
        if v.lag <= 0.0: return 'as recorded'
        if v.held == 3: return 'a red light'
        if v.held == 1: return 'a bus' if v.meet or v.bl else 'the player'
        if v.held != 2 or v.by is None: return 'nothing'
        v = v.by
        if v.i in seen: return 'each other'
        if v.v > .3: return 'a car that drives'
        seen.add(v.i)
def stuck():
    print('\n4. 12 minutes with the buses 10 minutes on: the cars that stand for longer than a minute at a stretch, behind their clock')
    for lab in ('1400', '1730'):
        for place in list(PLACES) + [worst(lab, False, 600, None, 150)[1]]:
            G = Game(R3, lab, place, 600.0, 600.0); place = place if isinstance(place, str) else 'E %d N %d' % (488000 + place[0] / 100, 168000 - place[1] / 100); st = {}; none = {}; why = collections.defaultdict(collections.Counter); most = 0; hist = []
            for k in range(720 * FPS):
                G.tick()
                if k % 30: continue
                now = {v.i: v for v in G.T.S['shown'].values() if v.v < .3 and v.lag > 0.0 and not v.park}
                for i in list(st):
                    if i not in now: st.pop(i); none.pop(i, None)
                for i, v in now.items():
                    st[i] = st.get(i, 0.0) + .5; r = _why(v); none[i] = none.get(i, 0.0) + .5 if r in ('nothing', 'each other', 'the player') else 0.0; most = max(most, none[i])
                    if st[i] > 60.0: why[i][r] += 1
                if k % (120 * FPS) == 0 and k: L = [v.lag for v in G.T.S['shown'].values() if v.lag > .5]; hist.append('%d' % len(L))
            C = collections.Counter(w.most_common(1)[0][0] for w in why.values()); print('   %s:%s %-16s %d cars stood for longer than a minute%s; without a bus, a light or a queue before it no car stood longer than %.1f s; late after 2, 4, 6, 8, 10 minutes: %s cars; faults %d' % (lab[:2], lab[2:], place, len(why), ': ' + ', '.join('%d for %s' % (n, q) for q, n in C.most_common()) if why else '', most, ', '.join(hist), G.T.S['fail']), flush=True)
            must(most < 60.0, 'a car stands for %.0f s for nothing' % most); must(not G.T.S['fail'], 'faults')
def strain():
    import test_r2 as TR
    print('\n5. test_r2.py with traffic_r3.py'); cars = PL.cars
    for buses in (False, True):
        print('  ' + ('with ten times as many buses as the timetable has, all out of step' if buses else 'without buses')); NB = near_buses(crowd=True) if buses else sys.modules.pop('near_buses_r1', None); rng = random.Random(31); saw = collections.Counter(); U.LOG.clear()
        def mine(which, *a, **k):
            m, lab = cars(R3, *a, **k); real = m.tick; o = [0.0, 0]
            def tick(w, p, dt, hour, night):
                if buses:
                    o[1] += 1
                    if o[1] % 1500 == 1: o[0] = rng.uniform(-1800, 1800)
                    BusActor.clock = {8.0: 28800, 17.5: 63000}.get(hour, 28800) + m.S['t'] + o[0]; NB.tick(w, p, dt)
                n = real(w, p, dt, hour, night)
                if buses: saw['pictures'] += 1; saw['with a bus near'] += bool(NB.near()); saw['cars that braked for a bus'] += sum(1 for v in m.S['shown'].values() if v.held == 1 and (v.meet or v.bl))
                return n
            m.tick = tick; return m, lab
        PL.cars = mine; TR.bad.clear()
        try: must(not TR.main(), 'test_r2 with%s buses' % ('' if buses else 'out')); print('  ' + (', '.join('%s %d' % q for q in saw.items()) if buses else '(test_r2 counts the lines in the log as faults: this one is "there is no near_buses_r1 here")'))
        finally: PL.cars = cars; sys.modules.pop('near_buses_r1', None)
def time_():
    print('\n5b. ms a picture (the script of the cars alone; near_buses_r1 has its own), four times 20 s each in turn, the middle one'); S = []
    for name, place in (('Sports Centre roundabout', at('Sports Centre')), ('Twin Bridges', at('Twin Bridges')), ('a quiet street (Ringwood)', ((700 - 3000) * 100.0, (3000 - 1400) * 100.0)), ('the bus station', at('the bus station'))):
        for lab in ('0800', '1730'):
            for off in (0.0, 900.0):
                r = {R2: [], R3: []}
                for turn in range(4):
                    for f in (R2, R3) if turn % 2 else (R3, R2):
                        G = Game(f, lab, place, off, 700.0); [G.tick() for _ in range(120)]; G.ms = []; [G.tick() for _ in range(20 * FPS)]; r[f].append(statistics.mean(G.ms))
                a, b = statistics.median(r[R2]), statistics.median(r[R3]); S.append((a, b)); print('   %-26s %s:%s, buses %2d min on, %d near: %.2f ms, now %.2f ms (%+.0f %%)' % (name, lab[:2], lab[2:], off // 60, len(G.NB.near()), a, b, (b / a - 1) * 100), flush=True)
    a, b = np.mean(S, 0); print('   on average %.2f ms, now %.2f ms: %+.1f %%' % (a, b, (b / a - 1) * 100)); must(b < 1.1 * a, 'more than a tenth slower')
def same():
    print('\n6. without near_buses_r1, or when it fails'); N = NETS(); K = np.bincount(RC.read(os.path.join(LI, 'traffic_1730.bin'))[1]['pl'], minlength=len(N.start) - 1)
    class Broken:
        def __init__(s, how, after=0): s.how = how; s.n = 0; s.after = after; s.real = near_buses('near_real')
        def tick(s, *a): s.real.tick(*a)
        def near(s):
            s.n += 1
            if s.n > s.after and s.how == 'near() raises': raise RuntimeError('made up')
            return [object()] if s.how == 'near() gives rubbish' and s.n > s.after else None if s.how == 'near() gives nothing at all' else s.real.near()
        def in_the_way(s, *a):
            if s.how == 'in_the_way() raises': raise ValueError('made up')
            return s.real.in_the_way(*a)
    for how, after in (('it is not there', 0), ('near() raises', 0), ('near() gives rubbish', 0), ('near() gives nothing at all', 0), ('in_the_way() raises', 0), ('near() raises', 600)):
        A = Game(R2, '1730', 'Twin Bridges', 600.0, 700.0, buses=False); B = Game(R3, '1730', 'Twin Bridges', 600.0, 700.0, buses=False); n = len(U.LOG); B.T.S['alone'] = False; U.LOG[:] = [q for q in U.LOG if 'do not see' not in q]
        if how != 'it is not there': sys.modules['near_buses_r1'] = Broken(how, after)
        lane = int(np.argmax(np.where(np.hypot(N.pts[N.start[:-1], 0] - A.p.loc.x, N.pts[N.start[:-1], 1] - A.p.loc.y) < 12000.0, K, 0))); mid = N.pts[(N.start[lane] + N.start[lane + 1]) // 2, :2]; home = A.p.loc; differ = 0; late = 0
        for k in range(60 * FPS):
            loc = U.Vector(float(mid[0]), float(mid[1]), 7000.0) if 600 <= k < 2400 else home; A.p.loc = loc; B.p.loc = loc
            if how != 'it is not there': BusActor.clock = B.start + B.T.S['t'] + 600.0; sys.modules['near_buses_r1'].tick(B.w, B.p, 1 / FPS)
            with contextlib.redirect_stdout(io.StringIO()): A.tick(); B.tick()
            a, b = shown(A.T), shown(B.T); late = max(late, int((a[:, 7] > .3).sum())); differ += a.shape != b.shape or not np.array_equal(a, b)
        log = [q for q in U.LOG if 'do not see' in q]; sys.modules.pop('near_buses_r1', None); print('   %s%s: %d of %d pictures differ from traffic_r2.py (he stands in the road for 30 s: up to %d cars late at once), faults %d; the log says it %d time%s: %s' % (how, ' after 10 s' if after else '', differ, k + 1, late, B.T.S['fail'], len(log), '' if len(log) == 1 else 's', log[-1] if log else '-'), flush=True)
        must(len(log) == 1 and not B.T.S['fail'], 'log or faults with "%s"' % how); must(not differ or after or how == 'in_the_way() raises' and differ < 30, 'differs with "%s"' % how)
def main():
    J = dict(same=same, step=step, ride=ride, out=out, old=old, stuck=stuck, strain=strain, time=time_); a = [q for q in sys.argv[1:] if q in J] or list(J); U.CHECK = False
    for q in a: t = time.time(); J[q](); print('   (%.0f s)' % (time.time() - t), flush=True)
    print('\nall right' if not bad else '\n%d things wrong' % len(bad)); return len(bad)
if __name__ == '__main__': sys.exit(bool(main()))
