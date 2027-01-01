"""Quick look-pictures with the ray tracer: every hit shows its colour times the baked light (as the material in Unreal will), plus direct sun, one mirror bounce on smooth things, tinted glass, a simple world outside.
shot(model, eye, target, ...) -> picture file.  model: dict(V, N, UV, M (names), L (baked), [glass: dict]) ; MAT: name -> dict(col, tex, size, rough, metal, glow, own, two)"""
import numpy as np, math, cv2
import r_core as R
WHITE = 1.0


def world(D, day):
    """what stands outside, seen in the direction D: sky, trees and houses far off, a green bank.  day 1 = noon, 0 = night"""
    z = D[:, 2]; az = np.arctan2(D[:, 1], D[:, 0]); up = np.clip(z, 0, 1)[:, None]; sky = np.array(R.lin(196, 214, 232)) * (1 - up) ** 3 + np.array(R.lin(92, 146, 206)) * (1 - (1 - up) ** 3); sky = sky * 1.25
    h1 = .055 + .03 * np.sin(az * 23) * np.sin(az * 7.3 + 1) + .02 * np.sin(az * 61 + 2) + .012 * np.sin(az * 137); h2 = .02 + .018 * np.sign(np.sin(az * 31)) * (np.sin(az * 31) ** 2 > .3); tr = np.array(R.lin(74, 92, 48)) * (.55 + .35 * np.sin(az * 90 + z * 160) ** 2)[:, None]; ho = np.where((np.sin(az * 31) > 0)[:, None], np.array(R.lin(158, 104, 78)), np.array(R.lin(196, 182, 160)))
    g = np.array(R.lin(96, 112, 58)) * (.8 + .2 * np.sin(az * 40 + z * 220))[:, None]; C = np.where((z < h1)[:, None], tr, sky); C = np.where((z < h2)[:, None], ho * .8, C); C = np.where((z < -.02)[:, None], g, C); n = np.array([.0035, .0045, .0075]) + np.clip(.04 - np.abs(z), 0, 1)[:, None] * np.array([.25, .16, .07]) * (np.sin(az * 53) > .93)[:, None] * 6; return C * day + n * (1 - day)
def tex(T, uv):
    h, w = T.shape[:2]; x = uv[:, 0] * w - .5; y = (1 - uv[:, 1]) * h - .5; x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = (x - x0)[:, None]; fy = (y - y0)[:, None]; g = lambda i, j: T[np.mod(j, h), np.mod(i, w)]
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy
class View:
    def __init__(s, model, MAT):
        s.m = model; s.S = R.Scene(model['V']); names = sorted(set(model['M'])); s.names = names; ix = {n: i for i, n in enumerate(names)}; s.mi = np.array([ix[n] for n in model['M']]); s.mat = [MAT.get(n) or MAT.get(n.split(':')[0]) or dict(col=(.8, 0, .8)) for n in names]; g = model.get('glass'); s.gl = R.Scene(g['V']) if g is not None and len(g['V']) else None; s.gm = np.array(g['tint'] if g is not None else []).reshape(-1, 3)
        for n, q in zip(names, s.mat):
            if MAT.get(n) is None and MAT.get(n.split(':')[0]) is None: print('no material for', n)
    def shade(s, O, D, lamp, day, sun, depth=0, own=.0):
        n = len(O); T, t, u, v = s.S.trace(O, D); C = np.zeros((n, 3)); miss = T < 0; m = s.m
        if miss.any(): C[miss] = world(D[miss], day['world'])
        h = np.nonzero(~miss)[0]
        if len(h):
            k = T[h]; b = np.stack([1 - u[h] - v[h], u[h], v[h]], 1)[:, :, None]; P = O[h] + D[h] * t[h][:, None]; N = (m['N'][k] * b).sum(1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; L = (m['L'][k] * b).sum(1); UV = (m['UV'][k] * b).sum(1); mi = s.mi[k]; A = np.zeros((len(h), 3)); glow = np.zeros(len(h)); gl = np.zeros(len(h)); met = np.zeros(len(h))
            for i in np.unique(mi):
                q = s.mat[i]; j = mi == i; c = np.array(q['col'], float)[None]
                if q.get('tex') is not None: sz = q.get('size') or (1., 1.); c = c * tex(q['tex'], UV[j] / np.array(sz, float))[:, :3]
                A[j] = c; glow[j] = q.get('glow', 0.); gl[j] = q.get('gloss', .04 if q.get('rough', .6) < .45 else 0.); met[j] = q.get('metal', 0.)
            bk = (N * D[h]).sum(1) > 0; N = np.where(bk[:, None], -N, N); W = np.array(day.get('tint', (1., 1., 1.)))
            E = A * (L[:, :1] * lamp * np.array([1., .965, .90]) + L[:, 1:2] * day['in'] * W + own); X = E * (1 - .45 * met[:, None])
            if sun is not None:
                sd = np.array(sun[0], float); sd /= np.linalg.norm(sd); c = (N * sd).sum(1); j = np.nonzero(c > 0)[0]
                if len(j): sh = s.S.shadow(P[j] + N[j] * .003, np.repeat(sd[None], len(j), 0)); X[j] += A[j] * (c[j] * ~sh)[:, None] * sun[1] * np.array([1., .95, .86]) * s.pane(P[j], np.repeat(sd[None], len(j), 0))
            if depth < 1:
                j = np.nonzero(gl > 0)[0]
                if len(j): r = D[h][j] - 2 * (D[h][j] * N[j]).sum(1, keepdims=True) * N[j]; f = gl[j] + (1 - gl[j]) * (1 - np.abs((D[h][j] * N[j]).sum(1))) ** 5 * .5; Q = s.shade(P[j] + N[j] * .002, r, lamp, day, None, depth + 1, own); X[j] += Q * f[:, None] * np.where(met[j][:, None] > .3, A[j] / A[j].max(1, keepdims=True).clip(1e-3), 1.)
            C[h] = np.where(glow[:, None] > 0, A * glow[:, None], X)
        if s.gl is not None: C = s.pane(O, D, t, C, lamp, day, depth)
        return C
    def pane(s, O, D, t=None, C=None, lamp=0, day=None, depth=0):
        """light through the glass on its way: tint, and for the eye a faint mirror image"""
        if s.gl is None: return np.ones((len(O), 3)) if C is None else C
        f = np.ones((len(O), 3)); o = O.copy(); left = np.full(len(O), 1e9) if t is None else t.astype(float).copy(); add = np.zeros((len(O), 3)); on = np.arange(len(O))
        for _ in range(4):
            T, a, u, v = s.gl.trace(o[on], D[on]); ok = (T >= 0) & (a < left[on]); on = on[ok]
            if not len(on): break
            T, a = T[ok], a[ok]; g = s.m['glass']; nn = g['N'][T].mean(1); cs = np.abs((nn * D[on]).sum(1)); fr = .04 + .96 * (1 - cs) ** 5
            if C is not None and depth < 1 and _ == 0: k = np.arange(len(on)); d = D[on]; nn = np.where(((nn * d).sum(1) > 0)[:, None], -nn, nn); r = d - 2 * (d * nn).sum(1, keepdims=True) * nn; add[on] += f[on] * s.shade(o[on] + d * a[:, None] + nn * .003, r, lamp, day, None, depth + 1) * fr[:, None]
            f[on] *= s.gm[T] * (1 - fr[:, None]); o[on] += D[on] * (a[:, None] + 1e-3); left[on] -= a + 1e-3
        return f if C is None else C * f + add
    def shot(s, f, eye, target, fov=70, size=(960, 540), spp=4, lamp=.6, day=None, sun=None, own=0., expo=1., roll=0.):
        day = day or dict(world=1., **{'in': .8}); W, H = size; eye = np.array(eye, float); d = np.array(target, float) - eye; d /= np.linalg.norm(d); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d); k = math.tan(math.radians(fov) / 2); q = int(round(math.sqrt(spp))); rng = np.random.default_rng(3); I = np.zeros((H, W, 3)); X, Y = np.meshgrid(np.arange(W), np.arange(H))
        for a in range(q):
            for b in range(q):
                x = ((X + (a + .5 + rng.uniform(-.3, .3, X.shape)) / q) / W * 2 - 1) * k; y = (1 - (Y + (b + .5 + rng.uniform(-.3, .3, X.shape)) / q) / H * 2) * k * H / W; D = d + x[..., None] * r + y[..., None] * u; D = D.reshape(-1, 3); D /= np.linalg.norm(D, axis=1, keepdims=True)
                for i in range(0, len(D), 200000): I.reshape(-1, 3)[i:i + 200000] += np.minimum(s.shade(np.repeat(eye[None], len(D[i:i + 200000]), 0), D[i:i + 200000], lamp, day, sun, 0, own), 12.)
        I = I / (q * q) * expo * .92; I = np.clip(I * (2.51 * I + .03) / (I * (2.43 * I + .59) + .14), 0, 1); cv2.imwrite(f, (R.srgb(I)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90]); return f
