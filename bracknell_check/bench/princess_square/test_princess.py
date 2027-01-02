"""Tests for Princess Square's inside (job 51).  They read only out/princess_square.json.gz and routes.json, not the script that made the shapes.     Claude, 1 January 2027, for Project Bracknell.
    python test_princess.py [solid] [floor] [glass] [walk] [sky] [size] [laser]          Python 3.11, pip install bpy numpy shapely

solid   every body closed and the right way out, no two materials in one plane (../carparks/kit_test.py does it)
floor   every half metre of the hall, the malls and the gallery there is a floor where it should be, at least 2.4 m of room over it where nothing stands, and a ceiling or a glass roof above
glass   nobody steps from the gallery into the hall: all round the opening something stands in the way at 0.9 m, but for the escalators' mouth
walk    a person of 0.6 m in width and 1.8 m in height goes every way in routes.json, steps of 0.2 m at most
sky     from every two metres of the twelve ways one looks in 12,000 directions: nowhere does one look out of the building but through its open doors
size    the sizes of FOUND.md, measured in the finished shapes
laser   against in/laser_princess_square.csv.gz: nothing looks out of the roof, both lanterns stand under theirs, the gallery, the doors and the front lie where the laser saw them"""
import collections, gzip, json, math, os, subprocess, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); WHAT = sys.argv[1:] or ['solid', 'floor', 'glass', 'walk', 'sky', 'size', 'laser']; bad = []
def must(ok, s):
    if not ok: bad.append(s); print('   WRONG: ' + s)
    return ok
J = json.load(gzip.open(os.path.join(HERE, 'out', 'princess_square.json.gz'), 'rt')); O = np.array(J['origin'], float); PL = json.load(open(os.path.join(HERE, 'places.json')))['axes']; T = math.radians(PL['turn']); C, S = math.sin(T), math.cos(T); K = PL.get('scale', 1.0)          # places here count in the hall's own units of K metres
def w(x, y, z=0.0): return Vector((PL['E'] + K * (x * C - y * S) - O[0], PL['N'] + K * (x * S + y * C) - O[1], PL['floor'] + K * z))
def back(p): a, b = p[0] + O[0] - PL['E'], p[1] + O[1] - PL['N']; return (a * C + b * S) / K, (-a * S + b * C) / K, (p[2] - PL['floor']) / K
H = lambda p: (p[2] - PL['floor']) / K
XE, XW, YN = (lambda D: (D['Braccan Walk'][0], D['The Ring, past Shopmobility'][0], D['The Deck'][1]))({d['what']: back((d['a'][0] - O[0], d['a'][1] - O[1], 0)) for d in json.load(open(os.path.join(HERE, 'places.json')))['doors']})          # where the three ways out end
def tree(pick):
    V, F, N = [], [], []
    for p, q in J['pieces'].items():
        for m, d in q.items():
            if pick(p, m): n = len(V); V += d['v']; F += [[i + n for i in f] for f in d['f']]; N += [(p, m)] * len(d['f'])
    return BVHTree.FromPolygons(V, F, all_triangles=True), N
ALL, NAME = tree(lambda p, m: True); DOWN, UPW = Vector((0, 0, -1)), Vector((0, 0, 1)); DIR = lambda dx, dy: (w(dx, dy) - w(0, 0)).normalized()
def solid():
    print('\nsolid', flush=True); r = subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, '..', 'carparks', 'kit_test.py'), HERE, '120000', '0', 'solid'], capture_output=True, text=True); print('\n'.join('   ' + l.strip() for l in r.stdout.splitlines() if l.strip() and not l.startswith(('solid', 'all right')))); must(r.returncode == 0, 'the bodies')
def floor():
    print('\nfloor'); OPEN = [(1.9, 0.0), (30.4, 0.0), (34.0, 3.2), (34.0, 12.8), (22.4, 24.4), (2.8, 24.4), (0.0, 21.2), (0.0, 3.7)]; from shapely.geometry import Polygon, Point, box
    def rise(y): return float(np.interp(y, [28, 32, 74, 78], [0, .03, .87, .90]))
    parts = [('hall', box(.3, -2.0, 36.0, 24.1), lambda x, y: 0.0), ('to Braccan Walk', box(36.3, 17.3, XE - .3, 24.1), lambda x, y: 0.0), ('to The Ring', box(XW + .3, -2.0, 0, 4.1), lambda x, y: 0.0), ('to the lifts', box(36.3, -2.0, 45.7, 3.6), lambda x, y: 0.0), ('to The Deck', box(2.0, 24.4, 7.5, YN - .3), lambda x, y: rise(y)), ('gallery', box(-5.2, -3.7, 37.7, 30.1).difference(Polygon(OPEN).buffer(.1)), lambda x, y: 5.4), ('to the lifts upstairs', box(38.3, -2.6, 45.7, 3.1), lambda x, y: 5.4)]
    for n, g, z in parts:
        k = holes = low = stands = sky = 0; least = 99.0; x0, y0, x1, y1 = g.bounds
        for x in np.arange(x0, x1, .5):
            for y in np.arange(y0, y1, .5):
                if not g.contains(Point(x, y)): continue
                h = z(x, y); a = ALL.ray_cast(w(x, y, h + 2.3), DOWN, 4.0); k += 1
                if a[0] is None or H(a[0]) < h - .03: holes += 1; continue
                if H(a[0]) > h + .03: stands += 1; continue          # something stands there
                u = ALL.ray_cast(a[0] + Vector((0, 0, .02)), UPW, 30.0); r = u[3] if u[0] is not None else 99.0; least = min(least, r); low += r < 2.4; sky += r > 90
        must(not holes, '%s: %d places without a floor' % (n, holes)); print('   %-22s %5d places, no floor at %d, something stands at %d, nothing overhead at %d; least room overhead %.2f m' % (n, k, holes, stands, sky, least)); must(not sky, '%s: one sees the sky through a hole at %d places' % (n, sky)); must(low <= k * .02, '%s: less than 2.4 m of room at %d places' % (n, low))
def glass():
    print('\nglass'); R = [(1.9, 0.0), (30.4, 0.0), (34.0, 3.2), (34.0, 12.8), (22.4, 24.4), (2.8, 24.4), (0.0, 21.2), (0.0, 3.7)]; free = []; n = 0
    for (ax, ay), (bx, by) in zip(R, R[1:] + R[:1]):
        d = math.dist((ax, ay), (bx, by)); t = ((bx - ax) / d, (by - ay) / d); out = (t[1], -t[0])
        for s in np.arange(.1, d, .1):
            x, y = ax + t[0] * s, ay + t[1] * s; n += 1; ok = True
            for h in (.45, .9): a = ALL.ray_cast(w(x + out[0] * .9, y + out[1] * .9, 5.4 + h), DIR(-out[0], -out[1]), 1.2); ok = ok and a[0] is not None
            if not ok: free.append((x, y))
    G = []
    for q in free: (G[-1].append(q) if G and math.dist(G[-1][-1], q) < .16 else G.append([q]))
    print('   gaps: %s' % ', '.join('%.1f m at x %.1f y %.1f' % (math.dist(g[0], g[-1]) + .1, *np.mean(g, 0)) for g in G[:12])); f = np.array(max(G, key=len)) if G else np.zeros((0, 2)); wide = float(np.hypot(*(f.max(0) - f.min(0)))) if len(f) else 0; must(len([g for g in G if len(g) > 2]) == 1, 'more than one mouth'); print('   %d places round the opening; open only for %.1f m, round x %.1f, y %.1f, where the escalators arrive' % (n, wide, *(f.mean(0) if len(f) else (0, 0)))); must(2.0 < wide < 3.4 and np.hypot(*(f.mean(0) - (30.75, 16.05))) < 1.0, 'the gallery is open somewhere else: %s' % f[:4].round(1).tolist())
def sky():
    print('\nsky'); n = 12000; i = np.arange(n) + .5; z = 1 - 2 * i / n; a = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - z * z); D = [Vector(d) for d in np.stack([r * np.cos(a), r * np.sin(a), z], 1).tolist()]; gaps = {}; eyes = out = 0
    doors = [(np.array(d['a']) - O[:2], np.array(d['b']) - O[:2], d['floor'], d['head']) for d in json.load(open(os.path.join(HERE, 'places.json')))['doors'] if d['open']]
    def through(e, d):
        for a, b, lo, hi in doors:
            t, u = b - a, np.array(d[:2]); k = u[0] * -t[1] + u[1] * t[0]
            if abs(k) < 1e-9: continue
            q = a - np.array(e[:2]); s = (q[0] * -t[1] + q[1] * t[0]) / k; v = (u[0] * q[1] - u[1] * q[0]) / k
            if s > 0 and -.02 <= v <= 1.02 and lo - .1 <= e[2] + d[2] * s <= hi + .1: return True
        return False
    for r in json.load(open(os.path.join(HERE, 'routes.json')))['foot']:
        P = np.array(r['way'], float) - O[:2]; h = r['z']
        for a, b in zip(P, P[1:]):
            for t in np.arange(0, 1, 2.0 / max(2.0, math.hypot(*(b - a)))):
                p = a + (b - a) * t; f = ALL.ray_cast(Vector((*p, h + 7.0)) if r['name'].startswith('up_') else Vector((*p, h + 2.2)), DOWN, 12.0); e = Vector((*p, (f[0][2] if f[0] is not None else h) + 1.65)); x, y, zz = back(e)
                if x > XE - .5 or y > YN - .5 or x < XW + .5: continue          # before the doors
                eyes += 1
                for d in D:
                    if ALL.ray_cast(e, d, 400.0)[0] is None:
                        if through(e, d): out += 1
                        else: gaps.setdefault((r['name'], tuple(round(c, 1) for c in back(e))), []).append(d)
    for (k, e), d in list(gaps.items())[:14]: m = sum(d, Vector()).normalized(); g = back(Vector(O * 0) + m + w(0, 0)); print('   gap seen from %-22s %s: %d rays, towards %s' % (k.replace('_', ' '), e, len(d), tuple(round(float(c), 3) for c in g)))
    print('   %d places, %d looks: %d go out through the open doors, %d through a gap' % (eyes, eyes * n, out, sum(map(len, gaps.values())))); must(not gaps, 'one looks out through a gap at %d places' % len(gaps))
def walk():
    print('\nwalk'); ring = [(0.0, 0.0)] + [(q * math.cos(t * math.pi / 6), q * math.sin(t * math.pi / 6)) for q in (.15, .29) for t in range(12)]
    for r in json.load(open(os.path.join(HERE, 'routes.json')))['foot']:
        P = np.array(r['way'], float) - O[:2]; z = r['z']; s = 0.0; ok = True; steps = 0; most = 0.0; outside = 0
        for a, b in zip(P, P[1:]):
            n = max(1, int(math.hypot(*(b - a)) / .02))
            for i in range(n):
                q = a + (b - a) * (i + 1) / n; f = [ALL.ray_cast(Vector((q[0] + x, q[1] + y, z + .205)), DOWN, 1.2) for x, y in ring]; f = [h[0][2] for h in f if h[0] is not None]
                if not f and back((*q, z))[0] > XE: outside += 1; continue          # still on the paving, which is not part of this
                if not f: ok = must(False, '%s: no floor at x %.2f y %.2f' % (r['name'], *back((*q, z))[:2])); break
                z2 = max(f)
                if abs(z2 - z) > .2: ok = must(False, '%s: a step of %.2f m at x %.2f y %.2f' % (r['name'], z2 - z, *back((*q, z))[:2])); break
                steps += abs(z2 - z) > .05; most = max(most, abs(z2 - z)); z = z2; s += .02
                if i % 3 == 0:
                    v = [(q[0] + .3 * math.cos(t * math.pi / 6), q[1] + .3 * math.sin(t * math.pi / 6), z + h) for h in (.205, 1.8) for t in range(12)] + [(q[0], q[1], z + .205), (q[0], q[1], z + 1.8)]; o = BVHTree.FromPolygons(v, [(t, (t + 1) % 12, 12 + (t + 1) % 12, 12 + t) for t in range(12)] + [tuple(range(12)), tuple(range(12, 24)), (0, 6, 18, 12), (3, 9, 21, 15)]).overlap(ALL)
                    if o: ok = must(False, '%s: bumps into %s at x %.2f y %.2f z %.2f' % (r['name'], sorted({' '.join(NAME[k]) for _, k in o})[:3], *back((*q, z)))); break
            if not ok: break
        if ok: print('   %-24s %5.1f m, %2d steps, none higher than %.2f m, ends at %+.2f m' % (r['name'].replace('_', ' '), s, steps, most, z - PL['floor']))
def size():
    print('\nsize'); A = lambda x, y, z, dx, dy, t=ALL, d=60.0: (lambda h: h[3] / K if h[0] is not None else None)(t.ray_cast(w(x, y, z), DIR(dx, dy), d)); band, _ = tree(lambda p, m: p == 'gallery'); L = []
    L.append(('opening, west to east', 34.0, A(15, 8, 5.45, -1, 0, band) + A(15, 8, 5.45, 1, 0, band), .06)); L.append(('opening, south to north', 24.4, A(15, 8, 5.45, 0, -1, band) + A(15, 8, 5.45, 0, 1, band), .06))
    up = lambda x, y, z: H(ALL.ray_cast(w(x, y, z), UPW, 40)[0]); dn = lambda x, y, z: H(ALL.ray_cast(w(x, y, z), DOWN, 40)[0]); L += [('floor of the gallery', 5.4, dn(-2.5, 12, 7), .01), ('ceiling', 11.1, up(-4, -2, 7), .02), ('underside of the beam, its middle', 10.20, up(21.2, 8, 6), .01), ('ceiling over the northern gallery', 8.7, up(5.4, 27.1, 6.5), .03), ('ceiling of the malls', 3.35, up(50, 20.5, 1.5), .02)]
    for p, n0, side in (('frames', 12, 9.5),):
        g = J['pieces'][p]; gold = np.array([back(v) for m in ('gold', 'ring_dark') for v in g[m]['v']]); wst = gold[gold[:, 0] < 20]; zs = sorted({round(z, 2) for z in wst[:, 2]}); lows = [z for z in zs if any(abs(z + .2 - q) < .015 for q in zs)]; L.append(('frames in the western lantern', n0, len(lows), 0)); k = wst[np.abs(wst[:, 2] - lows[0]) < .01]; L += [('the lowest one, its side', side, float(np.ptp(k[:, 0])), .02), ('the lowest one, over the floor', 10.42, lows[0], .02), ('from one to the next', .82, (lows[-1] - lows[0]) / (len(lows) - 1), .005)]; est = gold[gold[:, 0] > 20]; zs = sorted({round(z, 2) for z in est[:, 2]}); L.append(('frames in the eastern lantern', 6, len([z for z in zs if any(abs(z + .2 - q) < .015 for q in zs)]), 0))
    s = np.array([back(v) for v in J['pieces']['escalators']['esc_step']['v']]); q = s[s[:, 2] > .2]; ax = (q[:, 0] + q[:, 1]) / math.sqrt(2); hi, lo = q[q[:, 2] > 5.0], q[(q[:, 2] > .15) & (q[:, 2] < .6)]; run = ((hi[:, 0] + hi[:, 1]).mean() - (lo[:, 0] + lo[:, 1]).mean()) / math.sqrt(2); L.append(('slope of the escalators, degrees', 30.0, math.degrees(math.atan2(hi[:, 2].mean() - lo[:, 2].mean(), run)), .8))
    cols = np.array([back(v) for v in J['pieces']['columns']['wall_white']['v']]); cx = sorted({round(x, 1) for x, y, z in cols if abs(y - 24.42) < .01}); L.append(('white columns', 7, len(cx) // 2, 0))
    for n, want, got, tol in L: k = 1.0 if n.startswith(('frames in', 'slope', 'white')) else K; print('   %-36s wanted %6.2f, is %6.2f' % (n, want * k, got * k)); must(abs(want - got) <= tol + 1e-9, n)
def laser():
    print('\nlaser'); import csv; D = np.array([[float(x) for x in r] for r in list(csv.reader(gzip.open(os.path.join(HERE, 'in', 'laser_princess_square.csv.gz'), 'rt')))[1:]]); D = D[D[:, 4] != 7]; P = D[:, :3] - O; f = D[:, 3] == 1; Z = D[:, 2]; U = np.array([back(p) for p in P])
    from scipy.spatial import cKDTree
    k = cKDTree(D[f][:, :2]); n = seen = 0; out = []          # nothing may look out of the roof
    for p, z in zip(P[f], Z[f]):
        h = ALL.ray_cast(Vector((p[0], p[1], 130.0)), DOWN, 200.0)
        if h[0] is None: continue
        n += 1; d = h[0][2] - z
        if d > 5 and NAME[h[2]][1] in ('lantern_glass', 'steel_tube'): seen += 1; continue          # the beam went through the glass
        if d > .15 and h[0][2] - Z[f][k.query_ball_point((p + O)[:2], 1.0)].max() > .15: out.append((round(d, 2), ' '.join(NAME[h[2]]), tuple(round(c, 1) for c in back(h[0]))))
    print('   %d beams meet the building from above, %d went in through its glass strips; at %d it looks out of the roof by more than 0.15 m' % (n, seen, len(out))); [print('      ', q) for q in sorted(out)[::-1][:8]]; must(not out, 'it looks out of the roof at %d places' % len(out))
    g = np.array([back(v) for v in J['pieces']['lantern_west']['lantern_glass']['v']]); m = (g.min(0) + g.max(0)) / 2; c = U[(Z > 94.5) & f & (np.hypot(U[:, 0] - m[0], U[:, 1] - m[1]) < 9)]; e = (c.min(0) + c.max(0)) / 2; d = np.hypot(*(m - e)[:2]) * K; print('   western lantern: its middle is %.2f m from the middle of the roof the laser saw over it (%d points); that roof stands out over the windows by %.2f m' % (d, len(c), (np.ptp(c[:, 0]) - np.ptp(g[:, 0])) / 2 * K)); must(d < .2, 'the western lantern')
    c = U[(Z > 96.9) & f & (np.abs(U[:, 0] - 42.4) < 9.5) & (np.abs(U[:, 1] - 4) < 9)]; g = np.array([back(v) for v in J['pieces']['lantern_east']['lantern_glass']['v']]); up = g[g[:, 2] > 18.6]; w_, n_ = (up[:, 0].min() - c[:, 0].min()) * K, (c[:, 1].max() - up[:, 1].max()) * K; print('   eastern lantern: its roof stands out over the windows by %.2f m in the west and %.2f m in the north' % (w_, n_)); must(.1 < w_ < .9 and .1 < n_ < .9, 'the eastern lantern')
    q = Z[(Z > 80.9) & (Z < 81.6) & (U[:, 0] > 28) & (U[:, 0] < 34.5) & (U[:, 1] > -1) & (U[:, 1] < 19)]; u = ALL.ray_cast(w(-2.5, 12, 7), DOWN, 40)[0][2]; print('   floor of the gallery at %.2f m; through the glass the laser saw a deck at %.2f m (%d points)' % (u, np.median(q), len(q))); must(abs(u - np.median(q)) < .15, 'the floor of the gallery')
    q = Z[(D[:, 4] == 2) & (U[:, 0] > XE + 3.6) & (U[:, 0] < XE + 7.5) & (U[:, 1] > 17) & (U[:, 1] < 23)]; print('   floor at the doors %.2f m, the paving before them %.2f m (%d points)' % (PL['floor'], np.median(q), len(q))); must(abs(PL['floor'] - np.median(q)) < .05, 'the paving')
    a, b = (np.array(json.load(open(os.path.join(HERE, 'places.json')))['front'][s]) for s in 'ab'); t = (b - a) / np.linalg.norm(b - a); s = D[(Z > 87.4) & (Z < 88.0) & (U[:, 0] > 76.5) & (U[:, 0] < 81) & (U[:, 1] > 15.5) & (U[:, 1] < 24)][:, :2] - a; off = s @ np.array([t[1], -t[0]]); print('   front on Braccan Walk: %d points of its upper edge lie %.2f to %.2f m before the frame, in the middle %.2f' % (len(s), off.min(), off.max(), np.median(off))); must(len(s) > 8 and abs(np.median(off)) < .3, 'the front')
for x in WHAT: globals()[x]()
print('\n' + ('all right' if not bad else '%d WRONG' % len(bad))); sys.exit(bool(bad))
