"""Better copies of the recordings of December (job 29).   python3 mend.py old.bin new.bin [old.bin new.bin ...]

The same cars with the same colours on the same streets, in the same format, for ../now/traffic_net.bin.  What is mended, with the tools made for the new recordings of job 30:
  - speed: every car is driven once more along its way (pace.py): slower in bends, gentle on the pedals, never ahead of the recorded one;
  - joints: where the lanes fold back on themselves or begin beside the end of the one before, the car takes a smooth way (joints.py); at Martins Heron nobody drives back 60 m any more to turn on the spot;
  - changes of lane: 12 m before and 12 m behind, whatever the speed; now as long as three and a half seconds of driving, moved where they brush against somebody;
  - who stands in another car for more than a second is left out, the worst first.
What it can't mend: who waits for whom, where cars appear, the lights (that needs a new simulation)."""
import os, random, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'lights')]; os.environ.setdefault('LIGHTS_WORK', os.path.join(HERE, 'work'))
import recording as RC, joints as JO, l5_export as X, pace
DTK, DTF, FIRST = X.DTK, X.DTF, JO.FIRST
def no_way_back(P, t, s, L):
    """at Martins Heron the lane to the south-east goes back 60 m to the beginning of the road it joins and turns there on the spot (E 489160, N 168910).  The car drives straight into the road and is slower on the 120 m before"""
    for road, (off, curve) in X.L1.SHORTCUT.items():
        b, c = L.i[road], L.i[curve]; k = 0
        while k < len(P):
            if P[k][0] != c: k += 1; continue
            j = k - 1
            while j >= 0 and P[j][0] >= FIRST: j -= 1
            m = next((m for m in range(k + 1, min(k + 5, len(P))) if P[m][0] == b), None); k += 1
            if j < 0 or m is None or P[m][1] > off: continue
            x = P[j][2] + L.full[P[j][0]] - P[j][1]; y = P[m][2] + off - P[m][1]; cut = y - x
            if cut <= 0 or m + 1 < len(P) and P[m + 1][2] < y: continue
            P = P[:j + 1] + [(b, off, x, 0)] + [(l, at, d - cut, f) for l, at, d, f in P[m + 1:]]; a = max(float(s[0]), x - 120.0); t0, t1 = np.interp([a, y], s + 1e-6 * np.arange(len(s)), t); s = np.where(s <= a, s, np.where(s >= y, s - cut, np.minimum(np.minimum(s, x), a + (x - a) * (t - t0) / max(t1 - t0, .1)))); k = j + 2
    return P, s
def beside(P, s, N):
    """a change of lane goes over to the point beside, not to one up to six metres before or behind it: the metres after it, and those driven over the 10 m before and behind, are put right"""
    for k in range(1, len(P)):
        if P[k][3] != 1 or P[k][0] >= FIRST or P[k - 1][0] >= FIRST: continue
        a, b, c = P[k - 1][0], P[k][0], P[k][2]; m = (P[k - 1][1] + c - P[k - 1][2]) * 100.0; X_ = N.at([a, a, a, b], [m, m - 50.0, m + 50.0, P[k][1] * 100.0])[:, :2]; u = X_[2] - X_[1]; g = float((X_[3] - X_[0]) @ u / max(np.hypot(*u), 1.0)) / 100.0; at = min(max(0.0, P[k][1] - g), N.len[b] / 100.0); g = P[k][1] - at          # so far ahead was it
        if abs(g) < .3 or k + 1 < len(P) and P[k + 1][2] + g < c + .1: continue
        P = P[:k] + [(b, at, c, 1)] + [(l, x, d + g, f) for l, x, d, f in P[k + 1:]]; u0, u1 = max(P[k - 1][2], c - 10.0, float(s[0])), c + 10.0; s = np.where(s <= u0, s, np.where(s >= u1, s + g, u0 + (s - u0) * (u1 + g - u0) / (u1 - u0)))
    return P, s
def cars(R, L, J):
    """every vehicle of the recording, its way mended: dict(kind, col, seed, t, s, raw, pick)"""
    out = []; moved = 0
    for i in range(R.n):
        a, b = R.k0[i], R.k0[i + 1]; t = np.arange(np.ceil(R.kt[a] / DTK - 1e-6), np.floor(R.kt[b - 1] / DTK + 1e-6) + 1) * DTK
        if len(t) < 6: continue
        s = np.interp(t, R.kt[a:b], R.ks[a:b]); u, v = R.p0[i], R.p0[i + 1]; l = R.pl[u:v]; way = l >= FIRST; f = np.where(R.pf[u:v] > 0, 1, np.where(way | np.r_[False, way[:-1]], 4, 0)); f[0] = 4 if way[0] else 0; P, s = no_way_back(list(zip(l.tolist(), (R.po[u:v] / 100.0).tolist(), R.ps[u:v].tolist(), f.tolist())), t, s, L); P, s = beside(P, s, R.net)
        P, s, n = X.off_folds(P, s, L, J); moved += n; P, s, x, y = J.mend(P, s); s = np.maximum.accumulate(np.interp(s, x, y)); s0 = min(0.0, float(s[0])); P = [(l, at, m - s0 if m > 0 else m, f) for l, at, m, f in P] if s0 else P
        out.append(dict(name=i, kind=int(R.kind[i]), col=int(R.A['col'][i]), seed=int(R.A['seed'][i]), t=t, s=s - s0, raw=P, pick={}))
    return out, moved
def again(V, N, T, J, say):
    """the cars driven once more"""
    for q in V: M = pace.Metres(q['raw'], J.ratio); q['s'] = M.file(np.maximum.accumulate(X.smooth(M.true(q['s'])))); q['way'] = [(l, at, m, 1 if f and f != 4 else 0) for l, at, m, f in q['raw']]; q['kt'], q['ks'] = q['t'], q['s']
    R = X.Now(N, V, T); R.D = 12.0; pace.drive(V, R, J.ratio, T, say)
    for q in V:
        M, t, T = q.pop('M'), q.pop('t2'), q.pop('T'); cut = M.T[1:][M.r[1:] != M.r[:-1]]; cut = cut[(cut > T[0]) & (cut < T[-1])]; k = np.searchsorted(T, cut); ok = T[k] > T[k - 1] + 1e-6; k, cut = k[ok], cut[ok]          # a key more where the count of metres changes
        t2 = np.unique(np.round(np.r_[t, np.round((t[k - 1] + DTK * (cut - T[k - 1]) / (T[k] - T[k - 1])) / DTF) * DTF], 3)); q['t'], q['s'] = t2, np.maximum.accumulate(M.file(np.interp(t2, t, T))); q['raw'] = [p for p in q['raw'] if p[2] <= q['s'][-1] + 1e-6]
def mend(old, new, N, L, say=print):
    tw = time.time(); R = RC.Rec(old, N); h = R.head
    if [h['x0'], h['y0'], h['nx'], h['ny'], h['cell_m'], h['bucket_s'], h['kinds']] != [X.XMIN, X.YMIN, int((X.XMAX - X.XMIN) / X.CELL), int((X.YMAX - X.YMIN) / X.CELL), X.CELL, X.BUCKET, X.KINDS]: raise SystemExit(old + ' was made for another town: only recordings for ../now/traffic_net.bin can be mended')
    J = JO.Joints(N); V, moved = cars(R, L, J); say('%s: %d cars, %d changes of lane moved off a fold, %d joints of lanes looked at, %d times mended, %d of them with a smooth way' % (os.path.basename(old), len(V), moved, J.count['joints'], J.count['mended'], J.count['ways'])); again(V, N, R.T, J, say)
    for q in V: k = X.thin(q['t'], q['s'], X.TOL); q['kt'], q['ks0'], q['end'] = q['t'][k], q['s'][k], max(float(q['s'][-1]), q['raw'][-1][2]) + 1.0; q['win'] = X.windows(q, L); q['pick'] = {w['k']: X.choices(w)[0][1:] for w in q['win']}; q['way'] = X.ways(q, L)
    A = X.Now(N, V, R.T); C = X.Crowd(A, -1e9); X.tune(V, A, C, L, say); drop = X.leave_out(V, C, say=say); V = [q for i, q in enumerate(V) if i not in drop]          # (no buses: the recording begins again every 20 minutes, so they meet other cars every time)
    mb = X.save('0000', V, N, int(round(R.T / DTK)), h['clock'], random.Random(1), new, what=h['what'] + ' | mended by odd/mend.py', note=h['note']); say('   %d cars, %.2f MB (before %.2f), %.0f s' % (len(V), mb, os.path.getsize(old) / 1e6, time.time() - tw))
def main():
    N = RC.Net(); L = X.Lanes(); n = len(N.len); L.names += ['smooth way %d' % k for k in range(L.n, n)]; L.edge += L.names[L.n:]; L.full = np.r_[L.full, N.len[L.n:] / 100.0]; L.sc = np.r_[L.sc, np.ones(n - L.n)]
    for old, new in zip(sys.argv[1::2], sys.argv[2::2]): os.makedirs(os.path.dirname(os.path.abspath(new)), exist_ok=True); mend(old, new, N, L)
if __name__ == '__main__': main()
