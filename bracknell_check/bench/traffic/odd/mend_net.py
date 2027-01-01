"""A better copy of the road net (job 29).   python3 mend_net.py [traffic_net.bin traffic_net_r2.bin]   (without names: ../now/traffic_net.bin -> traffic_net_r2.bin here)

The same lanes with the same numbers and the same metres, so every recording plays on it as before, old or new, and playing it costs nothing more; only points are moved:
  - heights.  They were taken from the road's triangles under both wheels.  Where the drawn road has a gap or a step the wheels fell into it (at Twin Bridges 66 cm down and up again within ten metres,
    at E 484025 N 166002 ten metres down).  A dip narrower than DIP or a hump narrower than HUMP is levelled, and the rest is smoothed over SMOOTH m either side, across the joints of the lanes too;
  - corners.  Where a lane begins at an angle to the one before it the corner is rounded over CORNER m either side (by 30 cm at most); folds, where the line runs back a little, and zigzags are smoothed more;
  - lanes too close.  Where cars stand parked the lane was bent round them, down to 0.3 m from the lane of those who come the other way, and two cars drove through each other.  Now both lanes give way to the
    outside: one that runs straight there as far as its own width lets it (a car's middle stays KERB from the edge), one that is bent round something only BENT.  Lanes side by side in one road are moved apart too.
What it can't know: the kerbs and the parked cars; and where a street has only room for one car, two still can't pass each other (somebody would have to wait: that is the simulation's business)."""
import collections, gzip, json, math, os, struct, sys, time, zlib
import numpy as np
from scipy.ndimage import maximum_filter1d as MX, minimum_filter1d as MN, uniform_filter1d as UF
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import recording as RC
DIP, HUMP, SMOOTH, H = 12.0, 8.0, 3.0, 50.0          # m, m, m; H: cm between the points looked at
FIRST = 38061          # the number of the first smooth way
APART, SIDE, KERB, MOST, STREET, BENT = 185.0, 180.0, 115.0, 65.0, 35.0, 20.0          # cm: so far apart should two lanes be that go opposite ways, and two side by side in one road; a car's middle from the edge of its lane; the most a lane of a main road is moved, one of a street where cars park
# (they were led round every parked car nearer than 1.35 m to the line, half a car and 35 cm of air: so nobody drives into one), one that is led round something
RAMP, CORNER, CUT, FOLD = 8.0, 3.5, 30.0, 150.0          # m over which a lane is led aside; over which corners are rounded; cm that a corner is cut at most, and a fold (the line turns back on itself within a few metres)
WIDE, ZIGZAG, NEXT = 7.0, (50.0, 100.0), 450.0          # m over which a zigzag is smoothed: the line turns more than so many degrees one way and back again within 10 m; cm: ends of lanes that are driven one after the other and lie so near become one (15 joints that are driven had gaps of 0.3 to 4 m: the car jumped)
WIGGLE = 6.0          # degrees that a lane turns to one side and back again within 10 m: it is led round something
class Town:
    def __init__(s, path=None):
        s.N = N = RC.Net(path); J = json.load(gzip.open(os.path.join(HERE, '..', 'lights', 'lanes.json.gz'))); s.names = [l[0] for l in J['lanes']]; ix = {n: i for i, n in enumerate(s.names)}; s.n = len(N.len)
        Z = np.load(os.path.join(HERE, 'known_ways.npz')); s.begin, s.end = {}, {}          # smooth way: (lane, cm along it) where it begins and ends: the nearest to the way's own end wins
        for k, l, d, w in (('begin', Z['bl'], Z['bd'], Z['bw']), ('end', Z['el'], Z['ed'], Z['ew'])):
            q = getattr(s, k); g = np.hypot(*(N.at(l, d * 100.0) - N.at(w, np.zeros(len(w)) if k == 'begin' else N.len[w]))[:, :2].T) + 5.0 * (l >= FIRST)
            for j in np.argsort(g, kind='stable').tolist(): q.setdefault(int(w[j]), (int(l[j]), float(d[j]) * 100.0))
        s.go = {}; s.come = {}          # for a lane the one that goes on most straight ahead, and the one it comes from
        a, b = np.array([(ix[x], ix[y]) for x, L in J['next'].items() for y in L if x in ix and y in ix]).T; nx = collections.defaultdict(list); s.after = set()          # after: pairs of lanes that a car drives one after the other, with a short one among them
        for x, y in zip(a.tolist(), b.tolist()): nx[x].append(y)
        for x in range(len(s.names)):
            L = {x}
            for _ in range(3): L = {z for y in L for z in nx[y]}; s.after |= {q for y in L if min(N.len[x], N.len[y]) < 800 for q in (x * s.n + y, y * s.n + x)}
        c = (s.head(a, True) * s.head(b, False)).sum(1); c = np.where(np.minimum(N.len[a], N.len[b]) < 150, .9, c); gap = np.hypot(*(N.at(a, N.len[a]) - N.at(b, np.zeros(len(b))))[:, :2].T)
        for j in np.argsort(-(c + np.minimum(N.len[a], 3000) * 1e-5 + np.minimum(N.len[b], 3000) * 1e-5 - gap * .01), kind='stable').tolist():
            if c[j] > .5 and gap[j] < 150: s.go.setdefault(int(a[j]), int(b[j])); s.come.setdefault(int(b[j]), int(a[j]))
        s.pairs = [(x + s.n, y) for x, y, g in zip(a.tolist(), b.tolist(), gap.tolist()) if g < NEXT]; s.pairs += [(z, z + s.n) for x, y, g in zip(a.tolist(), b.tolist(), gap.tolist()) if 40.0 < g < NEXT for z in (x, y) if N.len[z] < 50.0]          # beginnings have the number of the lane, ends that + n
        of = np.repeat(np.arange(s.n), np.diff(N.start)); d = np.r_[np.hypot(*np.diff(N.pts[:, :2], axis=0).T), 0.0]; d[N.start[1:] - 1] = 0.0; hole = np.zeros(s.n, bool); hole[of[d - np.r_[np.diff(N.cum), 0.0] > 50.0]] = True          # a smooth way that jumps half a metre or more: its metres are spread evenly over it
        for l in np.flatnonzero(hole & (N.len > 100) & (np.arange(s.n) >= FIRST)).tolist(): u, v = N.start[l], N.start[l + 1]; c = np.r_[0.0, np.cumsum(d[u:v - 1])]; N.cum[u:v] = c / c[-1] * N.len[l]; N.key[u:v] = l * RC.BIG + N.cum[u:v]
        s.k = np.maximum(1, np.ceil(N.len / H)).astype(int); s.a = np.r_[0, np.cumsum(s.k + 1)]; s.l = np.repeat(np.arange(s.n), s.k + 1); s.d = (np.arange(s.a[-1]) - s.a[s.l]) / s.k[s.l] * N.len[s.l]          # points at even steps along every lane, all in one long row
        s.P = N.at(s.l, s.d); q = N.at(s.l, np.minimum(s.d + 40, N.len[s.l])) - N.at(s.l, np.maximum(0.0, s.d - 40)); h = np.maximum(np.hypot(q[:, 0], q[:, 1]), 1e-6); s.u = q[:, :2] / h[:, None]          # u: which way the lane points there
        still = h < 1.0; s.u[still] = [1.0, 0.0]          # (the many lanes of 20 cm point anywhere, some of them backwards)
    def head(s, l, last):
        """which way lanes l point at their beginning or at their end"""
        L = s.N.len[l]; d = np.minimum(200.0, L); P = s.N.at(l, np.where(last, L - d, 0.0)); Q = s.N.at(l, np.where(last, L, d)); v = (Q - P)[:, :2]; return v / np.maximum(np.hypot(*v.T), 1e-6)[:, None]
    def row(s, V, l, d): a, b = s.a[l], s.a[l + 1]; return np.interp(d, s.d[a:b], V[a:b])
    def beyond(s, V, l, need, ahead, h, steep):
        """values V at h, 2h .. need cm beyond the end of a lane (ahead) or before its beginning, along the lanes that go on there; if there are none, on a straight line, not steeper than that"""
        out = []; d = h; q = l; base = 0.0; at = s.N.len[l] if ahead else 0.0; seen = {l}
        while d <= need:
            if q >= FIRST: q, at = (s.end if ahead else s.begin).get(q, (None, 0.0))
            else: q = (s.go if ahead else s.come).get(q); at = 0.0 if ahead or q is None else s.N.len[q]
            if q is None or q in seen: break
            seen.add(q); far = s.N.len[q] - at if ahead else at; k = np.arange(d, min(need, base + far) + 1e-6, h)
            if len(k): out.append(s.row(V, q, at + (k - base) * (1 if ahead else -1))); d = k[-1] + h
            base += far
        z = np.concatenate(out) if out else np.zeros(0); m = int(round(need / h)) - len(z)
        if m > 0:
            L = s.N.len[l]; e = s.row(V, l, np.array([L, max(0.0, L - 300)] if ahead else [0.0, min(300.0, L)])); z = np.r_[z, z[-1] + (np.clip((z[-1] - z[-2]) / h, -steep, steep) if len(z) > 1 else 0.0) * h * np.arange(1, m + 1)] if len(z) else e[0] + np.clip((e[0] - e[1]) / max(min(300.0, L), 1.0), -steep, steep) * h * np.arange(1, m + 1)
        return z
    def along(s, V, need, f, steep=0.0):
        """f(values along a lane, with those of the lanes before and behind it over need m; cm between them) for every lane"""
        out = np.array(V, float)
        for l in range(s.n):
            L = s.N.len[l]; h = L / s.k[l] if L > 300 else H; m = int(round(need * 100.0 / h)); a, b = s.a[l], s.a[l + 1]; q = f(np.r_[s.beyond(V, l, m * h, False, h, steep)[::-1], V[a:b], s.beyond(V, l, m * h, True, h, steep)], h); out[a:b] = q[m:m + b - a]
        return out
def odd(m, h): return max(1, int(round(100.0 * m / h))) | 1
def level(T):
    """the new heights"""
    def f(z, h): a, b, w = odd(DIP, h), odd(HUMP, h), odd(SMOOTH, h); q = MN(MX(z, a), a); q = MX(MN(q, b), b); return UF(UF(q, w, mode='nearest'), w, mode='nearest')
    return T.along(T.P[:, 2], DIP + 2 * SMOOTH, f, .08)
def rounded(T):
    """how far every point is moved (x, y) to round the corners"""
    f = lambda z, h: UF(UF(z, odd(CORNER, h), mode='nearest'), odd(CORNER, h), mode='nearest'); D = np.c_[T.along(T.P[:, 0], 2 * CORNER, f, 1.0), T.along(T.P[:, 1], 2 * CORNER, f, 1.0)] - T.P[:, :2]
    def g(z, h, r): m = max(1, int(round(r / h))); return (np.r_[z[m:], np.full(m, z[-1])] - np.r_[np.full(m, z[0]), z[:-m]]) / (2 * m * h)
    far = np.minimum(*[np.hypot(T.along(T.P[:, 0], 6.0, lambda z, h: g(z, h, r), 1.0), T.along(T.P[:, 1], 6.0, lambda z, h: g(z, h, r), 1.0)) for r in (100.0, 300.0)]); most = np.interp(far, [.45, .8], [FOLD, CUT]); D = D * np.minimum(1.0, most / np.maximum(np.hypot(D[:, 0], D[:, 1]), 1e-6))[:, None]
    # a zigzag: along the line as it is now, how much it turns to and fro within 5 m either side
    P = T.P[:, :2] + D; v = np.c_[T.along(P[:, 0], 2.0, lambda z, h: g(z, h, 50.0), 1.0), T.along(P[:, 1], 2.0, lambda z, h: g(z, h, 50.0), 1.0)]; h_ = np.maximum(np.hypot(v[:, 0], v[:, 1]), .3); a = np.c_[T.along(v[:, 0], 2.0, lambda z, h: g(z, h, 50.0)), T.along(v[:, 1], 2.0, lambda z, h: g(z, h, 50.0))]; bend = (v[:, 0] * a[:, 1] - v[:, 1] * a[:, 0]) / h_ ** 2
    box = lambda z, h: UF(z, odd(5.0, h), mode='nearest') * odd(5.0, h) * h; to_fro = np.degrees(T.along(np.abs(bend), 5.0, box) - np.abs(T.along(bend, 5.0, box))); w = T.along(np.clip((to_fro - ZIGZAG[0]) / (ZIGZAG[1] - ZIGZAG[0]), 0.0, 1.0), 8.0, lambda z, h: UF(MX(z, odd(4.0, h)), odd(4.0, h), mode='nearest'))
    f = lambda z, h: UF(UF(z, odd(WIDE, h), mode='nearest'), odd(WIDE, h), mode='nearest'); E = np.c_[T.along(T.P[:, 0], 2 * WIDE, f, 1.0), T.along(T.P[:, 1], 2 * WIDE, f, 1.0)] - T.P[:, :2]; E *= np.minimum(1.0, FOLD / np.maximum(np.hypot(E[:, 0], E[:, 1]), 1e-6))[:, None]; return D + (E - D) * w[:, None]          # far: what is left of 2 m or 6 m of lane as the crow flies
def apart(T, say=print):
    """how many cm every point is moved (x, y)"""
    import odd as O; big = O.Town().big; N = T.N; k = np.flatnonzero((T.l < FIRST) & ((np.arange(len(T.l)) - T.a[T.l]) % 2 == 0)); l, P, u = T.l[k], T.P[k], T.u[k]; v = np.c_[-u[:, 1], u[:, 0]]; Q = cKDTree(P[:, :2]).query_pairs(APART + 5, output_type='ndarray'); i, j = np.r_[Q[:, 0], Q[:, 1]], np.r_[Q[:, 1], Q[:, 0]]
    ok = (l[i] != l[j]) & (np.abs(P[i, 2] - P[j, 2]) < 120) & (np.minimum(N.len[l[i]], N.len[l[j]]) >= 150); i, j = i[ok], j[ok]; ok = ~np.isin(l[i] * T.n + l[j], np.fromiter(T.after, np.int64)); i, j = i[ok], j[ok];          # (a short lane that is drawn backwards is no traffic from the other side)
    c = (u[i] * u[j]).sum(1); e = P[j, :2] - P[i, :2]; q = (e * v[i]).sum(1); far = np.abs((e * u[i]).sum(1)) < 60; road = np.unique([n.rsplit('_', 1)[0] for n in T.names], return_inverse=True)[1]; num = np.array([int(n.rsplit('_', 1)[1]) for n in T.names])
    way = np.degrees(np.arctan2(T.u[:, 1], T.u[:, 0])); t = np.r_[0.0, (np.diff(way) + 180) % 360 - 180]; t[T.a[:-1]] = 0.0; A_, B_ = np.cumsum(np.abs(t)), np.cumsum(t); g = 20; lo = np.maximum(T.a[T.l], np.arange(len(T.l)) - g); hi = np.minimum(T.a[T.l + 1] - 1, np.arange(len(T.l)) + g); bent = (A_[hi] - A_[lo] - np.abs(B_[hi] - B_[lo]) > WIGGLE)[k]          # to one side and back within 10 m either side: it is led round something; a plain bend isn't
    w = N.width[l] * 100.0; can = np.where(bent, BENT, np.clip(w / 2 - KERB, 10.0, np.where(big[l], MOST, STREET))); can = np.where(np.array([n.startswith(':') for n in T.names])[l], np.minimum(can, BENT), can);          # (on a junction hardly: there the lanes are curves already)
    opp = (c < -.87) & far; same = (c > .94) & (road[l[i]] == road[l[j]]) & far
    lack = np.where(opp, APART - q, np.where(same, SIDE - np.abs(q), 0.0)); left = opp | same & (np.where(np.abs(q) < 10, num[l[j]] - num[l[i]], q) > 0); mine = np.minimum(can[i], np.maximum(lack, 0.0) * can[i] / (can[i] + can[j])); A, B = np.zeros(len(k)), np.zeros(len(k)); m = left & (lack > 0); np.maximum.at(A, i[m], mine[m]); m = ~left & (lack > 0) & same; np.maximum.at(B, i[m], mine[m])
    say('lanes nearer than %.2f m to one that goes the other way: %.0f km, nearer than 1.5 m: %.0f km; side by side in one road nearer than %.2f m: %.1f km' % (APART / 100, len(np.unique(i[opp & (q < APART)])) / 1000, len(np.unique(i[opp & (q < 150)])) / 1000, SIDE / 100, len(np.unique(i[same & (np.abs(q) < SIDE)])) / 1000))
    full = lambda X: np.interp(np.arange(len(T.l)), k, X) * (T.l < FIRST); wide = lambda z, h: MX(z, odd(RAMP, h)); r = T.along(full(B), RAMP, wide) - T.along(full(A), RAMP, wide); V = np.c_[-T.u[:, 1], T.u[:, 0]] * r[:, None]
    for q in np.flatnonzero(N.len[:FIRST] < 150).tolist(): p, n = T.come.get(q), T.go.get(q); s = slice(T.a[q], T.a[q + 1]); a = V[T.a[p + 1] - 1] if p is not None and N.len[p] >= 150 else None; b = V[T.a[n]] if n is not None and N.len[n] >= 150 else None; a = b if a is None else a; b = a if b is None else b; V[s] = 0.0 if a is None else a + (b - a) * np.linspace(0, 1, T.k[q] + 1)[:, None]
    soft = lambda z, h: UF(UF(z, odd(RAMP, h), mode='nearest'), odd(RAMP, h), mode='nearest'); return np.c_[T.along(V[:, 0], 2 * RAMP, soft), T.along(V[:, 1], 2 * RAMP, soft)]
def settle(T, X, F, say=print):
    """where lanes meet they get one point; the smooth ways are moved as the lanes under them were led aside (F) and begin and end on them again.  X: new points (x, y, z)"""
    a, b = T.a[:-1], T.a[1:] - 1; n = FIRST; ends = np.r_[a[:n], b[:n]]; P = T.P[ends]; par = np.arange(2 * n); end = lambda i: i if i < T.n else i - T.n + n
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, j in list(cKDTree(P * [1, 1, .1]).query_pairs(6.0)) + [(end(i), end(j)) for i, j in T.pairs]: par[root(i)] = root(j)
    G = np.array([root(i) for i in range(2 * n)]); D = X[ends]; c = np.maximum(np.bincount(G, minlength=2 * n), 1); M = np.c_[[np.bincount(G, D[:, q], 2 * n) / c for q in range(3)]].T; add = M[G] - D
    say('joints: %d ends of lanes, %d are moved by more than 2 cm to meet the others, the furthest by %.0f cm' % (2 * n, (np.abs(add).max(1) > 2).sum(), np.abs(add).max()))
    def ramp(l, u, v): s = slice(T.a[l], T.a[l + 1]); d = T.d[s]; L = d[-1]; r = max(min(800.0, L), 1.0); f = lambda x: .5 + .5 * np.cos(np.pi * np.clip(x / r, 0, 1)); X[s] += np.outer(f(d), u) + np.outer(f(L - d), v)
    for l in np.flatnonzero((np.abs(add[:n]).max(1) > .01) | (np.abs(add[n:]).max(1) > .01)).tolist(): ramp(l, add[l], add[n + l])
    named = np.flatnonzero(T.l < n); way = np.flatnonzero(T.l >= n); tree = cKDTree(T.P[named][:, :2]); g, j = tree.query(T.P[way][:, :2], k=12, distance_upper_bound=150.0); there = np.isfinite(g); j = np.where(there, j, 0); q = named[j]; W = np.where(there & ((T.u[q] * T.u[way][:, None]).sum(2) > .8) & (np.abs(T.P[q, 2] - T.P[way][:, None, 2]) < 120), 1.0 / (g + 10.0) ** 2, 0.0); W = np.where(there, W, 0.0); S = W.sum(1); soft = lambda z, h: UF(UF(z, odd(4.0, h), mode='nearest'), odd(4.0, h), mode='nearest')
    for x in (0, 1): G_ = F[:, x].copy(); X[way, x] -= G_[way]; G_[way] = np.where(S > 0, (W * F[q, x]).sum(1) / np.maximum(S, 1e-12), 0.0); X[way, x] += T.along(G_, 8.0, soft)[way]          # (without a jump from one of these lanes to the next)
    at = lambda l, d: np.array([T.row(X[:, x], l, d) for x in range(3)])
    for l in range(n, T.n):
        u = v = np.zeros(3); p, q = T.begin.get(l), T.end.get(l)
        for e, i in ((p, T.a[l]), (q, T.a[l + 1] - 1)):
            if e and e[0] < n and np.hypot(*(T.N.at([e[0]], [e[1]])[0] - T.P[i])[:2]) < 30.0:
                if e is p: u = at(*e) - X[i]
                else: v = at(*e) - X[i]
        if max(np.abs(u).max(), np.abs(v).max()) < 2 * FOLD: ramp(l, u, v)
    return X
def write(T, X, path, say=print):
    """the same file with the new points, one every half metre, without those that lie on a straight line to a centimetre"""
    N = T.N; A, B = [], []; start = [0]
    for l in range(T.n):
        s = slice(T.a[l], T.a[l + 1]); a, b = N.start[l], N.start[l + 1]; c = N.cum[a:b]; d, p = T.d[s], X[s]; keep = np.zeros(len(d), bool); keep[[0, -1]] = True; st = [(0, len(d) - 1)]
        while st:
            i, j = st.pop()
            if j <= i + 1: continue
            f = ((d[i + 1:j] - d[i]) / max(d[j] - d[i], 1e-9))[:, None]; e = np.abs(p[i + 1:j] - (p[i] + (p[j] - p[i]) * f)).max(1); k = i + 1 + int(np.argmax(e))
            if e[k - i - 1] > 1.0: keep[k] = True; st += [(i, k), (k, j)]
        if c[-1] == 0: A.append(np.repeat(p.mean(0)[None], b - a, 0)); B.append(c); start.append(start[-1] + b - a); continue
        A.append(p[keep]); B.append(d[keep]); start.append(start[-1] + int(keep.sum()))
    h, R = RC.read(T.path); arr = [('start', 'I', np.array(start)), ('pts', 'f', np.vstack(A).ravel()), ('cum', 'f', np.concatenate(B)), ('width', 'B', R['width'])]; head = {k: v for k, v in h.items() if k != 'arrays'}; head['what'] += ' | heights levelled and lanes led apart by odd/mend_net.py'; blob = b''; lst = []
    for name, code, a in arr: a = np.asarray(a).astype(RC.CODE[code]); lst.append([name, code, int(a.size)]); blob += a.tobytes()
    b = json.dumps(dict(head, arrays=lst)).encode(); open(path, 'wb').write(b'BRKTNET1' + struct.pack('<I', len(b)) + b + zlib.compress(blob, 9)); say('%s: %d points (before %d), %.2f MB (before %.2f)' % (os.path.basename(path), start[-1], N.start[-1], os.path.getsize(path) / 1e6, os.path.getsize(T.path) / 1e6))
def main(old, new, say=print):
    tw = time.time(); T = Town(old); T.path = old; z = level(T); F = apart(T, say); X = np.c_[T.P[:, :2] + rounded(T) + F, z]; settle(T, X, F, say); d = np.abs(X - T.P); s = np.hypot(d[:, 0], d[:, 1]); of = lambda q, lim: len(np.unique(T.l[q > lim]))
    say('heights: %d of %d lanes change by more than 5 cm somewhere, %d by more than 10, %d by more than 30' % (of(d[:, 2], 5), T.n, of(d[:, 2], 10), of(d[:, 2], 30))); say('to the side: %d lanes by more than 5 cm somewhere, %d by more than 20, the furthest %.0f cm' % (of(s, 5), of(s, 20), s.max())); write(T, X, new, say); say('%.0f s' % (time.time() - tw)); return T, X
if __name__ == '__main__': A = sys.argv[1:] or [os.path.join(HERE, '..', 'now', 'traffic_net.bin'), os.path.join(HERE, 'traffic_net_r2.bin')]; main(*A)
