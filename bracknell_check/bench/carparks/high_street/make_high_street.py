"""The inside of the High Street car park, as it was while it was open, and what the closed one has more (job 38).     Claude, 31 December 2026, for Project Bracknell.
    python make_high_street.py          needs numpy, shapely, mapbox-earcut          writes out/high_street.json.gz, materials.json, cars.json, routes.json (what the tests drive and walk)

Known: the outline, the height of every deck, the ground, the way in from The Ring (../in/places.json), about 980 places, and that the bays in the middle were shut at the end to spare the structure.  So there were bays in the middle: two aisles, four rows.
Everything else here is worked out, not measured: see RESULTS.md.

Two frames, because the building has a bend: F1 runs from the south end north (a = 0 at the south front, 116.9 at the bend), F2 from the bend to the north end (a = 0 to 80.2).  b goes from the west front (0) to the east front (32.7).
The owner knew it open (1 January 2027): cars left at the north end, by a tiny road back onto The Ring.  That road is on our map (way 33814228), from the north-west corner along the north front.  So on the lowest deck everybody drives north.
On the other decks one drives with the clock: up the west aisle, down the east one.  Both ramps lie side by side in the middle, high at their south end: up on the east half, down on the west half, so that every turn is one to the right."""
import json, math, os, random, sys
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); from kit import Frame, Shape, materials
J = json.load(open(os.path.join(HERE, '..', 'in', 'places.json'), encoding='utf-8'))['high_street']; X = Shape((486888.0, 169240.0))
F1 = Frame(486882.06, 169127.0, -.1700, .98545); F2 = Frame(486862.15, 169242.19, .0437, .99904)
MAIN = [71.07, 73.93, 76.79, 79.65, 82.51]; SOUTH = [z - .5 for z in MAIN]; STEP = 2.86          # the decks' floors, as in places.json
SLAB, BEAM, GIRDER = .16, .60, .66          # how far below the floor above: underside of the slab, of the beams, of the girders
WALL = .27          # inner face of the low walls at the fronts, from the outline
W0, W1, C0, CM, C1, E0, E1 = .30, 5.10, 11.55, 16.35, 21.15, 27.60, 32.40          # rows and aisles in F1: bays W0-W1, aisle W1-C0, bays C0-CM and CM-C1, aisle C1-E0, bays E0-E1
V0, V1, D0, DM, D1, G0, G1 = .62, 5.42, 11.70, 16.50, 21.30, 27.36, 32.16          # the same in F2, which is a little narrower
BAY = 2.4; RAMP0, RAMP1 = 49.40, 69.56          # the ramps' high and low end
IN, IN2, STREET_IN, STREET_IN2 = 14.0, 19.6, 72.04, 71.87          # the middle of the two ways in (a in F1) and the ground at the front there
X0, X1, XA, XB, STREET_X = 1.25, 5.15, 65.6, 80.2, 69.40          # the way out at the north end: between b X0 and X1 of F2, from deck 1 (a = XA) down to the small road at the front (a = XB)
BRIDGES = [(F1, 54.75, 32.7, 'south'), (F2, 53.6, 32.45, 'north')]          # where the two footbridges from Princess Square meet the east front (our map data, ways 33814265 and 33814270), on the second floor: deck 3; the south one moved by a metre, clear of a column
SLOPE_W, SLOPE_E = (36.1, 40.6), (28.25, 32.75)          # where the aisles climb the half metre from the south part to the main part
def poly(f, P): return Polygon([f.at(a, b) for a, b in P])
def area(f, a0, a1, b0, b1): return poly(f, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
def soft(a0, z0, a1, z1, n=3.0):
    """a ramp from (a0, z0) to (a1, z1) with a softer piece of n metres at both ends, half as steep as the middle"""
    d = 1 if a1 > a0 else -1; L = abs(a1 - a0); s = (z1 - z0) / (L - n); return [(a0, z0), (a0 + d * n, z0 + s / 2 * n), (a1 - d * n, z1 - s / 2 * n), (a1, z1)]
def on(L, a):
    L = sorted(L)
    if a <= L[0][0]: return L[0][1]
    for (p, z), (q, y) in zip(L, L[1:]):
        if a <= q: return z + (y - z) * (a - p) / (q - p)
    return L[-1][1]

# ---------------------------------------------------------------- the areas of the decks
OUTLINE = unary_union([Polygon(J['outlines']['main']).buffer(.02), Polygon(J['outlines']['south']).buffer(.02)]).buffer(-.02, join_style=2); inset = lambda d: OUTLINE.buffer(-d, join_style=2)
SREG = unary_union([area(F1, -3, 40.6, -3, C0), area(F1, -3, 32.75, C0 - .01, 36)]); BEND = unary_union([area(F1, -3, 113.0, -3, 36), poly(F1, [(112.9, -3), (112.9, 36), (113.07, 36), (117.22, -3)])])          # south part; everything south of the bend
FLOOR = inset(.17); S_FLOOR = FLOOR.intersection(SREG); M_FLOOR = FLOOR.difference(SREG)
WEST = area(F1, SLOPE_W[0], SLOPE_W[1] + .1, W1, C0 + .1); EAST = area(F1, SLOPE_E[0], SLOPE_E[1] + .1, C1, E0); WELL = area(F1, RAMP0, RAMP1, C0, C1); VOID = area(F1, 11.7, 32.75, 20.9, 36)
def rings(g): g = g.simplify(.004); return [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon' and q.area > .05]
def slab(piece, g, z0, z1, mat='deck', **m):
    for q in rings(g): X.prism(piece, mat, list(q.exterior.coords)[:-1], z0, z1, [list(h.coords)[:-1] for h in q.interiors], m)
PIECE = lambda k: 'level_%d' % (k + 1)          # k = 0 to 4; a level is a floor, its walls and what stands on it, and the ceiling over it

# ---------------------------------------------------------------- the three stair towers: 9.6 m along the front, 4.8 m deep
class Core:
    """u along the front, w from the front inwards.  Stairs u .2-2.9, lobby 3.05-6.1, two lifts behind u 6.1; the door to the aisle at u 4.0-5.1"""
    def __init__(s, name, f, a, side, zs, street, sign): s.name = name; s.f = {'W': lambda: Frame(*f.at(a, 0.0), f.c, f.s), 'E': lambda: Frame(*f.at(a + 9.6, sign), -f.c, -f.s), 'S': lambda: Frame(*f.at(0.0, a + 9.6), -f.s, f.c)}[side](); s.zs = zs; s.street = street; s.all = area(s.f, 0, 9.6, 0, 4.8); s.hole = area(s.f, .17, 2.93, .36, 3.3); s.short = name == 'east'; s.low = area(s.f, 3.36, 4.64, -.5, 3.32) if s.short else s.hole
CORES = [Core('south_west', F1, .30, 'S', SOUTH, 70.75, 0), Core('west', F1, 92.0, 'W', MAIN, 68.32, 0), Core('east', F2, 35.6, 'E', MAIN, 69.30, 32.64)]
def core(c):
    f = c.f; low = min(c.street, c.zs[0]) - .12; top = c.zs[-1] + 2.75; P = 'cores'; B = lambda mat, u0, u1, w0, w1, z0, z1, p=P, **m: X.box(p, mat, f, u0, u1, w0, w1, z0, z1, m or None); down = c.street < c.zs[0] - .5; roof = 'roof_heads'; cut = c.zs[-1] + 1.0
    def tall(mat, u0, u1, w0, w1, z0=low): B(mat, u0, u1, w0, w1, z0, cut); B(mat, u0 + .004, u1 - .004, w0 + .004, w1 - .004, cut - .05, top, roof)          # up to the parapet, and what stands above the top deck as a piece of its own
    ex = (3.4, 4.6) if down or c.name == 'south_west' else None; E = [(.2, ex[0]), (ex[1], 9.4)] if ex else [(.2, 9.4)]
    for u0, u1 in E: tall('tiles', u0, u1, .20, .38)
    if ex: tall('tiles', ex[0] - .02, ex[1] + .02, .21, .37, c.street + 2.1)          # over the door to the street
    tall('tiles', 0, .2, .20, 4.8); tall('tiles', 9.4, 9.6, .20, 4.8); tall('tiles', .18, 4.0, 4.62, 4.8); tall('tiles', 5.1, 9.42, 4.62, 4.8); tall('tiles', 2.9, 3.05, .36, 3.3); tall('tiles', 6.1, 6.3, .36, 4.64); B('frame', -.05, 9.65, .15, 4.9, top - .02, top + .16, roof)
    for z in c.zs: B('tiles', 3.98, 5.12, 4.63, 4.79, z + 2.08, min(z + STEP - .02, top), roof if z == c.zs[-1] else P)          # over the doors to the decks
    if down: B('tiles', 3.98, 5.12, 4.63, 4.79, low, c.zs[0] - .10); B('step', .1, 6.2, .12, 4.7, low + .01, c.street)
    if c.name == 'south_west': B('step', 3.30, 4.70, .12, .75, c.zs[0] - .1, c.street)          # one step up to the street
    def flight(z0, z1, n, first=True):
        """n rises from the landing by the lobby (w 3.3) over the half landing (w .38-1.3) and back"""
        r = (z1 - z0) / n; m = n - 9 if n > 9 else n; p = P
        for i in range(m - 1): w = 3.3 - .25 * i; t = z0 + r * (i + 1); B('step', .19, 1.50, w - .27, w, t - .22, t); X.up(p, 'nosing', f, [(.21, w - .05), (1.49, w - .05), (1.49, w - .005), (.21, w - .005)], t)
        h = z0 + r * m
        if n > 9:
            B('step', .19, 2.91, .36, 3.3 - .25 * (m - 1) + .02, h - .18, h)
            for i in range(8): w = 1.3 + .25 * i; t = h + r * (i + 1); B('step', 1.62, 2.91, w, w + .27, t - .22, t); X.up(p, 'nosing', f, [(1.63, w + .005), (2.89, w + .005), (2.89, w + .05), (1.63, w + .05)], t)
        rail = lambda u, w0, z_0, w1, z_1, posts: ([X.bar(p, 'green', (*f.at(u, w0), z_0 + q), (*f.at(u, w1), z_1 + q), .05, .05) for q in (.92, .50)], [X.box(p, 'green', f, u - .02, u + .02, w - .02, w + .02, z_0 + (z_1 - z_0) * (w - w0) / (w1 - w0) - .08, z_0 + (z_1 - z_0) * (w - w0) / (w1 - w0) + .91) for w in posts])
        rail(1.53, 3.24, z0 + r, 3.3 - .25 * (m - 1), h, (3.2, 3.3 - .25 * (m - 1) + .06))
        if n > 9: rail(1.59, 1.34, h + r, 3.24, z1, (1.4, 3.2))
        return h
    for k in range(4): flight(c.zs[k], c.zs[k + 1], 18)
    if down and not c.short: flight(c.street, c.zs[0], round((c.zs[0] - c.street) / .165))
    if c.short:          # a straight flight down through the floor of the lobby, to the door in the front
        n = round((c.zs[0] - c.street) / .165); r = (c.zs[0] - c.street) / n
        for i in range(n - 1): w = 3.3 - .25 * i; t = c.zs[0] - r * (i + 1); B('step', 3.38, 4.62, w - .25, w + .02, c.street - .05, t); X.up(P, 'nosing', f, [(3.40, w - .245), (4.60, w - .245), (4.60, w - .20), (3.40, w - .20)], t)
        B('tiles', 3.26, 3.38, .37, 3.34, low, c.zs[0] + .95); B('tiles', 4.62, 4.74, .37, 3.34, low, c.zs[0] + .95)
    z5 = c.zs[-1]; X.bar(roof, 'green', (*f.at(.2, 3.26), z5 + .95), (*f.at(1.55, 3.26), z5 + .95), .05, .05); X.bar(roof, 'green', (*f.at(.2, 3.26), z5 + .5), (*f.at(1.55, 3.26), z5 + .5), .05, .05)
    for k, z in enumerate(c.zs):
        p = roof if k == 4 else P
        for w in (.75, 2.75):          # the two lifts' fronts
            B('lift_steel', 6.04, 6.12, w - .12, w + 1.42, z + .003, z + 2.25, p); B('lift_steel', 6.02, 6.06, w, w + .645, z + .01, z + 2.1, p); B('lift_steel', 6.02, 6.06, w + .655, w + 1.3, z + .01, z + 2.1, p); B('black', 6.03, 6.10, w + .35, w + .95, z + 2.30, z + 2.45, p); X.write(p, 'line_yellow', (*f.at(6.03 - .006, w + .65), z + 2.375), _dir(f, 0, 1), (0, 0, 1), .09, '%d' % (k + 1))
        B('dark_steel', 6.05, 6.12, 2.32, 2.48, z + 1.0, z + 1.35, p)
        B('green', 5.06, 5.11, 3.74, 4.64, z + .02, z + 2.03, p); B('green', 3.95, 4.02, 4.56, 4.85, z + .003, z + 2.09, p); B('green', 5.08, 5.15, 4.56, 4.85, z + .003, z + 2.09, p); B('green', 3.96, 5.14, 4.57, 4.84, z + 2.03, z + 2.10, p); B('galvanised', 5.02, 5.07, 3.82, 3.86, z + .9, z + 1.2, p)          # the door stands open
        B('sign_blue', 3.04, 3.075, 1.5, 2.1, z + 1.45, z + 2.05, p); X.write(p, 'white', (*f.at(3.075 + .006, 1.8), z + 1.75), _dir(f, 0, -1), (0, 0, 1), .42, '%d' % (k + 1)); u = z + (STEP if k < 4 else 2.75) - SLAB; lamp(p, f, 4.5, 2.6, u, 1.2, True); lamp(p, f, 1.5, .9, z + STEP + 1.43 - .18 if k < 3 else z + (STEP if k < 4 else 0) + 2.73, 1.2, True) if k != 4 else None
        B('sign_green', 5.4, 7.3, 4.79, 4.83, z + 1.62, z + 2.02, p); X.write(p, 'white', (*f.at(6.35, 4.836), z + 1.82), _dir(f, 1, 0), (0, 0, 1), .17, 'WAY OUT LIFTS')
    if ex: z = c.street if down else c.zs[0]; B('green', ex[1] - .06, ex[1] - .01, .39, 1.45, z + .02, z + 2.03); B('green', ex[0] - .05, ex[0] + .02, .16, .42, z + .003, z + 2.12); B('green', ex[1] - .02, ex[1] + .05, .16, .42, z + .003, z + 2.12); B('green', ex[0] - .04, ex[1] + .04, .17, .41, z + 2.05, z + 2.13); down and lamp(P, f, 4.5, 2.4, c.zs[0] - SLAB, 1.2, True)
    if ex: B('board', ex[0] - .1, ex[1] + .1, -.10, -.08, c.street, c.street + 2.15, 'closed')
def _dir(f, a, b): return a * f.c + b * f.s, a * f.s - b * f.c, 0.0
def lamp(piece, f, a, b, under, long=1.5, across=False):
    """a strip lamp under a ceiling"""
    h, w = long / 2, .07; q = (a - w, a + w, b - h, b + h) if across else (a - h, a + h, b - w, b + w); X.box(piece, 'lamp_body', f, *q, under - .075, under + .01); P = [(q[0] + .015, q[3] - .015), (q[1] - .015, q[3] - .015), (q[1] - .015, q[2] + .015), (q[0] + .015, q[2] + .015)]; X.face(piece, 'lamp', [(*f.at(*c), under - .081) for c in P[::-1]])

# ---------------------------------------------------------------- decks, beams, columns
GRID1 = [5.6 + 7.2 * i for i in range(16)]; MID1 = [80.4 if abs(a - 77.6) < .1 else 39.0 if abs(a - 41.6) < .1 else a for a in GRID1]; GRID2 = [6.8 + 7.2 * i for i in range(10)]          # the columns
HOLES = unary_union([c.hole for c in CORES]); INCORE = unary_union([c.all for c in CORES])
W_SLOPE = [[(SLOPE_W[0], s), (37.6, s + .125), (39.1, s + .375), (SLOPE_W[1], m)] for s, m in zip(SOUTH, MAIN)]; E_SLOPE = [[(SLOPE_E[0], s), (29.75, s + .125), (31.25, s + .375), (SLOPE_E[1], m)] for s, m in zip(SOUTH, MAIN)]
IN2_SLOPE = soft(32.75, MAIN[0], 24.85, STREET_IN2); IN_SLOPE = soft(32.55, STREET_IN, 20.75, SOUTH[0])          # the second one along b
def decks():
    for k in range(5):
        p = PIECE(k); top = 'top_deck' if k == 4 else 'deck'; m = dict(top=top, bottom='ceiling', side='frame'); zm, zs = MAIN[k], SOUTH[k]; dn = HOLES if k else unary_union([c.low for c in CORES if c.street < c.zs[0] - .5])
        M = M_FLOOR.difference(dn); S = S_FLOOR.difference(dn).difference(WEST)
        if k: M = M.difference(WELL)
        else: M = M.difference(area(F2, XA, 90, X0 - .2, X1 + .2))
        if k > 1: S = S.difference(EAST)
        if k == 1: S = S.difference(VOID)
        q = p if k == 0 else PIECE(k - 1)          # the slab is the ceiling of the level below: one is never seen without the other there
        slab(p, M, zm - SLAB, zm, top, **m); slab(p, S, zs - SLAB, zs, top, **m); X.along(p, top, F1, W_SLOPE[k], SLAB, W1, C0, dict(bottom='ceiling', side='frame'))
        if k > 1: X.along(p, top, F1, E_SLOPE[k], SLAB, C1, E0, dict(bottom='ceiling', side='frame'))
        # low walls at the fronts, and the edge beams below them
        gaps = [area(F1, IN - 2.2, IN + 2.2, 30, 36), area(F1, IN2 - 2.2, IN2 + 2.2, 30, 36)] + ([area(F2, 75, 90, X0 - .01, X1 + .01)] if k == 0 else []) if k < 2 else [area(f, a - .98, a + .98, 30, 36) for f, a, _, _ in BRIDGES] if k == 2 else []; wall = inset(.15).difference(inset(WALL)).difference(unary_union([area(c.f, .19, 9.41, -1, 1) for c in CORES] + gaps)); beam = inset(.16).difference(inset(.42))
        for g, reg, z in ((wall, M_FLOOR.buffer(.03), zm), (wall, S_FLOOR.buffer(.03), zs)): slab(p, g.intersection(reg), z - .10, z + 1.04, 'frame')
        if k:
            if k == 1: beam = beam.difference(unary_union(gaps))
            for reg, z in ((M_FLOOR.buffer(.02), zm), (S_FLOOR.buffer(.02), zs)): slab(q, beam.intersection(reg), z - .56, z - .14, 'frame')
            beams(k, q);
        # the half metre between the two parts: a beam under the edge, a rail on it
        for f, a0, a1, b0, b1 in ((F1, 40.58, 40.83, .45, W1), (F1, 32.75, 40.75, C0 - .02, C0 + .23), (F1, 32.73, 32.98, C0, C1), (F1, 32.73, 32.98, E0, 32.3)): X.box(p, 'frame', f, a0, a1, b0, b1, zm - .74, zm - .015)
        for a, b in (((40.70, .45), (40.70, W1)), ((32.85, C0 + .12), (39.80, C0 + .12)), ((32.85, C0 + .12), (32.85, C1)), ((32.85, E0), (32.85, 32.35))): rail(p, F1, a, b, zm)
        for a0, a1, b in ((SLOPE_W[0], SLOPE_W[1], W1 - .06), (SLOPE_E[0], SLOPE_E[1], C1 - .06), (SLOPE_E[0], SLOPE_E[1], E0 + .06), (SLOPE_W[0], 40.5, C0 + .05)):          # kerbs beside the slopes
            if b > C0 + 1 and k < 2: continue
            X.box(p, 'kerb', F1, a0 - .1, a1, b - .08, b + .08, zs - .03, lambda a, _, z=zs, L=(W_SLOPE if b < C1 - 1 else E_SLOPE)[k]: on(L, a) + .14)
def rail(p, f, a, b, z, h=1.05):
    """a guard rail of two bars on posts"""
    d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(d / 2.4)); [X.bar(p, 'galvanised', (*f.at(*a), z + q), (*f.at(*b), z + q), .05, .05) for q in (h, h * .55)]
    for i in range(n + 1): t = min(max(i / n, .03 / d), 1 - .03 / d); u = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; X.box(p, 'galvanised', f, u[0] - .03, u[0] + .03, u[1] - .03, u[1] + .03, z - .02, z + h + .02)
def beams(k, q):
    """under deck k: a beam every 2.4 m across, girders along the middle"""
    zm, zs = MAIN[k], SOUTH[k]; M = M_FLOOR.difference(WELL).difference(INCORE); S = S_FLOOR.difference(WEST).difference(INCORE); S = S.difference(VOID.buffer(.09)) if k == 1 else S.difference(EAST)
    for f, n, reg, high in ((F1, 49, M.intersection(BEND), lambda a: zm), (F2, 34, M.difference(BEND), lambda a: zm), (F1, 17, S, lambda a: zs), (F1, 17, WEST.intersection(SREG), lambda a: on(W_SLOPE[k], a)), (F1, 17, EAST.intersection(SREG) if k > 1 else Polygon(), lambda a: on(E_SLOPE[k], a))):
        for i in range(n):
            a = (GRID1[0] if f is F1 else GRID2[0]) - (2 if f is F1 else 2) * BAY + BAY * i; c = LineString([f.at(a, -2), f.at(a, 36)]).intersection(reg)
            for g in getattr(c, 'geoms', [c]):
                if g.is_empty or g.length < .6: continue
                b0, b1 = sorted(f.ab(*p)[1] for p in (g.coords[0], g.coords[-1])); z = high(a); far = lambda b: .2 < b < 1.2 or 31.3 < b < 32.7; X.box(q, 'frame', f, a - .11, a + .11, b0 + (.03 if far(b0) else -.04), b1 - (.03 if far(b1) else -.04), z - BEAM, z - SLAB + .02)
    for f, a0, a1, z in ((F1, .30, 32.80, zs), (F1, 32.80, RAMP0 + .1, zm), (F1, RAMP1 - .1, 115.30, zm), (F2, -.10, 79.85, zm)): b = CM if f is F1 else DM; X.box(q, 'frame', f, a0, a1, b - .22, b + .22, z - GIRDER, z - SLAB + .02)
def columns():
    top = lambda s: (SOUTH if s else MAIN)[-1] - .05; foot = SOUTH[0] - .30
    for f, G, w, m, e in ((F1, GRID1, .30, CM, 32.40), (F2, GRID2, .30, DM, 32.33)):
        for i, a in enumerate(G):
            for b0, b1, long in ((w - .06, w + .32, .40), (m - .20, m + .20, .55), (e - .32, e + .06, .40)):
                if b0 > 10: a = MID1[i] if f is F1 and b0 < 20 else G[i]          # one stands further on, out of the way of who turns into the ramp
                south = f is F1 and a < 34; P = area(f, a - long / 2, a + long / 2, b0, b1)
                if f is F1 and RAMP0 < a < RAMP1 and b0 > 10 and b0 < 20: continue          # the ramps' own columns stand beside them
                if P.intersects(INCORE.buffer(-.05)): continue
                k0 = 1 if south and b0 > 30 and abs(a - IN) < 2.6 or south and b0 > 30 and abs(a - IN2) < 2.6 else 0
                if k0: continue
                if f is F1 and a > 113 and b0 > 30: continue          # (the east front bends there already)
                X.box('columns', 'frame', f, a - long / 2, a + long / 2, b0, b1, foot, top(south))
    for a in (RAMP0 + .3, 56.0, 63.2, RAMP1 - .3):
        for b in (C0 + .02, C1 - .02): X.box('columns', 'frame', F1, a - .25, a + .25, b - .20, b + .20, foot, MAIN[-1] - .05)
    # those that carry the edge over the way in stand between its lanes
    for a in (11.55, 16.8, 22.05): X.box('columns', 'frame', F1, a - .20, a + .20, 32.08, 32.46, foot, SOUTH[2] - .25)
def ramps():
    for k in range(4):
        p = PIECE(k); L = soft(RAMP1, MAIN[k], RAMP0, MAIN[k + 1]); S = [(a, z) for a, z in L]; low = MAIN[0] - .1 if k == 0 else None
        L2 = [(L[0][0] + .02, L[0][1] - .001), *L[1:-1], (L[-1][0] - .02, L[-1][1] - .001)]; X.along(p, 'deck', F1, L2, .20, C0 + .05, C1 - .05, dict(bottom='ceiling', side='frame'), skirt=low)
        for b0, b1, up in ((C0 + .02, C0 + .23, 1.0), (CM - .15, CM + .15, .95), (C1 - .23, C1 - .02, 1.0)): X.along(p, 'frame', F1, [(a, z + up) for a, z in S], up + .26 if k else up + .12, b0, b1)
        for b in (C0 + .26, CM - .18, CM + .18, C1 - .26):          # kerbs on the ramp
            X.along(p, 'line_yellow' if False else 'kerb', F1, [(a, z + .13) for a, z in S], .16, b - .09, b + .09)
    for k in range(1, 5):          # the edge of each deck along the ramps
        for b0, b1 in ((C0, C0 + .25), (C1 - .25, C1)): X.box(PIECE(k), 'frame', F1, RAMP0 - .02, RAMP1 + .02, b0, b1, MAIN[k] - .72, MAIN[k] + 1.04)
    for b0, b1 in ((C0, C0 + .25), (C1 - .25, C1)): X.box(PIECE(0), 'frame', F1, RAMP0 - .02, RAMP1 + .02, b0, b1, MAIN[0] - .1, MAIN[0] + 1.04)

# ---------------------------------------------------------------- bays, lines, arrows
PLACES = []; NOTE = {}
def row(k, f, side, b0, b1, a0, n, z, skip=(), blue=()):
    """n bays from a0 on; the noses at b0, the aisle at b1 (rows along a), z the floor.  side 'S' or 'N': a row along b, a0 is b there"""
    p = PIECE(k); P = (lambda a, b: (a, b)) if side not in 'SN' else (lambda a, b: (b, a)); free = [i for i in range(n) if i not in skip and not any(s <= a0 + (i + .5) * BAY <= e for s, e in [q for q in skip if isinstance(q, tuple)])]; nose = 1 if b1 > b0 else -1
    for i in range(n + 1):
        if i in free or i - 1 in free: X.line(p, 'line', f, P(a0 + i * BAY, b0 + nose * .35), P(a0 + i * BAY, b1), .10, z)
    for i in free:
        a = a0 + (i + .5) * BAY; m = (b0 + b1) / 2; E, N = f.at(*P(a, m)); d = P(0, -nose); PLACES.append(dict(E=round(E, 2), N=round(N, 2), z=round(z, 2), heading=round(f.heading(*d), 1), deck=k + 1, blue=i in blue))
        if i in blue: X.write(p, 'line_blue', (*f.at(*P(a, b1 - nose * 1.3)), z + .006), _dir(f, *P(1, 0)), _dir(f, *P(0, 1)), .9, 'P') if False else X.up(p, 'line_blue', f, [P(a - .5, b1 - nose * 1.0), P(a + .5, b1 - nose * 1.0), P(a + .5, b1 - nose * 2.0), P(a - .5, b1 - nose * 2.0)], z)
def hatch(k, f, a0, a1, b0, b1, z):
    """a place where nobody parks: slanting lines"""
    p = PIECE(k); R = rect(a0, b0, a1, b1); w = b1 - b0
    for i in range(int((a1 - a0 + w) / .9) + 1):
        g = LineString([(a0 - w + i * .9 + .3, b0), (a0 + i * .9 + .3, b1)]).intersection(R)
        if g.length > .4: X.line(p, 'line_yellow', f, *g.coords, .10, z)
def bays():
    for k in range(5):
        p_ = PIECE(k); zm, zs = MAIN[k], SOUTH[k]; core_w = (89.5, 104.1); core_e = (33.1, 47.7); blue = range(0, 2) if k < 2 else ()
        # main part up to the bend
        row(k, F1, 'W', W0, W1, 41.6, 30, zm, [core_w, 20, 25] if k < 2 else [core_w, 20]); row(k, F1, 'E', E1, E0, 34.4, 32, zm, [30, 31] + ([8] if k == 2 else []))
        row(k, F1, 'C', CM - .02, C0, 84.8, 9, zm); row(k, F1, 'C', CM + .02, C1, 84.8, 9, zm)
        # beyond the bend
        row(k, F2, 'W', V0, V1, 4.4, 28, zm, [27] + ([(47.5, 70.5)] if k == 0 else [])); row(k, F2, 'E', G1, G0, 6.8, 27, zm, [core_e, 11, 16, 26] + ([19] if k == 2 else [])); row(k, F2, 'C', DM - .02, D0, 9.2, 22, zm); row(k, F2, 'C', DM + .02, D1, 9.2, 22, zm); row(k, F2, 'N', 79.85, 75.05, 6.6, 8, zm)
        if k == 4: continue_top = True
        # south part
        if k >= 2: row(k, F1, 'S', .30, 5.10, 12.75, 6, zs); row(k, F1, 'E', E1, E0, 5.6, 9, zs); row(k, F1, 'W', W0, W1, 5.6, 12, zs); row(k, F1, 'C', CM - .02, C0, 12.8, 8, zs); row(k, F1, 'C', CM + .02, C1, 12.8, 6, zs)
        if k == 1: row(k, F1, 'S', .30, 5.10, 12.75, 6, zs); row(k, F1, 'W', W0, W1, 5.6, 12, zs); row(k, F1, 'C', CM - .02, C0, 12.8, 8, zs)
        if k == 0: row(k, F1, 'W', W0, W1, 20.0, 6, zs); row(k, F1, 'C', CM - .02, C0, 20.0, 5, zs)
        if k == 0: hatch(k, F1, 34.6, 36.0, W0 + .1, W1 - .1, zs)
        hatch(k, F1, 41.6 + 20 * BAY + .15, 41.6 + 21 * BAY - .15, W0 + .3, W1, zm); hatch(k, F2, 6.8 + 11 * BAY + .15, 6.8 + 12 * BAY - .15, G0, G1 - .3, zm); hatch(k, F1, 111.4, 113.2, W0 + .4, W1, zm) if False else None
        # arrows: up the west aisle, down the east one, to the right at the ends
        ar = lambda f, a, b, da, db, z: X.arrow(PIECE(k), 'line', f, a, b, da, db, z); w, e = (W1 + C0) / 2, (C1 + E0) / 2; w2, e2 = (V1 + D0) / 2, (D1 + G0) / 2
        for a in (46.0, 60.0, 84.0, 104.0): ar(F1, a, w, 1, 0, zm)
        for a in (108.0, 88.0, 62.0, 52.0): ar(F1, a, e, 1 if k == 0 else -1, 0, zm)          # on the lowest deck everybody goes north
        for a in (12.0, 30.0, 50.0): ar(F2, a, w2, 1, 0, zm); ar(F2, a + 8, e2, -1, 0, zm)
        ar(F2, 71.6, 12.5, 0, 1, zm); ar(F2, 71.6, 20.5, 0, 1, zm); ar(F1, 110.6, 13.5, 0, -1 if k == 0 else 1, zm)
        if k >= 2: [ar(F1, a, e, -1, 0, zs) for a in (24.0, 14.0)]; ar(F1, 8.3, 20.0, 0, -1, zs); [ar(F1, a, w, 1, 0, zs) for a in (14.0, 28.0)]
        if k == 1: [ar(F1, a, w - 1.5, 1, 0, zs) for a in (14.0, 28.0)]; [ar(F1, a, w + 1.5, -1, 0, zs) for a in (18.0, 32.0)]
        if k == 0: ar(F1, 26.0, w, 1, 0, zs); ar(F1, IN, 17.0, 0, -1, zs); ar(F1, 40.0, e, 1, 0, zm); ar(F2, 50.6, 6.3, 1, -.48, zm); ar(F2, 59.6, (X0 + X1) / 2, 1, 0, zm); X.line(p_, 'line', F2, (58.6, V1), (62.6, V1), .10, zm)
        # give way where the way from the ramp crosses, and at the ramps' ends
        for a, b0, b1 in ((RAMP0 - .35, C0 + .4, CM - .3), (RAMP1 + .35, CM + .3, C1 - .4)):
            for i in range(6): b = b0 + (b1 - b0) * (i + .5) / 6; X.up(PIECE(k), 'line', F1, [(a - .1, b - .2), (a + .1, b - .2), (a + .1, b + .2), (a - .1, b + .2)], zm)

# ---------------------------------------------------------------- lamps, signs, rails at the noses, the store, the pipes
def fittings():
    for k in range(5):
        p = PIECE(k); zm, zs = MAIN[k], SOUTH[k]
        if k < 4:
            um, us = MAIN[k + 1] - BEAM, SOUTH[k + 1] - BEAM
            for i in range(17):
                a = 4.4 + 7.2 * i; a += 1.2 * (31.9 < a < 33.6)          # not across the half metre
                for b in (4.55, 12.10, 20.60, 28.15):
                    s = a < 33 or a < 41 and b < 11; z = us if s else um
                    if RAMP0 - 2 < a < RAMP1 + 2 and 11 < b < 22 or a > 113.5 or 90 < a < 103 and b < 5 or s and a > 27.0 and b > 20 or s and k == 0 and b > 20.0 or 34 < a < 41 and b < 13 or s and b < 11 and a < 5.2 or 31 < a < 41 and 11 < b < 21: continue
                    lamp(p, F1, a, b, z + .02)
            for i in range(11):
                a = 5.6 + 7.2 * i
                for b in (4.87, 12.25, 20.75, 27.90):
                    if a > 78 or 34 < a < 46.5 and b > 27: continue
                    lamp(p, F2, a, b, um + .02)
            if k < 3:          # on the underside of the next ramp
                R = soft(RAMP1, MAIN[k + 1] - .20, RAMP0, MAIN[k + 2] - .20)
                for a in (53.2, 58.2, 63.2, 67.8):
                    for b in ((C0 + CM) / 2, (CM + C1) / 2):
                        q, r = ((*F1.at(s, b), on(R, s) - .03) for s in (a - .6, a + .6)); X.bar(p, 'lamp_body', q, r, .14, .09); X.face(p, 'lamp', [(*F1.at(a + s * .58, b + w * .055), on(R, a + s * .58) - .03 - .045 / math.cos(math.atan((r[2] - q[2]) / 1.2)) - .006) for s, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if k == 0: [lamp(p, F1, a, b, SOUTH[2] - BEAM + .02) for a in (IN, IN2, 26.0) for b in (23.5, 29.5)]
        # rails at the noses of the outer rows, from column to column
        for f, b, a0, a1, z in ((F1, W0 + .10, 41.7, 91.9, zm), (F1, W0 + .10, 101.7, 113.6, zm), (F1, 32.30, 34.5, 111.2, zm), (F2, .74, 4.5, 71.6, zm), (F2, 32.10, 6.8, 35.4, zm), (F2, 32.10, 45.4, 71.6, zm)) + (((F1, W0 + .10, 5.7, 36.0, zs), (F1, 32.30, 5.6, 28.0, zs)) if k > 1 else ((F1, W0 + .10, 5.7, 36.0, zs),) if k else ((F1, W0 + .10, 13.0, 36.0, zs),)): X.box(p, 'galvanised', f, a0, a1, b - .02, b + .02, z + .38, z + .69)
        for b0, b1 in ((6.6, 28.2),): X.box(p, 'galvanised', F2, 79.72, 79.76, b0, b1, zm + .38, zm + .69)
        if k: X.box(p, 'galvanised', F1, .38, .42, 10.4, 27.2, zs + .38, zs + .69)
        # kerbs between the noses in the middle
        for f, b, a0, a1, z in ((F1, CM, 84.8, 106.4, zm), (F2, DM, 9.2, 62.0, zm)) + (((F1, CM, 12.8, 32.0, zs),) if k > 1 else ((F1, CM + .1, 12.8, 32.0, zs),) if k else ()): X.box(p, 'kerb', f, a0, a1, b - .09, b + .09, z - .03, z + .12)
        # the store between the aisles, where the floor changes
        top = MAIN[k] + STEP - SLAB + .02 if k < 4 else MAIN[k] + 2.4; q = 'roof_heads' if k == 4 else p; X.box(q, 'frame', F1, 33.5, 39.6, 12.3, 20.4, zm - .03, top); X.box(q, 'green', F1, 39.57, 39.63, 15.4, 16.35, zm + .01, zm + 2.03); X.box(q, 'green', F1, 39.57, 39.63, 16.36, 17.3, zm + .01, zm + 2.03)
        # the level's number on the columns in the middle, both sides, and words over the ways
        for f, G, b in ((F1, [84.8, 99.2] + ([20.0] if k else []), CM), (F2, [14.0, 28.4, 42.8, 57.2], DM)):
            for a in G:
                z = zs if f is F1 and a < 33 else zm
                for s in (-1, 1): X.box(p, 'sign_blue', f, a - .24, a + .24, b + s * .19, b + s * .225, z + 1.45, z + 1.95); X.write(p, 'white', (*f.at(a, b + s * .231), z + 1.70), _dir(f, s, 0), (0, 0, 1), .34, '%d' % (k + 1))
        if k < 4:
            board(p, F1, 74.6, 8.33, 1, 0, um, 'UP >' if k < 4 else '', 'sign_blue'); [board(p, *q, um, s, 'sign_blue') for *q, s in ((F1, 66.0, 24.35, 1, 0, '< UP'), (F1, 96.0, 8.33, 1, 0, 'WAY OUT'), (F1, 101.0, 24.35, 1, 0, '< WAY OUT'), (F2, 14.0, 24.3, -1, 0, 'WAY OUT >'), (F2, 43.0, 8.56, 1, 0, '< WAY OUT'))] if k == 0 else board(p, F1, 44.6, 24.35, -1, 0, um, 'DOWN >', 'sign_blue'); board(p, F1, 104.5, 8.33, 1, 0, um, '< LIFTS', 'sign_green'); board(p, F2, 48.0, 24.3, -1, 0, um, '< LIFTS', 'sign_green')
        # rainwater pipes at some of the columns
        for f, G, b in ((F1, [41.6, 84.8, 106.4], .72), (F1, [48.8, 77.6, 106.4], 31.98), (F2, [14.0, 35.6, 64.4], .98), (F2, [21.2, 57.2], 31.68)):
            for a in G: X.rod(p, 'pipe', (*f.at(a - .12, b), zm - .05), (*f.at(a - .12, b), zm + (STEP - .2 if k < 4 else .4)), .055)
    for f, L, b in ((F1, [5.6 + 7.2 * i for i in (0, 3)] , CM), (F1, [84.8, 106.4], CM), (F2, [21.2, 42.8, 64.4], DM)):          # lamps on posts on the open top deck
        for a in L:
            z = SOUTH[4] if f is F1 and a < 33 else MAIN[4]; X.rod('level_5', 'galvanised', (*f.at(a, b), z - .02), (*f.at(a, b), z + 5.0), .06); X.bar('level_5', 'galvanised', (*f.at(a, b - .75), z + 5.0), (*f.at(a, b + .75), z + 5.0), .06, .06)
            for s in (-1, 1): X.box('level_5', 'lamp_body', f, a - .13, a + .13, b + s * .95 - .28, b + s * .95 + .28, z + 4.965, z + 5.075); P = [(a - .11, b + s * .95 - .25), (a + .11, b + s * .95 - .25), (a + .11, b + s * .95 + .25), (a - .11, b + s * .95 + .25)]; X.face('level_5', 'lamp', [(*f.at(*c), z + 4.959) for c in P])
def board(p, f, a, b, da, db, under, text, mat):
    """a sign that hangs over an aisle, read by whoever drives along (da, db)"""
    if not text: return
    w = .16 * len(text) + .35; z0, z1 = under - .125, under + .14; X.box(p, mat, f, a - .02, a + .02, b - w / 2, b + w / 2, z0, z1); d = -1 if da > 0 else 1; X.write(p, 'white', (*f.at(a + d * .026, b), under - .035), _dir(f, 0, 1 if da > 0 else -1), (0, 0, 1), .14, text)          # below the beams, or one couldn't read it from afar

# ---------------------------------------------------------------- the way in and out
def entrance():
    p = 'entrance'; z1 = SOUTH[0]; L = [(b, z) for b, z in IN_SLOPE]; W = Frame(*F1.at(0, 0), F1.s, -F1.c)          # W: a runs east (b of F1), b runs south, so b = -a of F1
    X.along(p, 'deck', W, [(L[-1][0] - .02, z1 - .06), *[(b, z) for b, z in L[::-1]], (32.70, STREET_IN)], .2, -(IN - 2.25), -(IN + 2.25), dict(side='frame'), skirt=z1 - .08)
    G = area(F1, 16.2, 24.85, C1, 32.70); slab(p, G, z1 - .08, STREET_IN2, 'deck', side='frame'); X.along(p, 'deck', F1, [(24.7, STREET_IN2 - .001), *[(a, z) for a, z in IN2_SLOPE[::-1]], (32.80, MAIN[0] - .001)], .2, C1, E0, dict(side='frame'), skirt=z1 - .08)
    X.box(p, 'frame', F1, 24.9, 32.8, E0 - .02, 32.45, z1 - .1, STREET_IN2 + 1.0); X.box(p, 'frame', F1, 24.88, 32.8, C1 - .2, C1 + .02, z1 - .1, STREET_IN2 + 1.0); X.box(p, 'frame', F1, 16.2, 24.95, C1 - .2, C1 + .05, z1 - .1, STREET_IN2 + .95)          # walls beside the way out
    X.box(p, 'frame', F1, 11.5, 11.76, .3, 32.45, z1 - .1, SOUTH[1] - .1); X.box(p, 'green', F1, 11.74, 11.79, 14.0, 14.95, z1 + .01, z1 + 2.03)          # behind this wall: plant, nobody goes there
    X.box(p, 'frame', F1, 16.18, 16.45, 20.8, 32.3, z1 - .1, STREET_IN2 + .55)          # between the lanes
    X.box(p, 'kerb', F1, 16.15, 17.35, 25.2, 35.4, STREET_IN2 - .1, STREET_IN2 + .13)          # the island
    for a in (32.8,): pass
    def machine(b, face, a=16.62):
        X.box(p, 'galvanised', F1, a, a + .34, b - .2, b + .2, STREET_IN2 + .10, STREET_IN2 + 1.32); s = a if face < 0 else a + .34; X.box(p, 'black', F1, s - .012, s + .012, b - .14, b + .14, STREET_IN2 + .92, STREET_IN2 + 1.22); X.box(p, 'sign_blue', F1, s - .01, s + .01, b - .14, b + .14, STREET_IN2 + .72, STREET_IN2 + .86)
    machine(33.9, -1); X.box(p, 'kerb', F1, 21.88, 22.52, 32.95, 35.4, STREET_IN2 - .1, STREET_IN2 + .13); machine(33.9, -1, 22.03)          # the driver sits on the right
    for b, a, d in ((32.95, 16.50, -1), (30.55, 17.10, 1)):          # the barriers, their arms up; 'arms_down' has them down
        X.box(p, 'yellow', F1, a - .16, a + .16, b - .16, b + .16, STREET_IN2 + .10, STREET_IN2 + 1.08); z = STREET_IN2 + .95; q = (*F1.at(a + d * .1, b + .20), z); r = (*F1.at(a + d * .45, b + .20), z + 3.5); X.bar(p, 'white', q, r, .035, .09); [X.bar(p, 'red', tuple(q[i] + (r[i] - q[i]) * t for i in range(3)), tuple(q[i] + (r[i] - q[i]) * (t + .14) for i in range(3)), .052, .107) for t in (.25, .55, .85)]
        e = (*F1.at(a + d * 3.75, b + .20), z); q = (*F1.at(a, b + .20), z); X.bar('arms_down', 'white', q, e, .035, .09); [X.bar('arms_down', 'red', tuple(q[i] + (e[i] - q[i]) * t for i in range(3)), tuple(q[i] + (e[i] - q[i]) * (t + .14) for i in range(3)), .052, .107) for t in (.25, .55, .85)]
    for a, z in ((IN, STREET_IN), (IN2, STREET_IN2)):          # seen from The Ring both lead in: a white arrow that points down, a warning below it, a bar that says how high
        X.box(p, 'yellow', F1, a - 2.05, a + 2.05, 32.62, 32.70, z + 2.20, z + 2.32); [X.rod(p, 'dark_steel', (*F1.at(a + s * 1.8, 32.66), z + 2.28), (*F1.at(a + s * 1.8, 32.66), SOUTH[2] - .3), .012, 4) for s in (-1, 1)]
        def wedge(m, h0, w0, h1, w1, b0, b1): C = lambda w, h: [(*F1.at(a + s, b), z + h) for s, b in ((-w, b1), (w, b1), (w, b0), (-w, b0))]; X.hexa(p, m, C(w0, h0), C(w1, h1))
        wedge('white', 3.10, .075, 3.42, .075, 32.64, 32.67); wedge('white', 2.80, .012, 3.10, .24, 32.64, 32.67); [X.rod(p, 'dark_steel', (*F1.at(a + s, 32.655), z + 3.40), (*F1.at(a + s, 32.655), SOUTH[2] - .3), .008, 4) for s in (-.05, .05)]
        wedge('black', 2.37, .225, 2.76, .010, 32.705, 32.715); wedge('yellow', 2.41, .155, 2.68, .008, 32.712, 32.722); [X.box(p, 'black', F1, a - .014, a + .014, 32.718, 32.729, z + h0, z + h1) for h0, h1 in ((2.475, 2.60), (2.43, 2.455))]
    X.write(p, 'black', (*F1.at(IN - 1.5, 32.706), STREET_IN + 2.26), _dir(F1, 1, 0), (0, 0, 1), .08, '2.0 M')
    # what stands at the edge of the hole over the way in, one floor up
    z = SOUTH[1]; X.box('level_2', 'frame', F1, 11.62, 32.80, 20.70, 20.90, z - .60, z + 1.04); X.box('level_2', 'frame', F1, 11.50, 11.72, 20.72, 32.32, z - .60, z + 1.04); X.box('level_2', 'frame', F1, 32.60, 32.80, 20.75, 32.32, MAIN[1] - .46, MAIN[1] + 1.04)
def way_out():
    """down from deck 1 to the small road before the north front, between two walls; a machine and a barrier at its upper end"""
    p = 'entrance'; z = MAIN[0]; L = soft(XA, z, XB, STREET_X); X.along(p, 'deck', F2, [(XA - .02, z - .001), *L[1:-1], (XB + .02, STREET_X)], .2, X0 - .02, X1 + .02, dict(side='frame'), skirt=STREET_X - .5)
    for b0, b1 in ((X0 - .2, X0), (X1, X1 + .2)): X.box(p, 'frame', F2, XA + .02, 79.90, b0, b1, STREET_X - .53, z + 1.04)
    X.box(p, 'kerb', F2, 62.7, XA - .04, X1 + .02, X1 + .62, z - .035, z + .13); X.box(p, 'galvanised', F2, 63.4, 63.8, X1 + .15, X1 + .49, z + .10, z + 1.32); X.box(p, 'black', F2, 63.46, 63.74, X1 + .138, X1 + .162, z + .92, z + 1.22); X.box(p, 'sign_blue', F2, 63.46, 63.74, X1 + .14, X1 + .16, z + .72, z + .86)
    X.box(p, 'yellow', F2, 64.74, 65.06, X1 + .14, X1 + .46, z + .10, z + 1.08); h = z + .95; q = lambda b, zz: (*F2.at(65.12, b), zz)
    for piece, a, b in ((p, q(X1 + .20, h), q(X1 - .15, h + 3.3 if False else h + 1.25)), ('arms_down', q(X1 + .20, h), q(X0 + .15, h))):
        X.bar(piece, 'white', a, b, .035, .09); [X.bar(piece, 'red', tuple(a[i] + (b[i] - a[i]) * s for i in range(3)), tuple(a[i] + (b[i] - a[i]) * (s + .14) for i in range(3)), .052, .107) for s in (.25, .55, .85)]
def bridges():
    """the two gaps in the wall where the footbridges from Princess Square come in, a way kept free of cars, a sign, and boards for the closed car park"""
    p = PIECE(2); z = MAIN[2]
    for f, a, b, _ in BRIDGES:
        for s in (-1, 1): rail(p, f, (a + s * 1.02, b - 4.9), (a + s * 1.02, b - .30), z); X.line(p, 'line', f, (a + s * .88, b - 5.0), (a + s * .88, b - .35), .10, z)
        for i in range(5): X.up(p, 'line', f, [(a - 1.1, b - 5.9 - i * 1.0), (a + 1.1, b - 5.9 - i * 1.0), (a + 1.1, b - 5.4 - i * 1.0), (a - 1.1, b - 5.4 - i * 1.0)], z)          # across the aisle, as on a zebra crossing
        X.box(p, 'sign_green', f, a - .92, a + .92, b - .36, b - .32, z + 2.02, z + 2.24); X.write(p, 'white', (*f.at(a, b - .366), z + 2.13), _dir(f, -1, 0), (0, 0, 1), .13, 'TO THE SHOPS')
        X.box('closed', 'board', f, a - .97, a + .97, b - .26, b - .23, z - .01, z + 2.0)
def closed():
    """October 2023 and after: fences before the ways in and the way out, boards on the doors.  No cars then"""
    for i in range(2):
        b0 = X0 - 1.5 + i * 3.5; a = XB + .9 + i * .06; q = lambda b, h: (*F2.at(a, b), STREET_X + h); C = [q(b0, .12), q(b0 + 3.44, .12), q(b0 + 3.44, 2.0), q(b0, 2.0)]
        for s, e in zip(C, C[1:] + C[:1]): X.bar('closed', 'fence', s, e, .038, .038)
        X.bar('closed', 'fence', q(b0, 1.05), q(b0 + 3.44, 1.05), .025, .025)
        for j in range(1, 23): X.bar('closed', 'fence', q(b0 + j * .15, .12), q(b0 + j * .15, 2.0), .008, .008, up=(F2.c, F2.s, 0))
        for b in (b0, b0 + 3.44): X.box('closed', 'yellow', F2, a - .34, a + .34, b - .10, b + .10, STREET_X - .01, STREET_X + .13)
    for i in range(4):
        a0 = 10.2 + i * 3.5; b = 35.9 + (i % 2) * .06; z = STREET_IN - .02 * i; q = lambda a, h: (*F1.at(a, b), z + h); C = [q(a0, .12), q(a0 + 3.44, .12), q(a0 + 3.44, 2.0), q(a0, 2.0)]
        for s, t in zip(C, C[1:] + C[:1]): X.bar('closed', 'fence', s, t, .038, .038)
        X.bar('closed', 'fence', q(a0, 1.05), q(a0 + 3.44, 1.05), .025, .025)
        for j in range(1, 23): X.bar('closed', 'fence', q(a0 + j * .15, .12), q(a0 + j * .15, 2.0), .008, .008, up=(F1.c, F1.s, 0))
        for a in (a0, a0 + 3.44): X.box('closed', 'yellow', F1, a - .10, a + .10, b - .34, b + .34, z - .01, z + .13)
decks(); columns(); ramps(); [core(c) for c in CORES]; bays(); fittings(); entrance(); way_out(); bridges(); closed()

# ---------------------------------------------------------------- cars, routes, files
def arc(P, r=5.2, d=.1):
    """a line through the corners P (E, N) whose corners are rounded with radius r, as points every d metres"""
    out = [np.array(P[0], float)]; P = [np.array(p, float) for p in P]
    for i in range(1, len(P) - 1):
        u = (P[i - 1] - P[i]) / np.linalg.norm(P[i - 1] - P[i]); v = (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i]); w = math.acos(max(-1, min(1, u @ v)))
        if w > 3.1: out.append(P[i]); continue
        t = r / math.tan(w / 2); a, b = P[i] + u * t, P[i] + v * t; c = P[i] + (u + v) / np.linalg.norm(u + v) * r / math.sin(w / 2); a0 = math.atan2(*(a - c)[::-1]); a1 = math.atan2(*(b - c)[::-1]); s = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(s) * r / d)); out += [c + r * np.array([math.cos(a0 + s * j / n), math.sin(a0 + s * j / n)]) for j in range(n + 1)]
    out.append(P[-1]); Q = np.array(out); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; keep = np.r_[True, np.diff(s) > 1e-6]; Q, s = Q[keep], s[keep]; t = np.arange(0, s[-1], d); return np.c_[np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])]
def routes():
    """the way of a car's back axle: in from The Ring, up to the top deck, once round every part of it, down and out.  And the ways on foot"""
    w, e = (W1 + C0) / 2, (C1 + E0) / 2; w2, e2 = (V1 + D0) / 2, (D1 + G0) / 2; up, dn = (CM + C1) / 2 + .02, (C0 + CM) / 2 - .02; A = lambda a, b: F1.at(a, b); B = lambda a, b: F2.at(a, b); n0, s0 = 77.6, 42.4; P = [A(IN + .5, 39.0), A(IN + .5, w)]
    P += [A(n0, w), A(n0, up), A(s0, up), A(s0, w)] * 4; bend_w, bend_e = A(116.0, w + .1), A(114.2, e)          # up
    top = [bend_w, B(71.7, w2), B(71.7, e2), bend_e, A(8.4, e), A(8.4, w), A(45.2, w), A(45.2, e)]          # the whole round on the top deck
    P = P + [A(n0, w)][:0] + [bend_w, B(71.7, w2), B(71.7, e2), bend_e, A(8.4, e), A(8.4, w), A(110.5, w), A(110.5, e)] + [A(s0, e), A(s0, dn), A(n0, dn), A(n0, e)] * 3 + [A(s0, e), A(s0, dn), A(71.0, dn), A(83.5, w)]; home = [B(46.0, w2), B(57.0, (X0 + X1) / 2), B(84.9, (X0 + X1) / 2), B(84.9, 8.45)]; car = {'up to the top and out at the north end': (arc(P + [bend_w] + home), STREET_IN), 'by the second way in, once along deck 1 and out': (arc([A(IN2, 39.0), A(IN2, e), A(109.0, e), A(109.0, w), B(12.0, w2)] + home), STREET_IN2)}
    foot = []
    for c in CORES:
        f = c.f; down = c.street < c.zs[0] - .5
        for k in range(5):
            z = c.zs[k]; L = [(4.55, 6.6, z), (4.55, 3.95, z), (2.2, 3.95, z)]
            for j in range(k, 0, -1): L += [(2.25, 3.55, c.zs[j]), (2.25, .86, None), (.85, .86, None), (.85, 3.95, c.zs[j - 1]), (2.25, 3.95, c.zs[j - 1])]
            n = max(2, round((c.zs[0] - c.street) / .165)) if down else 0
            if n and not c.short: L += [(2.25, 3.55, None), (2.25, .86, None), (.85, .86, None), (.85, 3.95, c.street), (4.0, 3.95, c.street)]
            elif c.short: L += [(4.0, 3.95, None)]
            L += [(4.0, 3.6, c.street if down else c.zs[0]), (4.0, .48, c.street)]; foot.append(dict(core=c.name, deck=k + 1, way=[[round(q, 3) for q in f.at(u, w)] for u, w, _ in L], z=z))
    return car, foot
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'high_street.json.gz')); used = {m for q in X.P.values() for m in q}; json.dump(materials(used), open(os.path.join(HERE, 'materials.json'), 'w'), indent=1)
    q = random.Random(38); L = [dict(p, take=round(q.random(), 3)) for p in PLACES]; n = [sum(p['deck'] == k + 1 for p in L) for k in range(5)]
    share = {'8': [.55, .30, .10, .03, .01], '11': [.92, .85, .60, .25, .08], '14': [.90, .80, .55, .20, .07], '18': [.40, .18, .08, .03, .01], '22': [.10, .02, .01, .0, .0]}
    json.dump(dict(what='A place is taken at an hour if its number "take" is below the share of its deck at that hour. The shares are my own guess: council staff and shoppers fill the lower decks first (nobody has published counts). heading: compass, the car stands nose in; E, N the middle of the bay; z the floor. The closed car park has none.', bays=n, share=share, taken={h: sum(p['take'] < s[p['deck'] - 1] for p in L) for h, s in share.items()}, places=L), open(os.path.join(HERE, 'cars.json'), 'w'), indent=0)
    car, foot = routes(); json.dump(dict(car={k: [[[round(float(v), 3) for v in p] for p in w], z] for k, (w, z) in car.items()}, foot=foot), open(os.path.join(HERE, 'routes.json'), 'w')); by = {}
    for p, q in X.P.items(): by[p] = sum(len(m['f']) for m in q.values())
    P = lambda f, a, b: [round(q, 2) for q in f.at(a, b)]; H = [dict(what='way in from The Ring', from_=P(F1, IN - 2.2, 32.7), to=P(F1, IN + 2.2, 32.7), z=[STREET_IN, STREET_IN + 2.85]), dict(what='way out to the small road at the north end, and by it back to The Ring', from_=P(F2, XB, X0), to=P(F2, XB, X1), z=[STREET_X, STREET_X + 2.7]), dict(what='second way in from The Ring', from_=P(F1, IN2 - 2.2, 32.7), to=P(F1, IN2 + 2.2, 32.7), z=[STREET_IN2, STREET_IN2 + 2.85])]
    H += [dict(what='door of the stair tower ' + c.name, from_=P(c.f, 3.4, 0), to=P(c.f, 4.6, 0), z=[round(c.street, 2), round(c.street + 2.1, 2)]) for c in CORES]; H += [dict(what='footbridge from Princess Square, the %s one, on the second floor' % n, from_=P(f, a - .98, b), to=P(f, a + .98, b), z=[MAIN[2], round(MAIN[2] + 2.0, 2)]) for f, a, b, n in BRIDGES]; json.dump(dict(what='Where the outside has to be open, or one stands before a wall.  from and to: E, N of the two sides; z: from, to', openings=[{k.strip('_'): v for k, v in h.items()} for h in H]), open(os.path.join(HERE, 'openings.json'), 'w'), indent=1)
    print('%d triangles: %s' % (X.n, ', '.join('%s %d' % z for z in by.items()))); print('%d bays: %s' % (sum(n), n)); print('%s metres of driving' % [len(w) // 10 for w, _ in car.values()])
