"""Which bus to take. Python 3.11, standard library only.   Claude, 29 December 2026, for Project Bracknell.

    load()                                  stops.json, times_at_stops.csv.gz and ../satnav/walk.bin (job 6)
    stops_near(east, north, metres)         [(metres, stop dict)], nearest first
    next_buses(stop, time, n)               the next n buses that stop there: [dict(leaves, route, to, journey)]
    trip(from_en, to_en, time)              walk, bus, at most one change, walk; or 'walking is quicker'

Times are seconds after midnight of the recorded weekday (the 'leaves' and 'arrives' columns: what the buses really did).
A stop in the timetable is joined to stops.json by its name; join_report() lists those that don't match.
Walking: walk_route_r1 at 1.35 m/s; at most WALK_MAX seconds to the first stop and from the last one."""
import bisect, csv, gzip, heapq, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, '..', 'satnav'))
import walk_route_r1 as W
WALK_MAX, CHANGE, BOARD = 900.0, 60.0, 30.0          # longest walk at either end; time to change buses (plus the walk); be at the stop this early
X = {}

def _norm(s):
    s = s.lower().replace('&', 'and'); s = re.sub(r'\badjacent\b', 'adj', s); s = re.sub(r'\bopposite\b', 'opp', s); s = re.sub(r'\boutside\b', 'o/s', s); return re.sub(r'[^a-z0-9/]+', ' ', s).strip()
def _keys(s):
    loc, nm, ind = s['locality'], s['name'], s['indicator']
    return {_norm(k) for k in ('%s, %s %s' % (loc, ind, nm), '%s %s (%s)' % (loc, nm, ind), '%s (%s)' % (nm, ind), '%s, %s' % (loc, nm), '%s %s' % (loc, nm)) if k}

def load(walk_file=None):
    S = json.load(open(os.path.join(HERE, 'stops.json'), encoding='utf-8'))['stops']; key = {}
    for s in S:
        for k in _keys(s): key.setdefault(k, []).append(s)
    rows = list(csv.DictReader(gzip.open(os.path.join(HERE, 'times_at_stops.csv.gz'), 'rt', encoding='utf-8')))
    names = sorted({r['stop'] for r in rows}); where, missing = {}, []
    for n in names:
        c = key.get(_norm(n))
        if c and len({(q['east'], q['north']) for q in c}) == 1 or (c and max(math.dist((a['east'], a['north']), (b['east'], b['north'])) for a in c for b in c) < 60): where[n] = c[0]
        else: missing.append((n, len(c or ())))
    hms = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8]) if t else None
    J = {}
    for r in rows: J.setdefault((r['route'], r['table'], r['journey']), []).append(r)
    jour, dep = [], {}          # jour[j] = (route, destination, [(stop, arrives, leaves, stops_here)]); dep[stop] = sorted [(leaves, j, k)]
    for (route, _, _), L in J.items():
        seq = [(r['stop'], hms(r['arrives']) or hms(r['leaves']), hms(r['leaves']) or hms(r['arrives']), r['stops_here'] == '1') for r in L]
        j = len(jour); jour.append((route, L[-1]['stop'], seq))
        for k, (s, a, l, here) in enumerate(seq[:-1]):
            if here: dep.setdefault(s, []).append((l, j, k))
    for v in dep.values(): v.sort()
    if W._nav is None: W.load(walk_file or os.path.join(HERE, '..', 'satnav', 'walk.bin'))
    nav = W._nav; snaps = {n: W._snap(nav, s['east'], s['north'], True) for n, s in where.items()}
    near = {n: [(n, 0.0)] for n in names}          # stops one may change to: the same one, or one within 150 m (walked at 1.3 times the straight line)
    for a in where:
        for b in where:
            d = math.hypot(where[a]['east'] - where[b]['east'], where[a]['north'] - where[b]['north'])
            if a != b and d < 150: near[a].append((b, d * 1.3 / W.SPEED))
    X.update(stops=where, missing=missing, jour=jour, dep=dep, snaps=snaps, all=S, nav=nav, tt=len(names), near=near)

def join_report():
    return 'timetable stops: %d, joined %d, not joined %d' % (X['tt'], len(X['stops']), len(X['missing'])), X['missing']

def stops_near(east, north, metres):
    L = [(math.hypot(s['east'] - east, s['north'] - north), n, s) for n, s in X['stops'].items()]
    return [(d, dict(s, timetable_name=n)) for d, n, s in sorted(L, key=lambda q: q[0]) if d <= metres]

def _name(stop): return stop.get('timetable_name') if isinstance(stop, dict) else stop
def next_buses(stop, time, n=5):
    L = X['dep'].get(_name(stop), ()); i = bisect.bisect_left(L, (time, -1, -1)); out = []
    for l, j, k in L[i:i + n]: route, to, _ = X['jour'][j]; out.append(dict(leaves=l, route=route, to=to, journey=j))
    return out

def _reach(east, north, limit):
    """walking seconds (metres / 1.35, along the walkers' network) from a place to every stop within limit"""
    nav = X['nav']; s = W._snap(nav, east, north, True)
    if s is None: return {}
    e = s[0]; m = W._part(nav, s); L = nav.e_len[e]; dist = {}; heap = []
    for nd, d in ((nav.e_a[e], m), (nav.e_b[e], L - m)): heapq.heappush(heap, (d, nd))
    adj = nav.adj
    while heap:
        d, n = heapq.heappop(heap)
        if n in dist: continue
        dist[n] = d
        if d / W.SPEED > limit: break
        for mm, _, ee in adj[n]:
            if mm not in dist: heapq.heappush(heap, (d + nav.e_len[ee], mm))
    out = {}
    for name, q in X['snaps'].items():
        if q is None: continue
        e2 = q[0]; p = W._part(nav, q); best = math.inf
        if e2 == e: best = abs(p - m)
        a, b = nav.e_a[e2], nav.e_b[e2]
        if a in dist: best = min(best, dist[a] + p)
        if b in dist: best = min(best, dist[b] + nav.e_len[e2] - p)
        t = (best + s[3] + q[3]) / W.SPEED
        if t <= limit: out[name] = t
    return out

def trip(fr, to, time):
    """fr, to: (east, north).  dict(mode='bus' or 'walk', arrive, legs=[...], walk_only=seconds)"""
    wr = W.find(fr[0], fr[1], 0.0, to[0], to[1]); walk_t = wr['metres'] / W.SPEED if wr else math.inf
    A, B = _reach(fr[0], fr[1], WALK_MAX), _reach(to[0], to[1], WALK_MAX); jour, dep = X['jour'], X['dep']
    best = (time + walk_t, None)
    first = {}          # stop -> (arrival time by the first bus, j, k_on, k_off, origin stop)
    horizon = time + 3 * 3600
    for o, wo in A.items():
        L = dep.get(o, ()); i = bisect.bisect_left(L, (time + wo + BOARD, -1, -1))
        seen = set()
        for l, j, k in L[i:]:
            if l > min(horizon, best[0]): break
            if j in seen: continue
            seen.add(j); seq = jour[j][2]
            for k2 in range(k + 1, len(seq)):
                s, a, _, here = seq[k2]
                if not here or a < l: continue
                if s in B and a + B[s] < best[0]: best = (a + B[s], [('walk', o, time, wo), ('bus', j, k, k2), ('walk', s, a, B[s])])
                if a < first.get(s, (math.inf,))[0]: first[s] = (a, j, k, k2, o, wo)
    for s, (a, j1, k1, k1b, o, wo) in first.items():          # one change, at the same stop or one close by
        if a >= best[0]: continue
        for s2, wk in X['near'].get(s, [(s, 0.0)]):
            ch = CHANGE + wk; L = dep.get(s2, ()); i = bisect.bisect_left(L, (a + ch, -1, -1))
            for l, j, k in L[i:i + 40]:
                if l >= best[0]: break
                if j == j1: continue
                seq = jour[j][2]
                for k2 in range(k + 1, len(seq)):
                    d, a2, _, here = seq[k2]
                    if a2 >= best[0]: break
                    if here and d in B and a2 + B[d] < best[0] and a2 >= l:
                        best = (a2 + B[d], [('walk', o, time, wo), ('bus', j1, k1, k1b), ('change', s, a, ch, s2), ('bus', j, k, k2), ('walk', d, a2, B[d])])
    if best[1] is None: return dict(mode='walk', arrive=time + walk_t, walk_only=walk_t, legs=[dict(kind='walk', leaves=time, arrives=time + walk_t, metres=wr['metres'] if wr else None)], text='walking is quicker')
    legs = []
    for leg in best[1]:
        if leg[0] == 'walk': legs.append(dict(kind='walk', at=leg[1], secs=leg[3]))
        elif leg[0] == 'change': legs.append(dict(kind='change', at=leg[1], to=leg[4], arrives=leg[2], secs=leg[3]))
        else:
            route, dest, seq = jour[leg[1]]; legs.append(dict(kind='bus', route=route, towards=dest, board=seq[leg[2]][0], leaves=seq[leg[2]][2], alight=seq[leg[3]][0], arrives=seq[leg[3]][1], journey=leg[1]))
    legs[0].update(leaves=time, arrives=time + legs[0]['secs']); legs[-1].update(leaves=legs[-1].pop('at') and legs[-2]['arrives'], arrives=best[0]); legs[-1]['at'] = legs[-2]['alight']
    return dict(mode='bus', arrive=best[0], walk_only=walk_t, legs=legs)

def hhmm(t): t = int(round(t)); return '%02d:%02d' % (t // 3600 % 24, t // 60 % 60)
def words(r):
    if r['mode'] == 'walk': return ['Walking is quicker: about %d minutes, arriving %s.' % (round(r['walk_only'] / 60), hhmm(r['arrive']))]
    out = []
    for g in r['legs']:
        if g['kind'] == 'walk' and g is r['legs'][0]: out.append('Walk %d min to %s (there at %s).' % (math.ceil(g['secs'] / 60), g['at'], hhmm(g['arrives'])))
        elif g['kind'] == 'walk': out.append('Walk %d min from %s; arrive %s.' % (math.ceil(g['secs'] / 60), g['at'], hhmm(g['arrives'])))
        elif g['kind'] == 'change': out.append('Change at %s%s.' % (g['at'], '' if g['to'] == g['at'] else ' (walk to %s)' % g['to']))
        else: out.append('Bus %s towards %s, leaves %s at %s, off at %s at %s.' % (g['route'], g['towards'], g['board'], hhmm(g['leaves']), g['alight'], hhmm(g['arrives'])))
    out.append('Walking all the way would take %d min.' % round(r['walk_only'] / 60)); return out
