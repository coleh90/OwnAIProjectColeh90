"""Who walks where, for one hour: people on the pavements, recorded like the cars (job 47).     python3 make_walkers.py [0800 1400 1730 2135]   -> walkers_<time>.bin, and people_<time>.json for the tests

Everybody is somebody with a way of his own through the whole hour: he goes to the station, the shops, a school, a bus stop, home, and from there on to the next place.  So hardly anybody begins or ends in the middle of the town.
  ways.py    where one may walk      clear.py   when the road is free of the recorded cars and buses, and when the green man shows
He walks at the pace of his figure (people/*/walk.json) times 0.9 to 1.1.  Before a road he goes a little faster or slower, so that he comes to it when it is free; if that doesn't do, he waits at the kerb.
At a bus stop he waits for the next bus of the recorded Monday and gets on at its door; others get off there.  Nobody comes nearer than NEAR to anybody else: who would, goes round him.
How many: PEOPLE below, with where the numbers come from in RESULTS.md.  Needs numpy, scipy, shapely."""
import collections, json, math, os, pickle, random, struct, sys, time, zlib
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import maximum_filter1d, minimum_filter1d
from shapely.geometry import LineString, Point
from shapely.ops import unary_union, nearest_points
from shapely.prepared import prep
from shapely import contains_xy
from ways import Ways, Edge, uu, E0, N0, HERE, B
from clear import Traffic, DT, HOUR
NEAR = .58          # m, the least distance between the middles of two people (two who go together: .55)
BUS = .45          # m, the least distance between the middle of somebody and a bus that drives by
STEP = .25          # m between the points of a way
STOP = .8; GO = .8          # s to come to a stand, s to be at full pace again: the movements 'stop' and 'go' of the figures take as long
PATIENCE = 100.0          # s that somebody waits at a kerb at most
GREEN = 170.0             # s that he waits for a green man at most: some of the recorded ones come only every four minutes
SEED = 47
# the figures: pace m/s, how often (among those who walk), and for how long one of their steps lasts
def figures():
    P = os.path.join(B, 'people'); R = json.load(open(os.path.join(P, 'rocketbox', 'out', 'fbx', 'walk.json'))); O = json.load(open(os.path.join(P, 'r2', 'out', 'fbx', 'walk.json')))
    return [dict(name=n, stride=v['stride'], seconds=v['seconds'], tall=v['tall'], often=3.0 if n.startswith('rb_') else 1.0, slow=.86 if n.endswith('71') else .95 if n.endswith('62') else 1.0, stop_from=v['moves']['stop']['from'], halt_from=v['moves']['halt']['from'], go_to=v['moves']['go']['to']) for D in (R, O) for n, v in D.items()]          # stop_from, halt_from, go_to: at which moment of a step he begins to stop (the one foot first, the other one first) and has set off (people/stops.py)
# people on foot in the drawn part of the town, all that the file holds (the game shows half of them: walkers_r1.SHARE).  town: under way all the hour; centre: in the shopping streets; talk: pairs that stand there together; board, alight: for each bus at each stop; train: who leaves and who comes with each train
PEOPLE = {'0800': dict(town=480, centre=45, talk=4, board=.50, alight=.45, train=(18, 12)),
          '1400': dict(town=380, centre=130, talk=11, board=.45, alight=.45, train=(7, 7)),
          '1730': dict(town=400, centre=110, talk=9, board=.35, alight=.55, train=(8, 20)),
          '2135': dict(town=110, centre=36, talk=5, board=.20, alight=.35, train=(2, 5))}
# where they want to go (shares).  school: until 8:50 to the gate, a few minutes there and home; from 14:40 to the gate to wait
GOALS = {'0800': dict(school=.30, station=.12, centre=.22, bus=.05, home=.16, round=.15),
         '1400': dict(school=.03, station=.04, centre=.32, bus=.04, home=.35, round=.22),
         '1730': dict(school=.00, station=.06, centre=.17, bus=.04, home=.60, round=.13),
         '2135': dict(school=.00, station=.05, centre=.10, bus=.03, home=.66, round=.16)}
BEGIN = {'0800': (.90, .05), '1400': (.55, .40), '1730': (.45, .40), '2135': (.50, .42)}          # where they are at the first second: at home, in the centre; the rest anywhere
SCHOOLS = ('Garth Hill College', 'Meadow Vale Primary School', 'Ranelagh School', 'Bracknell and Wokingham College', "King's Academy Easthampstead Park", "Jennett's Park, the shop and school")
MORE_SCHOOLS = {'Brakenhale School': (486985.0, 167190.0)}          # from the name of its bus stop
CENTRE = (486840.0, 169120.0, 487260.0, 169640.0); STATION = (486872.0, 168985.0)
WEIGHT = dict(footway=1.0, cycleway=1.03, pedestrian=.9, path=1.1, track=1.35, bridleway=1.5, crossing=1.0)
PENALTY = dict(service=2, residential=5, living_street=3, unclassified=12, tertiary=22, tertiary_link=22, busway=10)          # m that a crossing counts more
def away(points, x, y): return np.hypot(points[:, 0] - x, points[:, 1] - y)
class Town:
    def __init__(s, seed=SEED):
        s.W = W = Ways(); s.xy = np.array(W.nodes); s.q = random.Random(seed); n = len(W.nodes); a = np.array([e.a for e in W.edges]); b = np.array([e.b for e in W.edges])
        s.cost = np.array([e.L * WEIGHT.get(e.kind, 1.1) + (PENALTY.get(e.big, 45) + (25 if e.men else 0) if e.kind == 'crossing' else 0) for e in W.edges]); s.pair = {}
        for i, (u, v) in enumerate(zip(a, b)):
            k = (min(u, v), max(u, v))
            if u != v and (k not in s.pair or s.cost[i] < s.cost[s.pair[k]]): s.pair[k] = i
        I = np.array(sorted(s.pair.values())); s.graphs = []
        for g in range(6):          # not everybody takes the same way: six opinions of what is short
            r = np.random.default_rng(g); c = s.cost[I] * (r.uniform(.85, 1.3, len(I)) if g else 1.0); s.graphs.append(coo_matrix((np.r_[c, c], (np.r_[a[I], b[I]], np.r_[b[I], a[I]])), shape=(n, n)).tocsr())
        from scipy.sparse.csgraph import connected_components
        _, s.part = connected_components(s.graphs[0]); km = np.zeros(s.part.max() + 1); np.add.at(km, s.part[a], [e.L / 1000 for e in W.edges]); s.good = km[s.part] > 1.5; s.main = s.part == np.argmax(km); s.memo = {}; s.ok = np.array([not W.kerb(*q) for q in s.xy])
        # where people live: every 25 m of street, to the nearest path
        home = np.zeros(n); near = [i for i in range(n) if s.good[i]]; from scipy.spatial import cKDTree; K = cKDTree(s.xy[near])
        for L, t in W.road:
            if t.get('highway') in ('residential', 'living_street'):
                for m in np.arange(5, L.length, 25.0):
                    p = L.interpolate(m); d, j = K.query((p.x, p.y), distance_upper_bound=90.0)
                    if np.isfinite(d): home[near[j]] += 1
        calm = s.ok; home *= calm; s.home = np.flatnonzero(home); s.homes = {}
        for c in [None, *set(s.part[s.home].tolist())]:          # where there are only few, nobody lives: he couldn't go anywhere
            H = s.home if c is None else s.home[s.part[s.home] == c]
            if c is None or len(H) >= 12: s.homes[c] = (H, np.cumsum(home[H]))
        keep = np.isin(s.part[s.home], [c for c in s.homes if c is not None]); s.home = s.home[keep]; s.homes[None] = (s.home, np.cumsum(home[s.home])); s.areas = [A for A, w in W.areas]; c = [s.near(uu((x, y))) for x, y in ()]
        x0, y1 = uu((CENTRE[0], CENTRE[1])); x1, y0 = uu((CENTRE[2], CENTRE[3])); In = prep(unary_union([A.buffer(1.0) for A in s.areas]))
        s.centre = [i for i in range(n) if s.main[i] and calm[i] and x0 < s.xy[i, 0] < x1 and y0 < s.xy[i, 1] < y1]; s.shops = [i for i in s.centre if In.contains(Point(s.xy[i]))]; window = {(round(uu((a / 100, b / 100))[0], 2), round(uu((a / 100, b / 100))[1], 2)) for a, b in W.windows}; s.window = {i for i in s.centre if (round(s.xy[i, 0], 2), round(s.xy[i, 1], 2)) in window}
        s.station = s.near(uu(STATION)); P = {p['name']: (p['east'], p['north']) for p in json.load(open(os.path.join(B, 'satnav', 'places.json'), encoding='utf-8'))}; s.schools = {k: s.near(uu(q)) for k, q in [(k, P[k]) for k in SCHOOLS if k in P] + list(MORE_SCHOOLS.items())}
        s.calm = calm; s.busstation = [i for i in range(n) if s.main[i] and calm[i] and math.hypot(s.xy[i, 0] - uu((486968, 169045))[0], s.xy[i, 1] - uu((486968, 169045))[1]) < 45]
        s.round = [i for i in range(n) if s.good[i] and calm[i] and any(W.edges[j].kind in ('track', 'path', 'bridleway') for j in W.at[i])]
        s.rounds = collections.defaultdict(list); [s.rounds[s.part[i]].append(i) for i in s.round]
    def near(s, p, only=None):
        d = away(s.xy, *p) + np.where(s.good & s.ok, 0, 1e9); return int(np.argmin(d))
    def to(s, goal, g):
        """from every node the next one on the way to goal, and how far"""
        if (goal, g) not in s.memo:
            if len(s.memo) > 4000: s.memo.clear()
            d, p = dijkstra(s.graphs[g], directed=False, indices=goal, return_predecessors=True); s.memo[goal, g] = (d.astype(np.float32), p.astype(np.int32))
        return s.memo[goal, g]
    def route(s, a, goal, g):
        """[(edge, from its end to its beginning?)], or None"""
        d, p = s.to(goal, g); R = []
        if not np.isfinite(d[a]): return None
        while a != goal: b = int(p[a]); i = s.pair[min(a, b), max(a, b)]; R.append((i, s.W.edges[i].a != a)); a = b
        return R
class Nobody(Exception): pass
class Person:
    """one hour of somebody: pieces of way, and when he is how far (at: metres, second; a stand is two entries at one place)"""
    def __init__(s, fig, v, t0=0.0, begin=0): s.fig, s.v, s.t0, s.t = fig, v, t0, t0; s.P = []; s.at = [(0.0, t0)]; s.m = 0.0; s.free = 0.0; s.stands = []; s.cross = []; s.begin, s.end = begin, 0; s.bump = []; s.left = .4; s.side = 0.0; s.what = ''          # free: metres since he had to be somewhere at a given second; begin, end: 0 in the open, 1 at a door; left: how far he keeps to the left; side: where he goes on a square
    def mark(s): return len(s.P), list(s.at), s.m, s.t, s.free, len(s.stands), len(s.cross), len(s.bump)
    def back(s, k): del s.P[k[0]:], s.stands[k[5]:], s.cross[k[6]:], s.bump[k[7]:]; s.at = list(k[1]); s.m, s.t, s.free = k[2:5]
    def add(s, pts, kind, edge=None):
        pts = np.asarray(pts, float); L = float(np.hypot(*np.diff(pts, axis=0).T).sum()); s.P.append((pts, kind, s.m, edge)); s.m += L; return L
    def go(s, L, v=None): s.t += L / (v or s.v); s.at.append((s.m, s.t)); s.free += L
    def wait(s, until, yaw=None):
        """he comes to a stand here (the last STOP seconds he slows down) and sets off again at 'until'"""
        a = s.t + STOP / 2; until = max(until, a + .3); s.stands.append((s.m, a, until, yaw)); s.t = until + GO / 2; s.at.append((s.m, s.t)); s.free = 0.0
    def shift(s, t):
        """the last s.free metres take as long as needed to be here at second t"""
        m0 = s.m - s.free; k = [j for j, (m, u) in enumerate(s.at) if m > m0 + 1e-6]
        if k: u0 = s.at[k[0] - 1][1]; f = (t - u0) / max(s.t - u0, 1e-6); s.at[k[0]:] = [(m, u0 + (u - u0) * f) for m, u in s.at[k[0]:]]
        s.t = t
def piece(W, i, back): P = np.array(W.edges[i].line.coords); return P[::-1] if back else P
def walk(W, X, p, R, until=HOUR):
    """he takes route R.  On the way to a road he adapts his pace a little, so that he comes to it when it is free, or he waits at the kerb"""
    for i, back in R:
        e = W.edges[i]
        if p.t >= until: return False
        if e.kind != 'crossing': p.go(p.add(piece(W, i, back), e.kind, (i, back))); continue
        v = min(p.v * 1.05, 1.6); ok = X.free(i, back, v); n = len(ok); lo, hi = p.t - p.free / p.v * .09, p.t + p.free / p.v * .10; J = [j for j in range(max(0, int(math.ceil(lo / DT))), min(n - 1, int(hi / DT)) + 1) if ok[j]]
        if p.t >= HOUR - 1: return False
        if J: p.shift(min(J, key=lambda j: abs(j * DT - p.t)) * DT)
        else:
            j0 = int((p.t + STOP / 2 + .5 + GO / 2) / DT) + 1; j1 = j0 + int((GREEN if e.men else PATIENCE) / DT); J = np.flatnonzero(ok[j0:j1])
            if not len(J):
                if j1 >= n: p.wait(HOUR + 2); return False          # the hour ends while he waits
                raise Nobody('the road is never free')
            p.wait((j0 + int(J[0])) * DT - GO / 2)
        p.cross.append((i, back, p.t, v)); p.add(piece(W, i, back), 'crossing', (i, back)); p.go(W.edges[i].L, v); p.free = 0.0
    return True
# ------------------------------------------------ the line he walks, and where he is at every quarter of a second
def soft(a, metres):
    """the mean over so many metres either side, nearer ones count more"""
    n = max(1, int(round(metres / STEP))); k = np.r_[np.arange(1, n + 1), np.arange(n + 1, 0, -1)].astype(float); k /= k.sum(); return np.convolve(np.pad(a, (n, n), mode='edge'), k, 'valid')
def line(p, W, since=0.0):
    """his way from metre 'since' on: points every STEP metres, which way is left, how far he may go to either side (lo, hi), and how far he goes by himself (w)"""
    k0 = max(0, next((k for k in range(len(p.P) - 1, -1, -1) if p.P[k][2] <= since), 0)); Q = p.P[k0:]; m_ = Q[0][2]; P = np.vstack([q[0] for q in Q]); keep = np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-6]; P = P[keep]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))] + m_; m = np.arange(m_, c[-1] + STEP, STEP); C = np.c_[np.interp(m, c, P[:, 0]), np.interp(m, c, P[:, 1])]
    n = len(m); lo = np.zeros(n); hi = np.zeros(n); w = np.zeros(n); wide = np.zeros(n, bool); firm = np.zeros(n, bool); at = [q[2] for q in Q] + [1e9]
    for (pts, kind, m0, edge), m1 in zip(Q, at[1:]):
        z = slice(*np.searchsorted(m, (m0, m1)))
        if edge is None: firm[z] = True; continue
        R, inside, h = W.room(edge[0]); L = W.edges[edge[0]].L; u = np.linspace(0, L, len(R)); x = m[z] - m0; x = L - x if edge[1] else x; a, b = np.interp(x, u, R[:, 0]), np.interp(x, u, R[:, 1]); lo[z], hi[z] = (-b, -a) if edge[1] else (a, b); w[z] = h; wide[z] = inside
    low, high = lo.copy(), hi.copy(); k = int(2.0 / STEP); lo = maximum_filter1d(lo, 2 * k + 1, mode='nearest'); hi = minimum_filter1d(hi, 2 * k + 1, mode='nearest'); mid = (lo + hi) / 2; x = lo > hi; lo[x] = hi[x] = mid[x]          # the narrowest within 2 m
    S = np.c_[soft(C[:, 0], 1.25), soft(C[:, 1], 1.25)]; S[firm] = C[firm] * .5 + S[firm] * .5; S[0], S[-1] = C[0], C[-1]; d = np.gradient(S, axis=0); l = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6); d = np.c_[soft(d[:, 0] / l, .75), soft(d[:, 1] / l, .75)]; l = np.maximum(np.hypot(d[:, 0], d[:, 1]), .25); return dict(m=m, S=S, left=np.c_[d[:, 1], -d[:, 0]] / l[:, None], lo=lo, hi=hi, low=np.minimum(low, high), high=np.maximum(low, high), w=w, wide=wide)
def track(p, L, t0=None):
    """(first quarter second, x, y, metres) for the time that he is there, or from second t0 on"""
    o = np.clip(np.where(L['wide'], p.side, np.minimum(p.left, L['w'])), L['lo'], L['hi']); o = soft(o, 2.0)
    for a, b, h in p.bump: f = np.clip(np.minimum((L['m'] - a) / 3.0 + 1, (b - L['m']) / 3.0 + 1), 0, 1); o = o + h * f * f * (3 - 2 * f)
    o = np.clip(o, L['low'], L['high'])
    T = L['S'] + L['left'] * o[:, None]
    for _ in range(9):          # where he turns round, left becomes right: nearer to the line there, so that he needn't hurry from one side to the other
        f = np.hypot(*np.diff(T, axis=0, append=T[-1:]).T) > STEP * 1.3
        if not f.any(): break
        o = o * soft(np.where(maximum_filter1d(f, 13, mode='nearest'), .6, 1.0), 1.5); T = L['S'] + L['left'] * o[:, None]
    T = np.c_[soft(T[:, 0], .5), soft(T[:, 1], .5)]; A = np.array(p.at); k0 = int(math.ceil((p.t0 if t0 is None else max(p.t0, t0)) / DT)); k1 = min(int(HOUR / DT), int(p.at[-1][1] / DT) + 1); t = np.arange(k0, k1) * DT; u = A[:, 1] + np.arange(len(A)) * 1e-7; m = np.interp(t, u, A[:, 0])
    for M, a, b, yaw in p.stands:          # slowing down and setting off
        for z, t0, t1, g in (((t > a - STOP) & (t < a), a - STOP, a, lambda x: -x * x / (2 * STOP) * v), ((t > b) & (t < b + GO), b, b + GO, lambda x: x * x / (2 * GO) * v)):
            if z.any(): e = (t0 if t1 == a else t1); v = abs(M - np.interp(e, u, A[:, 0])) / (STOP / 2 if t1 == a else GO / 2); m[z] = M + g((a - t[z]) if t1 == a else (t[z] - b))
        m[(t >= a) & (t <= b)] = M
    return k0, np.interp(m, L['m'], T[:, 0]), np.interp(m, L['m'], T[:, 1]), m
# ------------------------------------------------ everybody together
class Crowd:
    def __init__(s, T, label, folder=None, seed=SEED, say=print):
        s.T = T; s.W = T.W; s.label = label; s.X = Traffic(s.W, label, folder); s.q = random.Random('%s %s' % (seed, label)); s.F = figures(); s.n = int(HOUR / DT); s.x = np.full((0, s.n), np.nan, np.float32); s.y = s.x.copy(); s.who = []; s.rest = collections.Counter(); s.say = say
    # ---- one person
    def figure(s, standing=False): F = [f for f in range(len(s.F))]; return s.q.choices(F, [s.F[f]['often'] for f in F])[0]
    def pace(s, f): F = s.F[f]; return F['stride'] / F['seconds'] * F['slow'] * s.q.uniform(.92, 1.09)
    def person(s, t0=0.0, begin=0, what=''):
        f = s.figure(); p = Person(f, s.pace(f), t0, begin); p.left = s.q.uniform(.25, .55); p.side = s.q.uniform(-3.2, 3.2); p.what = what; p.g = s.q.randrange(6); return p
    def clash(s, p, L, t0, seen):
        """he walks as he has it in mind, from second t0 on: (where he is, [(from metre, to metre, how far to the left, when)] to go round others)"""
        k0, x, y, m = track(p, L, t0); n = len(x); g = NEAR + .09; new = []
        if n < 2: return (k0, x, y, m), []
        z = slice(k0, k0 + n); N = len(s.who); far = (s.x[:N, z][:, ::8] - x[::8]) ** 2 + (s.y[:N, z][:, ::8] - y[::8]) ** 2; I = np.flatnonzero((far < 49.0).any(1)) if N else []; J = np.clip(((m - L['m'][0]) / STEP).astype(int), 0, len(L['m']) - 1); l = L['left'][J]
        for i in I:
            dx, dy = s.x[i, z] - x, s.y[i, z] - y; c = np.flatnonzero(dx * dx + dy * dy < NEAR * NEAR)
            if not len(c): continue
            la = dx * l[:, 0] + dy * l[:, 1]; al = -dx * l[:, 1] + dy * l[:, 0]; close = (np.abs(al) < 1.0) & (np.abs(la) < 1.3)
            for r in np.split(c, np.flatnonzero(np.diff(c) > 6) + 1):          # every time that they meet
                a, b = r[0], r[-1]; q = r[int(np.argmin(dx[r] ** 2 + dy[r] ** 2))]
                while a > 0 and close[a - 1]: a -= 1
                while b < n - 1 and close[b + 1]: b += 1
                at = int(m[q]) // 2; seen[at] += 1; h = [la[q] - g, la[q] + g]; o = (x[q] - L['S'][J[q], 0]) * l[q, 0] + (y[q] - L['S'][J[q], 1]) * l[q, 1]; h.sort(key=lambda v: abs(v) + 5.0 * max(0.0, o + v - L['hi'][J[q]], L['lo'][J[q]] - o - v)); new.append((float(m[a]) - .3, float(m[b]) + .3, float(h[seen[at] % 4 == 3]), q))
        if not new:          # and not in the way of a bus that cuts a corner
            o1, o2 = (16 if p.begin and k0 * DT < p.t0 + 4 else 0), n - (28 if p.end else 0)          # (not while he gets off or on)
            for a, b, px, py in s.X.beside(k0 + o1, x[o1:o2], y[o1:o2], BUS) if o2 > o1 else ():
                a += o1; b += o1; q = (a + b) // 2; h = px * l[q, 0] + py * l[q, 1]; seen['bus', (k0 + a) // 8] += 1; new.append((float(m[a]) - .3, float(m[b]) + .3, (-.5 if h > 0 else .5) * (1 if seen['bus', (k0 + a) // 8] % 4 else -1.5), q))
        new.sort(key=lambda v: v[3]); out = []; last = -99          # of those close together only the first: the next round shows whether the others are still in the way
        for v in new:
            if v[3] - last > 24: out.append(v); last = v[3]
        return (k0, x, y, m), out
    def settle(s, p, since, tries=7):
        """the piece of way since then: nobody comes near him there, or he goes round"""
        m0 = max(0.0, since[2] - (since[4] or 0.0)); A = np.array(since[1]); t0 = float(np.interp(m0, A[:, 0], A[:, 1])) - 3.0; L = line(p, s.W, m0 - 12.0); seen = collections.Counter()
        for _ in range(tries):
            _, new = s.clash(p, L, max(t0, p.t0), seen)
            if not new: return
            p.bump += [v[:3] for v in new]
        raise Nobody('no way round the others')
    def put(s, p, tries=16):
        """into the crowd, if he comes near nobody"""
        L = line(p, s.W); seen = collections.Counter()
        for _ in range(tries):
            (k0, x, y, m), new = s.clash(p, L, None, seen)
            if len(x) < 8: raise Nobody('too short')
            if not new: s.keep(p, k0, x, y, m); return p
            p.bump += [v[:3] for v in new]
        raise Nobody('no way round the others')
    def keep(s, p, k0, x, y, m):
        if len(s.who) >= len(s.x): s.x = np.vstack([s.x, np.full((200, s.n), np.nan, np.float32)]); s.y = np.vstack([s.y, np.full((200, s.n), np.nan, np.float32)])
        i = len(s.who); s.x[i, k0:k0 + len(x)] = x; s.y[i, k0:k0 + len(x)] = y; p.k0, p.x, p.y, p.met = k0, x, y, m; s.who.append(p)
    # ---- where to
    def goal(s, p, at):
        """the next place he wants to go to, and how long he stays"""
        T, q = s.T, s.q; G = GOALS[s.label]
        for _ in range(40):
            what = q.choices(list(G), list(G.values()))[0]; stay = 0.0
            if what == 'school':
                if s.label == '1400' and p.t < 2400 or s.label == '0800' and p.t > 3000: continue
                g = T.schools[q.choice(list(T.schools))]; stay = q.uniform(60, 300) if s.label == '0800' else q.uniform(300, 1200)
            elif what == 'station': g = T.station; stay = q.uniform(20, 120)
            elif what == 'centre': g = q.choice(T.centre)
            elif what == 'bus': g = q.choice(T.busstation or [T.station]); stay = q.uniform(60, 400)
            elif what == 'home': g = s.home(T.part[at])
            else: g = q.choice(T.rounds.get(T.part[at]) or T.round)
            if g == at or not np.isfinite(T.to(g, p.g)[0][at]): continue
            far = T.to(g, p.g)[0][at]
            if far > (1500 if what != 'round' else 2500) or far < 40: continue
            return g, stay, what
        raise Nobody('nowhere to go')
    def home(s, part=None):
        """a place where people live (in this part of the net)"""
        H, w = s.T.homes[part] if part in s.T.homes else s.T.homes[None]; return int(H[np.searchsorted(w, s.q.random() * w[-1])])
    def leg(s, p, at, g, stay, until, yaw=None):
        """from here to g, and a while there; if that doesn't work out he is as he was -> did it, and is he still under way"""
        R = s.T.route(at, g, p.g)
        if R is None: return None
        if p.P and p.P[-1][3] and R and R[0] == (p.P[-1][3][0], not p.P[-1][3][1]) and not (p.stands and p.stands[-1][0] > p.m - .01): return None          # not straight back the way he came
        k = p.mark()
        try:
            on = walk(s.W, s.X, p, R, until)
            if stay and on and p.t < until: p.wait(p.t + stay, yaw)
            s.settle(p, k); return 'on' if on else 'over'
        except Nobody as e: s.rest[str(e)] += 1; p.back(k); return None
    def roam(s, p, at, until=HOUR, first=None):
        """from place to place until that second -> where he is then"""
        while p.t < until:
            for n in range(16):
                g, stay, what = first if first else s.goal(p, at); first = None; r = s.leg(p, at, g, stay, until)
                if r: break
                if n == 10: p.wait(p.t + s.q.uniform(5, 20), None)          # he thinks it over
            else: raise Nobody('no way on from here')
            if r == 'over': return None
            at = g
        return at
    # ---- the kinds of people
    def try_(s, n, make, what):
        """n of them, each with a few tries"""
        t = time.time(); got = 0
        for _ in range(n):
            for k in range(12):
                try: make(); got += 1; break
                except Nobody as e: s.rest[str(e)] += 1
        s.say('   %-34s %4d of %4d   (%.0f s)' % (what, got, n, time.time() - t), flush=True)
    def someone(s):
        q = s.q; a, b = BEGIN[s.label]; r = q.random(); at = s.home() if r < a else q.choice(s.T.centre) if r < a + b else q.choice(s.T.round); p = s.person(what='town'); first = None
        if q.random() < .85:          # when the hour begins he is on his way already, somewhere between there and where he wants to go
            first = s.goal(p, at); R = s.T.route(at, first[0], p.g) or []; C = [n for i, back in R for n in [s.W.edges[i].b if back else s.W.edges[i].a] if s.T.calm[n] and n != first[0]]; at = q.choice(C or [at])
        s.roam(p, at, first=first); s.put(p)
        if q.random() < .22: s.with_him(p)
    def with_him(s, p):
        """a second one beside him, step by step with him"""
        import copy
        r = copy.copy(p); r.fig = s.q.choice([f for f in range(len(s.F)) if f != p.fig and abs(s.F[f]['stride'] / s.F[f]['seconds'] - s.F[p.fig]['stride'] / s.F[p.fig]['seconds']) < .2] or [p.fig]); r.left = p.left + .68 if p.left < 0 else p.left - .68; r.side = p.side - .68; r.bump = list(p.bump); r.two = True
        try: s.put(r, 6)
        except Nobody: s.rest['(went alone)'] += 1
    def shopper(s):
        q = s.q; p = s.person(what='centre'); p.v *= .88; at = q.choice(s.T.shops); r = 'on'
        while p.t < HOUR and r != 'over':
            for n in range(24):
                g = q.choice(s.T.shops if q.random() < .85 else s.T.centre)
                if g == at or not np.isfinite(s.T.to(g, p.g)[0][at]): continue
                r = s.leg(p, at, g, q.uniform(8, 50) if g in s.T.window and q.random() < .6 else 0.0, HOUR, s.wall(g) if g in s.T.window else None)          # looks into a window
                if r: break
                if n == 12: p.wait(p.t + q.uniform(4, 15), None)
            else: raise Nobody('no way on from here')
            at = g
        s.put(p)
        if q.random() < .35: s.with_him(p)
    def wall(s, i):
        """the way to look from a place before the windows: to the nearest wall"""
        x, y = s.T.xy[i]; n = nearest_points(s.W.open.boundary, Point(x, y))[0]; return math.atan2(n.y - y, n.x - x)
    def talkers(s):
        """two who stand together for the whole hour, on a square, out of the way"""
        q = s.q; A = q.choices(s.T.areas, [max(A.area, 1) for A in s.T.areas])[0]; x0, y0, x1, y1 = A.bounds; In = A.buffer(-1.6)
        for _ in range(200):
            x, y = q.uniform(x0, x1), q.uniform(y0, y1)
            if not In.contains(Point(x, y)) or s.W.tree.nearest(Point(x, y)) is not None and s.W.edges[s.W.tree.nearest(Point(x, y))].line.distance(Point(x, y)) < 1.5: continue
            w = q.uniform(0, math.pi); d = q.uniform(.95, 1.25) / 2; P = []; near = (s.x[:len(s.who), ::40] - x) ** 2 + (s.y[:len(s.who), ::40] - y) ** 2
            if len(near) and np.nanmin(np.where(np.isnan(near), 1e9, near)) < 4.0: continue
            for k in (1, -1): s.stand(x + k * d * math.cos(w), y + k * d * math.sin(w), math.atan2(-k * math.sin(w), -k * math.cos(w)) + q.uniform(-.3, .3), 'talk')
            return
        raise Nobody('no room to stand')
    def stand(s, x, y, yaw, what):
        p = s.person(what=what); p.k0 = 0; p.x = np.full(s.n, x); p.y = np.full(s.n, y); p.met = np.zeros(s.n); p.P = [(np.array([[x, y], [x, y]]), 'free', 0.0)]; p.stands = [(0.0, 0.0, HOUR + 1, yaw)]; p.at = [(0.0, 0.0), (0.0, HOUR)]
        s.keep(p, 0, p.x, p.y, p.met)
    # ---- buses and trains
    def stops(s):
        """for every bus stop with a mapped pavement beside it: where its buses' doors are, the pavement there, where one waits"""
        s.stop = {}; C = collections.defaultdict(list); [C[c['stop']].append(c) for c in s.X.calls]
        for o, L in C.items():
            D = np.mean([c['door'] for c in L], 0); u = np.mean([c['u'] for c in L], 0); u /= np.hypot(*u); nl = np.array([u[1], -u[0]]); Q = Point(D + nl * 1.4); J = []
            for j in s.W.tree.query(Q.buffer(6.0)):
                e = s.W.edges[j]
                if e.kind == 'crossing' or e.under or not s.T.good[e.a]: continue
                m = e.line.project(Q); z = e.line.interpolate(m)
                if np.dot(np.array([z.x, z.y]) - D, nl) > .3: J.append((e.line.distance(Q), int(j), m))
            if J: d, j, m = min(J); s.stop[o] = dict(D=D, u=u, nl=nl, edge=j, m=m, calls=sorted(L, key=lambda c: c['t0']))
        s.say('   %d of %d stops with buses in this hour have a pavement in the map' % (len(s.stop), len(C)))
    def spot(s, z, k):
        """the k-th place to wait at a stop: along the pavement, half a step back from its middle, off the road"""
        e = s.W.edges[z['edge']]; d = (1.1, -.9, 2.1, -1.9, 3.1, -2.9, 4.2, -4.0)[k % 8]; m = min(max(z['m'] + d, 0.0), e.L); p = e.line.interpolate(m); Q = np.array([p.x, p.y]) + z['nl'] * (.45 + .25 * (k // 8)); Q = Q + z['nl'] * max(0.0, .9 - float(np.dot(Q - z['D'], z['nl']))); return m, Q
    def rider(s):
        """walks about, comes to a stop, waits for the next bus and gets on"""
        q = s.q; o = q.choices(list(s.stop), [len(z['calls']) for z in s.stop.values()])[0]; z = s.stop[o]; c = q.choice(z['calls']); t = c['t0'] - min(q.expovariate(1 / 150.0) + 25.0, 560.0); e = s.W.edges[z['edge']]; a = e.a if q.random() < .5 else e.b
        k = q.randrange(8); m, Q = s.spot(z, k); look = math.atan2(-z['u'][1] * .8 - z['nl'][1] * .6, -z['u'][0] * .8 - z['nl'][0] * .6) + q.uniform(-.25, .25); p = s.person(what='bus')
        if t < 5.0:          # he is there already
            p.add([Q, Q + 1e-4], 'free'); p.at.append((p.m, 1e-3)); p.t = 1e-3; p.wait(c['t0'], look)
        else:
            far = s.T.to(a, p.g)[0]; d = p.v * t; near = [i for i in s.T.home if abs(far[i] - d) < 25 + .1 * d] if d < 1500 else []
            if near: at = int(q.choice(near))
            else:
                at = s.home(); n = 0
                while far[at] > d * .9: at = s.home(); n += 1; (n > 200) and s._no('lives too far from the stop')
                at = s.roam(p, at, t - far[at] / p.v * 1.05)
                if at is None or not np.isfinite(far[at]): raise Nobody('no way to the stop')
            R = s.T.route(at, a, p.g)
            if R and s.W.edges[R[-1][0]] is e: raise Nobody('comes from the other side')
            mark = p.mark()
            if R is None or not walk(s.W, s.X, p, R): raise Nobody('no way to the stop')
            if p.P: s.settle(p, mark)
            L = e.line if a == e.a else None; from shapely.ops import substring as sub
            P = np.array(sub(e.line, 0.0 if a == e.a else e.L, m).coords)
            if len(P) > 1 and math.dist(P[0], P[-1]) > .05: p.go(p.add(P, e.kind))
            if p.t > HOUR - 5: raise Nobody('the hour is over')
            p.go(p.add([P[-1], Q], 'free')); c = next((c for c in z['calls'] if p.t + 8.0 < c['t0'] < p.t + 600.0), None)
            if c is None: raise Nobody('no bus soon')
            p.wait(c['t0'], look)
        n = c.setdefault('on', 0); t = c['t0'] + 2.5 + 1.7 * c.get('off_n', 0) + 1.6 * n; D = np.array(c['door']); nl = z['nl']; A, B_ = D + nl * .45, D - nl * .55; L = math.dist(Q, A) + 1.0; M, a_, b_, y_ = p.stands[-1]; p.stands[-1] = (M, a_, t, y_); p.t = t + GO / 2; p.at[-1] = (p.m, p.t); p.go(p.add([Q, A, B_], 'free'))
        if p.t > c['t1'] - .3: raise Nobody('the bus is gone')
        p.end = 1; s.put(p); c['on'] = n + 1
    def _no(s, why): raise Nobody(why)
    def off(s):
        """gets off a bus and goes home, to the shops ..."""
        q = s.q; L = [(o, c) for o, z in s.stop.items() for c in z['calls'] if c['t0'] > 3]; o, c = q.choice(L); z = s.stop[o]; n = c.setdefault('off_n', 0); t = c['t0'] + 1.5 + 1.7 * n
        if t + 2.5 > c['t1']: raise Nobody('the bus is gone')
        D = np.array(c['door']); nl = z['nl']; e = s.W.edges[z['edge']]; p = s.person(t, 1, 'bus'); A, B_ = D - nl * .55, D + nl * .5; m = z['m']; C = e.line.interpolate(m); a = e.a if q.random() < .5 else e.b; from shapely.ops import substring as sub
        p.go(p.add([A, B_, (C.x, C.y)], 'free')); P = np.array(sub(e.line, m, 0.0 if a == e.a else e.L).coords)
        if len(P) > 1 and math.dist(P[0], P[-1]) > .05: p.go(p.add(P, e.kind))
        s.roam(p, a); s.put(p); c['off_n'] = n + 1
    def trains(s):
        J = json.load(open(os.path.join(B, 'next', 'next_times.json'), encoding='utf-8'))['platforms']; out, in_ = PEOPLE[s.label]['train']; L = [(t[0] - s.X.start, t[1] - s.X.start) for p in J if p['station'] == 'bracknell' for t in p['trains']]
        far0 = s.T.to(s.T.station, 0)[0]; ok = s.T.main & np.asarray(s.T.calm, bool); around = np.flatnonzero((far0 > 250) & (far0 < 1700) & ok)          # from where and to where: anywhere on the town's paths within 1.7 km
        def come():
            a, b = s.q.choice([t for t in L if 0 < t[0] < HOUR - 200]); p = s.person(a + s.q.uniform(40, 200), 0, 'train'); g = s.q.choice(s.T.centre + (s.T.busstation or [])) if s.q.random() < .6 else int(s.q.choice(around)); d = s.T.to(g, p.g)[0][s.T.station]
            if not 40 < d < 1800: raise Nobody('no way there')
            s.roam(p, s.T.station, first=(g, 0.0, 'from the train')); s.put(p)
        def leave():
            a, b = s.q.choice([t for t in L if 200 < t[1] < HOUR + 200]); p = s.person(what='train'); t = b - s.q.uniform(60, 300); g = s.T.station; far = s.T.to(g, p.g)[0]; d = p.v * t; near = np.flatnonzero((np.abs(far - d) < 30 + .1 * d) & ok) if d < 1900 and s.q.random() < .7 else []; first = not len(near)          # when the hour begins he is on his way there already, or he is out and about before
            if first: near = np.flatnonzero((far > 30) & (far < min(1800, .8 * d)) & ok)
            if not len(near): raise Nobody('too far from the station')
            at = int(s.q.choice(near)); at = s.roam(p, at, t - far[at] / p.v * 1.05) if first else at
            if at is None or far[at] > 1900 or s.leg(p, at, g, 0.0, HOUR) != 'on' or p.t > min(b, HOUR) - 20: raise Nobody('no way to the train')
            p.wait(min(p.t + s.q.uniform(15, 60), HOUR - 2), None); s.put(p)          # stands there a while; the game lets him go when nobody looks
        n = sum(0 < t[0] < HOUR - 200 for t in L); k = sum(200 < t[1] < HOUR + 200 for t in L); s.try_(in_ * n, come, 'come by train'); s.try_(out * k, leave, 'leave by train')
    def make(s):
        N = PEOPLE[s.label]; s.stops(); calls = sum(len(z['calls']) for z in s.stop.values()); s.try_(N['talk'], s.talkers, 'pairs who stand and talk'); s.try_(round(calls * N['alight']), s.off, 'get off a bus'); s.try_(round(calls * N['board']), s.rider, 'wait for a bus and get on'); s.trains(); s.try_(N['centre'], s.shopper, 'in the shopping streets'); s.try_(N['town'], s.someone, 'about in the town'); s.say('   %d people; tries that led to nothing: %s' % (len(s.who), dict(s.rest.most_common(12)))); return s
# ------------------------------------------------ the file
"""walkers_<time>.bin:  'BRKTWLK1', length of the head (I), head (json), then everything packed with zlib, one array after the other (names, kinds and lengths in the head).
  for everybody   fig: which figure; k0: his first key (one more at the end); x0, y0: where that is, cm; rank: who is left out first; door: 1 comes out of one at the beginning, 2 goes into one at the end, 3 both; tall: per cent of his figure's height; tint: a number by chance
  for every key   t: sixteenths of a second; dx, dy: cm from the key before; yaw: 256 to a full turn; ph: how many of his steps he has made, in 256ths (goes round at 65536); st: what he does from here on: 0 walks, 1 stands, 2 comes to a stand, 3 sets off, 4 comes to a stand with the other foot first"""
TT = 16.0; WALK, STAND, STOPS, SETS_OFF, HALTS = 0, 1, 2, 3, 4
def keys(p, fig):
    """(seconds, x, y, yaw, steps made, what he does) at as few moments as will do"""
    n = len(p.x); t = (p.k0 + np.arange(n)) * DT; x = p.x.astype(float); y = p.y.astype(float); st = np.zeros(n, np.int8); vx, vy = np.gradient(x, DT), np.gradient(y, DT); v = np.hypot(vx, vy); go = v > .25; a = np.arctan2(vy, vx); T = [t[0], t[-1]]
    if go.any(): i = np.where(go, np.arange(n), 0); i = np.maximum.accumulate(i); first = int(np.argmax(go)); i[:first] = first; a = np.unwrap(a[i]); k = np.ones(5) / 5; a = np.convolve(np.pad(a, 2, mode='edge'), k, 'valid')
    else: a = np.zeros(n)
    S = [(max(t0, t[0]), min(t1, t[-1]), yaw) for M, t0, t1, yaw in p.stands if t0 < t[-1] - .2]
    for t0, t1, yaw in S:
        z = (t >= t0) & (t <= t1); b0 = a[max(0, int((t0 - t[0]) / DT) - 1)]; j1 = min(n - 1, int((t1 - t[0]) / DT) + 3); b1 = a[j1]
        if yaw is not None or t1 - t0 > 3:
            w = b0 if yaw is None else b0 + (yaw - b0 + math.pi) % (2 * math.pi) - math.pi
            if t0 <= t[0] + .01 and yaw is not None: b0 = w          # he stood there from the beginning
            e = w + (b1 - w + math.pi) % (2 * math.pi) - math.pi if t1 < t[-1] - .3 else w; a[z] = np.interp(t[z], [t0, min(t0 + 1.4, (t0 + t1) / 2), max(t1 - 1.0, (t0 + t1) / 2 + .01), t1], [b0, w, w, e]);
            if t1 < t[-1] - .3: q = int(np.argmax(t > t1)); a[q:] += round((e - b1) / (2 * math.pi)) * 2 * math.pi; a[q:max(q, j1)] = e          # when he sets off he looks where he goes
        st[(t >= t0) & (t < t1)] = STAND; st[(t >= t0 - STOP) & (t < t0) & (st == 0)] = STOPS; st[(t >= t1) & (t < t1 + GO)] = SETS_OFF; T += [u for u in (t0 - STOP, t0, t0 + 1.4, t1 - 1.0, t1, t1 + GO) if t[0] < u < t[-1]]
    a = np.unwrap(a); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]
    # his steps: where he comes to a stand or sets off, the movements begin and end at a certain moment of a step; in between the steps get a little longer or shorter
    m = fig; ph = np.zeros(n); z = np.flatnonzero(np.diff(np.r_[-1, (st == WALK).astype(int), -1])); w0 = None
    for i, j in zip(z, np.r_[z[1:], n]):
        if i >= n or st[i] != WALK: continue
        j = min(j, n - 1); D = s[j] - s[i]; k = D / fig['stride']; f0 = m['go_to'] if i > 0 and st[i - 1] == SETS_OFF else p.at0
        if st[j] == STOPS:          # with the foot that suits better; his steps get up to 15 % longer or shorter for it (on a very short way that doesn't do)
            e, k1, how = min((abs(q - k), q, c) for a_, c in ((m['stop_from'], STOPS), (m['halt_from'], HALTS)) for q in [max((a_ - f0) % 1.0, (a_ - f0) % 1.0 + round(k - (a_ - f0) % 1.0))]); k = k1 if e < .15 * k else k; q = j
            while q < n and st[q] == STOPS: st[q] = how; q += 1
        ph[i:j + 1] = f0 + k * (s[i:j + 1] - s[i]) / max(D, 1e-6)
    # as few keys as possible: nowhere more than 3 cm or 4 degrees beside the truth, and one every 8 m at least
    keep = np.zeros(n, bool); keep[[0, n - 1]] = True; keep[np.clip(np.round((np.array(T) - t[0]) / DT).astype(int), 0, n - 1)] = True; keep[1:] |= st[1:] != st[:-1]; todo = list(zip(np.flatnonzero(keep)[:-1], np.flatnonzero(keep)[1:]))
    while todo:
        i, j = todo.pop()
        if j <= i + 1: continue
        f = (t[i + 1:j] - t[i]) / (t[j] - t[i]); e = np.maximum(np.hypot(x[i + 1:j] - x[i] - f * (x[j] - x[i]), y[i + 1:j] - y[i] - f * (y[j] - y[i])) / .03, np.abs(a[i + 1:j] - a[i] - f * (a[j] - a[i])) / math.radians(4)); q = i + 1 + int(np.argmax(e))
        if e[q - i - 1] <= 1.0:
            if s[j] - s[i] <= 8.0: continue
            q = (i + j) // 2
        keep[q] = True; todo += [(i, q), (q, j)]
    k = np.flatnonzero(keep); return t[k], x[k], y[k], a[k], ph[k], st[k]
def save(C, path):
    q = random.Random(C.label); N = len(C.who); out = collections.defaultdict(list); k0 = [0]; rank = (np.argsort(np.argsort([q.random() for _ in range(N)])) * 256 // max(N, 1)).tolist()
    for i, p in enumerate(C.who):
        p.at0 = q.random(); t, x, y, a, ph, st = keys(p, C.F[p.fig]); X, Y = np.round(x * 100).astype(int), np.round(y * 100).astype(int); ti = np.round(t * TT).astype(int); ok = np.r_[True, np.diff(ti) > 0]; X, Y, ti, a, ph, st = X[ok], Y[ok], ti[ok], a[ok], ph[ok], st[ok]
        if getattr(p, 'two', False): rank[i] = rank[i - 1]          # two who go together are left out together
        for n, v in (('t', ti), ('dx', np.r_[0, np.diff(X)]), ('dy', np.r_[0, np.diff(Y)]), ('yaw', np.round(a * 128 / math.pi).astype(int) % 256), ('ph', np.round(ph * 256).astype(int) % 65536), ('st', st)): out[n].append(v)
        k0.append(k0[-1] + len(ti)); [out[n].append(v) for n, v in (('fig', p.fig), ('x0', X[0]), ('y0', Y[0]), ('door', p.begin + 2 * p.end), ('tall', q.randint(96, 104)), ('tint', q.randrange(256)))]
    A = [('fig', 'B', out['fig']), ('k0', 'I', k0), ('x0', 'i', out['x0']), ('y0', 'i', out['y0']), ('rank', 'B', rank), ('door', 'B', out['door']), ('tall', 'B', out['tall']), ('tint', 'B', out['tint'])] + [(n, c, np.concatenate(out[n])) for n, c in (('t', 'H'), ('dx', 'h'), ('dy', 'h'), ('yaw', 'B'), ('ph', 'H'), ('st', 'B'))]
    code = dict(B='u1', I='<u4', i='<i4', H='<u2', h='<i2'); blob = b''.join(np.asarray(v).astype(code[c]).tobytes() for _, c, v in A); what = collections.Counter(p.what for p in C.who); h = json.dumps(dict(what='people on foot in Bracknell, one hour, in step with traffic_%s.bin (job 47); ways (c) OpenStreetMap contributors, ODbL 1.0' % C.label, label=C.label, clock=C.X.start, seconds=HOUR, people=N, kinds=dict(what), figures=[f['name'] for f in C.F], stride=[f['stride'] for f in C.F], step_s=[f['seconds'] for f in C.F], stop_s=STOP, go_s=GO, arrays=[[n, c, int(np.size(v))] for n, c, v in A])).encode()
    open(path, 'wb').write(b'BRKTWLK1' + struct.pack('<I', len(h)) + h + zlib.compress(blob, 9)); print('   %s: %d people, %d keys, %.2f MB' % (os.path.basename(path), N, k0[-1], os.path.getsize(path) / 1e6), flush=True)
class Kept: pass
def keep(C, f):
    with open(f, 'wb') as h: pickle.dump((C.label, C.X.start, [(p.fig, p.k0, p.x, p.y, p.stands, p.begin, p.end, p.what, getattr(p, 'two', False)) for p in C.who]), h)
def kept(f):
    C = Kept(); C.X = Kept(); C.F = figures(); C.who = []
    with open(f, 'rb') as h: C.label, C.X.start, L = pickle.load(h)
    d = f.replace('.kept', '.drop.json'); gone = set(json.load(open(d))) if os.path.exists(d) else set()          # whom check_walkers.py objects to
    for i, q in enumerate(L):
        p = Kept(); p.fig, p.k0, p.x, p.y, p.stands, p.begin, p.end, p.what, p.two = q; p.two = p.two and i - 1 not in gone
        if i not in gone: C.who.append(p)
    gone and print('   %d people left out, to whom the check objected' % len(gone)); return C
def main(labels, folder=None, again=False, where=os.environ.get('KEEP')):
    """KEEP names a folder for what was planned, so that 'again' writes the files anew in seconds when only the movements have changed"""
    T = None if again else Town()
    for l in labels:
        t = time.time(); print('%s:%s' % (l[:2], l[2:])); C = kept(os.path.join(where, l + '.kept')) if again else Crowd(T, l, folder).make(); save(C, os.path.join(HERE, 'walkers_%s.bin' % l)); print('   %.0f s' % (time.time() - t), flush=True)
        if where and not again: os.makedirs(where, exist_ok=True); keep(C, os.path.join(where, l + '.kept'))
if __name__ == '__main__': main([a for a in sys.argv[1:] if a.isdigit()] or ['0800', '1400', '1730', '2135'], os.environ.get('TRAFFIC_FILES'), 'again' in sys.argv)
