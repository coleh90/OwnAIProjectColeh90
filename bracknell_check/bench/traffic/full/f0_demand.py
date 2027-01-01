"""f0: journeys that give every counted place its cars of that hour, in both directions (job 32).

    python3 f0_demand.py pool               a pool of routed journeys, once                      -> work/pool.npz, work/places.json
    python3 f0_demand.py 0800 1400 1730     fitted to ../hours/flow_hours.json, all of the count -> work/base_<time>.rou.xml (40 minutes of journeys, as l0_trips.py wrote them), work/fit_<time>.json

The pool: who comes from outside and goes on through, commuters into and out of the town, residents.  A journey begins and ends in a side street 80 m or more from the next main road, or at the edge of what is drawn; none begins on a main road.
The fit: every journey of the pool gets a weight; the weights of all that pass a counted place are multiplied by the same factor until the place has its number, round and round (iterative proportional fitting).  So the shares stay as even as the counts allow.
l4_run.py takes a share of these journeys (0.45, 0.6 ...), the same ones and more with each step."""
import collections, gzip, json, math, os, random, re, subprocess, sys, xml.etree.ElementTree as ET
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.environ.get('TRAFFIC') or os.path.dirname(HERE); WORK = os.environ.setdefault('LIGHTS_WORK', os.path.join(HERE, 'work')); LI = os.path.join(TR, 'lights')
RECTS = [(0.0, 0.0, 5000.0, 7000.0), (-3000.0, -2000.0, 2000.0, 0.0), (-1000.0, 0.0, 0.0, 1000.0)]; BLOCK = 2400.0
HOURS = {'0800': {8: 1.0}, '1400': {14: 1.0}, '1730': {17: .5, 18: .5}, '0430': {4: .5, 5: .5}, '0540': {5: 1 / 3, 6: 2 / 3}, '1127': {11: .55, 12: .45}, '2020': {20: 2 / 3, 21: 1 / 3}, '2135': {21: 5 / 12, 22: 7 / 12}, '2210': {22: 5 / 6, 23: 1 / 6}, '2345': {23: .25, 0: .75}}          # time of day -> which hours of the count, and how much of each (job 46: seven more)
NIGHT = [19, 20, 21, 22, 23, 0, 1, 2, 3, 4, 5, 6]          # nobody counts then: flow_hours.json has estimates
def in_hour(p, w, label, kinds=('cars', 'vans')):
    """cars and vans that pass place p of flow_hours.json towards w in the hour of that recording: as counted from 7:00 to 19:00, as estimated at night"""
    return sum(x * (p['counted'][w][q][h - 7] if 7 <= h <= 18 else p['estimated'][w][q][NIGHT.index(h)]) for h, x in HOURS[label].items() for q in kinds)
MAIN = ('trunk', 'primary', 'secondary', 'tertiary', 'motorway'); other = lambda e: e[1:] if e.startswith('-') else '-' + e
def inside(x, y, m=45.0):
    ok = lambda u, v: any(a <= u <= c and b <= v <= d for a, b, c, d in RECTS); return ok(x, y) and all(ok(x + u, y + v) for u, v in ((m, 0), (-m, 0), (0, m), (0, -m)))
class Town:
    def __init__(s):
        f = os.path.join(LI, 'town.net.xml.gz'); root = ET.parse(gzip.open(f)).getroot(); s.type, s.len, s.time, s.shape, s.lanes, s.ends = {}, {}, {}, {}, {}, {}
        for e in root.findall('edge'):
            if e.get('function') == 'internal': continue
            L = [l for l in e.findall('lane') if (not l.get('allow') or 'passenger' in l.get('allow')) and 'passenger' not in (l.get('disallow') or '')]; i = e.get('id')
            if not L: continue
            s.type[i] = e.get('type') or ''; s.len[i] = float(L[0].get('length')); s.time[i] = s.len[i] / float(L[0].get('speed')) + 2.0; s.shape[i] = np.array([[float(v) for v in p.split(',')[:2]] for p in L[len(L) // 2].get('shape').split()]); s.lanes[i] = len(L); s.ends[i] = (e.get('from'), e.get('to'))
        s.out = collections.defaultdict(list); s.back = collections.defaultdict(list)
        for c in root.findall('connection'):
            a, b = c.get('from'), c.get('to')
            if a in s.len and b in s.len and c.get('dir') != 't' and b != other(a) and b not in s.out[a]: s.out[a].append(b); s.back[b].append(a)
        s.big = {e: any(k in t for k in MAIN) for e, t in s.type.items()}
    def quiet(s):
        """metres along side streets from the middle of each side street to the next main road"""
        import heapq
        at = collections.defaultdict(list); d = {}
        for e, (a, b) in s.ends.items(): at[a].append(e); at[b].append(e)
        h = [(0.0, n) for n in {n for e in s.ends if s.big[e] for n in s.ends[e]}]; heapq.heapify(h)
        while h:
            q, n = heapq.heappop(h)
            if n in d: continue
            d[n] = q
            for e in at[n]:
                if not s.big[e]: m = s.ends[e][1] if s.ends[e][0] == n else s.ends[e][0]; heapq.heappush(h, (q + s.len[e], m))
        return {e: min(d.get(a, 1e9), d.get(b, 1e9)) + s.len[e] / 2 for e, (a, b) in s.ends.items() if not s.big[e]}
def turns_round(T, near=35.0, far=260.0):
    """-> a question for a way (a list of roads): does it come back along the other side of the road it came by?  Where a road has two carriageways these have different numbers, so that nobody notices from the numbers.
    Compares each road with the ones up to 260 m further on: the opposite direction, less than 35 m beside it, and not farther on along it"""
    H = {}
    for e, q in T.shape.items(): d = q[-1] - q[0]; n = math.hypot(*d); H[e] = (q[0], q[-1], (d[0] / n, d[1] / n) if n > 1.0 else None, T.len[e])
    def back(E):
        for i, e in enumerate(E):
            a, b, u, m = H[e]
            if u is None or m < 6.0: continue
            s = 0.0
            for f in E[i + 1:i + 40]:
                c, d, w, k = H[f]
                if w is not None and k >= 6.0 and u[0] * w[0] + u[1] * w[1] < -.9:
                    x = ((c[0] + d[0]) / 2 - b[0], (c[1] + d[1]) / 2 - b[1]); al = x[0] * u[0] + x[1] * u[1]; si = abs(x[0] * u[1] - x[1] * u[0])
                    if si < near and -400.0 < al < 25.0: return i, e, f
                s += k
                if s > far: break
        return None
    return back
def places(T):
    """each counted place -> {compass letter: [roads of the net]}, or why it can't be used"""
    F = json.load(open(os.path.join(TR, 'hours', 'flow_hours.json'), encoding='utf-8')); W = []
    for f in ('satnav/roads.json.gz', 'nav/west/roads_west.json.gz'):
        f = os.path.join(TR, '..', f)
        for w in json.load(gzip.open(f, 'rt', encoding='utf-8'))['ways'] if os.path.exists(f) else ():
            t = w.get('tags', w); p = np.array(w.get('pts') or w.get('points') or w.get('p'), float)
            if len(p) > 1 and t.get('highway', '').replace('_link', '') in ('trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential'): W.append((t, p - (485000.0, 165000.0)))
    out = []
    for p in F['points']:
        x, y = p['east'] - 485000.0, p['north'] - 165000.0; row = dict(id=p['id'], road=p['road'], name=p['name'], east=p['east'], north=p['north'], roads={}); out.append(row); best = None; major = p['road'][0] in 'AB' and len(p['road']) > 1
        for t, q in W:
            if major and p['road'] not in t.get('ref', '').replace(' ', '').split(';'): continue
            a, b = q[:-1], q[1:]; v = b - a; f = np.clip(((x - a[:, 0]) * v[:, 0] + (y - a[:, 1]) * v[:, 1]) / np.maximum((v ** 2).sum(1), 1e-9), 0, 1); z = a + v * f[:, None]; d = np.hypot(z[:, 0] - x, z[:, 1] - y) + (0.0 if major or not p['name'] or t.get('name') == p['name'] else 40.0); i = int(np.argmin(d))
            if best is None or d[i] < best[0]: best = (float(d[i]), t, z[i], v[i] / np.hypot(*v[i]))
        if best is None or best[0] > 160.0: row['why'] = 'no such road in the drawn town'; continue
        d, t, at, v = best
        if not inside(*at, 0.0):          # just outside: the same road where it is cut off, if that is near
            c = [e for e in T.shape if T.big[e] and (not T.back[e] and not inside(*T.shape[e][0]) or not T.out[e] and not inside(*T.shape[e][-1])) and min(np.hypot(*(T.shape[e] - at).T)) < 480.0 and abs(((T.shape[e][-1] - T.shape[e][0]) @ v) / max(np.hypot(*(T.shape[e][-1] - T.shape[e][0])), .1)) > .5]
            if not c: row['why'] = 'outside the drawn town'; continue
            row['edge'] = True; E = [(e, (T.shape[e][-1] - T.shape[e][0]) @ v) for e in c]
        else:
            wide = [0.0]          # how far to each side the same road's other carriageway lies
            for t2, q in W:
                if (t2.get('ref') or t2.get('name')) == (t.get('ref') or t.get('name')): wide += [s for s, c in cross(q, at, v, 40.0) if abs(c) > .8]
            E = []
            for e, q in T.shape.items():
                if min(abs(q[:, 0] - at[0])) > 60 + T.len[e] or min(abs(q[:, 1] - at[1])) > 60 + T.len[e]: continue
                for z in (at, at + 12.0 * v, at - 12.0 * v):          # (a road that ends just there: a few metres on)
                    F_ = [(e, c) for s, c in cross(q, z, v, 45.0) if abs(c) > .8 and min(wide) - 7.5 < s < max(wide) + 7.5]
                    if F_: E += F_; break
        ang = math.degrees(math.atan2(v[0], v[1]))
        for w in p['counted']:
            k = math.cos(math.radians(ang - dict(N=0, E=90, S=180, W=270)[w])); row['roads'][w] = sorted({e for e, c in E if c * k > 0})
        if not any(row['roads'].values()): row['why'] = 'no road of the net crosses there'
    return F, out
def cross(P, at, v, far):
    """where a line of points crosses the line across the road at that place: [(metres to the right, cosine against v)]"""
    d = P - at; al = d @ v; la = d[:, 0] * v[1] - d[:, 1] * v[0]; out = []
    for i in np.flatnonzero((al[:-1] < 0) != (al[1:] < 0)):
        f = -al[i] / (al[i + 1] - al[i]); q = la[i] + f * (la[i + 1] - la[i]); u = P[i + 1] - P[i]
        if abs(q) < far: out.append((float(q), float((u @ v) / (np.hypot(*u) + 1e-9))))
    return out
KINDS = ('through', 'in_work', 'in_home', 'work_out', 'home_out', 'home_work', 'work_home', 'home_home')
SHARE = {'0800': (.20, .20, .03, .03, .20, .22, .02, .10), '1400': (.24, .10, .12, .12, .12, .11, .11, .08), '1730': (.20, .03, .20, .20, .04, .03, .22, .08),
         '0430': (.34, .18, .05, .04, .24, .10, .02, .03), '0540': (.26, .22, .03, .03, .24, .16, .02, .04), '1127': (.24, .10, .11, .11, .13, .11, .10, .10), '2020': (.20, .05, .24, .13, .11, .04, .14, .09), '2135': (.20, .04, .27, .13, .10, .03, .15, .08), '2210': (.22, .04, .29, .13, .08, .03, .14, .07), '2345': (.25, .03, .34, .13, .06, .02, .12, .05)}          # ASSUMED: how the journeys of an hour are made up before the fit (morning out of the houses, evening back)
def pool(n=130000):
    T = Town(); rng = random.Random(32); Q = T.quiet(); os.makedirs(WORK, exist_ok=True)
    IN = [e for e in T.shape if not T.back[e] and not inside(*T.shape[e][0]) and T.out[e]]; OUT = [e for e in T.shape if not T.out[e] and not inside(*T.shape[e][-1]) and T.back[e]]
    cls = dict(motorway=14, trunk=12, primary=8, secondary=5, tertiary=2.5, unclassified=.6, residential=.2); cw = lambda e: next((w for k, w in cls.items() if k in T.type[e]), .1) * T.lanes[e]
    home = [e for e, d in Q.items() if T.type[e] in ('residential', 'living_street') and 80.0 < d < 1e8 and T.len[e] > 8.0 and inside(*T.shape[e][0]) and T.out[e] and T.back[e]]; work = [e for e, d in Q.items() if T.type[e] == 'unclassified' and 50.0 < d < 1e8 and T.len[e] > 8.0 and inside(*T.shape[e][0]) and T.out[e] and T.back[e]]
    print('%d roads come in, %d go out, %d pieces of side street with houses (%.0f km), %d of other side streets (%.0f km)' % (len(IN), len(OUT), len(home), sum(T.len[e] for e in home) / 1000, len(work), sum(T.len[e] for e in work) / 1000))
    W = dict(i=(IN, [cw(e) for e in IN]), o=(OUT, [cw(e) for e in OUT]), h=(home, [T.len[e] for e in home]), w=(work + home, [6.0 * T.len[e] for e in work] + [.25 * T.len[e] for e in home])); ends = dict(through='io', in_work='iw', in_home='ih', work_out='wo', home_out='ho', home_work='hw', work_home='wh', home_home='hh'); mix = dict(zip(KINDS, (.26, .12, .12, .12, .12, .1, .1, .06)))
    pick = {k: rng.choices(*W[k], k=n) for k in W}
    with open(os.path.join(WORK, 'pool.trips.xml'), 'w') as f:
        f.write('<routes>\n'); m = 0
        for k in KINDS:
            a, b = (rng.choices(*W[q], k=int(n * mix[k])) for q in ends[k])
            for x, y in zip(a, b):
                if x.lstrip('-') != y.lstrip('-'): f.write('<trip id="%s.%d" depart="%d" from="%s" to="%s"/>\n' % (k, m, m, x, y)); m += 1
        f.write('</routes>\n')
    import l1_lines; net = l1_lines.net_file()          # with the bends and the shortened road of job 30
    if not os.path.exists(net): open(net, 'wb').write(gzip.open(os.path.join(LI, 'town.net.xml.gz')).read())
    import sumo
    r = subprocess.run([os.path.join(sumo.SUMO_HOME, 'bin', 'duarouter'), '-n', net, '--route-files', os.path.join(WORK, 'pool.trips.xml'), '-o', os.path.join(WORK, 'pool.rou.xml'), '--ignore-errors', 'true', '--no-warnings', 'true', '--no-step-log', 'true', '--weights.random-factor', '1.5', '--seed', '7', '--xml-validation', 'never'], capture_output=True, text=True); print('duarouter', r.returncode, r.stderr[-200:])
    keep(T)
    look(T)
def keep(T):
    """the routed journeys that somebody would really drive -> pool.npz"""
    ids = {e: i for i, e in enumerate(sorted(T.len))}; kind, off, E = [], [0], []; bad = 0; back = turns_round(T); round_ = 0
    for i, w in re.findall(r'<vehicle id="([^"]+)"[^>]*>\s*<route edges="([^"]+)"', open(os.path.join(WORK, 'pool.rou.xml')).read()):
        w = w.split()
        if len({e.lstrip('-') for e in w}) < len(w) or any(b not in T.out[a] for a, b in zip(w, w[1:])): bad += 1; continue          # nobody comes by the same road twice, nobody turns round on the spot
        if back(w): round_ += 1; continue
        kind.append(KINDS.index(i.split('.')[0])); E += [ids[e] for e in w]; off.append(len(E))
    np.savez_compressed(os.path.join(WORK, 'pool.npz'), kind=np.array(kind, np.int8), off=np.array(off, np.int64), edges=np.array(E, np.int32), names=np.array(sorted(T.len))); print('%d journeys in the pool, %d thrown away because they come by the same road twice, %d because they turn round and drive back beside it; of each kind %s' % (len(kind), bad, round_, dict(zip(KINDS, np.bincount(kind, minlength=8).tolist()))))
def look(T):
    F, P = places(T); json.dump(P, open(os.path.join(WORK, 'places.json'), 'w'), indent=0); used = [p for p in P if 'why' not in p]; print('%d of %d counted places used (%d of them where their road leaves the drawn town); not used: %s' % (len(used), len(P), sum('edge' in p for p in used), '; '.join('%s %s (%d, %d): %s' % (p['road'], p['name'], p['east'], p['north'], p['why']) for p in P if 'why' in p)))
    for p in used:
        if any(not v for v in p['roads'].values()): print('   one way only:', p['id'], p['road'], p['name'], {w: len(v) for w, v in p['roads'].items()})
def wanted(label):
    """[(place, letter, cars and vans in that hour)]"""
    F = json.load(open(os.path.join(TR, 'hours', 'flow_hours.json'), encoding='utf-8')); C = {p['id']: p for p in F['points']}; return [(p, w, in_hour(C[p['id']], w, label)) for p in json.load(open(os.path.join(WORK, 'places.json'))) if 'why' not in p for w, e in p['roads'].items() if e]
CAP = dict(residential=200.0, living_street=60.0, unclassified=500.0, tertiary=1000.0)          # vehicles an hour one way at most on roads where nobody has counted
def lights(label, ids, off, E):
    """how the journeys of the pool load the lights: (journeys x groups of lights, share of an hour's green that one car takes in each group, [(name, stages, what is left of an hour after the changes)]); needs groups.json (l2_net.py) and plan_<time>.json (l3_plan.py)"""
    from scipy import sparse
    import plans
    G = json.load(open(os.path.join(WORK, 'groups.json')))['groups']; P = json.load(open(os.path.join(WORK, 'plan_%s.json' % label))); last = np.zeros(len(E), bool); last[off[1:] - 1] = True; to = np.where(last, -1, np.r_[E[1:], -1]); row = np.repeat(np.arange(len(off) - 1), np.diff(off)); I, J = [], []; road = lambda l: l.rsplit('_', 1)[0].split('~')[0]
    for i, g in enumerate(G):
        m = np.zeros(len(E), bool)
        for a, b in {(road(q[0]), road(q[1])) for q in g['links']}:
            if a in ids and b in ids: m |= (E == ids[a]) & (~last if a == b else to == ids[b])          # (a road that is cut at the line)
        r = np.unique(row[m]); I.append(r); J.append(np.full(len(r), i))
    M = sparse.csc_matrix((np.ones(sum(map(len, I))), (np.concatenate(I), np.concatenate(J))), shape=(len(off) - 1, len(G))); one = np.array([P['worst'].get(g['id'], 0.0) / max(P['flow'].get(g['id'], 0.0), 1.0) / 1700.0 for g in G])
    return M, one, [(c['id'], [[i for i in z if not (k and i in c['stages'][0])] for k, z in enumerate(c['stages'])], 1.0 - len(c['stages']) * (5.0 + c['allred']) / P['controllers'][c['id']]['round']) for c in plans.controllers(G) if c['kind'] == 'stages']
def say(before, w, J, one, stop):
    x = [[sum(max([one[i] * f[i] for i in z] or [0.0]) for z in Z) / left for n, Z, left in stop] for f in (before @ J, w @ J)]; order = np.argsort(-np.array(x[0]))[:16]
    print('   how full the lights are with the whole count, and now: ' + ', '.join('%s %.2f %.2f' % (stop[k][0], x[0][k], x[1][k]) for k in order)); print('   journeys an hour %d, now %d; %d of the pool are taken more than twice as often as before' % (before.sum(), w.sum(), (w > 2 * before).sum()))
def fit(label, seed=1, full=None, share=1.0):
    """full: {junction: how full its lights may be, 1 = every second of green used at 1,700 cars an hour and lane; 'rest': the same for all others}.  Then the counts are met as well as they can be without sending more than that through any junction:
    who doesn't meet a full one makes up for those who do, as far as side streets carry it"""
    from scipy import sparse
    T = Town(); Z = np.load(os.path.join(WORK, 'pool.npz')); names = Z['names'].tolist(); ids = {e: i for i, e in enumerate(names)}; off, E, kind = Z['off'], Z['edges'], Z['kind']; n = len(kind); row = np.repeat(np.arange(n), np.diff(off)); M = sparse.csr_matrix((np.ones(len(E)), (row, E)), shape=(n, len(names))); w = np.array(SHARE[label])[kind] / np.maximum(np.bincount(kind, minlength=8), 1)[kind]
    G = wanted(label); A = []; b = []
    for p, l, c in G: g = np.zeros(len(names)); g[[ids[e] for e in p['roads'][l]]] = 1.0; A.append(np.minimum(M @ g, 1.0)); b.append(c)
    A = np.array(A); b = np.array(b); km = np.array([T.len[e] for e in names]); w *= b.sum() / (A @ w).sum(); lim = np.array([CAP.get(T.type[e], 1e9) for e in names]); counted = {ids[e] for p, l, c in G for e in p['roads'][l]}; lim[list(counted)] = 1e9
    for p, l, c in G:          # a side street that was counted carries as many beside the place, too
        todo = [(e, 0.0) for e in p['roads'][l]]; seen = set()
        while todo:
            e, d = todo.pop()
            if e in seen or d > 700.0 or T.big[e]: continue
            seen.add(e); lim[ids[e]] = max(lim[ids[e]], 1.3 * c); todo += [(x, d + T.len[x]) for x in T.out[e] + T.back[e]]
    w0 = w.copy(); hist = []; stop = []; b = b * share
    for it in range(800 if full else 400):
        if it == 400:          # all of the count is fitted: from here on with the full junctions
            J, one, stop = lights(label, ids, off, E); before = w.copy(); goal = [full.get(s[0], full.get(s[0].split(':')[0], full['rest'])) for s in stop]
        eta = 1.0 if it < 150 else .5 if it < 400 or it > 600 else 1.0
        for k in range(len(b)):
            m = A[k] > 0; now = w[m].sum()
            if now > 0: w[m] *= min(4.0, max(.25, max(b[k], 1.0) / now)) ** eta
        np.minimum(w, w0 * 60.0, out=w); np.maximum(w, w0 * 1e-4, out=w)
        if it % 5 == 4:
            f = np.asarray(w @ M).ravel(); over = f > lim * 1.02
            if over.any(): r = np.where(over, lim / np.maximum(f, 1e-9), 1.0); s = np.ones(n); np.minimum.at(s, row, r[E]); w *= s
        for _ in range(4 if stop else 0):          # (a journey may meet several of them)
            y = one * (w @ J)
            for (_, stages, left), m in zip(stop, goal):
                top = [max(z, key=lambda i: y[i]) for z in stages if z]; x = sum(y[i] for i in top) / left
                if x > m:
                    for i in top: w[J.indices[J.indptr[i]:J.indptr[i + 1]]] *= (m / x) ** (1.0 / 1.5)
        if it % 100 == 99: hist.append(float(np.abs(A @ w - b).sum() / b.sum()))
    q = np.random.default_rng(seed); x = w * BLOCK / 3600.0; order = np.lexsort((E[off[1:] - 1], E[off[:-1]], kind)); c = np.cumsum(x[order]) + q.random(); times = np.diff(np.r_[0, np.floor(c)]).astype(int); chosen = np.repeat(order, times); d = np.sort(q.random(len(chosen)) * BLOCK); q.shuffle(chosen)
    f = np.asarray(w @ M).ravel(); got = np.asarray(np.bincount(chosen, minlength=n).astype(float) @ M).ravel() * 3600.0 / BLOCK; tab = []
    for k, (p, l, v) in enumerate(G): tab.append(dict(id=p['id'], road=p['road'], name=p['name'], to=l, counted=round(v), fitted=round(float(A[k] @ w)), drawn=round(float(got[[ids[e] for e in p['roads'][l]]].max()))))
    route = lambda i: [names[e] for e in E[off[i]:off[i + 1]]]; tail = ' type="car" departLane="best" departSpeed="max" departPos="base"'; out = [(t, 't%d' % m, route(i)) for m, (t, i) in enumerate(zip(d, chosen))]; early = []
    for t, i, R in out:          # who would be on the way already when it begins
        c = np.cumsum([1.3 * T.time[e] for e in R]); k = int(np.searchsorted(c, BLOCK - t))
        if k < len(R) - 1: early.append((round(float(q.uniform(0.0, 120.0)), 1), 'early.' + i, R[k:]))
    early.sort()
    with open(os.path.join(WORK, 'base_%s.rou.xml' % label), 'w') as h: h.write('<routes>\n'); [h.write('<vehicle id="%s" depart="%.1f"%s><route edges="%s"/></vehicle>\n' % (i, t, tail, ' '.join(R))) for t, i, R in out + early]; h.write('</routes>\n')
    free = np.array([T.time[e] for e in names]); long = np.asarray(M @ free).ravel()[chosen]; mk = np.bincount(kind[chosen], minlength=8) / len(chosen); json.dump(dict(label=label, places=tab), open(os.path.join(WORK, 'fit_%s.json' % label), 'w')); e = np.abs(A @ w - b); busy = sorted(((f[i], names[i]) for i in range(len(names)) if i not in counted and T.big[names[i]]), reverse=True)[:1]
    full and say(before, w, J, one, stop); print('%s: %d numbers at %d places; off by %.1f %% on average (%s), worst %s' % (label, len(b), len({p['id'] for p, _, _ in G}), 100 * e.sum() / b.sum(), ', '.join('%.3f' % h for h in hist), '; '.join('%s %s to %s: %d instead of %d' % (G[k][0]['road'], G[k][0]['name'], G[k][1], A[k] @ w, b[k]) for k in np.argsort(-e)[:5]))); print('   %d journeys an hour, %.0f s of free driving on average, %.0f cars at once if nobody waits; made up of %s; %d on the way when it begins; most on a road nobody counted: %.0f an hour on %s' % (len(chosen) * 3600 / BLOCK, long.mean(), len(chosen) / BLOCK * long.mean(), ', '.join('%s %.0f %%' % (k, 100 * v) for k, v in zip(KINDS, mk)), len(early), *busy[0]))
if __name__ == '__main__':
    for a in sys.argv[1:] or ['pool', *HOURS]:          # ('1730+{"twin_bridges": 0.6}': with full junctions)
        pool() if a == 'pool' else (lambda T: (keep(T), look(T)))(Town()) if a == 'keep' else look(Town()) if a == 'places' else fit(a.split('+')[0], full=json.loads(a.split('+')[1]) if '+' in a else None)
