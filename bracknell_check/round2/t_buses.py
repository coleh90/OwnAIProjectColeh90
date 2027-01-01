"""python3 t_buses.py bus_r1 [trips 300]     which bus to take, judged from the rows of the csv and the raw paths alone (job 21)

The day of the csv repeats: what leaves at 24:32 is what someone at half past midnight can still catch.
The search it is compared with tries every bus from every stop within reach, and from every stop on its way every other bus."""
import bisect, collections, csv, gzip, heapq, importlib, json, math, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); BUS, SAT = os.path.join(HERE, '..', 'bench', 'buses'), os.path.join(HERE, '..', 'bench', 'satnav'); sys.path[:0] = [HERE, BUS, SAT]
import raw
NAME = sys.argv[1] if len(sys.argv) > 1 else 'bus_r1'; B = importlib.import_module(NAME); W = B.W; DAY = 86400
WALK = '/tmp/t_buses_walk_%s.bin' % W.__name__; W.build(os.path.join(SAT, 'paths.json.gz'), WALK, os.path.join(SAT, 'roads.json.gz'))
t0 = time.perf_counter(); B.load(WALK); LOAD = time.perf_counter() - t0
sec = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8]); hm = lambda t: '%02d:%02d:%02d' % (t // 3600, t // 60 % 60, t % 60)
J = collections.OrderedDict()          # (route, table, journey) -> [(stop, arrives, leaves, stops here)]
for r in csv.DictReader(gzip.open(os.path.join(BUS, 'times_at_stops.csv.gz'), 'rt', encoding='utf-8')): J.setdefault((r['route'], r['table'], r['journey']), []).append((r['stop'], sec(r['arrives']), sec(r['leaves']), r['stops_here'] == '1'))
LAST = {k: L[-1] for k, L in J.items()}
for k, L in J.items(): L[-1] = L[-1][:3] + (True,)          # everybody gets off where a journey ends: at the bus station 82 of them have "stops_here" 0, because the same bus begins its next journey there
OUT = collections.defaultdict(list)          # stop -> [(leaves, journey, index)], where one can get on and ride somewhere
for k, L in J.items():
    for i, (s, a, l, here) in enumerate(L[:-1]):
        if here: OUT[s].append((l, k, i))
for v in OUT.values(): v.sort()
NAMES = sorted({x[0] for L in J.values() for x in L})
def truth(stop, t, n):
    """what really leaves next, the day before and the day after included"""
    return sorted((l + d * DAY, k, i) for d in (-1, 0, 1) for l, k, i in OUT.get(stop, ()) if l + d * DAY >= t)[:n]
def all_near():
    P = {n: (s['east'], s['north']) for n, s in B.X['stops'].items()}; return {a: [(b, math.dist(P[a], P[b])) for b in P if math.dist(P[a], P[b]) < 150] for a in P}
NEAR = all_near()
def worth(arrive, buses, foot): return arrive + 150 * buses + .25 * foot          # what a person would choose by (PER_BUS and ON_FOOT of bus_r2)
def liked(A, Z, t, walk):
    """the trip a person would choose, by worth(), everything tried; never later than walking"""
    win, how, end = worth(t + walk, 0, walk), None, t + walk; first = collections.defaultdict(list)
    for o, w in A.items():
        for l, k, i in truth(o, t + w + B.BOARD, 10 ** 6):
            if l > min(end, t + 3 * 3600): break
            L = J[k]; d = l - L[i][2]
            for s, a, _, here in L[i + 1:]:
                if here: first[s].append((a + d, w, k, o, l))
                if here and s in Z and a + d + Z[s] < end and worth(a + d + Z[s], 1, w + Z[s]) < win - 1e-6: win, how = worth(a + d + Z[s], 1, w + Z[s]), [(k, o, l, s, a + d)]
    for s, F in first.items():
        F.sort(key=lambda f: f[:2]); keep, least = [], 1e18
        for f in F:
            if f[1] < least: keep.append(f); least = f[1]
        for a, w, k, o, l in keep:
            for s2, m in NEAR.get(s, [(s, 0.0)]):
                m = m * 1.3 / 1.35
                for l2, k2, i2 in truth(s2, a + B.CHANGE + m, 10 ** 6):
                    if l2 >= end: break
                    L = J[k2]; d = l2 - L[i2][2]
                    for z, a2, _, here in L[i2 + 1:]:
                        if here and z in Z and a2 + d + Z[z] < end and worth(a2 + d + Z[z], 2, w + m + Z[z]) < win - 1e-6: win, how = worth(a2 + d + Z[z], 2, w + m + Z[z]), [(k, o, l, s, a), (k2, s2, l2, z, a2 + d)]
    return win, how
def nearer(r, A):
    """minutes he walks further than he need to the very same bus"""
    g = next((g for g in r['legs'] if g['kind'] == 'bus'), None)
    if not g: return 0.0
    t = r['legs'][0]['leaves']; w = r['legs'][0]['secs']
    for k, L in J.items():
        if k[0] != g['route']: continue
        for i, x in enumerate(L):
            if x[0] == g['board'] and (x[2] - g['leaves']) % DAY == 0:
                d = g['leaves'] - x[2]; off = next((n for n, y in enumerate(L) if n > i and y[0] == g['alight'] and (y[1] + d - g['arrives']) % DAY == 0), None)
                if off is not None: w = min([w] + [A[y[0]] for y in L[:off] if y[3] and y[0] in A and t + A[y[0]] + B.BOARD <= y[2] + d])
    return (r['legs'][0]['secs'] - w) / 60
def best(A, Z, t, walk):
    """earliest arrival with at most one change, everything tried.  A, Z: seconds on foot from the start, to the end"""
    end, how = t + walk, None; first = {}
    for o, w in A.items():
        for l, k, i in truth(o, t + w + B.BOARD, 10 ** 6):
            if l > min(end, t + 4 * 3600): break
            L = J[k]; d = (l - L[i][2])
            for s, a, _, here in L[i + 1:]:
                if not here: continue
                if a + d < first.get(s, (1e18,))[0]: first[s] = (a + d, k, o, l)
                if s in Z and a + d + Z[s] < end - 1e-6: end, how = a + d + Z[s], [(k, o, l, s, a + d)]
    for s, (a, k, o, l) in first.items():
        for s2, m in NEAR.get(s, [(s, 0.0)]):
            for l2, k2, i2 in truth(s2, a + B.CHANGE + m * 1.3 / 1.35, 10 ** 6):
                if l2 >= end: break
                L = J[k2]; d = l2 - L[i2][2]
                for z, a2, _, here in L[i2 + 1:]:
                    if here and z in Z and a2 + d + Z[z] < end - 1e-6: end, how = a2 + d + Z[z], [(k, o, l, s, a), (k2, s2, l2, z, a2 + d)]
    return end, how
class Foot:
    """metres on foot over the raw points of paths and roads, for judging the walks to the stops"""
    def __init__(s):
        s.out = collections.defaultdict(list); keep = []
        for name in ('paths', 'roads'):
            for w in raw.ways(name):
                t = w['tags']
                if t.get('foot') == 'no' or t.get('access') == 'no' and t.get('foot') not in ('yes', 'designated', 'permissive') or name == 'roads' and t.get('highway', '').split('_')[0] in ('trunk', 'motorway', 'busway'): continue
                keep.append(w)
                for p, q in zip(w['points'], w['points'][1:]):
                    a, b = (round(p[0] * 100), round(p[1] * 100)), (round(q[0] * 100), round(q[1] * 100)); m = math.dist(p, q); s.out[a].append((b, m)); s.out[b].append((a, m))
        seen, big = set(), set()
        for n in s.out:
            if n in seen: continue
            part, todo = {n}, [n]
            while todo:
                for m, _ in s.out[todo.pop()]:
                    if m not in part: part.add(m); todo.append(m)
            seen |= part; big = part if len(part) > len(big) else big
        s.segs = raw.Segs([w for w in keep if len(w['points']) > 1 and (round(w['points'][0][0] * 100), round(w['points'][0][1] * 100)) in big])
    def from_(s, e, n, limit):
        d, k, x, y, _ = s.segs.nearest(e, n); i = int(s.segs.dist(e, n)[0].argmin()); a = s.segs.a[i]; b = a + s.segs.d[i]; heap = []; D = {}
        for p in (a, b): heap.append((math.dist((x, y), p), (round(p[0] * 100), round(p[1] * 100))))
        heapq.heapify(heap)
        while heap:
            m, p = heapq.heappop(heap)
            if p in D or m > limit: continue
            D[p] = m
            for q, g in s.out[p]:
                if q not in D: heapq.heappush(heap, (m + g, q))
        return D, d, (i, x, y)
    def to(s, D, start, e, n):
        d, k, x, y, _ = s.segs.nearest(e, n); i = int(s.segs.dist(e, n)[0].argmin()); a = s.segs.a[i]; b = a + s.segs.d[i]
        L = [D[c] + math.dist((x, y), p) for p in (a, b) for c in [(round(p[0] * 100), round(p[1] * 100))] if c in D]
        if start[2][0] == i: L.append(math.dist((x, y), start[2][1:]))
        return min(L) + d + start[1] if L else None
def kinds_(r): return len([g for g in r['legs'] if g['kind'] == 'bus'])
def main(n):
    print('%s: loaded in %.2f s; %s' % (NAME, LOAD, B.join_report())); bad = collections.Counter(); say = collections.defaultdict(list); q = random.Random(11)
    # 1. the next buses at every stop at many times, round midnight and after the last bus among them
    tries = 0
    for s in NAMES:
        L = [l for l, _, _ in OUT.get(s, ())]
        for t in [0, 300, 600, 1800, 1919, 1921, 3 * 3600, 23 * 3600 + 3000, DAY - 1] + [q.randrange(DAY) for _ in range(6)] + ([L[-1] - 1, L[-1], L[-1] + 1, L[0] - 1, L[0] + 1] if L else []):
            tries += 1; want = [(l, k[0]) for l, k, _ in truth(s, t, 3)]
            try: got = [(b['leaves'], b['route']) for b in B.next_buses(s, t, 3)]
            except Exception as x: bad['next_buses raises'] += 1; say['next_buses raises'].append((s, hm(t % DAY), repr(x))); continue
            if [g[0] for g in got] != [g[0] for g in want]:
                w = 'next_buses: nothing after the last bus' if not got and want and want[0][0] >= DAY else 'next_buses: the late buses of the day before are left out' if want and want[0][0] < t + 3 * 3600 and (not got or got[0][0] > want[0][0]) and t < 3 * 3600 else 'next_buses: fewer than asked for at the end of the day' if got == want[:len(got)] else 'next_buses: other buses than in the csv'
                bad[w] += 1; say[w].append((s, hm(t), 'says', [(hm(int(g[0])), g[1]) for g in got], 'csv', [(hm(int(g[0])), g[1]) for g in want]))
    print('1. next_buses at %d stops, %d questions' % (len(NAMES), tries)); few = sorted((len(v), s) for s, v in OUT.items()); print('   fewest buses a day: %s; no bus stops there at all: %s' % (few[:4], [s for s in NAMES if s not in OUT]))
    # 2. trips against the search that tries everything
    P = raw.places(); later = []; far = []; odd = []; kinds = collections.Counter(); T = []; walks = []; foot = Foot(); reach = []
    for i in range(n):
        a, b = q.sample(P, 2); A, Z = (a['east'], a['north']), (b['east'], b['north']); t = q.randrange(5 * 3600, 23 * 3600) if i % 5 else q.choice([q.randrange(0, 5 * 3600), q.randrange(22 * 3600, DAY)])
        t1 = time.perf_counter(); r = B.trip(A, Z, t); T.append((time.perf_counter() - t1) * 1000); RA, RZ = B._reach(A[0], A[1], B.WALK_MAX), B._reach(Z[0], Z[1], B.WALK_MAX); end, how = best(RA, RZ, t, r['walk_only']); kinds[r['mode'], len([g for g in r['legs'] if g['kind'] == 'bus'])] += 1
        far.append((nearer(r, RA), a['name'], b['name'], hm(t), r['legs'][0].get('at'))); win, how2 = liked(RA, RZ, t, r['walk_only']); mine = worth(r['arrive'], kinds_(r), r['walk_only'] if r['mode'] == 'walk' else sum(g['secs'] for g in r['legs'] if g['kind'] == 'walk') + sum(g['secs'] - B.CHANGE for g in r['legs'] if g['kind'] == 'change'))
        if mine > win + 1: odd.append((mine - win, a['name'], b['name'], hm(t), [(g.get('route'), g.get('board'), g.get('alight')) for g in r['legs'] if g['kind'] == 'bus'], 'rather', how2))
        if r['arrive'] > end + 1: later.append((r['arrive'] - end, a['name'], b['name'], hm(t), 'says', hm(int(r['arrive'])), r['mode'], 'better', hm(int(end)), how))
        if r['arrive'] < end - 1: bad['trip: earlier than any bus can be there'] += 1; say['trip: earlier than any bus can be there'].append((a['name'], b['name'], hm(t), hm(int(r['arrive'])), hm(int(end)), how))
        if r['mode'] == 'bus':
            now = t
            for g in r['legs']:
                if g['kind'] != 'bus': continue
                L = [(k, x, i2) for k in J if k[0] == g['route'] for i2, x in enumerate(J[k]) if x[0] == g['board'] and x[3] and (x[2] - g['leaves']) % DAY == 0]; ok = [1 for k, x, i2 in L if any(y[0] == g['alight'] and y[3] and (y[1] - g['arrives']) % DAY == 0 for y in J[k][i2 + 1:])]
                if not ok: bad['trip: no such bus in the csv'] += 1; say['trip: no such bus in the csv'].append((a['name'], b['name'], hm(t), g))
            g0, bus = r['legs'][0], next(g for g in r['legs'] if g['kind'] == 'bus'); s = B.X['stops'][bus['board']]; w = W.find(A[0], A[1], 0.0, s['east'], s['north']); snap = math.dist(w['points'][0], A) + math.dist(w['points'][-1], (s['east'], s['north'])); secs = (w['metres'] + snap) / 1.35; walks.append((t + secs - bus['leaves'], secs - g0['secs'], a['name'], bus['board'], hm(t), bus['route']))
        if i < 60:
            D = foot.from_(A[0], A[1], 1500.0)
            for s, w in RA.items(): m = foot.to(D[0], D, B.X['stops'][s]['east'], B.X['stops'][s]['north']); reach.append((w - (m / 1.35 if m is not None else 1e9), a['name'], s, w, m))
    print('2. %d trips: %s' % (n, dict(kinds))); print('   later than the earliest there is: %d, by %.1f min on average, at most %.0f' % (len(later), sum(l[0] for l in later) / 60 / max(1, len(later)), max([l[0] for l in later] or [0]) / 60)); [print('      %.0f min later: %s' % (l[0] / 60, l[1:])) for l in sorted(later, key=lambda l: -l[0])[:5]]
    f = [x for x in far if x[0] > 1]; print('   walks over a minute further than need be to the very same bus: %d of %d, up to %.0f min   %s' % (len(f), len([x for x in far if x[4]]), max(f)[0] if f else 0, sorted(f, reverse=True)[:3]))
    print('   not what a person would choose (a bus is worth 150 s, a minute on foot 15 s): %d; %s' % (len(odd), sorted(odd, key=lambda o: -o[0])[:3]))
    miss = [w for w in walks if w[0] > 0]; print('   following the directions on foot (walk_route.find) to the first stop: %d of %d buses are gone when he gets there, up to %.0f s; the walk is up to %.0f s longer than said' % (len(miss), len(walks), max([w[0] for w in walks] or [0]), max([w[1] for w in walks] or [0]))); [print('      ', w) for w in sorted(miss, reverse=True)[:5]]
    if reach: print('   seconds to the stops against the raw paths: %d pairs, difference over 5 s in %d, from %.0f to %.0f s; e.g. %s' % (len(reach), sum(abs(x[0]) > 5 for x in reach), min(reach)[0], max(reach)[0], [x for x in reach if abs(x[0]) > 5][:3]))
    T.sort(); print('   time: %.1f ms on average, 95 in 100 under %.1f, at most %.1f' % (sum(T) / len(T), T[int(len(T) * .95)], T[-1]))
    # 3. the three stops of the timetable without a place, and what is odd in the words
    print('3. trips that begin or end at the stops without a place:'); 
    for name, e, no in (('Fowlers Lane NW-bound', 486559, 169696), ('Fowlers Lane SE-bound', 486593, 169678), ('Mendip Road W-bound', 488517, 167755)): L = B.stops_near(e, no, 40); print('   %-24s stops within 40 m: %s' % (name, [(round(d), s['timetable_name']) for d, s in L]))
    for k, v in bad.items(): print('FAULT %s: %d' % (k, v)); [print('      ', z) for z in say[k][:4]]
    if hasattr(B, 'trip_steps'):
        L = []
        for i in range(60):
            a, b = q.sample(P, 2); g = B.trip_steps((a['east'], a['north']), (b['east'], b['north']), q.randrange(6 * 3600, 22 * 3600))
            while True:
                t1 = time.perf_counter()
                try: next(g); L.append((time.perf_counter() - t1) * 1000)
                except StopIteration: L.append((time.perf_counter() - t1) * 1000); break
        L.sort(); print('   in slices: %.2f ms on average, 99 in 100 under %.2f, at most %.2f' % (sum(L) / len(L), L[int(len(L) * .99)], L[-1]))
if __name__ == '__main__': main(int(sys.argv[2]) if len(sys.argv) > 2 else 300)
