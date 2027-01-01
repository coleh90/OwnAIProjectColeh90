"""Do cars and buses obey the lights? (job 30)
  python3 check_lights.py 0800 [1400 1730]          traffic_0800.bin and lights_0800.bin of this folder, against the recording of the same time that the game has now;
                                                    at the end what ../odd/odd.py finds in both
  python3 check_lights.py --file recording.bin [--lights lights.bin] [--net traffic_net.bin]          any recording; without a file of lights: the lights as they stand in the town today, always the same

Every vehicle is followed as the game shows it (../odd/recording.py), ten times a second.  Where its nose passes a stop line (lines.json) the light is asked what it shows at that moment.
Nothing here knows the simulation: only the recording, the lights' file, the posts of heads.json and the buses' tracks."""
import collections, json, math, os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(TR, 'odd')]; import recording as RC
RED, READY, GREEN, AMBER = 1, 2, 3, 4; BACK = 200.0          # cm from a post at the line back to the line (l1_lines.BACK)
OVER = 60.0          # cars stand with their noses at the line, a few cm this side or that: only who comes 60 cm over it has passed it
class Shown:
    """what the lights show.  path None: as they stand in the town today"""
    def __init__(s, path=None, clock=None):
        s.H = json.load(open(os.path.join(HERE, 'heads.json'), encoding='utf-8')); s.lines = json.load(open(os.path.join(HERE, 'lines.json'))); s.path = path
        if path:
            s.head, A = RC.read(path); s.groups = s.head['groups']; s.of = A['head'].astype(int); g0 = A['g0'].astype(int); s.T = [A['t'][a:b].astype(float) * s.head['dt'] for a, b in zip(g0, g0[1:])]; s.C = [A['c'][a:b].astype(int) for a, b in zip(g0, g0[1:])]; s.seconds = s.head['seconds']
        else:
            h2, A = RC.read(os.path.join(HERE, 'lights_0800.bin')); s.groups = [g for g in h2['groups']]; s.of = A['head'].astype(int); st = {}
            for i, h in enumerate(s.H): st.setdefault(int(s.of[i]), collections.Counter())[h['state']] += 1
            s.T = [np.zeros(1)] * len(s.groups); s.C = [np.array([{'go': GREEN, 'stop': RED, 'off': 0}[st[i].most_common(1)[0][0]] if i in st else RED]) for i in range(len(s.groups))]; s.seconds = 86400.0
        s.num = {g['id']: i for i, g in enumerate(s.groups)}; P = [(s.num[l['id']], *a[1:], a[0]) for l in s.lines for a in l['at']]; s.P = np.array([p[:5] for p in P]); s.lane = [p[5] for p in P]
        from scipy.spatial import cKDTree
        s.tree = cKDTree(s.P[:, 1:3]); s.of_group = {g: np.flatnonzero(s.P[:, 0] == g).tolist() for g in range(len(s.groups))}
    def state(s, g, t):
        """what group g shows at the seconds t (array)"""
        return s.C[g][np.clip(np.searchsorted(s.T[g], np.asarray(t, float) + 1e-9, side='right') - 1, 0, None)]
    def since(s, g, t): k = max(0, int(np.searchsorted(s.T[g], t + 1e-9, side='right')) - 1); return t - float(s.T[g][k])
    def passed(s, x, y, c, e, t):
        """the lines that a way (nose x, y, which way it points c, e, seconds t) passes: [(second, group, k, how far beside the middle of the lane)]"""
        if len(x) < 2: return []
        out = collections.defaultdict(list)
        for q in set(q for L in s.tree.query_ball_point(np.c_[x, y][::8], 1500.0) for q in L):
            g, px, py, dc, ds = s.P[q]; al = (x - px) * dc + (y - py) * ds - OVER; la = np.abs((y - py) * dc - (x - px) * ds); k = np.flatnonzero((al[:-1] < 0) & (al[1:] >= 0) & (la[:-1] < 260) & (np.hypot(np.diff(x), np.diff(y)) < 900) & (c[:-1] * dc + e[:-1] * ds > .5))
            for j in k:
                f = -al[j] / (al[j + 1] - al[j]); mine = True
                for o in s.of_group[int(g)]:          # is it the line of his own lane?  Where the road bends the neighbour's line is reached earlier or later: that says nothing
                    if o != q:
                        G, ox, oy, oc, os_ = s.P[o]; mine &= not (abs((x[j] - ox) * oc + (y[j] - oy) * os_) < 2500 and abs((y[j] - oy) * oc - (x[j] - ox) * os_) < la[j] - 20)
                out[int(g)].append((float(t[j] + f * (t[j + 1] - t[j])), mine, float(la[j]), int(j)))
        R = []
        for g, E in out.items():
            E.sort(); own = [v for v in E if v[1]]; E = own + [v for v in E if not v[1] and not any(abs(v[0] - w[0]) < 90 for w in own)]; E.sort()          # (changing lanes right at the line: then the nearest one counts after all)
            last = None
            for v in E:
                if last and v[0] - last[0] < 4.0: continue          # one passing may have been counted at two lanes a moment apart
                R.append((v[0], g, v[3], v[2])); last = v
        return sorted(R)
    def ahead(s, x, y, c, e, far=2600.0):
        """the group whose line is the next one before somebody who stands at x, y and points along c, e (None if there is none within 26 m of his middle)"""
        best = None
        for q in s.tree.query_ball_point((x, y), far):
            g, px, py, dc, ds = s.P[q]; al = (px - x) * c + (py - y) * e; la = abs((py - y) * c - (px - x) * e)
            if -50 < al < far and la < 250 and c * dc + e * ds > .6 and (best is None or al < best[0]): best = (al, int(g))
        return best and best[1]
def buses_through(L, clock, seconds):
    """every bus at every line: [(second, group, bus, m/s)]"""
    B = RC.Buses(); out = []
    for b, T in zip(B.B, B.T):
        a, z = max(T[0, 0], clock), min(T[-1, 0], clock + seconds)
        if z - a < 1: continue
        t = np.arange(a, z, .1); x, y, h = (np.interp(t, T[:, 0], T[:, q]) for q in (1, 2, 3)); w = np.radians(90 - h); X, Y = (x - 3000) * 100, (3000 - y) * 100
        for tc, g, k, la in L.passed(X, Y, np.cos(w), -np.sin(w), t - clock): out.append((tc, g, b['id'], float(np.hypot(X[k + 1] - X[k], Y[k + 1] - Y[k])) / 10))
    return out
def follow(R, L, t1=None):
    """every car at every line, and its rests: [(second, group, car, m/s)], {car: [(from, to, metres driven)]}, and for the queues every second (car, next line, metres to it, stands)"""
    out, rest, rows = [], {}, []
    for i in range(R.n):
        a, b = R.t0[i], min(R.t1[i], t1 or R.T); n = int((b - a) / .1)
        if n < 12: continue
        t = a + .1 * np.arange(n + 1); p = R.place(i, t); hl = p['hl']; X, Y = p['x'] + p['c'] * hl, p['y'] + p['s'] * hl; go = np.r_[0, np.cumsum(np.hypot(np.diff(p['x']), np.diff(p['y'])))] / 100; Q = L.passed(X, Y, p['c'], p['s'], t)
        for tc, g, k, la in Q: out.append((tc, g, i, float(go[min(n, k + 2)] - go[max(0, k - 2)]) / (.1 * (min(n, k + 2) - max(0, k - 2)))))
        v = np.r_[go[5:] - go[:-5], np.full(5, 9.0)] / .5; s = v < .3; e = np.flatnonzero(np.diff(np.r_[False, s, False].astype(int))); rest[i] = [(float(t[u]), float(t[min(w, n)]), float(go[u])) for u, w in zip(e[::2], e[1::2]) if w - u > 10]
        for (u, w, m) in rest[i]:
            q = next((q for q in Q if q[0] > u), None)
            if q is None: continue
            d = float(go[q[2]]) - m
            if d < 400: rows += [(int(k), q[1], d, i) for k in range(int(math.ceil(u)), int(w) + 1)]
    return out, rest, rows
def longest(rows):
    """the longest queue before every line: {group: (metres, cars, second)}; cars that stand not more than 25 m one behind the other, the first at most 25 m from the line"""
    by = collections.defaultdict(list); best = {}
    for k, g, d, i in rows: by[g, k].append(d)
    for (g, k), D in by.items():
        D.sort(); m = 0.0; n = 0
        for d in D:
            if d - m > 25.0: break
            m = d; n += 1
        if n and (g not in best or m > best[g][0]): best[g] = (m, n, k)
    return best
def posts(L):
    """do lines.json and the posts agree?  How far the line is from where it should be: 2 m before the post that stands at it"""
    d = []
    for i, h in enumerate(L.H):
        if h['where'] not in ('left', 'right', 'line', 'first'): continue
        x, y, z, yaw = h['at']; a = math.radians(yaw); c, s = math.cos(a), math.sin(a); x -= c * BACK; y -= s * BACK; Q = [q for q in np.flatnonzero(L.P[:, 0] == L.of[i])]
        if Q: d.append(min((abs((L.P[q, 1] - x) * c + (L.P[q, 2] - y) * s) / 100, L.groups[L.of[i]]['id']) for q in Q if abs((L.P[q, 2] - y) * c - (L.P[q, 1] - x) * s) < 1800) if any(abs((L.P[q, 2] - y) * c - (L.P[q, 1] - x) * s) < 1800 for q in Q) else (99.0, L.groups[L.of[i]]['id']))
    return sorted(d)
def programme(L, say):
    """what the lights do by themselves: the order of the colours and how long each lasts, the rounds, the crossings, and whether two sides that cross are ever green or amber together"""
    import plans
    D = collections.defaultdict(list); wrong = []; C = plans.controllers([g for g in L.groups if g['kind'] != 'walkers']); s1 = np.arange(0, L.seconds, .1); st = {}
    for i, (g, T, Q) in enumerate(zip(L.groups, L.T, L.C)):
        if g['kind'] not in ('junction', 'crossing'): continue
        for k in range(1, len(Q) - 1):
            D[g['kind'], int(Q[k])].append(float(T[k + 1] - T[k]))
            if {RED: READY, READY: GREEN, GREEN: AMBER, AMBER: RED}[int(Q[k])] != int(Q[k + 1]): wrong.append((g['id'], float(T[k])))
        G = [t for t, c in zip(T, Q) if c == GREEN and t > 0]; D[g['kind'], 'round'] += [b - a for a, b in zip(G, G[1:])]
    f = lambda k: '%.0f to %.0f s, half %.0f' % (min(D[k]), max(D[k]), np.median(D[k])); J, X = 'junction', 'crossing'; both = 0; gap = []
    for c in C:
        if c['kind'] != 'stages': continue
        for i in {i for z in c['stages'] for i in z}:
            for j in {j for z in c['stages'] for j in z}:
                if i == j or any(i in z and j in z for z in c['stages']): continue
                for k in (i, j): st.setdefault(k, L.state(k, s1))
                both += int((np.isin(st[i], (GREEN, AMBER)) & np.isin(st[j], (GREEN, AMBER, READY))).sum()); r = L.T[i][L.C[i] == RED]; g = L.T[j][(L.C[j] == READY)]; q = np.searchsorted(g, r); ok = q < len(g); gap += (g[q[ok]] - r[ok]).tolist()
    say('  the lights: colours out of order %d times; amber %s and %s; red with amber %s; two sides that cross both open for %d tenths of a second; from red here to red with amber there at least %.1f s' % (len(wrong), f((J, AMBER)), f((X, AMBER)), f((J, READY)), both, min(gap)))
    say('     junctions: a round takes %s (1 in 10 under %.0f, 1 in 10 over %.0f); green %s; crossings: red for %s, every %s' % (f((J, 'round')), *np.percentile(D[J, 'round'], [10, 90]), f((J, GREEN)), f((X, RED)), f((X, 'round')))); return D
def points():
    """the DfT's count points, as gates across the roads (l7_points.py)"""
    return json.load(open(os.path.join(HERE, 'count_points.json')))['points']
def gates(P, x, y, C):
    """a way with a point every second: counts it at every gate it goes through, forward and back"""
    for k, g in enumerate(P):
        gx, gy = (g['e'] - 488000) * 100, (168000 - g['n']) * 100
        if x.min() > gx + 3000 or x.max() < gx - 3000 or y.min() > gy + 3000 or y.max() < gy - 3000: continue
        al = (x - gx) * g['c'] + (y - gy) * g['s']; la = (y - gy) * g['c'] - (x - gx) * g['s']
        for i in np.flatnonzero((al[:-1] < 0) != (al[1:] < 0)):
            if -g['left'] * 100 - 60 < la[i] - al[i] * (la[i + 1] - la[i]) / (al[i + 1] - al[i]) < g['right'] * 100 + 60: C[k][0 if al[i] < 0 else 1] += 1
def count(R, P):
    """how many vehicles come through each gate: [[forward, back], ...]"""
    C = [[0, 0] for _ in P]
    for i in range(R.n):
        t = np.arange(R.t0[i], R.t1[i], 1.0)
        if len(t) > 1: p = R.place(i, t); gates(P, p['x'], p['y'], C)
    return C
def compare(R, label, say):
    """how many cars an hour pass the counted places, against the recording the game has now"""
    P = points(); old = os.path.join(TR, 'now', 'traffic_%s.bin' % label); net = None
    if not os.path.exists(old): old = os.path.join(TR, 'traffic', 'traffic_%s.bin' % label); net = os.path.join(TR, 'traffic', 'traffic_net.bin')
    O = RC.Rec(old, RC.Net(net)); a = np.array(count(R, P), float) * 3600 / R.T; b = np.array(count(O, P), float) * 3600 / O.T; A, B = a.sum(1), b.sum(1); big = B >= 60; q = A[big] / B[big]
    say('  cars at the %d places where the DfT counted, both ways, an hour: %.0f, the recording of now %.0f (%.2f); on the %d roads with 60 or more: from %.2f to %.2f, half of them within %.0f %%' % (len(P), A.sum(), B.sum(), A.sum() / B.sum(), big.sum(), q.min(), q.max(), 100 * np.median(np.abs(q - 1))))
    for k in np.argsort(-B)[:14]: say('     %-6s %-22s now %4.0f + %4.0f   new %4.0f + %4.0f   %.2f' % (P[k]['road'], P[k]['name'][:22], *b[k], *a[k], A[k] / B[k]))
    return dict(new=round(float(A.sum())), old=round(float(B.sum())), points=[[p['id'], *map(round, a[k]), *map(round, b[k])] for k, p in enumerate(P)])
def odd_things(label, say=print):
    """what a person would find odd, an hour (in brackets: an hour of driving): the recording that the game has now and the new one"""
    import odd as O
    old = os.path.join(TR, 'now', 'traffic_%s.bin' % label); net = None; T = O.Town(); B = RC.Buses(); f = 'traffic_%s.bin' % label
    if not os.path.exists(old): old = os.path.join(TR, 'traffic', f); net = os.path.join(TR, 'traffic', 'traffic_net.bin')
    a = O.scan(old, RC.Net(net), T, 0, None, B, None)[:2]; b = O.scan(os.path.join(HERE, f), RC.Net(), T, 0, None, B, Shown(os.path.join(HERE, 'lights_%s.bin' % label)))[:2]; a[1]['file'], b[1]['file'] = 'now ' + label, 'new ' + label; say('\n' + O.table([a, b]))
def report(path, lights=None, net=None, say=print, label=None):
    N = RC.Net(net); R = RC.Rec(path, N); L = Shown(lights); say('\n%s with %s: %d cars, %.0f min' % (os.path.basename(path), os.path.basename(lights) if lights else 'the lights as they stand in the town today', R.n, R.T / 60)); Q, rest, rows = follow(R, L); res = dict(file=os.path.basename(path), cars=R.n, minutes=R.T / 60)
    def through(E, what):
        n = collections.Counter(); bad = []
        for tc, g, i, v in E:
            c = int(L.state(g, [tc])[0]); n[c] += 1
            if c in (RED, READY): bad.append((tc, g, i, v, L.since(g, tc), c))
        late = [b for b in bad if b[5] == READY or b[4] > .5]; res[what] = dict(passed=len(E), green=n[GREEN], amber=n[AMBER], red=len(bad), red_after_half=len(late)); say('  %s passed a line %d times: %d at green, %d at amber, %d at red (%d of them more than half a second after it had come)' % (what, len(E), n[GREEN], n[AMBER], len(bad), len(late)))
        for b in sorted(late, key=lambda b: -b[4])[:6]: say('     %s at %s, second %.1f, %.1f m/s, %s for %.1f s' % (b[2], L.groups[b[1]]['id'], b[0], b[3], 'red' if b[5] == RED else 'red with amber', b[4]))
        return bad
    if lights: programme(L, say)
    bad = through(Q, 'cars'); bus = through(buses_through(L, R.clock, R.T), 'buses'); w = np.array([sum(b - a for a, b, m in r) for r in rest.values()]); h = sum(R.t1 - R.t0) / 3600
    n40 = sum(b - a > 90 for r in rest.values() for a, b, m in r); res['wait'] = dict(mean=float(w.mean()), per_hour=float(w.sum() / h), over_90=n40); say('  waiting: %.0f s a car on average, %.0f s of every hour of driving; %.1f stops a car; %d stops of more than 90 s, longest %.0f s' % (w.mean(), w.sum() / h, np.mean([len(r) for r in rest.values()]), n40, max(b - a for r in rest.values() for a, b, m in r)))
    # waiting at green: the first at a line (nose at most 5 m before it) who doesn't go although it is green for more than 4 s
    g_ = []
    for i, r in rest.items():
        for a, b, m in r:
            if b - a < 3: continue
            p = R.place(i, np.array([a + .5])); c, e = p['c'][0], p['s'][0]; g = L.ahead(p['x'][0] + c * p['hl'], p['y'][0] + e * p['hl'], c, e, 500.0)
            if g is None: continue
            t = np.arange(a, b, .1); k = np.flatnonzero(np.diff(np.r_[False, L.state(g, t) == GREEN, False].astype(int))); g_ += [((w - u) * .1, L.groups[g]['id'], a + u * .1, i) for u, w in zip(k[::2], k[1::2]) if w - u > 40]
    n = collections.Counter(q[1] for q in g_); res['at_green'] = dict(times=len(g_), seconds=float(sum(q[0] for q in g_)), over_20=sum(q[0] > 20 for q in g_)); say('  the first at a line stood for more than 4 s although it was green: %d times an hour (%.0f s in all, %d of them over 20 s); most at %s' % (len(g_) * 3600 / R.T, sum(q[0] for q in g_), sum(q[0] > 20 for q in g_), ', '.join('%s %d' % q for q in n.most_common(4))))
    Z = sorted(longest(rows).items(), key=lambda q: -q[1][0]); res['queue'] = [[L.groups[g]['id'], round(m), n, k] for g, (m, n, k) in Z[:8]]; say('  longest queues: ' + ', '.join('%s %.0f m (%d cars, second %d)' % (L.groups[g]['id'], m, n, k) for g, (m, n, k) in Z[:6]))
    if lights and 'given_up' in L.head: res['given_up'] = L.head['given_up']; say('  given up in the simulation, because they stood for three minutes and could not go on: %d cars' % L.head['given_up'])
    if label: res['counted'] = compare(R, label, say)
    return res, R, L
if __name__ == '__main__':
    A = sys.argv[1:]; opt = {}
    while A and A[0].startswith('--'): k = A.pop(0)[2:]; opt[k] = A.pop(0)
    if 'file' in opt: report(opt['file'], opt.get('lights'), opt.get('net'))
    else:
        for label in A: report(os.path.join(HERE, 'traffic_%s.bin' % label), os.path.join(HERE, 'lights_%s.bin' % label), label=label)
        for label in A: odd_things(label)
