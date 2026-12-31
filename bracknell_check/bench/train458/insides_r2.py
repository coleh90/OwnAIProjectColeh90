"""The inside of the old 458, made anew (job 41): a middle coach, the driving coach as far as the cab's wall, the doors' inner sides, the open way between two coaches.     Claude, 31 December 2026, for Project Bracknell.
    python insides_r2.py          needs numpy and mapbox-earcut          writes out/train458_in.json.gz and materials.json

Frame and origin as in t458.py and insides.py: x forward (0 half way between the bogies), y to the left, z up from the top of the rails; floor 1.15, ceiling 3.335.  Windows, doors and rows of seats stand where they stood.
What is round (cushions, tubes) shares its corners between faces: they are to be shaded smooth.  What has edges has corners of its own.
Sizes: the coach's own from t458.py; everything inside is worked out after what SEEN.md and fo/ANSWERS_places.md (9) describe.  Pictures: pictures_r2.py."""
import gzip, json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ZF, ZC, ZT, ZD, XB = 1.15, 3.335, 2.85, 1.80, 9.34          # floor, ceiling, top of the side wall, edge between the blue and the cream wall, end walls
DOORS, DW, DTOP = (-4.72, 4.72), .755, 3.20
MID = [(c, .575, h) for c, h in ((-2.90, 0), (-1.45, 2.43), (0., 0), (1.45, 2.43), (2.90, 0))]; REAR = [(-8.42, .53, 2.43), (-6.85, .575, 0)]; WINS = {'M': REAR + MID + [(6.85, .575, 0), (8.42, .53, 2.43)], 'DM': REAR + MID + [(6.535, .515, 2.43), (7.605, .275, 0)]}; WZ = (1.870, 2.717)
W = .39; LEFT = [1.300 - W * (i + .5) for i in range(3)]; RIGHT = [-1.300 + W * (i + .5) for i in range(2)]          # three seats on the left, two on the right; the way between them is 0.65 m wide
ROWS = [(9.20, -1), (7.60, 1), (7.42, -1), (3.62, -1), (2.81, -1), (2.00, -1), (1.19, -1), (.38, -1), (-1.28, 1), (-2.06, 1), (-2.84, 1), (-3.62, 1), (-7.42, 1), (-7.60, -1), (-9.20, 1)]; TABLES = [(8.40, -1), (-.45, -1), (-8.40, -1)]
FIRST = [(8.20, -1), (6.42, 1)]; FIRST_Y = (1.07, .61, -.61, -1.07); FIRST_TABLES = [(7.31, 1), (7.31, -1)]; CAB = 8.33; GATE = (-.435, .40, 2.985); XE = 9.657          # first class behind the cab; the opening in the end walls (y from, y to, top), inside the one of the outside (0.46, up to 3.02), and how far its lining goes
STUFF = {          # name: colour, roughness, what it is, more
 'ro_red': ((164, 28, 34), .92, 'seat cloth, red with a check of dark plum and orange lines', dict(picture='cloth_red.png', size=.256)), 'ro_blue': ((34, 42, 92), .92, 'seat cloth of the first class', dict(picture='cloth_blue.png', size=.256)), 'ro_head': ((176, 200, 220), .92, 'cloths over the heads in the first class, pale blue', {}), 'ro_shell': ((166, 168, 170), .55, 'back shells and sides of the seats, grey plastic', {}),
 'ri_under': ((58, 60, 64), .60, 'under the seats, dark grey steel', {}), 'ri_metalgrey': ((128, 128, 125), .42, 'grey metal: seat legs, kick plates, grilles', dict(metal=.5)), 'ri_alu': ((176, 176, 172), .32, 'bright metal: thresholds, racks, frames', dict(metal=.8)), 'ro_pole': ((236, 168, 24), .35, 'poles and rails, orange-yellow', {}),
 'ro_cream': ((212, 208, 198), .55, 'side walls, cream', {}), 'ro_dado': ((38, 44, 104), .60, 'wall below the windows, dark blue', {}), 'ro_floor': ((70, 78, 92), .62, 'floor, blue-grey with flecks', dict(picture='floor.png', size=1.0)), 'ro_mat': ((92, 94, 98), .75, 'floor between the doors, a coarser grey', {}),
 'ri_ceil': ((214, 215, 212), .60, 'ceiling, nearly white', {}), 'ri_slot': ((66, 68, 70), .70, 'dark slots of the air grilles', {}), 'ri_light': ((255, 247, 232), .40, 'lamps: they glow', dict(glows=True)), 'ri_black': ((22, 22, 24), .55, 'black rubber seals', {}), 'ri_gloss': ((16, 17, 19), .12, 'black glass and shiny black plastic', {}),
 'ro_frame': ((168, 192, 208), .45, 'door surrounds, pale blue', {}), 'ro_table': ((196, 198, 198), .40, 'table tops', {}), 'ri_edge': ((104, 102, 98), .50, 'edges of the tables, joints', {}), 'ri_yellow': ((244, 200, 20), .55, 'yellow strips at the doors', {}), 'ri_ring': ((52, 170, 96), .40, 'the lit ring round a door button', dict(glows=.15)), 'ro_redbox': ((186, 30, 30), .45, 'red: fire extinguisher', {}),
 'ro_gold': ((196, 164, 96), .60, 'end wall of the first class, plain gold', {}), 'ri_glass': ((225, 236, 236), .04, 'glass screens', dict(glass=True)), 'tr_led': ((255, 150, 30), .50, 'the display over the end doors; the game puts its own picture here', dict(picture='display.png', size=1.0, glows=.6)),
 'ri_signs_line': ((244, 246, 247), .40, 'line map over the doors', dict(picture='line_map.png', size=1.0)), 'ri_signs_board': ((246, 247, 248), .35, 'framed board', dict(picture='board.png', size=1.0)), 'ri_signs_notice': ((28, 128, 74), .40, 'notice beside the hammer', dict(picture='notice.png', size=1.0)), 'ri_folds': ((74, 76, 80), .80, 'folds of the way between two coaches', {}), 'ro_bin': ((112, 116, 120), .50, 'litter bins', {})}
def yo(z): return float(np.interp(z, [.95, 1.05, 1.20, 1.40, 1.70, 2.0, 2.3, 2.6, 2.9, 3.1, 3.25, 3.36], [1.355, 1.372, 1.388, 1.398, 1.400, 1.398, 1.392, 1.380, 1.358, 1.334, 1.308, 1.275]))
def yw(z): return min(yo(z) - .072, 1.312)          # the inner face of the side wall


class Mesh:
    def __init__(s): s.P = {}; s.p = None; s.M = np.eye(4)
    def piece(s, n): s.p = n; return s
    def put(s, mat, V, F, UV):
        m = s.P.setdefault(s.p, {}).setdefault(mat, dict(v=[], f=[], uv=[])); V = np.asarray(V, float).reshape(-1, 3); V = V @ s.M[:3, :3].T + s.M[:3, 3]; k = len(m['v']); m['v'] += [[round(float(q), 4) + 0. for q in v] for v in V]; m['uv'] += [[round(float(q), 4) + 0. for q in u] for u in UV]; m['f'] += [[k + int(i) for i in f] for f in F]
    def at(s, x=0., y=0., z=0., turn=0.):
        """the next shapes stand here, turned round the upright axis (degrees)"""
        c, d = math.cos(math.radians(turn)), math.sin(math.radians(turn)); s.M = np.array([[c, -d, 0, x], [d, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]]); return s
    def face(s, mat, P, uv=None, to=None):
        """one flat face; to: a point (or, with three numbers and 'dir', a direction) it has to look towards"""
        P = np.asarray(P, float); n = np.cross(P[1] - P[0], P[2] - P[0])
        if to is not None and n @ (np.asarray(to, float) - P.mean(0)) < 0: P = P[::-1]; uv = uv[::-1] if uv is not None else None
        if uv is None: u = P[1] - P[0]; u = u / np.linalg.norm(u); n = np.cross(P[1] - P[0], P[2] - P[0]); w = np.cross(n / np.linalg.norm(n), u); uv = [[(q - P[0]) @ u, (q - P[0]) @ w] for q in P]
        s.put(mat, P, [(0, i, i + 1) for i in range(1, len(P) - 1)], uv)
    def grid(s, mat, G, out, uv=None, loop=False):
        """a smooth net of points G[i][j]; out: a point that lies on its outer side"""
        G = np.asarray(G, float); n, m = G.shape[:2]; F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(n - 1) for j in range(m - 1)]; V = G.reshape(-1, 3); a, b, c, d = np.array(F).T; q = np.cross(V[c] - V[a], V[d] - V[b]); mid = V[np.array(F)].mean(1); t = np.sum(q * (np.asarray(out, float) - mid)); T = [x for f in F for x in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]; T = [x if t < 0 else x[::-1] for x in T] if True else T          # (out is where one looks from when t > 0)
        if t < 0: T = [x[::-1] for x in T]; T = T
        else: T = [x[::-1] for x in T]
        if uv is None: L = lambda A: np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; u, w = L(G[:, m // 2]), L(G[n // 2]); uv = [[u[i], w[j]] for i in range(n) for j in range(m)]
        T = [x for x in T if np.linalg.norm(np.cross(V[x[1]] - V[x[0]], V[x[2]] - V[x[0]])) > 1e-9]; s.put(mat, V, T, uv)
    def box(s, mat, x0, x1, y0, y1, z0, z1, skip=''):
        """skip: sides nobody sees, of x X y Y z Z"""
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1)); q = lambda a, b, c: ((x0, x1)[a], (y0, y1)[b], (z0, z1)[c]); S = dict(x=[(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)], X=[(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)], y=[(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], Y=[(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)], z=[(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)], Z=[(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)])
        for k, C in S.items():
            if k in skip: continue
            P = [q(*c) for c in C]; i, j = {'x': (1, 2), 'y': (0, 2), 'z': (0, 1)}[k.lower()]; s.put(mat, P, [(0, 1, 2), (0, 2, 3)], [[p[i], p[j]] for p in P])
    def tube(s, mat, P, r, n=8, caps=False, loop=False):
        P = np.asarray(P, float); m = len(P); T = np.gradient(P, axis=0) if m > 2 else np.repeat((P[1] - P[0])[None], 2, 0)
        if loop: T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
        T = T / np.linalg.norm(T, axis=1)[:, None]; a = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); R = []
        for p, t in zip(P, T): a = a - t * (a @ t); a /= np.linalg.norm(a); b = np.cross(t, a); R.append([p + r * (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) for k in range(n)])
        V = np.array(R).reshape(-1, 3); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; F = [(i % m * n + k, i % m * n + (k + 1) % n, (i + 1) % m * n + (k + 1) % n, (i + 1) % m * n + k) for i in range(m if loop else m - 1) for k in range(n)]; s.put(mat, V, [x for f in F for x in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))], [[L[i], 2 * math.pi * r * k / n] for i in range(m) for k in range(n)])
        if caps: [s.put(mat, R[i], [((0, k + 1, k) if i == 0 else (0, k, k + 1)) for k in range(1, n - 1)], [[0, 0]] * n) for i in (0, m - 1)]
    def flat(s, mat, poly, holes, f, out):
        """a flat or slightly bent sheet: poly and holes in two coordinates, f turns them into a point; out: a point on the side one sees"""
        import mapbox_earcut as EC
        R = [list(poly)] + [list(h) for h in holes]; V = np.array([p for r in R for p in r], float); T = EC.triangulate_float64(V, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3); Q = np.array([f(*p) for p in V]); a, b, c = Q[T].transpose(1, 0, 2); n = np.cross(b - a, c - a); k = np.sum(n * (np.asarray(out, float) - (a + b + c) / 3), 1) < 0; T[k] = T[k][:, ::-1]; s.put(mat, Q, T[np.linalg.norm(n, axis=1) > 1e-9], V)
    def ring(s, mat, A, B, out, smooth=False):
        """a band between two closed lines with the same number of points"""
        A, B = np.asarray(A, float), np.asarray(B, float); n = len(A)
        if smooth: V = np.concatenate([A, B]); F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; q = sum(np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]]) @ (np.asarray(out, float) - V[list(f)].mean(0)) for f in F); s.put(mat, V, [t if q > 0 else t[::-1] for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))], [[0, 0]] * (2 * n))
        else: [s.face(mat, [A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]], to=out) for i in range(n) if np.linalg.norm(A[i] - A[(i + 1) % n]) + np.linalg.norm(B[i] - B[(i + 1) % n]) > 1e-6]
def rrect(x0, x1, y0, y1, r, n=4):
    """a rectangle with round corners, against the clock"""
    r = min(r, (x1 - x0) / 2 - 1e-4, (y1 - y0) / 2 - 1e-4); return [(cx + r * math.cos(t), cy + r * math.sin(t)) for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for t in np.radians(np.linspace(a, a + 90, n + 1))]


def steps(a, b, d, keep=()):
    """stations from a to b, at most d apart, with those in keep among them: the baked light needs corners enough"""
    k = sorted({a, b, *(q for q in keep if a < q < b)}); out = [k[0]]
    for u, v in zip(k, k[1:]): n = max(1, math.ceil((v - u) / d - 1e-6)); out += [u + (v - u) * (i + 1) / n for i in range(n)]
    return out
def rr(x0, x1, z0, z1, r):
    """rrect with points on its straight sides as well: two on the long ones, one on the short ones"""
    P = rrect(x0, x1, z0, z1, r, 4); out = []
    for i, p in enumerate(P):
        out.append(p)
        if i % 5 == 4: q = P[(i + 1) % len(P)]; n = 3 if i in (4, 14) else 2; out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(1, n)]
    return out
def bar(m, mat, xs, y0, y1, z0, z1, sg, skip=''):
    """a long bar along the wall: front y1, top, underside, with corners at every station"""
    c = ((xs[0] + xs[-1]) / 2, 0, 2.3); 'y' in skip or m.grid(mat, [[(x, sg * y1, z) for x in xs] for z in (z0, z1)], c); 'Z' in skip or m.grid(mat, [[(x, sg * y, z1) for x in xs] for y in (y0, y1)], (c[0], 0, 9)); 'z' in skip or m.grid(mat, [[(x, sg * y, z0) for x in xs] for y in (y0, y1)], (c[0], 0, -9))
def cells(m, mat, poly, holes, f, out, d=.3):
    """a flat sheet cut into squares of the size d, so that the light has corners in its middle too"""
    from shapely import Polygon, box as sbox
    import mapbox_earcut as EC
    S = Polygon(poly, holes); x0, y0, x1, y1 = S.bounds; V, F, at = [], [], {}
    for i in range(int((x1 - x0) / d) + 1):
        for j in range(int((y1 - y0) / d) + 1):
            q = S.intersection(sbox(x0 + i * d, y0 + j * d, x0 + (i + 1) * d, y0 + (j + 1) * d))
            for g in getattr(q, 'geoms', [q]):
                if g.is_empty or g.geom_type != 'Polygon' or g.area < 1e-7: continue
                R_ = [list(g.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in g.interiors]; W_ = np.array([p for r in R_ for p in r]); T = EC.triangulate_float64(W_, np.cumsum([len(r) for r in R_]).astype(np.uint32)).reshape(-1, 3); k = [at.setdefault((round(p[0], 5), round(p[1], 5)), len(at)) for p in W_]; F += [[k[a] for a in t] for t in T.tolist()]
    U = np.array(list(at)); P = np.array([f(*p) for p in U]); F = np.array(F); a, b, c = P[F].transpose(1, 0, 2); n = np.cross(b - a, c - a); k = np.sum(n * (np.asarray(out, float) - (a + b + c) / 3), 1) < 0; F[k] = F[k][:, ::-1]; m.put(mat, P, F[np.linalg.norm(n, axis=1) > 1e-8], U)
def sheet(m, mat, xs, ys, f, out): m.grid(mat, [[f(x, y) for y in ys] for x in xs], out, uv=[[x, y] for x in xs for y in ys])
# ---------------------------------------------------------------- seats
def lean(z): return -.115 * np.clip((z - .40) / .8, 0, 1.2) ** 1.05
def seat(m, cloth, w=W, arm=0, handle=0, free=True):
    """one place: looks along +x, its back at x = 0, the floor at z = 0.  arm: +1 / -1 an armrest on this side; handle: the same for the grip at the shoulder"""
    h = w / 2 - .004; pr = [(.075, .440), (.16, .452), (.30, .463), (.41, .466), (.470, .455), (.498, .428), (.502, .388), (.480, .345)]; Y = [(-h, .024), (-h + .022, .005), (0, 0), (h - .022, .005), (h, .024)]
    m.grid(cloth, [[(x - (d * .5 if x > .45 else 0), y, z - (d if z > .40 else d * .2)) for y, d in Y] for x, z in pr], (.25, 0, 2.0), uv=[[y, -x - .3 * (.466 - z)] for x, z in pr for y, _ in Y])          # the cushion, round at its front edge
    for g in (-1, 1): e = [(x - .012 * (x > .45), g * h, z - (.024 if z > .40 else .005)) for x, z in pr]; m.flat(cloth, [(p[0], p[2]) for p in e] + [(.075, .345)], [], lambda x, z, g=g: (x, g * h, z), (.25, g * 3, .4))
    last = [(pr[-1][0] - d * .5, y, pr[-1][1] - d * .2) for y, d in Y]; m.flat('ri_under', [(.075, -h)] + [(p[0], p[1]) for p in last] + [(.075, h)], [], lambda x, y: (x, y, .345 if x < .1 else .345 - .2 * float(np.interp(abs(y), [0, h - .022, h], [0, .005, .024]))), (.3, 0, -9)); m.flat('ri_under', [(-h, .345), (h, .345)] + [(y, pr[0][1] - d) for y, d in Y[::-1]], [], lambda y, z: (.075, y, z), (-2, 0, .4))
    Z = [.410, .54, .68, .84, .98, 1.10, 1.150, 1.180, 1.195, 1.200]; f = lambda z: float(np.interp(z, [.41, .54, .66, .80, .93, 1.04, 1.12, 1.175, 1.2], [.128, .150, .142, .112, .090, .086, .080, .060, .030]) + lean(z)); hw = lambda z: h if z < 1.10 else h - .10 + math.sqrt(max(0., .01 - (z - 1.10) ** 2)); wing = lambda z: .030 * math.exp(-((z - 1.02) / .16) ** 2) + .012
    U = [-1, -.86, -.45, 0, .45, .86, 1]; G = [[(f(z) + (wing(z) * .75 if abs(u) == .86 else -.012 if abs(u) == 1 else 0), u * hw(z), z) for u in U] for z in Z]; m.grid(cloth, G, (3, 0, .8), uv=[[u * hw(z), z] for z in Z for u in U])
    ZE = 1.1985; b = lambda z: float(lean(z)) - .022; B = [[(b(z) + (.018 if abs(u) == 1 else 0), u * hw(z) * .985, z) for u in (-1, -.8, .8, 1)] for z in [.36] + Z[:-1] + [ZE]]; m.grid('ro_shell', B, (-3, 0, .8))          # the shell behind
    E0 = [G[i][0] for i in range(len(Z))] + G[-1][1:-1] + [G[i][-1] for i in range(len(Z) - 1, -1, -1)]; side = lambda g: [(b(z) + .018, g * hw(z) * .985, z) for z in Z[:-1] + [ZE]]; top = [(b(ZE), u * hw(ZE) * .985, ZE) for u in (-.8, -.45, 0, .45, .8)]; E1 = side(-1) + top + side(1)[::-1]; m.grid('ro_shell', [E0, E1], (-.03, 0, 3.0))
    for g in (-1, 1): m.flat('ro_shell', [(b(.36) + .018, .36), (b(.41) + .018, .41), (.075, .41), (.075, .345)], [], lambda x, z, g=g: (x, g * h * .985, z), (.05, g * 9, .39))
    m.flat('ro_shell', [(p[0], p[1]) for p in B[0]] + [(.075, h * .985), (.075, -h * .985)], [], lambda x, y: (x, y, .36 if x < .07 else .345), (0, 0, -9)); w_ = h * .72
    if free:          # behind: a raised panel, and a ledge to hold on to with a red line
        O = [(-w_, .45), (w_, .45), (w_, .78), (w_ - .018, .825), (w_ - .060, .850), (-w_ + .060, .850), (-w_ + .018, .825), (-w_, .78)]; I_ = [(y * .955, .65 + (z - .65) * .955) for y, z in O]; m.flat('ro_shell', I_, [], lambda y, z: (b(z) - .0075, y, z), (-9, 0, .7)); [m.face('ro_shell', [(b(O[i][1]) + .001, *O[i]), (b(O[(i + 1) % 8][1]) + .001, *O[(i + 1) % 8]), (b(I_[(i + 1) % 8][1]) - .0075, *I_[(i + 1) % 8]), (b(I_[i][1]) - .0075, *I_[i])], to=(-3, 9 * O[i][0] + 9 * O[(i + 1) % 8][0], .65 + 9 * (O[i][1] + O[(i + 1) % 8][1] - 1.3))) for i in range(8)]
        x0_, x1_ = b(.935) - .015, b(.935) + .004; m.box('ro_shell', x0_, x1_, -.082, .082, .922, .948, skip='X'); m.face('ro_red' if cloth == 'ro_red' else 'ro_blue', [(x0_ - .0055, -.076, .931), (x0_ - .0055, .076, .931), (x0_ - .0055, .076, .940), (x0_ - .0055, -.076, .940)], to=(-9, 0, .93))
    if arm:
        y = arm * (h - .017); C = [(.055, .640), (.055, .672), (.30, .676), (.335, .664), (.340, .648), (.325, .636)]; m.flat('ri_under', C, [], lambda x, z: (x, y + .020, z), (.2, y + 3, .65)); m.flat('ri_under', C, [], lambda x, z: (x, y - .020, z), (.2, y - 3, .65)); m.grid('ri_under', [[(x, y - .020, z), (x, y + .020, z)] for x, z in C + C[:1]], (.2, y, .655)) if False else [m.face('ri_under', [(C[i][0], y - .02, C[i][1]), (C[(i + 1) % 6][0], y - .02, C[(i + 1) % 6][1]), (C[(i + 1) % 6][0], y + .02, C[(i + 1) % 6][1]), (C[i][0], y + .02, C[i][1])], to=(2 * C[i][0] + 2 * C[(i + 1) % 6][0] - 3 * .2, y, 2 * C[i][1] + 2 * C[(i + 1) % 6][1] - 3 * .656)) for i in range(6)]
    if cloth == 'ro_blue':          # first class: a pale cloth over the head
        zs = [.985, 1.06, 1.12, 1.160, 1.185, 1.200]; us = [-.80, -.45, 0, .45, .80]; H_ = [[(f(z) + .007 + (wing(z) * .75 * max(0, (abs(u) - .45) / .41) if abs(u) > .45 else 0), u * hw(z), z + (.004 if z > 1.19 else 0)) for u in us] for z in zs]; m.grid('ro_head', H_, (3, 0, .8)); e = [H_[0][0], H_[-1][0], H_[-1][-1], H_[0][-1]]
        for A in ([r[0] for r in H_], [r[-1] for r in H_], H_[0]): m.grid('ro_head', [A, [(p[0] - .030, p[1], p[2]) for p in A]], (.3, 9 * A[1][1], .9) if abs(A[0][2] - A[-1][2]) > .05 else (.3, 0, -9))
        m.grid('ro_head', [H_[-1], [(b(ZE) + .002, p[1], 1.2035) for p in H_[-1]]], (0, 0, 9))
    if handle and free: y = handle * (h - .012); m.tube('ro_pole', [(b(.86) + .012, y - handle * .020, .86), (b(.88) - .042, y, .90), (b(1.0) - .050, y, 1.0), (b(1.10) - .042, y, 1.09), (b(1.13) + .012, y - handle * .020, 1.13)], .0115, 6)
def group(m, x, d, Y, cloth, w=W, free=True):
    """the seats of one row on one side of the way, on a beam that hangs on the wall and stands on one leg"""
    inner = Y[-1]; s = 1 if Y[0] > 0 else -1
    for y in Y: g = -s * d; m.at(x, y, ZF, 0 if d > 0 else 180); seat(m, cloth, w, arm=g, handle=g if y == inner else 0, free=free)
    m.at(); wall = s * 1.306; a = inner - s * .10; m.box('ri_under', x + d * .20, x + d * .27, wall, a, ZF + .285, ZF + .348, skip='zZ'[1:] if False else ''); y = inner + s * .02; X = sorted((x + d * .205, x + d * .265)); m.box('ri_metalgrey', *X, y - .025, y + .025, ZF + .012, ZF + .29, skip='zZ'); X = sorted((x + d * .09, x + d * .41)); m.box('ri_metalgrey', *X, y - .035, y + .035, ZF, ZF + .014, skip='z')
def table(m, x, s, long=.68, wide=.40):
    """a small table on the wall, its free end round"""
    m.at(); z = ZF + .72; y1 = s * 1.306; y0 = s * (1.306 - long); r = wide / 2 - .03; O = [(x - wide / 2, y1), (x + wide / 2, y1)] + [(x + wide / 2 - r + r * math.cos(t), y0 + s * r - s * r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)] + [(x - wide / 2 + r - r * math.cos(t), y0 + s * r - s * r * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 5)]
    m.flat('ro_table', O, [], lambda a, b: (a, b, z), (x, y1, 9)); m.flat('ri_edge', O, [], lambda a, b: (a, b, z - .028), (x, y1, -9)); c = np.mean(O, 0); n = len(O); [m.face('ri_edge', [(*O[i], z - .028), (*O[(i + 1) % n], z - .028), (*O[(i + 1) % n], z), (*O[i], z)], to=(3 * O[i][0] - 2 * c[0], 3 * O[i][1] - 2 * c[1], z)) for i in range(1, n)]
    m.box('ri_metalgrey', x - .03, x + .03, y1, y1 - s * .42, z - .075, z - .027, skip='Z'); m.box('ro_bin', x - .11, x + .11, y1, y1 - s * .10, ZF + .34, z - .12); m.box('ri_black', x - .085, x + .085, y1 - s * .095, y1 - s * .106, z - .20, z - .15)


# ---------------------------------------------------------------- walls, ceiling, racks
def wall(m, a, b, wins, sg):
    """the side wall from x = a to b with its windows"""
    P = lambda x, z, u=0.: (x, sg * (yw(z) + u), z); inn = (0, 0, 2.3); xs = [a] + [(p[0] + p[1] + q[0] - q[1]) / 2 for p, q in zip(wins, wins[1:])] + [b]
    for i, (c, h, hop) in enumerate(wins):
        H = rr(c - h - .022, c + h + .022, *WZ, .09); lo, hi = xs[i], xs[i + 1]; O = []
        for k, (u, z) in enumerate(H):          # its partner on the panel's edge: the corner points go round the corner, the others straight out
            g = k - sum(1 for q in (5, 6, 12, 18, 19, 25) if q < k); x_ = hi if u > c else lo; z_ = ZT if z > 2.3 else ZD; right = u > c; up = z > 2.3
            if k in (5, 6): O.append((u, ZT))
            elif k == 12: O.append((lo, z))
            elif k in (18, 19): O.append((u, ZD))
            elif k == 25: O.append((hi, z))
            else: s = g % 5; side = [(x_, z), (x_, (z + z_) / 2), (x_, z_), ((u + x_) / 2, z_), (u, z_)]; O.append(side[s if (right and up) or (not right and not up) else 4 - s])
        far = max(hi - c - h, c - h - lo) > .34; mid = [((u + a_) / 2, (z + b_) / 2) for (u, z), (a_, b_) in zip(H, O)]; L = [H, mid, O] if far else [H, O]
        for A, B in zip(L, L[1:]): m.ring('ro_cream', [P(*p) for p in A], [P(*p) for p in B], (c, 0, 2.3), smooth=True)
        G = rr(c - h + .004, c + h - .004, WZ[0] + .026, WZ[1] - .026, .068); m.ring('ro_cream', [P(*p) for p in H], [P(*p, .040) for p in G], (c, 0, 2.3), smooth=True); K = rr(c - h + .026, c + h - .026, WZ[0] + .048, WZ[1] - .048, .05); m.ring('ri_black', [P(*p, .040) for p in G], [P(*p, .040) for p in K], (c, 0, 2.3), smooth=True)
        if hop: y = sg * (yw(hop) + .036); m.box('ri_black', c - h + .02, c + h - .02, y - sg * .012, y + sg * .012, hop - .020, hop + .020); m.box('ri_metalgrey', c - .06, c + .06, y - sg * .010, y - sg * .032, hop + .018, hop + .040)
        if i: m.box('ri_edge', lo - .003, lo + .003, sg * (yw(2.3) - .0055), sg * (yw(2.3) + .01), ZD + .02, ZT - .02, skip='zZ' + ('Y' if sg > 0 else 'y'))          # the joint between two panels
    if not wins: m.flat('ro_cream', [(a, ZD), (b, ZD), (b, ZT), (a, ZT)], [], P, ((a + b) / 2, 0, 2.3))
    zs = [1.300, 1.42, 1.60, ZD]; X = steps(a, b, .7); m.grid('ro_dado', [[P(x, z) for x in X] for z in zs], ((a + b) / 2, 0, 1.5)); y = lambda z, e: sg * (yw(z) - e)
    bar(m, 'ro_cream', X, yw(ZD) + .004, yw(ZD) - .012, ZD - .014, ZD + .014, sg); bar(m, 'ri_metalgrey', X, yw(1.3) + .004, yw(1.2) - .052, ZF, ZF + .155, sg, 'z'); n = max(1, int((b - a) / .30))          # the heater along the floor and its slots
    for i in range(n): u = a + (b - a) * (i + .5) / n; m.box('ri_slot', u - .115, u + .115, y(1.2, .050), y(1.2, .0575), ZF + .050, ZF + .100, skip='xXzZ' + ('Y' if sg > 0 else 'y'))
COVE = [(1.312, 2.85), (1.255, 2.93), (1.205, 3.02), (1.150, 3.10), (1.0997, 3.157), (1.075, 3.185), (.970, 3.258), (.860, 3.305), (.740, 3.330), (.690, ZC)]; UP = 4          # from the wall to the ceiling; over the doors only its upper part, from the point UP on
def ceiling(m, a, b, cut):
    for sg in (1, -1):
        rest = steps(a, b, .72, cut); P = [[(x, sg * (y if i else yw(ZT)), z) for x in rest] for i, (y, z) in enumerate(COVE)]; mm = Mesh(); mm.piece('c'); mm.grid('ro_cream', P, ((a + b) / 2, 0, 2.2)); d = mm.P['c']['ro_cream']; v = np.array(d['v']); f = np.array(d['f']); c = v[f].mean(1); hole = (c[:, 2] < COVE[UP][1]) & np.any([(c[:, 0] > p) & (c[:, 0] < q) for p, q in zip(cut[1:-1:2], cut[2:-1:2])], 0); m.put('ro_cream', v, f[~hole], d['uv'])
        for i, x in enumerate(cut[1:-1]): e = 1 if i % 2 == 0 else -1; m.flat('ro_cream', [(yw(ZT) if not k else y, z) for k, (y, z) in enumerate(COVE[:UP + 1])] + [(1.352, COVE[UP][1]), (1.352, 2.85)], [], lambda y, z: (x, sg * y, z), (x + e * 9, sg * 1.2, 3.0))
        X = steps(a, b, .72); m.grid('ri_ceil', [[(x, sg * y, z) for x in X] for y, z in ((.690, ZC), (.640, ZC))], (0, 0, 0)); m.grid('ri_ceil', [[(x, sg * y, z) for x in X] for y, z in ((.640, ZC), (.620, ZC + .035))], ((a + b) / 2, 0, 2.2))
    z = ZC + .035; sheet(m, 'ri_ceil', steps(a, b, .72), [-.62, -.40, -.17, .17, .40, .62], lambda x, y: (x, y, z), (0, 0, 0)); L = b - a; n = int(L // 1.45); p = L / n
    for i in range(n):
        x = a + (i + .5) * p
        for sg in (1, -1):          # a lamp: white frame, a pane that glows, a bar across its middle
            u0, u1, y0, y1 = x - .575, x + .575, sg * .245, sg * .565; F = rrect(u0, u1, min(y0, y1), max(y0, y1), .025, 2); I = rrect(u0 + .030, u1 - .030, min(y0, y1) + .030, max(y0, y1) - .030, .012, 2); lo = z - .030; m.ring('ri_ceil', [(*q, z + .002) for q in F], [(*q, lo) for q in F], (x, sg * 9, z)) if False else [m.face('ri_ceil', [(*F[j], z + .002), (*F[(j + 1) % len(F)], z + .002), (*F[(j + 1) % len(F)], lo), (*F[j], lo)], to=(3 * F[j][0] - 2 * x, 3 * F[j][1] - 2 * (y0 + y1) / 2, lo)) for j in range(len(F))]
            m.ring('ri_ceil', [(*q, lo) for q in F], [(*q, lo) for q in I], (x, (y0 + y1) / 2, 0)); m.flat('ri_light', I, [], lambda s, t: (s, t, lo), (x, 0, 0)); m.box('ri_ceil', x - .012, x + .012, min(y0, y1) + .03, max(y0, y1) - .03, lo - .006, lo, skip='Z')
        for y in (-.105, 0, .105): m.box('ri_slot', x - .60, x + .60, y - .030, y + .030, z - .0055, z + .01, skip='Z')
        m.box('ri_edge', a + i * p - .003, a + i * p + .003, -.61, .61, z - .0052, z + .01, skip='ZyY') if i else None
        if i % 3 == 1: C = [(.052 * math.cos(t), .052 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)[:-1]]; c = (x + p / 2, 0); m.flat('ro_shell', [(c[0] + u, c[1] + v) for u, v in C], [], lambda s, t: (s, t, z - .034), (c[0], 0, 0)); [m.face('ro_shell', [(c[0] + C[j][0], C[j][1], z - .034), (c[0] + C[(j + 1) % 12][0], C[(j + 1) % 12][1], z - .034), (c[0] + C[(j + 1) % 12][0] * 1.25, C[(j + 1) % 12][1] * 1.25, z), (c[0] + C[j][0] * 1.25, C[j][1] * 1.25, z)], to=(c[0] + C[j][0] * 9, C[j][1] * 9, 2.6)) for j in range(12)]
def rack(m, a, b, sg):
    """for bags, over the windows: a strong rail in front, metal slats behind it, a bracket every 1.45 m"""
    y0, y1, z = 1.205, .855, 2.965; m.tube('ri_alu', [(x, sg * y1, z) for x in steps(a, b, 1.5)], .017, 8, caps=True)
    for k in range(5): y = y1 + .055 + k * .062; m.box('ri_alu', a + .02, b - .02, sg * (y - .016), sg * (y + .016), z - .012 + (y - y1) * .06, z - .004 + (y - y1) * .06)
    n = max(1, round((b - a) / 1.45))
    for i in range(n + 1): x = a + .03 + (b - a - .06) * i / n; C = [(y1 + .012, z - .018), (y1 + .012, z - .042), (y0 - .05, z - .062), (y0 + .035, z - .10), (y0 + .015, z + .008), (y1 + .05, z - .020)]; [m.flat('ro_shell', C, [], lambda y, q, d=d: (x + d, sg * y, q), (x + d * 99, sg * 1.0, z)) for d in (-.013, .013)]; [m.face('ro_shell', [(x - .013, sg * C[j][0], C[j][1]), (x + .013, sg * C[j][0], C[j][1]), (x + .013, sg * C[j + 1][0], C[j + 1][1]), (x - .013, sg * C[j + 1][0], C[j + 1][1])], to=(x, sg * 1.0, 0) if j else (x, 0, 2.9)) for j in (0, 1, 2)]
def doorway(m, d, ends):
    """round one pair of doors: posts, screens of glass, poles, rails, the panel over the door, the strip on the floor.  ends: which of its two sides have seats behind them"""
    for sg in (1, -1):
        yi = .30 if sg > 0 else .685
        for q in (1, -1):
            x0 = d + q * (DW + .035); x1 = d + q * (DW + .235); xs = d + q * (DW + .150); zt = DTOP - .06; O = [(0, 1.372), (0, 1.232), (.030, 1.198), (.115, 1.190), (.200, 1.198), (.200, 1.316)]
            for (u0, v0), (u1, v1) in zip(O, O[1:]): m.grid('ro_frame', [[(x0 + q * u, sg * v, z) for z in (ZF, ZF + .5, ZF + 1.05, ZF + 1.6, 3.10, zt)] for u, v in ((u0, v0), (u1, v1))], (x0 + q * (.10 + 9 * ((u0 + u1) / 2 - .10)), sg * (1.33 + 9 * ((v0 + v1) / 2 - 1.33)), (ZF + zt) / 2))
            m.box('ri_metalgrey', xs - .022, xs + .022, sg * (yi + .030), sg * 1.191, ZF, ZF + .10, skip='z' + 'yY'[sg > 0]); m.box('ro_frame', xs - .015, xs + .015, sg * (yi + .014), sg * 1.191, ZF + .095, ZF + .90, skip='zZ' + 'yY'[sg > 0]); m.box('ri_metalgrey', xs - .021, xs + .021, sg * (yi + .008), sg * 1.191, ZF + .895, ZF + .935, skip='yY'[sg > 0]); r = .16; T = ZF + 1.86; y0, y1 = yi + .012, 1.20
            G = [(y0, ZF + .93), (y1, ZF + .93), (y1, T)] + [(y0 + r - r * math.sin(t), T - r + r * math.cos(t)) for t in np.linspace(0, math.pi / 2, 5)]; m.p_ = m.p; m.piece(m.p + '_glass'); m.flat('ri_glass', G, [], lambda y, z: (xs, sg * y, z), (xs - q * 9, sg * .7, 2)); m.piece(m.p_)
            m.tube('ri_metalgrey', [(xs, sg * y, z) for y, z in G[2:]], .009, 6); m.tube('ro_pole', [(xs, sg * yi, z) for z in (ZF, ZF + .045, ZF + .6, 2.25, 2.85, ZC - .045, ZC)], .0175, 10); [m.tube('ri_black', [(xs, sg * yi, z), (xs, sg * yi, z + .035)], .027, 10, caps=True) for z in (ZF + .001, ZC - .036)]
            Y = sg * 1.150; m.tube('ro_pole', [(x0 + q * .085, sg * 1.195, ZF + .78), (x0 + q * .085, Y + sg * .012, ZF + .785), (x0 + q * .085, Y, ZF + .83), (x0 + q * .085, Y, ZF + 1.52), (x0 + q * .085, Y + sg * .012, ZF + 1.565), (x0 + q * .085, sg * 1.195, ZF + 1.57)], .0145, 8)          # a grip beside the door
            bent(m, 'ri_black', d + q * (DW - .020), x0 + q * .002, ZF + .007, 3.14, .014, sg, .0015)          # the rubber the closed leaf lies against
            if q > 0:          # the button that opens the door, on the post
                c = (x0 + q * .115, sg * 1.194, ZF + 1.08); n = 12; C = [(c[0] + .036 * math.cos(t), c[2] + .036 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; m.box('ri_gloss', c[0] - .055 if False else c[0] - .034, c[0] + .034, sg * 1.180, sg * 1.21, c[2] - .10, c[2] + .10)
        m.tube('ro_pole', [(d - DW - .15, sg * .52, ZC), (d - DW - .15, sg * .52, ZC - .165), (d - DW - .115, sg * .52, ZC - .20), (d + DW + .115, sg * .52, ZC - .20), (d + DW + .15, sg * .52, ZC - .165), (d + DW + .15, sg * .52, ZC)], .0165, 8)
        L = [(1.352, 3.180), (1.235, 3.115), (1.085, 3.115), (1.070, 3.126), (1.020, 3.246)]; a, b = d - DW - .24, d + DW + .24          # the panel over the door: the line map in its frame, a lamp that says "doors are closing"
        for (y0, z0), (y1, z1) in zip(L, L[1:]): m.face('ro_cream', [(a, sg * y0, z0), (b, sg * y0, z0), (b, sg * y1, z1), (a, sg * y1, z1)], to=(d, 0, 2.4 if y0 < 1.08 or y0 > 1.3 else 0))
        for x in (a, b): m.flat('ro_cream', L + [(1.352, 3.246)], [], lambda y, z, x=x: (x, sg * y, z), (x + (9 if x > d else -9), sg * 1.2, 3.1))
        s = sg; w = .394; n = np.array([-.120, -.050]) / .130; Q = lambda x, u: (x, sg * (1.070 - .050 * u + n[0] * .0065), 3.126 + .120 * u + n[1] * .0065); m.face('ri_signs_line', [Q(d - s * w, .02), Q(d + s * w, .02), Q(d + s * w, .775), Q(d - s * w, .775)], uv=[[0, 0], [1, 0], [1, 1], [0, 1]]); m.box('ri_gloss', d + s * .56 - .03, d + s * .56 + .03, sg * 1.115, sg * 1.150, 3.100, 3.120)
        m.box('ri_alu', d - DW - .035, d + DW + .035, sg * 1.18, sg * 1.352, ZF - .02, ZF + .006, skip='z'); m.box('ri_yellow', d - DW - .02, d + DW + .02, sg * 1.095, sg * 1.18, ZF - .01, ZF + .0068, skip='z')
    m.box('ro_mat', d - DW - .02, d + DW + .02, -1.095, 1.095, ZF - .01, ZF + .0062, skip='zZ'); sheet(m, 'ro_mat', steps(d - DW - .02, d + DW + .02, .55), steps(-1.095, 1.095, .55), lambda x, y: (x, y, ZF + .0062), (0, 0, 9))
def outline(e=0.):
    """the coach's cross-section inside, from the floor on the right over the ceiling to the floor on the left; e: so much wider than walls, cove and ceiling"""
    R_ = [(yw(1.4) + e, ZF), (yw(1.4) + e, 2.42), (yw(2.65) + e, 2.65), (yw(ZT) + e, ZT)] + [(y + e * .8, z + e * .6) for y, z in COVE[1:-1]] + [(.690, ZC + e), (.640, ZC + e), (.620, ZC + .035 + e)]; return [(-y, z) for y, z in R_] + R_[::-1]
def across(m, mat, x, out, gate=None):
    """a wall across the coach; it reaches a finger behind walls and ceiling, so that no light comes through the corners"""
    O = outline(); f = lambda y, z: (x, y, z); cells(m, mat, O if gate is None else O + [(gate[1], ZF), (gate[1], gate[2]), (gate[0], gate[2]), (gate[0], ZF)], [], f, out); W_ = outline(.012); [m.face(mat, [f(*O[i]), f(*O[i + 1]), f(*W_[i + 1]), f(*W_[i])], to=out) for i in range(len(O) - 1)]
def end_wall(m, x, q):
    """the wall at the coach's end with the way to the next one, its door pushed open; q = +1 at the front end"""
    y0, y1, zt = GATE; o = (x - q * 5, 0, 2.2); across(m, 'ro_cream', x, o, GATE); X1 = q * XE
    for (a, b), n in (((y0, y0), 1), ((y1, y1), -1)): m.face('ro_frame', [(x, a, ZF), (X1, a, ZF), (X1, a, zt), (x, a, zt)], to=(x, 0, 2))
    m.face('ro_frame', [(x, y0, zt), (X1, y0, zt), (X1, y1, zt), (x, y1, zt)], to=(x, 0, 0)); m.face('ro_mat', [(x, y0, ZF), (X1, y0, ZF), (X1, y1, ZF), (x, y1, ZF)], to=(x, 0, 9)); [m.box('ro_frame', X1 - q * .012, X1, *sorted(a), *b, skip=('x' if q > 0 else 'X') + ('Z' if b[1] == ZF else '')) for a, b in (((y0 + .0005, -.452), (1.05, zt + .02)), ((y1 - .0005, .452), (1.05, zt + .02)), ((y0, y1), (zt - .0005, zt + .02)), ((y0, y1), (1.05, ZF)))]
    for a, b in (((y0 - .055, ZF), (y0, zt + .055)), ((y1, ZF), (y1 + .055, zt + .055)), ((y0, zt), (y1, zt + .055))): m.box('ri_alu', x - q * .010, x, a[0], b[0], a[1], b[1], skip='X' if q > 0 else 'x')          # a metal frame round it
    m.box('ri_black', x + q * .10, x + q * .145, y1 - .014, y1 + .01, ZF + .01, zt - .01, skip='zZY'); m.box('ri_alu', x - q * .008, x + q * .02, y0 - .20, y0 - .10, ZF + .95, ZF + 1.09); m.box('ri_ring', x - q * .015, x + q * .002, y0 - .175, y0 - .125, ZF + .995, ZF + 1.045)          # the open door's edge, the button beside it
    s = -q; m.box('ri_gloss', x - q * .030, x + q * .01, -.50, .46, zt + .10, zt + .245); m.face('tr_led', [(x - q * .036, -.02 - s * .45, zt + .112), (x - q * .036, -.02 + s * .45, zt + .112), (x - q * .036, -.02 + s * .45, zt + .232), (x - q * .036, -.02 - s * .45, zt + .232)][::1], uv=[[0, 0], [1, 0], [1, 1], [0, 1]])          # the display
    c = .92; m.box('ri_alu', x - q * .018, x + q * .01, c - .315, c + .315, 2.37, 3.03 if False else 3.02); m.face('ri_signs_board', [(x - q * .024, c - s * .29, 2.39), (x - q * .024, c + s * .29, 2.39), (x - q * .024, c + s * .29, 3.00), (x - q * .024, c - s * .29, 3.00)], uv=[[0, .22], [1, .22], [1, 1], [0, 1]])
    m.tube('ro_redbox', [(x - q * .10, -.93, 2.42), (x - q * .10, -.93, 2.44), (x - q * .10, -.93, 2.80), (x - q * .10, -.93, 2.83)], .062, 10, caps=True); m.tube('ri_black', [(x - q * .10, -.93, 2.83), (x - q * .10, -.93, 2.90)], .022, 8, caps=True); m.box('ri_alu', x, x - q * .045, -1.0, -.86, 2.55, 2.60); m.box('ri_alu', x, x - q * .17, -1.01, -.85, 2.395, 2.418)          # fire extinguisher
    m.box('ri_signs_notice', x + q * .01, x - q * .008, -.62, -.62 + .001, 2.6, 2.601) if False else m.face('ri_signs_notice', [(x - q * .006, -.68 - s * .075, 2.62), (x - q * .006, -.68 + s * .075, 2.62), (x - q * .006, -.68 + s * .075, 2.77), (x - q * .006, -.68 - s * .075, 2.77)], uv=[[0, 0], [1, 0], [1, 1], [0, 1]])
def coach(m, kind):
    name = 'SM_In_train458' + ('' if kind == 'M' else '_DM'); m.piece(name).at(); end = XB if kind == 'M' else CAB; W_ = WINS[kind]; cut = [-XB] + [d + q * (DW + .235) for d in DOORS for q in (-1, 1)] + [end]
    for a, b in zip(cut[::2], cut[1::2]):
        w = sorted(v for v in W_ if a < v[0] < b)
        for sg in (1, -1): wall(m, a, b, w, sg); rack(m, a + .10, b - .10, sg)
        sheet(m, 'ro_floor', steps(a - .215 * (a > -9), b + .215 * (b < 8.3), .62), [-1.312, -.90, -.52, -.195, .13, .55, .95, 1.312], lambda x, y: (x, y, ZF), (0, 0, 9))
    for d in DOORS: doorway(m, d, (1, 1))
    for d in DOORS:          # the wall over the doors, between the ceiling's curve and the panel
        for sg in (1, -1): m.face('ro_cream', [(d - DW - .235, sg * 1.312, ZT), (d + DW + .235, sg * 1.312, ZT), (d + DW + .235, sg * 1.255, 2.93), (d - DW - .235, sg * 1.255, 2.93)], to=(d, 0, 2.5)) if False else None
    ceiling(m, -XB, end, cut)
    for x, d in ROWS:
        if kind == 'DM' and x > 4.72: continue
        free = abs(x) < 9; group(m, x, d, LEFT, 'ro_red', free=free); group(m, x, d, RIGHT, 'ro_red', free=free)
    for x, s in TABLES:
        if kind == 'M' or x < 4.72: table(m, x, s)
    end_wall(m, -XB, -1)
    if kind == 'M': end_wall(m, XB, 1)
    else:
        for x, d in FIRST: group(m, x, d, FIRST_Y[:2], 'ro_blue', .46, free=x < 7); group(m, x, d, FIRST_Y[:1:-1], 'ro_blue', .46, free=x < 7)
        for x, s in FIRST_TABLES: table(m, x, s, .80, .52)
        cab_wall(m); partition(m, 5.80)
def cab_wall(m):
    x = CAB; across(m, 'ro_gold', x, (x - 5, 0, 2.2)); m.box('ro_shell', x - .012, x + .01, -.36, .36, ZF + .01, ZF + 1.93, skip='X'); m.box('ri_gloss', x - .018, x, -.14, .14, ZF + 1.35, ZF + 1.70, skip='X'); m.box('ri_alu', x - .045, x, -.32, -.26, ZF + .98, ZF + 1.10); [m.box('ri_black', x - .015, x, y - .008, y + .008, ZF, ZF + 1.94, skip='X') for y in (-.372, .372)]; m.box('ri_black', x - .015, x, -.38, .38, ZF + 1.932, ZF + 1.948, skip='X')
def partition(m, x):
    """between the doors and the first class: glass above, panels below, open in the middle"""
    for sg in (1, -1):
        yi = .40; m.box('ro_frame', x - .018, x + .018, sg * yi, sg * 1.306, ZF, ZF + .90, skip='zZyY'); m.box('ri_alu', x - .024, x + .024, sg * yi, sg * 1.306, ZF + .895, ZF + .93, skip='yY'); m.box('ri_alu', x - .024, x + .024, sg * (yi - .02), sg * (yi + .02), ZF, ZC, skip='zZ'); m.box('ri_alu', x - .024, x + .024, sg * yi, sg * 1.09, ZF + 1.96, ZF + 2.0, skip='Yy'[sg > 0]); m.p_ = m.p; m.piece(m.p + '_glass'); m.flat('ri_glass', [(yi + .02, ZF + .93), (1.30, ZF + .93), (1.30, 2.85), (1.255, 2.93), (1.15, ZF + 1.96), (yi + .02, ZF + 1.96)], [], lambda y, z: (x, sg * y, z), (x - 9, sg * .8, 2)); m.piece(m.p_)
def leaves(m):
    """the inner side of the doors, in front of today's plain one: seals, buttons, a grip.  DoorsA slide on the right side of the coach at -4.72 .. as in t458.doors"""
    Z = np.load(os.environ.get('TODAY', '/home/claude/tr458/work') + '/doors.npz'); C = json.load(open(os.environ.get('TODAY', '/home/claude/tr458/work') + '/doors_mats.json')); return Z, C
LEAF = ([1.013, 1.15, 1.28, 1.42, 1.55, 1.82, 1.97, 2.13, 2.29, 2.45, 2.61, 2.76, 2.88, 2.96, 3.08, 3.194], [1.332, 1.350, 1.359, 1.364, 1.366, 1.366, 1.364, 1.362, 1.358, 1.353, 1.346, 1.336, 1.3255, 1.318, 1.303, 1.285])          # the inner side of today's leaves: height, distance from the middle
def yl(z): return float(np.interp(z, *LEAF))
def bent(m, mat, x0, x1, z0, z1, e, sg, back=-.004):
    """a flat bar that follows the leaf's curve: its front e before the leaf"""
    x0, x1 = sorted((x0, x1)); zs = [z0] + [z for z in LEAF[0] if z0 + .03 < z < z1 - .03] + [z1]; F = [[(x, sg * (yl(z) - e), z) for z in zs] for x in (x0, x1)]; m.grid(mat, F, ((x0 + x1) / 2, 0, (z0 + z1) / 2))
    for i, x in enumerate((x0, x1)): m.grid(mat, [F[i], [(x, sg * (yl(z) - back), z) for z in zs]], (x + (9 if i else -9), sg * 1.3, (z0 + z1) / 2))
    for z, u in ((z0, -9), (z1, 9)): m.face(mat, [(x0, sg * (yl(z) - e), z), (x1, sg * (yl(z) - e), z), (x1, sg * (yl(z) - back), z), (x0, sg * (yl(z) - back), z)], to=((x0 + x1) / 2, sg * 1.3, z + u))
def lining(m, d, sg):
    """both leaves of one doorway, seen from inside, at the closed place"""
    inn = (d, 0, 2.2); Y = lambda z, e: sg * (yl(z) - e)
    for q in (-1, 1):
        a, b = d + q * .032, d + q * .744; c = d + q * .40; H = rrect(c - .132, c + .132, 1.688, 2.892, .095, 4); K = rrect(c - .084, c + .084, 1.742, 2.838, .060, 4); m.ring('ri_black', [(u, Y(z, .010), z) for u, z in H], [(u, Y(z, .010), z) for u, z in K], inn, smooth=True); m.ring('ri_black', [(u, Y(z, .010), z) for u, z in H], [(u, Y(z, -.002), z) for u, z in H], (c, sg * 1.34, 2.29) if False else None, smooth=True) if False else None
        for A, s_ in ((H, 1), (K, -1)):          # its outer and inner edge
            for (u0, z0), (u1, z1) in zip(A, A[1:] + A[:1]):
                if abs(u0 - u1) + abs(z0 - z1) > 1e-6: mu, mz = (u0 + u1) / 2, (z0 + z1) / 2; m.face('ri_black', [(u0, Y(z0, .010), z0), (u1, Y(z1, .010), z1), (u1, Y(z1, -.004), z1), (u0, Y(z0, -.004), z0)], to=(mu + s_ * 9 * (mu - c), Y(mz, .003), mz + s_ * 9 * (mz - 2.29)))
        bent(m, 'ri_black', d, d + q * .030, ZF + .02, 3.12, .012, sg); bent(m, 'ri_alu', a, b, ZF + .012, ZF + .26, .007, sg); bent(m, 'ri_yellow', a, b, ZF + .262, ZF + .285, .0075, sg)          # the rubber where the leaves meet; kick plate and a yellow line
    c = d + sg * .078; z0 = ZF + .98; bent(m, 'ri_gloss', c - .038, c + .038, z0, z0 + .22, .018, sg); n = 14
    for zc, mat in ((ZF + 1.135, 'ri_ring'), (ZF + 1.045, 'ro_redbox')):          # open, close
        A = [(c + .027 * math.cos(t), zc + .027 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; B = [(c + .019 * math.cos(t), zc + .019 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n + 1)[:-1]]; m.ring(mat, [(u, Y(z, .0245), z) for u, z in A], [(u, Y(z, .0245), z) for u, z in B], inn); m.flat('ri_metalgrey', B, [], lambda u, z: (u, Y(z, .0245), z), inn)
        for (u0, z0_), (u1, z1_) in zip(A, A[1:] + A[:1]): m.face(mat, [(u0, Y(z0_, .0245), z0_), (u1, Y(z1_, .0245), z1_), (u1, Y(z1_, .017), z1_), (u0, Y(z0_, .017), z0_)], to=(c + 9 * ((u0 + u1) / 2 - c), sg * 1.33, zc + 9 * ((z0_ + z1_) / 2 - zc)))
def doors(m):
    """SM_Train458_DoorsA and B as they are, with the new inner side; A: right at -4.72, left at +4.72 ... taken from where today's leaves lie"""
    Z, C = leaves(m)
    for w in 'AB':
        m.piece('SM_Train458_Doors' + w).at(); V, M, gV = Z['Doors%s_V' % w], Z['Doors%s_M' % w], Z['Doors%s_gV' % w]; sg = 1 if V.reshape(-1, 3)[:, 1].mean() > 0 else -1; xs = V.reshape(-1, 3)[:, 0]; d = [e for e in DOORS]
        for n in np.unique(M):
            t = V[M == n]; name = 'old_' + str(n); STUFF.setdefault(name, (tuple(int(round(255 * (c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055))) for c in C[str(n)]), .5, 'as today: %s' % n, {})); m.put(name, t.reshape(-1, 3), np.arange(len(t) * 3).reshape(-1, 3), t.reshape(-1, 3)[:, [0, 2]])
        m.put('ri_glass', gV.reshape(-1, 3), np.arange(len(gV) * 3).reshape(-1, 3), gV.reshape(-1, 3)[:, [0, 2]])
        for e in DOORS:
            k = np.abs(xs - e) < 1.2
            if k.sum() > 50: n0 = xs[k].min() - e, xs[k].max() - e; half = [q for q in (-1, 1) if (np.abs(xs - (e + q * .4)) < .3).sum() > 20]; lining_part(m, e, sg, half)
def lining_part(m, d, sg, half):
    """A and B hold one leaf of each doorway: only its own half of the lining goes with it"""
    k = Mesh(); k.piece('x').at(); lining(k, d, sg)
    for mat, q in k.P['x'].items():
        v = np.array(q['v']); f = np.array(q['f']); c = v[f].mean(1)[:, 0] - d; keep = np.zeros(len(f), bool)
        for h in half: keep |= c * h > 0
        if keep.any(): m.put(mat, v[f[keep]].reshape(-1, 3), np.arange(keep.sum() * 3).reshape(-1, 3), np.array(q['uv'])[f[keep]].reshape(-1, 2))
def main():
    m = Mesh(); coach(m, 'M'); coach(m, 'DM'); doors(m); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    with open(os.path.join(HERE, 'out', 'train458_in.json.gz'), 'wb') as g: g.write(gzip.compress(json.dumps(dict(origin=[0, 0, 0], frame='x forward, half way between the bogies; y to the left; z up from the top of the rails', pieces=m.P), separators=(',', ':')).encode(), 9, mtime=0))
    S = {k: [] for k in ('M', 'DM')}          # where one sits: eye 12 cm in front of the foot of the back (x, y, which way he looks), and the foot itself
    for k in S:
        for x, d in ROWS: S[k] += [[round(x + .12 * d, 3), round(y, 3), d, x] for y in LEFT + RIGHT[::-1]] if k == 'M' or x < 4.72 else []
    for x, d in FIRST: S['DM'] += [[round(x + .12 * d, 3), y, d, x] for y in FIRST_Y]
    json.dump(S, open(os.path.join(HERE, 'seats_r2.json'), 'w'))
    used = {k for p in m.P.values() for k in p}; json.dump([dict(name=k, colour=list(v[0]), roughness=v[1], what=v[2], **v[3]) for k, v in STUFF.items() if k in used], open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); T = {p: sum(len(q['f']) for q in d.values()) for p, d in m.P.items()}; print(T); return m
if __name__ == '__main__': main()
