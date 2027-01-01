"""Is the closed car park really closed?     Claude, 1 January 2027, for Project Bracknell.
    python test_closed.py          needs numpy, shapely and mathutils (or bpy), like ../kit_test.py

Through every opening that openings.json names, rays go in from outside, every 10 cm, 0.3 to 1.7 m over the ground.  With the piece `closed` each of them has to end on it; without it most of them go in, or the test would prove nothing.  Then all round the building: is there any other place where one walks in?"""
import gzip, json, math, os
try: from mathutils import Vector; from mathutils.bvhtree import BVHTree
except ImportError: import bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); B = json.load(gzip.open(os.path.join(HERE, 'out', 'high_street_r2.json.gz'), 'rt')); O = B['origin']; L = json.load(open(os.path.join(HERE, 'openings.json')))['openings']
def tree(pick):
    V, F, n = [], [], 0
    for p, q in B['pieces'].items():
        for d in q.values() if pick(p) else (): V += d['v']; F += [[i + n for i in f] for f in d['f']]; n = len(V)
    return BVHTree.FromPolygons(V, F)
CLOSED, REST = tree(lambda p: p == 'closed'), tree(lambda p: p not in ('closed', 'arms_up', 'arms_down')); mid = [sum(q[0] for o in L for q in (o['from'], o['to'])) / 2 / len(L), sum(q[1] for o in L for q in (o['from'], o['to'])) / 2 / len(L)]; bad = 0
for o in L:
    a, b = o['from'], o['to']; w = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[0] - a[0]) / w, (b[1] - a[1]) / w); n = (u[1], -u[0]); c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    out = None
    for s in (1, -1):          # which side is outside: there nothing stands over one's head, 9 m before the opening
        if REST.ray_cast(Vector((c[0] + n[0] * 9 * s - O[0], c[1] + n[1] * 9 * s - O[1], o['z'][0] + 1.0)), Vector((0, 0, 1)), 40)[0] is None: out = s
    if out is None: print('   WRONG: no outside found for', o['what']); bad += 1; continue
    shut = free = total = 0
    for i in range(1, int(w / .1)):
        for h in [.3 + .2 * k for k in range(8)]:
            z = o['z'][0] + h; p = Vector((a[0] + u[0] * i * .1 + n[0] * 9 * out - O[0], a[1] + u[1] * i * .1 + n[1] * 9 * out - O[1], z)); d = Vector((-n[0] * out, -n[1] * out, 0)); total += 1
            x, y = CLOSED.ray_cast(p, d, 9.6), REST.ray_cast(p, d, 9.6); free += y[0] is None; shut += x[0] is not None and (y[0] is None or x[3] <= y[3]) or y[0] is not None
    ok = shut == total and free > .5 * total; bad += not ok; print('   %s %-62s %4d rays, %4d would go in, %d of them stopped by the boards' % ('ok   ' if ok else 'WRONG', o['what'][:62], total, free, free - (total - shut)))
# all round the building: is there any other place where somebody 0.44 m wide and 1.75 m tall walks in, a step of up to 0.45 m allowed?
import numpy as np
G = np.loadtxt(gzip.open(os.path.join(HERE, '..', 'in', 'ground_high_street.csv.gz'), 'rt'), delimiter=',', skiprows=1); g = json.load(open(os.path.join(HERE, 'openings.json')))['ground']; g = g if isinstance(g, list) else [g]; RING = [q['outline'] for q in g if len(q.get('outline', [])) > 2][0]; C = np.array([[float(v) for v in q[:2]] for q in RING]); C = C if np.hypot(*(C[0] - C[-1])) < .01 else np.vstack([C, C[:1]]); turn = 1 if (C[:-1, 0] * C[1:, 1] - C[1:, 0] * C[:-1, 1]).sum() > 0 else -1
from shapely import contains_xy; from shapely.geometry import Polygon
OUT = G[~contains_xy(Polygon(C).buffer(.5), G[:, 0], G[:, 1])]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]
def gaps(trees):
    L = []
    for c in np.arange(.125, s[-1], .25):
        i = min(int(np.searchsorted(s, c)) - 1, len(C) - 2); t = (C[i + 1] - C[i]) / (s[i + 1] - s[i]); m = np.array([t[1], -t[0]]) * turn; p = C[i] + t * (c - s[i]); o = p + m * 1.2; r = np.hypot(OUT[:, 0] - o[0], OUT[:, 1] - o[1]); k = np.argsort(r)[:4]; w = 1 / (r[k] + .2); z = float((OUT[k, 2] * w).sum() / w.sum()); free = True
        for side in (-.22, 0.0, .22):
            for h in (.45, .8, 1.15, 1.5, 1.75):
                a = p + m * 7.0 + t * side; free = free and all(T.ray_cast(Vector((a[0] - O[0], a[1] - O[1], z + h)), Vector((-m[0], -m[1], 0)), 8.8)[0] is None for T in trees)
        e = p - m * 1.6; f = trees[-1].ray_cast(Vector((e[0] - O[0], e[1] - O[1], z + 1.0)), Vector((0, 0, -1)), 2.2)
        if free and f[0] is not None and f[1][2] > .5: L.append((c, p, z, f[0][2] - z))
    return L
before, now = gaps([REST]), gaps([CLOSED, REST]); print('   all round, every 25 cm of %.0f m: without the boards one walks in at %d places, with them at %d%s' % (s[-1], len(before), len(now), ''.join('\n      E %.1f N %.1f, ground %.2f m, the floor inside %+.2f' % (*q[1], *q[2:]) for q in now[:12]))); bad += bool(now) or not before
print('all right' if not bad else '%d WRONG' % bad); raise SystemExit(bool(bad))
