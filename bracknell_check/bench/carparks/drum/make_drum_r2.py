"""The car park with the round tower on Skimped Hill Lane, "the drum", once more: as the laser saw it in January 2020 (job 43).     Claude, 1 January 2027, for Project Bracknell.
    python make_drum_r2.py          needs numpy, shapely, mapbox-earcut
writes out/drum_r2.json.gz, out/drum_r2_blinds.json.gz, materials.json, cars.json, openings.json, routes.json

Measured (in/laser_drum.csv.gz, Environment Agency LIDAR, see RESULTS.md for what rests on which points): the block 59.0 x 33.45 m, turned 0.7 degrees from OpenStreetMap's outline; one sloping floor in two halves, 3.05 m a lap; six laps, the lowest on the ground;
the round tower with one lane between two wide kerbs, banked inwards, and its straight foot to the yard; both stair towers; where rails stand and where there are none; the grid of 4.8 m.
Made up: everything one can't see from above, see RESULTS.md.

Frame D: a runs east along the block's north edge (0 = its north-west corner), b south.  A half floor is called ('N' or 'S', lap).  Up: east on the south half, over at the east end, west on the north half, over at the west end.
The spiral: t = 360 x storeys + degrees with the clock from its south point; level 0 is the lowest place where tower and deck meet."""
import json, math, os, random, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); from kit import Frame, PAINT, Shape, STUFF, materials
from kit_parts import Bays, area, board, dirn, lamp, on, plate, poly, rings, slab, soft, way
from kit_stairs import Stair
from kit_feet import feet
CREDIT = 'Environment Agency LIDAR, Open Government Licence v3.0. (c) Environment Agency copyright and/or database right 2020. All rights reserved. Outline and roads: OpenStreetMap contributors, ODbL.'
X = Shape((486706.0, 169442.0)); Y = Shape((486706.0, 169442.0)); D = Frame(486678.926, 169457.244, .99865, -.05190); L_, B_, MID = 59.0, 33.45, 16.95; CA, CB = D.ab(486687.53, 169466.68)
GRID = [round(.7 + 4.8 * k, 2) for k in range(13)]; SLAB, BEAM = .16, .68; LAPS = 6; RO, RI, LI, LO = 10.65, 5.06, 5.95, 9.60          # the spiral's edges, and where its lane begins and ends between the kerbs
W_ = [64.12, 67.17, 70.22, 73.27, 76.32, 79.42, 82.46]; E_ = [65.67, 68.72, 71.77, 74.82, 77.87, 80.97]          # the floor at the west end (one more than laps) and at the east end
OPEN = (5.90, 10.00)          # where the decks are open to the tower, between two columns
STUFF.update({'slat': ((150, 112, 76), .62, 'upright timber slats round the upper floors, most of them: a warm brown'), 'slat_dark': ((104, 75, 51), .66, 'some of the slats, a darker brown'), 'slat_tan': ((184, 152, 110), .60, 'some of the slats, a light tan'), 'hedge': ((45, 62, 34), .95, 'a clipped evergreen hedge at the foot of the north-east stair tower: dense, dark green'), 'louvre': ((176, 150, 114), .55, 'tall sheet-metal blinds, a warm light brown'), 'louvre_dark': ((150, 126, 94), .55, 'the same, those that stand edge on'),
              'brick': ((112, 64, 48), .85, 'warm red-brown brick of the ground floor, the foot of the round tower and the stair towers'), 'glass_dark': ((38, 44, 48), .12, 'dark glass in the ground floor'), 'spiral': ((132, 131, 126), .88, 'concrete of the spiral, stained dark by rain'),
              'top_deck': ((92, 92, 92), .92, 'asphalt on the open top deck'), 'road': ((78, 78, 80), .90, 'asphalt of the way in'), 'coping': ((150, 148, 142), .80, 'concrete edges, low walls and copings'), 'roof': ((118, 118, 116), .90, 'flat roofs, grey felt')})
LEVEL = lambda k: 'level_%d' % k
def prof(h, k):
    """the floor of half h in lap k: [(a, z)]"""
    w = W_[k + 1] if h == 'N' else W_[k]; e = E_[k]; return [(0.0, w + .12), (5.35, w), (10.35, w - .01), (48.35, e - (.03 if h == 'N' else .09)), (52.35, e), (L_, e + .09)]
def z_(h, k, a): return on(prof(h, k), a)
def cut(L, a0, a1, up=0.0): return [(a0, on(L, a0) + up)] + [(a, z + up) for a, z in L if a0 + .01 < a < a1 - .01] + [(a1, on(L, a1) + up)]

# ---------------------------------------------------------------- the round tower
def P(r, t): w = math.radians(t); return CA - r * math.sin(w), CB + r * math.cos(w)
def W(r, t): return D.at(*P(r, t))
RISE = lambda j: soft(360.0 * j + 22, W_[j + 1] - .19, 360.0 * j + 338, W_[j + 2] - .19, 24.0)
def lane(t):
    """(height of the lane's middle, how much it rises outwards, for each metre)"""
    j = int(math.floor((t + 180) / 360.0)); v = t - 360.0 * j
    if j >= 5 and v > -24: q = min(1.0, (v + 24) / 28.0); return W_[6] - .19 + .18 * q, .06 * (1 - q)          # the landing at the top
    if v > 22: return on(RISE(j), t), .06
    if v < -22 and j > 0: return on(RISE(j - 1), t), .06
    return W_[j + 1] - .19, .06
def road_z(r, t): h, x = lane(t); return h + x * (r - 7.775)
def nodes(t0, t1, extra=()): return sorted({round(t, 3) for t in [t0, t1, *extra] + [10.0 * i for i in range(int(t0 // 10), int(t1 // 10) + 2)] + [360.0 * j + 12 for j in range(-1, 7)] if t0 - 1e-6 <= t <= t1 + 1e-6})
def sweep(X, piece, mat, R, top, low, T, mats=None, at=W):
    """a closed band from radius R[0] to R[-1] along the places T; top and low: functions of (r, t)"""
    m = mats or {}; q = lambda r, t, z: (*at(r, t), z(r, t)); s = 0.0
    for u, v in zip(T, T[1:]):
        d = math.dist(at(R[-1], u), at(R[-1], v)); s += d
        for a, b in zip(R, R[1:]): X.face(piece, m.get('top', mat), [q(a, v, top), q(b, v, top), q(b, u, top), q(a, u, top)], [[s, a], [s, b], [s - d, b], [s - d, a]]); X.face(piece, m.get('bottom', mat), [q(a, u, low), q(b, u, low), q(b, v, low), q(a, v, low)], [[s - d, a], [s - d, b], [s, b], [s, a]])
        X.face(piece, m.get('out', mat), [q(R[-1], v, low), q(R[-1], u, low), q(R[-1], u, top), q(R[-1], v, top)]); X.face(piece, m.get('in', mat), [q(R[0], u, low), q(R[0], v, low), q(R[0], v, top), q(R[0], u, top)])
    for t, d in ((T[0], 1), (T[-1], -1)): [X.face(piece, m.get('end', mat), [q(b, t, low), q(a, t, low), q(a, t, top), q(b, t, top)][::d]) for a, b in zip(R, R[1:])]
RING = lambda r: Polygon([W(r, t) for t in nodes(0, 360)[:-1]])
TOP_T = 1812.0; FOOT = -18.0; OUTK = [(360.0 * j + 12, 360.0 * j + 341) for j in range(5)]; PIERS = [55.0, 145.0, 235.0, 325.0]
# the foot: straight on from the spiral's last radius, along its tangent, with the same lane between the same kerbs (measured: lane 3.6 m, 18 degrees north of the block's length)
G = Frame(*D.at(CA, CB), *dirn(D, math.cos(math.radians(-FOOT)), -math.sin(math.radians(-FOOT)))[:2]); FOOT_L = [(0.0, W_[1] - .19), (7.0, 66.70), (11.7, 66.59), (16.0, 66.49), (22.0, 66.30), (27.0, 66.18)]; GT = lambda r, t: G.at(-t, r)
def foot_z(r, t): x = -t; return on(FOOT_L, x) + .06 * max(0.0, 1 - x / 7.0) * (r - 7.775)
def spiral():
    p = 'drum'; T = nodes(FOOT, TOP_T); sweep(X, p, 'spiral', [RI, RO], road_z, lambda r, t: road_z(r, t) - .24, T, dict(top='road'))
    sweep(X, p, 'coping', [RI - .012, LI], lambda r, t: max(road_z(LI, t) + .065, road_z(RI, t) + .065), lambda r, t: road_z(r, t) - .10, T[:-1] + [TOP_T - .4])          # the inner kerb, 0.9 m wide: the piers stand on it
    for t0, t1 in OUTK: sweep(X, p, 'coping', [LO, RO + .012], lambda r, t: road_z(LO, t) + .12, lambda r, t: road_z(r, t) - .10, nodes(t0, t1))          # the outer one, 1.05 m wide; none where the decks are open
    sweep(X, p, 'spiral', [RI + .004, RI + .28], lambda r, t: road_z(r, t) - .20, lambda r, t: road_z(r, t) - .58, T)          # a beam along the inner edge
    for t0, t1, deep in [(340.0, 372.0, .58)] + [q for j in range(1, 5) for q in ((360.0 * j + 12, 360.0 * j + 340, .86), (360.0 * j + 340, 360.0 * j + 372, .58))]: sweep(X, p, 'spiral', [RO - .25, RO + .006], lambda r, t: road_z(r, t) - .12, lambda r, t, d=deep: road_z(RO, t) - d, nodes(t0, t1))          # the outer edge, 0.9 m deep: the laser never sees further in between two turns than that lets it
    # the landing at the top ends in a straight line
    wo, wi = (math.degrees(math.asin((CA - 5.5) / r)) for r in (RO, RI)); z = W_[6] - .01; arc = lambda r, a, b: [W(r, t) for t in [a] + [q for q in ((20, 30) if b > a else (30, 20)) if min(a, b) < q < max(a, b)] + [b]]
    X.prism(p, 'spiral', arc(RO, 12, wo) + arc(RI, wi, 12), z - .24, z, mats=dict(top='road')); X.box(p, 'coping', D, 5.36, 5.52, P(RO, wo)[1] - .05, P(RI, wi)[1] - .1, z - .5, z + 1.04)
    [X.bar(p, 'galvanised', (*W(RI + .14, 12), z + h), (*D.at(5.5, P(RI, wi)[1]), z + h), .05, .05) for h in (.5, 1.0)]
    # four piers inside, and brackets that carry the turns
    for w in PIERS:
        r = 5.50; c = P(r, w); f = Frame(*D.at(*c), *dirn(D, c[0] - CA, c[1] - CB)[:2]); up = max(t for t in [w + 360 * j for j in range(-1, 6)] if t <= TOP_T - 20); X.box(p, 'coping', f, -.22, .22, -.22, .22, 63.4, lane(up)[0] + 2.0); X.box(p, 'lamp_body', f, -.09, .09, -.62, .62, lane(up)[0] + 1.98, lane(up)[0] + 2.07); [X.face(p, 'lamp', [(*f.at(u, v), lane(up)[0] + 1.974) for u, v in ((-.07, a), (.07, a), (.07, b), (-.07, b))]) for a, b in ((-.60, -.24), (.24, .60))]
        for j in range(-1, 6):
            t = w + 360.0 * j
            if not FOOT + 5 < t < TOP_T - 20: continue
            q = lambda r, s, d: (*W(r, t + math.degrees(s / r)), road_z(r, t) - d); X.hexa(p, 'spiral', [q(5.3, -.17, .64), q(5.3, .17, .64), q(10.3, .17, .36), q(10.3, -.17, .36)], [q(5.3, -.17, .21), q(5.3, .17, .21), q(10.3, .17, .21), q(10.3, -.17, .21)])
    # crash barriers and a rail on the kerbs
    def band(r, base, h, high, T): sweep(X, p, 'galvanised', [r, r + .05], lambda _, t: base(t) + h + high / 2, lambda _, t: base(t) + h - high / 2, T)
    ko = lambda t: road_z(LO, t) + .12; ki = lambda t: road_z(LI, t) + .065
    for t0, t1 in OUTK:
        band(LO + .31, ko, .52, .30, nodes(t0, t1)); band(LO + .31, ko, 1.00, .05, nodes(t0, t1))
        for t in np.linspace(t0 + 1, t1 - 1, 15): f = Frame(*W(LO + .41, t), *dirn(D, -math.sin(math.radians(t)), math.cos(math.radians(t)))[:2]); X.box(p, 'galvanised', f, -.055, .04, -.04, .04, ko(t) - .04, ko(t) + 1.01)
    band(RI + .42, ki, .52, .30, nodes(FOOT, TOP_T))
    for t in np.arange(FOOT + 2, TOP_T, 30.0): f = Frame(*W(RI + .37, t), *dirn(D, -math.sin(math.radians(t)), math.cos(math.radians(t)))[:2]); X.box(p, 'galvanised', f, -.04, .055, -.04, .04, ki(t) - .04, ki(t) + .68)
    # the brick drum round the lowest turn (the laser hits a wall there, from 0.8 to 2.4 m over the lane), and the round room in the middle with its flat roof
    sweep(X, p, 'brick', [RO - .22, RO + .03], lambda r, t: road_z(RO, t + 360) - .83, lambda r, t: 60.9, nodes(20.0, 282.0, [25.0 + 10 * i for i in range(26)])); [sweep(X, p, 'brick', [4.78, 5.03], lambda r, t: 69.40, lambda r, t: 61.5, nodes(a, a + 180)) for a in (0, 180)]
    X.prism(p, 'coping', [W(5.0, t) for t in range(0, 360, 20)], 69.18, 69.42, mats=dict(top='roof')); e, n = 486687.53 + 1.5, 169466.68 + .8; f = Frame(e, n, 0.0, 1.0); X.box(p, 'coping', f, -1.1, 1.1, -.95, .95, 69.40, 70.80, dict(top='roof')); [X.box(p, 'dark_steel', f, -.9 + .36 * i, -.9 + .36 * i + .3, .93, .97, 69.7, 70.6) for i in range(5)]
    for t in range(35, 360 * 4 + 341, 45):          # lamps under the turns
        u = t + 360.0
        if u > TOP_T - 8 or t < 20: continue
        c = P(7.9, t); f = Frame(*D.at(*c), *dirn(D, -math.cos(math.radians(t)), -math.sin(math.radians(t)))[:2]); z = road_z(7.9, u) - .24; X.box(p, 'lamp_body', f, -.45, .45, -.07, .07, z - .13, z + .05); X.face(p, 'lamp', [(*f.at(q, w), z - .136) for q, w in ((-.43, -.055), (.43, -.055), (.43, .055), (-.43, .055))])
def foot():
    """between the yard and the spiral: one lane on brick walls, kerbs and rails on both sides"""
    p = 'way_in'; T = [-22.0, -16.0, -11.7, -7.0, 0.0]; sweep(X, p, 'brick', [RI, RO], foot_z, lambda r, t: 62.2, T, dict(top='road'), at=GT); sweep(X, p, 'brick', [RI + .002, LI - .02], lambda r, t: foot_z(LI, t) - .03, lambda r, t: 63.6, [-27.0, -21.9], at=GT)
    for r0, r1, m, E in ((RI - .01, LI, 5.50, [-26.98, -22.0, -16.0, -11.7, -7.0, 0.0]), (LO, RO + .01, 9.94, [-21.98, -16.0, -11.7, -7.0, -.9])):
        k = lambda r, t: foot_z(LI if r0 < 7 else LO, t) + .14; sweep(X, p, 'coping', [r0, r1], k, lambda r, t: foot_z(r, t) - .12, E, at=GT); R_ = [E[0] + .05] + E[1:-1] + [-1.2]
        for h, hh, w in ((.52, .30, .05), (1.08, .06, .06)): sweep(X, p, 'galvanised', [m - w / 2, m + w / 2], lambda r, t, h=h, hh=hh: k(m, t) + h + hh / 2, lambda r, t, h=h, hh=hh: k(m, t) + h - hh / 2, R_, at=GT)
        for x in np.linspace(1.3, -E[0] - .12, int((-E[0] - 1.4) / 2.4) + 2): X.box(p, 'galvanised', G, x - .04, x + .04, m + .02, m + .09, k(m, -x) - .03, k(m, -x) + 1.06)
    # a bar for the height, and the signs, at the yard's end
    a = 21.2; lo = foot_z(7.8, -a)
    for b in (LI - .25, LO + .62): X.box(p, 'yellow', G, a - .07, a + .07, b - .07, b + .07, lo - .1, lo + 2.75)
    X.box(p, 'yellow', G, a - .05, a + .05, LI - .27, LO + .64, lo + 2.62, lo + 2.74); X.box(p, 'yellow', G, a - .03, a + .03, LI + .2, LO - .2, lo + 2.20, lo + 2.32); [X.box(p, 'dark_steel', G, a - .01, a + .01, b - .01, b + .01, lo + 2.30, lo + 2.64) for b in (LI + .4, 7.8, LO - .4)]
    for t, d in (('CAR PARK', 1), ('OUT', -1)): plate(X, p, G, a + .05 * d, 7.78, d, 0, lo + 2.68, .188 * len(t) + .3, .32, t, .20)

# ---------------------------------------------------------------- the stair towers
ZS = [round(z_('S', k, 21.05), 3) for k in range(LAPS)]; ZN = [round(z_('N', k, 50.0), 3) for k in range(LAPS)]
SOUTH = Stair(X, 'south', Frame(*D.at(25.10, 38.75), -D.c, -D.s), ZS, 5.20, 5.00, deck=(3.50, 4.60), front=(64.40, 3.40, 4.50), lifts=False, reach=5.35, base=63.6, sign=1.9, top=82.82 - ZS[-1], words='WAY OUT')
NORTH = Stair(X, 'north_east', Frame(*D.at(46.30, -8.20), D.c, D.s), ZN, 8.20, 6.20, lifts=True, base=64.6, sign=3.3, top=83.86 - ZN[-1], words='', mirror=True, notch=(3.80, 1.15), lift_w=(1.55, 3.55))
def link():
    """between the north-east tower and the decks: a passage on every floor, and at the bottom the door to the yard"""
    p, h = 'cores', 'roof_heads'; a0, a1 = 49.00, 51.70
    for k, z in enumerate(ZN): slab(X, p, area(D, a0 + .03, a1 - .03, -2.10, .03), z - SLAB - .002, z - .002, 'step', bottom='ceiling'); lamp(X, h if k == 5 else p, D, 50.35, -1.0, (83.88 if k == 5 else ZN[k + 1] - SLAB) + .01, 1.2)
    low, cutz = 64.6, ZN[5] + 1.0
    def wall(a, b0, b1, z0=low, z1=83.9): X.box(p, 'brick', D, a, a + .18, b0, b1, z0, min(z1, cutz)); z1 > cutz and X.box(h, 'brick', D, a + .004, a + .176, b0 + .004, b1 - .004, cutz - .05, z1)
    wall(a1 - .18, -2.05, .10); wall(a0, -2.05, -1.70); wall(a0, -.50, .10); wall(a0 + .002, -1.72, -.48, ZN[0] + 2.1); wall(a0 + .002, -1.72, -.48, low, 65.55); g = 'green'
    [X.box(p, g, D, a0 - .02, a0 + .20, b - .03, b + .03, 65.56, ZN[0] + 2.12) for b in (-1.68, -.52)]; X.box(p, g, D, a0 - .01, a0 + .19, -1.70, -.50, ZN[0] + 2.05, ZN[0] + 2.13); X.box(p, g, D, a0 - .86, a0 - .01, -1.76, -1.71, 65.60, ZN[0] + 2.03); X.box(p, 'step', D, a0 - 1.2, a0 + .05, -1.95, -.25, 65.0, 65.56)
    X.box(h, 'frame', D, a0 - .06, a1 + .06, -2.15, .62, 83.86, 84.02); plate(X, p, D, a0, -1.1, -1, 0, ZN[0] + 2.42, 1.5, .34, 'LIFTS', .18, 'sign_green')
    for k, z in enumerate(ZN): board(X, h if k == 5 else p, D, 50.35, .25, 0, -1, (83.86 if k == 5 else ZN[k + 1] - BEAM) + .02, '^ LIFTS ^', 'sign_green', .15)
    # the lifts' motor room on top: the slimmer tower one sees from the roundabout
    m = 'roof_heads'; X.box(m, 'brick', D, 46.36, 51.90, -7.30, -1.94, 83.98, 87.26); X.box(m, 'coping', D, 46.28, 51.98, -7.38, -1.86, 87.24, 87.42, dict(top='roof')); [X.box(m, 'dark_steel', D, 47.3 + 1.5 * i, 48.4 + 1.5 * i, -7.34, -7.28, 84.9, 86.3) for i in range(3)]; X.box(m, 'green', D, 51.88, 51.94, -4.9, -4.0, 84.02, 86.05)

# ---------------------------------------------------------------- the decks
def decks():
    for k in range(LAPS):
        p = LEVEL(k); top = lambda h: 'top_deck' if k == LAPS - 1 else 'deck'
        for h, b0, b1 in (('N', 0.0, MID), ('S', MID, B_)):
            L = prof(h, k); m = dict(top=top(h), bottom='ceiling', side='coping')
            if h == 'N':          # its north-west corner is cut round by the tower
                for a0, a1 in ((0.0, 5.35), (5.35, 10.35), (10.35, 12.7)):
                    f = lambda E, N, d=0.0: on(L, min(max(D.ab(E, N)[0], a0), a1)) + d; slab(X, p, area(D, a0, a1, b0, b1).difference(RING(RO - .05)), lambda E, N: f(E, N, -SLAB), f, m['top'], bottom='ceiling', side='coping')
                X.along(p, m['top'], D, cut(L, 12.7, L_), SLAB, b0, b1, m)
            else: X.along(p, m['top'], D, L, SLAB, b0, b1, m)
            beam = lambda a0, a1, b0, b1, d0=.14, d1=.50, mat='coping': X.along(p, mat, D, cut(L, a0, a1, -d0), d1 - d0, b0, b1); edge = lambda a0, a1, b0, b1: X.along(p, 'coping', D, cut(L, a0, a1, .055), .335, b0, b1)          # the edge: a little upstand and a little thicker
            if k or h == 'N':          # edge beams: what one sees of the floors from outside
                if h == 'N': edge(.002, 4.0, -.004, .14); edge(12.25, L_ - .002, -.004, .14); beam(.28, 53.5, MID - .35, MID - .02, .14, .60, 'frame')
                else: edge(.002, L_ - .002, B_ - .14, B_ + .004); beam(10.2, 53.5, MID + .02, MID + .35, .14, .60, 'frame')
                for a in GRID:
                    z = on(L, a); q0, q1 = ((.30, MID - .36) if h == 'N' else (MID + .36, B_ - .30)); X.box(p, 'frame', D, a - .16, a + .16, q0, q1, z - BEAM, z - SLAB + .025)
        # rails: a bar at 1.05 m and a crash barrier under it.  On the open deck they stand on posts near the edge; lower down they run along the inner side of the columns, 0.8 m from the edge.  (Not walls: between them the laser saw the floors of every storey)
        def guard(h, a0, a1, b, posts):
            L = prof(h, k)
            for up, hh, w in ((.66, .30, .05), (1.08, .07, .07)): X.along(p, 'galvanised', D, cut(L, a0, a1, up), hh, b - w / 2, b + w / 2)
            if posts:
                n = max(1, round((a1 - a0) / 2.4)); q = .065 if b > 30 or b > MID and b < 20 else -.065
                for i in range(n + 1): a = min(max(a0 + (a1 - a0) * i / n, a0 + .05), a1 - .05); X.box(p, 'galvanised', D, a - .04, a + .04, b + min(0, q), b + max(0, q), on(L, a) - .02, on(L, a) + 1.055)
        def guardb(a, b0, b1, z):
            for up, hh, w in ((.66, .30, .05), (1.08, .07, .07)): X.box(p, 'galvanised', D, a - w / 2, a + w / 2, b0, b1, z + up - hh, z + up)
            n = max(1, round((b1 - b0) / 2.4)); q = -.065 if a < 9 else .065
            for i in range(n + 1): b = min(max(b0 + (b1 - b0) * i / n, b0 + .05), b1 - .05); X.box(p, 'galvanised', D, a + min(0, q), a + max(0, q), b - .04, b + .04, z - .02, z + 1.055)
        open_ = k == LAPS - 1; bn, bs = (.33, B_ - .33) if open_ else (.805, B_ - .805); zw = W_[k + 1] + .113; ze = E_[k] + .087
        for a0, a1 in ((.30, OPEN[0]), (OPEN[1], 41.0), (54.4, L_ - .30)) if k == 0 else ((.30, OPEN[0]), (OPEN[1], 49.00), (51.70, L_ - .30)): guard('N', a0, a1, bn, open_)          # on the ground lap there is none where the floor lies hardly above the yard
        for a0, a1 in ((53.6, L_ - .30),) if k == 0 else ((.30, 20.35), (21.75, L_ - .30)): guard('S', a0, a1, bs, open_)
        guard('N', .30 if open_ else 10.05, 53.55, MID - .33, open_); k and guard('S', 10.05, 53.55, MID + .33, open_)          # between the halves: on both, each stands over a lap below
        guardb(.33, .40, (MID - .30) if open_ else B_ - .40, zw); guardb(L_ - .33, .40, B_ - .40, ze)
        b1 = (MID - .03) if open_ else B_ - .002; X.box(p, 'coping', D, 0.0, .14, .002, b1, W_[k + 1] - .17, W_[k + 1] + .17); k and X.box(p, 'coping', D, L_ - .14, L_, .002, B_ - .002, E_[k] - .20, E_[k] + .14)
def columns():
    for i, a in enumerate(GRID):
        q = lambda b0, b1, z0, z1, d=.19: X.box('columns', 'frame', D, a - d, a + d, b0, b1, z0, z1); q(.40, .76, 62.6, z_('N', 5, a) - .05); q(MID - .23, MID + .23, 63.5, z_('N', 5, a) - .05, .20); q(B_ - .76, B_ - .40, 63.4, z_('S', 5, a) - .05)
    for a0, a1, top in ((.50, .66, W_[6]), (L_ - .66, L_ - .50, E_[5])):
        for b in (9.1, 24.8): X.box('columns', 'frame', D, a0, a1, b - .2, b + .2, 63.3, (top if b < MID or a0 > 9 else W_[5]) - .05)
def ground():
    """the ground floor's outside: brick and dark glass; and what stands under the lowest half floor on the north side"""
    p = 'ground_floor'
    def side(a0, b0, a1, b1, marks, base, sill, top, glass=True, thick=.22):
        """one side, as one goes along it with the inside to the right; marks: where the columns stand, in metres along it; sill and top: functions of the metres along it"""
        L = math.hypot(a1 - a0, b1 - b0); f = Frame(*D.at(a0, b0), *dirn(D, a1 - a0, b1 - b0)[:2]); T = lambda u, _=0: top(u); S = lambda u, _=0: sill(u); M = [(max(0.0, u - .30), min(L, u + .30)) for u in sorted(marks)]
        for u0, u1 in M: X.box(p, 'brick', f, u0, u1, -.03, thick + .03, base, T)
        for (_, u0), (u1, _) in zip([(0, -.02)] + M, M + [(L + .02, 0)]):
            if u1 - u0 < .1: continue
            u0, u1 = max(0.0, u0 - .02), min(L, u1 + .02); X.box(p, 'brick', f, u0, u1, 0.0, thick, base, S if glass else T)
            if glass: n = max(1, round((u1 - u0) / 1.5)); X.box(p, 'glass_dark', f, u0, u1, .09, .13, lambda u, w: S(u) - .02, T); [X.box(p, 'dark_steel', f, u0 + (u1 - u0) * t / n - .03, u0 + (u1 - u0) * t / n + .03, .06, .16, lambda u, w: S(u) - .01, lambda u, w: T(u) - .003) for t in range(1, n)]
    ab = [.58, 9.1, MID, 24.8, B_ - .58]
    side(.36, B_ - .36, .36, .36, [B_ - .36 - b for b in ab], 63.25, lambda u: 65.25, lambda u: W_[1] - .03)          # west
    side(L_ - .36, .36, L_ - .36, B_ - .36, [b - .36 for b in ab], 64.3, lambda u: 66.78, lambda u: E_[1] - .05)          # east
    side(54.6, .36, L_ - .36, .36, [GRID[12] - 54.6], 64.3, lambda u: 66.8, lambda u: z_('N', 1, 54.6 + u) - .14, glass=False)          # north, east of the stair tower: the ground is higher there
    side(12.4, .36, 41.0, .36, [a - 12.4 for a in GRID[3:9]], 62.8, lambda u: 65.35, lambda u: z_('N', 0, 12.4 + u) - .14, glass=False); f = Frame(*D.at(12.4, .36), D.c, D.s)
    for u in (.75, 3.35, 5.05, 8.15, 9.85, 12.95): X.box(p, 'glass_dark', f, u, u + 1.4, -.02, .05, 65.42, 66.12); X.box(p, 'dark_steel', f, u - .05, u + 1.45, -.055, .04, 65.34, 65.42); X.box(p, 'dark_steel', f, u + .67, u + .73, -.032, .045, 65.41, 66.13)
    side(L_ - .36, B_ - .36, 54.9, B_ - .36, [L_ - .36 - GRID[12]], 64.3, lambda u: 66.78, lambda u: z_('S', 1, L_ - .36 - u) - .14)          # south, the east corner
    side(54.95, B_ - .36, 27.4, B_ - .36, [54.95 - a for a in GRID[6:12]] + [27.25], 63.8, lambda u: z_('S', 0, 54.95 - u) + 1.10, lambda u: z_('S', 1, 54.95 - u) - .14)          # south, behind the canopy
    X.along(p, 'frame', D, cut(prof('N', 0), .6, 53.45, -.10), .3, MID - .10, MID + .10, skirt=63.2)          # the wall under the split: the lower half of the ground lap lies south of it
    X.box(p, 'step', D, 41.1, 46.2, -.42, .04, 64.9, 65.66)          # one step up from the yard, where the rail ends
    c = 'canopy'; H = [(27.2, 33.9, 66.45), (33.9, 38.1, 67.10), (38.1, 42.9, 67.50), (42.9, 48.7, 67.72), (48.7, 54.9, 67.80)]          # the laser sees a flat roof along the south side, 1.9 m deep, in steps, 2 to 2.8 m over the pavement
    for a0, a1, h in H:
        X.box(c, 'coping', D, a0 + (.0 if a0 < 28 else .01), a1, B_ - .40, B_ + 1.90, h - .20, h, dict(top='roof')); n = max(1, round((a1 - a0) / 3.0))
        for i in range(n): a = a0 + (i + .5) * (a1 - a0) / n; X.box(c, 'dark_steel', D, a - .05, a + .05, B_ + 1.70, B_ + 1.80, 63.9, h - .18)

# ---------------------------------------------------------------- the dress of the upper floors
def dress():
    """today: upright timber slats from above the brick to the top, at uneven angles and spacings, as Street View shows them in November 2022 (job 49).  Until about 2019: tall blinds (a file of its own)"""
    R = random.Random(43); ON = prof('N', 5); OS = prof('S', 5); q49 = random.Random(53)
    def slat(f, u, out, z0, z1, turn=0.0):
        """one of them: no two stand quite alike.  f: along the front, outside is b < 0"""
        q = q49; t = math.radians(q.gauss(32, 17) * (1 if q.random() < .86 else -1)) + turn; w = q.uniform(.058, .082); lean = max(-.10, min(.10, q.gauss(0, .045))); z0 = z0 + q.uniform(-.10, .26); z1 = z1 + q.uniform(-.24, .30); d = out + q.uniform(-.045, .045); mat = q.choices(('slat', 'slat_dark', 'slat_tan'), (.56, .22, .22))[0]; c, n = math.cos(t), math.sin(t)
        C = lambda m, z: [(*f.at(u + m + a * c - b * n, d + a * n + b * c), z) for a, b in ((-w, .017), (w, .017), (w, -.017), (-w, -.017))]; X.hexa('slats', mat, C(-lean, z0), C(lean, z1))
    def run(a0, b0, a1, b1, low, top, skip=()):
        L = math.hypot(a1 - a0, b1 - b0); f = Frame(*D.at(a0, b0), *dirn(D, a1 - a0, b1 - b0)[:2]); u = .09
        while u < L - .05:
            if not any(c < u < d for c, d in skip): a, b = D.ab(*f.at(u, 0)); slat(f, u, -.15, low(a, b), top(a, b))
            u += q49.choice((.13, .17, .19, .20, .22, .24, .27, .33)) * q49.uniform(.92, 1.08)          # 0.22 m on average
        m = int(L / .75); v = L / m          # the old ones, some with their broad side out, some edge on
        for i in range(m):
            u = (i + .5) * v
            if any(c - .4 < u < d + .4 for c, d in skip): continue
            a, b = D.ab(*f.at(u, 0)); z0, z1, r = low(a, b), top(a, b), R.random()
            if r < .46: Y.box('blinds', 'louvre', f, u - v * .47, u + v * .47, -.16, -.04, z0, z1)
            elif r < .80: Y.box('blinds', 'louvre_dark', f, u - .06, u + .06, -.46, -.03, z0 + .001, z1 - .001)
            else: Y.box('blinds', 'louvre', f, u - v * .24, u + v * .24, -.28, -.05, z0, z1)
        for k in range(1, 6):          # what they hang on
            zz = lambda a, b: (z_('N', k, a) if b < MID else z_('S', k, a)) - .32
            if abs(b1 - b0) < 1: X.along('slats', 'dark_steel', f, [(u, zz(*D.ab(*f.at(u, 0)))) for u in sorted({0.02, L - .02} | {abs(a - a0) for a in (5.35, 10.35, 48.35, 52.35) if min(a0, a1) < a < max(a0, a1)})], .06, -.055, .02) if not skip else [X.along('slats', 'dark_steel', f, [(u, zz(*D.ab(*f.at(u, 0)))) for u in sorted({c, d} | {abs(a - a0) for a in (10.35, 48.35, 52.35) if c < abs(a - a0) < d})], .06, -.055, .02) for c, d in ((.02, skip[0][0]), (skip[0][1], L - .02))]
            else: z = (W_[k + 1] if a0 < 9 else E_[k]) - .26; X.box('slats', 'dark_steel', f, .02, L - .02 if (k < 5 or a0 > 9) else L - .02, -.055, .02, z - .06, z) if not (k == 5 and a0 < 9) else X.box('slats', 'dark_steel', f, B_ - MID + .05, L - .02, -.055, .02, z - .06, z)
    tn = lambda a, b: on(ON, a) + 1.10; ts = lambda a, b: on(OS, a) + 1.10
    run(13.2, 0, L_, 0, lambda a, b: z_('N', 0, a) - .42 if a < 41 else z_('N', 1, a) - .42, tn, skip=[(32.9, 41.5)])          # north, left free by the stair tower
    run(L_, 0, L_, B_, lambda a, b: E_[1] - .36, lambda a, b: E_[5] + 1.19); run(L_, B_, 0, B_, lambda a, b: z_('S', 1, a) - .42, ts, skip=[(33.8, 39.2)]); run(0, B_, 0, 0, lambda a, b: W_[1] - .36, lambda a, b: (W_[6] if b < MID else W_[5]) + 1.22, skip=[])
    t = 20.0
    while t < 340.5:          # round the tower: from the brick to the top turn
        up = max(u for u in (t + 360.0 * j for j in range(0, 6)) if u <= TOP_T + 1); lo = road_z(RO, t + 360) - .42 if t <= 280 else road_z(RO, t + 360) - .36; f = Frame(*W(RO + .17, t), *dirn(D, math.cos(math.radians(t)), math.sin(math.radians(t)))[:2]); slat(f, 0.0, 0.0, lo, road_z(LO, up) + 1.17); t += math.degrees(q49.choice((.13, .17, .19, .20, .22, .24, .27, .33)) * q49.uniform(.92, 1.08) / RO)
    sweep(X, 'slats', 'dark_steel', [RO + .02, RO + .075], lambda r, t: road_z(RO, t) - .12, lambda r, t: road_z(RO, t) - .18, nodes(382, 1778))

def hedge():
    """a clipped evergreen hedge west and north of the north-east stair tower, where the laser saw its flat top: 68.5 m at the yard, 68.2 m at the corner, 67.8 m at the east end"""
    q = random.Random(7)
    def arm(P, side, wide, flip=True):          # P: [(a, b, z of its top, z of its foot)]; side: the way to its right, (da, db)
        H = wide / 2; S = []
        for a, b, z1, z0 in P:
            j = lambda: q.uniform(-.045, .045); S.append([(*D.at(a + side[0] * o, b + side[1] * o), z) for o, z in ((-H + j(), z0), (-H + j(), z1 - .16 + j()), (-H + .13, z1 + j() * .7), (0.0 + j(), z1 + j()), (H - .13, z1 + j() * .7), (H + j(), z1 - .16 + j()), (H + j(), z0))])
        n = len(S[0])
        for A, B in zip(S, S[1:]):
            for i in range(n):
                k = (i + 1) % n
                for T in ((A[i], B[i], B[k]), (A[i], B[k], A[k])): X.face('hedge', 'hedge', T[::-1] if flip else T)          # (bent a little, so in threes)
        for E, turn in ((S[0], False), (S[-1], True)): m = E[3]; [X.face('hedge', 'hedge', t[::-1] if turn != flip else t) for t in ((m, E[i], E[(i + 1) % n]) for i in range(n) if i not in (2, 3))]
    lin = lambda L, n: [tuple(on([(k / (len(L) - 1), p[c]) for k, p in enumerate(L)], i / n) for c in range(4)) for i in range(n + 1)]
    arm(lin([(45.45, -1.15, 68.52, 65.2), (45.45, -5.5, 68.40, 65.9), (45.45, -10.0, 68.16, 66.0)], 9), (1, 0), 1.50); arm(lin([(46.00, -9.28, 68.19, 65.9), (51.0, -9.28, 67.99, 66.1), (55.9, -9.28, 67.80, 66.3)], 10), (0, 1), 1.46)

# ---------------------------------------------------------------- bays, lamps, signs
B = Bays(X); AN, AS, AW, AE = 8.70, 24.96, 7.90, 55.90          # the middles of the ways: north and south half (b), west and east end (a)
def bays():
    def row(k, h, nose, aisle, out=()):
        p = LEVEL(k); d = 1 if aisle > nose else -1; f = lambda a, b: z_(h, k, a); free = [i for i in range(24) if i not in out and not (h == 'N' and nose > 9 and i < 4)]
        for i in range(25):
            if i in free or i - 1 in free: X.line(p, 'line', D, (.7 + 2.4 * i, nose + d * .35), (.7 + 2.4 * i, aisle), .10, f)
        for i in free:
            a = .7 + 2.4 * (i + .5); b = (nose + aisle) / 2; E, N = D.at(a, b); s = (z_(h, k, a + .5) - z_(h, k, a - .5)); B.L.append(dict(E=round(E, 2), N=round(N, 2), z=round(z_(h, k, a), 3), heading=round(D.heading(0, -d), 1), roll=round(math.degrees(math.atan(s)) * d, 2), deck=k, blue=False))
    for k in range(LAPS):
        p = LEVEL(k); low = {0, 1}; row(k, 'N', .95, 5.75, low | {2, 3, 20, 21} | ({17, 18, 19} if k == 0 else set())); row(k, 'N', MID - .50, MID - 5.30, low | {2, 3, 22, 23}); row(k, 'S', MID + .47, MID + 5.27, low | {2, 3, 22, 23}); row(k, 'S', B_ - .95, B_ - 5.75, low | {8} | ({2, 3, 4} if k == 0 else set()))
        for h, b0 in (('N', 1.9), ('S', 17.6)):          # the west wall: six bays on each half
            for i in range(7): X.line(p, 'line', D, (.97, b0 + 2.4 * i), (5.34, b0 + 2.4 * i), .10, lambda a, b: z_(h, k, a))
            for i in range(6): E, N = D.at(3.02, b0 + 2.4 * (i + .5)); B.L.append(dict(E=round(E, 2), N=round(N, 2), z=round(z_(h, k, 3.02), 3), heading=round(D.heading(-1, 0), 1), roll=0.0, deck=k, blue=False))
        # ways: arrows on the floor
        ar = lambda h, a, b, da, db: X.arrow(p, 'line', D, a, b, da, db, lambda u, v: z_(h, k, u))
        [ar('N', a, AN, -1, 0) for a in (17.5, 31.9, 43.9)]; [ar('S', a, AS, 1, 0) for a in (15.1, 29.5, 43.9)]; ar('S', AE, 18.5, 0, -1); k < 5 and ar('N', AW, 13.2, 0, 1); k and ar('N', AW + .2, 4.0, 0, -1); k or ar('S', AW, 31.0, 0, -1)
        k and X.line(p, 'line', D, (OPEN[0] + .1, 1.05), (OPEN[1] - .1, 1.05), .20, lambda a, b: z_('N', k, a))
        for i, a in enumerate(GRID[2:12:2]):          # which floor this is, on the columns in the middle
            for s, h in ((-1, 'N'), (1, 'S')) if k < 5 else (): plate(X, p, D, a, MID + s * .25, 0, s, z_(h, k, a) + 1.72, .46, .46, str(k), .32)
        plate(X, p, D, .66, 9.1, 1, 0, W_[k + 1] + 1.85, .60, .46, str(k + (k < 5)), .32) if k < 5 else None
        # lamps under the floor above; boards on its beams
        for h in ('N', 'S'):
            if k == 5: continue
            for a in [g + 2.4 for g in GRID[2:11]]:
                for b in ((3.9, 12.6) if h == 'N' else (21.3, 29.8)):
                    if GRID.index(round(a - 2.4, 2)) % 2 == (b in (12.6, 21.3)): lamp(X, p, D, a, b, z_(h, k + 1, a) - SLAB - .012, 1.5)
        if k < 5:
            for b in (4.5, 12.0, 21.5, 29.0): lamp(X, p, D, 3.1 if b in (4.5, 21.5) else 7.9, b, (W_[k + 2] if b < MID else W_[k + 1]) - SLAB - .012, 1.5, across=True)
            for b in (5.0, 15.0, 25.0): lamp(X, p, D, 55.9, b, E_[k + 1] + .03 - SLAB - .02, 1.5, across=True)
            u = lambda h, a: z_(h, k + 1, a) - BEAM + .02
            if k: board(X, p, D, 15.1, AN, -1, 0, u('N', 15.1), 'WAY OUT >', high=.16); board(X, p, D, 19.9, AN, -1, 0, u('N', 19.9), '< MORE SPACES', high=.13)
            board(X, p, D, 34.3, AS, 1, 0, u('S', 34.3), '< MORE SPACES', high=.13); board(X, p, D, 15.1, AS + 1.2, 1, 0, u('S', 15.1), 'STAIRS >', 'sign_green', .14); board(X, p, D, 43.9, AN - 1.0, 1, 0, u('N', 43.9), '< LIFTS', 'sign_green', .14)
    z = lambda h, a: z_(h, 5, a)
    for a in (19.9, 43.9):          # the top deck's lamps, and the way out written on a post
        X.rod(LEVEL(5), 'galvanised', (*D.at(a, MID - .355), z('N', a) - .02), (*D.at(a, MID - .355), z('N', a) + 5.0), .06); X.bar(LEVEL(5), 'galvanised', (*D.at(a, MID - 1.1), z('N', a) + 5.0), (*D.at(a, MID + .4), z('N', a) + 5.0), .06, .06)
        for s in (-1, 1): plate(X, LEVEL(5), D, a, MID - .355 + s * .07, 0, s, z('N', a) + 2.0, .46, .46, '5', .32); b = MID - .355 + s * .95; X.box(LEVEL(5), 'lamp_body', D, a - .13, a + .13, b - .28, b + .28, z('N', a) + 4.965, z('N', a) + 5.075); X.face(LEVEL(5), 'lamp', [(*D.at(a + u, b + v), z('N', a) + 4.957) for u, v in ((-.11, -.25), (.11, -.25), (.11, .25), (-.11, .25))])
    X.box(LEVEL(5), 'galvanised', D, 10.56, 10.64, .46, .54, W_[6] + 1.0, W_[6] + 2.9); X.box(LEVEL(5), 'sign_blue', D, 10.64, 10.68, .05, 1.45, W_[6] + 2.25, W_[6] + 2.72); X.write(LEVEL(5), 'white', (*D.at(10.68 + PAINT, .75), W_[6] + 2.485), dirn(D, 0, -1), (0, 0, 1), .17, 'WAY OUT >')
spiral(); foot(); decks(); columns(); ground(); SOUTH.build(); NORTH.build(); link(); bays(); dress(); hedge()

def routes():
    """the way of a car's back axle: in at the low south-west corner, up six laps, down the round tower, out to the yard.  A second one: in from the yard, by the tower's foot, and on to the first lap.  And the ways on foot"""
    R, q, x = 5.0, 7.40, AW + .40; L = lambda *p: [D.at(*c) for c in p]; a = L((AW, B_ + 6.0), (AW, AS), (AE, AS), (AE, AN), (x, AN)); phi = math.radians(-FOOT); line = lambda s: G.at(s, 7.45)
    for k in range(1, 6): a += L((x, AS), (AE, AS), (AE, AN), (x if k < 5 else AW, AN))
    R1, q1 = 6.5, 7.90; yc = CB + math.sqrt((q1 + R1) ** 2 - (AW + R1 - CA) ** 2); up = way(a + L((AW, yc)), R); c = np.array([AW + R1, yc]); e0 = math.pi; e1 = math.atan2(CB - yc, CA - c[0]); e1 += 2 * math.pi if e1 < 0 else 0          # in (a, b): from due west of its middle over north to where it touches the spiral
    turn = [D.at(c[0] + R1 * math.cos(w), c[1] + R1 * math.sin(w)) for w in np.linspace(e0, e1, 90)]; t1 = 1800 - math.degrees(math.atan2(c[0] - CA, yc - CB)); ease = lambda t: q + (q1 - q) * (lambda u: 1 - u * u * (3 - 2 * u))(min(1.0, (t1 - t) / 40.0)); ring = [W(ease(t), t) for t in np.arange(t1, FOOT, -1.0)] + [W(q, FOOT)]; out = [G.at(v, q) for v in np.arange(.5, 21.9, .5)]
    car = np.concatenate([up, turn, ring, out]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(car, axis=0).T))]; m = np.r_[True, np.diff(d) > 1e-6]; t = np.arange(0, d[-1], .1); car = np.c_[np.interp(t, d[m], car[m, 0]), np.interp(t, d[m], car[m, 1])]
    two = way([line(21.8), line((x - CA - 7.45 * math.sin(phi)) / math.cos(phi))] + L((x, AS), (34.0, AS)), R); return car, two, SOUTH.ways() + NORTH.ways([(4.55, 7.12), (6.2, 7.12)])
if __name__ == '__main__':
    feet(X, [D.at(*c) for c in ((.3, .3), (L_ - .3, .3), (L_ - .3, B_ - .3), (.3, B_ - .3))], os.path.join(HERE, '..', 'in', 'ground_drum.csv.gz'), 'coping'); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'drum_r2.json.gz')); Y.save(os.path.join(HERE, 'out', 'drum_r2_blinds.json.gz')); used = {m for s in (X, Y) for q in s.P.values() for m in q}; json.dump(materials(used), open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); q = random.Random(43); L = [dict(p, take=round(q.random(), 3)) for p in B.L]; n = [sum(p['deck'] == k for p in L) for k in range(LAPS)]
    hours = ('8', '11', '14', '18', '22'); busy = {'8': [.60, .55, .45, .30, .15, .04], '11': [.60, .50, .40, .25, .10, .03], '14': [.60, .50, .40, .25, .10, .03], '18': [.70, .65, .55, .40, .20, .05], '22': [.80, .75, .65, .50, .30, .08]}
    json.dump(dict(what='A place is taken at an hour if its number "take" is below the share of its deck at that hour.  deck = lap, 0 on the ground to 5 on top.  "share" is 0 everywhere, as decided.  "share_if_used": my own guess for a house whose places belong to people who live near it.  heading: compass, the car stands nose in; E, N the middle of the bay; z the floor there; roll: degrees, the right side up, because the floor slopes along the row.', bays=n, share={h: [0.0] * LAPS for h in hours}, share_if_used=busy, taken={h: sum(p['take'] < s[p['deck']] for p in L) for h, s in busy.items()}, places=L), open(os.path.join(HERE, 'cars.json'), 'w'), indent=0)
    car, two, foot_ = routes(); r = lambda w: [[round(float(v), 3) for v in p] for p in w]; json.dump(dict(car={'in at the south-west corner, up six laps, down the tower, out to the yard': [r(car), W_[0]], 'in from the yard by the foot of the tower': [r(two), 66.30]}, foot=foot_), open(os.path.join(HERE, 'routes.json'), 'w')); C = lambda f, a, b: [round(v, 2) for v in f.at(a, b)]
    json.dump(dict(what='How it stands on the ground.  The made-up house that stands here now goes.  E, N; z in metres', credit=CREDIT,
        ground=[dict(what='the ground has to lie at 63.9 m or lower inside this outline: the lowest floor lies on it, 64.12 m at its west end', outline=[C(D, *c) for c in ((.3, .3), (L_ - .3, .3), (L_ - .3, B_ - .3), (.3, B_ - .3))], z=63.9), dict(what='the same inside the round tower', middle=[486687.53, 169466.68], radius=10.4, z=61.0)],
        openings=[dict(zip(('what', 'from', 'to', 'z'), v)) for v in [('end of the way in: the road joins the yard here, both ways', C(G, 22, RI), C(G, 22, RO), [66.14, 66.30]), ('door of the south stair tower', C(SOUTH.f, 3.4, .2), C(SOUTH.f, 4.5, .2), [64.40, 66.6]), ('door by the north-east stair tower, to the yard', C(D, 49.0, -1.7), C(D, 49.0, -.5), [65.56, 67.7]), ('no rail here: one step up from the yard to the lowest floor', C(D, 41.1, 0), C(D, 46.2, 0), [65.5, 65.83]), ('open at the south-west corner: floor and ground at one height', C(D, .7, B_), C(D, 19.9, B_), [64.1, 64.5])]],
        heights=dict(west_end=W_, east_end=E_, top_of_rails=[round(W_[6] + 1.06, 2), round(W_[5] + 1.06, 2), round(E_[5] + 1.15, 2)], stair_towers=[82.98, 84.02], motor_room=87.42, roof_in_the_round_tower=69.42)), open(os.path.join(HERE, 'openings.json'), 'w'), indent=1)
    by = {p: sum(len(m['f']) for m in q.values()) for p, q in X.P.items()}; print('%d triangles: %s' % (X.n, ', '.join('%s %d' % z for z in by.items()))); print('blinds: %d triangles' % Y.n); print('%d bays: %s' % (sum(n), n)); print('%.0f and %.0f metres of driving' % (len(car) / 10, len(two) / 10))
