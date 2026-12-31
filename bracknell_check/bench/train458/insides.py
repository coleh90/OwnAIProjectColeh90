"""Inside of the older trains, one builder: walls with rounded window openings, lower wall, ceiling with its lamps, racks, seats three and two, small tables, screens and poles at the doors, end walls.  The style of each train is a table (STYLE).
inside(car, kind, detail) -> (solid, glass, lamps).  detail 1: for him who rides; 0: the light version seen through the windows.  Seat plan and all sizes inside: ASSUMED after pictures (SEEN.md); the number of seats of a middle coach (75) follows the published total."""
import numpy as np, math
import r_core as R
from coach import g_, net, cell_ring, shrink, toward
STYLE = {
 '458': dict(cloth='ro_red', shell='ro_shell', top='ro_red', wall='ro_cream', dado='ro_dado', floor='ro_floor', ceil='ri_ceil', cove='ro_cream', pole='ro_pole', edge='ro_pole', slot='ri_slot', loop=None, back=1.20, round=.13, wood='ro_table', ZC=3.335, lamps=((.30, .62),), lampgap=.10, lampl=1.15, prof=[(2.85, None), (3.02, 1.20), (3.17, 1.10), (3.29, .92), (3.335, .72)], door='ri_cream',
             rows=[(9.20, -1), (7.60, 1), (7.42, -1), (3.62, -1), (2.81, -1), (2.00, -1), (1.19, -1), (.38, -1), (-1.28, 1), (-2.06, 1), (-2.84, 1), (-3.62, 1), (-7.42, 1), (-7.60, -1), (-9.20, 1)], tables=[(8.40, -1), (-.45, -1), (-8.40, -1)],
             dm=[(8.20, -1, 'ro_blue'), (6.42, 1, 'ro_blue')], dmt=[(7.31, -1), (7.31, 1)]),
 '165': dict(cloth='ro_blue', shell='ro_shell', top='ro_blue', wall='ro_white', dado='ro_white', floor='ro_floor2', ceil='ro_white', cove='ro_white', pole='ro_pole2', edge='ro_pole2', slot='ri_slot', loop='ro_loop', back=1.09, round=.05, wood='ro_table', ZC=3.235, lamps=((.10, .23), (.29, .42)), lampgap=.02, lampl=1.60, prof=[(2.88, None), (3.02, 1.16), (3.12, 1.00), (3.20, .76), (3.235, .56)], door='ri_cream',
             rows=[(10.94, -1), (9.34, 1), (9.17, -1), (8.35, -1), (7.53, -1), (6.71, -1), (3.72, -1), (2.90, -1), (2.08, -1), (1.26, -1), (.44, -1), (-1.20, 1), (-2.02, 1), (-2.84, 1), (-3.66, 1), (-6.71, 1), (-7.53, 1), (-8.35, 1), (-9.17, 1), (-9.34, -1), (-10.94, 1)], tables=[(10.14, -1), (-.38, -1), (-10.14, -1)],
             dm=[(9.55, -1), (8.73, -1), (7.91, -1), (7.09, -1)], dmt=[])}
YS = dict(l=(1.065, .620, .175), r=(-1.065, -.620))          # middles of the seats: three on the left, two on the right


def seat(S, detail, handle=0):
    """one place: looks along +x, back at x = 0, floor at z = 0.  handle +1/-1: side of the loop"""
    g = R.Geo(); hi = detail > 0; H = S['back']; w = .212; rr = S['round']; n = 11 if hi else 3; Z = np.r_[np.linspace(.36, H - rr, 7 if hi else 2), H - rr + rr * np.sin(np.linspace(0, math.pi / 2, 6 if hi else 2)[1:])]; hw = np.where(Z > H - rr, w - rr + rr * np.sqrt(np.clip(1 - ((Z - (H - rr)) / rr) ** 2, 0, 1)), w); lean = lambda z: -.115 * np.clip((z - .40) / .8, 0, 1.2) ** 1.05
    f = lambda z: np.interp(z, [.36, .46, .60, .78, .95, 1.05, H], [.145, .140, .118, .080, .046, .040, .022]) + lean(z); s = np.linspace(-1, 1, n); F = np.stack([np.stack([f(Z) + (.026 * abs(q) ** 3 * np.clip((1.0 - Z) / .5, 0, 1) - .030 * max(0, (abs(q) - .80) / .20) ** 2), q * (hw - .008), Z], -1) for q in s], 0); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(F[n // 2], axis=0), axis=1))]
    g.new(); g.grid(F, S['cloth'], (1, 0, .1), np.stack([F[..., 1], np.broadcast_to(L[None], F.shape[:2])], -1)); b = lambda z: lean(z) - .010; B = np.stack([np.stack([np.minimum(b(Z) + (.012 * abs(q) ** 4), f(Z) - .03), q * hw, Z], -1) for q in s], 0); g.new(); g.grid(B, S['shell'], (-1, 0, 0))
    e = np.concatenate([F[0], F[1:, -1], F[-1][::-1][1:]]); e2 = np.concatenate([B[0], B[1:, -1], B[-1][::-1][1:]]); g.new(); g.ring(e, e2, S['shell'], ('from', (-.02, 0, .75)), closed=False)
    pr = R.arc_path([(.080, .462), (.31, .468), (.515, .458), (.525, .400), (.470, .385)], [.4, .035, .02], 3) if hi else np.array([(.080, .462), (.515, .458), (.525, .385)]); q = np.linspace(-1, 1, 7 if hi else 2); C = np.empty((len(q), len(pr), 3)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]
    for i, k in enumerate(q): C[i, :, 0] = pr[:, 0]; C[i, :, 1] = k * .216; C[i, :, 2] = pr[:, 1] - .014 * max(0, (abs(k) - .7) / .3) ** 2 * (pr[:, 1] > .41)
    g.new(); g.grid(C, S['cloth'], (.2, 0, 1), np.stack([C[..., 1], np.broadcast_to(-L[None], C.shape[:2])], -1)); g.new(); g.quad((.04, -.214, .372), (.485, -.214, .386), (.485, .214, .386), (.04, .214, .372), 'ri_under', (0, 0, -1))
    for sg in (1, -1): g.new(); g.quad((.04, sg * .2165, .372), (.485, sg * .2165, .386), (.505, sg * .2165, .452), (.08, sg * .2165, .455), 'ri_under' if S['loop'] is None else S['shell'], (0, sg, 0))
    if hi:          # seams across the back, a shallow panel edge behind
        for z in (.70, H - .27): P = np.stack([f(z) + .0018 + .026 * np.abs(s) ** 3 * max(0, (1.0 - z) / .5), s * .80 * .205, np.full(n, z)], -1); g.new(); g.tube(P, .0022, 'ri_seam', 4, caps=False)
        O = R.rrect(-.165, .165, .46, H - .17, .05, 4); P = np.stack([b(O[:, 1]) - .0012, O[:, 0], O[:, 1]], -1); g.new(); g.ring(P, P * [1, .97, 1] + [0, 0, 0], 'ri_edge', (-1, 0, 0)); g.new(); g.box(-.115, -.095, -.10, .10, H - .135, H - .115, S['shell'], b=.004)
    if handle:
        if S['loop']: a = R.arc_path([(b(.93) + .01, handle * .150, .93), (b(H) - .01, handle * .150, H + .055), (b(H) - .01, handle * .255, H + .055), (b(.93) + .01, handle * .255, .93)], [.035, .035], 4 if hi else 1); g.new(); g.tube(np.r_[a, a[:1]], .0125, S['loop'], 9 if hi else 4, caps=False)
        else: a = R.arc_path([(-.06, handle * .20, H - .30), (-.085, handle * .232, H - .27), (-.10, handle * .232, H - .10), (-.10, handle * .19, H - .07)], [.02, .02], 3 if hi else 1); g.new(); g.tube(a, .012, 'ri_edge', 8 if hi else 4)
    return g
def bench_foot(g, x, d, ys, ywall, ZF, hi):
    """beam under a group of seats, hung on the wall, a leg near the aisle"""
    a, b = sorted((ywall, ys[-1] - math.copysign(.10, ywall))); g.new(); g.box(*sorted((x + d * .20, x + d * .28)), a, b, ZF + .30, ZF + .365, 'ri_under', b=.006 if hi else 0); y = ys[-1] + math.copysign(.02, ywall); g.new(); g.box(*sorted((x + d * .21, x + d * .27)), y - .022, y + .022, ZF + .01, ZF + .31, 'ri_metalgrey', b=.006 if hi else 0); g.new(); g.box(*sorted((x + d * .10, x + d * .40)), y - .035, y + .035, ZF, ZF + .014, 'ri_metalgrey', b=.004 if hi else 0)


def inside(car, kind='M', detail=1, xmax=None):
    S = STYLE[car.name]; hi = detail > 0; g, gl, lamps = R.Geo(), R.Geo(), []; K = car.K[kind]; ZF, ZC = car.ZF, S['ZC']; XA, XB = -car.XB + .32, (K.get('in1') or car.XB - .32); D = K['doors']; hw = car.DW + .035; yo = car.yo; ZT = S['prof'][0][0]; yw = lambda z: np.minimum(yo(z) - .072, 1.312); Zd = 1.80
    ed = [XA] + [d + q * hw for d in D for q in (-1, 1)] + [XB]; parts = list(zip(ed[::2], ed[1::2])); pr = [(z, float(yw(z)) if y is None else y) for z, y in S['prof']]; cove = np.array([(y, z) for z, y in pr]); cove = R.arc_path([(y, z, 0) for y, z in cove], .08, 3 if hi else 1)[:, :2]
    for sg in (1, -1):
        P3 = lambda q, u=0.: np.stack([q[..., 0], sg * (yw(q[..., 1]) + u), q[..., 1]], -1); o = (0, -sg, 0)
        for a, b in parts:
            W = sorted(w for w in K['wins'] if a < (w[0] + w[1]) / 2 < b); c = [a] + [(p[1] + q[0]) / 2 for p, q in zip(W[:-1], W[1:])] + [b]
            for i, w in enumerate(W):
                h = (w[0] - .022, w[1] + .022, w[2] - .025, w[3] + .022); r = car.WR_ + .02; H = R.rrect(*h, r, 6 if hi else 2, .16 if hi else 9); O = cell_ring(H, h, r, (c[i], c[i + 1], Zd, ZT)); t = np.linspace(0, 1, 4 if hi else 2)[None, :, None]; q = O[:, None] * (1 - t) + H[:, None] * t; q = np.concatenate([q, q[:1]], 0); g.new(); g.grid(P3(q), S['wall'], o, q)
                L = lambda k, u: P3(shrink(H, h, r, k), u); G = np.stack([L(k, u) for k, u in (((0, 0), (.006, .004), (.012, .014), (.016, .034)) if hi else ((0, 0), (.016, .034)))], 1); g.new(); toward(g, np.concatenate([G, G[:1]], 0), S['wall'], ((h[0] + h[1]) / 2, sg * float(yw(2.3)), 2.3)); g.new(); g.ring(L(.016, .033), L(.040, .033), 'ri_black', o)
                if w[4] and hi: g.new(); y = float(yw(w[4])) + .024; g.box(w[0], w[1], *sorted((sg * (y - .014), sg * (y + .010))), w[4] - .020, w[4] + .020, 'ri_black', b=.004); g.new(); xm = (w[0] + w[1]) / 2; g.box(xm - .05, xm + .05, *sorted((sg * (y - .028), sg * (y - .010))), w[4] + .022, w[4] + .040, 'ri_metalgrey', b=.004)
            if not W: q = net(g_(a, b, .2 if hi else 2), g_(Zd, ZT, .2 if hi else 1.)); g.new(); g.grid(P3(q), S['wall'], o, q)
            xs = g_(a, b, .24 if hi else 3.); q = net(xs, g_(ZF, Zd, .16 if hi else .7)); g.new(); g.grid(P3(q), S['dado'], o, q)
            if hi: g.new(); g.sweep([(sg * (float(yw(z)) - e), z) for e, z in ((0, ZF + .165), (.040, ZF + .160), (.052, ZF + .140), (.052, ZF))], xs, 'ri_metalgrey', (0, -sg, .2)); g.new(); g.sweep([(sg * (float(yw(z)) - e), z) for e, z in ((0, Zd + .012), (.010, Zd + .006), (.010, Zd - .006), (0, Zd - .012))], xs, S['wall'], (0, -sg, 0))
            for x in c[1:-1] if hi else (): zs = g_(Zd, ZT, .3); g.new(); g.grid(np.stack([np.stack([np.full_like(zs, x + e), sg * (yw(zs) - .0012), zs], -1) for e in (-.0025, .0025)], 1), 'ri_edge', o)
        X = g_(XA, XB, .30 if hi else 2.6); g.new(); g.sweep([(sg * y, z) for y, z in cove], X, S['cove'], (0, -sg * .5, -1))
        if hi: [(g.new(), g.sweep([(sg * (y - .0010), z - .0010) for y, z in cove], [x - .002, x + .002], 'ri_edge', (0, -sg * .5, -1))) for x in np.arange(math.ceil(XA / 1.45) * 1.45, XB, 1.45)]
        # flat ceiling from the cove to the middle, with the lamps in it
        ys = float(cove[-1][0]); cut_ = [ys] + [v for q in S['lamps'][::-1] for v in q[::-1]] + [0.]
        for y1, y0 in zip(cut_[::2], cut_[1::2]):
            if y1 - y0 > 1e-4: g.new(); g.quad((XA, sg * y1, ZC), (XB, sg * y1, ZC), (XB, sg * y0, ZC), (XA, sg * y0, ZC), S['ceil'], (0, 0, -1), n=(int((XB - XA) / (.4 if hi else 3)), 2 if hi else 1))
        nL = int((XB - XA - .3) // (S['lampl'] + S['lampgap'])); x0 = (XA + XB) / 2 - nL * (S['lampl'] + S['lampgap']) / 2
        for a, b in S['lamps']:
            g.new(); g.quad((XA, sg * a, ZC + .012), (XB, sg * a, ZC + .012), (XB, sg * b, ZC + .012), (XA, sg * b, ZC + .012), S['ceil'], (0, 0, -1), n=(6, 1))
            for i in range(nL):
                xa = x0 + i * (S['lampl'] + S['lampgap']) + S['lampgap'] / 2; xb = xa + S['lampl']; g.new(); g.quad((xa, sg * (a + .012), ZC - .002), (xb, sg * (a + .012), ZC - .002), (xb, sg * (b - .012), ZC - .002), (xa, sg * (b - .012), ZC - .002), 'ri_light', (0, 0, -1), n=(4 if hi else 1, 1)); lamps.append(((xa, sg * (a + .012), ZC - .003), (xb - xa, 0, 0), (0, sg * (b - a - .024), 0), (0, 0, -1), 1.))
                if hi:
                    for y in (a + .006, b - .006): g.new(); g.box(xa, xb, *sorted((sg * y - .006, sg * y + .006)), ZC - .008, ZC + .004, S['ceil'], b=.002, skip='Z')
                    if car.name == '165': [(g.new(), g.box(x - .003, x + .003, *sorted((sg * (a + .012), sg * (b - .012))), ZC - .010, ZC - .002, S['ceil'], b=0, skip='Z')) for x in np.arange(xa + .10, xb - .04, .10)]
                    else: g.new(); x = (xa + xb) / 2; g.box(x - .008, x + .008, *sorted((sg * (a + .012), sg * (b - .012))), ZC - .010, ZC - .002, S['ceil'], b=0, skip='Z')
        # rack along the windows
        for a, b in parts:
            a_, b_ = a + .12, b - .12; yb = float(np.interp(2.99, cove[:, 1], cove[:, 0])) - .005; yf = yb - .30
            if hi:
                g.new(); g.box(a_, b_, *sorted((sg * (yf - .012), sg * (yf + .022))), 2.925, 2.975, 'ri_rail', b=.012, n=(8, 1, 1)); [(g.new(), g.tube([(a_, sg * y, 2.955 + (y - yf) * .05), (b_, sg * y, 2.955 + (y - yf) * .05)], .0065, 'ri_alu', 6, caps=False)) for y in np.linspace(yf + .06, yb - .02, 4)]; m = max(1, int(round((b_ - a_) / 1.45)))
                for i in range(m + 1): x = a_ + (b_ - a_) * i / m; g.new(); g.slab(np.array([(yf, 2.93), (yf, 2.965), (yb + .02, 2.985), (yb + .03, 2.90), (yb - .08, 2.915)]), -.011, .011, R.frame((x, 0, 0), (0, sg, 0), (0, 0, 1)), 'ri_rail', b=(.003, .003))
            else: g.new(); g.quad((a_, sg * yf, 2.95), (b_, sg * yf, 2.95), (b_, sg * yb, 2.97), (a_, sg * yb, 2.97), 'ri_rail', (0, 0, -1)); g.new(); g.quad((a_, sg * yf, 2.93), (b_, sg * yf, 2.93), (b_, sg * yf, 2.975), (a_, sg * yf, 2.975), 'ri_rail', (0, -sg, 0))
    # middle strip with slots, floor
    if hi:
        w = min(q[0] for q in S['lamps']) - .03
        for y in np.linspace(-w, w, 7 if w > .15 else 3): g.new(); g.box(XA, XB, y - .006, y + .006, ZC - .0035, ZC + .002, S['slot'], b=0, skip='xXZ', n=(8, 1, 1))
        for x in np.arange(XA + 1.2, XB - .5, 3.1): g.new(); g.lathe([(.055, 0), (.053, .012), (.040, .030), (.02, .042), (0, .044)], R.frame((x, 0, ZC), (1, 0, 0), (0, -1, 0)), 'ri_shell', 18, ('from', (x, 0, ZC + .02)))
    q = net(g_(XA, XB, .25 if hi else 2.6), np.linspace(-1.312, 1.312, 12 if hi else 3)); g.new(); g.grid(np.concatenate([q, np.full(q.shape[:2] + (1,), ZF)], 2), S['floor'], (0, 0, 1), q)
    for d in D: door_zone(g, gl, car, S, d, hi, yw)
    # seats
    T_ = {}; rows = [tuple(q) + (S['cloth'],) * (3 - len(q)) for q in S['rows']]; tabs = list(S['tables'])
    if kind == 'DM': rows = [q for q in rows if q[0] < D[1]] + [tuple(q) + (S['cloth'],) * (3 - len(q)) for q in S['dm']]; tabs = [q for q in tabs if q[0] < D[1]] + list(S['dmt'])          # behind the cab: its own rows
    for x, dr, cl in rows:
        if cl not in T_: T_[cl] = {k: seat(dict(S, cloth=cl), detail, k) for k in (1, -1, 0)}
        T = T_[cl]
        for grp, ys in (YS if cl == S['cloth'] else dict(l=(1.03, .53), r=(-1.03, -.53))).items():
            for i, y in enumerate(ys): M = np.eye(4); M[:3, :3] = R.rot('z', 0 if dr > 0 else 180); M[:3, 3] = (x, y, ZF); last = i == len(ys) - 1; g.add(T[0 if not last else (-dr if grp == 'l' else dr)], M)
            bench_foot(g, x, dr, ys, math.copysign(1.29, ys[0]), ZF, hi)
    for x, sg in tabs: table(g, x, sg, ZF, S, hi)
    for q, x in ((-1, XA), (1, XB)): end_wall(g, gl, car, S, x, q, cove, ZC, yw, hi, cab=(kind == 'DM' and q > 0 and car.name == '458'))
    return g, gl, lamps
def tops(q, train):
    """the cloth goes over the top of the seats: the faces between front and back shell that look upwards take the cloth's name (done on the baked pieces, light stays)"""
    S = STYLE[train]; M = np.array(q['M'], dtype='<U24'); z = q['V'][..., 2]; k = (M == S['shell']) & (q['N'][..., 2].mean(1) > .30) & (z.min(1) > 1.15 + S['back'] - .20) & (z.max(1) < 1.15 + S['back'] + .012) & ~((q['N'][..., 2].mean(1) > .80) & (z.max(1) < 1.15 + S['back'] - .09)); first = q['V'][..., 0].mean(1) > (5.6 if train == '458' else 99); M[k & ~first] = S['cloth']; M[k & first] = 'ro_blue'
    if train == '165': M[M == 'tr_led'] = 'tr_led5'; M[M == 'ri_signs:line'] = 'ro_line'          # this train's own destinations and line map
    q['M'] = M
    # light on the ceiling: the real lamps have frames that throw light sideways along it, flat panels cannot; stronger the more a face looks down
    L = q['L'].copy(); u = np.isin(M, ['ro_cream'] if train == '458' else ['ro_white', 'ri_slot', 'ri_ceil']); w = np.clip(-q['N'][..., 2], 0, 1) ** .7 * np.clip((q['V'][..., 2] - 2.84) / .30, 0, 1) * u[:, None]; L[..., 0] += (.27 if train == '458' else .40) * w; L[..., 1] += .09 * w; q['L'] = L
    if train == '165' and (M == 'ro_line').any():          # the map over the doors was placed for the other train's ceiling: brought in front of this one's lower slope, with the light of the slope
        k = M == 'ro_line'; V, N = q['V'].copy(), q['N'].copy(); v = V[k]; sg = np.sign(v[..., 1]); t = np.clip((v[..., 2] - 3.02) / .115, 0, 1); v[..., 1] = sg * (1.075 - .130 * t); v[..., 2] = 3.060 + .065 * t; V[k] = v; n = np.zeros_like(v); n[..., 1] = -.447 * sg; n[..., 2] = -.894; N[k] = n; q['V'], q['N'] = V, N; q['L'][k] = [.46, .10]
    if train == '458' and (M == 'tr_lining2').any():          # the cab's ceiling was baked a little too wide: its corners drawn in under the rounded shoulders
        import t458; V = q['V'].copy(); k = np.nonzero((M == 'tr_lining2') & (np.abs(V[..., 2] - 3.42).max(1) < .004))[0]
        for i in k:
            for j in range(3): b = max(.5, t458.ysurf(float(V[i, j, 0]), 3.42) - .09); V[i, j, 1] = np.clip(V[i, j, 1], -b, b); V[i, j, 2] = 3.40
        q['V'] = V
    return q
def table(g, x, sg, ZF, S, hi):
    O = R.arc_path([(-.20, 1.30, 0), (-.20, .62, 0), (.20, .62, 0), (.20, 1.30, 0)], .15, 6 if hi else 2)[:, :2]; z = ZF + .72; M = R.frame((x, 0, z), (1, 0, 0), (0, sg, 0), (0, 0, 1)); g.new(); g.slab(O, -.028, 0., M, ('ri_edge', S['wood'], 'ri_edge'), b=(.006, .004), n=2 if hi else 1); g.new(); g.box(x - .10, x + .10, *sorted((sg * 1.30, sg * 1.05)), z - .22, z - .03, 'ri_under', b=.01 if hi else 0)
def door_zone(g, gl, car, S, d, hi, yw):
    """posts, half-height screens with glass, poles and rails round one pair of doors"""
    ZF, hw, ZC = car.ZF, car.DW, S['ZC']; Z1 = car.DZ[1]
    for sg in (1, -1):
        yi = .34 if sg > 0 else .80
        for q in (1, -1):
            x0 = d + q * (hw + .005); x1 = d + q * (hw + .20)          # post between doorway and window wall
            O = [(0, 1.345), (0, 1.262), (.030, 1.215), (.20, 1.205), (.20, 1.31)]; zs = g_(ZF, Z1 - .06, .2 if hi else 2.1); P = np.stack([np.stack([np.array([x0 + q * u for u, y in O]), np.array([sg * min(y, float(yw(z)) + .03 if u > .1 else 9) for u, y in O]), np.full(5, z)], -1) for z in zs], 1); g.new(); g.grid(P, S['wall'], ('from', (x0 + q * .1, sg * 1.33, 2.)))
            xs = d + q * (hw + .115); a, b = sorted((sg * yi, sg * 1.212)); g.new(); g.box(xs - .015, xs + .015, a, b, ZF + .10, ZF + .92, S['shell'], b=.006 if hi else 0, n=(1, 4, 4) if hi else (1, 1, 1)); g.new(); g.box(xs - .02, xs + .02, a, b, ZF + .90, ZF + .945, S['edge'], b=.01 if hi else 0)
            gl.new(); gl.quad((xs, a + .02, ZF + .95), (xs, b, ZF + .95), (xs, b, ZF + 1.80), (xs, a + .02, ZF + 1.80), 'ri_glass', (-q, 0, 0)); g.new(); g.box(xs - .009, xs + .009, a, b, ZF + 1.79, ZF + 1.815, 'ri_alu', b=.003 if hi else 0)
            g.new(); zz = g_(ZF, ZC, .3) if hi else np.array([ZF, ZC]); g.tube([(xs, sg * yi, z) for z in zz], .0175, S['pole'], 12 if hi else 5, caps=False)
            if hi:
                for z in (ZF + .02, ZC - .03): g.new(); g.tube([(xs, sg * yi, z - .02), (xs, sg * yi, z + .02)], .026, 'ri_black', 12)
                g.new(); g.tube(R.arc_path([(x0 + q * .028, sg * 1.215, ZF + .80), (x0 + q * .028, sg * 1.150, ZF + .80), (x0 + q * .028, sg * 1.150, ZF + 1.55), (x0 + q * .028, sg * 1.215, ZF + 1.55)], .03, 4), .015, S['pole'], 10, caps=False)
                M = R.frame((x0 + q * .115, sg * 1.2095, ZF + 1.12), (1, 0, 0), (0, 0, 1), (0, -sg, 0)); g.new(); g.lathe([(.048, 0), (.046, .008), (.036, .012), (.030, .010)], M, 'ri_black', 22, ('from', (x0, sg * 1.26, ZF + 1.12))); g.new(); g.lathe([(.030, .010), (.026, .014), (0, .015)], M, 'ri_ring' if q * sg > 0 else 'ri_yellow', 18, (0, -sg, 0))
        z = ZC - .19; y = sg * .52; P = R.arc_path([(d - hw - .115, y, ZC), (d - hw - .115, y, z), (d + hw + .115, y, z), (d + hw + .115, y, ZC)], .05, 5 if hi else 1); g.new(); g.tube(P, .0165, S['pole'], 10 if hi else 5, caps=False)
        # lintel over the door, threshold with its yellow strip
        pr = [(1.30, Z1 - .02), (1.215, Z1 - .055), (1.16, Z1 - .055), (1.12, Z1 - .02), (1.10, Z1 + .02)]; g.new(); g.sweep([(sg * y_, z_) for y_, z_ in pr], g_(d - hw - .2, d + hw + .2, .25 if hi else 2.), S['wall'], (0, -sg, -1))
        g.new(); g.box(d - hw, d + hw, *sorted((sg * 1.18, sg * 1.36)), ZF - .01, ZF + .003, 'ri_alu', b=0, skip='xXz', n=(6, 1, 1)); g.new(); g.quad((d - hw, sg * 1.10, ZF + .0035), (d + hw, sg * 1.10, ZF + .0035), (d + hw, sg * 1.16, ZF + .0035), (d - hw, sg * 1.16, ZF + .0035), 'ri_yellow', (0, 0, 1), n=(6, 1))
        if hi:
            w = .45; zc = Z1 + .06; F = lambda z_: float(np.interp(z_, [2.85, 3.02, 3.17, 3.29], [1.29, 1.20, 1.10, .92])) - .012; g.new(); g.quad((d - sg * w, sg * F(3.02), 3.02), (d + sg * w, sg * F(3.02), 3.02), (d + sg * w, sg * F(3.135), 3.135), (d - sg * w, sg * F(3.135), 3.135), 'ri_signs:line', (0, -sg, -.5), n=(3, 1), uv=(0, 0, 1, 1))
    if hi: q = net(g_(d - hw - .02, d + hw + .02, .3), np.linspace(-1.10, 1.10, 8)); g.new(); g.grid(np.concatenate([q, np.full(q.shape[:2] + (1,), ZF + .0025)], 2), 'ro_mat', (0, 0, 1), q)
def end_wall(g, gl, car, S, x, q, cove, ZC, yw, hi, cab=False):
    """wall across the coach with the sliding door to the next one"""
    hw, zt = .41, car.ZF + 1.92; ZF = car.ZF; o = (-q, 0, 0); zs = g_(ZF, 2.85, .24 if hi else 2.); m = S['wall'] if not cab else 'ro_gold'
    for s in (1, -1): g.new(); g.grid(np.stack([np.stack([np.full(len(zs), x), s * (hw + (yw(zs) - hw) * k), zs], -1) for k in np.linspace(0, 1, 5 if hi else 2)], 0), m, o)
    top = [(float(y), float(z)) for y, z in cove]; ring = [(hw, 2.85)] + top + [(0, ZC)] + [(-y, z) for y, z in top[::-1]] + [(-hw, 2.85), (-hw, zt), (hw, zt)]; g.new(); g.face([(x, y, z) for y, z in ring], m, o); X = x + q * .02
    g.new(); g.box(*sorted((X, X + q * .04)), -hw, hw, ZF + .01, zt, 'ri_shell', b=.004 if hi else 0, n=(1, 3, 5) if hi else (1, 1, 1)); e = X - q * .0015
    for (y0, y1, z0, z1, mt, u) in ((-.20, .20, ZF + .95, ZF + 1.70, 'ri_gloss', 0), (-.185, .185, ZF + .965, ZF + 1.685, 'ri_gloss', .001)): g.new(); g.quad((e - q * u, y0, z0), (e - q * u, y1, z0), (e - q * u, y1, z1), (e - q * u, y0, z1), mt, o)
    if not hi: return
    for s in (1, -1): g.new(); g.box(*sorted((x - q * .012, x + q * .05)), *sorted((s * hw, s * (hw + .035))), ZF, zt + .03, 'ri_metalgrey', b=.004)
    g.new(); g.box(*sorted((x - q * .012, x + q * .05)), -hw - .035, hw + .035, zt, zt + .04, 'ri_metalgrey', b=.004); g.new(); g.tube(R.arc_path([(e, .30, ZF + .85), (e - q * .045, .30, ZF + .85), (e - q * .045, .30, ZF + 1.25), (e, .30, ZF + 1.25)], .03, 4), .012, S['pole'], 9, caps=False)
    z0, z1, w = zt + .09, zt + .23, .40; g.new(); g.box(*sorted((x - q * .07, x)), -w - .03, w + .03, z0 - .02, z1 + .02, 'ri_gloss', b=.012); g.new(); X = x - q * .0712; g.quad((X, -(-q) * w * 1., z0 + .01), (X, (-q) * w, z0 + .01), (X, (-q) * w, z1 - .01), (X, q * w, z1 - .01), 'tr_led', o, uv=(0, 0, 1, 1))
    X = x - q * .003
    for yc, sg_ in ((.86, 'map'), (-.86, 'safety')): g.new(); g.quad((X, yc + q * .150, ZF + 1.25), (X, yc - q * .150, ZF + 1.25), (X, yc - q * .150, ZF + 1.66), (X, yc + q * .150, ZF + 1.66), 'ri_signs:' + sg_, o, n=(2, 3), uv=(0, 0, 1, 1))
if __name__ == '__main__':
    import t458
    for k in ('M', 'DM'):
        for d in (1, 0): g, gl, L = inside(t458.CAR, k, d); print(k, 'detail', d, g.count(), 'triangles, glass', gl.count(), 'lamps', len(L), sorted(set(g.M)) if d else '')
