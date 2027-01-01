"""Does The Avenue's outside leave free what has to stay free?  (Job 50.)     python test_outside.py          Python 3.11, pip install bpy numpy          reads out/*.json.gz, openings.json, materials.json
Closed bodies, flicker, the car's drive and the ways on foot with both files together are in ../kit_test.py; the survey is in ../kit_laser_r2.py."""
import gzip, json, math, os, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import make_avenue_r2 as IN
from kit_parts import on
load = lambda f: json.load(gzip.open(os.path.join(HERE, 'out', f), 'rt')); A, B = load('avenue_r2.json.gz'), load('avenue_outside_r2.json.gz'); O = np.array(A['origin'], float); J = json.load(open(os.path.join(HERE, 'openings.json'), encoding='utf-8')); M = {m['name']: m for m in json.load(open(os.path.join(HERE, 'materials.json'), encoding='utf-8'))}; bad = []
def must(ok, s):
    if not ok: bad.append(s); print('   WRONG: ' + s)
def tree(*files):
    V, F, n = [], [], 0
    for j in files:
        for p, q in j['pieces'].items():
            for d in q.values() if p != 'arms_down' else (): V += d['v']; F += [[i + n for i in f] for f in d['f']]; n = len(V)
    return BVHTree.FromPolygons(V, F, all_triangles=True)
T, W = tree(B), tree(A, B)          # the outside alone, both together
def hit(t, p, q): p, q = Vector([a - b for a, b in zip(p, O)]), Vector([a - b for a, b in zip(q, O)]); d = (q - p).length; return d > 1e-6 and t.ray_cast(p, (q - p) / d, d)[0] is not None
must(A['origin'] == B['origin'] and not set(A['pieces']) & set(B['pieces']), 'not the same origin, or a piece in both')
print('openings: straight lines through each, one every 0.1 m, 0.8 m before it to 0.8 m behind it')
for o in J['openings']:
    a, b = np.array(o['from']), np.array(o['to']); L = np.hypot(*(b - a)); t = (b - a) / L; n = np.array([t[1], -t[0]]); k = h = 0
    for u in np.arange(.06, L - .05, .1):
        for z in np.arange(o['z'][0] + .03, o['z'][1], .1): p = a + t * u; k += 1; h += hit(W, (*(p - n * .8), z), (*(p + n * .8), z))
    print('   %s: %d lines, %d touch something' % (o['what'], k, h)); must(h == 0, o['what'] + ' is not free')
print('ramps: lines up, across and along, from 0.05 m over the surface to 2.2 m, against the outside alone')
for w, (L, TAB) in IN.RAMP.items():
    n = h = 0; gap = []
    for k in range(5):
        far = lambda s: L[-1][4] - s if w == 'E' else s; top = lambda q, d: IN.Z[k + 1] + on(TAB, q[4]) - on(IN.BANK[w], q[4]) * d; P = lambda q, d, z: (*IN.side(q, d), top(q, d) + z); D = np.arange(-IN.OUTER + .02, IN.IN - .1, .3)
        for i, q in enumerate(L):
            for d in D: n += 1; h += hit(T, P(q, d, .05), P(q, d, 2.2))
            for z in (.1, .5, 1.0, 1.5, 2.0):
                n += 1; h += hit(T, P(q, D[0], z), P(q, D[-1], z))
                if i: n += len(D); h += sum(hit(T, P(L[i - 1], d, z), P(q, d, z)) for d in D)
            for z in (.05, .2, .34):          # how far the nearest plank or band stands from the low wall at the ramp's edge
                e = P(q, -IN.OUTER - .151, z); r = T.ray_cast(Vector([a - b for a, b in zip(e, O)]), Vector((-q[3], q[2], 0)), 1.5)
                if r[0] is not None: gap.append(r[3])
    print('   %s: %d lines, %d touch something; from the edge of the ramp to the nearest plank, band or plant 0.05 to 0.34 m over its surface: %.2f m at least, %.2f m in the middle' % (dict(E='east ramps', W='west ramps')[w], n, h, min(gap), np.median(gap))); must(h == 0, 'something stands in the %s ramps' % w); must(min(gap) > .02, 'a plank touches a ramp')
print('materials and pictures')
for j in (A, B):
    for p, q in j['pieces'].items():
        for m in q: must(m in M, m + ' is not in materials.json')
for m, q in M.items():
    for k in ('picture', 'normal', 'mask'): must(k not in q or os.path.exists(os.path.join(HERE, q[k])), '%s: no %s' % (m, q.get(k)))
v = np.concatenate([np.array(q['timber']['uv']) for q in B['pieces'].values() if 'timber' in q]); print('   planks: v from %.2f to %.2f m on a picture of %.2f m, so its foot with the moss shows once' % (v[:, 1].min(), v[:, 1].max(), M['timber']['tile_m'])); must(v[:, 1].max() < M['timber']['tile_m'], 'the moss shows again at a head')
for m in ('timber', 'ivy'):
    R = []
    for q in B['pieces'].values():
        if m in q: d = q[m]; P, U, f = np.array(d['v']), np.array(d['uv']), np.array(d['f']); a = np.linalg.norm(np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]), axis=1); e, g = U[f[:, 1]] - U[f[:, 0]], U[f[:, 2]] - U[f[:, 0]]; R.append(np.c_[abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]) / a, a])
    R = np.concatenate(R); s = R[:, 1] * ((R[:, 0] > .6) & (R[:, 0] < 1.5)); print('   %s: on %.1f %% of its surface a metre of the picture is a metre (within a quarter)' % (m, 100 * s.sum() / R[:, 1].sum())); must(s.sum() / R[:, 1].sum() > .8, m + ': its picture is stretched')
n = sum(len(d['f']) for q in B['pieces'].values() for d in q.values()); print('%d triangles outside, 60000 allowed' % n); must(n <= 60000, 'too many triangles')
print('\n' + ('%d WRONG' % len(bad) if bad else 'all right')); sys.exit(1 if bad else 0)
