"""Tests for the eight (job 42).     python test_people.py [drivers] [walkers] [names ...]          pip install bpy numpy scipy          they read only out/*.json.gz and the cars' data in ../cars
drivers: 4,000 to 7,000 triangles; sizes; no gap at neck, wrists, hips, ankles (looks from all round never meet the back of a face); hands on the rim, not in it; nothing in the wheel, nothing through the door of the narrowest car
walkers: 1.55 to 1.90 m tall on their feet; the same looks for gaps, standing and in every third of the 24 poses; the feet stand on the ground and do not slide"""
import gzip, json, math, os, sys, time
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); bad = []; t0 = time.time(); ARG = sys.argv[1:]; WHAT = [a for a in ARG if a in ('drivers', 'walkers')] or ['drivers', 'walkers']; ONLY = [a for a in ARG if a not in WHAT]
def must(ok, s):
    if not ok: bad.append(s); print('   WRONG: ' + s)
    return ok
def load(f): J = json.load(gzip.open(os.path.join(HERE, 'out', f), 'rt')); return J, {k: next(iter(q.values())) for k, q in J['pieces'].items() if not ONLY or any(o in k for o in ONLY)}
def tree(V, T): return BVHTree.FromPolygons([tuple(q) for q in np.asarray(V, float).tolist()], [tuple(q) for q in np.asarray(T).tolist()], all_triangles=True)
def gaps(V, T, spots, seed=0, each=1500):
    """looks from outside at the places where two parts meet; how many see the inside of a surface first"""
    B = tree(V, T); r = np.random.default_rng(seed); n = 0; wrong = []
    for name, c, size in spots:
        D = r.normal(size=(each, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; A = np.asarray(c) + r.normal(size=(each, 3)) * size
        for d, a in zip(D, A):
            h, m, i, l = B.ray_cast(Vector(a + d * 1.6), Vector(-d)); n += 1
            if h is not None and m.dot(Vector(-d)) > .02: wrong.append((name, [round(float(q), 3) for q in h]))
    return n, wrong
def drivers():
    low = []; J, P = load('drivers.json.gz'); K = json.load(open(os.path.join(HERE, '..', 'cars', 'unreal_drive', 'drive_kinds.json')))['kinds']; a = math.radians(26.05); u = np.array([math.sin(a), 0, math.cos(a)]); y = np.array([0, 1., 0]); f = np.array([math.cos(a), 0, -math.sin(a)]); room = min(k['box']['width'] / 2 - k['eye'][1] for k in K.values()) / 100 - .15; roof = min((k['box']['height'] - k['steering']['middle'][2], n) for n, k in K.items()); print('drivers   (the narrowest car leaves %.0f cm from the driver\'s middle to the door\'s inner side; the lowest roof, %s, is %.0f cm over the middle of the wheel)' % (room * 100, roof[1], roof[0]))
    for k, q in P.items():
        V, T = np.array(q['v'], float), np.array(q['f']); W = np.array(J['parts'])[np.array(q['part'])]; vp = np.empty(len(V), object); vp[T.ravel()] = np.repeat(W, 3); must(4000 <= len(T) <= 7000, '%s: %d triangles' % (k, len(T))); c = V @ np.array([u, y, f]).T; rim = np.hypot(np.hypot(c[:, 0], c[:, 1]) - .180, c[:, 2]); hand = np.isin(vp, ['handL', 'handR']); hd = rim[hand].min(); el = rim[~hand].min(); touch = [np.sort(rim[vp == h])[:12].mean() for h in ('handL', 'handR')]; disc = (np.hypot(c[:, 0], c[:, 1]) < .165) & (np.abs(c[:, 2]) < .035) & ~hand; M = q['marks']; n, w = gaps(V, T, [(m, p, .035 if m != 'hips' else .09) for m, p in M.items()]); side = V[:, 1].min(); up = roof[0] / 100 - .045 - V[:, 2].max(); low.append((V[:, 2].min(), V[np.isin(vp, ['top', 'hair', 'head']), 0].min(), V[(vp == 'legs') & (V[:, 0] < -.25), 2].min(), k))
        print('   %-10s %d triangles; hands %.1f and %.1f mm off the rim\'s skin, deepest %.1f mm in it; everything else at least %.0f mm from the rim; to the door %.0f cm, to that roof %.0f; %d looks at neck, wrists, hips, ankles: %d gaps' % (k, len(T), *[(q_ - .0165) * 1e3 for q_ in touch], max(0, .0165 - hd) * 1e3, (el - .0165) * 1e3, (room + side) * 100, up * 100, n, len(w))); must(up > .04, '%s: %.0f cm to the roof' % (k, up * 100))
        must(hd > .0165 - .0025, '%s: a hand is %.1f mm in the rim' % (k, (.0165 - hd) * 1e3)); must(max(touch) < .0165 + .006, '%s: a hand does not lie on the rim' % k); must(el > .0165 + .008, '%s: something but the hands touches the wheel' % k); must(not disc.any(), '%s: something stands in the wheel' % k); must(side > -room, '%s: %.0f mm through the door' % (k, (-side - room) * 1e3)); must(len(w) <= 2, '%s: gaps at %s' % (k, w[:3]))
    print('   what a seat has to leave free, from the middle of the wheel: the back reaches %.0f cm behind it (%s), the seat of the trousers %.0f cm under it (%s), the soles %.0f cm (%s)' % (-100 * min(q[1] for q in low), min(low, key=lambda q: q[1])[3][10:], -100 * min(q[2] for q in low), min(low, key=lambda q: q[2])[3][10:], -100 * min(q[0] for q in low), min(low)[3][10:]))
def walkers():
    J, P = load('walkers.json.gz'); print('walkers')
    for k, q in P.items():
        V, T = np.array(q['v'], float), np.array(q['f']); W = np.array(J['parts'])[np.array(q['part'])]; vp = np.empty(len(V), object); vp[T.ravel()] = np.repeat(W, 3); must(4000 <= len(T) <= 7000, '%s: %d triangles' % (k, len(T))); tall = V[np.isin(vp, ['head', 'hair']), 2].max(); must(1.55 <= tall <= 1.90, '%s is %.2f m tall' % (k, tall)); n, w = gaps(V, T, [(m, p, .035 if m != 'hips' else .09) for m, p in q['marks'].items()]); A = np.array(q['poses'], float).reshape(len(q['poses']), -1, 3) / 1e4; wp = []; low = A[..., 2].min(1); up = []
        for i in range(0, len(A), 3): c = A[i]; f = lambda name: c[vp == name]; S = [('neck', f('head')[np.argsort(f('head')[:, 2])[:12]].mean(0), .03)] + [('wrist', f('hand' + s)[np.argsort(-f('hand' + s)[:, 2])[:8]].mean(0), .025) for s in 'LR'] + [('ankle', f('shoe' + s)[np.argsort(-f('shoe' + s)[:, 2])[:8]].mean(0), .025) for s in 'LR'] + [('hips', c[(vp == 'legs')][np.argsort(-c[vp == 'legs'][:, 2])[:20]].mean(0), .09)]; n2, w2 = gaps(c, T, S, i, 400); wp += w2; n += n2
        feet = np.isin(vp, ['shoeL', 'shoeR']); slide = []
        for i in range(len(A)):
            a, b = A[i], A[(i + 1) % len(A)]; m = feet & (a[:, 2] < .012) & (b[:, 2] < .012)
            if m.sum() > 3: slide.append(abs(np.median(a[m, 0] - b[m, 0]) - q['stride'] / len(A)))
        print('   %-10s %.2f m tall, %d triangles; one whole step %.2f m; lowest corner %.1f to %.1f mm; a standing foot slides %.0f mm a pose at most, %.0f on average; %d looks: %d gaps standing, %d walking' % (k, tall, len(T), q['stride'], low.min() * 1e3, low.max() * 1e3, max(slide) * 1e3, np.mean(slide) * 1e3, n, len(w), len(wp))); must(len(w) <= 2, '%s: gaps at %s' % (k, w[:3])); must(len(wp) <= 6, '%s: gaps while walking: %d, e.g. %s' % (k, len(wp), wp[:3])); must(np.mean(slide) < .012, '%s: his feet slide' % k); must(abs(low).max() < .003, '%s: feet not on the ground' % k)
for w in WHAT: dict(drivers=drivers, walkers=walkers)[w]()
print('\n%s   (%.0f s)' % ('%d THINGS ARE WRONG' % len(bad) if bad else 'all right', time.time() - t0)); sys.exit(bool(bad))
