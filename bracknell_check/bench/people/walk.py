"""One whole step of walking (left heel to left heel) in 24 poses, for a person who is made with his arms held away from the body (job 42).
The feet lead: each stands still on the ground from heel to toe while the body goes over it, then swings forward; hips and knees follow from that, so nobody slides.  Every corner of the net hangs on one to four bones."""
import numpy as np
from kit import step, unit
POSES = 24
def ry(a): a = np.radians(a); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
def rz(a): a = np.radians(a); return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
def rx(a): a = np.radians(a); return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
def onto(a, b):
    """the shortest turn that brings direction a to direction b"""
    a, b = unit(np.asarray(a, float)), unit(np.asarray(b, float)); v = np.cross(a, b); c = a @ b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
BONES = ['hips', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'toesL', 'toesR']
# ---------------------------------------------------------------- what hangs on what
def weights(V, part, J, long=False, T=None):
    """how much each corner follows each bone -> (corners, bones).  long: a coat, which goes with the thighs"""
    W = np.zeros((len(V), len(BONES))); B = {b: i for i, b in enumerate(BONES)}; z = V[:, 2]; y = V[:, 1]; P = np.asarray(part); hz = J['hip'][2]
    def put(m, b, w): W[m, B[b]] += w if np.ndim(w) == 0 else w[m]
    m = np.isin(P, ['hair', 'glasses', 'eyeL', 'eyeR']); put(m, 'head', 1.); m = P == 'head'; t = step(z, J['neck'][2] - .01, J['neck'][2] + .07); put(m, 'head', t); put(m, 'chest', 1 - t)
    for n in 'LR':
        put(P == 'hand' + n, 'fore' + n, 1.); an, toe = J['an' + n], J['toe' + n]; d = unit((toe - an) * [1, 1, 0]); u = (V - an) @ d; t = step(u, ball(J)[0] - .012, ball(J)[0] + .014) * step(-z, -.075, -.050); m = P == 'shoe' + n; put(m, 'toes' + n, t); put(m, 'foot' + n, 1 - t)
    m = P == 'legs'; left = step(y, -.026, .026); pel = step(z, hz - .125, hz + .03)
    put(m, 'hips', pel)
    for n, s in (('L', left), ('R', 1 - left)): k = J['kn' + n][2]; a = J['an' + n][2]; sh = step(-z, -(k + .060), -(k - .060)); ft = step(-z, -(a + .045), -(a - .020)) * .25; put(m, 'thigh' + n, s * (1 - pel) * (1 - sh)); put(m, 'shin' + n, s * (1 - pel) * sh * (1 - ft)); put(m, 'foot' + n, s * (1 - pel) * sh * ft)
    m = P == 'top'; rest = np.ones(len(V))
    for n, s in (('L', 1), ('R', -1)):
        sh, el, wr = J['sh' + n], J['el' + n], J['wr' + n]; d = unit(el - sh); u = (V - sh) @ d; off = np.linalg.norm(V - sh - u[:, None] * d, axis=1); L = np.linalg.norm(el - sh); f = unit(wr - el); u2 = (V - el) @ f; off2 = np.linalg.norm(V - el - u2[:, None] * f, axis=1); near = np.maximum(step(-off, -.120, -.085) * (u < L + .03), step(-off2, -.12, -.085) * (u2 > -.04)); a = step(u, -.035, .085) * near * step(s * y, abs(sh[1]) - .075, abs(sh[1]) - .035); fo = step(u2, -.055, .055); put(m, 'arm' + n, a * (1 - fo)); put(m, 'fore' + n, a * fo); rest = rest - a
    rest = np.maximum(rest, 0); c = step(z, hz + .02, hz + .24); low = step(-z, -(hz + .045), -(hz - .115 if long else hz - .10)) * (.92 if long else .62); left = step(y, -.075, .075); put(m, 'chest', rest * c); put(m, 'hips', rest * (1 - c) * (1 - low)); put(m, 'thighL', rest * (1 - c) * low * left); put(m, 'thighR', rest * (1 - c) * low * (1 - left)); W /= np.maximum(W.sum(1, keepdims=True), 1e-9)
    if T is not None:          # neighbours share, so that nothing tears: only within the cloth of the top and of the trousers
        q, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); import scipy.sparse as sp; soft = np.isin(P, ['top', 'legs']); t = T[soft[T].all(1)]; e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); same = P[e[:, 0]] == P[e[:, 1]]; e = inv[e[same]]; M = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(len(q),) * 2).tocsr(); M.data[:] = 1; dg = np.maximum(np.asarray(M.sum(1)).ravel(), 1); w = np.zeros((len(q), len(BONES))); w[inv] = W; go = np.zeros(len(q), bool); go[inv[soft]] = True
        for _ in range(4): a = (M @ w) / dg[:, None]; w[go] = .5 * w[go] + .5 * a[go]
        W = np.where(soft[:, None], w[inv], W)
    return W / np.maximum(W.sum(1, keepdims=True), 1e-9)
# ---------------------------------------------------------------- how the bones lie
def ball(J):
    if 'foot' in J: return J['foot']['bx'], J['foot']['bz']
    f = J['an' + 'L'][2] / .0822; return .118 * f, .022 * f          # the ball of the foot: metres before the ankle, metres over the ground
PITCH = [(0, 19), (.045, 8), (.085, 0), (.36, 0), (.44, -9), (.52, -28), (.60, -54), (.645, -66), (.70, -58), (.78, -26), (.86, 2), (.93, 17), (1, 19)]          # the foot, degrees, toes up
def smooth(L, t):
    from scipy.interpolate import PchipInterpolator
    x, y = np.array(L).T; return float(PchipInterpolator(x, y)(t))
def foot(J, S, f):
    """where the ankle is, seen from the walking body, at the moment f of its own step (0: the heel comes down) -> x, z, degrees of the foot, degrees of the toes"""
    bx, bz = ball(J); ha = J['anL'][2]; hb = J['foot']['heel'] if 'foot' in J else -.0590 * ha / .0822; f = f % 1.; x0 = .245 * S
    def on(f):          # it stands: on the heel, flat, on the ball
        p = smooth(PITCH, f); a = np.radians(p); X = x0 - S * f; r = lambda x, z: (x * np.cos(a) - z * np.sin(a), x * np.sin(a) + z * np.cos(a))
        if p > 0: q = r(-hb, ha); return X + hb + q[0], q[1]
        q = r(-bx, ha - bz); return X + bx + q[0], bz + q[1]
    p = smooth(PITCH, f); up = .605
    if f <= up: x, z = on(f)
    else:
        e = 1e-3; A, A1 = np.array(on(up)), np.array(on(up - e)); C, C1 = np.array(on(0.)), np.array(on(e)); T = 1 - up; u = (f - up) / T; m0, m1 = (A - A1) / e * T, (C1 - C) / e * T; h = (2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u); x, z = h[0] * A + h[1] * m0 * [1, .55] + h[2] * C + h[3] * m1 * [1, .3]
        k = ha / .0822; z = smooth([(up, A[1]), (.66, A[1] + .040 * k), (.71, A[1] + .040 * k), (.78, .158 * k), (.86, .122 * k), (.94, .104 * k), (1.0001, C[1])], f); a = np.radians(p); b = np.radians(min(p, 0) * step(f, .615, .72)) if p < 0 else a          # b: the toes
        tip = bx * np.sin(a) + (bz - ha) * np.cos(a) + (J['foot']['tip'] - bx if 'foot' in J else .094 * k) * np.sin(b) - .9 * bz * np.cos(b); heel = hb * np.sin(a) - ha * np.cos(a); mid = bx * np.sin(a) - ha * np.cos(a); z = max(z, -min(tip, heel, mid) + .012 * np.sin(np.pi * u))          # nothing drags
    toes = min(p, 0) * (1 - step(f, .615, .72)) if .3 < f < .75 else 0.; return x, z, p, p - toes if toes else p
def turns(J, S, t):
    """how each bone is turned and where its joint is at the moment t (0 to 1)"""
    H = J['H']; f = H / 1.75; c = lambda q, k=1: np.cos(2 * np.pi * k * (t - q)); hz = J['hip'][2]; G, O = {}, {}; G['hips'] = rz(-5 * c(0)) @ rx(2.6 * c(.15)) @ ry(2.); F = {n: foot(J, S, t + o) for n, o in (('L', 0.), ('R', .5))}; side = {'L': 1, 'R': -1}; p = J['hip'] + [0, .016 * c(.30), 0]; L = {n: (np.linalg.norm(J['kn' + n] - J['hj' + n]), np.linalg.norm(J['an' + n] - J['kn' + n])) for n in 'LR'}; an = {n: np.array([F[n][0], side[n] * .062, F[n][1]]) for n in 'LR'}; off = {n: G['hips'] @ (J['hj' + n] - J['hip']) for n in 'LR'}
    top = hz - .024 * f + .015 * f * c(.30, 2)          # as high as he likes to go, but no higher than both legs reach
    for n in 'LR': d = p + off[n] - an[n]; far = sum(L[n]) * .9965; top = min(top, an[n][2] - off[n][2] + np.sqrt(max(far ** 2 - d[0] ** 2 - d[1] ** 2, .01)))
    p[2] = top; O['hips'] = p
    for n in 'LR':
        h = p + off[n]; a, b = L[n]; d = an[n] - h; l = min(np.linalg.norm(d), (a + b) * .9995); u = unit(d); k = (a * a - b * b + l * l) / (2 * l); q = np.sqrt(max(a * a - k * k, 0)); fw = unit(np.array([1., side[n] * .06, 0]) - u * (u @ np.array([1., side[n] * .06, 0]))); kn = h + u * k + fw * q; O['thigh' + n], O['shin' + n], O['foot' + n] = h, kn, an[n]
        G['thigh' + n] = onto(J['kn' + n] - J['hj' + n], kn - h); G['shin' + n] = onto(J['an' + n] - J['kn' + n], an[n] - kn); G['foot' + n] = ry(-F[n][2]); bp = J['an' + n] + unit((J['toe' + n] - J['an' + n]) * [1, 1, 0]) * ball(J)[0]; bp[2] = ball(J)[1]; O['toes' + n] = an[n] + G['foot' + n] @ (bp - J['an' + n]); G['toes' + n] = ry(-F[n][3])
    G['chest'] = rz(5.5 * c(0)) @ rx(-1.2 * c(.15)) @ ry(3.2); O['chest'] = O['hips'] + G['hips'] @ (J['spine'] * .16); neck = J['neck'] + [0, 0, .02]; O['head'] = O['chest'] + G['chest'] @ (neck - J['hip'] - J['spine'] * .16); G['head'] = rz(1.0 * c(0)) @ ry(1.)
    for n, o in (('L', 0.), ('R', .5)): k = np.cos(2 * np.pi * (t + o - .02)); arm = ry(-(1 - 19 * k)); G['arm' + n] = G['chest'] @ arm @ ease(J, n); G['fore' + n] = G['chest'] @ ry(-(10 - 27 * k + 4 * k * k)) @ ease(J, n); sh = J['sh' + n]; O['arm' + n] = O['chest'] + G['chest'] @ (sh - J['hip'] - J['spine'] * .16); O['fore' + n] = O['arm' + n] + G['arm' + n] @ (J['el' + n] - sh)
    return G, O
def ease(J, n): return rx((-1 if n == 'L' else 1) * J.get('up', 0.))          # the arms down from where they were made
def hang(J):
    """standing at ease"""
    G = {b: np.eye(3) for b in BONES}; O = pivots(J)
    for n in 'LR': G['arm' + n] = G['fore' + n] = ease(J, n); O['fore' + n] = J['sh' + n] + ease(J, n) @ (J['el' + n] - J['sh' + n])
    return G, O
def pivots(J):
    P = dict(hips=J['hip'], chest=J['hip'] + J['spine'] * .16, head=J['neck'] + [0, 0, .02], **{a + n: J[b + n] for n in 'LR' for a, b in (('arm', 'sh'), ('fore', 'el'), ('thigh', 'hj'), ('shin', 'kn'), ('foot', 'an'))})
    for n in 'LR': q = J['an' + n] + unit((J['toe' + n] - J['an' + n]) * [1, 1, 0]) * ball(J)[0]; q[2] = ball(J)[1]; P['toes' + n] = q
    return {k: np.array(v, float) for k, v in P.items()}
def put(V, N, W, J, G, O):
    """the corners and which way they look, moved with their bones"""
    p = pivots(J); out = np.zeros_like(V); nn = np.zeros_like(V)
    for i, b in enumerate(BONES): w = W[:, i:i + 1]; out += w * ((V - p[b]) @ G[b].T + O[b]); nn += w * (N @ G[b].T)
    return out, nn / np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]
def walk(V, N, W, J, S=None):
    """-> 24 sets of corners, metres of one whole step"""
    S = S or .775 * J['H']; out = []
    for i in range(POSES): G, O = turns(J, S, i / POSES); out.append(put(V, N, W, J, G, O)[0])
    return np.array(out), S
