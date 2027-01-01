"""What a person would find odd in a recording of the traffic (job 29).   python3 odd.py recording.bin [recording ...] [--net traffic_net.bin] [--lights lights_0800.bin] [--from s] [--to s] [--out file.json] [--worst 20]

Every vehicle is followed exactly as the game shows it (recording.py, checked against traffic_r1 to 0.000 cm), ten times a second, and all of them together twice a second.  Kinds:
 one_place   two vehicles in one place (outlines 15 cm slimmer all round)          in_bus     the same with a bus of the timetable
 close       less than 1 m behind the one in front at more than 5 m/s              crossing   two ways cross and the second car is on the spot less than 1 s after the first
 brake, pull the speed changes by more than 2 m/s within half a second (4 m/s2)    sideways   more than 2.5 m/s to the side, or a jump of half a metre
 spin        turns faster than 60 degrees a second (a circle of 8 m at 8 m/s)      crab       the nose points more than 20 degrees away from where it goes
 idle        stands more than 40 s, nobody within 12 m in front, no red light      waits      stands more than 6 s at a junction without lights and nobody comes for another 6 s
 wrong_way   goes round a roundabout against the clock                             pop        appears or vanishes on an open road (not at the edge, not in an estate street)
 bump        goes up or down by more than 5 m/s2 (a step of 5 cm in a tenth of a second)
An event is one stretch of time; its size is the worst value in it."""
import collections, gzip, json, math, os, re, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import recording as RC
LI = os.path.join(HERE, '..', 'lights'); H = .1; KINDS = ('one_place', 'in_bus', 'close', 'crossing', 'brake', 'pull', 'sideways', 'spin', 'crab', 'idle', 'waits', 'wrong_way', 'pop', 'bump')
en = lambda x, y: (int(round(488000 + x / 100)), int(round(168000 - y / 100)))
class Town:
    """what the net file knows about the lanes: names, kind of road, roundabouts, junctions"""
    def __init__(s):
        s.names = [l[0] for l in json.load(gzip.open(os.path.join(LI, 'lanes.json.gz')))['lanes']]; t = gzip.open(os.path.join(LI, 'town.net.xml.gz'), 'rt').read(); s.type = dict(re.findall(r'<edge id="([^":][^"]*)"[^>]*? type="([^"]*)"', t)); s.at = {j: (float(x), float(y)) for j, x, y in re.findall(r'<junction id="([^"]+)" type="[^"]*" x="([-\d.]+)" y="([-\d.]+)"', t)}
        s.rings = []          # middle and size of every roundabout, Unreal cm
        ends = dict((a, (b, c)) for a, b, c in re.findall(r'<edge id="([^":][^"]*)" from="([^"]+)" to="([^"]+)"', t))
        for nodes, edges in re.findall(r'<roundabout nodes="([^"]*)" edges="([^"]*)"', t):
            P = np.array([s.at[n] for n in nodes.split() if n in s.at]);
            if len(P) < 3: continue
            c = P.mean(0)
            for _ in range(20): d = P - c; r = np.hypot(*d.T); c = c + (d * (1 - r.mean() / np.maximum(r, .1))[:, None]).mean(0)
            s.rings.append(((c[0] - 3000) * 100, (3000 - c[1]) * 100, float(np.hypot(*(P - c).T).mean()) * 100, set(edges.split())))
        s.edge = [n.rsplit('_', 1)[0] for n in s.names]; s.inner = np.array([n.startswith(':') for n in s.names]); s.big = np.array([any(k in s.type.get(e, '') for k in ('trunk', 'primary', 'secondary', 'tertiary', 'motorway')) for e in s.edge]); s.ring = np.array([any(e in r[3] for r in s.rings) for e in s.edge]); s.n = len(s.names)
    def name(s, l): return s.names[l] if l < s.n else 'smooth way %d' % l
def runs(bad):
    """beginnings and ends of the stretches where bad is true"""
    b = np.flatnonzero(np.diff(np.r_[False, bad, False].astype(np.int8))); return zip(b[::2], b[1::2])
def alone(R, i, T, out, W, t0, t1):
    """everything that one vehicle does by itself"""
    a, b = max(R.t0[i], t0), min(R.t1[i], t1); n = int((b - a) / H)
    if n < 12: return None
    t = a + H * np.arange(n + 1); p = R.place(i, t); x, y, z, c, s, m = p['x'], p['y'], p['z'], p['c'], p['s'], p['m']; lane = R.pl[p['piece']]
    def add(kind, k, size, **more): out[kind].append(dict(t=round(float(t[k]), 1), at=en(x[k], y[k]), size=round(float(size), 2), who=[int(i)], lane=T.name(int(lane[k])), v=round(float((m[min(k + 5, n)] - m[max(k - 5, 0)]) / (H * (min(k + 5, n) - max(k - 5, 0)))), 1), **more))
    dx, dy = np.diff(x), np.diff(y); go = np.hypot(dx, dy); way = np.r_[0.0, np.cumsum(go)] / 100; acc = (way[10:] - 2 * way[5:-5] + way[:-10]) / .25          # metres that it really gets on, not those in the file
    for kind, q in (('brake', -acc), ('pull', acc)):
        for u, w in runs(q > 4.0): k = u + int(np.argmax(q[u:w])); add(kind, k + 5, q[k])
    side = np.abs(dy * (c[1:] + c[:-1]) - dx * (s[1:] + s[:-1])) / 2; sp = go / H / 100
    for u, w in runs(side / H / 100 > 2.5): k = u + int(np.argmax(side[u:w])); add('sideways', k, side[k] / H / 100)
    turn = np.degrees(np.abs((np.diff(np.unwrap(np.arctan2(s, c))))))
    for u, w in runs(turn / H > 60.0): k = u + int(np.argmax(turn[u:w])); add('spin', k, turn[k] / H, all=round(float(turn[u:w].sum())), moved=round(float(go[u:w].sum()) / 100, 1))
    dx2, dy2 = x[2:] - x[:-2], y[2:] - y[:-2]; g2 = np.hypot(dx2, dy2); cosa = (dx2 * c[1:-1] + dy2 * s[1:-1]) / np.maximum(g2, 1e-6); ang = np.degrees(np.arccos(np.clip(cosa, -1, 1)))
    for u, w in runs((ang > 20.0) & (g2 > 20.0)):
        if w - u >= 2: k = u + int(np.argmax(ang[u:w])); add('crab', k + 1, ang[k])
    dz = np.diff(z); az = (z[4:] - 2 * z[2:-2] + z[:-4]) / 100 / (4 * H * H)
    for u, w in runs(np.abs(az) > 5.0): k = u + int(np.argmax(np.abs(az[u:w]))); add('bump', k + 2, abs(az[k]), step=round(float(np.abs(dz[max(0, k - 1):k + 4]).max()), 1))
    if len(T.rings):
        for cx, cy, r, E in T.rings:
            if abs(x - cx).min() > r or abs(y - cy).min() > r: continue
            q = np.hypot(x - cx, y - cy); near = q < max(r * 1.15, r + 200)
            if not near.any(): continue
            a_ = np.unwrap(np.arctan2(y - cy, x - cx)); da = np.r_[np.diff(a_), 0]          # y points south in Unreal: clockwise on the ground = growing angle
            back = np.where((da < 0) & near & (q > 150), -da * q, 0.0)
            for u, w in runs(back > 1.0):
                if back[u:w].sum() > 400: add('wrong_way', u, back[u:w].sum() / 100)
    v5 = m[5:] - m[:-5]
    for u, w in runs(v5 < .1):          # stands
        if (w - u) * H > 6.0: k = u + (w - u) // 2; W.append((int(i), float(t[u]), float(t[min(w + 5, n)]), float(x[k]), float(y[k]), float(c[k]), float(s[k]), int(lane[k]), float(m[k])))
    f = int(R.fl[i])
    if f & 1 and R.t0[i] > t0 + 1 and T.big[lane[0]] if lane[0] < T.n else False: add('pop', 0, 1.0, what='appears')
    if f & 2 and R.t1[i] < t1 - 1 and T.big[lane[-1]] if lane[-1] < T.n else False: add('pop', n, 1.0, what='vanishes')
    # for the crossing ways: where its middle, nose and tail were, every 0.2 s, in squares of 1 m
    return t[::2], x[::2], y[::2], c[::2], s[::2], sp[np.minimum(np.arange(0, n + 1, 2), n - 1)], p['hl'], z[::2]
def crossings(TR, T, out, least=1.0):
    """two vehicles over the same square metre within a second, from different directions (post-encroachment time)"""
    X = []
    for i, q in TR.items():
        t, x, y, c, s, v, hl, z = q; o = np.ones(len(t), np.int64)
        for f in (.8, 0.0, -.8): X.append(np.c_[o * i, t, np.floor((x + c * hl * f) / 100), np.floor((y + s * hl * f) / 100), np.arctan2(s, c), v, z])
    A = np.vstack(X); key = A[:, 2].astype(np.int64) * 200003 + A[:, 3].astype(np.int64); o = np.lexsort((A[:, 1], key)); A, key = A[o], key[o]; hit = {}
    for d in range(1, 6):
        k = np.flatnonzero((key[d:] == key[:-d]) & (A[d:, 0] != A[:-d, 0]) & (A[d:, 1] - A[:-d, 1] < least)); da = np.abs((A[k + d, 4] - A[k, 4] + np.pi) % (2 * np.pi) - np.pi); k = k[(da > .45) & (np.abs(A[k + d, 6] - A[k, 6]) < 250) & (np.minimum(A[k, 5], A[k + d, 5]) > 1.0)]
        for j in k:
            e = (int(min(A[j, 0], A[j + d, 0])), int(max(A[j, 0], A[j + d, 0])), int(A[j, 1] // 20)); g = float(A[j + d, 1] - A[j, 1])
            if e not in hit or g < hit[e][0]: hit[e] = (g, float(A[j, 1]), A[j, 2] * 100 + 50, A[j, 3] * 100 + 50, [int(A[j, 0]), int(A[j + d, 0])], max(float(A[j, 5]), float(A[j + d, 5])))
    for g, t, x, y, who, v in hit.values(): out['crossing'].append(dict(t=round(t, 1), at=en(x, y), size=round(g, 2), who=who, v=round(v, 1)))
def together(R, T, out, W, t0, t1, B, lights=None):
    """what two vehicles do to each other, twice a second"""
    P = {}; gaps = {}; wait = collections.defaultdict(list)
    for w in W:
        for k in range(int(math.ceil((w[1] - t0) / 1.0)), int((w[2] - t0) / 1.0) + 1): wait[k].append(w)
    free = collections.defaultdict(list)
    for u in np.arange(t0, t1, 120.0):
        F, TT = RC.film(R, u, min(t1, u + 120.0) - .5, .5); o = np.argsort(F[:, 1], kind='stable'); F = F[o]; cut = np.searchsorted(F[:, 1], np.arange(len(TT) + 1)); G, _ = RC.film(R, u + .5, min(t1, u + 120.0), .5); sp = {}
        for q in range(len(TT)):
            f = F[cut[q]:cut[q + 1]]; t = float(TT[q]); bus = B.at(R.clock + t) if B else np.zeros((0, 7)); C = f[:, [0, 2, 3, 5, 6, 7, 8]]; X = np.vstack([C, bus]) if len(bus) else C
            if len(X) < 2: continue
            for i, j in RC.hits(X):
                a, b = int(X[i, 0]), int(X[j, 0])
                if a >= 0 and b >= 0 and abs(f[i, 4] - f[j, 4]) > 250 or a < 0 and b < 0: continue
                P.setdefault((min(a, b), max(a, b)), []).append((t, X[i, 1], X[i, 2], a))
            # behind somebody at speed
            ids = C[:, 0].astype(int); k = q + 1; g = F[cut[k]:cut[k + 1]] if k < len(TT) else None
            if g is not None and len(g):
                pos = dict(zip(g[:, 0].astype(int).tolist(), g[:, 9].tolist())); v = np.array([(pos.get(i, m) - m) * 2 for i, m in zip(ids.tolist(), f[:, 9].tolist())]); fast = np.flatnonzero(v > 5.0)
                if len(fast):
                    from scipy.spatial import cKDTree
                    tree = cKDTree(X[:, 1:3]); nose = C[fast, 1:3] + C[fast, 3:5] * (C[fast, 5] + 100)[:, None]
                    for a, L in zip(fast, tree.query_ball_point(nose, 420.0 if not len(bus) else 750.0)):
                        for b in L:
                            if b == a: continue
                            dx, dy = X[b, 1] - X[a, 1], X[b, 2] - X[a, 2]; c, s = X[a, 3], X[a, 4]; along = dx * c + dy * s; side = abs(dy * c - dx * s); same = X[b, 3] * c + X[b, 4] * s
                            if same < .7: continue
                            gap = along - X[a, 5] - X[b, 5]
                            if -20 < gap < 100 and side < X[a, 6] + X[b, 6] - 60: gaps.setdefault((int(X[a, 0]), int(X[b, 0])), []).append((t, X[a, 1], X[a, 2], gap / 100, float(v[a])))
            if abs(t - round(t)) < 1e-6:
                for w in wait.get(int(round(t - t0)), ()):          # the road in front of somebody who stands
                    dx, dy = X[:, 1] - w[3], X[:, 2] - w[4]; al = dx * w[5] + dy * w[6]; si = np.abs(dy * w[5] - dx * w[6]); near = (al > 50) & (al < 1650) & (si < 220) & (X[:, 0] != w[0]); move = np.hypot(dx, dy) < 4000
                    v_ = np.zeros(len(X)); free[w].append((t, bool(near.any()), bool(move.sum() > 1)))
    for (a, b), L in P.items():
        L.sort(); u = 0
        for k in range(1, len(L) + 1):
            if k == len(L) or L[k][0] - L[k - 1][0] > 1.01: n = k - u; q = L[u + n // 2]; out['in_bus' if a < 0 else 'one_place'].append(dict(t=L[u][0], at=en(q[1], q[2]), size=n * .5, who=[a, b])); u = k
    for (a, b), L in gaps.items():
        L.sort(); u = 0
        for k in range(1, len(L) + 1):
            if k == len(L) or L[k][0] - L[k - 1][0] > 1.01: q = min(L[u:k], key=lambda z: z[3]); out['close'].append(dict(t=q[0], at=en(q[1], q[2]), size=round(q[3], 2), who=[a, b], v=round(q[4], 1), s=(k - u) * .5)); u = k
    return free
def standing(R, T, out, W, free, TR, lights):
    """who stands although the road in front is free: at a light only the seconds at green count, at a junction only those when nobody comes"""
    from scipy.spatial import cKDTree
    M = []          # everybody who drives, every second: to see whether somebody crosses in front of him who waits
    for i, q in TR.items(): t, x, y, c, s, v, hl, z = q; k = np.flatnonzero((v[::5] > 1.5)); M.append(np.c_[np.full(len(k), i), t[::5][k], x[::5][k], y[::5][k], c[::5][k], s[::5][k]])
    M = np.vstack(M) if M else np.zeros((0, 6)); M = M[np.argsort(M[:, 1])]; tree = cKDTree(np.c_[M[:, 2], M[:, 3], M[:, 1] * 300.0]) if len(M) else None
    for w in W:
        i, a, b, x, y, c, s, lane, m = w; L = [q for q in free.get(w, ()) if not q[1]]; g = lights.ahead(x, y, c, s) if lights and L else None
        if g is not None: L = [q for q, v in zip(L, lights.state(g, [q[0] for q in L])) if v == 3]
        if not L: continue
        if len(L) >= 40: out['idle'].append(dict(t=round(L[0][0], 1), at=en(x, y), size=float(len(L)), who=[i], lane=T.name(lane))); continue
        if len(L) < 6 or tree is None: continue
        # seconds without anybody crossing in the 25 m before him in the next 6 s
        px, py = x + c * 1200, y + s * 1200; empty = 0; best = 0; since = a; may = {round(q[0]) for q in L}
        for t in np.arange(math.ceil(a) + 1, b - 1, 1.0):
            if round(t) not in may: empty = 0; continue
            k = tree.query_ball_point((px, py, (t + 3.0) * 300.0), 1800.0); k = [j for j in k if M[j, 0] != i and abs(M[j, 1] - t - 3.0) <= 3.0 and M[j, 4] * c + M[j, 5] * s < .8]; empty = 0 if k else empty + 1
            if empty > best: best = empty; since = t - empty + 1
        if best >= 6: out['waits'].append(dict(t=round(float(since), 1), at=en(x, y), size=float(best), who=[i], lane=T.name(lane)))
def scan(path, net, T, t0=0.0, t1=None, B=None, lights=None, say=print):
    R = RC.Rec(path, net); t1 = min(t1 or R.T, R.T); out = {k: [] for k in KINDS}; W = []; TR = {}; c0 = time.time()
    for i in np.flatnonzero((R.t0 < t1) & (R.t1 > t0)):
        q = alone(R, int(i), T, out, W, t0, t1)
        if q: TR[int(i)] = q
    crossings(TR, T, out); free = together(R, T, out, W, t0, t1, B, lights); standing(R, T, out, W, free, TR, lights); hours = (t1 - t0) / 3600.0; vh = sum(len(q[0]) for q in TR.values()) * .2 / 3600; km = sum(float(R.driven(i, np.array([min(R.t1[i], t1)]))[0] - R.driven(i, np.array([max(R.t0[i], t0)]))[0]) for i in TR) / 1000
    info = dict(file=os.path.basename(path), seconds=round(t1 - t0), vehicles=len(TR), vehicle_hours=round(vh, 1), km=round(km), took=round(time.time() - c0)); return out, info, R
def table(res):
    """how often in an hour, several recordings side by side"""
    L = ['| | ' + ' | '.join(i['file'] for _, i in res) + ' |', '|---|' + '---|' * len(res), '| vehicles, vehicle hours, km | ' + ' | '.join('%d, %.0f, %d in %d min' % (i['vehicles'], i['vehicle_hours'], i['km'], i['seconds'] / 60) for _, i in res) + ' |']
    for k in KINDS: L.append('| %s | ' % k + ' | '.join('%.0f (%.1f)' % (len(o[k]) * 3600 / i['seconds'], len(o[k]) / max(i['vehicle_hours'], .1)) for o, i in res) + ' |')
    L.append('| seconds in one place, a pair | ' + ' | '.join('%.0f' % (sum(e['size'] for e in o['one_place']) * 3600 / i['seconds']) for o, i in res) + ' |'); return '\n'.join(L)
order = {'close': 1, 'crossing': 1}          # here the smallest is the worst
def main():
    A = sys.argv[1:]; opt = {}; files = []
    while A:
        a = A.pop(0)
        if a.startswith('--'): opt[a[2:]] = A.pop(0)
        else: files.append(a)
    net = RC.Net(opt.get('net')); T = Town(); B = RC.Buses(); res = []
    for f in files:
        L = None
        if opt.get('lights'): sys.path.insert(0, LI); import check_lights as CL; L = CL.Shown(opt['lights'])
        o, i, R = scan(f, net, T, float(opt.get('from', 0)), float(opt['to']) if 'to' in opt else None, B, L); res.append((o, i)); print(json.dumps(i))
    print(table(res)); n = int(opt.get('worst', 0))
    for (o, i) in res:
        for k in KINDS:
            if n: print('\n%s, %s: %d' % (i['file'], k, len(o[k])))
            for e in sorted(o[k], key=lambda e: e['size'] * (1 if k in order else -1))[:n]: print('  ', json.dumps(e))
    if opt.get('out'): json.dump([(o, i) for o, i in res], open(opt['out'], 'w'))
if __name__ == '__main__': main()
