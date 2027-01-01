"""Princess Square inside, as it has looked since the makeover of 2020 (job 51).     Claude, 1 January 2027, for Project Bracknell.
    python make_princess.py          needs numpy, scipy, shapely, mapbox-earcut (and ../carparks/kit.py)
writes out/princess_square.json.gz, materials.json, routes.json, lights.json, places.json

Its own axes: x east along the building, y north, z = 0 on the hall's floor; the zero point is the south-west corner of the opening in the upper floor.  PLACE says where that lies in the town: one line moves and turns everything.
Measured out of four press photos (FOUND.md): the opening, gallery, band, columns, ceiling, both lanterns, escalators, the fronts round the hall.  Read off plans: the malls.  Made up: the insides of the shops, colours of their signs, the trees on the sheets, lamps in the malls."""
import json, math, os, random, sys
import numpy as np
import mapbox_earcut as EC
from scipy.spatial import Delaunay
from shapely.geometry import LineString, Polygon, box as BOX
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'carparks')); from kit import Frame, PAINT, Shape, STUFF, materials
PLACE = dict(E=486949.5, N=169194.1, turn=101.58, floor=75.4)          # good to about 3 m until the laser's points are here; turn: compass bearing of x
RISE = 1.6          # so much the mall to The Deck climbs (the council's drawing: The Deck's floor is at 77.12 m); a guess how
# ---------------------------------------------------------------- sizes, all in metres over the hall's floor
UP = 5.4; EDGE = 5.5; BAND = 4.0; LOW = 3.35; CEIL = 11.1; NCEIL = 8.7
OPEN = [(1.9, 0.0), (30.4, 0.0), (34.0, 3.2), (34.0, 12.8), (22.4, 24.4), (2.8, 24.4), (0.0, 21.2), (0.0, 3.7)]          # the opening in the upper floor, counter-clockwise
S_UP, W_UP, N_UP, E_UP, NE_UP = -4.0, -5.5, 30.4, 38.8, 38.0          # fronts on the upper floor
S_LO, N_LO, W_LO, E_LO = -2.3, 24.4, 0.0, 36.3          # and on the ground
COLS = [-2.6 + 5.7 * k for k in range(7)]
LW = (6.3, 10.75, 9.25); RINGS = (12, 10.42, .82, 4.75, .23)          # western lantern: middle, half the slot's side; rings: how many, the lowest one's height, steps, half its side, how much each next one is smaller
LE = (27.9, 42.6, -2.5, 20.4)          # eastern lantern's slot
ESC = dict(x=21.7, y=7.0, half=1.60, flat0=1.7, slope0=2.5, slope1=2.5 + UP / math.tan(math.radians(30)), flat1=12.65, end=14.3)          # the pair of escalators: the middle of its lower end; it runs to the north-east
DOOR_E = 67.0; MALL_E = (17.0, 24.4); MALL_N = (1.7, 7.8); MALL_N_END = 72.0; LOBBY = 46.0; SW_END = -22.0
Z0 = PLACE['floor']; F = Frame(PLACE['E'], PLACE['N'], math.sin(math.radians(PLACE['turn'])), math.cos(math.radians(PLACE['turn']))); X = Shape((round(PLACE['E']), round(PLACE['N']))); R = random.Random(51)
STUFF.update({
 'floor_tiles': ((222, 220, 214), .26, 'large tiles, white with light and middle grey ones; u along the tiles'), 'wall_white': ((238, 237, 233), .78, 'white walls and ceilings'), 'slats': ((206, 205, 201), .70, 'ceiling of fine white slats, black between them; they run along v'),
 'black_slot': ((12, 12, 13), .75, 'the black slots in the ceiling, black grilles, the dark behind the timber slats'), 'spot': ((255, 246, 226), .4, 'small round lamps: they glow, 3500 K'), 'timber': ((150, 101, 64), .55, 'slats of the band, the pilasters, the escalators: warm brown timber; grain along v'),
 'gold': ((205, 158, 84), .42, 'the frames hanging in the lanterns: aluminium that looks like golden timber'), 'ring_dark': ((72, 44, 30), .45, 'the lowest frame, dark brown'), 'led': ((255, 190, 214), .4, 'rows of lamps along the frames: they glow in the colour of the hour'), 'sheets': ((196, 196, 196), .45, 'sloping sheets of the lanterns, white metal with small holes, trees where the holes are missing; they glow in the colour of the hour, strongest at their lower edge (v = 0)'),
 'sheet_back': ((96, 98, 102), .7, 'their backs'), 'steel_tube': ((62, 64, 70), .38, 'steel tubes and the bars of the glass roofs, dark'), 'lantern_glass': ((176, 200, 214), .08, 'glass roof over the lanterns, see-through.  If your outside has a closed roof there, let it glow by day'), 'dark_panel': ((30, 32, 40), .6, 'dark triangles at the ends of the eastern lantern'),
 'rail_glass': ((206, 226, 220), .05, 'glass round the opening, along the escalators, in doors: see-through, a little green'), 'oak_rail': ((170, 124, 74), .40, 'handrails, oak'), 'brushed': ((176, 178, 180), .32, 'brushed steel: skirtings, feet of the pilasters, escalators'), 'esc_step': ((104, 106, 110), .45, 'steps of the escalators, grooved metal'), 'rubber': ((18, 18, 19), .5, 'black handrails of the escalators'), 'mat': ((58, 59, 62), .95, 'dark mats'), 'line_light': ((255, 250, 236), .4, 'lines of light along the escalators'),
 'front_dark': ((34, 35, 38), .45, 'frames of shop fronts, dark'), 'front_white': ((232, 232, 230), .45, 'white frames, posts of windows'), 'shop_glass': ((214, 224, 224), .04, 'shop windows, clear glass'), 'dark_glass': ((16, 18, 22), .06, 'dark glass one cannot see through: the gym, the lift doors\' surrounds'), 'shutter': ((216, 216, 213), .5, 'roller shutters, white'), 'shutter_dark': ((44, 42, 42), .5, 'roller shutters, dark'),
 'shop_wall': ((226, 224, 219), .8, 'walls inside the shops'), 'shop_floor': ((168, 160, 148), .55, 'floors inside the shops'), 'wood_floor': ((158, 122, 84), .5, 'timber floors inside the shops'), 'shelf': ((222, 222, 218), .55, 'shelves, counters, white'), 'counter': ((120, 84, 54), .5, 'counters and tables, timber'), 'chair': ((40, 41, 45), .6, 'chairs, dark'),
 'goods': ((150, 130, 110), .55, 'shelves with goods'), 'clothes': ((130, 110, 110), .85, 'clothes on rails'), 'books': ((130, 110, 90), .8, 'shelves with books'), 'cards': ((160, 140, 130), .6, 'greeting cards, games'), 'keys': ((196, 170, 50), .5, 'a yellow board with keys'), 'screen': ((24, 104, 170), .25, 'the screen with the buses: it glows'), 'mirror': ((200, 206, 208), .03, 'mirrors'), 'poster': ((236, 234, 228), .6, 'plain light boards'),
 's_red': ((168, 22, 40), .45, 'sign'), 's_teal': ((12, 98, 108), .45, 'sign'), 's_blue': ((20, 74, 152), .45, 'sign'), 's_black': ((26, 24, 26), .45, 'sign'), 's_plum': ((74, 18, 46), .5, 'sign, and the dark wall at the lifts'), 's_green': ((108, 134, 30), .5, 'green signs that hang over the ways'), 's_lime': ((156, 192, 36), .5, 'lime green walls by the lifts upstairs'), 's_cream': ((232, 224, 204), .5, 'sign'), 's_orange': ((214, 104, 28), .45, 'sign'),
})
PICTURES = dict(floor_tiles=dict(picture='pictures/floor_colour.jpg', tile_m=[7.2, 7.2]), slats=dict(picture='pictures/slats_colour.jpg', normal='pictures/slats_normal.jpg', tile_m=[.4, .4]), timber=dict(picture='pictures/timber_colour.jpg', tile_m=[1.0, 2.0]), sheets=dict(picture='pictures/sheets_colour.jpg', tile_m=[8.6, 6.6]), goods=dict(picture='pictures/goods_colour.jpg', tile_m=[2.0, 2.0]), clothes=dict(picture='pictures/clothes_colour.jpg', tile_m=[2.0, 2.0]), books=dict(picture='pictures/books_colour.jpg', tile_m=[2.0, 2.0]), cards=dict(picture='pictures/cards_colour.jpg', tile_m=[2.0, 2.0]), keys=dict(picture='pictures/keys_colour.jpg', tile_m=[1.0, 1.0]), screen=dict(picture='pictures/screen_colour.jpg', tile_m=[1.6, .9]), shutter=dict(normal='pictures/shutter_normal.jpg', tile_m=[.3, .3]), shutter_dark=dict(normal='pictures/shutter_normal.jpg', tile_m=[.3, .3]))
GLOW = dict(lamp=14.0, spot=30.0, led=6.0, sheets=1.0, screen=2.0, line_light=8.0)          # how strongly, compared with a white wall in the hall; the look script uses these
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
def extrude(p, mat, prof, along, c0, c1, mats=None):
    """a profile drawn through the air: prof = [(y, z)] along x, or [(x, z)] along y.  mats: {index of an edge: material}"""
    P = list(prof); P = P if Polygon(P).exterior.is_ccw else P[::-1]; A = lambda c, q: at(c, q[0], q[1]) if along == 'x' else at(q[0], c, q[1]); V = np.array(P, float); T = EC.triangulate_float64(V, np.array([len(P)], np.uint32)).reshape(-1, 3); T = T if np.cross(V[T[0][1]] - V[T[0][0]], V[T[0][2]] - V[T[0][0]]) > 0 else T[:, ::-1]; flip = along == 'y'; lo, hi = [A(c0, q) for q in P], [A(c1, q) for q in P]
    X.add(p, mat, hi, [tuple(t[::-1] if flip else t) for t in T], V); X.add(p, mat, lo, [tuple(t if flip else t[::-1]) for t in T], V)
    for i in range(len(P)): j = (i + 1) % len(P); q = [lo[i], lo[j], hi[j], hi[i]]; L = math.dist(P[i], P[j]); X.face(p, (mats or {}).get(i, mat), q[::-1] if not flip else q, None)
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
