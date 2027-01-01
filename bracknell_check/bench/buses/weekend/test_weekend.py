"""python3 test_weekend.py [cut.json.gz naptan.csv berkshire.osm.pbf]          job 25: are the files what they should be?
Without the three sources it checks the files alone: the columns, the times, the buses, the stops in the trip planner of the game (../bus_r2.py), the lines of west_routes.json against the ways the recorded buses took (../../sound/sound2/buses.bin), which nobody here made from the same data.
With them also the lines against the roads and against OpenStreetMap's own bus routes."""
import array, collections, csv, gzip, itertools, json, math, os, random, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); BUSES = os.path.dirname(HERE); BENCH = os.path.dirname(BUSES); sys.path[:0] = [HERE, BUSES]
FAULTS = []; hms = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8]); hm = lambda s: '%02d:%02d' % (s // 3600, s // 60 % 60)
def put(name, ok, what=''): FAULTS.extend([] if ok else [name]); print('%-58s %-5s %s' % (name, 'ok' if ok else 'FAULT', what))
def read(f):
    R = list(csv.DictReader(gzip.open(f, 'rt', encoding='utf-8'))); J = collections.OrderedDict()
    for r in R: J.setdefault((r['route'], r['table'], r['journey']), []).append(r)
    return R, J
GAME, GJ = read(os.path.join(BUSES, 'times_at_stops.csv.gz')); WE = {d: read(os.path.join(HERE, 'times_%s.csv.gz' % d)) for d in ('monday', 'saturday', 'sunday')}
STOPS = json.load(open(os.path.join(HERE, 'stops_r2.json'), encoding='utf-8')); OLD = json.load(open(os.path.join(BUSES, 'stops.json'), encoding='utf-8')); WEST = json.load(open(os.path.join(HERE, 'west_routes.json'), encoding='utf-8')); WORK = json.load(open(os.path.join(HERE, 'workings.json'), encoding='utf-8'))

def files():
    put('the same columns, in the same order', all(list(R[0]) == list(GAME[0]) for R, J in WE.values()), ', '.join(GAME[0]))
    bad = [(d, k) for d, (R, J) in WE.items() for k, L in J.items() if any(hms(a['leaves']) > hms(b['arrives']) for a, b in zip(L, L[1:])) or any(r['arrives'] > r['leaves'] or r['arrives'] != r['published_arrive'] or r['leaves'] != r['published_leave'] or r['leaves_minus_published_s'] != '0' for r in L)]
    put('no bus goes back in time; arrives and leaves as published', not bad, '%d journeys %s' % (sum(len(J) for R, J in WE.values()), bad[:3]))
    put('nothing of ../stops.json is lost in stops_r2.json', STOPS['stops'][:len(OLD['stops'])] == OLD['stops'], '%d + %d' % (len(OLD['stops']), len(STOPS['stops']) - len(OLD['stops'])))
def buses():
    import bus_r2 as B
    for d, (R, J) in WE.items():          # the planner of the game on this day: does it know every stop, and does it send nobody to a bus that isn't there?
        B.X.clear(); B.load(table='weekend/times_%s.csv.gz' % d, stops='weekend/stops_r2.json'); lost = {q['stop'] for q in R} - set(B.X['stops'])
        q = random.Random(1); n = none = 0; wrong = []
        for _ in range(300):
            k = q.choice(list(J)); s = q.choice(J[k][:-1] or J[k]); t = hms(s['leaves']) - q.uniform(0, 1500)
            if not 0 <= t < 86400: continue
            got = B.next_buses(s['stop'], t, 3); n += 1; want = sorted((hms(o['leaves']), o['route']) for o in R if o['stop'] == s['stop'] and o['stops_here'] == '1' and hms(o['leaves']) >= t and o is not J[o['route'], o['table'], o['journey']][-1])[:3]
            if [(g['leaves'], g['route']) for g in got if not g.get('tomorrow')] != want[:len([g for g in got if not g.get('tomorrow')])] or not got: wrong.append((s['stop'], hm(int(t)), got[:1], want[:1]))
        put('%s: bus_r2 knows every stop, its next buses are the table\'s' % d, not lost and not wrong, '%d stops, %d questions, %d wrong %s; stops without a place: %s' % (len({q['stop'] for q in R}), n, len(wrong), wrong[:1], sorted(lost)))
        V = collections.defaultdict(list)
        for k, L in J.items(): V[L[0]['vehicle']].append((hms(L[0]['arrives']), hms(L[-1]['leaves']), L[0]['stop'], L[-1]['stop'], k))
        over = [(v, a, b) for v, L in V.items() for a, b in zip(sorted(L), sorted(L)[1:]) if b[0] < a[1]]; body = collections.Counter(q['bus'] for q in WORK[d].values() if q['bus'])
        put('%s: no bus does two journeys at once, no body is used twice' % d, not over and set(V) == set(WORK[d]) and max(body.values()) == 1, '%d buses, %d with a body of the game; without: %s' % (len(V), len(body), dict(collections.Counter(k.rsplit('-', 1)[0] for k, q in WORK[d].items() if not q['bus']))))
def chain():
    """do the chains of the Monday look like what the recorded buses did?"""
    rec = {}; n = collections.Counter(); four = lambda r: {'4a': '4'}.get(r, r)
    for k, L in GJ.items():
        for r in L: rec[four(k[0]), r['stop'], r['published_leave']] = L[0]['vehicle']
    V = collections.defaultdict(list)
    for k, L in WE['monday'][1].items(): c = collections.Counter(filter(None, (rec.get((four(k[0]), r['stop'], r['published_leave'])) for r in L))); V[L[0]['vehicle']].append((hms(L[0]['leaves']), c.most_common(1)[0][0] if c else None))
    for L in V.values(): L.sort(); n.update(a[1] == b[1] for a, b in zip(L, L[1:]) if a[1] and b[1])
    print('%-58s       %d of %d times the next journey of a bus was done by the same bus on the recorded Monday; %d buses here, %d recorded' % ('the chains of journeys', n[True], n[True] + n[False], sum(any(x[1] for x in L) for L in V.values()), len({L[0]['vehicle'] for L in GJ.values()})))

# ---------------------------------------------------------------- the lines
def nearest(P, p):
    """(metres from the line, metres along it, which side: above 0 is left)"""
    best = (1e9, 0.0, 0.0); d = 0.0
    for a, b in zip(P, P[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
        if L > 1e-6:
            k = max(0.0, min(L, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L)); q = math.hypot(a[0] + dx * k / L - p[0], a[1] + dy * k / L - p[1])
            if q < best[0]: best = (q, d + k, ((p[1] - a[1]) * dx - (p[0] - a[0]) * dy) / L)
        d += L
    return best
def cut(P, a, b):
    out = []; d = 0.0
    for p, q in zip(P, P[1:]):
        L = math.dist(p, q)
        if d + L > a and d < b: out += [p, q] if not out else [q]
        d += L
    return out
def lines():
    far = []; right = 0; n = 0; out = []
    for R in WEST['routes']:
        for w in R['ways']:
            P = w['line']; L = sum(math.dist(p, q) for p, q in zip(P, P[1:])); assert abs(L - w['metres']) < 8, (R['route'], L, w['metres']); assert all(a['at'] < b['at'] for a, b in zip(w['stops'], w['stops'][1:]))
            out += [p for p in P if not (481999 <= p[0] <= 491001 and 162999 <= p[1] <= 173001)]
            for s in w['stops']: q = nearest(cut(P, s['at'] - 15, s['at'] + 15), (s['east'], s['north'])); far.append((q[0], R['route'], s['name'])); n += 1; right += q[2] < -1.0
    far.sort(); west = [f for f in far if 'Bus Station' not in f[2]]
    put('west_routes.json: every stop beside its line, on the left', far[-1][0] < 15 and right <= .05 * n and not out, '%d ways of %d routes, %d stops: half within %.1f m, the farthest %.1f (%s); outside the bus station %.1f (%s); %d on the right' % (sum(len(R['ways']) for R in WEST['routes']), len(WEST['routes']), n, far[n // 2][0], far[-1][0], far[-1][2], west[-1][0], west[-1][2], right))
def recorded(each=8):
    """where the recorded buses drove, second by second, against the lines, between the stops both have"""
    f = open(os.path.join(BENCH, 'sound', 'sound2', 'buses.bin'), 'rb'); b = f.read(12); n = struct.unpack('<I', b[8:])[0]; D = json.loads(f.read(n)); H = {}
    for h, q in D['hours'].items():
        f.seek(12 + n + q[0]); a = array.array('h'); a.frombytes(zlib.decompress(f.read(q[1]))); o = 0; H[int(h)] = L = []
        for k, t0, m in q[2]: X, Y = (list(itertools.accumulate(a[o + m * i:o + m * i + m])) for i in range(2)); L.append((int(h) * 3600 + t0, [488000 + v * .25 for v in X], [168000 - v * .25 for v in Y])); o += 3 * m
    at = lambda tr, t: (tr[1][t - tr[0]], tr[2][t - tr[0]]) if 0 <= t - tr[0] < len(tr[1]) else None; q = random.Random(2); tot = collections.defaultdict(list); off = collections.Counter(); M = WE['monday'][1]; four = lambda r: {'4a': '4'}.get(r, r)
    G = collections.defaultdict(list)
    for k, R in GJ.items(): G[k[0]].append((R, {(r['stop'], r['published_leave']) for r in R}))
    for R in WEST['routes']:
        for w in R['ways']:
            names = [s['name'] for s in w['stops']]; K = [k for k, L in M.items() if k[0] == R['route'] and [r['stop'] for r in L] == names]
            for k in q.sample(K, min(each, len(K))):
                key = {(r['stop'], r['published_leave']) for r in M[k]}; g = next((g for g, s in G[four(R['route'])] if len(s & key) > 5 and s <= key), None)
                if not g: continue
                T = {r['stop']: (hms(r['arrives']), hms(r['leaves'])) for r in g}
                for a, b in zip(w['stops'], w['stops'][1:]):
                    if a['name'] not in T or b['name'] not in T: continue
                    t0, t1 = T[a['name']][1], T[b['name']][0]; t1 = min(t1, t0 // 3600 * 3600 + 3599)
                    if not 0 < t1 - t0 < 900: continue
                    tr = next((tr for tr in H.get(t0 // 3600, ()) if at(tr, t0) and at(tr, t1) and math.dist(at(tr, t0), (a['east'], a['north'])) < 25 and (t1 != T[b['name']][0] or math.dist(at(tr, t1), (b['east'], b['north'])) < 25)), None)
                    if not tr: continue
                    seg = cut(w['line'], a['at'] - 30, b['at'] + 30)
                    for t in range(t0, t1): m = nearest(seg, at(tr, t))[0]; tot[R['route'], w['table']].append(m); off[a['name'] + ' - ' + b['name']] += m > 12
    A = sorted(v for L in tot.values() for v in L); bay = sum(v for k, v in off.items() if 'Bus Station' in k); rest = sum(off.values()) - bay
    put('the lines and the ways of the recorded buses', len(A) > 10000 and A[len(A) // 2] < 3 and A[int(len(A) * .95)] < 6 and rest < .01 * len(A), '%d seconds of driving on %s: half within %.1f m of the line (the lane is that far from the middle of the road), 95 in 100 within %.1f; more than 12 m off %d s in the bus station, %d s elsewhere %s' % (len(A), ', '.join(sorted({k[0] for k in tot}, key=lambda r: (len(r), r))), A[len(A) // 2], A[int(len(A) * .95)], bay, rest, [k for k, v in off.most_common() if v and 'Bus Station' not in k][:2]))
def roads(cut_, naptan, pbf):
    """every piece of a line is a piece of road that buses may use in this direction; and how much of it is in OpenStreetMap's own route"""
    sys.argv = ['west_lines.py', cut_, naptan, pbf]; import west_lines as L
    W, R, rel = L.ways(pbf); net = L.Net(W, R); near = collections.defaultdict(list); bad = 0.0; all_ = 0.0; share = collections.defaultdict(lambda: [0.0, 0.0])
    for (u, v), q in net.E.items():
        for i in {int(net.P[u][0] + (net.P[v][0] - net.P[u][0]) * k / 8) // 25 for k in range(9)}:
            for j in {int(net.P[u][1] + (net.P[v][1] - net.P[u][1]) * k / 8) // 25 for k in range(9)}: near[i, j].append((net.P[u], net.P[v], q[2]))
    member = collections.defaultdict(set)
    for ref, ids in rel: member[ref] |= ids
    for r in WEST['routes']:
        for w in r['ways']:
            for p, q in zip(w['line'], w['line'][1:]):
                d = math.dist(p, q); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                if d < .5: continue
                hit = [i for a, b, i in near.get((int(m[0]) // 25, int(m[1]) // 25), ()) if nearest([a, b], m)[0] < .3 and (b[0] - a[0]) * (q[0] - p[0]) + (b[1] - a[1]) * (q[1] - p[1]) > .95 * math.dist(a, b) * d]
                all_ += d; bad += d if not hit else 0.0; S = share[r['route']]; S[0] += d; S[1] += d if set(hit) & member[r['route']] else 0.0
    put('every metre of the lines is road that buses may use that way', bad < .001 * all_, '%.0f of %.0f m not; in the bus routes that OpenStreetMap has itself (some are older than the timetable): %s' % (bad, all_, ', '.join('%s %.0f %%' % (k, 100 * v[1] / v[0]) for k, v in share.items() if member[k])))
if __name__ == '__main__':
    files(); buses(); chain(); lines(); recorded()
    if len(sys.argv) > 3: roads(*sys.argv[1:4])
    print('\n' + ('all right' if not FAULTS else '%d FAULTS: %s' % (len(FAULTS), FAULTS))); sys.exit(bool(FAULTS))
