"""Leaves cars out of a finished recording until two of them stand in one place no more often than in job 30's, for every 1,000 cars (job 32).     python3 thin_out.py in.bin out.bin job_30.bin
On fuller roads more cars brush against one another for a moment (l5_export.py lets two touch for a second at most).  Whoever does so most often goes first.  Counted twice: on the lanes of December and on the smooth ones of job 29, which the game uses once step 1 of the installer is in.
Nothing else in the file changes; the ranks stay in their order."""
import collections, heapq, json, os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.environ.get('TRAFFIC') or os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(TR, 'odd')]
import recording as RC
def touches(path, net=None, dt=.5, step=120.0):
    """[(a, b, how many half seconds)], one line for each time two cars stand in one place"""
    R = RC.Rec(path, RC.Net(net)); open_, out = {}, []
    for u in np.arange(0.0, R.T, step):
        F, T = RC.film(R, u, min(R.T, u + step) - dt, dt); F = F[np.argsort(F[:, 1], kind='stable')]; cut = np.searchsorted(F[:, 1], np.arange(len(T) + 1))
        for k in range(len(T)):
            g = F[cut[k]:cut[k + 1]]; X = g[:, [0, 2, 3, 5, 6, 7, 8]]; now = set()
            for i, j in RC.hits(X):
                if abs(g[i, 4] - g[j, 4]) > 250: continue
                a, b = sorted((int(X[i, 0]), int(X[j, 0]))); now.add((a, b)); open_[a, b] = open_.get((a, b), 0) + 1
            for q in [q for q in open_ if q not in now]: out.append((*q, open_.pop(q)))
    return out + [(*q, n) for q, n in open_.items()], R.n
def choose(E, n, most, gone=()):
    """who goes: always the one with the most touches, until there are few enough"""
    gone = set(gone); E = [e for e in E if e[0] not in gone and e[1] not in gone]; of = collections.defaultdict(set); [(of[a].add(i), of[b].add(i)) for i, (a, b, _) in enumerate(E)]; H = [(-len(s), v) for v, s in of.items()]; heapq.heapify(H); left = len(E)
    while left > most * (n - len(gone)) / 1000.0:
        c, v = heapq.heappop(H)
        if v in gone or -c != len(of[v]):
            if v not in gone and of[v]: heapq.heappush(H, (-len(of[v]), v))
            continue
        for i in list(of[v]): a, b, _ = E[i]; w = b if a == v else a; of[w].discard(i); left -= 1
        of[v].clear(); gone.add(v)
    return gone, left
def without(src, dst, gone):
    """the same file without them"""
    head, A = RC.read(src); n = head['vehicles']; keep = np.ones(n, bool); keep[list(gone)] = False; new = np.cumsum(keep) - 1; out = []; k0, p0 = A['key0'].astype(np.int64), A['pc0'].astype(np.int64); K = np.repeat(keep, np.diff(k0)); P = np.repeat(keep, np.diff(p0)); cv = A['cv'].astype(np.int64); cs = A['cs'].astype(np.int64); C = keep[cv]; cell = np.repeat(np.arange(len(cs) - 1), np.diff(cs))
    for name, code, _ in head['arrays']:
        a = A[name]; b = np.r_[0, np.cumsum(np.diff(k0)[keep])] if name == 'key0' else np.r_[0, np.cumsum(np.diff(p0)[keep])] if name == 'pc0' else a[K] if name in ('kt', 'ks') else a[P] if name in ('pl', 'po', 'ps', 'pf') else np.r_[0, np.cumsum(np.bincount(cell[C], minlength=len(cs) - 1))] if name == 'cs' else new[cv[C]] if name == 'cv' else a[keep]; out.append((name, code, np.asarray(b).astype(RC.CODE[code])))
    head = {k: v for k, v in head.items() if k != 'arrays'}; head['vehicles'] = int(keep.sum()); blob = b''.join(a.tobytes() for _, _, a in out); h = json.dumps(dict(head, arrays=[[m, c, int(a.size)] for m, c, a in out])).encode(); open(dst, 'wb').write(b'BRKTVEH1' + struct.pack('<I', len(h)) + h + zlib.compress(blob, 9)); return head['vehicles']
SMOOTH = os.path.join(TR, 'odd', 'traffic_net_r2.bin')
def main(src, dst, old, say=print):
    gone = set(); L = []
    for name, net in (('smooth lanes', SMOOTH), ("December's lanes", None)):
        E0, n0 = touches(old, net); E, n = touches(src, net); most = 1000 * len(E0) / n0; gone, left = choose(E, n, .97 * most, gone); L.append((name, most, 1000 * len(E) / n, E))
    m = without(src, dst, gone); say('%s: %d cars, %d left out (%.1f %%).  Two in one place, for every 1,000 cars: ' % (os.path.basename(src), n, len(gone), 100 * len(gone) / n) + '; '.join('%s %.0f in job 30, %.0f before, %.0f now' % (a, b, c, 1000 * sum(e[0] not in gone and e[1] not in gone for e in E) / m) for a, b, c, E in L)); return gone
if __name__ == '__main__': main(*sys.argv[1:4])
