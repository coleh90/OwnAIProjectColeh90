"""Faults in the road net's own lines, mended in the recording (jobs 29 and 30): the net file stays as it is.

Where two junctions lie close together the lanes of traffic_net.bin fold back on themselves (a car drives three metres on, turns on the spot, comes back and turns again), or a curve begins a few metres beside the end
of the lane before it (the car jumps sideways).  Joints(net).mend(pieces, s) takes a vehicle's way, looks at every joint of its lanes as a car with two axles would drive over it, and where it turns by more than
WORST degrees in a metre it looks for a better way: from a point s1 shortly before the joint straight to a point s2 behind it, the two lines run together as in a change of lane (traffic_r1 can draw that).
The metres left out are taken from the metres driven, spread over 8 m before and behind, so that the car slows down a little instead of jumping."""
import math
import numpy as np
AXLES = 2.6; REACH = 15.0; MORE = 20.0; WORST = 24.0; EASE = 8.0; STEP = .25
def judge(F, step, axles=AXLES):
    """a path as points every step metres of driving -> (degrees turned in the worst metre, metres to the side per metre, share of the normal speed at its slowest and fastest)"""
    n = int(round(axles / step)); d = F[n:] - F[:-n]; q = np.hypot(d[:, 0], d[:, 1]); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); m = max(1, int(round(1.0 / step))); turn = np.degrees(np.abs(a[m:] - a[:-m])).max() if len(a) > m else 0.0; M = (F[n:] + F[:-n]) / 2; v = np.diff(M, axis=0) / step; c, e = np.cos(a[1:]), np.sin(a[1:]); return float(turn), float(np.abs(v[:, 0] * e - v[:, 1] * c).max()), float(q.min() / axles)
class Joints:
    def __init__(s, net, worst=WORST): s.N = net; s.worst = worst; s.memo = {}; s.count = dict(joints=0, bad=0, mended=0)
    def line(s, seq, d):
        """points (m) on a chain of pieces [(lane, metres along it, metres driven)] at metres driven d"""
        PS = np.array([p[2] for p in seq]); k = np.clip(np.searchsorted(PS, d, side='right') - 1, 0, len(seq) - 1); l = np.array([p[0] for p in seq])[k]; o = np.array([p[1] for p in seq])[k]; return s.N.at(l, (o + d - PS[k]) * 100.0)[:, :2] / 100.0
    def drawn(s, seq, a, b, m, h, d):
        """as traffic_r1 draws it: piece a until m, piece b (already moved so that it fits at m) from there, run together over h metres either side; d: metres driven"""
        A = s.N.at(np.full(len(d), a[0]), (a[1] + d - a[2]) * 100.0)[:, :2] / 100.0; B = s.N.at(np.full(len(d), b[0]), np.maximum(0.0, (b[1] + d - b[2]) * 100.0))[:, :2] / 100.0; w = np.clip(.5 + (d - m) / (2 * h), 0, 1); w = (w * w * (3 - 2 * w))[:, None]; near = np.abs(d - m) < h; return A, B, w, near
    def look(s, seq, stop=1e9):
        """seq: plain pieces round one joint, metres driven 0 at the joint; stop: where the next change of lane is -> None or (s1, s2, h): leave the way at s1, join it again at s2"""
        Lm = lambda p: s.N.len[p[0]] / 100.0 - p[1]; first = max(-REACH - AXLES, seq[0][2] - seq[0][1]); d = np.arange(first, min(REACH + MORE, seq[-1][2] + Lm(seq[-1])) + .01, STEP); n0 = int(np.searchsorted(d, REACH)); P = s.line(seq, d)
        if n0 < 30: return None
        turn, side, slow = judge(P[:n0], STEP)
        if turn < s.worst and side < .3: return None
        s.count['bad'] += 1
        last = min(stop, seq[-1][2] + Lm(seq[-1])); i = np.flatnonzero((np.abs(d) <= 13.0) & (d >= seq[0][2] + .3) & (d <= last - .3))
        if len(i) < 8: return None
        T = (s.line(seq, d + .4) - s.line(seq, d - .4)); T = np.arctan2(T[:, 1], T[:, 0]); D = np.hypot(P[i][:, None, 0] - P[i][None, :, 0], P[i][:, None, 1] - P[i][None, :, 1]); G = np.abs((T[i][:, None] - T[i][None, :] + np.pi) % (2 * np.pi) - np.pi); gap = d[i][None, :] - d[i][:, None]; cost = D + 1.5 * G + .03 * gap + np.where((gap < 1.0) | (D > 5.0) | (G > 1.3), 1e6, 0.0); best = (max(turn / 20.0, side / .15), None); PS = np.array([p[2] for p in seq]); piece = lambda x: seq[max(0, int(np.searchsorted(PS, x, side='right')) - 1)]; seen = set(); tried = 0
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
                m = s1; new = [p for p in seq if p[2] < s1 - 1e-6 and p is not b] ; b2 = (b[0], b[1] + (s2 - b[2]), m); rest = [(p[0], p[1], p[2] - cut) for p in seq[k + 1:]]; Q = s.line(new + [b2] + rest, d); A, B, w, nr = s.drawn(seq, a, b2, m, h1, d); Q = np.where(nr[:, None], A * (1 - w) + B * w, Q); n1 = min(n0, int(np.searchsorted(d, d[-1] - cut))); t, sd, sl = judge(Q[:n1], STEP) if n1 >= 30 else (999.0, 9.0, 0.0); v = max(t / 20.0, sd / .15) + .02 * cut + (0.0 if sl > .5 else 1.0)
                if v < best[0]: best = (v, (s1, s2, h1))
        if best[1] is None or best[0] > .75 * max(turn / 20.0, side / .15): return None
        return best[1]
    def mend(s, P, S):
        """P: [(lane, metres along it, metres driven, kind)], kind 0 = simply goes on; S: metres driven at every moment (array).  Both come back mended; a mend is a piece of kind 2 + half length of its glide / 100"""
        out = list(P); j = 1; S = np.asarray(S, float); free = -1e9; Lm = lambda l: s.N.len[l] / 100.0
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
            s1, s2, h = q; s1, s2 = s1 + c, s2 + c; cut = s2 - s1
            if s1 < max(free, out[a][2]) or s2 > c + stop: j += 1; continue
            k = max(i for i in range(a, b + 1) if out[i][2] <= s2 + 1e-9); n = max(i for i in range(a, b + 1) if out[i][2] <= s1 + 1e-9)
            if k <= n: j += 1; continue
            l, at, d, f = out[k]; out = out[:n + 1] + [(l, at + s2 - d, s1, 2 + h / 100.0)] + [(l_, a_, d_ - cut, f_) for l_, a_, d_, f_ in out[k + 1:]]; u0 = max(s1 - EASE, free, out[0][2]); u1 = s2 + EASE; S = np.where(S <= u0, S, np.where(S >= u1, S - cut, u0 + (S - u0) * (u1 - cut - u0) / (u1 - u0))); s.count['mended'] += 1; free = s1 + h + .5; j = n + 2
        return out, S
