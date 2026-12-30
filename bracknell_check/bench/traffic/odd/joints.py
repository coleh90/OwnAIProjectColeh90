"""Faults in the road net's own lines, mended in the recording (jobs 29 and 30): the net file stays as it is.

Where two junctions lie close together the lanes of traffic_net.bin fold back on themselves (a car drives three metres on, turns on the spot, comes back and turns again), or a curve begins a few metres beside the end
of the lane before it (the car jumps sideways).  Joints(net).mend(pieces, s) takes a vehicle's way, looks at every joint of its lanes as a car with two axles would drive over it, and where it turns by more than
WORST degrees in a metre it looks for a better way:
  - one of the 9,792 smooth ways that lie in traffic_net.bin already (lanes 38061 to 47852, made for the recordings of December): where each begins and ends on the lanes stands in known_ways.npz
    (python3 joints.py makes it); up to three of them one after another;
  - or from a point s1 shortly before the joint straight to a point s2 behind it, the two lines run together as in a change of lane (traffic_r1 can draw that).
The metres left out are taken from the metres driven, spread over 8 m before and behind, so that the car slows down a little instead of jumping.
The smooth ways count more metres than they have (they kept the metres of the fold, so that the old recordings kept theirs): mend() works in true metres and says how they become the file's (X, Y)."""
import collections, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); AXLES = 2.6; REACH = 15.0; MORE = 20.0; WORST = 24.0; EASE = 8.0; STEP = .25; FIRST = 38061          # number of the first smooth way
def judge(F, R, step):
    """where the front and the rear axle are, every step metres of driving -> (degrees turned in the worst metre, metres to the side per metre, distance of the axles at its shortest, share of the right one)"""
    d = F - R; q = np.hypot(d[:, 0], d[:, 1]); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); m = max(1, int(round(1.0 / step))); turn = np.degrees(np.abs(a[m:] - a[:-m])).max() if len(a) > m else 0.0; M = (F + R) / 2; v = np.diff(M, axis=0) / step; c, e = np.cos(a[1:]), np.sin(a[1:]); return float(turn), float(np.abs(v[:, 0] * e - v[:, 1] * c).max()), float(q.min() / AXLES)
class Known:
    """the smooth ways of the net file: begin[lane] = [(m along it, way)], end[way] = [(lane, m along it)]"""
    def __init__(s, path=os.path.join(HERE, 'known_ways.npz')):
        Z = np.load(path); s.begin = collections.defaultdict(list); s.end = collections.defaultdict(list)
        for l, d, w in zip(Z['bl'].tolist(), Z['bd'].tolist(), Z['bw'].tolist()): s.begin[l].append((d, w))
        for l, d, w in zip(Z['el'].tolist(), Z['ed'].tolist(), Z['ew'].tolist()): s.end[w].append((l, d))
class Joints:
    def __init__(s, net, worst=WORST, known=None): s.N = net; s.worst = worst; s.memo = {}; s.fold = {}; s.count = dict(joints=0, bad=0, mended=0, ways=0); s.K = known or Known(); g = np.hypot(np.diff(net.pts[:, 0]), np.diff(net.pts[:, 1])); g[net.start[1:-1] - 1] = 0; g = np.r_[0.0, np.cumsum(g)]; s.ratio = np.where(np.arange(len(net.len)) < FIRST, 1.0, (g[net.start[1:] - 1] - g[net.start[:-1]]) / np.maximum(net.len, 1.0))          # true metres in a metre of the file
    def line(s, seq, d):
        """points (m) on a chain of pieces [(lane, metres along it, metres driven)] at metres driven d"""
        PS = np.array([p[2] for p in seq]); k = np.clip(np.searchsorted(PS, d, side='right') - 1, 0, len(seq) - 1); l = np.array([p[0] for p in seq])[k]; o = np.array([p[1] for p in seq])[k]; return s.N.at(l, (o + d - PS[k]) * 100.0)[:, :2] / 100.0
    def axles(s, seq, t):
        """the two axles at true metres t: seq with smooth ways in it, whose metres are not true ones"""
        D = np.array([p[2] for p in seq]); r = s.ratio[[p[0] for p in seq]]; T = D[0] + np.r_[0.0, np.cumsum(np.diff(D) * r[:-1])]; k = np.clip(np.searchsorted(T, t, side='right') - 1, 0, len(seq) - 1); d = D[k] + (t - T[k]) / r[k]; return s.line(seq, d), s.line(seq, d - AXLES)
    def folded(s, seq, j):
        """is the joint between the plain pieces j - 1 and j of a chain a fault?"""
        a = j - 1; b = j; c = seq[j][2]
        while a > 0 and seq[a][2] > c - 6.0: a -= 1
        while b + 1 < len(seq) and seq[b + 1][2] < c + 4.0: b += 1
        key = tuple(p[0] for p in seq[a:b + 1]) + (j - a, round(max(-6.0, seq[a][2] - c)))
        if key not in s.fold: d = np.arange(max(-6.0, seq[a][2] - c - seq[a][1]), min(3.5, seq[b][2] - c + s.N.len[seq[b][0]] / 100.0 - seq[b][1]) + .01, STEP); Z = [(p[0], p[1], p[2] - c) for p in seq[a:b + 1]]; d = d[d >= Z[0][2] - Z[0][1] + AXLES]; q = judge(s.line(Z, d), s.line(Z, d - AXLES), STEP) if len(d) > 8 else (0.0, 0.0, 1.0); s.fold[key] = q[0] > s.worst or q[1] > .3
        return s.fold[key]
    def drawn(s, seq, a, b, m, h, d):
        """as traffic_r1 draws it: piece a until m, piece b (already moved so that it fits at m) from there, run together over h metres either side; d: metres driven"""
        A = s.N.at(np.full(len(d), a[0]), (a[1] + d - a[2]) * 100.0)[:, :2] / 100.0; B = s.N.at(np.full(len(d), b[0]), np.maximum(0.0, (b[1] + d - b[2]) * 100.0))[:, :2] / 100.0; w = np.clip(.5 + (d - m) / (2 * h), 0, 1); w = (w * w * (3 - 2 * w))[:, None]; near = np.abs(d - m) < h; return A, B, w, near
    def known(s, seq, last):
        """smooth ways of the net file from one of these pieces to a later one: [(s1, s2, [(way, from, to)], piece it joins)]"""
        out = []; E = [p[2] for p in seq[1:]] + [last + .01]; L = s.N.len
        def on(i, s1, way, at, hops):
            w = way[-1][0]
            for l, m in s.K.end.get(w, ()):
                for k in range(i, len(seq)):
                    if seq[k][0] == l:
                        s2 = seq[k][2] + m - seq[k][1]
                        if s1 + .5 < s2 <= min(E[k], last - .3) and s2 >= seq[k][2] - .01 and (k > i or s2 - s1 > 2.0): out.append((s1, s2, way[:-1] + [(w, at, L[w] / 100.0)], k))
            if hops < 3:
                for m, w2 in s.K.begin.get(w, ()):
                    if m > at + .2 and m < L[w] / 100.0 - .2: on(i, s1, way[:-1] + [(w, at, m), (w2, 0.0, 0.0)], 0.0, hops + 1)
        for i, p in enumerate(seq):
            for m, w in s.K.begin.get(p[0], ()):
                s1 = p[2] + m - p[1]
                if max(seq[0][2] + .3, -14.0, p[2] - .01) <= s1 <= min(E[i], 13.0): on(i, s1, [(w, 0.0, 0.0)], 0.0, 1)
        return out
    def look(s, seq, stop=1e9):
        """seq: plain pieces round one joint, metres driven 0 at the joint; stop: where the next change of lane is -> None or (s1, s2, h, ways): leave the way at s1, join it again at s2,
        h: half the metres over which the two run together, or ways [(smooth way, from, to)] between"""
        Lm = lambda p: s.N.len[p[0]] / 100.0 - p[1]; first = max(-REACH - AXLES, seq[0][2] - seq[0][1]); d = np.arange(first, min(REACH + MORE, seq[-1][2] + Lm(seq[-1])) + .01, STEP); n0 = int(np.searchsorted(d, REACH)); P = s.line(seq, d)
        if n0 < 30: return None
        nx = int(round(AXLES / STEP)); turn, side, slow = judge(P[nx:n0], P[:n0 - nx], STEP)
        if turn < s.worst and side < .3: return None
        s.count['bad'] += 1; last = min(stop, seq[-1][2] + Lm(seq[-1])); was = max(turn / 20.0, side / .15); best = (was, None); PS = np.array([p[2] for p in seq])
        # smooth ways that are there already
        C = s.known(seq, last); C.sort(key=lambda c: abs(c[0]) + abs(c[1])); tried = 0
        for s1, s2, way, k in C[:400]:
            new = [p for p in seq if p[2] < s1 - 1e-6 and seq.index(p) < k]; x = s1
            for w, a, b in way: new.append((w, a, x)); x += b - a
            cut = s2 - x; b = seq[k]; new += [(b[0], b[1] + s2 - b[2], x)] + [(p[0], p[1], p[2] - cut) for p in seq[k + 1:]]; true = sum((z - y) * s.ratio[w] for w, y, z in way); lost = s2 - s1 - true; e = d[nx:n0]; e = e[e < d[-1] - lost]; r = min(s.ratio[w] for w, y, z in way if z - y > 1.0)
            if len(e) < 30: continue
            t, sd, sl = judge(*s.axles(new, e), STEP); v = max(t / 20.0, sd / .15) + .01 * abs(lost) + max(0.0, -math.log(r) - .1)
            if v < best[0]: best = (v, (s1, s2, 0.0, way))
        i = np.flatnonzero((np.abs(d) <= 13.0) & (d >= seq[0][2] + .3) & (d <= last - .3))
        if best[0] > .6 and len(i) >= 8:          # none, or not a good one: straight over
            T = s.line(seq, d + .4) - s.line(seq, d - .4); T = np.arctan2(T[:, 1], T[:, 0]); D = np.hypot(P[i][:, None, 0] - P[i][None, :, 0], P[i][:, None, 1] - P[i][None, :, 1]); G = np.abs((T[i][:, None] - T[i][None, :] + np.pi) % (2 * np.pi) - np.pi); gap = d[i][None, :] - d[i][:, None]; cost = D + 1.5 * G + .03 * gap + np.where((gap < 1.0) | (D > 5.0) | (G > 1.3), 1e6, 0.0); piece = lambda x: seq[max(0, int(np.searchsorted(PS, x, side='right')) - 1)]; seen = set()
            for z in np.argsort(cost, axis=None)[:900]:
                x, y = np.unravel_index(z, cost.shape)
                if cost[x, y] > 1e5 or tried > 60: break
                key = (int(d[i[x]] // 1.0), int(d[i[y]] // 1.0))
                if key in seen: continue
                seen.add(key); tried += 1; s1, s2 = float(d[i[x]]), float(d[i[y]]); a, b = piece(s1), piece(s2); cut = s2 - s1
                if a is b: continue
                for h in (1.5, 3.0, 5.0, 8.0):
                    # room for the glide: it may not begin before piece a does, nor end after piece b
                    h1 = min(h, s1 - a[2]) if a is not seq[0] else h; k = seq.index(b); e = seq[k + 1][2] if k + 1 < len(seq) else 1e9; h1 = min(h1, min(e, stop) - s2)
                    if h1 < .4: continue
                    m = s1; new = [p for p in seq if p[2] < s1 - 1e-6 and p is not b]; b2 = (b[0], b[1] + (s2 - b[2]), m); rest = [(p[0], p[1], p[2] - cut) for p in seq[k + 1:]]; Q = s.line(new + [b2] + rest, d); A, B, w, nr = s.drawn(seq, a, b2, m, h1, d); Q = np.where(nr[:, None], A * (1 - w) + B * w, Q); n1 = min(n0, int(np.searchsorted(d, d[-1] - cut))); t, sd, sl = judge(Q[nx:n1], Q[:n1 - nx], STEP) if n1 >= 30 else (999.0, 9.0, 0.0); v = max(t / 20.0, sd / .15) + .02 * cut + (0.0 if sl > .5 else 1.0)
                    if v < best[0]: best = (v, (s1, s2, h1, []))
        if best[1] is None or best[0] > .75 * was: return None
        return best[1]
    def mend(s, P, S):
        """P: [(lane, metres along it, metres driven, kind)], kind 0 = simply goes on; S: metres driven at every moment (array).  Both come back mended, S in true metres: np.interp(S, X, Y) are the file's;
        kinds of a mend: 2 + half length of its glide / 100, or 4 = a smooth way or the lane after it (goes on without a glide, but may not be touched any more)"""
        out = list(P); j = 1; S = np.asarray(S, float); free = -1e9; off = 0.0; X, Y = [-1e6], [-1e6]          # off: how many of the file's metres there are more than true ones up to here
        while j < len(out):
            if out[j][3] != 0 or out[j][2] < free: j += 1; continue
            c = out[j][2]; a = j - 1
            while a > 0 and out[a][3] == 0 and out[a][2] > c - REACH - AXLES: a -= 1
            b = j
            while b + 1 < len(out) and out[b + 1][3] == 0 and out[b + 1][2] < c + REACH + MORE: b += 1
            seq = [(l, at, d - c) for l, at, d, f in out[a:b + 1]]; stop = out[b + 1][2] - c if b + 1 < len(out) and out[b + 1][2] < c + REACH + MORE else 99.0; begin = seq[0][2] if seq[0][2] > -REACH - AXLES else -99.0; key = tuple(p[0] for p in seq) + (round(begin), round(stop)); s.count['joints'] += 1
            if key not in s.memo: s.memo[key] = s.look(seq, stop)
            q = s.memo[key]
            if q is None: j += 1; continue
            s1, s2, h, way = q; s1, s2 = s1 + c, s2 + c; long = sum(z - y for w, y, z in way); true = sum((z - y) * s.ratio[w] for w, y, z in way); cut = s2 - s1 - long; lost = s2 - s1 - true
            if s1 < max(free, out[a][2]) or s2 > c + stop: j += 1; continue
            k = max(i for i in range(a, b + 1) if out[i][2] <= s2 + .01); n = max(i for i in range(a, b + 1) if out[i][2] <= s1 + 1e-9)
            if k <= n and not way: j += 1; continue
            l, at, d, f = out[k]; new = []; x = s1
            for w, y, z in way: new.append((w, y, x, 4)); x += z - y
            new.append((l, max(0.0, at + s2 - d), x, 4 if way else 2 + h / 100.0)); out = out[:n + 1] + new + [(l_, a_, d_ - cut, f_) for l_, a_, d_, f_ in out[k + 1:]]; u0 = max(s1 - EASE, free, out[0][2]) - off; u1 = s2 + EASE - off; S = np.where(S <= u0, S, np.where(S >= u1, S - lost, u0 + (S - u0) * (u1 - lost - u0) / (u1 - u0)))
            y_ = s1
            for w, y, z in way: X += [y_ - off]; Y += [y_]; off += (z - y) * (1 - s.ratio[w]); y_ += z - y
            if way: X += [y_ - off]; Y += [y_]
            s.count['mended'] += 1; s.count['ways'] += bool(way); free = x + h + .5; j = n + 1 + len(new)
        X.append(1e6); Y.append(1e6 + off); return out, S, X, Y
def main():
    """where the smooth ways of traffic_net.bin begin and end on its lanes -> known_ways.npz"""
    import sys; sys.path.insert(0, HERE); import recording as RC; from scipy.spatial import cKDTree
    N = RC.Net(); nn = len(N.start) - 1; W = np.arange(FIRST, nn); num = np.maximum(1, np.ceil(N.len / 100.0)).astype(int); l = np.repeat(np.arange(nn), num + 1); k = np.concatenate([np.arange(n + 1) for n in num]); d = N.len[l] * k / num[l]; tree = cKDTree(N.at(l, d)[:, :2])
    def feet(P, D):
        for w, p, dr, L in zip(W.tolist(), P, D, tree.query_ball_point(P[:, :2], 75.0)):
            best = {}
            for j in L:
                a, m = int(l[j]), float(d[j])
                if a == w: continue
                q = np.linspace(max(0, m - 80), min(N.len[a], m + 80), 81); Q = N.at(np.full(81, a), q); e = np.hypot(Q[:, 0] - p[0], Q[:, 1] - p[1]); i = int(np.argmin(e))
                if e[i] > 8 or abs(Q[i, 2] - p[2]) > 60: continue
                u = N.at([a], [min(N.len[a], q[i] + 30)])[0] - N.at([a], [max(0, q[i] - 30)])[0]
                if u[0] * dr[0] + u[1] * dr[1] < .98 * np.hypot(*u[:2]) * np.hypot(*dr[:2]): continue
                if a not in best or e[i] < best[a][1]: best[a] = (float(q[i]) / 100, float(e[i]))
            for a, (m, e) in best.items(): yield a, m, w
    z = 0.0 * W; B = list(feet(N.at(W, z), N.at(W, z + 30.0) - N.at(W, z))); E = list(feet(N.at(W, N.len[W]), N.at(W, N.len[W]) - N.at(W, N.len[W] - 30.0))); u = lambda L: [np.array([q[i] for q in L], t) for i, t in ((0, np.uint16), (1, np.float32), (2, np.uint16))]; b, e = u(B), u(E)
    np.savez_compressed(os.path.join(HERE, 'known_ways.npz'), bl=b[0], bd=b[1], bw=b[2], el=e[0], ed=e[1], ew=e[2]); print('%d smooth ways: %d begin on a lane, %d end on one' % (len(W), len({q[2] for q in B if q[0] < FIRST}), len({q[2] for q in E if q[0] < FIRST})))
if __name__ == '__main__': main()
