"""The inside of The Avenue car park at The Lexicon (job 40).     Claude, 31 December 2026, for Project Bracknell.
    python make_avenue.py          needs numpy, shapely, mapbox-earcut          writes out/avenue.json.gz, materials.json, cars.json, openings.json, routes.json

Known: the outline, the open top deck at 84.2 m, floors 3.32 m apart, six of them (lower ground, ground, 1 to 4), 1,194 bays, the blue-badge bays floor by floor, 14 motorcycle bays and 4 charging points on the lower ground floor, 2 m of height, the way in and out on Millennium Way (north), the ground floor opening onto The Avenue (south).
Everything else is worked out, not measured: see RESULTS.md.

Frame A: a runs north (0 at the south front), b east (0 near the west front).  Four aisles run east-west, eight rows of bays.  One drives with the clock.  Both ramps lie side by side in the middle, high at their west end: up on the south half, down on the north half, so that every turn is one to the right."""
import json, math, os, random, sys
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); from kit import Frame, Shape, STUFF, materials
from kit_parts import Bays, Tower, area, board, dirn, lamp, on, plate, poly, rail, rings, slab, soft, way
J = json.load(open(os.path.join(HERE, '..', 'in', 'places.json'), encoding='utf-8'))['avenue']; X = Shape((487040.0, 169540.0)); A = Frame(486988.0, 169516.5, .1515, .98846)
Z = [67.60, 70.92, 74.24, 77.56, 80.88, 84.20]; NAME = ['LG', 'G', '1', '2', '3', '4']; H = 3.32; SLAB, BEAM = .18, .72; PIECE = lambda k: 'level_%s' % NAME[k].lower()
STUFF.update({'deck': ((150, 151, 150), .55, 'floor of the bays, concrete with a grey coating, slightly shiny'), 'aisle': ((118, 121, 124), .50, 'the aisles, the same coating in a darker grey'), 'walk': ((92, 132, 104), .55, 'where one walks across, green coating'), 'top_deck': ((104, 105, 107), .85, 'asphalt on the open top deck'),
              'frame': ((205, 205, 201), .70, 'concrete and blockwork painted white'), 'steel': ((222, 223, 221), .40, 'steel beams and columns, painted white'), 'ceiling': ((196, 197, 194), .75, 'underside of the decks, ribbed steel sheet painted white'), 'wall_white': ((214, 213, 207), .60, 'walls of the stair towers, painted'), 'floor_tile': ((128, 126, 122), .35, 'large floor tiles in the halls'),
              'charger': ((60, 128, 84), .40, 'charging posts for electric cars'), 'wood': ((150, 116, 82), .60, 'wooden boards in the entrance hall')})
BAND = [(112, 78, 138), (66, 136, 92), (212, 122, 44), (44, 112, 168), (176, 54, 62), (204, 164, 40)]
for i, c in enumerate(BAND): STUFF['band_%s' % NAME[i].lower()] = (c, .45, 'the colour of floor %s: a band on its columns' % NAME[i])
OUTLINE = Polygon(J['parts'][0]['outline']).buffer(0).simplify(.25); inset = lambda d: OUTLINE.buffer(-d, join_style=2)
# rows and aisles (a), cross aisles (b)
R = {1: (3.95, 8.75), 2: (19.93, 15.15), 3: (19.97, 24.75), 4: (35.93, 31.15), 5: (35.97, 40.75), 6: (51.93, 47.15), 7: (51.97, 56.75), 8: (67.90, 63.15)}          # nose, aisle
A1, A2, A3, A4 = 11.95, 27.95, 43.95, 59.95; CW, CE = 9.9, 87.3; B0, NB = 13.4, 29; H0, H1 = 38.2, 62.2          # middles of the aisles; the rows begin at B0 with NB bays; the ramps' high and low end (b)
ER = Frame(*A.at(40.75, 0.0), *dirn(A, 0, 1)[:2])          # the ramps' own frame: a runs east (b of A), b south from the north edge of their pit (0 to 9.6)
OUT, IN = 22.0, 28.0; STREET = 68.42; HALL = (41.3, 53.6)          # the lanes' middle (b), the ground at the front there, the entrance hall (b)
FLOOR = inset(.47); WELL = area(A, 31.15, 40.75, H0, H1); LANES = area(A, 58.4, 80, OUT - 2.25, IN + 2.25)
NW = Tower(X, 'north_west', Frame(486993.95, 169565.2, 0.0, 1.0), Z, (67.25, 0), wall='wall_white', slab=SLAB, long=8.6, names=NAME); NE = Tower(X, 'north_east', Frame(*A.at(71.2, 87.0), *dirn(A, 0, 1)[:2]), Z, (69.2, 1), wall='wall_white', slab=SLAB, names=NAME); S = Tower(X, 'south', Frame(*A.at(-6.45, HALL[0] - .4), A.c, A.s), Z, None, wall='wall_white', slab=SLAB, names=NAME); TOWERS = [NW, NE, S]; INT = unary_union([t.all for t in TOWERS])

def decks():
    for k, z in enumerate(Z):
        p = PIECE(k); q = p if k == 0 else PIECE(k - 1); top = 'top_deck' if k == 5 else 'deck'; g = FLOOR.difference(unary_union([h for t in TOWERS for h in t.holes(k)] or [Polygon()]))
        if k: g = g.difference(WELL)
        if k == 1: g = g.difference(area(A, -20, 2.95, HALL[0] + 4.32, HALL[1] + 2))          # the hall's floor rises to the street there
        slab(X, p, g, z - SLAB, z, top, top=top, bottom='ceiling', side='frame')
        # the edge: a low wall and two rails behind the slats
        gaps = unary_union([area(t.f, .19, t.long - .19, -1, 1) for t in TOWERS] + ([LANES.buffer(.05)] if k == 0 else []) + ([area(A, -20, -8, HALL[0] + 4.4, HALL[1] + 2)] if k == 1 else [])); ring = inset(.45).difference(inset(.60)).difference(gaps); slab(X, p, ring, z - .06, z + (.42 if k < 5 else 1.10), 'frame')
        if k < 5:
            for g in [inset(.52).exterior.simplify(.2).difference(gaps)]:
                for l in getattr(g, 'geoms', [g]):
                    P = list(l.coords)
                    for u, v in zip(P, P[1:]):
                        d = math.hypot(v[0] - u[0], v[1] - u[1])
                        if d < .5: continue
                        f = Frame(u[0], u[1], v[0] - u[0], v[1] - u[1]); [X.box(p, 'galvanised', f, .02, d - .02, -.025, .025, z + h - .03, z + h + .03) for h in (.75, 1.10)]; n = max(1, round(d / 4.8)); [X.box(p, 'galvanised', f, min(max(d * i / n, .04), d - .04) - .03, min(max(d * i / n, .04), d - .04) + .03, -.03, .03, z + .38, z + 1.13) for i in range(n + 1)]
        # the aisles in a darker grey, and where one walks across
        if k < 5:
            for a0, a1, b0, b1 in ((8.85, 15.05, 13.4, 83.8), (24.85, 31.05, 13.4, 83.8), (40.85, 47.05, 13.4, 83.8), (8.85, 47.05, 6.6, 13.3), (8.85, 47.05, 83.9, 90.45), (31.15, 40.65, 28.7, H0 - .1), (31.15, 40.65, H1 + .1, 74.1)): X.up(p, 'aisle', A, [(a0, b0), (a0, b1), (a1, b1), (a1, b0)], z, .006)
            if k: X.up(p, 'aisle', A, [(56.85, 13.4), (56.85, 90.45), (63.05, 90.45), (63.05, 13.4)], z, .006); X.up(p, 'aisle', A, [(47.15, 6.6), (47.15, 13.3), (61.0, 13.3), (61.0, 7.6)], z, .006); X.up(p, 'aisle', A, [(47.15, 83.9), (47.15, 90.45), (56.75, 90.45), (56.75, 83.9)], z, .006)
        beams(k, q) if k else None
def ibeam(q, f, a0, a1, b, z, long=True):
    """a steel beam under a slab whose top is z: web and flange"""
    X.box(q, 'steel', f, a0, a1, b - .02, b + .02, z - BEAM + .015, z - SLAB + .02); X.box(q, 'steel', f, a0 + .005, a1 - .005, b - .12, b + .12, z - BEAM, z - BEAM + .03)
COLB = [B0 + 7.2 * i for i in range(10)] + [83.0]
def beams(k, q):
    z = Z[k]; reg = FLOOR.buffer(-.10).difference(WELL.buffer(.12)).difference(INT.buffer(.03)); reg = reg.difference(area(A, 57.0, 80, OUT - 2.6, IN + 2.6)) if k == 1 else reg; lines = [B0 - 3.6 * i for i in (1, 2, 3)] + [B0 + 3.6 * i for i in range(21)] + [88.0, 91.6, 95.0]
    for b in lines:
        c = LineString([A.at(3.0, b), A.at(80, b)]).intersection(reg)
        for g in getattr(c, 'geoms', [c]):
            if g.length < 1.0: continue
            a0, a1 = sorted(A.ab(*p)[0] for p in (g.coords[0], g.coords[-1])); ibeam(q, A, a0, a1, b, z)
    E = Frame(A.E, A.N, *dirn(A, 0, 1)[:2])          # the same with a and b changed: its a is b, its b is -a
    for a, cuts in ((19.95, []), (35.95, [(H0 - .1, H1 + .1)]), (51.95, [])):
        for u, v in ([(1.8, 96.0)] if not cuts else [(1.8, cuts[0][0]), (cuts[0][1], 96.0)]): X.box(q, 'steel', E, u, v, -a - .02, -a + .02, z - BEAM - .07, z - SLAB + .02); X.box(q, 'steel', E, u + .005, v - .005, -a - .14, -a + .14, z - BEAM - .085, z - BEAM - .05)
def columns():
    foot = Z[0] - .35; top = Z[-1] - .06
    for b in [2.0] + COLB + [95.2]:
        for a in (19.0, 35.8) if b < 5 else (20.0, 36.8, 51.2) if b > 90 else (4.25, 19.95, 35.95, 51.95, 68.05):
            q = A.at(a, b); inside = FLOOR.buffer(-.05).contains(area(A, a - .2, a + .2, b - .2, b + .2))
            if not inside or a > 60 and not 52 < b < 84 or HALL[0] - .6 < b < HALL[1] + .4 and a < 5 or a == 35.95 and H0 - 9 < b < H1 + 11 or INT.buffer(.1).intersects(area(A, a - .2, a + .2, b - .2, b + .2)): continue
            low = 1 if a == 51.95 and OUT - 2.5 < b < IN + 2.5 else 0; X.box('columns', 'steel', A, a - .16, a + .16, b - .16, b + .16, foot if not low else Z[1] - .3, top)          # (over the lanes they stand on the ground floor's beams)
            for k in range(low, 5): X.box(PIECE(k), 'band_' + NAME[k].lower(), A, a - .168, a + .168, b - .168, b + .168, Z[k] + 1.05, Z[k] + 1.55)
    for a in (H0 + .3, 46.2, 54.2, H1 - .3):
        for b in (.02, 9.58): X.box('columns', 'steel', ER, a - .18, a + .18, b - .17, b + .17, foot, top)
def ramps():
    M = 4.8
    for k in range(5):
        p = PIECE(k); L = soft(H1, Z[k], H0, Z[k + 1]); L2 = [(L[0][0] + .02, L[0][1] - .001), *L[1:-1], (L[-1][0] - .02, L[-1][1] - .001)]; X.along(p, 'aisle', ER, L2, .22, .05, 9.55, dict(bottom='ceiling', side='frame'), skirt=Z[0] - .12 if k == 0 else None)
        for b0, b1, up in ((.02, .23, 1.0), (M - .15, M + .15, .95), (9.37, 9.58, 1.0)): X.along(p, 'frame', ER, [(a, z + up) for a, z in L], up + (.28 if k else .11), b0, b1)
        for b in (.32, M - .24, M + .24, 9.28): X.along(p, 'line_yellow', ER, [(a, z + .12) for a, z in L], .15, b - .09, b + .09)
        if k < 4:
            U = soft(H1, Z[k + 1] - .22, H0, Z[k + 2] - .22)
            for a in (41.0, 47.0, 53.0, 59.0):
                for b in (2.4, 7.2): q, r = ((*ER.at(s, b), on(U, s) - .03) for s in (a - .6, a + .6)); X.bar(p, 'lamp_body', q, r, .14, .09); X.face(p, 'lamp', [(*ER.at(a + s * .58, b + w * .055), on(U, a + s * .58) - .03 - .045 / math.cos(math.atan((r[2] - q[2]) / 1.2)) - .008) for s, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(6):
        for b0, b1 in ((0, .25), (9.35, 9.60)): X.box(PIECE(k), 'frame', ER, H0 - .02, H1 + .02, b0, b1, Z[k] - (.80 if k else .11), Z[k] + 1.04)

BL = {0: 16, 1: 16, 2: 8, 3: 10, 4: 10, 5: 8}; P = Bays(X)
def bays():
    for k, z in enumerate(Z):
        p = PIECE(k); d = k + 1; row = lambda r, start, n, **o: P.row(p, d, A, *R[r], start, n, z, along='b', **o); w = BL[k] / 2 * 6.0; m = 47.2
        row(1, B0, NB, skip=[(HALL[0] - 1.6, HALL[1] + 1.2)] + ([0, 1, 2, 3, 4, 5, 6] if k == 0 else []))
        n0 = int((m - w / 2 - B0) / 2.4); n1 = int((B0 + NB * 2.4 - m - w / 2) / 2.4); row(2, B0, n0); row(2, B0 + (NB - n1) * 2.4, n1)          # blue-badge bays opposite the hall: two, 1.2 m between them, two ...
        for i in range(BL[k] // 2): s = m - w / 2 + 6.0 * i; row(2, s, 1, blue=(0,)); row(2, s + 3.6, 1, blue=(0,)); P.hatch(p, A, R[2][1] + .1, R[2][0] - .4, s + 2.52, s + 3.48, z, 'line_yellow')
        row(3, B0, NB); row(4, B0, NB, skip=[(28.6, 74.2)]); row(5, B0, NB, skip=[(28.6, 74.2)])
        if k: row(6, B0, NB); row(7, B0, NB); row(8, 52.6, 12)
        else: row(6, B0, NB, skip=[(B0, 33.4), (40.6, 47.6)]); row(7, 47.0, 15); row(8, 52.6, 12)
        P.row(p, d, A, 1.75, 6.55, 4.6, 18, z); P.row(p, d, A, 95.35, 90.55, 8.0, 19, z)
        if k == 0:          # motorcycles and charging points
            for i in range(15): X.line(p, 'line', A, (4.3, 13.6 + 1.15 * i), (6.6, 13.6 + 1.15 * i), .08, z)
            for i in range(4): b = 74.6 + 2.4 * i; X.box(p, 'charger', A, 3.96, 4.12, b - .14, b + .14, z - .02, z + 1.45); X.box(p, 'black', A, 4.11, 4.132, b - .09, b + .09, z + 1.0, z + 1.28)
        ar = lambda a, b, da, db: X.arrow(p, 'line', A, a, b, da, db, z + .006)
        for b in (24.0, 46.0, 66.0): ar(A3, b, 0, 1); ar(A2, b + 6, 0, -1); ar(A1, {24.0: 26.0, 46.0: 42.0, 66.0: 68.0}[b], 0, -1)
        for a in (20.0, 36.0): ar(a, CW, 1, 0); ar(a, CE, -1, 0)
        if k: [ar(A4, b, 0, -1) for b in (70.0, 48.0, 26.0)]; ar(53.0, CE, 1, 0); ar(53.0, CW, -1, 0)
        else: ar(A4, 66.0, 0, -1); ar(53.0, CE, 1, 0); ar(52.5, 44.1, -1, 0); ar(50.5, OUT, 1, 0); ar(50.5, IN, -1, 0)
        for a, b0, b1 in ((H0 - .35, .5, 4.5), (H1 + .35, 5.1, 9.1)):          # give way at the ramps
            for i in range(6): b = b0 + (b1 - b0) * (i + .5) / 6; X.up(p, 'line', ER, [(a - .1, b - .2), (a + .1, b - .2), (a + .1, b + .2), (a - .1, b + .2)], z + .006)
        # a green way from the hall across the aisle, and stripes to the towers
        X.up(p, 'walk', A, [(3.6, HALL[0] + 4.7), (3.6, HALL[1] - .3), (8.75, HALL[1] - .3), (8.75, HALL[0] + 4.7)], z, .006)
        for i in range(9): b = 46.1 + i * .78; X.up(p, 'line', A, [(9.0, b), (9.0, b + .4), (14.9, b + .4), (14.9, b)], z, .012)
def fittings():
    for k, z in enumerate(Z):
        p = PIECE(k)
        if k < 5:
            u = Z[k + 1] - BEAM + .012
            for a in (9.6, 14.3, 25.6, 30.3, 41.6, 46.3) + ((57.6, 62.3) if k else ()):
                for i in range(12): lamp(X, p, Frame(*A.at(a, 0), *dirn(A, 0, 1)[:2]), 11.0 + 7.2 * i, 0, u, 1.5) if not (a in (30.3, 41.6) and H0 - 2 < 11.0 + 7.2 * i < H1 + 2) else None
            if k == 0: [lamp(X, p, Frame(*A.at(a, 0), *dirn(A, 0, 1)[:2]), b, 0, u, 1.5) for a in (57.6, 62.3) for b in (22, 28, 52, 59, 66, 73, 80)]
            for a, b, da, db, t, m in ((43.95, 60.5, 0, 1, 'UP >', 'sign_blue'), (27.95, 40.5, 0, -1, 'DOWN >' if k else 'WAY OUT ^', 'sign_blue'), (11.95, 60.0, 0, -1, '< LIFTS', 'sign_green'), (43.95, 14.5, 0, 1, '< WAY OUT' if k == 0 else 'LIFTS >', 'sign_blue' if k == 0 else 'sign_green')): board(X, p, A, a, b, da, db, u, t, m)
        for b in COLB[1::3]:          # the floor's name on the columns
            for a, d in ((19.95, -1), (19.95, 1), (51.95, -1)): plate(X, p, A, a + d * .16, b, d, 0, z + 1.95, .42, .42, NAME[k], .26, 'band_' + NAME[k].lower())
        for a0, a1, b in ((35.95, None, None), (19.95, None, None), (51.95, None, None)):          # kerbs between the noses
            for u, v in ([(B0, 28.4), (74.4, 83.0)] if a0 == 35.95 else [(B0, 83.0)] if a0 == 19.95 or k else [(47.6, 83.0)]): X.box(p, 'kerb', ER, u, v, 40.75 - a0 - .09, 40.75 - a0 + .09, z - .03, z + .11)
        if k == 0:          # what lies behind the lower ground floor's north-west and south walls
            X.box(p, 'frame', A, 52.0, 62.0, IN + 2.6, IN + 2.8, z - .1, Z[1] - SLAB + .02); X.box(p, 'frame', A, 52.0, 52.2, IN + 2.6, 40.6, z - .1, Z[1] - SLAB + .02); X.box(p, 'frame', A, 52.0, 66.0, 40.4, 40.6, z - .1, Z[1] - SLAB + .02); X.box(p, 'dark_steel', A, 51.97, 52.02, 35.0, 35.95, z + .01, z + 2.05); X.box(p, 'dark_steel', A, 51.97, 52.02, 35.97, 36.9, z + .01, z + 2.05)
        else: X.box(p, 'frame', A, 63.4, 63.6, 31.0, 51.6, z - .06, (Z[k + 1] - SLAB if k < 5 else z + 1.1) + .02)          # beyond it is plant
        for b, a in ((B0, 4.62), (B0 + 21.6, 4.62), (71.0, 4.62), (B0 + 14.4, 51.95), (B0 + 50.4, 51.95)):
            if k or a < 50: q = (3.98, b) if a < 50 else (a, b + .225); X.rod(p, 'pipe', (*A.at(*q), z - .04), (*A.at(*q), z + (H - .2 if k < 5 else .3)), .055)
    for a in (19.95, 35.95, 51.95):          # lamps on posts on the top deck
        for b in (20.6, 42.2, 63.8, 78.2):
            if a == 35.95 and H0 - 1 < b < H1 + 1: continue
            z = Z[5]; X.rod(PIECE(5), 'galvanised', (*A.at(a, b), z - .02), (*A.at(a, b), z + 5.0), .06); X.bar(PIECE(5), 'galvanised', (*A.at(a - .75, b), z + 5.0), (*A.at(a + .75, b), z + 5.0), .06, .06)
            for s in (-1, 1): X.box(PIECE(5), 'lamp_body', A, a + s * .95 - .28, a + s * .95 + .28, b - .13, b + .13, z + 4.965, z + 5.075); X.face(PIECE(5), 'lamp', [(*A.at(a + s * .95 + u, b + v), z + 4.959) for u, v in ((-.25, -.11), (.25, -.11), (.25, .11), (-.25, .11))])
def hall():
    """the hall at the south end: the lifts and stairs on its west side, glass to the east; on the ground floor it rises to the street"""
    b0, b1 = HALL[0] + 4.42, HALL[1]; a0 = -11.3; g = Frame(*A.at(0, 0), A.c, A.s); top = Z[5] + 2.75; p = 'halls'
    for k, z in enumerate(Z):
        q = 'roof_heads' if k == 5 else p; ce = (Z[k + 1] - SLAB if k < 5 else top) + .02; B = lambda m, *v, pp=q: X.box(pp, m, A, *v)
        B('frame', 3.30, 3.52, b1 - .30, b1 + .02, z - .05, ce); B('frame', 3.30, 3.52, b0 - .02, b0 + .30, z - .05, ce); B('frame', 3.31, 3.51, b0 + .1, b1 - .1, z + 2.45, ce); [B('dark_steel', 3.36, 3.46, b - .04, b + .04, z + .0 - .02, z + 2.47) for b in (b0 + 1.2, (b0 + b1) / 2 + .9, b1 - 1.2)]
        X.box('roof_heads', 'frame', A, a0 - .15, 3.6, b0 - .1, b1 + .12, top - .01, top + .15) if k == 5 else None
        for u, v in ((b0 + .30, b0 + 1.18), (b1 - 1.18, b1 - .30)): B('glass', 3.40, 3.42, u - .02, v + .02, z + .02, z + 2.46)
        # east side: glass between posts; south end the same, on the ground floor with a door
        n = 6
        for i in range(n + 1): a = a0 + (3.3 - a0) * i / n; B('dark_steel', a - .05, a + .05, b1 - .06, b1 + .04, z - .03 if k != 1 else z + max(0.0, _rise(a) - z) - .03, ce - .012)
        if k: B('glass', a0, 3.3, b1 - .02, b1, z + (.95 if k == 1 else .02), ce - .02); B('dark_steel', a0, 3.3, b1 - .05, b1 + .03, z + 1.02, z + 1.08)
        else: B('frame', a0 - .1, 3.4, b1 - .10, b1 + .10, z - .1, ce)
        if k == 1: s = _rise(a0); [B('dark_steel', a0 - .05, a0 + .05, b - .05, b + .05, s - .05, ce - .012) for b in (b0 + .05, b0 + 2.1, b0 + 4.5, b1 - .02)]; B('dark_steel', a0 - .05, a0 + .05, b0, b1, s + 2.10, s + 2.18); B('glass', a0 - .01, a0 + .01, b0, b1, s + 2.17, ce - .02); B('glass', a0 - .01, a0 + .01, b0, b0 + 2.1, s + .02, s + 2.12); B('glass', a0 - .01, a0 + .01, b0 + 4.5, b1, s + .02, s + 2.12); plate(X, q, A, a0 + .02, b0 + 1.05, 1, 0, s + 1.65, 1.45, .36, 'WAY OUT', .18, 'sign_green')
        else: B('glass' if k else 'frame', a0 - (.01 if k else .1), a0 + (.01 if k else .1), b0, b1, z + .02 if k else z - .1, ce - .02 if k else ce); k and B('dark_steel', a0 - .05, a0 + .05, b0, b1, z + 1.02, z + 1.08)
        m = b1 - .75; B('sign_blue', -6.2, -5.3, m + .30, m + .66, (z if k != 1 else _rise(-5.75)) - .03, (z if k != 1 else _rise(-5.75)) + 1.75); h = z if k != 1 else _rise(-5.75); B('black', -5.95, -5.55, m + .28, m + .31, h + 1.05, h + 1.40); B('galvanised', -5.9, -5.6, m + .28, m + .31, h + .75, h + .92)          # the machine one pays at
        [lamp(X, q, A, a, (b0 + b1) / 2, ce - .02, 1.2) for a in (-9.0, -5.0, -1.0)]
    k = 1; L = [(2.95, Z[1]), (-2.9, Z[1]), (-10.9, 71.75), (a0 - .28, 71.75)]; X.along(p, 'floor_tile', A, L, .2, b0 - .1, b1 - .02, dict(bottom='ceiling', side='frame'))
def _rise(a): return on([(-20, 71.75), (-10.9, 71.75), (-2.9, Z[1]), (2.95, Z[1])], a)
def lanes():
    p = 'entrance'; z = Z[0]; L = soft(58.6, z, 67.4, STREET); X.along(p, 'aisle', A, [(58.4, z - .05), *[(a, h + .001) for a, h in L], (70.2, STREET - .001)], .2, OUT - 2.2, IN + 2.2, dict(side='frame'), skirt=z - .1)
    for b0, b1 in ((OUT - 2.45, OUT - 2.18), (IN + 2.18, IN + 2.45)): X.box(p, 'frame', A, 58.2, 69.2, b0, b1, z - .112, STREET + .9)
    X.box(p, 'kerb', A, 53.0, 66.8, 24.35, 25.65, z - .1, lambda a, b: on(L, a) + .13); [X.box(p, 'yellow', A, a - .08, a + .08, 24.92, 25.08, z, on(L, a) + 1.0) for a in (53.3, 66.4)]
    for b, a, d, t in ((IN, 57.0, -1, 'IN'), (OUT, 55.2, 1, 'OUT')):          # going in, and going out: a post with a machine, a barrier behind it
        s = 25.65 - .3 if b == IN else 24.35 + .3; X.box(p, 'galvanised', A, a - .2, a + .2, s - .17, s + .17, z + .10, z + 1.35); f = s + (.17 if b == IN else -.17); X.box(p, 'black', A, a - .13, a + .13, f - .012, f + .012, z + .95, z + 1.22); c = a + d * 1.5; X.box(p, 'yellow', A, c - .16, c + .16, s - .16, s + .16, z + .10, z + 1.05); y = z + .93; e = 1 if b == IN else -1
        q = (*A.at(c + .20, s + e * .1), y); r = (*A.at(c + .20, s + e * .45), y + 3.1 if False else y + 1.78); X.bar(p, 'white', q, r, .035, .09); [X.bar(p, 'red', tuple(q[i] + (r[i] - q[i]) * u for i in range(3)), tuple(q[i] + (r[i] - q[i]) * (u + .16) for i in range(3)), .052, .107) for u in (.25, .62)]
        q = (*A.at(c + .20, s), y); r = (*A.at(c + .20, s + e * 3.7), y); X.bar('arms_down', 'white', q, r, .035, .09); [X.bar('arms_down', 'red', tuple(q[i] + (r[i] - q[i]) * u for i in range(3)), tuple(q[i] + (r[i] - q[i]) * (u + .14) for i in range(3)), .052, .107) for u in (.25, .55, .85)]
        h = STREET; X.box(p, 'yellow', A, 67.2, 67.28, b - 2.1, b + 2.1, h + 2.20, h + 2.32); w = b + 2.32 * (1 if b == IN else -1); X.box(p, 'galvanised', A, 69.0, 69.06, w - .03, w + .03, h + .85, h + 2.05)
        if b == IN: plate(X, p, A, 69.06, w, 1, 0, h + 1.75, .62, .62, 'IN', .30)
        else: X.rod(p, 'red', (*A.at(69.04, w), h + 1.75), (*A.at(69.10, w), h + 1.75), .30, 16); X.face(p, 'white', [(*A.at(69.106, w + s * .21), h + 1.75 + q * .05) for s, q in ((1, -1), (-1, -1), (-1, 1), (1, 1))]); plate(X, p, A, 58.2, w, -1, 0, z + 1.6, .62, .5, 'OUT', .20)
    X.write(p, 'black', (*A.at(67.286, IN), STREET + 2.26), dirn(A, 0, -1), (0, 0, 1), .08, '2.0 M')
decks(); columns(); ramps(); [t.build() for t in TOWERS]; bays(); fittings(); hall(); lanes()

def routes():
    ya, yb = 40.75 - 2.4 + .02, 40.75 - 7.2 - .02; n0, s0 = H1 + 8.0, H0 - 7.0; Q = lambda *L: [A.at(*q) for q in L]; up = Q((A3, n0), (yb, n0), (yb, s0), (A3, s0)); W = Q((72, IN), (A3, IN)) + up * 5
    W += Q((A3, CE), (A4 + .1, CE), (A4 + .1, CW + .6), (A3, CW), (A3, CE), (A1, CE), (A1, CW), (A3 - .02, CW), (A3 - .02, CE), (A2, CE)) + Q((A2, s0), (ya, s0), (ya, n0), (A2, n0)) * 5 + Q((A2, CW), (A3, CW), (A3, OUT), (72, OUT)); foot = [w for t in (NW, NE) for w in t.ways()]
    f = S.f; q = S.land + .60; mid = (HALL[0] + 4.42 + HALL[1]) / 2
    for k, z in enumerate(Z):
        L = [A.at(10.5, 49.0), A.at(5.0, 49.0), A.at(1.0, 48.6), f.at(12.0, 6.6), f.at(4.55, 6.6), f.at(4.55, q), f.at(2.2, q)]; step = [(2.25, q - .3), (2.25, .86), (.85, .86), (.85, q), (2.25, q)]
        for j in range(k, 1, -1): L += [f.at(*s) for s in step]
        for j in range(k, 1): L += [f.at(*s) for s in ((.85, q - .3), (.85, .86), (2.25, .86), (2.25, q), (.85, q))]
        L += [f.at(4.55, q), f.at(4.55, 6.6), A.at(-3.5, HALL[0] + 7.7), A.at(-11.45, HALL[0] + 7.7)]; foot.append(dict(core='south hall', deck=k + 1, way=[[round(v, 3) for v in s] for s in L], z=z))
    return way(W), foot
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'avenue.json.gz')); used = {m for q in X.P.values() for m in q}; json.dump(materials(used), open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); q = random.Random(40); L = [dict(p, take=round(q.random(), 3)) for p in P.L]; n = [sum(p['deck'] == k + 1 for p in L) for k in range(6)]
    share = {'8': [.35, .30, .12, .05, .02, .01], '11': [.95, .95, .88, .66, .35, .12], '14': [.97, .97, .94, .82, .55, .25], '18': [.80, .85, .62, .30, .10, .03], '22': [.40, .48, .16, .03, .01, .0]}
    json.dump(dict(what='A place is taken at an hour if its number "take" is below the share of its deck at that hour. deck 1 is the lower ground floor, 2 the ground floor, 6 the open top. The shares are my own guess: shoppers fill it from the entrance up (nobody has published counts). heading: compass, the car stands nose in; E, N the middle of the bay; z the floor.', bays=n, blue=[sum(p['deck'] == k + 1 and p['blue'] for p in L) for k in range(6)], share=share, taken={h: sum(p['take'] < s[p['deck'] - 1] for p in L) for h, s in share.items()}, places=L), open(os.path.join(HERE, 'cars.json'), 'w'), indent=0)
    car, foot = routes(); json.dump(dict(car=[[round(float(v), 3) for v in p] for p in car], start_z=STREET, foot=foot), open(os.path.join(HERE, 'routes.json'), 'w')); C = lambda f, a, b: [round(v, 2) for v in f.at(a, b)]
    O = [dict(zip(('what', 'from', 'to', 'z'), v)) for v in [('way out to Millennium Way', C(A, 68, OUT - 2.2), C(A, 68, OUT + 2.2), [STREET, STREET + 2.9]), ('way in from Millennium Way', C(A, 68, IN - 2.2), C(A, 68, IN + 2.2), [STREET, STREET + 2.9]), ('door of the hall to The Avenue', C(A, -11.6, HALL[0] + 6.5), C(A, -11.6, HALL[0] + 8.9), [71.75, 74.1])] + [('door of the stair tower ' + t.name, C(t.f, 3.4, 0), C(t.f, 4.6, 0), [t.street[0], round(t.street[0] + 2.1, 2)]) for t in (NW, NE)]]
    json.dump(dict(what='Where the outside has to be open, or one stands before a wall.  from and to: E, N of the two sides; z: from, to', openings=O), open(os.path.join(HERE, 'openings.json'), 'w'), indent=1); by = {p: sum(len(m['f']) for m in q.values()) for p, q in X.P.items()}
    print('%d triangles: %s' % (X.n, ', '.join('%s %d' % z for z in by.items()))); print('%d bays: %s; blue %s' % (sum(n), n, [sum(p['deck'] == k + 1 and p['blue'] for p in L) for k in range(6)])); print('%d metres of driving' % (len(car) // 10))
