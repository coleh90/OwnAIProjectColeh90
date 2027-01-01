"""Looks for faults in the recorded people (job 47).     python3 check_walkers.py [1400 ...]        needs numpy, scipy, shapely

It reads walkers_<time>.bin as the game does and compares it with the raw data, not with what make_walkers.py thought: the lanes and roads, the recorded cars and buses, the lights, the paths of the map.
 1  on a road only to cross it, from one side to the other     2  how near to cars and buses     3  how near to each other     4  the green man     5  pace, steps, turns     6  always on a mapped path or a square     7  doors     8  how many where"""
import collections, json, math, os, struct, sys, time, zlib
import numpy as np
from scipy.spatial import cKDTree
from shapely import contains_xy, points, STRtree
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
import ways as WY
from ways import RC, TR, B, HERE, uu, cm, load
from clear import recording
STEP = .5; bad = []
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what, flush=True)
    return ok
def read(path):
    b = open(path, 'rb').read(); assert b[:8] == b'BRKTWLK1'; n = struct.unpack('<I', b[8:12])[0]; h = json.loads(b[12:12 + n]); raw = zlib.decompress(b[12 + n:]); o = 0; A = {}; code = dict(B='u1', I='<u4', i='<i4', H='<u2', h='<i2')
    for name, c, k in h['arrays']: a = np.frombuffer(raw, code[c], k, o); o += a.nbytes; A[name] = a
    return h, A
class People:
    """everybody at every STEP seconds, as the game shows them: x, y in metres (nan: not there), what he does, which way he looks"""
    def __init__(s, path, step=STEP):
        s.h, A = read(path); s.A = A; s.N = s.h['people']; s.T = np.arange(0, s.h['seconds'] + 1e-9, step); n = len(s.T); s.x = np.full((s.N, n), np.nan); s.y = s.x.copy(); s.a = s.x.copy(); s.ph = s.x.copy(); s.st = np.full((s.N, n), 255, np.uint8); s.K = []
        for i in range(s.N):
            a, b = A['k0'][i], A['k0'][i + 1]; t = A['t'][a:b] / 16.0; x = (A['x0'][i] + np.cumsum(A['dx'][a:b].astype(int))) / 100; y = (A['y0'][i] + np.cumsum(A['dy'][a:b].astype(int))) / 100; yaw = np.unwrap(A['yaw'][a:b] * math.pi / 128); ph = np.unwrap(A['ph'][a:b].astype(float), period=65536.0) / 256; s.K.append((t, x, y, yaw, ph, A['st'][a:b])); k = (s.T >= t[0]) & (s.T <= t[-1]); u = s.T[k]
            s.x[i, k] = np.interp(u, t, x); s.y[i, k] = np.interp(u, t, y); s.a[i, k] = np.interp(u, t, yaw); s.ph[i, k] = np.interp(u, t, ph); s.st[i, k] = A['st'][a:b][np.clip(np.searchsorted(t, u, side='right') - 1, 0, b - a - 1)]
class Map:
    """the town's roads and paths, straight from the data"""
    def __init__(s):
        N = s.N = RC.Net(os.path.join(TR, 'odd', 'traffic_net_r2.bin')); s.lanes = []
        for l in range(len(N.start) - 1):
            P = N.pts[N.start[l]:N.start[l + 1], :2] / 100
            if len(P) > 1 and N.len[l] > 5: s.lanes.append(LineString(P).buffer(N.width[l] / 2 - .15, cap_style='flat'))
        s.tree = STRtree(s.lanes); R = load('roads.json.gz'); s.mid = [LineString([uu(p) for p in w['points']]) for w in R if len(w['points']) > 1]; s.mid += [LineString(N.pts[N.start[l]:N.start[l + 1], :2] / 100) for l in range(len(N.start) - 1) if N.start[l + 1] - N.start[l] > 1 and N.len[l] > 50]; s.midt = STRtree(s.mid); W = load('paths.json.gz'); s.path = []; s.apart = []
        for w in W:
            if len(w['points']) > 1: (s.apart if w['tags'].get('tunnel') or w['tags'].get('bridge') or WY.apart(w['tags']) and w['tags']['highway'] != 'pedestrian' else s.path).append(LineString([uu(p) for p in w['points']]))
        s.apart += [LineString([uu(p) for p in w['points']]).buffer(7.0, cap_style='flat') for w in R if WY.apart(w['tags']) and len(w['points']) > 1]          # a road on a bridge: whoever is there walks under it
        s.pathT = STRtree(s.path); s.apartT = STRtree(s.apart); s.square = [Polygon([uu(p) for p in w['points']]).buffer(0) for w in W if w['tags']['highway'] == 'pedestrian' and len(w['points']) > 3 and cm(w['points'][0]) == cm(w['points'][-1])]; s.squares = unary_union(s.square)
    def near(s, tree, x, y, r):
        """which of the points lie within r m of a line of the tree"""
        q = tree.query(points(x, y), predicate='dwithin', distance=r); out = np.zeros(len(x), bool); out[q[0]] = True; return out
    def on_lane(s, x, y): q = s.tree.query(points(x, y), predicate='within'); out = np.zeros(len(x), bool); out[q[0]] = True; return out
def check(label, M, folder=HERE, traffic=None, full=True):
    P = People(os.path.join(folder, 'walkers_%s.bin' % label)); h = P.h; here = ~np.isnan(P.x); R = {}; print('\n%s:%s   %d people: %s' % (label[:2], label[2:], P.N, ', '.join('%s %d' % q for q in h['kinds'].items())), flush=True)
    i, k = np.nonzero(here); x, y = P.x[i, k], P.y[i, k]; moving = P.st[i, k] != 1
    # 1
    near_apart = np.zeros(len(x), bool); lane = M.on_lane(x, y); j = np.flatnonzero(lane); near_apart[j] = M.near(M.apartT, x[j], y[j], 1.4); road = np.zeros(here.shape, bool); road[i, k] = lane & ~near_apart; runs = [];
    for p in np.flatnonzero(road.any(1)):
        g = road[p].copy(); z = np.flatnonzero(g); [g.__setitem__(slice(a, b), True) for a, b in zip(z, z[1:]) if 1 < b - a <= 8]; z = np.flatnonzero(np.diff(np.r_[0, g.astype(int), 0]))          # the middle of a road is no lane: up to 4 s between two lanes belong to the same crossing
        runs += [(p, a, b - 1) for a, b in zip(z[::2], z[1::2])]
    wrong = []; stands = []; longest = 0.0; stood = 0; door = h and P.A['door']
    for p, a, b in runs:
        t, X, Y = P.K[p][0], P.x[p], P.y[p]; a0, b0 = max(0, a - 2), min(len(P.T) - 1, b + 2)
        if door[p] & 1 and a0 * STEP <= t[0] + 1.5 or door[p] & 2 and b0 * STEP >= t[-1] - 2.0: continue          # the step into a bus or out of it
        while np.isnan(X[a0]): a0 += 1
        while np.isnan(X[b0]): b0 -= 1
        d = math.hypot(X[b0] - X[a0], Y[b0] - Y[a0]); l = np.hypot(np.diff(X[a0:b0 + 1]), np.diff(Y[a0:b0 + 1])).sum(); C = LineString([(X[a0], Y[a0]), (X[b0], Y[b0])]) if d > .1 else None; over = C is not None and len(M.midt.query(C, predicate='intersects')) > 0; longest = max(longest, (b - a + 1) * STEP); stood += int((road[p, a:b + 1] & (P.st[p, a:b + 1] == 1)).sum()); (road[p, a:b + 1] & (P.st[p, a:b + 1] == 1)).any() and stands.append((int(p), a * STEP, round(float(X[a]), 1), round(float(Y[a]), 1)))
        if C is None or d < .6 * l or not over:
            far = max(M.lanes[q].boundary.distance(Point(X[v], Y[v])) for v in range(a, b + 1) for q in M.tree.query(Point(X[v], Y[v]), predicate='within')); wrong.append((round(far, 2), int(p), a * STEP, round(float(X[a]), 1), round(float(Y[a]), 1), round(l, 1)))
    wrong.sort(reverse=True); deep = [w for w in wrong if w[0] > .25]; print('1. %d times somebody crosses a road, at most %.0f s on it; %d times somebody touches a road without crossing it, %d of them more than 25 cm: %s; stands on a road: %.0f s %s' % (len(runs), longest, len(wrong), len(deep), deep[:5], stood * STEP, stands[:3])); must(len(deep) <= .002 * len(runs) + 1, 'on the road without crossing it'); must(stood == 0, 'somebody stands on a road'); R['crossings'] = len(runs)
    # 2
    car, light = recording(label, traffic); N = M.N; C = RC.Rec(car, N); Bu = RC.Buses(); least = collections.Counter(); hits = []; kn = len(P.T); under = np.zeros(here.shape, bool); under[i, k] = M.near(M.apartT, x, y, 1.4)
    for u in np.arange(0.0, C.T, 60.0):
        F, T = RC.film(C, u, min(C.T, u + 60.0) - STEP, STEP); t_of = np.round((T[F[:, 1].astype(int)]) / STEP).astype(int)
        for q in range(int(u / STEP), min(kn, int((u + 60) / STEP))):
            f = F[t_of == q]; G = np.c_[f[:, 0], f[:, 2] / 100, f[:, 3] / 100, f[:, 5], f[:, 6], f[:, 7] / 100, f[:, 8] / 100] if len(f) else np.zeros((0, 7)); b = Bu.at(C.clock + q * STEP)
            if len(b): G = np.vstack([G, np.c_[b[:, 0], b[:, 1:3] / 100, b[:, 3:5], b[:, 5:7] / 100]])
            w = np.flatnonzero(here[:, q] & ~under[:, q])
            if not len(w) or not len(G): continue
            d, nn = cKDTree(G[:, 1:3]).query(np.c_[P.x[w, q], P.y[w, q]], k=3, distance_upper_bound=9.0)
            for c in range(3):
                z = np.flatnonzero(np.isfinite(d[:, c])); g = G[nn[z, c]]; dx, dy = P.x[w[z], q] - g[:, 1], P.y[w[z], q] - g[:, 2]; a = np.abs(dx * g[:, 3] + dy * g[:, 4]) - g[:, 5]; l = np.abs(-dx * g[:, 4] + dy * g[:, 3]) - g[:, 6]; e = np.where((a < 0) & (l < 0), np.maximum(a, l), np.hypot(np.maximum(a, 0), np.maximum(l, 0)))
                for v, s_ in zip(z[e < .30], e[e < .30]):
                    p = w[v]; t = P.K[p][0]
                    if g[0, 0] is None or door[p] & 1 and q * STEP < t[0] + 5 or door[p] & 2 and q * STEP > t[-1] - 7: continue          # he gets on or off
                    hits.append((round(float(s_), 2), 'bus' if G[nn[v, c], 0] < 0 else 'car', int(p), q * STEP, round(float(P.x[p, q]), 1), round(float(P.y[p, q]), 1)))
    hits.sort(); H = {(q[1], q[2], int(q[3] // 5)) for q in hits}; who = {int(q[2]) for q in hits}; print('2. nearer than 30 cm to a car: %d times, to a bus: %d; the worst: %s' % (sum(q[0] == 'car' for q in H), sum(q[0] == 'bus' for q in H), hits[:3])); w_ = {q[2]: q for q in hits[::-1]}; w_ and print('   ' + '; '.join(str(q) for q in sorted(w_.values())[:12])); must(not [q for q in hits if q[0] < .0], 'somebody is hit'); R['hits'] = len(H)
    # 3
    near = []; cl = collections.Counter()
    for q in range(kn):
        w = np.flatnonzero(here[:, q]); X = np.c_[P.x[w, q], P.y[w, q]]
        for a, b in cKDTree(X).query_pairs(.62): near.append((math.dist(X[a], X[b]), int(w[a]), int(w[b]), q * STEP))
    near.sort(); print('3. the nearest that two come: %s m; nearer than 50 cm: %d pairs' % ('%.2f' % near[0][0] if near else 'more than .62', len({(a, b) for d, a, b, t in near if d < .5}))); must(not near or near[0][0] > .40, 'two in one place')
    # 4
    lh, LA = RC.read(light); J = json.load(open(os.path.join(TR, 'lights', 'heads.json'), encoding='utf-8')); red = total = 0; late = []
    for g, gr in enumerate(lh['groups']):
        if gr['kind'] != 'walkers': continue
        Q = np.array([(v['at'][0] / 100, v['at'][1] / 100) for v in J if v['site'] == gr['site'] and v['approach'] in gr['approaches']])
        if not len(Q): continue
        c = Q.mean(0); a, b = LA['g0'][g], LA['g0'][g + 1]; tt, cc = LA['t'][a:b] * lh['dt'], LA['c'][a:b]
        for p, u, v in runs:
            m = (u + v) // 2
            if math.hypot(P.x[p, u] - c[0], P.y[p, u] - c[1]) < 9 and math.hypot(P.x[p, v] - c[0], P.y[p, v] - c[1]) < 9 and v - u >= 3: s_ = cc[[max(0, np.searchsorted(tt, u * STEP - e, side='right') - 1) for e in (0.0, 1.0, 2.0, 3.0)]]; total += 1; red += (s_ != 3).all(); (s_ != 3).all() and late.append((gr['id'], int(p), u * STEP))          # (the kerb may be 3 s before the first lane)
    print('4. %d times over a crossing with a green man, %d of them while he is red %s' % (total, red, late[:3])); who |= {q[1] for q in late}; must(red == 0, 'over the road at red')
    # 5
    st = []; pace = []; turn = []; fast = []; strides = np.array(h['stride'])[P.A['fig']]; sec = np.array(h['step_s'])[P.A['fig']]
    for p, (t, X, Y, yaw, ph, s_) in enumerate(P.K):
        d = np.hypot(np.diff(X), np.diff(Y)); dt = np.diff(t); fast += [(float(d[q] / dt[q]), p, float(t[q]), float(X[q]), float(Y[q])) for q in np.flatnonzero(dt > .2) if d[q] / dt[q] > 2.2]; w = (s_[:-1] == 0) & (dt > .4); pace.append(np.c_[d[w] / dt[w] / (strides[p] / sec[p]), dt[w]]); dph = np.diff(ph); w2 = w & (d > .8); st.append(np.c_[d[w2] / np.maximum(dph[w2], 1e-3) / strides[p], dt[w2]]); turn.append(np.c_[np.degrees(np.abs(np.diff(yaw)) / np.maximum(dt, 1e-3))[dt > .2], dt[dt > .2]])
    f = lambda L, q: (lambda a: a[np.argsort(a[:, 0])][np.searchsorted(np.cumsum(a[np.argsort(a[:, 0])][:, 1]), q * a[:, 1].sum()).clip(0, len(a) - 1), 0])(np.vstack(L)); print('5. pace against his figure\'s own: half the time %.2f, 1 in 100 under %.2f, 1 in 100 over %.2f; length of a step against the figure\'s: %.2f to %.2f (98 in 100); turns: 1 in 100 faster than %.0f degrees a second, the fastest %.0f' % (f(pace, .5), f(pace, .01), f(pace, .99), f(st, .01), f(st, .99), f(turn, .99), np.vstack(turn)[:, 0].max())); fast.sort(reverse=True); print('   faster than 2.2 m/s for a moment: %d times, %s' % (len(fast), [tuple(round(v, 1) for v in q) for q in fast[:3]])); must(not fast or fast[0][0] < 3.0, 'somebody darts'); must(.85 < f(st, .01) and f(st, .99) < 1.15, 'his feet slide')
    # 6
    off = ~(M.near(M.pathT, x, y, 1.45) | M.near(M.apartT, x, y, 1.6)); z = np.flatnonzero(off); off[z] = ~contains_xy(M.squares, x[z], y[z]); t0 = np.array([K[0][0] for K in P.K]); t1 = np.array([K[0][-1] for K in P.K]); bus = (door[i] & 1 > 0) & (k * STEP < t0[i] + 9) | (door[i] & 2 > 0) & (k * STEP > t1[i] - 12); z = np.flatnonzero(off & ~bus); print('6. beside every path and square: %.3f %% of the time (people at bus stops: %d): %s' % (100 * len(z) / len(x), len(set(i[z].tolist())), [(int(i[q]), k[q] * STEP, round(float(x[q]), 1), round(float(y[q]), 1)) for q in z[:3]])); sq = contains_xy(M.squares, x, y); print('   %.0f %% of the time in the shopping streets' % (100 * sq.mean()))
    # 7
    n = collections.Counter(); far = []
    for p in np.flatnonzero(door):
        for w, q in ((1, 0), (2, -1)):
            if door[p] & w:
                t, X, Y = P.K[p][0][q], P.K[p][1][q], P.K[p][2][q]; b = Bu.at(C.clock + t); d = [max(abs((X * 100 - g[1]) * g[3] + (Y * 100 - g[2]) * g[4]) - g[5], abs(-(X * 100 - g[1]) * g[4] + (Y * 100 - g[2]) * g[3]) - g[6]) for g in b]; d = min(d) if len(d) else 1e9; n['in' if d < 0 else 'beside'] += 1; d >= 0 and far.append((int(p), round(float(t)), round(d)))
    who |= {q[0] for q in far}; print('7. begins or ends at a door of a bus: %d, all of them inside one: %s %s' % (sum(n.values()), not n['beside'], far[:3])); must(not n['beside'], 'a door without a bus'); o = [(int(p), round(float(K[0][0])), round(float(K[0][-1]))) for p, K in enumerate(P.K) if K[0][0] > 1 and not door[p] & 1 or K[0][-1] < h['seconds'] - 2 and not door[p] & 2]; print('   begins or ends in the open in the middle of the hour: %d' % len(o))
    # 8
    spots = dict([(s['name'], s['at']) for s in ()]); SP = {'Union Square': (-930.8, -1354.1), 'The Avenue, The Lexicon': (-1000.0, -1492.0), 'Princess Square': (-968.4, -1184.6), 'Bracknell station': (-1137.8, -953.7), 'Bus station': (-1033.0, -1006.5), 'Crown Wood shops': (88.9, 833.8), 'Ringwood (a quiet street)': (-1100.0, 1600.0 - 0.0)}; line = []
    for name, (sx, sy) in SP.items(): c = (np.hypot(P.x - sx, P.y - sy) < 150).sum(0); line.append('%s %.0f (most %d)' % (name, c.mean(), c.max()))
    n_ = here.sum(0); print('8. at one time %.0f on average (%d to %d); within 150 m, of all that the file holds: %s' % (n_.mean(), n_.min(), n_.max(), '; '.join(line))); R.update(people=P.N, at_once=float(n_.mean()), objects_to=sorted(who))
    if os.environ.get('KEEP'): json.dump(R['objects_to'], open(os.path.join(os.environ['KEEP'], label + '.drop.json'), 'w'))          # make_walkers.py again leaves them out
    return R
if __name__ == '__main__':
    M = Map(); L = [a for a in sys.argv[1:] if a.isdigit()] or [q for q in ('0800', '1400', '1730', '2135') if os.path.exists(os.path.join(HERE, 'walkers_%s.bin' % q))]; t = time.time(); [check(l, M, os.environ.get('WALKERS', HERE), os.environ.get('TRAFFIC_FILES')) for l in L]; print('\n%s   (%.0f s)' % ('all right' if not bad else '%d WRONG: %s' % (len(bad), '; '.join(bad)), time.time() - t)); sys.exit(bool(bad))
