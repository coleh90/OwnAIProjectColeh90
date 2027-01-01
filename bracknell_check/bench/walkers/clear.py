"""When is a road free?  (job 47)   The recorded cars, the timetable's buses and the little green men, for every crossing of ways.py and every second of an hour.

T = Traffic(ways, '1400')      T.free(edge, back, speed) -> for every quarter of a second of the hour: may somebody step onto the road now, walking at that speed?
T.calls: where the buses of that hour stand at their stops, and when"""
import collections, json, math, os, sys
import numpy as np
from ways import RC, TR, B
DT = .25; HOUR = 3600.0
BEFORE, AFTER = 2.5, .6          # s between a walker who leaves a lane and the next car's nose, and between a car's tail and the next walker
SIDE = .55          # m either side of a walker's line that has to be free
REC = {'0800': ('0800', 'full'), '1400': ('1400', 'full'), '1730': ('1730', 'full'), '2135': ('2135', 'full')}
def recording(label, folder=None): return os.path.join(folder or os.path.join(TR, 'full'), 'traffic_%s.bin' % label), os.path.join(folder or os.path.join(TR, 'full'), 'lights_%s.bin' % label)
class Traffic:
    def __init__(s, W, label, folder=None):
        s.W = W; s.label = label; car, light = recording(label, folder); s.R = RC.Rec(car, W.N); s.start = s.R.clock; s.n = int(HOUR / DT); s._cars(); s._buses(); s._lights(light); s.memo = {}
    def _span(s, a, b):
        i, j = max(0, int(math.floor(a / DT))), min(s.n, int(math.ceil(b / DT))); return i, j
    def _cars(s):
        """for every lane that a crossing meets: when a car is there"""
        R = s.R; want = collections.defaultdict(list)
        for i, e in enumerate(s.W.edges):
            for k, (l, c, m, h) in enumerate(e.lanes): want[l].append((i, k, c))
        s.busy = {}; n = np.diff(R.p0); car = np.repeat(np.arange(R.n), n); last = R.p0[1:] - 1; end = np.append(R.ps[1:], 0.0); end[last] = R.ks[R.k0[1:] - 1]; by = np.argsort(R.pl, kind='stable'); pl = R.pl[by]; s.passes = 0
        for l, L in want.items():
            q = by[np.searchsorted(pl, l):np.searchsorted(pl, l, side='right')]
            for i, k, c in L:
                B_ = np.zeros(s.n, bool)
                for z in q[(c - R.po[q] > -200.0) & ((c - R.po[q]) / 100 < end[q] - R.ps[q] + 2.0)] if len(q) else ():
                    v = car[z]; m = R.ps[z] + (c - R.po[z]) / 100; a = R.when(v, max(0.0, m - SIDE)); b = R.when(v, m + SIDE + 2 * R.K[R.kind[v]]['hl'] / 100)
                    if a is None: continue
                    a, b = s._span(a - BEFORE, (R.t1[v] if b is None else b) + AFTER); B_[a:b] = True; s.passes += 1
                s.busy[i, k] = B_
    def _buses(s):
        """when a bus is on a crossing; and every place where one stands at a stop: dict(stop, t0, t1, door (x, y), u: the way the bus looks, kind)"""
        BT = RC.Buses(); S = json.load(open(os.path.join(B, 'next', 'next_times.json'), encoding='utf-8'))['stops']; at = np.array([q['at'] for q in S], float) / 100; s.stops = S; s.calls = []; s.bus = {}; s.way = []          # way: every bus of the hour, (first quarter second, middle x, y, the way it looks u, v, half length, half width)
        mid = [(i, e.line.interpolate(.5, normalized=True)) for i, e in enumerate(s.W.edges) if e.kind == 'crossing']; I = np.array([i for i, _ in mid]); M = np.array([(p.x, p.y) for _, p in mid]); g = np.arange(s.n) * DT + s.start
        for b, T in zip(BT.B, BT.T):
            if T[-1, 0] < s.start - 60 or T[0, 0] > s.start + HOUR + 60: continue
            k = (g >= T[0, 0]) & (g <= T[-1, 0]); t = g[k]
            if not len(t): continue
            x, y, h = (np.interp(t, T[:, 0], T[:, q]) for q in (1, 2, 3)); x = x - 3000.0; y = 3000.0 - y; a = np.radians(90 - h); u, v = np.cos(a), -np.sin(a); cx, cy = x - u * b['len'] / 2, y - v * b['len'] / 2; s.way.append((int(np.flatnonzero(k)[0]), cx, cy, u, v, b['len'] / 2, b['wid'] / 2))
            for i, (mx, my) in zip(I, M):
                near = (np.abs(cx - mx) < 30) & (np.abs(cy - my) < 30)
                if not near.any(): continue
                P = np.array(s.W.edges[i].line.coords); hit = np.zeros(len(t), bool)
                for p in np.vstack([P[:-1] + (P[1:] - P[:-1]) * f for f in np.linspace(0, 1, 9)]): dx, dy = p[0] - cx, p[1] - cy; hit |= (np.abs(dx * u + dy * v) < b['len'] / 2 + SIDE) & (np.abs(-dx * v + dy * u) < b['wid'] / 2 + .3)
                if hit.any():
                    B_ = s.bus.setdefault(int(i), np.zeros(s.n, bool)); j = np.nonzero(k)[0][hit]
                    for z in j: B_[max(0, z - int(BEFORE / DT)):z + int(AFTER / DT) + 1] = True
            # where it stands: less than 30 cm in a second, for 5 s or more, its door within 12 m of a stop on its left side
            d = np.hypot(np.diff(x), np.diff(y)) / DT < .3; z = np.flatnonzero(np.diff(np.r_[0, d.astype(int), 0]))
            for p, q in zip(z[::2], z[1::2]):
                if (q - p) * DT < 5.0: continue
                c = (p + q) // 2; X = x[c] - u[c] * 1.0 + v[c] * b['wid'] / 2, y[c] - v[c] * 1.0 - u[c] * b['wid'] / 2; D = np.hypot(at[:, 0] - X[0], at[:, 1] - X[1]); o = int(np.argmin(D))
                if D[o] < 15.0: s.calls.append(dict(stop=o, t0=float(t[p] - s.start), t1=float(t[min(q, len(t) - 1)] - s.start), door=X, u=(float(u[c]), float(v[c])), kind=b['kind'], bus=b['id'], off=float(D[o])))
    def beside(s, k0, x, y, least):
        """is a bus nearer than that to somebody who is at x, y from the quarter second k0 on?  -> [(first, last quarter second from k0, x and y from him to the nearest point of the bus)]"""
        out = []; n = len(x)
        for j0, cx, cy, u, v, hl, hw in s.way:
            a, b = max(k0, j0), min(k0 + n, j0 + len(cx))
            if b <= a: continue
            i, j = slice(a - k0, b - k0), slice(a - j0, b - j0); dx, dy = x[i] - cx[j], y[i] - cy[j]; z = np.flatnonzero(dx * dx + dy * dy < (hl + 2.0) ** 2)
            if not len(z): continue
            U, V = u[j][z], v[j][z]; A, L = dx[z] * U + dy[z] * V, -dx[z] * V + dy[z] * U; ca, cl = np.clip(A, -hl, hl), np.clip(L, -hw, hw); d = np.hypot(A - ca, L - cl); near = z[d < least]
            if not len(near): continue
            q = int(np.argmin(d)); px, py = (ca - A)[q], (cl - L)[q]
            if d[q] < .02: px, py = 0.0, -np.sign(L[q]) or 1.0          # inside it: out to the nearer side
            out.append((int(near[0]) + a - k0, int(near[-1]) + a - k0, float(px * U[q] - py * V[q]), float(px * V[q] + py * U[q])))
        return out
    def _lights(s, f):
        h, A = RC.read(f); num = {g['id']: i for i, g in enumerate(h['groups'])}; s.go = {}
        for g in {e.men for e in s.W.edges if e.men}:
            a, b = A['g0'][num[g]], A['g0'][num[g] + 1]; t = np.r_[A['t'][a:b].astype(float) * h['dt'], 1e9]; G = np.zeros(s.n, bool)
            for u, v, c in zip(t[:-1], t[1:], A['c'][a:b]):
                if c == 3: i, j = s._span(u + .5, min(v, HOUR) - 1.0); G[i:max(i, j)] = True
            s.go[g] = G
    def free(s, i, back, v):
        """may one step onto crossing i now?  back: from its end to its beginning"""
        key = (i, back, round(v * 10))
        if key not in s.memo:
            v = round(v * 10) / 10; e = s.W.edges[i]; ok = np.ones(s.n, bool)
            for k, (l, c, m, h) in enumerate(e.lanes):
                m = e.L - m if back else m; a, b = int(max(0, m - h - .4) / v / DT), int(math.ceil((m + h + .4) / v / DT)); C = np.r_[0, np.cumsum(s.busy[i, k])]; j = np.arange(s.n); ok &= C[np.minimum(j + b + 1, s.n)] == C[np.minimum(j + a, s.n)]
            if i in s.bus: C = np.r_[0, np.cumsum(s.bus[i])]; j = np.arange(s.n); ok &= C[np.minimum(j + int(e.L / v / DT) + 1, s.n)] == C[j]
            if e.men: ok &= s.go[e.men]
            s.memo[key] = ok
        return s.memo[key]
if __name__ == '__main__':
    import time; from ways import Ways; W = Ways()
    for l in sys.argv[1:] or ['1400']:
        t = time.time(); T = Traffic(W, l); X = [i for i, e in enumerate(W.edges) if e.kind == 'crossing']; F = np.array([T.free(i, False, 1.3).mean() for i in X]); print('%s: %.0f s; %d cars over crossings; free: half of them %.0f %% of the time, 1 in 10 less than %.0f %%; %d calls of buses at %d stops, door %.1f m from the stop on average' % (l, time.time() - t, T.passes, 100 * np.median(F), 100 * np.percentile(F, 10), len(T.calls), len({c['stop'] for c in T.calls}), np.mean([c['off'] for c in T.calls])))
        M = [i for i in X if W.edges[i].men]; print('   with a green man: free %s %% of the time' % ' '.join('%.0f' % (100 * T.free(i, False, 1.3).mean()) for i in M))
