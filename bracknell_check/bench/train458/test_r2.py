"""Tests for the new inside of the old 458 (job 41).  They read only out/train458_in.json.gz and seats_r2.json, not the script that made the shapes.
    python test_r2.py [faces] [holes] [walk] [sit] [fbx]          Python 3.11, pip install bpy numpy shapely scipy

faces   how many triangles; none without a size; no two materials that look the same way in one plane less than 5 mm apart
holes   looks from every seat and from the way between them in all directions: the first thing one sees is always the front of a face, a window, a door or the open way to the next coach
walk    a walker (radius 0.28 m, 1.8 m tall) goes through a whole unit, from one driver's wall to the other's, and in and out at every door, without touching anything
fbx     the files for today's importer hold the same: triangles, size and direction as parts.json says (the importer checks both), two sets of UV, light in the second one, colours in the corners, every slot known to the game's table or to materials_r2.json
sit     somebody 1.75 m tall sits on every seat without touching anything but his own seat, and has a free place on the way beside it to get up to"""
import collections, gzip, json, math, os, sys, time
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely import STRtree, area, intersection, polygons, union_all, Point, Polygon, box as sbox
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); WHAT = [a for a in sys.argv[1:]] or ['faces', 'holes', 'walk', 'sit', 'fbx']; bad = []; t0 = time.time(); ZF = 1.15; LM = 19.94
def must(ok, s):
    if not ok: bad.append(s); print('   WRONG: ' + s)
    return ok
J = json.load(gzip.open(os.path.join(HERE, 'out', 'train458_in.json.gz'), 'rt'))['pieces']; SEATS = json.load(open(os.path.join(HERE, 'seats_r2.json')))
def load(names, move=lambda v: v):
    V, F, M, N, n = [], [], [], [], 0
    for p in names:
        for m, d in J[p].items(): v = move(np.array(d['v'], float)); f = np.array(d['f'], int); assert len(d['uv']) == len(v) and f.max() < len(v), (p, m); V.append(v); F.append(f + n); n += len(v); M += [m] * len(f); N += [p] * len(f)
    return np.concatenate(V), np.concatenate(F), np.array(M), np.array(N)
turn = lambda v: v * [-1, -1, 1]; shift = lambda dx: (lambda v: v + [dx, 0, 0])
def coach(kind, x=0., back=False):
    """one coach with its closed doors, standing at x"""
    P = 'SM_In_train458' + ('' if kind == 'M' else '_DM'); out = []
    for names, fs in (([P, P + '_glass', 'SM_Train458_DoorsA', 'SM_Train458_DoorsB'], []), (['SM_Train458_DoorsA', 'SM_Train458_DoorsB'], [turn])):
        def f(v, fs=fs):
            for q in fs + ([turn] if back else []): v = q(v)
            return v + [x, 0, 0]
        out.append(load(names, f))
    n = len(out[0][0]); return np.concatenate([out[0][0], out[1][0]]), np.concatenate([out[0][1], out[1][1] + n]), np.concatenate([out[0][2], out[1][2]]), np.concatenate([out[0][3], out[1][3]])
def normals(P): X = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(X, axis=1); return X / np.maximum(L, 1e-12)[:, None], L / 2


def faces():
    print('faces')
    for k in ('SM_In_train458', 'SM_In_train458_DM'): n = sum(len(d['f']) for q in (k, k + '_glass') for d in J[q].values()); print('   %-20s %d triangles, %d materials' % (k, n, len(set(J[k]) | set(J[k + '_glass'])))); must(n <= 45000, '%s has more than 45,000 triangles' % k)
    print('   doors %s' % [sum(len(d['f']) for d in J['SM_Train458_Doors' + w].values()) for w in 'AB'])
    for kind in ('M', 'DM'):
        V, F, M, N = coach(kind); P = V[F]; n, A = normals(P); ours = ~np.char.startswith(M.astype(str), 'old_'); k = (A < 2e-8) & ours; must(not k.any(), '%s: %d triangles without a size: %s' % (kind, k.sum(), collections.Counter(zip(N[k].tolist(), M[k].tolist())).most_common(4)))
        d = np.einsum('ij,ij->i', n, P[:, 0]); G = collections.defaultdict(list); nk = np.round(n * 200).astype(int); worst = []
        for i in np.flatnonzero((A > 1e-6)): G[tuple(nk[i])].append(i)
        for g in G.values():
            g = np.array(g)
            if len(set(M[g].tolist())) < 2: continue
            nn = n[g[0]]; a = np.cross(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(nn, a); S = polygons(np.stack([P[g] @ a, P[g] @ b], -1)); t = STRtree(S); i, j = t.query(S, predicate='intersects'); q = (i < j) & (M[g[i]] != M[g[j]]) & (np.abs(d[g[i]] - d[g[j]]) < .08) & (ours[g[i]] | ours[g[j]]); i, j = i[q], j[q]
            if not len(i): continue
            I = intersection(S[i], S[j]); s = area(I); c = np.array([(q.centroid.x, q.centroid.y) if not q.is_empty else (0, 0) for q in I]); up = lambda k: (d[k] - (n[k] @ a) * c[:, 0] - (n[k] @ b) * c[:, 1]) / (n[k] @ nn); e = np.abs(up(g[i]) - up(g[j]))          # how far apart, measured where they lie over each other
            worst += [(float(x), M[g[u]], M[g[v]], float(f) * 1e3, np.round(c_[0] * a + c_[1] * b + w * nn, 2).tolist()) for x, u, v, f, c_, w in zip(s, i, j, e, c, up(g[i])) if x > 2e-5 and f < .0048]
        # what is covered on both sides by something in front does not matter: only pairs one can see
        T = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, f)) for f in F], all_triangles=True) if worst else None; seen = collections.Counter(); where = {}
        for x, a, b, e, c in worst: seen[(a, b)] += x; where.setdefault((a, b), (round(e, 1), c))
        for q, x in seen.most_common(): print('   %s: %s and %s in one plane, %.1f cm2, e.g. %s mm apart at %s' % (kind, *q, x * 1e4, *where[q]))
        must(sum(seen.values()) < 1e-3, '%s: %.0f cm2 of two materials in one plane' % (kind, sum(seen.values()) * 1e4))
    print('   %.0f s' % (time.time() - t0))


def yw(z): return min(float(np.interp(z, [.95, 1.05, 1.20, 1.40, 1.70, 2.0, 2.3, 2.6, 2.9, 3.1, 3.25, 3.36], [1.355, 1.372, 1.388, 1.398, 1.400, 1.398, 1.392, 1.380, 1.358, 1.334, 1.308, 1.275])) - .072, 1.312)          # t458.py's outline, less the wall
WIN = dict(M=[(-8.42, .53), (-6.85, .575), (-2.9, .575), (-1.45, .575), (0, .575), (1.45, .575), (2.9, .575), (6.85, .575), (8.42, .53)], DM=[(-8.42, .53), (-6.85, .575), (-2.9, .575), (-1.45, .575), (0, .575), (1.45, .575), (2.9, .575), (6.535, .515), (7.605, .275)])
def holes(each=1500):
    print('holes'); r = np.random.default_rng(1)
    for kind in ('M', 'DM'):
        V, F, M, N = coach(kind); k = M != 'ri_glass'; k &= ~np.array([('Doors' in q) and m in ('old_tr_glass', 'old_ri_glass') for q, m in zip(N, M)]); pane = np.array([('Doors' in q) and 'glass' in m for q, m in zip(N, M)]); T = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, f)) for f in F[k]], all_triangles=True); m, nm = M[k], N[k]; far = 9.34 if kind == 'M' else 8.3
        TP = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, f)) for f in F[pane]], all_triangles=True) if pane.any() else None
        E = [(s[0], s[1], 2.39) for s in SEATS[kind]] + [(x, y, z) for x in np.arange(-9.1, far - .1, .35) for y in (-.195,) for z in (1.3, 2.0, 2.75)] + [(d + u, y, z) for d in (-4.72, 4.72) for u in (-.55, 0, .55) for y in (-1.0, -.5, 0, .5, 1.0) for z in (1.4, 2.75)]; out = collections.Counter(); wrong = collections.Counter(); at = {}; total = 0
        for e in E:
            D = r.normal(size=(each, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; e = Vector(e)
            for q in D:
                q = Vector(q); total += 1; h, n, i, l = T.ray_cast(e, q)
                # does it leave through a window, an open way or the glass of a door first?
                stop = 1e9; free = ''
                if abs(q.y) > 1e-6:
                    s_ = 1 if q.y > 0 else -1; t = (s_ * 1.35 - e.y) / q.y          # the pane, held by the rubber, in the wall's curve
                    for _ in range(4): t = (s_ * (yw(e.z + t * q.z) + .040) - e.y) / q.y
                    x, z = e.x + t * q.x, e.z + t * q.z
                    if 1.896 < z < 2.691 and any(abs(x - c) < h_ - .004 for c, h_ in WIN[kind]): stop, free = t - .002, 'window'
                for g in ((-9.655,) if kind == 'DM' else (-9.655, 9.655)):
                    if q.x * g > 0:
                        t = (g - e.x) / q.x; y, z = e.y + t * q.y, e.z + t * q.z
                        if -.44 < y < .405 and 1.14 < z < 2.99 and t < stop: stop, free = t, 'open way'
                if TP is not None:
                    a = TP.ray_cast(e, q)
                    if a[0] is not None and a[3] < stop: stop, free = a[3], 'door glass'
                if h is None and stop > 1e8: out['nothing'] += 1; at.setdefault('nothing', (tuple(round(c, 2) for c in e), tuple(round(c, 2) for c in q)))
                elif h is not None and l < stop:
                    if str(m[i]).startswith('old_') and any(abs(abs(h.x) - 4.72 - g) < .102 for g in (-.4, .4)) and 1.72 < h.z < 2.86: out['door glass'] += 1          # today's leaf, behind its own glass
                    elif n.dot(q) > 1e-5: w = (nm[i], str(m[i])); wrong[w] += 1; at.setdefault(w, (tuple(round(c, 2) for c in e), tuple(round(c, 3) for c in h)))
                    else: out['a face'] += 1
                else: out[free] += 1
        print('   %s: %d looks from %d places: %s; the back of a face %d' % (kind, total, len(E), dict(out), sum(wrong.values())))
        must(out['nothing'] < 3, '%s: %d looks end in nothing, e.g. %s' % (kind, out['nothing'], at.get('nothing')))
        for w, c in wrong.most_common(8): must(c < 3, '%s: the back of %s seen %d times, e.g. from %s at %s' % (kind, w, c, *at[w]))
    print('   %.0f s' % (time.time() - t0))


def shadow(V, F, z0, z1):
    """what stands between two heights, seen from above: each triangle cut to that slice, as one flat shape"""
    P = V[F]; k = (P[..., 2].max(1) > z0) & (P[..., 2].min(1) < z1); out = []
    for t in P[k]:
        for z, s in ((z0, 1), (z1, -1)):
            r = []
            for a, b in zip(t, np.roll(t, -1, 0)):
                ia, ib = s * (a[2] - z) >= 0, s * (b[2] - z) >= 0
                if ia: r.append(a)
                if ia != ib: r.append(a + (b - a) * (z - a[2]) / (b[2] - a[2]))
            t = np.array(r)
            if len(t) < 2: break
        if len(t) < 2: continue
        q = t[:, :2]; g = Polygon(q) if len(q) > 2 else None
        out.append(g if g is not None and g.is_valid and g.area > 1e-7 else __import__('shapely').LineString(q).buffer(1e-4))
    return unary_union(out)
TODAY_SLEEVE = (.4175, 2.9675)          # the folds of today's SM_Train458_Gangway on the inside: half width, top; its floor stands 7 mm over the coaches' own
def walk(R=.28, H=1.80, step=.02):
    print('walk'); X = [LM * .5 + LM, LM * .5, -LM * .5, -LM * .5 - LM]; parts = [('DM', X[0], False), ('M', X[1], False), ('M', X[2], False), ('DM', X[3], True)]; S = []
    for kind, x, back in parts: V, F, M, N = coach(kind, x, back); S.append(shadow(V, F, ZF + step, ZF + H))
    for x in (LM, 0., -LM): S += [sbox(x - .325, y0, x + .325, y1) for y0, y1 in ((-.6, -TODAY_SLEEVE[0]), (TODAY_SLEEVE[0], .6))]
    must(TODAY_SLEEVE[1] - ZF >= H, 'the folds are lower than the walker'); solid = unary_union(S); a = X[0] + 8.33 - R - .03; b = X[3] - 8.33 + R + .03; room = sbox(b - .5, -1.5, a + .5, 1.5).difference(solid.buffer(R, quad_segs=24)); parts = [g for g in getattr(room, 'geoms', [room]) if g.area > 1e-6]; A, B = Point(a, -.195), Point(b, .195); own = [g for g in parts if g.distance(A) < .12]; ok = must(any(g.distance(B) < .12 for g in own), 'the walker does not get from one driver\'s wall to the other\'s; free pieces from x to x: %s' % [tuple(round(q, 2) for q in (g.bounds[0], g.bounds[2])) for g in parts if g.area > .05][:12])
    if ok:
        g = [q for q in own if q.distance(B) < .12][0]; w = []; lo = hi = 0
        for x in np.arange(b + .1, a - .1, .01):
            q = g.intersection(sbox(x - .001, -1.5, x + .001, 1.5)); w.append((q.bounds[3] - q.bounds[1] if not q.is_empty else 0, x))
        k = min(w); print('   from one driver\'s wall to the other\'s: %.1f m, nothing touched; the narrowest place (%.2f m wide) is at %.2f m, there he has %.0f mm to spare; under the folds %.0f mm over his head' % (a - b, k[0] + 2 * R, k[1], k[0] * 1e3, (TODAY_SLEEVE[1] - ZF - H) * 1e3))
        doors = 0
        for kind, x, back in (('DM', X[0], False), ('M', X[1], False), ('M', X[2], False), ('DM', X[3], True)):
            for d in (-4.72, 4.72):
                for s in (1, -1): p = Point(x + (-d if back else d), s * .97); doors += g.distance(p) < .02
        print('   up to the doors: %d of 16 from the same way' % doors); must(doors == 16, 'not every door can be reached')
    # the doorways themselves, leaves open: nothing else hangs or stands in them
    for kind in ('M', 'DM'):
        V, F, M, N = load(['SM_In_train458' + ('' if kind == 'M' else '_DM')]); q = shadow(V, F, ZF + step, ZF + H)
        for d in (-4.72, 4.72):
            for s in (1, -1): r = sbox(d - .70, min(s * .95, s * 1.35), d + .70, max(s * .95, s * 1.35)); c = q.intersection(r); must(c.area < 1e-4, '%s: something in the doorway at %.2f: %s' % (kind, d, c.bounds))
    print('   %.0f s' % (time.time() - t0))


def body(x, y, d):
    """somebody of 1.75 m on a seat whose back stands at x and looks to d: boxes (from, to) of his feet, shins, thighs, trunk, arms; his head"""
    b = lambda a, c, w0, w1, z0, z1: ((x + min(d * a, d * c), y + w0, ZF + z0), (x + max(d * a, d * c), y + w1, ZF + z1))
    return [b(.42, .66, -.13, .13, .02, .09), b(.44, .55, -.13, .13, .09, .42), b(.10, .56, -.165, .165, .475, .60), b(.03, .24, -.175, .175, .60, 1.02), b(.02, .17, -.09, .09, 1.02, 1.32)]
def sit():
    print('sit'); 
    for kind in ('M', 'DM'):
        V, F, M, N = coach(kind); P = V[F]; lo, hi = P.min(1), P.max(1); T = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, f)) for f in F], all_triangles=True); S = SEATS[kind]; n = 0; knee = []; up = []; floor = shadow(V, F, ZF + .02, ZF + 1.8); free = sbox(-9.3, -1.3, 8.3 if kind == 'DM' else 9.3, 1.3).difference(floor.buffer(.28, quad_segs=16))
        for s in S:
            x, y, d = s[3], s[1], s[2]; hit = []
            for k, (a, b) in enumerate(body(x, y, d)):
                a, b = np.array(a), np.array(b); q = np.all((hi > a) & (lo < b), 1); own = np.all((lo > [min(x, x + d * .52) - .24 * (d > 0) - .02 * (d < 0), y - .24, 0]) & (hi < [max(x, x + d * .52) + .24 * (d < 0) + .02 * (d > 0), y + .24, 9]), 1)
                for i in np.flatnonzero(q & ~own):
                    # really inside the box? cut the triangle to it
                    t = P[i]
                    for ax in range(3):
                        for v, sg in ((a[ax], 1), (b[ax], -1)):
                            r = []
                            for u, w in zip(t, np.roll(t, -1, 0)):
                                iu, iw = sg * (u[ax] - v) >= 0, sg * (w[ax] - v) >= 0
                                if iu: r.append(u)
                                if iu != iw: r.append(u + (w - u) * (v - u[ax]) / (w[ax] - u[ax]))
                            t = np.array(r)
                            if len(t) < 1: break
                        if len(t) < 1: break
                    if len(t) >= 1: hit.append((k, M[i], np.round(t.mean(0), 2).tolist()))
            must(not hit, '%s seat %s: touches %s' % (kind, s[:3], hit[:2])) if hit else None; n += not hit
            h = T.ray_cast(Vector((x + d * .57, y, ZF + .53)), Vector((d, 0, 0)), 3.0); knee.append(h[3] if h[0] is not None else 3.0); p = Point(x + d * .30, -.195 if abs(x) < 9.4 else 0); up.append(free.distance(p))
        print('   %s: %d of %d seats are good to sit on; before the knees at least %.0f cm; the free place on the way beside the row is at most %.0f cm off' % (kind, n, len(S), min(knee) * 100, max(up) * 100)); must(max(up) < .35, '%s: a row without a free place on the way beside it' % kind); must(min(knee) > .04, '%s: knees touch: %s' % (kind, [s[:3] for s, k in zip(S, knee) if k <= .04][:4]))
    print('   %.0f s' % (time.time() - t0))
GAME = set('ri_alu ri_gloss ri_light ri_metalgrey ri_glass rl_plain ro_pole tr_led to_paint to_matt tr_glass tr_metals tr_plain tr_shine'.split())          # slots of today_parts.json, so they are in the game's table
def fbx():
    print('fbx'); D = os.path.join(HERE, 'out', 'ride_inside'); P = json.load(open(os.path.join(D, 'train458', 'parts.json'))); old = json.load(open(os.path.join(HERE, 'today_parts.json'))); own = set(json.load(open(os.path.join(D, 'common', 'materials_r2.json')))['materials']); must(set(old) <= set(P), 'a part of today is missing'); known = {s for q in old.values() for s in q['slots']}; must(GAME <= known, 'unknown to today: %s' % sorted(GAME - known))
    pics = {v for m in json.load(open(os.path.join(D, 'common', 'materials_r2.json')))['materials'].values() for k, v in m.items() if k in ('pic', 'normal')}; must(all(os.path.isfile(os.path.join(D, 'common', 'textures', p + '.png')) for p in pics), 'a picture is missing')
    for f in sorted(os.listdir(os.path.join(D, 'train458', 'fbx'))):
        n = f[:-4]; q = P[n]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'train458', 'fbx', f)); o = [x for x in bpy.context.scene.objects if x.type == 'MESH']; must(len(o) == 1, n + ': not one mesh'); o = o[0]; m = o.data; m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation); lo, hi = v.min(0) * 100, v.max(0) * 100; box = [lo[0], -hi[1], lo[2], hi[0], -lo[1], hi[2]]
        slots = {s.name.split('.')[0] for s in m.materials}; must(max(abs(a - b) for a, b in zip(box, q['box_cm'])) < .2, '%s: size %s, not %s' % (n, np.round(box, 1).tolist(), q['box_cm'])); must(len(m.loop_triangles) == q['triangles'], n + ': number of triangles'); must(slots <= GAME | own, '%s: slots nobody knows: %s' % (n, sorted(slots - GAME - own))); must(len(m.uv_layers) == 2, n + ': UV')
        u = np.empty(len(m.loops) * 2); m.uv_layers[1].data.foreach_get('uv', u); u = u.reshape(-1, 2); N = np.empty(len(m.loops) * 3); m.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); fn = np.empty(len(m.polygons) * 3); m.polygons.foreach_get('normal', fn); fn = np.repeat(fn.reshape(-1, 3), 3, 0); k = (N * fn).sum(1); must((k > 0).mean() > .999, '%s: %d corners look the wrong way' % (n, (k <= 0).sum())); a = old.get(n); same = a is None or all(abs(x - y) < (28 if i in (0, 3) else 10) for i, (x, y) in enumerate(zip(a['box_cm'], q['box_cm'])))          # (26 cm longer at the ends: the lining of the open way to the next coach)
        print('   %-24s %6d triangles (today %s), %2d slots, box %s cm, lamplight %.2f, daylight %.2f on average' % (n, len(m.loop_triangles), a['triangles'] if a else 'none', len(slots), [round(float(x)) for x in box], u[:, 0].mean(), 1 - u[:, 1].mean())); must(same or 'glass' in n, '%s: other size than today: %s' % (n, a and a['box_cm']))
    print('   %.0f s' % (time.time() - t0))
for w in WHAT: dict(faces=faces, holes=holes, walk=walk, sit=sit, fbx=fbx)[w]()
print('\n' + ('%d THINGS ARE WRONG' % len(bad) if bad else 'all right') + '   (%.0f s)' % (time.time() - t0)); sys.exit(bool(bad))
