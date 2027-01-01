"""Can one look in under the lowest floor of a car park from the street?     Claude, 1 January 2027, for Project Bracknell.
    python kit_under.py <folder> <in/ground_NAME.csv.gz> [also=<another file of out/>]          Python 3.11, pip install bpy numpy shapely

The ground has to lie lower inside the outline than outside (openings.json), or it would come up through the floors.  So at the edge a slit can open between the pavement and the lowest floor, and one looks into nothing.
Every half metre along the outline a line goes in from 7 m outside (stair towers stand out before it) to 3.8 m inside, 5, 20 and 40 cm over the survey's ground there, and, because the ground of the game slopes down to the outline, 20 and 40 cm under it.  It has to meet a wall, or come out over a floor."""
import gzip, json, math, os, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely import contains_xy
from shapely.geometry import Polygon
D = os.path.abspath(sys.argv[1]); ALSO = [a[5:] for a in sys.argv[3:] if a.startswith('also=')]; FILE = next(f for f in sorted(os.listdir(os.path.join(D, 'out'))) if f.endswith('.json.gz') and 'outside' not in f and 'blinds' not in f); V, F, n = [], [], 0; O = None
for f in [FILE] + ALSO:
    J = json.load(gzip.open(os.path.join(D, 'out', f), 'rt')); O = J['origin'] if O is None else O; assert J['origin'] == O
    for p, q in J['pieces'].items():
        for d in q.values() if p not in ('arms_down', 'closed', 'blinds') else (): V += d['v']; F += [[i + n for i in t] for t in d['f']]; n = len(V)
T = BVHTree.FromPolygons(V, F, all_triangles=True); O = np.array(O, float); G = np.loadtxt(gzip.open(sys.argv[2], 'rt'), delimiter=',', skiprows=1); J = json.load(open(os.path.join(D, 'openings.json'), encoding='utf-8')); g = J['ground']; g = g if isinstance(g, list) else [g]; RING = [[float(v) for v in p[:2]] for p in next(q['outline'] for q in g if len(q.get('outline', [])) > 2)]; POLY = Polygon(RING).buffer(0); C = np.array(POLY.exterior.coords); OUT = G[~contains_xy(POLY.buffer(.5), G[:, 0], G[:, 1])]
def ray(p, q): p, q = Vector([a - b for a, b in zip(p, O)]), Vector([a - b for a, b in zip(q, O)]); d = (q - p).length; return T.ray_cast(p, (q - p) / d, d)
L = []; s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
for c in np.arange(.25, s[-1], .5):
    i = min(int(np.searchsorted(s, c)) - 1, len(C) - 2); t = (C[i + 1] - C[i]) / (s[i + 1] - s[i]); p = C[i] + t * (c - s[i]); m = np.array([t[1], -t[0]]) * (1 if POLY.exterior.is_ccw else -1); o = p + m * 1.2; r = np.hypot(OUT[:, 0] - o[0], OUT[:, 1] - o[1]); k = np.argsort(r)[:4]; w = 1 / (r[k] + .2); z = float((OUT[k, 2] * w).sum() / w.sum()); bad = []
    for h in (-.4, -.2, .05, .2, .4):
        e = p - m * 3.8; x = ray((*(p + m * 7.0), z + h), (*e, z + h))
        if x[0] is not None: continue          # a wall, a hedge, a column
        a = p - m * 1.5; down = ray((*a, z + h), (*a, z + h - 1.6)); up = ray((*a, z + h), (*a, z + h + 3.5))
        if down[0] is not None and down[1][2] > .5: continue          # in over a floor
        if up[0] is not None: bad.append((h, round(float(up[3]), 2)))          # (nothing over it: that place lies beside the building, the map's outline is wider there)
    L.append((c, p, z, bad))
step = [q for q in L if any(h > 0 for h, _ in q[3])]; deep = [q for q in L if q[3] and not any(h > 0 for h, _ in q[3])]
def groups(Q):
    R = []
    for q in Q: (R[-1].append(q) if R and q[0] - R[-1][-1][0] < 1.1 else R.append([q]))
    return R
print('%s: %d places along %.0f m of outline' % (os.path.basename(D), len(L), s[-1]))
for name, Q in (('one looks in under it, over the ground', step), ('only where the ground slopes down before the wall', deep)):
    print('%s: %d places' % (name, len(Q)))
    for R in groups(Q): print('   E %.1f N %.1f to E %.1f N %.1f, ground %.2f to %.2f m, heights over it %s' % (*R[0][1], *R[-1][1], min(q[2] for q in R), max(q[2] for q in R), sorted({h for q in R for h, _ in q[3]})))
print('\n' + ('all right' if not step else 'LOOK')); sys.exit(0 if not step else 1)
