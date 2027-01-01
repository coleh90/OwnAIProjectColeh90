"""l5: from the simulated hour to the game's file (job 30).   python3 l5_export.py 0800   -> work/traffic_0800.bin, work/names_0800.json

The form is that of ../now/traffic_1730.bin (scripts/t4_export.py says what stands where), the lanes are those of ../now/traffic_net.bin.  Every half second SUMO says on which lane a car is and
how far along; here the lanes between are filled in and the metres driven are worked out on our own streets.  Then three things that SUMO doesn't care about and an eye does:
  - speed: SUMO's jolts of half a second are spread over two seconds (never more than a few decimetres off); where a lane is longer here than in SUMO, or a glide to the side makes the way longer, the metres
    are spread over 10 m before and behind (retime); what lies on a straight line to TOL is left out;
  - changes of lane: SUMO jumps over in no time.  traffic_r1 can glide (its lc_blend_m either side of the change, or less if the piece of way ends before): each change gets a length that suits its speed
    and the room there is, and where it would brush against somebody it is moved or shortened until it doesn't;
  - who still stands in another car or in a bus is left out, the worst first; who stands behind a bus that waits for minutes (people would drive round it); and who passes a line at red, if there is anybody
    (l6_lights.py comes first, so that the lights are known).  Both are looked for once more in the finished file."""
import collections, json, gzip, math, os, random, struct, sys, time, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'odd')]; import l1_lines as L1, recording as RC, joints as JO
WORK = L1.WORK; DTK = .5; DTF = .1; TOL = .06; CELL, BUCKET, LCD = 250.0, 10.0, 40.0; XMIN, YMIN, XMAX, YMAX = -3000.0, -2000.0, 5000.0, 7000.0; RECTS = [(0.0, 0.0, 5000.0, 7000.0), (-3000.0, -2000.0, 2000.0, 0.0), (-1000.0, 0.0, 0.0, 1000.0)]
KINDS = ['hatch', 'mini', 'family', 'suv', 'bigsuv', 'estate', 'saloon', 'mpv', 'van', 'panelvan']; CARW = [15, 10, 21, 16, 16, 8, 8, 3]; VANW = [8, 3, 5, 6, 66, 10, 2, 0]
SIDEWAYS, SHORTEST, BEHIND, AXLES, PATIENCE, JUMP = 3.4, 5.0, 8.0, 5.0, 150.0, 5.0          # s a change of lane takes, m at least each side of its middle, m of way there should be behind a car when it appears, and must be (its rear axle needs it), s that nobody waits for longer (no light is red for so long), m that nobody may jump at once (where SUMO lost him)
fine = lambda v, q=16.0: np.round(np.asarray(v, float) * q) / q          # metres to 1/16: packs a third smaller
# lanes drawn on the one beside them, which nobody uses: L1923_1 (Hanworth roundabout) lies 1.7 m from L1923_0.  HALF: the first half on the lane beside, then over to its own
INSTEAD = {'L1923_1': 'L1923_2', ':6236753522_4_1': ':6236753522_4_2'}; HALF = {':6236753526_3_1': ':6236753526_3_2'}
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
        J = json.load(gzip.open(os.path.join(HERE, 'lanes.json.gz'))); s.names = [l[0] for l in J['lanes']]; s.i = {n: k for k, n in enumerate(s.names)}; s.glen = np.array([l[1] for l in J['lanes']]); s.slen = np.array([l[2] for l in J['lanes']]); s.real = len(s.names); f = os.path.join(WORK, 'exits.json'); more = {b: q for b, q in (json.load(open(f)) if os.path.exists(f) else {}).items() if b != 'bus' and len(q) > 5}          # new links (job 32): they get numbers behind the real lanes, which never come into the file
        for b, q in more.items(): s.i[b] = len(s.names); s.names.append(b); s.glen = np.append(s.glen, q[3]); s.slen = np.append(s.slen, q[3])
        s.k0 = s.glen / np.maximum(s.slen, 1e-6); s.n = s.real; s.full = s.glen.copy(); s.next = J['next']; s.memo = {}; s.edge = [n.rsplit('_', 1)[0] for n in s.names]; s.beside = collections.defaultdict(list)
        for n in s.names: s.beside[n.rsplit('_', 1)[0]].append(n)
        f = os.path.join(WORK, 'exits.json'); s.bent = json.load(open(f)) if os.path.exists(f) else {}; s.bent.pop('bus', None)          # the bent exits of l2_net (none for the recordings of December): {exit curve: [the ring's own curve, metres on it, metres along the exit curve where the change is, length of both]}
        for b, (a, c, q, m, onto, frm, to) in more.items(): s.next[frm] = [b] + s.next.get(frm, []); s.next[b] = [to]; assert not {a, onto} & {*L1.SHORTCUT, *INSTEAD, *HALF}, b
        for b, (a, c, q, m) in ((b, z) for b, z in s.bent.items() if len(z) == 4):
            ring = next(k for k in s.names if a in s.next.get(k, ())); s.next[ring] = [b] + [x for x in s.next[ring] if x != b]; old = next(k for k in s.names if k != ring and b in s.next.get(k, ())); s.next[old] = [x for x in s.next[old] if x != b]; s.glen[s.i[b]] = s.slen[s.i[b]] = m
        s.num = dict(s.i); s.off = collections.defaultdict(float)          # full: metres of the lane in the game; num, off: which lane is drawn for one of SUMO's, and from where on it
        for n, (off, before) in L1.SHORTCUT.items(): s.off[n] = off; s.glen[s.i[n]] -= off; s.slen[s.i[n]] -= off; s.num[before] = s.i[n]; s.off[before] = off - .2; s.glen[s.i[before]] = s.slen[s.i[before]] = .2
        for a, b in INSTEAD.items(): s.num[a] = s.i[b]; s.glen[s.i[a]] = s.glen[s.i[b]]
        for a, b in HALF.items(): s.glen[s.i[a]] = (s.full[s.i[a]] + s.full[s.i[b]]) / 2
        s.odd = {s.i[a] for a in [*s.bent, *INSTEAD, *HALF] if a in s.i}          # nobody goes over to these on the way
        s.sc = np.where(s.glen > .01, s.glen / np.maximum(s.slen, 1e-6), 1.0); s.back = collections.defaultdict(list)
        for a, L in s.next.items():
            for b in L:
                if b not in s.bent and a.lstrip('-').split('_')[0] != b.lstrip('-').split('_')[0]: s.back[b].append(a)
        s.nnext = collections.defaultdict(list); s.nback = collections.defaultdict(list)
        for a, X in s.next.items():
            for b in X:
                if a in s.i and b in s.i: s.nnext[s.i[a]].append(s.i[b]); s.nback[s.i[b]].append(s.i[a])
    def pieces(s, n, at, driven, change):
        """how the game draws a lane: [(number, metres along it, metres driven there, 0 goes on, 1 change of lane, 2.12 run together with the one before over 12 m either side)]"""
        if n in HALF: a, b = s.i[HALF[n]], s.i[n]; h, m = s.full[a] / 2, s.full[b] / 2; return [(a, at, driven, change), (b, m, driven + h - at, 1)] if at < h else [(b, at - h + m, driven, change)]
        if n not in s.bent: return [(s.num[n], at + s.off[n], driven, change)]
        a, c, q, m = s.bent[n][:4]; n = s.bent[n][4] if len(s.bent[n]) > 4 else n; return [(s.i[a], at, driven, change), (s.i[n], q, driven + c - at, 2.12)] if at < c - .5 else [(s.i[n], q + at - c, driven, change)]
    other = staticmethod(lambda e: e[1:] if e.startswith('-') else '-' + e)
    def before(s, n, need):
        """lanes that lead to n, so many metres: [(number, metres along it, metres before n)], the furthest first"""
        out = []; d = 0.0; seen = {n}; turned = lambda b, n: b.startswith(':') and not n.startswith(':') and {s.edge[s.i[a]] for a in s.back.get(b, ())} <= {s.other(s.edge[s.i[n]])}          # a curve that only turns round
        while d < need:
            N = [b for b in s.back.get(n, ()) if b not in seen and not turned(b, n)]
            if not N: break
            n = max(N, key=lambda b: s.glen[s.i[b]] if not b.startswith(':') else 5.0); seen.add(n); g = float(s.glen[s.i[n]]); use = min(g, need - d); d += use; out.append((s.num[n], g - use + s.off[n], -d))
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
def spread(P, s, t, L):
    """two or more changes of lane one directly after the other share the road, instead of each having the two or three metres that SUMO left it: if that looks better -> pieces, metres.
    Done twice: once more when the joints are mended, because a smooth way before the changes takes away the road they might have begun on"""
    P = list(P); k = 1
    while k < len(P):
        b = k
        while P[k][3] == 1 and b + 1 < len(P) and P[b + 1][3] == 1 and L.edge[P[b + 1][0]] == L.edge[P[b][0]]: b += 1
        if b > k:
            c = np.array([p[2] for p in P[k:b + 1]]); A = P[k - 1][2]; B = P[b + 1][2] if b + 1 < len(P) else float(s[-1]); j = np.clip(np.searchsorted(s, c), 3, max(3, len(s) - 4)); j0, j1 = np.minimum(j - 3, len(s) - 1), np.minimum(j + 3, len(s) - 1); w = np.maximum(2 * SHORTEST, (s[j1] - s[j0]) / np.maximum(t[j1] - t[j0], DTK) * SIDEWAYS); w = w * min(1.0, (B - A) / w.sum()); m = c.copy(); x = A
            for i in range(len(c)): m[i] = max(c[i], x + w[i] / 2); x = m[i] + w[i] / 2
            x = B
            for i in range(len(c) - 1, -1, -1): m[i] = min(m[i], x - w[i] / 2); x = m[i] - w[i] / 2
            if B - A > 4.0 and P[k - 1][0] < L.n:
                new = P[:k]; last = P[b][1] + B - P[b][2]          # lanes side by side are not equally long: what is a metre here is a little more or less there
                for i, z in enumerate(m.tolist()): (l0, a0, d0, _), (l1, a1, d1, _), (l, at, d, f) = new[-1], P[k + i - 1], P[k + i]; r = max(L.full[l], .1) / max(L.full[l0], .1); new.append((l, min(max(0.0, (a0 + z - d0) * r + at - (a1 + d - d1) * r), float(L.full[l])), z, f))
                add = new[-1][2] + last - new[-1][1] - B; new += [(l, at, d + add, f) for l, at, d, f in P[b + 1:]]; u, v = max(0, k - 5), min(len(P), b + 6); end = min(float(s[-1]), P[v][2] if v < len(P) else 1e9); look = lambda P_: sum(choices(w_)[0][0] for w_ in windows(dict(raw=[(l, at, d, f if i else 0) for i, (l, at, d, f) in enumerate(P_[u:v])], s=np.minimum(s, end), t=t), L) if k - u <= w_['k'] <= b - u)
                if look(new) < look(P): P = new; s = np.where(s <= A, s, np.where(s >= B, s + add, A + (s - A) * (B + add - A) / (B - A)))
        k = b + 1
    return P, s
def no_room(P, s, t, L, least=3.0):
    """a change of lane on a bit of road shorter than that, between two curves with no lane beside them (20 cm at Martins Heron, E 489128 N 168950): he drives from the one curve to the other, and joints.py draws how -> pieces, how many"""
    P = list(P); n = 0; k = 2
    while k < len(P) - 1:
        if P[k][3] == 1 and P[k - 1][3] == 0 == P[k + 1][3] and P[k + 1][2] - P[k - 1][2] < least and L.edge[P[k + 1][0]] != L.edge[P[k][0]]:
            a, b = max(0, k - 5), min(len(P), k + 6); end = min(float(s[-1]), P[b][2] if b < len(P) else 1e9); w = next(w for w in windows(dict(raw=[(l, at, d, f if i else 0) for i, (l, at, d, f) in enumerate(P[a:b])], s=np.minimum(s, end), t=t), L) if w['k'] == k - a)
            if max(hi - lo for _, lo, hi, _ in w['segs']) < least: P = P[:k - 1] + P[k + 1:]; n += 1; continue
        k += 1
    return P, n
def drawn(x, y): return any(a <= x <= c and b <= y <= d for a, b, c, d in RECTS)
def well_in(x, y, m=60.0): return drawn(x, y) and all(drawn(x + u, y + v) for u, v in ((m, 0), (-m, 0), (0, m), (0, -m)))
def read(label, L, J, say=print):
    """the simulated hour as vehicles: dict(name, kind, t, s: every half second, raw: pieces of way)"""
    Z = np.load(os.path.join(WORK, 'sim_%s.npz' % label)); V, I, P, C = Z['v'], Z['l'], Z['p'], Z['n']; LN = [str(x) for x in Z['lanes']]; vt = [str(x) for x in Z['vtype']]; names = [str(x) for x in Z['veh']]; nsteps = len(C); step = np.repeat(np.arange(nsteps), C); o = np.argsort(V, kind='stable'); V, I, P, step = V[o], I[o], P[o], step[o]; b0 = np.r_[0, np.flatnonzero(np.diff(V)) + 1]; b1 = np.r_[b0[1:], len(V)]
    lid = np.array([L.i[n] for n in LN]); gl = L.glen[lid]; sc = gl / np.maximum(L.slen[lid], 1e-6); edge = [L.edge[k] for k in lid]; out = []; cut = jumps = nlc = noff = nhop = 0
    for a, b in zip(b0, b1):
        v = int(V[a]); st, ll = step[a:b], I[a:b]; pp = P[a:b].astype(float) * sc[ll]; raw_ = P[a:b].astype(float); n = b - a; s = np.zeros(n); own = np.zeros(n); pieces = L.pieces(LN[ll[0]], pp[0], 0.0, 0); end = n; ch = np.flatnonzero((np.diff(ll) != 0) | (np.diff(st) != 1)) + 1; prev = 0
        for k in list(ch) + [n]:          # between two changes of lane the metres driven are simply the metres along it
            if k > prev + 1: s[prev + 1:k] = s[prev] + np.maximum.accumulate(np.maximum(0.0, pp[prev + 1:k] - pp[prev])); own[prev + 1:k] = own[prev] + np.maximum.accumulate(np.maximum(0.0, raw_[prev + 1:k] - raw_[prev]))          # own: SUMO's metres
            if k == n: break
            if st[k] != st[k - 1] + 1: end = k; cut += 1; break
            na, nb = LN[ll[k - 1]], LN[ll[k]]; rest = max(0.0, gl[ll[k - 1]] - pp[k - 1]); prev = k
            if edge[ll[k]] == edge[ll[k - 1]] and raw_[k] >= raw_[k - 1] - 12:
                own[k] = own[k - 1] + max(0.0, raw_[k] - raw_[k - 1]); s[k] = s[k - 1] + (own[k] - own[k - 1]) * sc[ll[k - 1]]          # (until the change he drives on the old lane, which may be longer or shorter)
                while pieces[-1][2] > s[k]: pieces.pop()          # (the second half of a lane drawn in two halves, where he never came)
                pieces += L.pieces(LN[ll[k]], pp[k], s[k], 1); nlc += 1; continue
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
            acc = s[k - 1]; own[k] = own[k - 1] + max(0.0, gl[ll[k - 1]] - pp[k - 1]) / max(sc[ll[k - 1]], 1e-6) + sum(float(L.slen[L.i[q]]) for q in p[:-1]) + raw_[k]
            if side and side[0] == 'before': z = L.i[side[1]]; at = pp[k - 1] * L.glen[z] / max(gl[ll[k - 1]], .01); pieces += L.pieces(side[1], at, acc, 1); nlc += 1; rest = max(0.0, float(L.glen[z]) - at)
            acc += rest
            for q in p[:-1]: pieces += L.pieces(q, 0.0, acc, 0); acc += L.glen[L.i[q]]
            pieces += L.pieces(p[-1], 0.0, acc, 0); s[k] = acc + pp[k] * L.glen[L.i[p[-1]]] / max(gl[ll[k]], .01)
            if side and side[0] == 'after': pieces += L.pieces(nb, pp[k], s[k], 1); nlc += 1
        if end < 4: continue
        t = (st[:end] + 1.0) * DTK; s, own = s[:end], own[:end]          # where SUMO has moved him in a step is where he is at its end; the lights change at its beginning
        if s[-1] - s[0] < .5 and end < 40: continue
        p0 = pp[0]
        if st[0] == 0:          # he is there from the beginning: half a second before SUMO's first word he was that much further back
            g = min(s[1] - s[0], pp[0]) if t[1] - t[0] == DTK and LN[ll[0]] not in L.bent and LN[ll[0]] not in HALF else 0.0
            t = np.r_[0.0, t]; s = np.r_[0.0, s + g]; own = np.r_[0.0, own + g]; pieces = [(l, at - (0 if i else g), m + (g if i else 0), f) for i, (l, at, m, f) in enumerate(pieces)]; p0 -= g
        have = p0
        if p0 < BEHIND: B, d = L.before(L.names[pieces[0][0]], BEHIND - p0); up = d + p0; have = up if B else p0; more = [(l, at, m + up - p0, 0) for l, at, m in B] if B else []; s = s + (up if B else 0.0); pieces = more + [(l, at if i or not B else 0.0, m + up if i else up - p0, f) for i, (l, at, m, f) in enumerate(pieces)] if B else pieces
        k = int(np.searchsorted(s - s[0], AXLES - have)) if have < AXLES else 0
        if 0 < k < len(s) - 6: t, s, own = t[k:], s[k:], own[k:]          # at the edge of the town, where no lane leads to his: he appears when his rear wheels are on it too
        pieces, s = spread(pieces, s, t, L); pieces, s, off = off_folds(pieces, s, L, J); noff += off; pieces, off = no_room(pieces, s, t, L); nhop += off; pieces, s, X, Y = J.mend(pieces, s); s = np.maximum.accumulate(np.interp(s, X, Y)); pieces, s = spread(pieces, s, t, L); s0 = min(0.0, float(s[0])); s = s - s0; pieces = [(l, at, m - s0 if m > 0 else m, f) for l, at, m, f in pieces] if s0 else pieces
        raw = [q for q in pieces if q[2] <= s[-1] + 1e-6]; out.append(dict(name=names[v], kind=KINDS.index(vt[v]) if vt[v] in KINDS else 0, t=t, s=s, own=own, raw=raw, pick={}))
    say('   %d vehicles, %d changes of lane (%d moved off a fold, %d where there is no room), %d records cut (%d of them jumps); %d joints of lanes looked at, %d of the %d kinds are folded or beside each other, %d times mended, %d of them with a smooth way' % (len(out), nlc, noff, nhop, cut, jumps, J.count['joints'], J.count['bad'], len(J.memo), J.count['mended'], J.count['ways'])); return out, nsteps, float(Z['t0'])
def windows(q, L, reach=3):
    """for every change of lane: dict(k: number of the piece, c: where SUMO changed, h: half the length that suits the speed, v, segs: the stretches where both lanes run side by side).
    A stretch is (n, from, to, lanes): n = 0 the road where SUMO changed, -1, -2 .. the pieces of way before it, 1, 2 .. behind it, as long as the lane beside leads there; lanes: what is driven on instead"""
    P = q['raw']; K = [k for k in range(1, len(P)) if P[k][3] == 1]; out = []; own = {}
    for j in range(len(P)): own[j] = min(K, key=lambda k: abs(k - .5 - j)) if K else None
    half = lambda j: (P[j][3] - 2) * 100.0 if 2 <= P[j][3] < 4 else 0.0; till = lambda j: P[j][2] - half(j) if P[j][3] != 1 else (P[j - 1][2] + P[j][2]) / 2; since = lambda j: P[j][2] + half(j) if P[j][3] != 1 or j == 0 else (P[j][2] + P[j + 1][2]) / 2          # where the room before piece j ends and that behind its beginning begins: a mended joint keeps its own glide, two changes of lane share
    for k in K:
        c = P[k][2]; lo = min(c, P[0][2] if k == 1 else since(k - 1)); end = lambda j: q['s'][-1] if j + 1 >= len(P) else max(P[j][2], till(j + 1)); j = int(np.searchsorted(q['s'], c)); a, b = max(0, j - 3), min(len(q['s']) - 1, j + 3); v = (q['s'][b] - q['s'][a]) / max(q['t'][b] - q['t'][a], DTK); S = [(0, lo, end(k), [])]
        b_, j, n, way = P[k][0], k - 1, 0, []
        while n < reach and j >= 1 and P[j][3] == 0 and P[j][1] < .05 and own[j - 1] == k and P[j - 1][3] < 2:
            side = [x for x in L.nback[b_] if L.edge[x] == L.edge[P[j - 1][0]] and x != P[j - 1][0] and x not in L.odd]
            if not side: break
            n += 1; b_ = side[0]; way = way + [b_]; S.append((-n, P[0][2] if j == 1 else min(P[j][2], since(j - 1)), P[j][2], way)); j -= 1
        a_, j, n, way = P[k - 1][0], k + 1, 0, []
        while n < reach and j < len(P) and P[j][3] == 0 and own[j] == k and a_ not in L.odd:
            side = [x for x in L.nnext[a_] if L.edge[x] == L.edge[P[j][0]] and x != P[j][0] and x not in L.odd]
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
def redraw(P, end, picks, L):
    """the way with every change of lane where picks says: {number of the piece: (stretch as in windows(), middle in metres driven, half length)}.
    A lane beside is a little longer or shorter: what is driven on it is stretched, so the metres change too -> pieces, metres before X, metres now Y, {number: metres now in the middle of the change}"""
    E = [p[2] for p in P[1:]] + [end]; S = [[(p[2], p[0], p[2], p[1])] for p in P]; mark = {}          # S: for every piece the lanes it is driven on: [(from, lane, metres driven at one point of it, metres along it there)]
    def paint(j, a, b, lane, x=None, p=None):
        L_ = S[j]; keep = next((q for q in reversed(L_) if q[0] <= b), L_[0]); x, p = (P[j][2], P[j][1] * max(L.full[lane], .01) / max(L.full[P[j][0]], .01)) if x is None else (x, p); S[j] = [q for q in L_ if q[0] < a] + [(max(a, P[j][2]), lane, x, p)] + ([(b,) + keep[1:]] if b < E[j] - 1e-9 else []) + [q for q in L_ if q[0] > b]
    for k, (n, way, m, h) in picks.items():
        c, old, new = P[k][2], P[k - 1][0], P[k][0]; was = (c, P[k - 1][1] + c - P[k - 1][2]); will = (c, P[k][1])          # where he is at c on the lane before and on the one after
        if n == 0:
            if m > c + 1e-6: paint(k, c, m, old, *was)
            elif m < c - 1e-6: paint(k - 1, m, c, new, *will)
            mark[k if m > c - 1e-6 else k - 1, round(m, 6) if abs(m - c) > 1e-6 else round(c, 6), new] = k
        elif n < 0:
            j = k - 1 + n; paint(j, m, E[j], way[-1]); mark[j, round(m, 6), way[-1]] = k
            for i in range(-n - 1, 0, -1): paint(k - 1 - i, P[k - 1 - i][2], E[k - 1 - i], way[i - 1])
            paint(k - 1, P[k - 1][2], c, new, *will)
        else:
            paint(k, c, E[k], old, *was)
            for i in range(1, n): paint(k + i, P[k + i][2], E[k + i], way[i - 1])
            paint(k + n, P[k + n][2], m, way[n - 1]); mark[k + n, round(m, 6), P[k + n][0]] = k
    out = []; X, Y = [], []; y = P[0][2]; where = {}
    for j, (l, a0, d, f) in enumerate(P):
        for i, (x, lane, xa, pa) in enumerate(S[j]):
            x1 = S[j][i + 1][0] if i + 1 < len(S[j]) else E[j]; k = mark.get((j, round(x, 6), lane)); z = 1.0 if lane == l else max(L.full[lane], .01) / max(L.full[l], .01); p0 = min(max(0.0, pa + (x - xa) * z), L.full[lane]) if lane < L.n else pa + x - xa; flag = 1 if k is not None else f if i == 0 and f != 1 else 0
            if x1 - x < 1e-9 and flag != 1: continue
            if k is not None: where[k] = y
            X.append(x); Y.append(y); goes_on = out and flag == 0 and out[-1][0] == lane and abs(out[-1][1] + y - out[-1][2] - p0) < .05
            if not goes_on: out.append((lane, p0, y, flag, k))
            y += (x1 - x) * z
    X.append(end); Y.append(y); return out, X, Y, where
def off_folds(P, s, L, J, reach=6):
    """a change of lane that SUMO made where the lanes fold back on themselves goes to a plain stretch behind it or before it (he follows the lane beside until there) -> pieces, metres, how many"""
    done = 0; k = 1
    while k < len(P):
        if P[k][3] != 1: k += 1; continue
        a, b = k - 1, k
        while a > 0 and P[a][3] == 0 and P[a][2] > P[k][2] - 45.0: a -= 1
        while b + 1 < len(P) and P[b + 1][3] == 0 and P[b + 1][2] < P[k][2] + 45.0: b += 1
        Q = P[a:b + 1]; kk = k - a; end = P[b + 1][2] if b + 1 < len(P) else float(s[-1]) + 1.0
        def cost(pick):
            W, X, Y, where = redraw(Q, end, {kk: pick}, L); i = next(i for i, p in enumerate(W) if p[3] == 1 and p[4] == kk); m = W[i][2]; bad = 0.0
            for lo, hi in ((0, i - 1), (i, len(W) - 1)):
                for j in range(lo + 1, hi + 1):
                    if W[j][3] == 0 and abs(W[j][2] - m) < 14.0 and J.folded(W[lo:hi + 1], j - lo): bad += 1.0 - abs(W[j][2] - m) / 28.0
            return bad
        was = cost((0, [], P[k][2], 0.0))
        if was:
            w = windows(dict(raw=[(l, at, d, f if i != 0 else 0) for i, (l, at, d, f) in enumerate(Q)], s=np.minimum(s, end), t=np.arange(len(s)) * DTK), L, reach); w = next(z for z in w if z['k'] == kk); best = (was, None)
            for n, lo, hi, way in w['segs']:
                for m in ((lo + hi) / 2, lo + 2.5, hi - 2.5):
                    if lo + 2.4 <= m <= hi - 2.4:
                        v = cost((n, way, m, 0.0)) + .004 * abs(m - P[k][2])
                        if v < best[0] - .2: best = (v, (n, way, m, 0.0))
            if best[1]:
                W, X, Y, where = redraw(Q, end, {kk: best[1]}, L); add = Y[-1] - end; W = [Q[0]] + [(l, at, d, f) for l, at, d, f, _ in W[1:]]; P = P[:a] + W + [(l, at, d + add, f) for l, at, d, f in P[b + 1:]]; s = np.where(s <= X[0], s, np.where(s >= end, s + add, np.interp(s, X, Y))); done += 1; k = a + next(i for i, p in enumerate(W) if p[3] == 1 and abs(p[2] - where[kk]) < 1e-6)
        k += 1
    return P, s, done
def ways(q, L):
    """the pieces of way as they go into the file, every change of lane as q['pick'] {number: (stretch, middle, half length)} says; q['glide'] and q['ks'] (metres driven) with them"""
    seg = {w['k']: {z[0]: z[3] for z in w['segs']} for w in q['win']}; P, X, Y, where = redraw(q['raw'], q['end'], {k: (n, seg[k][n], m, h) for k, (n, m, h) in q['pick'].items()}, L); q['ks'] = fine(np.interp(q['ks0'], X, Y)); q['XY'] = np.array(X), np.array(Y); q['glide'] = {k: (y - q['pick'][k][2], y + q['pick'][k][2]) for k, y in where.items()}; out = []
    for k, (l, at, d, f, c) in enumerate(P):
        end = P[k + 1][2] if k + 1 < len(P) else 1e9; out.append((l, at, d, 1 if f and f != 4 else 0)); marks = []
        half = lambda p: q['pick'][p[4]][2] if p[3] == 1 else (p[3] - 2) * 100 if 2 <= p[3] < 4 else None
        if half(P[k]) is not None: marks.append(d + half(P[k]))
        if k + 1 < len(P) and half(P[k + 1]) is not None: marks.append(end - half(P[k + 1]))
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
        s.R = R; s.first = {}; n = 0; s.base = {}; A = np.round(R.t0 / DTK).astype(int); E = np.round(R.t1 / DTK).astype(int); BU = RC.Buses(); steps = int(R.T / DTK) + 1; B = [BU.at(clock + k * DTK) for k in range(steps)]
        s.F = np.empty((int((E - A + 1).sum()) + sum(len(b) for b in B), 9), np.float32)          # one place for all, and half as fine as Python's own numbers (0.03 cm): a full evening hour needed more than 5 GB before
        for i in range(R.n):
            a, b = int(A[i]), int(E[i]); k = np.arange(a, b + 1); p = R.place(i, k * DTK); K = R.K[R.kind[i]]; f = s.F[n:n + len(k)]; f[:, 0] = i; f[:, 1] = p['x']; f[:, 2] = p['y']; f[:, 3] = p['c']; f[:, 4] = p['s']; f[:, 5] = K['hl']; f[:, 6] = K['hw']; f[:, 7] = k; f[:, 8] = p['z']; s.base[i] = (n, a, b); n += len(k)
        s.cars = n
        for k, b in enumerate(B):
            if len(b): f = s.F[n:n + len(b)]; f[:, :7] = b; f[:, 7] = k; f[:, 8] = 0; n += len(b)
        s.order(); s.gone = np.zeros(R.n, bool)
    def order(s): s.o = np.argsort(s.F[:, 7], kind='stable'); c = np.bincount(s.F[:, 7].astype(np.int64)); s.cut = np.r_[0, np.cumsum(c)]; s.o = s.o.astype(np.int32)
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
def stops(L):
    """the stop lines of the lights: {number of the lane: metres along it}"""
    f = os.path.join(WORK, 'groups.json'); return {L.i[l]: float(a[0] * L.k0[L.i[l]]) for g in json.load(open(f))['groups'] for l, a in g['lanes'].items()} if os.path.exists(f) else {}
def retime(V, R, L, even=True, width=10):
    """SUMO's metres (own) are not ours: a lane of 4.4 m there has 7.5 m here, and the car would shoot forward; a short glide to the side or a kink makes the way longer than the metres that count; a smooth way counts
    more than it has.  So the metres that the car's middle really drives are spread evenly over those SUMO gave it, width m before and behind; only at a stop line it is where SUMO says.  even: a moment every half second"""
    S = stops(L); off = []
    for i, q in enumerate(V):
        K = R.K[q['kind']]; X, Y = q['XY']; f = np.interp(q['s'], X, Y); own = q['own']; m = np.arange(f[0], f[-1] + 1.0, .5); sf = m - (K['nose'] - K['f']) / 100.0; F, B = R.path(i, sf)[0], R.path(i, sf - K['wb'] / 100.0)[0]; M = B - (F - B) * K['r'] / K['wb']; far = np.hypot(*np.diff(M[:, :2], axis=0).T) / 100.0; q['jump'] = float(far.max()) if len(far) else 0.0; A = np.r_[0.0, np.cumsum(far)] + 1e-6 * np.arange(len(m))
        a = np.interp(f, m, A); g = np.arange(own[0] - width, own[-1] + width + 1.0, 1.0); C = np.where(g < own[0], a[0] + g - own[0], np.where(g > own[-1], a[-1] + g - own[-1], np.interp(g, own + 1e-7 * np.arange(len(own)), a))); D = np.r_[0.0, np.cumsum(C)]; n = len(g); lo, hi = np.maximum(0, np.arange(n) - width), np.minimum(n, np.arange(n) + width + 1); k = np.minimum(np.arange(n) - lo, hi - 1 - np.arange(n)); lo, hi = np.arange(n) - k, np.arange(n) + k + 1; E = (D[hi] - D[lo]) / (hi - lo); b = np.ones(n)
        for j, (l, at, d, z) in enumerate(q['way']):
            if l in S and at - .5 <= S[l] <= at + (q['way'][j + 1][2] if j + 1 < len(q['way']) else f[-1]) - d + .5: b = np.minimum(b, np.clip((np.abs(g - np.interp(d + S[l] - at, f, own)) - 2.0) / 10.0, 0.0, 1.0))
        W = np.interp(own, g, C + (E - C) * b); W = np.maximum.accumulate(smooth(W) if even else W); W = W + a[0] - W[0]; off.append(np.abs(W - a).max()); t = q['t']; t2 = np.unique(np.round(np.r_[t, np.arange(t[0], t[-1], DTF)], 3)); w = np.interp(t2, t, W); s = np.where(w <= A[-1], np.interp(w, A, m), m[-1] + w - A[-1]); s = np.maximum.accumulate(np.interp(s, Y, X))          # as fine as the file's clock: where the metres pass unevenly half a second is too long
        k = np.searchsorted(t2, t); far = np.abs(s - np.interp(t2, t, s[k])) > .03; keep = np.zeros(len(t2), bool); keep[k] = True; j = np.searchsorted(t, t2[far], side='right') - 1
        for u in np.unique(j): keep[k[u]:k[min(u + 1, len(k) - 1)] + 1] = True
        q['t'], q['s'] = t2[keep], s[keep]
    return np.array(off)
def when(q, m):
    """the second at which he has driven so many metres (metres before any change of lane was moved)"""
    k = int(np.searchsorted(q['ks0'], m)); return q['kt'][0] if k == 0 else q['kt'][-1] if k >= len(q['kt']) else float(np.interp(m, q['ks0'][k - 1:k + 1], q['kt'][k - 1:k + 1])) if q['ks0'][k] > q['ks0'][k - 1] else q['kt'][k]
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
            q = V[i]; w = next(w for w in q['win'] if w['k'] == c); A = max(min(s[1] for s in w['segs']), w['c'] - 60.0); B = min(max(s[2] for s in w['segs']), w['c'] + 60.0); ta, tb, tc = when(q, A - 2.0), when(q, B + 6.0), when(q, w['c']); b0, k0, k1 = C.base[i]; a, b = max(k0, int(ta / DTK)), min(k1, int(tb / DTK) + 1)
            if b - a > 240: j = int(tc / DTK); a, b = max(a, j - 120), min(b, j + 120)
            N, of = C.near(i, a, b, 1000.0)
            if not len(N): continue
            T = np.arange(a, b + 1) * DTK; one = object.__new__(Now); one.__dict__.update(R.__dict__); K = R.K[q['kind']]; one.k0 = np.array([0, len(q['kt'])]); one.kt = q['kt']; one.kind = np.array([q['kind']]); one.t0, one.t1 = q['kt'][:1], q['kt'][-1:]; old = q['pick'][c]; best = None
            for z, (bad, n_, m, h) in enumerate([(ugly(w, None, old[1], old[2]),) + old] + choices(w)):
                if best is not None and bad >= best[0]: break          # nothing nicer comes any more
                q['pick'][c] = (n_, m, h); W2 = np.array(ways(q, L)); one.ks = q['ks']; one.p0 = np.array([0, len(W2)]); one.pl = W2[:, 0].astype(np.int64); one.po = W2[:, 1] * 100.0; one.ps = W2[:, 2]; one.pf = W2[:, 3].astype(int); p = one.place(0, T); E = box(p, K['hl'], K['hw']); hit = RC.over(E[of], N[:, :7]); cost = bad + float(np.where(N[hit, 0] < 0, 3.0, 1.0).sum())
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
def first(V, N, T, L, even=True, say=print):
    """every car with its ways as they look nicest by themselves, and in its own time"""
    for q in V: q['kt'], q['ks0'], q['end'] = q['t'], q['s'], max(float(q['s'][-1]), q['raw'][-1][2]) + 1.0; q['win'] = windows(q, L); q['pick'] = {w['k']: choices(w)[0][1:] for w in q['win']}; q['way'] = ways(q, L)
    R = Now(N, V, T); off = retime(V, R, L, even); say('   metres spread: half of the cars are nowhere more than %.1f m from where SUMO had them, 99 in 100 not more than %.1f m' % (*np.percentile(off, [50, 99]),))
    for q in V: k = thin(q['t'], q['s'], TOL); q['kt'], q['ks0'] = q['t'][k], q['s'][k]; q['end'] = max(q['end'], float(q['s'][-1]) + 1.0); q['way'] = ways(q, L)
    R.set(V); return R
def main(label, say=print):
    tw = time.time(); L = Lanes(); N = RC.Net(); V, nsteps, clock = read(label, L, JO.Joints(N), say); T = nsteps * DTK; n = len(V); V = [q for q in V if np.diff(np.r_[q['t'][0], q['t'][1:][np.diff(q['s']) > .02], q['t'][-1]]).max() < PATIENCE]; say('   %d stood for more than %.0f s behind a bus: left out' % (n - len(V), PATIENCE))
    R = first(V, N, T, L, say=say); n = len(V); V = [q for q in V if q['jump'] < JUMP]; R.set(V); say('   %d jumped more than %.0f m: left out' % (n - len(V), JUMP)); g = np.array([b - a for q in V for a, b in q['glide'].values()]); say('   length of the changes of lane: 1 in 10 under %.1f m, half %.1f m, 9 in 10 under %.1f m; %d under 8 m' % (*np.percentile(g, [10, 50, 90]), (g < 8).sum()))
    C = Crowd(R, clock); say('   %.0f s' % (time.time() - tw)); tune(V, R, C, L, say); drop = leave_out(V, C, say=say); V = [q for i, q in enumerate(V) if i not in drop]; say('   %.0f s' % (time.time() - tw)); mb = save(label, V, N, nsteps, clock, random.Random(int(label))); red = at_red(label, N); two = touching(label, red)
    if red or two: V = [q for i, q in enumerate(V) if i not in red | two]; mb = save(label, V, N, nsteps, clock, random.Random(int(label)))
    R.set(V); rk, _ = ranks(R); mb = save(label, V, N, nsteps, clock, random.Random(int(label)), rank=rk)
    say('%s: %d vehicles, %d keys, %d pieces, %d left out, %d more who passed a line at red and %d who still stood in somebody, %.2f MB' % (label, len(V), sum(len(q['kt']) for q in V), sum(len(q['way']) for q in V), len(drop), len(red), len(two), mb)); return V
def at_red(label, N):
    """who passes a line at red or at red with amber in the file just written"""
    import check_lights as CL
    f = os.path.join(WORK, 'lights_%s.bin' % label)
    if not os.path.exists(f): return set()
    S = CL.Shown(f); return {i for tc, g, i, v in CL.follow(RC.Rec(os.path.join(WORK, 'traffic_%s.bin' % label), N), S)[0] if int(S.state(g, [tc])[0]) in (CL.RED, CL.READY)}
def touching(label, gone=(), most=1.0):
    """who stands in a bus, or in another car for more than so many seconds, in the file just written: on the net of December, or on the smoother one of job 29, where some lanes lie up to 60 cm elsewhere"""
    out = set(gone); B = RC.Buses(); f = os.path.join(WORK, 'traffic_%s.bin' % label); far = os.path.join(HERE, '..', 'odd', 'traffic_net_r2.bin')
    for net in [None] + [far] * os.path.exists(far):
        R = RC.Rec(f, RC.Net(net)); P = collections.Counter()
        for u in np.arange(0.0, R.T, 120.0):
            F, T = RC.film(R, u, min(R.T, u + 120.0) - DTK, DTK); F = F[np.argsort(F[:, 1], kind='stable')]; cut = np.searchsorted(F[:, 1], np.arange(len(T) + 1))
            for k, t in enumerate(T):
                g = F[cut[k]:cut[k + 1]]; b = B.at(R.clock + float(t)); X = np.vstack([g[:, [0, 2, 3, 5, 6, 7, 8]], b]) if len(b) else g[:, [0, 2, 3, 5, 6, 7, 8]]
                for i, j in RC.hits(X):
                    a, b_ = int(X[i, 0]), int(X[j, 0])
                    if a < 0 and b_ < 0 or a >= 0 and b_ >= 0 and abs(g[i, 4] - g[j, 4]) > 250: continue
                    P[min(a, b_), max(a, b_)] += DTK
        out |= {b for (a, b), n in P.items() if a < 0}
        while True:
            S = collections.Counter()
            for (a, b), n in P.items():
                if n > most and a not in out and b not in out: S[a] += n; S[b] += n
            if not S: break
            out.add(max(S, key=S.get))
    return out - set(gone)
def _rows(R, step=10.0):
    """who stands behind whom, the head of each row first, every step seconds; and how often each car was where (square of 500 m, ten minutes)"""
    from scipy.spatial import cKDTree
    out = []; W = collections.Counter()
    for a in np.arange(0.0, R.T - 1.5, 120.0):
        b = min(R.T - 1.5, a + 120.0); F, TT = RC.film(R, a, b - .01, step); G, _ = RC.film(R, a + .5, b + .49, step); go = {(int(f[0]), int(f[1])): f[9] for f in G}; F = F[np.argsort(F[:, 1], kind='stable')]; cut = np.searchsorted(F[:, 1], np.arange(len(TT) + 1))
        for i, x, y in zip(F[:, 0].astype(int).tolist(), (F[:, 2] // 50000).astype(int).tolist(), (F[:, 3] // 50000).astype(int).tolist()): W[i, (x, y, int(a // 600))] += 1
        for k in range(len(TT)):
            f = F[cut[k]:cut[k + 1]]; f = f[np.array([abs(go.get((int(z[0]), int(z[1])), 1e9) - z[9]) < .15 for z in f], bool)] if len(f) else f
            if len(f) < 2: continue
            nxt = {}
            for i, j in cKDTree(f[:, 2:4]).query_pairs(1500.0):
                for m, n in ((i, j), (j, i)):          # n directly behind m?
                    if f[m, 5] * f[n, 5] + f[m, 6] * f[n, 6] < .8 or abs(f[m, 4] - f[n, 4]) > 250: continue
                    dx, dy = f[n, 2] - f[m, 2], f[n, 3] - f[m, 3]; al = -(dx * f[m, 5] + dy * f[m, 6]) - f[m, 7] - f[n, 7]; la = abs(dy * f[m, 5] - dx * f[m, 6])
                    if -50 < al < 700 and la < 160 and (m not in nxt or al < nxt[m][0]): nxt[m] = (al, n)
            has = {n for _, n in nxt.values()}
            for m in nxt:
                if m in has: continue
                Q = [m]
                while Q[-1] in nxt and nxt[Q[-1]][1] not in Q: Q.append(nxt[Q[-1]][1])
                out.append([int(f[i, 0]) for i in Q])
    return out, W
def ranks(R, seed=1, fair=1.0, upto=.6):
    """0 to 255 for every car: who hides all cars with a rank under 51 leaves out a fifth of them.  They are taken out one by one, always the one that makes the fewest holes in queues (a hole: he is gone and somebody still stands behind him)
    and on whose roads the fewest are missing so far; fair says how much the second counts against the first"""
    import scipy.sparse as sp
    ROW, W = _rows(R); n = R.n; cells = {}; I, J, V = [], [], []
    for (i, c), w in W.items(): I.append(i); J.append(cells.setdefault(c, len(cells))); V.append(w)
    M = sp.csr_matrix((V, (I, J)), shape=(n, len(cells)), dtype=float); tot = np.asarray(M.sum(0)).ravel() + 20.0; gone = np.zeros(len(cells)); out = np.zeros(n, bool); D = np.zeros(n); of = collections.defaultdict(list); tail = [len(r) - 1 for r in ROW]; lot = np.random.default_rng(seed).random(n) * .01; O = []
    for q, r in enumerate(ROW):
        for z, i in enumerate(r): of[i].append((q, z)); D[i] += z < len(r) - 1          # D: so many holes more if he goes
    def last(q):
        """the next one before the last of a row, and how many holes there are between them"""
        r = ROW[q]; z = tail[q] - 1
        while z >= 0 and out[r[z]]: z -= 1
        return z, tail[q] - z - 1
    for k in range(int(n * upto)):
        s = D + 2 * fair * (M @ (gone / tot - k / n)) + lot; s[out] = 1e9; i = int(np.argmin(s))
        for q, z in of[i]:
            if z > tail[q]: continue
            r = ROW[q]; z0, holes = last(q); out[i] = True
            if z == tail[q]:
                tail[q] = z0
                if z0 >= 0: D[r[z0]] -= 1 + last(q)[1]          # now he is the last one
            else: D[r[tail[q]]] -= last(q)[1] - holes
            out[i] = False
        out[i] = True; O.append(i); a, b = M.indptr[i], M.indptr[i + 1]; gone[M.indices[a:b]] += M.data[a:b]
    rest = np.nonzero(~out)[0]; O += rest[np.argsort(D[rest] + lot[rest], kind='stable')].tolist(); rk = np.empty(n, int); rk[O] = np.arange(n) * 256 // n; return rk, ROW
def save(label, vehs, N, nsteps, clock, rng, path=None, rank=None, **more):
    """writes the file; path and more (other words for its head) are for ../odd/mend.py"""
    kp, pc = np.r_[0, np.cumsum([len(q['kt']) for q in vehs])], np.r_[0, np.cumsum([len(q['way']) for q in vehs])]; W = np.array([w for q in vehs for w in q['way']]); pl, po, ps, pf = W[:, 0].astype(np.int64), W[:, 1], fine(W[:, 2], 32.0), W[:, 3]; assert po.max() * 50 < 65535, 'a lane is too long for the file form'
    kt, ks = np.concatenate([np.round(q['kt'] / DTF) for q in vehs]), np.concatenate([q['ks'] for q in vehs]); nb = int(math.ceil(nsteps * DTK / BUCKET)); nx, ny = int((XMAX - XMIN) / CELL), int((YMAX - YMIN) / CELL); cells = collections.defaultdict(set); fl = []; Tend = nsteps * DTK
    for vi, q in enumerate(vehs):
        tt = np.r_[np.arange(q['kt'][0], q['kt'][-1], 2.5), q['kt'][-1]]; m = np.interp(tt, q['kt'], q['ks']); a, b = pc[vi], pc[vi + 1]; k = a + np.clip(np.searchsorted(ps[a:b], m + 1e-9, side='right') - 1, 0, None); X = N.at(pl[k], (po[k] + m - ps[k]) * 100.0); x, y = X[:, 0] / 100 + 3000, 3000 - X[:, 1] / 100
        for z in set(zip((tt // BUCKET).astype(int).tolist(), np.clip((x - XMIN) // CELL, 0, nx - 1).astype(int).tolist(), np.clip((y - YMIN) // CELL, 0, ny - 1).astype(int).tolist())): cells[z].add(vi)
        fl.append((1 if q['kt'][0] > 1.0 and well_in(x[0], y[0]) else 0) | (2 if q['kt'][-1] < Tend - 2.0 and well_in(x[-1], y[-1]) else 0))
    cs, cv = [0], []
    for bk in range(nb):
        for j in range(ny):
            for i in range(nx): c = sorted(cells.get((bk, i, j), ())); cv += c; cs.append(len(cv))
    head = dict(what='moving traffic, %s:%s + %d min, Monday 14 Dec 2026 (simulated with Eclipse SUMO, demand fitted to DfT counts) | job 30: traffic lights that change, buses of day c3 in the simulation' % (label[:2], label[2:], round(nsteps * DTK / 60)), clock=clock, seconds=nsteps * DTK, dt=DTF, vehicles=len(vehs), kinds=KINDS, cell_m=CELL, bucket_s=BUCKET, x0=XMIN, y0=YMIN, rects=[list(r) for r in RECTS], nx=nx, ny=ny, buckets=nb, lc_blend_m=LCD, pos_unit_cm=2,
                note='as ../now/traffic_1730.bin; lights_%s.bin says what every light shows at the same seconds' % label)
    mb = write(path or os.path.join(WORK, 'traffic_%s.bin' % label), b'BRKTVEH1', dict(head, **more), [('kind', 'B', [q['kind'] for q in vehs]), ('col', 'B', [q['col'] if 'col' in q else rng.choices(range(8), VANW if q['kind'] >= 8 else CARW)[0] for q in vehs]), ('seed', 'B', [q['seed'] if 'seed' in q else rng.randrange(256) for q in vehs]), ('fl', 'B', fl)] + ([('rank', 'B', rank)] if rank is not None else []) + [('key0', 'I', kp), ('pc0', 'I', pc), ('kt', 'H', kt), ('ks', 'f', ks), ('pl', 'H', pl), ('po', 'H', np.minimum(65535, np.round(po * 50))), ('ps', 'f', ps), ('pf', 'B', pf), ('cs', 'I', cs), ('cv', 'H', cv)])
    if not path: json.dump([q['name'] for q in vehs], open(os.path.join(WORK, 'names_%s.json' % label), 'w'))
    return mb
def again(path, fair=.6):
    """new ranks for a finished file, after cars were left out of it (thin_out.py)"""
    R = RC.Rec(path, RC.Net()); rk, _ = ranks(R, fair=fair); head, A = RC.read(path); A['rank'] = np.asarray(rk); L = head.pop('arrays'); mb = write(path, b'BRKTVEH1', head, [(n, c, A[n]) for n, c, _ in L]); print('%s: new ranks for %d cars, %.2f MB' % (os.path.basename(path), R.n, mb))
if __name__ == '__main__': again(sys.argv[2], *map(float, sys.argv[3:4])) if sys.argv[1] == 'ranks' else main(sys.argv[1])
