"""The sums between near() and go() of w9_p27.py, in plain Python with numpy, on the PC (called by p27_stage.py; no Unreal, no cloud paths).   Claude, 27 December 2026, for Project Bracknell
prepare(name): reads p27\\site_<name>.json.gz, p27\\base_<name>.npy and near_a_p27_<name>.json (the map's real faces round the place), moves what is laid on the ground by the difference between the map's ground and the ground it was built on
(w9_settle.field), finds the faces of old houses, ground, lines and older models that go, and writes p27\\now_<name>.json.gz and p27\\cut_<name>.json.   Returns (lines for the log, problems).  With a problem nothing may be changed in the map.
carve(), outside(), raster() ... come from next/int_rows (w9_r27_pc.py)."""
import json, gzip, os, re, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); P27 = os.path.join(HERE, 'p27'); HERE in sys.path or sys.path.insert(0, HERE)
import w9_settle as st
GROUND = re.compile(r'SM_(Streets|Verges|Gardens|Paint)_'); WALK = re.compile(r'SM_Walk_'); _M = 1 << 20
OURS = ('T4_Site_', 'T4_In_', 'T4_R27_', 'T4_Islands_', 'T4_Opladen', 'T4_Bus_link', 'T4_Centre', 'T4_Stop', 'T4_Shelter', 'T4 ')
def site(n): return json.loads(gzip.open(os.path.join(P27, 'site_%s.json.gz' % n)).read())
def dump(n): return json.load(open(os.path.join(HERE, 'near_a_p27_%s.json' % n)))
def places(): return json.load(open(os.path.join(P27, 'places.json')))
def save(p, d, z=False):
    b = json.dumps(d, separators=(',', ':')).encode(); f = open(p + '.t', 'wb')
    if z:
        with gzip.GzipFile('', 'wb', 3, f, 0) as g: g.write(b)
    else: f.write(b)
    f.close(); os.replace(p + '.t', p)
# ---------------------------------------------------------------- shapes
def ring_in(P, R, m=0.0):
    """points (n, 2) in the outline R, or no more than m cm outside it"""
    R = np.asarray(R, float)[:, :2]; Q = np.roll(R, 1, 0); out = np.zeros(len(P), bool); lo, hi = R.min(0) - m, R.max(0) + m; w = np.nonzero(((P >= lo) & (P <= hi)).all(1))[0]
    for s in range(0, len(w), 20000):
        i = w[s:s + 20000]; x, y = P[i, 0][:, None], P[i, 1][:, None]; ax, ay, bx, by = Q[:, 0], Q[:, 1], R[:, 0], R[:, 1]
        with np.errstate(all='ignore'): c = (((ay > y) != (by > y)) & (x < (ax - bx) * (y - by) / (ay - by) + bx)).sum(1) % 2 == 1
        if m: dx, dy = bx - ax, by - ay; t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); c |= (np.hypot(ax + t * dx - x, ay + t * dy - y) < m).any(1)
        out[i] = c
    return out
def square(x, y): return 'E%06d_N%06d' % (int((488000 + x / 100) // 250) * 250, int((168000 - y / 100) // 250) * 250)
def rings_in(P, L, m=0.0):
    o = np.zeros(len(P), bool)
    for R in L: o |= ring_in(P, R, m)
    return o
class Corners:
    """is a point one of these corners (no farther than tol away)?"""
    def __init__(s, K, tol=.6): s.K = np.asarray(K, float).reshape(-1, 3); s.tol = tol; s.c = 2.0; k = s.key(np.floor(s.K / s.c)); o = np.argsort(k, kind='stable'); s.k, s.K = k[o], s.K[o]
    @staticmethod
    def key(q): q = q.astype(np.int64) + _M; return (q[:, 0] << 42) | (q[:, 1] << 21) | q[:, 2]
    def has(s, P):
        P = np.asarray(P, float).reshape(-1, 3); out = np.zeros(len(P), bool)
        if not len(s.K) or not len(P): return out
        for a in (-1, 1):
            for b in (-1, 1):
                for c in (-1, 1):
                    k = s.key(np.floor((P + np.array([a, b, c]) * s.tol) / s.c)); i = np.searchsorted(s.k, k)
                    for j in range(6): h = np.minimum(i + j, len(s.k) - 1); out |= (s.k[h] == k) & (np.abs(s.K[h] - P).max(1) <= s.tol)
        return out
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
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): h = g + [a, b]; h = h[(h >= 0).all(1) & (h[:, 0] < nx) & (h[:, 1] < ny)]; edge[h[:, 1], h[:, 0]] = True
    return ins, edge
def area(p): p = np.asarray(p); x, y = p[:, 0], p[:, 1]; return abs(float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())) / 2
def shoelace(p): x, y = p[:, 0], p[:, 1]; return float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
def area_(p):
    a = 0.0; x0, y0 = p[-1]
    for x, y in p: a += x0 * y - x * y0; x0, y0 = x, y
    return abs(a) / 2
def edges(C): return [(C[i][0], C[i][1], C[i][1] - C[(i + 1) % 3][1], C[(i + 1) % 3][0] - C[i][0]) for i in range(3)]          # of an anticlockwise triangle: inside is where (x - ax) nx + (y - ay) ny >= 0
def outside(p, C, eps):
    """the parts of the convex shape p [(x, y), ...] that lie outside the triangle with these three edges (plain numbers: ten times quicker than small arrays)"""
    rest = p; out = []
    for ax, ay, nx, ny in C:
        d = [(x - ax) * nx + (y - ay) * ny for x, y in rest]
        if min(d) >= 0: continue
        if max(d) <= 0: return [p]
        n = len(rest); I, O = [], []
        for j in range(n):
            a, q = d[j], rest[j]; k = j + 1 if j + 1 < n else 0; b = d[k]
            if a >= 0: I.append(q)
            if a <= 0: O.append(q)
            if a * b < 0: t = a / (a - b); r = rest[k]; x = (q[0] + t * (r[0] - q[0]), q[1] + t * (r[1] - q[1])); I.append(x); O.append(x)
        if len(O) > 2 and area_(O) > eps: out.append(O)
        if len(I) < 3 or area_(I) <= eps: return [p]
        rest = I
    return out
def turn(t):
    t = np.asarray(t, float).reshape(-1, 3, 2).copy(); a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; f = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0] < 0; t[f] = t[f][:, ::-1]; return t[np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) > 1e-3]
def in_tri(Z, zlo, zhi, p):
    for t in Z[np.nonzero((zlo <= p).all(1) & (zhi >= p).all(1))[0]]:
        if all((t[(i + 1) % 3][0] - t[i][0]) * (p[1] - t[i][1]) - (t[(i + 1) % 3][1] - t[i][1]) * (p[0] - t[i][0]) >= -1e-6 for i in range(3)): return True
    return False
def upright(P, Z, zlo, zhi, eps=0.5):
    """what stays of an upright triangle P (3, 3) outside the plan triangles Z, as shares of its corners;  None: it does not reach in, []: nothing stays"""
    xy = P[:, :2]; L = [np.hypot(*(xy[(i + 1) % 3] - xy[i])) for i in range(3)]; i = int(np.argmax(L)); a = xy[i]
    if L[i] < 1.0: return [] if in_tri(Z, zlo, zhi, xy.mean(0)) else None
    u = (xy[(i + 1) % 3] - a) / L[i]; s = (xy - a) @ u; s0, s1 = s.min(), s.max(); I = []; lo_, hi_ = xy.min(0), xy.max(0)
    for t in Z[np.nonzero((zlo <= hi_).all(1) & (zhi >= lo_).all(1))[0]]:
        lo, hi = s0, s1
        for k in range(3):
            n = np.array([t[k][1] - t[(k + 1) % 3][1], t[(k + 1) % 3][0] - t[k][0]]); f0, f1 = (a - t[k]) @ n, u @ n
            if abs(f1) < 1e-9:
                if f0 < 0: hi = lo - 1; break
            elif f1 > 0: lo = max(lo, -f0 / f1)
            else: hi = min(hi, -f0 / f1)
        if hi - lo > .01: I.append((lo, hi))
    O = []; x = s0
    for lo, hi in sorted(I):
        if lo - x > eps: O.append((x, lo))
        x = max(x, hi)
    if s1 - x > eps: O.append((x, s1))
    if not I or len(O) == 1 and O[0][1] - O[0][0] > s1 - s0 - eps: return None
    q = np.c_[s, P[:, 2]]; e1, e2 = q[1] - q[0], q[2] - q[0]; d = e1[0] * e2[1] - e1[1] * e2[0]; K = []
    if abs(d) < 1e-6: return []
    for lo, hi in O:
        p = list(q)
        for sg, at in ((1, lo), (-1, hi)):                   # clip to lo <= s <= hi
            r = []
            for j in range(len(p)):
                f, g = sg * (p[j][0] - at), sg * (p[(j + 1) % len(p)][0] - at)
                if f >= 0: r.append(p[j])
                if f * g < 0: r.append(p[j] + f / (f - g) * (p[(j + 1) % len(p)] - p[j]))
            p = r
            if len(p) < 3: break
        if len(p) < 3 or area(p) < eps: continue
        p = np.array(p) - q[0]; w1_, w2_ = (p[:, 0] * e2[1] - p[:, 1] * e2[0]) / d, (p[:, 1] * e1[0] - p[:, 0] * e1[1]) / d; w = np.stack([1 - w1_ - w2_, w1_, w2_], 1); K += [[[round(float(x_), 6) for x_ in w[k]] for k in (0, r_, r_ + 1)] for r_ in range(1, len(w) - 1)]
    return K
def carve(D, zone, take, eps=1.0, c=100.0):
    """D: the dump;  zone {'rings', 'tri'}: the same area once as outlines, once in triangles;  take(label, slot) -> True where faces go.   -> {label: {asset, n, gone: {number: what stays as shares of the three corners}}} as cuts_r1.apply wants it.  Upright faces are cut along the plan as well"""
    rings, tri = zone['rings'], zone['tri']
    if not rings or not tri: return {}
    Z = turn(tri); ZE = [edges(q) for q in Z.tolist()]; A = np.concatenate([np.asarray(r, float)[:, :2] for r in rings]); x0, y0 = np.floor(A.min(0) / c - 3) * c; nx, ny = (np.ceil((A.max(0) - [x0, y0]) / c) + 4).astype(int); ins, edge = raster(rings, x0, y0, nx, ny, c); S = np.zeros((ny + 1, nx + 1), np.int64); S[1:, 1:] = (ins | edge).cumsum(0).cumsum(1); Eg = np.zeros((ny + 1, nx + 1), np.int64); Eg[1:, 1:] = edge.cumsum(0).cumsum(1); zlo, zhi = Z.min(1), Z.max(1); out = {}
    for l, v in D.items():
        if l[:1] == '_' or not v.get('tris'): continue
        T = [q for q in v['tris'] if take(l, str(q[1]))]
        if not T: continue
        P = np.array([q[2] for q in T], float); G = P[:, :, :2]; lo, hi = G.min(1), G.max(1); a = np.floor((lo - [x0, y0]) / c).astype(int); b = np.floor((hi - [x0, y0]) / c).astype(int); ok = (b[:, 0] >= 0) & (b[:, 1] >= 0) & (a[:, 0] < nx) & (a[:, 1] < ny); a, b = np.clip(a, 0, [nx - 1, ny - 1]), np.clip(b, 0, [nx - 1, ny - 1]); box = lambda M: M[b[:, 1] + 1, b[:, 0] + 1] - M[a[:, 1], b[:, 0] + 1] - M[b[:, 1] + 1, a[:, 0]] + M[a[:, 1], a[:, 0]]
        some = ok & (box(S) > 0); near = some & (box(Eg) > 0); full = some & ~near; m = G.mean(1); k = np.clip(np.floor((m - [x0, y0]) / c).astype(int), 0, [nx - 1, ny - 1]); full &= ins[k[:, 1], k[:, 0]]; g = {str(T[i][0]): [] for i in np.nonzero(full)[0]}
        e1, e2 = G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
        for i in np.nonzero(near)[0]:
            if abs(d[i]) < 10:
                r = upright(P[i], Z, zlo, zhi)
                if r is not None: g[str(T[i][0])] = r
                continue
            L = [[tuple(q) for q in G[i].tolist()]]
            for q in np.nonzero((zlo[:, 0] < hi[i, 0]) & (zhi[:, 0] > lo[i, 0]) & (zlo[:, 1] < hi[i, 1]) & (zhi[:, 1] > lo[i, 1]))[0]:
                N = []; e_ = ZE[q]
                for p in L: N += outside(p, e_, eps)
                L = N
                if not L: break
            left = sum(area_(p) for p in L)
            if left > abs(d[i]) / 2 - 2 * eps: continue
            K = []
            for p in L:
                p = np.array(p)
                w = np.stack([((p[:, 0] - G[i, 0, 0]) * e2[i, 1] - (p[:, 1] - G[i, 0, 1]) * e2[i, 0]) / d[i], ((p[:, 1] - G[i, 0, 1]) * e1[i, 0] - (p[:, 0] - G[i, 0, 0]) * e1[i, 1]) / d[i]], 1); w = np.c_[1 - w.sum(1), w]; w = w if shoelace(p) * d[i] > 0 else w[::-1]; K += [[[round(float(x), 6) for x in w[q]] for q in (0, r, r + 1)] for r in range(1, len(w) - 1)]
            g[str(T[i][0])] = K
        if g: out[l] = dict(asset=v['asset'], n=v['n'], gone=g)
    return out
def join(*D):
    """several cut lists into one: gone altogether wins"""
    R = {}
    for d in D:
        for l, v in d.items():
            g = R.setdefault(l, dict(asset=v['asset'], n=v['n'], gone={}))['gone']
            for i, w in v['gone'].items(): g[i] = [] if not w or (i in g and not g[i]) else w if i not in g else min(w, g[i], key=len)
    return R
# ---------------------------------------------------------------- what goes
def faces(v): return np.array([q[2] for q in v['tris']], float).reshape(-1, 3, 3)
def m2(T): return float(np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1).sum()) / 2e4
def old_houses(D, H, keep, say, bad, first):
    """old houses that stand under a new one go whole: all faces whose three corners lie in the house's own plan (+ 25 cm), but not those of the neighbours (keep: their corners);
    then what still hangs on the same shell (faces that share corners) when more than half of the shell has gone and it reaches no more than 1.2 m further out: eaves, gutters, a wall drawn a little longer in the map"""
    out = {}; K = Corners(keep, 1.0); R = [r for h in H for r in h['rings']]; got = np.zeros(len(H)); more_ = [0, 0.]
    for l, v in D.items():
        if 'SM_Houses' not in l or not v.get('tris'): continue
        T = faces(v); P = T.reshape(-1, 3); go = np.zeros(len(T), bool); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2e4; soft = np.array([str(q[1]).startswith(('g_', 'sm_gravel', 'sm_kerb', 'sm_earth', 'sm_grave')) for q in v['tris']])          # lawns and paths that a hand-made model keeps among its houses
        for i, h in enumerate(H): w = rings_in(P[:, :2], h['rings'], 25.0).reshape(-1, 3).all(1) & ~soft; got[i] += a[w].sum(); go |= w
        kept = K.has(P).reshape(-1, 3).all(1) if len(keep) else np.zeros(len(T), bool); go &= ~kept
        if go.any():
            F = np.unique(np.round(P).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1, 3); C = np.unique(st.joined(F, F.max() + 1)[F[:, 0]], return_inverse=True)[1]; tot, g = np.bincount(C, a + 1e-9), np.bincount(C, a * go, C.max() + 1); w = ~go & ~kept & ~soft & (g[C] > .5 * tot[C])
            if w.any(): j = np.nonzero(w)[0]; j = j[rings_in(T[j].reshape(-1, 3)[:, :2], R, 120.0).reshape(-1, 3).all(1)]; go[j] = True; more_[0] += len(j); more_[1] += a[j].sum()
            out[l] = dict(asset=v['asset'], n=v['n'], gone={str(v['tris'][i][0]): [] for i in np.nonzero(go)[0]})
    for h, g in zip(H, got):
        say.append('old house %s: %.0f m2 of faces go (%.0f in the cloud)' % (h['id'], g, h['m2']))
        if g < .35 * h['m2'] and first:          # not there: is its mesh loaded at all?  (if it is, the map has another house or none, and the look at the new walls below decides)
            c = np.concatenate([np.asarray(r, float) for r in h['rings']]); c = (c.min(0) + c.max(0)) / 2; q = square(c[0], c[1])
            if not any('SM_Houses' in l and l.endswith(q) for l in D): bad.append('the houses of the square %s are not loaded, old house %s cannot be cut' % (q, h['id']))
            else: say.append('   %s is not in the map as the cloud has it' % h['id'])
    if more_[0]: say.append('hanging on the same shells and a little further out: %d faces, %.1f m2, go too' % tuple(more_))
    return out
def by_rows(D, L):
    """old paint whose middle lies in the rows {number of the 25 cm strip: [[x0, x1], ...]}"""
    R = {int(k): v for k, v in L['rows'].items()}; out = {}
    for l, v in D.items():
        if 'SM_Paint' not in l: continue
        g = {}
        for i, k, p in v['tris']:
            x, y = sum(q[0] for q in p) / 3, sum(q[1] for q in p) / 3
            if str(k).startswith(('g_line', 'st_line')) and any(a <= x <= c for a, c in R.get(int(y // 25), ())): g[str(i)] = []
        if g: out[l] = dict(asset=v['asset'], n=v['n'], gone=g)
    return out
def named(D, r):
    """the pieces of the map that a row of `_old` means: the label itself; or labels that begin with it (prefix); or, where the map cut or numbered a long name in another way, the one with a tail like _and_, _001, 1 or with the same number of faces"""
    q = r['label']
    if r.get('prefix'): return [l for l in D if l.startswith(q)]
    if q in D: return [q]
    return [l for l in D if (l.startswith(q) and (r.get('all') and r.get('faces') == D[l]['n'] or re.fullmatch(r'(_and_?)?(_*\d{1,3})?', l[len(q):])) or len(l) >= 60 and q.startswith(l))]
def older(D, rows, say, bad, first):
    """faces of older hand-made models: all of a mesh, those with all three corners in a list, or those whose middle lies in a box"""
    out = {}; want_ = got_ = 0; none = []
    for r in rows:
        if not r['label'].startswith('T4'): continue          # single things of the map: w9_p27.old_actors()
        n = 0; C = Corners(r['pts']) if r.get('pts') else None; L = named(D, r)
        for l in L:
            v = D[l]
            if not v.get('tris'): continue
            T = faces(v)
            if r.get('all') and (C is None or r.get('faces') == v['n'] or l == r['label']): w = np.ones(len(T), bool)
            elif C is not None: w = C.has(T.reshape(-1, 3)).reshape(-1, 3).all(1)
            else:
                c = T.mean(1); w = np.zeros(len(T), bool)
                for b in r.get('boxes') or (): z = b.get('z') or (-1e9, 1e9); w |= ring_in(c[:, :2], b['poly']) & (c[:, 2] > z[0]) & (c[:, 2] < z[1])
            if w.any(): g = out.setdefault(l, dict(asset=v['asset'], n=v['n'], gone={}))['gone']; g.update({str(v['tris'][i][0]): [] for i in np.nonzero(w)[0]}); n += int(w.sum())
        want = r.get('faces') or 0; say.append('%s: %d faces go%s%s' % (r['label'][-50:], n, ' of %d' % want if want else '', '' if L else '   NOT IN THE MAP (or under another name)')); want_ += want or 1; got_ += min(n, want) if want else min(n, 1); none += [] if n else [r['label'][-40:]]
    if first and want_ and got_ < .4 * want_: bad.append('the older models are not there as expected: %d of %d faces found; nothing at all of %s' % (got_, want_, none[:6]))
    return out
def left(D, C, W):
    """old faces that still reach into the new walls W when the cuts C are done -> (m2 of the town's houses, words about everything)"""
    rest = 0.0; words = []
    for l, v in D.items():
        if l.startswith(OURS) or re.search(r'SM_(Streets|Verges|Gardens|Paint|Walk|Signs|Rail)', l) or not v.get('tris'): continue
        T = faces(v); g = C.get(l, {}).get('gone', {}); k = np.nonzero([str(q[0]) not in g for q in v['tris']])[0]
        if not len(k): continue
        t = T[k]; w = rings_in(np.concatenate([t, t.mean(1)[:, None]], 1).reshape(-1, 3)[:, :2], W).reshape(-1, 4).any(1); a = m2(t[w]) if w.any() else 0.
        if a > 3: c = t[w].reshape(-1, 3).mean(0); words.append('STILL REACHES INTO THE NEW WALLS: %s %d faces, %.0f m2, round E %.0f N %.0f' % (l[-50:], w.sum(), a, 488000 + c[0] / 100, 168000 - c[1] / 100))
        if 'SM_Houses' in l: rest += a
    return rest, words
# ---------------------------------------------------------------- the whole
def prepare(n, first=True, write=True):
    """first: False when the place is put in once more (the old things are gone already)"""
    t0 = time.time(); S = site(n); D = dump(n); I = S['_info']; say, bad = [], []; f = os.path.join(P27, 'base_%s.npy' % n); base = np.load(f) if os.path.exists(f) else np.zeros((0, 3)); vis, walk = st.faces(D); P = {k: v for k, v in S.items() if k[0] != '_'}; dz = st.field(base, (vis, walk)) if len(base) else None
    first = first and not I.get('again')
    if len(vis) + len(walk) == 0: bad.append('no ground of the map was read round the place')
    # ---- what lies on the ground is moved by the difference between the map's ground and the ground it was built on
    A = [(k, s, np.array(q['t'], float).reshape(-1, 3, 3), np.array(q['g'], int) if q.get('g') else None, q) for k, d in P.items() for s, q in d['parts'].items()]; moved = [np.zeros(0)]; lifted = 0; out = _ground_rings(S)
    if dz is not None:
        F = [(T[g > 0], g[g > 0]) for k, s, T, g, q in A if g is not None and (g > 0).any()]
        if F:                                                # bodies: one move each, by the ground at their foot
            T, g = np.concatenate([q[0] for q in F]), np.concatenate([q[1] for q in F]); u, i = np.unique(g, return_inverse=True); zf = np.full(len(u), np.inf); np.minimum.at(zf, i, T[:, :, 2].min(1)); p = T.reshape(-1, 3); i3 = np.repeat(i, 3); w = p[:, 2] < zf[i3] + 12; v = dz(p[w]); j = i3[w]; o = np.lexsort((v, j)); v, j = v[o], j[o]; w_, a, c = np.unique(j, return_index=True, return_counts=True); mid = np.zeros(len(u)); mid[w_] = v[a + (c - 1) // 2]; body = dict(zip(u.tolist(), mid.tolist()))
        for k, s, T, g, q in A:
            if g is None: continue
            w = g < 0
            if w.any():
                p = T[w].reshape(-1, 3); v = dz.exact(p); p[:, 2] += v; moved.append(v); T[w] = p.reshape(-1, 3, 3); nz = np.cross(T[w][:, 1] - T[w][:, 0], T[w][:, 2] - T[w][:, 0]); lv = np.repeat(np.abs(nz[:, 2]) > .8 * np.linalg.norm(nz, axis=1), 3); z = st.top(vis, p, p[:, 2] - 30, p[:, 2] + 30); need = np.where(lv & ~np.isnan(z) & ~(rings_in(p[:, :2], out) if out else np.zeros(len(p), bool)), z + 1.0 - p[:, 2], 0)          # never under the map's ground
                h = (need > 0) & (need < 9)
                if h.any(): kk = {}; [kk.setdefault((round(x, 1), round(y, 1), round(z_, 1)), d) for (x, y, z_), d in zip(p[h].tolist(), need[h].tolist())]; pp = [kk.get((round(x, 1), round(y, 1), round(z_, 1)), 0.0) for x, y, z_ in p.tolist()]; p[:, 2] += pp; lifted += int(h.sum()); T[w] = p.reshape(-1, 3, 3)
            w = g > 0
            if w.any(): v = np.array([body[x] for x in g[w].tolist()]); T[w] = T[w] + np.stack([0 * v, 0 * v, v], 1)[:, None]; moved.append(v)
            q['t'] = np.round(T, 2).tolist()
    mv = np.concatenate(moved); say.append('laid things moved by %.1f to %.1f cm (middle %.1f), %d corners set 1 cm over the map\'s ground' % (mv.min(), mv.max(), np.median(mv), lifted) if len(mv) else 'nothing lies on the ground')
    if dz is not None and len(mv): r = dz(base[:, :2]); say.append('the map\'s ground against the cloud\'s: %.0f percent differ by more than 5 cm, %.0f by more than 20' % ((np.abs(r) > 5).mean() * 100, (np.abs(r) > 20).mean() * 100))
    if len(mv) and np.abs(mv).max() > 60: bad.append('something would move by %.0f cm' % np.abs(mv).max())
    G = {k: [[r[0], r[1], round(r[2] + float(dz(np.array([[r[0], r[1]]]))[0]), 1) if dz is not None else r[2], *r[3:]] for r in L] for k, L in (S.get('_plants') or {}).items()}
    # ---- bare earth where the old house stood: the same faces once more, 1 cm higher, in grass or paving
    patch = S.get('_patch')
    if patch:
        T = [q[2] for l, v in D.items() if re.search(r'SM_(Verges|Gardens)_', l) for q in v['tris'] if str(q[1]).startswith('g_soil')]
        if T:
            T = np.array(T, float).reshape(-1, 3, 3); w = rings_in(T.mean(1)[:, :2], patch['rings'], 12.0); T = T[w]
            if len(T): T[:, :, 2] += 1.0; nz = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[np.abs(nz[:, 2]) > .3 * np.linalg.norm(nz, axis=1)]; P[n + '_new_ground'] = dict(sort='ground', parts={patch['slot']: dict(t=np.round(T, 2).tolist(), uv=np.round((T[:, :, :2] - np.round(T[:, :, :2].mean((0, 1)), -2)) / 100, 3).tolist())}); say.append('bare earth covered: %d faces, %.0f m2' % (len(T), m2(T)))
    # ---- what goes
    L = [old_houses(D, S['_houses'], S.get('_keep') or [], say, bad, first)] if S.get('_houses') else []
    if S.get('_carve'): c = carve(D, S['_carve'], lambda l, s: 'SM_Houses' in l); say.append('old house cut at the new walls: %d faces' % sum(len(v['gone']) for v in c.values())); L.append(c); first and not c and say.append('   nothing of %s is in the map there' % S['_carve']['ids'])
    if S.get('_ground_cut'):
        c = carve(D, S['_ground_cut'], lambda l, s: bool(GROUND.search(l))); w = carve(D, S['_walk_cut'], lambda l, s: bool(WALK.search(l))) if S.get('_walk_cut') else {}; say.append('ground cut: %d faces, walking sheet %d' % tuple(sum(len(v['gone']) for v in q.values()) for q in (c, w))); L += [c, w]
        if first and not c: bad.append('no ground found to cut')
    if S.get('_lines'): c = by_rows(D, S['_lines']); say.append('old lines out: %d faces' % sum(len(v['gone']) for v in c.values())); L.append(c)
    if S.get('_old'): L.append(older(D, S['_old'], say, bad, first))
    C = join(*L)
    for l, v in C.items():
        if len(v['gone']) >= v['n'] and not any(v['gone'].values()): v['gone'][next(iter(v['gone']))] = [[[1.0, 0.0, 0.0], [.999, .001, 0.0], [.999, 0.0, .001]]]          # a mesh without any face is not allowed: a crumb of one face stays
        if any(int(i) >= v['n'] for i in v['gone']): bad.append('%s: a number is higher than its %d faces' % (l, v['n']))
    # ---- what else stands in the new walls?
    W = S.get('_walls') or []; rest = 0.0
    if W:
        rest, words = left(D, C, W); say += words; want = places().get(n, {}).get('rest_m2', 0.0); room = sum(area(np.array(r, float)) for r in W) / 1e4
        if first and rest > want + max(20.0, .15 * room): bad.append('%.0f m2 of old houses would still stand in the new walls (%.0f expected)' % (rest, want))
    if write: save(os.path.join(P27, 'now_%s.json.gz' % n), dict(pieces=P, plants=G), True); save(os.path.join(P27, 'cut_%s.json' % n), C)
    LAST.update(rest=rest); say.append('%d faces in %d pieces go, %.1f s' % (sum(len(v['gone']) for v in C.values()), len(C), time.time() - t0)); return say, bad
LAST = {}
def _ground_rings(S): return (S.get('_ground_cut') or {}).get('rings') or []
if __name__ == '__main__':
    for n in sys.argv[1:]: a, b = prepare(n); print(n, '\n   ' + '\n   '.join(a)); print('   PROBLEMS', b) if b else None
