"""python3 west_lines.py cut.json.gz naptan.csv berkshire.osm.pbf          job 25: west_routes.json, every route that stops west of E 485000, with its stops in order and its line along the roads
berkshire.osm.pbf   https://download.geofabrik.de/europe/united-kingdom/england/berkshire-latest.osm.pbf   ((c) OpenStreetMap contributors, ODbL 1.0; needs pip install osmium)
The timetable data have no lines, only stops.  So the way from one stop to the next is worked out on the roads a bus may use (one-way streets, closed roads, bus gates, banned turns).  Every stop is passed on the bus's left and in the direction the stop's sign has in
NaPTAN; of all combinations of roads beside the stops the one with the shortest way is taken."""
import collections, csv, gzip, heapq, json, math, os, sys
import weekend as K
from gtfs import grid
HERE = os.path.dirname(os.path.abspath(__file__)); WEST = 485000.0
DRIVE = dict(motorway=1.0, motorway_link=1.0, trunk=1.0, trunk_link=1.0, primary=1.0, primary_link=1.0, secondary=1.0, secondary_link=1.0, tertiary=1.03, tertiary_link=1.03, unclassified=1.1, residential=1.15, busway=1.0, living_street=1.5, service=1.6, road=1.5)          # how much longer a road of this kind counts
YES, NO = ('yes', 'designated', 'permissive', 'official'), ('no', 'private', 'permit', 'delivery', 'agricultural', 'forestry', 'customers')
VIA = {('0380D737H554', '0380E356H600'): (485264.0, 168912.0), ('0380E331H360', '0380E356H600'): (485264.0, 168912.0)}          # {(stop, next stop): place between them}: the recorded buses go on to the roundabout at Berkshire Way to turn, not round the small one before it
FACE = dict(N=0, NE=45, E=90, SE=135, S=180, SW=225, W=270, NW=315); BACK = 5000.0          # m: what turning round in the road counts as

def ways(pbf):
    import osmium
    W = []; R = []; lines = []
    class H(osmium.SimpleHandler):
        def way(s, w):
            if 'highway' not in w.tags or not any(n.location.valid() and 51.35 < n.lat < 51.462 and -.845 < n.lon < -.67 for n in w.nodes): return
            W.append((w.id, dict(w.tags), [(n.ref, *grid(n.lat, n.lon)) for n in w.nodes if n.location.valid()]))
        def relation(s, r):
            m = [(q.type, q.ref, q.role) for q in r.members]
            if r.tags.get('type') == 'restriction' and r.tags.get('restriction') and not {'bus', 'psv'} & set(r.tags.get('except', '').split(';')): R.append((r.tags['restriction'], m))
            if r.tags.get('route') == 'bus' and r.tags.get('ref'): lines.append((r.tags['ref'], {q[1] for q in m if q[0] == 'w' and not q[2].startswith(('platform', 'stop'))}))
    H().apply_file(pbf, locations=True); return W, R, lines
def allowed(t):
    for k in ('bus', 'psv', 'motor_vehicle', 'vehicle', 'access'):
        if t.get(k) in YES: return True
        if t.get(k) in NO: return False
    return t['highway'] in DRIVE
def one_way(t):
    for k in ('oneway:bus', 'oneway:psv', 'oneway'):
        if k in t: return {'yes': 1, 'true': 1, '1': 1, '-1': -1, 'reverse': -1}.get(t[k], 0)
    return 1 if t.get('junction') in ('roundabout', 'circular') or t['highway'] == 'motorway' else 0
class Net:
    def __init__(s, W, R):
        s.P = {}; s.out = collections.defaultdict(list); s.E = {}; s.grid = collections.defaultdict(list); s.tags = {}
        for i, t, L in W:
            if not allowed(t): continue
            s.tags[i] = t; o = one_way(t); f = DRIVE.get(t['highway'], 1.5)
            for n, e, h in L: s.P[n] = (e, h)
            for (a, *_), (b, *_) in zip(L, L[1:]):
                for u, v, ok in ((a, b, o >= 0), (b, a, o <= 0)):
                    if ok and u != v: d = math.dist(s.P[u], s.P[v]); s.E[u, v] = (d, d * f, i); s.out[u].append(v)
        for (u, v), q in s.E.items():
            (a, b), (c, d) = s.P[u], s.P[v]
            for i in range(int(min(a, c) - 45) // 50, int(max(a, c) + 45) // 50 + 1):
                for j in range(int(min(b, d) - 45) // 50, int(max(b, d) + 45) // 50 + 1): s.grid[i, j].append((u, v))
        s.no = set(); s.only = collections.defaultdict(set)          # (from way, node, to way)
        for what, m in R:
            f, t, v = ([q[1] for q in m if q[2] == k and q[0] == ty] for k, ty in (('from', 'w'), ('to', 'w'), ('via', 'n')))
            if len(v) != 1: continue
            for a in f:
                for b in t: (s.only[a, v[0]].add(b) if what.startswith('only') else s.no.add((a, v[0], b)))
    def own(s, i):
        """a road for buses only"""
        t = s.tags[i]; return t['highway'] == 'busway' or t.get('access') == 'no' or t.get('motor_vehicle') == 'no'
    def beside(s, x, y, face, street):
        """[(how bad, u, v, how far along)]: the roads this stop can be on"""
        out = []
        for u, v in s.grid.get((int(x) // 50, int(y) // 50), ()):
            (a, b), (c, d) = s.P[u], s.P[v]; L = s.E[u, v][0]; dx, dy = (c - a) / L, (d - b) / L; k = max(0.0, min(L, (x - a) * dx + (y - b) * dy)); far = math.hypot(a + dx * k - x, b + dy * k - y); left = (x - a) * -dy + (y - b) * dx
            if far > 40.0: continue
            turn = 0.0 if face is None else abs((math.degrees(math.atan2(dx, dy)) - face + 180) % 360 - 180); t = s.tags[s.E[u, v][2]]
            out.append((far + (25.0 if left < -1.0 and far > 1.0 else 0.0) + (0.0 if turn < 60 else 30.0 if turn < 100 else 80.0) + (0.0 if not street or street.lower() in (t.get('name', '').lower(), t.get('ref', '').lower()) else 6.0), u, v, k))
        out.sort(); got = []; seen = set()
        for q in out:          # one piece of each road and direction is enough, the nearest
            w = (s.E[q[1], q[2]][2], (s.P[q[2]][0] - s.P[q[1]][0] >= 0, s.P[q[2]][1] - s.P[q[1]][1] >= 0))
            if w not in seen and q[0] < out[0][0] + 45.0: seen.add(w); got.append(q)
        return got[:5]
    def way(s, a, targets, limit):
        """the cheapest ways from candidate a to each of the targets: {number: (cost, [nodes])}"""
        _, u, v, k = a; out = {}; L, C, _ = s.E[u, v]; want = collections.defaultdict(list)
        for i, (_, p, q, m) in enumerate(targets):
            if (p, q) == (u, v) and m >= k - 1.0: out[i] = (max(0.0, m - k) * C / L, [u, v])
            else: want[p, q].append((i, m))
        H = [(C * (1 - k / L), u, v)]; back = {(u, v): None}; best = {(u, v): H[0][0]}; left = sum(map(len, want.values()))
        while H:
            c, a, b = heapq.heappop(H)
            if c > limit or not left and c > max(q[0] for q in out.values()): break
            if c > best[a, b]: continue
            w = s.E[a, b][2]; must = s.only.get((w, b))
            for n in s.out[b]:
                d, f, w2 = s.E[b, n]; turn = BACK if n == a else 0.0
                if (must and w2 not in must and w2 != w or (w, b, w2) in s.no) and not s.own(w2): continue          # a ban at a bus gate is meant for the others
                for i, m in want.get((b, n), ()):
                    q = c + turn + m * f / d
                    if i not in out or q < out[i][0]:
                        left -= i not in out; P = [n, b]; e = (a, b)
                        while e: P.append(e[0]); e = back[e]
                        out[i] = (q, P[::-1])
                if c + turn + f < best.get((b, n), 1e18) - 1e-9: best[b, n] = c + turn + f; back[b, n] = (a, b); heapq.heappush(H, (c + turn + f, b, n))
        return out
    def line(s, S):
        """S: [(x, y, face, street)].  ([(x, y)], [metres along it of each stop], [ids of the roads])"""
        C = [s.beside(*q) for q in S]; assert all(C), [q for q, c in zip(S, C) if not c]; best = [(q[0] * 8.0, None) for q in C[0]]; hist = []
        for i in range(1, len(S)):
            far = math.dist(S[i - 1][:2], S[i][:2]); new = [None] * len(C[i]); ways_ = [s.way(c, C[i], far * 4.0 + 3000.0) if b else {} for c, b in zip(C[i - 1], best)]
            for j, c in enumerate(C[i]):
                q = [(best[k][0] + W[j][0] + c[0] * 8.0, k, W[j][1]) for k, W in enumerate(ways_) if j in W]
                if q: new[j] = min(q, key=lambda q: q[0])
            assert any(new), ('no way', S[i - 1], S[i]); hist.append(new); best = new
        j = min((j for j, b in enumerate(best) if b), key=lambda j: best[j][0]); at = [j]; P = []
        for h in reversed(hist): P.append(h[j][2]); j = h[j][1]; at.append(j)
        at.reverse(); P.reverse(); N = []
        for L in P:          # each begins with the piece of road the one before ends with
            N += L if not N else L[2:] if N[-2:] == L[:2] else L[1:]
        if not P: N = list(C[0][at[0]][1:3])
        X = [s.P[n] for n in N]; along = [0.0]
        for a, b in zip(X, X[1:]): along.append(along[-1] + math.dist(a, b))
        pos = []; i = 0
        for c, j in zip(C, at):
            _, u, v, k = c[j]; i = next(q for q in range(i, len(N) - 1) if N[q] == u and N[q + 1] == v); pos.append(along[i] + k)
        return X, pos, [s.E[a, b][2] for a, b in zip(N, N[1:])]

def cut(X, a, b):
    """the piece of the line from a to b metres"""
    out = []; d = 0.0
    for p, q in zip(X, X[1:]):
        L = math.dist(p, q); f = lambda m: (p[0] + (q[0] - p[0]) * m / L, p[1] + (q[1] - p[1]) * m / L)
        if d <= a < d + L: out.append(f(a - d))
        elif a < d < b: out.append(p)
        if d < b <= d + L: out.append(f(b - d))
        d += L
    return out
def main():
    C = json.load(gzip.open(sys.argv[1], 'rt', encoding='utf-8')); N = {r['ATCOCode']: r for r in csv.DictReader(open(sys.argv[2], encoding='utf-8-sig'))}; label, _ = K.names(C, sys.argv[2]); W, R, lines = ways(sys.argv[3]); net = Net(W, R); ST = C['stops']; G = collections.OrderedDict(); inside = lambda c: K.in_box(ST[c])
    for day, date in K.DAYS.items():
        for r, tb, j, t in K.journeys(C, date)[0]:
            c = [s[1] for s in t['stops']]; I = [i for i, k in enumerate(c) if inside(k)]
            if not any(ST[c[i]][0 + 1] < WEST for i in I): continue
            for a in [i for i in I if i - 1 not in I]:          # each time it comes into the box is a way of its own
                b = next(i for i in range(a, len(c)) if i + 1 not in I)
                if not any(ST[k][1] < WEST for k in c[a:b + 1]): continue
                q = G.setdefault((r, tb, tuple(c[max(0, a - 1):b + 2]), a > 0, b < len(c) - 1), dict(days=collections.Counter(), secs=[], heads=collections.Counter()))
                q['days'][day] += 1; q['heads'][K.SHORT.get(t['head'], t['head'])] += 1; q['secs'].append(K.hms(t['stops'][b][2]) - K.hms(t['stops'][a][3]))
    out = {}; tell = []
    for (r, tb, c, before, after), q in G.items():
        S = [(float(N[k]['Easting']), float(N[k]['Northing']), FACE.get(N[k]['Bearing']), N[k]['Street']) for k in c]; Q = [q for k, k2, s in zip(c, c[1:] + (None,), S) for q in ((s, True), (VIA.get((k, k2), ()) + (None, None), False)) if len(q[0]) == 4]
        X, pos, ids = net.line([q[0] for q in Q]); pos = [m for m, q in zip(pos, Q) if q[1]]; lo = 1 if before else 0; hi = len(c) - (1 if after else 0)
        along = [0.0]
        for a, b in zip(X, X[1:]): along.append(along[-1] + math.dist(a, b))
        edge = [m for m, p in zip(along, X) if K.BOX[0] <= p[0] <= K.BOX[2] and K.BOX[1] <= p[1] <= K.BOX[3]]; a, b = max(edge[0], pos[0]) if before else pos[0], min(edge[-1], pos[-1]) if after else pos[-1]; L = cut(X, a, b)
        out.setdefault(r, dict(route=r, operator=next(v['agency'] for v in C['routes'].values() if v['name'] == r), ways=[]))['ways'].append(dict(table=tb, to=q['heads'].most_common(1)[0][0], journeys=dict(q['days']), comes_from=label.get(c[0]) or '%s, %s' % (N[c[0]]['LocalityName'], ST[c[0]][0]) if before else None, goes_to='%s, %s' % (N[c[-1]]['LocalityName'], ST[c[-1]][0]) if after else None, metres=round(b - a),
            stops=[dict(name=label[k], code=k, east=float(N[k]['Easting']), north=float(N[k]['Northing']), at=round(m - a, 1)) for k, m in zip(c[lo:hi], pos[lo:hi])], line=[[round(v, 1) for v in p] for p in L]))
        near = [min(math.dist(p, s[:2]) for p in cut(X, max(0.0, m - 1.0), m + 1.0) or [X[0]]) for s, m in zip(S, pos)]; secs = sum(q['secs']) / len(q['secs']); turns = [tuple(round(v) for v in q_) for p, q_, r_ in zip(X, X[1:], X[2:]) if p == r_]
        tell.append(dict(route=r, table=tb, to=q['heads'].most_common(1)[0][0], stops=hi - lo, metres=round(b - a), crow=round(sum(math.dist(p[:2], q_[:2]) for p, q_ in zip(S[lo:hi], S[lo + 1:hi]))), far=round(max(near), 1), kmh=round((pos[hi - 1] - pos[lo]) / secs * 3.6, 1) if secs > 0 else None, days=dict(q['days']), turns=turns, ids=ids, X=X, pos=pos, codes=c))
    J = dict(what='routes that stop west of E 485000 inside E 482000 to 491000, N 163000 to 173000, in a normal week of January 2027; metres on the British National Grid. stops: "at" is how many metres along the line; the line runs from the first stop, or from the edge if the bus comes from outside, to the last stop or the edge. journeys: how many a day. (c) OpenStreetMap contributors, ODbL 1.0 (line); Bus Open Data Service, South East GTFS version %s, and NaPTAN, both Open Government Licence v3.0 (stops, journeys)' % C['info']['feed_version'], routes=[out[k] for k in sorted(out, key=lambda k: (len(k), k))])
    json.dump(J, open(os.path.join(HERE, 'west_routes.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); return tell, lines, net, out
if __name__ == '__main__':
    tell, *_ = main()
    for t in tell: print('%-5s %s %-22s %2d stops %6d m (%6d from stop to stop)  farthest stop %4.1f m  %s km/h  %s%s' % (t['route'], t['table'], t['to'], t['stops'], t['metres'], t['crow'], t['far'], t['kmh'], t['days'], '  TURNS ROUND %s' % t['turns'] if t['turns'] else ''))
    print('west_routes.json: %d bytes, %d ways' % (os.path.getsize(os.path.join(HERE, 'west_routes.json')), len(tell)))
