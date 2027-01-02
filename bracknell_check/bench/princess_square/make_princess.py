"""Princess Square inside, as it has looked since the makeover of 2020 (job 51).     Claude, 1 January 2027, for Project Bracknell.
    python make_princess.py          needs numpy, scipy, shapely, mapbox-earcut (and ../carparks/kit.py)
writes out/princess_square.json.gz, materials.json, routes.json, lights.json, places.json

Its own axes: x east along the building, y north, z = 0 on the hall's floor; the zero point is the south-west corner of the opening in the upper floor.  PLACE says where that lies in the town: one line moves and turns everything.
Measured out of four press photos (FOUND.md): the opening, gallery, band, columns, ceiling, both lanterns, escalators, the fronts round the hall.  Read off plans: the malls.  Made up: the insides of the shops, colours of their signs, the trees on the sheets, lamps in the malls."""
import json, math, os, random, sys
import numpy as np
import mapbox_earcut as EC
from scipy.spatial import Delaunay
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box as BOX
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'carparks')); from kit import GLYPH, Frame, PAINT, Shape, STUFF, _g, materials; PAINT = .0068          # in this file's units: 6 mm
GLYPH.update(J=_g(3, '36 31 20 10 01'), Q=_g(3, '10 01 05 16 26 35 31 20 10,22 30'), Z=_g(3, '06 36 00 30'))
PLACE = dict(E=486945.41, N=169197.26, turn=100.23, floor=76.28, scale=.935)          # by the laser's points, good to 0.2 m: FOUND.md, "Measured again".  turn: compass bearing of x.  Every number below counts in units of 0.935 m, as the photos gave them; Metres makes them true
RISE = .90          # so much the mall to The Deck climbs (the council's drawing: The Deck's floor is at 77.12 m); a guess how
# ---------------------------------------------------------------- sizes, all in metres over the hall's floor
UP = 5.4; EDGE = 5.5; BAND = 4.0; LOW = 3.35; CEIL = 11.1; NCEIL = 8.7
OPEN = [(1.9, 0.0), (30.4, 0.0), (34.0, 3.2), (34.0, 12.8), (22.4, 24.4), (2.8, 24.4), (0.0, 21.2), (0.0, 3.7)]          # the opening in the upper floor, counter-clockwise
S_UP, W_UP, N_UP, E_UP, NE_UP = -4.0, -5.5, 30.4, 38.0, 39.6          # fronts on the upper floor
S_LO, N_LO, W_LO, E_LO = -2.3, 24.4, 0.0, 36.3          # and on the ground
COLS = [-2.0, 3.2, 8.5, 14.0, 19.9, 26.8, 34.3]          # the white columns in the north, as three photos show them: not quite evenly set
BEAM = (18.5, 24.0, 10.3)          # the wide white beam from south to north: west side, east side, underside
LW = (6.3, 10.75, 9.25); RINGS = (12, 10.42, .82, 4.75, .23)          # western lantern: middle, half the slot's side; rings: how many, the lowest one's height, steps, half its side, how much each next one is smaller
LE = (27.9, 39.6, -2.5, 20.4)          # eastern lantern's slot
ESC = dict(x=21.7, y=7.0, half=1.60, flat0=1.7, slope0=2.5, slope1=2.5 + UP / math.tan(math.radians(30)), flat1=12.65, end=14.3)          # the pair of escalators: the middle of its lower end; it runs to the north-east
DOOR_E = 75.2; MALL_E = (17.0, 24.4); MALL_N = (1.7, 7.8); MALL_N_END = 85.6; LOBBY = 46.0; SW_END = -20.6; FRONT = ((79.35, 15.5), (78.79, 24.3))          # FRONT: outer face of the frame over the doors on Braccan Walk, its south and north end; the laser has it 4 degrees askew
Z0 = PLACE['floor']; F = Frame(PLACE['E'], PLACE['N'], math.sin(math.radians(PLACE['turn'])), math.cos(math.radians(PLACE['turn']))); R = random.Random(51); K = PLACE['scale']
def true(p): return [c + K * (q - c) for q, c in zip(p, (PLACE['E'], PLACE['N'], PLACE['floor']))]
class Metres(Shape):
    """what is drawn in units of the photos is written down in metres; u and v stay as they are"""
    def add(s, piece, mat, V, F, UV): super().add(piece, mat, [true(p) for p in V], F, UV)
X = Metres((round(PLACE['E']), round(PLACE['N'])))
STUFF.update({
 'floor_tiles': ((222, 220, 214), .26, 'large tiles, white with light and middle grey ones; u along the tiles'), 'wall_white': ((238, 237, 233), .78, 'white walls and ceilings'), 'slats': ((206, 205, 201), .70, 'ceiling of fine white slats, black between them; they run along v'),
 'black_slot': ((12, 12, 13), .75, 'the black slots in the ceiling, black grilles, the dark behind the timber slats'), 'spot': ((255, 246, 226), .4, 'small round lamps: they glow, 3500 K'), 'timber': ((172, 127, 74), .55, 'slats of the band, the pilasters, the escalators: warm brown timber; grain along v'),
 'gold': ((205, 158, 84), .42, 'the frames hanging in the lanterns: aluminium that looks like golden timber'), 'ring_dark': ((72, 44, 30), .45, 'the lowest frame, dark brown'), 'led': ((255, 190, 214), .4, 'rows of lamps along the frames: they glow in the colour of the hour'), 'sheets': ((196, 196, 196), .45, 'sloping sheets of the lanterns, white metal with small holes, trees where the holes are missing; they glow in the colour of the hour, strongest at their lower edge (v = 0)'),
 'sheet_back': ((96, 98, 102), .7, 'their backs'), 'steel_tube': ((62, 64, 70), .38, 'steel tubes and the bars of the glass roofs, dark'), 'lantern_glass': ((176, 200, 214), .08, 'windows and glass strips of the lanterns, see-through.  If your outside is closed there, let them glow by day'), 'dark_panel': ((40, 40, 52), .6, 'dark walls at the south and east end of the eastern lantern'), 'cap_dark': ((64, 68, 76), .7, 'underside of the roofs over the lanterns, dark boards'),
 'rail_glass': ((206, 226, 220), .05, 'glass round the opening, along the escalators, in doors: see-through, a little green'), 'oak_rail': ((170, 124, 74), .40, 'handrails, oak'), 'brushed': ((176, 178, 180), .32, 'brushed steel: skirtings, feet of the pilasters, escalators'), 'esc_step': ((104, 106, 110), .45, 'steps of the escalators, grooved metal'), 'rubber': ((18, 18, 19), .5, 'black handrails of the escalators'), 'mat': ((58, 59, 62), .95, 'dark mats'), 'line_light': ((255, 250, 236), .4, 'lines of light along the escalators'),
 'front_dark': ((34, 35, 38), .45, 'frames of shop fronts, dark'), 'front_white': ((232, 232, 230), .45, 'white frames, posts of windows'), 'shop_glass': ((214, 224, 224), .04, 'shop windows, clear glass'), 'dark_glass': ((16, 18, 22), .06, 'dark glass one cannot see through: the gym, the lift doors\' surrounds'), 'shutter': ((216, 216, 213), .5, 'roller shutters, white'), 'shutter_dark': ((44, 42, 42), .5, 'roller shutters, dark'),
 'shop_wall': ((226, 224, 219), .8, 'walls inside the shops'), 'shop_floor': ((168, 160, 148), .55, 'floors inside the shops'), 'wood_floor': ((158, 122, 84), .5, 'timber floors inside the shops'), 'shelf': ((222, 222, 218), .55, 'shelves, counters, white'), 'counter': ((120, 84, 54), .5, 'counters and tables, timber'), 'chair': ((40, 41, 45), .6, 'chairs, dark'),
 'goods': ((150, 130, 110), .55, 'shelves with goods'), 'clothes': ((130, 110, 110), .85, 'clothes on rails'), 'books': ((130, 110, 90), .8, 'shelves with books'), 'cards': ((160, 140, 130), .6, 'greeting cards, games'), 'keys': ((196, 170, 50), .5, 'a yellow board with keys'), 'screen': ((24, 104, 170), .25, 'the screen with the buses: it glows'), 'mirror': ((200, 206, 208), .03, 'mirrors'), 'poster': ((236, 234, 228), .6, 'plain light boards'),
 's_red': ((168, 22, 40), .45, 'sign'), 's_teal': ((12, 98, 108), .45, 'sign'), 's_blue': ((20, 74, 152), .45, 'sign'), 's_black': ((26, 24, 26), .45, 'sign'), 's_plum': ((74, 18, 46), .5, 'sign, and the dark wall at the lifts'), 's_green': ((108, 134, 30), .5, 'green signs that hang over the ways'), 's_lime': ((156, 192, 36), .5, 'lime green walls by the lifts upstairs'), 's_cream': ((232, 224, 204), .5, 'sign'), 's_orange': ((214, 104, 28), .45, 'sign'),
 'portal_metal': ((170, 184, 204), .35, 'light blue-grey metal of the frame over the doors on Braccan Walk'), 'larch': ((188, 170, 144), .7, 'upright boards over the doors, pale timber; grain along v'), 'violet': ((196, 92, 232), .4, 'thin lines of violet light between them: they glow'),
})
PICTURES = dict(floor_tiles=dict(picture='pictures/floor_colour.jpg', tile_m=[round(7.2 / PLACE['scale'], 3)] * 2), slats=dict(picture='pictures/slats_colour.jpg', normal='pictures/slats_normal.jpg', tile_m=[.4, .4]), timber=dict(picture='pictures/timber_colour.jpg', tile_m=[1.0, 2.0]), sheets=dict(picture='pictures/sheets_colour.jpg', tile_m=[8.6, 6.6]), goods=dict(picture='pictures/goods_colour.jpg', tile_m=[2.0, 2.0]), clothes=dict(picture='pictures/clothes_colour.jpg', tile_m=[2.0, 2.0]), books=dict(picture='pictures/books_colour.jpg', tile_m=[2.0, 2.0]), cards=dict(picture='pictures/cards_colour.jpg', tile_m=[2.0, 2.0]), keys=dict(picture='pictures/keys_colour.jpg', tile_m=[1.0, 1.0]), screen=dict(picture='pictures/screen_colour.jpg', tile_m=[1.6, .9]), shutter=dict(normal='pictures/shutter_normal.jpg', tile_m=[.3, .3]), shutter_dark=dict(normal='pictures/shutter_normal.jpg', tile_m=[.3, .3]))
GLOW = dict(lamp=14.0, spot=30.0, led=6.0, sheets=1.0, screen=2.0, line_light=4.0, violet=5.0)          # how strongly, compared with a white wall in the hall; the look script uses these
# ---------------------------------------------------------------- shapes in the hall's own axes
def at(x, y, z): return (*F.at(x, -y), z + Z0)
def dirn(x, y): return x * F.c - y * F.s, x * F.s + y * F.c, 0.0
def bx(p, m, x0, x1, y0, y1, z0, z1, mats=None):
    """a box; sides in mats: 0 south, 1 east, 2 north, 3 west"""
    h = lambda z: (lambda a, b: z(a, -b) + Z0) if callable(z) else z + Z0; X.box(p, m, F, x0, x1, -y1, -y0, h(z0), h(z1), mats)
def rod(p, m, P, Q, r, n=6): X.rod(p, m, at(*P), at(*Q), r, n)
def bar(p, m, P, Q, w, h, up=(0, 0, 1)): X.bar(p, m, at(*P), at(*Q), w, h, up)
def turned(P, t): return [(y, x) for x, y in P] if t else list(P)
def flat(p, g, z0, z1, mat, turn=0, **m):
    """a slab over a shape of shapely; z0, z1 numbers or functions of (x, y); u, v = x, y, or y, x with turn; m: top, bottom, side, hole"""
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'Polygon' or q.area < .004: continue
        r = [list(q.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in q.interiors]; r = [c if (i == 0) == Polygon(c).exterior.is_ccw else c[::-1] for i, c in enumerate(r)]; V = np.array([c for k in r for c in k], float); T = EC.triangulate_float64(V, np.cumsum([len(k) for k in r]).astype(np.uint32)).reshape(-1, 3)
        if len(T) and np.cross(V[T[0][1]] - V[T[0][0]], V[T[0][2]] - V[T[0][0]]) < 0: T = T[:, ::-1]
        h = lambda z, c: z(*c) if callable(z) else z; top, low = [at(*c, h(z1, c)) for c in V], [at(*c, h(z0, c)) for c in V]; uv = turned(V.tolist(), turn); X.add(p, m.get('top', mat), top, [tuple(t) for t in T], uv); X.add(p, m.get('bottom', mat), low, [tuple(t[::-1]) for t in T], uv); k = 0
        for i, c in enumerate(r):
            for j in range(len(c)): a, b = k + j, k + (j + 1) % len(c); X.face(p, m.get('hole' if i else 'side', m.get('side', mat)), [low[a], low[b], top[b], top[a]])
            k += len(c)
def pull(p, mat, f, P, b0, b1, mats=None, z=True):
    """a profile [(a, z)] in frame f, drawn from b0 to b1.  mats: {index of an edge: material}"""
    P = list(P); P = P if Polygon(P).exterior.is_ccw else P[::-1]; b0, b1 = min(b0, b1), max(b0, b1); V = np.array(P, float); T = EC.triangulate_float64(V, np.array([len(P)], np.uint32)).reshape(-1, 3); T = T if np.cross(V[T[0][1]] - V[T[0][0]], V[T[0][2]] - V[T[0][0]]) > 0 else T[:, ::-1]; lo, hi = ([(*f.at(a, b), h + Z0) for a, h in P] for b in (b0, b1))
    X.add(p, mat, hi, [tuple(t) for t in T], V); X.add(p, mat, lo, [tuple(t[::-1]) for t in T], V)
    for i in range(len(P)): j = (i + 1) % len(P); X.face(p, (mats or {}).get(i, mat), [hi[j], hi[i], lo[i], lo[j]])
def along(x, y, dx, dy): return Frame(*F.at(x, -y), *dirn(dx, dy)[:2])          # a frame that begins at (x, y); a runs to (dx, dy), b to the right of it
GY = along(0.0, 0.0, 0.0, 1.0)          # a = y, b = x
def words(p, mat, x, y, z, face, high, text, **k):
    """letters on an upright place that looks to 'face' = (dx, dy)"""
    X.write(p, mat, at(x, y, z), dirn(-face[1], face[0]), (0, 0, 1), high, text, **k)
def line(P): return [(P[i], P[(i + 1) % len(P)]) for i in range(len(P))]
def spot(p, x, y, z, r=.055, rim=True, n=8):
    """a round lamp that shines down, its face 6 mm under the ceiling at z"""
    P = [at(x + r * math.cos(2 * math.pi * i / n), y - r * math.sin(2 * math.pi * i / n), z - .008) for i in range(n)]; X.add(p, 'spot', P, [(0, i, i + 1) for i in range(1, n - 1)], [[0, 0]] * n); LIGHTS.append(dict(kind='spot', at=[round(v, 2) for v in at(x, y, z - .05)]))
LIGHTS = []
# ---------------------------------------------------------------- where the escalators meet the edge
AX = (math.sqrt(.5), math.sqrt(.5)); SD = (-AX[1], AX[0])          # along them, and to their left
def es(s, l, z): return ESC['x'] + AX[0] * s + SD[0] * l, ESC['y'] + AX[1] * s + SD[1] * l, z
GAP = Polygon([es(s, l, 0)[:2] for s, l in ((6.0, -ESC['half']), (15.0, -ESC['half']), (15.0, ESC['half']), (6.0, ESC['half']))])
OP = Polygon(OPEN)
ZN = [(24.4, 0.0), (28.0, 0.0), (32.0, .03), (74.0, RISE - .03), (78.0, RISE), (MALL_N_END + .2, RISE)]          # the floor of the mall to the north
def zn(y): return float(np.interp(y, [q[0] for q in ZN], [q[1] for q in ZN]))
UPPER = unary_union([Polygon([(W_UP, S_UP), (E_UP, S_UP), (E_UP, 11.2), (NE_UP, 11.2), (NE_UP, N_UP), (W_UP, N_UP)]), BOX(E_UP - .1, -3.08, 46.0, 3.4)])
def grow(d): return OP.buffer(d, join_style=2, mitre_limit=9)
# ---------------------------------------------------------------- floors, and the slab of the upper floor
def floors():
    p = 'floors'; hall = unary_union([BOX(W_LO, S_LO, E_LO, N_LO), BOX(SW_END, S_LO, W_LO + .1, 4.4), Polygon([(-6.03, 4.3), (.1, 4.3), (.1, 9.18), (0.0, 9.18), (-6.03, 4.457)]), BOX(E_LO - .1, MALL_E[0], DOOR_E + .3, MALL_E[1]), BOX(E_LO - .1, S_LO, LOBBY, 3.9), BOX(MALL_N[0], N_LO - .1, MALL_N[1], 28.0)])
    flat(p, hall, -.25, 0.0, 'floor_tiles', 1, side='wall_white', bottom='sheet_back'); X.along(p, 'floor_tiles', GY, [(y, z + Z0) for y, z in ZN[1:]], .25, *MALL_N, dict(bottom='sheet_back', side='wall_white'))
    p = 'gallery'; flat(p, UPPER.difference(OP), LOW, UP, 'wall_white', 1, top='floor_tiles'); edge = grow(.25).difference(OP).difference(GAP); flat(p, edge, UP - .02, EDGE, 'wall_white'); flat(p, grow(.22).difference(OP), LOW - .10, LOW + .01, 'wall_white')
    flat(p, grow(.03).difference(grow(-.025)).difference(GAP), BAND + .012, EDGE - .03, 'black_slot')
    ceil = unary_union([BOX(E_LO - .05, MALL_E[0] - .2, DOOR_E + .1, MALL_E[1] + .2), BOX(SW_END, S_LO - .2, W_UP + .05, 4.55), BOX(-6.4, 4.4, W_UP + .05, 5.2), BOX(37.9, S_LO - .2, LOBBY + .12, 4.0)]).difference(UPPER.buffer(-.03)); flat('malls', ceil, LOW + .001, LOW + .2, 'wall_white')
def lamps_below():
    """round lamps under the gallery and in the malls"""
    p = 'malls'
    for x in np.arange(2.0, 34.5, 2.4): spot(p, x, -1.15, LOW)
    for y in np.arange(5.0, 23.0, 2.4): spot(p, 35.2, y, LOW)
    for x in np.arange(37.6, DOOR_E - .8, 2.5): [spot(p, x, y, LOW) for y in (18.7, 22.7)]
    for x in np.arange(SW_END + 1.2, 0.0, 2.5): [spot(p, x, y, LOW) for y in (-.6, 2.7)]
    for x in np.arange(37.6, LOBBY - .6, 2.5): spot(p, x, .8, LOW)
    for x, y in ((1.2, 1.0), (.9, 23.4), (32.6, 1.0), (31.5, 21.5), (28.0, 23.3), (33.3, 18.5)): spot(p, x, y, LOW)
# ---------------------------------------------------------------- the band of timber slats, folded in shallow triangles
def cut(S):
    """triangles for a small polygon, chosen so that the smallest one is as large as can be (no slivers that vanish when the numbers are rounded)"""
    n = len(S); B = {(i, i + 1): (9.0, ()) for i in range(n)}; size = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    for w in range(2, n):
        for i in range(n - w): j = i + w; B[i, j] = max(((min(size(S[i], S[k], S[j]), B[i, k][0], B[k, j][0]), B[i, k][1] + B[k, j][1] + ((i, k, j),)) for k in range(i + 1, j)), key=lambda q: q[0])
    assert B[0, n - 1][0] > 2e-5, S; return B[0, n - 1][1]
def slat(C, t, n, half, prof, z0, z1, q):
    """one upright slat: prof = [(z, depth)], its back on the line C; t along the edge, n out of it.  Returns corners, triangles, u v"""
    V, T, U = [], [], []; u0, v0 = q.random(), q.random() * 2; K = len(prof) - 1
    def put(P, uv, tri): k = len(V); V.extend(P); U.extend(uv); T.extend([tuple(k + i for i in f) for f in tri])
    P = lambda a, d, z: at(C[0] + t[0] * a * half + n[0] * d, C[1] + t[1] * a * half + n[1] * d, z)
    for (za, da), (zb, db) in zip(prof, prof[1:]): put([P(1, da, za), P(-1, da, za), P(-1, db, zb), P(1, db, zb)], [[u0, za + v0], [u0 + 2 * half, za + v0], [u0 + 2 * half, zb + v0], [u0, zb + v0]], [(0, 1, 2), (0, 2, 3)])
    put([P(-1, -.012, z0), P(1, -.012, z0), P(1, -.012, z1), P(-1, -.012, z1)], [[0, 0]] * 4, [(0, 1, 2), (0, 2, 3)]); S = [(-.012, z0)] + [(d, z) for z, d in prof] + [(-.012, z1)]; tri = cut(S)
    put([P(1, d, z) for d, z in S], [[u0 + d, z + v0] for d, z in S], [tuple(map(int, f)) for f in tri]); put([P(-1, d, z) for d, z in S], [[u0 - d, z + v0] for d, z in S], [tuple(map(int, f[::-1])) for f in tri])
    d0, d1 = prof[0][1], prof[-1][1]; put([P(-1, -.012, z1), P(1, -.012, z1), P(1, d1, z1), P(-1, d1, z1)], [[0, 0], [.05, 0], [.05, d1], [0, d1]], [(0, 1, 2), (0, 2, 3)]); put([P(-1, -.012, z0), P(-1, d0, z0), P(1, d0, z0), P(1, -.012, z0)], [[0, 0], [0, d0], [.05, d0], [.05, 0]], [(0, 1, 2), (0, 2, 3)]); return V, T, U
def many(p, mat, L):
    V, T, U = [], [], []
    for v, t, u in L: k = len(V); V += v; U += u; T += [(a + k, b + k, c + k) for a, b, c in t]
    X.add(p, mat, V, T, U)
def band():
    q = random.Random(7); H = EDGE - BAND; total = OP.length; P = []; s = 0.0; up = 1          # corners of the folds: (along, height, how far out)
    for z in (0.0, H):
        s = 0.0 if z == 0.0 else q.uniform(.6, 1.2); P += [(-1.0, z, .16), (total + 1.0, z, .18)]
        while s < total: P.append((s, z, q.uniform(.07, .22))); s += q.uniform(1.5, 2.7)
    s = .8
    while s < total: P.append((s, H * q.uniform(.30, .74), q.uniform(.28, .37) if up else q.uniform(.06, .12))); up = not up; s += q.uniform(.9, 1.6)
    P = np.array(P); assert len(P) < 400; D = Delaunay(P[:, :2] * (1.0, 1.6)); E = np.array(sorted({tuple(sorted((int(t[i]), int(t[(i + 1) % 3])))) for t in D.simplices for i in range(3)})); A, B = P[E[:, 0]], P[E[:, 1]]; L = []; s0 = 0.0
    for a, b in line(OPEN):
        d = math.dist(a, b); t = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); n = (-t[1], t[0]); k = max(1, round((d - .02) / .107))
        for i in range(k):
            s = (i + .5) * d / k; C = (a[0] + t[0] * s, a[1] + t[1] * s)
            if GAP.distance(Polygon([(C[0] + .03, C[1]), (C[0], C[1] + .03), (C[0] - .03, C[1])])) < .03: continue
            g = s0 + s; m = (np.minimum(A[:, 0], B[:, 0]) < g) & (np.maximum(A[:, 0], B[:, 0]) > g); f = (g - A[m, 0]) / (B[m, 0] - A[m, 0]); z = A[m, 1] + f * (B[m, 1] - A[m, 1]); e = A[m, 2] + f * (B[m, 2] - A[m, 2]); o = np.argsort(z); K = []
            for zz, ee in zip(z[o], e[o]):
                if not K or zz - K[-1][0] > .07: K.append((float(zz), float(ee)))
                elif zz > H - .001 and len(K) == 1: K.append((H, float(ee)))
                elif zz > H - .001: K[-1] = (H, float(ee))
            K[0] = (0.0, K[0][1]); K[-1] = (H - .012, K[-1][1]); k_ = 1
            while k_ < len(K) - 1: (za, da), (zb, db), (zc, dc) = K[k_ - 1:k_ + 2]; f_ = (zb - za) / (zc - za); k_ += 1 if abs(da + (dc - da) * f_ - db) > .006 else 0; (zb, db) in K and abs(da + (dc - da) * f_ - db) <= .006 and K.remove((zb, db))
            L.append(slat(C, t, n, .0275, [(BAND + zz, ee) for zz, ee in K], BAND, EDGE - .012, q))
        s0 += d
    many('band', 'timber', L)
# ---------------------------------------------------------------- the glass round the opening
def runs(d):
    """the straight pieces of the line d metres inside the gallery's edge, without the escalators' mouth"""
    o = grow(d); free = LineString(list(o.exterior.coords)).difference(GAP.buffer(.02)); L = []
    for g in getattr(free, 'geoms', [free]): c = list(g.coords); L += list(zip(c, c[1:]))
    return [(a, b) for a, b in L if math.dist(a, b) > .25]
def rails():
    p = 'rails'; cols = [BOX(x - .44, 24.0, x + .44, 25.4) for x in COLS]
    for a, b in runs(.20):
        parts = LineString([a, b]).difference(unary_union(cols)) if a[1] > 24.3 and b[1] > 24.3 else LineString([a, b])
        for g in getattr(parts, 'geoms', [parts]):
            (ax, ay), (bx_, by) = g.coords[0], g.coords[-1]; d = g.length; n = max(1, math.ceil(d / 2.05)); P = lambda t, z: (ax + (bx_ - ax) * t, ay + (by - ay) * t, z); bar(p, 'brushed', P(0, UP + .085), P(1, UP + .085), .075, .19)
            for i in range(n): bar(p, 'rail_glass', P((i + .006 / d * n * .5) / n, 6.10), P((i + 1 - .006 / d * n * .5) / n, 6.10), .016, 1.10)
    for a, b in runs(.30):
        d = math.dist(a, b); P = lambda t, z: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z); e = ((b[1] - a[1]) / d, -(b[0] - a[0]) / d); m = P(.5, 0)[:2]; e = e if OP.distance(Point(m[0] + e[0] * .1, m[1] + e[1] * .1)) < OP.distance(Point(m)) else (-e[0], -e[1]); free = LineString([a, b]).difference(unary_union(cols)) if a[1] > 24.3 and b[1] > 24.3 else LineString([a, b])          # e: towards the opening
        for g in getattr(free, 'geoms', [free]):
            (ax, ay), (cx, cy) = g.coords[0], g.coords[-1]; k = max(2, round(g.length / 1.25)); rod(p, 'oak_rail', (ax, ay, 6.50), (cx, cy, 6.50), .024, 8)
            for i in range(k): t = (i + .5) / k; x, y = ax + (cx - ax) * t, ay + (cy - ay) * t; rod(p, 'brushed', (x + e[0] * .095, y + e[1] * .095, 6.43), (x, y, 6.487), .011, 5)
# ---------------------------------------------------------------- columns, ceiling
def columns():
    p = 'columns'
    for x in COLS: bx(p, 'wall_white', x - .4, x + .4, 24.42, 25.22, UP - .03, CEIL + .05); LIGHTS.append(dict(kind='up', at=[round(v, 2) for v in at(x, 24.3, UP + .1)]))
    pull(p, 'wall_white', GY, [(25.0, NCEIL - .08), (25.0, CEIL + .05), (24.52, CEIL + .05), (24.52, 9.02), (24.55, 8.86), (24.64, 8.72), (24.80, NCEIL - .08)], W_UP - .1, NE_UP + .1)
    for x, x2 in zip([W_UP - .4] + COLS, COLS + [NE_UP + .3]):
        x0, x1 = x + .52, x2 - .52
        for z in (9.62, 9.82, 10.02, 10.22): bx(p, 'black_slot', x0, x1, 24.508, 24.60, z, z + .105)
def square(c, h): return BOX(c[0] - h, c[1] - h, c[0] + h, c[1] + h)
def ceiling():
    p = 'ceiling'; q = random.Random(4); flat(p, BOX(W_UP - .1, 24.9, NE_UP + .1, N_UP + .1), NCEIL, NCEIL + .15, 'wall_white')
    for x in np.arange(W_UP + .9, NE_UP - .5, 1.15):          # short strips of light over the northern gallery
        y = 25.4 + q.uniform(0, .9)
        while y < N_UP - .9: l = q.choice((.6, 1.2, 1.2, 2.4)); l = min(l, N_UP - .3 - y); bx(p, 'lamp', x, x + .07, y, y + l, NCEIL - .018, NCEIL + .02); y += l + q.choice((.9, 1.5, 2.4))
    x, y, h = LW; slot, bay = square(LW, h), BOX(W_UP - .1, S_UP - .1, BEAM[0] + .1, 24.56); inner, outer = square(LW, h + .32), BOX(W_UP + .45, S_UP + .45, BEAM[0] - .30, 24.1); I, O_ = list(inner.exterior.coords), None
    def fields(inner, outer, sides='WENS'):
        (a0, b0, a1, b1), (c0, d0, c1, d1) = inner.bounds, outer.bounds; A = dict(W=[(c0, d0), (a0, b0), (a0, b1), (c0, d1)], E=[(c1, d0), (c1, d1), (a1, b1), (a1, b0)], S=[(c0, d0), (c1, d0), (a1, b0), (a0, b0)], N=[(c0, d1), (a0, b1), (a1, b1), (c1, d1)]); return [(k, Polygon(A[k])) for k in sides]
    def lay(bay, slot, L):
        g = bay.difference(slot).difference(unary_union([f for _, f in L])); flat(p, g, CEIL, CEIL + .2, 'wall_white', hole='black_slot'); [flat(p, f, CEIL + .004, CEIL + .2, 'wall_white', 1 if k in 'WE' else 0, bottom='slats') for k, f in L]
    lay(bay, slot, fields(inner, outer)); flat(p, square(LW, h + .1).difference(square(LW, h - .4)), CEIL + .19, CEIL + .25, 'black_slot'); flat(p, square(LW, h - .35).difference(square(LW, h - .80)), CEIL - .07, CEIL + .26, 'wall_white', side='black_slot')
    for k in range(7):
        t = -h + .9 + (2 * h - 1.8) * k / 6
        for a, b in ((t, h - .175), (t, -h + .175), (h - .175, t), (-h + .175, t)): spot(p, x + a, y + b, CEIL + .19, .05)
    x0, x1, y0, y1 = LE; slot = BOX(x0, y0, x1 + .5, y1); bay = BOX(BEAM[1] - .1, S_UP - .1, x1 + .1, 24.56); e = BEAM[1] + .30; L = [('W', Polygon([(e, S_UP + .45), (x0 - .32, y0 - .32), (x0 - .32, y1 + .32), (e, 24.1)])), ('N', Polygon([(e, 24.1), (x0 - .32, y1 + .32), (x1 + .1, y1 + .32), (x1 + .1, 24.1)]))]; lay(bay, slot, L)
    U = lambda a, b: BOX(x0 + a, y0 - .02, x1 + .05, y1 - a).difference(BOX(x0 + b, y0 - 1, x1 + 1, y1 - b)); flat(p, U(-.1, .40), CEIL + .19, CEIL + .25, 'black_slot'); flat(p, U(.35, .80), CEIL - .07, CEIL + .26, 'wall_white', side='black_slot')
    for k in range(9): spot(p, x0 + .175, y0 + .9 + (y1 - y0 - 1.8) * k / 8, CEIL + .19, .05)
    for k in range(5): spot(p, x0 + 1.6 + 2.35 * k, y1 - .175, CEIL + .19, .05)
    b0, b1, bz = BEAM; pull(p, 'wall_white', F, [(b0, CEIL + .1), (b0, bz), (b0 + 1.45, bz), (b0 + 1.60, bz - .10), (b1 - 1.60, bz - .10), (b1 - 1.45, bz), (b1, bz), (b1, CEIL + .1)], -24.54, -S_UP + .1)          # the great beam, its middle a little lower
# ---------------------------------------------------------------- the lanterns
def pane(p, P, mat, back, thick=.03, uv=None):
    """a flat plate: P in the hall's axes, counter-clockwise as one sees its front; uv for the front"""
    P = np.array(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); O_ = P - n * thick; A, B = [at(*q) for q in P], [at(*q) for q in O_]; k = len(P); tri = [(0, i, i + 1) for i in range(1, k - 1)]; X.add(p, mat, A, tri, uv or [[0, 0]] * k); X.add(p, back, B, [t[::-1] for t in tri], [[0, 0]] * k)
    for i in range(k): j = (i + 1) % k; X.face(p, back, [A[j], A[i], B[i], B[j]])
def sheets(p, a, b, c, d, u0=0.0):
    """a sloping sheet with trees, seen from inside: a to b its lower edge from left to right, c above b, d above a"""
    a, b, c, d = (np.array(q, float) for q in (a, b, c, d)); e = (b - a) / np.linalg.norm(b - a); w = np.cross(np.cross(e, c - b), e); w /= np.linalg.norm(w); w = w if w[2] > 0 else -w; pane(p, [a, b, c, d], 'sheets', 'sheet_back', .03, [[float((q - a) @ e) + u0, float((q - a) @ w)] for q in (a, b, c, d)])
def ring(h, w=.09): return square((0, 0), h).difference(square((0, 0), h - w))
def boards(p, P, mat='cap_dark'):
    """a flat field of boards seen from below: P counter-clockwise as one sees it from there"""
    P = [np.array(q, float) for q in P]; e = P[1] - P[0]; e /= np.linalg.norm(e); n = np.cross(P[1] - P[0], P[2] - P[0]); w = np.cross(n / np.linalg.norm(n), e); pane(p, P, mat, mat, .05, [[float((q - P[0]) @ e), float((q - P[0]) @ w)] for q in P])
def windows(p, A, B, z0, z1, n, out, glass=.02):
    """an upright wall of glass from A to B (x, y), z0 to z1: n fields, a rail half-way, dark steel; out: where outside is"""
    (ax, ay), (bx_, by) = A, B; d = math.dist(A, B); t = ((bx_ - ax) / d, (by - ay) / d); Q = lambda s, z, o=0.0: (ax + t[0] * s + out[0] * o, ay + t[1] * s + out[1] * o, z); pane(p, [Q(0, z0, glass), Q(d, z0, glass), Q(d, z1, glass), Q(0, z1, glass)], 'lantern_glass', 'lantern_glass', .02)
    for i in range(1, n): bar(p, 'steel_tube', Q(d * i / n, z0 - .01), Q(d * i / n, z1 + .01), .13 if 2 * i == n else .06, .11, dirn(*out))
    for z, h in ((z0 - .14, .30), ((z0 + z1) / 2, .07), (z1 + .04, .16)): bar(p, 'steel_tube', Q(-.02, z), Q(d + .02, z), .14, h)
def lantern_west():
    """sloping sheets up to 16.1, over them upright windows all round, over those a dark roof: the laser saw its top at 97.35 m and its eaves at 94.65 m"""
    p = 'lantern_west'; x, y, h = LW; b, t, z0, z1 = h - .80, 4.45, CEIL + .02, 16.1; C = lambda k, s, z: (x + (-1, 1, 1, -1)[k] * s, y + (-1, -1, 1, 1)[k] * s, z); roof = lambda d: 23.14 - .716 * d
    for k in range(4): j = (k + 1) % 4; sheets(p, C(j, b, z0), C(k, b, z0), C(k, t, z1), C(j, t, z1), (0.0, 5.1, 2.2, 7.3)[k])          # from inside one sees the corner j on the left
    flat(p, square((x, y), t + .30).difference(square((x, y), t - .04)), z1 - .01, z1 + .09, 'steel_tube'); top = roof(1.34); lo = z1 + .38; hi = roof(t + .08) - .13
    for k in range(4):
        j = (k + 1) % 4; n = [(0, -1), (1, 0), (0, 1), (-1, 0)][k]; windows(p, C(j, t + .08, 0)[:2], C(k, t + .08, 0)[:2], lo, hi, 12, n); bar(p, 'steel_tube', C(k, t + .08, z1 + .05), C(k, t + .08, hi + .1), .17, .17, dirn(1, 0))
        for a, b_ in ((k, j), (j, k)): A, B = np.array(C(a, t + .03, lo)), np.array(C(b_, t + .03, hi)); rod(p, 'steel_tube', A, (A[0] + (B[0] - A[0]) * .25, A[1] + (B[1] - A[1]) * .25, hi), .014, 4)
        boards(p, [C(j, t + .22, roof(t + .22)), C(k, t + .22, roof(t + .22)), C(k, 1.34, top), C(j, 1.34, top)])
    boards(p, [C(k, 1.36, top - .006) for k in (3, 2, 1, 0)])
    n, z, step, half, less = RINGS; p = 'frames'
    for k in range(n):
        q = half - less * k; zz = z + step * k; flat(p, translate(ring(q), x, y), zz, zz + .20, 'ring_dark' if k == 0 else 'gold'); flat(p, translate(ring(q + .006, .016), x, y), zz + .165, zz + .187, 'led'); flat(p, translate(ring(q - .080, .016), x, y), zz + .165, zz + .187, 'led')
    q0, q1 = half - .045, half - less * (n - 1) - .045; zt = z + step * (n - 1)
    for k in range(4): j = (k + 1) % 4; rod(p, 'steel_tube', C(k, q0, z + .1), C(k, q1, zt + .1), .042, 8); A, B = (np.array(C(k, q0, z + .1)) + C(j, q0, z + .1)) / 2, (np.array(C(k, q1, zt + .1)) + C(j, q1, zt + .1)) / 2; rod(p, 'steel_tube', A, B, .008, 4); rod(p, 'steel_tube', C(k, q1, zt + .1), C(k, q1 - .02, roof(q1 - .02) + .02), .03, 6)
def lantern_east():
    """sheets in the west and north, a dark wall in the south; over them strips of glass that lie in the roof, then upright windows under the higher roof the laser saw: eaves at 97.1 m, top at 102.0 m, its middle at x 42.4, y 4.07"""
    p = 'lantern_east'; x0, x1, y0, y1 = LE; a, z0, z1 = .80, CEIL + .02, 16.1; X0, Y1, E = x0 + a, y1 - a, x1 + .08; u, YN = X0 + 4.0, Y1 - 4.5; xw, yn = 34.5, 11.5; cap = lambda x, y: 27.20 - .6249 * max(abs(x - 42.40), 1.125 * abs(y - 4.07)); gw = lambda x: 17.20 + .389 * (x - u); gn = lambda y: 16.28 + .45 * (YN - y); yh = YN - (gw(u) - 16.28) / .45          # yh: where the two strips of glass meet at the outer edge
    sheets(p, (X0, y0 + .01, z0), (X0, Y1, z0), (u, YN, z1), (u, y0 + .01, z1), 1.3); sheets(p, (X0, Y1, z0), (E, Y1, z0), (E, YN, z1), (u, YN, z1), 4.0)
    flat(p, BOX(u - .30, y0 + .02, E - .012, YN + .30).difference(BOX(u + .05, y0 - 1, E + 1, YN - .05)), z1 - .01, z1 + .085, 'steel_tube'); bar(p, 'line_light', (u + .02, y0 + .05, z1 + .115), (u + .02, YN - .1, z1 + .115), .05, .05); bar(p, 'line_light', (u + .1, YN - .02, z1 + .115), (E - .03, YN - .02, z1 + .115), .05, .05)
    pull(p, 'steel_tube', GY, [(y0 + .02, z1 + .05), (YN + .02, z1 + .05), (YN + .02, gn(YN)), (yh, gw(u) + .02), (y0 + .02, gw(u) + .02)], u - .16, u - .04); pull(p, 'steel_tube', F, [(u - .1, z1 + .05), (E - .02, z1 + .05), (E - .02, gn(YN) + .01), (u - .1, gn(YN) + .01)], -YN - .14, -YN - .03)          # what stands between the sheets and the glass
    pane(p, [(u - .05, y0 + .02, gw(u - .05)), (xw, y0 + .02, gw(xw)), (xw, yn, gw(xw)), (u - .05, yh, gw(u - .05))], 'lantern_glass', 'lantern_glass', .02); pane(p, [(u - .05, yh, gn(yh)), (xw, yn, gn(yn)), (E - .01, yn, gn(yn)), (E - .01, YN + .05, gn(YN + .05)), (u - .05, YN + .05, gn(YN + .05))], 'lantern_glass', 'lantern_glass', .02)
    for s in np.linspace(y0 + .09, yn, 15): bar(p, 'steel_tube', (u - .04, s, gw(u - .04) - .07), (xw, s, gw(xw) - .07), .06, .11)
    for s in np.linspace(xw, E - .08, 6): bar(p, 'steel_tube', (s, YN + .01, gn(YN) - .07), (s, yn, gn(yn) - .07), .06, .11)
    for y in (YN - (YN - yh) * .35, YN - (YN - yh) * .70, (yh + yn) / 2): bar(p, 'steel_tube', (u + .02 if y > yh else xw - (y - yn) * (xw - u) / (yh - yn), y, gn(y) - .07), (E - .03, y, gn(y) - .07), .05, .09)
    bar(p, 'steel_tube', (u, yh, gw(u) - .07), (xw, yn, gw(xw) - .07), .09, .14)
    lo, hi = gw(xw) + .20, cap(xw, yn) - .14; windows(p, (xw, y0 + .02), (xw, yn), lo, hi, 15, (-1, 0)); windows(p, (xw, yn), (E - .02, yn), lo, hi, 6, (0, 1)); bar(p, 'steel_tube', (xw, yn, lo - .25), (xw, yn, hi + .12), .18, .18, dirn(1, 0))
    xs, ys, yt = 42.40 - 1.125 * (4.07 - y0), 4.07 - (42.40 - E) / 1.125, 4.07 + (42.40 - E) / 1.125; W_, N_ = xw - .12, yn + .12; yb = 4.07 + (42.40 - W_) / 1.125; Q = lambda x, y: (x, y, cap(x, y))          # the underside of the roof: west, south, north
    boards(p, [Q(W_, y0), Q(W_, yb), Q(E, yt), Q(E, ys), Q(xs, y0)]); boards(p, [Q(xs, y0), Q(E, ys), Q(E, y0)]); boards(p, [Q(W_, yb), Q(W_, N_), Q(E, N_), Q(E, yt)]) if yb < N_ else None
    pull(p, 'dark_panel', F, [(X0 - .42, CEIL - .03), (E + .05, CEIL - .03), (E + .05, cap(E, y0) + .03), (xs, cap(xs, y0) + .03), (W_, cap(W_, y0) + .03), (W_, gw(W_) + .03), (u - .10, gw(u - .10) + .03), (u - .10, z1), (X0 - .10, z0 + .10)], -y0 - .012, -y0 + .10)
    pull(p, 'dark_panel', GY, [(y0 - .05, CEIL - .02), (Y1 + .3, CEIL - .02), (YN + .10, z1), (YN + .10, gn(YN + .1) + .03), (yn + .1, gn(yn + .1) + .03), (yn + .1, cap(E, yn + .1) + .03), (yt, cap(E, yt) + .03), (ys, cap(E, ys) + .03), (y0 - .05, cap(E, y0 - .05) + .03)], x1 + .06, x1 + .16)
    p = 'frames'; n, z, step, half, less = RINGS; s0 = y0 + .16
    for k in range(6):
        a0, b1, zz = 34.0 + less * k, 16.1 - less * k, 10.5 + step * k; g = unary_union([BOX(a0, s0, a0 + .09, b1), BOX(a0, b1 - .09, 39.4, b1)]); flat(p, g, zz, zz + .20, 'ring_dark' if k == 0 else 'gold'); flat(p, BOX(a0 - .006, s0, a0 + .01, b1 + .006), zz + .165, zz + .187, 'led'); flat(p, BOX(a0 + .02, b1 - .01, 39.4, b1 + .006), zz + .165, zz + .187, 'led')
    for (xa, ya), (xb, yb) in (((34.045, 16.055), (34.045 + less * 5, 16.055 - less * 5)), ((34.045, s0 + .15), (34.045 + less * 5, s0 + .15)), ((39.2, 16.055), (39.2, 16.055 - less * 5)), ((34.045, 7.7), (34.045 + less * 5, 7.7))): rod(p, 'steel_tube', (xa, ya, 10.6), (xb, yb, 10.6 + step * 5), .042 if ya != 7.7 else .008, 8)
    for xa, ya in ((34.045 + less * 5, 16.055 - less * 5), (34.045 + less * 5, s0 + .15)): rod(p, 'steel_tube', (xa, ya, 10.6 + step * 5), (xa + .02, ya, gn(ya) - .05 if ya > yn else cap(xa, ya) + .02), .03, 6)
# ---------------------------------------------------------------- the pair of escalators
def escalators():
    p = 'escalators'; G = along(ESC['x'], ESC['y'], *AX); s0, s1, e0, e1, W = ESC['slope0'], ESC['slope1'], ESC['flat0'], ESC['flat1'], ESC['half']; n = 28; run, rise = (s1 - s0) / n, UP / n; B = lambda m, a0, a1, b0, b1, z0, z1, **k: X.box(p, m, G, a0, a1, b0, b1, z0 + Z0, z1 + Z0, k or None)
    deck = [(.45, .10), (s0 - .15, .11), (s1 + .12, UP + .11), (13.95, UP + .10)]; zd = lambda s: float(np.interp(s, *zip(*deck))); arc = lambda c, h, r, t0, t1, k=7: [(c + r * math.cos(t0 + (t1 - t0) * i / k), h + r * math.sin(t0 + (t1 - t0) * i / k)) for i in range(k + 1)]; H = math.pi / 2
    def path(r): return [(s0 - .17, .50 + r), (s1 + .07, UP + .50 + r)], arc(.80, .50, r, H, 3 * H), arc(13.55, UP + .50, r, H, -H)
    X.along(p, 'brushed', G, [(.62, Z0 - .20), (s0 + .02, Z0 - .20), (s1 - .15, Z0 + UP - .34), (12.9, Z0 + UP - .34)], .62, -W + .02, W - .02)          # the girder under both
    for c in (-.80, .80):
        for e in (-1, 1): X.along(p, 'brushed', G, [(a, z + Z0) for a, z in deck], .97, c + e * .505, c + e * .77)
        for i in range(n): a = s0 + i * run; z = (i + 1) * rise; B('esc_step', a, a + run + .03, c - .5, c + .5, z - .34, z); B('brushed', a - .008, a + .012, c - .492, c + .492, z - .032, z - .008); [X.up(p, 'line_yellow', G, [(a + .01, c + u), (a + run - .01, c + u), (a + run - .01, c + u + .035), (a + .01, c + u + .035)], z + Z0) for u in (-.494, .46)]
        B('brushed', .40, s0 + .01, c - .492, c + .492, -.03, .012); B('brushed', s1, 14.05, c - .492, c + .492, UP - .37, UP + .012); [B('esc_step', a0, a1, c - .47, c + .47, z, z + .012) for a0, a1, z in ((e0, s0 - .01, .007), (s1 + .05, e1, UP + .007))]; [X.up(p, 'line_yellow', G, [(a - .04, c - .47), (a, c - .47), (a, c + .47), (a - .04, c + .47)], z + Z0 + .012) for a, z in ((e0 - .01, 0.0), (e1 + .07, UP))]
        for e in (-1, 1):
            b = c + e * .64; T, lo, hi = path(.40); P = [(.80, .07), (s0 - .15, .07), (s1 + .12, UP + .07), (13.55, UP + .07)] + [q for q in hi[::-1] if q[1] > UP + .12] + T[::-1] + [q for q in lo if q[1] > .12]; pull(p, 'rail_glass', G, P, b - .007, b + .007)
            a, c_ = ([q for q in lo[::-1]] + T + hi for T, lo, hi in (path(.45), path(.402))); pull(p, 'rubber', G, a + c_[::-1], b - .038, b + .038); pull(p, 'line_light', G, [(1.1, .115), (s0 - .15, .125), (s1 + .12, UP + .125), (13.3, UP + .115), (13.3, UP + .145), (s1 + .11, UP + .155), (s0 - .16, .155), (1.1, .145)], b - e * .045, b - e * .020)
    end = 8.7; low = lambda s: zd(s) - 1.03; q = random.Random(12); L = []          # both sides in timber slats, closed down to the floor as far as 'end'
    for e in (-1, 1):
        b = -e * (W - .012); pull(p, 'black_slot', G, [(1.95, .08), (end, .08), (end, low(end)), (s1 + .12, UP + .11 - 1.03), (12.84, low(12.84)), (12.84, zd(12.84) - .05), (s1 + .12, UP + .06), (s0 - .15, .09), (1.95, .09)], b, b + e * .03); n_ = (SD[0] * e, SD[1] * e); t = (AX[0] * e, AX[1] * e)
        for s in np.arange(2.62, 12.80, .107): C = es(s, e * (W - .01), 0)[:2]; z0, z1 = .09 if s < end - .03 else low(s) - .01, zd(s) - .045; L.append(slat(C, t, n_, .0275, [(z0, .058), (z1, .058)], z0, z1, q)) if z1 - z0 > .1 else None
        b2 = -e * (W + .055); B('brushed', 1.9, end + .03, min(b, b2), max(b, b2), .0, .085)
    for l in np.arange(-W + .10, W - .05, .107): C = es(end + .005, l, 0)[:2]; L.append(slat(C, (-SD[0], -SD[1]), AX, .0275, [(.09, .05), (low(end) - .02, .05)], .09, low(end) - .02, q))
    many(p, 'timber', L); B('black_slot', end - .05, end + .01, -W + .03, W - .03, .0, low(end) - .01)
    P = [es(a, l, low(a) + .012) for a, l in ((end, W - .05), (end, -W + .05), (s1 + .12, -W + .05), (s1 + .12, W - .05))]; P = P if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[2] < 0 else P[::-1]; pane(p, P, 'sheets', 'sheet_back', .012, [[i, j] for i, j in ((2.0, .3), (5.1, .3), (5.1, 3.9), (2.0, 3.9))])          # its belly: a sheet with leaves
    X.box(p, 'front_dark', G, 6.0, 7.75, -W - .135, -W - .05, 1.32 + Z0, 2.34 + Z0); pane(p, [es(a, W + .141, z) for a, z in ((7.68, 1.38), (6.07, 1.38), (6.07, 2.285), (7.68, 2.285))], 'screen', 'front_dark', .004, [[0, 0], [1.6, 0], [1.6, .9], [0, .9]])
    flat('floors', Polygon([es(a, l, 0)[:2] for a, l in ((-1.7, -1.9), (.38, -1.9), (.38, 1.9), (-1.7, 1.9))]), -.01, .008, 'mat')
# ---------------------------------------------------------------- pilasters, doors, signs
def pilaster(x, y, face, z0, z1, p='pilasters', w=.44):
    """timber slats before a wall, from z0 to z1, on a steel foot; face: where they look"""
    G = along(x, y, -face[1], face[0]); d = 1 if True else 0; B = lambda m, a0, a1, b0, b1, c0, c1: X.box(p, m, G, a0, a1, b0, b1, c0 + Z0, c1 + Z0)          # a to the left as one looks out of the wall, b into the room
    B('black_slot', -w / 2 + .008, w / 2 - .008, -.05, .075, z0 - .02, z1 - .012); B('brushed', -w / 2 - .012, w / 2 + .012, -.06, .145, z0 - .03, z0 + .34); [B('timber', -w / 2 + i * (w - .07) / 3, -w / 2 + i * (w - .07) / 3 + .07, .06, .130, z0 + .33, z1) for i in range(4)]; LIGHTS.append(dict(kind='up', at=[round(v, 2) for v in at(x + face[0] * .3, y + face[1] * .3, z0 + .1)]))
def hang(x, y, z, face, text, mat='s_green', w=None, top=LOW, h=.30):
    """a sign that hangs over a way, the same words on both sides"""
    w = w or max(1.0, .16 * len(text) + .35); G = along(x, y, -face[1], face[0]); p = 'signs'; X.box(p, mat, G, -w / 2, w / 2, -.03, .03, z - h / 2 + Z0, z + h / 2 + Z0)
    for s in (1, -1): X.write(p, 'white', at(x + face[0] * s * (.03 + PAINT), y + face[1] * s * (.03 + PAINT), z), dirn(-face[1] * s, face[0] * s), (0, 0, 1), .15, text if s == 1 else text.translate(str.maketrans('<>', '><')))
    for a in (-w * .35, w * .35): q = (x - face[1] * a, y + face[0] * a); rod(p, 'brushed', (*q, z + h / 2 - .01), (*q, top + .01), .008, 5)
# ---------------------------------------------------------------- shops
COUNT = [0, 0]          # fronts that are shut, fronts one can go in by
class Unit:
    """a shop: (x, y) where its front begins, d where a runs (the shop lies to the right of it), w its width, z its floor"""
    def __init__(s, p, x, y, d, w, z, kind, sign='s_black', text='', ink='white', deep=7.0, head=2.70, fas=.66, more=.06, frame='front_dark', floor='shop_floor', seed=None):
        s.p, s.G, s.w, s.z, s.deep, s.head = p, along(x, y, *d), w, z, deep, head; COUNT[kind not in ('shut', 'dark', 'hoard')] += 1; s.q = random.Random(seed if seed is not None else text + str(round(x * 7 + y * 3))); s.B('wall_white' if kind in ('hoard',) else sign, 0.0, w, -.10, .16, head, head + fas + more)
        if text:
            big = min(.30, (w - .5) / max(1, len(text)) / .68); s.T(ink, w / 2, -.10, head + fas / 2 - .01, big, text)
        if kind in ('shut', 'dark', 'hoard'): s.B('wall_white', -.035, w + .035, .085, .11, -.33, head + .03)          # a board behind, a little wider: no light between two fronts
        if kind in ('shut', 'dark'): s.B('shutter' if kind == 'shut' else 'shutter_dark', .05, w - .05, .0, .06, -.22, head + .02); [s.B('brushed', a, a + .07, -.03, .08, -.23, head + .01) for a in (.007, w - .077)]; return
        if kind == 'hoard': s.B('poster', .006, w - .006, .012, .06, -.34, head + .02); return
        D = deep; s.B(floor, .012, w - .012, -.012, D - .012, -.24, -.006); s.B('shop_wall', -.028, .08, .012, D, -.1, 3.05); s.B('shop_wall', w - .08, w + .028, .012, D, -.1, 3.05); s.B('shop_wall', .05, w - .05, D - .1, D, -.11, 3.04); s.B('shop_wall', .05, w - .05, .012, D - .05, 2.98, 3.06)
        open_ = 1.9 if w > 3.6 else 1.3; c = w / 2 if kind != 'kiosk' else w / 2; lo, hi = c - open_ / 2, c + open_ / 2
        if kind != 'kiosk':
            for a0, a1 in ((.0, lo), (hi, w)):
                if a1 - a0 < .25: continue
                a0, a1 = a0 + (.018 if a0 == 0 else 0), a1 - (.018 if a1 == w else 0); s.B(frame, a0, a1, .02, .09, -.22, .12); s.B('shop_glass', a0 + .03, a1 - .03, .045, .060, .10, head + .02); k = max(1, round((a1 - a0) / 1.9)); [s.B(frame, a - .025, a + .025, .0065, .098, .11, head + .01) for a in [a0 + .025] + [a0 + (a1 - a0) * i / k for i in range(1, k)] + [a1 - .025]]
        rows = max(1, round((w - 1) / 2.6)); [[s.B('lamp', w * (i + .5) / rows - .05, w * (i + .5) / rows + .05, b, b + 1.5, 2.955, 2.985) for b in np.arange(1.0, D - 1.6, 2.4)] for i in range(rows)]; LIGHTS.append(dict(kind='shop', at=[round(v, 2) for v in (*s.G.at(w / 2, D * .45), z + 2.6 + Z0)], size=[round(w, 1), round(D, 1)])); getattr(s, 'in_' + kind)()
    def B(s, m, a0, a1, b0, b1, z0, z1, mats=None): X.box(s.p, m, s.G, a0, a1, b0, b1, z0 + s.z + Z0, z1 + s.z + Z0, mats)
    def T(s, ink, a, b, z, high, text): X.write(s.p, ink, (*s.G.at(a, b - PAINT), z + s.z + Z0), (-s.G.c, -s.G.s, 0.0), (0, 0, 1), high, text)
    def pic(s, mat, a0, a1, b0, b1, z0, z1, sides=(2,), body='shelf'):
        """a box with a picture on some sides: 0 to the back, 1 to the left, 2 to the front, 3 to the right; the picture stands on the box's foot"""
        C = [(a0, b1), (a1, b1), (a1, b0), (a0, b0)]; L, U = ([(*s.G.at(a, b), z + s.z + Z0) for a, b in C] for z in (z0, z1)); X.face(s.p, body, U, [[0, 0]] * 4); X.face(s.p, body, L[::-1], [[0, 0]] * 4)
        for i in range(4): j = (i + 1) % 4; l = math.dist(L[i], L[j]); u = s.q.random() * 2; X.face(s.p, mat if i in sides else body, [L[i], L[j], U[j], U[i]], [[u, 0], [u + l, 0], [u + l, z1 - z0], [u, z1 - z0]] if i in sides else None)
    def chair(s, a, b, back=1, m='chair'): s.B(m, a - .22, a + .22, b - .22, b + .22, .43, .48); s.B(m, a - .22, a + .22, b + back * .19 - .025, b + back * .19 + .025, .47, .86); s.B('brushed', a - .025, a + .025, b - .025, b + .025, .02, .44); s.B('brushed', a - .2, a + .2, b - .2, b + .2, .0, .025)
    def table(s, a, b, w=.7, d=.7, m='counter'): s.B(m, a - w / 2, a + w / 2, b - d / 2, b + d / 2, .71, .75); s.B('front_dark', a - .03, a + .03, b - .03, b + .03, .02, .72); s.B('front_dark', a - w * .3, a + w * .3, b - d * .3, b + d * .3, .0, .025)
    def walls_(s, mat, high=2.05, back=True, side=True, d=.38):
        w, D = s.w, s.deep
        if back: s.pic(mat, .10, w - .10, D - .10 - d, D - .09, .0, high)
        if side: s.pic(mat, .07, .07 + d, 1.0, D - .6, .0, high, (1,)); s.pic(mat, w - .07 - d, w - .07, 1.0, D - .6, .0, high, (3,))
    def in_store(s, mat='goods', high=2.05, isle=1.45):
        s.walls_(mat, high); w, D = s.w, s.deep; n = int((w - 1.9) / 2.0)
        for i in range(n): a = .45 + (w - .9) * (i + 1) / (n + 1); s.pic(mat, a - .42, a + .42, 2.3, D - 1.7, .0, isle, (1, 3))
        s.B('counter', .8, 2.3, 1.0, 1.55, .0, .95) if w > 5 else None
    def in_clothes(s):
        w, D = s.w, s.deep; s.walls_('clothes', 2.0, d=.50); s.B('mirror', w * .5 - .4, w * .5 + .4, D - .68, D - .60, .3, 2.0)
        for i, a in enumerate(np.linspace(1.5, w - 1.5, max(2, int(w / 2.0)))): s.pic('clothes', a - .55, a + .55, 2.0 + (i % 2) * 1.5, 2.5 + (i % 2) * 1.5, .25, 1.25, (0, 2)); s.B('brushed', a - .5, a + .5, 2.2 + (i % 2) * 1.5, 2.3 + (i % 2) * 1.5, .0, .26)
        s.B('counter', w / 2 - .9, w / 2 + .9, D - 1.9, D - 1.35, .0, .98); a = (w / 2 - .95) / 2; s.B('s_red', a - .42, a + .42, .14, .16, .9, 2.0); s.T('white', a, .14, 1.62, .24, 'SALE'); s.T('white', a, .14, 1.25, .12, 'THIS WEEK')
    def in_books(s): s.in_store('books', 2.1, 1.35)
    def in_cards(s): s.in_store('cards', 2.0, 1.45)
    def in_hair(s):
        w, D = s.w, s.deep
        for a, e in ((.08, 1), (w - .08, -1)):
            for b in np.arange(1.9, D - 1.2, 1.45): s.B('mirror', a, a + e * .03, b - .38, b + .38, .95, 2.0); s.B('shelf', a, a + e * .34, b - .45, b + .45, .74, .79); s.B('lamp', a, a + e * .05, b - .38, b + .38, 2.05, 2.11); s.chair(a + e * .95, b, 1)
        s.B('counter', w / 2 - .8, w / 2 + .8, 1.5, 2.0, .0, 1.02); s.pic('goods', w / 2 - 1.2, w / 2 + 1.2, D - .40, D - .09, .0, 2.05); s.B('s_plum', .3, w / 2 - 1.5, D - .75, D - .12, .0, .45) if w > 6 else None; [s.B('shelf', a - .28, a + .28, D - 1.0, D - .45, .0, .84) for a in np.arange(w / 2 + 1.7, w - .6, .85)]
    def in_nails(s):
        w, D = s.w, s.deep
        for a in np.arange(1.3, w - 1.0, 1.7):
            for b in (1.9, 4.2): s.B('shelf', a - .55, a + .55, b - .22, b + .22, .70, .75); s.B('front_dark', a - .45, a + .45, b - .15, b + .15, .0, .71); s.chair(a, b - .62, -1); s.chair(a, b + .62, 1)
        s.B('front_dark', w * .5 - .8, w * .5 + .8, D - .17, D - .09, 1.35, 2.25); s.pic('cards', .09, .40, 1.2, D - 1.0, .9, 2.0, (1,)); s.B('counter', w - 1.9, w - .5, D - 1.6, D - 1.1, .0, 1.0)
    def in_keys(s): w, D = s.w, s.deep; s.B('counter', .1, w - 1.1, .5, 1.05, .0, 1.02); s.B('brushed', .08, w - 1.08, .46, 1.09, 1.0, 1.05); s.pic('keys', .10, w * .6, D - .25, D - .09, 1.0, 2.2); s.pic('goods', w * .6 + .1, w - .1, D - .45, D - .09, .0, 2.1); s.pic('goods', .08, .40, 1.3, D - .5, .4, 2.0, (1,))
    def in_kiosk(s): s.in_keys(); s.B('s_red', .0, s.w, -.02, .05, -.25, .0) if False else None
    def in_cleaner(s): w, D = s.w, s.deep; s.B('counter', .1, w - 1.0, 1.0, 1.55, .0, 1.02); s.pic('clothes', .2, w - .2, D - 2.0, D - 1.5, .5, 2.1); s.pic('clothes', .2, w - .2, D - .7, D - .2, .5, 2.1)
    def in_post(s):
        w, D = s.w, s.deep; n = max(2, int((w - 1) / 1.5)); s.B('counter', .2, w - .2, D - 2.1, D - 1.5, .0, 1.05); s.B('s_red', .21, w - .21, D - 2.13, D - 2.05, .25, .9); [s.B('shop_glass', .3 + (w - .6) * i / n, .3 + (w - .6) * (i + 1) / n - .08, D - 1.90, D - 1.88, 1.05, 2.2) for i in range(n)]; [s.B('front_white', .3 + (w - .6) * i / n - .05, .3 + (w - .6) * i / n + .03, D - 1.95, D - 1.82, 1.04, 2.25) for i in range(n + 1)]
        s.pic('cards', .08, .42, 1.0, D - 2.6, .0, 1.9, (1,)); [s.B('brushed', a - .03, a + .03, b - .03, b + .03, .0, 1.0) for a in (w * .4, w * .7) for b in (1.8, 3.2)]; s.pic('cards', w - .42, w - .08, 1.0, D - 2.6, .0, 1.9, (3,))
    def in_cafe(s):
        w, D = s.w, s.deep; s.B('counter', w * .35, w - .2, D - 2.0, D - 1.35, .0, 1.05); s.B('shop_glass', w * .4, w * .7, D - 1.98, D - 1.55, 1.05, 1.40); s.B('brushed', w * .35 - .02, w - .18, D - 2.02, D - 1.33, 1.04, 1.07); s.pic('goods', w * .35, w - .2, D - .45, D - .09, .9, 2.1); s.B('s_black', w * .35, w - .2, D - 1.45, D - 1.38, 2.15, 2.75)
        for i, a in enumerate(np.arange(1.0, w - .7, 1.9)):
            for b in (1.5, 3.3): s.table(a, b); s.chair(a, b - .6, -1); s.chair(a, b + .6, 1)
    def in_phones(s):
        w, D = s.w, s.deep
        for a0, a1, m in ((.08, .30, 1), (w - .30, w - .08, 3)): s.B('poster', a0, a1, 1.0, D - .8, .0, 2.3); e = 1 if m == 1 else -1; [s.B('dark_glass', (a1 if e > 0 else a0) - .005, (a1 if e > 0 else a0) + e * .02, b, b + .34, 1.15, 1.75) for b in np.arange(1.3, D - 1.3, .62)]
        for b in (2.2, 3.9): s.B('counter', w / 2 - .9, w / 2 + .9, b - .3, b + .3, .0, .92); [s.B('dark_glass', a, a + .09, b - .1, b + .1, .915, .94) for a in np.arange(w / 2 - .75, w / 2 + .7, .28)]
        s.B('poster', .8, w - .8, D - .14, D - .09, .5, 2.4)
    def in_jewel(s):
        w, D = s.w, s.deep; lo = w / 2 - .95
        for a0, a1 in ((.15, lo - .1), (w - lo + .1, w - .15)): s.B('s_plum', a0, a1, .15, .75, .0, .62); [(s.B('poster', a, a + .32, .30, .45, .62, .62 + h), s.B('gold', a + .08, a + .24, .285, .302, .68, .68 + h * .4)) for a, h in ((a, s.q.choice((.22, .32, .45))) for a in np.arange(a0 + .15, a1 - .35, .48))]
        for a in (1.5, w - 1.5): s.B('s_plum', a - .3, a + .3, 1.6, D - 1.2, .0, .80); s.B('shop_glass', a - .3, a + .3, 1.6, D - 1.2, .80, 1.05)
        s.B('s_plum', w * .3, w * .7, D - 1.3, D - .8, .0, 1.0); s.B('mirror', w * .35, w * .65, D - .13, D - .09, 1.2, 2.1)
    def in_shoes(s):
        w, D = s.w, s.deep; s.walls_('goods', 2.0, d=.32); [s.B('s_plum', a - .7, a + .7, b - .25, b + .25, .0, .45) for a in (w * .35, w * .65) for b in (2.4, 4.2)]; s.B('counter', w / 2 - .7, w / 2 + .7, D - 1.5, D - 1.0, .0, .98)
S, N, W, E = (1, 0), (-1, 0), (0, -1), (0, 1)          # the direction in which a shop's front runs, by the side of the hall it lies on
def wall(p, m, x0, x1, y0, y1, z0, z1): bx(p, m, x0, x1, y0, y1, z0, z1)
def upstairs():
    p = 'shops_up'; top = CEIL + .24; w = 'walls'
    wall(w, 'wall_white', W_UP - .25, NE_UP + .25, S_UP - .25, S_UP, 8.78, top); wall(w, 'wall_white', W_UP - .25, W_UP, S_UP - .2, N_UP + .2, 8.78, top); wall(w, 'wall_white', W_UP - .2, NE_UP + .25, N_UP, N_UP + .2, 8.00, NCEIL + .1)
    # south: picture frames, gifts, dry cleaning and keys, nails
    K = dict(head=2.75, fas=.62, more=.08); z = UP; cuts = [-2.0, 6.5, 16.2, 28.9, 37.2]
    wall(w, 'wall_white', W_UP - .2, cuts[0] + .25, S_UP - .2, S_UP, UP - .05, 8.8); wall(w, 'wall_white', cuts[-1] - .25, NE_UP + .2, S_UP - .2, S_UP, UP - .05, 8.8); wall(w, 's_green', -4.4, -3.5, S_UP - .01, S_UP + .03, UP - .01, UP + 2.05)
    for c in cuts: wall(w, 'wall_white', c - .28, c + .28, S_UP - .2, S_UP, UP - .05, 8.8); pilaster(c, S_UP, (0, 1), UP, CEIL - .03)
    Unit(p, cuts[0] + .28, S_UP, S, cuts[1] - cuts[0] - .56, z, 'nails', 's_black', 'NAILS', **K); Unit(p, cuts[1] + .28, S_UP, S, 4.2, z, 'cleaner', 's_blue', 'DRY CLEANING', **K); Unit(p, cuts[1] + 4.50, S_UP, S, cuts[2] - cuts[1] - 4.78, z, 'keys', 's_red', 'KEYS CUT', **K); Unit(p, cuts[2] + .28, S_UP, S, cuts[3] - cuts[2] - .56, z, 'shut', 's_black', 'PICTURE FRAMES', **K); Unit(p, cuts[3] + .28, S_UP, S, cuts[4] - cuts[3] - .56, z, 'cards', 's_plum', 'GIFTS', **K)
    # west: beauty, hair, vapes, books
    Y = [24.2, 19.3, 14.45, 4.75, -2.7]; wall(w, 'wall_white', W_UP - .2, W_UP, S_UP - .1, Y[4] + .28, UP - .05, 8.8); wall(w, 'wall_white', W_UP - .2, W_UP, Y[0] - .28, N_UP + .1, UP - .05, 8.8); wall(w, 'front_dark', W_UP - .01, W_UP + .03, 26.4, 27.4, UP - .01, UP + 2.1)
    for c in Y: wall(w, 'wall_white', W_UP - .2, W_UP, c - .28, c + .28, UP - .05, 8.8); pilaster(W_UP, c, (1, 0), UP, CEIL - .03 if c < 24 else NCEIL - .03)
    for a, b, kind, sign, text, ink in ((0, 1, 'books', 's_teal', 'BOOKS', 'white'), (1, 2, 'phones', 's_black', 'VAPES', 'white'), (2, 3, 'hair', 's_cream', 'HAIRDRESSER', 'black'), (3, 4, 'hair', 's_red', 'BEAUTY', 'white')): Unit(p, W_UP, Y[a] - .28, W, Y[a] - Y[b] - .56, z, kind, sign, text, ink, **K)
    # north: the gym's long dark front; north-east: the same glass
    for x in COLS[::2]: pilaster(x, N_UP, (0, -1), UP, NCEIL - .03)
    def dark(x0, y0, x1, y1, door):
        d = math.dist((x0, y0), (x1, y1)); G = along(x0, y0, (x1 - x0) / d, (y1 - y0) / d); B = lambda m, a0, a1, b0, b1, c0, c1: X.box(p, m, G, a0, a1, b0, b1, c0 + Z0, c1 + Z0); B('dark_glass', .008, d - .008, .02, .104, UP - .03, 8.02); B('front_dark', .0, d, -.02, .11, 7.92, 8.06); B('front_dark', .0, d, -.01, .11, UP - .02, UP + .13); n = max(1, round(d / 2.6)); [B('front_dark', a - .03, a + .03, -.012, .05, UP, 8.0) for a in [d * i / n for i in range(1, n)] + [.03, d - .03]]
        if door: B('front_dark', door - 1.0, door + 1.0, -.03, .03, UP + .0, UP + 2.35); B('dark_glass', door - .93, door - .03, -.036, .0, UP + .08, UP + 2.27); B('dark_glass', door + .03, door + .93, -.036, .0, UP + .08, UP + 2.27); [B('brushed', door + e * .12 - .015, door + e * .12 + .015, -.09, -.06, UP + .8, UP + 1.5) for e in (-1, 1)]
    wall(w, 'wall_white', W_UP - .1, NE_UP + .1, N_UP + .12, N_UP + .2, UP - .05, 8.1); wall(w, 'wall_white', NE_UP - .13, NE_UP + .16, N_UP - .13, N_UP + .16, UP - .07, 8.12)          # a post where the two dark fronts meet
    for x0, x1, door in zip([-5.4] + [x + .24 for x in COLS[::2]], [x - .24 for x in COLS[::2]] + [39.5], (0, 6.2, 0, 0, 0)): dark(x1, N_UP, x0, N_UP, door)
    X.write(p, 'white', at(14.5, N_UP + .02 - PAINT, 7.1), dirn(1, 0), (0, 0, 1), .46, 'GYM'); dark(NE_UP, 11.35, NE_UP, 30.3, 0); wall(w, 'wall_white', NE_UP, NE_UP + .2, 11.0, N_UP + .2, 8.00, top); wall(w, 'wall_white', NE_UP + .12, NE_UP + .2, 11.0, N_UP + .2, UP - .05, 8.1)
def block():
    """the white block in the east, with windows, that juts into the lantern; beside it the way to the lifts upstairs"""
    p = 'block'; x = E_UP; Unit('shops_up', x, 3.75, E, 7.0, UP, 'cards', 'front_white', '', head=2.54, fas=.55, more=.1); wall(p, 'wall_white', x - .02, x + .3, 3.35, 3.76, UP - .05, 8.6); wall(p, 'wall_white', x - .02, x + .3, 10.74, 11.2, UP - .05, 8.6); wall(p, 'wall_white', x + .2, NE_UP + .1, 10.95, 11.2, UP - .05, 11.8)
    wall(p, 'wall_white', x, x + .3, -3.15, 11.2, 8.5, 10.06); wall(p, 'wall_white', x, x + .3, -3.15, 3.5, 8.03, 8.55); wall(p, 's_black', x - .10, x + .02, 4.2, 10.3, 8.62, 9.42); words(p, 'white', x - .10 - PAINT, 7.25, 9.02, (-1, 0), .34, 'PICTURES AND PRINTS'); wall(p, 'wall_white', x - .14, NE_UP, -3.15, 11.34, 10.03, 10.16)
    wall(p, 'shop_floor', x + .2, 41.99, -3.08, 11.08, 9.9, 10.05); wall(p, 'shop_wall', 41.88, 41.98, -3.07, 11.07, 10.0, 11.7)
    for y in np.linspace(-3.06, 11.11, 15): wall(p, 'front_white', x + .02, x + .12, y - .045, y + .045, 10.14, 11.66)
    for a in (x + .9,): wall(p, 'front_white', a - .04, a + .04, 11.10, 11.18, 10.14, 11.66)
    wall(p, 'shop_glass', x + .06, x + .075, -3.04, 11.09, 10.12, 11.69); wall(p, 'front_white', x + .01, x + .13, -3.09, 11.19, 11.58, 11.74); [wall(p, 'lamp', x + 1.3, x + 2.5, y, y + .1, 11.60, 11.68) for y in np.arange(-2.0, 11.0, 2.2)]
    wall(p, 'wall_white', 36.5, 42.0, -3.1, 13.3, 11.66, 12.95); wall(p, 'wall_white', 36.5, NE_UP + .1, -3.1, 13.3, 14.7, 15.25); wall(p, 'shop_wall', NE_UP - .01, NE_UP + .09, -3.0, 13.2, 12.9, 14.75); wall(p, 'shop_glass', 36.58, 36.595, -3.04, 13.21, 12.88, 14.77); wall(p, 'shop_glass', 36.57, NE_UP - .03, 13.21, 13.225, 12.87, 14.78)
    for y in np.linspace(-3.04, 13.24, 14): wall(p, 'front_white', 36.53, 36.64, y - .05, y + .05, 12.9, 14.75)
    for a in (37.55, 38.55, 39.52): wall(p, 'front_white', a - .05, a + .05, 13.16, 13.28, 12.9, 14.75)
    [wall(p, 'lamp', 37.6, 38.8, y, y + .1, 14.64, 14.72) for y in np.arange(-1.5, 13.0, 2.4)]; wall(p, 'wall_white', x, NE_UP + .2, -4.1, -3.05, UP - .05, CEIL)
    for y0, y1 in ((-3.1, -2.88), (3.38, 3.55)): wall(p, 's_lime', x + .25, 46.1, y0, y1, UP - .04, 8.1)
    wall(p, 'wall_white', x + .2, 46.11, -3.11, 3.56, 8.03, 8.2); wall(p, 's_lime', 46.0, 46.15, -3.09, 3.54, UP - .03, 8.09); [spot(p, a, .25, 8.03) for a in (39.5, 41.5, 43.5, 45.0)]; lifts(46.0, .2, UP, p); hang(40.6, .25, 7.68, (-1, 0), 'LIFTS  TOILETS', top=8.03)
def lifts(x, y, z, p):
    for c in (y - 1.15, y + 1.15): wall(p, 'brushed', x - .07, x + .05, c - .72, c + .72, z - .01, z + 2.32); wall(p, 'lift_steel', x - .085, x - .05, c - .55, c - .008, z + .01, z + 2.12); wall(p, 'lift_steel', x - .085, x - .05, c + .008, c + .55, z + .01, z + 2.12)
    wall(p, 'front_dark', x - .03, x + .02, y - .09, y + .09, z + 1.0, z + 1.35); wall(p, 'led', x - .04, x - .02, y - .03, y + .03, z + 1.14, z + 1.20)
def below():
    p = 'shops_down'; w = 'walls'; z = 0.0
    # south side of the hall and of the way to the south-west
    cuts = [-12.6, -5.1, 2.0, 9.7, 18.6, 27.5]
    for c in cuts: wall(w, 'wall_white', c - .28, c + .28, S_LO - .2, S_LO, -.05, LOW + .05); pilaster(c, S_LO, (0, 1), 0.0, LOW - .02)
    for a, b, kind, sign, text in ((4, 5, 'store', 's_teal', 'DISCOUNT'), (3, 4, 'store', 's_teal', 'STORE'), (2, 3, 'post', 's_red', 'PARCELS'), (1, 2, 'cards', 's_blue', 'NEWS AND CARDS'), (0, 1, 'cafe', 's_black', 'CAFE')): Unit(p, cuts[a] + .28, S_LO, S, cuts[b] - cuts[a] - .56, z, kind, sign, text, deep=9.0 if kind == 'store' else 7.0)
    Unit(p, SW_END + .1, S_LO, S, cuts[0] - SW_END - .38, z, 'post', 's_green', 'SHOPMOBILITY'); Unit(p, cuts[5] + .28, S_LO, S, E_LO - cuts[5] - .28, z, 'hoard', text=''); wall('signs', 's_green', 29.2, 35.0, S_LO + .0, S_LO + .03, .5, 2.4); leaves_on(32.1, S_LO + .03, 5.6, .55, 1.8)
    # north side: to let, two hoardings, phones; then the mall to Braccan Walk
    cuts = [39.1, 33.0, 26.7, 20.4, 14.2, 8.05]
    for c in cuts[1:]: wall(w, 'wall_white', c - .27, c + .27, N_LO, N_LO + .2, -.05, LOW + .05); pilaster(c, N_LO, (0, -1), 0.0, LOW - .10)
    Unit(p, 33.0 - .28, N_LO, N, 5.74, z, 'phones', 's_lime', 'PHONES', 'black'); Unit(p, 14.2 - .28, N_LO, N, 5.59, z, 'shut', 's_cream', 'TO LET', 'black'); [Unit(p, c - .28, N_LO, N, d, z, 'hoard') for c, d in ((26.7, 5.74), (20.4, 5.64))]
    for a, b, m in ((20.9, 26.2, 's_plum'), (14.7, 19.9, 's_green')): wall('signs', m, a, b, N_LO - .03, N_LO, .5, 2.4); leaves_on((a + b) / 2, N_LO - .03, b - a - .3, .55, 1.8, -1)
    ends = [DOOR_E - .25, 66.6, 59.6, 53.2, 46.6, 39.1, 33.0]
    for (b, a), kind, sign, text, ink in zip(zip(ends, ends[1:]), ('cafe', 'store', 'store', 'phones', 'clothes', 'clothes'), ('s_green', 's_orange', 's_plum', 's_blue', 's_black', 's_cream'), ('COFFEE', 'TOYS', 'LUGGAGE', 'MOBILES', 'FASHION', 'CLOTHES'), ('white', 'white', 'white', 'white', 'white', 'black')): Unit(p, b - .2, N_LO, N, b - a - .4, z, kind, sign, text, ink)
    for c in ends: wall(w, 'wall_white', c - .22, c + .22, N_LO, N_LO + .25, -.05, LOW + .05); pilaster(c, N_LO, (0, -1), 0.0, LOW - .02, w=.34) if c not in (33.0,) else None
    y = MALL_E[0]; ends = [E_LO + .3, 41.8, 48.9, 56.2, 65.4, DOOR_E - .25]
    for (a, b), kind, sign, text in zip(zip(ends, ends[1:]), ('shut', 'cards', 'shoes', 'store', 'jewel'), ('s_black', 's_orange', 's_red', 's_teal', 's_plum'), ('', 'GAMES', 'SHOES', 'HAIR AND BEAUTY', 'JEWELLER')): Unit(p, a + .2, y, S, b - a - .4, z, kind, sign, text, deep=6.0)
    for c in ends: wall(w, 'wall_white', c - .22, c + .22, y - .25, y, -.05, LOW + .05); pilaster(c, y, (0, 1), 0.0, LOW - .02, w=.34)
    # east side of the hall: keys and phones, perfume; the dark wall of the lifts
    Unit(p, E_LO, 4.2, E, 6.3, z, 'keys', 's_red', 'KEYS AND REPAIRS', deep=4.6); Unit(p, E_LO, 10.95, E, 5.8, z, 'store', 's_cream', 'PERFUME', 'black', deep=4.6); wall(w, 'wall_white', E_LO, E_LO + .25, 10.45, 11.0, -.05, LOW + .05); wall(w, 'wall_white', E_LO, E_LO + .25, 3.91, 4.25, -.05, LOW + .05); wall(w, 'wall_white', E_LO, E_LO + .25, 16.7, 16.99, -.05, LOW + .05); pilaster(E_LO, 10.72, (-1, 0), 0.0, LOW - .02); pilaster(E_LO, 4.05, (-1, 0), 0.0, LOW - .02, w=.34)
    wall(w, 's_plum', E_LO + .2, LOBBY + .1, 3.9, 4.05, -.04, LOW + .05); wall(w, 's_plum', E_LO - .1, LOBBY + .1, S_LO - .21, S_LO, -.04, LOW + .05); wall(w, 's_plum', LOBBY, LOBBY + .15, S_LO - .1, 4.0, -.03, LOW + .04); lifts(LOBBY, -.1, 0.0, w); words('signs', 'white', LOBBY - PAINT, 2.95, 1.9, (-1, 0), .95, 'G'); words('signs', 'white', LOBBY - PAINT, 2.95, 1.05, (-1, 0), .13, 'CAR PARK ^'); hang(38.6, .8, 2.85, (-1, 0), 'LIFTS  CAR PARK')
    # west side: a hoarding, a dark shutter, the slanting kiosk; the way to the south-west
    Unit(p, W_LO, 23.75, W, 9.6, z, 'dark', 's_red', ''); Unit(p, W_LO, 13.7, W, 4.5, z, 'hoard'); wall(w, 'wall_white', -.2, W_LO, 13.68, 14.17, -.05, LOW + .05); pilaster(W_LO, 13.93, (1, 0), 0.0, LOW - .02); wall(w, 'wall_white', -.25, W_LO, 23.73, N_LO + .1, -.05, LOW + .05); d = math.dist((0, 9.1), (-6.0, 4.4)); Unit(p, 0.0, 9.15, (-6.0 / d, -4.7 / d), d + .05, z, 'shut', 's_teal', 'KIOSK', head=2.72, fas=.60, more=.055)
    wall('signs', 's_plum', W_LO, W_LO + .03, 9.6, 13.3, .35, 2.6); wall(w, 'wall_white', SW_END, -5.9, 4.4, 4.6, -.05, LOW + .05); [wall('signs', m, x0, x0 + 1.1, 4.37, 4.4, .9, 2.5) for x0, m in ((-9.2, 's_teal'), (-12.0, 's_orange'), (-16.5, 's_blue'))]
    wall(w, 'wall_white', W_LO - .1, MALL_N[0], N_LO, N_LO + .2, -.05, LOW + .05); pilaster(.85, N_LO, (0, -1), 0.0, LOW - .10)
def leaves_on(x, y, wide, z0, high, s=1):
    """a few leaves of my own on a hoarding, pale"""
    q = random.Random(round(x * 10)); p = 'signs'
    for i in range(int(wide * 2.2)):
        a, u, v, L = q.uniform(0, 6.3), x + q.uniform(-.5, .5) * (wide - .5), z0 + q.uniform(.14, .86) * high, q.uniform(.16, .30); P = [(t * L, w * L) for t, w in ((0, 0), (.25, -.17), (.5, -.27), (.78, -.17), (1, 0), (.78, .17), (.5, .27), (.25, .17))]; P = [(u + a_ * math.cos(a) - b * math.sin(a), v + a_ * math.sin(a) + b * math.cos(a)) for a_, b in P]; P = P if s < 0 else [(2 * u - a_, b) for a_, b in P]; X.add(p, 'poster', [at(a_, y + s * PAINT, b) for a_, b in P], [(0, i, i + 1) for i in range(1, 7)], [[0, 0]] * 8)
def doors(x, y, d, w, z, open_=True, p='doors'):
    """a white frame with sliding doors and six dark panes over them; (x, y) one end, d where it runs"""
    G = along(x, y, *d); B = lambda m, a0, a1, b0, b1, c0, c1: X.box(p, m, G, a0, a1, b0, b1, c0 + z + Z0, c1 + z + Z0); [B('front_white', a, a + .10, -.07, .07, -.02, 3.37) for a in (.0, w - .10)]; B('front_white', .05, w - .05, -.11, .11, 2.25, 2.56); B('front_white', .05, w - .05, -.06, .06, 3.25, 3.37); B('dark_glass', .06, w - .06, -.02, .02, 2.54, 3.28); [B('front_white', w * i / 6 - .035, w * i / 6 + .035, -.045, .045, 2.55, 3.26) for i in range(1, 6)]
    def leaf(a0, a1, b): B('rail_glass', a0 + .03, a1 - .03, b - .008, b + .008, .07, 2.262); [B('front_white', a, a + .05, b - .022, b + .022, -.012, 2.255) for a in (a0, a1 - .05)]; B('front_white', a0 + .04, a1 - .04, b - .020, b + .020, -.012, .10); [B('poster', a0 + .05 + .11 * k, a0 + .12 + .11 * k, b - .0145, b + .0145, 1.05, 1.11) for k in range(int((a1 - a0 - .15) / .11))]
    q = (w - .20) / 4; leaf(.10, .10 + q, -.030); leaf(w - .10 - q, w - .10, -.030); o = 0.0 if open_ else q - .032
    if not open_: B('front_dark', w / 2 - .022, w / 2 + .022, .050, .064, -.010, 2.257)          # the brush where the two leaves meet
    leaf(.13 + o, .13 + o + q, .035); leaf(w - .13 - o - q, w - .13 - o, .035)
def mall_north():
    p = 'shops_down'; w = 'walls'; x0, x1 = MALL_N
    for side, L in (('W', [(26.7, 33.3, 'shut', 's_cream', 'TO LET', 'black'), (33.7, 42.1, 'phones', 's_teal', 'OPTICIAN', 'white'), (42.5, 50.9, 'clothes', 's_plum', 'ACCESSORIES', 'white'), (51.3, 65.4, 'store', 's_red', 'CATALOGUE SHOP', 'white'), (65.8, 75.2, 'hoard', 's_cream', '', 'white'), (75.6, MALL_N_END - .4, 'hoard', 's_cream', '', 'white')]), ('E', [(26.7, 33.3, 'hair', 's_black', 'BARBER', 'white'), (33.7, 42.1, 'clothes', 's_green', 'CHARITY SHOP', 'white'), (42.5, 50.9, 'shoes', 's_blue', 'SHOES', 'white'), (51.3, 58.9, 'shut', 's_cream', 'TO LET', 'black'), (59.3, 66.9, 'cafe', 's_orange', 'JUICE BAR', 'white'), (67.3, 72.6, 'hoard', 's_cream', '', 'white'), (73.0, 78.9, 'hair', 's_black', 'HAIR', 'white'), (79.3, MALL_N_END - .4, 'shut', 's_cream', 'TO LET', 'black')])):
        x = x0 if side == 'W' else x1; f = (1, 0) if side == 'W' else (-1, 0)
        for a, b, kind, sign, text, ink in L: Unit(p, x, b if side == 'W' else a, W if side == 'W' else E, b - a, zn((a + b) / 2), kind, sign, text, ink, more=.28)
        for c in sorted({(a[1] + b[0]) / 2 for a, b in zip(L, L[1:])} | {26.45, MALL_N_END - .2}): h = .2 if c not in (26.45,) else .25; bx(w, 'wall_white', *((x - .25, x) if side == 'W' else (x, x + .25)), c - h, c + h, zn(c) - .2, zn(c) + LOW + .25); pilaster(x, c, f, zn(c), zn(c) + LOW - .03, w=.34)
        bx(w, 'wall_white', *((x - .25, x) if side == 'W' else (x, x + .25)), N_LO + .02, 26.3, -.1, LOW + .05)
    X.along('malls', 'wall_white', GY, [(y, zn(y) + LOW + .2 + Z0) for y in (30.3, 32.0, 74.0, 78.0, MALL_N_END + .2)], .2, x0 - .2, x1 + .2)
    for y in np.arange(32.2, MALL_N_END - .5, 2.6): [spot('malls', x, y, zn(y) + LOW) for x in (3.1, 6.4)]
    for y in np.arange(25.6, 30.2, 2.2): [spot('malls', x, y, LOW) for x in (3.1, 6.4)]
    doors(x0 + .25, MALL_N_END, (1, 0), x1 - x0 - .5, RISE, False); [bx(w, 'wall_white', a, b, MALL_N_END - .12, MALL_N_END + .12, RISE - .1, RISE + LOW + .1) for a, b in ((x0 - .1, x0 + .26), (x1 - .26, x1 + .1))]; bx('floors', 'mat', x0 + .6, x1 - .6, MALL_N_END - 2.2, MALL_N_END - .3, RISE - .02, RISE + .008)
def entrance():
    """the doors on Braccan Walk, and before them the frame of pale metal, flush with the front the laser saw: 87.6 m high, 4 degrees askew"""
    w = 'walls'; x = DOOR_E; y0, y1 = MALL_E; c = (y0 + y1) / 2; SOFFIT = 4.15; doors(x, c - 2.6, (0, 1), 5.2, 0.0); [bx(w, 'wall_white', x - .12, x + .12, a, b, -.05, 3.7) for a, b in ((y0 - .1, c - 2.59), (c + 2.59, y1 + .1))]; bx(w, 'wall_white', x - .12, x + .12, y0 - .1, y1 + .1, 3.35, SOFFIT + .2); bx('floors', 'mat', x - 2.6, x - .3, c - 2.3, c + 2.3, -.02, .008)
    p = 'portal'; (xs, ys), (xn, yn) = FRONT; L = math.dist(*FRONT); d = ((xn - xs) / L, (yn - ys) / L); G = along(xs, ys, *d); out = (d[1], -d[0]); B = lambda m, a0, a1, b0, b1, z0, z1: X.box(p, m, G, a0, a1, b0, b1, z0 + Z0, z1 + Z0); fx = lambda y: xs + (y - ys) * d[0] / d[1]; S0, N0 = y0 - .05, yn - .12          # the sides of the porch
    flat(p, Polygon([(x + .11, S0 - .1), (fx(S0) - .2, S0 - .1), (fx(N0) - .2, N0 + .08), (x + .11, N0 + .08)]), SOFFIT, SOFFIT + .12, 'larch'); [spot(p, a, b, SOFFIT, .07) for a in (76.3, 78.1) for b in (18.2, 19.9, 21.6, 23.2)]
    for a, b in ((S0 - .2, S0), (N0, N0 + .2)): flat(p, Polygon([(x + .1, a), (fx(a) - .02, a), (fx(b) - .02, b), (x + .1, b)]), -.05, SOFFIT + .05, 'wall_white')
    B('wall_white', .02, S0 - ys + .01, -.24, -.012, -.05, SOFFIT); B('portal_metal', 0, L, -.25, 0, SOFFIT - .02, 11.95); B('front_dark', -.05, L + .05, -.30, .06, 11.93, 12.08); [B('front_dark', a - .006, a + .006, -.01, .004, SOFFIT, 11.94) for a in (2.2, 4.4, 6.6)]
    a = 3.95; words(p, 'front_white', xs + d[0] * a + out[0] * .012, ys + d[1] * a + out[1] * .012, 4.92, out, .50, 'PRINCESS SQUARE')
    B('front_dark', .27, 7.70, -.01, .26, 5.52, 11.70); n = 40; q = random.Random(2); s = 7.25 / n
    for i in range(n):
        a = .36 + i * s
        if i % 4 == 2 and i not in (38,): B('violet', a + s - .018, a + s + .012, .25, .275, 5.90, 11.30)
        for z0, z1 in ((5.61, 8.58), (8.60, 11.61)): B('larch', a + .010, a + s - (.030 if i % 4 == 2 else .004), .25, .25 + q.uniform(.055, .068), z0, z1)
def south_west():
    w = 'walls'; x = SW_END; doors(x, S_LO + .35, (0, 1), 6.0, 0.0, False); [bx(w, 'wall_white', x - .12, x + .12, a, b, -.05, LOW + .1) for a, b in ((S_LO - .1, S_LO + .36), (S_LO + 6.34, 4.6))]; bx('floors', 'mat', x + .3, x + 2.2, S_LO + 1.2, 3.4, -.02, .008)
def furniture():
    p = 'furniture'
    for x, y in ((13.6, 4.6), (34.6, 15.4), (-3.4, 3.2), (52.0, 23.6)): bx(p, 'brushed', x - .30, x + .30, y - .30, y + .30, .0, .92); bx(p, 's_black', x - .31, x + .31, y - .31, y + .31, .90, .97); [bx(p, 'black_slot', x - .2, x + .2, *((y - .309, y - .29) if s < 0 else (y + .29, y + .309)), .62, .84) for s in (-1, 1)]
    for y in (6.2, 15.4):          # two long benches of timber: made up; the owner's town has new seats there, but no photo shows them
        for k in range(6): bx(p, 'timber', 4.0, 8.6, y - .36 + k * .125, y - .36 + k * .125 + .10, .40, .45)
        [bx(p, 'front_dark', x - .04, x + .04, y - .33, y + .33, .0, .41) for x in (4.5, 6.3, 8.1)]
    x, y = 18.0, 10.2; G = along(x, y, *SD)          # the tall sign at the foot of the escalators
    for a in (-.30, .30): rod(p, 'timber', (x + SD[0] * a, y + SD[1] * a, .0), (x + SD[0] * a * 1.25, y + SD[1] * a * 1.25, 2.75), .055, 8)
    X.box(p, 's_black', G, -.50, .50, -.09, .09, .62 + Z0, 1.78 + Z0); X.box(p, 's_plum', G, -.50, .50, -.09, .09, 1.84 + Z0, 2.40 + Z0)
    for s in (1, -1): f = (-AX[0] * s, -AX[1] * s); u = lambda t, z, o=0.0: (x + f[0] * (.09 + PAINT) - f[1] * t, y + f[1] * (.09 + PAINT) + f[0] * t, z); [X.write(p, 'white', at(*u(0, z)), dirn(-f[1], f[0]), (0, 0, 1), h, t) for z, h, t in ((2.26, .085, 'PRINCESS'), (2.11, .085, 'SQUARE'), (1.95, .065, 'SHOPS  LIFTS'))]; q = random.Random(9); [X.add(p, 'poster', [at(*u(a + r * L * math.cos(g + e), z + r * L * math.sin(g + e))) for e, r in ((math.pi, .0), (-.75, .42), (-.38, .72), (0, 1.0), (.38, .72), (.75, .42))], [(0, i, i + 1) for i in range(1, 5)], [[0, 0]] * 6) for a, z, g, L in [(q.uniform(-.3, .3), q.uniform(.78, 1.55), q.uniform(0, 6.3), q.uniform(.14, .24)) for _ in range(7)]]
    hang(36.0, 20.7, 2.86, (-1, 0), 'BRACCAN WALK'); hang(4.75, 25.3, 2.86, (0, -1), 'THE DECK'); hang(-.7, 1.0, 2.86, (1, 0), 'SHOPMOBILITY'); hang(54.0, 20.7, 2.86, (1, 0), 'SHOPS  CAR PARK  THE DECK'); [hang(4.75, y, zn(y) + 2.86, (0, -1), 'THE DECK') for y in (47.0, 69.0)]; hang(-11.0, 1.0, 2.86, (1, 0), 'SHOPMOBILITY  THE RING')
    f = (-AX[0], -AX[1]); c = (25.9, 20.9); G = along(c[0], c[1], *SD); X.box('signs', 'black_slot', G, -3.3, 3.3, -.022, .04, 3.44 + Z0, 3.90 + Z0); words('signs', 'white', c[0] + f[0] * (.022 + PAINT), c[1] + f[1] * (.022 + PAINT), 3.67, f, .27, 'BRACCAN WALK MALL')
# ---------------------------------------------------------------- where one walks (the test goes these ways), lights, what the PC has to know
def routes():
    e = lambda s, l: es(s, l, 0)[:2]; up = [e(-1.4, .8), e(15.4, .8)]; L = dict(
        from_braccan_walk=(0.0, [(81.0, 20.2), (DOOR_E, 20.7), (38.0, 21.3), (31.0, 21.6), (19.0, 18.0), (11.0, 11.0)]), up_the_left_escalator=(0.0, up), up_the_right_escalator=(0.0, [e(-1.4, -.8), e(15.4, -.8)]), round_the_gallery=(UP, [e(15.4, .8), (36.3, 16.4), (36.2, 4.0), (35.6, .6), (31.5, -2.0), (1.6, -2.0), (-2.4, 2.6), (-2.4, 21.8), (.6, 23.2), (.6, 27.6), (36.4, 27.6), (37.4, 19.0)]), upstairs_to_the_lifts=(UP, [(36.2, 4.0), (36.4, .3), (45.3, .3)]),
        to_the_deck=(0.0, [(11.0, 11.0), (10.6, 18.0), (4.75, 22.5), (4.75, MALL_N_END - 1.0)]), to_the_ring=(0.0, [(11.0, 11.0), (11.0, 2.5), (2.0, 1.0), (SW_END + 1.0, 1.0)]), to_the_lifts=(0.0, [(20.0, 1.0), (36.0, .9), (45.2, .8)]), into_the_store=(0.0, [(11.0, 1.0), (14.15, .5), (14.15, -4.1)]), into_the_bookshop=(UP, [(-2.4, 21.75), (-7.3, 21.75)]), into_the_nail_bar=(UP, [(2.25, -2.0), (2.25, -4.9)]), into_the_barber=(0.0, [(4.75, 26.0), (4.75, 30.0), (8.9, 30.0)]))
    return [dict(name=k, z=round(true(at(0, 0, z))[2], 3), way=[[round(v, 3) for v in true(at(x, y, 0))[:2]] for x, y in w]) for k, (z, w) in L.items()]
def main():
    floors(); lamps_below(); band(); rails(); columns(); ceiling(); lantern_west(); lantern_east(); escalators(); upstairs(); block(); below(); mall_north(); entrance(); south_west(); furniture()
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'princess_square.json.gz')); used = {m for q in X.P.values() for m in q}; M = materials(used)
    for m in M: m.update(PICTURES.get(m['name'], {})); m['name'] in GLOW and m.update(glow=GLOW[m['name']]); m['name'] in ('rail_glass', 'shop_glass', 'lantern_glass') and m.update(see_through=True); m['name'] in ('brushed', 'steel_tube', 'gold', 'lift_steel', 'esc_step', 'portal_metal') and m.update(metal=True)
    dump = lambda n, d: json.dump(d, open(os.path.join(HERE, n), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); dump('materials.json', M); json.dump(dict(what='ways on foot, for the test', foot=routes()), open(os.path.join(HERE, 'routes.json'), 'w')); P = lambda x, y, z: [round(v, 2) for v in true(at(x, y, z))]
    for l in LIGHTS: l.update(at=[round(v, 2) for v in true(l['at'])]); 'size' in l and l.update(size=[round(v * K, 1) for v in l['size']])
    LIGHTS[:0] = [dict(kind='lantern', at=P(LW[0], LW[1], 15.6), size=[8.3, 8.3]), dict(kind='lantern', at=P(36.0, 7.5, 15.6), size=[5.6, 14.0])]; json.dump(dict(what='where lamps hang: lantern = wide and soft, down from the glass roof, in the colour of the hour; shop = one wide light for a shop (metres: along its front, deep); spot = small round lamps that shine down; up = lamps at the foot of pilasters and columns.  Real lights: the two lanterns, the shops near him, and every third spot will do; the rest only glows', lights=LIGHTS), open(os.path.join(HERE, 'lights.json'), 'w'))
    dump('places.json', dict(what='what your outside has to have for it: E, N, z in metres', placed='by the laser: the western lantern good to 0.05 m, everything else in the hall to about 0.3 m, the doors on Braccan Walk to 0.5 m, those to The Ring to 1 m, those to The Deck to about 5 m along their mall', axes=PLACE, floor=Z0, doors=[dict(what=n, a=P(*a, z)[:2], b=P(*b, z)[:2], floor=P(*a, z)[2], head=P(*a, z + 2.25)[2], open=o) for n, a, b, z, o in (('Braccan Walk', (DOOR_E, 18.1), (DOOR_E, 23.3), 0.0, True), ('The Deck', (MALL_N[0] + .25, MALL_N_END), (MALL_N[1] - .25, MALL_N_END), RISE, False), ('The Ring, past Shopmobility', (SW_END, S_LO + .35), (SW_END, S_LO + 6.35), 0.0, False))],
        keep_free=dict(what='nothing of yours inside these outlines, from floor to top', ground=dict(floor=P(0, 0, -.35)[2], top=P(0, 0, 3.6)[2], outline=[P(x, y, 0)[:2] for x, y in ((SW_END, -11.5), (LOBBY + .2, -11.5), (LOBBY + .2, 9.0), (DOOR_E + .2, 9.0), (DOOR_E + .2, 31.6), (15.0, 31.6), (15.0, MALL_N_END + .2), (-5.5, MALL_N_END + .2), (-5.5, 24.6), (-5.5, 4.8), (SW_END, 4.8))]), upper=dict(floor=P(0, 0, 3.3)[2], top=P(0, 0, 11.6)[2], outline=[P(x, y, 0)[:2] for x, y in ((-12.6, -11.2), (46.3, -11.2), (46.3, 30.8), (-12.6, 30.8))])),
        front=dict(what='outer face of the frame over the doors on Braccan Walk: your front wall ends at its two sides', a=P(*FRONT[0], 0)[:2], b=P(*FRONT[1], 0)[:2], top=P(0, 0, 12.08)[2]),
        lanterns=[dict(what='western one: windows on four sides under a low roof', middle=P(LW[0], LW[1], 0)[:2], windows_out=round((4.45 + .14) * K, 2), sill=P(0, 0, 16.3)[2], eaves=94.65, eaves_out=5.15, top=97.35), dict(what='eastern one: a strip of glass in the roof on its west and north side, then windows to the west and north under a higher roof', glass_outer=[P(x, y, 0)[:2] for x, y in ((32.7, -2.5), (32.7, 15.1), (39.6, 15.1))], windows=[P(x, y, 0)[:2] for x, y in ((34.5, -2.5), (34.5, 11.5), (39.6, 11.5))], sill=P(0, 0, 18.1)[2], eaves=97.1, top=102.0)]))
    T = {p: sum(len(m['f']) for m in q.values()) for p, q in X.P.items()}; print('%d triangles in %d pieces, %d materials: %s' % (sum(T.values()), len(T), len(M), ', '.join('%s %d' % k for k in T.items()))); print('%d lamps, %d ways, %d shop fronts, %d of them open' % (len(LIGHTS), len(routes()), sum(COUNT), COUNT[1]))
if __name__ == '__main__': main()
