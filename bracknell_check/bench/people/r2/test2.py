"""Tests for the people of the second round (job 42).     python test2.py [drivers] [walkers] [names ...]          pip install bpy numpy Pillow          they read only out/*.json.gz, pictures/*_hair.png and the cars' data in ../../cars
both: 4,000 to 7,000 triangles with the hair; numbers and pictures' places in order; no gap at neck, wrists, hips, ankles (looks from all round never meet the back of a face); no hair before the eyes
drivers: hands on the rim, not in it; nothing in the wheel, nothing through the door of the narrowest car or the lowest roof
walkers: 1.55 to 1.90 m tall; the same looks for gaps in every third of the 24 poses; the feet stand on the ground and do not slide; the hair stays out of the clothes"""
import gzip, json, math, os, sys, time
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); bad = []; t0 = time.time(); ARG = sys.argv[1:]; WHAT = [a for a in ARG if a in ('drivers', 'walkers', 'player')] or ['drivers', 'walkers']; ONLY = [a for a in ARG if a not in WHAT]
def must(ok, s):
    if not ok: bad.append(s); print('   WRONG: ' + s)
    return ok
def load(f):
    """-> what the file says, {piece: (body, hair or None)}"""
    J = json.load(gzip.open(os.path.join(HERE, 'out', f), 'rt')); return J, {k: ([q[m] for m in q if not m.endswith('_hair')][0], next((q[m] for m in q if m.endswith('_hair')), None)) for k, q in J['pieces'].items() if not ONLY or any(o in k for o in ONLY)}
def tree(V, T): return BVHTree.FromPolygons(np.asarray(V, float).tolist(), np.asarray(T).tolist(), all_triangles=True)
def form(k, q, h, most=7000):
    """numbers in order, and how many triangles"""
    n = 0
    for name, s in (('body', q), ('hair', h)):
        if s is None: continue
        V, T, U, N = np.array(s['v'], float), np.array(s['f']), np.array(s['uv'], float), np.array(s['n'], float); n += len(T); must(np.isfinite(V).all() and len(V) == len(U) == len(N) and T.min() == 0 and T.max() == len(V) - 1, '%s: %s: numbers out of order' % (k, name)); must((U > -1e-6).all() and (U < 1 + 1e-6).all() or name == 'hair', '%s: %s: a place outside the picture' % (k, name)); must(abs(np.linalg.norm(N, axis=1) - 1).max() < .02, '%s: %s: normals not one long' % (k, name))
        c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); a = np.linalg.norm(c, axis=1); d = (c * N[T].mean(1)).sum(1) / np.maximum(a, 1e-12); must((a < 1e-9).mean() < .01, '%s: %s: %d faces without an area' % (k, name, (a < 1e-9).sum())); must(name == 'hair' or (d < 0).mean() < .02, '%s: %s: %.1f %% of the faces look the wrong way' % (k, name, 100 * (d < 0).mean()))
    must(4000 <= n <= most, '%s: %d triangles' % (k, n)); return n
def gaps(V, T, spots, seed=0, each=1500, skin=None):
    """looks from outside at the places where two parts meet -> how many; those that see the inside of skin first; how many see the inside of cloth (into a sleeve, a collar: that is right, but must stay rare)"""
    B = tree(V, T); r = np.random.default_rng(seed); n = 0; wrong = []; cloth = 0
    for name, c, size in spots:
        D = r.normal(size=(each, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; A = np.asarray(c) + r.normal(size=(each, 3)) * size
        for d, a in zip(D, A):
            h, m, i, l = B.ray_cast(Vector(a + d * 4.), Vector(-d)); n += 1
            if h is not None and m.dot(Vector(-d)) > .02:
                if skin is None or skin[i]: wrong.append((name, [round(float(q), 3) for q in h]))
                else: cloth += 1
    return n, wrong, cloth
def shines(V, T, vp, quiet=None, seed=1, each=12000):
    """does skin come through the cloth?  From 12 mm before the top's cloth, 3 cm and more from its edges, straight in: what comes first must be cloth -> where not.  quiet: triangles that don't count"""
    w = vp[T[:, 0]]; top = np.flatnonzero(w == 'top'); q, inv = np.unique(np.round(V, 4), axis=0, return_inverse=True); inv = inv.ravel(); e = np.sort(np.concatenate([inv[T[top]][:, [0, 1]], inv[T[top]][:, [1, 2]], inv[T[top]][:, [2, 0]]]), 1); k, n = np.unique(e, axis=0, return_counts=True); k = k[n == 1]; rim = np.concatenate([q[k[:, 0]] * (1 - f) + q[k[:, 1]] * f for f in (0, .33, .67)]) if len(k) else np.zeros((1, 3)) + 99
    r = np.random.default_rng(seed); A = V[T[top]]; c = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); a = np.linalg.norm(c, axis=1); i = r.choice(len(top), each, p=a / a.sum()); b = r.dirichlet([1, 1, 1], each); P = (A[i] * b[..., None]).sum(1); N = c[i] / np.maximum(a[i], 1e-12)[:, None]; quiet = np.zeros(len(T), bool) if quiet is None else quiet; far = (np.sqrt(((P[:, None] - rim[None, ::4]) ** 2).sum(2)).min(1) > .03) & ~quiet[top[i]]; B = tree(V, T); out = []
    for p, m in zip(P[far], N[far]):
        h, n_, j, l = B.ray_cast(Vector(p + m * .012), Vector(-m), .030)
        if h is not None and not quiet[j] and w[j] in ('head', 'handL', 'handR') and n_.dot(Vector(m)) > .2: out.append([round(float(x), 3) for x in p])
    return out
SKIN = ('head', 'handL', 'handR', 'eyeL', 'eyeR')
def parts(J, q): V, T = np.array(q['v'], float), np.array(q['f']); W = np.array(J['parts'])[np.array(q['part'])]; vp = np.empty(len(V), object); vp[T.ravel()] = np.repeat(W, 3); return V, T, vp
def sight(k, V, vp, h):
    """how much of what each eye sees ahead (30 degrees to all sides) is covered by hair"""
    if h is None: return 0.
    HV, HT, HU = np.array(h['v'], float), np.array(h['f']), np.array(h['uv'], float); B = tree(HV, HT); I = np.asarray(Image.open(os.path.join(HERE, 'pictures', k.split('_', 2)[2].replace('_hoodie', '') + '_hair.png')))[..., 3] / 255.; a = np.radians(np.repeat([8, 16, 24, 30], 12)); b = np.tile(np.arange(12) * np.pi / 6, 4); D = np.c_[np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)]; n = 0
    for e in ('eyeL', 'eyeR'):
        o = V[vp == e]; o = o[np.argmax(o[:, 0])]
        for d in D:
            p = Vector(o + d * .002); left = .3
            while left > 0:
                z = B.ray_cast(p, Vector(d), left)
                if z[0] is None: break
                x, y, w = HV[HT[z[2]]]; e1, e2, g = y - x, w - x, np.array(z[0]) - x; m = np.linalg.lstsq(np.c_[e1, e2], g, rcond=None)[0]; uv = HU[HT[z[2]]]; uv = uv[0] + m[0] * (uv[1] - uv[0]) + m[1] * (uv[2] - uv[0]); s = len(I)
                if I[min(s - 1, max(0, int((1 - uv[1]) * s))), min(s - 1, max(0, int(uv[0] * s)))] > .4: n += 1; break
                p = z[0] + Vector(d) * .0004; left -= z[3] + .0004
    return n / (2 * len(D))
def drivers(f='drivers.json.gz', most=7000):
    low = []; J, P = load(f); K = json.load(open(os.path.join(HERE, '..', '..', 'cars', 'unreal_drive', 'drive_kinds.json')))['kinds']; a = math.radians(26.05); u = np.array([math.sin(a), 0, math.cos(a)]); y = np.array([0, 1., 0]); fw = np.array([math.cos(a), 0, -math.sin(a)]); room = min(k['box']['width'] / 2 - k['eye'][1] for k in K.values()) / 100 - .15; roof = min((k['box']['height'] - k['steering']['middle'][2], n) for n, k in K.items())
    print('drivers   (the narrowest car leaves %.0f cm from the driver\'s middle to the door\'s inner side; the lowest roof, %s, is %.0f cm over the middle of the wheel)' % (room * 100, roof[1], roof[0]))
    for k, (q, h) in P.items():
        if not k.startswith('SM_Driver'): continue
        tr = form(k, q, h, most); V, T, vp = parts(J, q); A = V if h is None else np.r_[V, np.array(h['v'], float)]; c = A @ np.array([u, y, fw]).T; rim = np.hypot(np.hypot(c[:, 0], c[:, 1]) - .180, c[:, 2]); hand = np.r_[np.isin(vp, ['handL', 'handR']), np.zeros(len(A) - len(V), bool)]; hd = rim[hand].min(); el = rim[~hand].min(); touch = [np.sort(rim[:len(V)][vp == g])[:12].mean() for g in ('handL', 'handR')]; disc = (np.hypot(c[:, 0], c[:, 1]) < .165) & (np.abs(c[:, 2]) < .035) & ~hand; M = q['marks']; n, w, cl = gaps(V, T, [(m, p, .035 if m != 'hips' else .09) for m, p in M.items()], skin=np.isin(vp[T[:, 0]], SKIN)); side = A[:, 1].min(); up = roof[0] / 100 - .045 - A[:, 2].max(); low.append((A[:, 2].min(), V[np.isin(vp, ['top', 'head']), 0].min(), V[(vp == 'legs') & (V[:, 0] < -.25), 2].min(), k)); se = sight(k, V, vp, h)
        sh_ = shines(V, T, vp); must(len(sh_) <= 2, '%s: skin comes through the cloth at %d of 12,000 places, e.g. %s' % (k, len(sh_), sh_[:3]))
        print('   %-10s %d triangles; hands %.1f and %.1f mm off the rim\'s skin, deepest %.1f mm in it; everything else at least %.0f mm from the rim; to the door %.0f cm, to that roof %.0f; hair before the eyes %.0f %%; %d looks at neck, wrists, hips, ankles: %d gaps, %.1f %% see into a sleeve or a collar' % (k[10:], tr, *[(q_ - .0165) * 1e3 for q_ in touch], max(0, .0165 - hd) * 1e3, (el - .0165) * 1e3, (room + side) * 100, up * 100, se * 100, n, len(w), 100 * cl / n)); must(cl < .015 * n, '%s: %.1f %% of the looks go into the clothes' % (k, 100 * cl / n)); must(up > .04, '%s: %.0f cm to the roof' % (k, up * 100)); must(se < .08, '%s: hair covers %.0f %% of what the eyes see' % (k, se * 100))
        must(hd > .0165 - .0025, '%s: a hand is %.1f mm in the rim' % (k, (.0165 - hd) * 1e3)); must(max(touch) < .0165 + .006, '%s: a hand does not lie on the rim' % k); must(el > .0165 + .008, '%s: something but the hands touches the wheel' % k); must(not disc.any(), '%s: something stands in the wheel' % k); must(side > -room, '%s: %.0f mm through the door' % (k, (-side - room) * 1e3)); must(len(w) <= 2, '%s: %d gaps at %s' % (k, len(w), w[:3]))
    print('   what a seat has to leave free, from the middle of the wheel: the back reaches %.0f cm behind it (%s), the seat of the trousers %.0f cm under it (%s), the soles %.0f cm (%s)' % (-100 * min(q[1] for q in low), min(low, key=lambda q: q[1])[3][10:], -100 * min(q[2] for q in low), min(low, key=lambda q: q[2])[3][10:], -100 * min(q[0] for q in low), min(low)[3][10:]))
def walkers(f='walkers.json.gz', most=7000):
    J, P = load(f); print('walkers')
    for k, (q, h) in P.items():
        if not k.startswith('SM_Walker'): continue
        tr = form(k, q, h, most); V, T, vp = parts(J, q); HV = np.array(h['v'], float) if h else np.zeros((0, 3)); tall = max(V[vp == 'head', 2].max(), HV[:, 2].max() if h else 0); must(1.55 <= tall <= (1.92 if most == 7000 else 1.97), '%s is %.2f m tall' % (k, tall)); n, w, cl = gaps(V, T, [(m, p, .035 if m != 'hips' else .09) for m, p in q['marks'].items()], skin=np.isin(vp[T[:, 0]], SKIN)); A = np.array(q['poses'], float).reshape(len(q['poses']), -1, 3) / 1e4; HA = np.array(h['poses'], float).reshape(len(A), -1, 3) / 1e4 if h else None; wp = []; low = A[..., 2].min(1); deep = 0.; top = vp[T[:, 0]] == 'top'
        for i in range(0, len(A), 3):
            c = A[i]; g = lambda name: c[vp == name]; S = [('neck', g('head')[np.argsort(g('head')[:, 2])[:12]].mean(0), .03)] + [('wrist', g('hand' + s)[np.argsort(-g('hand' + s)[:, 2])[:8]].mean(0), .025) for s in 'LR'] + [('ankle', g('shoe' + s)[np.argsort(-g('shoe' + s)[:, 2])[:8]].mean(0), .025) for s in 'LR'] + [('hips', c[(vp == 'legs')][np.argsort(-c[vp == 'legs'][:, 2])[:20]].mean(0), .09)]; n2, w2, c2 = gaps(c, T, S, i, 400, np.isin(vp[T[:, 0]], SKIN)); wp += w2; n += n2; cl += c2
            if h:
                B = tree(c, T[top]); d = []
                for x in HA[i][::3]:
                    z = B.find_nearest(Vector(x), .06)
                    if z[0] is not None: d.append((Vector(x) - z[0]).dot(z[1]))
                deep = max(deep, float(np.sum(np.array(d) < -.012)) / len(HA[i][::3]) if d else 0.)
        mid = V[T].mean(1); w_ = vp[T[:, 0]]; nk = q['marks']['neck']; quiet = (w_ == 'top') & (mid[:, 2] > nk[2] - .22) & (np.abs(mid[:, 1]) < .065) & (mid[:, 0] > nk[0] + .02) if k not in ('SM_Walker_man_28', 'SM_Walker_player', 'SM_Walker_player_hoodie') else np.zeros(len(T), bool)          # behind an open collar cloth goes on behind the skin
        for s in 'LR': quiet |= (w_ == 'hand' + s) & (mid[:, 2] < q['marks']['wrist' + s][2] + .01)          # a hand that brushes past a jacket is no hole in it
        sh_ = [shines(X, T, vp, quiet) for X in [V] + [A[i] for i in range(0, len(A), 6)]]; must(max(map(len, sh_)) <= 4, '%s: skin comes through the cloth at %s of 12,000 places (standing, and at four moments of the step)' % (k, [len(x) for x in sh_]))
        feet = np.isin(vp, ['shoeL', 'shoeR']); slide = []
        for i in range(len(A)):
            a, b = A[i], A[(i + 1) % len(A)]; m = feet & (a[:, 2] < .012) & (b[:, 2] < .012)
            if m.sum() > 3: slide.append(abs(np.median(a[m, 0] - b[m, 0]) - q['stride'] / len(A)))
        se = sight(k, V, vp, h); print('   %-10s %.2f m tall, %d triangles; one whole step %.2f m; lowest corner %.1f to %.1f mm; a standing foot slides %.0f mm a pose at most, %.0f on average; hair before the eyes %.0f %%, in the clothes %.0f %%; %d looks: %d gaps standing, %d walking, %.1f %% see into the clothes' % (k[10:], tall, tr, q['stride'], low.min() * 1e3, low.max() * 1e3, max(slide) * 1e3, np.mean(slide) * 1e3, se * 100, deep * 100, n, len(w), len(wp), 100 * cl / n)); must(cl < .015 * n, '%s: %.1f %% of the looks go into the clothes' % (k, 100 * cl / n)); must(len(w) <= 2, '%s: %d gaps at %s' % (k, len(w), w[:3])); must(len(wp) <= 6, '%s: gaps while walking: %d, e.g. %s' % (k, len(wp), wp[:3])); must(np.mean(slide) < .012, '%s: his feet slide' % k); must(abs(low).max() < .005, '%s: feet not on the ground' % k); must(se < .08, '%s: hair covers %.0f %% of what the eyes see' % (k, se * 100)); must(deep < .05, '%s: %.0f %% of the hair is in the clothes' % (k, deep * 100))
for w in WHAT:
    if w == 'player': drivers('player.json.gz', 30000); walkers('player.json.gz', 30000)
    else: dict(drivers=drivers, walkers=walkers)[w]()
print('\n%s   (%.0f s)' % ('%d THINGS ARE WRONG' % len(bad) if bad else 'all right', time.time() - t0)); sys.exit(bool(bad))
