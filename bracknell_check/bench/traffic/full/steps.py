"""How full can it be?  Judges runs of l4_run.py (job 32).   python3 steps.py 1730 name=folder [name=folder ...]       (the folders that LIGHTS_WORK named)

For each run: cars in the hour, cars given up (stood 170 s in one place), cars that stand after 5, 15 ... 55 minutes, and for each junction with lights how many different cars passed one of its lines in the hour."""
import collections, json, os, sys
import numpy as np
def one(W, label):
    Z = np.load(os.path.join(W, 'sim_%s.npz' % label)); D = json.load(open(os.path.join(W, 'groups.json'))); S = json.load(open(os.path.join(W, 'shown_%s.json' % label))); lanes = Z['lanes'].tolist(); at = {l: i for i, l in enumerate(lanes)}; dt = float(Z['dt']); n = Z['n']; k = np.repeat(np.arange(len(n)), n)
    o = np.lexsort((k, Z['v'])); v, l, p, k = Z['v'][o], Z['l'][o], Z['p'][o], k[o]; bus = np.array([str(x).startswith('bus') for x in Z['veh']]); same = np.r_[v[1:] == v[:-1], False]; stay = np.r_[False, (v[1:] == v[:-1]) & (l[1:] == l[:-1]) & (np.abs(p[1:] - p[:-1]) < .15)]; car = ~bus[v]
    stand = [float((stay & car & (k * dt >= m * 60 - 60) & (k * dt < m * 60 + 60)).sum() * dt / 120.0) for m in (5, 15, 25, 35, 45, 55)]; T = collections.defaultdict(set)
    for g in D['groups']:
        for q, (pos, *_) in g['lanes'].items():
            if q not in at: continue
            i = np.flatnonzero((l[:-1] == at[q]) & (p[:-1] < pos + .5) & same[:-1]); go = (l[i + 1] != at[q]) | (p[i + 1] >= pos + .5); T[g['id'].split('/')[0]].update(v[i[go]].tolist())
    ids = set(np.flatnonzero(~bus).tolist()) & set(np.unique(v).tolist()); return dict(cars=len(ids), given=len(S['given_up']), stand=stand, most=int(n.max()), through={s: len(q & ids) for s, q in T.items()})
def main(label, runs):
    R = {n: one(W, label) for n, W in runs}; print('| | cars in the hour | given up | standing after 5, 15, 25, 35, 45, 55 min |\n|---|---|---|---|')
    for n, r in R.items(): print('| %s | %d | %d (%.1f %%) | %s |' % (n, r['cars'], r['given'], 100.0 * r['given'] / r['cars'], ', '.join('%.0f' % q for q in r['stand'])))
    big = sorted({s for r in R.values() for s in r['through']}, key=lambda s: -max(r['through'].get(s, 0) for r in R.values()))[:int(os.environ.get('MOST', 12))]; print('\ncars through\n| junction | %s |\n|---|%s' % (' | '.join(R), '---|' * len(R)))
    for s in big: print('| %s | %s |' % (s.replace('_', ' '), ' | '.join('%d' % r['through'].get(s, 0) for r in R.values())))
    return R
if __name__ == '__main__': main(sys.argv[1], [a.split('=', 1) for a in sys.argv[2:]])
