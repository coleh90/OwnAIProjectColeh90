"""The seam between old and new ground (stages r27route2, r27centre), on the PC, files only: a strip of road 1.5 cm under the surface along the outline of what was cut, so that no sky shows through a hair-wide gap; and the parts of upright kerb faces that were cut away although they stand outside the outline.  -> r27/<name>_seam.json {under: triangles, rest: {slot: triangles}}   Claude, 27 December 2026"""
import os, json, numpy as np
import w9_r27_pc as pc, w9_settle as st
def inside(P, rings):
    r = np.zeros(len(P), bool)
    for R in rings:
        R = np.asarray(R, float)[:, :2]; A, B = R, np.roll(R, -1, 0); x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool); w = (x >= R[:, 0].min()) & (x <= R[:, 0].max()) & (y >= R[:, 1].min()) & (y <= R[:, 1].max()); i = np.nonzero(w)[0]
        if not len(i): continue
        for k in range(0, len(A), 64):
            a, b = A[k:k + 64], B[k:k + 64]; m = (a[None, :, 1] > y[i, None]) != (b[None, :, 1] > y[i, None])
            with np.errstate(all='ignore'): c[i] ^= (m & (x[i, None] < (b[None, :, 0] - a[None, :, 0]) * (y[i, None] - a[None, :, 1]) / (b[None, :, 1] - a[None, :, 1]) + a[None, :, 0])).sum(1) % 2 == 1
        r ^= c
    return r
def clip(T, h, lo, hi):
    """the part of a triangle between two upright planes: h = its places along its own direction"""
    P = [(np.array(p, float), t) for p, t in zip(T, h)]
    for s, v in ((1, lo), (-1, hi)):
        O = []
        for j in range(len(P)):
            (p, t), (q, u) = P[j], P[(j + 1) % len(P)]; a, b = s * (t - v), s * (u - v)
            if a >= 0: O.append((p, t))
            if a * b < 0: k = a / (a - b); O.append((p + k * (q - p), t + k * (u - t)))
        P = O
        if len(P) < 3: return []
    P = [p for p, t in P]; return [[P[0].tolist(), P[j].tolist(), P[j + 1].tolist()] for j in range(1, len(P) - 1)]
def go(name, rings, dump, cut, new, wide=14.0, down=1.5, step=40.0):
    M = pc.near(dump); C = json.load(open(os.path.join(pc.R27, cut))); left = pc.left_over(M, C); F = np.concatenate([left, new]); lo, hi = F[:, :, 2].min() - 50, F[:, :, 2].max() + 50; under = []; ng = 0
    for R in rings:
        R = np.asarray(R, float)[:, :2]; Q = np.r_[R, R[:1]]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        if L[-1] < 60: continue
        s = np.linspace(0, L[-1], max(4, int(L[-1] / step)) + 1); X = np.c_[np.interp(s, L, Q[:, 0]), np.interp(s, L, Q[:, 1])]; d = np.roll(X[:-1], -1, 0) - np.roll(X[:-1], 1, 0); d = np.r_[d, d[:1]]; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; Z = []
        for o in (-wide - 6, -wide, 0, wide, wide + 6):
            P = X + n * o; Z.append(st.top(F, P, np.full(len(P), lo), np.full(len(P), hi)))
        Z = np.array(Z); z = np.where(np.isfinite(Z).any(0), np.nanmin(np.where(np.isfinite(Z), Z, np.inf), 0), np.nan); z = np.fmin(np.fmin(z, np.roll(z, 1)), np.roll(z, -1)) - down; a, b = X - n * wide, X + n * wide
        for i in range(len(X) - 1):
            if not (np.isfinite(z[i]) and np.isfinite(z[i + 1])) or abs(z[i] - z[i + 1]) > 40: continue
            q = [[a[i][0], a[i][1], z[i]], [a[i + 1][0], a[i + 1][1], z[i + 1]], [b[i + 1][0], b[i + 1][1], z[i + 1]], [b[i][0], b[i][1], z[i]]]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                e, f = np.subtract(t[1], t[0]), np.subtract(t[2], t[0]); under.append([list(map(float, p)) for p in (t if e[0] * f[1] - e[1] * f[0] > 0 else (t[0], t[2], t[1]))])
    rest = {}; m = 0.0
    for l, v in C.items():
        if 'SM_Walk' in l or l not in M: continue
        T = pc.tris(M[l]); whole = {int(k) for k, w in v['gone'].items() if not w}; j = np.nonzero(np.isin(T.i, np.array(sorted(whole), np.int64)))[0] if whole else []
        for i in j:
            p = T.p[i]; e, f = p[1] - p[0], p[2] - p[0]
            if abs(e[0] * f[1] - e[1] * f[0]) >= 10 or np.linalg.norm(np.cross(e, f)) < 40: continue          # flat ones were cut exactly
            D = p[:, None, :2] - p[None, :, :2]; k = np.hypot(D[..., 0], D[..., 1]); a_, b_ = np.unravel_index(k.argmax(), k.shape)
            if k[a_, b_] < 6: continue
            u = (p[b_, :2] - p[a_, :2]) / k[a_, b_]; h = (p[:, :2] - p[a_, :2]) @ u; t = np.arange(h.min() + 1, h.max(), 2.0)
            if len(t) < 2: continue
            o = ~inside(p[a_, :2] + t[:, None] * u, rings); g = np.nonzero(np.diff(np.r_[0, o.astype(int), 0]))[0].reshape(-1, 2)
            for x, y in g:
                if (y - x) * 2.0 < 4: continue
                for q in clip(p, h, h.min() if x == 0 else t[x] - 1.0, h.max() if y == len(t) else t[y - 1] + 1.0): rest.setdefault(str(T.names[T.k[i]]), []).append([q[0], q[2], q[1]]); m += (y - x) * .02
    json.dump(dict(under=np.round(under, 2).tolist() if under else [], rest={s: np.round(t, 2).tolist() for s, t in rest.items()}), open(os.path.join(pc.R27, name + '_seam.json'), 'w'), separators=(',', ':'))
    return '%s: strip %d faces | upright parts that stand outside: %s' % (name, len(under), {s: len(t) for s, t in rest.items()})
