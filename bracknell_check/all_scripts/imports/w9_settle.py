"""settle.py (on the PC: w3\\w9_settle.py): puts things that were built on an OLDER copy of the ground onto the ground as map v4.3 really has it.   Plain Python and numpy, no Unreal, no cloud paths: go_all.py calls it on the PC between the dump and the laying.   Claude, 27 December 2026, for Project Bracknell

    new, rep = settle(parts, base, dump, how=None)          parts are not changed, a moved copy comes back;  print(words(rep)) says it in one line
    f = field(base, dump); dz = f(XY)                      the difference itself: XY = array n x 2 in cm -> array of cm (smooth, 0 where nothing is known); for whoever moves his things himself
    z, kept  = stand([[x, y, z], ...], dump)                heights for posts, plants, benches that are rows of a list: the visible ground at that place, or the planned height where that is more than 60 cm away (kept = their numbers)

parts   {paint: {"t": [[[x, y, z], [..], [..]], ...], "uv": ...}} as in the site files, or {paint: [triangles]} as in "ground"; Unreal cm (x east, y south, z up)
base    the heights of the ground on which the piece was built: points [[x, y, z], ...] (list, array, or a .npy / .json file {"p": [...]}) in cm.  In the cloud next/int_rows/settle_base.py writes them beside the site file, out of the crop
        pickles' top faces (the crops are not on the PC): one point under every corner of the piece and one every 50 cm round it.  Any other list of [x, y, height] does as well: a corner without a point of its own takes the smooth difference of its neighbours
dump    what lies in the map now: near_a_<name>.json of w9_near / cuts_r1.dump (file name or the loaded thing).  Streets, verges, gardens, pavings count; where none is seen the walking mesh SM_Walk does
how     {paint: 'follow' | 'body' | 'stay'}.  A paint that is not named is judged by the shape of each piece of it:
          follow = follows the ground, every corner by the difference at its own place: paving, kerbs, steps, lines, low walls, fences, rails (anything flat, or long and lower than 2.6 m)
          body   = moves up or down as one: posts, signs, benches, planters, bins (pieces that touch each other are one body; its foot decides)
          stay   = does not move: buildings, and what hangs on them or touches them (doors, frames, pipes, steps built on)
The difference is (ground of the map) - (base).  It is taken exactly under a corner, but where it jumps by more than 4 cm against its neighbourhood (a kerb that lies a little to one side in the newer ground) the middle value of the 2.5 m round it is used.
rep     follow, body, stay: number of faces each | bodies: number of bodies | moved: [least, middle, most] in cm | over: [[x, y, cm], ...] places where the difference was over 25 cm (one line for 5 m): look at them | bare: corners that move but had no ground of the map under or near them (they take the
        piece's middle difference) | corners: all that move | jumps: corners where the middle value was used"""
import json, re
import numpy as np
GROUND = re.compile(r'SM_Streets|SM_Verges|SM_Gardens|Lexicon_streets|Bus_stati|[Gg]round|[Pp]aving|_slabs|[Cc]ar_?park')
NOT = re.compile(r'^BRK|Paint|_lines|Houses|SM_Walk|Landscape|lamp|sign')
NOSLOT = ('g_line', 'st_line', 'st_stud', 'st_ink')          # paint lies on the ground, it is not the ground
LIMIT, TELL, JUMP, CELL = 60.0, 25.0, 4.0, 50.0
_M = 1 << 24


class Tris:
    """the faces of one piece of a dump as arrays: i numbers, k and names the slots, p (n, 3 corners, 3).  It can be read like the list [[number, slot, [3 points]], ...] it was made from, in a tenth of the memory"""
    def __init__(s, L):
        N = {}; s.i = np.array([q[0] for q in L], np.int64); s.k = np.array([N.setdefault(str(q[1]), len(N)) for q in L], np.int32); s.names = list(N); s.p = np.array([q[2] for q in L], float).reshape(-1, 3, 3)
    def __len__(s): return len(s.i)
    def __getitem__(s, j): return [int(s.i[j]), s.names[s.k[j]], s.p[j]]
    def __iter__(s): return (s[j] for j in range(len(s.i)))
    def wear(s, test):
        """True for every face whose slot passes the test"""
        return np.array([bool(test(n)) for n in s.names])[s.k] if len(s.i) else np.zeros(0, bool)


def read(file):
    """a dump (near_a_<name>.json) piece by piece, so that never more than one lies in the memory as lists"""
    t = open(file).read(); d = json.JSONDecoder(); w = re.compile(r'[\s,:]*'); R = {}; i = t.index('{') + 1
    while True:
        i = w.match(t, i).end()
        if t[i] == '}': return R
        k, i = d.raw_decode(t, i); v, i = d.raw_decode(t, w.match(t, i).end()); R[k] = dict(v, tris=Tris(v['tris'])) if isinstance(v, dict) and 'tris' in v else v


def faces(dump):
    """(visible ground, walking mesh): arrays (n, 3 corners, 3) of a dump"""
    if isinstance(dump, str): dump = read(dump)
    V, W = [np.zeros((0, 3, 3))], [np.zeros((0, 3, 3))]
    for l, v in dump.items():
        if l[:1] == '_' or not isinstance(v, dict) or 'tris' not in v or not len(v['tris']): continue
        T = v['tris'] if isinstance(v['tris'], Tris) else Tris(v['tris'])
        if 'SM_Walk' in l: W.append(T.p)
        elif GROUND.search(l) and not NOT.search(l): V.append(T.p[~T.wear(lambda n: n.startswith(NOSLOT))])
    return np.concatenate(V), np.concatenate(W)


def _key(c): return (c[:, 0] + _M // 2) * _M + c[:, 1] + _M // 2


def top(T, P, lo, hi, cell=100.0):
    """height of the highest of the faces T at each point P (x, y) between lo and hi (numbers or one for each point); nan where there is none"""
    P = np.asarray(P, float)[:, :2]; out = np.full(len(P), -np.inf); T = np.asarray(T, float).reshape(-1, 3, 3); lo, hi = (np.broadcast_to(np.asarray(q, float), len(P)) for q in (lo, hi))
    if not len(P) or not len(T): return np.where(np.isfinite(out), out, np.nan)
    k = np.floor(P / cell).astype(np.int64); K = _key(k); o = np.argsort(K, kind='stable'); U, st, n = np.unique(K[o], return_index=True, return_counts=True); a0, a1 = k.min(0), k.max(0)
    for s in range(0, len(T), 30000):
        t = T[s:s + 30000]; i0 = np.maximum(np.floor(t[:, :, :2].min(1) / cell).astype(np.int64), a0); i1 = np.minimum(np.floor(t[:, :, :2].max(1) / cell).astype(np.int64), a1); m = np.clip(i1 - i0 + 1, 0, None); m = m[:, 0] * m[:, 1]; q = m > 0; t, i0, i1, m = t[q], i0[q], i1[q], m[q]
        if not len(t): continue
        r = np.repeat(np.arange(len(t)), m); q = np.arange(m.sum()) - np.repeat(np.cumsum(m) - m, m); w = (i1 - i0 + 1)[r, 0]; kk = _key(np.stack([i0[r, 0] + q % w, i0[r, 1] + q // w], 1)); j = np.minimum(np.searchsorted(U, kk), len(U) - 1); h = U[j] == kk; r, j = r[h], j[h]; c = n[j]
        if not len(c): continue
        rr = np.repeat(r, c); pp = o[np.repeat(st[j], c) + np.arange(c.sum()) - np.repeat(np.cumsum(c) - c, c)]
        A, B, C = t[rr, 0], t[rr, 1], t[rr, 2]; x, y = P[pp, 0] - A[:, 0], P[pp, 1] - A[:, 1]; bx, by, cx, cy = B[:, 0] - A[:, 0], B[:, 1] - A[:, 1], C[:, 0] - A[:, 0], C[:, 1] - A[:, 1]; d = bx * cy - cx * by; g = np.abs(d) > .5; d = np.where(g, d, 1.0)
        u, v = (x * cy - cx * y) / d, (bx * y - x * by) / d; z = A[:, 2] + u * (B[:, 2] - A[:, 2]) + v * (C[:, 2] - A[:, 2]); e = 1e-4; h = g & (u >= -e) & (v >= -e) & (u + v <= 1 + e) & (z >= lo[pp]) & (z <= hi[pp]); np.maximum.at(out, pp[h], z[h])
    return np.where(np.isfinite(out), out, np.nan)


def points(base):
    if isinstance(base, str): base = np.load(base) if base.endswith('.npy') else json.load(open(base))
    if isinstance(base, dict): base = base['p']
    return np.asarray(base, float).reshape(-1, 3)


class Field:
    """a value known at some points, exact there and smooth between them"""
    def __init__(s, xy, v):
        g = ~np.isnan(v); xy, v = xy[g], v[g]; s.n = len(v); s.xy, s.v = xy, v
        if not s.n: return
        k = _key(np.floor(xy / CELL).astype(np.int64)); o = np.lexsort((v, k)); s.U, st, n = np.unique(k[o], return_index=True, return_counts=True); m = v[o][st + (n - 1) // 2]          # the middle value of each half-metre square
        s.m = m; N = np.stack([s._at(s.U + a * _M + b, m) for a in range(-2, 3) for b in range(-2, 3)], 1); s.s = _nanmedian(N)
        kk = _key(np.round(xy).astype(np.int64)); s.E, i = np.unique(kk, return_index=True); s.e = v[i]
    def _at(s, k, val): j = np.minimum(np.searchsorted(s.U, k), len(s.U) - 1); return np.where(s.U[j] == k, val[j], np.nan)
    def smooth(s, P):
        P = np.asarray(P, float)[:, :2]; out = np.full(len(P), np.nan)
        if not s.n: return out
        c = np.floor(P / CELL).astype(np.int64); W = np.zeros(len(P)); S = np.zeros(len(P))
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                q = c + (a, b); z = s._at(_key(q), s.s); w = np.clip(1 - np.abs((q + .5) * CELL - P) / (1.5 * CELL), 0, None).prod(1) * ~np.isnan(z); W += w; S += w * np.nan_to_num(z)
        g = W > 1e-6; out[g] = S[g] / W[g]
        for r2, a, b in sorted((a * a + b * b, a, b) for a in range(-6, 7) for b in range(-6, 7)):          # nothing near: the nearest within 3 m
            i = np.nonzero(np.isnan(out))[0]
            if not len(i): break
            out[i] = s._at(_key(c[i] + (a, b)), s.s)
        return out
    def exact(s, P):
        if not s.n: return np.full(len(P), np.nan)
        k = _key(np.round(np.asarray(P, float)[:, :2]).astype(np.int64)); j = np.minimum(np.searchsorted(s.E, k), len(s.E) - 1); return np.where(s.E[j] == k, s.e[j], np.nan)


def _nanmedian(N):
    N = np.sort(N, 1); c = (~np.isnan(N)).sum(1); i = np.arange(len(N)); return .5 * (N[i, np.maximum(c - 1, 0) // 2] + N[i, np.maximum(c, 1) // 2])


def joined(F, n):
    """F (faces, 3 corner numbers): the number of the connected piece each corner belongs to"""
    L = np.arange(n)
    while True:
        l = L[F]; m = l.min(1); K = L.copy()
        for j in range(3): np.minimum.at(K, l[:, j], m)
        while True:
            K2 = K[K]
            if (K2 == K).all(): break
            K = K2
        if (K == L).all(): return L
        L = K


def _touching(lo, hi, gap):
    """boxes that touch each other (no farther than gap apart) get one number"""
    n = len(lo); E = []
    if n < 2: return np.arange(n)
    o = np.argsort(lo[:, 0]); L0 = lo[o, 0]; w = np.searchsorted(L0, hi[o, 0] + gap, 'right') - np.arange(n) - 1
    for s in range(0, n, 4000):          # pairs that may touch along x, then y and z
        i = np.arange(s, min(n, s + 4000)); c = w[i]; a = np.repeat(i, c); b = a + 1 + np.arange(c.sum()) - np.repeat(np.cumsum(c) - c, c); A, B = o[a], o[b]; h = ((lo[A, 1:] <= hi[B, 1:] + gap) & (lo[B, 1:] <= hi[A, 1:] + gap)).all(1); E.append(np.stack([A[h], B[h], B[h]], 1))
    E = np.concatenate(E); return joined(E, n) if len(E) else np.arange(n)


def judge(V, F, gz):
    """follow (0), body (1) or stay (2) for each connected piece, by its shape; V corners, F faces, gz height of the ground under each corner (nan = none near)"""
    C = joined(F, len(V)); U, I = np.unique(C, return_inverse=True); n = len(U); lo, hi = np.full((n, 3), np.inf), np.full((n, 3), -np.inf); np.minimum.at(lo, I, V); np.maximum.at(hi, I, V)
    g = ~np.isnan(gz); up = V[g, 2] - gz[g]; a, b = np.full(n, np.inf), np.full(n, -np.inf); np.minimum.at(a, I[g], up); np.maximum.at(b, I[g], up); far = ~np.isfinite(a); wide = np.hypot(hi[:, 0] - lo[:, 0], hi[:, 1] - lo[:, 1])
    kind = np.full(n, 2); kind[(b < 45) & ~far] = 0; big = (b >= 260) & (wide > 400) | far; rest = ~big & (b >= 45)
    W = np.zeros(0, np.int64); f = big[I[F[:, 0]]]          # ten-centimetre squares along the walls of what is big and tall
    if f.any():
        T = V[F[f]]; nz = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(nz, axis=1); T = T[np.abs(nz[:, 2]) < .5 * np.maximum(l, 1e-9)]
        for i in range(3):
            p, q = T[:, i, :2], T[:, (i + 1) % 3, :2]; k = np.maximum(1, np.ceil(np.hypot(*(q - p).T) / 8)).astype(int); r = np.repeat(np.arange(len(p)), k); s_ = (np.arange(k.sum()) - np.repeat(np.cumsum(k) - k, k) + .5) / k[r]; W = np.union1d(W, _key(np.floor((p[r] + s_[:, None] * (q - p)[r]) / 10).astype(np.int64)))
        W = np.unique(np.concatenate([W + a_ * _M + b_ for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)]))
    near = np.isin(_key(np.floor(V[:, :2] / 10).astype(np.int64)), W); s1, s2 = np.bincount(I, near, n), np.bincount(I, None, n); share = s1 / np.maximum(s2, 1)
    small = rest & (wide <= 400); j = np.nonzero(small)[0]; g = _touching(lo[j], hi[j], 3.0); group = np.full(n, -1); group[j] = g          # small ones that touch are one body
    if len(j):
        G, gi = np.unique(g, return_inverse=True); ga = np.full(len(G), np.inf); np.minimum.at(ga, gi, a[j]); gs = np.zeros(len(G)); np.maximum.at(gs, gi, share[j]); g0, g1 = np.full((len(G), 2), np.inf), np.full((len(G), 2), -np.inf); np.minimum.at(g0, gi, lo[j, :2]); np.maximum.at(g1, gi, hi[j, :2]); gw = np.hypot(*(g1 - g0).T)
        bb = np.nonzero(big & ~far)[0]; by = np.array([((lo[bb, :2] - 100 <= g1[q]) & (hi[bb, :2] + 100 >= g0[q])).all(1).any() for q in range(len(G))], bool)
        gk = np.where((ga > 25) & by | (gs > .3), 2, np.where(gw > 700, 0, 1)); kind[j] = gk[gi]          # hangs in the air by a building, or touches its wall: belongs to it
        flat = np.nonzero((b < 45) & ~far & (wide <= 400))[0]; f0, f1 = lo[flat], hi[flat]; z0, z1 = np.full(len(G), np.inf), np.full(len(G), -np.inf); np.minimum.at(z0, gi, lo[j, 2]); np.maximum.at(z1, gi, hi[j, 2])
        for q in np.nonzero(gk == 1)[0]:          # feet and low parts that lie wholly inside a body's outline go with it
            w = flat[(f0[:, :2] >= g0[q] - 3).all(1) & (f1[:, :2] <= g1[q] + 3).all(1) & (f0[:, 2] <= z1[q] + 3) & (f1[:, 2] >= z0[q] - 3)]; kind[w] = 1; group[w] = G[q]
    long = rest & (wide > 400); kind[long] = np.where(share[long] > .5, 2, 0); q = np.nonzero((b < 45) & ~far & (a > 25) & (kind == 0))[0]; bb = np.nonzero(big & ~far)[0]; kind[q[np.array([((lo[bb, :2] - 100 <= hi[i, :2]) & (hi[bb, :2] + 100 >= lo[i, :2])).all(1).any() for i in q], bool)] if len(q) else q] = 2
    return kind[I], np.where(group[I] >= 0, group[I] + n, I)


def _differences(base, dump, limit):
    """the difference as a Field, and the base as a Field"""
    B = points(base); vis, walk = faces(dump) if not isinstance(dump, tuple) else dump; z = top(vis, B, B[:, 2] - limit, B[:, 2] + limit); g = np.isnan(z); z[g] = top(walk, B[g], B[g, 2] - limit, B[g, 2] + limit); return Field(B[:, :2], z - B[:, 2]), Field(B[:, :2], B[:, 2])


def field(base, dump, limit=LIMIT):
    """f = field(base, dump);  dz = f(XY): how many cm the map's ground lies higher than the base at each place XY (n x 2, cm); smooth, 0 where nothing is known.   f.known(XY): True where something is known within 3 m;  f.exact(XY): the unsmoothed difference
    where the base has a point at that very place, else the smooth one"""
    D, _ = _differences(base, dump, limit)
    def f(XY): return np.nan_to_num(D.smooth(np.asarray(XY, float).reshape(-1, np.shape(XY)[-1])))
    def exact(XY): P = np.asarray(XY, float).reshape(-1, np.shape(XY)[-1]); e, s = D.exact(P), D.smooth(P); return np.nan_to_num(np.where(np.isnan(e) | (np.abs(e - s) > JUMP), s, e))
    f.known = lambda XY: ~np.isnan(D.smooth(np.asarray(XY, float).reshape(-1, np.shape(XY)[-1]))); f.exact = exact; return f


def settle(parts, base, dump, how=None, limit=LIMIT):
    form = {k: isinstance(v, dict) for k, v in parts.items()}; K = [k for k, v in parts.items() if len(v['t'] if form[k] else v)]; T = {k: np.array(parts[k]['t'] if form[k] else parts[k], float).reshape(-1, 3, 3) for k in K}; how = how or {}
    D, G = _differences(base, dump, limit)
    rep = dict(follow=0, body=0, stay=0, bodies=0, moved=[0, 0, 0], over=[], bare=0, corners=0, jumps=0); new = dict(parts)
    if not K: return new, rep
    A = np.concatenate([T[k] for k in K]); of = np.repeat(np.arange(len(K)), [len(T[k]) for k in K]); P = A.reshape(-1, 3); _, F = np.unique(np.round(P * 5).astype(np.int64), axis=0, return_inverse=True); F = F.reshape(-1); V = np.zeros((F.max() + 1, 3)); V[F] = P; F = F.reshape(-1, 3)
    ex = G.exact(V); gz = np.where(np.isnan(ex), G.smooth(V), ex); fk, fb = np.full(len(F), 2), np.zeros(len(F), np.int64); m = np.array([how.get(k) is None for k in K])[of]
    if m.any(): u, f = np.unique(F[m], return_inverse=True); kind, body = judge(V[u], f.reshape(-1, 3), gz[u]); fk[m] = kind[f.reshape(-1, 3)[:, 0]]; fb[m] = body[f.reshape(-1, 3)[:, 0]] + 1
    for i, k in enumerate(K):
        if how.get(k): fk[of == i] = dict(follow=0, body=1, stay=2)[how[k]]
    m = np.array([how.get(k) == 'body' for k in K])[of]          # named bodies: pieces that touch each other move together
    if m.any():
        u, f = np.unique(F[m], return_inverse=True); f = f.reshape(-1, 3); C = joined(f, len(u)); q, I = np.unique(C, return_inverse=True); lo, hi = np.full((len(q), 3), np.inf), np.full((len(q), 3), -np.inf); np.minimum.at(lo, I, V[u]); np.maximum.at(hi, I, V[u]); fb[m] = _touching(lo, hi, 3.0)[I[f[:, 0]]] + 1 + fb.max()
    dz = np.zeros((len(F), 3)); bare = np.zeros((len(F), 3), bool); f = fk == 0          # following pieces
    if f.any():
        q, I = np.unique(F[f], return_inverse=True); p = V[q]; e, s = D.exact(p), D.smooth(p); j = ~np.isnan(e) & ~np.isnan(s) & (np.abs(e - s) > JUMP); d = np.where(np.isnan(e) | j, s, e); b = np.isnan(d); d[b] = np.median(d[~b]) if (~b).any() else 0.0; dz[f] = d[I].reshape(-1, 3); bare[f] = b[I].reshape(-1, 3); rep['jumps'] = int(j.sum())
    f = fk == 1
    if f.any():
        q, I = np.unique(fb[f], return_inverse=True); p = A[f].reshape(-1, 3); I3 = np.repeat(I, 3); lo = np.full(len(q), np.inf); np.minimum.at(lo, I3, p[:, 2]); foot = p[:, 2] < lo[I3] + 12; s = D.smooth(p[foot]); i = I3[foot]; o = np.lexsort((s, i)); i, s = i[o], s[o]; ok = ~np.isnan(s); i, s = i[ok], s[ok]; d = np.full(len(q), np.nan)
        if len(i): w, st, n = np.unique(i, return_index=True, return_counts=True); d[w] = s[st + (n - 1) // 2]
        b = np.isnan(d); d[b] = np.median(d[~b]) if (~b).any() else 0.0; dz[f] = d[I][:, None]; bare[f] = b[I][:, None]; rep['bodies'] = len(q)
    mv = fk < 2; rep.update(follow=int((fk == 0).sum()), body=int(f.sum()), stay=int((fk == 2).sum()), corners=int(mv.sum() * 3), bare=int(bare[mv].sum()))
    if mv.any():
        d = dz[mv].ravel(); p = A[mv].reshape(-1, 3); rep['moved'] = [round(float(x), 1) for x in (d.min(), np.median(d), d.max())]; w = np.abs(d) > TELL
        if w.any():
            c, i = np.unique(np.floor(p[w, :2] / 500).astype(np.int64), axis=0, return_inverse=True); i = i.reshape(-1); v = d[w]
            for j in range(min(len(c), 400)): q = np.nonzero(i == j)[0]; q = q[np.abs(v[q]).argmax()]; rep['over'].append([round(float(p[w][q, 0])), round(float(p[w][q, 1])), round(float(v[q]), 1)])
    A = A.copy(); A[:, :, 2] += dz
    for i, k in enumerate(K): t = np.round(A[of == i], 2).tolist(); new[k] = dict(parts[k], t=t) if form[k] else t
    return new, rep


def words(r): return 'faces that follow the ground %d, in %d bodies %d, that stay %d | moved by %s to %s cm, middle %s | corners without ground %d of %d | places over %d cm: %d %s' % (r['follow'], r['bodies'], r['body'], r['stay'], r['moved'][0], r['moved'][2], r['moved'][1], r['bare'], r['corners'], TELL, len(r['over']), sorted(r['over'], key=lambda q: -abs(q[2]))[:4])


def stand(P, dump, limit=LIMIT):
    P = np.asarray(P, float).reshape(-1, 3); vis, walk = faces(dump) if not isinstance(dump, tuple) else dump; z = top(vis, P, P[:, 2] - limit, P[:, 2] + limit); g = np.isnan(z); z[g] = top(walk, P[g], P[g, 2] - limit, P[g, 2] + limit); g = np.isnan(z); z[g] = P[g, 2]
    return np.round(z, 2), np.nonzero(g)[0].tolist()
