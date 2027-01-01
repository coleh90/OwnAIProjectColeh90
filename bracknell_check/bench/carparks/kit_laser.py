"""Does a car park stand where the laser saw it?          python kit_laser.py <folder or out/NAME.json.gz> <in/laser_NAME.csv.gz> [pieces to leave out ...] [not=E1,N1,E2,N2 ...]          Python 3.11, pip install bpy numpy

Reads only out/*.json.gz and the survey's points (E, N, z, first, class).  For every first return over the shape: how far is the highest surface of the model above or below it?  Flown on 18 January 2020 about 3:30 at night, so hardly a car stood on the decks.
Good enough: nine in ten within 15 cm, the middle one within 5 cm, and no 4 m cell of the top deck more than 30 cm off.  Only points over the model count, so trees beside it do no harm.  not=E1,N1,E2,N2 leaves a box out (a neighbour's roof, a tree over the edge): name each one in RESULTS.md."""
import gzip, json, os, sys
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
D, S = os.path.abspath(sys.argv[1]), sys.argv[2]; BOX = [tuple(map(float, a[4:].split(','))) for a in sys.argv[3:] if a.startswith('not=')]; HIDE = {a for a in sys.argv[3:] if not a.startswith('not=')} | {'closed', 'arms_down'}
FILE = D if D.endswith('.json.gz') else os.path.join(D, 'out', next(f for f in sorted(os.listdir(os.path.join(D, 'out'))) if f.endswith('.json.gz'))); print(os.path.basename(FILE))
J = json.load(gzip.open(FILE, 'rt')); O = np.array(J['origin'], float); V, F, n = [], [], 0
for p, q in J['pieces'].items():
    if p in HIDE: continue
    for d in q.values(): v = np.array(d['v'], float); V.append(v); F.append(np.array(d['f'], int) + n); n += len(v)
V, F = np.concatenate(V), np.concatenate(F); T = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); top = V[:, 2].max() + 20
L = np.loadtxt(gzip.open(S, 'rt'), delimiter=',', skiprows=1); L = L[L[:, 3] == 1]
for a, b, c, e in BOX: L = L[~((L[:, 0] > min(a, c)) & (L[:, 0] < max(a, c)) & (L[:, 1] > min(b, e)) & (L[:, 1] < max(b, e)))]
P = L[:, :3] - O; d = np.full(len(P), np.nan)
for i, (x, y, z) in enumerate(P):
    h = T.ray_cast((x, y, top), (0, 0, -1))[0]
    if h is not None: d[i] = h[2] - z
on = np.isfinite(d); a = abs(d[on]); print('%d first returns over the model; the middle one %.2f m off (model minus laser %+.2f); within 15 cm %.0f %%, within 50 cm %.0f %%' % (on.sum(), np.median(a), np.median(d[on]), 100 * (a < .15).mean(), 100 * (a < .5).mean()))
C = 4.; k = np.floor(P[on, :2] / C).astype(int); bad = []
for c in np.unique(k, axis=0):
    m = (k == c).all(1)
    if m.sum() >= 8 and abs(np.median(d[on][m])) > .3: bad.append((round(float(O[0] + (c[0] + .5) * C), 1), round(float(O[1] + (c[1] + .5) * C), 1), round(float(np.median(d[on][m])), 2)))
print('%d of %d cells of 4 m more than 30 cm off' % (len(bad), len(np.unique(k, axis=0))) + (': ' + ', '.join('E %.1f N %.1f %+.2f' % b for b in bad[:12]) + (' ...' if len(bad) > 12 else '') if bad else ''))
ok = np.median(a) < .05 and (a < .15).mean() > .9 and not bad; print('all right' if ok else 'NOT YET'); sys.exit(0 if ok else 1)
