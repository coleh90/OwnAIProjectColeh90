"""t8: plans with the cars drawn in, from the game data (work/veh_<label>.pkl): python -I scripts/t8_plans.py 0800 <seconds into the 20 min> name x0 y0 x1 y1 [name x0 y0 x1 y1 ...]"""
import sys, os, pickle, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, tplan, numpy as np
LEN = [4.06, 3.66, 4.30, 4.38, 4.70, 4.62, 4.66, 4.50, 4.42, 4.97]; WID = [1.76, 1.66, 1.80, 1.84, 1.90, 1.81, 1.82, 1.83, 1.83, 1.99]
COL = [(128, 128, 128), (70, 70, 72), (25, 25, 25), (150, 80, 40), (245, 245, 245), (190, 190, 190), (40, 40, 190), (60, 110, 50)]
_L = None
def lanes():
    global _L
    if _L is None: Lz = pickle.load(open(T.WORK + '/lanes.pkl', 'rb')); _L = {v['i']: v for v in Lz['lanes'].values()}
    return _L
def pos(q, sv, D=12.0):
    """x, y of the path at sv metres, lane changes blended as the player does"""
    byi = lanes(); pcs = q['pieces']; k = 0
    for j in range(len(pcs)):
        if pcs[j][2] <= sv + 1e-9: k = j
        else: break
    def pt(j, s):
        li, p0, s0, f = pcs[j]; la = byi[li]; d = min(max(p0 + s - s0, 0.0), la['glen']); return np.array([np.interp(d, la['cum'], la['P'][:, 0]), np.interp(d, la['cum'], la['P'][:, 1])])
    a = pt(k, sv); ds = sv - pcs[k][2]
    if pcs[k][3] and k > 0:
        Da = min(D, pcs[k + 1][2] - pcs[k][2]) if k + 1 < len(pcs) else D
        if ds < Da: w = .5 + ds / (2 * Da); w = w * w * (3 - 2 * w); b = pt(k - 1, sv); a = b + (a - b) * w
    if k + 1 < len(pcs) and pcs[k + 1][3]:
        Db = min(D, pcs[k + 1][2] - pcs[k][2])
        if pcs[k + 1][2] - sv < Db: w = .5 - (pcs[k + 1][2] - sv) / (2 * Db); w = w * w * (3 - 2 * w); b = pt(k + 1, sv); a = a + (b - a) * w
    return a
def cars_at(vehs, t, box=None):
    out = []
    for q in vehs:
        if not q['t'][0] <= t <= q['t'][-1]: continue
        s = float(np.interp(t, q['t'], q['s'])); f = pos(q, s)
        if box and not (box[0] - 10 < f[0] < box[2] + 10 and box[1] - 10 < f[1] < box[3] + 10): continue
        r = pos(q, s - 2.6); h = math.atan2(f[1] - r[1], f[0] - r[0]); out.append((f[0], f[1], h, LEN[q['kind']], WID[q['kind']], COL[q['col']]))
    return out
if __name__ == '__main__':
    label = sys.argv[1]; t = float(sys.argv[2]); vehs = pickle.load(open(T.WORK + '/veh_%s.pkl' % label, 'rb')); a = sys.argv[3:]
    for k in range(0, len(a), 5):
        box = [float(v) for v in a[k + 1:k + 5]]; C = cars_at(vehs, t, box); tplan.plan(*box, T.ROOT + '/look/plan_%s_%s.png' % (a[k], label), cars=C, title='%s  %s:%s + %d s   %d cars' % (a[k].replace('_', ' '), label[:2], label[2:], t, len(C)))
        print(a[k], len(C), 'cars')
