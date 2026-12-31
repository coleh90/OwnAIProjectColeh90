"""The eight-coach train of Waterloo - Reading as it ran through Bracknell from about 2004 to 2015 (class 458/0, two units of four coaches), outside.  Sizes: SEEN.md (published and measured on open photos).
CAR = numbers;  body('M' | 'DM') -> (solid, glass);  LampsW / LampsR = lamps(col)"""
import numpy as np, math
from scipy.interpolate import PchipInterpolator
import r_core as R, coach as C
from coach import g_, net, cut, curve, toward
W_ = lambda c, h, split=0: (c - h, c + h, 1.895, 2.695, split, .07); HOP = 2.43
MID = [W_(-2.90, .575), W_(-1.45, .575, HOP), W_(0., .575), W_(1.45, .575, HOP), W_(2.90, .575)]; REAR = [W_(-8.42, .53, HOP), W_(-6.85, .575)]; FRONT_M = [W_(6.85, .575), W_(8.42, .53, HOP)]; FRONT_DM = [W_(6.535, .515, HOP), W_(7.605, .275)]
X0 = 8.35; XR = 9.62
CAR = C.Car(name='458', LD=21.16, LM=19.94, XB=9.66, BC=14.17, WB=2.60, WR=.42, ZF=1.15, PROF=[(.95, 1.355), (1.05, 1.372), (1.20, 1.388), (1.40, 1.398), (1.70, 1.400), (2.0, 1.398), (2.3, 1.392), (2.6, 1.380), (2.9, 1.358), (3.1, 1.334), (3.25, 1.308), (3.36, 1.275)], ZT=3.77, RP=(.94, .94), DW=.755, SLIDE=.70, DZ=(1.005, 3.20), LEAF=.010, LPANE=(.40, .20, 1.72, 2.86, .095), INNER='ri_cream', STEP=(1.30, 1.44, .945, .985, .82), BUTTON=((2.02, .036, 'tr_metal', 'tr_ring'),), WR_=.07, ZCELL=(1.78, 2.80),
            K=dict(M=dict(x0=-9.66, x1=9.66, doors=(-4.72, 4.72), wins=REAR + MID + FRONT_M), DM=dict(x0=-9.66, x1=X0, doors=(-4.72, 4.72), wins=REAR + MID + FRONT_DM, fine=5.4, in1=8.33)),
            RIBS=dict(w=.98, n=15, b=.030, h=.017), MODS=dict(M=(.4,), DM=(1.05,)), MODL=2.45, GW=(.46, 1.03, 3.02), FOLDS=5,
            BOXES=dict(M=[(-5.35, -3.55, 1, .40, 'tr_boxdark'), (-3.35, -1.15, 1, .34, 'tr_boxdark'), (-.95, .75, 1, .46, 'tr_boxpale'), (.95, 3.05, 1, .36, 'tr_boxdark'), (3.30, 5.3, 1, .44, 'tr_boxdark'), (-5.3, -3.0, -1, .36, 'tr_boxdark'), (-2.8, -1.5, -1, .46, 'tr_boxpale'), (-1.3, 1.5, -1, .34, 'tr_boxdark'), (1.75, 3.2, -1, .44, 'tr_boxdark'), (3.4, 5.2, -1, .38, 'tr_boxdark')], DM=[(-5.3, -3.4, 1, .38, 'tr_boxdark'), (-3.2, .2, 1, .33, 'tr_boxdark'), (.45, 2.1, 1, .44, 'tr_boxpale'), (2.35, 5.2, 1, .36, 'tr_boxdark'), (-5.3, -2.6, -1, .34, 'tr_boxdark'), (-2.4, -.9, -1, .46, 'tr_boxpale'), (-.7, 2.6, -1, .33, 'tr_boxdark'), (2.85, 5.2, -1, .42, 'tr_boxdark')]),
            BOGIES=dict(M=[(-7.085, True, False), (7.085, True, False)], DM=[(-7.085, True, False), (7.085, True, True)]))
# ------------------------------------------------------------------ paint: edges measured on the side (x, z)
WO = curve([(5.70, 3.10), (6.64, 2.81), (8.08, 2.24), (8.90, 1.94), (9.52, 1.57), (9.75, 1.42), (10.14, .98), (10.28, .81), (10.44, .63), (10.64, .45)]); OR_ = curve([(7.62, 3.28), (7.88, 3.13), (8.88, 2.66), (9.20, 2.42), (9.53, 2.15), (10.00, 1.67), (10.38, 1.19), (10.50, .95), (10.57, .78), (10.64, .62), (10.73, .45)]); LN = curve([(8.0, 1.352), (8.45, 1.345), (8.97, 1.305), (9.49, 1.19), (9.98, .975), (10.12, .84), (10.31, .64), (10.55, .45)], 'x'); line = lambda x: np.where(x < 8.0, 1.352, LN(np.maximum(x, 8.0)))
WB0, WB1 = 1.805, 2.775; BANDS = dict(M=[(-9.70, -5.475), (-3.965, 3.965), (5.475, 9.70)], DM=[(-9.70, -5.475), (-3.965, 3.965)])
def poly_sd(P, y, z, r=0.):
    """distance to an outline whose corners are rounded by r (negative inside)"""
    P = np.array(P, float)
    if r: a = .5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])); P = P if a > 0 else P[::-1]; d = np.roll(P, -1, 0) - P; d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.c_[d[:, 1], -d[:, 0]]; m = nn + np.roll(nn, 1, 0); m /= (m * nn).sum(1, keepdims=True); P = P - m * r
    p = np.stack([y, z], -1); D = np.full(y.shape, 1e9); s = np.ones(y.shape)
    for a, b in zip(P, np.roll(P, -1, 0)): e = b - a; w = p - a; t = np.clip((w @ e) / (e @ e), 0, 1); D = np.minimum(D, ((w - t[..., None] * e) ** 2).sum(-1)); c1 = z >= a[1]; c2 = z < b[1]; c3 = e[0] * w[..., 1] > e[1] * w[..., 0]; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(D) - r
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
# front view (|y|, z)
XF = PchipInterpolator(*np.array([(.36, 10.80), (.94, 10.815), (1.11, 10.75), (1.43, 10.70), (1.80, 10.638), (2.17, 10.578), (3.15, 10.417), (3.44, 10.37), (3.56, 10.335), (3.62, 10.28), (3.68, 10.13), (3.72, 9.96), (3.75, 9.80), (3.77, 9.63)]).T)
TAPER = PchipInterpolator([8.0, 9.25, 9.55, 9.9, 10.2, 10.5, 10.9], [1., 1., .988, .957, .922, .902, .892]); WN = PchipInterpolator([.36, .88, .95, 1.05, 1.25, 1.45], [1.255, 1.262, 1.275, 1.325, 1.380, 1.396])
def wn(z): z = np.asarray(z, float); a = np.linspace(0, math.pi / 2, 200); q = CAR.roof(a); return np.where(z < 1.45, WN(np.clip(z, .36, 1.45)), np.where(z <= CAR.ZG, CAR.yo(np.clip(z, .95, CAR.ZG)), np.interp(z, q[:, 1], q[:, 0])))
RC = PchipInterpolator([.36, .94, 1.3, 2.9, 3.10, 3.25, 3.36, 3.46, 3.56, 3.66, 3.77], [.11, .11, .13, .12, .14, .22, .34, .46, .50, .48, .40])
SCREEN = rect(.535, 1.190, 2.165, 3.155); CRES_O = [(1.188, 1.955), (1.180, 1.80), (1.115, 1.60), (.985, 1.42), (.80, 1.27), (.545, 1.135)]; CRES_I = [(.545, 1.135), (.625, 1.36), (.735, 1.56), (.90, 1.75), (1.05, 1.875), (1.188, 1.955)]
def smooth(P, n=8): P = np.array(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = PchipInterpolator(t, P); return [tuple(q) for q in f(np.linspace(0, t[-1], n * (len(P) - 1) + 1))]
CRES = smooth(CRES_O, 4)[:-1] + smooth(CRES_I, 4)[:-1]; YELLOW = [(-.02, 1.0), (.545, 1.0), (.545, 1.135)] + smooth(CRES_I, 4)[1:] + [(1.192, 2.2), (1.190, 3.165), (1.10, 3.26), (.96, 3.40), (.90, 3.47), (-.02, 3.47)]; CAP = [(-.02, 3.440), (.552, 3.440), (.575, 3.315), (.86, 3.350), (.935, 3.425), (.90, 3.50), (.80, 3.63), (.55, 3.72), (-.02, 3.80)]
LAMPS = ((1.062, 1.790, .070, .100), (.932, 1.628, .072, .096), (.770, 1.432, .100, .143))          # (|y|, z, lens, ring)


def onf(y, z, d=0.):
    """the point of the flat front at (y, z), d in front of it along its normal"""
    y, z = np.asarray(y, float), np.asarray(z, float); x = XF(z); b = (XF(z + .004) - XF(z - .004)) / .008; n = np.stack([np.ones_like(x), 0 * x, -b], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return np.stack([x, y, z], -1) + n * d
def xsurf(y, z):
    """x of the cab's surface at (|y|, z), also round the corner"""
    xf, w, rc = float(XF(z)), float(wn(z)), float(RC(z)); xs = xf - rc; ys = w * float(TAPER(xs)); ry = min(rc, ys * .8); u = (y - (ys - ry)) / ry; return xf if u <= 0 else xs + rc * math.sqrt(max(0., 1 - min(u, 1.) ** 2))
def ysurf(x, z):
    """half width of the cab's surface at (x, z), round the corner too"""
    xf, w, rc = float(XF(z)), float(wn(z)), float(RC(z)); xs = xf - rc; ys = w * float(TAPER(min(x, xs)))
    if x <= xs: return ys
    ry = min(rc, ys * .8); return ys - ry + ry * math.sqrt(max(0., 1 - min(1., (x - xs) / rc) ** 2))
def slices(zs, x0, ns=14, na=8, nf=9):
    """level cuts through the cab: from x0 along the side, round the corner, across the front to the middle"""
    out = []
    for z in zs:
        xf = float(XF(z)); w = float(wn(z)); rc = float(RC(z)); xs = xf - rc; a = float(x0(z)) if callable(x0) else x0; X = np.linspace(a, xs, ns); side = np.c_[X, w * TAPER(X)]; ys = side[-1, 1]; ry = min(rc, ys * .8); t = np.linspace(0, math.pi / 2, na + 1)[1:]; arc = np.c_[xs + rc * np.sin(t), ys - ry + ry * np.cos(t)]; F = np.linspace(ys - ry, 0, nf + 1)[1:]; out.append(np.c_[np.r_[side[:, 0], arc[:, 0], np.full(nf, xf)], np.r_[side[:, 1], arc[:, 1], F], np.full(ns + na + nf, z)])
    return np.array(out)
def yside(x, z): return float(wn(z)) * float(TAPER(x))
def nose(g, gl, hi=True):
    zl = np.r_[np.linspace(.975, 1.9, 13 if hi else 4), np.linspace(1.9, 3.05, 11 if hi else 3)[1:], np.linspace(3.05, CAR.ZG, 7 if hi else 3)[1:]]; a = np.linspace(0, math.pi / 2, 16 if hi else 6); zu = CAR.roof(a)[:, 1]; zu[-1] = CAR.ZT - 1e-4; zk = np.array([.37, .62, .80, .88, .935, .975]) if hi else np.array([.37, .975])
    for zs, x0, kw in ((zl, X0, dict(ns=20 if hi else 5, na=8 if hi else 3, nf=10 if hi else 3)), (zu, XR, dict(ns=8 if hi else 3, na=8 if hi else 3, nf=10 if hi else 3)), (zk, 9.68, dict(ns=9 if hi else 3, na=8 if hi else 3, nf=10 if hi else 3))):
        P = slices(zs, x0, **kw); g.new()
        for sg in (1, -1): g.grid(P * [1, sg, 1], 'tz_nose', ('from', (9.0, 0, 2.0)), None if False else np.stack([P[..., 0], P[..., 2]], -1))
    if not hi: return
    # the cab's roof over the ribs' end, lips of the skirt
    P = slices(zk, 9.68, ns=9)
    for sg in (1, -1):
        g.new(); q = P[0][:, :3]; k = np.abs(q[:, 1]) > .66; q = q[k]; g.grid(np.stack([q * [1, sg, 1], (q - [.02, .03, 0]) * [1, sg, 1] + [0, 0, .004]], 1), 'tz_red', (0, 0, -1)); g.new(); e = P[:, 0]; g.grid(np.stack([e * [1, sg, 1], e * [1, sg, 1] + [0, -sg * .035, 0]], 1), 'tr_dark', (-1, 0, 0)); g.new(); inn = P[:, :17] - [0, .035, 0]; toward(g, inn[::1] * [1, sg, 1], 'tr_dark', (9.6, 0, .7))
        # the angled inner cheeks of the skirt beside the coupler
        for zz0, zz1 in ((.37, 1.10),):
            z = np.linspace(zz0, zz1, 6); xf = np.minimum(XF(z), 10.815); A = np.stack([xf, np.full(6, sg * .672), z], -1); B = np.stack([xf - .13, np.full(6, sg * .545), z], -1); D_ = np.stack([np.full(6, 10.05), np.full(6, sg * .545), z], -1); g.new(); g.grid(np.stack([A, B], 1), 'tz_red', (.5, -sg, 0)); g.new(); g.grid(np.stack([B, D_], 1), 'tr_dark', (0, -sg, 0))
    # gangway doors: two leaves a finger proud, dark gaps, joint, hinges
    zz = np.linspace(1.118, 3.434, 9); g.new(); g.grid(np.stack([onf(np.full(9, y), zz, .0015) for y in (-.549, -.53, .53, .549)], 1), 'tr_joint', (1, 0, 0)); g.new(); g.grid(np.stack([onf(np.linspace(-.549, .549, 5), np.full(5, z), .0018) for z in (3.428, 3.445)], 1), 'tr_joint', (1, 0, 0))
    for sg in (1, -1):
        y = sg * np.array([.004, .010, .520, .532]); d = [.006, .016, .016, .006]; g.new(); g.grid(np.stack([onf(np.full(9, a_), zz, e) for a_, e in zip(y, d)], 1), 'tz_front', (1, 0, 0)); g.new(); g.grid(np.stack([onf(np.linspace(y[0], y[-1], 5), np.full(5, 1.118), e) for e in (.016, -.03)], 1), 'tz_front', (0, 0, -1)); g.new(); g.grid(np.stack([onf(np.linspace(y[0], y[-1], 5), np.full(5, 3.434), e) for e in (.016, 0.)], 1), 'tz_front', (0, 0, 1))
        for z in (1.30, 2.28, 3.24): c = onf(sg * .537, z, .012); g.new(); g.tube([c - [0, 0, .045], c + [0, 0, .045]], .009, 'tr_dark', 8)
        for z in np.linspace(1.35, 3.3, 7): c = onf(sg * .585, z, 0.); 
    g.new(); g.grid(np.stack([onf(np.full(9, y), zz, .0165 if abs(y) < .003 else .004) for y in (-.005, 0., .005)], 1), 'tr_joint', (1, 0, 0))
    # lamps in the crescent
    for sg in (1, -1):
        for yc, zc, r, rr in LAMPS: M = _on(sg * yc, zc); c = M[:3, 3]; n_ = M[:3, 2]; f = ('from', c - n_ * .1); g.new(); g.lathe([(rr, .0), (rr * .97, .012), (rr * .90, .015), (r * 1.10, .008), (r * 1.04, .002)], M, 'tr_house', 26, f); g.new(); g.lathe([(r * 1.04, .002), (r * .9, .010), (r * .55, .017), (0, .020)], M, 'tr_lamp_roff' if rr < .101 and zc > 1.7 else 'tr_lamp_off', 24, f)
    # bracket and wiper under each screen, number
    for sg in (1, -1):
        a_ = onf(sg * .87, 2.095); g.new(); g.box(a_[0] - .02, a_[0] + .055, sg * .87 - .115, sg * .87 + .115, 2.072, 2.118, 'tz_front', b=.008); [(g.new(), g.box(a_[0] + .02, a_[0] + .062, sg * .87 + e - .022, sg * .87 + e + .022, 2.062, 2.128, 'tr_dark', b=.005)) for e in (-.035, .06)]
        p0 = onf(sg * .90, 2.13, .045); p1 = onf(sg * 1.125, 2.62, .040); g.new(); g.tube([p0, (p0 + p1) / 2 + [.012, 0, 0], p1], .010, 'tr_rubber', 7); g.new(); g.tube([p0 + [0, -sg * .05, .0], (p0 + p1) / 2 + [.012, -sg * .045, 0], p1 + [0, -sg * .02, -.03]], .006, 'tr_rubber', 6); b0, b1 = onf(sg * 1.135, 2.24, .020), onf(sg * 1.115, 2.98, .020); g.new(); g.tube([b0, (b0 + b1) / 2, b1], .010, 'tr_rubber', 6)
    digits(g, '8019', .752, 1.955, .125)
    # cap: display, middle lamp, the two raised pods with their grilles
    Y = np.linspace(-.515, .515, 9); g.new(); g.grid(np.stack([onf(Y, np.full(9, z), .003) for z in (3.449, 3.505, 3.560)], 1), 'tr_gloss', (1, 0, 0)); g.new(); g.box(10.02, 10.345, -.125, .125, 3.578, 3.690, 'tz_cap', b=.022); g.new(); g.box(10.10, 10.352, -.092, .092, 3.594, 3.668, 'tr_house', b=.012); M = R.frame((10.3525, 0, 3.631), (0, 1, 0), (0, 0, 1), (1, 0, 0)); g.new(); g.lathe([(.033, .0), (.026, .005), (0, .008)], M, 'tr_lamp_off', 18, (1, 0, 0))
    for sg in (1, -1):
        O = np.array([(.563, 3.330), (.70, 3.340), (.855, 3.358), (.915, 3.430), (.80, 3.585), (.68, 3.625), (.563, 3.640)]); I = np.array([(.630, 3.388), (.71, 3.393), (.785, 3.402), (.812, 3.440), (.755, 3.535), (.69, 3.560), (.630, 3.572)]); n_ = np.array([.80, .36 * sg, .48]); n_ /= np.linalg.norm(n_); pt = lambda A, d: np.array([(xsurf(y, z), sg * y, z) for y, z in A]) + n_ * d; F_, B_, H_, T_ = pt(O, .040), pt(O, -.03), pt(I, .038), pt(I, .006); c_ = F_.mean(0) - n_ * .2
        g.new(); g.ring(B_, F_, 'tz_cap', ('from', c_)); g.new(); g.ring(F_, H_, 'tz_cap', n_); g.new(); toward(g, np.stack([np.r_[H_, H_[:1]], np.r_[T_, T_[:1]]], 1), 'tr_dark', T_.mean(0) + n_ * .02); g.new(); g.face(T_, 'tr_slot', n_)
        for q in np.linspace(.10, .90, 8): p_ = T_[0] * (1 - q) + T_[6] * q; p2 = (T_[2] * (1 - q) + T_[4] * q); g.new(); g.tube([p_ + n_ * .006, p2 + n_ * .006], .0042, 'tr_metal', 4, caps=False)
    side_things(g); hollow(g); cabin(g)
def _on(y, z):
    c = onf(y, z); n = onf(y, z, 1.) - c; u = np.cross([0, 0, 1.], n); u /= np.linalg.norm(u); return R.frame(c, u, np.cross(n, u), n)
SEG = dict(zip('0123456789', ('abcdef', 'bc', 'abged', 'abgcd', 'fgbc', 'afgcd', 'afgedc', 'abc', 'abcdefg', 'abcdfg')))
def digits(g, s, yc, zc, h, on=None, mat='tr_black'):
    """plain black figures on the front, read from outside"""
    w, t = h * .52, h * .17; on = on or (lambda y, z: onf(y, z, .0022)); x0 = yc - (len(s) * w * 1.32 - .32 * w) / 2
    for k, ch in enumerate(s):
        a = x0 + k * w * 1.32 - (w * .38 if ch == '1' else 0); q = dict(a=(0, w, h - t, h), d=(0, w, 0, t), g=(0, w, (h - t) / 2, (h + t) / 2), f=(0, t, h / 2, h), b=(w - t, w, h / 2, h), e=(0, t, 0, h / 2), c=(w - t, w, 0, h / 2)); 
        for n in SEG[ch]: u0, u1, v0, v1 = q[n]; g.new(); g.quad(*[tuple(on(np.array(a + u), np.array(zc - h / 2 + v))) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], mat, (1, 0, 0))
def side_things(g):
    """on the cab's side: thick rubber line of the cab door, its thin seams, the pane's frame, handle, small lamp"""
    S = lambda x, z, sg, d: np.stack([np.asarray(x, float), sg * (np.array([yside(a, b) for a, b in zip(np.asarray(x, float), np.asarray(z, float))]) + d), np.asarray(z, float)], -1)
    for sg in (1, -1):
        zz = np.linspace(.99, 3.17, 14); fr = 9.465 + .0 * zz; g.new(); g.grid(np.stack([S(fr + e, zz, sg, d) for e, d in ((-.014, .0008), (-.006, .007), (.006, .007), (.014, .0008))], 1), 'tr_rubber', (0, sg, 0))
        re = np.full(14, 8.56); g.new(); g.grid(np.stack([S(re + e, zz, sg, .0012) for e in (-.004, .004)], 1), 'tr_joint', (0, sg, 0)); xt = np.linspace(8.56, 9.465, 6); g.new(); g.grid(np.stack([S(xt, np.full(6, 3.17 + e), sg, .0014) for e in (-.006, .006)], 1), 'tr_rubber', (0, sg, 0)); g.new(); g.grid(np.stack([S(np.full(8, 8.18 + e), np.linspace(1.36, 3.34, 8), sg, .001) for e in (-.003, .003)], 1), 'tr_joint2', (0, sg, 0))
        y = yside(9.40, 1.60); g.new(); g.box(9.37, 9.43, *sorted((sg * (y - .01), sg * (y + .004))), 1.50, 1.66, 'tr_dark', b=.004); y = yside(10.05, 1.86); g.new(); g.box(10.035, 10.075, *sorted((sg * (y - .02), sg * (y + .012))), 1.80, 1.93, 'tr_dark', b=.006)
        for x, z, w, h in (((9.94, 2.61, .235, .018),) if sg > 0 else ()): y = yside(x, z); g.new(); g.quad(*[(x + a, sg * (yside(x + a, z + b) + .005), z + b) for a, b in ((-w, -h), (w, -h), (w, h), (-w, h))], 'tr_joint', (0, sg, 0))
        for z in (.80, .56): g.new(); g.box(8.90, 9.34, *sorted((sg * 1.08, sg * 1.30)), z - .012, z + .012, 'tr_under', b=.004); g.new(); g.box(8.90, 9.34, *sorted((sg * 1.298, sg * 1.312)), z - .014, z + .014, 'tr_metal', b=.003)
        for x in (8.89, 9.35): g.new(); g.box(x - .012, x + .012, *sorted((sg * 1.24, sg * 1.29)), .53, .96, 'tr_under', b=.004)
def hollow(g):
    """the open place under the doors: coupler, boxes, hoses"""
    q = lambda a, b, c, d, o: (g.new(), g.quad(a, b, c, d, 'tr_dark', o)); q((10.05, -.55, .55), (10.05, .55, .55), (10.05, .55, 1.12), (10.05, -.55, 1.12), (1, 0, 0)); q((10.05, -.55, 1.112), (10.76, -.55, 1.112), (10.76, .55, 1.112), (10.05, .55, 1.112), (0, 0, -1))
    g.new(); g.tube([(9.9, 0, .93), (10.55, 0, .93), (10.90, 0, .93)], .095, 'tr_under', 14); g.new(); g.box(10.84, 11.17, -.17, .17, .80, 1.06, 'tr_boxdark', b=.03); g.new(); g.box(11.05, 11.19, -.07, .03, .84, 1.02, 'tr_dark', b=.02); g.new(); g.box(11.05, 11.185, .06, .15, .86, 1.0, 'tr_dark', b=.02); g.new(); g.box(10.62, 10.98, -.25, .25, .60, .775, 'tr_under', b=.02); g.new(); g.box(10.975, 10.985, -.21, -.06, .625, .75, 'tr_under', b=.002); g.new(); g.box(10.975, 10.985, .04, .21, .625, .75, 'tr_under', b=.002)
    for y0, z0, y1, z1, r in ((.30, 1.06, .44, .52, .022), (.38, 1.05, .30, .56, .017), (-.32, 1.06, -.45, .50, .022), (-.40, 1.04, -.28, .55, .017), (.22, 1.08, .10, .70, .016)): g.new(); g.tube(R.arc_path([(10.35, y0, z0), (10.78, y0 * 1.05, z0 - .16), (10.72, y1, z1), (10.2, y1, z1 + .08)], .13, 4), r, 'tr_rubber', 7, caps=False)
    for y in (.40, -.40): g.new(); g.box(10.40, 10.70, y - .07, y + .07, .80, 1.05, 'tr_boxdark', b=.012); g.new(); g.box(10.70, 10.72, y - .05, y + .05, .84, 1.0, 'tr_metal', b=.004)
    O = [(-1.10, .52), (-1.02, .20), (-.55, .16), (.55, .16), (1.02, .20), (1.10, .52)]; g.new(); g.slab(O, -.02, .02, R.frame((10.12, 0, 0), (0, 1, 0), (0, 0, 1)), 'tr_skirt', b=(.005, .005))
def cabin(g):
    """what one sees through the cab's glass: pale lining, desk, seat, the box of the gangway between the two halves"""
    g.new(); g.quad((8.38, -1.28, 1.15), (8.38, 1.28, 1.15), (8.38, 1.24, 3.35), (8.38, -1.24, 3.35), 'tr_cabwall', (1, 0, 0), n=(3, 3)); xx = np.linspace(8.38, 10.42, 9); g.new(); g.grid(np.stack([np.stack([xx, sg * np.array([yside(x, 1.2) - .05 for x in xx]), np.full(9, 1.15)], -1) for sg in (-1, 1)], 1), 'tr_under', (0, 0, 1))
    zz = np.r_[np.linspace(1.15, 3.36, 9), 3.50]
    for sg in (1, -1):
        L = np.array([[(x - .04, sg * max(.55, ysurf(x, z) - .06), z) for z in zz] for x in xx]); g.new(); toward(g, L, 'CUT_lining', (9.4, 0, 2.2)); y = sg * .545; g.new(); g.quad((8.38, y, 1.15), (10.42, y, 1.15), (10.42, y, 3.40), (8.38, y, 3.40), 'tr_lining2', (0, sg, 0), n=(4, 4))
        a, b = sorted((sg * .55, sg * 1.20)); g.new(); g.box(9.92, 10.42, a, b, 1.62, 1.98, 'tr_desk', b=.03); g.new(); g.quad((9.92, a, 1.99), (10.40, a, 2.10), (10.40, b, 2.10), (9.92, b, 1.99), 'tr_desk', (-.2, 0, 1)); g.new(); g.box(10.18, 10.26, sg * .88 - .16, sg * .88 + .16, 2.06, 2.20, 'tr_gloss', b=.01)
    g.new(); toward(g, np.array([[(x - .06, q * max(.5, ysurf(x, 3.42) - .08), 3.40) for q in np.linspace(-1, 1, 5)] for x in xx]), 'tr_lining2', (9.4, 0, 2.)); g.new(); g.box(9.10, 9.52, -1.10, -.64, 1.60, 1.72, 'tr_seat', b=.04); g.new(); g.box(9.02, 9.14, -1.08, -.66, 1.70, 2.40, 'tr_seat', b=.05)


# ------------------------------------------------------------------ where which paint lies
def paint(kind):
    y, z, x = (lambda v: np.abs(v[..., 1])), (lambda v: v[..., 2]), (lambda v: v[..., 0])
    def go(V, U, M, G):
        c = lambda f, a, b, on: cut(V, U, M, G, f, on, a, b)
        if kind == 'DM':
            fr = lambda v, d: np.where(x(v) > 10.02, d, np.maximum(d, .05)); sd = lambda v, d: np.where((y(v) > .9) & (x(v) < 10.36), d, np.maximum(d, .05)); N = ['tz_nose']; line_ = lambda v: np.where(x(v) > XR + .0, 0, 0)
            V, U, M, G = c(lambda v: -fr(v, poly_sd(SCREEN, y(v), z(v), .018)), 'CUT_glass', 'tz_nose', N)
            # the frame round the screen: glass only inside it
            V, U, M, G = c(lambda v: -poly_sd(rect(.590, 1.145, 2.215, 3.110), y(v), z(v), .015), 'CUT_glass', 'tr_gloss', ['CUT_glass'])
            V, U, M, G = c(lambda v: -fr(v, poly_sd([(-1, .2), (.672, .2), (.672, 1.0), (.56, 1.114), (-1, 1.114)], y(v), z(v))), 'CUT', 'tz_nose', N)
            V, U, M, G = c(lambda v: -fr(v, poly_sd(CRES, y(v), z(v))), 'tz_lampb', 'tz_nose', N); V, U, M, G = c(lambda v: np.where(x(v) > 9.70, -poly_sd(CAP, y(v), np.minimum(z(v), 3.79)), -.05), 'tz_cap', 'tz_nose', N); V, U, M, G = c(lambda v: -fr(v, poly_sd(YELLOW, y(v), z(v))), 'tz_front', 'tz_nose', N)
            V, U, M, G = c(lambda v: np.where(v[..., 1] > .5, -sd(v, poly_sd(rect(9.69, 10.19, 2.035, 3.035), x(v), z(v), .03)), -.05), 'tr_gloss', 'tz_nose', N); V, U, M, G = c(lambda v: -sd(v, poly_sd(rect(8.85, 9.27, 1.69, 2.925), x(v), z(v), .11)), 'TMP', 'tz_nose', N); V, U, M, G = c(lambda v: -sd(v, poly_sd(rect(8.872, 9.248, 1.712, 2.903), x(v), z(v), .09)), 'tr_gloss', 'tr_rubber', ['TMP'])
            V, U, M, G = c(lambda v: z(v) - 3.425, 'tz_cant', 'tz_nose', N)
            V, U, M, G = c(lambda v: -poly_sd([(5.475, WB0), (7.945, WB0), (7.945, WB1), (5.475, WB1)], x(v), z(v), .11) if True else 0, 'tz_winband', 'tz_side', ['tz_side']); V, U, M, G = c(lambda v: np.where((x(v) < 5.8) & (x(v) > 5.47), np.minimum(z(v) - WB0, WB1 - z(v)), -.05), 'tz_winband', 'tz_side', ['tz_side'])
            for m in ('tz_nose', 'tz_side'):
                V, U, M, G = c(lambda v: x(v) - OR_(z(v)), 'tz_red', m, [m]); V, U, M, G = c(lambda v: x(v) - WO(z(v)), 'tz_orange', m, [m])
            M[M == 'tz_nose'] = 'tz_side'
            V, U, M, G = c(lambda v: .0135 - np.abs(poly_sd(CRES, y(v), z(v)) - .0) if False else -np.ones(v.shape[:2]), 'tr_joint', 'tz_red', ['tz_red'])
            V, U, M, G = c(lambda v: -np.where(x(v) > 9.0, np.minimum(poly_sd([(a, b) for a, b in SCREEN], y(v), z(v), .035), 9), 9) if False else np.where(x(v) > 10.2, .045 - poly_sd(rect(.54, 1.19, 2.17, 3.15), y(v), z(v), .03), -.05), 'CUT', 'CUT_lining', ['CUT_lining']); M[M == 'CUT_lining'] = 'tr_lining2'
        for a, b in BANDS[kind]: V, U, M, G = c(lambda v: np.minimum(np.minimum(x(v) - a, b - x(v)), np.minimum(z(v) - WB0, WB1 - z(v))), 'tz_winband', 'tz_side', ['tz_side'])
        V, U, M, G = c(lambda v: np.where(x(v) > 9.6, np.minimum(line(x(v)) - .026 - z(v), .962 - z(v)), -.05), 'tz_foot2', 'tz_side', ['tz_side']); V, U, M, G = c(lambda v: line(x(v)) - z(v), 'tz_line', 'tz_side', ['tz_side']); return c(lambda v: line(x(v)) - .026 - z(v), 'tz_foot', 'tz_line', ['tz_line'])
    return go


def body(kind, hi=True):
    g, gl = C.Skin(CAR), R.Geo(); CAR.sides(g, gl, kind, hi); 
    if kind == 'DM': K = dict(CAR.K['DM']); CAR.K['DM'] = dict(K, x1=XR); CAR.roofs(g, kind, hi); CAR.K['DM'] = K
    else: CAR.roofs(g, kind, hi)
    CAR.end(g, -CAR.XB, -1, hi)
    if kind == 'M': CAR.end(g, CAR.XB, 1, hi)
    else: nose(g, gl, hi)
    CAR.under(g, kind, hi); small(g, kind, hi); return CAR.finish(g, gl, paint(kind))
def small(g, kind, hi):
    if not hi: return
    for sg in (1, -1):          # orange lamp that shines while a door is open, and the small vent beside it
        for x, z, w, h, m in ((-2.72, 3.10, .045, .030, 'tr_amber'), (-.50, 2.95, .018, .040, 'tr_dark')): y = float(CAR.yo(z)); g.new(); g.box(x - w, x + w, *sorted((sg * (y - .01), sg * (y + .014))), z - h, z + h, m, b=.006)
        for d in CAR.K[kind]['doors']:          # rain strip over the doors
            y = float(CAR.yo(3.235)); g.new(); g.box(d - .86, d + .86, *sorted((sg * (y - .005), sg * (y + .012))), 3.228, 3.243, 'tr_joint', b=.003)
def doors(way): return CAR.leaves(way, (-4.72, 4.72))
def lamps(col):
    """w: the lit lamps and the display in front; r: the red ones at the rear"""
    g = R.Geo()
    for sg in (1, -1):
        for yc, zc, r, rr in ((LAMPS[1], LAMPS[2]) if col == 'w' else (LAMPS[0],)): M = _on(sg * yc, zc); n = M[:3, 2]; g.new(); g.lathe([(r * .92, .012), (r * .6, .0185), (0, .0225)], M, 'tr_lamp_' + col, 20, ('from', M[:3, 3] - n * .1))
    if col == 'w':
        M = R.frame((10.3545, 0, 3.631), (0, 1, 0), (0, 0, 1), (1, 0, 0)); g.new(); g.lathe([(.029, .004), (.018, .0085), (0, .011)], M, 'tr_lamp_w', 16, (1, 0, 0)); Y = np.linspace(.47, -.47, 9); P = np.stack([onf(Y, np.full(9, z), .0055) for z in (3.459, 3.505, 3.550)], 1); U = np.stack(np.meshgrid(np.linspace(0, 1, 9)[::-1], np.linspace(0, 1, 3), indexing='ij'), -1); g.new(); g.grid(P, 'tr_led', (1, 0, 0), U)
    return g
if __name__ == '__main__':
    for k in ('M', 'DM'): a, b = body(k); M = a[2]; print(k, len(a[0]), 'glass', len(b[0]), {m: int((M == m).sum()) for m in sorted(set(M))})
    print('doors', doors(1)[0].count(), 'wheelset', CAR.wheelset().count(), 'gangway', CAR.gangway().count(), 'lamps', lamps('w').count(), lamps('r').count())
