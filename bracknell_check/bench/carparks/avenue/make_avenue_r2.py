"""The Avenue car park once more, inside: six floors of 3.06 m, no ramp in the middle, both ramps along the north front, as the laser saw them in January 2020 (job 45).     Claude, 1 January 2027, for Project Bracknell.
    python make_avenue_r2.py          needs numpy, shapely, mapbox-earcut          writes out/avenue_r2.json.gz, materials.json, cars.json, openings.json, routes.json

Measured (in/laser_avenue.csv.gz, see RESULTS.md): the top deck with its small ridges; both ramps, every half metre; the storey of 3.06 m; the two openings beside the ramps' upper ends; the lifts' block; where the column lines run.  Mapped: where the lanes come in and out (OpenStreetMap, way 503709223).
By the council: the bays, the blue badges floor by floor, motorcycles, charging points.  Made up: the rest.

Frame A: a runs north (0 near the south front), b east.  Three bays of columns from a = 12.5 to 59, 15.5 m each: two rows of bays and an aisle between them.  Both ramps lie north of it: up the east one, down the west one, and both begin and end in the middle of the north front."""
import json, math, os, random, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box as rect
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); from kit import Frame, PAINT, Shape, STUFF, materials
from kit_parts import Bays, area, board, dirn, lamp, on, plate, poly, rail, rings, slab, soft, way
from kit_stairs import Stair
from kit_round import FACE, RoundStair, WALL
CREDIT = 'Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved. Outline and roads: OpenStreetMap contributors, ODbL.'
J = json.load(open(os.path.join(HERE, '..', 'in', 'places.json'), encoding='utf-8'))['avenue']; X = Shape((487040.0, 169540.0)); A = Frame(486988.0, 169516.5, .1515, .98846); E0, N0 = 487000.0, 169500.0          # true coordinates are written below as metres from here
H = 3.06; Z = [round(84.15 - H * (5 - k), 3) for k in range(6)]; NAME = ['LG', 'G', '1', '2', '3', '4']; SLAB, BEAM = .18, .70; PIECE = lambda k: 'level_%s' % NAME[k].lower(); STREET = 69.0
STUFF.update({'deck': ((150, 151, 150), .55, 'floor of the bays, concrete with a grey coating, slightly shiny'), 'aisle': ((118, 121, 124), .50, 'the aisles and the ramps, the same coating in a darker grey'), 'walk': ((92, 132, 104), .55, 'where one walks across, green coating'), 'top_deck': ((104, 105, 107), .85, 'asphalt on the open top deck'),
              'frame': ((205, 205, 201), .70, 'concrete and blockwork painted white'), 'steel': ((222, 223, 221), .40, 'steel beams and columns, painted white'), 'ceiling': ((196, 197, 194), .75, 'underside of the decks, ribbed steel sheet painted white'), 'wall_white': ((214, 213, 207), .60, 'walls of the stair towers, painted'), 'floor_tile': ((128, 126, 122), .35, 'large floor tiles in the hall'),
              'charger': ((60, 128, 84), .40, 'charging posts for electric cars'), 'screen': ((120, 124, 126), .55, 'screens round the plant on the top deck, grey steel')})
BAND = [(112, 78, 138), (66, 136, 92), (212, 122, 44), (44, 112, 168), (176, 54, 62), (204, 164, 40)]
for i, c in enumerate(BAND): STUFF['band_%s' % NAME[i].lower()] = (c, .45, 'the colour of floor %s: a band on its columns' % NAME[i])
OUTLINE = Polygon(J['parts'][0]['outline']).buffer(0).simplify(.25); inset = lambda d: OUTLINE.buffer(-d, join_style=2); T = lambda x0, y0, x1, y1: rect(E0 + x0, N0 + y0, E0 + x1, N0 + y1); at_ = lambda x, y: (E0 + x, N0 + y)
# ---------------------------------------------------------------- the ramps: a line down the middle of each, and its height against the floor above, both from the laser
IN, OUTER = 2.50, 2.40          # so far the lane reaches to the right (inwards) and to the left of that line
def line_(parts, step=.55):
    """straight pieces and arcs to the right -> [(E, N, c, s, metres)]"""
    L = []; d = 0.0
    for p in parts:
        if p[0] == 'arc': (_, cx, cy, r, a0, a1) = p; n = max(2, math.ceil(math.radians(a0 - a1) * r / step)); Q = [(E0 + cx + r * math.cos(t), N0 + cy + r * math.sin(t), math.sin(t), -math.cos(t), r * math.radians(a0 - a1) / n) for t in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1))]
        else: (_, x0, y0, x1, y1) = p; D = math.hypot(x1 - x0, y1 - y0); n = max(1, round(D / 2.3)); Q = [(E0 + x0 + (x1 - x0) * i / n, N0 + y0 + (y1 - y0) * i / n, (x1 - x0) / D, (y1 - y0) / D, D / n) for i in range(n + 1)]
        for i, q in enumerate(Q):
            if i: d += q[4]
            if i or not L: L.append((*q[:4], d))
    return L
WEST = line_([('arc', 14.55, 71.6, 5.2, 180, 90), ('line', 14.55, 76.8, 26.0, 76.8), ('arc', 26.0, 67.8, 9.0, 90, 0)]); EAST = line_([('arc', 56.0, 67.0, 9.0, 180, 90), ('line', 56.0, 76.0, 68.1, 76.0), ('arc', 68.1, 70.8, 5.2, 90, 0)])
DOWN = [(0, 0), (2, -.05), (4, -.20), (6, -.43), (8.17, -.70), (19.62, -1.80), (23, -2.12), (25, -2.31), (27.6, -2.55), (31.4, -2.90), (33.76, -H)]; UP = [(0, -H), (2.4, -2.90), (8.84, -2.36), (14.14, -1.86), (20, -1.26), (26.24, -.64), (28.4, -.43), (30.4, -.24), (32.6, -.07), (34.41, 0)]          # against the floor above
BANK = {'W': [(0, 0), (8, .025), (19.7, .025), (25, .08), (30, .05), (33.76, 0)], 'E': [(0, 0), (4, .05), (9, .08), (14.1, .04), (26.3, .04), (34.41, 0)]}          # higher on the left, metres for a metre
KERB, TUBES = .35, (.52, .67, .83)          # at the outer edge of the ramps: a low wall, three tubes over it
RAMP = dict(W=(WEST, DOWN), E=(EAST, UP)); OPEN = {w: min((q[4] if w == 'W' else L[-1][4] - q[4] for q in L), key=lambda m: abs(m - 6.7)) for w, (L, _) in RAMP.items()}          # so far from its upper end is the lowest ramp open below (a place where it has a cut anyway)
side = lambda p, d: (p[0] + p[3] * d, p[1] - p[2] * d)          # d to the right
def band(w, s0=-9, s1=99, d0=-OUTER, d1=IN): L = [p for p in RAMP[w][0] if s0 <= p[4] <= s1]; return Polygon([side(p, d0) for p in L] + [side(p, d1) for p in L[::-1]]).buffer(0)
def ribbon(p, L, d0, d1, top, low, mat, cuts=(), **m):
    """a closed strip along L from d0 to d1 (to the right); top and low: functions of (point, d).  cuts: where its top is cut lengthwise, so that a bend doesn't show as a fan"""
    V = [[(*side(q, d), h(q, d)) for d, h in ((d0, top), (d1, top), (d1, low), (d0, low))] for q in L]; f = lambda n, *P: X.face(p, m.get(n, mat), P); T_ = [[(*side(q, d), top(q, d)) for d in (d0, *cuts, d1)] for q in L]
    for (lt, rt, rb, lb), (Lt, Rt, Rb, Lb), A_, B_ in zip(V, V[1:], T_, T_[1:]): [f('top', A_[i + 1], B_[i + 1], B_[i], A_[i]) for i in range(len(A_) - 1)]; f('bottom', lb, Lb, Rb, rb); f('side', rb, Rb, Rt, rt); f('side', Lb, lb, lt, Lt)
    for (lt, rt, rb, lb), t, s in ((V[0], T_[0], 1), (V[-1], T_[-1], -1)): [f('side', *((lb, rb, rt, t[-2]) if i == 0 else (lb, t[-1 - i], t[-2 - i]))[::s]) for i in range(len(t) - 1)]          # the two ends
# ---------------------------------------------------------------- the floors' shape
_turn = lambda d: (math.sin(math.radians(d)), math.cos(math.radians(d))); NWF, NEF = Frame(486996.3, 169573.7, *_turn(4.0)), Frame(487097.45, 169570.85, *_turn(8.7))          # both northern stair towers: the middle of their round ends, and which way these look; from 280 points of the survey (the roof, and a ledge at every floor)
WESTW = lambda n: -4.99 + .1786 * (n - 50.0)          # the middle of the wall along the west side (0.44 m thick, up to 86.57 m): E over N, both from (487000, 169500); 30 points of the survey
I = inset(.47).difference(unary_union([area(NWF, -7.09, 9, -9, WALL - .02), T(-9, 74.63, .2, 99), area(NEF, -9.5, 9, -WALL + .02, 9), Polygon([(E0 + 91.42 + .1766 * (n - 50.0) - .47 + x, N0 + n) for n, x in ((41.0, 0), (64.0, 0), (64.0, 9), (41.0, 9))]), Polygon([(E0 + WESTW(n) + .18 + x, N0 + n) for n, x in ((26.5, 0), (66.9, 0), (66.9, -14), (26.5, -14))])]
    + [Polygon([(E0 + x0, N0 + y0 - .48), (E0 + x1, N0 + y1 - .48), (E0 + x1, N0 + 99), (E0 + x0, N0 + 99)]) for x0, y0, x1, y1 in ((-.72, 75.1, 6.88, 75.05), (36.78, 74.8, 46.12, 74.5), (75.8, 73.85, 95.0, 73.37))]));          # the last five: the east side and the west side are straight lines, as the survey has them (the map's outline goes up to 2 m too far); and behind the planted walls of the north front the floors end at their backs
WT, ET = at_(14.55, 71.6), at_(68.1, 70.8); VOIDS = [T(11.3, 69.4, 13.3, 73.2), T(68.8, 68.4, 70.8, 72.3)]          # two openings through all floors
NORTH = lambda top: [T(14.5 if top else 4.0, 74.2, 38.6, 99), T(45.0, 73.5, 68.1 if top else 79.4, 99)] + ([T(6.68, 71.6, 14.56, 99).difference(Point(*WT).buffer(2.7, 32)), T(68.05, 70.8, 75.83, 99).difference(Point(*ET).buffer(2.7, 32))] if top else [])
# the top deck's own surface: heights at the corners of a grid, fitted to 15,000 points of the survey; each field is two triangles
KA = [-15.0, 4.0, 12.5, 20.2, 28.0, 35.7, 43.5, 51.2, 59.0, 66.5, 76.0]; KB = [-6.0, 22.0, 34.0, 46.0, 58.0, 70.0, 82.0, 89.0, 104.0]
KZ = [[84.35, 84.33, 84.31, 84.35, 84.31, 84.29, 84.22, 84.23, 84.38], [84.04, 84.11, 84.12, 84.05, 84.13, 84.24, 84.40, 84.51, 84.70], [84.06, 84.06, 84.07, 84.08, 84.22, 84.36, 84.47, 84.69, 85.00], [84.17, 84.14, 84.14, 84.14, 84.21, 84.31, 84.39, 84.57, 84.83], [84.07, 84.04, 84.04, 84.04, 84.13, 84.19, 84.19, 84.34, 84.56], [84.17, 84.14, 84.15, 84.14, 84.21, 84.25, 84.24, 84.38, 84.57],
      [84.05, 84.04, 84.05, 84.06, 84.04, 84.05, 84.07, 84.21, 84.43], [84.15, 84.06, 84.05, 84.05, 84.10, 84.15, 84.15, 84.28, 84.54], [84.29, 84.22, 84.18, 84.14, 84.14, 84.09, 84.02, 84.15, 84.33], [84.46, 84.42, 84.38, 84.31, 84.33, 84.28, 84.24, 84.33, 84.51], [84.47, 84.38, 84.30, 84.22, 84.18, 84.21, 84.40, 84.51, 84.60]]
TRI = []
for i in range(len(KA) - 1):
    for j in range(len(KB) - 1):
        C = [(KA[u], KB[v], KZ[u][v]) for u, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
        for t in ((C[0], C[1], C[2]), (C[0], C[2], C[3])): Q = [(*A.at(a, b), z) for a, b, z in t]; TRI.append((Polygon([q[:2] for q in Q]), np.linalg.solve(np.array([[E - E0, N - N0, 1.0] for E, N, _ in Q]), [q[2] for q in Q])))
def zt(E, N):
    a, b = A.ab(E, N); i = min(max(np.searchsorted(KA, a) - 1, 0), len(KA) - 2); j = min(max(np.searchsorted(KB, b) - 1, 0), len(KB) - 2); u, v = (a - KA[i]) / (KA[i + 1] - KA[i]), (b - KB[j]) / (KB[j + 1] - KB[j]); c = TRI[2 * (i * (len(KB) - 1) + j) + (0 if u >= v else 1)][1]; return float(c[0] * (E - E0) + c[1] * (N - N0) + c[2])
ztop = lambda a, b: zt(*A.at(a, b))
ZS = lambda x, y: Z[:5] + [round(zt(*at_(x, y)), 3)]
NW = RoundStair(X, 'north_west', NWF, ZS(-.2, 67.8), 1, base=66.6, names=NAME); NE = RoundStair(X, 'north_east', NEF, ZS(92.6, 65.2), -1, base=68.1, names=NAME)
S = Stair(X, 'south', Frame(*A.at(-3.2, 52.7), *dirn(A, 0, -1)[:2]), Z[:5] + [round(ztop(12.9, 48.1), 3)], 8.9, 15.8, deck=(3.35, 5.75), front=(72.0, 3.35, 5.75), lifts=True, sign=7.3, wall='wall_white', slab=SLAB, names=NAME, top=3.45, words='LIFTS', street=1); TOWERS = [NW, NE, S]
S.all = area(S.f, 0, S.L, .2, S.deep)
TW = unary_union([t.all.buffer(-.02) for t in TOWERS]); LANE = T(84.7, 64.0, 92.7, 99)          # the way in and out, on the lowest floor
def floor(k):
    g = I.difference(unary_union(NORTH(k > 0))).difference(TW); g = g.difference(unary_union(VOIDS)) if k else g.difference(T(84.7, 72.2, 92.7, 99)); return g.difference(unary_union([band('W', 19, 99).intersection(T(20, 60, 45, 74.21)), band('E', -9, 15).intersection(T(40, 60, 60, 73.51))])) if k < 5 else g
def zf(k): return ztop if k == 5 else lambda a, b: Z[k]
def paint(k, mat, f, C, lift=PAINT, p=None):
    """a flat face on floor k; on the top deck it is cut where the surface folds"""
    p = p or PIECE(k)
    if k < 5: X.up(p, mat, f, C, Z[k], lift); return
    g = Polygon([f.at(*c) for c in C])
    for t, c in TRI:
        if not t.intersects(g): continue
        for q in rings(g.intersection(t.buffer(-.002, join_style=2))):          # (a hair apart, so that each piece is a face of its own)
            P = list(q.exterior.coords)[:-1]; P = P if q.exterior.is_ccw else P[::-1]
            if q.area > 1e-4: X.add(p, mat, [(E, N, c[0] * (E - E0) + c[1] * (N - N0) + c[2] + lift) for E, N in P], [(0, i, i + 1) for i in range(1, len(P) - 1)], [(E % 1000, N % 1000) for E, N in P])
DONE = set()
def line(k, mat, f, p, q, w, lift=PAINT):
    key = (k, mat, *(round(v, 2) for v in (*p, *q)))
    if key in DONE: return
    DONE.add(key); d = math.hypot(q[0] - p[0], q[1] - p[1]); x, y = (q[0] - p[0]) / d * w / 2, (q[1] - p[1]) / d * w / 2; paint(k, mat, f, [(p[0] + y, p[1] - x), (p[0] - y, p[1] + x), (q[0] - y, q[1] + x), (q[0] + y, q[1] - x)], lift)
def arrow(k, f, a, b, da, db, long=2.4, wide=.75, lift=.012):
    n = math.hypot(da, db); da, db = da / n, db / n; P = lambda u, v: (a + u * da - v * db, b + u * db + v * da); h = long / 2; paint(k, 'line', f, [P(-h, -.09), P(h - .8, -.09), P(h - .8, .09), P(-h, .09)], lift); paint(k, 'line', f, [P(h - .8, -wide / 2), P(h, 0), P(h - .8, wide / 2)], lift)
# ---------------------------------------------------------------- floors, beams, columns
DOOR = (.35, 1.55)          # from the north-west stairs over the lowest floor to the street: a door in the closed part of the front, E from, to
AI = [20.25, 35.75, 51.25]; NOSE = [12.5, 28.0, 43.5, 59.0]; CW, CE = 10.4, 87.0; W = 2.4; B0 = 13.4; EARTH = unary_union([T(-20, -10, 120, 27.2), T(80, 20, 120, 64.5)])          # the south and the east, where the survey's ground lies 1.5 to 3 m over the lowest floor
FEET = unary_union([band('W', 19, 31.3), band('E', 2.4, 15)]); JOINT = unary_union([T(6.5, 71.2, 11.95, 72.0), T(70.75, 70.4, 76.0, 71.2)]); ER = Frame(A.E, A.N, *dirn(A, 0, 1)[:2])          # ER: the same axes, its a is b, its b is -a
def decks():
    for k, z in enumerate(Z):
        p = PIECE(k); g = floor(k); m = dict(bottom='ceiling', side='frame')
        if k < 5: slab(X, p, g, z - SLAB, z, 'deck', top='deck', **m)
        else:
            for t, c in TRI: h = lambda E, N, d=0.0, c=c: c[0] * (E - E0) + c[1] * (N - N0) + c[2] + d; slab(X, p, g.intersection(t), lambda E, N: h(E, N, -SLAB), h, 'top_deck', top='top_deck', **m)
        gaps = [TW.buffer(.32, join_style=2), *([JOINT] if k else [LANE, NORTHWALL.buffer(.02), T(DOOR[0], 73.5, DOOR[1], 99)]), *([band('W', 19, 99, -2.9, 2.9), band('E', -9, 15, -2.9, 2.9), T(32.1, 67.2, 37.9, 68.4), T(44.1, 66.4, 49.9, 67.6)] if k < 5 else [])]; gaps = unary_union(gaps + ([area(A, -30, -2.9, 38, 57)] if k == 1 else []) + ([T(14.4, 72.9, 37.0, 74.4), T(45.8, 72.3, 68.3, 73.7)] if k == 5 else [])); ring = g.buffer(-.008, join_style=2).difference(g.buffer(-.15, join_style=2)).difference(gaps); h = zt if k == 5 else lambda E, N: z
        if k == 0: slab(X, p, ring.intersection(EARTH).normalize(), 67.95, Z[1] - SLAB + .032, 'frame'); ring = ring.difference(EARTH); gaps = gaps.union(EARTH)          # the lowest floor lies in the ground there: a closed wall up to the next floor
        slab(X, p, ring.segmentize(3.0) if k == 5 else ring.normalize(), (lambda E, N: h(E, N) - .06) if k else (lambda E, N: 67.95), lambda E, N: h(E, N) + (.42 if k < 5 else 1.10), 'frame')          # (round the lowest floor it goes down into the ground, so that nobody looks in under it)
        if k < 5:
            for c in [g.buffer(-.075, join_style=2).simplify(.02)]:
                for r in [c.exterior, *c.interiors] if c.geom_type == 'Polygon' else [q for d in c.geoms for q in (d.exterior, *d.interiors)]:
                    l = LineString(r.coords).difference(gaps.buffer(.02))
                    for s in getattr(l, 'geoms', [l]):
                        P = list(s.coords)
                        for u, v in zip(P, P[1:]):
                            d = math.hypot(v[0] - u[0], v[1] - u[1])
                            if d < .5: continue
                            f = Frame(u[0], u[1], v[0] - u[0], v[1] - u[1]); [X.box(p, 'galvanised', f, .02, d - .02, -.025, .025, z + q - .03, z + q + .03) for q in (.75, 1.10)]; n = max(1, round(d / 4.8)); [X.box(p, 'galvanised', f, min(max(d * i / n, .05), d - .05) - .03, min(max(d * i / n, .05), d - .05) + .03, -.03, .03, z + .38, z + 1.13) for i in range(n + 1)]
            for a in AI: paint(k, 'aisle', A, [(a - 2.9, B0), (a - 2.9, 83.3), (a + 2.9, 83.3), (a + 2.9, B0)])
            for b0, b1 in ((7.5, 13.3), (83.4, 90.1)): paint(k, 'aisle', A, [(9.5, b0), (9.5, b1), (54.1, b1), (54.1, b0)])
        beams(k) if k else None
NORTHWALL = unary_union([T(6.0, 74.05, 7.3, 74.2), T(13.7, 74.05, 26.6, 74.2), T(35.9, 74.05, 38.6, 74.2), T(45.0, 73.35, 46.1, 73.5), T(56.4, 73.35, 69.9, 73.5), T(75.3, 73.35, 79.0, 73.5)])
def beams(k):
    """steel beams every 3.6 m from one line of columns to the next, and heavier ones on the columns"""
    q = PIECE(k - 1); REG = floor(k).buffer(-.10).difference(unary_union([v.buffer(.15, join_style=2) for v in VOIDS] + [t.all.buffer(.05) for t in TOWERS] + [FEET.buffer(.3)])); KN = lambda K, u, v: [u] + [x + .013 for x in K if u + .05 < x < v - .05] + [v]
    for b in [B0 - 3.6 * i for i in (1, 2, 3)] + [B0 + 3.6 * i for i in range(21)] + [88.9, 92.4, 94.9]:
        c = LineString([A.at(-12.0, b), A.at(80, b)]).intersection(REG)
        for g in getattr(c, 'geoms', [c]):
            if g.length < 1.2: continue
            a0, a1 = sorted(A.ab(*p)[0] for p in (g.coords[0], g.coords[-1])); h = zf(k); cut = KN(KA, a0, a1) if k == 5 else [a0, a1]
            for u, v in zip(cut, cut[1:]): X.box(q, 'steel', A, u, v, b - .02, b + .02, lambda a, _: h(a, b) - BEAM + .015, lambda a, _: h(a, b) - SLAB + .02); X.box(q, 'steel', A, u + (.005 if u == a0 else 0), v - (.005 if v == a1 else 0), b - .12, b + .12, lambda a, _: h(a, b) - BEAM, lambda a, _: h(a, b) - BEAM + .03)
    for a in NOSE:
        c = LineString([A.at(a, .5), A.at(a, 97)]).intersection(REG)
        for g in getattr(c, 'geoms', [c]):
            if g.length < 1.5: continue
            b0, b1 = sorted(A.ab(*p)[1] for p in (g.coords[0], g.coords[-1])); h = zf(k); cut = KN(KB, b0, b1) if k == 5 else [b0, b1]
            for u, v in zip(cut, cut[1:]): X.box(q, 'steel', ER, u, v, -a - .02, -a + .02, lambda x, _: h(a, x) - BEAM - .07, lambda x, _: h(a, x) - SLAB + .021); X.box(q, 'steel', ER, u + (.006 if u == b0 else 0), v - (.006 if v == b1 else 0), -a - .14, -a + .14, lambda x, _: h(a, x) - BEAM - .085, lambda x, _: h(a, x) - BEAM - .05)
COLB = [B0 + 7.2 * i for i in range(10)] + [83.0]; FREE = {59.0: ((9.5, 17.5), (35.6, 42.8), (47.8, 55.0), (74.0, 80.6), (84, 99)), 12.5: ((39.0, 58.0),)}
def columns():
    ALL = floor(0)
    for k in range(1, 6): ALL = ALL.intersection(floor(k))
    for a in NOSE:
        for b in [1.45] + COLB + [95.45]:
            s = area(A, a - .2, a + .2, b - .2, b + .2)
            if any(u < b < v for u, v in FREE.get(a, ())) or not ALL.buffer(-.02).contains(s): continue
            X.box('columns', 'steel', A, a - .16, a + .16, b - .16, b + .16, Z[0] - .35, ztop(a, b) - .06); [X.box(PIECE(k), 'band_' + NAME[k].lower(), A, a - .168, a + .168, b - .168, b + .168, Z[k] + 1.05, Z[k] + 1.55) for k in range(5)]
def ramps():
    for w, (L, TAB) in RAMP.items():
        foot = (lambda s: L[-1][4] - s) if w == 'W' else (lambda s: s); q0 = L[0] if w == 'W' else L[-1]
        for k in range(5):
            p = PIECE(k); far = lambda s: L[-1][4] - foot(s)          # metres from the foot, and from the upper end
            def top(q, d, k=k): return Z[k + 1] + on(TAB, q[4]) - on(BANK[w], q[4]) * d + ((zt(*side(q0, d)) - Z[5]) * max(0.0, 1 - far(q[4]) / 6.0) if k == 4 else 0.0)
            M = [q for q in L if foot(q[4]) > .9 and far(q[4]) > .25]
            for U, solid in ((L, False),) if k else (([q for q in L if far(q[4]) >= OPEN[w] - .01], True), ([q for q in L if far(q[4]) <= OPEN[w] + .01], False)):          # the lowest ramp stands on the ground as far as the hedge goes before it
                low = (lambda q, d: 68.15) if solid else lambda q, d: top(q, d) - .22
                skirt = lambda q, d: min(low(q, d) + .03, Z[k] - .14) if foot(q[4]) < (5.5 if d < 0 else 12.8) else low(q, d) + .03          # where it lies in a floor its side walls close the gap to that floor
                ribbon(p, U, -OUTER, IN, top, low, 'aisle', (-.9, .9), bottom='ceiling', side='frame'); E_ = [q for q in U if q in M]
                ribbon(p, E_, -OUTER - .15, -OUTER + .01, lambda q, d: top(q, d) + KERB, skirt, 'frame'); ribbon(p, E_, IN - .12, IN + .012, lambda q, d: top(q, d) + .95, lambda q, d: skirt(q, d) + .002, 'frame')
            R_ = [q for i, q in enumerate(M) if i % 2 == 0 or i == len(M) - 1 or q[4] - M[i - 1][4] > 1.0]
            for h in TUBES: ribbon(p, R_, -OUTER - .095, -OUTER - .045, lambda q, d: top(q, d) + h + .025, lambda q, d: top(q, d) + h - .025, 'galvanised')
            for q in [min(M, key=lambda q: abs(q[4] - s)) for s in np.linspace(M[0][4] + .3, M[-1][4] - .3, 13)]: E, N = side(q, -OUTER - .07); f = Frame(E, N, q[2], q[3]); X.box(p, 'galvanised', f, -.025, .025, -.02, .02, top(q, -OUTER) + KERB - .03, top(q, -OUTER) + TUBES[-1] + .03)
            if k == 0:          # two columns under the open end
                for s in (.9, 4.2): q = min(L, key=lambda q: abs(far(q[4]) - s)); E, N = side(q, -OUTER + .35); X.box('columns', 'frame', Frame(E, N, q[2], q[3]), -.22, .22, -.22, .22, 68.1, top(q, -OUTER) - .21)
            for s in ((11.5, 17.0) if w == 'W' else (17.0, 23.0)):          # arrows on the straight part, lamps under the ramp above
                i = min(range(len(L)), key=lambda i: abs(L[i][4] - s)); E, N, c, n, s0 = L[i]; f = Frame(E, N, c, n); sl = (on(TAB, s0 + 1) - on(TAB, s0 - 1)) / 2; bk = on(BANK[w], s0); X.arrow(p, 'line', f, 0, 0, 1, 0, lambda a, b: top(L[i], 0) + sl * a - bk * b)
                if 0 < k: P = [(*f.at(a, -1.2), top(L[i], -1.2) + sl * a - .22 - .03) for a in (-.7, .7)]; X.bar(PIECE(k - 1), 'lamp_body', *P, .14, .09); X.face(PIECE(k - 1), 'lamp', [(*f.at(a, -1.2 + b), top(L[i], -1.2) + sl * a - .22 - .03 - .045 - .008) for a, b in ((-.66, -.055), (.66, -.055), (.66, .055), (-.66, .055))])
# ---------------------------------------------------------------- bays, arrows, signs, lamps
BLUE = {0: 16, 1: 16, 2: 8, 3: 10, 4: 10, 5: 8}; P = []
def bay(k, a, b, da, db, blue=False): EE, NN = A.at(a, b); P.append(dict(E=round(EE, 2), N=round(NN, 2), z=round(zf(k)(a, b), 3), heading=round(A.heading(da, db), 1), deck=k + 1, blue=blue))
def row(k, nose, tail, n0, n1, out=(), along='b', start=B0):
    """bays n0 to n1, W wide, side by side along b (or a), their noses at 'nose'"""
    d = 1 if tail > nose else -1; q = (lambda x, y: (y, x)) if along == 'b' else (lambda x, y: (x, y)); free = [i for i in range(n0, n1 + 1) if i not in out]
    for i in range(n0, n1 + 2):
        if i in free or i - 1 in free: line(k, 'line', A, q(start + i * W, nose + d * .32), q(start + i * W, tail), .10)
    for i in free: bay(k, *q(start + (i + .5) * W, (nose + tail) / 2), *q(0, -d))
def pair(k, nose, tail, b):
    """two blue-badge bays with a hatched strip of 1.2 m between them: 6 m from b on"""
    d = 1 if tail > nose else -1
    for u in (b, b + 2.4, b + 3.6, b + 6.0): line(k, 'line', A, (nose + d * .32, u), (tail, u), .10)
    for u in (b + 1.2, b + 4.8): bay(k, (nose + tail) / 2, u, -d, 0, True); paint(k, 'line_blue', A, [(tail - d * 1.0, u - .5), (tail - d * 1.0, u + .5), (tail - d * 2.0, u + .5), (tail - d * 2.0, u - .5)])
    hatch(k, min(nose, tail) + .4, max(nose, tail) - .1, b + 2.52, b + 3.48)
def hatch(k, a0, a1, b0, b1, mat='line_yellow'):
    R = rect(a0, b0, a1, b1); w = b1 - b0
    for i in range(int((a1 - a0 + w) / .9) + 1):
        g = LineString([(a0 - w + i * .9 + .3, b0), (a0 + i * .9 + .3, b1)]).intersection(R)
        if g.length > .4: line(k, mat, A, *g.coords, .10)
STRIP = (4.45, 6.85, 12.2)          # the strip beside the lifts: blue-badge bays in line along the south front (a from, a to), and the lane as far as a = 12.2
def bays():
    for k in range(6):
        r1 = 9 if k != 5 else 10; n = BLUE[k]
        # the row that faces the lifts
        need = n if k == 5 else n - 8; west, east = (need // 2 + 1) // 2 * 1, need // 2 - (need // 2 + 1) // 2; lost = lambda m: math.ceil(6.0 * m / W - .01)          # pairs on either side of the lifts
        row(k, 12.52, 17.32, 0, 9 - lost(west)); [pair(k, 12.52, 17.32, B0 + 10 * W - 6.0 * (i + 1)) for i in range(west)]; row(k, 12.52, 17.32, 19 + lost(east), 28); [pair(k, 12.52, 17.32, B0 + 19 * W + 6.0 * i) for i in range(east)]
        if k < 5:          # blue-badge bays in line beside the lifts
            for u in (14.0, 20.0, 26.0, 32.0, 59.2, 65.2, 71.2, 77.2):
                a0, a1, _ = STRIP; [line(k, 'line', A, (a0 + .05, v), (a1, v), .10) for v in (u, u + 4.8)]; line(k, 'line', A, (a1, u + .05), (a1, u + 4.75), .10); hatch(k, a0 + .1, a1 - .05, u + 4.95, u + 5.85); bay(k, (a0 + a1) / 2, u + 2.4, 0, -1, True); paint(k, 'line_blue', A, [(5.15, u + 1.9), (5.15, u + 2.9), (6.15, u + 2.9), (6.15, u + 1.9)])
            for b in (72.5, 62.0, 24.0, 17.0): arrow(k, A, 9.6, b, 0, -1)
            arrow(k, A, 14.6, 55.6, 1, 0); arrow(k, A, 14.6, 41.0, -1, 0)
        for nose, tail in ((27.98, 23.18), (28.02, 32.82), (43.48, 38.68), (43.52, 48.32)): row(k, nose, tail, 0, 28, (6, 7, 8, 9) if k == 5 and nose == 28.02 else ())
        # the northern row makes way for the ramps
        gap = {0: (0, 9, 10, 11, 14, 15, 16, 17)}.get(k, (0, 1, 9, 10, 11, 14, 15, 16, 17, 25, 26, 27)) if k < 5 else (0, 1, 25, 26, 27); row(k, 58.98, 54.18, 0, 28, gap)
        row(k, 2.60, 7.40, 0, 18, along='a', start=4.0); row(k, 95.05, 90.25, 0, 15 if k == 0 else 20, along='a', start=8.0)
        if k == 0:          # motorcycles, and charging posts
            for i in range(15): line(k, 'line', A, (59.3, 58.0 + 1.1 * i), (61.6, 58.0 + 1.1 * i), .08)
            for i in range(4): b = B0 + (25.0 + i) * W; X.box(PIECE(0), 'charger', A, 12.62, 12.78, b - .14, b + .14, Z[0] - .02, Z[0] + 1.45); X.box(PIECE(0), 'black', A, 12.77, 12.792, b - .09, b + .09, Z[0] + 1.0, Z[0] + 1.28)
        for b in (76.0, 62.0, 30.0, 20.0): arrow(k, A, AI[2], b, 0, -1)
        for b in (24.0, 46.0, 68.0): arrow(k, A, AI[1], b, 0, 1); arrow(k, A, AI[0], b + (4 if b > 50 else -2), 0, -1)
        for a, d in ((42.0, -1), (28.0, 1)): arrow(k, A, a, CW, d, 0)
        for a, d in ((43.5, 1), (28.0, -1)): arrow(k, A, a, CE, d, 0)
        if k < 5: arrow(k, A, 56.0, 51.2, 1, -.15)
        if k: arrow(k, A, 55.6, 12.9, 1, -.15); arrow(k, A, 61.5, 76.9, -1, .15)
        if k < 5: arrow(k, A, 55.6, 39.1, -1, .15)
        # a green way from the lifts to the cars, and stripes over the aisle
        paint(k, 'walk', A, [(12.75, 46.0), (12.75, 50.6), (17.2, 50.6), (17.2, 46.0)]); [line(k, 'line', A, (17.5, 46.4 + .78 * i), (23.0, 46.4 + .78 * i), .40, .012) for i in range(6)]
        for b in (B0 + 7 * W + .05, B0 + 22 * W - .05):          # rainwater pipes beside two columns
            pass
def fittings():
    EA = lambda a: Frame(*A.at(a, 0), *dirn(A, 0, 1)[:2])
    for k, z in enumerate(Z):
        p = PIECE(k)
        if k < 5:
            under = lambda a, b: (zf(k + 1)(a, b) if k == 4 else Z[k + 1]) - SLAB
            for a in [c + d for c in AI for d in (-2.35, 2.35)] + ([9.3] if True else []):
                for i in range(12):
                    b = 11.6 + 7.2 * i
                    if a < 12 and 38 < b < 56: continue
                    lamp(X, p, EA(a), b, 0, min(under(a, b - .8), under(a, b + .8)) + .012, 1.5)
            for a in (57.0, 62.5):
                for b in (40.4, 51.6) + ((77.6, 88.4) if a > 60 or k else (88.4,)): g = A.at(a, b); Point(*g).within(FEET.buffer(.9)) or lamp(X, p, EA(a), b, 0, min(under(a, b - .8), under(a, b + .8)) + .012, 1.5)
            bot = Z[k + 1] - BEAM if k < 4 else None
            for a, b, d, t, m in ((AI[2], 56.6, -1, 'UP >' if k < 4 else 'TO THE TOP >', 'sign_blue'), (AI[2], 20.6, -1, 'WAY OUT >' if k else '< WAY OUT', 'sign_blue'), (AI[1], 78.2, 1, '< WAY OUT', 'sign_blue'), (AI[0], 56.6, -1, '< LIFTS', 'sign_green'), (AI[1], 20.6, 1, 'LIFTS >', 'sign_green')):
                i = round((b - B0) / 3.6); b = B0 + 3.6 * i; y = bot if bot else min(ztop(a + q, b) for q in (-1, 1)) - BEAM; board(X, p, A, a, b - d * .145, 0, d, y + .245, t, m, .15)
        for b in COLB[1::3]:          # the floor's name on the columns
            for a, d in ((28.0, -1), (28.0, 1), (43.5, 1)): plate(X, p, A, a + d * .16, b, d, 0, (ztop(a, b) if k == 5 else z) + 1.95, .42, .42, NAME[k], .26, 'band_' + NAME[k].lower()) if k < 5 else None
        if k < 5: [X.box(p, 'kerb', ER, u, v, -a - .09, -a + .09, z - .03, z + .11) for a, L in ((12.44, ((B0, 37.4), (59.0, 83.0))), (28.0, ((B0, 83.0),)), (43.5, ((B0, 83.0),)), (59.05, ((18.2 if k else B0, 35.0), (42.2, 46.9), (54.2, 73.4 if k else 83.0)))) for u, v in L]
        # walls beside the lifts' block, and a room for the plant behind the northern row
        up = (lambda a, b: (ztop(a, b) + 1.1)) if k == 5 else lambda a, b: (zf(k + 1)(a, b) - SLAB + .03)
        for b0, b1 in ((40.35, 43.85), (52.65, 54.05)): X.box(p, 'frame', A, 3.5, 3.7, b0, b1, lambda a, b: zf(k)(a, b) - .05, up)
        if 0 < k < 5: X.box(p, 'frame', A, 59.35, 64.6, 57.0, 71.0, z - .05, up); X.box(p, 'dark_steel', A, 59.31, 59.40, 64.0, 65.9, z + .01, z + 2.1)
    for a in (28.0, 43.5):          # lamps on posts on the top deck
        for b in (20.6, 42.2, 63.8, 82.9):
            z = ztop(a, b); X.rod(PIECE(5), 'galvanised', (*A.at(a, b), z - .02), (*A.at(a, b), z + 5.0), .06); X.bar(PIECE(5), 'galvanised', (*A.at(a - .75, b), z + 5.0), (*A.at(a + .75, b), z + 5.0), .06, .06)
            for s in (-1, 1): X.box(PIECE(5), 'lamp_body', A, a + s * .95 - .28, a + s * .95 + .28, b - .13, b + .13, z + 4.965, z + 5.075); X.face(PIECE(5), 'lamp', [(*A.at(a + s * .95 + u, b + v), z + 4.957) for u, v in ((-.25, -.11), (.25, -.11), (.25, .11), (-.25, .11))])
            plate(X, PIECE(5), A, a - .06, b, -1, 0, z + 2.1, .42, .42, '4', .26, 'band_4')
    # what the laser saw standing on the top deck: two places with plant beside the lifts, and a pair of tall heads; what they are I only guess
    for m, a0, a1, b0, b1, h in (('galvanised', 6.9, 10.9, 28.3, 31.7, 85.72), ('galvanised', 11.05, 12.45, 28.2, 36.3, 86.22), ('galvanised', 6.6, 8.9, 32.7, 34.9, 85.30), ('galvanised', 3.95, 6.5, 34.35, 35.2, 85.75), ('screen', 8.9, 12.45, 36.6, 36.72, 87.14), ('screen', 3.95, 5.9, 27.5, 27.62, 87.16),
                                 ('galvanised', 4.0, 10.9, 60.0, 61.8, 86.12), ('galvanised', 3.95, 8.6, 61.95, 62.8, 85.82), ('galvanised', 11.0, 11.95, 60.0, 68.1, 86.15), ('galvanised', 9.95, 10.9, 62.9, 65.0, 86.02), ('galvanised', 7.0, 9.9, 64.0, 68.1, 86.68), ('galvanised', 5.85, 6.9, 64.0, 68.1, 86.10), ('galvanised', 3.95, 5.7, 64.9, 66.0, 85.40), ('screen', 3.95, 10.6, 68.25, 68.37, 87.36),
                                 ('screen', 30.15, 32.0, 30.05, 31.95, 87.38), ('screen', 30.2, 31.95, 34.7, 37.2, 87.38), ('galvanised', 30.3, 32.1, 32.0, 34.65, 84.95)): X.box('roof_heads', m, A, a0, a1, b0, b1, lambda a, b: ztop(a, b) - .04, h)
def hall():
    """the lifts' block goes on to the street: a hall of glass on the ground floor"""
    p = 'hall'; a0, a1, b0, b1 = -12.4, -3.1, 41.5, 53.3; z, ce = 72.0, Z[2] - SLAB; B = lambda m, *v: X.box(p, m, A, *v); B('floor_tile', a0 - .25, a1 + .25, b0, b1, z - .15, z + .015)
    for s, b in ((-1, b0), (1, b1)):
        for i in range(6): a = a0 + (a1 - .05 - a0) * i / 5; B('dark_steel', a - .05, a + .05, b - .05, b + .05, z - .02, ce + .01)
        B('glass', a0 + .05, a1, b - .012, b + .012, z + .05, ce - .02); B('dark_steel', a0, a1, b - .04, b + .04, z + 1.02, z + 1.08)
    L = [b0 + 1.95, b0 + 3.9, 46.3, 48.7, b1 - 2.3]
    for b in L: B('dark_steel', a0 - .05, a0 + .05, b - .05, b + .05, z - .02, ce + .01)
    B('dark_steel', a0 - .045, a0 + .045, b0, b1, z + 2.25, z + 2.33); B('glass', a0 - .012, a0 + .012, b0 + .03, b1 - .03, z + 2.31, ce - .02); [B('glass', a0 - .012, a0 + .012, u, v, z + .05, z + 2.27) for u, v in ((b0 + .03, 46.28), (48.72, b1 - .03))]; [lamp(X, p, A, a, b, ce, 1.5) for a in (-10.0, -6.0) for b in (44.0, 47.5, 51.0)]
    for b in (42.4, 44.0): B('sign_blue', -7.2, -6.3, b - .18, b + .18, z - .01, z + 1.75); B('black', -6.95, -6.55, b + .175, b + .195, z + 1.05, z + 1.40); B('galvanised', -6.9, -6.6, b + .175, b + .195, z + .75, z + .92)          # the machines one pays at
    X.box('roof_heads', 'wall_white', A, -2.98, .55, 44.0, 52.5, 87.6, 89.25); X.box('roof_heads', 'frame', A, -3.05, .62, 43.93, 52.57, 89.2, 89.32)
def lanes():
    """the way in and out: two lanes at the north-east corner, on the lowest floor"""
    X.box('entrance', 'step', Frame(*at_(0, 0), 0.0, 1.0), 74.6, 75.0, DOOR[0] - .05, DOOR[1] + .05, 68.0, 68.675); X.box('entrance', 'step', Frame(*at_(0, 0), 0.0, 1.0), 74.98, 76.5, DOOR[0] - .25, DOOR[1] + .25, 68.0, 68.5)
    p = 'entrance'; z = Z[0]; L = [(72.2, z), (73.1, z + .03), (74.9, STREET)]; V = Frame(*at_(0, 0), 0.0, 1.0); X.along(p, 'aisle', V, [(72.18, z - .002), *L[1:]], .3, 84.72, 92.65, dict(side='frame'))          # V: a north, b east
    X.box(p, 'kerb', V, 63.5, 72.0, 87.95, 88.55, z - .05, z + .13); [X.box(p, 'yellow', V, a - .08, a + .08, 88.17, 88.33, z, z + 1.0) for a in (63.8, 71.7)]
    for e, a, d, s in ((90.1, 69.8, -1, 1), (86.35, 66.0, 1, -1)):          # in on the east side, out on the west side: a post with a machine, and a barrier behind it
        q = 88.25; X.box(p, 'galvanised', V, a - .2, a + .2, q - .17, q + .17, z + .10, z + 1.35); f = q + s * .17; X.box(p, 'black', V, a - .13, a + .13, f - .012, f + .012, z + .95, z + 1.22); c = a + d * 1.6; X.box(p, 'yellow', V, c - .16, c + .16, q - .16, q + .16, z + .10, z + 1.05); y = z + .93
        for piece, u, v in (('arms_up', .45, 1.75), ('arms_down', 3.1, 0.0)):
            g, r = (*V.at(c + .20, q + s * .1), y), (*V.at(c + .20, q + s * u), y + v); X.bar(piece, 'white', g, r, .035, .09); [X.bar(piece, 'red', tuple(g[i] + (r[i] - g[i]) * t for i in range(3)), tuple(g[i] + (r[i] - g[i]) * (t + .14) for i in range(3)), .052, .107) for t in (.25, .55, .8)]
        X.box(p, 'yellow', V, 74.45, 74.53, e - 1.6, e + 1.6, STREET + 2.20, STREET + 2.32); [X.rod(p, 'dark_steel', (*V.at(74.49, e + w), STREET + 2.30), (*V.at(74.49, e + w), Z[1] + .6), .012, 4) for w in (-1.3, 1.3)]
        X.up(p, 'line', V, [(68.9, e - .06), (68.9, e + .06), (67.3, e + .06), (67.3, e - .06)], z); h = -1 if s > 0 else 1; X.up(p, 'line', V, [(68.1 + h * .8, e - .37), (68.1 + h * 1.6, e), (68.1 + h * .8, e + .37)], z)
    X.write(p, 'black', (*V.at(74.536, 90.1), STREET + 2.26), (-1, 0, 0), (0, 0, 1), .08, '2.0 M'); X.box(p, 'yellow', V, 74.3, 74.7, 84.9, 85.1, STREET - .1, STREET + 2.6) if False else None
    plate(X, p, V, 74.53, 90.1, 1, 0, STREET + 2.62, .9, .44, 'IN', .28); plate(X, p, V, 74.45, 86.35, -1, 0, STREET + 2.62, 1.1, .44, 'OUT', .28); [X.rod(p, 'red', (*V.at(74.50, 86.35), STREET + 2.62), (*V.at(74.56, 86.35), STREET + 2.62), .22, 16), X.face(p, 'white', [(*V.at(74.566, 86.35 + u * .16), STREET + 2.62 + v * .035) for u, v in ((1, -1), (-1, -1), (-1, 1), (1, 1))])]
decks(); columns(); ramps(); [t.build() for t in TOWERS]; slab(X, 'level_lg', NORTHWALL, Z[0] - .1, Z[1] - SLAB + .02, 'frame'); bays(); fittings(); hall(); lanes()

def routes():
    """the way of a car's back axle: in at the north-east, up the east ramps to the top deck, round it, down the west ramps and out.  And the ways on foot"""
    Q = lambda *L: [A.at(*q) for q in L]; t = lambda x, y, r=5.0: (E0 + x, N0 + y, r); ramp = lambda w: [(p[0], p[1]) for p in RAMP[w][0]]; A4 = AI[2]
    # where the lines due north through the ramps' ends cross aisle 4
    def meet(x): E = E0 + x; b = (E - A.E - A4 * A.c) / A.s; return A.at(A4, b)
    P_ = [at_(90.1, 82.0), (*meet(90.1), 4.9)]
    up, down = [], []
    for k in range(5): up += [(*meet(47.0), 4.9), *ramp('E'), (*meet(73.3), 4.9)]
    topdeck = [(*q, 5.0) for q in Q((A4, CW), (AI[1], CW), (AI[1], CE), (AI[0], CE), (AI[0], CW), (AI[1] - .02, CW), (AI[1] - .02, CE), (A4, CE))]
    for k in range(5): down += [(*meet(9.35), 4.9), *ramp('W'), (*meet(35.0), 4.9)]
    out = [(*q, 5.0) for q in Q((A4, CW), (AI[1], CW), (AI[1], CE))] + [(*A.at(43.5, CE), 14.0), t(86.35, 62.5, 14.0), at_(86.35, 81.0)]
    foot = NW.ways([at_(.95, 67.9), at_(.95, 76.2)]) + NE.ways([at_(92.05, 65.2), at_(92.05, 74.2)]) + S.ways(); return way_(P_ + up + topdeck + down + out), foot
def way_(P, d=.1):
    """as 'way', but points without a radius stay as they are"""
    P = [(*p[:2], p[2] if len(p) > 2 else 0.0) for p in P]; out = [np.array(P[0][:2])]
    for i in range(1, len(P) - 1):
        p = np.array(P[i][:2]); r = P[i][2]
        if r <= 0: out.append(p); continue
        q = out[-1] if P[i - 1][2] > 0 else np.array(P[i - 1][:2]); u = (q - p) / np.linalg.norm(q - p); n = np.array(P[i + 1][:2]); v = (n - p) / np.linalg.norm(n - p); w = math.acos(max(-1, min(1, u @ v)))
        if w > 3.13: out.append(p); continue
        t = r / math.tan(w / 2); a, b = p + u * t, p + v * t; c = p + (u + v) / np.linalg.norm(u + v) * r / math.sin(w / 2); a0 = math.atan2(*(a - c)[::-1]); a1 = math.atan2(*(b - c)[::-1]); s = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; m = max(2, int(abs(s) * r / d)); out += [c + r * np.array([math.cos(a0 + s * j / m), math.sin(a0 + s * j / m)]) for j in range(m + 1)]
    out.append(np.array(P[-1][:2])); Q = np.array(out); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; keep = np.r_[True, np.diff(s) > 1e-6]; Q, s = Q[keep], s[keep]; t = np.arange(0, s[-1], d); return np.c_[np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])]
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'avenue_r2.json.gz')); used = {m for q in X.P.values() for m in q}; old = os.path.join(HERE, 'materials.json'); more = [m for m in json.load(open(old)) if m['name'] not in used] if os.path.exists(old) else []; json.dump(materials(used) + more, open(old, 'w'), indent=1); q = random.Random(40); L = [dict(p, take=round(q.random(), 3)) for p in P]; n = [sum(p['deck'] == k + 1 for p in L) for k in range(6)]; blue = [sum(p['deck'] == k + 1 and p['blue'] for p in L) for k in range(6)]
    share = {'8': [.35, .30, .12, .05, .02, .01], '11': [.95, .95, .88, .66, .35, .12], '14': [.97, .97, .94, .82, .55, .25], '18': [.80, .85, .62, .30, .10, .03], '22': [.40, .48, .16, .03, .01, .0]}
    json.dump(dict(what='A place is taken at an hour if its number "take" is below the share of its deck at that hour.  deck 1 is the lower ground floor, 2 the ground floor, 6 the open top.  The shares are my own guess: shoppers fill it from the entrance up (nobody has published counts).  heading: compass, the car stands nose in; E, N the middle of the bay; z the floor there.', bays=n, blue=blue, share=share, taken={h: sum(p['take'] < s[p['deck'] - 1] for p in L) for h, s in share.items()}, places=L), open(os.path.join(HERE, 'cars.json'), 'w'), indent=0)
    car, foot = routes(); json.dump(dict(car={'in from Millennium Way, up the east ramps, round the top deck, down the west ramps and out': [[[round(float(v), 3) for v in p] for p in car], STREET]}, foot=foot), open(os.path.join(HERE, 'routes.json'), 'w'))
    r2 = lambda g: [[round(float(v), 2) for v in p] for p in list(g.simplify(.02).exterior.coords)[:-1]]; C = lambda f, a, b: [round(float(v), 2) for v in f.at(a, b)]; V = Frame(*at_(0, 0), 0.0, 1.0); out = []
    for w, nm in (('E', 'east ramp, up'), ('W', 'west ramp, down')):
        L, TAB = RAMP[w]; g = Polygon([side(p, -OUTER - .15) for p in L] + [side(p, IN) for p in L[::-1]]).buffer(0).intersection(T(-20, 73.5 if w == 'E' else 74.2, 120, 99)); g = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
        for k in range(5): out.append(dict(what='%s, between floor %s and floor %s' % (nm, NAME[k], NAME[k + 1]), outline=r2(g), z=[round(Z[k] + (.35 if k else -.7), 2), round(Z[k + 1] + 2.3, 2)]))
    op = [('way in and out, two lanes, to Millennium Way', C(V, 73.0, 84.7), C(V, 73.0, 92.65), [69.05, 71.15]), ('door in the closed part of the front: the way out of the north-west stairs', C(V, 74.9, DOOR[0]), C(V, 74.9, DOOR[1]), [68.87, 70.85]), ('door of the hall to The Avenue', C(A, -12.4, 46.3), C(A, -12.4, 48.7), [72.05, 74.2])]
    rim = list(floor(5).exterior.coords)[:-1]; a = min(range(len(rim)), key=lambda i: math.hypot(rim[i][0] - E0 - WESTW(26.5) - .18, rim[i][1] - N0 - 26.5)); b = min(range(len(rim)), key=lambda i: math.hypot(rim[i][0] - E0 - 89.36, rim[i][1] - N0 - 41.0)); way1 = [rim[(a + i) % len(rim)] for i in range((b - a) % len(rim) + 1)]; way2 = [rim[(a - i) % len(rim)] for i in range((a - b) % len(rim) + 1)]; edge_ = [(E, N) for E, N in min(way1, way2, key=lambda w: sum(q[1] for q in w) / len(w))]
    json.dump(dict(what='How the car park meets the street, the ground and its neighbours.  The outside that stands in the game goes: out/avenue_outside_r2.json.gz takes its place, laid together with out/avenue_r2.json.gz (the same origin), and nothing has to be cut open.  E, N; z in metres', credit=CREDIT, openings=[dict(zip(('what', 'from', 'to', 'z'), v)) for v in op],
        ramps=dict(what='The room both ramps need, floor by floor.  Nothing else may stand there; test_outside.py looks', ramps=out), floors=dict(what='Top of each floor, 3.06 m apart; the top deck is 84.0 to 84.7 m', z=dict(zip(NAME, Z))),
        ground=[dict(what='inside this outline the ground has to lie at 68.1 m or lower: the lowest floor is at 68.85 m, and your ground rises to The Avenue there', outline=r2(OUTLINE), z=68.1), dict(what='the pavement along the front, as the survey has it: E, z.  Hedges, towers and the closed parts reach 0.24 m or more into it', line=[[487000.0, 68.48], [487007.0, 68.50], [487036.0, 68.68], [487047.0, 68.76], [487076.0, 69.00], [487094.0, 69.03]])],
        top_deck_ends_in_the_air=dict(what='The south edge of the top deck, from the west to the east, over the shops: yours to close.  E, N, z of its surface; it is 0.18 m thick and has a wall of 1.1 m on its edge.  The real deck goes on for 13 to 17 m from here, over the shops, to a line from (486987, 169503) to (487080, 169486)', line=[[round(E, 2), round(N, 2), round(zt(E, N), 2)] for E, N in edge_]),
        neighbours=[dict(what='west side: a plain wall, 0.44 m thick, up to 86.57 m.  It stands up to 1.4 m inside the outline of the map, where the survey has it.  If the department store in the game ends at that outline, a slit is open to the sky between the two', line=[[round(E0 + WESTW(n), 2), N0 + n] for n in (26.5, 66.5)]), dict(what='east side: the edge of the floors, a straight line; from the top deck a planted wall goes up to 87.0 m.  The roof next door lies at 74.6 m', line=[[round(E0 + 91.42 + .1766 * (n - 50.0), 2), N0 + n] for n in (41.0, 64.0)])]), open(os.path.join(HERE, 'openings.json'), 'w'), indent=1)
    by = {p: sum(len(m['f']) for m in q.values()) for p, q in X.P.items()}; print('%d triangles: %s' % (X.n, ', '.join('%s %d' % z for z in by.items()))); print('%d bays: %s; blue %s' % (sum(n), n, blue)); print('%d metres of driving' % (len(car) // 10))
