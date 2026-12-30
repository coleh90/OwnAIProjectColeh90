"""Every car driven once more along its way, by a driver who slows down for bends (job 29).

SUMO's drivers took the bends of our streets too fast (up to 9 m/s2 to the side) and changed their speed from one half second to the next.  drive() follows each recorded car and is never ahead of it:
  - bends at LATERAL m/s2 to the side, and slowed down for in time; the later he is the faster he takes them (LAG seconds late: up to RUSH), or the roundabouts would pass fewer cars than recorded and all would come to a stop;
  - speeding up by at most PULL, braking by at most BRAKE m/s2 (up to HARD only if there is no other way);
  - what a car loses in a bend it makes up for by standing a shorter time further on, or by driving as fast as others do there;
  - who came first over a spot comes first again: wherever two ways meet, cross or follow each other within WITHIN seconds, the second waits for the first, however late that one is.  So nobody drives into anybody,
    although all are a few seconds later than recorded;
  - it keeps clear of the car in front of it, wherever that one is now.
All in true metres: Metres knows which lanes of the net file count more metres than they have."""
import bisect, collections, math
import numpy as np
LATERAL, RUSH, LAG, PULL, BRAKE, HARD = 3.5, 9.0, 3.0, 2.4, 2.8, 4.5; DT = .5; LEAST = 2.6; AHEAD = 16; WITHIN, GAP, CELL, TURN = 60.0, 1.0, 1.6, 16          # LEAST: m/s in the tightest bend; AHEAD: so many half seconds he looks ahead at what the recorded car does; GAP: s between two at one spot (less if it was less)
class Metres:
    """the metres that the file counts on a way and the true ones (a smooth way counts more than it has)"""
    def __init__(s, P, ratio): s.D = np.array([p[2] for p in P], float); s.r = ratio[[p[0] for p in P]]; s.T = s.D[0] + np.r_[0.0, np.cumsum(np.diff(s.D) * s.r[:-1])]
    def true(s, d): k = np.clip(np.searchsorted(s.D, d, side='right') - 1, 0, None); return s.T[k] + (d - s.D[k]) * s.r[k]
    def file(s, t): k = np.clip(np.searchsorted(s.T, t, side='right') - 1, 0, None); return s.D[k] + (t - s.T[k]) / s.r[k]
def bends(R, i, M, end):
    """the greatest speed at every metre of vehicle i's way, so that he is slow enough in the next bend; and the points of the way"""
    K = R.K[R.kind[i]]; T = np.arange(0.0, max(end, 1.0) + 3.0, 1.0); m = M.file(T) - (K['nose'] - K['f']) / 100.0; F = R.path(i, m)[0]; B = R.path(i, m - K['wb'] / 100.0)[0]; d = F - B; a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); k = np.zeros(len(a)); k[2:-2] = np.abs(a[4:] - a[:-4]) / 4          # over four metres: a kink in a lane is not a bend
    out = []
    for side in (LATERAL, RUSH):
        v = np.clip(np.sqrt(side / np.maximum(k, 1e-4)), LEAST, 60.0).tolist(); w = v[-1]
        for j in range(len(v) - 2, -1, -1):
            w = math.sqrt(w * w + 2 * BRAKE)
            if v[j] < w: w = v[j]
            else: v[j] = w
        out.append(v)
    return out, R.path(i, M.file(T))[0]
def meetings(A, P):
    """who came over which spot after whom: for every car [(metres of its nose there, second, the other's number, metres of the other when its tail has left the spot, second of that, least gap)]"""
    X = []
    for i, (c, p) in enumerate(zip(A, P)):
        m = np.arange(len(p), dtype=float); T0 = np.array(c['T0']); t = (c['a'] + np.arange(len(T0))) * DT; e = 1e-6 * np.arange(len(T0)); ok = (m >= c['T0'][0]) & (m <= c['T0'][-1] - .01); come = np.interp(m, T0 + e, t); go = np.interp(m + c['len'], T0 + e, t); X.append(np.c_[np.floor(p[:, 0] / 100 / CELL), np.floor(p[:, 1] / 100 / CELL), np.round(p[:, 2] / 400), come, go, m, np.full(len(m), i)][ok])
    X = np.vstack(X); key = (X[:, 0].astype(np.int64) + 8000) * 40000003 + (X[:, 1].astype(np.int64) + 8000) * 101 + X[:, 2].astype(np.int64); o = np.lexsort((X[:, 3], key)); X, key = X[o], key[o]; out = [[] for _ in A]
    for d in (1, 2):
        k = np.flatnonzero((key[d:] == key[:-d]) & (X[d:, 6] != X[:-d, 6]) & (X[d:, 3] - X[:-d, 4] < WITHIN) & (X[d:, 3] - X[:-d, 4] > -.3))          # (who passes beside one that stands there doesn't meet him)
        for a, b in zip(X[k].tolist(), X[k + d].tolist()): out[int(b[6])].append((b[5], b[3], int(a[6]), a[5], a[4], min(GAP, max(0.0, b[3] - a[4]))))
    pair = collections.defaultdict(list); wrong = set()          # two close together, now this one in front and now that one: the one who is it more often is first
    for i, L in enumerate(out):
        for z, e in enumerate(L): pair[min(i, e[2]), max(i, e[2])].append((e[1], i, z))
    for L in pair.values():
        L.sort(); a = 0
        for b in range(1, len(L) + 1):
            if b == len(L) or L[b][0] - L[b - 1][0] > 15.0:
                Q = L[a:b]; n = collections.Counter(q[1] for q in Q); a = b
                if len(n) > 1: second = max(n, key=lambda i: (n[i], i == Q[-1][1])); wrong |= {q[1:] for q in Q if q[1] != second}
    out = [[e for z, e in enumerate(L) if (i, z) not in wrong] for i, L in enumerate(out)]
    for i, L in enumerate(out):          # one meeting with the same car every few metres is enough
        L.sort(); last = {}; keep = []
        for e in L:
            if e[2] not in last or e[0] - last[e[2]] >= 6.0: keep.append(e); last[e[2]] = e[0]
        out[i] = [(m, t, a, min(x + A[a]['len'], A[a]['T0'][-1] - .4), t2, g) for m, t, a, x, t2, g in keep]
    return out
def drive(V, R, ratio, end, say=print):
    """V: dicts with t, s (metres in the file) and way (as they stand in the file now); R: the same vehicles as RC's Rec; end: seconds the recording lasts.  Gives each q['t2'], q['T'] (true metres every half second) and q['M']"""
    n = len(V); A = []; P = []; quick = {}
    for i, q in enumerate(V):
        M = q['M'] = Metres(q['way'], ratio); a = int(math.ceil(q['t'][0] / DT - 1e-6)); b = int(math.floor(q['t'][-1] / DT + 1e-6)); g = np.arange(a, b + 1) * DT; T0 = M.true(np.interp(g, q['t'], q['s'])); W = q['way']; ps = [p[2] for p in W]; pl = [p[0] for p in W]; po = [p[1] for p in W]
        v = np.diff(T0) / DT; k = np.clip(np.searchsorted(ps, M.file(T0[:-1]), side='right') - 1, 0, None); c = np.array(pl)[k]
        for l, x in zip(c.tolist(), v.tolist()):
            if x > quick.get(l, 0.0): quick[l] = x
        vb, p = bends(R, i, M, float(T0[-1])); P.append(p); A.append(dict(a=a, b=b, T0=T0.tolist(), vb=vb, ps=ps, pl=pl, po=po, ts=M.T.tolist(), r=M.r.tolist(), k=0, T=float(T0[0]), v=float(v[0]) if len(v) else 0.0, out=[float(T0[0])], len=2 * R.K[R.kind[i]]['hl'] / 100.0, new=0.0, e=0, p=0, th=float(a), still=0, by=None, done=False, last=b >= int(end / DT) - 1))
    E = meetings(A, P); begin = collections.defaultdict(list)
    for i, c in enumerate(A): begin[c['a']].append(i)
    live = []; soon = []; late = []; rings = 0; last = int(round(end / DT)); swapped = set()
    before = lambda e: not A[e[2]]['done'] and A[e[2]]['T'] < e[3]          # the one who was here first hasn't been here yet
    for step in range(min(c['a'] for c in A), last):
        soon += [i for i in begin[step] if len(A[i]['T0']) > 1]; go = [i for i in soon if step > A[i]['a'] + TURN or not any(before(e) for e in E[i][:4] if e[0] < A[i]['T'] + 12.0)]          # nobody appears in front of one who should have gone by already
        for i in go: A[i]['s0'] = step
        soon = [i for i in soon if 's0' not in A[i]]; live = [i for i in live if not A[i]['done']] + go; on = {}
        for i in live:
            c = A[i]; ts = c['ts']; k = c['k']; T = c['T']; e = len(ts) - 1
            while k < e and ts[k + 1] <= T: k += 1
            c['k'] = k; c['x'] = c['po'][k] + (T - ts[k]) / c['r'][k]; on.setdefault(c['pl'][k], []).append((c['x'], i)); T0 = c['T0']; p = c['p']; e = min(step - c['a'], len(T0) - 1)          # th: the half second at which the recorded car was where this one is now
            while p < e and T0[p + 1] <= T + .02: p += 1
            c['p'] = p; c['th'] = c['a'] + p + (min(1.0, max(0.0, (T - T0[p]) / (T0[p + 1] - T0[p]))) if p < e and T0[p + 1] > T0[p] else 0.0)
        for L in on.values(): L.sort()
        for i in live:
            c = A[i]; T, v, k = c['T'], c['v'], c['k']; w = v + PULL * DT; T0 = c['T0']; j0 = step - c['a']; ts, pl, po, r = c['ts'], c['pl'], c['po'], c['r']; nt = len(T0) - 1; lag = step - c['th']
            q = max(6.0, quick.get(pl[k], 0.0)) * (1.08 if lag > .6 else 1.0); low = v - 1.2 * DT; q = q if q > low else low; w = q if w > q else w          # hardly faster than anybody was here
            z = int(T + .5 * v * DT); vb, vr = c['vb']; f = lag * DT / LAG; f = 1.0 if f > 1.0 else f
            if z + 1 < len(vb): z = (vb[z] if vb[z] < vb[z + 1] else vb[z + 1]) * (1.0 - f) + (vr[z] if vr[z] < vr[z + 1] else vr[z + 1]) * f; low = v - BRAKE * DT; z = z if z > low else low; w = z if w > z else w
            # who came first comes first again: how much later than recorded does that make him?
            L = E[i]; e = c['e']
            while e < len(L) and L[e][0] < T - .5: e += 1
            c['e'] = e; must = 0.0; far = (c['th'] + 14) * DT; by = first = None
            while e < len(L) and L[e][1] < far:
                m, tb, a, x, ta, g = L[e]; o = A[a]; e += 1
                if o['done'] or o['T'] >= x or (i, a) in swapped: continue
                f = (step + ta / DT - max(o['th'], o['a'] if step >= o['a'] else step) + g / DT) - tb / DT
                if f > TURN: swapped.add((i, a)); continue          # so late: nobody waits for him any more
                if f > must: must = f; first = a
            shift = j0 - must
            for j in range(1, AHEAD + 1):          # so fast that he can still stop or slow down as the recorded car did
                u = shift + j; z = int(u) if u > 0.0 else 0; d = (T0[nt] if z >= nt else T0[z] + (T0[z + 1] - T0[z]) * (u - z if u > 0.0 else 0.0)) - T; s = j * DT
                if d < 0.0: d = 0.0
                f = d / s + .5 * BRAKE * (s - DT)
                if f < BRAKE * s: f = math.sqrt(BRAKE * BRAKE * DT * DT / 4 + 2 * BRAKE * d) - BRAKE * DT / 2
                if z >= nt and c['last'] is False: break          # his record ends there: he need not stop
                if f < w: w = f; by = (0, first)
            look = 6.0 + v * 1.0 + v * v / (2 * BRAKE); L = on[pl[k]]; g = None; z = bisect.bisect_right(L, (c['x'], 1 << 30))
            if z < len(L): g = (L[z][0] - c['x']) * r[k]; lead = L[z][1]
            else:
                j = k + 1
                while j < len(ts) and ts[j] - T < look + 6.0:
                    L = on.get(pl[j])
                    if L:
                        z = bisect.bisect_left(L, (po[j] - .1, -1))
                        if z < len(L) and L[z][1] != i: g = ts[j] - T + (L[z][0] - po[j]) * r[j]; lead = L[z][1]; break
                    j += 1
            if g is not None:
                o = A[lead]; g -= o['len'] + 1.6
                if g < look:
                    if g < 0.0: g = 0.0
                    f = math.sqrt(BRAKE * BRAKE * DT * DT + o['v'] ** 2 + 2 * BRAKE * g) - BRAKE * DT
                    if f < w: w = f; by = (1, lead)
            low = v - HARD * DT; c['new'] = w if w > low else low if low > 0.0 else 0.0; c['by'] = by; c['still'] = c['still'] + 1 if c['new'] < .1 else 0
            if c['still'] > 3 and by and by[1] is not None:          # do they wait for each other in a ring?  Then the one who only waits for his turn takes it before the other, from now on
                ring = [i]; x = by[1]
                while x is not None and x not in ring and A[x]['still'] > 1 and len(ring) < 40: ring.append(x); x = A[x]['by'][1] if A[x]['by'] else None
                if x == i:
                    for y in ring:
                        if A[y]['by'][0] == 0: swapped.add((y, A[y]['by'][1])); rings += 1; break
        for i in live:
            c = A[i]; c['v'] = c['new']; c['T'] += c['v'] * DT; c['out'].append(c['T']); late.append((step - c['th']) * DT)
            z = c['T0'][-1]
            if c['T'] >= z - .3 and not c['last']: c['done'] = True; c['tail'] = max(.1, DT * (1.0 - max(0.0, c['T'] - z) / max(c['v'] * DT, .01))); c['out'][-1] = min(z, c['T'])          # the last moment: he drives out of the picture, he doesn't stop there
    late = np.array(late); say('   driven once more: %d cars, later than recorded by %.1f s on average, 1 in 10 by more than %.1f s, 1 in 100 by more than %.1f s; %d rings of cars that waited for each other broken up' % (n, late.mean(), *np.percentile(late, [90, 99]), rings))
    for q, c in zip(V, A): q['t2'] = np.arange(len(c['out'])) * DT + c.get('s0', last) * DT; q['t2'][-1] += c.get('tail', DT) - DT; q['T'] = np.maximum.accumulate(np.array(c['out']))
