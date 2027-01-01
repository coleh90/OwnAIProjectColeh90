"""Clothes round a pose (job 42): top, trousers, shoes as distances; the folds come from bending joints and from cloth that is pulled."""
import numpy as np
from kit import *
RND = Noise(42)
def ridge(x): return (1 - np.abs(np.clip(x, -1, 1))) ** 2
def along(P, a, b):
    """metres along the line from a to b, metres off it, the angle round it (0 = towards +z or forward)"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); q = P - a; u = q @ d; e = unit(np.cross(np.cross(d, (.3, .1, 1.)), d)); f = np.cross(d, e); v = q - u[:, None] * d; return u, np.linalg.norm(v, axis=1), np.arctan2(v @ f, v @ e)
def creases(P, a, m, b, inner, size, deep, seed, reach=.13):
    """folds round a bent joint m between the limbs a-m and m-b: close together on the inner side, running out to the outer one"""
    out = np.zeros(len(P))
    for s, (p, q) in enumerate(((m, a), (m, b))):
        u, r, th = along(P, p, q); d = unit(np.asarray(q, float) - p); i = unit(np.asarray(inner, float) - d * (np.asarray(inner, float) @ d)); v = (P - p) - u[:, None] * d; c = (v @ i) / np.maximum(np.linalg.norm(v, axis=1), 1e-6); n = RND(P + 3.1 * seed + s, .11); w = u / size + .55 * n + .35 * RND(P * [1, 1, 1] + 9.7 * seed, .05); f = ridge(((w + .5) % 1 - .5) * 2.3); out = np.maximum(out, f * np.exp(-np.maximum(u, 0) / reach) * (u > -.02) * (.25 + .75 * step(c, -.4, .7)) * (.6 + .4 * np.clip(RND(P - 5.3 * seed, .07), -1, 1)))
    return deep * out
def body_forms(B, p, J, loose, sleeve, k=.045):
    """trunk and arms of a dressed body"""
    H = p['tall']; f = H / 1.75; b = p['build']; hx, st = J['hip'], J['spine']; R = axes(np.cross((0, 1., 0), st) * 1.0, st); fw = R[0] if R[0][0] > 0 else -R[0]; E = np.array([fw, [0, 1., 0], st]); L = loose; sw = p['shoulder'] / .18; be = p.get('belly', 0); fem = p['sex'] == 'f'; bend = J.get('sit')
    tl = 1. if bend else 1.05; at = lambda u, w=0., y=0.: hx + st * u * f * (tl if u > .2 else 1.) + fw * w + np.array([0, y, 0])
    B.egg(at(.345, .010), (.112 * b + L, .150 * sw * (.5 + .5 * b) + L, .185 * f + L), k, E); B.egg(at(.245, .010 + .010 * be), ((.100 + .022 * be) * b + L, (.128 + .016 * be) * b + L, .15 * f), k, E); B.egg(at(.12, .012 + .026 * be), ((.104 + .038 * be) * b + L, (.142 + (.020 if fem else .006) + .022 * be) * b + L, .125 * f), k, E); B.egg(at(.02, -.010), (.118 * b + L, (.166 if fem else .158) * b + L, .115 * f), k, E)
    B.egg(at(.42, -.050 if bend else -.026), (.075 + L, .120 * sw + L, .11 * f), k, E)          # shoulder blades
    B.rod(J['shL'] + [0, -.035, -.006], J['shR'] + [0, .035, -.006], .056 * b ** .5 + L, .056 * b ** .5 + L, k)
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, wr = J['sh' + n], J['el' + n], J['wr' + n]; a = (.92 if fem else 1.04) * (.55 + .45 * b); B.rod(J['neck'] + [-.012, s * .030, .034], sh + ([-.006, -s * .02, .018] if bend else [-.008, -s * .030, .002]), .040 + L * .6, (.034 if bend else .031) + L * .6, k)
        B.egg(sh + [0, s * .004, -.012 if bend else -.020], (.056 * a + L, .050 * a + L, (.064 if bend else .052) * a + L), .03); ue = unit(el - sh); B.rod(sh, el, .056 * a + sleeve, .043 * a + sleeve, .035); B.rod(el, wr, .044 * a + sleeve, .031 * a + sleeve * 1.0, .02); B.egg(el + (wr - el) * .22, ((.047 if bend else .043) * a + sleeve,) * 3, .03)
    if fem and p.get('bust'):
        z = p['bust']; [B.egg(at(.345 - .006 * z, .092 + .012 * z, s * .070), (.050 + .010 * z + L * .5, .058 + .010 * z, .060 + .010 * z), .03, E) for s in (1, -1)]; B.rod(at(.345 - .006 * z, .096 + .012 * z, .066), at(.345 - .006 * z, .096 + .012 * z, -.066), .036 + .008 * z + L * .6, .036 + .008 * z + L * .6, .03)          # cloth goes straight across
    return at, fw, st, E
def top(p, J, h=.0036):
    kind = p['top'][0]; loose, sleeve = dict(jumper=(.012, .010), sweat=(.013, .013), hoodie=(.015, .015), shirt=(.009, .010), cardigan=(.012, .011), coat=(.020, .019), jacket=(.018, .018), puffer=(.034, .030))[kind]
    Q = np.array([J[n] for n in J if isinstance(J[n], np.ndarray) and J[n].shape == (3,) and n[:2] in ('hi', 'ch', 'ne', 'sh', 'el', 'wr')]); m = .19 + loose; lo, hi = Q.min(0) - [m, m, m], Q.max(0) + [m + .03, m, .17]; lim = .42 if not J.get('up') else max(abs(J['wrL'][1]), abs(J['wrR'][1])) + .09; lo[1] = max(lo[1], -lim); hi[1] = min(hi[1], lim); B = Field(lo, hi, h); at, fw, st, E = body_forms(B, p, J, loose, sleeve); f = p['tall'] / 1.75; seed = sum(map(ord, p['name'])) % 17; sit = J.get('sit'); nk = J['neck'] + np.array([.007, 0, 0]); ax = unit(J['eye'] + np.array([-.085, 0, -.05]) - nk)          # ax: up the neck
    # cloth that hangs and is pulled
    soft = dict(jumper=1., sweat=1.1, hoodie=1.15, shirt=1.0, cardigan=.9, coat=.8, jacket=1.0, puffer=.55)[kind]
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, wr = J['sh' + n], J['el' + n], J['wr' + n]; bi = unit(unit(sh - el) + unit(wr - el)); lo_, hi_ = np.minimum(np.minimum(sh, el), wr) - .10, np.maximum(np.maximum(sh, el), wr) + .10; B.push(lambda P: creases(P, sh, el, wr, bi, .030, (.0085 if sit else .0050) * soft, seed + (s > 0)), lo_, hi_)
        def arm(P):
            u, r, th = along(P, el, wr); L = np.linalg.norm(wr - el); w = u / .026 + .8 * RND(P + 4.4 * s, .08); near_ = np.exp(-((u - L * .90) / .055) ** 2); return .0055 * soft * ridge(((w + .5) % 1 - .5) * 2.2) * near_ * (.5 + .5 * np.clip(RND(P + 1.7, .05), -1, 1))          # pushed together above the cuff
        B.push(arm, lo_, hi_)
        def pit(P): v = P - (sh + np.array([.055, -s * .055, -.085])); d = unit(np.array([.10, -s * .55, -.62])); u = v @ d; c = v - u[:, None] * d; w = (c @ unit(np.cross(d, (1, 0, 0)))) / .034 + .6 * RND(P + 7.7, .10); return (.0070 if sit else .0014) * soft * ridge(((w + .5) % 1 - .5) * 2.0) * np.exp(-(np.linalg.norm(v, axis=1) / .13) ** 2)
        B.push(pit, sh - .22, sh + .16)
    def trunk(P): u = (P - J['hip']) @ st / f; y = P[:, 1]; w = u / (.040 if sit else .055) + .9 * RND(P + seed, .13) + 2.2 * np.abs(y); a = np.exp(-((u - (.13 if sit else .10)) / (.085 if sit else .07)) ** 2) * (1. if sit else .45); return soft * (.0085 * ridge(((w + .5) % 1 - .5) * 1.9) * a * (.45 + .55 * np.clip(RND(P * [1, 1, 1.5] - seed, .09) + .3, 0, 1)) + .0040 * RND.sum(P + 2.2 * seed, .12, 2))
    B.push(trunk)
    if kind == 'puffer':          # quilted: round pads between seams
        def pads(P):
            u = (P - J['hip']) @ st; out = .013 * np.sqrt(np.abs(np.sin(np.pi * u / .068))) - .009; d = B_d(P)
            for n in 'LR': el, sh, wr = J['el' + n], J['sh' + n], J['wr' + n]; a, ra, _ = along(P, sh, el); b, rb, _ = along(P, el, wr); la, lb = np.linalg.norm(el - sh), np.linalg.norm(wr - el); on = (ra < .105) & (a > .055) & (a < la + .02); out = np.where(on, .013 * np.sqrt(np.abs(np.sin(np.pi * a / (la / 5)))) - .009, out); on = (rb < .10) & (b > -.01); out = np.where(on, .012 * np.sqrt(np.abs(np.sin(np.pi * b / (lb / 4)))) - .009, out)
            return out + .0035 * RND.sum(P, .035, 2)
        B_d = lambda P: 0; B.push(pads)
    # cuffs, hem, neck
    for s, n in ((1, 'L'), (-1, 'R')):
        el, wr = J['el' + n], J['wr' + n]; d = unit(wr - el); c = wr + d * .004; m = .08
        if kind in ('jumper', 'sweat', 'hoodie', 'cardigan', 'jacket', 'puffer'): B.do(lambda P: np.maximum(limb(P, wr - d * .052, wr + d * .03, .033 + .008 * p['build'], .0315 + .007 * p['build']), 0 - 1.), wr - .1, wr + .1, lambda a, b, d=d, wr=wr: a)
        B.do(lambda P: (P - c) @ d, c - m, c + m, 'both', .004)
    if not sit:          # it hangs over the trousers
        b = p['build']; Lt = dict(jeans=.007, chinos=.012)[p['legs'][0]]; fem = p['sex'] == 'f'; W_ = max(.078 + .083 * (1.04 if fem else 1.0) * (.5 + .5 * b) + Lt, (.168 if fem else .156) * b + Lt) + dict(puffer=.018, coat=.014, jacket=.011).get(kind, .008); D_ = .114 * b + Lt + dict(puffer=.018, coat=.014, jacket=.011).get(kind, .008); low_ = -(.155 if kind == 'coat' else .050 if kind in ('puffer', 'jacket') else .065) * f
        def skirt(P): q = P - J['hip']; u = q @ st; x = q[:, 0] + .012 - .06 * np.maximum(-u, 0) * (kind == 'coat'); g = 1 + .10 * np.clip(-u / .1, 0, 2) * (kind == 'coat') - .40 * step(u, -.02, .125); e = (np.abs(x / (D_ * g)) ** 2.4 + np.abs(P[:, 1] / (W_ * g)) ** 2.4) ** (1 / 2.4); return np.maximum((e - 1) * D_, u - .13)
        B.do(skirt, None, None, 'join', .055); B.do(lambda P: low_ + .004 * RND(P * [1, 1, 0] + seed, .09) - ((P - J['hip']) @ st), None, None, 'both', .006)
        if kind in ('sweat', 'hoodie', 'jumper', 'puffer', 'jacket'): B.push(lambda P: -.0045 * np.exp(-(((P - J['hip']) @ st - low_ - .062) / .011) ** 2) * (np.abs(P[:, 1]) < W_ + .03))          # drawn in above the band
    else: B.do(lambda P: .015 - ((P - J['hip']) @ st) - .25 * np.maximum((P - J['hip']) @ fw, 0) * 0, None, None, 'both', .006)
    # the neck's hole and what stands round it.  lev: how high the edge lies round the neck, low in front (0), high behind
    wide = dict(jumper=.0600, sweat=.0600, hoodie=.0625, shirt=.0570, cardigan=.0640, coat=.0640, jacket=.0610, puffer=.0630)[kind] * (.93 if p['sex'] == 'f' else 1.03); wide += .006 * p['face'].get('neck', 0) * (p['face'].get('neck', 0) > 0); low = dict(cardigan=-.012, coat=-.012).get(kind, .006)
    nl = p.get('neckline')          # where a neck that is known begins and how thick it is there, from the front (0) to the back (pi): the collar follows it
    def around(P): q = P - nk; u = q @ ax; v = q - u[:, None] * ax; ph = np.arctan2(v[:, 1], v[:, 0]); r = np.hypot(v[:, 0] * .92, v[:, 1]); return u, r - np.interp(np.abs(ph), nl['a'], nl['add']) if nl else r, ph
    lev = lambda ph: np.interp(np.abs(ph), nl['a'], nl['lev']) + (low - .006) * (1 + np.cos(ph)) / 2 if nl else (low + .050) / 2 - (.050 - low) / 2 * np.cos(ph)
    def hole(P): u, r, ph = around(P); return np.minimum(np.maximum(r - wide, -(u + .06)), np.maximum(np.maximum(r - wide - .030, -(u - lev(ph) - .35 * np.maximum(r - wide, 0))), r - .11))
    B.do(hole, nk - .16, nk + .18, 'cut', .005); marks = dict(nk=nk, ax=ax, wide=wide, at=at, fw=fw, st=st, E=E, seed=seed, lev=lev, around=around)
    if kind in ('jumper', 'sweat', 'hoodie', 'cardigan'):          # a knitted band
        def band(P): u, r, ph = around(P); return np.hypot(r - wide - .003, (u - lev(ph) + .004) * .60) - .0080
        B.do(band, nk - .12, nk + .16, 'join', .004)
    if kind in ('jacket', 'puffer', 'coat'):          # a collar that stands
        hi_ = dict(jacket=.046, puffer=.058, coat=.022)[kind]; th = dict(jacket=.0042, puffer=.011, coat=.005)[kind]
        def stand(P): u, r, ph = around(P); w = u - lev(ph); a = np.abs(ph); g = np.abs(r - (wide + .004 + .16 * w)) - th; return np.maximum(np.maximum(np.maximum(g, w - hi_ + .012 * step(-a, -.7, 0.)), -w - .030), (.10 - a) * .06 if kind != 'coat' else (.45 - a) * .06)
        B.do(stand, nk - .13, nk + .18, 'join', .006)
    if kind in ('shirt', 'coat'):          # a collar that is folded down, with two points in front
        up_, W0, W1, a1 = dict(shirt=(.032, .030, .034, .46), coat=(.026, .046, .040, .55))[kind]
        def flap(P): u, r, ph = around(P); w = u - lev(ph); a = np.abs(ph); s = np.clip((up_ - w) / (up_ + .006), 0, 1.3); g = np.abs(r - (wide + .003 + .016 * s ** 1.5)) - .0032; return np.maximum(np.maximum(g * .85, np.maximum(w - up_, -.010 - w)), (.13 - a) * .06)
        B.do(flap, nk - .16, nk + .18, 'join', .003); B.do(lambda P: (lambda u, r, ph: np.maximum(np.abs(r - wide - .002) - .003, np.maximum(u - lev(ph) - up_, -(u - lev(ph)) - .02)))(*around(P)), nk - .13, nk + .18, 'join', .003)
        def lies(P):          # its lower half lies on the cloth, longest at the two points
            u, r, ph = around(P); a = np.abs(ph); s = np.maximum(r - wide, 0) + .75 * np.maximum(-(u - lev(ph)) - .004, 0); return .0058 * step(W0 + W1 * np.exp(-((a - a1) / .24) ** 2) - s, -.0016, .0016) * step(a - .13 - 2.2 * s, -.02, .02)
        B.push(lies, nk - .20, nk + .18); marks['flap'] = lies
    if kind == 'hoodie':          # the hood lies on the back and shoulders
        for s in (1, -1): B.rod(nk + [.060, s * .044, .000], nk + [-.005, s * .086, .040], .012, .023, .014); B.rod(nk + [-.005, s * .086, .040], nk + [-.085, s * .050, .052], .023, .034, .016)
        B.rod(nk + [-.085, .050, .052], nk + [-.085, -.050, .052], .034, .034, .02); B.egg(nk + [-.110, 0, .000], (.036, .088, .062), .03)
    return B, marks
def legs(p, J, h=.0040):
    H = p['tall']; f = H / 1.75; b = p['build']; fem = p['sex'] == 'f'; L = dict(jeans=.007, chinos=.012)[p['legs'][0]]; hx, st = J['hip'], J['spine']; sit = J.get('sit'); Q = np.array([J[n] for n in ('hip', 'knL', 'knR', 'anL', 'anR', 'hjL', 'hjR')]); lo, hi = Q.min(0) - .20, Q.max(0) + .20; lo[1], hi[1] = max(lo[1], -.40), min(hi[1], .40); B = Field(lo, hi, h); E = axes((1, 0, 0)); fw = np.array([1., 0, 0]); a = (1.04 if fem else 1.0) * (.5 + .5 * b); seed = sum(map(ord, p['name'])) % 13 + 20; be = p.get('belly', 0); spine = np.array([np.cross((0, 1., 0), st), [0, 1., 0], st])
    B.egg(hx + st * .02 + [-.012, 0, 0], (.112 * b + L, (.168 if fem else .156) * b + L, .115), .04, spine); B.egg(hx + st * .085 + [0 if sit else .022 * be * b, 0, 0], ((.100 + (.024 if sit else .010) * be) * b + L, (.146 + .02 * be) * b + L, .085), .04, spine)
    for s, n in ((1, 'L'), (-1, 'R')):
        hj, kn, an = J['hj' + n], J['kn' + n], J['an' + n]; d = unit(an - kn); calf = unit(np.cross(d, (0, 1., 0))); calf = calf if calf[0] < 0 else -calf
        if sit: B.rod(hj + [0, -s * .008, 0], kn, .083 * a + L, .054 * a + L, .035); B.egg(kn, (.054 * a + L,) * 3, .025); B.rod(kn, an - d * .02, .051 * a + L * 1.2, .040 * a + L * 1.6, .025)
        else: B.rod(hj + [0, -s * .008, 0], kn, .085 * a + L, .057 * a + L, .035); B.rod(kn, an - d * .02, .057 * a + L, .046 * a + L * 1.4, .02)          # cloth that hangs straight from the knee
        B.egg(kn + (an - kn) * .30 + calf * .012, (.050 * a + L, .050 * a + L, .085), .03, axes(np.cross(d, (0, 1., 0)), d)); bi = unit(unit(hj - kn) + unit(an - kn)) if sit else np.array([-1., 0, 0])
        lo_, hi_ = np.minimum(np.minimum(hj, kn), an) - .11, np.maximum(np.maximum(hj, kn), an) + .11; B.push(lambda P: creases(P, hj, kn, an, bi, .034, .0085 if sit else .0045, seed + s), lo_, hi_)
        if sit: B.push(lambda P: creases(P, hx + st * .3, hj, kn, unit((.6, 0, 1.)), .038, .0095, seed + 5 + s, .10), hj - .2, hj + .2)
        else: B.push(lambda P: .006 * ridge(((((P - hj) @ unit((.35, -s * .9, -.3))) / .036 + .7 * RND(P + 3 * s, .1) + .5) % 1 - .5) * 2.) * np.exp(-(np.linalg.norm(P - hj + [-.05, s * .03, .03], axis=1) / .10) ** 2), hj - .2, hj + .2)
        def ankle(P): u, r, th = along(P, an, kn); w = u / .030 + .9 * RND(P + 2.9 * s, .09); return .0080 * ridge(((w + .5) % 1 - .5) * 1.8) * np.exp(-np.maximum(u, 0) / .07) * (.5 + .5 * np.clip(RND(P - 2.2, .06) + .3, 0, 1))
        B.push(ankle, lo_, hi_); c = an + d * .012; B.do(lambda P: (P - c) @ d, c - .12, c + .12, 'both', .004)
    B.push(lambda P: .0030 * RND.sum(P + seed, .11, 2)); top_ = hx + st * (.050 if not sit else .115); B.do(lambda P: (P - top_) @ st, top_ - .3, top_ + .3, 'both', .004); return B, dict(seed=seed, top=top_)
def shoe(p, J, n, h=.0030):
    an, toe = J['an' + n], J['toe' + n]; x = unit(toe - an); lo, hi = np.minimum(an, toe) - .12, np.maximum(an, toe) + .13; B = Field(lo, hi, h); y = unit(np.cross((0, 0, 1.), x)); z = np.cross(x, y); R = np.array([x, y, z]); f = p['tall'] / 1.75 * (.96 if p['sex'] == 'f' else 1.03); at = lambda a, b, c: an + x * a * f + y * b * f + z * c * f; s = 1 if n == 'L' else -1
    B.rod(at(-.035, 0, -.038), at(.150, s * .004, -.052), .034, .030, .02); B.egg(at(.105, 0, -.045), (.095, .043, .034), .02, R); B.egg(at(.146, s * .002, -.045), (.060, .040, .031), .02, R); B.egg(at(-.030, 0, -.030), (.040, .033, .040), .02, R); B.rod(at(-.012, 0, -.03), at(.0, 0, .035), .040, .042, .03); sole = lambda P: _sole((P - an) @ R.T / f, s) * f; B.do(lambda P: -((P - an) @ z) - .072 * f, None, None, 'both', .004); B.do(sole, None, None, 'join', .003); return B, dict(R=R, an=an, f=f)
def _sole(q, s): c = np.clip((q[:, 0] + .062) / .275, 0, 1); w = np.interp(c, [0, .08, .25, .45, .7, .88, 1], [.018, .031, .034, .034, .045, .037, .014]); m = s * np.interp(c, [0, .4, .75, 1], [0, .002, .006, .002]); d = np.hypot(np.maximum(np.abs(q[:, 1] - m) - w + .006, 0), np.maximum(np.abs(q[:, 0] - .0755) - .135, 0)) - .006; return np.maximum(d, np.abs(q[:, 2] + .071) - .011)
