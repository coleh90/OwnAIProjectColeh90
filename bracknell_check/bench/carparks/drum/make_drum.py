"""The car park with the round tower on Skimped Hill Lane, "the drum": outside and inside (job 39).     Claude, 31 December 2026, for Project Bracknell.
    python make_drum.py [height of the lowest floor 64.20] [from floor to floor 2.75] [floors 5]          needs numpy, shapely, mapbox-earcut
writes out/drum.json.gz, materials.json, cars.json, openings.json, routes.json

Known: the outline of the block and, from OpenStreetMap's own outline of the round part (way 547022906), its middle (E 486686.71, N 169467.22) and its radius, 11.0 m; the ground; the road that comes to it from the north-east and ends at its south-east side.
Heights are worked out, see RESULTS.md: with the surface heights in hand, run this again with the right numbers and everything follows.

Frame D: a runs east along the block's north wall (0 = its north-west corner), b south.  The ramp is a spiral of one turn for each floor, level where it touches the block (south) and, on floor 1, where the road comes in (south-east).
Up on the outer lane, with the clock; down on the inner lane, against it: so everybody drives on the left."""
import json, math, os, random, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); from kit import Frame, PAINT, Shape, STUFF, materials
from kit_parts import Bays, Tower, area, board, dirn, lamp, on, plate, poly, rail, rings, slab, soft, way
ARG = [float(v) for v in sys.argv[1:]] + [64.20, 2.75, 5][len(sys.argv) - 1:]; Z = [round(ARG[0] + ARG[1] * k, 3) for k in range(int(ARG[2]))]; H = ARG[1]; TOP = len(Z) - 1; ROAD = 1          # the floor on which the road comes in
J = json.load(open(os.path.join(HERE, '..', 'in', 'places.json'), encoding='utf-8'))['drum']; X = Shape((486706.0, 169442.0)); D = Frame(486674.74, 169458.20, .99794, -.06411); PIECE = lambda k: 'level_%d' % k
SLAB, BEAM = .16, .56; L_, B_ = 62.1, 33.45; CA, CB = D.ab(486686.71, 169467.22); RO, RI = 10.80, 4.20          # the block's length and depth; the spiral's middle, its outer and inner edge
STUFF.update({'louvre': ((176, 150, 114), .55, 'tall sheet-metal blinds round the block, a warm light brown'), 'louvre_dark': ((150, 126, 94), .55, 'the same, those that stand edge on'), 'brick': ((104, 62, 48), .85, 'dark red-brown brick of the ground floor and the stair tower'),
              'glass_dark': ((38, 44, 48), .12, 'dark glass in the ground floor'), 'spiral': ((132, 131, 126), .88, 'concrete of the spiral, stained dark by rain'), 'top_deck': ((92, 92, 92), .92, 'asphalt on the open top deck'), 'road': ((78, 78, 80), .90, 'asphalt of the way in'), 'coping': ((150, 148, 142), .80, 'concrete edges and copings')})
def P(R, w): return CA - R * math.sin(math.radians(w)), CB + R * math.cos(math.radians(w))          # a point of the spiral: w degrees with the clock from its south point
def W(R, w): return D.at(*P(R, w))
FLAT = 62.0; EASTFLAT = 82.0; STEP = 10.0
def height(w):
    """of the road on the spiral: w = 360 x floors + degrees with the clock from the south point (floor 0 at w = 0)"""
    k = math.floor((w + 180) / 360.0); v = w - 360.0 * k
    if k < 0: return Z[0]
    if k > TOP: return Z[TOP]
    if v > FLAT and k < TOP: lo, hi, z0, z1 = FLAT, 360 - (EASTFLAT if k + 1 == ROAD else FLAT), Z[k], Z[k + 1]
    elif v < -(EASTFLAT if k == ROAD else FLAT) and k > 0: v += 360; lo, hi, z0, z1 = FLAT, 360 - (EASTFLAT if k == ROAD else FLAT), Z[k - 1], Z[k]
    else: return Z[k]
    s = math.degrees(3.0 / 5.4); L = soft(lo, z0, hi, z1, s); return on(L, v)
def band(piece, mat, r0, r1, w0, w1, top, low, mats=None, step=STEP, cuts=()):
    """a piece of a ring: closed, from w0 to w1 degrees, between radius r0 and r1; top and low: functions of w; cuts: radii between, where its top and bottom are divided"""
    m = mats or {}; R = [r0, *cuts, r1]; n = max(1, int(round((w1 - w0) / step))); A = [w0 + (w1 - w0) * i / n for i in range(n + 1)]; q = lambda r, w, z: (*W(r, w), z)
    for u, v in zip(A, A[1:]):          # (with the clock seen from above: so the outer edge is on the left)
        l0, l1, t0, t1 = low(u), low(v), top(u), top(v); s = math.radians(v - u); 
        for a, b in zip(R, R[1:]): X.face(piece, m.get('top', mat), [q(a, u, t0), q(b, u, t0), q(b, v, t1), q(a, v, t1)][::-1], [[a * s, a], [b * s, b], [0, b], [0, a]][::-1]); X.face(piece, m.get('bottom', mat), [q(a, u, l0), q(b, u, l0), q(b, v, l1), q(a, v, l1)])
        X.face(piece, m.get('out', mat), [q(r1, v, l1), q(r1, u, l0), q(r1, u, t0), q(r1, v, t1)]); X.face(piece, m.get('in', mat), [q(r0, u, l0), q(r0, v, l1), q(r0, v, t1), q(r0, u, t0)])
    for w, d in ((A[0], 1), (A[-1], -1)): [X.face(piece, m.get('end', mat), [q(b, w, low(w)), q(a, w, low(w)), q(a, w, top(w)), q(b, w, top(w))][::d]) for a, b in zip(R, R[1:])]
RING = Polygon([W(RO, w) for w in np.arange(0, 360, STEP)]); BLOCK = area(D, 0, L_, 0, B_); NE_ = area(D, 48.42, L_, -8.45, .5); OUTL = unary_union([BLOCK, NE_]); inset = lambda d: OUTL.buffer(-d, join_style=2)
SOUTH = Tower(X, 'south', Frame(*D.at(36.0, B_ - .02), -D.c, -D.s), Z, (64.32, 0), wall='brick', slab=SLAB, first=0); NORTH = Tower(X, 'north_east', Frame(*D.at(50.2, -8.40), D.c, D.s), Z, (Z[1] - .12, 1), wall='brick', slab=SLAB, first=0, top=3.6); TOWERS = [SOUTH, NORTH]; INT = unary_union([t.all for t in TOWERS])
def decks():
    for k, z in enumerate(Z):
        p = PIECE(k); q = PIECE(k - 1) if k else p; top = 'top_deck' if k == TOP else 'deck'; g = inset(.17).difference(RING).difference(unary_union([h for t in TOWERS for h in t.holes(k)] or [Polygon()])); slab(X, p, g, z - SLAB, z, top, top=top, bottom='ceiling', side='coping')
        gaps = unary_union([RING.buffer(.12), area(D, 48.6, 49.9, -9, -8.0) if k == ROAD else Polygon()] + [area(t.f, .19, 9.41, -1, 1) for t in TOWERS]); slab(X, p, inset(.15).difference(inset(.27)).difference(gaps), z - .10, z + .98, 'coping')          # low walls behind the blinds
        if k:
            slab(X, q, inset(.16).difference(inset(.42)).difference(RING.buffer(.05)), z - .50, z - .14, 'frame')
            reg = inset(.10).difference(RING.buffer(.15)).difference(INT.buffer(.02))
            for i in range(25):
                a = 2.6 + 2.4 * i; c = LineString([D.at(a, -10), D.at(a, 40)]).intersection(reg)
                for l in getattr(c, 'geoms', [c]):
                    if l.length < .8: continue
                    b0, b1 = sorted(D.ab(*s)[1] for s in (l.coords[0], l.coords[-1])); X.box(q, 'frame', D, a - .10, a + .10, b0 + .06, b1 - .06, z - BEAM, z - SLAB + .02)
            X.box(q, 'frame', D, .35, L_ - .35, 16.5, 16.94, z - BEAM - .04, z - SLAB + .02)
COL = [12.2 + 7.2 * i for i in range(6)]
def columns():
    foot, top = Z[0] - .4, Z[TOP] - .05
    for a in [5.0] + COL + [55.4]:
        for b0, b1 in ((.32, .70), (16.50, 16.94), (32.75, 33.13)):
            f = area(D, a - .2, a + .2, b0, b1)
            if f.intersects(RING.buffer(.1)) or f.intersects(INT.buffer(.05)) or b0 > 10 and b0 < 20 and a in (5.0, 55.4): continue
            X.box('columns', 'frame', D, a - .19, a + .19, b0, b1, foot, top)
    for a, b in ((.52, 11.9), (.52, 23.9), (L_ - .52, 10.1), (L_ - .52, 24.5)): X.box('columns', 'frame', D, a - .19, a + .19, b - .19, b + .19, foot, top)
def spiral():
    p = 'drum'; m = dict(bottom='spiral', out='coping', end='spiral'); m['in'] = 'coping'; low = lambda w: height(w) - .22
    for k in range(TOP + 1):          # one turn after the other, cut where the ramp is level, so that nothing lies on top of itself
        w0, w1 = 360.0 * k - 180, 360.0 * k + 180
        if k == 0: band(p, 'spiral', RI - .25, RO, -60, 180, height, low, m, cuts=(7.24, 7.36))
        elif k == TOP: band(p, 'spiral', RI - .25, RO, w0, 360.0 * k + 60, height, low, m, cuts=(7.24, 7.36))
        else: band(p, 'spiral', RI - .25, RO, w0, w1, height, low, m, cuts=(7.24, 7.36))
    # what is under the lowest turn: a round brick base, with a door to the path on the north side
    band(p, 'brick', RO - .02, RO + .22, 62, 298, lambda w: min(Z[1] - .55, height(w) - .10), lambda w: 61.0, dict(top='coping')); band(p, 'spiral', RI - .25, RO - .05, 62, 298, lambda w: height(w) - .24, lambda w: 61.012, dict(out='brick')); band(p, 'dark_steel', RO + .19, RO + .26, 196, 203, lambda w: 63.4, lambda w: 61.024, step=7)
    # edges: a kerb, two rails and a handrail between square piers
    def edge(w0, w1, r, base='drum'):
        out = 1 if r > 7 else -1; band(base, 'coping', *sorted((r, r + out * .20)), w0, w1, lambda w: height(w) + .16, lambda w: height(w) - .30)
        for h, t in ((.46, .30), (1.08, .06)): band(base, 'galvanised', *sorted((r + out * .05, r + out * .10)), w0, w1, lambda w, h=h, t=t: height(w) + h + t / 2, lambda w, h=h, t=t: height(w) + h - t / 2)
    end = 360.0 * TOP
    for k in range(TOP + 1):          # outside: open to the block in the south, and to the road on floor 1
        s = 27.5; e = 360.0 * k; east = 79.0 if k == ROAD else 27.5
        if k < TOP: edge(e + s, e + 360 - (79.0 if k + 1 == ROAD else 27.5), RO)
        else: edge(e + s, e + 62, RO); band('drum', 'coping', RO, RO + .20, e + 62, e + 332.5, lambda w: height(e) + 1.0, lambda w: low(w - 360) - .1 if False else Z[TOP] - .5)
    edge(-62, end + 62, RI - .05)
    band('drum', 'coping', RI - .25, RI - .05, end + 62, end + 298, lambda w: Z[TOP] + 1.0, lambda w: Z[TOP] - .5)          # at the top, where no ramp goes on
    for i in range(18):          # the piers outside: 18 of them, none before the block's opening; the one in the road stands on the floor above it
        w = 10.0 + 20.0 * i; v = (w + 180) % 360 - 180
        if abs(v) < 27: continue
        r = RO + .10; f = Frame(*W(r, w), *dirn(D, *(lambda a, b: (a - CA, b - CB))(*P(r, w)))[:2]); foot = Z[ROAD + 1] - .5 if -79 < v < -27 else 60.98; X.box('drum', 'coping', f, -.24, .22, -.22, .22, foot, Z[TOP] + 1.16)
    for i in range(8):
        w = 22.5 + 45.0 * i; r = RI - .42; f = Frame(*W(r, w), *dirn(D, *(lambda a, b: (a - CA, b - CB))(*P(r, w)))[:2]); X.box('drum', 'coping', f, -.17, .17, -.17, .17, 60.97, Z[TOP] + 1.03)
    # the floor of the well, lamps under every turn, arrows and a line between the lanes
    X.prism('drum', 'spiral', [W(RI - .10, w) for w in np.arange(0, 360, 20)], 60.9, 61.05)
    for k in range(TOP):
        for w in (100, 145, 190, 235, 280, 335 if k + 1 != ROAD else 325):
            u = 360.0 * (k + 1) + w - 360; z = height(u) - .22; f = Frame(*W(7.4, w), *dirn(D, *(lambda a, b: (a - CA, b - CB))(*P(7.4, w)))[:2]); X.box('drum', 'lamp_body', f, -.45, .45, -.07, .07, z - .085, z + .05) if abs(height(u + 6) - height(u - 6)) > .02 else lamp(X, 'drum', f, 0, 0, z, .9)
            if abs(height(u + 6) - height(u - 6)) > .02: X.face('drum', 'lamp', [(*f.at(s, t), z - .091) for s, t in ((-.43, -.055), (.43, -.055), (.43, .055), (-.43, .055))])
    for w in range(-60, 360 * TOP + 60, 20): A = [W(r, v) for r, v in ((7.24, w), (7.36, w), (7.36, w + 10), (7.24, w + 10))]; h = [height(w), height(w), height(w + 10), height(w + 10)]; X.face('drum', 'line', [(*a, z + PAINT) for a, z in zip(A, h)][::-1])          # exactly over a face of the road
def road():
    """the way in: from the north-east along the block's north wall, a little up to floor 1"""
    z = Z[ROAD]; edge = [P(RO, -w) for w in range(30, 81, 10)]; N = [(24.5, -9.0), (34.0, -10.2)]; S = [(34.0, -2.6), (17.6, -.32)]; g = poly(D, [P(RO, -30), *edge[1:], (24.5, -8.9), (24.5, -.32), (17.6, -.32)]).difference(RING); slab(X, 'way_in', g, 60.95, z, 'road', top='road', side='brick')
    X.along('way_in', 'road', D, [(24.45, z - .001), (27.5, z - .15), (34.0, 66.33), (36.0, 66.30)], .3, -8.9, -.32, dict(side='brick'), skirt=60.95)
    for b in (-8.9, -.32): s = -1 if b < -5 else 1; X.along('way_in', 'coping', D, [(21.6 if s < 0 else 20.2, z + .95), (24.45, z + .95), (27.5, z + .80), (34.0, 67.30), (36.02, 67.27)], 1.2, b - .02 * s, b + .18 * s)
    Q = [(24.45, z), (27.5, z - .15), (34, 66.33), (36, 66.3)]; [X.line('way_in', 'line', D, (u, -4.0 - (u - 22.5) * .09), (v, -4.0 - (v - 22.5) * .09), .10, lambda a, b: on(Q, a)) for u, v in ((20.6, 23.4), (24.6, 27.4), (28.0, 30.4), (31.4, 33.8))]
    for a, b, d in ((29.8, -2.6, -1), (29.2, -6.8, 1)): X.arrow('way_in', 'line', D, a, b, d, .02, lambda q, _: on([(24.45, z), (27.5, z - .15), (34, 66.33), (36, 66.3)], q))
    # a bar at 2 m and the signs over the two lanes
    for a in (33.0,):
        for b in (-9.05, -.17): X.box('way_in', 'yellow', D, a - .08, a + .08, b - .08, b + .08, 66.2, 69.2)
        X.box('way_in', 'yellow', D, a - .04, a + .04, -9.0, -.2, 68.62, 68.72); f = Frame(*D.at(a, 0), D.c, D.s)
        for b, t, d in ((-2.6, 'IN', -1), (-6.8, 'OUT', 1)): board(X, 'way_in', D, a + .06 * (-d), b, d, 0, 69.12, t, high=.24)
def outside():
    """brick and dark glass below, tall blinds above, some with their broad side out, some edge on; the stair tower in brick up to its head"""
    q = random.Random(39); lo, hi = Z[1] - .34, Z[TOP] + 1.12; base = 63.4
    def side(a0, b0, a1, b1, blinds=True, skip=(), flush=None):
        """one side of the block, from left to right as one stands before it"""
        L = math.hypot(a1 - a0, b1 - b0); f = Frame(*D.at(a0, b0), *dirn(D, a1 - a0, b1 - b0)[:2]); n = int(L // .75); w = L / n          # f: a along the side, b = right = inwards
        if blinds:
            for i in range(n):
                u = (i + .5) * w
                if any(s < u < e for s, e in skip): continue
                r = q.random() * (.4 if flush and flush[0] < u < flush[1] else 1.0)
                if r < .46: X.box('blinds', 'louvre', f, u - w * .47, u + w * .47, -.16, -.04, lo, hi)          # broad
                elif r < .80: X.box('blinds', 'louvre_dark', f, u - .06, u + .06, -.46, -.03, lo + .001, hi - .001)          # edge on
                else: X.box('blinds', 'louvre', f, u - w * .24, u + w * .24, -.28, -.05, lo, hi)          # half as broad, further out
            for z in Z[1:]: X.box('blinds', 'coping', f, .05, L - .05, -.03, .14, z - .30, z - .02)          # what they hang on
        m = max(1, round(L / 4.8)); v = L / m          # the ground floor: brick piers, a low brick wall, dark glass above it
        for i in range(m + 1): u = min(max(i * v, .3), L - .3); X.box('ground_floor', 'brick', f, max(.012, u - .30), min(L - .012, u + .30), -.02, .30, base, lo + .02)
        for i in range(m):
            u0, u1 = i * v + .28, (i + 1) * v - .28
            if any(s < (u0 + u1) / 2 < e for s, e in skip): continue
            X.box('ground_floor', 'brick', f, u0, u1, .02, .24, base, Z[0] + .95); X.box('ground_floor', 'glass_dark', f, u0, u1, .10, .14, Z[0] + .94, lo + .01); [X.box('ground_floor', 'dark_steel', f, u0 + (u1 - u0) * t - .03, u0 + (u1 - u0) * t + .03, .07, .17, Z[0] + .95, lo) for t in (.333, .667)]
        X.box('ground_floor', 'coping', f, 0.0, L, -.06, .31, lo - .035, lo + .165)
    ch = [D.ab(*c) for c in LineString([D.at(0, 0), D.at(48.42, 0)]).intersection(RING.buffer(.25)).coords]; a0, a1 = min(c[0] for c in ch), max(c[0] for c in ch)
    side(0, B_, 0, 0); side(0, 0, a0, 0); side(a1, 0, 48.42, 0, flush=(0, 37.0 - a1)); side(L_, 0, L_, B_); s = B_; side(L_, B_, 0, B_, skip=[(L_ - 36.0 - .05, L_ - 26.4 + .05)])
    # the north-east block: brick all the way up, slots of glass for the stairs
    h = Z[TOP] + 1.10
    for u0, v0, u1, v1, sk in ((48.42, 0, 48.42, -8.45, ()), (48.42, -8.45, L_, -8.45, [(5.14, 6.42)]), (L_, -8.45, L_, 0, ())):
        L = math.hypot(u1 - u0, v1 - v0); f = Frame(*D.at(u0, v0), *dirn(D, u1 - u0, v1 - v0)[:2]); cut = [(0.0, L)] if not sk else [(0.0, sk[0][0]), (sk[0][1], L)]
        if sk: s, e = sk[0]; X.box('stair_block', 'brick', f, s - .02, e + .02, .004, .136, Z[1] + 2.06, h - .003); X.box('stair_block', 'brick', f, s - .02, e + .02, .004, .136, base, Z[1] - .14)          # over and under the door
        for s, e in cut:
            n = max(1, round((e - s) / 3.0)); w = (e - s) / n; e -= .0
            X.box('stair_block', 'brick', f, s, e, .0, .14, base, Z[1] + .2); X.box('stair_block', 'brick', f, s, e, .0, .14, h - .45, h)
            for i in range(n + 1): u = s + i * w; X.box('stair_block', 'brick', f, max(s, u - w * .36), min(e, u + w * .36), .002, .138, Z[1] + .15, h - .40)
            for i in range(n): u = s + (i + .5) * w; X.box('stair_block', 'glass_dark', f, u - w * .15, u + w * .15, .06, .09, Z[1] + .18, h - .42)
def closed():
    """as it has stood since 2014: boards between the piers of the two lower turns, some broken, and a fence across the way in"""
    q = random.Random(5)
    for k in range(1, 3):
        for i in range(18):
            v = 12.6 + 20.0 * i; u = 360.0 * k + v
            if (v + 180) % 360 - 180 > -84 and (v + 180) % 360 - 180 < 26 or q.random() < .25: continue
            band('closed', 'board', RO + .06, RO + .09, u, u + 14.8, lambda w, r=q.uniform(1.5, 2.3): height(w) + r, lambda w: height(w) + .10, step=7.5)
    z = 66.31; f = Frame(*D.at(36.6, 0), *dirn(D, 0, -1)[:2])
    for i in range(3):
        c = [(*f.at(a, 0), z + h) for a, h in ((.1 + 3.1 * i, .12), (3.1 + 3.1 * i, .12), (3.1 + 3.1 * i, 2.0), (.1 + 3.1 * i, 2.0))]; [X.bar('closed', 'fence', s, t, .038, .038) for s, t in zip(c, c[1:] + c[:1])]; [X.bar('closed', 'fence', (*f.at(.1 + 3.1 * i + j * .15, 0), z + .12), (*f.at(.1 + 3.1 * i + j * .15, 0), z + 2.0), .008, .008, up=(f.c, f.s, 0)) for j in range(1, 20)]; [X.box('closed', 'yellow', f, a - .1, a + .1, -.34, .34, z - .01, z + .13) for a in (.1 + 3.1 * i, 3.1 + 3.1 * i)]

B = Bays(X); WN, WS, WW, WE = 8.55, 24.90, 8.55, 53.55          # the middles of the aisles: north and south (b), west and east (a)
def bays():
    for k, z in enumerate(Z):
        p = PIECE(k); d = k
        B.row(p, d, D, .45, 5.25, 17.0, 13, z, along='a'); B.row(p, d, D, 16.70, 11.90, 12.2, 15, z, along='a'); B.row(p, d, D, 16.74, 21.54, 12.2, 15, z, along='a'); B.row(p, d, D, 33.0, 28.2, 5.0, 21, z, along='a', skip=[(26.2, 36.2)])
        B.row(p, d, D, .50, 5.30, 11.9, 6, z, along='b', skip=[]) ; B.row(p, d, D, 61.6, 56.8, 5.3, 9, z, along='b')
        ar = lambda a, b, da, db: X.arrow(p, 'line', D, a, b, da, db, z)
        for a in (20.0, 36.0): ar(a + 6, WN, -1, 0); ar(a, WS, 1, 0)
        ar(WW, 16.0, 0, 1); ar(WE, 18.0, 0, -1)
        for f, a0, a1, b in ((D, 17.0, 48.2, .40), (D, 5.2, 26.0, 33.05), (D, 36.4, 55.2, 33.05)): X.box(p, 'galvanised', D, a0, a1, b - .02, b + .02, z + .38, z + .69)
        X.box(p, 'galvanised', D, .43, .47, 12.0, 26.2, z + .38, z + .69); X.box(p, 'galvanised', D, 61.63, 61.67, 5.4, 26.8, z + .38, z + .69); X.box(p, 'kerb', D, 12.2, 48.2, 16.63, 16.81, z - .03, z + .12)
        for a in COL[1::2]:
            for s in (-1, 1): plate(X, p, D, a, 16.72 + s * .22, 0, s, z + 1.68, .46, .46, str(k), .32)
        if k < TOP:
            u = Z[k + 1] - BEAM + .012
            for a in (15.8, 23.0, 30.2, 37.4, 44.6): [lamp(X, p, D, a, b, u) for b in (5.0, 12.2, 21.2, 28.0) if not (b > 27 and 25 < a < 37)]
            for b in (13.0, 20.2): lamp(X, p, D, 5.2, b, u, across=True); lamp(X, p, D, 56.6, b, u, across=True)
            lamp(X, p, D, 10.8, 5.6, u); lamp(X, p, D, 55.0, -2.0, u); board(X, p, D, 24.0, WN, -1, 0, u + .045, 'RAMP ^' if k else 'RAMP ^', high=.15); board(X, p, D, 24.2, WS, 1, 0, u + .045, 'LIFTS >', 'sign_green', .15); board(X, p, D, 47.0, 26.2, 1, 0, u + .045, '< LIFTS', 'sign_green', .15)
    for a in (19.4, 41.0):
        z = Z[TOP]; X.rod(PIECE(TOP), 'galvanised', (*D.at(a, 16.72), z - .02), (*D.at(a, 16.72), z + 5.0), .06); X.bar(PIECE(TOP), 'galvanised', (*D.at(a, 15.97), z + 5.0), (*D.at(a, 17.47), z + 5.0), .06, .06)
        for s in (-1, 1): X.box(PIECE(TOP), 'lamp_body', D, a - .13, a + .13, 16.72 + s * .95 - .28, 16.72 + s * .95 + .28, z + 4.965, z + 5.075); X.face(PIECE(TOP), 'lamp', [(*D.at(a + u, 16.72 + s * .95 + v), z + 4.957) for u, v in ((-.11, -.25), (.11, -.25), (.11, .25), (-.11, .25))])
decks(); columns(); spiral(); road(); outside(); closed(); bays(); [t.build() for t in TOWERS]

def routes():
    """the way of a car's back axle: in by the road, up the outer lane, round the top deck, down the inner lane and out.  And the ways on foot"""
    arc = lambda r, w0, w1: [W(r, w) for w in np.linspace(w0, w1, max(2, int(abs(w1 - w0) / 1.0)))]; UP, DN = 8.70, 5.40; top = 360.0 * (TOP - ROAD); C = (CA, CB)
    ang = lambda p: (math.degrees(math.atan2(-(p[0] - CA), p[1] - CB)) + 180) % 360 - 180          # degrees with the clock from the south point
    def tan(q, r, cw, leaving):
        """where a straight line from q (or to q) touches the circle, for somebody who goes round with (cw) or against the clock: degrees from the south point"""
        x, y = q[0] - CA, CB - q[1]; d = math.hypot(x, y); a = math.atan2(y, x); c = math.acos(r / d)
        for g in (a + c, a - c):
            u, v = r * math.cos(g), r * math.sin(g); vx, vy = (v, -u) if cw else (-v, u)          # which way he goes there
            if ((x - u) * vx + (y - v) * vy > 0) == leaving: return ang((CA + u, CB - v))
    s0 = (40.0, -4.3); w0 = tan(s0, UP, True, False); a = way([D.at(*s0), W(UP, w0)]); x = WW + .2; L = lambda *p: [D.at(*q[:2]) + tuple(q[2:]) for q in p]
    e = (x, 5.2); w1 = tan(e, UP, True, True); g = (12.0, .2); w2 = tan(g, DN, False, False)
    b = way([W(UP, w1)] + L(e, (x, WS), (WE, WS), (WE, WN), (g[0], WN)) + [D.at(*g), W(DN, w2)]); o = (40.0, -7.2); w3 = tan(o, DN, False, True); z = way([W(DN, w3), D.at(*o)])
    car = np.concatenate([a, np.array(arc(UP, w0, top + w1)), b, np.array(arc(DN, w2, -top + w3)), z]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(car, axis=0).T))]; m = np.r_[True, np.diff(s) > 1e-6]; t = np.arange(0, s[-1], .1); return np.c_[np.interp(t, s[m], car[m, 0]), np.interp(t, s[m], car[m, 1])], [w for t_ in TOWERS for w in t_.ways()], dict(w0=w0, w1=w1, w2=w2, w3=w3)
if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'drum.json.gz')); used = {m for q in X.P.values() for m in q}; json.dump(materials(used), open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); q = random.Random(39); L = [dict(p, take=round(q.random(), 3)) for p in B.L]; n = [sum(p['deck'] == k for p in L) for k in range(len(Z))]
    share = {'8': [.0] * len(Z), '11': [.0] * len(Z), '14': [.0] * len(Z), '18': [.0] * len(Z), '22': [.0] * len(Z)}; busy = {'8': [.55, .50, .35, .15, .05], '11': [.95, .95, .85, .60, .25], '14': [.92, .92, .80, .55, .22], '18': [.30, .25, .10, .04, .01], '22': [.04, .02, .01, .0, .0]}; busy = {h: (s + [.0] * 9)[:len(Z)] for h, s in busy.items()}
    json.dump(dict(what='A place is taken at an hour if its number "take" is below the share of its deck at that hour. deck 0 is the ground floor. "share" is for today: nobody parks here any more (locked since 2014 by one account, not confirmed). "share_when_used": my own guess for the years when office workers filled it. heading: compass, the car stands nose in; E, N the middle of the bay; z the floor.', bays=n, share=share, share_when_used=busy, taken={h: sum(p['take'] < s[p['deck']] for p in L) for h, s in busy.items()}, places=L), open(os.path.join(HERE, 'cars.json'), 'w'), indent=0)
    car, foot, touches = routes(); print('touches the circles at', {k: round(v, 1) for k, v in touches.items()}); json.dump(dict(car=[[round(float(v), 3) for v in p] for p in car], start_z=66.30, foot=foot), open(os.path.join(HERE, 'routes.json'), 'w')); C = lambda f, a, b: [round(v, 2) for v in f.at(a, b)]
    json.dump(dict(what='How it stands on the ground.  The made-up house that stands here now goes.  from and to: E, N; z: from, to', heights=dict(floors=Z, top_of_blinds=round(Z[TOP] + 1.12, 2), top_of_stair_tower=round(Z[TOP] + 3.76, 2)), openings=[dict(zip(('what', 'from', 'to', 'z'), v)) for v in [('end of the way in: the road joins here', C(D, 36, -8.9), C(D, 36, -.32), [66.3, 69.2])] + [('door of the stair tower ' + t.name, C(t.f, 3.4, 0), C(t.f, 4.6, 0), [t.street[0], round(t.street[0] + 2.1, 2)]) for t in TOWERS]]), open(os.path.join(HERE, 'openings.json'), 'w'), indent=1); by = {p: sum(len(m['f']) for m in q.values()) for p, q in X.P.items()}
    print('%d triangles: %s' % (X.n, ', '.join('%s %d' % z for z in by.items()))); print('%d bays: %s' % (sum(n), n)); print('floors', Z, '%d metres of driving' % (len(car) // 10))
