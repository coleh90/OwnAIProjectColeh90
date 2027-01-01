"""python3 t_walk.py walk_route_r1 [trips 600]     the way on foot, judged from the raw roads and paths alone (job 21)

A crossing at road level: the way passes a point of a main road from one side to the other.  A crossing over or under it: the two lines cross without a common point.
Crossings of the same road within 40 m of each other (two carriageways, islands) count once."""
import collections, gzip, importlib, json, math, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); SAT = os.path.join(HERE, '..', 'bench', 'satnav'); sys.path[:0] = [HERE, SAT]
import raw
NAME = sys.argv[1] if len(sys.argv) > 1 else 'walk_route_r1'; WR = importlib.import_module(NAME)
MAIN = ('trunk', 'primary', 'secondary', 'tertiary'); cls = lambda t: t.get('highway', '').replace('_link', ''); cm = lambda p: (round(p[0] * 100), round(p[1] * 100))
ROADS = raw.ways('roads'); PATHS = raw.ways('paths'); BIG = [w for w in ROADS if cls(w['tags']) in MAIN]
AT = collections.defaultdict(list)          # point -> [(way, index)] of main roads
for w in BIG:
    for i, p in enumerate(w['points']): AT[cm(p)].append((w, i))
GRID = collections.defaultdict(list)          # pieces of main roads by squares of 50 m
for w in BIG:
    for p, q in zip(w['points'], w['points'][1:]):
        for gx in range(int(min(p[0], q[0]) // 50), int(max(p[0], q[0]) // 50) + 1):
            for gy in range(int(min(p[1], q[1]) // 50), int(max(p[1], q[1]) // 50) + 1): GRID[(gx, gy)].append((p, q, w))
nm = lambda w: w['tags'].get('name') or w['tags'].get('ref') or w['tags']['highway']
key = lambda w: w['tags'].get('ref') or w['tags'].get('name') or w['tags']['highway']
def side(a, b, p): return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
def cross(p, q, a, b):
    """where two pieces cross inside both, or None"""
    d = (q[0] - p[0]) * (b[1] - a[1]) - (q[1] - p[1]) * (b[0] - a[0])
    if abs(d) < 1e-9: return None
    t = ((a[0] - p[0]) * (b[1] - a[1]) - (a[1] - p[1]) * (b[0] - a[0])) / d; u = ((a[0] - p[0]) * (q[1] - p[1]) - (a[1] - p[1]) * (q[0] - p[0])) / d
    return (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])) if .001 < t < .999 and .001 < u < .999 else None
def crossings(pts):
    """[(kind of road, 'level' or 'apart', east, north, road)] along a line of points"""
    out = []; P = [pts[0]]
    for p in pts[1:]:
        if math.dist(p, P[-1]) > .02: P.append(p)
    def add(w, how, x, y):
        for o in out:
            if o[1] == how and o[5] == key(w) and math.hypot(o[2] - x, o[3] - y) < 40: return
        out.append([cls(w['tags']), how, x, y, nm(w), key(w)])
    i = 1
    while i < len(P) - 1:
        L = AT.get(cm(P[i]))
        if L:
            for w, k in L:
                Q = w['points']; a, b = Q[max(0, k - 1)], Q[min(len(Q) - 1, k + 1)]; j = i          # as long as he walks along this road itself, the other side counts where he leaves it
                pts_w = {cm(q) for q in Q}
                while j + 1 < len(P) - 1 and cm(P[j + 1]) in pts_w: j += 1
                s0, s1 = side(a, b, P[i - 1]), None
                if j == i: s1 = side(a, b, P[i + 1])
                else:
                    m = [cm(q) for q in Q].index(cm(P[j])); c, d = Q[max(0, m - 1)], Q[min(len(Q) - 1, m + 1)]; s1 = side(c, d, P[j + 1])
                if s0 * s1 < 0 and cm(P[i - 1]) not in pts_w: add(w, 'level', *P[i])
        i += 1
    for p, q in zip(P, P[1:]):
        for g in {(int(p[0] // 50), int(p[1] // 50)), (int(q[0] // 50), int(q[1] // 50)), (int((p[0] + q[0]) / 2 // 50), int((p[1] + q[1]) / 2 // 50))}:
            for a, b, w in GRID.get(g, ()):
                if cm(a) in (cm(p), cm(q)) or cm(b) in (cm(p), cm(q)): continue
                x = cross(p, q, a, b)
                if x: add(w, 'apart', *x)
    return out
def grade_separated():
    """every underpass and bridge for walkers at a main road: [(east, north, road, way)]"""
    out = []
    for w in PATHS:
        if w['tags'].get('foot') == 'no' or w['tags'].get('access') in ('no', 'private'): continue
        for c in crossings(w['points']) if len(w['points']) > 1 else ():
            if c[1] == 'apart': out.append((c[2], c[3], c[5], w))
    return out
def build(name, big=None):
    old = dict(WR.BIG)
    if big is not None: WR.BIG.update({k: big for k in WR.BIG})
    WR.build(os.path.join(SAT, 'paths.json.gz'), name, os.path.join(SAT, 'roads.json.gz')); WR.BIG.update(old)
def trips(n, seed=3):
    q = random.Random(seed); P = raw.places(); out = []
    while len(out) < n:
        a, b = q.sample(P, 2); d = math.dist((a['east'], a['north']), (b['east'], b['north']))
        if 400 < d < 4000: out.append((a, b))
    return out
def main(n):
    build('/tmp/walk_a.bin'); build('/tmp/walk_0.bin', 0.0); T = trips(n); res = {}; U = grade_separated(); t0 = time.perf_counter()
    print('%s: %d places where a path goes under or over a main road; %d trips of 0.4 to 4 km between places' % (NAME, len({(round(u[0] / 20), round(u[1] / 20)) for u in U}), n))
    for label, file in (('with its liking for underpasses', '/tmp/walk_a.bin'), ('without', '/tmp/walk_0.bin')):
        WR.load(file); lev, sep, m = collections.Counter(), collections.Counter(), 0.0; R = []
        for a, b in T: r = WR.find(a['east'], a['north'], 0.0, b['east'], b['north']); C = crossings(r['points']); R.append((r, C)); m += r['metres']; lev.update(c[0] for c in C if c[1] == 'level'); sep.update(c[0] for c in C if c[1] == 'apart')
        res[label] = R; print('  %-32s crossings at road level: %s = %d; under or over: %s = %d; %.0f m a trip' % (label, ', '.join('%s %d' % (k, lev[k]) for k in MAIN), sum(lev.values()), ', '.join('%s %d' % (k, sep[k]) for k in MAIN), sum(sep.values()), m / n))
    lanes(res['with its liking for underpasses'])
    # where it still crosses a main road although there is an underpass within 150 m
    spots = collections.defaultdict(list); near = tot = 0
    for (a, b), (r, C) in zip(T, res['with its liking for underpasses']):
        for c in C:
            if c[1] != 'level' or c[0] == 'tertiary': continue
            tot += 1; L = sorted((math.hypot(u[0] - c[2], u[1] - c[3]), u) for u in U if u[2] == c[5] and math.hypot(u[0] - c[2], u[1] - c[3]) < 150)
            if L: near += 1; spots[(round(c[2] / 15), round(c[3] / 15), c[4], c[0])].append((a['name'], b['name'], c, L[0][0], L[0][1]))
    print('  trunk, primary and secondary roads crossed at road level: %d; with an underpass or bridge over the same road within 150 m: %d, at %d places:' % (tot, near, len(spots)))
    for k, l in sorted(spots.items(), key=lambda z: -len(z[1]))[:15]: c = l[0][2]; print('     %3d times  %-9s %-24s E %.0f N %.0f, underpass %3.0f m away   e.g. %s -> %s' % (len(l), k[3], k[2], c[2], c[3], l[0][3], l[0][0], l[0][1]))
    faults(n); times(); return res
def lanes(R):
    """how much of the ways lies on a one-way carriageway or a roundabout of a main road, where nobody walks"""
    by = {frozenset((cm(p), cm(q))): w for w in BIG for p, q in zip(w['points'], w['points'][1:])}; m, trips_ = collections.Counter(), collections.Counter()
    for r, _ in R:
        seen = set()
        for p, q in zip(r['points'], r['points'][1:]):
            w = by.get(frozenset((cm(p), cm(q))))
            if w: t = w['tags']; k = (cls(t), 'roundabout' if t.get('junction') == 'roundabout' else 'one-way' if t.get('oneway') in ('yes', '-1') else 'both ways'); m[k] += math.dist(p, q); seen.add(k)
        trips_.update(seen)
    print('  walks on the road itself: %s' % '; '.join('%s %s' % (k, ', '.join('%s %.0f m in %d trips' % (h, m[h, k], trips_[h, k]) for h in ('primary', 'secondary', 'tertiary'))) for k in ('roundabout', 'one-way', 'both ways')))
def times(n=300):
    T = trips(n, 77); all_, worst = [], []
    for a, b in T:
        t0 = time.perf_counter(); WR.find(a['east'], a['north'], 0.0, b['east'], b['north']); all_.append((time.perf_counter() - t0) * 1000)
        g = WR.find_steps(a['east'], a['north'], 0.0, b['east'], b['north']); L = []
        while True:
            t0 = time.perf_counter()
            try: next(g); L.append((time.perf_counter() - t0) * 1000)
            except StopIteration: L.append((time.perf_counter() - t0) * 1000); break
        worst.append(max(L))
    q = lambda l, f: sorted(l)[int(len(l) * f)]
    print('  time: a whole way %.1f ms on average, 95 in 100 under %.1f, at most %.1f; in slices the longest of each way %.2f ms on average, 95 in 100 under %.2f, at most %.2f' % (sum(all_) / n, q(all_, .95), max(all_), sum(worst) / n, q(worst, .95), max(worst)))
def faults(n):
    WR.load('/tmp/walk_a.bin'); T = trips(min(n, 400), 9); S = raw.Segs([w for w in ROADS + PATHS]); kind = collections.Counter(); ex = {}; words = bad_words = 0; under = bad_under = 0; private = 0.0; pm = 0; many = []
    by = collections.defaultdict(list)          # piece of a way -> tags
    for w in ROADS + PATHS:
        for p, q in zip(w['points'], w['points'][1:]): by[frozenset((cm(p), cm(q)))].append(w['tags'])
    for a, b in T:
        for steps in (True, False):
            r = WR.find(a['east'], a['north'], 0.0, b['east'], b['north'], steps)
            if r is None: kind['no way'] += 1; continue
            L = raw.Line(r['points']); T_ = [by.get(frozenset((cm(p), cm(q))), ()) for p, q in zip(L.p, L.p[1:])]
            priv = [bool(t) and all(x.get('access') in ('private', 'no') and x.get('foot') not in ('yes', 'designated', 'permissive', 'destination') for x in t) for t in T_]; pub = [i for i, t in enumerate(T_) if t and not priv[i]]
            if abs(L.m - r['metres']) > .5: kind['length does not fit the points'] += 1
            for i, t in enumerate(T_):
                if not t: continue
                on = L.d[i]; mid = pub and pub[0] < i < pub[-1]          # between two pieces of public ground
                if not steps and all(x.get('highway') == 'steps' for x in t): kind['steps in a way without steps'] += 1
                if all(cls(x) == 'trunk' for x in t): kind['along a trunk road'] += 1
                if mid and priv[i]: private += L.d[i + 1] - on; pm += 1; ex.setdefault('private ground in the middle of a way', []).append((a['name'], b['name'], 'E %.0f N %.0f' % L.p[i], {k: v for k, v in t[0].items() if k in ('highway', 'name', 'access', 'service')}))
            if steps:
                many.append(len(r['turns']) / max(1.0, L.m / 1000))
                for t in r['turns'][1:-1]:
                    m = t['at']
                    if m < 20 or L.m - m < 20: continue
                    first = t['text'].split(', then')[0]; x0, y0, _ = L.at(m - 14); x1, y1, _ = L.at(m - 1); x2, y2, _ = L.at(m + 1); x3, y3, _ = L.at(m + 14); ang = raw.turned(raw.bearing((x0, y0), (x1, y1)), raw.bearing((x2, y2), (x3, y3)))
                    if 'left' in first or 'right' in first:
                        words += 1
                        if ('left' in first and ang > 25) or ('right' in first and ang < -25): bad_words += 1; ex.setdefault('left or right the wrong way', []).append((t['text'], 'turns %.0f' % ang, 'E %.0f N %.0f' % L.at(m)[:2]))
                    if 'underpass' in first:
                        under += 1; near = [x for i, z in enumerate(T_) if m - 2 < L.d[i + 1] and L.d[i] < m + 10 for x in z]
                        if not any(x.get('tunnel') or str(x.get('layer', '')).startswith('-') for x in near): bad_under += 1
    print('  %d ways checked piece by piece (half of them without steps): %s' % (2 * len(T), dict(kind) or 'no steps where none are wanted, no trunk road, lengths right'))
    print('  private ground between two pieces of public ground: %.0f m in all, %d pieces' % (private, pm)); print('  "left" or "right" against the points: %d of %d wrong; "through the underpass" where there is none: %d of %d; %.0f sentences a kilometre' % (bad_words, words, bad_under, under, sum(many) / len(many)))
    for k, l in ex.items(): print('  %s (%d):' % (k, len(l))); [print('      ', z) for z in l[:6]]
    e, no = 487010.0, 168940.0
    for name, z in (('the same place', (e, no, e, no)), ('1 m apart', (e, no, e + 1, no)), ('outside the map', (e, no, 470000.0, 170000.0)), ('no number', (e, no, float('nan'), no))):
        try: r = WR.find(z[0], z[1], 0.0, z[2], z[3]); print('  %-16s %s' % (name, r and ('%.1f m, %s' % (r['metres'], [t['text'] for t in r['turns']]))))
        except Exception as x: print('  %-16s raises %r' % (name, x))
if __name__ == '__main__': main(int(sys.argv[2]) if len(sys.argv) > 2 else 600)
