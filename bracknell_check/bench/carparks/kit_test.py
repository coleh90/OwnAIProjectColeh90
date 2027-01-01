"""Tests for the insides of the car parks (jobs 38 to 40).  They read only the files in out/ and what one drives and walks (routes.json), not the script that made the shapes.
    python kit_test.py <folder> <most triangles> <bays wanted, 0 = not known> [car] [walk] [solid] [bays] [file=<name>] [also=<name>]          Python 3.11, pip install bpy numpy shapely
file: another file in out/ than the first one that is no 'outside'; also: a second file that is laid over it, for instance the outside over the inside; list=1: every pair of materials that share a plane, with how many places

solid   every body is closed and the right way out; what is flat (paint, letters, the shining side of a lamp) lies 3 to 12 mm before a body; no two materials look the same way in one plane less than 5 mm apart
bays    2.4 x 4.8 m, on the floor, none in another, and a car of 1.85 x 4.4 m stands in each without touching anything; how many
car     4.6 x 1.85 m, turning circle 11 m, along the way in routes.json: nothing within 0.2 m of it on any side, from 0.18 m above the road to 2.1 m; how steep, how soft at the ends
walk    radius 0.3 m, height 1.8 m, steps of 0.2 m at most, from every deck to the street"""
import collections, gzip, json, math, os, sys, time
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shapely import STRtree, area, intersection, polygons
OPT = dict(a.split('=', 1) for a in sys.argv[4:] if '=' in a); D = os.path.abspath(sys.argv[1]); MOST, WANT = int(sys.argv[2]), int(sys.argv[3]); WHAT = [a for a in sys.argv[4:] if '=' not in a] or ['solid', 'bays', 'car', 'walk']; bad = []
def must(ok, s):
    if not ok: bad.append(s); print('   WRONG: ' + s)
    return ok
J = json.load(gzip.open(os.path.join(D, 'out', OPT.get('file') or next(f for f in sorted(os.listdir(os.path.join(D, 'out'))) if f.endswith('.json.gz') and 'outside' not in f)), 'rt'))
if 'also' in OPT: J2 = json.load(gzip.open(os.path.join(D, 'out', OPT['also']), 'rt')); assert J2['origin'] == J['origin'] and not set(J2['pieces']) & set(J['pieces']), 'not the same origin, or a piece that is in both'; J['pieces'].update(J2['pieces'])
O = np.array(J['origin'], float); V, F, MAT, PC = [], [], [], []; n = 0; MN = []; PN = list(J['pieces'])
for p, q in J['pieces'].items():
    for m, d in q.items():
        v = np.array(d['v'], float); f = np.array(d['f'], int); assert len(d['uv']) == len(v) and f.max() < len(v); V.append(v); F.append(f + n); n += len(v); m in MN or MN.append(m); MAT += [MN.index(m)] * len(f); PC += [PN.index(p)] * len(f)
V, F, MAT, PC = np.concatenate(V), np.concatenate(F), np.array(MAT), np.array(PC); P = V[F]; X = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L2 = np.linalg.norm(X, axis=1); print('%d triangles in %d pieces and %d materials; the smallest %.1f cm2' % (len(F), len(PN), len(MN), L2.min() / 2 * 1e4)); must(len(F) <= MOST, 'more than %d triangles' % MOST); must(L2.min() > 1e-7, '%d triangles without a size: %s' % ((L2 <= 1e-7).sum(), collections.Counter((PN[PC[i]], MN[MAT[i]]) for i in np.flatnonzero(L2 <= 1e-7)).most_common(5))); NV = X / np.maximum(L2, 1e-12)[:, None]
def tree(hide=('closed', 'arms_down'), keep=None):
    k = np.array([(PN[p] not in hide) for p in PC]) if keep is None else keep; f = F[k]; return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(map(int, t)) for t in f], all_triangles=True)
T = tree()
# ---------------------------------------------------------------- solid
def solid():
    print('\nsolid'); key = np.round(V, 3); _, ID = np.unique(key, axis=0, return_inverse=True); ID = ID.ravel(); G = ID[F]; total = 0; flat = np.zeros(len(F), bool); up = np.arange(len(V) and ID.max() + 1)
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for p in range(len(PN)):
        ix = np.flatnonzero(PC == p); g = G[ix]; C = collections.Counter()
        for a, b in ((0, 1), (1, 2), (2, 0)):
            for u, w in zip(g[:, a].tolist(), g[:, b].tolist()): C[u, w] += 1
        op = np.array([any(C[t[a], t[b]] != C[t[b], t[a]] for a, b in ((0, 1), (1, 2), (2, 0))) for t in g.tolist()]); flat[ix[op]] = True
        up[:] = np.arange(len(up))
        for a, b, c in g.tolist():
            r = root(a)
            for z in (b, c): up[root(z)] = r
        vol = collections.Counter(); has = collections.defaultdict(list)
        for i, t in zip(ix.tolist(), g[:, 0].tolist()): r = root(t); vol[r] += float(np.dot(P[i, 0] - P[ix[0], 0], np.cross(P[i, 1] - P[ix[0], 0], P[i, 2] - P[ix[0], 0]))) / 6.0; has[r].append(i)
        for r, L in has.items():
            o = flat[L]
            if o.all(): continue
            total += 1; w = int(np.array(L)[np.argmax(o)]); must(not o.any(), '%s: a body with a hole near %s (%s)' % (PN[p], np.round(P[w, 0] + O, 2).tolist(), MN[MAT[w]])); must(vol[r] > 0, '%s: a body the wrong way round near %s' % (PN[p], np.round(P[L[0], 0] + O, 2).tolist()))
            if len(bad) > 12: return
    body = tree((), ~flat); far = []; mid = P.mean(1)
    for i in np.flatnonzero(flat): h = body.ray_cast(Vector(mid[i] + NV[i] * 1e-4), Vector(-NV[i]), .05); far.append(h[3] if h[0] is not None else 9.0)
    far = np.array(far); must(len(far) == 0 or far.max() < .013, '%d flat faces that lie on nothing, e.g. %s' % ((far >= .013).sum(), [(PN[PC[i]], MN[MAT[i]], np.round(mid[i] + O, 2).tolist()) for i in np.flatnonzero(flat)[far >= .013][:4]])); must(len(far) == 0 or far.min() > .0029, '%d flat faces nearer than 3 mm: %s' % ((far <= .0029).sum(), [(PN[PC[i]], MN[MAT[i]], np.round(mid[i] + O, 2).tolist()) for i in np.flatnonzero(flat)[far <= .0029][:4]]))
    print('   %d bodies, all closed and the right way out; %d flat faces, %s mm before a body' % (total, flat.sum(), '%.0f to %.0f' % (far.min() * 1e3, far.max() * 1e3) if len(far) else '-'))
    # one plane, two materials
    d = np.einsum('ij,ij->i', NV, P[:, 0]); nk = np.round(NV * 400).astype(int); groups = collections.defaultdict(list)
    for i in range(len(F)): groups[tuple(nk[i])].append(i)
    twice = []; hidden = 0; same = []
    for g in groups.values():
        g = np.array(g)
        if len(set(MAT[g].tolist())) < 2 and not flat[g].any(): continue
        nn = NV[g[0]]; a = np.cross(nn, (0, 0, 1) if abs(nn[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(nn, a); U = np.stack([P[g] @ a, P[g] @ b], -1); S = polygons(U); t = STRtree(S); i, j = t.query(S, predicate='intersects'); k = (i < j) & ((MAT[g[i]] != MAT[g[j]]) | flat[g[i]] & flat[g[j]]) & (np.abs(d[g[i]] - d[g[j]]) < .4); i, j = i[k], j[k]          # (a small face's direction is only known to 2 in 1,000, which is 20 cm at the far end: measured properly below)
        if not len(i): continue
        q = intersection(S[i], S[j]); s = area(q); ok = s > 2e-4
        for x, y, z in zip(i[ok], j[ok], q[ok]):
            c = z.representative_point(); m = a * c.x + b * c.y; h = [float(NV[q] @ (P[q, 0] - m) / (NV[q] @ nn)) for q in (g[x], g[y])]
            if abs(h[0] - h[1]) > .0049: continue
            if MAT[g[x]] == MAT[g[y]]:          # paint on paint of the same colour: only where it is the very same place
                if z.area > 4e-3 and abs(h[0] - h[1]) < .001: same.append((PN[PC[g[x]]], MN[MAT[g[x]]], np.round(m + O, 2).tolist()))
                continue
            m = m + nn * (max(h) + .004)
            if inside(body, m): hidden += 1; continue
            twice.append((PN[PC[g[x]]], MN[MAT[g[x]]], PN[PC[g[y]]], MN[MAT[g[y]]], np.round(m + O, 2).tolist(), round(abs(h[0] - h[1]) * 1e3, 1)))
    if 'list' in OPT: [print('      %4d x %s, e.g. %s, %.1f mm' % (k, ' / '.join(' '.join(q) for q in (t[:2], t[2:4])), *next(u[4:] for u in twice if u[:4] == t))) for t, k in collections.Counter(u[:4] for u in twice).most_common()]
    must(not same, '%d places painted twice: %s' % (len(same), same[:5]))
    must(not twice, '%d places where two materials lie in one plane: %s' % (len(twice), [t for i, t in enumerate(twice) if t[:4] not in [u[:4] for u in twice[:i]]][:16])); print('   two materials in one plane, less than 5 mm apart: %d places one can see (%d more inside other bodies)' % (len(twice), hidden))
def inside(t, p):
    """is this point inside a body?  Along a ray to the far end: more ways out than ways in"""
    for u in (Vector((.31, .17, .93)).normalized(), Vector((-.23, .41, -.88)).normalized()):
        q = Vector(p); n = 0
        for _ in range(400):
            h = t.ray_cast(q, u)
            if h[0] is None: break
            n += 1 if h[1].dot(u) > 0 else -1; q = h[0] + u * 2e-5
        if n <= 0: return False
    return True
# ---------------------------------------------------------------- bays
def block(c, u, x0, x1, y0, y1, z0, z1, pitch=0.0):
    """a box: c its zero, u its direction in plan; with a cross inside, so that small things in it are found"""
    r = (u[1], -u[0]); q = lambda x, y, z: (c[0] + u[0] * x + r[0] * y, c[1] + u[1] * x + r[1] * y, c[2] + z + pitch * x); v = [q(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] + [q(x, 0, z) for z in (z0, z1) for x in (x0, x1)] + [q((x0 + x1) / 2, y, z) for z in (z0, z1) for y in (y0, y1)]
    return BVHTree.FromPolygons(v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (8, 9, 11, 10), (12, 13, 15, 14)])
def what(hits, t=None): return sorted({'%s %s' % (PN[PC[KEEP[i]]], MN[MAT[KEEP[i]]]) for _, i in hits})[:4]
KEEP = np.flatnonzero([PN[p] not in ('closed', 'arms_down') for p in PC])
def bays():
    C = json.load(open(os.path.join(D, 'cars.json'))); L = C['places']; print('\nbays'); hit = []; S = []
    for c in L:
        h = math.radians(c['heading']); u = (math.sin(h), math.cos(h)); p = (c['E'] - O[0], c['N'] - O[1], c['z']); f = T.ray_cast(Vector((p[0], p[1], p[2] + .3)), Vector((0, 0, -1)), .6)
        if f[0] is None or abs(f[0][2] - c['z']) > .012: hit.append((c['deck'], round(c['E'], 1), round(c['N'], 1), 'no floor' if f[0] is None else 'floor at %.2f, not %.2f' % (f[0][2], c['z']))); continue
        o = block(p, u, -2.2, 2.2, -.925, .925, .16, 1.95).overlap(T)
        if o: hit.append((c['deck'], round(c['E'], 1), round(c['N'], 1), what(o)))
        r = (u[1], -u[0]); S.append([(p[0] + u[0] * x + r[0] * y, p[1] + u[1] * x + r[1] * y + 1000 * c['deck']) for x, y in ((-2.4, -1.2), (2.4, -1.2), (2.4, 1.2), (-2.4, 1.2))])
    S = polygons(np.array(S)); t = STRtree(S); i, j = t.query(S, predicate='intersects'); k = i < j; both = area(intersection(S[i[k]], S[j[k]])); must(not (both > .10).any(), '%d bays lie in another' % (both > .10).sum()); must(not hit, '%d bays where no car can stand: %s' % (len(hit), hit[:5]))
    print('   %d bays (%s)%s; a car stands in each without touching anything: %s; taken at %s' % (len(L), ', '.join('deck %d: %d' % q for q in sorted(collections.Counter(c['deck'] for c in L).items())), ', wanted %d: %+.1f %%' % (WANT, 100.0 * len(L) / WANT - 100) if WANT else '', not hit, ', '.join('%s h: %d' % q for q in C['taken'].items()))); must(not WANT or abs(len(L) / WANT - 1) <= .05, 'the number of bays')
# ---------------------------------------------------------------- car
def car():
    print('\ncar'); R = json.load(open(os.path.join(D, 'routes.json'))); 
    for name, way, z in ([('', R['car'], R['start_z'])] if not isinstance(R['car'], dict) else [(k, *v) for k, v in R['car'].items()]): drive(name, np.array(way, float) - O[:2], z)
def drive(name, W, z):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]; d = np.gradient(W, axis=0); H = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); k = np.abs(np.gradient(H, s)); k = np.convolve(k, np.ones(5) / 5, 'same')[3:-3]; tight = 1 / max(k.max(), 1e-9); least = math.sqrt(5.5 ** 2 - 2.65 ** 2) - .775; must(tight >= least - .02, 'a bend of %.2f m, the car needs %.2f' % (tight, least)); hits = []; Z = []; low = 9.0; down = Vector((0, 0, -1)); lost = kerbs = 0; FOUR = ((0, -.78), (0, .78), (2.65, -.78), (2.65, .78))
    for i in range(len(W)):
        u = (math.cos(H[i]), math.sin(H[i])); r = (u[1], -u[0]); w = []
        
        def floor(x, y): h = T.ray_cast(Vector((W[i][0] + u[0] * x + r[0] * y, W[i][1] + u[1] * x + r[1] * y, z + .75)), down, 1.6); return h[0][2] if h[0] is not None else None
        w = [floor(*q) for q in FOUR]
        if None in w[:2]:
            if i < 80 or i > len(W) - 80: w = [z if q is None else q for q in w]          # still on the street, which is not part of the building
            else: lost += 1; w = [z if q is None else q for q in w]
        w = [z if q is None else q for q in w]; za, zb = max(w[:2]), max(w[2:]); kerbs += any(abs(floor(x, y + e) - q) > .08 for (x, y), q in zip(FOUR, w) for e in (-.13, .13) if q is not None and floor(x, y + e) is not None); Z.append(za); z = za; pitch = (zb - za) / 2.65
        o = block((W[i][0], W[i][1], za), u, -1.05, 3.95, -1.125, 1.125, .18, 2.1, pitch).overlap(T)
        if o: hits.append((round(s[i], 1), np.round(W[i] + O[:2], 1).tolist(), round(za, 2), what(o)))
        if i % 5 == 0:
            for x in (-.8, .6, 2.0, 3.6):
                for y in (-.9, 0, .9): h = T.ray_cast(Vector((W[i][0] + u[0] * x + r[0] * y, W[i][1] + u[1] * x + r[1] * y, za + pitch * x + .3)), Vector((0, 0, 1)), 9.0); low = min(low, h[3] + .3 if h[0] is not None else 9.0)
    Z = np.array(Z); n = max(1, int(round(1.0 / (s[-1] / len(s))))); g = (Z[n:] - Z[:-n]) / (s[n:] - s[:-n]); jump = np.abs(np.diff(Z)).max(); half = np.abs(np.diff(g[::n])).max(); must(not hits, '%d of %d places where something is nearer than 0.2 m: %s' % (len(hits), len(W), hits[:1] + hits[len(hits) // 3:len(hits) // 3 + 1] + hits[len(hits) // 2:len(hits) // 2 + 1] + hits[-1:])); must(np.abs(g).max() <= 1 / 6 + .002, 'steeper than 1 in 6: 1 in %.1f' % (1 / np.abs(g).max())); must(jump < .03, 'a step of %.2f m' % jump); must(half < .105, 'the slope changes by %.3f within a metre' % half); must(not kerbs, 'a wheel on a kerb, or a hand from it, at %d places' % kerbs); must(not lost, 'no floor under it at %d places' % lost)
    print('   %s%.0f m, %d places looked at; heights %.2f to %.2f; tightest bend %.2f m at the back axle (this car can do %.2f); steepest 1 in %.1f, the slope changes by at most %.3f within a metre; least headroom %.2f m; something nearer than 0.2 m: %d times' % (name + ': ' if name else '', s[-1], len(W), Z.min(), Z.max(), tight, least, 1 / max(np.abs(g).max(), 1e-9), half, low, len(hits)))
# ---------------------------------------------------------------- walk
def walk():
    print('\nwalk'); R = json.load(open(os.path.join(D, 'routes.json')))['foot']; done = collections.defaultdict(list); down = Vector((0, 0, -1)); ring = [(0.0, 0.0)] + [(q * math.cos(t * math.pi / 6), q * math.sin(t * math.pi / 6)) for q in (.15, .29) for t in range(12)]
    for r in R:
        P = np.array(r['way'], float) - O[:2]; z = r['z']; s = 0.0; ok = True; steps = 0; most = 0.0; least = 9.0
        for a, b in zip(P, P[1:]):
            n = max(1, int(math.hypot(*(b - a)) / .02))
            for i in range(n):
                q = a + (b - a) * (i + 1) / n; f = [T.ray_cast(Vector((q[0] + x, q[1] + y, z + .201)), down, 1.2) for x, y in ring]; f = [h[0][2] for h in f if h[0] is not None]
                if not f: ok = must(False, '%s, deck %d: no floor at %s' % (r['core'], r['deck'], np.round(q + O[:2], 2).tolist())); break
                z2 = max(f)
                if abs(z2 - z) > .2: ok = must(False, '%s, deck %d: a step of %.2f m at %s' % (r['core'], r['deck'], z2 - z, np.round(q + O[:2], 2).tolist())); break
                steps += abs(z2 - z) > .05; most = max(most, abs(z2 - z)); z = z2; s += .02
                if i % 3 == 0:
                    v = [(q[0] + .3 * math.cos(t * math.pi / 6), q[1] + .3 * math.sin(t * math.pi / 6), z + h) for h in (.205, 1.8) for t in range(12)] + [(q[0], q[1], z + .205), (q[0], q[1], z + 1.8)]; o = BVHTree.FromPolygons(v, [(t, (t + 1) % 12, 12 + (t + 1) % 12, 12 + t) for t in range(12)] + [tuple(range(12)), tuple(range(12, 24)), (0, 6, 18, 12), (3, 9, 21, 15)]).overlap(T)
                    if o: ok = must(False, '%s, deck %d: he bumps into %s at %s, %.2f' % (r['core'], r['deck'], what(o), np.round(q + O[:2], 2).tolist(), z)); break
            if not ok: break
        if ok: done[r['core']].append((r['deck'], round(s, 1), steps, round(z, 2), round(most, 3)))
    for c, L in done.items(): print('   %s: from the decks %s to the street at %.2f m; from the highest %.0f m and %d steps, none higher than %.2f m' % (c, ', '.join(str(q[0]) for q in L), L[-1][3], L[-1][1], L[-1][2], max(q[4] for q in L)))
    must(sum(map(len, done.values())) == len(R), 'not every way on foot goes through: %d of %d' % (sum(map(len, done.values())), len(R)))
if __name__ == '__main__':
    t = time.time(); [globals()[w]() for w in WHAT]; print('\n%s   (%.0f s)' % ('all right' if not bad else '%d WRONG' % len(bad), time.time() - t)); sys.exit(bool(bad))
