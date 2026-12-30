"""Which bus to take, second version. Python 3.11, standard library only.   Claude, 29 December 2026, for Project Bracknell.
bus_r1.py with its faults mended (job 21, see round2/CHECK.md):
  the day repeats: after the last bus come the first ones of the next day, and at half past midnight the evening's last bus is still to come;
  one can get off at the end of every journey (82 of 486 had no way out at the bus station);
  the three stops without a place have one; stops where no bus ever stops are not named;
  the walks are those walk_route_r2 shows, so nobody misses a bus because the way shown is longer than the minutes said;
  of the same bus the nearest stop is taken (r1 sent people 12 minutes away from a stop where the same bus calls), and a change only where it
  saves some minutes: what counts is the arrival, and a bus costs as much as arriving PER_BUS later, a minute on foot as much as 15 seconds;
  a round trip isn't called "towards" the stop one stands at; trip_steps() does the work in slices.

    load()                                  stops.json, times_at_stops.csv.gz and a walk.bin made by walk_route_r2.build (while the game loads: 0.2 s)
    load(table='weekend/times_saturday.csv.gz', stops='weekend/stops_r2.json')          another day (job 25)
    stops_near(east, north, metres)         [(metres, stop dict)], nearest first; 'buses' is how many leave there in a day
    next_buses(stop, time, n)               the next n buses that stop there: [dict(leaves, route, to, journey, tomorrow)]
    trip(from_en, to_en, time)              walk, bus, at most one change, walk; or 'walking is quicker'
    steps = trip_steps(...)                 next(steps) until StopIteration; e.value is the same dict; about 1 ms a step

Times are seconds after midnight of the recorded weekday (the 'leaves' and 'arrives' columns: what the buses really did); 86400 and more is tomorrow.
Walking at 1.35 m/s; at most WALK_MAX seconds to the first stop and from the last one."""
import bisect, csv, gzip, heapq, json, math, os, re, sys, time as clock_
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, '..', 'satnav'))
import walk_route_r2 as W
WALK_MAX, CHANGE, BOARD, DAY, SLICE = 900.0, 60.0, 30.0, 86400, 0.0007          # longest walk at either end; time to change buses (plus the walk); be at the stop this early
PER_BUS, ON_FOOT = 150.0, 0.25          # which of two trips a person would take: seconds later that one bus fewer is worth, and a second less on foot
# places of three stops of the timetable: NaPTAN has them as "inactive" since November 2023 (Fowlers Lane, Binfield Road) and without "on" (Mendip Road, westwards)
EXTRA = {'Bracknell Fowlers Lane (NW-bound)': (486559.0, 169696.0, '0380F559G696'), 'Bracknell Fowlers Lane (SE-bound)': (486593.0, 169678.0, '0380F593G678'), 'Forest Park Mendip Road': (488517.0, 167755.0, '0380H517I755')}
X = {}

def _norm(s):
    s = s.lower().replace('&', 'and'); s = re.sub(r'\badjacent\b', 'adj', s); s = re.sub(r'\bopposite\b', 'opp', s); s = re.sub(r'\boutside\b', 'o/s', s); return re.sub(r'[^a-z0-9/]+', ' ', s).strip()
def _keys(s):
    loc, nm, ind = s['locality'], s['name'], s['indicator']
    return {_norm(k) for k in ('%s, %s %s' % (loc, ind, nm), '%s %s (%s)' % (loc, nm, ind), '%s (%s)' % (nm, ind), '%s, %s' % (loc, nm), '%s %s' % (loc, nm)) if k}

def load(walk_file=None, table='times_at_stops.csv.gz', stops='stops.json'):
    S = json.load(open(os.path.join(HERE, stops), encoding='utf-8'))['stops']; key = {}
    for s in S:
        for k in _keys(s): key.setdefault(k, []).append(s)
    rows = list(csv.DictReader(gzip.open(os.path.join(HERE, table), 'rt', encoding='utf-8')))
    names = sorted({r['stop'] for r in rows}); where, missing = {}, []
    for n in names:
        c = key.get(_norm(n))
        if n in EXTRA: where[n] = dict(east=EXTRA[n][0], north=EXTRA[n][1], locality='', name=n, indicator='', code=EXTRA[n][2])
        elif c and max(math.dist((a['east'], a['north']), (b['east'], b['north'])) for a in c for b in c) < 60: where[n] = c[0]
        elif c and sum(not s['indicator'] for s in c) == 1: where[n] = next(s for s in c if not s['indicator'])          # one pole of two has no "adj" or "opp": it is meant
        else: missing.append((n, len(c or ())))
    hms = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8])
    J, cars = {}, {}
    for r in rows: J.setdefault((r['route'], r['table'], r['journey']), []).append(r)
    for k, L in J.items(): cars.setdefault(L[0]['vehicle'], []).append((hms(L[0]['arrives']), L[0]['stop'], k))
    after = {}          # journey -> when and where the same bus begins its next one
    for v in cars.values():
        v.sort(); after.update({a[2]: b for a, b in zip(v, v[1:])})
    jour, dep = [], {}          # jour[j] = (route, destination, [(stop, arrives, leaves, stops_here)]); dep[stop] = sorted [(leaves, j, k, shift)] of yesterday, today and tomorrow
    for key_, L in J.items():
        seq = [(r['stop'], hms(r['arrives']), hms(r['leaves']), r['stops_here'] == '1') for r in L]
        if not seq[-1][3]:          # the bus ends here and people get off, though the csv says that it doesn't stop: at once, or where it begins its next journey a moment later
            s, a, l, _ = seq[-1]; nx = after.get(key_); a = nx[0] if nx and nx[1] != s and nx[1] in where and s in where and a < nx[0] < a + 600 and math.dist((where[s]['east'], where[s]['north']), (where[nx[1]]['east'], where[nx[1]]['north'])) < 150 else a
            seq[-1] = (s, a, max(a, l), True)
        j = len(jour); jour.append((key_[0], seq[-1][0], seq))
        for k, (s, a, l, here) in enumerate(seq[:-1]):
            if here: dep.setdefault(s, []).extend((l + d, j, k, d) for d in (-DAY, 0, DAY) if l + d >= 0)
    for v in dep.values(): v.sort()
    if W._nav is None: W.load(walk_file or os.path.join(HERE, '..', 'satnav', 'walk_r2.bin'))
    nav = W._nav; snaps = {n: W._snap(nav, s['east'], s['north'], True) for n, s in where.items()}
    near = {n: [(n, 0.0)] for n in names}          # stops one may change to: the same one, or one within 150 m (walked at 1.3 times the straight line)
    for a in where:
        for b in where:
            d = math.hypot(where[a]['east'] - where[b]['east'], where[a]['north'] - where[b]['north'])
            if a != b and d < 150: near[a].append((b, d * 1.3 / W.SPEED))
    ends = {s for _, _, seq in jour for s, _, _, here in seq[1:] if here}
    X.update(stops=where, missing=missing, jour=jour, dep=dep, snaps=snaps, all=S, nav=nav, tt=len(names), near=near, used={n for n in where if n in dep or n in ends})

def join_report():
    return 'timetable stops: %d, joined %d, not joined %d' % (X['tt'], len(X['stops']), len(X['missing'])), X['missing']

def stops_near(east, north, metres):
    L = [(math.hypot(X['stops'][n]['east'] - east, X['stops'][n]['north'] - north), n) for n in X['used']]
    return [(d, dict(X['stops'][n], timetable_name=n, buses=sum(1 for q in X['dep'].get(n, ()) if q[3] == 0))) for d, n in sorted(L) if d <= metres]

def _name(stop): return stop.get('timetable_name') if isinstance(stop, dict) else stop
def towards(j, k):
    """what to call the direction of journey j for someone who gets on at its stop k: 'Bracknell Bus Station', 'Hanworth and back'"""
    _, dest, seq = X['jour'][j]; P = X['stops']; a = P[seq[k][0]]; bare = lambda s: re.sub(r'\s*\([^)]*\)$', '', s)
    far = lambda n: math.hypot(P[n]['east'] - a['east'], P[n]['north'] - a['north'])
    if far(dest) > 500: return bare(dest)
    s = max((q[0] for q in seq[k + 1:]), key=far); return bare(dest) if far(s) < 500 else '%s and back' % bare(s.split(',')[0])
def next_buses(stop, time, n=5):
    L = X['dep'].get(_name(stop), ()); i = bisect.bisect_left(L, (time, -1, -1, -DAY)); out = []
    for l, j, k, d in L[i:i + n]: out.append(dict(leaves=l, route=X['jour'][j][0], to=towards(j, k), journey=j, tomorrow=l >= DAY > time))
    return out

def _reach_steps(east, north, limit, slice_s):
    """walking seconds, along the way walk_route_r2 would show, from a place to every stop within limit"""
    nav = X['nav']; clock = clock_.perf_counter; due = clock() + slice_s; s = W._snap(nav, east, north, True) if math.isfinite(east) and math.isfinite(north) else None
    if s is None: return {}
    e = s[0]; m = W._part(nav, s); L = nav.e_len[e]; rate = nav.e_cost[e] / max(L, 1e-9); done = {}; heap = []          # (cost, metres, node)
    for nd, d, p in ((nav.e_a[e], m, nav.e_pa[e]), (nav.e_b[e], L - m, nav.e_pb[e])): heap.append((d * rate + p, d, nd))
    heapq.heapify(heap); adj, ln = nav.adj, nav.e_len; most = limit * W.SPEED; k = 0
    while heap:
        c, d, n = heapq.heappop(heap)
        if n in done: continue
        done[n] = (c, d)
        if d <= most:          # further on nobody walks, so the search ends by itself
            for mm, w, ee in adj[n]:
                if mm not in done: heapq.heappush(heap, (c + w, d + ln[ee], mm))
        k += 1
        if not k & 63 and clock() > due: yield; due = clock() + slice_s
    out = {}
    for name in X['used']:
        q = X['snaps'][name]
        if q is None: continue
        e2 = q[0]; p = W._part(nav, q); a, b = nav.e_a[e2], nav.e_b[e2]; r2 = nav.e_cost[e2] / max(nav.e_len[e2], 1e-9); best = (abs(p - m) * rate, abs(p - m)) if e2 == e else (math.inf, math.inf)
        if a in done: best = min(best, (done[a][0] + p * r2 + nav.e_pa[e2], done[a][1] + p))
        if b in done: best = min(best, (done[b][0] + (nav.e_len[e2] - p) * r2 + nav.e_pb[e2], done[b][1] + nav.e_len[e2] - p))
        t = (best[1] + s[3] + q[3]) / W.SPEED
        if t <= limit: out[name] = t
        k += 1
        if not k & 15 and clock() > due: yield; due = clock() + slice_s
    return out
def _reach(east, north, limit): return _run(_reach_steps(east, north, limit, math.inf))
def _run(g):
    while True:
        try: next(g)
        except StopIteration as done: return done.value

def trip(fr, to, time):
    """fr, to: (east, north).  dict(mode='bus' or 'walk', arrive, legs=[...], walk_only=seconds)"""
    return _run(trip_steps(fr, to, time, math.inf))

def trip_steps(fr, to, time, slice_s=SLICE):
    clock = clock_.perf_counter
    wr = yield from W.find_steps(fr[0], fr[1], 0.0, to[0], to[1], True, slice_s); yield
    walk_t = (wr['metres'] + math.dist(wr['points'][0], fr) + math.dist(wr['points'][-1], to)) / W.SPEED if wr else math.inf
    A = yield from _reach_steps(fr[0], fr[1], WALK_MAX, slice_s); yield
    Z = yield from _reach_steps(to[0], to[1], WALK_MAX, slice_s); yield
    jour, dep = X['jour'], X['dep']; best = (time + walk_t * (1 + ON_FOOT), None); due = clock() + slice_s          # (what it is worth, legs); no bus that is later than walking
    end = time + walk_t; first = {}          # stop -> [(arrives, seconds on foot, j, k_on, k_off, origin stop, shift)], those that neither come later nor cost more walking than another
    horizon = min(time + 3 * 3600, end)
    for o, wo in A.items():
        L = dep.get(o, ()); i = bisect.bisect_left(L, (time + wo + BOARD, -1, -1, -DAY)); seen = set()
        for l, j, k, sh in L[i:]:
            if l > horizon: break
            if (j, sh) in seen: continue
            seen.add((j, sh)); seq = jour[j][2]
            for k2 in range(k + 1, len(seq)):
                s, a, _, here = seq[k2]; a += sh
                if not here or a < l: continue
                if a >= end: break
                if s in Z and a + Z[s] < end:
                    v = a + Z[s] + PER_BUS + ON_FOOT * (wo + Z[s])
                    if v < best[0]: best = (v, [('walk', o, time, wo), ('bus', j, k, k2, sh), ('walk', s, a, Z[s])])
                F = first.setdefault(s, [])
                if not any(q[0] <= a and q[1] <= wo for q in F): F[:] = [q for q in F if q[0] < a or q[1] < wo] + [(a, wo, j, k, k2, o, sh)]
            if clock() > due: yield; due = clock() + slice_s
    for s, F in first.items():          # one change, at the same stop or one close by
        for a, wo, j1, k1, k1b, o, sh1 in F:
            for s2, wk in X['near'].get(s, [(s, 0.0)]):
                ch = CHANGE + wk; L = dep.get(s2, ()); i = bisect.bisect_left(L, (a + ch, -1, -1, -DAY)); least = 2 * PER_BUS + ON_FOOT * (wo + wk)
                for l, j, k, sh in L[i:]:
                    if l + least >= best[0] or l >= end: break
                    if (j, sh) == (j1, sh1): continue
                    seq = jour[j][2]
                    for k2 in range(k + 1, len(seq)):
                        d, a2, _, here = seq[k2]; a2 += sh
                        if a2 + least >= best[0] or a2 >= end: break
                        if here and d in Z and a2 + Z[d] < end and a2 >= l:
                            v = a2 + Z[d] + least + ON_FOOT * Z[d]
                            if v < best[0]: best = (v, [('walk', o, time, wo), ('bus', j1, k1, k1b, sh1), ('change', s, a, ch, s2), ('bus', j, k, k2, sh), ('walk', d, a2, Z[d])])
                    if clock() > due: yield; due = clock() + slice_s
    if best[1] is None: return dict(mode='walk', arrive=time + walk_t, walk_only=walk_t, legs=[dict(kind='walk', leaves=time, arrives=time + walk_t, metres=wr['metres'] if wr else None)], text='walking is quicker')
    legs = []
    for leg in best[1]:
        if leg[0] == 'walk': legs.append(dict(kind='walk', at=leg[1], secs=leg[3]))
        elif leg[0] == 'change': legs.append(dict(kind='change', at=leg[1], to=leg[4], arrives=leg[2], secs=leg[3]))
        else:
            route, dest, seq = jour[leg[1]]; legs.append(dict(kind='bus', route=route, towards=towards(leg[1], leg[2]), board=seq[leg[2]][0], leaves=seq[leg[2]][2] + leg[4], alight=seq[leg[3]][0], arrives=seq[leg[3]][1] + leg[4], journey=leg[1]))
    legs[0].update(leaves=time, arrives=time + legs[0]['secs']); legs[-1].update(leaves=legs[-2]['arrives'], arrives=legs[-2]['arrives'] + legs[-1]['secs']); legs[-1]['at'] = legs[-2]['alight']
    return dict(mode='bus', arrive=legs[-1]['arrives'], walk_only=walk_t, legs=legs)

def hhmm(t): t = int(round(t)); return '%02d:%02d' % (t // 3600 % 24, t // 60 % 60)
def words(r):
    if r['mode'] == 'walk': return ['Walking is quicker: about %d minutes, arriving %s.' % (round(r['walk_only'] / 60), hhmm(r['arrive']))] if math.isfinite(r['walk_only']) else ['There is no way there on foot or by bus.']
    out = []
    for g in r['legs']:
        if g['kind'] == 'walk' and g is r['legs'][0]: out.append('Walk %d min to %s (there at %s).' % (math.ceil(g['secs'] / 60), g['at'], hhmm(g['arrives'])))
        elif g['kind'] == 'walk': out.append('Walk %d min from %s; arrive %s.' % (math.ceil(g['secs'] / 60), g['at'], hhmm(g['arrives'])))
        elif g['kind'] == 'change': out.append('Change at %s%s.' % (g['at'], '' if g['to'] == g['at'] else ' (walk to %s)' % g['to']))
        else: out.append('Bus %s to %s, leaves %s at %s, off at %s at %s.' % (g['route'], g['towards'], g['board'], hhmm(g['leaves']), g['alight'], hhmm(g['arrives'])))
    if math.isfinite(r['walk_only']): out.append('Walking all the way would take %d min.' % round(r['walk_only'] / 60))
    return out
