"""One builder for the bodies of the older trains: sides with panes and doorways, roof, ends, door leaves, bogies, boxes, gangway.  Copied in spirit from ../ride_inside/scripts/out701.py (same frame, same names of materials), but every size comes from the table of a train (t458.py, t165.py).
Frame: x forward, y left, z up from the rails, metres; origin half way between the bogies.   Zones tz_... get their colour from the paint tables (mats_old.py); tr_... and ri_... are the ones of the present train."""
import numpy as np, math
from scipy.interpolate import PchipInterpolator, CubicSpline
import r_core as R
def g_(a, b, step): return np.linspace(a, b, max(2, int(math.ceil(abs(b - a) / step - 1e-6)) + 1))
def net(xs, zs): return np.stack(np.meshgrid(np.asarray(xs, float), np.asarray(zs, float), indexing='ij'), -1)
def toward(g, G, mat, pt):
    """a net that looks towards a point"""
    g.grid(np.asarray(G, float), mat, None); T = g.T[-1]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    if float((n * (np.array(pt) - T.mean(1))).sum()) < 0: g.T[-1] = T[:, ::-1]; g.U[-1] = g.U[-1][:, ::-1]
    return g
def cell_ring(H, h, r, c):
    """for every point of a rounded hole h = (x0, x1, z0, z1) the point of the cell's edge c = (x0, x1, z0, z1) that belongs to it"""
    x0, x1, z0, z1 = h; a, b, lo, up = c; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; lx, rx, bz, tz = x0 + r, x1 - r, z0 + r, z1 - r; O = np.empty_like(H)
    for i, (x, z) in enumerate(H):
        X = a if x < cx else b; Y = lo if z < cz else up
        if lx - 1e-6 <= x <= rx + 1e-6 and not (bz - 1e-6 <= z <= tz + 1e-6): O[i] = (x, Y)
        elif bz - 1e-6 <= z <= tz + 1e-6: O[i] = (X, z)
        else: ex, ez = (lx if x < cx else rx), (bz if z < cz else tz); t = math.atan2(abs(z - ez), abs(x - ex)); O[i] = (X, ez + (Y - ez) * math.tan(t)) if t < math.pi / 4 else (ex + (X - ex) / math.tan(t), Y)
    return O
def shrink(H, h, r, i):
    """the hole's outline drawn in by i, point for point"""
    x0, x1, z0, z1 = h; lx, rx, bz, tz = x0 + r, x1 - r, z0 + r, z1 - r; r2 = max(r - i, .012); L = np.empty_like(H)
    for k, (x, z) in enumerate(H): ex, ez = min(max(x, lx), rx), min(max(z, bz), tz); v = np.array([x - ex, z - ez]); l = np.linalg.norm(v); L[k] = np.array([ex, ez]) + v / max(l, 1e-9) * r2 - np.sign(np.where(np.abs(v) > 1e-9, v, 0)) * (i - (r - r2))
    return L
def cut(V, U, M, G, f, on, a, b):
    """splits triangles of the materials `on` along f(p) = 0: f > 0 becomes a, else b"""
    k = np.isin(M, on); keep = (V[~k], U[~k], M[~k], G[~k]); v, u, g = V[k], U[k], G[k]
    if not len(v): return V, U, M, G
    s = f(v); s = np.where(np.abs(s) < 1e-6, 1e-6, s); pos = (s > 0).sum(1); out = [keep]
    for q, m in ((pos == 3, a), (pos == 0, b)): out.append((v[q], u[q], np.full(q.sum(), m, dtype=object), g[q]))
    for one, m1, m2 in ((1, a, b), (2, b, a)):
        q = pos == one; w, x, t, h = v[q], u[q], s[q], g[q]
        if not len(w): continue
        i = np.argmax(t > 0, 1) if one == 1 else np.argmax(t < 0, 1); r = np.arange(len(w)); j, l = (i + 1) % 3, (i + 2) % 3; e = (t[r, i] / (t[r, i] - t[r, j]))[:, None]; c = (t[r, i] / (t[r, i] - t[r, l]))[:, None]
        pj = w[r, i] + (w[r, j] - w[r, i]) * e; pl = w[r, i] + (w[r, l] - w[r, i]) * c; uj = x[r, i] + (x[r, j] - x[r, i]) * e; ul = x[r, i] + (x[r, l] - x[r, i]) * c
        for T, W, m in ((np.stack([w[r, i], pj, pl], 1), np.stack([x[r, i], uj, ul], 1), m1), (np.stack([pj, w[r, j], w[r, l]], 1), np.stack([uj, x[r, j], x[r, l]], 1), m2), (np.stack([pj, w[r, l], pl], 1), np.stack([uj, x[r, l], ul], 1), m2)): out.append((T, W, np.full(len(T), m, dtype=object), h))
    return tuple(np.concatenate([o[i] for o in out]) for i in range(4))
def curve(P, by='z'):
    """x as a smooth function of z (or z of x) through measured points; held beyond the ends in a straight line"""
    P = np.array(sorted(P, key=lambda q: q[1] if by == 'z' else q[0]), float); a, b = (P[:, 1], P[:, 0]) if by == 'z' else (P[:, 0], P[:, 1]); f = PchipInterpolator(a, b); s0, s1 = (b[1] - b[0]) / (a[1] - a[0]), (b[-1] - b[-2]) / (a[-1] - a[-2])
    return lambda t: np.where(t < a[0], b[0] + (t - a[0]) * s0, np.where(t > a[-1], b[-1] + (t - a[-1]) * s1, f(np.clip(t, a[0], a[-1]))))


class Skin(R.Geo):
    """triangles laid on the body's side keep the exact normal of its section"""
    def __init__(s, car): super().__init__(); s.sk = set(); s.car = car
    def side(s, q, sg, mat, d=0., uv=None): s.new(); s.sk.add(s.g); q = np.asarray(q, float); return s.grid(np.stack([q[..., 0], sg * (s.car.yo(q[..., 1]) + d), q[..., 1]], -1), mat, (0, sg, 0), q if uv is None else uv)


class Car:
    """the numbers of one train and the shapes made from them"""
    def __init__(s, **k):
        s.__dict__.update(k); P = np.array(s.PROF, float); s.YZ = CubicSpline(P[:, 0], P[:, 1]); s.dYZ = s.YZ.derivative(); s.ZB, s.ZG, s.YG = P[0, 0], P[-1, 0], P[-1, 1]
    def yo(s, z): return s.YZ(np.clip(z, s.ZB - .10, s.ZG))
    def roof(s, a): p = getattr(s, 'RP', (.94, .94)); return np.stack([s.YG * np.cos(a) ** p[0], s.ZG + (s.ZT - s.ZG) * np.sin(a) ** p[1]], -1)
    def zr(s, y): q = s.roof(np.linspace(0, math.pi / 2, 60)); return np.interp(np.abs(y), q[::-1, 0], q[::-1, 1])
    def skin_normals(s, V, G, N, sk):
        k = np.isin(G, list(sk)); z = V[k][..., 2]; d = s.dYZ(np.clip(z, s.ZB, s.ZG)); l = np.sqrt(1 + d * d); N[k] = np.stack([np.zeros_like(z), np.sign(V[k][..., 1]) / l, -d / l], -1); return N
    # ------------------------------------------------ side
    def pane(s, g, gl, h, c, sg, mat, r, hi=True, prof=None, glass='tr_glass', deep=.055, st=3, d0=0., fm='tr_rubber'):
        """one pane in a piece of the side: h = hole, c = cell (x0, x1, z0, z1)"""
        n, per = (6, .16) if hi else (2, 9); H = R.rrect(h[0], h[1], h[2], h[3], r, n, per); O = cell_ring(H, h, r, c); t = np.linspace(0, 1, st + 1 if hi else 2)[None, :, None]; q = O[:, None] * (1 - t) + H[:, None] * t; g.side(np.concatenate([q, q[:1]], 0), sg, mat, d0)
        L = lambda i, d: (lambda A: np.stack([A[:, 0], sg * (s.yo(A[:, 1]) + d + d0), A[:, 1]], -1))(shrink(H, h, r, i)); cx, cz = (h[0] + h[1]) / 2, (h[2] + h[3]) / 2; prof = prof or [(0, 0), (.003, -.003), (.012, -.004), (.014, -.008)]
        if not hi: prof = [prof[0], prof[-1]]
        G = np.stack([L(i, d) for i, d in prof], 1); g.new(); toward(g, np.concatenate([G, G[:1]], 0), fm, (cx, sg * 3., cz)); i, d = prof[-1]; gl.new(); gl.face(L(i, d), glass, (0, sg, 0)); g.new(); g.ring(L(i, d - .006), L(max(i - .012, .002), -deep), 'tr_dark', (0, -sg, 0))
    def sides(s, g, gl, kind, hi=True):
        K = s.K[kind]; x0, x1 = K['x0'], K['x1']; D = K['doors']; hw = s.DW; ed = [x0] + [d + q * hw for d in D for q in (-1, 1)] + [x1]; parts = list(zip(ed[::2], ed[1::2])); ZA, ZD = s.ZCELL; m = 'tz_side'; fine = lambda a: .12 if hi and a > K.get('fine', 99) else (.45 if hi else 3.)
        for sg in (1, -1):
            for a, b in parts:
                W = sorted(w for w in K['wins'] if a < (w[0] + w[1]) / 2 < b); c = [a] + [(p[1] + q[0]) / 2 for p, q in zip(W[:-1], W[1:])] + [min(b, W[-1][1] + .12) if W and b - W[-1][1] > .6 else b]
                for i, w in enumerate(W):
                    lo, up = c[i], c[i + 1]; r = w[5] if len(w) > 5 else s.WR_
                    s.pane(g, gl, w[:4], (lo, up, ZA, ZD), sg, m, r, hi, fm=getattr(s, 'WFM', 'tr_rubber'), prof=getattr(s, 'WPROF', None))
                    if w[4]:          # one window: a bar across it, over the bar the opening strip in its own thin frame
                        z = w[4]; y = float(s.yo(z)); g.new(); g.box(w[0] + .012, w[1] - .012, *sorted((sg * (y - .030), sg * (y - .001))), z - .017, z + .017, 'tr_rubber', b=.003 if hi else 0)
                        if hi: zt = w[3] - .022; y2 = float(s.yo(zt)); [(g.new(), g.box(x - .008, x + .008, *sorted((sg * (y2 - .012), sg * (y - .002))), z + .015, zt - r * .35, 'tr_rubber', b=.002)) for x in (w[0] + .030, w[1] - .030)]
                if c[-1] < b - 1e-6: g.side(net(g_(c[-1], b, fine(c[-1])), g_(ZA, ZD, .10 if hi else .6)), sg, m)
                elif not W: g.side(net(g_(a, b, fine(a)), g_(ZA, ZD, .10 if hi else .6)), sg, m)
                xs = g_(a, b, fine(a)); g.side(net(xs, g_(s.ZB, ZA, .09 if hi else .5)), sg, m); g.side(net(xs, g_(ZD, s.ZG, .09 if hi else .5)), sg, m)
            for d in D: s.doorway(g, d, sg, hi)
    def doorway(s, g, d, sg, hi=True):
        hw, Z0, Z1 = s.DW, s.DZ[0], s.DZ[1]; xs = g_(d - hw, d + hw, .3 if hi else 3.); yo = s.yo
        g.side(net(xs, g_(Z1, s.ZG, .09 if hi else .4)), sg, 'tz_side'); g.side(net(xs, [s.ZB, Z0]), sg, 'tz_side')
        for q in (-1, 1): x = d + q * hw; zs = g_(Z0, Z1, .4); g.new(); g.grid(np.stack([np.stack([np.full_like(zs, x), sg * (yo(zs) - e), zs], -1) for e in (0, .006, .115)], 1), 'tr_dark', (-q, 0, 0))
        g.new(); g.quad((d - hw, sg * yo(Z0), Z0), (d + hw, sg * yo(Z0), Z0), (d + hw, sg * 1.20, Z0), (d - hw, sg * 1.20, Z0), 'tr_dark', (0, 0, 1)); g.new(); g.quad((d - hw, sg * yo(Z1), Z1), (d + hw, sg * yo(Z1), Z1), (d + hw, sg * 1.16, Z1), (d - hw, sg * 1.16, Z1), 'tr_dark', (0, 0, -1))
        g.new(); a, b = sorted((sg * 1.18, sg * (float(yo(s.ZF)) - .045))); g.box(d - hw + .02, d + hw - .02, a, b, s.ZF - .05, s.ZF - .003, 'tr_metal', b=.004)          # threshold
        if s.STEP: y0, y1, z0, z1, w = s.STEP; a, b = sorted((sg * y0, sg * y1)); g.new(); g.box(d - w, d + w, a, b, z0, z1, 'tr_dark', b=.004); e = sg * (y1 + .0008); g.new(); g.quad((d - w + .01, e, z0 + .004), (d + w - .01, e, z0 + .004), (d + w - .01, e, z1 - .003), (d - w + .01, e, z1 - .003), 'tr_yellow', (0, sg, 0)); g.new(); g.quad((d - w + .01, sg * (y1 - .035), z1 + .0008), (d + w - .01, sg * (y1 - .035), z1 + .0008), (d + w - .01, sg * (y1 - .003), z1 + .0008), (d - w + .01, sg * (y1 - .003), z1 + .0008), 'tr_yellow', (0, 0, 1))
        if s.STEP and hi:
            for x in (d - .5, d + .5): a, b = sorted((sg * 1.24, sg * (s.STEP[1] - .03))); g.new(); g.box(x - .02, x + .02, a, b, s.STEP[2] - .10, s.STEP[2], 'tr_under', b=.004)
    # ------------------------------------------------ door leaves
    def leaves(s, way, D, inner=True, mat='tz_door', turn=1.):
        """the two leaves of the LEFT side that slide towards +x (way 1) or -x (-1); turned half round they serve the right side"""
        g, gl = Skin(s), R.Geo(); e = s.LEAF; yo = s.yo; Z0, Z1 = s.DZ[0] + .008, s.DZ[1] - .006; P = s.LPANE; ZL, ZH = P[2] - .30, P[3] + .10
        for d in D:
            x0, x1 = (d + .003, d + s.DW - .004) if way > 0 else (d - s.DW + .004, d - .003); xm = d + way * P[0]; w = P[1] / 2; h = (xm - w, xm + w, P[2], P[3]); r = P[4]
            s.pane(g, gl, h, (x0, x1, ZL, ZH), 1, mat, r, True, prof=[(0, 0), (.006, .004), (.018, .003), (.020, -.004)], deep=.030, d0=e); xs = g_(x0, x1, .3); g.side(net(xs, g_(Z0, ZL, .16)), 1, mat, e); g.side(net(xs, g_(ZH, Z1, .12)), 1, mat, e); yi = lambda z: yo(z) - .034
            for xa, q in ((x0, -1), (x1, 1)): zs = g_(Z0, Z1, .4); g.new(); g.grid(np.stack([np.stack([np.full_like(zs, a), y(zs), zs], -1) for a, y in ((xa, lambda z: yo(z) + e), (xa + q * .003, lambda z: yo(z) + e - .008), (xa + q * .003, lambda z: yi(z) + .004), (xa, yi))], 1), 'tr_rubber' if q == -way else 'tr_dark', (q, 0, 0))
            for z, u in ((Z0, -1), (Z1, 1)): g.new(); g.quad((x0, float(yo(z)) + e, z), (x1, float(yo(z)) + e, z), (x1, float(yi(z)), z), (x0, float(yi(z)), z), 'tr_dark', (0, 0, u))
            zs = g_(Z0, Z1, .4); xo = x1 if way > 0 else x0; g.new(); g.grid(np.stack([np.stack([np.full_like(zs, xo + way * u), yo(zs) - .022, zs], -1) for u in (-.006, .014, .034)], 1), 'tr_rubber', (0, 1, 0))          # lips behind the seams: no light comes through
            for za, zb in ((Z0 - .03, Z0 + .004), (Z1 - .004, Z1 + .03)): g.new(); g.grid(np.stack([np.stack([np.array([x0, x1]), np.full(2, float(yo(z)) - .022), np.full(2, z)], -1) for z in (za, zb)], 1), 'tr_rubber', (0, 1, 0))
            xn = d + way * .022; zs = g_(Z0, Z1, .4); g.new(); g.grid(np.stack([np.stack([np.full_like(zs, d + way * u), yo(zs) + e + v, zs], -1) for u, v in ((.002, .001), (.010, .004), (.026, .0015))], 1), 'tr_rubber', (0, 1, 0))          # rubber nose where the leaves meet
            if s.BUTTON and way > 0:
                for z, rr, m1, m2 in s.BUTTON: y = float(yo(z)) + e; xb = d + .085; M = R.frame((xb, y, z), (-1, 0, 0), (0, 0, 1), (0, 1, 0)); g.new(); g.lathe([(rr, 0), (rr * .96, .006), (rr * .74, .007), (rr * .70, .004)], M, m1, 20, ('from', (xb, y - .05, z))); g.new(); g.face([(xb + rr * .70 * math.cos(t), y + .004, z + rr * .70 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 18, endpoint=False)], m2, (0, 1, 0))
            if inner:
                H = R.rrect(*h, r, 6, .16); O = cell_ring(H, h, r, (x0, x1, ZL, ZH)); t = np.linspace(0, 1, 4)[None, :, None]; q = O[:, None] * (1 - t) + H[:, None] * t; P3 = lambda L, u=0.: np.stack([L[..., 0], yi(L[..., 1]) + u, L[..., 1]], -1); g.new(); g.grid(P3(np.concatenate([q, q[:1]], 0)), s.INNER, (0, -1, 0)); g.new(); g.grid(P3(net(xs, g_(Z0, ZL, .16))), s.INNER, (0, -1, 0)); g.new(); g.grid(P3(net(xs, g_(ZH, Z1, .12))), s.INNER, (0, -1, 0)); G = np.stack([P3(shrink(H, h, r, i), u) for i, u in ((0, 0), (.012, .004), (.018, .012), (.020, .020))], 1); g.new(); toward(g, np.concatenate([G, G[:1]], 0), 'ri_black', (xm, 1.2, 2.3)); gl.new(); gl.face(P3(shrink(H, h, r, .024), .018), 'ri_glass', (0, -1, 0))
        return g, gl
    # ------------------------------------------------ roof
    def roofs(s, g, kind, hi=True):
        K = s.K[kind]; x0, x1 = K['x0'], K['x1']; Y = s.RIBS; zr = lambda y: float(s.zr(y)); mods = s.MODS[kind]; A = np.linspace(0, math.pi / 2, 120); full = s.roof(A); sh = full[full[:, 0] >= Y['w'] - 1e-6]; sh = sh[np.unique(np.linspace(0, len(sh) - 1, 9 if hi else 4).astype(int))]; xs = g_(x0, x1, 2.4 if hi else 20.)
        for sg in (1, -1): g.new(); g.sweep([(sg * s.YG, s.ZG)] + [(sg * y, z) for y, z in sh[1:]] + [(sg * Y['w'], zr(Y['w']))], xs, 'tz_cant', (0, sg * .5, 1))
        if not Y['n']:
            yy = np.linspace(-Y['w'], Y['w'], 13 if hi else 5); g.new(); g.sweep([(y, zr(y)) for y in yy], xs, 'tz_roof', (0, 0, 1))
            for a, b, w, h in Y['boxes'][kind]:
                q = np.linspace(-w, w, 7 if hi else 3); a_, b_ = max(a, x0), min(b, x1); g.new(); g.sweep([(-w, zr(w) - .01)] + [(y, zr(y) + h) for y in q] + [(w, zr(w) - .01)], [a_, b_], 'tz_roof', (0, 0, 1))
                for x, d_ in ((a_, -1), (b_, 1)): g.new(); g.grid(np.stack([np.stack([np.full(len(q), x), q, [zr(y) - .01 for y in q]], -1), np.stack([np.full(len(q), x), q, [zr(y) + h for y in q]], -1)], 1), 'tz_roof', (d_, 0, 0))
                if hi: [(g.new(), g.quad((x - .02, -w * .8, zr(w * .8) + h + .002), (x + .02, -w * .8, zr(w * .8) + h + .002), (x + .02, w * .8, zr(w * .8) + h + .002), (x - .02, w * .8, zr(w * .8) + h + .002), 'tr_slot', (0, 0, 1))) for x in np.arange(a_ + .15, b_ - .1, .14) if w < .5]
            return
        n = Y['n']; p = 2 * Y['w'] / n; rib = []
        for i in range(n): c = -Y['w'] + (i + .5) * p; rib += [(c - Y['b'], 0), (c - Y['b'] * .55, Y['h']), (c + Y['b'] * .55, Y['h']), (c + Y['b'], 0)]
        prof = [(-Y['w'], zr(Y['w']))] + [(y, zr(y) + h) for y, h in rib] + [(Y['w'], zr(Y['w']))]; ends = [x0] + [v for m in mods for v in (m - s.MODL / 2, m + s.MODL / 2)] + [x1]
        for a, b in zip(ends[::2], ends[1::2]):
            if b - a < .05: continue
            if hi:
                g.new(); g.sweep(prof, g_(a, b, 2.6), 'tz_roof', (0, 0, 1))
                for x, q in ((a, -1), (b, 1)): g.new(); [g.quad((x, y0, zr(y0)), (x, y0 + .45 * 0 + (y3 - y0) * .22, zr(y0) + Y['h']), (x, y3 - (y3 - y0) * .22, zr(y3) + Y['h']), (x, y3, zr(y3)), 'tz_roof', (q, 0, 0)) for y0, y3 in ((-Y['w'] + (i + .5) * p - Y['b'], -Y['w'] + (i + .5) * p + Y['b']) for i in range(n))]
            else: g.new(); g.sweep([(y, zr(y) + Y['h'] * .5) for y in np.linspace(-Y['w'], Y['w'], 7)], [a, b], 'tz_roof', (0, 0, 1))
        for m in mods: s.module(g, m, hi)
    def module(s, g, m, hi):
        w, L, t = s.RIBS['w'] + .02, s.MODL, .034; zr = lambda y: float(s.zr(y)); ys = np.linspace(-w, w, 15 if hi else 5); a, b = m - L / 2, m + L / 2; g.new(); g.sweep([(-w, zr(w) - .005)] + [(y, zr(y) + t) for y in ys] + [(w, zr(w) - .005)], [a, m - .55, m + .55, b], 'tz_module', (0, 0, 1))
        for x, q in ((a, -1), (b, 1)): g.new(); g.grid(np.stack([np.stack([np.full(len(ys), x), ys, [zr(y) - .005 for y in ys]], -1), np.stack([np.full(len(ys), x), ys, [zr(y) + t for y in ys]], -1)], 1), 'tz_module', (q, 0, 0))
        if not hi: return
        on = lambda x, y, e: (x, y, zr(y) + t + e)
        for x in (m - .55, m + .55): g.new(); g.grid(np.stack([np.array([on(x - .004, y, .0012) for y in ys]), np.array([on(x + .004, y, .0012) for y in ys])], 1), 'tr_joint', (0, 0, 1))
        for x in (m - .26, m + .26):          # two round fans on one side
            for ro, ri, mt, e in ((.255, .235, 'tr_metal', .006), (.235, .0, 'tr_slot', .002)): q = np.linspace(0, 2 * math.pi, 25); f = lambda r: np.array([on(x + r * math.cos(k) * .82, .50 + r * math.sin(k), e) for k in q]); g.new(); g.grid(np.stack([f(ro), f(max(ri, .02))], 1), mt, (0, 0, 1))
        g.new(); yy = np.linspace(-.78, -.20, 6); g.grid(np.array([[on(x, y, .004) for y in yy] for x in (m - .36, m + .36)]), 'tr_slot', (0, 0, 1))          # one square grille on the other
        for y in np.linspace(-.76, -.22, 10): g.new(); g.quad(on(m - .35, y - .008, .010), on(m + .35, y - .008, .010), on(m + .35, y + .008, .010), on(m - .35, y + .008, .010), 'tr_boxdark', (0, 0, 1))
        for x in (a + .14, b - .14):
            for y in (-w + .10, w - .10): g.new(); g.lathe([(.035, 0), (.03, .018), (.0, .020)], R.frame(on(x, y, 0), (1, 0, 0), (0, 1, 0)), 'tr_dark', 10, (0, 0, 1))
    # ------------------------------------------------ end of the coach
    def outline(s, hi=True):
        zs = g_(s.ZB, s.ZG, .16 if hi else 1.2); L = [(float(s.yo(z)), z) for z in zs] + [tuple(p) for p in s.roof(np.linspace(0, math.pi / 2, 10 if hi else 4))[1:]]; L = np.array(L); return np.concatenate([L, (L * [-1, 1])[::-1][1:]])
    def end(s, g, x, q, hi=True, col='tz_end'):
        """an end wall with the frame of the narrow gangway; q: +1 looks forward"""
        F = s.outline(hi); hw, z0, z1 = s.GW; n = len(F); I = np.c_[np.clip(F[:, 0], -hw, hw), np.clip(F[:, 1], z0, z1)]; k = np.abs(F[:, 0]) < hw; P = lambda A, e: np.c_[np.full(len(A), x + q * e), A]
        c0 = np.array([0, 2.2]); d = F - c0; ln = np.linalg.norm(d, axis=1, keepdims=True); ins = lambda e: F - d / ln * e; g.new(); g.ring(P(F, -.02), P(ins(.018), 0), col, ('from', (x - q, 0, 2.2)) if False else (q, 0, 0), closed=False); g.new(); g.ring(P(ins(.018), 0), P(I, 0), col, (q, 0, 0), closed=False, steps=2)
        g.new(); g.quad((x, -float(s.yo(s.ZB)), s.ZB), (x, float(s.yo(s.ZB)), s.ZB), (x, hw, z0), (x, -hw, z0), col, (q, 0, 0))
        if not hi: return
        for y in (.98, -.98): g.new(); g.tube([(x + q * .03, y, 1.25), (x + q * .03, y, 3.0)], .014, 'tr_metal', 8); [g.box(min(x, x + q * .03), max(x, x + q * .03), y - .015, y + .015, z - .015, z + .015, 'tr_metal', b=.003) for z in (1.3, 2.95)]
        for y, z in ((.70, 3.25), (-.70, 3.25)): g.new(); g.box(min(x, x + q * .05), max(x, x + q * .05), y - .12, y + .12, z - .05, z + .05, 'tr_dark', b=.01)
    def gangway(s):
        """the narrow bellows between two coaches: hangs on the coach in front, its middle at that coach's rear coupling plane"""
        g = R.Geo(); h = (s.LM - 2 * s.XB) / 2 + .015; hw, z0, z1 = s.GW; n = s.FOLDS; loop = lambda e: R.rrect_n(-hw - .06 - e, hw + .06 + e, z0 - .02, z1 + .05 + e, (.02, .09 + e, .09 + e, .02), 4, (4, 8)); pr = []
        for i in range(n): a = -h + 2 * h * i / n; b = 2 * h / n; pr += [(a + b * .06, 0.), (a + b * .30, .045), (a + b * .70, .045), (a + b * .94, 0.)]
        P = np.stack([np.c_[np.full(len(loop(e)), x), loop(e)] for x, e in pr], 1); g.new(); g.grid(np.concatenate([P, P[:1]], 0), 'tr_bellow', ('from', (0, 0, 2.0))); inn = lambda e: R.rrect_n(-hw + .02 + e, hw - .02 - e, s.ZF - .03, z1 - .03 - e, (.01, .07, .07, .01), 4, (4, 8)); P = np.stack([np.c_[np.full(len(inn(e)), x), inn(e)] for x, e in ((p[0], p[1] * .5) for p in pr)], 1); g.new(); toward(g, np.concatenate([P, P[:1]], 0), 'ri_folds', (0, 0, 2.0))
        g.new(); g.box(-h, h, -hw + .05, hw - .05, s.ZF - .03, s.ZF + .003, 'ri_mat2', b=.003, n=(1, 4, 1)); [(g.new(), g.box(x - .10, x + .10, -hw + .06, hw - .06, s.ZF + .002, s.ZF + .007, 'ri_alu', b=.002, n=(1, 4, 1))) for x in (-h + .02, h - .02)]
        for y, dz, r in ((.86, .24, .022), (.94, .32, .018), (-.84, .28, .022), (-.95, .22, .018), (.62, .30, .026), (-.60, .34, .026)): t = np.linspace(-1, 1, 11); g.new(); g.tube(np.stack([t * (h + .10), np.full(11, y), .92 - dz * (1 - t ** 2)], 1), r, 'tr_rubber', 7, caps=False)
        g.new(); g.tube([(-h - .4, 0, .84), (h + .4, 0, .84)], .075, 'tr_under', 12); g.new(); g.box(-.14, .14, -.16, .16, .72, .98, 'tr_under', b=.03); return g
    # ------------------------------------------------ below the floor
    def bogie(s, g, xc, motor, shoe, hi=True):
        d = 'tr_under'; f = 'tr_frame'; WB = s.WB
        for q in (1, -1):          # side frame outside the wheels, cranked down between the axles
            y = q * 1.03; O = R.arc_path([(-WB / 2 - .34, .56, 0), (-WB / 2 - .30, .70, 0), (-WB / 2 + .20, .74, 0), (-.52, .62, 0), (.52, .62, 0), (WB / 2 - .20, .74, 0), (WB / 2 + .30, .70, 0), (WB / 2 + .34, .56, 0), (WB / 2 - .24, .54, 0), (.46, .36, 0), (-.46, .36, 0), (-WB / 2 + .24, .54, 0), (-WB / 2 - .34, .56, 0)], .06, 3 if hi else 1)[:-1, :2]; g.new(); g.slab(O, -.075, .075, R.frame((xc, y, 0), (1, 0, 0), (0, 0, 1)), f, b=(.014, .014) if hi else (0, 0))
            for k in (-1, 1):
                x = xc + k * WB / 2; M = R.frame((x, q * 1.045, s.WR), (1, 0, 0), (0, 0, -q), (0, q, 0)); g.new(); g.lathe([(.0, .155), (.075, .150), (.115, .125), (.135, .085), (.150, .03), (.150, -.07)], M, f, 18 if hi else 8, ('from', (x, q * .9, s.WR))); g.new(); g.box(x - .17, x + .17, *sorted((q * .97, q * 1.10)), s.WR - .02, s.WR + .16, f, b=.02)
                if hi:
                    for e in (-.105, .105): g.new(); g.tube([(x + e * 1.75, q * 1.035, s.WR + .02), (x + e * 1.75, q * 1.035, s.WR + .26)], [.062, .062], 'tr_rubber', 10)
                    for a in range(4): t = math.pi / 4 + a * math.pi / 2; g.new(); g.lathe([(.013, .150), (.012, .160), (0, .160)], M @ np.array([[1, 0, 0, .082 * math.cos(t)], [0, 1, 0, .082 * math.sin(t)], [0, 0, 1, 0], [0, 0, 0, 1.]]), 'tr_metal', 6, (0, q, 0))
            g.new(); g.tube([(xc, q * 1.02, z) for z in (.62, .69, .77, .85, .92)], [.205, .245, .25, .245, .20], 'tr_rubber', 16 if hi else 8)
            if hi:
                g.new(); g.tube([(xc - .30, q * 1.17, .55), (xc + .30, q * 1.17, .60)], .042, f, 10); g.tube([(xc + .28, q * 1.17, .598), (xc + .66, q * 1.17, .63)], .026, 'tr_metal', 8); g.new(); g.box(xc + .60, xc + .72, *sorted((q * 1.10, q * 1.22)), .56, .92, f, b=.01); g.new(); g.box(xc - .40, xc - .28, *sorted((q * 1.08, q * 1.22)), .48, .62, f, b=.01)
                g.new(); g.tube([(xc - .62, q * 1.13, .44), (xc - .62, q * 1.13, .90)], .036, f, 9)
                for k in (-1, 1): g.new(); g.tube(R.arc_path([(xc + k * .30, q * 1.12, .80), (xc + k * .85, q * 1.13, .80), (xc + k * 1.05, q * 1.12, .66)], .08, 3), .012, 'tr_rubber', 6, caps=False)
                for k in (-1, 1): x = xc + k * (WB / 2 + .52); g.new(); g.box(x - .02, x + .02, q * .72, q * .83, .08, .50, f, b=.005); g.new(); g.box(*sorted((x, xc + k * (WB / 2 + .30))), q * .74, q * .81, .46, .52, f, b=.005)          # life guards
        g.new(); g.box(xc - .24, xc + .24, -1.0, 1.0, .46, .64, d, b=.03); g.new(); g.box(xc - .16, xc + .16, -.17, .17, .60, .93, d, b=.02, skip='Z')
        if motor: [(g.new(), g.box(xc + e - .26, xc + e + .26, -.40, .40, .30, .62, 'tr_boxdark', b=.05)) for e in (-.72, .72)]
        for e in (-1, 1): g.new(); g.box(xc + e * (WB / 2 + .30) - .05, xc + e * (WB / 2 + .30) + .05, -1.0, 1.0, .55, .67, f, b=.012)
        if shoe:          # pale beam with the collector shoe for the conductor rail
            for q in (1, -1):
                g.new(); g.box(xc - .98, xc + .98, *sorted((q * 1.225, q * 1.295)), .235, .335, 'tr_beam', b=.012); [(g.new(), g.box(xc + e - .05, xc + e + .05, *sorted((q * 1.06, q * 1.24)), .27, .50, f, b=.01)) for e in (-.82, .82)]
                g.new(); g.box(xc - .13, xc + .13, *sorted((q * 1.14, q * 1.33)), .17, .245, d, b=.01); O = [(-.17, .085), (.17, .085), (.21, .12), (.12, .165), (-.12, .165), (-.21, .12)]; g.new(); g.slab(O, -.05, .05, R.frame((xc, q * 1.30, 0), (1, 0, 0), (0, 0, 1)), 'tr_metal', b=(.006, .006))
                if hi: g.new(); g.tube(R.arc_path([(xc + .05, q * 1.24, .33), (xc + .05, q * 1.26, .55), (xc + .34, q * 1.18, .72), (xc + .48, q * 1.05, .90)], .08, 4), .017, 'tr_rubber', 7, caps=False)
    def crate(s, g, a, b, q, zb, mat, y0=.50, y1=1.27, hi=True):
        zt = s.ZB + .01; g.new(); g.box(a, b, *sorted((q * y0, q * y1)), zb, zt, mat, b=.012, skip='Z')
        if not hi: return
        n = max(1, int(round((b - a) / .68))); w = (b - a) / n
        for i in range(n): p, k = a + i * w + .02, a + (i + 1) * w - .02; g.new(); g.box(p, k, *sorted((q * y1, q * (y1 + .009))), zb + .035, zt - .05, mat, b=.004); [(g.new(), g.box(x - .012, x + .012, *sorted((q * (y1 + .009), q * (y1 + .018))), zt - .085, zt - .065, 'tr_metal', b=.002)) for x in (p + .07, k - .07)]
    def under(s, g, kind, hi=True):
        K = s.K[kind]; x0, x1 = K['x0'], min(K['x1'], K.get('floor1', 99)); d = 'tr_under'; zb = s.ZB
        for q in (1, -1): g.new(); g.box(x0 + .05, x1 - .05, *sorted((q * 1.20, q * (float(s.yo(zb)) - .012))), zb - .06, zb + .01, 'tr_sole', b=.005, skip='Z', n=(6, 1, 1))
        g.new(); g.quad((x0, -1.22, zb - .01), (x1, -1.22, zb - .01), (x1, 1.22, zb - .01), (x0, 1.22, zb - .01), d, (0, 0, -1), n=(6, 1))
        for a, b, q, z, m in s.BOXES[kind]: s.crate(g, a, b, q, z, m, hi=hi)
        if hi:
            for y, z, r in ((.30, .86, .03), (.38, .84, .022), (-.32, .86, .03), (-.40, .83, .018)): g.new(); g.tube([(-5.2, y, z), (0, y, z), (5.2, y, z)], r, d, 7)
        for xc, motor, shoe in s.BOGIES[kind]: s.bogie(g, xc, motor, shoe, hi)
    def wheelset(s):
        """wheels on their axle, running in frames that lie outside"""
        g = R.Geo(); W = s.WR; prof = [(.42, .10), (.55, .10), (.62, .13), (.66, .22), (.665, W - .09), (.660, W + .034), (.680, W + .042), (.700, W + .042), (.711, W + .032), (.716, W + .010), (.728, W + .003), (.800, W - .003), (.812, W - .010), (.812, W - .055), (.800, W - .070), (.782, .24), (.775, .16), (.800, .125), (.860, .115), (.862, .075), (.905, .070), (.905, .0)]
        for q in (1, -1):
            M = R.frame((0, 0, 0), (1, 0, 0), (0, 0, -q), (0, q, 0))
            for P, m in ((prof[:10], 'tr_wheel'), (prof[9:13], 'tr_tread'), (prof[12:], 'tr_wheel')): g.new(); g.lathe([(r, y) for y, r in P], M, m, 36, ('from', (0, q * .60, 0)) if m == 'tr_tread' or P is prof[:10] else (0, q, 0))
            for k in range(3): a = 2 * math.pi * k / 3; g.new(); g.quad(*[(r * math.cos(a + e), q * .8135, r * math.sin(a + e)) for r, e in ((W - .045, -.05), (W - .045, .05), (W - .018, .05), (W - .018, -.05))], 'tr_white' if k == 0 else 'tr_wheel', (0, q, 0))
        g.new(); g.tube([(0, -.56, 0), (0, 0, 0), (0, .56, 0)], .085, 'tr_wheel', 14)
        for y in (-.22, .24): g.new(); g.lathe([(.09, y - .055), (.29, y - .055), (.295, y - .05), (.295, y + .05), (.29, y + .055), (.09, y + .055)], R.frame((0, 0, 0), (1, 0, 0), (0, 0, -1), (0, 1, 0)), 'tr_disc', 24, ('from', (0, y, 0)))
        return g
    # ------------------------------------------------ all together
    def finish(s, g, gl, paint):
        V, U, M, G = g.arrays(); V, U, M, G = paint(V, U, np.array(M, dtype=object), G); k = ~np.isin(M, ['CUT']); V, U, M, G = V[k], U[k], M[k], G[k]; N = s.skin_normals(V, G, R.normals(V, G, 38.), g.sk); a = (V, U, M, G, N); q = M == 'CUT_glass'; V, U, M2, G = gl.arrays(); b = (V, U, np.array(M2, dtype=object), G, R.normals(V, G, 30.))
        if q.any(): b = tuple(np.concatenate([p, r]) for p, r in zip(b, (a[0][q], a[1][q], np.full(int(q.sum()), 'tr_glass_cab', dtype=object), a[3][q], a[4][q]))); a = tuple(p[~q] for p in a)
        return a, b


class Front:
    """a cab as level cuts: XF(z) x of the front in the middle, bow = how much it falls back sideways (x = XF - bow * y^2), TAPER(x) how the sides draw in, WN(z) half width below z0 (above: the car's own section), RC(z) corner radius along x and RY(z) across"""
    def __init__(s, car, XF, TAPER, WN, z0, RC, RY, bow): s.car, s.XF, s.TAPER, s.WN, s.z0, s.RC, s.RY, s.bow = car, XF, TAPER, WN, z0, RC, RY, bow; a = np.linspace(0, math.pi / 2, 400); s.rf = car.roof(a)
    def wn(s, z): c = s.car; return float(s.WN(z)) if z < s.z0 else float(c.yo(z)) if z <= c.ZG else float(np.interp(z, s.rf[:, 1], s.rf[:, 0]))
    def _k(s, z): xf, w = float(s.XF(z)), s.wn(z); ry = min(float(s.RY(z)), w * .85); yf = w * float(s.TAPER(xf - .3)) - ry; xe = xf - s.bow * yf ** 2; rc = float(s.RC(z)); return xf, w, rc, xe, xe - rc, yf, ry
    def ys(s, x, z):
        """half width of the surface at (x, z)"""
        xf, w, rc, xe, xs, yf, ry = s._k(z)
        if x <= xs: return w * float(s.TAPER(min(x, xf - .3))) if x < xf - .3 else yf + ry
        return yf + ry * math.sqrt(max(0., 1 - min(1., (x - xs) / rc) ** 2))
    def xs(s, y, z):
        """x of the surface at (|y|, z)"""
        xf, w, rc, xe, xs, yf, ry = s._k(z); y = abs(y); return xf - s.bow * y * y if y <= yf else xs + rc * math.sqrt(max(0., 1 - min(1., (y - yf) / ry) ** 2))
    def on(s, y, z, d=0.):
        """point(s) of the front at (y, z), d in front along the normal"""
        out = []
        for y_, z_ in zip(*[np.ravel(q) for q in np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float))]): e = .005; x = s.xs(y_, z_); a = (s.xs(y_ + e, z_) - s.xs(y_ - e, z_)) / (2 * e); b = (s.xs(y_, z_ + e) - s.xs(y_, z_ - e)) / (2 * e); n = np.array([1., -a, -b]); n /= np.linalg.norm(n); out.append(np.array([x, y_, z_]) + n * d)
        return np.array(out) if np.ndim(y) or np.ndim(z) else out[0]
    def frame(s, y, z): c = s.on(y, z); n = s.on(y, z, 1.) - c; u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); return R.frame(c, u, np.cross(n, u), n)
    def slices(s, zs, x0, ns=14, na=8, nf=9):
        out = []
        for z in zs:
            xf, w, rc, xe, xs, yf, ry = s._k(z); X = np.linspace(x0(z) if callable(x0) else x0, xs, ns); side = np.c_[X, [s.ys(x, z) for x in X]]; t = np.linspace(0, math.pi / 2, na + 1)[1:]; arc = np.c_[xs + rc * np.sin(t), yf + ry * np.cos(t)]; F = np.linspace(yf, 0, nf + 1)[1:]; out.append(np.c_[np.r_[side[:, 0], arc[:, 0], xf - s.bow * F ** 2], np.r_[side[:, 1], arc[:, 1], F], np.full(ns + na + nf, z)])
        return np.array(out)
def poly_sd(P, y, z, r=0.):
    """distance to an outline whose corners are rounded by r (negative inside)"""
    P = np.array(P, float)
    if r: a = .5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])); P = P if a > 0 else P[::-1]; d = np.roll(P, -1, 0) - P; d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.c_[d[:, 1], -d[:, 0]]; m = nn + np.roll(nn, 1, 0); m /= (m * nn).sum(1, keepdims=True); P = P - m * r
    p = np.stack([y, z], -1); D = np.full(y.shape, 1e9); s = np.ones(y.shape)
    for a, b in zip(P, np.roll(P, -1, 0)): e = b - a; w = p - a; t = np.clip((w @ e) / (e @ e), 0, 1); D = np.minimum(D, ((w - t[..., None] * e) ** 2).sum(-1)); c1 = z >= a[1]; c2 = z < b[1]; c3 = e[0] * w[..., 1] > e[1] * w[..., 0]; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(D) - r
