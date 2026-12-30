"""python3 car_stops.py            where a car stops for each of the 249 places of ../satnav/places.json: writes car_stops.json, which choose_r1.py reads (job 23)
python3 car_stops.py NAME       the six best spots for one place, and why

For every place the walkers' map (walk_r2.bin) gives the way on foot from every spot of the roads round it; the shortest one wins, if a car may stand there.
A car may not stand on a trunk road, on a road with 40 mph or more, on a roundabout, on or under a bridge, within 10 m of a junction (Highway Code, rule 243), within 13 m of a bus stop, or where the map says private, permit, delivery, buses only, or somebody's drive.
Main roads count as if one had further to walk, a car park as if one had less.  One spot every 3 m; the way on foot counts what it costs to cross big roads.
Where the walkers' map has no path up to the place (school grounds, a field), the straight line counts, three times as long, if neither the railway nor a big road lies between."""
import gzip, heapq, itertools, json, math, os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); SAT = os.path.join(HERE, '..', 'satnav'); sys.path[:0] = [SAT]
import route_r1 as RT, walk_route_r2 as WR
FAR_S, STEP, JUNCTION, YARD, BUS = 900.0, 3.0, 10.0, 4.0, 13.0          # so many seconds on foot at most; m between two spots; m from a junction, in car parks and yards; m from a bus stop
MORE = dict(primary=60.0, primary_link=60.0, secondary=30.0, secondary_link=30.0, tertiary=8.0, tertiary_link=8.0)          # seconds a spot on such a road counts more
NOT = ('private', 'no', 'permit', 'delivery', 'agricultural', 'forestry'); NOT_SERVICE = ('driveway', 'emergency_access', 'drive-through', 'bus', 'busway')
def may(t, guest=False):
    """may a car stand on this road at all?  guest: also where only those may drive who are expected there (a college's own roads)"""
    if RT.closed(t) or t.get('highway', '').startswith('trunk') or t.get('service') in NOT_SERVICE or any(t.get(k) in NOT[guest:] for k in RT.CLOSED_KEYS): return False
    return RT.speed(t) < 39.5 * RT.MPH and t.get('junction') not in ('roundabout', 'circular') and not t.get('tunnel') and not t.get('bridge')
def spots(guest=False):
    """every 3 m of every road where a car may stand: [east, north, what it counts more, name or 'car park', yard?]"""
    W = [w for w in json.load(gzip.open(os.path.join(SAT, 'roads.json.gz')))['ways']]; arms = {}; roads = {}; out = []
    cm = lambda p: (round(p[0] * 100), round(p[1] * 100))
    for w in W:
        if RT.closed(w['tags']): continue
        drive = w['tags'].get('service') == 'driveway'; P = [cm(p) for p in w['points']]
        for i, p in enumerate(P):
            n = 2 if 0 < i < len(P) - 1 else 1; arms[p] = arms.get(p, 0) + (0 if drive else n)
    nodes = {}
    for (x, y), n in arms.items():
        if n > 2: nodes.setdefault((x // 2000, y // 2000), []).append((x / 100, y / 100))
    stops = {}
    for q in json.load(open(os.path.join(HERE, '..', 'buses', 'stops.json'), encoding='utf-8'))['stops']: stops.setdefault((int(q['east'] // 20), int(q['north'] // 20)), []).append((q['east'], q['north']))
    near = lambda grid, e, n, d: any(math.hypot(a - e, b - n) < d for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grid.get((int(e // 20) + i, int(n // 20) + j), ()))
    for w in W:
        t = w['tags']
        if not may(t, guest) or guest and may(t): continue
        P = w['points']; D = [0.0]
        for a, b in zip(P, P[1:]): D.append(D[-1] + math.dist(a, b))
        yard = t.get('highway') == 'service'; park = t.get('service') == 'parking_aisle' or t.get('access') == 'customers'; more = MORE.get(t.get('highway'), 0.0) - (25.0 if park else 0.0) + (30.0 if t.get('service') == 'fuel' else 0.0); name = t.get('name') or ('car park' if park else 'petrol station' if t.get('service') == 'fuel' else 'service road' if yard else t.get('ref') or 'road'); k = 0; m = STEP / 2
        while m < D[-1]:
            while k < len(D) - 2 and D[k + 1] < m: k += 1
            f = (m - D[k]) / max(D[k + 1] - D[k], 1e-9); e, n = (P[k][c] + (P[k + 1][c] - P[k][c]) * f for c in (0, 1)); m += STEP
            if not near(nodes, e, n, YARD if yard else JUNCTION) and not near(stops, e, n, BUS): out.append((e, n, more, name, yard))
    return out
def barriers():
    """the railway (the ways of the trains, ../sound/sound2/trains.bin, one point a second) and the big roads: pieces of lines in cells of 100 m"""
    G = {}
    def add(a, b):
        for i in range(int(min(a[0], b[0]) // 100), int(max(a[0], b[0]) // 100) + 1):
            for j in range(int(min(a[1], b[1]) // 100), int(max(a[1], b[1]) // 100) + 1): G.setdefault((i, j), []).append((a, b))
    b = open(os.path.join(HERE, '..', 'sound', 'sound2', 'trains.bin'), 'rb').read(); n = struct.unpack('<I', b[8:12])[0]; T = json.loads(b[12:12 + n]); raw = zlib.decompress(b[12 + n:]); a = struct.unpack('<%dh' % (len(raw) // 2), raw); o = 0; seen = set()
    for name, kind, t0, m, stops in T['trains']:          # three places on each train, each x, y, z as steps from one second to the next, 25 cm
        X, Y = (list(itertools.accumulate(a[o + m * j:o + m * j + m])) for j in (0, 1)); o += 9 * m; P = [(488000 + x / 4, 168000 - y / 4) for x, y in zip(X, Y)]; way = (kind[:3], P[0][0] < P[-1][0], P[0][1] < P[-1][1])
        if way not in seen: seen.add(way); [add(p, q) for p, q in zip(P, P[1:]) if 0 < math.dist(p, q) < 100]
    for w in json.load(gzip.open(os.path.join(SAT, 'roads.json.gz')))['ways']:
        if w['tags'].get('highway', '').split('_')[0] in ('trunk', 'primary', 'secondary') and not w['tags'].get('tunnel'): [add(p, q) for p, q in zip(w['points'], w['points'][1:])]
    side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    def between(p, q):
        for i in range(int(min(p[0], q[0]) // 100), int(max(p[0], q[0]) // 100) + 1):
            for j in range(int(min(p[1], q[1]) // 100), int(max(p[1], q[1]) // 100) + 1):
                for a, b in G.get((i, j), ()):
                    if side(p, q, a) * side(p, q, b) < 0 and side(a, b, p) * side(a, b, q) < 0: return True
        return False
    return between
def on_foot(walk, east, north):
    """seconds on foot from everywhere within FAR_S to a place: a function of a point of the walkers' map (what WR._snap gives)"""
    s = WR._snap(walk, east, north, True)
    if s is None: return None
    e = s[0]; m = WR._part(walk, s); rate = walk.e_cost[e] / max(walk.e_len[e], 1e-9); g = {walk.e_a[e]: m * rate + walk.e_pa[e]}; g[walk.e_b[e]] = min(g.get(walk.e_b[e], 9e9), (walk.e_len[e] - m) * rate + walk.e_pb[e]); heap = [(c, n) for n, c in g.items()]; heapq.heapify(heap); done = set()
    while heap:
        c, n = heapq.heappop(heap)
        if n in done: continue
        done.add(n)
        if c > FAR_S: break
        for o, w, _ in walk.adj[n]:
            if c + w < g.get(o, 9e9): g[o] = c + w; heapq.heappush(heap, (c + w, o))
    def secs(q):
        f = q[0]; k = WR._part(walk, q); r = walk.e_cost[f] / max(walk.e_len[f], 1e-9); best = min(g.get(walk.e_a[f], 9e9) + walk.e_pa[f] + k * r, g.get(walk.e_b[f], 9e9) + walk.e_pb[f] + (walk.e_len[f] - k) * r)
        return min(best, abs(k - m) * r if f == e else 9e9) + (q[3] + 1.3 * s[3]) / WR.SPEED
    return secs
def main():
    nav = RT.load(os.path.join(HERE, 'route.bin')); walk = WR.load(os.path.join(SAT, 'walk_r2.bin')); L = spots(); between = barriers(); feet = {}; want = ' '.join(sys.argv[1:]).lower(); out = {}; none = []
    grids = []
    for M in (L, spots(True)):          # the second only where the first has nothing
        grids.append({})
        for q in M: grids[-1].setdefault((int(q[0] // 100), int(q[1] // 100)), []).append(q)
    for p in json.load(open(os.path.join(SAT, 'places.json'), encoding='utf-8')):
        if want and want not in p['name'].lower(): continue
        E, N = p['east'], p['north']; secs = on_foot(walk, E, N); best = []
        for grid, r in ((grids[0], 3), (grids[0], 9), (grids[1], 3)):          # 300 m round it; if there is nothing, 900; then a private road
            for e, n, more, name, yard in (q for a in range(int(E // 100) - r, int(E // 100) + r + 1) for b in range(int(N // 100) - r, int(N // 100) + r + 1) for q in grid.get((a, b), ())):
                air = math.hypot(e - E, n - N)
                if best and air / WR.SPEED + more > best[0][0] + 60.0: continue          # even as the crow flies further
                if (e, n) not in feet: feet[e, n] = WR._snap(walk, e, n, True)
                t = secs(feet[e, n]) if secs and feet[e, n] else 9e9
                straight = air / WR.SPEED * (1.5 if air < 15.0 else 3.0)          # so near he sees it before him
                if straight < t and not between((e, n), (E, N)): t = straight
                if t > FAR_S: continue
                s = RT._snap(nav, e, n, RT.DST_OK)
                if s is None or s[5] > .5: continue          # the finder would lead him to another road
                best.append((t + more, t, e, n, name)); best.sort(); del best[6:]
            if best: break
        if want: print(p['name'], E, N); [print('   %5.0f s on foot, counts as %5.0f, at %.1f %.1f, %s' % (t, c, e, n, name)) for c, t, e, n, name in best]; continue
        if not best: none.append(p['name']); continue
        c, t, e, n, name = best[0]; out[p['name']] = [round(e, 1), round(n, 1), round(t * WR.SPEED), name, E, N]
    if want: return
    json.dump(dict(what='made by car_stops.py: name of the place: east and north of the spot where a car stops for it, metres on foot from there (crossings of big roads count as metres too), the road, east and north of the place', stops=out), open(os.path.join(HERE, 'car_stops.json'), 'w', encoding='utf-8'), separators=(',', ':'), ensure_ascii=False)
    M = sorted(v[2] for v in out.values()); print('car_stops.json: %d places; on foot from the car: half within %d m, 9 in 10 within %d m, the most %d m; no spot for %s' % (len(out), M[len(M) // 2], M[int(.9 * len(M))], M[-1], none or 'none')); kinds = {}
    for v in out.values(): kinds[v[3] if v[3] in ('car park', 'service road', 'petrol station', 'road') else 'a street with a name'] = kinds.get(v[3] if v[3] in ('car park', 'service road', 'petrol station', 'road') else 'a street with a name', 0) + 1
    print('   ' + ', '.join('%s %d' % k for k in sorted(kinds.items(), key=lambda k: -k[1]))); print('   the longest walks: ' + '; '.join('%s %d m from %s' % (k, v[2], v[3]) for k, v in sorted(out.items(), key=lambda k: -k[1][2])[:8]))
if __name__ == '__main__': main()
