"""Tests nav_voice_r1.py: the sat-nav (nav_r3) guides a car through the town, the game's own sound script (round4/pc_now/sound_r2.py with the two lines put in) plays the pieces; only Unreal is a stand-in.

    python3 test_nav_voice.py [drives 60] [seed 1]        with the files of job 36 (names put right) if they are there, else those of jobs 33 and 34

Each drive: a random way through the town at up to the limit, one in three with a wrong turn, one in five he gets out in the middle, one in six he presses N.  Checked: every piece that nav_r3 asked for is heard, in order, none into another, none late;
sentences never into each other; silent on foot and with the sounds off; a voice that isn't there, a piece that isn't in the project and a fault inside make no trouble; and what a picture costs."""
import collections, json, math, os, random, shutil, sys, tempfile, time, types, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); BC = os.path.join(HERE, '..', '..', '..'); NEW = os.path.join(BC, 'round4', 'names'); WEST = os.path.join(HERE, '..', 'west'); pick = lambda n, *D: next(os.path.join(d, n) for d in D if os.path.isfile(os.path.join(d, n)))
NOW = [0.0]; LOG = []; WARN = []
class Vector:
    def __init__(s, x=0.0, y=0.0, z=0.0): s.x, s.y, s.z = float(x), float(y), float(z)
class Rotator:
    def __init__(s, roll=0.0, pitch=0.0, yaw=0.0): s.roll, s.pitch, s.yaw = float(roll), float(pitch), float(yaw)
class Comp:
    def __init__(s, a, vol, loc): assert 0 < vol <= 1.0001; s.name, s.vol, s.t, s.loc, s.gone = a.name, vol, NOW[0], loc, None; LOG.append(s)
    def set_volume_multiplier(s, v): assert 0 < v <= 1.0001
    def set_pitch_multiplier(s, v): pass
    def set_world_location(s, *a): pass
    def set_low_pass_filter_enabled(s, b): pass
    def set_low_pass_filter_frequency(s, f): pass
    def fade_out(s, secs, to): s.gone = NOW[0]
    def stop(s): s.gone = NOW[0]
    def destroy_component(s, c): s.gone = NOW[0]
class Asset:
    def __init__(s, name): s.name = name
HAVE = set(); LOADS = []
def load_asset(p): n = p.rsplit('/', 1)[1][3:]; LOADS.append((NOW[0], n)); return Asset(n) if n in HAVE or not n.startswith('nv') else None
U = types.ModuleType('unreal'); U.Vector, U.Rotator, U.load_asset, U.log_warning = Vector, Rotator, load_asset, WARN.append; U.LinearColor = lambda *a: a
U.GameplayStatics = types.SimpleNamespace(spawn_sound2d=lambda w, a, v, *q: Comp(a, v, None), spawn_sound_at_location=lambda w, a, l, r, v, *q: Comp(a, v, l), get_all_actors_of_class=lambda w, c: [], get_time_seconds=lambda w: NOW[0]); U.SystemLibrary = types.SimpleNamespace(line_trace_single=lambda *a: None, print_string=lambda *a: None)
U.TraceTypeQuery = types.SimpleNamespace(TRACE_TYPE_QUERY1=0); U.DrawDebugTrace = types.SimpleNamespace(NONE=0); sys.modules['unreal'] = U
R1 = types.ModuleType('sound_r1'); R1.DEST = '/Game/Sound'; R1.S = dict(on=True, c={}, v={}); R1.LOUD = 1.0; R1._here = lambda x, y: (.3, .3); R1.tick = lambda *a: None; R1.forget = lambda: None; sys.modules['sound_r1'] = R1
CAR = types.ModuleType('drive_r1'); CAR.S = dict(car=None); sys.modules['drive_r1'] = CAR
D = tempfile.mkdtemp()          # as on the PC: the sat-nav's files and the voice in one folder
for n in ('nav_r1.py', 'nav_r3.py', 'satnav.bin'): shutil.copy(os.path.join(HERE, '..', n), D)
for n in ('route_r1.py', 'voice_r1.py', 'voice_r2.py'): shutil.copy(os.path.join(HERE, '..', '..', 'satnav', n), D)
for n in ('route.bin', 'roads.json.gz'): shutil.copy(pick(n, NEW, WEST), D)
for v in 'CAB': shutil.copy(pick('voice_%s.json' % v, NEW, HERE), D)
shutil.copy(os.path.join(HERE, 'nav_voice_r1.py'), D); sys.path.insert(0, D)
import nav_voice_r1 as NV, nav_r3 as NAV, route_r1 as RT, voice_r2 as VO
def sound_script():
    f = os.path.join(BC, 'round4', 'pc_now', 'sound_r2.py'); t = open(f, encoding='utf-8').read()
    for a, b in (("import sound_r1 as R1\n", "import sound_r1 as R1\nimport nav_voice_r1 as NV\n"), ("    if S['t'] < STEP: return\n", "    NV.tick(sys.modules[__name__], w, own, dt)\n    if S['t'] < STEP: return\n")): assert t.count(a) == 1, a; t = t.replace(a, b)
    m = types.ModuleType('sound_r2'); m.__file__ = os.path.join(BC, 'bench', 'sound', 'sound_r2.py'); sys.modules['sound_r2'] = m; exec(compile(t, f, 'exec'), m.__dict__); return m
R = sound_script(); P = json.load(open(os.path.join(D, 'voice_C.json'), encoding='utf-8'))['pieces']; HAVE |= {'nv%s_%s' % (v, q[0][:4]) for v in 'CAB' for q in P.values()}; WORLD = types.SimpleNamespace(get_path_name=lambda: PATH[0]); PATH = ['/Memory/Town1']; TEXT = {q[0][:4]: p for p, q in P.items()}
class Him:
    def __init__(s): s.p = Vector(); s.yaw = 0.0
    def get_actor_location(s): return s.p
    def get_control_rotation(s): return Rotator(0.0, 0.0, s.yaw)
bad = collections.Counter(); first = {}
def must(ok, what, more=''):
    if not ok: bad[what] += 1; first.setdefault(what, more)
def drive(q, fps=60.0, voice='C'):
    """-> [(when nav_r3 asked, pieces)], what was heard, seconds of the script"""
    asked = []; him = Him(); CAR.S['car'] = None; NAV.stop(); NAV.forget(); LOG.clear(); PATH[0] = '/Memory/Town%d' % q.randrange(10 ** 9); cost = []; dt = 1.0 / fps
    while True:
        a, b = [(q.uniform(484500, 490300), q.uniform(165500, 170700)) for _ in range(2)]; r = RT.find(a[0], a[1], q.uniform(0, 360), b[0], b[1])
        if r and 700 < r['metres'] < 2600 and len(r['turns']) > 2: break
    if NAV.speak is not None and not hasattr(NAV.speak, 'watch'): was = NAV.speak
    def asks(p, f=NV.speak): asked.append((NOW[0], list(p))); f(p)
    asks.watch = True; NAV.speak = None; x, y = (r['points'][0][0] - 488000.0) * 100.0, (168000.0 - r['points'][0][1]) * 100.0
    def picture(v=0.0, yaw=0.0):
        NOW[0] += dt; him.p = Vector(x, y, 7000.0); him.yaw = yaw; t = time.perf_counter(); R.tick(WORLD, him, dt, 0.0, False, 14.0, v, False); cost.append(time.perf_counter() - t)
        if CAR.S['car']: NAV.tick(WORLD, None, x, y, yaw, v, dt)
    for _ in range(30): picture()
    must(NAV.speak is NV.speak, 'nav_r3 did not get its voice'); NAV.speak = asks; CAR.S['car'] = dict(x=x, y=y, v=0.0, yaw=0.0); picture(); NAV.go_to('there', b[0], b[1], b); m = 0.0; wrong = q.uniform(.2, .7) * r['metres'] if q.random() < .33 else 1e9; out = q.uniform(.3, .9) if q.random() < .2 else None; mute = q.uniform(.3, .9) if q.random() < .17 else None; end = NOW[0] + 420.0; pts, dist = r['points'], r['_dist']; quietfrom = None
    while NOW[0] < end:
        route = NAV.G['route'] or r
        if route is not r: r = route; pts, dist = r['points'], r['_dist']; m = 0.0
        e, n = RT._point_at(pts, dist, min(m, r['metres'])); e2, n2 = RT._point_at(pts, dist, min(m + 4.0, r['metres'])); yaw = RT.bearing(e2 - e, n2 - n) - 90.0 if (e2, n2) != (e, n) else 0.0; v = min(VO.limit_at(e, n, yaw + 90.0) * .447, 2.0 + 1.5 * math.sqrt(max(0.0, r['metres'] - m)))
        if m > wrong: e += 45.0; wrong = 1e9          # he has taken another road: a new way is looked for
        x, y = (e - 488000.0) * 100.0, (168000.0 - n) * 100.0; m = min(r['metres'], m + v * dt); picture(v, yaw)
        if out and m > out * r['metres']: CAR.S['car'] = None; quietfrom = NOW[0]; [picture() for _ in range(120)]; break
        if mute and m > mute * r['metres']: R1.S['on'] = False; quietfrom = NOW[0]; [picture(v, yaw) for _ in range(120)]; break
        if NAV.G['dest'] is None: [picture() for _ in range(240)]; break
    R1.S['on'] = True; heard = [c for c in LOG if c.name.startswith('nv')]; return asked, heard, cost, quietfrom, r['metres']
def main(n=60, seed=1):
    NAV.warm(); RT._nav is None and RT.load(NAV.ROUTE_FILE); VO._load()
    q = random.Random(seed); N = collections.Counter(); C = []; late = []; gaps = []; km = 0.0; fetched = 0
    for k in range(n):
        LOADS.clear(); asked, heard, cost, stop, metres = drive(q); C += cost; km += metres / 1000; want = [(t, p) for t, s in asked for p in s if stop is None or t < stop]; N['sentences'] += len(asked); N['pieces'] += len(want); N['drives cut short'] += stop is not None
        got = [(c.t, TEXT[c.name[4:]]) for c in heard]
        if stop is None: must([p for _, p in want] == [p for _, p in got], 'not everything is heard, or in another order', (k, want[-4:], got[-4:]))
        else: must([p for _, p in want][:len(got)] == [p for _, p in got], 'another order', k); must(all(c.t <= stop + .02 for c in heard), 'still speaking after he got out or switched the sound off', k); must(all(c.gone is not None and c.gone <= stop + .05 for c in heard if c.t + P[TEXT[c.name[4:]]][1] > stop + .05), 'a piece went on after that', k)
        for (t0, p0), (t1, p1) in zip(got, got[1:]): must(t1 >= t0 + P[p0][1] + .02, 'one piece into the next', (p0, p1, t1 - t0 - P[p0][1])); gaps.append(t1 - t0 - P[p0][1])
        i = 0
        for t, s in asked:
            if stop is not None and t > stop - 6: break
            for j, p in enumerate(s):
                if i < len(got): late.append(got[i][0] - t - sum(P[z][1] + NV.GAP for z in s[:j]))
                i += 1
        first_ = {}; [first_.setdefault(a, t) for t, a in LOADS]; fetched += sum(first_.get('nvC_' + P[p][0][:4], 1e9) < t - .05 for t, p in got)
    ahead = [g for g in gaps if g < .5]; print('%d drives, %.0f km: %s; pause between two pieces of a sentence %.2f to %.2f s; a piece begins at most %.2f s later than it should; %d of %d pieces were loaded beforehand' % (n, km, dict(N), min(ahead), max(ahead), max(late), fetched, N['pieces'])); must(max(late) < .25, 'late', max(late)); C.sort(); print('the whole sound script with it: %.4f ms a picture, 99 of 100 under %.4f' % (1000 * sum(C) / len(C), 1000 * C[int(.99 * len(C))]))
    must(not WARN, 'warnings', WARN[:2]); WARN.clear()
    # what may go wrong
    HAVE.difference_update({'nvC_' + P[p][0][:4] for p in ('turn left', 'onto')}); a, h, *_ = drive(q); must(not NV.S['dead'] and all(TEXT[c.name[4:]] not in ('turn left', 'onto') for c in h), 'pieces that are not in the project'); print('two pieces missing in the project: the rest is said; the log: %s' % WARN[:1]); HAVE.update({'nvC_' + q_[0][:4] for q_ in P.values()}); R.S['a'].clear(); WARN.clear()
    NV.voice('B'); a, h, *_ = drive(q); must(h and all(c.name.startswith('nvB') for c in h), 'voice B'); NV.V.clear(); NV._load(); must(NV.V['name'] == 'B', 'the choice is not kept'); NV.voice(None); a, h, *_ = drive(q); must(not h and a, 'silence'); NV.voice('C')
    try: NV.voice('D'); must(False, 'a voice that is not there')
    except ValueError as e: print('voice D: %s' % e)
    f = R._start; R._start = lambda *a: 1 / 0; a, h, *_ = drive(q); R._start = f; must(NV.S['dead'] and len([w for w in WARN if 'nav_voice' in w]) == 4 and not R.S['dead'], 'a fault inside', WARN[:5]); print('a fault inside: %s; the sound script itself goes on: %s' % (WARN[-1:], not R.S['dead'])); NV.forget(); WARN.clear()
    os.remove(os.path.join(D, 'voice_C.json')); NV.V.clear(); a, h, *_ = drive(q); must(not h and not WARN, 'no list: silent and no fault', WARN[:2]); print('OK' if not bad else 'FAULTS: %s' % {k: (v, first[k]) for k, v in bad.items()}); shutil.rmtree(D); return not bad
if __name__ == '__main__': sys.exit(not main(*map(int, sys.argv[1:])))
