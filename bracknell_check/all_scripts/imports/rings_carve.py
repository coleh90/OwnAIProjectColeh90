"""rings_carve.py : cuts an area exactly out of triangles read from the map (numpy only).   Copy of raster, outside, area, turn, carve, shoelace, inside of next/int_rows/out/w9_r27_pc.py (its author: the rows helper), 27 December 2026; faster here: only faces whose box an outline really crosses are cut up, the others go or stay by their middle"""
import numpy as np
def raster(rings, x0, y0, nx, ny, c):
    """squares of c cm whose middle lies in one of the rings (even-odd for each ring), and squares that a ring's edge touches"""
    ins, edge = np.zeros((ny, nx), bool), np.zeros((ny, nx), bool)
    for r in rings:
        P = np.asarray(r, float)[:, :2]; Q = np.roll(P, -1, 0); one = np.zeros((ny, nx), bool)
        for j in range(max(0, int((P[:, 1].min() - y0) / c) - 1), min(ny, int((P[:, 1].max() - y0) / c) + 2)):
            y = y0 + (j + .5) * c; m = (P[:, 1] > y) != (Q[:, 1] > y)
            if m.any():
                x = np.sort(P[m, 0] + (y - P[m, 1]) / (Q[m, 1] - P[m, 1]) * (Q[m, 0] - P[m, 0]))
                for a, b in zip(x[::2], x[1::2]): one[j, max(0, int(np.ceil((a - x0) / c - .5))):max(0, int(np.floor((b - x0) / c - .5)) + 1)] = True
        ins |= one; L = np.hypot(*(Q - P).T); k = np.maximum(1, np.ceil(L / (c * .24))).astype(int); i = np.repeat(np.arange(len(P)), k + 1); s = (np.arange(len(i)) - np.repeat(np.r_[0, np.cumsum(k + 1)[:-1]], k + 1)) / k[i]; p = P[i] + s[:, None] * (Q - P)[i]; g = np.floor((p - [x0, y0]) / c).astype(int)
        for a in (-1, 0, 1):          # one square more all round: nobody who touches an edge may be missed
            for b in (-1, 0, 1): h = g + [a, b]; h = h[(h >= 0).all(1) & (h[:, 0] < nx) & (h[:, 1] < ny)]; edge[h[:, 1], h[:, 0]] = True
    return ins, edge
def outside(p, C, eps):
    """the parts of the convex shape p (k, 2) that lie outside the triangle C (3, 2; anticlockwise in its own numbers)"""
    rest = p; out = []
    for i in range(3):
        a, b = C[i], C[(i + 1) % 3]; n = np.array([a[1] - b[1], b[0] - a[0]]); d = (rest - a) @ n          # > 0: inside this edge
        q = np.roll(rest, -1, 0); e = np.roll(d, -1); I, O = [], []
        for j in range(len(rest)):
            if d[j] >= 0: I.append(rest[j])
            if d[j] <= 0: O.append(rest[j])
            if d[j] * e[j] < 0: x = rest[j] + d[j] / (d[j] - e[j]) * (q[j] - rest[j]); I.append(x); O.append(x)
        if len(O) > 2 and area(O) > eps: out.append(np.array(O))
        if len(I) < 3 or area(I) <= eps: return [p]          # they do not share anything
        rest = np.array(I)
    return out
def area(p): p = np.asarray(p); x, y = p[:, 0], p[:, 1]; return abs(float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())) / 2
def turn(t):          # the zones' triangles anticlockwise in their own numbers
    t = np.asarray(t, float).reshape(-1, 3, 2); a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; f = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] < 0; t[f] = t[f][:, ::-1]; return t[np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > 1e-3]
def carve(dump, rings, tri, take=None, eps=1.0, c=100.0):
    """dump: {piece: dict(asset, n, slots, num, mat, P)} of rings_pc.near(); rings and tri: the same area once as outlines, once in triangles (n x 6 numbers), cm;  take(label, slot) -> True where faces go
    -> {label: {asset, n, gone: {number: what stays as shares of the three corners}}} as cuts_r1.apply wants it.  Upright faces go whole when their middle lies inside"""
    Z = turn(tri); A = np.concatenate([np.asarray(r, float)[:, :2] for r in rings]); x0, y0 = np.floor(A.min(0) / c - 3) * c; nx, ny = (np.ceil((A.max(0) - [x0, y0]) / c) + 4).astype(int); ins, edge = raster(rings, x0, y0, nx, ny, c); S = np.zeros((ny + 1, nx + 1), np.int64); S[1:, 1:] = (ins | edge).cumsum(0).cumsum(1); Eg = np.zeros((ny + 1, nx + 1), np.int64); Eg[1:, 1:] = edge.cumsum(0).cumsum(1); zlo, zhi = Z.min(1), Z.max(1); out = {}; stat = [0, 0]; SEG = np.concatenate([np.concatenate([np.asarray(r, float)[:, :2], np.roll(np.asarray(r, float)[:, :2], -1, 0)], 1) for r in rings]); segs = grid(SEG, c)
    for l, v in dump.items():
        ok = [i for i, s in enumerate(v['slots']) if take is None or take(l, s)]; ok = np.isin(v['mat'], ok); num, P = v['num'][ok], v['P'][ok].astype(float)
        if not len(P): continue
        G = P[:, :, :2]; lo, hi = G.min(1), G.max(1); a = np.floor((lo - [x0, y0]) / c).astype(int); b = np.floor((hi - [x0, y0]) / c).astype(int); ok = (b[:, 0] >= 0) & (b[:, 1] >= 0) & (a[:, 0] < nx) & (a[:, 1] < ny); a, b = np.clip(a, 0, [nx - 1, ny - 1]), np.clip(b, 0, [nx - 1, ny - 1]); box = lambda M: M[b[:, 1] + 1, b[:, 0] + 1] - M[a[:, 1], b[:, 0] + 1] - M[b[:, 1] + 1, a[:, 0]] + M[a[:, 1], a[:, 0]]
        some = ok & (box(S) > 0); near = some & (box(Eg) > 0); full = some & ~near; m = G.mean(1); k = np.floor((m - [x0, y0]) / c).astype(int); k = np.clip(k, 0, [nx - 1, ny - 1]); full &= ins[k[:, 1], k[:, 0]]; g = {str(num[i]): [] for i in np.nonzero(full)[0]}
        e1, e2 = G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
        ni = np.nonzero(near)[0]; cross = touched(segs, lo[ni], hi[ni], c); quiet = ni[~cross]          # no outline runs through the box of these: whole in or whole out
        if len(quiet):
            for i in quiet[odd(SEG, m[quiet])]: g[str(num[i])] = []
        near = np.zeros(len(P), bool); near[ni[cross]] = True
        for i in np.nonzero(near)[0]:
            j = np.nonzero((zlo[:, 0] < hi[i, 0]) & (zhi[:, 0] > lo[i, 0]) & (zlo[:, 1] < hi[i, 1]) & (zhi[:, 1] > lo[i, 1]))[0] if abs(d[i]) > 1 else ()
            if abs(d[i]) < 10:          # upright, or a needle
                if inside(Z, zlo, zhi, m[i]): g[str(num[i])] = []
                continue
            L = [G[i]]
            for q in j:
                N = []
                for p in L: N += outside(p, Z[q], eps)
                L = N
                if not L: break
            left = sum(area(p) for p in L)
            if left > abs(d[i]) / 2 - 2 * eps: continue
            K = []
            for p in L:
                w = np.stack([((p[:, 0] - G[i, 0, 0]) * e2[i, 1] - (p[:, 1] - G[i, 0, 1]) * e2[i, 0]) / d[i], ((p[:, 1] - G[i, 0, 1]) * e1[i, 0] - (p[:, 0] - G[i, 0, 0]) * e1[i, 1]) / d[i]], 1); w = np.c_[1 - w.sum(1), w]
                w = w if shoelace(p) * d[i] > 0 else w[::-1]; K += [[[round(float(x), 6) for x in w[q]] for q in (0, r, r + 1)] for r in range(1, len(w) - 1)]
            g[str(num[i])] = K; stat[1] += 1
        if g: out[l] = dict(asset=v['asset'], n=v['n'], gone=g); stat[0] += len(g)
    return out, stat
def shoelace(p): x, y = p[:, 0], p[:, 1]; return float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
def inside(Z, zlo, zhi, p):
    j = np.nonzero((zlo <= p).all(1) & (zhi >= p).all(1))[0]
    for t in Z[j]:
        if all((t[(i + 1) % 3][0] - t[i][0]) * (p[1] - t[i][1]) - (t[(i + 1) % 3][1] - t[i][1]) * (p[0] - t[i][0]) >= -1e-6 for i in range(3)): return True
    return False
def grid(S, c):
    """{square: numbers of the outline pieces that touch it}"""
    L = np.hypot(S[:, 2] - S[:, 0], S[:, 3] - S[:, 1]); k = np.maximum(1, np.ceil(L / (c * .24))).astype(int); i = np.repeat(np.arange(len(S)), k + 1); t = (np.arange(len(i)) - np.repeat(np.r_[0, np.cumsum(k + 1)[:-1]], k + 1)) / k[i]; p = np.floor((S[i, :2] + t[:, None] * (S[i, 2:] - S[i, :2])) / c).astype(int); D = {}
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for x, y, n in np.unique(np.c_[p + [a, b], i], axis=0): D.setdefault((x, y), set()).add(n)
    return D, S
def touched(DS, lo, hi, c):
    """does an outline piece run through the box (with a hair's breadth round it)?"""
    D, S = DS; r = np.zeros(len(lo), bool); e = .02; a, b = np.floor(lo / c).astype(int), np.floor(hi / c).astype(int); no = ()
    for i in range(len(lo)):
        N = set()
        for x in range(a[i, 0], b[i, 0] + 1):
            for y in range(a[i, 1], b[i, 1] + 1): N.update(D.get((x, y), no))
        if not N: continue
        s = S[list(N)]; x0, y0, x1, y1 = lo[i, 0] - e, lo[i, 1] - e, hi[i, 0] + e, hi[i, 1] + e; s = s[(np.minimum(s[:, 0], s[:, 2]) <= x1) & (np.maximum(s[:, 0], s[:, 2]) >= x0) & (np.minimum(s[:, 1], s[:, 3]) <= y1) & (np.maximum(s[:, 1], s[:, 3]) >= y0)]
        if not len(s): continue
        nx, ny = s[:, 1] - s[:, 3], s[:, 2] - s[:, 0]; q = np.stack([(x - s[:, 0]) * nx + (y - s[:, 1]) * ny for x in (x0, x1) for y in (y0, y1)], 1); r[i] = bool(((q.min(1) <= 0) & (q.max(1) >= 0)).any())
    return r
def odd(S, P):
    """points inside an odd number of the outlines"""
    out = np.zeros(len(P), bool)
    for k in range(0, len(P), 4000):
        p = P[k:k + 4000]; m = (S[None, :, 1] > p[:, None, 1]) != (S[None, :, 3] > p[:, None, 1])
        with np.errstate(all='ignore'): x = S[None, :, 0] + (p[:, None, 1] - S[None, :, 1]) / (S[None, :, 3] - S[None, :, 1]) * (S[None, :, 2] - S[None, :, 0])
        out[k:k + 4000] = (m & (p[:, None, 0] < x)).sum(1) % 2 == 1
    return out
