"""The colours of skin, eyes, hair and cloth (job 42), worked out point by point; all of it drawn here, nothing from a photo.  Colours 0..1 as on a screen (sRGB); height in metres for the fine relief."""
import numpy as np
from kit import *
import face as FA
N1, N2 = Noise(11), Noise(23)
mix = lambda a, b, t: a + (np.asarray(b, float) - a) * np.clip(t, 0, 1)[:, None]
rgb = lambda c: np.array(c, float) / 255
def seg(Q, a, b): a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip((Q - a) @ d / (d @ d), 0, 1); return np.linalg.norm(Q - a - t[:, None] * d, axis=1), t
def lines(Q, L): return np.min([seg(Q, a, b)[0] for a, b in zip(L, L[1:])], 0)
def inside(Q, poly):
    """distance to the edge of a flat shape, positive inside"""
    import shapely
    p = shapely.Polygon(poly); q = shapely.points(Q); d = shapely.distance(p.boundary, q); return np.where(shapely.contains(p, q), d, -d)
def skin(k, P, N, M, hair_line=None):
    """head and neck.  P: points in the head's own frame, N: the way the skin looks there, M: marks from face.head -> colour, height, roughness"""
    g = lambda n: float(k['face'].get(n, 0.)); age = k.get('age', 0.); fem = k['sex'] == 'f'; base = rgb(k['skin']); V = M['V']; n = len(P); C = np.tile(base, (n, 1)); h = np.zeros(n); R = np.full(n, .56); free = np.zeros(n); front = step(P[:, 0], -.01, .025); Q = P[:, 1:]; ay = np.abs(P[:, 1]); y, z = P[:, 1], P[:, 2]; dark = base.mean() < .42
    red = base * ([1.02, .84, .82] if not dark else [1.10, .92, .88]); deep = base * ([.80, .68, .64] if not dark else [.66, .60, .58]); pale = np.minimum(base * [1.04, 1.045, 1.04], 1.)
    s = lambda c, r: near(P, c, r); near_ = lambda c, r: np.exp(-(((P - np.asarray(c, float)) / np.asarray(r, float)) ** 2).sum(1)); two_ = lambda c, r: near_(c, r) + near_((c[0], -c[1], c[2]), r)
    C = mix(C, pale, .5 * near_((.045, 0, .066), (.04, .045, .022)) * (1 - .5 * dark)); w = k.get('skin2', .5); C = mix(C, red, .55 * w * two_((.034, .046, -.006), (.03, .022, .020)) + .60 * w * near_((.074, 0, -.008), (.02, .014, .012)) + .35 * w * near_((.045, 0, -.088), (.03, .022, .012)) + .45 * w * two_((-.045, .080, .010), (.03, .02, .035)))
    C = C * (1 + (.030 * N1(P, .020) + .018 * N1(P, .006) + .012 * N2(P, .0022))[:, None] * [1, 1.15, 1.2]); C = mix(C, deep, .20 * step(-z, .10, .14) * front + .10 * step(-P[:, 0], .0, .05))          # under the chin, sides
    if age > .5: C = mix(C, base * [.86, .72, .62], .5 * (age - .4) * np.clip(N2(P, .009) - 1.25, 0, 1))          # spots of age
    h += .00012 * N2(P, .0016) + .00010 * N1(P, .0035) * (1 + age)
    # beard: shadow of shaved or short hair
    st = k.get('stubble', 0)
    if not fem: st = max(st, .10)
    if st:
        jaw = step(-(z + .30 * np.maximum(ay - .030, 0)), .012, .040) * step(-z, .0, .03) * step(P[:, 0], -.050, -.015) * step(z, -.125, -.098); up = np.exp(-((z + .0285) / .0085) ** 2) * (ay < .030) * step(P[:, 0], .03, .045); m = np.clip(jaw * (1 - .75 * two_((.045, .022, -.028), (.02, .010, .010))) + up, 0, 1); hc = rgb(k['brows']) * .55 + base * .25; C = mix(C, hc, st * m * np.clip(.42 + .34 * N2(P, .0010) + .16 * N1(P, .007), 0, 1)); h += .00015 * st * m * N2(P, .0011)
    # lips
    L = V[FA.LIP_OUT][:, 1:]; e = inside(Q, L); m = step(e, -.0009, .0012) * front; lip = rgb(k['lip']); C = mix(C, lip * (1 + .08 * N2(P * [1, 3.0, .6], .0024)[:, None]), m * (.85 if fem else .62)); R = np.where(m > .5, .42, R); C = mix(C, lip * .30, .92 * np.exp(-((z - M['line'](y)) / .00085) ** 2) * (ay < M['wide'] * 1.02) * front); free = np.maximum(free, .80 * np.exp(-((z - M['line'](y)) / .006) ** 2) * (ay < M['wide'] * 1.15) * front); C = mix(C, deep, .35 * two_((.040, M['wide'] * 1.02, V[FA.LIP_IN[10]][2] - .0005), (.02, .0035, .0028)))
    C = mix(C, deep, .28 * near_((.052, 0, V[17][2] - .0065), (.02, .012, .0035)))          # shadow below the lower lip
    al = 1 + .30 * g('nose_wide'); sub = V[2]; ns = np.min([np.linalg.norm((P - np.array([sub[0] + .0035, q * .0072 * al, sub[2] + .0014])) / [.0058, .0036 * al, .0036], axis=1) for q in (1, -1)], 0); C = mix(C, base * [.24, .13, .11], .92 * step(-ns, -1.15, -.80)); C = mix(C, deep, .40 * two_((V[129][0], abs(V[129][1]) + .0012, V[129][2] - .001), (.008, .0030, .0070)))          # nostrils, the groove round the wing of the nose
    # eyes
    for l in M['lid']:
        q = P - l['mid']; a = np.arctan2(q[:, 2], q[:, 1]); r = np.hypot(q[:, 1], q[:, 2]); e = np.interp(a, l['ang'], l['rad'], period=2 * np.pi) - r; close = (np.linalg.norm(q, axis=1) < .035) & (N[:, 0] > -.2); s_ = l['side']; up = q[:, 2] > 0; E = V[FA.EYE_L if s_ > 0 else FA.EYE_R]; upper, lower = E[:9, 1:], np.r_[E[8:], E[:1]][:, 1:]
        C = mix(C, deep * [1., .98, 1.02], close * (.34 + .16 * age) * np.exp(-((np.hypot(q[:, 1] / .0205, q[:, 2] / .0125)) ** 2) ** 1.4)); C = mix(C, deep * [1., .96, 1.06], close * (.16 + .30 * min(age, 1)) * np.exp(-(((q[:, 2] + .0125) / .0055) ** 2 + (q[:, 1] / .0165) ** 2)))
        m = close * step(e, -.0002, .0005); gz = l['ball'][1] + .0004 * s_, l['ball'][2] - .0002; d = np.hypot(P[:, 1] - gz[0], P[:, 2] - gz[1]); th = np.arctan2(P[:, 2] - gz[1], P[:, 1] - gz[0]); wh = np.array([.80, .775, .755]) - .05 * age * np.array([0, .35, .8]); w_ = np.tile(wh, (n, 1)); w_ = mix(w_, [.66, .42, .38], .55 * step(np.abs(q[:, 1]), .0095, .0145)); ir = rgb(k['iris']); fib = .80 + .30 * np.sin(th * 23 + 3 * np.sin(th * 7)) * .4 + .25 * step(-d, -.0050, -.0024); ic = np.clip(ir * fib[:, None] * 1.12, 0, 1); ic = mix(ic, ir * .28, step(d, .0046, .0058)); w_ = mix(w_, ic, step(-d, -.0061, -.0055)); w_ = mix(w_, [.012, .010, .010], step(-d, -.0027, -.0022)); w_ *= (1 - .52 * np.exp(-np.maximum(np.where(up, e, .02), 0) / .0019) - .12 * np.exp(-np.maximum(e, 0) / .0012))[:, None]; glint = np.exp(-((P[:, 1] - gz[0] - .0016) ** 2 + (P[:, 2] - gz[1] - .0019) ** 2) / .00078 ** 2); w_ = mix(w_, [.97, .98, 1.], .9 * glint); C = np.where((m > 0)[:, None], mix(C, w_, m), C); R = np.where(m > .5, .16, R); h = np.where(m > .5, 0, h); free = np.maximum(free, np.where(close, .92 * step(e, -.0016, .0002), 0))
        lu, ll = lines(Q, upper), lines(Q, lower); lash = rgb(k['brows']) * .35 if not (age > .9) else rgb(k['brows']) * .45; al_ = np.clip((s_ * y - s_ * E[8, 1]) / (s_ * E[0, 1] - s_ * E[8, 1]), -.2, 1.2); fade = np.interp(al_, [-.1, .06, .20, .45, 1.], [0, .10, .45, .85, 1.])          # the lashes begin beside the corner at the nose; there it is pink
        C = mix(C, np.minimum(base * [1.0, .74, .70], 1), close * .75 * np.exp(-(((s_ * y - s_ * E[8, 1] - .0016) / .0019) ** 2 + ((z - E[8, 2] - .0002) / .0015) ** 2)))
        C = mix(C, lash, close * fade * np.clip((.92 if fem else .68) * np.exp(-(lu / ((.00105 if fem else .00080) * (.55 + .45 * fade))) ** 2) * (1 - .25 * N2(P, .0012)) + (.36 if fem else .22) * np.exp(-(ll / .00060) ** 2), 0, 1))
        cr = lines(Q, upper + [0, .0048 + .001 * g('brow_high') - .0022 * max(g('fold'), 0)]); C = mix(C, deep * .92, close * .62 * np.exp(-(cr / .0008) ** 2) * (e < 0))
        if age > .3:
            c = E[0]; h -= .00022 * age * close * np.sum([np.exp(-(seg(Q, c[1:] + [s_ * .004, .0004 * f_], c[1:] + [s_ * (.0145), .0052 * f_])[0] / .0005) ** 2) for f_ in (-1.4, -.4, .7, 1.7)], 0); C = mix(C, deep, .25 * age * close * np.max([np.exp(-(seg(Q, c[1:] + [s_ * .004, .0004 * f_], c[1:] + [s_ * .0145, .0052 * f_])[0] / .0005) ** 2) for f_ in (-1.4, -.4, .7, 1.7)], 0))
            bag = lines(Q, lower - [0, .0072]); h -= .00030 * age * close * np.exp(-(bag / .0010) ** 2); C = mix(C, deep, .28 * age * close * np.exp(-(bag / .0009) ** 2))
        B = V[FA.BROW_L if s_ > 0 else FA.BROW_R][:, 1:]; thin = .70 if fem else 1.; mid = (B[:5] + B[5:][::-1] * 0 + B[[9, 8, 7, 6, 5]]) / 2; bl, t = np.min([seg(Q, u, v)[0] for u, v in zip(mid, mid[1:])], 0), (s_ * y - s_ * mid[0, 0]) / max(1e-3, abs(mid[-1, 0] - mid[0, 0])); thick = (.0046 * thin) * np.interp(t, [-.1, .15, .6, 1.05], [.75, 1., .85, .22]); fibre = .5 + .5 * N2(np.c_[y * s_ * .7 + z * .75, z * 2.6 - y * s_ * 1.6, P[:, 0] * .2], .0017); m = step(-bl / thick, -1.15, -.35) * step(t, -.10, .03) * step(-t, -1.10, -1.0) * (N[:, 0] > 0); C = mix(C, rgb(k['brows']), np.clip(m * (.55 + .55 * fibre), 0, .95)); h += .00025 * m * fibre
    # furrows
    if age > .05:
        a = min(age, 1.2); deepc = deep * .96
        for s_ in (1, -1):
            L_ = np.array([[s_ * .0195, -.0085], [s_ * .0255, -.0190], [s_ * .0300, -.0310], [s_ * .0315, -.0420]]); d = lines(Q, L_); v = front * np.exp(-(d / (.0011 + .0005 * a)) ** 2); C = mix(C, deepc, .34 * a * v); h -= .0007 * a * v
            if age > .6: L_ = np.array([[s_ * .0290, -.0500], [s_ * .0300, -.0600], [s_ * .0270, -.0690]]); v = front * np.exp(-(lines(Q, L_) / .0012) ** 2); C = mix(C, deepc, .30 * (a - .4) * v); h -= .0005 * a * v
        if age > .3:
            f_ = z - .0560 - .0045 * np.cos(y / .05 * np.pi) - .0012 * N1(P, .02); v = front * (np.abs(y) < .045) * step(z, .050, .056) * step(-z, -.083, -.076) * np.exp(-(((f_ / .0082 + .5) % 1 - .5) * .0082 / .00065) ** 2) * (.4 + .6 * np.clip(N1(P * [1, .5, 1], .014) + .5, 0, 1)); C = mix(C, deepc, .30 * (a - .15) * v); h -= .00055 * a * v; v = front * np.exp(-(np.minimum(seg(Q, (.0045, .036), (.0036, .048))[0], seg(Q, (-.0045, .036), (-.0038, .047))[0]) / .0006) ** 2); C = mix(C, deepc, .35 * (a - .15) * v); h -= .0005 * a * v
        nl = np.exp(-(((z + .128 + .25 * P[:, 0]) / .011 + .5) % 1 - .5) ** 2 / .004) * (z < -.105) * (P[:, 0] > -.07); C = mix(C, deepc, .18 * a * nl); h -= .0004 * a * nl
    if hair_line is not None:          # the roots: hair drawn on the skin up to its edge, thinner towards it
        ch, hh, rh = hair(k, P, N, M['crown']); q = N2(P * [.35, 1, .35], .0011); t = step(hair_line + .0016 * q, -.0050 if k['hair'][0] in ('short', 'crop', 'receding', 'fringe') else -.0040, .0050); t = np.clip(t * (.95 + .25 * N2(P, .0016)), 0, 1); C = mix(C, ch * .92, t); h = np.where(t > .5, hh, h); R = np.where(t > .5, .6, R)
    return np.clip(C, 0, 1), h, R, free
def hands(k, P, N, M):
    """in the hand's own frame and size"""
    base = rgb(k['skin']); n = len(P); dark = base.mean() < .42; red = base * ([1.03, .82, .80] if not dark else [1.05, .90, .86]); deep = base * ([.78, .64, .60] if not dark else [.55, .50, .50]); C = np.tile(base * (.985 if not dark else 1.), (n, 1)); old = k.get('age', 0); C = mix(C, red, .30 * np.clip(N1(P, .02) + .4, 0, 1)); h = .00012 * N2(P, .0015)
    if dark: C = mix(C, np.array([.66, .47, .40]), .75 * step(-N[:, 2], .1, .7) * (P[:, 2] < .0))
    for J in M['joints']:
        for i in (1, 2): d = np.linalg.norm(P - J[i], axis=1); back = N[:, 2] * 0 + 1; C = mix(C, red * .96, .55 * np.exp(-(d / .0085) ** 2)); a = unit(J[i + 1] - J[i - 1]); u = (P - J[i]) @ a; w = np.exp(-(d / .012) ** 2) * np.sum([np.exp(-((u - q) / .0006) ** 2) for q in (-.0024, 0, .0024)], 0); C = mix(C, deep, .30 * w); h -= .00025 * w
    if old > .5: v = np.exp(-(np.abs(N1(P * [.45, 1, .3], .010)) / .10) ** 2) * (N[:, 2] > .4) * (P[:, 0] < .09); h += .00045 * (old - .3) * v; C = mix(C, base * [.80, .80, .90], .22 * old * v); C = mix(C, base * [.80, .66, .56], .5 * np.clip(N2(P, .007) - 1.3, 0, 1))
    for c, d, u, r in M['nails']: q = P - c; a, b = q @ d, q @ np.cross(d, u); e = np.minimum(r * .92 - np.abs(b), .0062 - np.abs(a)) ; m = step(e, -.0002, .0006) * (q @ u > -.0035) * (N @ u > .1); C = mix(C, np.clip(base * [1.06, .98, .97] + .05, 0, 1) if not dark else np.array([.62, .46, .40]), .8 * m); C = mix(C, deep, .45 * np.exp(-(e / .0005) ** 2) * (q @ u > -.0035) * (N @ u > .0)); h = np.where(m > .5, .0001, h)
    return np.clip(C, 0, 1), h, np.full(n, .55)
def hair(k, P, N, crown):
    import hair as HA
    base = rgb(k['hair'][1]); n = len(P); kind = k['hair'][0]; a, d = HA.comb(P, crown); grey = base.max() - base.min() < .10 and base.mean() > .35
    if kind == 'crop': v = .5 + .5 * N2(P, .0022); C = base * (.55 + .75 * v)[:, None]; return np.clip(C, 0, 1), .0006 * N2(P, .0024), np.full(n, .75)
    s = np.c_[np.cos(a), np.sin(a), d * 1.2]; f = N1(np.c_[s[:, :2] * 34, d * 6.], 1.) * .45 + N2(np.c_[s[:, :2] * 85, d * 9.], 1.) * .55; lock = N1(np.c_[s[:, :2] * 7, d * 4.], 1.); C = base * (1 + .20 * f + .08 * lock)[:, None]
    if kind in ('tail', 'bun'): import hair as HA_; C = mix(C, rgb(k['skin']) * .70, .50 * np.exp(-((P[:, 1] - .012 - .004 * HA_.RND(P * [1, 0, 0], .03)) / .0011) ** 2) * step(P[:, 0], -.09, -.05) * (P[:, 2] > .06)); C *= (1 + .22 * lock)[:, None]
    if grey: C = mix(C, base * .62, np.clip(.6 * N2(np.c_[s[:, :2] * 40, d * 4.], 1.), 0, .6))
    else: C = mix(C, np.clip(base * [1.55, 1.42, 1.3] + .015, 0, 1), np.clip(.16 * lock + .20 * f, 0, .32))
    return np.clip(C, 0, 1), .0004 * f, np.full(n, .46)
def cloth(k, P, N, what, J, M):
    """top, trousers or shoes; P in the pose's own frame"""
    n = len(P); f = k['tall'] / 1.75
    if what == 'shoes': c = rgb(k['shoes']); C = np.tile(c, (n, 1)) * (1 + .05 * N1(P, .02))[:, None]; q = (P - M['an']) @ M['R'].T / M['f']; sole = step(-q[:, 2], .058, .062); white = c.mean() > .7; C = mix(C, np.array([.88, .87, .85]) if white else c * .35, sole); C = mix(C, c * .55, .6 * np.exp(-(np.abs(q[:, 2] + .058) / .002) ** 2)); lace = np.exp(-(((q[:, 0] - .02) / .016 + .5) % 1 - .5) ** 2 / .02) * (np.abs(q[:, 1]) < .016) * (q[:, 0] > .018) * (q[:, 0] < .095) * (N @ M['R'][2] > .3); C = mix(C, np.clip(c * (.6 if white else 1.5) + .04, 0, 1), .7 * lace); return np.clip(C, 0, 1), .0006 * lace, np.full(n, .5)
    kind, c = (k['top'][0], rgb(k['top'][1])) if what == 'top' else (k['legs'][0], rgb(k['legs'][1])); C = np.tile(c, (n, 1)); h = np.zeros(n); R = np.full(n, .88); st = J['spine']; fw = np.array([st[2], 0, -st[0]]); hx = J['hip']; u = (P - hx) @ st; w = (P - hx) @ fw; y = P[:, 1]
    arm = np.zeros(n, bool); ua = np.zeros(n); wrist = np.full(n, 9.)
    if what == 'top':
        for q in 'LR':
            sh, el, wr = J['sh' + q], J['el' + q], J['wr' + q]; d1, t1 = seg(P, sh, el); d2, t2 = seg(P, el, wr); on = (np.minimum(d1, d2) < .085) & (np.abs(y) > abs(sh[1]) - .015 if False else np.minimum(d1, d2) < .075) & ((t1 > .12) | (d2 < d1)); arm |= on; ua = np.where(on, np.where(d2 < d1, np.linalg.norm(el - sh) + t2 * np.linalg.norm(wr - el), t1 * np.linalg.norm(el - sh)), ua); wrist = np.where(on, (np.linalg.norm(el - sh) + np.linalg.norm(wr - el)) - ua, wrist)
        nk, ax = M['nk'], M['ax']; un, rn, ph = M['around'](P); un = un - M['lev'](ph); neck = rn - M['wide']
        long_ = np.where(arm, ua, u); across = np.where(arm, np.arctan2(N[:, 1], N[:, 2]) * .045, y + .4 * w)
        if kind in ('jumper', 'cardigan'): p = .0090; v = np.abs(((across / p + .5) % 1) - .5) * 2; s_ = np.abs((((long_ + .6 * p * v) / (p * .8)) % 1) - .5) * 2; h = .00055 * (1 - v ** 2) + .00025 * s_; C = C * (.90 + .11 * (1 - v ** 2) + .04 * s_)[:, None]
        elif kind in ('sweat', 'hoodie'): C = C * (1 + .035 * N2(P, .0016) + .03 * N1(P, .004))[:, None]; h = .0001 * N2(P, .0018); C = mix(C, np.array([.82, .82, .82]), .10 * np.clip(N2(P, .0011), 0, 1)) if kind == 'hoodie' else C
        elif kind == 'shirt': C = C * (1 + .02 * N2(P * [1, 1, 1], .0015))[:, None]; R[:] = .8
        elif kind == 'coat': C = C * (1 + .05 * N2(P, .0022) + .05 * N1(P, .005))[:, None]; h = .00015 * N2(P, .0022)
        elif kind == 'jacket': C = C * (1 + .02 * N2(P, .0018))[:, None]; R[:] = .7
        elif kind == 'puffer': C = C * (1 + .06 * N1(P, .02))[:, None]; R[:] = .42
        if kind in ('jumper', 'sweat', 'hoodie', 'cardigan'):          # ribbed cuffs, hem, neck band
            rib = (wrist < .058) | ((~arm) & (u < .015 + (.055 if J.get('sit') else -.03)) & (kind != 'hoodie')) & (what == 'top') | ((neck < .013) & (np.abs(un + .004) < .017)); t_ = np.where(arm, across, np.where((neck < .013) & (np.abs(un + .004) < .017), ph * .06, y + .4 * w)); v = np.abs(((t_ / .0056) % 1) - .5) * 2; C = np.where(rib[:, None], c * (.78 + .28 * v)[:, None], C); h = np.where(rib, .0011 * v, h); edge = np.exp(-((wrist - .058) / .0016) ** 2); C = mix(C, c * .6, .6 * edge)
        front = (N @ fw > .1) & ~arm
        if kind in ('shirt', 'cardigan', 'coat', 'jacket', 'puffer'):          # where it closes
            off = .0 if kind != 'coat' else .012; open_ = kind == 'cardigan'; v = np.exp(-((y - off - .014) / .0011) ** 2) * front * (neck > .004); C = mix(C, c * .45, .8 * v); h -= .0009 * v
            if kind == 'shirt': v = np.exp(-((y - off + .014) / .0008) ** 2) * front; C = mix(C, c * .72, .6 * v); h -= .0004 * v
            if kind in ('jacket', 'puffer'): v = (np.abs(y - off) < .0035) & front; C = np.where(v[:, None], np.array([.16, .16, .17]) + .35 * (np.abs(((u / .004) % 1) - .5) < .25)[:, None], C); R = np.where(v, .35, R)
            else: b_ = np.array([(.052 + i * .083) * f + .05 for i in range(6)]); d = np.min([np.hypot(u - q, y - off) for q in b_], 0); m = (d < .0055) & front; C = np.where(m[:, None], np.clip(c * 1.5 + .25, 0, 1) if kind == 'shirt' else np.array([.20, .15, .11]), C); C = mix(C, c * .5, .7 * np.exp(-((d - .0060) / .0007) ** 2) * front); h = np.where(m, .0010, h); R = np.where(m, .3, R)
        if 'flap' in M:          # the collar's edge
            f_ = M['flap'](P) / .0058; e_ = 4 * f_ * (1 - f_); C = mix(C, c * .50, .75 * np.clip(e_, 0, 1) * ~arm); f2 = M['flap'](P + .004 * N1(P * 0, 1.)[:, None]) if False else f_
        if kind in ('shirt', 'coat'): v = (((np.abs(ph) < .17) & (un > -.017) & (neck < .034)) | ((neck < .006) & (un > -.065) & (np.abs(ph) < .6))) & ~arm; C = np.where(v[:, None], c * .80, C); h = np.where(v, 0, h)          # between the two points of the collar
        if kind in ('cardigan', 'coat') and len(k['top']) > 2:          # what is worn below shows in the opening at the neck
            c2 = rgb(k['top'][2]); vee = ((N @ fw > -.1) | (un > -.024) | (neck < .006)) & (np.abs(ph) < 1.5) & ~arm & (un < .036) & (rn < .20); C = mix(C, c2 * (1 + .03 * N2(P, .002))[:, None], vee * step(.050 * step(un, -.165 if kind == 'cardigan' else -.110, -.02) - np.abs(y), -.0016, .0016)); d = np.abs(np.abs(y) - .050 * step(un, -.165 if kind == 'cardigan' else -.110, -.02)); C = mix(C, c * .45, .8 * np.exp(-(d / .0016) ** 2) * (N @ fw > 0) * (un < 0.01) * (un > -.16) * ~arm)
        if kind == 'hoodie':
            for s_ in (1, -1): d2 = np.abs(y - s_ * (.020 + .008 * np.clip((-.020 - un) / .13, 0, 1))); m = (d2 < .0026) & (un < -.012) & (un > -.150) & front; C = np.where(m[:, None], np.array([.90, .90, .90]) * .92, C); h = np.where(m, .0016, h); C = mix(C, c * .55, .7 * np.exp(-((d2 - .0036) / .0008) ** 2) * (un < -.012) * (un > -.150) * front)
    else:
        jean = kind == 'jeans'; wear_ = np.zeros(n)
        for q in 'LR': hj, kn, an = J['hj' + q], J['kn' + q], J['an' + q]; d1, t1 = seg(P, hj, kn); d2, t2 = seg(P, kn, an); o = unit(np.array([.3, 0, 1.])) if J.get('sit') else np.array([1., 0, 0]); wear_ = np.maximum(wear_, (N @ o > .3) * (np.exp(-((t1 - .55) / .30) ** 2) * (d1 < .11) * .7 + np.exp(-(np.linalg.norm(P - kn, axis=1) / .075) ** 2))); s_ = 1 if q == 'L' else -1; sd = np.exp(-((N[:, 0] if not J.get('sit') else N[:, 2]) / .035) ** 2) * (s_ * N[:, 1] > .5); C = mix(C, c * .55, .6 * sd); h -= .0004 * sd
        C = mix(C, np.clip(c * 1.55 + .06, 0, 1), (.38 if jean else .10) * wear_ * np.clip(.7 + .4 * N1(P, .02), 0, 1.2)); tw = N2(np.c_[P[:, 0] + P[:, 2], P[:, 1] - P[:, 2], P[:, 0]], .0013); C = C * (1 + (.09 if jean else .03) * tw)[:, None]; h += .00012 * tw
    return np.clip(C, 0, 1), h, R
