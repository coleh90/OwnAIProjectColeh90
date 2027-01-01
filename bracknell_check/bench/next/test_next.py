"""python3 test_next.py [stops 300]     job 24: Q on every platform and at the bus stops, in the real walk_r7.py with the real scripts it calls; only Unreal and the moving players are stand-ins

table     next_train and next_bus against the raw files, at 20,000 random seconds of the day
trains    for each of the 202 trains that call at a platform: he stands there at a random time before it, presses Q and Q again; does the line name that train, is the clock then 40 s before it stands there,
          and do the boards, the railway signals, the announcer, the older trains, the cars and the light show in the next second what they would have shown if the time had simply passed?
stops     the same for so many bus stops at random times
edges     what must not happen: back in time, more than 90 minutes on, in the air, in a car, on a bus, while typing, after midnight, without moving buses, with a fault inside ...
cost      milliseconds a picture"""
import array, collections, csv, gzip, importlib.util, json, math, os, random, re, sys, tempfile, time, types
from unittest.mock import MagicMock
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); GAME = os.path.join(B, '..', 'all_scripts', 'game')
sys.path[:0] = [HERE] + [os.path.join(B, *q.split('/')) for q in ('traffic/odd', 'traffic/lights', 'traffic', 'nav', 'satnav', 'signals', 'sound', 'buses')] + [GAME]
def _load(name, path): q = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(q); sys.modules[name] = m; q.loader.exec_module(m); return m
U = _load('unreal', os.path.join(B, 'traffic', 'unreal.py')); MOCKS = {}; FAULTS = []; TEXT = []; NOW = [100.0]; clock = time.perf_counter
def _mock(n):
    if n.startswith('__'): raise AttributeError(n)
    return MOCKS.setdefault(n, MagicMock(name=n))
U.__getattr__ = _mock; U.log_warning = lambda s: U.LOG.append(str(s)); U.CHECK = False          # what no stand-in is needed for is a mock that swallows everything

# ---------------------------------------------------------------- the stand-ins
class Key:
    k = ''
    def set_editor_property(s, n, v): s.k = v
class Props:
    def __init__(s, **k): s.__dict__.update(k)
    def set_editor_property(s, n, v): setattr(s, n, v)
    def get_editor_property(s, n): return getattr(s, n)
class Player(Props):
    """the buses or trains: their hours one after the other, and from the beginning again; a new place counts from the next picture on"""
    def __init__(s, H): s.H = H; s.pos = 0.0; s.new = None
    def set_playback_position(s, q): s.new = q.time
    def play(s): pass
    def get_current_time(s): return Props(rate=Props(numerator=30, denominator=1), time=Props(frame_number=Props(value=int(s.pos * 30.0 + 1e-6))))
    def go(s, dt): s.pos = ((s.pos if s.new is None else s.new) + dt) % (len(s.H) * 3600.0); s.new = None
    def day(s): h = int(s.pos // 3600); return s.H[h] * 3600.0 + s.pos - h * 3600.0
    def put(s, t): h = int(t // 3600) % 24; h = h if h in s.H else h + 24; s.new = None; s.pos = s.H.index(h) * 3600.0 + t % 3600.0 if h in s.H else 0.0
class LevelSequenceActor(U.Actor):
    def __init__(s, label, H): super().__init__(label); s.P = Player(H)
    def get_sequence_player(s): return s.P
class Paint:
    def __init__(s): s.v = {}
    def set_scalar_parameter_value(s, n, v): s.v[n] = v
class Board:
    def __init__(s, *tags): s.tags = tags; s.m = Paint(); s.static_mesh_component = types.SimpleNamespace(get_num_materials=lambda: 1, get_material=lambda i: types.SimpleNamespace(get_name=lambda: 'MI_Board7'), create_dynamic_material_instance=lambda i: s.m)
class Signal:
    def __init__(s, name): s.tags = [name]; s.now = None
    def get_editor_property(s, n): return s.tags
    def get_component_by_class(s, c): return s
    def set_material(s, i, m): s.now = m
class PC:
    def __init__(s): s.keys = set(); s.pawn = Pawn()
    def is_input_key_down(s, k): return k.k in s.keys
    def was_input_key_just_pressed(s, k): return False
    def get_controlled_pawn(s): return s.pawn
    def get_control_rotation(s): return U.Rotator()
    def __getattr__(s, n): return MagicMock()
class Pawn:
    def __init__(s): s.at = U.Vector(0.0, 0.0, 0.0); s.name = 'pawn0'
    def get_actor_location(s): return s.at
    def set_actor_location(s, v, *a): s.at = v
    def add_actor_world_offset(s, *a): pass
    def get_name(s): return s.name
    def get_component_by_class(s, c): return None
    def get_control_rotation(s): return U.Rotator()
    def get_actor_rotation(s): return U.Rotator()
W = U.World(); PCS = PC(); BUSES = list(range(2, 25)); TRAINS = list(range(24)); TAGGED = {}
U.Key, U.LevelSequenceActor, U.MovieSceneSequencePlaybackParams = Key, LevelSequenceActor, Props; U.StaticMeshActor = type('StaticMeshActor', (U.Actor,), {})
U.SystemLibrary = types.SimpleNamespace(print_string=lambda w, s, a, b, c, secs, key: TEXT.append((NOW[0], key, s)), line_trace_single=lambda *a: None, is_valid=lambda a: True, execute_console_command=lambda *a: None)
G_ = U.GameplayStatics; G_.get_time_seconds = staticmethod(lambda w: NOW[0]); G_.get_player_controller = staticmethod(lambda w, i: PCS); G_.get_all_actors_with_tag = staticmethod(lambda w, t: TAGGED.get(t, [])); G_.spawn_sound2d = G_.spawn_sound_at_location = staticmethod(lambda *a: MagicMock()); U.get_editor_subsystem = lambda c: types.SimpleNamespace(get_game_world=lambda: W); U.load_asset = lambda p: str(p).split('_')[-1]
# the moving players and the files that say which hours they have
TMP = tempfile.mkdtemp(); PLAY = {n: LevelSequenceActor(n, H) for n, H in (('Live buses player', BUSES), ('Live trains player', TRAINS), ('Live trains player Crowthorne', TRAINS))}
def runs(**new):
    """the files next_r1 and walk_r7 read the hours from"""
    out = {}
    for n, a in PLAY.items():
        d = os.path.join(TMP, n.replace(' ', '_')); os.makedirs(d, exist_ok=True); a.P.H = new.get(n.split()[-1], TRAINS if 'trains' in n else BUSES); out[n] = os.path.join(d, 'made_in_unreal.json'); json.dump(dict(hours=['%02d' % h for h in a.P.H]), open(out[n], 'w'))
    return out
# the recordings: the three with lights, and one of the older ones for every other time of day
DATA = os.path.join(TMP, 'traffic'); os.makedirs(DATA); T_ = os.path.join(B, 'traffic')
for n, f in [('traffic_net.bin', 'odd/traffic_net_r2.bin'), ('stops.json', 'lights/stops.json')] + [('%s_%s.bin' % (k, h), 'lights/%s_%s.bin' % (k, h)) for k in ('traffic', 'lights') for h in ('0800', '1400', '1730')] + [('traffic_%s.bin' % h, 'now/traffic_1400.bin') for h in ('0430', '0540', '2020', '2135', '2210', '2345', '1127')]: os.symlink(os.path.join(T_, f), os.path.join(DATA, n))
import traffic_r2 as TR
TR.DATA = DATA; TR.KINDS_FILE = os.path.join(T_, 'unreal_drive', 'drive_kinds.json'); sys.modules['traffic_r1'] = TR
import rail_signals_fixed as RS
sys.modules['rail_signals_r1'] = RS
import walk_r7 as W7, lights_r1 as LI, next_r1 as N, bus_r2 as BUS
SKY, BOARD, RIDE, SOUND, CW, PL = W7.SKY, W7.BOARD, W7.RIDE, W7.SOUND, W7.CW, W7.PLACES
for n in ('CAR', 'RAIN', 'TOUR', 'ARRIVE', 'WINTER', 'GRASS', 'LOOK'): setattr(W7, n, None)
SOUND.R1.S['map'] = array.array('B', bytes(200 * 280 * 2)); W7.RUNS = runs(); RIDE.R1.DATA = os.path.join(os.path.dirname(W7.RUNS['Live buses player']), 'live_buses.json'); LI.DATA = DATA
PL.DATA = dict(groups=[['All', [0, 1]]], places=[dict(name='The Queen', at=[0.0, 0.0, 0.0, 0.0, 0.0]), dict(name='Quelm Park', at=[100.0, 0.0, 0.0, 0.0, 0.0])]); PL.labels = lambda: {'x'}
OLD = []; PL.after_clock = lambda w, h: OLD.append(h)          # the older trains are told here
BOARD.S['D'] = {n: json.load(open(os.path.join(HERE, 'boards7_%s.json' % n))) for n in ('martins_heron', 'bracknell')}; BOARDS = {(n, k): Board(n, k) for n in BOARD.S['D'] for k in ('north', 'south')}; TAGGED['T4Board'] = list(BOARDS.values())
SIGNALS = {n: Signal(n) for n in json.load(open(RS.FILE))['day']}; TAGGED[RS.TAG] = list(SIGNALS.values())
LOOKS = []; SKY._find = lambda w: dict(was=dict(pitch=-45.0, yaw=60.0, sun=10.0, sky=2.4, bias=.35)); SKY._apply = lambda w, A, q: LOOKS.append(dict(q)); SKY._eye = SKY._lamps = SKY._rooms = lambda *a: None
CARS = U.Actor(TR.LABEL)
for n, (path, paint, count) in sorted(TR.comp_names().items()): CARS._comps.append(U.InstancedStaticMeshComponent('TR_' + n, path.split('/')[-1], 'MI_House_cr_paint_' + paint if paint else None, count))
U.ACTORS.extend([CARS, *PLAY.values()]); STEP = []; tick0 = TR.tick
def cars(w, p, dt, hour, night): r = tick0(w, p, dt, hour, night); STEP.append(LI.in_step(w, TR, RIDE._clock, dt)); return r          # as job 30 puts it into walk_r7
TR.tick = cars; START = {'0430': 16200, '0540': 20400, '0800': 28800, '1127': 41228, '1400': 50400, '1730': 63000, '2020': 73200, '2135': 77700, '2210': 79800, '2345': 85500}
SPOKEN = []; SOUND._pa_play = lambda w, f=SOUND._pa_play: (SPOKEN.extend((NOW[0], q[2], q[1]) for q in SOUND.S['paq'] if q[0] <= SOUND.S['now']), f(w))
PLAIN = PL.tick, PL.lines, PL._draw, PL._go; N.wrap(PL); N.wrap(PL)

# ---------------------------------------------------------------- the raw truth
hms = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8]); hm = lambda t: '%02d:%02d' % (t // 3600 % 24, t // 60 % 60); DAY = 86400.0
SOUND._data(); CALL = collections.defaultdict(list)          # (station, side) -> [(stands from, leaves, where to, platform)]: when from the file that moves the trains, where to and the platform from the boards
for q in SOUND.S['data']['trn']:
    for a, b in q['stops']:
        x = SOUND._at(q, a + 3, q['W'][1])[0]; st = 'crowthorne' if q['typ'] == '165' else 'martins_heron' if x > 0 else 'bracknell'; side = dict(U='north', D='south', G='east', R='west')[q['name'][0]]
        to = next(t['dest'] for t in BOARD.S['D'][st]['trains'][side] if t['s'] % DAY == b % DAY) if st in BOARD.S['D'] else dict(G='Guildford', R='Reading')[q['name'][0]]; CALL[st, side].append((a, b, to, 1 if side in ('north', 'east') else 2, q))
ROWS = list(csv.DictReader(gzip.open(os.path.join(B, 'buses', 'times_at_stops.csv.gz'), 'rt'))); BUS.load(); WHERE = BUS.X['stops']; CALLS = collections.defaultdict(list); last = {}; key = lambda r: (r['route'], r['table'], r['journey']); JOB25 = collections.defaultdict(lambda: collections.defaultdict(list)); FRONT = {}
for r in csv.DictReader(gzip.open(os.path.join(B, 'buses', 'weekend', 'times_monday.csv.gz'), 'rt')): r['route'] in ('4', '4a') and JOB25[key(r)][r['stop']].append(r['leaves'])
for r in ROWS: last[key(r)] = r; r['route'] == '4' and FRONT.setdefault(key(r), []).append((r['stop'], r['published_leave']))
for k, L in FRONT.items(): FRONT[k], = {j[0] for j, D in JOB25.items() if all(t in D.get(s, ()) for s, t in L)}          # the recorded table has 4 for the 4a as well: which of the two it is, by job 25's table, not by the words of make_next.py
for r in ROWS:
    if r['stops_here'] == '1' and not (r is last[key(r)] and r['stop'].startswith(('Bracknell Bus Station', 'Bracknell High Street'))): CALLS[r['stop']].append((hms(r['arrives']), hms(r['leaves']), FRONT.get(key(r), r['route'])))
first = lambda L, now: min(L, key=lambda q: (q[1] - now) % DAY)          # who leaves next
SPEAK = json.load(open(os.path.join(B, 'sound', 'sound2', 'speakers.json')))
def put(name, ok, what=''): FAULTS.extend([] if ok else [name]); print('%-64s %-5s %s' % (name, 'ok' if ok else 'FAULT', what)); sys.stdout.flush()

# ---------------------------------------------------------------- the game
def picture(dt=1 / 60):
    NOW[0] += dt; [a.P.go(dt) for a in PLAY.values()]; W7._tick(dt)
    if W7.S.get('bad'): raise RuntimeError('walk_r7: %s' % U.LOG[-1:])
def run(secs, dt=1 / 60): [picture(dt) for _ in range(max(1, round(secs / dt)))]
def press(k, hold=.1): PCS.keys.add(k); run(hold); PCS.keys.discard(k); picture()
def begin(at, t, new=True):
    """a new game: he stands at 'at' and it is second t of the day"""
    if new: PCS.pawn.name += '0' if len(PCS.pawn.name) < 40 else ''; PCS.pawn.name = PCS.pawn.name if len(PCS.pawn.name) < 40 else 'p%d' % random.randrange(10 ** 9); PCS.keys.clear(); N.S.update(off=False, hint=False, stood=0.0, what=None, left=0.0); U.LOG.clear(); CW.reset()
    PCS.pawn.at = U.Vector(*at); W7._tick(1 / 60); run(1.2); [a.P.put(t) for a in PLAY.values()]; TEXT.clear(); run(.2)
def shown(): return next((s for t, k, s in reversed(TEXT) if k == 'walknext'), '')
def now(): return PLAY['Live buses player'].P.day() % DAY
def off(a, b): return (a - b + DAY / 2) % DAY - DAY / 2
def world_is_right(t, tell):
    """does everything that has a clock show second t of the day?"""
    bad = []
    for n, a in PLAY.items(): abs(off(a.P.day(), t)) < .2 or bad.append('%s at %s' % (n, hm(a.P.day())))
    for (st, side), b in BOARDS.items():
        d = t % DAY + (DAY if t % DAY < 14400 else 0); q = next((q for q in BOARD.S['D'][st]['trains'][side] if q['s'] + 25 > d), None); v = b.m.v
        if v.get('First') != (q['row'] if q else -1) or abs(off(v.get('Clock', -1e9), t)) > 1.3: bad.append('board %s %s %s' % (st, side, v))
    for n, s in SIGNALS.items():
        T, C = RS.S['day'][n]; want = {'R': 'red', 'Y': 'yellow', 'G': 'green'}[C[max(0, sum(a <= t % DAY for a in T) - 1)]]
        if s.now != want and not any(abs(a - t % DAY) < .3 for a in T): bad.append('signal %s %s, not %s' % (n, s.now, want))
    c = SOUND.S['clk']; c is not None and abs(off(c, t)) < .4 or bad.append('sound %s' % c)
    hour = t / 3600 % 24; lab = TR.label_for(hour); long = (LI.load(lab) or TR.S['veh'])['T']; f = (off(t, START[lab]) - TR.S['t'] + long / 2) % long - long / 2
    if TR.S['label'] != lab: bad.append('cars of %s' % TR.S['label'])
    elif abs(f) > .1: bad.append('cars %.1f s behind' % f)
    e, a = SKY.sun(hour); g = SKY.S['goal']; e += (45.0 - SKY.sun(14.0)[0]) * max(0.0, 1.0 - abs(hour - 14.0) / 2.0) if SKY.S['i'] == 0 else 0.0; abs(g['h'] - e) < .02 and OLD and abs(off(OLD[-1] * 3600, t)) < 2.0 or bad.append('light %.2f, older trains %s' % (g['h'] - e, OLD[-1:]))
    if TR.S['fail'] or U.LOG: bad.append('faults %s %s' % (TR.S['fail'], U.LOG[:2]))
    if bad: tell.append(bad)
    return not bad

def table(n=20000):
    q = random.Random(1); bad = []; names = sorted(CALLS); keys = sorted(CALL)
    for _ in range(n):
        t = q.uniform(0, 90000) if q.random() < .8 else float(q.choice(ROWS)['leaves'][:2]) * 3600; k = q.choice(keys); w = first(CALL[k], t % DAY); r = N.next_train(*k, t)
        if (r['comes'], r['leaves'], r['to'], r['plat']) != (w[0] % DAY, w[1] % DAY, w[2], w[3]) or abs(off(t + r['wait'], w[0])) > 1e-3: bad.append((k, t, r, w[:4]))
        s = q.choice(names); w = first(CALLS[s], t % DAY); r = N.next_bus(s, t)
        if r['leaves'] != w[1] % DAY or abs(off(t + r['wait'], r['comes'])) > 1e-3 or (r['comes'], r['leaves'], r['route']) not in {(a % DAY, b % DAY, c) for a, b, c in CALLS[s]}: bad.append((s, t, r, w))
    put('next_train and next_bus at %d random seconds' % n, not bad and N.next_train('nowhere', 'north', 0.0) is None and N.next_bus('nowhere', 0.0) is None, '%d wrong %s; %d platforms with %d trains, %d stops with %d buses' % (len(bad), bad[:1], len(CALL), sum(map(len, CALL.values())), len(CALLS), sum(map(len, CALLS.values()))))
def on_platform(q, k):
    """a place on platform k: under one of its loudspeakers and a step to the side; at Crowthorne beside the standing train"""
    g = {('bracknell', 'north'): 'br1', ('bracknell', 'south'): 'br2', ('martins_heron', 'north'): 'mh1', ('martins_heron', 'south'): 'mh2'}.get(k)
    if g: x, y, z = q.choice(SPEAK[g]); a = CALL[k][0]; r = SOUND._at(a[4], a[0] + 5, a[4]['W'][1])[2]; return x + q.uniform(-90, 90), y + q.uniform(-90, 90), z - 485.0 + 257.0
    a = CALL[k][0]; P = [SOUND._at(a[4], a[0] + 5, w) for w in a[4]['W']]; f, r = P[0], P[2]; d = math.dist(f[:2], r[:2]); u = q.uniform(0, 1); s = q.uniform(180, 420); return r[0] + (f[0] - r[0]) * u + (f[1] - r[1]) / d * s, r[1] + (f[1] - r[1]) * u - (f[0] - r[0]) / d * s, P[1][2] + 257.0
def two(at, t, q, want, before, words, tell):
    """Q, a moment, Q: the right line and the right second?  Returns whether everything was right"""
    begin(at, t); press('Q'); s = shown(); bad = []
    if not all(x in s for x in words) or not s.endswith('Q again skips the wait'): bad.append('the line: %r, wanted %s' % (s, words))
    run(q.uniform(.1, 5.3)); OLD.clear(); N0 = NOW[0]; PCS.keys.add('Q'); picture(); PCS.keys.discard('Q'); goal = (want - before) % DAY; run(1.25); gone = NOW[0] - N0
    if abs(off(now(), goal + gone)) > .15: bad.append('the clock is %s, not %s' % (hm(now()), hm(goal)))
    if off(now(), t) < 0: bad.append('back in time')
    if not bad and not world_is_right(now(), bad): pass
    if bad: tell.append((words, hm(t), bad))
    return not bad
def trains():
    q = random.Random(2); tell = []; n = 0; late = 0; said = [0, 0]; t0 = clock()
    for k, L in sorted(CALL.items()):
        for a, b, to, plat, run_ in L:
            before = max((off(b2, b) for a2, b2, *_ in L if off(b2, b) < 0), default=-DAY); lo, hi = max(before + 1.0, a - b - 40.0 - 5390.0), a - b - 48.0          # after the train before it has left, at most an hour and a half before, and not so late that the moment passes between the two Q
            if 3600 <= (a - 40) % DAY < 7200:          # the buses' day ends at one o'clock, and their clock is everybody's: he is told, but nothing moves
                late += 1; t = q.uniform(60, 3500); begin(on_platform(q, k), t); press('Q'); s1 = shown(); run(1.0); press('Q'); run(.3); first(L, t)[1] == b and ('again' in s1 or hm(b) not in s1 or abs(off(now(), t)) > 5.0) and tell.append((k, hm(b), hm(t), s1)); continue
            t = (b + q.uniform(lo, hi)) % DAY; n += 1
            ok = two(on_platform(q, k), t, q, a, 40.0, [to, 'platform %d' % plat, hm(b)], tell)
            if ok and k[0] != 'crowthorne' and n % 6 == 0:          # wait for it: the announcer calls it, and at the second it was said to come it stands there
                SPOKEN.clear(); run(17.0, 1 / 30); G = {'bracknell': 'br', 'martins_heron': 'mh'}[k[0]] + str(plat); said[0] += 1; mine = [x for _, g, x in SPOKEN if g == G]; said[1] += 'appr%d' % plat in mine and any(re.match('[ud]%02d%02d' % (b // 3600 % 24, b // 60 % 60), x) for x in mine)
    put('the %d trains: Q, Q, and everything that has a clock' % (n + late), not tell and said[0] == said[1], '%d wrong %s; %d skipped to, %d after one o\'clock at night only told; announced on the right platform %d of %d; %.0f s of computing' % (len(tell), tell[:2], n, late, said[1], said[0], clock() - t0))
def stops(count):
    q = random.Random(3); tell = []; names = sorted(CALLS); n = none = 0; t0 = clock(); done = collections.Counter()
    while n < count:
        s = q.choice(names); t = q.uniform(18000, DAY - 1); e, f = WHERE[s]['east'], WHERE[s]['north']; a, d = q.uniform(0, 2 * math.pi), 7.9 * math.sqrt(q.random()); x, y = (e - 488000) * 100 + 100 * d * math.cos(a), (168000 - f) * 100 + 100 * d * math.sin(a)
        near = sorted((math.hypot((WHERE[k]['east'] - 488000) * 100 - x, (168000 - WHERE[k]['north']) * 100 - y), k) for k in names); near = [k for m, k in near if m <= 800.0]
        k = next((k for k in near if (first(CALLS[k], t)[1] - t) % DAY - (first(CALLS[k], t)[1] - first(CALLS[k], t)[0]) - 25 <= 5400), near[0]); a, b, route = first(CALLS[k], t); w = (b - t) % DAY - (b - a)
        if 26.0 < w < 33.0: continue          # the moment may pass between the two Q: that case stands below
        n += 1
        if 26.0 < w <= 5424.0: done['skipped'] += 1; two((x, y, 8000.0), t, q, a, 25.0, ['Next bus: %s to ' % route if sum((z[1] - t) % DAY == (b - t) % DAY for z in CALLS[k]) == 1 else 'Next bus: ', hm(b)], tell); continue
        begin((x, y, 8000.0), t); press('Q'); s1 = shown(); run(1.0); press('Q'); run(.5); done['too soon' if w <= 26.0 else 'too far'] += 1          # comes too soon or too late: told, but nothing moves
        if 'again' in s1 or hm(b) not in s1 or abs(off(now(), t)) > 5.0: tell.append((k, hm(t), s1, now() - t))
    put('%d stops at random times' % count, not tell, '%d wrong %s; %s; %.0f s of computing' % (len(tell), tell[:2], dict(done), clock() - t0))

def edges():
    q = random.Random(4); P1 = on_platform(q, ('bracknell', 'north')); T = 36000.0; nothing = lambda: not shown() and abs(off(now(), T)) < 9.0
    def at_ten(at=P1, t=T): begin(at, t); return at
    # where the platforms are
    inside = [N.platform(*on_platform(q, k)) == k for k in CALL for _ in range(500)]; wrong = []
    for p in N.load()['platforms']:          # all over them, also where the track bends
        for _ in range(5000): i = q.randrange(len(p['line']) - 3); a, b = p['line'][i], p['line'][i + 3]; u = q.uniform(.02, .98); d = math.dist(a[:2], b[:2]); s = q.uniform(150, 850); inside.append(N.platform(a[0] + (b[0] - a[0]) * u + (b[1] - a[1]) / d * s, a[1] + (b[1] - a[1]) * u - (b[0] - a[0]) / d * s, a[2] + (b[2] - a[2]) * u + 92.0 + 165.0) == (p['station'], p['side']))
    for g, k in (('br1', 'bracknell'), ('br2', 'bracknell'), ('mh1', 'martins_heron'), ('mh2', 'martins_heron')):
        for x, y, z in SPEAK[g]:
            r = z - 485.0; m = N.platform(x, y, r + 257.0); s = -1 if g.endswith('1') else 1
            for what, u in (('on the bridge over it', (x, y, r + 850.0)), ('under it', (x, y, r - 150.0)), ('12 m behind it', (x + 120 * -s * -1 * .3, y + s * 1200.0, r + 257.0))): N.platform(*u) and wrong.append((g, what))
    PLS = json.load(open(os.path.join(B, 'satnav', 'places.json'))); PLS = PLS if isinstance(PLS, list) else PLS['places']; spots = {p['name']: N.platform((p['east'] - 488000) * 100, (168000 - p['north']) * 100, {'B': 7525.0, 'M': 7400.0, 'C': 7625.0}[p['name'][0]] + 257.0) for p in PLS if 'platform' in p['name']}
    put('where the platforms are', all(inside) and not wrong and spots == {'Bracknell station, platform 1': ('bracknell', 'north'), 'Bracknell station, platform 2': ('bracknell', 'south'), 'Martins Heron station, platform 1': ('martins_heron', 'north'), 'Martins Heron station, platform 2': ('martins_heron', 'south'), 'Crowthorne station, the platform': ('crowthorne', 'east')}, '%d of %d places on them found; on the bridge, under them or 12 m behind: %d taken for a platform; the five places of the list: %s' % (sum(inside), len(inside), len(wrong), 'right' if len(set(spots.values())) == 5 else spots))
    at_ten((P1[0], P1[1] + 100000.0, P1[2])); press('Q'); run(.3); press('Q'); run(.5); put('a kilometre from any platform or stop: nothing', nothing(), repr(shown()))
    s = WHERE['Crownwood Shops (N-bound)']; x, y = (s['east'] - 488000) * 100, (168000 - s['north']) * 100; at_ten((x - 850.0, y, 8800.0)); press('Q'); a = shown(); at_ten((x - 750.0, y, 8800.0)); press('Q'); put('8.5 m from a stop: nothing; 7.5 m: the next bus', not a and shown().startswith('Next bus: 172 to Bracknell Bus Station'), repr(shown()))
    at_ten(); press('Q'); run(6.3); press('Q'); t = now(); run(.3); a = abs(off(now(), T)) < 9.0; press('Q'); run(.3); put('the second Q after more than 6 s only asks again, the third one skips', a and off(now(), T) > 60.0, hm(now()))
    at_ten(); PCS.keys.add('Q'); run(8.0); PCS.keys.discard('Q'); put('Q held down for 8 s asks once', abs(off(now(), T + 8.0)) < 1.0 and sum(k == 'walknext' and 'Next' in s for _, k, s in TEXT) == 1)
    a, b, to, plat, _ = first(CALL['bracknell', 'north'], T)
    begin(P1, a - 30.0); press('Q'); s1 = shown(); run(.5); press('Q'); run(.5); put('it comes in 30 s: told, nothing skipped', 'again' not in s1 and abs(off(now(), a - 30.0)) < 3.0, s1)
    begin(P1, a + 10.0); press('Q'); s1 = shown(); run(.5); press('Q'); run(.5); put('it stands there: told, nothing skipped', s1.endswith('it is here') and abs(off(now(), a + 10.0)) < 3.0, s1)
    begin(P1, a - 41.6); press('Q'); run(3.0); press('Q'); run(.5); put('between the two Q the moment has passed: not back', off(now(), a - 41.6) > 3.0, '%.1f s after the first Q' % off(now(), a - 41.6))
    # the longest skips there are
    n, a = next((n, b[0]) for n, L in sorted(CALLS.items()) for a, b in zip(sorted(L), sorted(L)[1:]) if a[1] > 25000 and b[0] - a[1] > 5500 and len(N.stops((WHERE[n]['east'] - 488000) * 100, (168000 - WHERE[n]['north']) * 100)) == 1); P3 = ((WHERE[n]['east'] - 488000) * 100, (168000 - WHERE[n]['north']) * 100, 8000.0); r = []
    for more in (-1.0, 20.0): begin(P3, a - 25.0 - 5400.0 - more); press('Q', .05); s1 = shown(); press('Q', .05); run(.5); r.append((s1, off(now(), a - 25.0)))
    put('90 minutes on: yes; 90 minutes and 20 s: no', 'again' in r[0][0] and abs(r[0][1]) < 1.2 and 'Next' in r[1][0] and 'again' not in r[1][0] and r[1][1] < -5400.0, '%s: %s' % (n, r))
    # at night
    D = next(z for z in CALL['bracknell', 'south'] if 900 < z[1] < 1500); P2 = on_platform(q, ('bracknell', 'south')); tell = []; begin(P2, DAY - 600.0); press('Q'); s1 = shown(); OLD.clear(); press('Q'); run(1.3); w1 = world_is_right(now(), tell); put('over midnight: the buses go on with hour 24, the trains with 00', 'again' in s1 and w1 and abs(off(now(), D[0] - 40.0)) < 2.0 and PLAY['Live buses player'].P.day() > DAY, '%s | buses %s of hour %d, trains %s %s' % (s1, hm(now()), PLAY['Live buses player'].P.day() // 3600, hm(PLAY['Live trains player'].P.day()), tell))
    E = max(CALL['bracknell', 'south'], key=lambda z: z[1] % DAY if z[1] % DAY < 7200 else 0); begin(P2, E[1] - 1500.0); PLAY['Live buses player'].P.put(E[1] - 1500.0); run(.2); s0 = now(); press('Q'); s1 = shown(); press('Q'); run(.4); put('the last train at %s: no buses at that hour, so the clock cannot go there: told, nothing skipped' % hm(E[1]), 'again' not in s1 and abs(off(now(), s0)) < 3.0, s1)
    begin(P1, 7500.0); press('Q'); s1 = shown(); press('Q'); run(.3); put('three o\'clock in the morning: told, nothing skipped', 'again' not in s1 and abs(off(now(), 7500.0)) < 3.0, s1)
    # the light: as it was built at two o'clock, the true sun's from four; no big swing from one skip to the next
    SKY.S['i'] = 0; L = [N._light(SKY, 12.0 + i / 6) for i in range(37)]; J = max(max(abs(b['pitch'] - a['pitch']), abs(SKY._turn(a['yaw'], b['yaw'])), 10 * abs(b['bias'] - a['bias'])) for a, b in zip(L, L[1:])); T0 = max(abs(b - a) for a, b in zip(SKY.sun(13.9), SKY.sun(13.9 + 1 / 6))); A_ = SKY._look(SKY.S['a'], 0); f = lambda q, h: abs(-q['pitch'] - SKY.sun(h)[0]) < 1e-6
    put('the light is as built at two, the true one from four, and moves gently', all(abs(L[12][k] - A_[k]) < 1e-6 for k in A_) and f(L[24], 16.0) and f(L[0], 12.0) and f(L[36], 18.0) and J < 20.0, 'at most %.1f degrees in ten minutes; the true sun %.1f' % (J, T0))
    # where Q belongs to something else
    at_ten(); W7.S['fly'] = True; press('Q'); run(.2); press('Q'); run(.2); a = nothing(); W7.S['fly'] = False; put('in the air Q is "down"', a)
    at_ten(); W7.CAR = types.SimpleNamespace(S=dict(car=dict(v=0.0)), tick=lambda *a: True, reset=lambda: None); press('Q'); a = nothing(); W7.CAR.S['car'] = None; press('Q'); b_ = shown(); W7.CAR = None; put('in a car: nothing; got out: it works', a and b_.startswith('Next train'), b_)
    at_ten(); RIDE.S['bus'] = object(); RIDE.S['kind'] = 'bus'; t_ = RIDE.tick; W7.RIDE.tick = lambda *a: True; press('Q'); a = nothing(); W7.RIDE.tick = t_; RIDE.S['bus'] = None; put('on a bus: nothing', a)
    at_ten(); press('Tab'); o = PL.S['open']; [press(k) for k in ('Q', 'U', 'E')]; press('Q'); f = PL.S['find']; [press('Tab') for _ in range(3) if PL.S['open']]; put('typing "que" in the list of places is no question', o and nothing() and f.lower().startswith('que'), f); press('Q'); put('   .. and once it is closed it is', shown().startswith('Next train'), shown())
    # what T and a new game do after a skip
    at_ten(); press('Q'); press('Q'); run(1.0); a = CW.hour(); press('T'); run(1.0); h = SKY.TIMES[SKY.S['i']][1]; put('T after a skip: everything at the time of T', a is not None and CW.hour() is None and abs(off(now(), h * 3600)) < 3.0 and TR.S['label'] == TR.label_for(h), '%s, cars of %s' % (hm(now()), TR.S['label'])); SKY.S['i'] = 0
    begin(P1, T); TEXT.clear(); run(7.0); a = [s for _, k, s in TEXT if k == 'walknext']; run(10.0); b_ = [s for _, k, s in TEXT if k == 'walknext']; NOW[0] = 5.0; PCS.pawn.name = 'again'; run(1.5); TEXT.clear(); run(8.0); c_ = [s for _, k, s in TEXT if k == 'walknext']; put('who only stands there is told of Q once a game', len(a) == 1 and a == b_ == c_, repr(a[:1]))
    PLAY['Live buses player']._label = 'gone'; RIDE.X['clock'] = None; at_ten(); press('Q'); run(.2); press('Q'); a = not shown() and not U.LOG; PLAY['Live buses player']._label = 'Live buses player'; RIDE.X['clock'] = None; put('a map without moving buses: nothing, and no warning', a, str(U.LOG[:1]))
    at_ten(); W7.RUNS = runs(player=[h for h in TRAINS if h != 10]); PLAY['Live buses player'].P.H = BUSES; json.dump(dict(hours=['%02d' % h for h in BUSES]), open(W7.RUNS['Live buses player'], 'w')); [a.P.put(T + 120.0) for a in PLAY.values()]; press('Q'); s1 = shown(); press('Q'); run(.3); a = abs(off(now(), T + 120.0)) < 3.0; W7.RUNS = runs(); put('the trains have no hour 10: told, nothing skipped', 'Next train' in s1 and 'again' not in s1 and a, s1)
    import choose_r1 as CH          # job 23's list of places for the car sits on the same function
    CARX = types.SimpleNamespace(S=dict(car=None)); r = []
    for order in ((lambda: CH.wrap(PL, CARX), lambda: N.wrap(PL)), (lambda: N.wrap(PL), lambda: CH.wrap(PL, CARX))):
        n = []; PL.tick, PL.lines, PL._draw, PL._go = lambda *a: (n.append(1), PLAIN[0](*a))[1], *PLAIN[1:]; [f() for f in order * 2]; at_ten(); n.clear(); t0 = NOW[0]; press('Q'); s1 = shown(); press('Q'); run(.5); r.append(len(n) == round((NOW[0] - t0) * 60) and 'again' in s1 and off(now(), T) > 60.0 and not U.LOG)
    PL.tick, PL.lines, PL._draw, PL._go = PLAIN; N.wrap(PL); put('together with job 23, whichever is put on first: the game asks its own list once a picture, Q works', r == [True, True], r)
    at_ten(); c = W7.clock; W7.clock = lambda w, h: 1 / 0; press('Q'); press('Q'); run(.5); W7.clock = c; a = len(U.LOG) == 1 and N.S['off']; press('Q'); put('a fault inside: one warning, then it is off and the game goes on', a and len(U.LOG) == 1 and not any(l.startswith('Q ') for l in PL.lines()), str(U.LOG[:1])); N.S['off'] = False; put('the list of the key H names Q', any(l.startswith('Q ') for l in PL.lines()), PL.lines()[-1])
def cost():
    import gc
    at = on_platform(random.Random(5), ('bracknell', 'north')); begin(at, 36000.0); gc.collect(); gc.freeze(); G = vars(W7); p = PCS.pawn; out = []
    for what, place, hint in (('on a platform', at, True), ('on a platform, before the hint', at, False), ('in the forest', (5e6, 5e6, 9000.0), False)):
        p.at = U.Vector(*place); ms = []
        for i in range(20000): N.S.update(hint=hint, stood=0.0); NOW[0] += 1 / 60; a = clock(); N.tick(W, PCS, p, 1 / 60, G); ms.append((clock() - a) * 1e3)
        ms.sort(); out.append('%s %.4f on average, 99 in 100 under %.4f, worst %.3f' % (what, sum(ms) / len(ms), ms[19800], ms[-1]))
    p.at = U.Vector(*at); a = []; b = []
    for i in range(60): [x.P.put(36000.0) for x in PLAY.values()]; N.S.update(left=0.0, down=False); PCS.keys.add('Q'); t = clock(); N.tick(W, PCS, p, 1 / 60, G); a.append((clock() - t) * 1e3); N.S['down'] = False; t = clock(); N.tick(W, PCS, p, 1 / 60, G); b.append((clock() - t) * 1e3); PCS.keys.discard('Q'); run(.05)
    e = []
    for i in range(10): t = clock(); N._skip(W, G, 45000.0 if i % 2 else 36000.0); e.append((clock() - t) * 1e3)          # 10:00 and 12:30 have different recordings of the cars
    t = clock(); N.S['data'] = None; N.load(); c = (clock() - t) * 1e3; print('cost (ms a picture): %s;  the first Q %.2f, the second %.2f, or %.0f if it leads to another recording of the cars (without what Unreal needs to move buses and trains);  reading next_times.json %.1f, once' % (';  '.join(out), sorted(a)[30], sorted(b)[30], sorted(e)[5], c))
if __name__ == '__main__':
    table(); trains(); stops(int(sys.argv[1]) if len(sys.argv) > 1 else 300); edges(); cost(); print('\n' + ('all right' if not FAULTS else '%d FAULTS: %s' % (len(FAULTS), FAULTS))); sys.exit(bool(FAULTS))
