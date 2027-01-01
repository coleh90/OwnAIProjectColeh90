"""The sums between dump() and lay() / cut() for the set of 27 December (w9_r27.py), in plain Python with numpy, on the PC: moves what is laid onto the map's own ground (w9_settle.py) and finds the faces of the old ground that go.   Called by r27_stage.py; no Unreal, no cloud paths.   Claude, 27 December 2026, for Project Bracknell"""
import json, gzip, os, sys, re, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); R27 = os.path.join(HERE, 'r27'); HERE in sys.path or sys.path.insert(0, HERE)
import w9_settle as st
def load(n):
    p = os.path.join(R27, n) if os.path.exists(os.path.join(R27, n)) else os.path.join(HERE, n)
    return json.loads(gzip.open(p).read()) if p.endswith('.gz') else np.load(p) if p.endswith('.npy') else json.load(open(p))
def save(n, d): p = os.path.join(R27, n); json.dump(d, open(p + '.t', 'w'), separators=(',', ':')); os.replace(p + '.t', p)
def raster(rings, x0, y0, nx, ny, c):
    """squares of c cm whose middle lies inside the rings (even-odd over all of them: a ring inside another is a hole), and squares that a ring's edge touches"""
    ins, edge = np.zeros((ny, nx), bool), np.zeros((ny, nx), bool)
    for r in rings:
        P = np.asarray(r, float)[:, :2]; Q = np.roll(P, -1, 0); one = np.zeros((ny, nx), bool)
        for j in range(max(0, int((P[:, 1].min() - y0) / c) - 1), min(ny, int((P[:, 1].max() - y0) / c) + 2)):
            y = y0 + (j + .5) * c; m = (P[:, 1] > y) != (Q[:, 1] > y)
            if m.any():
                x = np.sort(P[m, 0] + (y - P[m, 1]) / (Q[m, 1] - P[m, 1]) * (Q[m, 0] - P[m, 0]))
                for a, b in zip(x[::2], x[1::2]): one[j, max(0, int(np.ceil((a - x0) / c - .5))):max(0, int(np.floor((b - x0) / c - .5)) + 1)] = True
        ins ^= one; L = np.hypot(*(Q - P).T); k = np.maximum(1, np.ceil(L / (c * .24))).astype(int); i = np.repeat(np.arange(len(P)), k + 1); s = (np.arange(len(i)) - np.repeat(np.r_[0, np.cumsum(k + 1)[:-1]], k + 1)) / k[i]; p = P[i] + s[:, None] * (Q - P)[i]; g = np.floor((p - [x0, y0]) / c).astype(int)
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
    """dump: near_a_... ; rings and tri: the same area once as outlines, once in triangles (n x 6 numbers), cm;  take(label, slot) -> True where faces go
    -> {label: {asset, n, gone: {number: what stays as shares of the three corners}}} as cuts_r1.apply wants it.  Upright faces go whole when their middle lies inside"""
    Z = turn(tri); A = np.concatenate([np.asarray(r, float)[:, :2] for r in rings]); x0, y0 = np.floor(A.min(0) / c - 3) * c; nx, ny = (np.ceil((A.max(0) - [x0, y0]) / c) + 4).astype(int); ins, edge = raster(rings, x0, y0, nx, ny, c); S = np.zeros((ny + 1, nx + 1), np.int64); S[1:, 1:] = (ins | edge).cumsum(0).cumsum(1); Eg = np.zeros((ny + 1, nx + 1), np.int64); Eg[1:, 1:] = edge.cumsum(0).cumsum(1); zlo, zhi = Z.min(1), Z.max(1); out = {}; stat = [0, 0]
    for l, v in dump.items():
        if l[:1] == '_' or not len(v.get('tris') or ()): continue
        T = tris(v); w = T.wear(lambda n: take is None or take(l, n))
        if not w.any(): continue
        T_, G = T.i[w], T.p[w][:, :, :2]; lo, hi = G.min(1), G.max(1); a = np.floor((lo - [x0, y0]) / c).astype(int); b = np.floor((hi - [x0, y0]) / c).astype(int); ok = (b[:, 0] >= 0) & (b[:, 1] >= 0) & (a[:, 0] < nx) & (a[:, 1] < ny); a, b = np.clip(a, 0, [nx - 1, ny - 1]), np.clip(b, 0, [nx - 1, ny - 1]); box = lambda M: M[b[:, 1] + 1, b[:, 0] + 1] - M[a[:, 1], b[:, 0] + 1] - M[b[:, 1] + 1, a[:, 0]] + M[a[:, 1], a[:, 0]]
        some = ok & (box(S) > 0); near = some & (box(Eg) > 0); full = some & ~near; m = G.mean(1); k = np.floor((m - [x0, y0]) / c).astype(int); k = np.clip(k, 0, [nx - 1, ny - 1]); full &= ins[k[:, 1], k[:, 0]]; g = {str(T_[i]): [] for i in np.nonzero(full)[0]}
        e1, e2 = G[:, 1] - G[:, 0], G[:, 2] - G[:, 0]; d = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
        for i in np.nonzero(near)[0]:
            j = np.nonzero((zlo[:, 0] < hi[i, 0]) & (zhi[:, 0] > lo[i, 0]) & (zlo[:, 1] < hi[i, 1]) & (zhi[:, 1] > lo[i, 1]))[0] if abs(d[i]) > 1 else ()
            if abs(d[i]) < 10:          # upright, or a needle
                if inside(Z, zlo, zhi, m[i]): g[str(T_[i])] = []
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
            g[str(T_[i])] = K; stat[1] += 1
        if g: out[l] = dict(asset=v['asset'], n=v['n'], gone=g); stat[0] += len(g)
    return out, stat
def shoelace(p): x, y = p[:, 0], p[:, 1]; return float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())
def inside(Z, zlo, zhi, p):
    j = np.nonzero((zlo <= p).all(1) & (zhi >= p).all(1))[0]
    for t in Z[j]:
        if all((t[(i + 1) % 3][0] - t[i][0]) * (p[1] - t[i][1]) - (t[(i + 1) % 3][1] - t[i][1]) * (p[0] - t[i][0]) >= -1e-6 for i in range(3)): return True
    return False
def join(*D):
    """several cut lists into one: a face that is in two goes as the harder one says (gone altogether wins)"""
    R = {}
    for d in D:
        for l, v in d.items():
            g = R.setdefault(l, dict(asset=v['asset'], n=v['n'], gone={}))['gone']
            for i, w in v['gone'].items(): g[i] = [] if not w or (i in g and not g[i]) else w if i not in g else min(w, g[i], key=len)
    return R
def by_rows(dump, rows, slots=('g_line', 'st_line')):
    """old paint whose middle lies in the rows {number of the 25 cm strip: [[x0, x1], ...]} (as next/opladen does it)"""
    R = {int(k): v for k, v in rows.items()}; out = {}
    for l, v in dump.items():
        if 'SM_Paint' not in l: continue
        T = tris(v); w = T.wear(lambda n: n.startswith(slots)); g = {str(i): [] for i, (x, y) in zip(T.i[w].tolist(), T.p[w].mean(1)[:, :2].tolist()) if any(a <= x <= c for a, c in R.get(int(y // 25), ()))}
        if g: out[l] = dict(asset=v['asset'], n=v['n'], gone=g)
    return out
def ground(label, slot):          # whatever is ground or lies on it: streets, verges, gardens, lines, the walking mesh
    return bool(re.search(r'SM_(Streets|Verges|Gardens|Paint|Walk)_', label))

def tris(v): return v['tris'] if isinstance(v['tris'], st.Tris) else st.Tris(v['tris'])
def near(name): return st.read(os.path.join(HERE, 'near_a_%s.json' % name))
def some(dump, slots): return np.concatenate([np.zeros((0, 3, 3))] + [T.p[T.wear(lambda n: n.startswith(slots))] for l, v in dump.items() if 'SM_Walk' not in l and len(v['tris']) for T in (tris(v),)])
def islands():
    """r27/islands_built.json -> r27/islands.json: the islands follow the road of the map (they were built on the road's faces, so only road counts)"""
    D = load('islands_built.json'); road = some(near('islands'), ('g_road', 'g_service', 'g_parking')); P = {(q, s): t for q, d in D['ground'].items() for s, t in d.items()}; new, rep = st.settle({'%s %s' % k: t for k, t in P.items()}, load('islands_base.npy'), (road, road[:0]), {'%s %s' % k: 'follow' for k in P})
    D['ground'] = {q: {s: new['%s %s' % (q, s)] for s in d} for q, d in D['ground'].items()}; save('islands.json', D); return st.words(rep)
def fading(base, vis, walk, reach=600.0):
    """how much a new piece of ground moves: at the edge of what is cut as much as the old ground there differs from the copy it was built on, fading to nothing `reach` cm further in"""
    B = st.points(base); z = st.top(vis, B, B[:, 2] - 60, B[:, 2] + 60); D = st.Field(B[:, :2], z - B[:, 2])
    def f(P):
        P = np.asarray(P, float)[:, :2]; out = np.zeros(len(P))
        if not D.n: return out
        c = np.floor(P / st.CELL).astype(np.int64); todo = np.ones(len(P), bool); m = int(reach / st.CELL) + 1
        for r2, a, b in sorted((a * a + b * b, a, b) for a in range(-m, m + 1) for b in range(-m, m + 1) if (a * a + b * b) * st.CELL ** 2 < reach ** 2):
            i = np.nonzero(todo)[0]
            if not len(i): break
            v = D._at(st._key(c[i] + (a, b)), D.s); g = ~np.isnan(v); out[i[g]] = np.clip(v[g], -30, 30) * max(0.0, 1 - np.sqrt(r2) * st.CELL / reach); todo[i[g]] = False
        return out
    f.d = D.v if D.n else np.zeros(1); return f
def plain(s): return re.sub(r'_\d{3}$', '', str(s)).replace('M_LM_LX_', '').replace('M_LM_', '')
def centre():
    """moves the new paving to the ground at its edges, and lists what of the old goes: town ground and walking mesh, the Lexicon's and Princess Square's old paving inside the outlines, guessed lamps, benches and planters of the Lexicon"""
    Z = load('centre_zone.json'); D = near('centre'); O = near('centre_old'); vis, walk = st.faces({l: v for l, v in D.items() if '_Place_' not in l}); f = fading(load('centre_base.npy'), vis, walk); F = load('centre_flat.json'); lo = hi = 0.0
    for n, P in F.items():
        for s, d in P.items(): t = np.array(d['t'], float); z = f(t.reshape(-1, 3)).reshape(-1, 3); t[:, :, 2] += z; lo, hi = min(lo, z.min()), max(hi, z.max()); d['t'] = np.round(t, 2).tolist()
    save('centre_flat_now.json', F); lx, ps, keep = tuple(Z['lexicon_ground']), tuple(Z['princess_ground']), set(Z['keep']); pp = {plain(q) for q in Z['princess_paints']}
    own = lambda l, names: any(l.endswith('_' + n) or l.endswith(n) for n in names)
    A, s1 = carve(D, Z['rings'], Z['tri'], lambda l, s: bool(re.search(r'SM_(Streets|Verges|Gardens|Paint|Walk)_', l)) or own(l, lx) and plain(s) not in keep or own(l, ps) and plain(s) in pp); C, s2 = carve(D, Z['church']['rings'], Z['church']['tri'], lambda l, s: own(l, ps) and plain(s) in pp); G = {}
    for l, v in O.items():
        if not own(l, Z['lexicon_details']) or not len(v['tris']): continue
        T = tris(v); P = T.p.mean(1); m = np.zeros(len(P), bool)
        for b in Z['boxes']: m |= (P[:, 0] > b[0]) & (P[:, 0] < b[2]) & (P[:, 1] > b[1]) & (P[:, 1] < b[3]) & (P[:, 2] < b[4])
        if m.any(): G[l] = dict(asset=v['asset'], n=v['n'], gone={str(i): [] for i in T.i[m]})
    J = join(A, C, G); save('centre_cut.json', J); return 'paving moved at its edges by %.1f to %.1f cm (difference there, 5 to 95 %%: %s) | faces out %s, cut in two %d' % (lo, hi, np.round(np.nanpercentile(f.d, [5, 95]), 1).tolist(), {k[-30:]: len(v['gone']) for k, v in J.items()}, s1[1] + s2[1])

def left_over(dump, cut):
    """the visible ground that stays after the cut, as faces (n, 3, 3)"""
    O = [np.zeros((0, 3, 3))]
    for l, v in dump.items():
        if l[:1] == '_' or 'SM_Walk' in l or not st.GROUND.search(l) or st.NOT.search(l) or not len(v['tris']): continue
        g = {int(k): w for k, w in cut.get(l, {}).get('gone', {}).items()}; T = tris(v); vis = ~T.wear(lambda n: n.startswith(st.NOSLOT)); hit = np.isin(T.i, np.array(sorted(g), np.int64)) if g else np.zeros(len(T), bool); O.append(T.p[vis & ~hit])
        L = [np.array(t, float) @ T.p[j] for j in np.nonzero(vis & hit)[0] for t in g[int(T.i[j])]]
        if L: O.append(np.array(L))
    return np.concatenate(O)
def route2():
    """new ground meets the map's ground at its edges; lines, signs, barriers follow what lies there then; old ground inside the outlines and the old paint of the strip go"""
    D = load('route2_built.json'); M = near('route2'); vis, walk = st.faces(M); f = fading(load('route2_base.npy'), vis, walk); G = {}; lo = hi = 0.0
    for s, t in D['ground'].items():
        if not t: continue
        t = np.array(t, float); z = f(t.reshape(-1, 3)).reshape(-1, 3); t[:, :, 2] += z; lo, hi = min(lo, z.min()), max(hi, z.max()); G[s] = np.round(t, 2)
    A, s1 = carve(M, D['zone']['rings'], D['zone']['tri'], ground); J = join(A, by_rows(M, D['rows'])); save('route2_cut.json', J)
    now = np.concatenate([left_over(M, A)] + [t for s, t in G.items() if not s.startswith(st.NOSLOT)]); parts = {'t ' + s: v for s, v in D['things'].items()}; how = {'t ' + s: 'follow' for s in ('brick_red', 'brick_buff', 'coping', 'coping_pale', 'rail_brown') if s in D['things']}
    for q, d in D['paint'].items():
        for s, v in d.items(): parts['p %s %s' % (q, s)] = v; how['p %s %s' % (q, s)] = 'follow'
    new, rep = st.settle(parts, load('route2_base2.npy'), (now, walk), how); T = {}; K = [s for s in D['things'] if D['things'][s]['t']]; P = np.concatenate([np.array(new['t ' + s]['t'], float) for s in K]); lo_, hi_ = P.min(1), P.max(1); g = st._touching(lo_, hi_, 1.0); first = np.unique(g, return_index=True, return_inverse=True); c = P[first[1]][first[2].reshape(-1)][:, 0]; sq = ['E%d_N%d' % (e, n) for e, n in np.c_[(488000 + c[:, 0] / 100) // 500 * 500, (168000 - c[:, 1] / 100) // 500 * 500].astype(int)]; i = 0
    for s in K: n = len(new['t ' + s]['t']); T[s] = dict(new['t ' + s], sq=sq[i:i + n]); i += n
    save('route2_now.json', dict(ground={s: t.tolist() for s, t in G.items()}, things=T, paint={q: {s: new['p %s %s' % (q, s)] for s in d} for q, d in D['paint'].items()})); return 'new ground moved at its edges by %.1f to %.1f cm (difference there, 5 to 95 %%: %s) | faces out %s, cut in two %d | lines and things: %s' % (lo, hi, np.round(np.nanpercentile(f.d, [5, 95]), 1).tolist(), {k[-24:]: len(v['gone']) for k, v in J.items()}, s1[1], st.words(rep))
def route2_lists():
    """stops7.json and lamps3_rows.json learn the six new places (w9_move_poles moves the pieces themselves)"""
    n = 0; M = load('route2_poles.json')['moves']
    for f, l in (('stops7.json', 'stops7'), ('lamps3_rows.json', 'lamps3')):
        p = os.path.join(HERE, f); J = json.load(open(p)); b = p[:-5] + '_before_r27.json'; k = 0
        for q in M:
            if q['list'] != l: continue
            for t in (J[q['sq']] if l == 'stops7' else J[q['sq']][q['what']]):
                x, y = (t['x'], t['y']) if l == 'stops7' else t[:2]
                if abs(x - q['at'][0]) < 6 and abs(y - q['at'][1]) < 6:
                    if l == 'stops7': t['x'], t['y'], t['z'] = q['to'][0], q['to'][1], q['z']
                    else: t[0], t[1] = q['to']
                    k += 1
        if k:
            if not os.path.exists(b): json.dump(json.load(open(p)), open(b, 'w'))
            json.dump(J, open(p + '.t', 'w')); os.replace(p + '.t', p)
        n += k
    return '%d of %d places written into the lists (0 = they were there already)' % (n, len(M))
def route2_later():
    D = load('route2_later.json'); M = near('route2'); vis, walk = st.faces(M); f = st.field(load('route2_base.npy'), (vis, walk)); save('route2_later_now.json', dict(ground={s: [[[p[0], p[1], round(p[2] + float(z), 2)] for p, z in zip(t, f(np.array(t, float)))] for t in v] for s, v in D['ground'].items()})); return 'faces %d' % sum(map(len, D['ground'].values()))
def courts():
    """the car park under the two tennis courts goes"""
    Z = load('small.json')['court_zone']; A, n = carve(near('courts'), Z['rings'], Z['tri'], ground); save('courts_cut.json', A); return 'faces out %s, cut in two %d' % ({k[-24:]: len(v['gone']) for k, v in A.items()}, n[1])
def grass(rings_done=False):
    """r27/grass13/keep_<square>.png (made in the cloud by next/int_rows/grass13.py) on the newest grass picture of each square that lies on this disk -> w3/grass13/T_Grass_D_<square>_w13.png, or _w33 when the rings' _w31 is there already (rings_pc.py finds a _w13 by itself when it comes later)"""
    import glob
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; B = os.path.dirname(HERE); v = '_w33' if rings_done else '_w13'; O = os.path.join(HERE, 'grass13'); os.makedirs(O, exist_ok=True); J = []; rep = []
    for f in sorted(glob.glob(os.path.join(R27, 'grass13', 'keep_*.png'))):
        q = os.path.basename(f)[5:-4]; own = 'T_Grass_D_' + q; L = []
        for a in glob.glob(os.path.join(HERE, 'grass*', own + '_w*.png')) + glob.glob(os.path.join(HERE, 'rings_grass_*', own + '_w*.png')) + [os.path.join(B, 'grass_v1', own + '.png')]:
            m = re.fullmatch(re.escape(own) + r'(?:_w(\d+))?\.png', os.path.basename(a)); n = int(m[1] or 0) if m else 99
            if os.path.isfile(a) and n not in (13, 33, 99): L.append((n, a))
        if not L: rep.append(q + ' has no picture'); continue
        n, a = max(L); A = np.array(Image.open(a)); K = np.array(Image.open(f))
        if A.shape != K.shape: raise RuntimeError('other size: %s %s, %s' % (a, A.shape, K.shape))
        R = np.minimum(A, K); g = os.path.join(O, own + v + '.png'); Image.fromarray(R).save(g); J.append(dict(name=own + v, file=g, like=own + ('_w%d' % n if n else ''))); rep.append('%s from _w%d %d m2' % (q, n, (int((A > 127).sum()) - int((R > 127).sum())) // 16))
    save('grass_job.json', J); return v, len(J), ' | '.join(rep)
