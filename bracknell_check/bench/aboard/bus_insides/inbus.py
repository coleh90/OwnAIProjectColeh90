"""True insides of the buses, one builder for all kinds.  Walls, windows, floors and wheel boxes follow the numbers of the present bodies (next/cars/scripts/busbody.py, B[kind]; read only), so the inside fits the outside; what is where and in which colour: SEEN.md parts 2 to 4; own shapes, sizes assumed.
inside(kind) -> (Geo solid, Geo glass, lamps).   Frame as in Unreal but in metres and y to the left: origin on the road under the middle of the back axle, x forward, z up."""
import sys, math, json, numpy as np, shapely
sys.dont_write_bytecode = True; CARS = '/not/here/next/cars/scripts'; sys.path.append(CARS)
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from busbody import BusBody
import r_core as R, seatbus as SB
T_ = .055          # lining inside the skin
SEATSTYLE = dict(lion='lion', flight='lion', redd='town', plaind='town', south='south', plain='south', red='south', brack='blue', brackl='blue', x94='south')
G_ = lambda a, b, s: np.linspace(a, b, max(2, int(math.ceil(abs(b - a) / s - 1e-6)) + 1))
def arcp(P, r, n=4): return R.arc_path([(p[0], p[1], 0) for p in P], r, n)[:, :2]
def rpoly(P, r=.04, d=0.):
    """an outline with round corners, drawn in by d"""
    q = Polygon(P) if not isinstance(P, Polygon) else P; q = q.buffer(-d, join_style='mitre'); return q.buffer(-r, join_style='mitre').buffer(r, quad_segs=8 if r > .08 else 4)
def ringpts(P): a = np.array(P.exterior.coords)[:-1]; return a if P.exterior.is_ccw else a[::-1]
def dense(P, step):
    out = []
    for a, b in zip(P, np.roll(P, -1, 0)): n = max(1, int(math.ceil(np.linalg.norm(b - a) / step - 1e-6))); out += [a + (b - a) * i / n for i in range(n)]
    return np.array(out)
def panel(g, poly, f, mat, out, su=.35, sv=.30, new=True):
    """a sheet: a flat region (with holes) in two numbers (u, v), laid on the surface f(u, v) -> points; cut along a net so that baked light and curves have points enough"""
    if new: g.new()
    if poly.is_empty: return
    a, b, c, d = poly.bounds; U, V = G_(a, c, su), G_(b, d, sv); T = []
    for i in range(len(U) - 1):
        col = shapely.intersection(poly, sbox(U[i], b - 1, U[i + 1], d + 1))
        if col.is_empty: continue
        for j in range(len(V) - 1):
            q = shapely.intersection(col, sbox(a - 1, V[j], c + 1, V[j + 1]))
            for p in shapely.get_parts(q):
                if p.geom_type != 'Polygon' or p.area < 1e-7: continue
                if len(p.exterior.coords) == 5 and not len(p.interiors) and abs(p.area - (U[i + 1] - U[i]) * (V[j + 1] - V[j])) < 1e-9: T += [[(U[i], V[j]), (U[i + 1], V[j]), (U[i + 1], V[j + 1])], [(U[i], V[j]), (U[i + 1], V[j + 1]), (U[i], V[j + 1])]]; continue
                T += [np.array(t.exterior.coords)[:3].tolist() for t in shapely.get_parts(shapely.constrained_delaunay_triangles(p))]
    T = np.array(T, float).reshape(-1, 3, 2); P = f(T[..., 0], T[..., 1]); g._put(P, T, mat, None); W = g.T[-1]; n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); o = (W.mean(1) - np.array(out[1])) if isinstance(out[0], str) else np.broadcast_to(np.array(out, float), n.shape); k = (n * o).sum(1) < 0; W[k] = W[k][:, ::-1]; g.U[-1][k] = g.U[-1][k][:, ::-1]


class Bus:
    def __init__(s, kind):
        s.kind = kind; s.b = BusBody(kind); q = s.k = s.b.k; s.xb = q['xb']; s.e = q['L'] / 2; s.hw = q['W'] / 2; s.wb = q['xb'] - q['xa']; s.style = SEATSTYLE[kind]; s.g, s.gl, s.lamps = R.Geo(), R.Geo(), []; s.fz = q['floor']; s.fs = q['step'][1]; s.xs = s.X(q['step'][0]); s.two = q['decks'] == 2
        s.seat = {(a, h): SB.seat(s.style, a, h) for a in (0, 1, -1) for h in (0, 1)}; s.poles = []
    def X(s, xo): return s.xb - np.asarray(xo, float) if not np.isscalar(xo) else s.xb - xo
    def yi(s, z, d=T_): z = np.asarray(z, float); return s.b.S(np.zeros_like(z), z) - d
    def x1(s, y, z, d=T_): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); return s.xb - s.b.Xf(np.abs(y), z) - d
    def x0(s, y, z, d=T_): y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); return s.xb - s.b.Xr(np.abs(y), z) + d
    def pane(s, P): return Polygon([(s.xb - a, z) for a, z in P])
    def panes(s, side, up=False):
        """the panes of one side: +1 left (door side), -1 right"""
        q = s.k; u = q['up'] if up else q; L = u['n' if side > 0 else 'o'] if up else q['near' if side > 0 else 'off']; z0, z1 = u['z0'], u['z1']; P = [s.pane([(a, z0), (b, z0), (b, z1), (a, z1)]) for a, b in L] + [s.pane(e['P']) for e in q.get('extra_n' if side > 0 else 'extra_o', [])]
        lo, hi = (q['up']['floor'] - .02, 9) if up else (0, (q['up']['floor'] if s.two else 9)); return [p for p in P if lo < p.centroid.y < hi]


# ------------------------------------------------------------------ lining: side walls with their windows, cove and ceiling, front and back
def walls(s, zf, zc, up, side, xlim=(-9., 99.), cut=()):
    """one side wall from the floor to the top of the windows.  cut: openings (doorway) as polygons in (x, z)"""
    g, gl, q = s.g, s.gl, s.k; u = q['up'] if up else q; zs, zt = u['z0'] - .022, u['z1'] + .035; f = lambda x, z, d=0.: np.stack([x, side * (s.yi(z) + d), z], -1); o = (0, -side, 0); W = s.panes(side, up); lim = lambda a, b: Polygon([(float(max(s.x0(s.yi(z), z) - .014, xlim[0])), z) for z in G_(a, b, .06)] + [(float(min(s.x1(s.yi(z), z) + .014, xlim[1])), z) for z in G_(a, b, .06)[::-1]]); low = [p for p in W if p.bounds[1] < zs - .03]; cut = list(cut)
    H = [rpoly(p, .045, .040) for p in W]; hole = unary_union(H + cut); g.new()
    panel(g, lim(zs, zt).difference(hole), f, 'b_wall', o, .34, .22); panel(g, lim(zf, zs - .075).difference(hole), f, 'b_dado', o, .5, .34)
    sill = lim(zs - .075, zs).difference(unary_union([p.buffer(.02) for p in low] + cut)); panel(g, sill, lambda x, z: f(x, z, -.014), 'b_sill', o, .5, .08); a, b, c, d = lim(zs - .075, zs).bounds
    for part in shapely.get_parts(sill):
        if part.is_empty or part.geom_type != 'Polygon': continue
        a, _, c, _ = part.bounds; xs = G_(a, c, .5); g.new(); g.grid(np.stack([np.stack([xs, side * (s.yi(np.full_like(xs, zs)) - e), np.full_like(xs, zs)], -1) for e in (.014, 0.)], 1), 'b_sill', (0, 0, 1)); g.new(); g.grid(np.stack([np.stack([xs, side * (s.yi(np.full_like(xs, zs - .075)) - e), np.full_like(xs, zs - .075)], -1) for e in (.014, 0.)], 1), 'b_sill', (0, 0, -1))
        if s.style == 'lion' and up: g.new(); g.grid(np.stack([np.stack([xs, side * (s.yi(np.full_like(xs, z)) - .0152), np.full_like(xs, z)], -1) for z in (zs - .046, zs - .036)], 1), 'b_line', o)          # thin line of light in the sill
    for p, h in zip(W, H):
        A = dense(ringpts(h), .25); c = A.mean(0); B = np.array([shapely.ops.nearest_points(h.buffer(.010, quad_segs=4).exterior, shapely.Point(a))[0].coords[0] for a in A]); lay = lambda Q, d: np.stack([Q[:, 0], side * (s.yi(Q[:, 1]) + d), Q[:, 1]], -1)
        P = np.stack([lay(A, 0.), lay(A * .985 + c * .015, .006), lay(A * .985 + c * .015, .030)], 1); P = np.concatenate([P, P[:1]], 0); g.new(); g.grid(P[:, :2], 'b_wall', None); fix(g, (c[0], 0., c[1])); g.new(); g.grid(P[:, 1:], 'b_black', None); fix(g, (c[0], side * (float(s.yi(c[1])) + .01), c[1])); I = A * .955 + c * .045; g.new(); g.ring(lay(A * .985 + c * .015, .030), lay(I, .030), 'b_black', o); gl.new(); gl.face(lay(A * .985 + c * .015, .034), 'b_glass', o)
    n = {i for i in q.get('hop', ())} if not up else {i for i in range(len(W)) if i % 2 == (1 if side > 0 else 0)}; L = u['n' if side > 0 else 'o'] if up else q['near' if side > 0 else 'off']
    for i, (a, b) in enumerate(L):          # opening top lights: a black bar across, a lip to pull
        if i not in n: continue
        zb = u['z1'] - (.22 if up else q['top']); x0, x1 = s.xb - b + .045, s.xb - a - .045; y = float(s.yi(zb)); g.new(); g.box(x0, x1, side * (y - .002), side * (y + .032), zb - .016, zb + .016, 'b_black', b=.004); g.new(); g.box((x0 + x1) / 2 - .07, (x0 + x1) / 2 + .07, side * (y - .018), side * (y + .0), zb - .008, zb + .010, 'b_black', b=.004)
def fix(g, pt):
    T = g.T[-1]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = (n * (np.array(pt) - T.mean(1))).sum(1) < 0; T[k] = T[k][:, ::-1]; g.U[-1][k] = g.U[-1][k][:, ::-1]
def cove(s, zt, zc, y1, r1=.16):
    """section from the top of the windows to the flat ceiling at y1"""
    y = float(s.yi(zt)); C = arcp([(y, zt), (y - .012, zt + .45 * (zc - zt)), (y1, zc)], [r1], 5); return np.concatenate([C[i:i + 1] + (C[i + 1:i + 2] - C[i:i + 1]) * np.linspace(0, 1, max(1, int(math.ceil(np.linalg.norm(C[i + 1] - C[i]) / .07 - 1e-6))), endpoint=False)[:, None] for i in range(len(C) - 1)] + [C[-1:]])
def lay_x(s, prof, side, x0=None, x1=None, step=.30, d=T_):
    """a section drawn along the bus, its ends on the front and back lining"""
    prof = np.asarray(prof, float); a = np.array([float(s.x0(y, z, d)) - .014 for y, z in prof]) if x0 is None else np.full(len(prof), float(x0)); b = np.array([float(s.x1(y, z, d)) + .014 for y, z in prof]) if x1 is None else np.full(len(prof), float(x1)); n = len(G_(a.min(), b.max(), step)); t = np.linspace(0, 1, n)[:, None]; X = a + (b - a) * t; P = np.empty((n, len(prof), 3)); P[..., 0] = X; P[..., 1] = side * prof[:, 0]; P[..., 2] = prof[:, 1]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]; return P, np.stack([X, np.broadcast_to(v, X.shape)], -1)
def ceiling(s, zt, zc, up, x0=None, x1=None, sides=(1, -1)):
    g = s.g; dn = ('from', (3., 0, zc - 1.0)); st = s.style; q = s.k
    def strip(prof, side, mat, step=.30, new=True, a=None, b=None): P, U = lay_x(s, prof, side, x0 if a is None else a, x1 if b is None else b, step); new and g.new(); g.grid(P, mat, (0, 0, -1), U)
    def lamp(y0, y1, z, side, a, b, mat='b_light', n=1.17):
        k = max(1, int(round((b - a) / n)))
        for i in range(k): s.lamps.append(((a + (b - a) * i / k, side * y0, z - .002), ((b - a) / k, 0, 0), (0, side * (y1 - y0), 0), (0, 0, -1), 1.))
    ends = lambda y, z: (float(s.x0(y, z)) if x0 is None else x0, float(s.x1(y, z)) if x1 is None else x1)
    for side in sides:
        if st == 'lion':          # glossy white middle, dark channel, strip of light, cream cove
            strip([(0, zc), (.15, zc), (.30, zc)], side, 'b_ceil'); strip([(.30, zc), (.304, zc + .016), (.366, zc + .016), (.370, zc)], side, 'b_channel'); strip([(.370, zc), (.384, zc)], side, 'b_ceil'); a, b = ends(.42, zc); a, b = a + .12, b - (.75 if up else .3); strip([(.384, zc - .001), (.40, zc - .006), (.44, zc - .006), (.456, zc - .001)], side, 'b_light', .6, a=a, b=b); lamp(.388, .452, zc - .007, side, a, b); strip([(.384, zc), (.456, zc)], side, 'b_ceil')
            C = cove(s, zt, zc, .456)[::-1]; strip(C, side, 'b_cream', .24)
            for x in np.arange(a + .9, b - .3, 1.5):
                for k_, (y, r) in enumerate(((.62, .052), (.62, .026))): c = np.array([x + .22 * k_, side * y, zc - .0005]); disc(g, c - [0, 0, .001], r, 'b_speaker' if k_ == 0 else 'b_black', (0, 0, -1)); ringz(g, c, r, 'b_trim', .006)
        elif st == 'south':
            strip([(0, zc), (.2, zc), (.42, zc)], side, 'b_ceil'); a, b = ends(.5, zc); a, b = a + .15, b - (.8 if not s.two else .5); strip([(.42, zc), (.424, zc - .010), (.436, zc - .012)], side, 'b_trim'); strip([(.436, zc - .012), (.49, zc - .016), (.545, zc - .012)], side, 'b_light', .6, a=a, b=b); lamp(.44, .54, zc - .017, side, a, b); strip([(.436, zc - .008), (.545, zc - .008)], side, 'b_ceil'); strip([(.545, zc - .012), (.557, zc - .010), (.561, zc)], side, 'b_trim'); strip(np.r_[[(.561, zc)], cove(s, zt, zc, .70)[::-1]], side, 'b_cream', .24)
        elif st == 'town':
            C = cove(s, zt, zc, .56, .22)[::-1]; strip(np.r_[[(0, zc), (.2, zc), (.4, zc)], C], side, 'b_ceil', .24); a, b = ends(.6, zc); yy, zz = C[max(1, len(C) // 2)]; j = max(1, len(C) // 2); t = np.array(C[j]) - np.array(C[j - 1]); t = t / np.linalg.norm(t); nr = np.array([t[1], -t[0]]); nr = nr if nr[1] < 0 else -nr; m = (np.array(C[j]) + np.array(C[j - 1])) / 2
            for x in np.arange(a + .55, b - .5, 1.10):          # large flat oval lamps along the cove
                an = np.linspace(0, 2 * math.pi, 28, endpoint=False); E = lambda r, d: np.stack([x + .30 * r * np.cos(an), side * (m[0] + t[0] * .085 * r * np.sin(an) + nr[0] * d), m[1] + t[1] * .085 * r * np.sin(an) + nr[1] * d], -1); g.new(); g.face(E(1., .016), 'b_light', (0, side * nr[0], nr[1])); g.new(); g.ring(E(1.10, .0), E(1.0, .017), 'b_trim', ('from', (x, side * (m[0] - nr[0] * .1), m[1] - nr[1] * .1))); s.lamps.append(((x - .24, side * (m[0] - t[0] * .06 + nr[0] * .018), m[1] - t[1] * .06 + nr[1] * .018), (.48, 0, 0), (0, side * t[0] * .12, t[1] * .12), (0, side * nr[0], nr[1]), 1.))
        else:          # older town bus: white ceiling, two long covers beside the gangway
            strip([(0, zc), (.2, zc), (.43, zc)], side, 'b_ceil'); a, b = ends(.5, zc); a, b = a + .25, b - .95; strip([(.43, zc), (.445, zc - .030), (.475, zc - .038)], side, 'b_trim', a=a, b=b); strip([(.475, zc - .038), (.52, zc - .040), (.565, zc - .036)], side, 'b_light', .6, a=a, b=b); lamp(.48, .56, zc - .041, side, a, b); strip([(.565, zc - .036), (.60, zc - .022), (.612, zc)], side, 'b_trim', a=a, b=b); strip([(.43, zc), (.612, zc)], side, 'b_ceil'); strip(np.r_[[(.612, zc)], cove(s, zt, zc, .74)[::-1]], side, 'b_cream', .24)
def disc(g, c, r, mat, n, k=16): a = np.linspace(0, 2 * math.pi, k, endpoint=False); n = np.array(n, float); u = np.cross(n, [1., 0, 0]) if abs(n[0]) < .9 else np.cross(n, [0, 1., 0]); u /= np.linalg.norm(u); v = np.cross(n, u); g.new(); g.face(np.array(c) + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) + n * .0012, mat, n, np.c_[.5 + .5 * np.cos(a), .5 + .5 * np.sin(a)])
def ringz(g, c, r, mat, h=.006, k=16): g.new(); g.lathe([(r * 1.16, 0), (r * 1.10, h), (r, h), (r * .98, .001)], R.frame(np.array(c), (1, 0, 0), (0, -1, 0)), mat, k, ('from', np.array(c) + [0, 0, .05]))
def section(s, zf, zt, zc, y1):
    """the inner outline in (y, z): left half from the floor up to the middle of the ceiling, then the mirrored right half"""
    L = [(float(s.yi(z)), z) for z in G_(zf, zt, .10)] + [tuple(p) for p in cove(s, zt, zc, y1)[1:]] + [(0., zc)]; return Polygon(L + [(-y, z) for y, z in L[::-1][1:]])
Y1 = dict(lion=.456, south=.70, town=.56, blue=.74)
def cap(s, zf, zt, zc, front, hole, mats, xpl=None, below=None):
    """front or back lining round a window (outline in (y, z)); below: height under which it is dark.  xpl: a flat wall at that x instead of the curved one"""
    g = s.g; S = section(s, zf, zt, zc, Y1[s.style]); fx = (lambda y, z, d=0.: np.stack([(s.x1(y, z) + d) if front else (s.x0(y, z) - d), y, z], -1)) if xpl is None else (lambda y, z, d=0.: np.stack([np.full(np.shape(y), xpl), y, z], -1)); o = (-1, 0, 0) if front else (1, 0, 0); h = rpoly(hole, .15 if front else .09, .045).simplify(.0007) if hole is not None else Polygon(); reg = S.difference(h); zb = below or -9
    panel(g, reg.intersection(sbox(-9, zb, 9, 9)), fx, mats[0], o, .16, .16); zb > zf and panel(g, reg.intersection(sbox(-9, -9, 9, zb)), fx, mats[1], o, .3, .3)
    if front and xpl is None:
        z = G_(max(zf, zb) + .0, zt, .1); [(g.new(), g.grid(np.stack([np.stack([s.x1(s.yi(z) - e, z) - .0015, sd * (s.yi(z) - e), z], -1) for e in (.030, .035)], 1), 'b_joint', o)) for sd in (1, -1)]
    if hole is not None:
        A = dense(ringpts(h), .16); c = A.mean(0); lay = lambda Q, d: fx(Q[:, 0], Q[:, 1], d); P = np.stack([lay(A, 0), lay(A * .99 + c * .01, .012), lay(A * .99 + c * .01, .034)], 1); P = np.concatenate([P, P[:1]], 0); g.new(); g.grid(P, 'b_black', None); fix(g, (float(P[..., 0].mean()), c[0], c[1])); g.new(); g.ring(lay(A * .99 + c * .01, .034), lay(A * .965 + c * .035, .034), 'b_black', o); s.gl.new(); s.gl.soup(*sheet(A * .985 + c * .015, lambda y, z: fx(y, z, .038), o), 'b_glass')
def sheet(P, f, o):
    g = R.Geo(); panel(g, Polygon(P), f, 'x', o, .3, .3); return g.T[0], g.U[0]
def half(P): L = [tuple(p) for p in P]; return Polygon(L + [(-y, z) for y, z in L[::-1]])          # outlines in the tables are half ones, from the middle


# ------------------------------------------------------------------ things
def pole(s, P, r=.0165, mat='b_pole', n=8, joints=True, button=None):
    g = s.g; g.new(); P = np.asarray(P, float); Q = [P[0]]
    for a, b in zip(P[:-1], P[1:]): k = max(1, int(math.ceil(np.linalg.norm(b - a) / .26 - 1e-6))); Q += [a + (b - a) * i / k for i in range(1, k + 1)]          # points enough for the baked light
    g.tube(Q, r, mat, n, caps=False)
    if joints:
        for p, q in ((P[0], P[1]), (P[-1], P[-2])): d = np.array(q, float) - p; d /= np.linalg.norm(d); u = np.cross(d, [1., 0, 0] if abs(d[0]) < .9 else [0, 1., 0]); u /= np.linalg.norm(u); g.new(); g.lathe([(r * 1.9, 0), (r * 1.85, .010), (r * 1.3, .030), (r * 1.0, .034)], R.frame(p, u, np.cross(d, u), d), 'b_joint', 10, ('from', np.array(p, float) + d * .015))
    if button is not None: b = np.array(button, float); g.new(); g.box(b[0] - .024, b[0] + .024, b[1] - .021, b[1] + .021, b[2] - .042, b[2] + .042, 'b_stopbox', b=.007); [disc(g, b + [sg * .0245, 0, .004], .014, 'b_stop', (sg, 0, 0), 10) for sg in (1, -1)]
def put(s, x, y, z, aisle=0, hi=1): M = np.eye(4); M[:3, 3] = (x, y, z); s.g.add(s.seat[(aisle, hi)], M)
def pair(s, x, side, z, ya, yw, hi=1, leg=True):
    """two seats beside each other, x = foot of the backs; side +1 left"""
    put(s, x, side * yw, z, 0, hi); put(s, x, side * ya, z, -side, hi)
    if leg: M = np.eye(4); M[:3, 3] = (x, 0, z); s.g.add(SB.under(side * ya, side * (yw + .18), s.style, hi), M)
def steps(g, x0, dx, n, y0, y1, z0, h, d=1, mats=('b_stave', 'b_riser', 'b_nose')):
    """n steps that rise from z0 by h each; the first riser at x0, treads dx deep, going towards d along x"""
    for i in range(n):
        a, z = x0 + d * dx * i, z0 + h * (i + 1); g.new(); g.quad((a, y0, z - h), (a, y1, z - h), (a, y1, z), (a, y0, z), mats[1], (-d, 0, 0), n=(2, 1)); g.new(); g.quad((a, y0, z), (a + d * (dx + .015), y0, z), (a + d * (dx + .015), y1, z), (a, y1, z), mats[0], (0, 0, 1), n=(1, 2), uv=None); g.new(); g.box(a - d * .004, a + d * .036, y0 + .004, y1 - .004, z - .034, z + .0035, mats[2], b=.003)
def board(s, P, mat, o, t=.016, edge='b_trim'):
    """an upright board seen from both sides: outline P (3D, flat)"""
    P = np.asarray(P, float); o = np.array(o, float); o /= np.linalg.norm(o); g = s.g; g.new(); g.face(P + o * t / 2, mat, o); g.new(); g.face(P - o * t / 2, mat, -o); g.new(); g.ring(P + o * t / 2, P - o * t / 2, edge, ('from', P.mean(0)))
def screens_up(s, zf, zc):
    """over the windscreen upstairs: a dark glass panel with cut-off lower corners; in it the screen that names the next stop and the sign in lamps"""
    g = s.g; w, h, ch = .60, .235, .06; zt = zc - .030; zb = zt - h; xt = float(s.x1(0, zt)) - .115; xb_ = float(s.x1(0, zb)) - .165; f = lambda y, v, d=0.: np.array([xt + (xb_ - xt) * v - .97 * d, y, zt - h * v - .22 * d]); O = [(-w, 0), (w, 0), (w, 1 - ch / h), (w - ch, 1), (-w + ch, 1), (-w, 1 - ch / h)]; F = np.array([f(y, v) for y, v in O]); B = np.array([f(y, v, -.05) for y, v in O]); g.new(); g.face(F, 'b_gloss', (-1, 0, -.2)); g.new(); g.ring(F, B + [.03, 0, .0], 'b_trim', ('from', F.mean(0) + [.05, 0, 0])); sc = lambda y0, y1, v0, v1, m, d=.0025: (g.new(), g.quad(f(y0, v1, d), f(y1, v1, d), f(y1, v0, d), f(y0, v0, d), m, (-1, 0, -.2), n=(3, 1), uv=(0, 0, 1, 1)))
    sc(.52, -.13, .10, .86, 'b_scr'); sc(.50, -.11, .47, .80, 'b_next', .0035); sc(-.20, -.52, .34, .62, 'b_bell')
def screen_box(s, c, w, h, tilt, mat_side='b_trim', back=True):
    """a hanging screen across the gangway, looking backwards: next stop above, the lamp sign under it"""
    g = s.g; c = np.array(c, float); a = math.radians(tilt); n = np.array([-math.cos(a), 0, -math.sin(a)]); u = np.array([0, -1., 0]); v = np.cross(n, u) * -1; v = v if v[2] > 0 else -v; P = lambda y, z, d=0.: c + u * y + v * z + n * d; g.new(); W, H = w / 2, h / 2; M = R.frame(c, u, v, n); g.slab(R.rrect(-W - .02, W + .02, -H - .02, H + .02, .02, 3), -.055, .0, M, ('b_trim', 'b_gloss', 'b_trim'), b=(.006, .006)); g.new(); g.quad(P(-W, -H, .0015), P(W, -H, .0015), P(W, H, .0015), P(-W, H, .0015), 'b_scr', n, n=(3, 2), uv=(0, 0, 1, 1)); g.new(); g.quad(P(-W * .94, -H * .55, .0025), P(W * .94, -H * .55, .0025), P(W * .94, H * .38, .0025), P(-W * .94, H * .38, .0025), 'b_next', n, n=(3, 1), uv=(0, 0, 1, 1))
def bell(s, c, w, h, tilt=8):
    g = s.g; c = np.array(c, float); a = math.radians(tilt); n = np.array([-math.cos(a), 0, -math.sin(a)]); u = np.array([0, -1., 0]); v = np.array([-math.sin(a), 0, math.cos(a)]); g.new(); g.slab([(-w / 2 - .02, -h / 2 - .015), (w / 2 + .02, -h / 2 - .015), (w / 2 + .02, h / 2 + .015), (-w / 2 - .02, h / 2 + .015)], -.05, 0, R.frame(c, u, v, n), ('b_trim', 'b_gloss', 'b_trim'), b=(.004, .004)); P = lambda y, z: c + u * y + v * z + n * .0015; g.new(); g.quad(P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2), 'b_bell', n, uv=(0, 0, 1, 1))
def notice(s, c, w, h, n, name):
    g = s.g; c = np.array(c, float); n = np.array(n, float); u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); P = lambda a, b: c + u * a + np.array([0, 0, b]) + n * .0015; g.new(); g.quad(P(-w / 2, -h / 2), P(w / 2, -h / 2), P(w / 2, h / 2), P(-w / 2, h / 2), 'b_signs:' + name, n, uv=(0, 0, 1, 1))


# ------------------------------------------------------------------ the driver's place and the door
def cab(s, zc):
    """on the right in front: moulded dashboard, wheel, seat, half-height door with a clear screen, wall behind; seen from the passengers' side"""
    g, gl, q = s.g, s.gl, s.k; fz = s.fz; dx = (s.X(q['door'][1]), s.X(q['door'][0])); X1, X0 = dx[1], dx[0]; hw = s.hw; zd = q.get('dash', .965) + .03; ys = q.get('ydrv', .66); yd = q.get('ycab', .215); W = float(s.yi(1.0)) - .02
    # dashboard: one moulded piece from the windscreen back to the driver's knees, round the wheel; on the left it ends low beside the door
    Y = np.linspace(W, -W, 25); front = s.x1(Y, np.full(25, zd)) + .01; back = X1 - .02 - .22 * np.exp(-((Y + ys) / .46) ** 4) + .10 * np.clip((Y - .1) / .5, 0, 1) ** 2; back = np.minimum(back, front - .10); z_ = lambda k: zd + k; rows = []
    for x1, xb, y in zip(front, back, Y): rows.append([(x1, y, zd - .01), ((x1 + xb) / 2, y, zd + .018), (xb + .05, y, zd + .010), (xb + .012, y, zd - .008), (xb, y, zd - .045), (xb + .03, y, zd - .20), (xb + .10, y, zd - .40), (xb + .12, y, fz)])
    g.new(); g.grid(np.array(rows), 'b_dash', ('from', (X1 + .3, 0, fz + .2))); xd = float(np.interp(-(-ys), -Y, back)) if False else float(back[np.argmin(np.abs(Y + ys))])
    g.new(); g.slab(R.rrect(-.27, .27, -.02, .15, .04, 3), -.16, 0, R.frame((xd + .04, -ys, zd + .015), (0, -1, 0), (.25, 0, .97)), 'b_dash', b=(.012, .012)); g.new(); g.face([(xd + .036 + .12 * (z - .02) * 0 + .25 * z, -ys - y, zd + .02 + z) for y, z in R.rrect(-.20, .20, .012, .115, .02, 3)], 'b_dials', (-1, 0, .25), lambda P: np.c_[(-(P[:, 1] + ys) + .20) / .40, (P[:, 2] - zd - .032) / .103])
    c = np.array([xd - .14, -ys, zd + .115]); ax = np.array([-.50, 0, .866]); u = np.array([0, 1., 0]); v = np.cross(ax, u); t = np.linspace(0, 2 * math.pi, 29); Rw = q.get('Rw', .222); g.new(); g.tube([c + Rw * (math.cos(a) * u + math.sin(a) * v) for a in t], .0145, 'b_black', 8, caps=False); g.new(); g.lathe([(.085, -.03), (.083, .004), (.06, .012), (0, .014)], R.frame(c - ax * .02, u, v, ax), 'b_black', 16, ('from', c - ax * .3)); [(g.new(), g.tube([c - ax * .015 + .06 * (math.cos(a) * u + math.sin(a) * v), c + Rw * (math.cos(a) * u + math.sin(a) * v)], .012, 'b_black', 6, caps=False)) for a in (math.radians(200), math.radians(340), math.radians(90))]; g.new(); g.tube([c - ax * .02, c - ax * .16, (xd + .10, -ys, zd - .10)], .036, 'b_black', 10, caps=False)
    # seat
    xs = X0 + .34; z = fz + .56; g.new(); g.box(xs, xs + .47, -ys - .25, -ys + .25, z - .06, z + .05, 'b_drvseat', b=.03, n=(3, 3, 1)); M = R.frame((xs + .02, -ys, z), (0, -1, 0), (-.16, 0, .987)); g.new(); g.slab(R.rrect(-.24, .24, .02, .66, .07, 4), -.05, .05, M, 'b_drvseat', b=(.03, .03), n=2); g.new(); g.slab(R.rrect(-.13, .13, .68, .86, .05, 4), -.04, .04, M, 'b_drvseat', b=(.025, .025), n=2); g.new(); g.box(xs + .1, xs + .38, -ys - .13, -ys + .13, fz + .1, z - .06, 'b_black', b=.02)
    g.new(); g.box(X0 - .02, X1 + .05, -W, -.24, fz, fz + .14, 'b_dash', b=.01)
    # door of the cab: low, pale, money tray, clear screen above, rail
    zh = fz + .98; xa, xb = X0 + .08, X1 - .20; g.new(); g.box(xa, xb, -yd - .035, -yd, fz + .03, zh, 'b_cabdoor', b=.012, n=(3, 1, 3)); g.new(); g.box(xa - .01, xb + .03, -yd - .06, -yd + .035, zh - .012, zh + .014, 'b_trim', b=.006); g.new(); g.box(xb - .22, xb - .02, -yd - .10, -yd + .06, zh + .014, zh + .20, 'b_black', b=.02); g.new(); g.box(xb - .20, xb - .04, -yd + .058, -yd + .064, zh + .06, zh + .17, 'b_gloss', b=.002); disc(g, (xb - .12, -yd + .0642, zh + .115), .028, 'b_reader', (0, 1, 0))
    O = [(xa, zh + .014), (xb - .24, zh + .014), (xb - .24, zh + .30), (xb - .02, zh + .42), (xb - .02, zh + .86), (xa, zh + .86)]; gl.new(); gl.face([(x, -yd - .018, z) for x, z in O], 'b_screenglass', (0, 1, 0)); g.new(); g.ring([(x, -yd - .012, z) for x, z in O], [(x, -yd - .024, z) for x, z in O], 'b_trim', ('from', (xa + .3, -yd - .018, zh + .4)))
    pole(s, [(xb + .01, -yd - .01, fz), (xb + .01, -yd - .01, zc)]); pole(s, [(xa - .03, -yd - .01, fz), (xa - .03, -yd - .01, zc)], button=(xa - .03, -yd - .01, fz + 1.25))
    # wall behind the driver: closed below, dark glass above
    zt = min(zc - .02, fz + 2.05); P = [(X0 + .02, -yd - .02, fz), (X0 + .02, -W, fz), (X0 + .02, -W + .02, zt), (X0 + .02, -yd - .02, zt)]; board(s, P, 'b_bulk', (-1, 0, 0), .03); g.new(); g.face([(X0 + .0045, y, z) for y, z in R.rrect(-W + .10, -yd - .12, fz + 1.12, zt - .12, .05, 4)], 'b_gloss', (-1, 0, 0)); notice(s, (X0 + .004, -yd - .42, fz + .86), .30, .20, (-1, 0, 0), 'rules')
def door(s, zc):
    """the folding or gliding door on the left, from inside: two tall glass leaves in black frames, a pale rail on each, the opening box above"""
    g, gl, q = s.g, s.gl, s.k; a, b, z0, z1 = q['door']; xa, xb = s.xb - b, s.xb - a; xm = (xa + xb) / 2; f = lambda x, z, d=0.: np.stack([x, s.yi(z) + d, z], -1); zf = s.fz
    for i, (u0, u1) in enumerate(((xa + .02, xm - .006), (xm + .006, xb - .02))):
        out = sbox(u0, zf + .01, u1, z1 - .03); w = rpoly(sbox(u0 + .055, zf + .16, u1 - .055, z1 - .10), .05); panel(g, out.difference(w), lambda x, z: f(x, z, .018), 'b_black', (0, -1, 0), .3, .3); A = dense(ringpts(w), .3); gl.new(); gl.face(np.stack([A[:, 0], s.yi(A[:, 1]) + .030, A[:, 1]], -1), 'b_glass', (0, -1, 0)); g.new(); g.ring(np.stack([A[:, 0], s.yi(A[:, 1]) + .018, A[:, 1]], -1), np.stack([A[:, 0], s.yi(A[:, 1]) + .045, A[:, 1]], -1), 'b_black', None); fix(g, ((u0 + u1) / 2, float(s.yi(1.3)) + .03, (zf + z1) / 2))
        x = u0 + .10 if i else u1 - .10; y = float(s.yi(1.2)); pole(s, [(x, y + .016, zf + .50), (x, y - .055, zf + .56), (x, y - .055, zf + 1.36), (x, y + .016, zf + 1.42)], .0135, joints=False)
    j = lambda x: g.grid(np.stack([np.stack([np.full(6, x), s.yi(G_(zf, z1, .5)[:6] if False else np.linspace(zf, z1 - .02, 6)) + d, np.linspace(zf, z1 - .02, 6)], -1) for d in (0., .05)], 1), 'b_trim', None); [(g.new(), j(x), fix(g, (xm, float(s.yi(1.2)), 1.2))) for x in (xa, xb)]
    y = float(s.yi(z1)); g.new(); g.box(xa - .02, xb + .02, y - .16, y + .03, z1 - .03, min(zc - .02, z1 + .17), 'b_cream', b=.02, n=(4, 1, 1)); bz = min(zc - .02, z1 + .17); notice(s, (xa + .22, y - .1605, (z1 + bz) / 2 + .02), .26, .08, (0, -1, 0), 'exit'); g.new(); g.box(xa, xb, y - .02 if False else float(s.yi(zf)) - .05, float(s.yi(zf)) + .05, zf - .02, zf + .004, 'b_nose', b=.002)
def wheelbox(s, x, side, yin, zf, zb, r, mat='b_dado', top='b_board'):
    """box over a wheel: rounded front and back upper edges"""
    g = s.g; W = float(s.yi(.9)) + .02; pr = arcp([(x + r, zf), (x + r, zb), (x - r, zb), (x - r, zf)], .16, 4); P = np.stack([np.stack([pr[:, 0], np.full(len(pr), side * y), pr[:, 1]], -1) for y in np.linspace(yin, W, 4)], 1); g.new(); g.grid(P, mat, ('from', (x, side * W, zf))); g.new(); g.face([(p[0], side * yin, p[1]) for p in pr], mat, (0, -side, 0))
def bay(s, x0, x1, side, zf, zc):
    """room for wheelchairs and prams: rail along the wall, padded back rest on a hoop, blue sign and button"""
    g = s.g; y = float(s.yi(1.0)); pole(s, [(x0, side * (y - .01), zf + .90), (x0 + .04, side * (y - .07), zf + .90), (x1 - .04, side * (y - .07), zf + .90), (x1, side * (y - .01), zf + .90)], .017, joints=False); xb = x0 - .02; pole(s, R.arc_path([(xb, side * (y - .05), zf + .45), (xb, side * .40, zf + .45), (xb, side * .40, zf + 1.18), (xb, side * .62, zf + 1.20)], [.09, .09], 5), .018, joints=False); g.new(); g.slab(R.rrect(-.15, .15, .06, .74, .06, 4), -.025, .03, R.frame((xb + .035, side * .62, zf + .45), (0, -1, 0), (0, 0, 1)), 'b_pad', b=(.012, .02), n=2); notice(s, ((x0 + x1) / 2, side * (y - .001), zf + .66), .20, .20, (0, -side, 0), 'chair'); b = np.array([x1 - .16, side * (y - .012), zf + .80]); g.new(); g.box(b[0] - .05, b[0] + .05, b[1] - .012, b[1] + .012, b[2] - .05, b[2] + .05, 'b_trim', b=.006); disc(g, b + [0, -side * .0125, 0], .030, 'b_bluebtn', (0, -side, 0))
def rack(s, x0, x1, side, z0, zc, shelves=2, y1=.50):
    """luggage pen of pale tubes on the box over a front wheel"""
    y0 = float(s.yi(1.1)) - .03
    for x in (x0, x1): pole(s, [(x, side * y1, z0), (x, side * y1, zc)], .015)
    for k in range(shelves):
        z = z0 + .30 + .42 * k; pole(s, [(x0, side * y0, z), (x0, side * y1, z), (x1, side * y1, z), (x1, side * y0, z)], .0125, joints=False); [pole(s, [(x, side * y0, z - .05), (x, side * y1, z - .05)], .006, joints=False, n=5) for x in np.linspace(x0 + .08, x1 - .08, 7)] if k else None


# ------------------------------------------------------------------ decks
def pole_row(s, x, side, y, z0, zc, bent=True, button=True):
    """pole at the gangway: leaves the seat's shoulder (or the floor) and bends to the ceiling"""
    P = [(x, side * y, z0), (x, side * y, zc - .42), (x, side * (y + .16), zc - .02), (x, side * (y + .16), zc)] if bent else [(x, side * y, z0), (x, side * y, zc)]; pole(s, R.arc_path(P, [.35, .02], 5) if bent else P, button=(x, side * y, z0 + (.40 if z0 > s.fz + .9 else 1.25)) if button else None)
def upper(s):
    q, g, gl = s.k, s.g, s.gl; u = q['up']; zf, zc = u['floor'], u['ceil']; zt = u['z1'] + .035; W = float(s.yi(zf + .1)); a, b, ys = q['stair']; xa, xb = s.xb - b, s.xb - a; fwd = bool(q.get('stairfwd')); yr = -W; ya, yw = .515, .955
    [walls(s, zf, zc, True, sd) for sd in (1, -1)]; ceiling(s, zt, zc, True); cap(s, zf, zt, zc, True, half(q['ws2']), ('b_cream', 'b_dado'), below=u['z0'] - .05); cap(s, zf, zt, zc, False, half(q['rw']) if q['rw'][0][1] > zf else half(q['rw2']), ('b_wall', 'b_dado'), below=u['z0'] - .05)
    # floor: golden strips along the gangway, darker boards under the seats, open over the stairs
    X = G_(-3.5, 9.5, .4); outl = Polygon([(float(s.x0(y, zf)), y) for y in np.linspace(-W, W, 13)] + [(float(s.x1(y, zf)), y) for y in np.linspace(W, -W, 13)]); well = sbox(xa, -2, xb, -ys); fl = lambda x, y, d=0.: np.stack([x, y, np.full(np.shape(x), zf + d)], -1); mid = sbox(-9, -.275, 99, .275); reg = outl.difference(well); panel(g, reg.intersection(mid), fl, 'b_stave', (0, 0, 1), .4, .28); panel(g, reg.difference(mid), fl, 'b_board', (0, 0, 1), .4, .35)
    # stair well: shaft between the decks, guard, rail
    zl = q['ceil']; dn = zl - .02; mats = 'b_gloss' if s.style == 'lion' else 'b_guard'
    for P, o in (([(xa, -ys), (xb, -ys)], (0, -1, 0)), ([(xa, -ys), (xa, yr)], (1, 0, 0)), ([(xb, -ys), (xb, yr)], (-1, 0, 0))): (x0, y0), (x1, y1) = P; g.new(); g.quad((x0, y0, dn), (x1, y1, dn), (x1, y1, zf), (x0, y0, zf), 'b_wall', o, n=(4, 1))
    h = .80; e0, e1 = (xa, xb - .10) if fwd else (xa + .10, xb); board(s, [(e0, -ys + .016, zf), (e1, -ys + .016, zf), (e1, -ys + .016, zf + h - .12), (e1 - .14, -ys + .016, zf + h), (e0, -ys + .016, zf + h)] if fwd else [(e0, -ys + .016, zf), (e1, -ys + .016, zf), (e1, -ys + .016, zf + h), (e0 + .14, -ys + .016, zf + h), (e0, -ys + .016, zf + h - .12)], mats, (0, 1, 0), .03); xe = xa if fwd else xb; board(s, [(xe, -ys, zf), (xe, yr + .01, zf), (xe, yr + .01, zf + h), (xe, -ys, zf + h)], mats, (-1, 0, 0), .03)
    rl = [(xe, yr + .06, zf + h + .09), (xe, -ys + .016, zf + h + .09), ((e1 - .12) if fwd else (e0 + .12), -ys + .016, zf + h + .09), ((e1 + .02) if fwd else (e0 - .02), -ys + .016, zf + h - .06)]; pole(s, R.arc_path(rl, [.08, .1], 4), .019, joints=False); [pole(s, [(x, -ys + .016, zf + h - .02), (x, -ys + .016, zf + h + .09)], .011, joints=False, n=6) for x in np.linspace(e0 + .2, e1 - .25, 4)]; xp = xb - .02 if fwd else xa + .02; pole(s, [(xp, -ys + .03, zf), (xp, -ys + .03, zc)], .019, button=(xp, -ys + .03, zf + 1.22))
    stairs(s, xa, xb, -ys, yr, fwd)
    # seats
    n = 0
    for side, rows in ((1, u['rows_n']), (-1, u['rows_o'])):
        for i, (xo, _) in enumerate(rows):
            x = s.xb - xo + .104 - .10; pair(s, x, side, zf, ya, yw); n += 2
            if i % 3 == 1: pole_row(s, x - .075, side, ya - .235, zf + 1.02, zc, True)
    x = s.xb - u['back'] + .02; [put(s, x, y, zf + .02, 0) for y in np.linspace(-yw + .02, yw - .02, 5)]; xk = float(s.x0(0, zf + .3)); g.new(); g.box(xk - .02, x + .42, -W + .01, W - .01, zf, zf + .33, 'b_dado', b=.01)
    # in front: dark shelf under the windscreen, rail across it, the glass panel with the next stop
    z = u['z0'] + .045; yy = np.linspace(-W + .03, W - .03, 21); fx = s.x1(yy, np.full(21, z)) + .012; P = np.stack([np.stack([fx, yy, np.full(21, z)], -1), np.stack([np.minimum(fx - .06, 99), yy, np.full(21, z + .004)], -1), np.stack([np.full(21, float(s.x1(0, z)) - .30) + .10 * (np.abs(yy) / W) ** 4 * -1, yy, np.full(21, z - .012)], -1), np.stack([np.full(21, float(s.x1(0, z)) - .30) + .10 * (np.abs(yy) / W) ** 4 * -1 + .012, yy, np.full(21, z - .05)], -1), np.stack([np.full(21, float(s.x1(0, z)) - .06), yy, np.full(21, z - .16)], -1)], 1); g.new(); g.grid(P, 'b_shelf', ('from', (float(s.x1(0, z)), 0, z - .4))); xr = float(s.x1(0, z)) - .27; pole(s, R.arc_path([(xr, W - .06, z - .02), (xr, W - .06, z + .13), (xr, -W + .06, z + .13), (xr, -W + .06, z - .02)], .06, 4), .016, joints=False); screens_up(s, zf, zc)
    notice(s, (xe + (-.017 if fwd else .017), -(ys + W) / 2, zf + .52), .24, .24, (-1 if fwd else 1, 0, 0), 'stairs')
    if fwd: xt = xa - .02; g.new(); g.slab(R.rrect(-W + .02, -ys - .02, xt - .34, xt, .05, 4)[:, ::-1] if False else R.rrect(xt - .34, xt, -W + .02, -ys - .02, .05, 4), 0, .032, R.frame((0, 0, zf + .70), (1, 0, 0), (0, 1, 0)), ('b_trim', 'b_table', 'b_trim'), b=(.006, .006)); [disc(g, (xt - .17, yy_, zf + .7325), .050, 'b_charge', (0, 0, 1)) for yy_ in (-W + .24, -ys - .24)]; g.new(); g.box(xt - .05, xt - .01, -W + .1, -ys - .1, zf, zf + .70, 'b_dado', b=.006)
    if s.kind == 'flight': hatch(s, 1.6, zc); [strap(s, (x, sd * .34, zc)) for sd in (1, -1) for x in (3.2, 1.7, .2)]
    s.eye_up = [(s.xb - u['rows_n'][0][0] + .20, yw, zf + 1.265), (s.xb - u['rows_o'][1][0] + .20, -ya, zf + 1.265)]
def stairs(s, xa, xb, y1, y0, fwd):
    """from the lower to the upper deck between y0 (wall) and y1 (gangway); fwd: they rise to the front"""
    q, g = s.k, s.g; zf, zu = s.fz, q['up']['floor']; W = float(s.yi(1.2)); y0 = -W + .01
    if fwd: n = 8; h = (zu - zf) / n; d = (xb - xa) / (n - 1); steps(g, xa, d, n - 1, y0, y1 - .02, zf, h, 1); g.new(); g.quad((xb, y0, zu - h), (xb, y1, zu - h), (xb, y1, zu), (xb, y0, zu), 'b_riser', (-1, 0, 0)); lo = lambda x: zf + (x - xa) / d * h; run = [(xa, zf), (xb, zu)]
    else:          # two steps on to the box over the wheel, then up towards the back
        zp = zf + .71; h2 = (zp - zf) / 3; x0 = xb + .04; x1 = s.X(q['door'][1]) - .10; yy = [-.26, -.50, -.74]
        for i, y in enumerate(yy): z = zf + h2 * (i + 1); ye = yy[i + 1] if i < 2 else y0; g.new(); g.quad((x0, y, z - h2), (x1, y, z - h2), (x1, y, z), (x0, y, z), 'b_riser', (0, 1, 0)); g.new(); g.quad((x0, y, z), (x1, y, z), (x1, ye, z), (x0, ye, z), 'b_stave', (0, 0, 1), n=(2, 2)); g.new(); g.box(x0, x1, y - .036, y + .004, z - .034, z + .0035, 'b_nose', b=.003)
        n = 6; h = (zu - zp) / n; d = (xb - xa) / (n - 1); steps(g, xb, d, n - 1, y0, y1 - .02, zp, h, -1); g.new(); g.quad((xa, y0, zu - h), (xa, y1, zu - h), (xa, y1, zu), (xa, y0, zu), 'b_riser', (1, 0, 0)); lo = lambda x: zp + (xb - x) / d * h; run = [(xb, zp), (xa, zu)]
    # wall between stairs and gangway below, rails on both sides
    zc = q['ceil']; mats = 'b_gloss' if s.style == 'lion' else 'b_guard'; xx = np.linspace(xa, xb, 9); top = np.full(9, zc - .0); bot = np.full(9, zf); P = np.array([(x, y1 - .01, z) for x, z in zip(xx, bot)] + [(x, y1 - .01, z) for x, z in zip(xx[::-1], top[::-1])]); board(s, P, mats, (0, 1, 0), .02); (x0_, z0_), (x1_, z1_) = run
    for y in (y1 - .07, y0 + .07): pole(s, [(x0_ - (.05 if fwd else -.05), y, z0_ + .86), (x0_ + (.12 if fwd else -.12), y, z0_ + .98), (x1_ - (.12 if fwd else -.12), y, z1_ + .84), (x1_, y, z1_ + .88)], .019, joints=False)
    # soffit under the flight, seen from below behind it
    if fwd: g.new(); g.quad((xb, y0, zf), (xb, y1, zf), (xb, y1, zc), (xb, y0, zc), 'b_bulk', (1, 0, 0), n=(2, 4))
    else: g.new(); g.quad((xa, y0, zf), (xa, y1, zf), (xa, y1, zc), (xa, y0, zc), 'b_bulk', (-1, 0, 0), n=(2, 4))
def lower(s, plan=None):
    """ground floor of all kinds"""
    q, g, gl = s.k, s.g, s.gl; zf, fs, zc = s.fz, s.fs, q['ceil']; two = s.two; zt = q['z1'] + .035; W = float(s.yi(zf + .1)); door_ = sbox(s.xb - q['door'][1], zf - .1, s.xb - q['door'][0], q['door'][3] - .03); rw = q.get('rwall', .42) if two else None; xr = s.xb - s.e + rw if two else None
    walls(s, zf, zc, False, 1, (xr if two else -9., 99.), [door_]); walls(s, zf, zc, False, -1, (xr if two else -9., 99.))
    ceiling(s, zt, zc, False, xr) if not two else ceiling_cut(s, zt, zc, xr); cap(s, zf, zt, zc, True, half(q['ws']), ('b_dash', 'b_dash')); cap(s, zf, zt, zc, False, None if two else half(q['rw']), ('b_dado' if two else 'b_wall', 'b_dado'), xpl=xr, below=None if two else 1.5)
    # floors
    R_ = q['arch'] + .05; xs = s.xs; outl = Polygon([(xr if two else float(s.x0(y, 1.0)), y) for y in np.linspace(-W, W, 13)] + [(float(s.x1(y, zf + .1)), y) for y in np.linspace(W, -W, 13)]); fl = lambda z: (lambda x, y: np.stack([x, y, np.full(np.shape(x), z)], -1)); m1, m2 = ('b_stave', 'b_board') if s.style != 'blue' else ('b_stave', 'b_board'); mid = sbox(-9, -.30, 99, .30); lowr = outl.intersection(sbox(xs, -2, 99, 2)); high = outl.intersection(sbox(-9, -2, xs - .30, 2)); k = sbox(xs, -2, s.wb + 1.5 * 0 + 99, 2)
    panel(g, lowr.intersection(mid), fl(zf), m1, (0, 0, 1), .4, .3); panel(g, lowr.difference(mid), fl(zf), m2, (0, 0, 1), .4, .4); panel(g, high.intersection(mid), fl(fs), m1, (0, 0, 1), .4, .3); panel(g, high.difference(mid), fl(fs), m2, (0, 0, 1), .4, .4); h = (fs - zf) / 2; steps(g, xs, .30, 2, -.32, .32, zf, h, -1); [(g.new(), g.quad((xs, sg * .32, zf), (xs, sg * W, zf), (xs, sg * W, fs), (xs, sg * .32, fs), 'b_riser', (1, 0, 0), n=(2, 1)), g.new(), g.quad((xs, sg * .32, fs), (xs, sg * W, fs), (xs - .30, sg * W, fs), (xs - .30, sg * .32, fs), m2, (0, 0, 1), n=(2, 1)), g.new(), g.quad((xs, sg * .32, zf), (xs - .30, sg * .32, zf), (xs - .30, sg * .32, fs), (xs, sg * .32, fs), 'b_riser', (0, -sg, 0))) for sg in (1, -1)]
    zb = q['r'] + q['arch'] + .055; yb = q.get('ys', (.57, 1.005))
    return zb, R_, xr, W, zc
def ceiling_cut(s, zt, zc, xr):
    """lower deck of a double-decker: the ceiling is open where the stairs go up"""
    q = s.k; a, b, ys = q['stair']; xa, xb = s.xb - b, s.xb - a; ceiling(s, zt, zc, False, xr, None, (1,)); ceiling(s, zt, zc, False, xr, xa, (-1,)); ceiling(s, zt, zc, False, xb, None, (-1,)); s.g.new(); s.g.quad((xa, -ys - .02, zc), (xb, -ys - .02, zc), (xb, 0, zc), (xa, 0, zc), 'b_ceil', (0, 0, -1), n=(5, 2))
def backing(s):
    """a dark skin 25 mm behind the lining, looking inwards, open at the panes: no daylight through hairline joints"""
    q, g = s.k, s.g; e = .025
    for up in ((False, True) if s.two else (False,)):
        u = q['up'] if up else q; zf, zc = (u['floor'] if up else s.fz) - .03, u['ceil']; zt = u['z1'] + .035
        for sd in (1, -1):
            hole = unary_union([p.buffer(-.004) for p in s.panes(sd, up)] + ([sbox(s.xb - q['door'][1] - .01, -1, s.xb - q['door'][0] + .01, q['door'][3])] if sd > 0 and not up else [])); z = G_(zf, zt + .06, .12); reg = Polygon([(float(s.x0(s.yi(k), k)) - .02, k) for k in z] + [(float(s.x1(s.yi(k), k)) + .02, k) for k in z[::-1]]); panel(g, reg.difference(hole), lambda x, k: np.stack([x, sd * (s.yi(k) + e), k], -1), 'b_black', (0, -sd, 0), 1.6, .5)
            C = cove(s, zt, zc, Y1[s.style]); C = np.r_[C + [e, e * .8], [(-.01, zc + e)]]; P, U = lay_x(s, C[::2] if len(C) % 2 else np.r_[C[::2], C[-1:]], sd, d=.03); g.new(); g.grid(P[::4] if len(P) % 4 == 1 else np.concatenate([P[::4], P[-1:]]), 'b_black', (0, 0, -1))
        S = section(s, zf, zt, zc, Y1[s.style]).buffer(.02); xr = s.xb - s.e + q.get('rwall', .42) if s.two and not up else None
        for front, h in ((True, q['ws2'] if up else q['ws']), (False, (q['rw'] if q['rw'][0][1] > zf else q['rw2']) if up or not s.two else None)):
            reg = S.difference(half(h).buffer(-.004)) if h is not None else S; fx = (lambda y, z: np.stack([s.x1(y, z) + e, y, z], -1)) if front else (lambda y, z: np.stack([(s.x0(y, z) if xr is None else np.full(np.shape(y), xr)) - e, y, z], -1)); panel(g, reg, fx, 'b_black', (-1, 0, 0) if front else (1, 0, 0), .4, .5)
def over_stairs(s):
    """the outer wall of the stairs between the two decks"""
    q = s.k; a, b, ys = q['stair']; xa, xb = s.xb - b, s.xb - a; z0, z1 = q['z1'] + .0, q['up']['floor'] + .02; P = [p for p in s.panes(-1, True) if p.bounds[1] < z1 - .05]; hole = unary_union([rpoly(p, .045, .040) for p in P]) if P else Polygon(); panel(s.g, sbox(xa - .03, z0, xb + .03, z1).difference(hole), lambda x, z: np.stack([x, -(s.yi(z) - .001), z], -1), 'b_wall', (0, 1, 0), .3, .15)
def double(kind):
    s = Bus(kind); q = s.k; g = s.g; upper(s); over_stairs(s); zb, Rr, xr, W, zc = lower(s); zf, fs = s.fz, s.fs; ya, yw = .54, .98; wx = s.wb; a, b, ys = q['stair']; xa, xb = s.xb - b, s.xb - a
    cab(s, zc); door(s, zc)
    wheelbox(s, wx, 1, .60, zf, zb, Rr); [wheelbox(s, 0., sd, .52, fs, zb + .02, Rr) for sd in (1, -1)]; rack(s, wx - Rr + .06, wx + Rr - .06, 1, zb, zc, 3 if kind == 'flight' else 2, .62)
    for side, rows in ((1, q['rows_n']), (-1, q['rows_o'])):
        for i, (xo, lv) in enumerate(rows):
            x = s.xb - xo + .004
            if side < 0 and x > xa - .75 and x < xb + .1: continue
            pair(s, x, side, fs if lv else zf, ya, yw, 1)
            if i % 2 == 0: pole_row(s, x - .075, side, ya - .235, (fs if lv else zf) + 1.02, zc, True)
    x = s.xb - q['back'] + .02; [put(s, x, y, fs + .12, 0) for y in np.linspace(-yw, yw, 5)]; g.new(); g.box(xr, x + .42, -W + .01, W - .01, fs, fs + .44, 'b_dado', b=.01); x0 = s.xb - q['rows_n'][0][0] + .55; x1 = wx - Rr - .06
    if x1 - x0 > .8: bay(s, x0, x1, 1, zf, zc)
    c = s.xb - q['door'][1] - .35; screen_box(s, (c, .30, zc - .20), .52, .28, 10); bell(s, (c - .05, -.35, zc - .09), .52, .085)
    s.eye_low = [(s.xb - q['rows_n'][1][0] + .20, yw, zf + 1.24)]; return s
def single(kind):
    s = Bus(kind); q = s.k; g = s.g; zb, Rr, xr, W, zc = lower(s); zf, fs = s.fz, s.fs; wx = s.wb; I = q.get('inside') or {}; cab(s, zc); door(s, zc); [wheelbox(s, 0., sd, .55, fs, max(zb, .95), Rr) for sd in (1, -1)]; s.eye_low = []
    if s.style in ('south',) and kind != 'x94' or kind == 'brack': J = json.load(open(CARS + '/inside_b43f.json')); seats = I.get('seats') or J['seats']; podium(s, I, zf, zb, wx, Rr); plan43(s, seats, I.get('chair', (445, 575)), zc)
    else:
        ya, yw = .53, .96 if s.hw > 1.23 else .945
        for sd in (1, -1): wheelbox(s, wx, sd, .56, zf, zb, Rr)
        for side, rows in ((1, q['rows_n']), (-1, q['rows_o'])):
            for i, (xo, lv) in enumerate(rows):
                x = s.xb - xo + .004; pair(s, x, side, fs if lv else zf, ya, yw, 1)
                if i % 2 == 0: pole_row(s, x - .075, side, ya - .235, (fs if lv else zf) + 1.02 if s.style != 'blue' else (fs if lv else zf), zc, s.style != 'blue')
        x = s.xb - q['back'] + .02; [put(s, x, y, fs + .12, 0) for y in np.linspace(-yw, yw, 5)]; xk = float(s.x0(0, 1.0)); g.new(); g.box(xk - .03, x + .42, -W + .01, W - .01, fs, fs + .44, 'b_dado', b=.01); x0 = s.xb - q['rows_n'][0][0] + .55; x1 = wx - Rr - .08; bay(s, x0, x1, 1, zf, zc); rack(s, wx - Rr + .08, wx + Rr - .08, 1, zb, zc, 2 if kind == 'x94' else 1, .60)
        for x in (wx - Rr - .02, wx + Rr + .04): pole(s, [(x, -.50, zf), (x, -.50, zc)], button=(x, -.50, zf + 1.28))
        x0, x1 = wx - .625, wx + .42; g.new(); g.quad((x0, -.28, .70), (x1, -.28, .70), (x1, -W, .70), (x0, -W, .70), 'b_board', (0, 0, 1), n=(3, 2)); [(g.new(), g.quad(*P, 'b_dado', o, n=(2, 1))) for P, o in (([(x0, -.28, zf), (x1, -.28, zf), (x1, -.28, .70), (x0, -.28, .70)], (0, 1, 0)), ([(x0, -.28, zf), (x0, -W, zf), (x0, -W, .70), (x0, -.28, .70)], (-1, 0, 0)))]; g.new(); g.box(x0, x1, -.316, -.276, .668, .7035, 'b_nose', b=.003)          # raised pair over the right front wheel, behind the driver
        pair(s, wx - .50, -1, .70, ya, yw, 1); s.eye_low = [(s.xb - q['rows_n'][0][0] + .20, yw, zf + 1.24), (wx - .30, -yw, 1.94)]
    c = s.xb - q['door'][1] - .55; screen_box(s, (c, .02, zc - .21), .52, .28, 10); bell(s, (c - .04, -.52, zc - .08), .46, .08)
    [hatch(s, s.xb - x, zc) for x in q.get('hatches', ())[:2]] if s.style == 'south' else None; mirror(s, (s.X(q['door'][0]) + .10, -.05, zc - .16)); return s
def podium(s, I, zf, zb, wx, Rr):
    """raised places over the front wheels of the low-entry buses"""
    g = s.g; pf = I.get('podium', ((585, 705), (585, 725))); F0 = 647.5; W = float(s.yi(.6))
    for side, (a, b), yi in ((1, pf[0], .58), (-1, pf[1], .26)):
        x0, x1 = wx + (a - F0) / 100, wx + (b - F0) / 100; g.new(); g.quad((x0, side * yi, .70), (x1, side * yi, .70), (x1, side * W, .70), (x0, side * W, .70), 'b_board', (0, 0, 1), n=(3, 2)); [(g.new(), g.quad(*P, 'b_dado', o, n=(2, 1))) for P, o in (([(x0, side * yi, zf), (x1, side * yi, zf), (x1, side * yi, .70), (x0, side * yi, .70)], (0, -side, 0)), ([(x0, side * yi, zf), (x0, side * W, zf), (x0, side * W, .70), (x0, side * yi, .70)], (-1, 0, 0)), ([(x1, side * yi, zf), (x1, side * W, zf), (x1, side * W, .70), (x1, side * yi, .70)], (1, 0, 0)))]; g.new(); g.box(x0, x1, side * yi - .004 * -side - .0, side * (yi + .036), .668, .7035, 'b_nose', b=.003); wheelbox(s, wx, side, .60 if side > 0 else .60, .70, zb + .02, Rr)
    x = wx + .56; board(s, [(x, W - .01, .70), (x, .58, .70), (x, .58, 1.22), (x, W - .02, 1.22)], 'b_bulk', (-1, 0, 0), .03); s.gl.new(); s.gl.quad((x, W - .03, 1.23), (x, .59, 1.23), (x, .59, 1.72), (x, W - .05, 1.72), 'b_screenglass', (-1, 0, 0)); pole(s, [(x, .575, zf), (x, .575, s.k['ceil'])], button=(x, .575, 1.55)); pole(s, [(x - .02, W - .04, 1.24), (x - .02, .575, 1.24)], .0145, joints=False)
def plan43(s, seats, chair, zc):
    """seats after the plan of the 171/172 (next/cars/scripts/inside_b43f.json): x0 = upper rear edge of the back in cm before the rear axle, y in cm, + = left"""
    g = s.g; W = float(s.yi(1.0)); zf, fs = s.fz, s.fs; back = min(a['x0'] for a in seats); pairs = {}
    for a in seats:
        y, z, x = a['y'] / 100, a['z'] / 100, a['x0'] / 100 + .104
        if a['tip']:          # tip-up seat folded against the wall, looking across
            sd = 1 if y > 0 else -1; xm = (a['x0'] + a['x1']) / 200; M = R.frame((xm, sd * (W - .02), z), (1 * -sd, 0, 0), (0, 0, 1)); g.new(); g.slab(R.rrect(-.20, .20, .36, .78, .05, 3), .0, .075, M, ('b_back', 'b_cloth', 'b_back'), b=(.02, .0)); g.new(); g.slab(R.rrect(-.20, .20, .80, 1.20, .06, 3), .0, .055, M, ('b_back', 'b_cloth', 'b_back'), b=(.02, .0)); continue
        sd = 1 if y > 0 else -1; last = a['x0'] == back; inner = abs(y) < .60 and not last; yy = (sd * (.525 if abs(y) < .6 else .955)) if not last else y; put(s, x, yy, z, -sd if inner else 0); pairs.setdefault((a['x0'], sd), []).append(yy) if not last else None
    for (x0, sd), L in sorted(pairs.items()):
        x = x0 / 100 + .104; z = next(a['z'] for a in seats if a['x0'] == x0 and (a['y'] > 0) == (sd > 0)) / 100
        if len(L) > 1: M = np.eye(4); M[:3, 3] = (x, 0, z); g.add(SB.under(sd * .525, sd * 1.12, s.style), M)
    for i, ((x0, sd), L) in enumerate(sorted(pairs.items())):
        if len(L) > 1 and i % 2 == 0: z = next(a['z'] for a in seats if a['x0'] == x0 and (a['y'] > 0) == (sd > 0)) / 100; bl = s.style == 'blue'; pole_row(s, x0 / 100 + .03, sd, .285, z + (0. if bl else 1.02), zc, not bl)
    xk = float(s.x0(0, 1.0)); x = back / 100 + .104; g.new(); g.box(xk - .03, x + .42, -W + .01, W - .01, fs, fs + .33, 'b_dado', b=.01); bay(s, chair[0] / 100 + .06, chair[1] / 100 - .02, -1, zf, zc); f = [a for a in seats if a['z'] > 66 and a['x0'] > 100]; s.eye_low = [(f[0]['x0'] / 100 + .38, .955, f[0]['z'] / 100 + 1.24)]; m = sorted({a['x0'] for a in seats if not a['tip'] and a['z'] < 40 and a['y'] > 0}); s.eye_low += [(m[-1] / 100 + .304, .955, zf + 1.24)] if m else []; h = sorted({a['x0'] for a in seats if 60 < a['z'] < 66 and a['x0'] != back}); s.eye_low += [(h[len(h) // 2] / 100 + .304, -.955, fs + 1.24)]
def hatch(s, x, zc):
    """roof window: pale frame, sky behind tinted glass"""
    g = s.g; O = R.rrect(x - .36, x + .36, -.33, .33, .06, 4); L = lambda k, z: np.c_[(O[:, 0] - x) * k + x, O[:, 1] * k, np.full(len(O), z)]; g.new(); g.ring(L(1.10, zc - .001), L(1.06, zc - .018), 'b_trim', (0, 0, -1)); g.ring(L(1.06, zc - .018), L(.92, zc - .016), 'b_trim', (0, 0, -1)); g.new(); g.face(L(.92, zc - .010), 'b_sky', (0, 0, -1))
def strap(s, c):
    """hanging strap: dark band with a ring"""
    g = s.g; c = np.array(c, float); g.new(); g.box(c[0] - .014, c[0] + .014, c[1] - .004, c[1] + .004, c[2] - .20, c[2], 'b_black', b=.001); t = np.linspace(0, 2 * math.pi, 15); g.new(); g.tube(np.stack([c[0] + .058 * np.sin(t), np.full(15, c[1]), c[2] - .255 + .058 * np.cos(t)], -1), .009, 'b_loop', 6, caps=False)
def mirror(s, c):
    g = s.g; c = np.array(c, float); g.new(); g.slab(R.rrect(-.15, .15, -.09, .09, .05, 4), -.03, 0, R.frame(c, (0, -1, 0), (.25, 0, .97)), ('b_black', 'b_mirror', 'b_black'), b=(.008, .008)); g.new(); g.tube([c + [.03, 0, .05], c + [.05, 0, .16]], .009, 'b_black', 6)
def inside(kind): s = double(kind) if BusBody(kind).k['decks'] == 2 else single(kind); backing(s); return s
if __name__ == '__main__':
    for k in (sys.argv[1:] or ['lion', 'south', 'brackl']):
        for k in k.split(','): s = inside(k); print(k, s.g.count(), 'triangles, glass', s.gl.count(), 'lamps', len(s.lamps), 'materials', len(set(s.g.M)), 'eyes', getattr(s, 'eye_up', []) + s.eye_low)
