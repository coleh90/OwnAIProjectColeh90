"""Does a car park stand where the laser saw it?  As kit_laser.py, but fair to beams that came in from the side and to thin things.     Claude, 1 January 2027, for Project Bracknell.
    python kit_laser_r2.py <folder or out/NAME.json.gz> <in/laser_NAME.csv.gz> [pieces to leave out ...] [not=E1,N1,E2,N2 ...] [also=<another file of the same out/, such as the outside>]          Python 3.11, pip install bpy numpy

kit_laser.py compares every first return with the HIGHEST surface straight under or over it.  That is right for a closed roof.  Over an open car park the true building itself would fail: over the round tower's the survey's own top surface gets no more than 83 % there, because
- the laser looks down at a slant, up to about 24 degrees here: one beam in ten goes in under the top deck and hits a lower floor, a rail or a column;
- a beam is about half a metre wide where it lands, and its place is good to about 0.25 m: the first thing its rim touches sends the echo, so a rail 5 cm thick shows as a band half a metre wide.
So a point that isn't within 15 cm of the highest surface gets a second look: is there a surface of the model within 0.25 m beside it and 15 cm over or under it, and could the laser see that surface, along a straight line no more than 24 degrees from upright with nothing of the model in its way?
Lower floors, rails and columns are tested that way, not left out.  The rest is the same as there: nine in ten within 15 cm, the middle one within 5 cm, no 4 m cell more than 30 cm off."""
import gzip, json, math, os, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D, S = os.path.abspath(sys.argv[1]), sys.argv[2]; BOX = [tuple(map(float, a[4:].split(','))) for a in sys.argv[3:] if a.startswith('not=')]; ALSO = [a[5:] for a in sys.argv[3:] if a.startswith('also=')]; HIDE = {a for a in sys.argv[3:] if not a.startswith(('not=', 'also='))} | {'closed', 'arms_down'}
FILE = D if D.endswith('.json.gz') else os.path.join(D, 'out', next(f for f in sorted(os.listdir(os.path.join(D, 'out'))) if f.endswith('.json.gz') and 'outside' not in f)); print(' and '.join([os.path.basename(FILE)] + ALSO) + (' without ' + ', '.join(sorted(HIDE - {'closed', 'arms_down'})) if HIDE - {'closed', 'arms_down'} else ''))
J = [json.load(gzip.open(f, 'rt')) for f in [FILE] + [os.path.join(os.path.dirname(FILE), a) for a in ALSO]]; O = np.array(J[0]['origin'], float); V, F, W, n = [], [], [], 0
for j, p, q in ((j, p, q) for j in J for p, q in j['pieces'].items()):
    if p in HIDE: continue
    for m, d in q.items(): v = np.array(d['v'], float) + np.array(j['origin'], float) - O; V.append(v); F.append(np.array(d['f'], int) + n); W += [p + ' ' + m] * len(d['f']); n += len(v)
V, F = np.concatenate(V), np.concatenate(F); T = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True); top = V[:, 2].max() + 20
L = np.loadtxt(gzip.open(S, 'rt'), delimiter=',', skiprows=1); L = L[L[:, 3] == 1]
for a, b, c, e in BOX: L = L[~((L[:, 0] > min(a, c)) & (L[:, 0] < max(a, c)) & (L[:, 1] > min(b, e)) & (L[:, 1] < max(b, e)))]
P = L[:, :3] - O; d = np.full(len(P), np.nan); side = np.zeros(len(P), bool); what = {}
SKY = [Vector((0, 0, 1))] + [Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))) for t in (math.radians(x) for x in (4, 8, 12, 16, 20, 24)) for a in (k * math.pi / 6 for k in range(12))]; DISC = [(0.0, 0.0)] + [(r * math.cos(k * math.pi / 4 + r), r * math.sin(k * math.pi / 4 + r)) for r in (.12, .25) for k in range(8)]
def second(x, y, z):
    """(how far off in height, what) the surface beside this point that the laser could see, or None"""
    C = []
    for u, v in DISC:
        h = T.ray_cast((x + u, y + v, z + .15), (0, 0, -1), .30)
        if h[0] is not None: C.append((abs(h[0][2] - z), h[0][2] - z, h[0] + Vector((0, 0, .02)), h[2]))
    q, nn, k, _ = T.find_nearest(Vector((x, y, z)), .25)
    if q is not None and abs(q[2] - z) <= .15: C += [(.01 + abs(q[2] - z), q[2] - z, q + nn * .02, k), (.02 + abs(q[2] - z), q[2] - z, q - nn * .02, k)]
    for _, e, g, k in sorted(C, key=lambda c: c[0]):
        if any(T.ray_cast(g, u)[0] is None for u in SKY): return e, W[k]
for i, (x, y, z) in enumerate(P):
    h = T.ray_cast((x, y, top), (0, 0, -1))[0]
    if h is None: continue
    d[i] = h[2] - z
    if abs(d[i]) > .15:
        r = second(x, y, z)
        if r: d[i] = r[0]; side[i] = True; what[r[1]] = what.get(r[1], 0) + 1
on = np.isfinite(d); a = abs(d[on]); print('%d first returns over the model, %d of them from the side or from a rim; the middle one %.3f m off (model minus laser %+.3f); within 15 cm %.1f %%, within 50 cm %.1f %%' % (on.sum(), side.sum(), np.median(a), np.median(d[on]), 100 * (a <= .15).mean(), 100 * (a <= .5).mean()))
if side.any(): print('those hit: ' + ', '.join('%s %d' % q for q in sorted(what.items(), key=lambda q: -q[1])[:9]))
C = 4.; k = np.floor(P[on, :2] / C).astype(int); bad = []
for c in np.unique(k, axis=0):
    m = (k == c).all(1)
    if m.sum() >= 8 and abs(np.median(d[on][m])) > .3: bad.append((round(float(O[0] + (c[0] + .5) * C), 1), round(float(O[1] + (c[1] + .5) * C), 1), round(float(np.median(d[on][m])), 2)))
print('%d of %d cells of 4 m more than 30 cm off' % (len(bad), len(np.unique(k, axis=0))) + (': ' + ', '.join('E %.1f N %.1f %+.2f' % b for b in bad[:14]) + (' ...' if len(bad) > 14 else '') if bad else ''))
if os.environ.get('POINTS'): np.savetxt(os.environ['POINTS'], np.c_[L[on, :3], d[on], side[on]], fmt='%.2f', delimiter=',', header='E,N,z,model minus laser,second look')
ok = np.median(a) < .05 and (a <= .15).mean() > .9 and not bad; print('all right' if ok else 'NOT YET'); sys.exit(0 if ok else 1)
