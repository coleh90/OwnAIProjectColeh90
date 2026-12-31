"""The sat-nav with the west of the town (job 33).   python3 test_west.py [folder for the working copy] [quick]

1 places   a way by car from Bracknell station to every place in the west and back, and on foot
2 stops    where the car stops now at the places that RESULTS_23.md names as too far on foot
3 same     2,000 ways between other parts of the town: the same points and the same turns as before?
4 seam     where the two halves meet: do they hold together, and does a road end there that shouldn't?
5 tests    the tests that were there, with the new files, in a working copy: test_route.py, test_walk.py, test_choose.py, t_nav.py (not with quick)"""
import collections, json, math, os, random, re, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); BENCH = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(BENCH, 'satnav')]
import make_west as MW, route_r1 as R, walk_route_r2 as W
P = json.load(open(os.path.join(BENCH, 'satnav', 'places.json'), encoding='utf-8')); STOPS = json.load(open(os.path.join(HERE, 'car_stops.json'), encoding='utf-8'))['stops']; WAS = json.load(open(os.path.join(BENCH, 'nav', 'car_stops.json'), encoding='utf-8'))['stops']; bad = []
WHY = {"King's Academy Easthampstead Park": "its drive is private, and no car stops there.  Really it is nearer than before: 210 m on foot to the drive and 69 m across the grounds (from the old spot 375 and 69 m); car_stops.py counts metres beside the paths and on private ways several times over", 'Newbold College': 'all roads of the college are private', 'Cain Road, Amen Corner': 'Cain Road is a 40 mph road, where no car stops; this is the nearest car park'}          # looked up in the raw data
KNOWN = {frozenset(('Capercaillie Close', 'Grouse Meadows')): 'two streets that end 6 m apart; OpenStreetMap had the same gap on 31 December 2026, and no path across'}
EDGE = 484900.0          # the old road data end at about this easting, between N 166800 and 172100
west = lambda x, y: x < EDGE + 60.0 and 166700.0 < y < 172200.0
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what)
def flat(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def places():
    L = [p for p in P if p['east'] < 484890.0 and 166700.0 < p['north'] < 172200.0]; st = STOPS['Bracknell station']; print('\n1. from Bracknell station to the %d places in the west and back\n| place | by car there | back | the car stops | before | on foot from the station |\n|---|---|---|---|---|---|' % len(L)); R.load(os.path.join(HERE, 'route.bin')); W.load(os.path.join(HERE, 'walk_r2.bin')); S = next(p for p in P if p['name'] == 'Bracknell station')
    for p in L:
        s = STOPS.get(p['name'])
        if not s: must(False, 'no stop for ' + p['name']); continue
        a = R.find(st[0], st[1], 0.0, s[0], s[1]); b = R.find(s[0], s[1], 0.0, st[0], st[1]); f = W.find(S['east'], S['north'], 0.0, p['east'], p['north']); must(a and b and f, 'no way to or from ' + p['name'])
        if a and b and f:
            print('| %s | %.1f km, %.0f min | %.1f km, %.0f min | %s, %d m on foot | %d m | %.1f km |' % (p['name'], a['metres'] / 1000, a['seconds'] / 60, b['metres'] / 1000, b['seconds'] / 60, s[3], s[2], WAS[p['name']][2], f['metres'] / 1000)); must(max(a['metres'], b['metres']) < 2.6 * flat(s, st) + 800, 'a long way round to ' + p['name']); must(flat(a['points'][-1], s) < 25 and flat(b['points'][0], s) < 25, 'the way ends elsewhere: ' + p['name'])
    return L
def stops():
    print('\n2. the places that were too far on foot (RESULTS_23.md), and all others in the west')
    for n in ('Coppid Beech Hotel', 'John Nike ski slope', "Jennett's Park, Sparrowhawk Way", "Jennett's Park, the shop and school", 'Easthampstead Park', "King's Academy Easthampstead Park", 'Newbold College', 'Cain Road, Amen Corner', 'London Road, Amen Corner', "The Jack o'Newbury"):
        s, o = STOPS[n], WAS[n]; print('   %-38s %4d m before, now %3d m (%s)%s' % (n, o[2], s[2], s[3], '' if s[2] <= 60 else ': ' + WHY.get(n, 'WHY?'))); must(s[2] <= 60 or n in WHY, 'more than 60 m: ' + n)
    M = [(STOPS[n][2], WAS[n][2]) for n in STOPS if n in WAS]; more = [n for n in STOPS if n in WAS and STOPS[n][2] > WAS[n][2] + 5]; print('   all %d places: on foot half within %d m (before %d), 9 in 10 within %d m (before %d); further than before: %s' % (len(M), *(sorted(q[k] for q in M)[int(f * len(M))] for f in (.5, .9) for k in (0, 1)), more or 'none'))
def same(n=2000):
    q = random.Random(33); L = [s for s in STOPS.values() if not west(s[0], s[1])]; pairs = []
    while len(pairs) < n:
        a, b = q.choice(L), q.choice(L)
        if a is not b: pairs.append((a, b, q.uniform(0, 360)))
    def run(f): R._nav = None; R.load(f); return [R.find(a[0], a[1], h, b[0], b[1]) for a, b, h in pairs]
    A = run(os.path.join(BENCH, 'nav', 'route.bin')); B = run(os.path.join(HERE, 'route.bin')); C = collections.Counter(); faster = []; odd = []
    for (a, b, h), x, y in zip(pairs, A, B):
        if x is None or y is None: C['none before and now' if x is None and y is None else 'found only %s' % ('now' if y else 'before')] += 1; must(not (x and y is None), 'a way is gone'); continue
        same_ = len(x['points']) == len(y['points']) and all(flat(p, r) < .03 for p, r in zip(x['points'], y['points'])); t = [(round(k['at']), k['kind'], k['exit'], k['road']) for k in x['turns']] == [(round(k['at']), k['kind'], k['exit'], k['road']) for k in y['turns']]
        if same_ and t: C['the same'] += 1
        elif any(west(*p) for p in y['points'] + x['points']): C['touches the west'] += 1; faster.append(x['seconds'] - y['seconds']); must(y['seconds'] < x['seconds'] + 20, 'slower through the west by %.0f s' % (y['seconds'] - x['seconds']))
        else: C['another way, although it stays out of the west'] += 1; odd.append((x['seconds'] - y['seconds'], a[3], b[3]))
    print('\n3. %d ways between places outside the west: %s%s' % (n, ', '.join('%s %d' % k for k in C.most_common()), '; those through the west are %.0f s quicker on average (at most %.0f)' % (sum(faster) / len(faster), max(faster)) if faster else '')); must(not odd, 'changed: %s' % odd[:3])
def seam():
    A, B = (MW.read(f)['ways'] for f in (os.path.join(BENCH, 'satnav', 'roads.json.gz'), os.path.join(HERE, 'roads_west.json.gz'))); cm = lambda p: (round(p[0] * 100), round(p[1] * 100)); at = collections.defaultdict(set); arms = collections.Counter(); cars = lambda t: t.get('highway') not in ('footway', 'cycleway', 'path', 'steps', 'busway', 'track') and not any(t.get(k) == 'no' for k in ('access', 'vehicle', 'motor_vehicle', 'motorcar'))
    for h, L in ((0, A), (1, B)):
        for i, w in enumerate(L):
            for k, p in enumerate(w['points']): at[cm(p)].add((h, i)); arms[cm(p)] += (k > 0) + (k < len(w['points']) - 1)
    J = [p for p, s in at.items() if {h for h, _ in s} == {0, 1}]; new = {i for p in J for h, i in at[p] if h == 1}; print('\n4. %d points lie in both halves; %d roads of the west meet an old one there' % (len(J), len(new)))
    # one network?  who can be reached from the station and get back, over the roads that cars may use
    R._nav = None; nav = R.load(os.path.join(HERE, 'route.bin')) or R._nav; st = STOPS['Bracknell station']; q = random.Random(5); cut = []; n = 0
    for w in B:
        if not cars(w['tags']) or w['tags'].get('access') in ('private', 'customers', 'delivery') or sum(flat(a, b) for a, b in zip(w['points'], w['points'][1:])) < 15: continue
        m = w['points'][len(w['points']) // 2]; a = R.find(st[0], st[1], 0.0, *m); b = R.find(m[0], m[1], 0.0, st[0], st[1]); n += 1; near = lambda r, k: r and flat(r['points'][k], m) < 30
        if not (near(a, -1) and near(b, 0)): cut.append((w['tags'].get('name') or w['tags'].get('highway'), [round(v) for v in m]))
    print('   %d roads of the west that cars may use: %d can be reached from the station and left again.  The other %d: %s (in the old half 5 in 100 service roads are cut off in the same way: by private roads, or because they touch no other road in the data)' % (n, n - len(cut), len(cut), ', '.join('%s %d' % q for q in collections.Counter(q[0] for q in cut).most_common()))); must(len(cut) <= .055 * n, 'cut off: %d' % len(cut))
    ends = []          # a road that ends near the seam although another road goes by close to it
    segs = [(a, b, h, i) for h, L in ((0, A), (1, B)) for i, w in enumerate(L) if cars(w['tags']) for a, b in zip(w['points'], w['points'][1:]) if min(a[0], b[0]) < EDGE + 200]
    for h, L in ((0, A), (1, B)):
        for i, w in enumerate(L):
            if not cars(w['tags']): continue
            for p, r in ((w['points'][0], w['points'][1]), (w['points'][-1], w['points'][-2])):
                if arms[cm(p)] != 1 or not (min(flat(p, (x / 100, y / 100)) for x, y in J) < 120 or abs(p[0] - EDGE) < 60 and h == 0): continue
                best = min(((_to(p, a, b), g, j) for a, b, g, j in segs if (g, j) != (h, i) and abs(a[0] - p[0]) < 150 and abs(a[1] - p[1]) < 150), default=(1e9, 0, 0)); ends.append((best[0], h, w['tags'].get('name') or w['tags'].get('highway'), [round(v) for v in p], (A, B)[best[1]][best[2]]['tags'].get('name') or (A, B)[best[1]][best[2]]['tags'].get('highway'), best[1]))
    near = [e for e in ends if e[0] < 8.0 and e[1] != e[5] and frozenset((e[2], e[4])) not in KNOWN]; print('   %d roads end near the seam; %d of them less than 8 m from a road of the other half without joining it%s' % (len(ends), len(near), ': %s' % near[:6] if near else '')); must(not near, 'loose ends at the seam')
    main = [e for e in ends if e[2] not in ('service', 'track') and not e[2].endswith(('Close', 'Court', 'Mews', 'Place', 'Gardens', 'Way', 'Drive', 'Lane', 'Crescent', 'Chase', 'Copse', 'Green', 'Rise', 'Walk', 'Keep', 'Corner', 'Lea', 'End'))]; print('   known: %s' % '; '.join('%s: %s' % (' and '.join(sorted(k)), v) for k, v in KNOWN.items())); print('   other ends there that are no close, court or service road (streets shut at one end since the bypass was built, or parts of an estate): %s' % ', '.join(sorted({'%s %s' % (e[2], e[3]) for e in main})))
def _to(p, a, b): dx, dy = b[0] - a[0], b[1] - a[1]; f = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9))); return math.hypot(a[0] + f * dx - p[0], a[1] + f * dy - p[1])
def tests(to):
    print('\n5. the tests that were there, in the working copy with the new files'); MW.copy(to); b = os.path.join(to, 'bench')
    for f, d in (('car_stops.json', 'nav'), ('route.bin', 'nav'), ('walk_r2.bin', 'satnav')): open(os.path.join(b, d, f), 'wb').write(open(os.path.join(HERE, f), 'rb').read())
    open(os.path.join(b, 'satnav', 'sentences_r2.json'), 'wb').write(open(os.path.join(HERE, 'sentences_r3.json'), 'rb').read()); subprocess.run([sys.executable, '-c', "import walk_route_r1 as W; W.build('paths.json.gz', 'walk.bin', 'roads.json.gz')"], cwd=os.path.join(b, 'satnav'), check=True)
    for d, a in (('bench/satnav', ['test_route.py']), ('bench/satnav', ['test_walk.py']), ('bench/nav', ['test_choose.py']), ('round2', ['t_nav.py', 'nav_r3', 'calls', 'drives'])):
        t = time.time(); r = subprocess.run([sys.executable, *a], cwd=os.path.join(to, d), capture_output=True, text=True); O = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]; wrong = [l for l in O if re.search(r'\bWRONG\b|^Traceback|^\w*Error\b', l) and not re.search(r'\sok\s', l)]; print('   %s: exit %d, %.0f s; %d lines with a fault%s; last line: %s' % (' '.join(a), r.returncode, time.time() - t, len(wrong), ' (%s)' % wrong[0][:160] if wrong else '', O[-1][:200] if O else '-'), flush=True); must(r.returncode == 0 and not wrong, a[0]); open(os.path.join(to, a[0] + '.txt'), 'w').write(r.stdout + r.stderr)
if __name__ == '__main__':
    places(); stops(); same(); seam()
    if 'quick' not in sys.argv: tests(next((a for a in sys.argv[1:] if a != 'quick'), os.path.join(tempfile.gettempdir(), 'west_test')))
    print('\nall right' if not bad else '\n%d things wrong' % len(bad)); sys.exit(bool(bad))
