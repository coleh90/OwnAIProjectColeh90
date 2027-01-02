"""Tests bus_voice_r1.py (job 35): 200 rides at random over all routes, both ways, in the game's own sound script (../../sound/sound_r2.py with the two lines of RESULTS.md put in) on a stand-in for Unreal.

    python3 test_bus_voice.py [rides 200] [seed 1]

The bus drives as in the recording that moves it in the game; when it stands is asked of sound_r2 itself (_stands), the stops and routes come from the timetable.  He gets on while the doors are open, rides
one to eight stops or to the end, and gets off; one ride in five he gets off in the middle of a sentence."""
import collections, json, math, os, random, sys, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); BENCH = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE]
NOW = [0.0]; DAY = [0.0]; LOG = []; WARN = []; CALLS = collections.Counter()
class Vector:
    def __init__(s, x=0.0, y=0.0, z=0.0): s.x, s.y, s.z = float(x), float(y), float(z)
class Rotator:
    def __init__(s, roll=0.0, pitch=0.0, yaw=0.0): s.roll, s.pitch, s.yaw = float(roll), float(pitch), float(yaw)
class Comp:
    """an AudioComponent"""
    def __init__(s, a, vol, pitch, loc): assert 0 < vol <= 1.0001 and .39 < pitch < 2.01; s.name, s.vol, s.t, s.day, s.loc, s.gone, s.lpf = a.name, vol, NOW[0], DAY[0], loc, None, 0.0; LOG.append(s)
    def set_volume_multiplier(s, v): assert 0 < v <= 1.0001; s.vol = v
    def set_pitch_multiplier(s, v): assert .39 < v < 2.01
    def set_world_location(s, l, a, b): assert isinstance(l, Vector); s.loc = l
    def set_low_pass_filter_enabled(s, b): s.lpfon = b
    def set_low_pass_filter_frequency(s, f): s.lpf = f
    def fade_out(s, secs, to): assert secs > 0 and to == 0.0; s.gone = NOW[0]
    def stop(s): s.gone = NOW[0]
    def destroy_component(s, c): s.gone = NOW[0] if s.gone is None else s.gone
class Asset:
    def __init__(s, name): s.name = name
def spawn2d(w, a, v, p, start, conc, persist, auto): CALLS['2d'] += 1; return Comp(a, v, p, None)
def spawn_at(w, a, l, r, v, p, start, att, conc, auto): assert isinstance(l, Vector); CALLS['at'] += 1; return Comp(a, v, p, l)
HAVE = set()
def load_asset(path): n = path.rsplit('/', 1)[1]; CALLS['load'] += 1; return Asset(n[3:]) if n == 'T5_direction' or n[3:] in HAVE else None
U = types.ModuleType('unreal'); U.Vector, U.Rotator = Vector, Rotator; U.load_asset = load_asset; U.log_warning = WARN.append
U.GameplayStatics = types.SimpleNamespace(spawn_sound2d=spawn2d, spawn_sound_at_location=spawn_at); U.SystemLibrary = types.SimpleNamespace(line_trace_single=lambda *a: None, print_string=lambda *a: None, is_valid=lambda a: type(a) is not Gone); U.TraceTypeQuery = types.SimpleNamespace(TRACE_TYPE_QUERY1=1); U.DrawDebugTrace = types.SimpleNamespace(NONE=0); sys.modules['unreal'] = U
R1 = types.ModuleType('sound_r1'); R1.DEST = '/Game/Sound'; R1.S = dict(on=True, c={}, v={}); R1.LOUD = 1.0; R1._here = lambda x, y: (.3, .3); R1.tick = lambda *a: None; R1.forget = lambda: None; sys.modules['sound_r1'] = R1
RIDE = types.ModuleType('ride_r1'); RIDE.S = dict(bus=None, kind='lion', seat=0, v=0.0, bell=False, mesh=''); RIDE.OUTSIDE = (-900.0, 0.0, 400.0, 'outside'); SEATS = {'low': (380.0, -98.0, 157.5, 'downstairs, by the window'), 'up': (772.0, -95.5, 360.0, 'upstairs, front seat')}; RIDE._seats = lambda: (SEATS['low'], SEATS['up'], RIDE.OUTSIDE); sys.modules['ride_r1'] = RIDE
RIDE2 = types.ModuleType('ride_r2'); RIDE2._clock = lambda w: DAY[0]; RIDE2._number = lambda b: b.number; sys.modules['ride_r2'] = RIDE2
import bus_voice_r1 as BV
def sound_script():
    f = os.path.join(BENCH, 'sound', 'sound_r2.py'); t = open(f, encoding='utf-8').read()
    for a, b in (("import sound_r1 as R1\n", "import sound_r1 as R1\nimport bus_voice_r1 as BV\n"), ("    if S['t'] < STEP: return\n", "    BV.tick(sys.modules[__name__], w, own, dt)\n    if S['t'] < STEP: return\n")): assert t.count(a) == 1, a; t = t.replace(a, b)
    m = types.ModuleType('sound_r2'); m.__file__ = f; sys.modules['sound_r2'] = m; exec(compile(t, f, 'exec'), m.__dict__); return m
R = sound_script(); J = BV._load(); HAVE |= {k for k in json.load(open(os.path.join(BENCH, 'sound', 'sound2', 'levels.json')))} | {'bv_%04d' % i for i in range(len(J['pieces']))}; TEXT = [p[0] for p in J['pieces']]; SEC = [p[1] for p in J['pieces']]
sys.argv = [sys.argv[0]] + sys.argv[1:]; import make_bus_voice as MK, words as WO
class Bus:
    def __init__(s, number): s.number = number; s.at = (0.0, 0.0, 0.0); s.yaw = 0.0
    def get_actor_location(s): return Vector(*s.at)
    def get_actor_rotation(s): return Rotator(0.0, 0.0, s.yaw)
class Gone:
    """a bus that Unreal has taken away: its journey is over, or T has sent the buses to another time"""
    def __getattribute__(s, n): raise Exception('this bus is not there any more')
class Him:
    def __init__(s): s.p = Vector(); s.yaw = 0.0
    def get_actor_location(s): return s.p
    def get_control_rotation(s): return Rotator(0.0, 0.0, s.yaw)
WORLD = types.SimpleNamespace(get_path_name=lambda: '/Memory/Town')
def ride(q, day, P, C, S, seg, first, off, number, burst):
    """from the open doors at call `first` to call `off`; burst: he gets off in the middle of a sentence on the way -> sentences heard, stands, second of getting off, how it ended"""
    bus = Bus(number); him = Him(); deck = q.choice(('low', 'up')); RIDE.S.update(bus=None, kind=q.choice(('lion', 'redd') if deck == 'up' else ('lion', 'redd', 'south', 'brack', 'x94')), seat=0 if deck == 'low' else 1); h, k = seg[first]; t = S[first][0] + MK.OPEN + q.uniform(.2, max(.3, S[first][1] - S[first][0] - 5.0)); end = S[off][0] + 3.0; dt = 1 / 20.0; del LOG[:]; DAY[0] = t - .5; stands = {}; left = None; swing = q.uniform(0, 6.28); loud = []; near = None
    def track(t):          # the piece of the recording he is in: that of the stop he drives to, or else of the one he comes from
        n = next((i for i in range(first, off + 1) if S[i] and seg[i] and S[i][1] >= t), off)
        for i in [n] + list(range(n - 1, first - 1, -1)) + list(range(n + 1, off + 1)):
            if seg[i]:
                z = day.hour(seg[i][0])[seg[i][1]]
                if z[0] <= t < z[0] + z[1] - 1: return z
    while DAY[0] < end:
        DAY[0] += dt; NOW[0] += dt; T = track(DAY[0])
        if T:
            i = int(DAY[0]) - T[0]; f = DAY[0] - int(DAY[0]); x, y = (T[2][i] + (T[2][i + 1] - T[2][i]) * f) * 25.0, (T[3][i] + (T[3][i + 1] - T[3][i]) * f) * 25.0
            if math.hypot(x - bus.at[0], y - bus.at[1]) > 5: bus.yaw = math.degrees(math.atan2(y - bus.at[1], x - bus.at[0]))
            bus.at = (x, y, 7000.0)
        a = math.radians(bus.yaw); s = SEATS[deck]; him.p = Vector(bus.at[0] + s[0] * math.cos(a) - s[1] * math.sin(a), bus.at[1] + s[0] * math.sin(a) + s[1] * math.cos(a), bus.at[2] + s[2]); him.yaw = bus.yaw + 60.0 * math.sin(NOW[0] * .4 + swing)
        if left is None and DAY[0] >= t: RIDE.S['bus'] = bus
        if burst and left is None and DAY[0] > t + 25 and any(c.name.startswith('bv_') and .3 < NOW[0] - c.t < SEC[int(c.name[3:])] - .3 and c.gone is None for c in LOG[-12:]): left = DAY[0]; RIDE.S['bus'] = None; end = DAY[0] + 12.0; mid = [c for c in LOG if c.name.startswith('bv_') and c.gone is None and NOW[0] - c.t < SEC[int(c.name[3:])]]
        R.tick(WORLD, him, dt, 0.0, left is None and DAY[0] >= t, DAY[0] / 3600.0, None, False)
        if RIDE.S['bus'] is not None and R.S['near']:
            h_ = int(DAY[0] // 3600); b = min(R.S['near'], key=lambda b: math.dist(R._at(b, DAY[0] - 3600 * h_)[:2], bus.at[:2])); z = R._stands(b, DAY[0] - 3600 * h_)
            if z: stands[z[0] + 3600 * h_] = z[1] + 3600 * h_
            v = [q_['v'] * 10.0 ** (R.LEV[q_['n']] / 20.0) for n, q_ in R.S['v'].items() if n in ('in motor', 'in road')]; e = [c.vol for c in LOG[-3:] if c.name.startswith('bv_') and c.t == NOW[0]]
            if len(e) == 3: loud.append((sum(e) * 10.0 ** (J['la'] / 20.0), sum(x * x for x in v) ** .5))
    if left is None: left = DAY[0]; RIDE.S['bus'] = None; mid = []
    R.tick(WORLD, him, dt, 0.0, False, DAY[0] / 3600.0, None, False); G = []
    for c in LOG:
        if c.name.startswith('bv_'):
            i = int(c.name[3:])
            if G and G[-1][-1][0] == i and abs(G[-1][-1][2] - c.t) < .01: G[-1][-1][3].append(c); continue
            if G and c.t - (G[-1][-1][2] + SEC[G[-1][-1][0]]) < .35 and not TEXT[i].startswith(('The next', 'This is')): G[-1].append((i, c.day, c.t, [c]))
            else: G.append([(i, c.day, c.t, [c])])
    return G, sorted(stands.items()), left, mid, loud
def vanish(n=8):
    """the bus goes away while it speaks, and ride_r1 holds on to it for two seconds more.  Then it must be quiet, and the next bus must speak"""
    q = random.Random(9); talk = sorted((e[0], b) for b, L in J['buses'].items() for e in L if len(e) > 2); heard = []; late = 0; was = len(WARN); dt = 1 / 30.0
    for _ in range(n):
        t, number = q.choice(talk); bus = Bus(number); him = Him(); RIDE.S.update(bus=None, kind='lion', seat=0); DAY[0] = t - 3.0; del LOG[:]; gone = None
        for i in range(int(14 / dt)):
            DAY[0] += dt; NOW[0] += dt
            if i == 15: RIDE.S['bus'] = bus
            L = [c for c in LOG if c.name.startswith('bv_')]
            if gone is None and L and NOW[0] - L[0].t > .4: gone = NOW[0]; bus.__class__ = Gone
            if gone is not None and NOW[0] - gone > 2.0: RIDE.S['bus'] = None
            R.tick(WORLD, him, dt, 0.0, i >= 15 and RIDE.S['bus'] is not None, DAY[0] / 3600.0, None, False)
        L = [c for c in LOG if c.name.startswith('bv_')]; heard.append(len(L) // 3); late += sum(c.t > (gone or 9e9) + .05 for c in L) + sum(c.gone is None or c.gone > (gone or 9e9) + .1 for c in L if gone and c.t + SEC[int(c.name[3:])] > gone)
    ok = min(heard) > 0 and not late and len(WARN) == was and not BV.S['dead']; print('the bus goes away while it speaks, %d times: pieces heard on each %s, %d of them too long, %d warnings, %s' % (n, heard, late, len(WARN) - was, 'silent for good' if BV.S['dead'] else 'the next one speaks')); del WARN[was:]; return ok
def main(n=200, seed=1):
    q = random.Random(seed); P = MK.places(); day = MK.Day(); H = MK.heads('game'); by = collections.defaultdict(list); bad = collections.defaultdict(list); N = collections.Counter(); routes = collections.Counter(); lead = []; gaps = []; again = []; ratio = []; took = time.time()
    for key, rows in MK.journeys(MK.DAYS['game']).items(): by[key.split()[0], rows[0]['stop'] if key.split()[0] in ('4', '53', '194', '701', '703', 'X94') else rows[0]['table']].append((key, rows))
    cars = collections.defaultdict(list); known = {}
    for key, rows in MK.journeys(MK.DAYS['game']).items(): cars[rows[0]['vehicle']].append((MK.hms(rows[0]['leaves']), key, rows))
    ways = list(by); k = 0
    while N['rides'] < n:
        way = ways[k % len(ways)]; k += 1; key, rows = q.choice(by[way]); v = rows[0]['vehicle']; known[v] = known.get(v) or day.whole_day(sorted(cars[v], key=lambda z: z[0]), P); C, S, seg = known[v][key]; seg = [c[:2] if c else None for c in seg]; good = [i for i, s in enumerate(S) if s and s[1] - s[0] >= 5 and seg[i]]; good = [i for i in good if any(j > i for j in good)]
        if not good: continue
        first = q.choice(good); later = [j for j, s in enumerate(S) if j > first and s and seg[j]]; off = later[min(len(later), q.choice((1, 2, 3, 4, 5, 6, 8, 99))) - 1]; head = H.get(key) or [key.split()[0], 'Bracknell Bus Station']; ends = MK.ends_here(rows, head, P)
        if S[off][0] - S[first][0] > 2400: continue
        burst = q.random() < .2; G, stands, left, mid, loud = ride(q, day, P, C, S, seg, first, off, rows[0]['vehicle'], burst); N['rides'] += 1; routes[key.split()[0]] += 1; tag = '%s %s from %s at %02d:%02d' % (key, rows[0]['vehicle'], C[first]['stop'], S[first][0] // 3600, S[first][0] // 60 % 60); say = [[TEXT[g[0]] for g in s] for s in G]; ratio += loud
        for s in G:          # the pieces of a sentence one after the other, sentences never into each other
            for a, b in zip(s, s[1:]): gaps.append(b[2] - a[2] - SEC[a[0]])
            if any(len(g[3]) != 3 for g in s): bad['not from three loudspeakers'].append((tag, s))
        for a, b in zip(G, G[1:]):
            if b[0][2] < a[-1][2] + SEC[a[-1][0]]: bad['a sentence cuts off another'].append((tag, a, b))
        stops = [(S[i][0], S[i][1], P(C[i]['stop'])['name'], i) for i in range(first, off + 1) if S[i]]; since = 9
        for (a0, a1, _, i0), (b0, b1, name, i1) in zip(stops, stops[1:]):
            real = min(stands, key=lambda z: abs(z[0] - b0), default=(0, 0))
            if left > b0 and not (abs(real[0] - b0) < 5 or real[0] <= b0 <= real[1]): bad['the stand in the sound script is another'].append((tag, name, b0, real))
            doors = (min(real[0], b0) if left > b0 else b0) + MK.OPEN          # when they open: as the sound script has it
            same = name == P(C[i0]['stop'])['name']; W = [(s, w) for s, w in zip(G, say) if w[0] == WO.NEXT and a1 - 4 <= s[0][1] < b1]; N['stops'] += left > b0
            for s, w in W:
                last = ends and i1 == len(C) - 1; want = name + WO.LAST if last else name; e = s[-1][1] + SEC[s[-1][0]]
                if w[1:] != [want] and not (left < b0 and len(w) < 2): bad['a wrong stop'].append((tag, w, want))
                if e > doors - 5.0 + .06 and left > b0: bad['less than 5 s before the doors open'].append((tag, w, round(doors - e, 1)))
                if left > b0: lead.append(doors - e)
                N['ends of a line named'] += last
            if left > b0 and not same and not W: bad['a stop not named'].append((tag, name))
            if len(W) > 2: bad['named more than twice'].append((tag, name, len(W)))
            if len(W) == 2: again.append(b0 - W[1][0][0][1]); N['named again'] += 1
        for s, w in zip(G, say):
            if w[0].startswith('This is'):
                i = next((i for a0, a1, _, i in stops if a0 <= s[0][1] < a1), None); e = s[-1][1] + SEC[s[-1][0]]; N['number and destination'] += 1
                if w[0] != WO.number(head[0]): bad['a wrong number'].append((tag, w, head))
                if i is None or e > S[i][1] - MK.SHUT + 1.1 and left > S[i][1]: bad['number not while the doors are open'].append((tag, w, i))
                if len(w) > 1 and w[-1] != WO.spoken(head[1]) and left > S[i][1] if i is not None else False: bad['a wrong destination'].append((tag, w, head))
                N['number at the ' + ('first' if i == first else 'later')] += 1
        T_ = [s[0][1] for s, w in zip(G, say) if w[0].startswith('This is')]; at = [sum(a0 <= t for a0, *_ in stops) for t in T_]
        if any(b - a < 3 for a, b in zip(at, at[1:])): bad['number oftener than at every third stop'].append((tag, at))
        if mid:
            N['got off in the middle of a sentence'] += 1
            if any(c.gone is None or c.gone - (NOW[0] - (DAY[0] - left)) > .11 for c in mid): bad['still talks after he got off'].append(tag)
        if any(s[0][1] > left + .06 for s in G): bad['begins to speak after he got off'].append(tag)
    if WARN: bad['warnings'] += WARN[:5]
    print('%d rides on %d routes %s, %d stops, %.0f s' % (N['rides'], len(routes), dict(sorted(routes.items())), N['stops'], time.time() - took)); print('named again on a long way %d times, %.0f to %.0f s before the stop; end of the line %d times; number and destination %d times, %d of them at the stop where he got on; got off in the middle of a sentence %d times' % (N['named again'], min(again), max(again), N['ends of a line named'], N['number and destination'], N['number at the first'], N['got off in the middle of a sentence']))
    lead.sort(); gaps.sort(); r = sorted(20 * math.log10(a / max(b, 1e-9)) for a, b in ratio); print('over before the doors open: at least %.1f s, half of them %.0f s; pause between two pieces %.2f to %.2f s; louder than motor and road together: at least %.1f dB, half of them %.1f dB' % (lead[0], lead[len(lead) // 2], gaps[0], gaps[-1], r[0], r[len(r) // 2]))
    for i, p in enumerate(TEXT):
        if not SEC[i] > .2: bad['empty piece'].append(p)
    for b in J['buses'].values():
        if any(i >= len(TEXT) for e in b for i in e[1:]) or any(x[0] > y[0] for x, y in zip(b, b[1:])): bad['the schedule names pieces that are not there, or goes back in time'].append('')
    [print('FAULT', k, len(v), *v[:4], sep='\n    ') for k, v in bad.items()]; print('OK' if not bad else 'FAULTS'); return not bad
if __name__ == '__main__': ok = vanish(); print('' if ok else 'FAULT: what happens when the bus goes away'); BV.forget(); sys.exit(not (main(int(sys.argv[1]) if len(sys.argv) > 1 else 200, int(sys.argv[2]) if len(sys.argv) > 2 else 1) and ok))
