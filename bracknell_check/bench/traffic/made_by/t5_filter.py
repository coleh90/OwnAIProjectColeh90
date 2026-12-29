"""t5: no car inside another car or a bus. From the game data (positions through traffic_r1's own arithmetic) every half second: which vehicles' outlines (0.15 m slimmer all round) overlap
each other or a timetable bus (buses_north/out/tracks_for_traffic.pkl); vehicles are taken out, worst first, until no pair overlaps for more than 0.5 s and nobody touches a bus.
Out: work/drop_<label>.pkl (names of the vehicles to leave out; t4_export.py reads it).  Run: t4 (NO_DROP=1) -> t5 -> t4 again."""
import sys, os, pickle, math, collections
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import tcommon as T, numpy as np
sys.path.insert(0, T.ROOT + '/standin/game'); sys.path.insert(0, T.OUT); import unreal as U, traffic_r1 as TR
from scipy.spatial import cKDTree
SHRINK = 15.0; STEP = 0.5
def sat(a, b):
    ok = np.ones(len(a[0]), bool)
    for (x1, y1, c1, s1, l1, w1), (x2, y2, c2, s2, l2, w2) in ((a, b), (b, a)):
        dx = x2 - x1; dy = y2 - y1
        for ax, ay, half in ((c1, s1, l1), (-s1, c1, w1)):
            d = np.abs(dx * ax + dy * ay); r2 = np.abs((c2 * ax + s2 * ay)) * l2 + np.abs((-s2 * ax + c2 * ay)) * w2; ok &= d < half + r2
    return ok
_B = None
def buses(c0, c1):
    global _B
    if _B is None: _B = pickle.load(open(T.ROOT + '/../buses_north/out/tracks_for_traffic.pkl', 'rb'))['buses']
    out = []
    for b in _B:
        for sg in b['segments']:
            if sg['t'][-1] >= c0 and sg['t'][0] <= c1: out.append((np.asarray(sg['t'], float), np.asarray(sg['front'], float), np.asarray(sg['rear'], float), b['front_overhang'], b['rear_overhang'], b['width'], b['length']))
    return out
def overlaps(label, step=STEP, shrink=SHRINK):
    """pair seconds {(i, j): s}, bus seconds {i: s}, where {(i, j) or i: (x, y, t)}, vehicle-seconds looked at"""
    TR.S['label'] = None; TR.load_net(); Vh = TR.load(label); A = Vh['A']; nv = Vh['h']['vehicles']; KT = A['kt']; K0 = A['key0']; idt = 1.0 / Vh['dt']; objs = {}; pairs = collections.Counter(); bush = collections.Counter(); where = {}; clock = Vh['h']['clock']
    first = np.array([KT[K0[i]] for i in range(nv)]) * Vh['dt']; last = np.array([KT[K0[i + 1] - 1] for i in range(nv)]) * Vh['dt']; BS = buses(clock, clock + Vh['T']); vs = 0; n = int(Vh['T'] / step)
    for k in range(n):
        t = k * step; act = np.nonzero((first <= t) & (last >= t))[0]; R = []
        for i in act:
            v = objs.get(i)
            if v is None: v = objs[i] = TR._new(int(i))
            if TR._place(v, t * idt) is False: continue
            R.append((v.x, v.y, v.cy, v.sy, v.K['_hl'] - shrink, v.K['_hw'] - shrink, i))
        if k % 40 == 0:
            for i in [i for i in objs if last[i] < t]: del objs[i]
        vs += len(R) * step
        for bi, (bt, bf, br, fo, ro, bw, bl_) in enumerate(BS):
            c = clock + t
            if not bt[0] <= c <= bt[-1]: continue
            f = np.array([np.interp(c, bt, bf[:, 0]), np.interp(c, bt, bf[:, 1])]); r = np.array([np.interp(c, bt, br[:, 0]), np.interp(c, bt, br[:, 1])]); u = f - r; nn = math.hypot(*u) or 1.0; u = u / nn; m = (f + u * fo + r - u * ro) / 2
            R.append(((m[0] - 3000) * 100, (3000 - m[1]) * 100, u[0], -u[1], bl_ * 50 - shrink, bw * 50 - shrink, -1 - bi))
        if len(R) < 2: continue
        R = np.array(R); pr = cKDTree(R[:, :2]).query_pairs(900.0, output_type='ndarray')
        if not len(pr): continue
        a = R[pr[:, 0]]; b = R[pr[:, 1]]; hit = sat(tuple(a[:, q] for q in range(6)), tuple(b[:, q] for q in range(6)))
        for aa, bb in zip(a[hit], b[hit]):
            i, j = int(aa[6]), int(bb[6])
            if i < 0 and j < 0: continue
            if i < 0 or j < 0: q = max(i, j); bush[q] += step; where.setdefault(q, (aa[0] / 100 + 3000, 3000 - aa[1] / 100, t))
            else: q = (min(i, j), max(i, j)); pairs[q] += step; where.setdefault(q, (aa[0] / 100 + 3000, 3000 - aa[1] / 100, t))
    return pairs, bush, where, vs
def main(label):
    pairs, bush, where, vs = overlaps(label); vehs = pickle.load(open(T.WORK + '/veh_%s.pkl' % label, 'rb')); out = set(bush)
    adj = collections.defaultdict(dict)
    for (i, j), s in pairs.items():
        if s > 0.5 and i not in out and j not in out: adj[i][j] = s; adj[j][i] = s
    while True:
        worst = max(adj, key=lambda i: sum(adj[i].values()), default=None)
        if worst is None or not adj[worst]: break
        out.add(worst)
        for j in list(adj[worst]): del adj[j][worst]
        del adj[worst]
        for j in [j for j in adj if not adj[j]]: del adj[j]
    old = pickle.load(open(T.WORK + '/drop_%s.pkl' % label, 'rb'))['names'] if os.path.exists(T.WORK + '/drop_%s.pkl' % label) and os.environ.get('NO_DROP') != '1' else []
    names = sorted(set(old) | {vehs[i]['name'] for i in out})
    pickle.dump(dict(names=names, bus=len(bush), pair_seconds=float(sum(pairs.values())), pairs=len(pairs), of=len(vehs) + len(old)), open(T.WORK + '/drop_%s.pkl' % label, 'wb'))
    print(label, 'vehicles', len(vehs), '| pairs overlapping', len(pairs), 'pair-seconds %.0f' % sum(pairs.values()), '| inside a bus', len(bush), '(%.0f s)' % sum(bush.values()), '| taken out now', len(out), 'in all', len(names))
if __name__ == '__main__':
    for a in sys.argv[1:]: main(a)
