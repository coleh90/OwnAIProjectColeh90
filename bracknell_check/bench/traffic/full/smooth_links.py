"""Mends cars that slide to the side in a finished recording (job 32).     python3 smooth_links.py in.bin out.bin
Where a new way through a junction is drawn with two lanes of the game, or a car changes lanes on a piece of road two metres long, the change got too short and the car jumped aside.
For every such car: pieces that only cut a lane in two are put together again, very short ones are left out, and the change may begin earlier or later; the version with the least slide stays.  Nothing else in the file changes."""
import collections, itertools, json, os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.environ.get('TRAFFIC') or os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(TR, 'odd')]
import recording as RC
H = .1; SIDE = 2.0          # s; m/s to the side that nobody may do for long
def slides(R, i, a, b):
    """how fast car i goes to the side between the seconds a and b (m/s), and which piece it is on"""
    t = np.arange(a, b + 1e-6, H); p = R.place(i, t); dx, dy = np.diff(p['x']), np.diff(p['y']); c, s = p['c'], p['s']; return t[:-1], np.abs(dy * (c[1:] + c[:-1]) - dx * (s[1:] + s[:-1])) / 200 / H, p['piece'][:-1], np.abs(np.diff(np.unwrap(np.arctan2(s, c)))) / H
def one(R, i):
    o = object.__new__(RC.Rec); a, b = R.k0[i], R.k0[i + 1]; c, d = R.p0[i], R.p0[i + 1]; o.net, o.D, o.K, o.dt, o.T = R.net, R.D, R.K, R.dt, R.T; o.kind = R.kind[i:i + 1]; o.kt, o.ks = R.kt[a:b], R.ks[a:b]; o.k0 = np.array([0, b - a]); o.t0, o.t1 = R.t0[i:i + 1], R.t1[i:i + 1]; put(o, R.pl[c:d], R.po[c:d], R.ps[c:d], R.pf[c:d]); return o
def put(o, pl, po, ps, pf): o.pl, o.po, o.ps, o.pf = np.asarray(pl), np.asarray(po, float), np.asarray(ps, float), np.asarray(pf); o.p0 = np.array([0, len(o.pl)])
def versions(pl, po, ps, pf, q):
    """other ways to draw the pieces round q"""
    lo, hi = max(1, q - 4), min(len(pl) - 1, q + 4); same = [k for k in range(lo, hi + 1) if pf[k] == 0 and pl[k] == pl[k - 1] and abs(po[k] - po[k - 1] - (ps[k] - ps[k - 1]) * 100) < 12]; keep = np.ones(len(pl), bool); keep[same] = False
    base = [np.asarray(v)[keep].copy() for v in (pl, po, ps, pf)]; q = max(1, min(q - sum(k <= q for k in same), len(base[0]) - 1)); yield base; n = len(base[0])
    short = [k for k in range(max(1, q - 3), min(n - 1, q + 4)) if base[2][k + 1] - base[2][k] < 3.0]
    for m in range(1, min(3, len(short)) + 1):          # short ones go, the next piece begins where they began
        for S in itertools.combinations(short, m):
            v = [a.copy() for a in base]
            for k in sorted(S, reverse=True): d = v[2][k + 1] - v[2][k]; v[2][k + 1] = v[2][k]; v[1][k + 1] = max(0., v[1][k + 1] - d * 100); v[3][k + 1] = 1; v = [np.delete(a, k) for a in v]
            yield v
    for k in range(max(1, q - 2), min(n, q + 3)):          # the change begins elsewhere
        if not base[3][k]: continue
        for d in (-4., -3., -2., -1., 1., 2., 3., 4.):
            x = base[2][k] + d
            if not base[2][k - 1] + .5 < x < (base[2][k + 1] - .5 if k + 1 < n else 1e9) or base[1][k] + d * 100 < 0: continue
            v = [a.copy() for a in base]; v[2][k] = x; v[1][k] += d * 100; yield v
def main(src, dst, say=print):
    R = RC.Rec(src, RC.Net(NET)); new = {}; found = better = still = 0
    for i in range(R.n):
        t, s, p, w = slides(R, i, R.t0[i], R.t1[i]) if R.t1[i] - R.t0[i] > 1 else (np.zeros(0),) * 4
        if not len(s) or s.max() < SIDE: continue
        o = one(R, i); done = 0
        for _ in range(4):          # one place after the other
            t, s, p, w = slides(o, 0, R.t0[i], R.t1[i]); k = int(np.argmax(np.where([round(x, 1) in seen for x in t], 0, s))) if (seen := new.get(('tried', i), set())) else int(np.argmax(s))
            if s[k] < SIDE or round(float(t[k]), 1) in seen: break
            found += 1; a, b = max(R.t0[i], t[k] - 6), min(R.t1[i], t[k] + 6); cost = lambda o: (lambda z: z[1].max() + .5 * z[3].max() + .05 * z[1].sum() * H)(slides(o, 0, a, b)); was = (o.pl, o.po, o.ps, o.pf); best = (cost(o), was); c0 = best[0]
            for v in versions(*was, int(p[k])):
                put(o, *v); c = cost(o)
                if c < best[0] - 1e-6: best = (c, v)
            put(o, *best[1]); after = slides(o, 0, a, b)[1].max(); better += best[0] < c0 - 1e-6; still += after >= 2.5; new.setdefault(('tried', i), set()).update(np.round(np.arange(t[k] - .3, t[k] + .31, .1), 1).tolist()); done += best[0] < c0 - 1e-6
        if done: new[i] = (o.pl, o.po, o.ps, o.pf)
    new = {k: v for k, v in new.items() if not isinstance(k, tuple)}; head, A = RC.read(src); out = []; p0 = A['pc0'].astype(np.int64); n = [len(new[i][0]) if i in new else p0[i + 1] - p0[i] for i in range(R.n)]; parts = {k: [] for k in ('pl', 'po', 'ps', 'pf')}
    for i in range(R.n):
        a, b = p0[i], p0[i + 1]
        if i in new: pl, po, ps, pf = new[i]; parts['pl'].append(pl.astype(np.uint16)); parts['po'].append(np.clip(np.round(po / 2), 0, 65535).astype(np.uint16)); parts['ps'].append(ps.astype(np.float32)); parts['pf'].append(pf.astype(np.uint8))
        else: [parts[k].append(A[k][a:b]) for k in parts]
    for name, code, _ in head['arrays']: b = np.r_[0, np.cumsum(n)] if name == 'pc0' else np.concatenate(parts[name]) if name in parts else A[name]; out.append((name, code, np.asarray(b).astype(RC.CODE[code])))
    head = {k: v for k, v in head.items() if k != 'arrays'}; blob = b''.join(a.tobytes() for _, _, a in out); h = json.dumps(dict(head, arrays=[[m, c, int(a.size)] for m, c, a in out])).encode(); open(dst, 'wb').write(b'BRKTVEH1' + struct.pack('<I', len(h)) + h + zlib.compress(blob, 9)); say('%s: %d slides to the side found, %d made gentler in %d cars, %d still over 2.5 m/s' % (os.path.basename(src), found, better, len(new), still))
NET = os.path.join(TR, 'odd', 'traffic_net_r2.bin')
if __name__ == '__main__': main(*sys.argv[1:3])
