"""Tests install_r4.py (job 37; with the seven other times of day since job 46).   python3 test_install.py [quick] [older]            needs numpy and scipy for the step that uses them (PYTHON names a Python that has them)

A make-believe PC is built from what is here: all_scripts/game with the six scripts of round4/pc_now over it, drive_new, sounds, lists, and the folder with the traffic, its net levelled at Twin Bridges as the PC's is (round2/t_merge_net.py).

1  all steps in, one after the other; check; every step a second time: nothing changes
2  the game starts (start_game.py: the real walk_r7.py with a stand-in for Unreal), before, after every step, and at the end: no fault in the walk, no warning that wasn't there before
3  all steps out again in the other order: every file as it was, byte for byte; and no file more
4  80 times in and out at random, in any order that the steps allow, with Windows' line ends in half of the runs: check stays right, and in the end every file is as it was
5  what it must refuse: a script that somebody has changed, a place that is there twice or not at all, a step whose base is missing, a second file of the same name, a name given twice in walk_r7.py (29 December), a file that can't be written (then everything goes back)
6  the older tests once more, on the installed scripts
7  each of the ten times of day in the installed game: a minute at Twin Bridges with the cars and the lights of that hour; nobody passes at red, no fault
8  'do' and 'undo' are cut off at many places, as if the power went: the same order once more ends exactly where it would have ended (found by GitHub Copilot's second look, 2 January)
9  Play is stopped and pressed again, twice, without closing Unreal: cars, lights and people as in the first game, and no warning that wasn't there then"""
import contextlib, gzip, hashlib, io, json, os, random, re, shutil, subprocess, sys, tempfile, time, zlib
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE); import install_r4 as I
QUICK = 'quick' in sys.argv; PY = os.environ.get('PYTHON', sys.executable); bad = []; T = tempfile.mkdtemp(prefix='r4_'); R = lambda *p: os.path.join(ROOT, *p)
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what, flush=True)
    return ok
def pc(to, crlf=False, net=True):
    """the two folders as they will be on the PC"""
    G, C = os.path.join(to, 'unreal_scripts_r16'), os.path.join(to, 'traffic_c1'); os.makedirs(G + '/drive_new'); os.makedirs(G + '/sound'); os.makedirs(C + '/traffic')
    for f in os.listdir(R('all_scripts', 'game')): os.path.isfile(R('all_scripts', 'game', f)) and shutil.copy(R('all_scripts', 'game', f), G)
    for f in ('nav/places_r1.py', 'aboard/ride_r2.py', 'aboard/doors_r1.py', 'aboard/reef_doors.json', 'signals/rail_signals.json'): shutil.copy(R('bench', f), G)
    shutil.copy(R('bench', 'signals', 'rail_signals_fixed.py'), G + '/rail_signals_r1.py'); shutil.copy(R('bench', 'cars', 'drive_fixed.py'), G + '/drive_new/drive_r1.py'); [shutil.copy(R('bench', 'nav', f), G + '/drive_new') for f in ('nav_r1.py', 'satnav.bin')]; shutil.copytree(R('bench', 'sound', 'sound2'), G + '/sound2'); open(G + '/sound/sound_map.bin', 'wb').write(bytes(200 * 280 * 2))
    for f in os.listdir(R('round4', 'pc_now')):
        if f.endswith('.py'): shutil.copy(R('round4', 'pc_now', f), C if f == 'traffic_r1.py' else G)
    P = json.load(open(R('bench', 'satnav', 'places.json'), encoding='utf-8')); json.dump(dict(groups=[['All', list(range(len(P)))]], places=[dict(name=p['name'], at=[(p['east'] - 488000.0) * 100.0, (168000.0 - p['north']) * 100.0, 7765.0, 0.0, 0.0]) for p in P]), open(G + '/places_r1.json', 'w'))
    names = ['', 'Cook Rise', 'Beverly Road', 'Pheonix Rise', 'High Street']; json.dump(dict(nx=20, ny=20, x0=-300000.0, y0=-300000.0, cell=30000.0, names=names, kinds=['', 'r', 'r', 'r', 'r'], stops=[]), open(G + '/streets_r1.json', 'w')); open(G + '/streets_r1.bin', 'wb').write(zlib.compress(b''.join((k % 5).to_bytes(2, 'little') for k in range(400)))); open(G + '/street_list.csv.gz', 'wb').write(gzip.compress(b'name,part\r\nHolyhook Close,Crowthorne\r\nBroad Lane,\r\n', mtime=0))
    shutil.copytree(R('bench', 'traffic', 'unreal_drive'), C + '/unreal_drive'); shutil.copy(NET[0] if net else R('bench', 'traffic', 'now', 'traffic_net.bin'), C + '/traffic/traffic_net.bin')
    for h in ('0430', '0540', '0800', '1127', '1400', '1730', '2020', '2135', '2210', '2345'): shutil.copy(R('bench', 'traffic', 'now', 'traffic_%s.bin' % ('1730' if h == '1730' else '1400')), C + '/traffic/traffic_%s.bin' % h)
    if crlf:
        for d, _, F in os.walk(to):
            for f in F:
                if f.endswith('.py'): p = os.path.join(d, f); b = open(p, 'rb').read().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'); open(p, 'wb').write(b)
    return G, C
NET = []
def levelled():
    """the net with its heights put right at Twin Bridges, as the step 'evelevel' does on the PC; made once"""
    f = os.path.join(T, 'levelled.bin'); code = "import sys; sys.argv = ['x']; sys.path.insert(0, %r); import t_merge_net as M; M.level(%r, %r, %r)" % (R('round2'), R('bench', 'traffic', 'now', 'traffic_net.bin'), R('bench', 'traffic', 'odd', 'traffic_net_r2.bin'), f); r = subprocess.run([PY, '-c', code], capture_output=True, text=True)
    if r.returncode: raise SystemExit('no levelled net (numpy and scipy? PYTHON=...): ' + r.stderr[-300:])
    return f
def shot(G, C):
    out = {}
    for d0 in (G, C):
        for d, D, F in os.walk(d0):
            D[:] = [x for x in D if x not in (I.KEPT, '__pycache__')]
            for f in F: p = os.path.join(d, f); out[os.path.relpath(p, os.path.dirname(d0))] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return out
def cmd(G, C, *a):
    o = io.StringIO()
    with contextlib.redirect_stdout(o): r = I.main([G, C, *map(str, a), '--python', PY])
    return r, o.getvalue()
def start(G, C, secs=20):
    r = subprocess.run([sys.executable, os.path.join(HERE, 'start_game.py'), G, C, str(secs), '--keys', '--json'], capture_output=True, text=True); L = r.stdout.strip().split('\n')[-1]
    try: return json.loads(L)
    except ValueError: return dict(faults=[(r.stdout + r.stderr)[-600:]], log=[], moved=0, there=[], ms=0, traffic=None, text=[], spoken=[])
plain = lambda L: {re.sub(r'\d+', '#', l) for l in L}


# ---------------------------------------------------------------- 1, 2, 3
def all_in():
    print('1. all steps, one after the other', flush=True); G, C = pc(os.path.join(T, 'a')); was = shot(G, C); r, o = cmd(G, C, 'list'); must(r == 0 and all(s['name'] in o for s in I.STEPS.values()), 'list'); r, o = cmd(G, C, 'check'); must(r == 0, 'check on the untouched scripts: ' + o[-400:]); first = start(G, C); log0 = plain(first['log']); must(not first['faults'] and first['moved'] > 900, 'the untouched game does not start here: %s' % first['faults'])
    print('   before: %d parts of the game are there, he was moved in %d of %d pictures, %.2f ms a picture; %d warnings (what the stand-in lacks): %s' % (len(first['there']), first['moved'], 1200, first['ms'], len(log0), '; '.join(sorted(l[:60] for l in log0)))); steps = list(I.ORDER)
    for n in steps:
        r, o = cmd(G, C, 'do', n); must(r == 0, 'do %d: %s' % (n, o[-300:])); r2, o2 = cmd(G, C, 'check'); must(r2 == 0, 'check after step %d: %s' % (n, o2[-500:])); s = start(G, C, 20); more = plain(s['log']) - log0; more = {l for l in more if not l.startswith(KNOWN.get(n, '-'))}
        must(not s['faults'] and s['moved'] > 900 and not more, 'the game after step %d: %s %s' % (n, s['faults'], sorted(more))); print('   step %2d in: check all right; the game starts, moved %d, %.2f ms, new warnings: %s; %s' % (n, s['moved'], s['ms'], '; '.join(sorted(l[:90] for l in plain(s['log']) - log0)) or 'none', (s['traffic'] or '').replace('traffic_r1: ', '')), flush=True)
        log0 |= plain(s['log'])
    slow = fast = 0.0
    for h in ('0800', '1400', '1730') + I.OTHERS:          # the recordings lie there unpacked, so that T takes less time
        a, b = (open(p, 'rb').read() for p in (R('bench', 'traffic', 'full', 'traffic_%s.bin' % h), os.path.join(C, 'traffic', 'traffic_%s.bin' % h))); n = 12 + int.from_bytes(a[8:12], 'little'); t0 = time.perf_counter(); x = zlib.decompress(a[n:]); t1 = time.perf_counter(); y = zlib.decompress(b[n:]); slow += t1 - t0; fast += time.perf_counter() - t1; must(a[:n] == b[:n] and x == y, 'the recording of %s is another one' % h)
    print('   the cars of the ten times of day are the same to the last byte; to unpack them takes %.0f ms on average when T is pressed, as they lie on the branch %.0f ms' % (fast * 100, slow * 100)); must(fast < slow / 2, 'the recordings are not read faster')
    f = os.path.join(C, 'walkers_r1.py'); b = open(f, 'rb').read(); k = re.subn(rb"(?m)^SHOW = None", b"SHOW = 'all'", b); open(f, 'wb').write(k[0]); s = start(G, C, 20); open(f, 'wb').write(b); more = sorted(plain(s['log']) - log0)
    must(k[1] == 1 and not s['faults'] and s['moved'] > 900 and len(more) == 1 and 'no "Live walker" in this map' in more[0], "people wanted, but none in the map: %s %s" % (s['faults'], more)); print('   people are wanted, but nobody has been put into the map: the game goes on, moved %d; it says: %s' % (s['moved'], '; '.join(more)[:150]), flush=True)
    full = shot(G, C)
    for n in steps: r, o = cmd(G, C, 'do', n); must(r == 0 and 'is in already' in o, 'a second time: step %d' % n)
    must(shot(G, C) == full, 'the second time something changed'); print('   every step a second time: nothing changed: %s' % (shot(G, C) == full)); names = json.load(open(os.path.join(G, 'streets_r1.json')))['names']; must(names == ['', 'Cooke Rise', 'Beverley Road', 'Phoenix Rise', 'High Street'] and b'Hollyhook Close' in gzip.decompress(open(os.path.join(G, 'street_list.csv.gz'), 'rb').read()), 'names in the own lists: %s' % names); print("   the game's own lists: %s" % names[1:4])
    print('   what the scripts ask of each other: %s' % next(l for l in cmd(G, C, 'check')[1].split('\n') if 'scripts are loaded' in l)); return G, C, was, steps
def all_out(G, C, was, steps):
    print('3. all out again, the last one first', flush=True)
    for n in reversed(steps): r, o = cmd(G, C, 'undo', n); must(r == 0, 'undo %d: %s' % (n, o[-300:]))
    now = shot(G, C); d = {k for k in set(was) | set(now) if was.get(k) != now.get(k)}; must(not d, 'not as it was: %s' % sorted(d)[:9]); print('   %d files, all as they were: %s; %s' % (len(was), not d, 'the map has to be put back by hand' if 'unprepare' in cmd(G, C, 'undo', 2)[1] else 'nothing is in any more: check says %d' % cmd(G, C, 'check')[0]))
KNOWN = {2: 'lights_r#: no actor "Live lights"', 7: 'nav_voice', 8: 'bus_voice'}
# ---------------------------------------------------------------- 6 (while the steps are in)
# installed name -> where the older tests look for it, in a copy of this branch
PUT = {'walk_r7.py': ['bench/next/walk_r7.py'], 'ride_r2.py': ['bench/aboard/ride_r2.py'], 'aboard_r1.py': ['bench/aboard/aboard_fixed.py'], 'aboard_bus_r3.py': ['bench/aboard/'], 'bus_rooms.json': ['bench/aboard/'], 'sound_r2.py': ['round4/pc_now/', 'bench/sound/'], 'next_r1.py': ['bench/next/'], 'next_times.json': ['bench/next/'],
       'places_r1.py': ['bench/nav/'], 'choose_r1.py': ['bench/nav/'], 'nav_r3.py': ['bench/nav/'], 'nav_r1.py': ['bench/nav/'], 'satnav.bin': ['bench/nav/'], 'route.bin': ['bench/nav/'], 'car_stops.json': ['bench/nav/'], 'route_r1.py': ['bench/satnav/'], 'roads.json.gz': ['bench/satnav/'], 'voice_r1.py': ['bench/satnav/'], 'voice_r2.py': ['bench/satnav/'], 'nav_voice_r1.py': ['bench/nav/voice/'], 'voice_C.json': ['round4/names/'],
       'bus_voice_r1.py': ['bench/buses/voice/'], 'bus_voice.json': ['bench/buses/voice/'], 'lights_r1.py': ['bench/traffic/lights/'], 'stops.json': ['bench/traffic/lights/'], 'heads.json': ['bench/traffic/lights/'], 'traffic_r1.py': ['bench/traffic/pc/traffic_r3.py'], 'near_buses_r1.py': ['bench/traffic/pc/'], 'grass_r1.py': ['bench/grass/grass_fast.py'], 'open_r1.py': ['bench/open/'], 'open_hours.json': ['bench/open/'], 'rail_signals_r1.py': ['bench/signals/rail_signals_fixed.py']}
# what the tests do themselves and the installed scripts do already
TWICE = [('round2/t_bus.py', 'TICK = AB.wrap(RR.tick)', 'TICK = RR.tick'), ('bench/nav/voice/test_nav_voice.py', re.compile(r'    for a, b in \(\("import sound_r1.*\n'), ''), ('bench/buses/voice/test_bus_voice.py', re.compile(r'    for a, b in \(\("import sound_r1.*\n'), ''),
         ('bench/next/test_next.py', "PLAIN = PL.tick, PL.lines, PL._draw, PL._go; N.wrap(PL); N.wrap(PL)", "import choose_r1 as CH; PLAIN = CH.OLD['tick'], dict(zip(PL.lines.__code__.co_freevars, (c.cell_contents for c in PL.lines.__closure__)))['lines'], CH.OLD['draw'], CH.OLD['go']; N.wrap(PL); CH.wrap(PL, W7.CAR)          # the list as it was before both; they are on it already"),
         ('bench/traffic/lights/test_lights.py', re.compile(r"2345"), '9999'),          # a time without lights: 23:45 has some now
         ('bench/next/test_next.py', "STEP.append(LI.in_step(w, TR, RIDE._clock, dt)); return r", "return r"),
         ('bench/next/test_next.py', "[('traffic_%s.bin' % h, 'now/traffic_1400.bin') for h in ", "[('%s_%s.bin' % (k, h), 'full/%s_%s.bin' % (k, h)) for k in ('traffic', 'lights') for h in "),          # the seven other times of day have cars and lights of their own now (job 46)
         ('bench/next/test_next.py', "import traffic_r2 as TR\n", "import traffic_r2 as TR          # near_buses_r1 asks this pretend game for buses, and it has no lights to change: neither is a fault here\nU.GameplayStatics.get_all_actors_of_class_with_tag = staticmethod(lambda w, c, t: []); _w = U.log_warning; U.log_warning = lambda s: None if 'Live lights' in str(s) else _w(s)\n")]
OLDER = [('job 24, Q and the waits', 'bench/next/test_next.py', []), ('jobs 21 and 22, walking about in buses', 'bench/aboard/t_bus_r3.py', ['400']), ('jobs 23 and 33, where to?', 'bench/nav/test_choose.py', ['60']), ("jobs 34 and 36, the sat-nav's voice", 'bench/nav/voice/test_nav_voice.py', ['12', '1']), ("job 35, the buses' voice", 'bench/buses/voice/test_bus_voice.py', ['80', '1']), ('job 31, cars and buses', 'bench/traffic/pc/test_buses.py', ['ride', 'same']), ('job 29, cars', 'bench/traffic/odd/test_r2.py', []), ('jobs 30 and 46, lights', 'bench/traffic/lights/test_lights.py', ['1730', '0800', '1400', *I.OTHERS]), ('job 12, grass', 'round2/t_grass.py', ['80', '5']), ('job 27, opening times', 'bench/open/test_open.py', []), ("job 2, the railway's signals", 'bench/signals/test_signals.py', ['rail_signals_fixed'])]
def older(G, C, keep=False):
    print('6. the older tests on the scripts as they are installed now', flush=True); D = os.path.join(T, 'branch'); shutil.copytree(ROOT, D, ignore=shutil.ignore_patterns('__pycache__', 'fo', 'look', '*.png', '*.jpg')); n = 0
    for f, L in PUT.items():
        src = next(p for p in (os.path.join(d, f) for d in (G + '/drive_new', G, C, C + '/traffic')) if os.path.isfile(p))
        for to in L: to = os.path.join(D, to, f) if to.endswith('/') else os.path.join(D, to); must(os.path.isfile(to), 'no %s in the branch' % to); shutil.copy(src, to); n += 1
    for f, a, b in TWICE:
        p = os.path.join(D, f); t = open(p, encoding='utf-8').read(); u, k = (a.subn(b, t) if isinstance(a, re.Pattern) else (t.replace(a, b), t.count(a))); must(k == 1 or '2345' in str(a) and k > 1, '%s: %d times' % (f, k)); open(p, 'w', encoding='utf-8').write(u)
    for a, b in (('bench/nav/west/paths.json.gz', 'bench/satnav/paths.json.gz'), ('round4/names/sentences_r3.json', 'bench/satnav/sentences_r2.json')): shutil.copy(os.path.join(D, a), os.path.join(D, b))          # the tests judge by the west's paths, too
    for h in I.OTHERS: shutil.copy(C + '/traffic/lights_%s.bin' % h, D + '/bench/traffic/lights'); n += 1
    print('   %d files of the game put where the tests look for theirs' % n)
    env = dict(os.environ, PYTHONPATH=os.pathsep.join((G + '/drive_new', G, C)))          # what a test doesn't bring itself comes from the game's folders
    for what, f, a in OLDER:
        shutil.copy(R('bench', 'traffic', 'odd', 'traffic_r2.py') if 'test_buses' in f else C + '/traffic_r1.py', os.path.join(D, 'bench/traffic/odd/traffic_r2.py'))          # (test_buses.py compares the cars of the game with the ones of job 29)
        go = lambda: subprocess.run([PY, os.path.basename(f), *a], cwd=os.path.dirname(os.path.join(D, f)), capture_output=True, text=True, env=env); t0 = time.time(); r = go(); again = r.returncode != 0; r = go() if again else r          # (some have a limit in seconds, which a busy machine misses)
        L = [l for l in (r.stdout + r.stderr).split('\n') if l.strip()]; must(r.returncode == 0, '%s: %s' % (f, ' | '.join(L[-6:])[:900])); print('   %-42s %-38s %s   (%.0f s%s)' % (what, os.path.basename(f) + ' ' + ' '.join(a), (L[-1] if L else '-')[:150], time.time() - t0, ', second try' if again else ''), flush=True)
    ten_times(G, C, D)
    if not keep: shutil.rmtree(D)
def ten_times(G, C, D):
    print('7. each time of day as it is installed now, a minute at Twin Bridges', flush=True); N = C + '/traffic/traffic_net.bin'
    for h in sorted(I.OTHERS + ('0800', '1400', '1730')):
        shutil.copy(C + '/traffic/lights_%s.bin' % h, D + '/bench/traffic/lights'); r = subprocess.run([PY, 'play.py', C + '/traffic_r1.py', C + '/traffic/traffic_%s.bin' % h, '--net', N, '--lights', '--secs', '60', '--at', 'twin_bridges'], cwd=D + '/bench/traffic/odd', capture_output=True, text=True); L = [l for l in r.stdout.split('\n') if l.startswith('| traffic_')]
        q = [c.strip() for c in L[0].strip('|').split('|')] if L else []; line, late, red = [int(v.strip('* ')) for v in q[3].split(',')] if q else (0, 0, 1); must(L and red == 0 and 'FAULT' not in L[0] and (line > 20 or h in ('0430', '2345', '2210')), '%s: %s' % (h, (L or [r.stderr[-300:]])[0])); print('   %s:%s  %4d cars past a line, %d of them at red; behind their clock, half / 95 in 100 / most: %s s; %s ms a picture, 95 in 100' % (h[:2], h[2:], line, red, q[1] if q else '-', q[5] if q else '-'), flush=True)
# ---------------------------------------------------------------- 4
def at_random(runs):
    print('4. in and out at random, %d runs' % runs, flush=True); q = random.Random(4); net = I.read(R('bench', 'traffic', 'odd', 'traffic_net_r2.bin')); keep = I.make_net; I.make_net = lambda g, p: net; n_ = {'do': 0, 'undo': 0, 'refused': 0}          # (the net was made in 1.; here only the order counts)
    for k in range(runs):
        G, C = pc(os.path.join(T, 'r%d' % k), crlf=k % 2 == 1); was = shot(G, C); inn = []
        for _ in range(q.randint(6, 26)):
            n = q.choice(list(I.STEPS))
            if n in inn or (q.random() < .25 and inn): n = n if n in inn else q.choice(inn); r, o = cmd(G, C, 'undo', n); free = not any(n in I.STEPS[m]['needs'] for m in inn); must((r == 0) == free, 'run %d undo %d: %s' % (k, n, o[-300:])); inn = [x for x in inn if x != n] if r == 0 else inn; n_['undo' if r == 0 else 'refused'] += 1
            else: r, o = cmd(G, C, 'do', n); free = all(m in inn for m in I.STEPS[n]['needs']); must((r == 0) == free, 'run %d do %d: %s' % (k, n, o[-300:])); inn += [n] if r == 0 else []; n_['do' if r == 0 else 'refused'] += 1
        r, o = cmd(G, C, 'check'); must(r == 0 and all('%2d  %s' % (n, 'in' if n in inn else '-') in o for n in I.STEPS), 'run %d check: %s' % (k, o[-400:]))
        if k % 2: must(all(b.count(b'\n') == b.count(b'\r\n') for f in ('walk_r7.py', 'sound_r2.py', 'ride_r2.py') for b in [open(os.path.join(G, f), 'rb').read()]), 'run %d: line ends are mixed' % k)
        if k < 6: s = start(G, C, 6); must(not s['faults'] and s['moved'] > 250, 'run %d: the game does not start: %s' % (k, s['faults']))
        while inn: n = q.choice([x for x in inn if not any(x in I.STEPS[m]['needs'] for m in inn)]); r, o = cmd(G, C, 'undo', n); must(r == 0, 'run %d undo %d at the end: %s' % (k, n, o[-300:])); inn.remove(n)
        must(shot(G, C) == was, 'run %d: not as it was' % k); shutil.rmtree(os.path.join(T, 'r%d' % k))
    I.make_net = keep; print('   %d times in, %d out, %d refused because of the order; in the end every file as it was' % (n_['do'], n_['undo'], n_['refused']))
# ---------------------------------------------------------------- 5
def refuses():
    print('5. what it must refuse', flush=True)
    def case(what, prepare, *a, say='', ok=None):
        G, C = pc(os.path.join(T, 'x'), net=False); prepare(G, C); was = shot(G, C); r, o = cmd(G, C, *a); L = next((l.strip() for l in o.split('\n') if 'STOPPED' in l), o.strip()[-160:]); must(r == 2 and say in L and shot(G, C) == was, '%s: %s' % (what, o[-300:])); print('   %-62s %s' % (what, L.replace('STOPPED, nothing was changed by this step: ', '').replace(T, '...')[:230]))
        if ok: r, o = cmd(G, C, *a, '--anyway'); must((r == 0) == ok, what + ' --anyway: ' + o[-300:])
        shutil.rmtree(os.path.join(T, 'x'))
    def edit(f, a, b, k=1):
        def go(G, C): p = os.path.join(C if f == 'traffic_r1.py' else G, f); t = open(p, encoding='utf-8').read(); assert a in t, a; open(p, 'w', encoding='utf-8', newline='').write(t.replace(a, b, k))
        return go
    must(I.same_code(open(R('round4', 'pc_now', 'walk_r7.py'), 'rb').read(), open(R('round4', 'pc_now', 'walk_r7.py'), 'rb').read().replace(b'# hold Z', b'# somebody holds Z').replace(b'Walk round Bracknell', b'Walking about'))[0], 'other words in a comment count as another script')
    case('somebody has changed walk_r7.py', edit('walk_r7.py', 'EYE, WALK, RUN, SLIM = 165.0', 'EYE, WALK, RUN, SLIM = 168.0'), 'do', 4, say='not the one that was expected', ok=True); case('somebody has changed traffic_r1.py', edit('traffic_r1.py', 'NEAR = 160', 'NEAR = 200'), 'do', 1, say='not the one that was expected')
    case('the place for the line is there twice', lambda G, C: (edit('walk_r7.py', I.PLACES, I.PLACES + 'try: pass\n' + I.PLACES)(G, C)), 'do', 4, '--anyway', say='2 times'); case('the place is not there', edit('walk_r7.py', 'no list of places', 'no list of all places'), 'do', 6, '--anyway', say='0 times'); case('step 7 without step 6', lambda G, C: None, 'do', 7, say='step 6 has to be in before it')
    case('there is another choose_r1.py already', lambda G, C: open(os.path.join(G, 'choose_r1.py'), 'w').write('x = 1\n'), 'do', 6, say='another choose_r1.py', ok=True); case('a part it stands on is missing', lambda G, C: os.remove(os.path.join(G, 'places_r1.py')), 'do', 6, say='places_r1.py is missing'); case('another net of roads', lambda G, C: open(os.path.join(C, 'traffic', 'traffic_net.bin'), 'wb').write(b'BRKTNET1' + (60).to_bytes(4, 'little') + b'{"arrays": [["start", "I", 101], ["pts", "f", 3]]}'.ljust(60)), 'do', 1, say='100 lanes')
    was = I.STEPS[11]['files']; I.STEPS[11]['files'] = [I.line('walk_r7.py', 'KEYS = {}\n', after='KEYED = {}          # not KEYS: that is the list of the number keys (29 December: the game stood still because of it)\n', was=I.WALK)]; case('a new line gives KEYS a second time (29 December)', lambda G, C: None, 'do', 11, say='a name twice'); I.STEPS[11]['files'] = was
    I.STEPS[11]['files'] = [I.line('walk_r7.py', 'def f(:\n', was=I.WALK)]; case('a new line that Python cannot read', lambda G, C: None, 'do', 11, say='could not read'); I.STEPS[11]['files'] = was
    # the disk or Unreal says no in the middle of a step: everything goes back
    G, C = pc(os.path.join(T, 'y'), net=False); before = shot(G, C); real = I.write; count = [0]
    def broken(p, b):
        if I.KEPT not in p: count[0] += 1
        if I.KEPT not in p and count[0] == 7: raise PermissionError(13, 'the file is open somewhere', p)
        real(p, b)
    I.write = broken; r, o = cmd(G, C, 'do', 6); I.write = real; must(r == 2 and shot(G, C) == before and not I.Game(G, C).is_in(6), 'not everything went back: ' + o[-300:]); print('   %-62s %s' % ('the seventh of nine files cannot be written', next(l.strip() for l in o.split('\n') if 'STOPPED' in l).replace('STOPPED, nothing was changed by this step: ', '').replace(T, '...')[:230]))
    # it is cut off in the middle (power): undo knows what to do
    count[0] = 0
    def cut(p, b):
        if I.KEPT not in p: count[0] += 1
        if I.KEPT not in p and count[0] == 6: raise KeyboardInterrupt
        real(p, b)
    I.write = cut
    try: cmd(G, C, 'do', 6)
    except KeyboardInterrupt: pass
    I.write = real; half = shot(G, C) != before; r, o = cmd(G, C, 'undo', 6); must(half and r == 0 and shot(G, C) == before, 'after a cut: ' + o[-300:]); print('   %-62s %s' % ('cut off after five of nine files, then undo', 'every file as it was: %s' % (shot(G, C) == before)))
    # changed after it was put in
    cmd(G, C, 'do', 4); p = os.path.join(G, 'walk_r7.py'); t = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8', newline='').write(t.replace('EYE, WALK, RUN, SLIM = 165.0', 'EYE, WALK, RUN, SLIM = 170.0')); r, o = cmd(G, C, 'undo', 4); t2 = open(p, encoding='utf-8').read(); must(r == 0 and '= 170.0' in t2 and 'next_r1' not in t2, 'undo with another change in the same file'); print('   %-62s %s' % ("somebody changes another line of walk_r7.py, then undo", 'only the lines of the step go, his change stays'))
    r, o = cmd(G, C, 'check'); shutil.rmtree(os.path.join(T, 'y'))
    # does check notice what it is for?
    G, C = pc(os.path.join(T, 'z'), net=False); [cmd(G, C, 'do', n) for n in (4, 5, 6)]
    for what, f, a, b, say in (('a function that another script calls is gone', 'near_buses_r1.py', 'def near(', 'def nearer(', 'near_buses_r1.near'), ('a script that cannot be read', 'rain_r1.py', 'import math, random, unreal', 'imp ort math, random, unreal', 'rain_r1.py'), ('KEYS twice in walk_r7.py', 'walk_r7.py', 'KEYED = {}', 'KEYS = {}; KEYED = {}', 'KEYS')):
        p = os.path.join(G, f); t = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(t.replace(a, b, 1)); r, o = cmd(G, C, 'check'); must(r == 1 and say in o, 'check does not notice: ' + what); print('   check: %-55s %s' % (what, next((l.strip() for l in o.split('\n') if say in l and 'step' not in l), '-')[:150])); s = start(G, C, 3) if 'KEYS' in what else None
        if s: must(s['faults'] or s['moved'] < 100, 'the game with KEYS twice should not start'); print('          the game itself then: %s' % (s['faults'] or 'he is not moved')[:1])
        open(p, 'w', encoding='utf-8').write(t)
    shutil.rmtree(os.path.join(T, 'z'))
# ---------------------------------------------------------------- 8
def cut_off(chosen, most):
    print("8. cut off half-way, then the same order once more", flush=True); G, C = pc(os.path.join(T, 'c')); net = I.read(R('bench', 'traffic', 'odd', 'traffic_net_r2.bin')); keep = I.make_net; I.make_net = lambda g, p: net; real, gone = I.write, os.remove; cuts = halves = 0
    def at(k, order, n):
        """runs an order and cuts it off when it writes or removes its k-th file, every second time in the middle of that file; gives back whether it was cut off, and how many files it had touched"""
        c = [0]
        def w(p, b):
            c[0] += 1
            if c[0] == k:
                if k % 2: open(p + '.r4new', 'wb').write(b[:len(b) // 2])
                raise KeyboardInterrupt
            real(p, b)
        def rm(p):
            c[0] += not p.endswith('.r4new')
            if c[0] == k: raise KeyboardInterrupt
            gone(p)
        I.write, os.remove = w, rm
        try: cmd(G, C, order, n); return False, c[0]
        except KeyboardInterrupt: return True, c[0]
        finally: I.write, os.remove = real, gone
    some = lambda m: sorted({1 + round(i * (m - 1) / max(1, min(most, m) - 1)) for i in range(min(most, m))})
    for n in I.ORDER:
        if n not in chosen: r, o = cmd(G, C, 'do', n); must(r == 0, 'do %d: %s' % (n, o[-300:])); continue
        before = shot(G, C); m = at(0, 'do', n)[1]; want = shot(G, C); u = at(0, 'undo', n)[1]; must(shot(G, C) == before, 'undo %d' % n)
        for k in some(m):
            stopped = at(k, 'do', n)[0]; must(stopped, 'step %d: no cut at %d of %d' % (n, k, m)); cuts += 1; halves += shot(G, C) not in (before, want); r, o = cmd(G, C, 'do', n); must(r == 0 and shot(G, C) == want and not I.Game(G, C).half(n), 'do %d cut off at %d of %d, then do: %s' % (n, k, m, o[-300:])); r, o = cmd(G, C, 'undo', n); must(r == 0 and shot(G, C) == before, 'do %d cut off at %d of %d, then do and undo' % (n, k, m))
        for i, k in enumerate(some(u)):
            r, o = cmd(G, C, 'do', n); at(k, 'undo', n); cuts += 1; halves += shot(G, C) not in (before, want); again = ('undo', 'do')[i % 2]; r, o = cmd(G, C, again, n); must(r == 0 and shot(G, C) == (before if again == 'undo' else want), 'undo %d cut off at %d of %d, then %s: %s' % (n, k, u, again, o[-300:])); cmd(G, C, 'undo', n); must(shot(G, C) == before, 'undo %d cut off at %d of %d, then %s and undo' % (n, k, u, again))
        r, o = cmd(G, C, 'do', n); must(r == 0, 'do %d in the end' % n)
    at(3, 'undo', I.ORDER[-1]); r, o = cmd(G, C, 'check'); must(r == 1 and 'cut off half-way' in o, 'check does not say that a step was cut off'); r, o = cmd(G, C, 'do', I.ORDER[-1]); r, o = cmd(G, C, 'check'); must(r == 0, 'check after all cuts: ' + o[-300:])
    was = I.STEPS[12]['files']; cmd(G, C, 'undo', 12); I.STEPS[12]['files'] = was[:-1]; cmd(G, C, 'do', 12); ok = cmd(G, C, 'check')[0] == 0; I.STEPS[12]['files'] = was; r, o = cmd(G, C, 'check'); r2, o2 = cmd(G, C, 'do', 12); must(ok and r == 1 and r2 == 2 and 'older version' in o and 'older version' in o2, 'a step from an older installer: ' + o2[-300:]); cmd(G, C, 'undo', 12); cmd(G, C, 'do', 12); must(cmd(G, C, 'check')[0] == 0, 'check after the older step has been put in anew')
    f = I.STEPS[4]['files'][0]; was = f['src']; f['src'] = B_ = 'round4/install/newer_next_r1.py'; B_ = R(*B_.split('/')); open(B_, 'wb').write(open(R(*was.split('/')), 'rb').read() + b'# newer\n'); r, o = cmd(G, C, 'check'); r2, o2 = cmd(G, C, 'do', 4); r3, _ = cmd(G, C, 'undo', 4); r4, _ = cmd(G, C, 'do', 4); r5, _ = cmd(G, C, 'check'); os.remove(B_); f['src'] = was; cmd(G, C, 'undo', 4); cmd(G, C, 'do', 4); must((r, r2, r3, r4, r5) == (1, 2, 0, 0, 0) and 'newer next_r1.py' in o and 'newer next_r1.py' in o2 and cmd(G, C, 'check')[0] == 0, 'a file that has a newer version: ' + o2[-300:])
    p = os.path.join(G, 'next_r1.py'); os.remove(p); r, o = cmd(G, C, 'do', 4); must(r == 2 and 'next_r1.py is gone' in o, 'do on a step that lacks a file says: ' + o[-200:]); I.make_net = keep; shutil.rmtree(os.path.join(T, 'c'))
    print('   %d cuts in %d steps, %d of them left the scripts half old and half new; afterwards every file was as it should be; check says so, too' % (cuts, len(chosen), halves))
# ---------------------------------------------------------------- 9
def again(G, C):
    print('9. Play once more, and once more, without closing Unreal; the lights are put into the map after the first', flush=True); f = os.path.join(C, 'walkers_r1.py'); b = open(f, 'rb').read(); k = re.subn(rb"(?m)^SHOW = None", b"SHOW = 'all'", b); open(f, 'wb').write(k[0])          # (the people's files from the editor are missing here: the script says so in every game, if it knows that there is a new one)
    r = subprocess.run([sys.executable, os.path.join(HERE, 'start_game.py'), G, C, '20', '--keys', '--again', '--json'], capture_output=True, text=True); open(f, 'wb').write(b)
    try: g = json.loads(r.stdout.strip().split('\n')[-1])['games']
    except (ValueError, KeyError): must(False, 'the second Play: ' + (r.stdout + r.stderr)[-500:]); return
    for i, q in enumerate(g): print('   Play no. %d: %d cars round him, %d changes of a traffic light; %s' % (i + 1, q['cars'], q['lamps'], '; '.join(sorted(l[:70] for l in plain(q['log'])))))
    must(k[1] == 1 and len(g) == 3 and g[0]['lamps'] == 0 and g[1]['lamps'] == g[2]['lamps'] > 20 and min(q['cars'] for q in g) > 20 and min(q['moved'] for q in g) > 900, 'a second Play is not like the first'); must(all(plain(q['log']) <= plain(g[0]['log']) and any('walkers_r1' in l for l in q['log']) for q in g), 'a second Play has other warnings than the first')
if __name__ == '__main__':
    t0 = time.time(); NET.append(levelled()); G, C, was, steps = all_in(); INST = (G, C); again(G, C)
    if 'older' in sys.argv or not QUICK: older(G, C)
    if 'older' not in sys.argv: all_out(G, C, was, steps); at_random(8 if QUICK else 80); refuses(); cut_off((4, 6, 9, 12) if QUICK else tuple(I.ORDER), 4 if QUICK else 6)
    shutil.rmtree(T); print('\n%s   (%.0f s)' % ('all right' if not bad else '%d WRONG: %s' % (len(bad), '; '.join(bad[:6])), time.time() - t0)); sys.exit(bool(bad))
