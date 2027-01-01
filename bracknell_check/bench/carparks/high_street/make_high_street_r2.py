"""The High Street car park once more, inside and outside: split-level, as the laser saw it in January 2020 (job 44); its side to The Ring as Street View shows it in May 2025 (job 48).     Claude, 1 January 2027, for Project Bracknell.
    python make_high_street_r2.py          needs numpy, shapely, mapbox-earcut
writes out/high_street_r2.json.gz, materials.json, cars.json, openings.json, routes.json

Measured (in/laser_high_street.csv.gz, see RESULTS.md): two long halves, the east one 1.4 m lower; 2.80 m from floor to floor; every slope between them on the top deck, its place, width and steepness; the south end, where the west half sinks to the east one; the four stair towers; the rails; the green arch's top; where the sheets outside the east front hang and how high they go.
Known from people who saw it: two ways in under the arch, the way out at the north end.  Made up: the rest, see RESULTS.md.

Two frames, because the building has a bend: F1 from the south front north (a = 0 to 116.9), F2 from the bend to the north front (a = 0 to 80.0).  b runs from the west front (0) to the east front (32.55); the halves meet at 16.1.
Half decks are called W1 to W5 and E1 to E5.  Everybody drives with the clock: north on the west half, south on the east half, so that every turn is one to the right.  Only on E1 one drives north, to the way out."""
import json, math, os, random, sys
import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); from kit import Frame, PAINT, Shape, STUFF, materials
from kit_parts import Bays, area, board, dirn, lamp, on, plate, poly, rail, slab, soft, way
from kit_stairs import Stair, parapet
from kit_feet import feet
CREDIT = 'Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved. Outline and roads: OpenStreetMap contributors, ODbL.'
X = Shape((486888.0, 169240.0)); F1 = Frame(486882.06, 169127.0, -.17032, .98539); F2 = Frame(486862.15, 169242.19, .04752, .99887); LB, TB, NB, BW, SPL, S0 = 116.90, math.tan(math.radians(6.265)), 79.95, 32.55, 16.10, .12
STUFF.update({'brick': ((116, 80, 62), .88, 'brown brick of the bands round the decks, the ground floor and the stair towers'), 'white_edge': ((206, 204, 196), .70, 'the thin white edge below each band, painted concrete'), 'coping': ((150, 148, 142), .80, 'concrete copings'), 'arch': ((34, 104, 66), .45, 'the green of the arch over the way in'),
              'grille': ((58, 60, 62), .50, 'upright metal bars before the gaps.  The pieces are thin closed sheets: make them see-through with a mask, solid where (u modulo 0.10 m) is below 0.018 m; u and v are in metres, u runs along the front'), 'shutter': ((140, 142, 142), .55, 'roller shutters of the units on the ground floor, grey'), 'roof': ((116, 116, 114), .90, 'flat roofs, grey felt'), 'dark': ((34, 34, 36), .70, 'dark openings in the ground floor'),
              # the side to The Ring (job 48): colours and sizes by eye, from TASKS.md
              'tower_metal': ((40, 103, 105), .40, 'smooth teal-green metal sheets on the two eastern stair towers, above the brick'), 'tower_strip': ((22, 60, 64), .42, 'the darker strips in it, and the upright joints every 1.5 m'), 'tower_window': ((20, 26, 30), .15, 'small dark windows of these towers'),
              'pale_glass': ((194, 204, 203), .22, 'the glazed motor rooms on top of these towers: pale glass one cannot see through'), 'white_bar': ((231, 231, 226), .50, 'white bars between its panes'),
              'fin': ((63, 155, 91), .45, 'tall see-through sheets of green metal before the east front.  Thin closed bodies: make them see-through with a mask, round holes of 0.036 m every 0.05 m, each row half a step on (pictures/fin_mask.png, a tile of 0.10 x 0.10 m; white is metal); u and v are in metres'),
              'coping_green': ((48, 108, 93), .45, 'teal-green copings on the brick panels to The Ring'), 'white_tray': ((221, 219, 211), .72, 'white concrete trays between the brick panels to The Ring'), 'bars': ((21, 21, 23), .50, 'upright black bars over the white trays.  The same mask as grille: solid where (u modulo 0.10 m) is below 0.018 m'),
              'ply': ((171, 146, 108), .82, 'boarding round the closed car park: sheets of plywood, bare, three years in the weather'), 'ply_dark': ((149, 126, 95), .85, 'the same, sheets and battens that went greyer'), 'wood': ((138, 116, 86), .85, 'posts, rails and battens of the boarding, sawn timber'),
              'board_black': ((19, 19, 20), .75, 'black boards before the street floor to The Ring'), 'brick_dark': ((66, 50, 43), .88, 'dark brick of the plinth to The Ring'),
              'waffle': ((160, 158, 152), .88, 'the undersides of the decks: bare concrete with deep square hollows, one every 0.90 m.  Flat here: the picture makes the hollows (pictures/waffle_colour.jpg and waffle_normal.jpg, a tile of 0.90 x 0.90 m); u and v are in metres, along the building')})
LEVEL = lambda n: 'level_%d' % n; DZ = lambda n: 2.8 * (n - 5); SLAB = .26          # flat undersides: with 0.26 m the headroom is the same as with the beams of job 44
R1 = poly(F1, [(-4, -4), (-4, 38), (LB - TB * 38, 38), (LB + TB * 4, -4)]); R2 = poly(F2, [(-TB * 4, -4), (TB * 38, 38), (88, 38), (88, -4)]); REG = {id(F1): R1, id(F2): R2}
def zw(b): return 83.70 - .0130 * min(max(b, 0.0), SPL)
def ze(b): return 82.07 + .0144 * (min(max(b, SPL), BW) - 16.0)
SOUTH_L = [(-2.0, -1.44), (3.8, -1.425), (24.6, 0.0), (200.0, 0.0)]          # how far the west half has sunk towards the south end
def wz(n, f, a, b): return zw(b) + DZ(n) + (on(SOUTH_L, a) if f is F1 else 0.0)
def ez(n, b): return ze(b) + DZ(n)
# ---------------------------------------------------------------- the slopes between the halves: (frame, from a, to a, kind)
S1, S2, S3, S4A, S4B, S5, S6, S6L = (F1, 25.45, 30.05, 'dive'), (F1, 50.90, 57.40, 'open'), (F1, 57.70, 63.50, 'dive'), (F1, 109.20, 130.0, 'dive'), (F2, -9.0, 8.50, 'dive'), (F2, 49.35, 60.35, 'dive'), (F2, 70.80, 77.10, 'open'), (F2, 65.50, 71.40, 'open')
DIVES = [S1, S3, S4A, S4B, S5]; OPENS = lambda n: [S2, S6] if n > 1 else [S2, S6L]          # on the lowest storey the northern one lies 5 m further south, or nobody could turn to the way out
OPEN_L = [(10.80, zw(10.80)), (12.0, zw(10.8) - .11), (21.0, ze(22.2) + .075), (22.20, ze(22.20))]          # from a west half deck down to the east one of the same number: 1.4 m, 1 in 7.4
DIVE_L = [(10.20, zw(10.20) - 2.8), (11.0, 80.815), (12.0, 80.925), (15.0, 81.41), (20.4, 82.045), (22.0, ze(22.0))]          # from an east half deck down, under the west half, to the west one below
HUMP_L = [(10.80, zw(10.80)), (14.0, 83.86), (14.75, 83.90)]          # the top west deck is raised over the dives
def region(s, b0, b1): return area(s[0], s[1], s[2], b0, b1).intersection(REG[id(s[0])])
def strip(piece, s, L, dz, mat='deck', t=.20, clip=None):
    """a slope along b, cut at every change of its steepness"""
    for (b0, z0), (b1, z1) in zip(L, L[1:]):
        g = region(s, b0, b1); g = g.intersection(clip) if clip is not None else g; f = s[0]; zz = lambda E, N, d=0.0: z0 + (z1 - z0) * (f.ab(E, N)[1] - b0) / (b1 - b0) + dz + d; slab(X, piece, g, lambda E, N: zz(E, N, -t), zz, mat, bottom='ceiling', side='frame')
# ---------------------------------------------------------------- the stair towers
WC = [68.10] + [round(zw(5.0) + DZ(n), 3) for n in range(1, 6)]; SC = [round(zw(5.5) - 1.43 + DZ(n), 3) for n in range(1, 6)]; EC = [round(ze(26.5) + DZ(n), 3) for n in range(1, 6)]; NC = EC
CORES = [Stair(X, 'south_west', Frame(*F1.at(-.10, -.40), F1.c, F1.s), SC, 5.05, 5.80, deck=(3.50, 4.60), front=(70.86, 3.40, 4.50), lifts=False, base=69.6, sign=1.7, top=85.01 - SC[-1], names=['%d' % n for n in range(1, 6)], first=1, words='WAY OUT'),
         Stair(X, 'west', Frame(*F1.at(113.60, -1.15), F1.c, F1.s), WC, 4.30, 6.25, deck=(3.16, 3.98), front=(68.02, 3.16, 3.98), lifts=False, base=67.0, sign=1.6, top=86.38 - WC[-1], names=['G'] + ['W%d' % n for n in range(1, 6)], first=0, words='WAY OUT', blind=(0,)),
         Stair(X, 'east', Frame(*F1.at(49.60, 34.05), -F1.c, -F1.s), EC, 5.35, 7.15, deck=(3.50, 4.60), front=(70.87, 3.40, 4.50), lifts=False, base=69.8, sign=1.7, top=84.93 - EC[-1], names=['E%d' % n for n in range(1, 6)], first=1, words='WAY OUT', head_wall='tower_metal'),
         Stair(X, 'north_east', Frame(*F2.at(69.95, 33.95), -F2.c, -F2.s), NC, 6.25, 7.15, deck=(3.80, 4.90), front=(69.58, 3.60, 4.70), lifts=False, base=68.6, sign=1.8, top=84.93 - NC[-1], names=['E%d' % n for n in range(1, 6)], first=1, words='WAY OUT', head_wall='tower_metal')]
IN1, IN2, ST1, ST2 = 13.6, 20.2, 72.06, 71.86; LANE = 2.05; MOUTH = (27.5, 27.2)          # the two ways in: the middle of each (a in F1), the street before them, half their width; the northern one opens out to the north, west of b = 27.5, as far as a = 27.2
EX0, EX1, EXM = 75.20, 79.68, 77.15; EXIT_L = [(.30, 69.43), (6.5, 69.51), (16.5, 69.87), (18.2, 69.93), (26.3, ze(26.3) + DZ(1) - .09), (27.6, ze(27.6) + DZ(1))]          # the way out on the lowest storey: along the north front, from E1 down to the ground under W1
FAN = 71.50          # from here north the east half of the lowest storey tips towards the way out
VOID = area(F1, 10.30, 23.50, 26.50, 40.0)          # no floor over the ways in, one storey up
OVER = (65.35, 70.72, 18.90)          # E2 has no floor over the slope S6L where one would knock one's head: from a to a, from the middle to b
def sheet(p, f, A, B, z, t, top, bottom, side):
    """a floor bent both ways, t thick: z(a, b) at the corners of a grid"""
    P = [[(*f.at(a, b), z(a, b)) for b in B] for a in A]; U = [[(E, N, h - t) for E, N, h in r] for r in P]; n, m = len(A) - 1, len(B) - 1
    for i in range(n):
        for j in range(m): X.face(p, top, [P[i][j + 1], P[i + 1][j + 1], P[i + 1][j], P[i][j]]); X.face(p, bottom, [U[i][j], U[i + 1][j], U[i + 1][j + 1], U[i][j + 1]])
    for i in range(n): X.face(p, side, [U[i + 1][0], U[i][0], P[i][0], P[i + 1][0]]); X.face(p, side, [U[i][m], U[i + 1][m], P[i + 1][m], P[i][m]])
    for j in range(m): X.face(p, side, [U[0][j], U[0][j + 1], P[0][j + 1], P[0][j]]); X.face(p, side, [U[n][j + 1], U[n][j], P[n][j], P[n][j + 1]])
def holes(n, half):
    """what has no floor of its own on this half deck: slopes, and the stair towers"""
    g = []
    if half == 'W': g += [region(s, 10.2 if n < 5 else 10.8, SPL + .2) for s in DIVES]; g += [region(s, 10.8, SPL + .2) for s in OPENS(n)]
    else:
        g += [region(s, SPL - .2, 22.0) for s in DIVES] if n > 1 else []; g += [region(s, SPL - .2, 22.2) for s in OPENS(n)]
        if n == 2: g += [VOID, area(F2, OVER[0], OVER[1], SPL - .2, OVER[2])]
        if n == 1: g += [area(F2, FAN, 90, SPL - .2, 27.6), area(F1, IN1 - LANE - .2, IN1 + LANE + .2, 23.4, 40), area(F1, IN2 - LANE - .2, IN2 + LANE + .2, 23.4, 40), area(F1, IN2, MOUTH[1], 23.4, MOUTH[0])]
    return unary_union(g + [s.all.buffer(-.02) for s in CORES] + [BLOCK_E, BLOCK_N])
for s in CORES: s.all = area(s.f, 0.0, s.L, .2, s.deep)
BLOCK_E = area(F1, 49.50, 58.75, 26.90, 40.0); BLOCK_N = area(F2, 49.40, 63.80, 26.80, 40.0)          # the rest of both eastern towers: lifts, and the way to the footbridge
def hollows(f, p, g, z0, z1, mat, **m):
    """a deck whose underside has the picture with the hollows, straight along the building"""
    q = X.P.get(p, {}).get('waffle'); k = len(q['v']) if q else 0; slab(X, p, g, z0, z1, mat, **m); q = X.P[p]['waffle']
    for i in range(k, len(q['v'])): q['uv'][i] = [round(v, 4) for v in f.ab(q['v'][i][0] + X.o[0], q['v'][i][1] + X.o[1])]
def decks():
    for n in range(1, 6):
        p = LEVEL(n); top = 'top_deck' if n == 5 else 'deck'; m = dict(top=top, bottom='waffle', side='frame'); HW, HE = holes(n, 'W'), holes(n, 'E')
        for f, a0, a1 in ((F1, 0.0, 3.8), (F1, 3.8, 24.6), (F1, 24.6, 130.0), (F2, -9.0, NB)):
            g = area(f, a0, a1, 0.0, SPL).intersection(REG[id(f)]).difference(HW); z = lambda E, N, d=0.0: wz(n, f, *f.ab(E, N)) + d; hollows(f, p, g, lambda E, N: z(E, N, -SLAB), z, top, **m)
        for f, a0, a1 in ((F1, 0.0, 130.0), (F2, -9.0, NB)):
            g = area(f, a0, a1, SPL, BW).intersection(REG[id(f)]).difference(HE); z = lambda E, N, d=0.0: ez(n, f.ab(E, N)[1]) + d; hollows(f, p, g, lambda E, N: z(E, N, -SLAB), z, top, **m)
        for s in OPENS(n): strip(p, s, OPEN_L, DZ(n), top)
        for s in DIVES:
            if n > 1: strip(p, s, DIVE_L, DZ(n), 'deck')
            if n == 5 and s is not S1: strip(p, s, HUMP_L, 0.0, top)
            elif n == 5: slab(X, p, region(s, 10.8, 14.75), lambda E, N: zw(F1.ab(E, N)[1]) - .14, lambda E, N: zw(F1.ab(E, N)[1]), top, **m)
        kerbs(n, p); split(n, p); fronts(n, p)
def kerbs(n, p):
    """a kerb along each side of every slope: 0.22 m over whichever is the higher"""
    def k(s, a, L, dz, b0, b1, other):
        for (u0, y0), (u1, y1) in zip(L, L[1:]):
            u0, u1 = max(u0, b0), min(u1, b1)
            if u1 - u0 < .05: continue
            c = lambda b: on(L, b) + dz; t0, t1 = (max(c(u), other(u)) + .22 for u in (u0, u1)); l0, l1 = (min(c(u), other(u)) - .17 for u in (u0, u1)); f = s[0]; w = .09
            X.hexa(p, 'kerb', [(*f.at(a - w, u1), l1), (*f.at(a + w, u1), l1), (*f.at(a + w, u0), l0), (*f.at(a - w, u0), l0)], [(*f.at(a - w, u1), t1), (*f.at(a + w, u1), t1), (*f.at(a + w, u0), t0), (*f.at(a - w, u0), t0)])
    def both(s): return [a for a in (s[1] - .08, s[2] + .08) if -5 < a < 108 or s[0] is F1 and a < 110]
    for s in OPENS(n):
        for a in both(s): k(s, a, OPEN_L, DZ(n), 10.9, SPL - .02, lambda b: zw(b) + DZ(n)); k(s, a, OPEN_L, DZ(n), SPL + .02, 21.0 if s is S6L and a > 70 else 22.1, lambda b: ez(n, b))
    for s in DIVES:
        for a in both(s):
            if n > 1: k(s, a, DIVE_L, DZ(n), SPL + .02, 20.7 if s is S1 and a < 27 else 21.9, lambda b: ez(n, b)); k(s, a, DIVE_L, DZ(n), 10.35, SPL - .02, lambda b: zw(b) + DZ(n - 1))
            if n == 5 and s is not S1: k(s, a, HUMP_L, 0.0, 10.9, 14.7, zw)
    if n > 1:          # between the two lanes of the wide one
        for b0, b1 in ((12.0, 15.0), (15.0, 20.4)): q = lambda h: [(*F2.at(54.85 + u, b), on(DIVE_L, b) + DZ(n) + h) for u, b in ((-.1, b1), (.1, b1), (.1, b0), (-.1, b0))]; X.hexa(p, 'kerb', q(-.12), q(.13))
STRETCH = lambda n: [(F1, 5.2, 25.37), (F1, 30.13, 50.82), (F1, 63.58, 109.12), (F2, 8.58, 49.27)] + {1: [(F2, 60.43, 65.42), (F2, 71.48, EX0 + .002)], 2: [(F2, 60.43, OVER[0]), (F2, OVER[0], 70.72), (F2, 77.18, NB - .3)]}.get(n, [(F2, 60.43, 70.72), (F2, 77.18, NB - .3)])
def split(n, p):
    """between the halves: a wall up to the west deck, and a rail on it"""
    for f, a0, a1 in STRETCH(n):
        L = [(a0, wz(n, f, a0, SPL))] + [(q, wz(n, f, q, SPL)) for q, _ in SOUTH_L if f is F1 and a0 < q < a1] + [(a1, wz(n, f, a1, SPL))]; X.along(p, 'frame', f, [(a, z + .12) for a, z in L], .5, SPL - .09, SPL + .09, skirt=zw(SPL) + DZ(2) - .26 if n == 2 and a0 == OVER[0] else ez(n, SPL) - .24)
        if a1 - a0 < 2: continue
        for up in (.55, 1.0): X.along(p, 'galvanised', f, [(a, z + up) for a, z in L], .06, SPL - .03, SPL + .03)
        m = max(1, round((a1 - a0) / 2.5))
        for i in range(m + 1): a = min(max(a0 + (a1 - a0) * i / m, a0 + .06), a1 - .06); X.box(p, 'galvanised', f, a - .035, a + .035, SPL - .034, SPL + .034, on(L, a) + .10, on(L, a) + .99)
    if n == 1:          # under the slopes that come down from E2: what lies behind is the ground floor on the Market Street side
        for s in DIVES: g = region(s, SPL - .09, SPL + .09); slab(X, p, g, ez(1, SPL) - .24, on(DIVE_L, SPL) + DZ(2) - .12, 'frame')
    if n == 5:          # the edges of the top west deck over the slopes that dive under it
        for s in DIVES:
            g = region(s, 14.55, 14.75); z = zw(14.7) if s is S1 else 83.895; slab(X, p, g, z - .16, z + .12, 'frame'); f = s[0]; a0, a1 = (q for q in (s[1], s[2])); a0 = max(a0, TB * 14.7 + .02) if f is F2 else a0; a1 = min(a1, LB - TB * 14.7 - .02) if f is F1 else a1
            rail(X, p, f, (a0, 14.65), (a1, 14.65), z + .10, 1.05 if s is S1 else .55)
def fronts(n, p):
    """low walls along the fronts, concrete, on the inside"""
    def w(f, a0, a1, b0, b1, z): X.box(p, 'frame', f, a0, a1, b0, b1, z - .24, z + 1.04)
    zt = zw(.2) + DZ(n); q = [(a, zt + on(SOUTH_L, a) + 1.04) for a in (4.9, 24.6, 113.55)]; X.along(p, 'frame', F1, q, 1.28, .13, .27); w(F2, .55, NB - .28, .13, .27, zt); zt = ez(n, BW)
    for a0, a1 in {1: ((.40, IN1 - LANE), (IN2 + LANE, 44.2)), 2: ((.40, 10.30), (23.50, 44.2))}.get(n, ((.40, 44.2),)) + ((58.8, LB - TB * BW),): w(F1, a0, a1, BW - .27, BW - .13, zt)
    w(F2, TB * BW, 49.35, BW - .27, BW - .13, zt); w(F2, 70.0, NB - .28, BW - .27, BW - .13, zt)
    w(F1, S0 + .13, S0 + .27, 5.45, SPL, wz(n, F1, 0, 12)); w(F1, S0 + .131, S0 + .271, SPL - .01, BW - .14, ez(n, 24))
    w(F2, NB - .27, NB - .13, .14, SPL - .1, zw(8) + DZ(n)); n > 1 and w(F2, NB - .271, NB - .131, SPL + .1, BW - .14, ez(n, 24))
    if n == 1: w(F2, NB - .271, NB - .131, 27.7, BW - .14, ez(n, 30))
    if n == 2:          # round the hole over the ways in
        z = ez(2, 26.5); X.box(p, 'frame', F1, 10.10, 23.70, 26.34, 26.49, z - .28, z + 1.04); [X.box(p, 'frame', F1, a - .08, a + .08, 26.32, BW - .14, z - .5, z + 1.041) for a in (10.20, 23.60)]
        a0, a1, b1 = OVER; z = ez(2, 17); X.box(p, 'frame', F2, a0 - .14, a0 + .01, SPL + .08, b1 + .13, z - .17, z + 1.0); X.box(p, 'frame', F2, a0, a1 - .02, b1 - .01, b1 + .131, z - .171, z + 1.001); X.box(p, 'frame', F2, a1 - .15, a1 - .01, SPL + .08, b1 + .12, z - .172, z + 1.9)
    if n == 5:          # a rail right across the top deck: in 2020 its south end was cut off
        for h in (1.15, 1.70): rail(X, p, F1, (30.27, .30), (30.27, SPL - .12), zw(8), h)
        rail(X, p, F1, (30.27, SPL + .12), (30.27, BW - .28), ze(24), 1.20); rail(X, p, F1, (25.22, SPL + .15), (25.22, 20.6), ze(18), 1.10)
MIDC = [(F1, a) for a in (5.15, 12.55, 20.1, 25.10, 30.50, 35.2, 42.75, 50.50, 57.55, 63.90, 70.5, 78.0, 85.6, 93.1, 100.7, 108.80)] + [(F2, a) for a in (8.90, 17.7, 25.3, 32.9, 40.5, 48.95, 60.75, 65.08, 79.38)]
def columns():
    G1 = [5.0 + 7.55 * k for k in range(15)]; G2 = [10.1 + 7.6 * k for k in range(10)]; c = lambda f, a, b0, b1, z0, z1, d=.22: X.box('columns', 'frame', f, a - d, a + d, b0, b1, z0, z1)
    for f, G in ((F1, G1), (F2, [2.5] + G2)):
        for a in G:
            f is F1 and (a < 5.2 or a > 113) or c(f, a, .30, .66, 68.9 if f is F2 and a > 60 else 69.0, zw(.5) + (on(SOUTH_L, a) if f is F1 else 0) - .05)
            if f is F1 and 44.0 < a < 59.0 or f is F2 and 49 < a < 70.2 or f is F2 and a < 3: continue
            c(f, a, BW - .66, BW - .30, (ez(3, 30) - .3) if f is F1 and 10.3 < a < 23.5 else 70.3, ez(5, BW) - .05)
    for f, a in MIDC: c(f, a, SPL - .29, SPL + .29, 70.0, (zw(SPL) + (on(SOUTH_L, a) if f is F1 else 0)) - .06, .20)
    for b in (6.9, 24.2): c(F1, S0 + .48, b - .2, b + .2, 70.2, (wz(5, F1, 0, b) if b < SPL else ez(5, b)) - .05, .18)          # at the two ends
    for b in (7.9, 24.0): c(F2, NB - .48, b - .2, b + .2, 70.3 if b > SPL else zw(8) + DZ(1) - .2, (zw(b) if b < SPL else ze(b)) - .05, .18)
    for b in (.62, 11.3, 16.45): c(F2, NB - .36, b - .2, b + .2, 68.9, zw(8) + DZ(1) - .1, .2)          # on the ground at the way out
    for a in (10.55, 16.9, 23.25): c(F1, a, 32.0, 32.4, 70.3, ez(3, 30) - .3, .2)          # between the ways in
def blocks():
    """the middle and far part of both eastern towers: a lobby open to the deck, two lifts, and the way to the footbridge"""
    for f, a0, a1, b0, zs, mid, br, side, low, far, out in ((F1, 49.45, 58.75, 26.90, EC, (50.10, 55.60), (55.75, 57.15, EC[2]), 1, 69.8, (44.25, 58.75), 33.85), (F2, 49.40, 63.85, 26.80, EC, (55.45, 63.45), (51.55, 53.15, EC[2] + 1.40), -1, 68.6, (49.40, 69.95), 33.75)):
        p, h = 'cores', 'roof_heads'; cutz = zs[-1] + 1.0; roof = 85.10
        def wall(u0, u1, v0, v1, z0=low, z1=roof - .1, mat='brick'): X.box(p, mat, f, u0, u1, v0, v1, z0, min(z1, cutz)); z1 > cutz and X.box(h, 'tower_metal', f, u0 + .008, u1 - .008, v0 + .008, v1 - .008, cutz - .05, z1)
        g0, g1 = br[0] - 1.35, br[1] + 1.35; g0, g1 = max(g0, a0 + .2), min(g1, a1 - .2); l0, l1 = (mid[0] + .35, g0 - .18) if side > 0 else (g1 + .18, mid[1] - .6)          # the passage to the bridge, and the lobby
        wall(a0 + .0, a1, out - .18, out, low, br[2] - .05); wall(a0 + .002, br[0], out - .179, out - .001, br[2] - .07, br[2] + 2.17); wall(br[1], a1 - .002, out - .179, out - .001, br[2] - .07, br[2] + 2.17); wall(a0, a1, out - .18, out, br[2] + 2.15)          # the outer wall, with the door to the bridge
        for a in (a0, a1 - .18): (f is F1 and a < 50) or (f is F2 and a > 63) or wall(a, a + .18, b0, out - .17)
        for a in (g0, g1): a0 + .25 < a < a1 - .25 and wall(a - .09, a + .09, b0 + .01, out - .17)
        wall(l0, l1, b0 + 3.2, b0 + 3.4, zs[0] - .2)          # the lifts' wall
        for a, b in ((a0 + .01, l0), (l1, g0 - .08)) if side > 0 else ((g1 + .08, l0), (l1, a1 - .01)): b - a > .12 and wall(a, b, b0 + .002, b0 + .18)
        for k, z in enumerate(zs):
            last = k == 4; q = h if last else p; up = (roof - .12 if last else zs[k + 1] - SLAB); floor = area(f, a0 + .02, a1 - .02, b0 - .05, out - .1); floor = floor.difference(area(f, g0 + .05, g1 - .05, b0 + 1.2, out + .1)) if f is F2 and k == 3 else floor; slab(X, p, floor, z - SLAB, z - .004, 'step', bottom='ceiling')
            X.box(q, 'tower_metal' if last else 'brick', f, l0 - .01, l1 + .01, b0 + .012, b0 + .17, z + 2.25, up + .05)          # over the lobby's wide opening
            for i in (0, 1):          # two lifts
                u = (l0 + l1) / 2 - 1.75 + 2.1 * i; v = b0 + 3.2; X.box(q, 'lift_steel', f, u - .12, u + 1.52, v - .06, v + .02, z + .003, z + 2.25); [X.box(q, 'lift_steel', f, u + w0, u + w1, v - .10, v - .04, z + .01, z + 2.1) for w0, w1 in ((.0, .695), (.705, 1.4))]; X.box(q, 'black', f, u + .4, u + 1.0, v - .08, v, z + 2.30, z + 2.45)
            lamp(X, q, f, (l0 + l1) / 2, b0 + 1.7, up, 1.5); plate(X, q, f, (l0 + l1) / 2, b0, 0, -1, z + 2.42, 1.7, .30, 'LIFTS E%d' % (k + 1), .17, 'sign_green')
            if k == 2:          # the way to the bridge: a door in the deck's wall
                d = (br[0] + br[1]) / 2; wall(g0, d - .62, b0 + .004, b0 + .18, z - .2, up + .1); wall(d + .62, g1, b0 + .004, b0 + .18, z - .2, up + .1); wall(d - .64, d + .64, b0 + .006, b0 + .178, z + 2.1, up + .1); [X.box(p, 'green', f, d + s * .60 - .03, d + s * .60 + .03, b0 - .03, b0 + .21, z + .003, z + 2.1) for s in (-1, 1)]; X.box(p, 'green', f, d - .6, d + .6, b0 - .02, b0 + .20, z + 2.03, z + 2.12); lamp(X, p, f, d, b0 + 4, up, 1.2, True); plate(X, p, f, d, b0, 0, -1, z + 2.36, 1.75, .24, 'TO THE SHOPS', .13, 'sign_green')
            else: wall(g0, g1, b0 + .004, b0 + .18, z - .2, up + .1)
        if f is F2:          # the northern bridge leaves half a storey higher than E3: eight steps in the passage
            z0, r, s0 = EC[2], .175, b0 + 1.4
            for i in range(8): X.box(p, 'step', f, g0 + .08, g1 - .08, s0 + .28 * i, out - .17, z0 - .1, z0 + r * (i + 1) - (.0 if i < 7 else .001)); X.up(p, 'nosing', f, [(g0 + .1, s0 + .28 * i + .005), (g1 - .1, s0 + .28 * i + .005), (g1 - .1, s0 + .28 * i + .05), (g0 + .1, s0 + .28 * i + .05)], z0 + r * (i + 1) - (.0 if i < 7 else .001))
        b = br; [X.box(p, 'green', f, a - .03, a + .03, out - .21, out + .03, b[2] - .02, b[2] + 2.16) for a in (b[0] + .02, b[1] - .02)]; X.box(h, 'frame', f, far[0] - .03, far[1] + .03, b0 - .03, out + .03, roof - .13, roof, dict(top='roof')); parapet(X, h, f, *far, b0, out, roof - .20, 85.54, 'tower_metal', coping='tower_strip')
        # the motor room: a pale glazed box with white bars
        m0, m1 = mid; c0, c1 = b0 + .15, out - .1; X.box(h, 'pale_glass', f, m0, m1, c0, c1, roof - .05, 89.05, dict(top='roof')); parapet(X, h, f, m0, m1, c0, c1, 88.95, 89.34, 'white_bar', out=.05, coping='white_bar')
        for u0, u1, put in ((m0, m1, lambda a, w, z0, z1, d: (X.box(h, 'white_bar', f, a - w, a + w, c0 - d, c0 + .01, z0, z1), X.box(h, 'white_bar', f, a - w, a + w, c1 - .01, c1 + d, z0, z1))), (c0, c1, lambda a, w, z0, z1, d: (X.box(h, 'white_bar', f, m0 - d, m0 + .01, a - w, a + w, z0, z1), X.box(h, 'white_bar', f, m1 - .01, m1 + d, a - w, a + w, z0, z1)))):
            k = round((u1 - u0) / 1.25); [put(u0 + (u1 - u0) * i / k, .035 if 0 < i < k else .06, roof - .04, 89.0, .034 if 0 < i < k else .045) for i in range(k + 1)]; [put((u0 + u1) / 2, (u1 - u0) / 2 + .04, z - .035, z + .035, .040) for z in (85.62, 87.30)]
    h = 'roof_heads'; parapet(X, h, F1, -.10, 4.95, -.20, 2.45, 84.95, 85.52, sides='aAb'); X.box(h, 'brick', F1, -.13, 4.98, 2.42, 5.46, 84.9, 89.17, dict(top='roof')); parapet(X, h, F1, -.10, 4.95, 2.45, 5.40, 89.0, 89.38, out=.055); parapet(X, h, F1, 113.60, 117.90, -.95, 5.10, 86.3, 87.43)          # the lift's motor room of the south-west tower, and its lift in the lobby
# ---------------------------------------------------------------- the ways in and out
def entrance():
    p = 'entrance'
    for a, st in ((IN1, ST1), (IN2, ST2)):
        e = ez(1, 23.4); L = sorted(soft(BW + .15, st, 23.4, e, 2.6)); W = Frame(*F1.at(a, 0.0), F1.s, -F1.c); wide = a == IN2; LE = [(MOUTH[0], on(L, MOUTH[0]))] + [q for q in L if q[0] > MOUTH[0]] if wide else L; X.along(p, 'deck', W, LE, .25, -LANE - .21, LANE + .21, dict(side='frame'), skirt=70.3)          # W: a runs east, b south
        for s in (-1, 1):
            T = [(23.45, e + .55), (26.0, e + .95), (BW - .3, st + 1.0)]; T = [(MOUTH[0], on(T, MOUTH[0]))] + T[2:] if wide and s < 0 else T; X.along(p, 'frame', W, T, .9, s * (LANE + .10) - .10, s * (LANE + .10) + .10, skirt=70.32)
        if wide:          # its mouth: the floor tips from the way in to E1, so that one can turn to the north
            t = lambda q: min(max((q - a - 1.0) / (MOUTH[1] - a - 1.0), 0.0), 1.0); z = lambda q, b: on(L, b) + t(q) ** 2 * (3 - 2 * t(q)) * (ez(1, b) - on(L, b)); sheet(p, F1, [a - LANE - .21, a - .5, a + 1.0, a + 2.0, a + 3.0, a + 4.0, a + 5.0, a + 6.0, MOUTH[1]], [23.4, 24.2, 25.1, 26.0, 26.7, MOUTH[0]], z, .30, 'deck', 'ceiling', 'frame'); X.along(p, 'frame', F1, [(a + LANE + .02, on(L, MOUTH[0]) + .95), (MOUTH[1] + .1, ez(1, 27.5) + .25)], .9, MOUTH[0] - .02, MOUTH[0] + .16, skirt=70.34)
        X.box(p, 'yellow', F1, a - 1.95, a + 1.95, 33.02, 33.10, st + 2.20, st + 2.32); [X.rod(p, 'dark_steel', (*F1.at(a + s * 1.7, 33.06), st + 2.28), (*F1.at(a + s * 1.7, 33.06), 76.2), .012, 4) for s in (-1, 1)]; X.write(p, 'black', (*F1.at(a - 1.45, 33.106), st + 2.26), dirn(F1, 1, 0), (0, 0, 1), .08, '2.1 M')
        def wedge(m, h0, w0, h1, w1, b0, b1): C = lambda w, h: [(*F1.at(a + s, b), st + h) for s, b in ((-w, b1), (w, b1), (w, b0), (-w, b0))]; X.hexa(p, m, C(w0, h0), C(w1, h1))
        wedge('white', 3.10, .075, 3.42, .075, 33.04, 33.07); wedge('white', 2.80, .012, 3.10, .24, 33.04, 33.07); [X.rod(p, 'dark_steel', (*F1.at(a + s, 33.055), st + 3.40), (*F1.at(a + s, 33.055), 76.2), .008, 4) for s in (-.05, .05)]          # a white arrow that points down, as in the photo
        wedge('black', 2.37, .225, 2.76, .010, 33.105, 33.115); wedge('yellow', 2.41, .155, 2.68, .008, 33.112, 33.122); [X.box(p, 'black', F1, a - .014, a + .014, 33.118, 33.129, st + h0, st + h1) for h0, h1 in ((2.475, 2.60), (2.43, 2.455))]
        # a ticket machine on an island beside the lane (the driver sits on the right, and drives west: so it stands north of him), and a barrier
        i0 = a + LANE - .02; X.box(p, 'kerb', F1, i0, i0 + .75, 34.6, 37.2, st - .15, st + .13); X.box(p, 'galvanised', F1, i0 + .2, i0 + .55, 35.9, 36.3, st + .10, st + 1.32); X.box(p, 'black', F1, i0 + .188, i0 + .212, 35.96, 36.24, st + .92, st + 1.22); X.box(p, 'sign_blue', F1, i0 + .19, i0 + .21, 35.96, 36.24, st + .72, st + .86)
        arm(p, F1, (i0 + .36, 34.95), (-1, 0), 3.9, st)
def arm(p, f, at, d, long, z):
    """a barrier; its arm is in two pieces, arms_up and arms_down: show one of them"""
    X.box(p, 'yellow', f, at[0] - .16, at[0] + .16, at[1] - .16, at[1] + .16, z + .10, z + 1.08); h = z + .95; o = (at[0] + d[1] * .2, at[1] - d[0] * .2)
    for q, e, g in (('arms_up', .45, 3.5), ('arms_down', long, 0.0)):
        a, b = (*f.at(*o), h), (*f.at(o[0] + d[0] * e, o[1] + d[1] * e), h + g); X.bar(q, 'white', a, b, .035, .09); [X.bar(q, 'red', tuple(a[i] + (b[i] - a[i]) * t for i in range(3)), tuple(a[i] + (b[i] - a[i]) * (t + .14) for i in range(3)), .052, .107) for t in (.25, .55, .85)]
def way_out():
    """from the north end of E1 along the front down to the ground, which there lies just under W1, and out at the north-west corner to the small road"""
    p = 'entrance'; L = EXIT_L[:2] + [(13.5, on(EXIT_L, 13.5))]; strip(p, (F2, EX0, NB - .02, 'exit'), L, 0.0, 'deck', .30); X.box(p, 'frame', F2, EX0 - .15, EX0 + .002, .15, SPL + .05, 68.9, zw(8) + DZ(1) - .10); X.box(p, 'frame', F2, EX0 - .14, NB - .02, .13, .30, 68.9, zw(1) + DZ(1) - .10)
    t = lambda a: min(max((a - FAN) / 4.7, 0.0), 1.0); z = lambda a, b: (1 - t(a) ** 2 * (3 - 2 * t(a))) * ez(1, b) + t(a) ** 2 * (3 - 2 * t(a)) * on(EXIT_L, b)          # the floor tips from E1 down to the lane by the north front
    y = lambda a, b: on(EXIT_L, b) + (z(a, 16.0) - on(EXIT_L, 16.0)) * (b - 13.5) / 2.5; sheet(p, F2, [EX0, 75.5, 76.2, NB - .02], [13.5, 14.75, 16.0], y, .30, 'deck', 'ceiling', 'frame'); sheet(p, F2, [FAN, 72.2, 72.9, 73.6, 74.3, 74.9, EX0, 75.5, 76.2, NB - .02], [16.0, 17.1, 18.2, 19.35, 20.5, 21.65, 22.8, 23.95, 25.1, 26.3, 27.6], z, .30, 'deck', 'ceiling', 'frame'); X.box(p, 'frame', F2, FAN - .03, EX0 + .003, SPL + .08, 16.06, 69.2, ez(1, 16) + .16)
    KL = [(b + .05, z) for b, z in EXIT_L[2:]] + [(31.5, ez(1, 31.5))]
    for (b0, z0), (b1, z1) in zip(KL, KL[1:]): X.hexa(p, 'kerb', [(*F2.at(a, b), z - .2) for a, b, z in ((EX1 - .02, b1, z1), (NB - .01, b1, z1), (NB - .01, b0, z0), (EX1 - .02, b0, z0))], [(*F2.at(a, b), z + .28) for a, b, z in ((EX1 - .02, b1, z1), (NB - .01, b1, z1), (NB - .01, b0, z0), (EX1 - .02, b0, z0))])
    st = on(EXIT_L, 13.6); X.box(p, 'kerb', F2, EX1 - .62, EX1 + .02, 12.2, 15.4, st - .1, st + .14); X.box(p, 'galvanised', F2, EX1 - .45, EX1 - .1, 14.3, 14.7, st + .10, st + 1.32); X.box(p, 'black', F2, EX1 - .462, EX1 - .438, 14.36, 14.64, st + .92, st + 1.22); X.box(p, 'sign_blue', F2, EX1 - .46, EX1 - .44, 14.36, 14.64, st + .72, st + .86); arm(p, F2, (EX1 - .28, 13.0), (-1, 0), 3.8, st)
    board(X, LEVEL(1), F2, EXM, 24.5, 0, -1, ez(2, 24) - .30, 'WAY OUT', high=.17); board(X, LEVEL(1), F2, 70.0, 24.0, 1, 0, ez(2, 24) - SLAB, '< WAY OUT', high=.17)
    [lamp(X, p, F2, EXM, b, zw(8) + DZ(1) - SLAB - .02 if b < SPL else ez(2, b) - SLAB, 1.5, True) for b in (3.5, 8.5, 13.5, 20.0, 25.0)]
def closed():
    """since 31 October 2023: boarding before the ways in, in the way out and on every door, all of it outside (the owner's words, 1 January 2027: "close the barriers and have the boarding on the outside").  The council had it hoarded off in November 2023; how it looks I found nowhere: bare plywood, weathered, is my choice"""
    p = 'closed'; ply = random.Random(2023)
    def boarding(f, P, foot, out, high=2.44, gate=None, roof=None):
        """sheets of plywood, 1.22 x 2.44 m, side by side along the line P [(a, b)] in frame f, their outer faces towards 'out' (1: on the right as one walks along P); foot(a, b): the ground.  A batten on every joint, a rail on top, posts and two rails behind.  gate: (from, to) in metres along P: two leaves on hinges.  roof: the boards go up to this height instead"""
        d = 0.0
        for (a0, b0), (a1, b1) in zip(P, P[1:]):
            L = math.hypot(a1 - a0, b1 - b0); u, v = (a1 - a0) / L, (b1 - b0) / L; m = (v * out, -u * out); W = Frame(*f.at(a0, b0), *dirn(f, u, v)[:2]); s = 1 if (W.ab(*f.at(a0 + m[0], b0 + m[1]))[1] > 0) else -1; z = lambda x, _=0, a0=a0, b0=b0, u=u, v=v: foot(a0 + u * x, b0 + v * x); n = max(1, round(L / 1.22)); w = L / n          # W: along the boards; s: which side is out
            up = lambda x, h: z(x) + h if h < high - .2 else (roof or z(x) + high) + h - high; B = lambda mat, x0, x1, y0, y1, h0, h1: X.box(p, mat, W, x0, x1, *sorted((s * y0, s * y1)), lambda x, y: up(x, h0), lambda x, y: up(x, h1))
            for i in range(n):
                B('ply' if ply.random() < .6 else 'ply_dark', i * w + .003, (i + 1) * w - .003, 0.0, .018, -.35, high)
                if i: B('ply_dark', i * w - .035, i * w + .035, .018, .036, -.30, high - .02)
                if i % 2 == 0: B('wood', i * w - .05 if i else 0.0, i * w + .05 if i else .10, -.13, -.03, -.35, high - .05)
            B('wood', 0.0, L, -.03, 0.0, .45, .55); B('wood', .004, L - .004, -.03, 0.0, 1.95, 2.05); B('wood', -.049, L + .049, -.05, .05, high - .01, high + .035)
            if gate and d <= gate[0] < d + L:
                g0, g1 = gate[0] - d, gate[1] - d; c = (g0 + g1) / 2; [B('wood', x - .05, x + .05, .018, .045, .10, high - .08) for x in (g0 + .06, c - .06, c + .06, g1 - .06)]; [B('dark_steel', *sorted((x, x + e * .45)), .045, .055, h - .03, h + .03) for x, e in ((g0, 1), (g1, -1)) for h in (.45, 1.95)]; B('dark_steel', c - .16, c + .16, .045, .058, 1.06, 1.12); B('galvanised', c - .035, c + .035, .058, .085, .97, 1.06)
                x0, x1 = g0 - 1.65, g0 - .35; B('white', x0, x1, .034, .046, 1.25, 1.95); r = dirn(W, float(s), 0); mid = (x0 + x1) / 2
                for t, h, q in (('CAR PARK', 1.68, .17), ('CLOSED', 1.40, .17)): X.write(p, 'black', (*W.at(mid, s * (.046 + PAINT)), z(mid) + h + q / 2), r, (0, 0, 1), q, t)
            d += L
    st = lambda a, b: on([(9.0, 72.20), (IN1, ST1), (IN2, ST2), (26.0, 71.68)], a)
    boarding(F1, [(9.35, BW + .12), (9.35, 37.7), (24.75, 37.7), (24.75, BW + .12)], st, -1, gate=(37.7 - BW - .12 + 6.1, 37.7 - BW - .12 + 10.98))          # round the arch, as far as the kerb of The Ring
    boarding(F2, [(NB + .10, .02), (NB + .10, 16.02)], lambda a, b: on(EXIT_L, b) - .02, 1, roof=zw(8) + DZ(1) - .42)          # before the way out, its whole width; the small road stays free for the houses
    for s in CORES: g, u0, u1 = s.front; X.box(p, 'ply', s.f, u0 - .1, u1 + .1, .06, .09, g, g + 2.15); [X.box(p, 'wood', s.f, u0 - .1, u1 + .1, .09, .11, g + h, g + h + .10) for h in (.35, 1.70)]
    for f, a0, a1, z in ((F1, 55.75, 57.15, EC[2]), (F2, 51.55, 53.15, EC[2] + 1.4)): X.box(p, 'ply', f, a0 - .1, a1 + .1, 34.02, 34.05, z, z + 2.2); [X.box(p, 'wood', f, a0 - .1, a1 + .1, 34.05, 34.07, z + h, z + h + .10) for h in (.35, 1.70)]          # both doors to the footbridges

# ---------------------------------------------------------------- outside, the side to The Ring (job 48)
GRID = {id(F1): (5.0, 7.55), id(F2): (10.1, 7.6)}
def turns(f, a0, a1):
    """[from, to, brick?] along this front: of every 7.6 m two thirds a brick panel, the last third a white tray; what would be narrower than 0.6 m goes to its neighbour"""
    g, s = GRID[id(f)]; C = sorted({a0, a1} | {g + s * (k + d) for k in range(-3, 20) for d in (0, 2 / 3) if a0 + .6 < g + s * (k + d) < a1 - .6}); return [(u, v, ((u + v) / 2 - g) % s < s * 2 / 3) for u, v in zip(C, C[1:])]
def to_the_ring(p, n, f, a0, a1, z, high):
    """one storey's wall on this side, z: the floor behind it, high: its top over the floor"""
    box = lambda mat, u, v, d0, d1, h0, h1: X.box(p, mat, f, u, v, BW + d0, BW + d1, z + h0, z + h1)
    if n == 1:          # the street floor: a low brick wall (on a dark plinth, see outside()), above it black boards up to the next deck
        box('brick', a0, a1, -.13, .06, -.30, high); m = max(1, round((a1 - a0) / 2.44)); [box('board_black', a0 + (a1 - a0) * i / m + .006, a0 + (a1 - a0) * (i + 1) / m - .006, -.06, -.02, high - .02, 2.8 - .28) for i in range(m)]; return
    for u, v, brick in turns(f, a0, a1):
        if brick: box('brick', u, v, -.13, .06, -.30, high - .07); box('coping_green', u - .006, v + .006, -.34, .10, high - .08, high)
        else:
            box('white_tray', u + .01, v - .01, -.12, .30, -.30, -.17); box('white_tray', u + .01, v - .01, .22, .30, -.18, .36); [box('white_tray', q - .035, q + .035, -.10, .29, -.18, .355) for q in (u + .05, v - .05)]
            box('bars', u + .05, v - .05, .03, .05, -.16, 2.8 - .31 if n < 5 else high - .03); n == 5 and box('black', u, v, -.02, .09, high - .055, high - .007)
def fins(p):
    """tall sheets of green metal that hang outside over four decks, one before every 7.6 m, leaning by turns to one side and the other"""
    L = [(F1, 65.4 + 7.55 * k) for k in range(7)] + [(F2, 10.1 + 7.6 * k) for k in range(6)]; z0, z1, b0, b1, w = 73.46, 83.62, BW + .20, BW + 1.45, .012
    for i, (f, a) in enumerate(L):
        lean = -.30 if i % 2 else .30; at = lambda z: a + lean * (2 * (z - z0) / (z1 - z0) - 1); C = lambda z: [(*f.at(at(z) + d, b), z) for d, b in ((-w, b1), (w, b1), (w, b0), (-w, b0))]; X.hexa(p, 'fin', C(z0), C(z1))
        for n in range(2, 6): z = ez(n, BW) - .15; [X.bar(p, 'dark_steel', (*f.at(at(z + h), BW - .02), z + h), (*f.at(at(z + h), b1 - .05), z + h), .05, .05) for h in (0.0,)]
def towers(p):
    """the two eastern stair towers: brick up to 3.2 m over the street, above it smooth metal sheets 3 cm before the wall, with a joint every 1.5 m, darker strips, and four small windows one above another"""
    for f, a0, a1, out, street, door, strips, win in ((F1, 44.25, 58.75, 33.85, 70.87, (55.70, 57.20, EC[2] - .06, EC[2] + 2.21), (50.25, 53.25), 47.25), (F2, 49.40, 69.95, 33.75, 69.58, (51.50, 53.20, EC[2] + 1.34, EC[2] + 3.61), (54.80, 59.30, 63.80), 67.55)):
        zb = street + 3.2; zt = 84.94; east = lambda mat, u, v, h0, h1, d=.03: X.box(p, mat, f, u, v, out - .03 if d == .03 else out + .01, out + d, h0, h1); d0, d1, e0, e1 = door
        east('tower_metal', a0 - .03, d0, zb, zt); east('tower_metal', d1, a1 + .03, zb, zt); east('tower_metal', d0 - .01, d1 + .01, zb, e0); east('tower_metal', d0 - .01, d1 + .01, e1, zt)          # round the door to the footbridge
        for s, q in ((-1, a0), (1, a1)): X.box(p, 'tower_metal', f, min(q, q + s * .03), max(q, q + s * .03), BW + .11, out + .029, zb, zt - .001)          # its two narrow sides
        u = a0 + 1.5
        while u < a1 - .5:
            for h0, h1 in (((zb, e0 - .008), (e1 + .008, zt - .008)) if d0 < u < d1 else ((zb, zt - .008),)): any(s < u < s + .75 for s in strips) or east('tower_strip', u - .0125, u + .0125, h0, h1, .0355)
            u += 1.5
        for s in strips: east('tower_strip', s, s + .75, zb, zt - .008, .036)
        for z in (75.9, 78.7, 81.5, 84.1): east('tower_window', win - .32, win + .32, z - .48, z + .48, .043)
        east('tower_strip', a0 - .042, a1 + .042, zb - .05, zb + .03, .05)          # where the metal begins

# ---------------------------------------------------------------- outside
def outside():
    p = 'outside'; top = 1.15
    def band(f, a0, a1, side, z, high=top, low=.06, c=True):
        """one storey's band: brick from just under the deck to the top of the low wall, a coping, the white edge below; side: -1 west, 1 east ('b' grows outwards), or 'S', 'N'"""
        def bx(mat, d0, d1, h0, h1, e=0.0):          # d: outwards from the front's line
            if side == -1: X.box(p, mat, f, a0 - e, a1 + e, -d1, -d0, z + h0, z + h1)
            elif side == 1: X.box(p, mat, f, a0 - e, a1 + e, BW + d0, BW + d1, z + h0, z + h1)
            elif side == 'S': X.box(p, mat, f, S0 - d1, S0 - d0, a0 - e, a1 + e, z + h0, z + h1)
            else: X.box(p, mat, f, NB + d0, NB + d1, a0 - e, a1 + e, z + h0, z + h1)
        bx('brick', -.13, .06, -low, high - .07); bx('coping', -.34, .10, high - .08, high, .006); bx('white_edge', -.10, .13, -low - .24, -low + .01, .012)
    def gap(f, a0, a1, side, z0, z1):
        """upright bars before the dark gap over a band"""
        n = max(1, round((a1 - a0) / 7.6))
        for i in range(n):
            u0, u1 = a0 + (a1 - a0) * i / n + .03, a0 + (a1 - a0) * (i + 1) / n - .03; q = (.015, .035)
            if side == -1: X.box(p, 'grille', f, u0, u1, q[0], q[1], z0, z1)
            elif side == 1: X.box(p, 'grille', f, u0, u1, BW - q[1], BW - q[0], z0, z1)
            elif side == 'S': X.box(p, 'grille', f, S0 + q[0], S0 + q[1], u0, u1, z0, z1)
            else: X.box(p, 'grille', f, NB - q[1], NB - q[0], u0, u1, z0, z1)
    runs_w = [(F1, 4.9, 12.3, -.90), (F1, 12.3, 19.2, -.45), (F1, 19.2, 113.62, 0.0), (F2, .95, NB + .06, 0.0)]; BEN = LB - TB * BW; BEM = TB * BW
    for n in range(1, 6):
        w, e = zw(0) + DZ(n), ez(n, BW); up = 2.8 - .06 - .24
        for f, a0, a1, d in runs_w:
            lowd = .06 if d == 0 else .58; z = w + (d if d else 0.0); band(f, a0, a1, -1, z, top, lowd); n < 5 and gap(f, a0, a1, -1, z - 2.8 * 0 + top, z + 2.8 - lowd - .24)
        for f, a0, a1, high in ((F1, S0 - .06, 10.25, 1.62), (F1, 23.45, 28.0, 1.62), (F1, 28.0, 44.242, top), (F1, 58.758, BEN, top), (F2, BEM, 49.392, top), (F2, 69.958, NB + .06, top)) + (((F1, 10.25, 23.45, 1.62),) if n > 3 else ()): to_the_ring(p, n, f, a0, a1, e, high)
        band(F1, 5.35, BW - .11, 'S', ez(n, 20), 1.65); n < 5 and gap(F1, 5.42, BW - .14, 'S', ez(n, 20) + 1.65, ez(n, 20) + 2.5)
        band(F2, .11, SPL, 'N', zw(4) + DZ(n)); n < 5 and gap(F2, .14, SPL, 'N', zw(4) + DZ(n) + top, zw(4) + DZ(n) + 2.5); band(F2, SPL + .01, BW - .11, 'N', ez(n, 26)); n < 5 and gap(F2, SPL + .01, BW - .14, 'N', ez(n, 26) + top, ez(n, 26) + 2.5)
    # the ground floor on the Market Street side: units with shutters between brick piers; brick below everything else
    wl = zw(0) + DZ(1) - .29; el = ez(1, BW) - .29
    for f, L, g in ((F1, [41.2] + [50.3 + 7.55 * k for k in range(9)] + [113.55], lambda a: on([(41, 69.5), (72, 68.85), (100, 68.2), (117, 68.1)], a)), (F2, [1.0] + [10.1 + 7.6 * k for k in range(9)] + [NB - .0], lambda a: on([(0, 68.1), (53, 68.1), (55, 69.5), (80, 69.35)], a))):
        for i, (a0, a1) in enumerate(zip(L, L[1:])):
            lo = min(g(a0), g(a1)) - 1.2; zg = max(g(a0), g(a1)); hi = zg + min(2.75, wl - zg - .30); X.box(p, 'brick', f, a0 - .28, a0 + .28, -.02, .34, lo, wl + .02); w = a1 - a0 - .56; big = i % 3 != 1; s0, s1 = a0 + .28 + w * (.06 if big else .3), a0 + .28 + w * (.94 if big else .7); X.box(p, 'brick', f, a0 + .27, a1 - .27, .04, .26, hi, wl + .02); X.box(p, 'brick', f, a0 + .27, s0, .04, .26, lo, hi + .02); X.box(p, 'brick', f, s1, a1 - .27, .04, .26, lo, hi + .02); X.box(p, 'shutter' if big else 'dark', f, s0 - .02, s1 + .02, .10, .16, lo + .1, hi + .03); big and X.box(p, 'dark_steel', f, s0, s1, .02, .10, hi - .30, hi - .01)
        X.box(p, 'brick', f, L[-1] - .28, L[-1] + .025, -.02, .34, lo, wl + .02)
    X.along(p, 'brick', F1, [(4.9, wl - 1.41), (12.3, wl - 1.41), (12.31, wl - .96), (19.2, wl - .96), (19.21, wl + .02), (41.0, wl + .02)], .5, .02, .24, skirt=68.6)
    for f, a0, a1, z0 in ((F1, 22.9, 44.27, 70.0), (F1, 58.73, BEN - .02, 68.7), (F2, BEM + .02, 49.42, 68.6), (F2, 69.93, NB + .02, 69.0)): X.box(p, 'brick_dark', f, a0, a1, BW - .22, BW + .09, z0 - 1.0, el + .035)
    fins(p); towers(p)
    X.box(p, 'brick', F1, S0 - .02, S0 + .22, 5.38, BW - .2, 69.2, ez(1, 20) - .27); X.box(p, 'brick', F2, NB - .25, NB + .018, 17.6, BW - .2, 68.5, lambda a, b: min(ez(1, 26) - .27, on(EXIT_L, b) + .02))
    X.box(p, 'brick', F1, 15.72, 18.08, BW - .25, BW + .05, 71.3, 76.35); [X.box(p, 'brick', F1, a0, a1, BW - .25, BW + .05, 71.3, 76.35) for a0, a1 in ((10.25, IN1 - LANE - .12), (IN2 + LANE + .12, 23.47))]
    # the green arch: a deep fascia, high at its south end and low at the north one, on thick pillars
    C = lambda b0, b1, z0, z1, a0=10.25, a1=23.45: ([(*F1.at(a0, b1), z0), (*F1.at(a1, b1), z1), (*F1.at(a1, b0), z1), (*F1.at(a0, b0), z0)], [(*F1.at(a0, b1), 78.25), (*F1.at(a1, b1), 78.25), (*F1.at(a1, b0), 78.25), (*F1.at(a0, b0), 78.25)])
    X.hexa(p, 'arch', *C(BW + .07, BW + 1.38, 77.05, 75.95)); X.hexa(p, 'arch', [(*F1.at(a, b), z) for a, b, z in ((10.15, BW + 1.50, 76.75), (23.55, BW + 1.50, 75.60), (23.55, BW + 1.36, 75.60), (10.15, BW + 1.36, 76.75))], [(*F1.at(a, b), 77.70 if a < 12 else 77.45) for a, b in ((10.15, BW + 1.50), (23.55, BW + 1.50), (23.55, BW + 1.36), (10.15, BW + 1.36))])
    for a, z in ((10.55, 76.95), (16.90, 76.45), (23.15, 75.95)): X.box(p, 'arch', F1, a - .30, a + .30, BW + .55, BW + 1.15, 71.2, z + .12)
    g = Frame(*F1.at(0, 0), F1.c, F1.s); X.write(p, 'white', (*F1.at(16.85, BW + 1.506), 76.98), dirn(F1, 1, 0), (0, 0, 1), .60, 'HIGH STREET', bold=.14)
    for a, s, z in ((10.55, .62, 74.6), (23.15, .62, 74.6), (16.90, .42, 74.3)): plate(X, p, F1, a, BW + 1.15, 0, 1, z, s, s, 'P', s * .62)

# ---------------------------------------------------------------- bays, arrows, lamps, signs
B = Bays(X); AW, AE = 7.95, 24.15; P1, P2 = 7.55 / 3, 7.60 / 3
def bays():
    def row(n, half, f, nose, tail, i0, i1, out=()):
        p = LEVEL(n); a0, w = (5.0, P1) if f is F1 else (2.5, P2); d = 1 if tail > nose else -1; z = (lambda a, b: wz(n, f, a, b)) if half == 'W' else (lambda a, b: ez(n, b)); free = [i for i in range(i0, i1 + 1) if i not in out]
        for i in range(i0, i1 + 2):
            if i in free or i - 1 in free: X.line(p, 'line', f, (a0 + i * w, nose + d * .30), (a0 + i * w, tail), .10, z)
        for i in free:
            a, b = a0 + (i + .5) * w, (nose + tail) / 2; EE, NN = f.at(a, b); s = z(a + .5, b) - z(a - .5, b); B.L.append(dict(E=round(EE, 2), N=round(NN, 2), z=round(z(a, b), 3), heading=round(f.heading(0, -d), 1), roll=round(-math.degrees(math.atan(s)) * d, 2), deck=n, blue=n in (1, 2) and half == 'E' and f is F2 and i in (15, 16, 17) and tail < nose))
            if B.L[-1]['blue']: X.up(p, 'line_blue', f, [(a - .5, tail - d * 1.0), (a + .5, tail - d * 1.0), (a + .5, tail - d * 2.0), (a - .5, tail - d * 2.0)], z)
    NW, TW, NMW, TMW, NME, TME, NE, TE = .44, 5.24, 15.60, 10.80, 16.48, 21.28, 32.10, 27.30
    for n in range(1, 6):
        p = LEVEL(n); south = n in (3, 4)          # bays on the south end only where nobody has to hurry past
        row(n, 'W', F1, NW, TW, 11, 41); row(n, 'W', F2, NW, TW, 0, 29 if n > 1 else 25)
        row(n, 'W', F1, NMW, TMW, 11, 17); row(n, 'W', F1, NMW, TMW, 24, 40); row(n, 'W', F2, NMW, TMW, 3, 17); row(n, 'W', F2, NMW, TMW, 23, 25 if n > 1 else 23)
        row(n, 'E', F1, NME, TME, 11, 17); row(n, 'E', F1, NME, TME, 24, 40); row(n, 'E', F2, NME, TME, 3, 17); row(n, 'E', F2, NME, TME, 23, 25 if n > 2 else 23)
        row(n, 'E', F1, NE, TE, 11, 14); row(n, 'E', F1, NE, TE, 22, 41); row(n, 'E', F2, NE, TE, 1, 17); row(n, 'E', F2, NE, TE, 27, 29)
        if south: row(n, 'E', F1, NE, TE, 1, 9); row(n, 'E', F1, NME, TME, 1, 6)
        arw = lambda f, a, b, da, db: X.arrow(p, 'line', f, a, b, da, db, lambda u, v: wz(n, f, u, v) if v < SPL else ez(n, v))
        for a in (36.0, 48.0, 66.0, 82.0, 98.0): arw(F1, a, AW, 1, 0); arw(F1, a + 4, AE, 1 if n == 1 else -1, 0)
        for a in (12.0, 26.0, 40.0, 64.0): arw(F2, a, AW, 1, 0); arw(F2, a + 3, AE if a < 45 else 23.6, 1 if n == 1 else -1, 0)
        arw(F1, 3.0, 20.0, 0, -1); arw(F1, 14.0, AW, 1, 0); n != 2 and arw(F1, 17.0, 23.0 if n == 1 else AE, 1 if n == 1 else -1, 0); n == 2 and arw(F1, 17.0, 23.4, -1, 0)
        for s, d in [(S2, -1)] + [(OPENS(n)[1], 1)]: m = (s[1] + s[2]) / 2; X.arrow(p, 'line', s[0], m, 16.4, 0, d, lambda u, v: on(OPEN_L, v) + DZ(n), long=2.2)
        if n > 1:
            for s, m, d in ((S1, 27.75, 1), (S3, 60.6, 1), (S4A, 112.2, 1), (S4B, 5.1, -1), (S5, 52.1, 1), (S5, 57.6, -1)): X.arrow(p, 'line', s[0], m, 17.6, 0, d, lambda u, v: on(DIVE_L, v) + DZ(n), long=2.2)
        # which deck this is, on the columns in the middle
        for f, a in MIDC:
            if (f is F1 and a in (12.55, 35.2, 78.0, 93.1) or f is F2 and a in (17.7, 32.9)) and n < 5: plate(X, p, f, a, SPL - .29, 0, -1, wz(n, f, a, SPL) + 1.72, .62, .46, 'W%d' % n, .30); plate(X, p, f, a, SPL + .29, 0, 1, ez(n, SPL) + 1.72, .62, .46, 'E%d' % n, .30)
        if n == 5:
            for f, a in ((F1, 12.55), (F1, 42.75), (F1, 78.0), (F1, 100.7), (F2, 25.3), (F2, 65.25)):          # lamps on posts
                z = wz(5, f, a, SPL); X.rod(p, 'galvanised', (*f.at(a, SPL), z + .05), (*f.at(a, SPL), z + 5.0), .06); X.bar(p, 'galvanised', (*f.at(a, SPL - .75), z + 5.0), (*f.at(a, SPL + .75), z + 5.0), .06, .06)
                for s in (-1, 1): b = SPL + s * .95; X.box(p, 'lamp_body', f, a - .13, a + .13, b - .28, b + .28, z + 4.965, z + 5.075); X.face(p, 'lamp', [(*f.at(a + u, b + v), z + 4.957) for u, v in ((-.11, -.25), (.11, -.25), (.11, .25), (-.11, .25))]); plate(X, p, f, a, SPL + s * .07, 0, s, z + 1.9, .62, .46, 'W5' if s < 0 else 'E5', .30)
            continue
        uw, ue = lambda f, a: wz(n + 1, f, a, 8) - SLAB, lambda b: ez(n + 1, b) - SLAB; in_ = lambda f, a: any(s[0] is f and s[1] - 1 < a < s[2] + 1 for s in DIVES + OPENS(n + 1) + ([S6L] if n == 1 else []))
        for f, a0, m, w in ((F1, 3.1, 15, 7.55), (F2, 4.4, 10, 7.60)):
            for i in range(m):
                a = a0 + w * i
                if f is F1 and a > 108: continue
                f is F1 and a < 6 or lamp(X, p, f, a, 3.2, uw(f, a) + .025, 1.5); in_(f, a) or lamp(X, p, f, a + 3.75 * (not in_(f, a + 3.75)) * (i % 2), 12.8, uw(f, a + 3.75 * (not in_(f, a + 3.75)) * (i % 2)) - .05, 1.5)
                if f is F2 and a < TB * 30 + 1: continue
                in_(f, a) or lamp(X, p, f, a, 18.6, ue(18.6), 1.5); (f is F1 and 43 < a < 60 or f is F2 and 48 < a < 71 or n == 1 and f is F1 and 9 < a < 24.5) or lamp(X, p, f, a + 1.0, 29.6, ue(29.6), 1.5)
        ub, eb = lambda f, a: wz(n + 1, f, a, 8) - SLAB, ez(n + 1, 24) - SLAB
        for f, a, b, d, t, c in ((F1, 20.1, AW, 1, 'UP >' if n < 4 else '', 'sign_blue'), (F1, 46.5, AW, 1, 'WAY OUT ^', 'sign_blue'), (F2, 40.5, AW, 1, 'WAY OUT ^', 'sign_blue'), (F1, 100.0, AW, 1, '< STAIRS', 'sign_green')):
            i = round((a - (1.2 if f is F1 else 2.5)) / (3.775 if f is F1 else 3.8)); a = (1.2 if f is F1 else 2.5) + (3.775 if f is F1 else 3.8) * i; t and board(X, p, f, a - d * .135, b, d, 0, ub(f, a) + .235, t, c, .15)
        for f, a, d, t, c in ((F1, 69.1, -1, '< LIFTS', 'sign_green'), (F2, 44.3, 1 if n == 1 else -1, 'WAY OUT ^' if n == 1 else 'WAY OUT >', 'sign_blue'), (F1, 38.9, 1 if n == 1 else -1, 'WAY OUT ^' if n == 1 else '', 'sign_blue')):
            i = round((a - (1.2 if f is F1 else 2.5)) / (3.775 if f is F1 else 3.8)); a = (1.2 if f is F1 else 2.5) + (3.775 if f is F1 else 3.8) * i; t and board(X, p, f, a - d * .135, AE - (.6 if f is F2 else 0), d, 0, eb + .235, t, c, .15)
decks(); columns(); [s.build() for s in CORES]; blocks(); entrance(); way_out(); closed(); bays(); outside()

def routes():
    """the way of a car's back axle.  One: in by the south lane, up the south end to W4, north, up to the top deck, round it, down at the north end and out.  Two: in by the north lane, along E1 and out.  And the ways on foot"""
    at = lambda f, *p: [f.at(*c) for c in p]; R = 5.0; AL = 3.0
    a = at(F1, (IN1, 40.0), (IN1, 20.0), (AL, 20.0), (AL, AW))
    for n in range(3): a += at(F1, (27.75, AW)) + [(*F1.at(27.75, 23.9), 4.7)] + at(F1, (AL, 23.9), (AL, AW))          # three times round, up to W4
    bend = lambda b: F1.at(LB - TB * b, b); N6, N5 = 73.95, 57.6
    a += at(F1, (112.2, AW), (112.2, AE), (54.15, AE), (54.15, AW)) + [bend(AW)] + at(F2, (N6, AW), (N6, AE))
    for n in range(4): a += at(F2, (N5, AE), (N5, AW)) + (at(F2, (N6, AW), (N6, AE)) if n < 3 else at(F2, (EXM - 8.7, AW)) + [(*F2.at(EXM - 8.7, 23.3), 4.34), (*F2.at(EXM, 23.3), 4.34)] + at(F2, (EXM, 4.0), (NB + 7.2, 4.0)))
    b = at(F1, (IN2, 40.0)) + [(*F1.at(IN2, AE), 4.4)] + [bend(AE)] + [(*F2.at(EXM, 23.9), 4.34)] + at(F2, (EXM, 4.0), (NB + 7.2, 4.0)); return way(a, R), way(b, R), [w for s in CORES for w in s.ways()]
if __name__ == '__main__':
    feet(X, [q.at(a, b) for q, a, b in ((F1, .43, .33), (F1, LB, .33), (F2, NB - .14, .33), (F2, NB - .14, BW - .33), (F1, LB - TB * BW, BW - .33), (F1, .43, BW - .33))], os.path.join(HERE, '..', 'in', 'ground_high_street.csv.gz'), 'brick_dark'); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'high_street_r2.json.gz')); used = {m for q in X.P.values() for m in q}; MORE = dict(waffle=dict(picture='pictures/waffle_colour.jpg', normal='pictures/waffle_normal.jpg', tile_m=.90), fin=dict(mask='pictures/fin_mask.png', tile_m=.10)); json.dump([dict(m, **MORE.get(m['name'], {})) for m in materials(used)], open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); q = random.Random(38); L = [dict(p, take=round(q.random(), 3)) for p in B.L]; n = [sum(p['deck'] == k for p in L) for k in range(1, 6)]
    share = {'8': [.55, .30, .10, .03, .01], '11': [.92, .85, .60, .25, .08], '14': [.90, .80, .55, .20, .07], '18': [.40, .18, .08, .03, .01], '22': [.10, .02, .01, .0, .0]}
    json.dump(dict(what='A place is taken at an hour if its number "take" is below the share of its deck at that hour.  deck 1 to 5: both halves of a storey, the west one 1.4 m higher.  The shares are my own guess: council staff and shoppers fill the lower decks first (nobody has published counts).  heading: compass, the car stands nose in; E, N the middle of the bay; z the floor there; roll: degrees, the right side up (only at the south end).  The closed car park has none.', bays=n, share=share, taken={h: sum(p['take'] < s[p['deck'] - 1] for p in L) for h, s in share.items()}, places=L), open(os.path.join(HERE, 'cars.json'), 'w'), indent=0)
    car, two, foot_ = routes(); r = lambda w: [[round(float(v), 3) for v in p] for p in w]; json.dump(dict(car={'in by the south lane, up to the top, round it, down and out at the north end': [r(car), ST1], 'in by the north lane, along E1 and out': [r(two), ST2]}, foot=foot_), open(os.path.join(HERE, 'routes.json'), 'w')); C = lambda f, a, b: [round(v, 2) for v in f.at(a, b)]
    op = [('way in from The Ring, south lane, under the arch', C(F1, IN1 - LANE, BW), C(F1, IN1 + LANE, BW), [ST1, 76.3]), ('way in from The Ring, north lane, under the arch', C(F1, IN2 - LANE, BW), C(F1, IN2 + LANE, BW), [ST2, 76.3]), ('way out at the north end to the small road, at ground level', C(F2, NB, 1.2), C(F2, NB, 10.9), [69.4, 72.1])] + [('door of the stair tower ' + s.name, C(s.f, s.front[1], .2), C(s.f, s.front[2], .2), [s.front[0], round(s.front[0] + 2.1, 2)]) for s in CORES] + [('door to the southern footbridge', C(F1, 55.75, 33.9), C(F1, 57.15, 33.9), [EC[2], round(EC[2] + 2.15, 2)]), ('door to the northern footbridge', C(F2, 51.55, 33.9), C(F2, 53.15, 33.9), [round(EC[2] + 1.4, 2), round(EC[2] + 3.55, 2)])]
    json.dump(dict(what='How it meets the ground, the streets and the footbridges.  The outside that stands in the game goes: the piece "outside" takes its place, and nothing has to be cut open.  E, N; z in metres', credit=CREDIT, openings=[dict(zip(('what', 'from', 'to', 'z'), v)) for v in op],
        ground=[dict(what='inside the whole outline the ground has to lie at 70.6 m or lower, or it comes up through the lowest floor in the south part (the survey\'s ground is up to 72.7 m there)', outline=[C(F1, .4, .3), C(F1, LB, .3), C(F2, NB - .1, .3), C(F2, NB - .1, BW - .3), C(F1, LB - TB * BW, BW - .3), C(F1, .4, BW - .3)], z=70.6),
                dict(what='under the way out at 69.1 m or lower (the floor there: 69.43 to 70.9 m; the small road before it lies at 69.3 to 69.5 m)', outline=[C(F2, EX0, .3), C(F2, NB - .1, .3), C(F2, NB - .1, 27.0), C(F2, FAN, 27.0), C(F2, FAN, 16.1), C(F2, EX0, 16.1)], z=69.1)],
        heights=dict(west=[round(zw(8) + DZ(k), 2) for k in range(1, 6)], east=[round(ze(24) + DZ(k), 2) for k in range(1, 6)], top_of_rims=dict(west=84.85, east=83.46, south=83.92), stair_towers=dict(south_west=[85.5, 89.4], west=87.4, east=[85.5, 89.3], north_east=[85.5, 89.3]), arch=78.25)), open(os.path.join(HERE, 'openings.json'), 'w'), indent=1)
    by = {p: sum(len(m['f']) for m in q.values()) for p, q in X.P.items()}; print('%d triangles, %d of them outside: %s' % (X.n, by['outside'], ', '.join('%s %d' % z for z in by.items()))); print('%d bays: %s' % (sum(n), n)); print('%.0f and %.0f metres of driving' % (len(car) / 10, len(two) / 10))
