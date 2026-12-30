"""l5: from the simulated hour to the game's file (job 30).   python3 l5_export.py 0800   -> work/traffic_0800.bin, work/names_0800.json

The form is that of ../now/traffic_1730.bin (scripts/t4_export.py says what stands where), the lanes are those of ../now/traffic_net.bin.  Every half second SUMO says on which lane a car is and
how far along; here the lanes between are filled in and the metres driven are worked out on our own streets.  Then three things that SUMO doesn't care about and an eye does:
  - speed: SUMO's jolts of half a second are spread over two seconds (never more than a few decimetres off), and what lies on a straight line to TOL is left out;
  - changes of lane: SUMO jumps over in no time.  traffic_r1 can glide (its lc_blend_m either side of the change, or less if the piece of way ends before): each change gets a length that suits its speed
    and the room there is, and where it would brush against somebody it is moved or shortened until it doesn't;
  - who still stands in another car or in a bus is left out, the worst first."""
import collections, json, gzip, math, os, random, struct, sys, time, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'odd')]; import l1_lines as L1, recording as RC, joints as JO
WORK = L1.WORK; DTK = .5; TOL = .05; CELL, BUCKET, LCD = 250.0, 10.0, 40.0; XMIN, YMIN, XMAX, YMAX = -3000.0, -2000.0, 5000.0, 7000.0; RECTS = [(0.0, 0.0, 5000.0, 7000.0), (-3000.0, -2000.0, 2000.0, 0.0), (-1000.0, 0.0, 0.0, 1000.0)]
KINDS = ['hatch', 'mini', 'family', 'suv', 'bigsuv', 'estate', 'saloon', 'mpv', 'van', 'panelvan']; CARW = [15, 10, 21, 16, 16, 8, 8, 3]; VANW = [8, 3, 5, 6, 66, 10, 2, 0]
SIDEWAYS, SHORTEST, BEHIND = 3.4, 5.0, 8.0          # s a change of lane takes, m at least each side of its middle, m of way there must be behind a car when it appears (its rear axle needs it)
fine = lambda v: np.round(np.asarray(v, float) * 32.0) / 32.0          # metres to 1/32: packs a quarter smaller
def write(path, magic, head, arrays):
    blob = b''; lst = []
    for name, code, a in arrays: a = np.asarray(a).astype(RC.CODE[code]); lst.append([name, code, int(a.size)]); blob += a.tobytes()
    h = json.dumps(dict(head, arrays=lst)).encode(); open(path, 'wb').write(magic + struct.pack('<I', len(h)) + h + zlib.compress(blob, 9)); return os.path.getsize(path) / 1e6
def thin(t, s, tol):
    keep = np.zeros(len(t), bool); keep[0] = keep[-1] = True; st = [(0, len(t) - 1)]
    while st:
        a, b = st.pop()
        if b <= a + 1: continue
        e = np.abs(s[a + 1:b] - (s[a] + (s[b] - s[a]) * (t[a + 1:b] - t[a]) / (t[b] - t[a]))); k = int(np.argmax(e))
        if e[k] > tol: keep[a + 1 + k] = True; st += [(a, a + 1 + k), (a + 1 + k, b)]
    return keep
def smooth(s):
    """metres driven, every half second: the mean over two seconds with weights 1 2 3 2 1.  It never goes back, and who stands stays standing"""
    if len(s) < 6: return s
    a = s[0] - (s[1] - s[0]) * np.arange(2, 0, -1); b = s[-1] + (s[-1] - s[-2]) * np.arange(1, 3); return np.convolve(np.r_[a, s, b], np.array([1, 2, 3, 2, 1]) / 9.0, 'valid')
class Lanes:
    def __init__(s):
        J = json.load(gzip.open(os.path.join(HERE, 'lanes.json.gz'))); s.names = [l[0] for l in J['lanes']]; s.i = {n: k for k, n in enumerate(s.names)}; s.glen = np.array([l[1] for l in J['lanes']]); s.slen = np.array([l[2] for l in J['lanes']]); s.next = J['next']; s.memo = {}; s.edge = [n.rsplit('_', 1)[0] for n in s.names]; s.beside = collections.defaultdict(list)
        for n in s.names: s.beside[n.rsplit('_', 1)[0]].append(n)
        s.bent = json.load(open(os.path.join(WORK, 'exits.json'))); s.bent.pop('bus', None)          # the bent exits of l2_net: {exit curve: [the ring's own curve, metres on it, metres along the exit curve where the change is, length of both]}
        for b, (a, c, q, m) in s.bent.items():
            ring = next(k for k in s.names if a in s.next.get(k, ())); s.next[ring] = [b] + [x for x in s.next[ring] if x != b]; old = next(k for k in s.names if k != ring and b in s.next.get(k, ())); s.next[old] = [x for x in s.next[old] if x != b]; s.glen[s.i[b]] = s.slen[s.i[b]] = m
        s.back = collections.defaultdict(list)
        for a, L in s.next.items():
            for b in L:
                if b not in s.bent and a.lstrip('-').split('_')[0] != b.lstrip('-').split('_')[0]: s.back[b].append(a)
        s.nnext = collections.defaultdict(list); s.nback = collections.defaultdict(list)
        for a, X in s.next.items():
            for b in X:
                if a in s.i and b in s.i: s.nnext[s.i[a]].append(s.i[b]); s.nback[s.i[b]].append(s.i[a])
    def pieces(s, n, at, driven, change):
        """how the game draws a lane: [(number, metres along it, metres driven there, 0 goes on, 1 change of lane, 2.12 run together with the one before over 12 m either side)]"""
        if n not in s.bent: return [(s.i[n], at, driven, change)]
        a, c, q, m = s.bent[n]; return [(s.i[a], at, driven, change), (s.i[n], q, driven + c - at, 2.12)] if at < c - .5 else [(s.i[n], q + at - c, driven, change)]
    other = staticmethod(lambda e: e[1:] if e.startswith('-') else '-' + e)
    def before(s, n, need):
        """lanes that lead to n, so many metres: [(number, metres along it, metres before n)], the furthest first"""
        out = []; d = 0.0; seen = {n}; turned = lambda b, n: b.startswith(':') and not n.startswith(':') and {s.edge[s.i[a]] for a in s.back.get(b, ())} <= {s.other(s.edge[s.i[n]])}          # a curve that only turns round
        while d < need:
            N = [b for b in s.back.get(n, ()) if b not in seen and not turned(b, n)]
            if not N: break
            n = max(N, key=lambda b: s.glen[s.i[b]] if not b.startswith(':') else 5.0); seen.add(n); g = float(s.glen[s.i[n]]); use = min(g, need - d); d += use; out.append((s.i[n], g - use, -d))
        return out[::-1], d
    def path(s, a, b, maxd=12, far=60.0):
        """the lanes from a to b, b included; None if none within so many metres"""
        k = (a, b)
        if k in s.memo: return s.memo[k]
        fr = [(a, [], 0.0)]; out = None
        for _ in range(maxd):
            nx = []
            for x, p, d in fr:
                for y in s.next.get(x, ()):
                    if y == b: out = p + [y]; break
                    d2 = d + s.glen[s.i[y]]
                    if d2 <= far: nx.append((y, p + [y], d2))
                if out: break
            if out: break
            fr = nx
        s.memo[k] = out; return out
def drawn(x, y): return any(a <= x <= c and b <= y <= d for a, b, c, d in RECTS)
def well_in(x, y, m=60.0): return drawn(x, y) and all(drawn(x + u, y + v) for u, v in ((m, 0), (-m, 0), (0, m), (0, -m)))
def read(label, L, J, say=print):
    """the simulated hour as vehicles: dict(name, kind, t, s: every half second, raw: pieces of way)"""
    Z = np.load(os.path.join(WORK, 'sim_%s.npz' % label)); V, I, P, C = Z['v'], Z['l'], Z['p'], Z['n']; LN = [str(x) for x in Z['lanes']]; vt = [str(x) for x in Z['vtype']]; names = [str(x) for x in Z['veh']]; nsteps = len(C); step = np.repeat(np.arange(nsteps), C); o = np.argsort(V, kind='stable'); V, I, P, step = V[o], I[o], P[o], step[o]; b0 = np.r_[0, np.flatnonzero(np.diff(V)) + 1]; b1 = np.r_[b0[1:], len(V)]
    lid = np.array([L.i[n] for n in LN]); gl = L.glen[lid]; sc = gl / np.maximum(L.slen[lid], 1e-6); edge = [L.edge[k] for k in lid]; out = []; cut = jumps = nlc = 0
    for a, b in zip(b0, b1):
        v = int(V[a]); st, ll = step[a:b], I[a:b]; pp = P[a:b].astype(float) * sc[ll]; n = b - a; s = np.zeros(n); pieces = L.pieces(LN[ll[0]], pp[0], 0.0, 0); end = n; ch = np.flatnonzero((np.diff(ll) != 0) | (np.diff(st) != 1)) + 1; prev = 0
        for k in list(ch) + [n]:          # between two changes of lane the metres driven are simply the metres along it
            if k > prev + 1: s[prev + 1:k] = s[prev] + np.maximum.accumulate(np.maximum(0.0, pp[prev + 1:k] - pp[prev]))
            if k == n: break
            if st[k] != st[k - 1] + 1: end = k; cut += 1; break
            na, nb = LN[ll[k - 1]], LN[ll[k]]; rest = max(0.0, gl[ll[k - 1]] - pp[k - 1]); prev = k
            if edge[ll[k]] == edge[ll[k - 1]] and pp[k] >= pp[k - 1] - 3: s[k] = s[k - 1] + max(0.0, pp[k] - pp[k - 1]); pieces += L.pieces(LN[ll[k]], pp[k], s[k], 1); nlc += 1; continue
            p = L.path(na, nb); side = None
            if p is None:          # a change of lane and the end of the road in one half second, before it or after it
                for n2 in L.beside[edge[ll[k]]]:
                    p3 = L.path(na, n2) if n2 != nb else None
                    if p3: side = ('after', n2, p3); break
                if side is None and rest < 20:
                    for n2 in L.beside[edge[ll[k - 1]]]:
                        p3 = L.path(n2, nb) if n2 != na else None
                        if p3: side = ('before', n2, p3); break
                if side is None: end = k; cut += 1; jumps += 1; break
                p = side[2]
            acc = s[k - 1]
            if side and side[0] == 'before': pieces.append((L.i[side[1]], pp[k - 1], acc, 1)); nlc += 1
            acc += rest
            for q in p[:-1]: pieces += L.pieces(q, 0.0, acc, 0); acc += L.glen[L.i[q]]
            pieces += L.pieces(p[-1], 0.0, acc, 0); s[k] = acc + pp[k]
            if side and side[0] == 'after': pieces.append((L.i[nb], pp[k], s[k], 1)); nlc += 1
        if end < 4: continue
        t = st[:end] * DTK; s = s[:end]
        if s[-1] - s[0] < .5 and end < 40: continue
        if pp[0] < BEHIND: B, d = L.before(L.names[pieces[0][0]], BEHIND - pp[0]); up = d + pp[0]; more = [(l, at, m + up - pp[0], 0) for l, at, m in B] if B else []; s = s + (up if B else 0.0); pieces = more + [(l, at if i or not B else 0.0, m + up if i else up - pp[0], f) for i, (l, at, m, f) in enumerate(pieces)] if B else pieces
        pieces, s = J.mend(pieces, s); s = np.maximum.accumulate(smooth(s)); s0 = min(0.0, float(s[0])); s = s - s0; pieces = [(l, at, m - s0 if m > 0 else m, f) for l, at, m, f in pieces] if s0 else pieces
        raw = [q for q in pieces if q[2] <= s[-1] + 1e-6]; out.append(dict(name=names[v], kind=KINDS.index(vt[v]) if vt[v] in KINDS else 0, t=t, s=s, raw=raw, pick={}))
    say('   %d vehicles, %d changes of lane, %d records cut (%d of them jumps); %d joints of lanes looked at, %d of the %d kinds are folded or beside each other, %d times mended' % (len(out), nlc, cut, jumps, J.count['joints'], J.count['bad'], len(J.memo), J.count['mended'])); return out, nsteps, float(Z['t0'])
def windows(q, L):
    """for every change of lane: dict(k: number of the piece, c: where SUMO changed, h: half the length that suits the speed, v, segs: the stretches where both lanes run side by side).
    A stretch is (n, from, to, lanes): n = 0 the road where SUMO changed, -1, -2 .. the pieces of way before it, 1, 2 .. behind it, as long as the lane beside leads there; lanes: what is driven on instead"""
    P = q['raw']; K = [k for k in range(1, len(P)) if P[k][3] == 1]; out = []; own = {}
    for j in range(len(P)): own[j] = min(K, key=lambda k: abs(k - .5 - j)) if K else None
    for k in K:
        c = P[k][2]; f0 = P[k - 1][3]; lo = P[k - 1][2] if f0 == 0 or k == 1 else (P[k - 1][2] + c) / 2; end = lambda j: q['s'][-1] if j + 1 >= len(P) else P[j + 1][2] if P[j + 1][3] == 0 else (P[j][2] + P[j + 1][2]) / 2; j = int(np.searchsorted(q['s'], c)); a, b = max(0, j - 3), min(len(q['s']) - 1, j + 3); v = (q['s'][b] - q['s'][a]) / max(DTK * (b - a), DTK); S = [(0, lo, end(k), [])]
        b_, j, n, way = P[k][0], k - 1, 0, []
        while n < 3 and j >= 1 and P[j][3] == 0 and P[j][1] < .05 and own[j - 1] == k and P[j - 1][3] < 2:
            side = [x for x in L.nback[b_] if L.edge[x] == L.edge[P[j - 1][0]] and x != P[j - 1][0] and L.names[x] not in L.bent]
            if not side: break
            n += 1; b_ = side[0]; way = way + [b_]; S.append((-n, P[j - 1][2] if P[j - 1][3] == 0 or j == 1 else (P[j - 1][2] + P[j][2]) / 2, P[j][2], way)); j -= 1
        a_, j, n, way = P[k - 1][0], k + 1, 0, []
        while n < 3 and j < len(P) and P[j][3] == 0 and own[j] == k and L.names[a_] not in L.bent:
            side = [x for x in L.nnext[a_] if L.edge[x] == L.edge[P[j][0]] and x != P[j][0] and L.names[x] not in L.bent]
            if not side: break
            n += 1; a_ = side[0]; way = way + [a_]; S.append((n, P[j][2], end(j), way)); j += 1
        out.append(dict(k=k, c=c, v=v, h=min(max(SHORTEST, v * SIDEWAYS / 2), LCD), segs=S))
    return out
def ugly(w, seg, m, h):
    """how odd a change of lane looks by itself: too much to the side for its speed, too short, far from where SUMO wanted it"""
    return max(0.0, 5.4 * w['v'] / max(2 * h, .1) - 2.2) + 1.5 * max(0.0, 1.0 - 2 * h / 9.0) + .008 * abs(m - w['c'])
def choices(w):
    """what can be done with a change of lane, the nicest first: [(ugliness, stretch, middle, half length)]"""
    out = {}
    for seg in w['segs']:
        n, lo, hi, way = seg
        for f in (1.0, .6, .35):
            h = min(w['h'] * f, (hi - lo) / 2)
            if h < .5: continue
            for m in (min(max(w['c'], lo + h), hi - h), lo + h, hi - h, (lo + hi) / 2, min(max(w['c'] - h, lo + h), hi - h), min(max(w['c'] + h, lo + h), hi - h)): out.setdefault((n, round(m, 1), round(h, 1)), (ugly(w, seg, m, h), n, m, h))
    return sorted(out.values()) or [(9.0, 0, w['c'], .01)]
def ways(q, L):
    """the pieces of way as they go into the file, every change of lane as q['pick'] {number: (stretch, middle, half length)} says"""
    P = list(q['raw']); q['glide'] = {}; C = {}; new = []; k0 = 0          # C: number of a piece in new -> half length of its glide
    for w in q['win']:
        k = w['k']; n, m, h = q['pick'][k]; way = next(s for s in w['segs'] if s[0] == n)[3]; q['glide'][k] = (m - h, m + h)
        if n == 0: l, at, d, f = P[k]; new += P[k0:k]; C[len(new)] = h; new.append((l, max(0.0, at + m - d), m, 1)); k0 = k + 1
        elif n < 0:
            j = k - 1 + n; new += P[k0:j + 1]; C[len(new)] = h; new.append((way[-1], max(0.0, float(L.glen[way[-1]]) - (P[j + 1][2] - m)), m, 1))          # from here on beside his old way
            for i in range(-n - 1, 0, -1): new.append((way[i - 1], 0.0, P[k - 1 - i][2], 0))
            l, at, d, f = P[k]; new.append((l, max(0.0, at - (d - P[k - 1][2])), P[k - 1][2], 0)); k0 = k + 1
        else:
            new += P[k0:k]
            for i in range(1, n + 1): new.append((way[i - 1], 0.0, P[k + i][2], 0))
            l, at, d, f = P[k + n]; C[len(new)] = h; new.append((l, at + m - d, m, 1)); k0 = k + n + 1
    P = new + P[k0:]; out = []
    for k, (l, at, d, f) in enumerate(P):
        end = P[k + 1][2] if k + 1 < len(P) else 1e9; out.append((l, at, d, 1 if f else 0)); marks = []
        if f == 1: marks.append(d + C.get(k, LCD))
        elif f >= 2: marks.append(d + (f - 2) * 100)
        if k + 1 < len(P) and P[k + 1][3]: marks.append(end - (C.get(k + 1, LCD) if P[k + 1][3] == 1 else (P[k + 1][3] - 2) * 100))
        for m in sorted(marks):
            if m > out[-1][2] + .05 and m < end - .05: out.append((l, at + m - d, m, 0))
    return out
class Now(RC.Rec):
    """the vehicles as they would stand in the file, for RC's place() and film()"""
    def __init__(s, net, V, T):
        K = RC.kinds(); s.net = net; s.K = [K[k] for k in KINDS]; s.D = LCD; s.dt = DTK; s.T = T; s.set(V)
    def set(s, V):
        s.n = len(V); s.kind = np.array([q['kind'] for q in V]); s.k0 = np.r_[0, np.cumsum([len(q['kt']) for q in V])]; s.p0 = np.r_[0, np.cumsum([len(q['way']) for q in V])]; s.kt = np.concatenate([q['kt'] for q in V]); s.ks = np.concatenate([q['ks'] for q in V]); W = np.array([w for q in V for w in q['way']]); s.pl = W[:, 0].astype(np.int64); s.po = W[:, 1] * 100.0; s.ps = W[:, 2]; s.pf = W[:, 3].astype(int); s.t0 = s.kt[s.k0[:-1]]; s.t1 = s.kt[s.k0[1:] - 1]
def box(p, hl, hw):
    n = len(p['x']); return np.c_[np.zeros(n), p['x'], p['y'], p['c'], p['s'], np.full(n, hl), np.full(n, hw)]
class Crowd:
    """where everybody is every half second, buses too, to look up who is in whose way"""
    def __init__(s, R, clock):
        s.R = R; F = []; s.first = {}; n = 0; s.base = {}
        for i in range(R.n): a = int(round(R.t0[i] / DTK)); b = int(round(R.t1[i] / DTK)); k = np.arange(a, b + 1); p = R.place(i, k * DTK); K = R.K[R.kind[i]]; F.append(np.c_[np.full(len(k), i), p['x'], p['y'], p['c'], p['s'], np.full(len(k), K['hl']), np.full(len(k), K['hw']), k, p['z']]); s.base[i] = (n, a, b); n += len(k)
        s.cars = n; BU = RC.Buses(); steps = int(R.T / DTK) + 1
        for k in range(steps):
            B = BU.at(clock + k * DTK)
            if len(B): F.append(np.c_[B, np.full(len(B), k), np.zeros(len(B))])
        s.F = np.vstack(F); s.order(); s.gone = np.zeros(R.n, bool)
    def order(s): s.o = np.argsort(s.F[:, 7], kind='stable'); s.cut = np.searchsorted(s.F[s.o, 7], np.arange(int(s.F[:, 7].max()) + 2))
    def pairs(s):
        """[(step, row, row)] of all outlines that overlap; the second may be a bus"""
        out = []
        for k in range(len(s.cut) - 1):
            r = s.o[s.cut[k]:s.cut[k + 1]]
            if len(r) < 2: continue
            f = s.F[r]; H = RC.hits(f[:, :7])
            if len(H): u, v = r[H[:, 0]], r[H[:, 1]]; ok = (s.F[u, 0] >= 0) & (s.F[v, 0] >= 0) & (np.abs(s.F[u, 8] - s.F[v, 8]) < 250) | ((s.F[u, 0] < 0) != (s.F[v, 0] < 0)); out.append(np.c_[np.full(ok.sum(), k), u[ok], v[ok]])
        return np.vstack(out) if out else np.zeros((0, 3), int)
    def near(s, i, a, b, far=1500.0):
        """for vehicle i at the steps a..b: the rows of all others near it, and the number of the step"""
        n, k0, k1 = s.base[i]; rows, of = [], []
        for k in range(a, b + 1):
            e = s.F[n + k - k0]; r = s.o[s.cut[k]:s.cut[k + 1]]; f = s.F[r]; m = (np.abs(f[:, 1] - e[1]) < far) & (np.abs(f[:, 2] - e[2]) < far) & (f[:, 0] != i) & ((np.abs(f[:, 8] - e[8]) < 250) | (f[:, 0] < 0)); rows.append(r[m]); of.append(np.full(int(m.sum()), k - a))
        return s.F[np.concatenate(rows)], np.concatenate(of)
def tune(V, R, C, L, say=print, rounds=4):
    """changes of lane that brush against somebody: moved, also onto the road before or behind, or shortened until they don't"""
    for r in range(rounds):
        X = C.pairs(); F = C.F; todo = collections.Counter(); say('   round %d: %d half seconds in one place (%d with a bus)' % (r, len(X), (F[X[:, 2], 0] < 0).sum() + (F[X[:, 1], 0] < 0).sum() if len(X) else 0))
        for k, u, v in X:
            for w in (u, v):
                i = int(F[w, 0])
                if i < 0 or not V[i]['win']: continue
                m = R.driven(i, np.array([k * DTK]))[0]
                for c, (a, b) in V[i]['glide'].items():
                    if a - 6.0 <= m <= b + 9.0: todo[i, c] += 1          # (the car's tail follows 4 to 5 m behind its nose)
        better = 0
        for (i, c), n in todo.most_common():
            q = V[i]; w = next(w for w in q['win'] if w['k'] == c); A = max(min(s[1] for s in w['segs']), w['c'] - 60.0); B = min(max(s[2] for s in w['segs']), w['c'] + 60.0); ta = R.when(i, A - 2.0); tb = R.when(i, B + 6.0); ta = q['kt'][0] if ta is None else ta; tb = q['kt'][-1] if tb is None else tb; b0, k0, k1 = C.base[i]; a, b = max(k0, int(ta / DTK)), min(k1, int(tb / DTK) + 1)
            if b - a > 240: j = int(R.when(i, w['c']) / DTK); a, b = max(a, j - 120), min(b, j + 120)
            N, of = C.near(i, a, b, 1000.0)
            if not len(N): continue
            T = np.arange(a, b + 1) * DTK; one = object.__new__(Now); one.__dict__.update(R.__dict__); K = R.K[q['kind']]; one.k0 = np.array([0, len(q['kt'])]); one.kt, one.ks = q['kt'], q['ks']; one.kind = np.array([q['kind']]); one.t0, one.t1 = q['kt'][:1], q['kt'][-1:]; old = q['pick'][c]; best = None
            for z, (bad, n_, m, h) in enumerate([(ugly(w, None, old[1], old[2]),) + old] + choices(w)):
                if best is not None and bad >= best[0]: break          # nothing nicer comes any more
                q['pick'][c] = (n_, m, h); W2 = np.array(ways(q, L)); one.p0 = np.array([0, len(W2)]); one.pl = W2[:, 0].astype(np.int64); one.po = W2[:, 1] * 100.0; one.ps = W2[:, 2]; one.pf = W2[:, 3].astype(int); p = one.place(0, T); E = box(p, K['hl'], K['hw']); hit = RC.over(E[of], N[:, :7]); cost = bad + float(np.where(N[hit, 0] < 0, 3.0, 1.0).sum())
                if best is None or cost < best[0] - 1e-9: best = (cost, (n_, m, h), p)
                if z == 0: was = cost
            q['pick'][c] = best[1]; q['way'] = ways(q, L)
            if best[0] < was - .01: better += 1; F[b0 + a - k0:b0 + b - k0 + 1, 1:5] = np.c_[best[2]['x'], best[2]['y'], best[2]['c'], best[2]['s']]
        R.set(V)
        if not better: break
def leave_out(V, C, most=1.0, say=print):
    """who stands in a bus, and then the worst of those who stand in one another, until no two do so for more than so many seconds: their numbers"""
    X = C.pairs(); F = C.F; A = F[X[:, 1], 0].astype(int); B = F[X[:, 2], 0].astype(int); out = set(np.maximum(A, B)[np.minimum(A, B) < 0].tolist()); bus = len(out); P = collections.Counter(zip(np.minimum(A, B).tolist(), np.maximum(A, B).tolist())); P = {k: n * DTK for k, n in P.items() if k[0] >= 0}
    while True:
        S = collections.Counter()
        for (a, b), n in P.items():
            if a not in out and b not in out and n > most: S[a] += n; S[b] += n
        if not S: break
        out.add(max(S, key=S.get))
    say('   left out: %d in a bus, %d in another car; %d pairs touch for up to %.1f s' % (bus, len(out) - bus, sum(a not in out and b not in out for a, b in P), most)); return out
def main(label, say=print):
    tw = time.time(); L = Lanes(); N = RC.Net(); V, nsteps, clock = read(label, L, JO.Joints(N), say); rng = random.Random(int(label)); T = nsteps * DTK
    for q in V: k = thin(q['t'], q['s'], TOL); q['kt'], q['ks'] = q['t'][k], fine(q['s'][k]); q['win'] = windows(q, L); q['pick'] = {w['k']: choices(w)[0][1:] for w in q['win']}; q['way'] = ways(q, L)
    g = np.array([b - a for q in V for a, b in q['glide'].values()]); say('   length of the changes of lane: 1 in 10 under %.1f m, half %.1f m, 9 in 10 under %.1f m; %d under 8 m' % (*np.percentile(g, [10, 50, 90]), (g < 8).sum()))
    R = Now(N, V, T); C = Crowd(R, clock); say('   %.0f s' % (time.time() - tw)); tune(V, R, C, L, say); drop = leave_out(V, C, say=say); V = [q for i, q in enumerate(V) if i not in drop]; say('   %.0f s' % (time.time() - tw)); mb = save(label, V, N, nsteps, clock, rng); say('%s: %d vehicles, %d keys, %d pieces, %d left out, %.2f MB' % (label, len(V), sum(len(q['kt']) for q in V), sum(len(q['way']) for q in V), len(drop), mb)); return V
def save(label, vehs, N, nsteps, clock, rng):
    kp, pc = np.r_[0, np.cumsum([len(q['kt']) for q in vehs])], np.r_[0, np.cumsum([len(q['way']) for q in vehs])]; W = np.array([w for q in vehs for w in q['way']]); pl, po, ps, pf = W[:, 0].astype(np.int64), W[:, 1], fine(W[:, 2]), W[:, 3]; assert po.max() * 50 < 65535, 'a lane is too long for the file form'
    kt, ks = np.concatenate([np.round(q['kt'] / DTK) for q in vehs]), np.concatenate([q['ks'] for q in vehs]); nb = int(math.ceil(nsteps * DTK / BUCKET)); nx, ny = int((XMAX - XMIN) / CELL), int((YMAX - YMIN) / CELL); cells = collections.defaultdict(set); fl = []; Tend = nsteps * DTK
    for vi, q in enumerate(vehs):
        tt = np.r_[np.arange(q['kt'][0], q['kt'][-1], 2.5), q['kt'][-1]]; m = np.interp(tt, q['kt'], q['ks']); a, b = pc[vi], pc[vi + 1]; k = a + np.clip(np.searchsorted(ps[a:b], m + 1e-9, side='right') - 1, 0, None); X = N.at(pl[k], (po[k] + m - ps[k]) * 100.0); x, y = X[:, 0] / 100 + 3000, 3000 - X[:, 1] / 100
        for z in set(zip((tt // BUCKET).astype(int).tolist(), np.clip((x - XMIN) // CELL, 0, nx - 1).astype(int).tolist(), np.clip((y - YMIN) // CELL, 0, ny - 1).astype(int).tolist())): cells[z].add(vi)
        fl.append((1 if q['kt'][0] > 1.0 and well_in(x[0], y[0]) else 0) | (2 if q['kt'][-1] < Tend - 2.0 and well_in(x[-1], y[-1]) else 0))
    cs, cv = [0], []
    for bk in range(nb):
        for j in range(ny):
            for i in range(nx): c = sorted(cells.get((bk, i, j), ())); cv += c; cs.append(len(cv))
    head = dict(what='moving traffic, %s:%s + %d min, Monday 14 Dec 2026 (simulated with Eclipse SUMO, demand fitted to DfT counts) | job 30: traffic lights that change, buses of day c3 in the simulation' % (label[:2], label[2:], round(nsteps * DTK / 60)), clock=clock, seconds=nsteps * DTK, dt=DTK, vehicles=len(vehs), kinds=KINDS, cell_m=CELL, bucket_s=BUCKET, x0=XMIN, y0=YMIN, rects=[list(r) for r in RECTS], nx=nx, ny=ny, buckets=nb, lc_blend_m=LCD, pos_unit_cm=2,
                note='as ../now/traffic_1730.bin; lights_%s.bin says what every light shows at the same seconds' % label)
    mb = write(os.path.join(WORK, 'traffic_%s.bin' % label), b'BRKTVEH1', head, [('kind', 'B', [q['kind'] for q in vehs]), ('col', 'B', [rng.choices(range(8), VANW if q['kind'] >= 8 else CARW)[0] for q in vehs]), ('seed', 'B', [rng.randrange(256) for q in vehs]), ('fl', 'B', fl), ('key0', 'I', kp), ('pc0', 'I', pc), ('kt', 'H', kt), ('ks', 'f', ks), ('pl', 'H', pl), ('po', 'H', np.minimum(65535, np.round(po * 50))), ('ps', 'f', ps), ('pf', 'B', pf), ('cs', 'I', cs), ('cv', 'H', cv)])
    json.dump([q['name'] for q in vehs], open(os.path.join(WORK, 'names_%s.json' % label), 'w')); return mb
if __name__ == '__main__': main(sys.argv[1])
