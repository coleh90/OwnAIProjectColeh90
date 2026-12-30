"""l5: from the simulated hour to the game's file (job 30).   python3 l5_export.py 0800 [names of cars to leave out: file]   -> work/traffic_0800.bin

The form is that of ../now/traffic_1730.bin (scripts/t4_export.py says what stands where), the lanes are those of ../now/traffic_net.bin.  Every half second SUMO says on which lane a car is and
how far along; here the lanes between are filled in, metres driven are worked out on our own streets, and what lies on a straight line to 12 cm is left out."""
import collections, json, gzip, math, os, random, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'odd')]; import l1_lines as L1, recording as RC
WORK = L1.WORK; DTK = .5; TOL = .12; CELL, BUCKET, LCD = 250.0, 10.0, 12.0; XMIN, YMIN, XMAX, YMAX = -3000.0, -2000.0, 5000.0, 7000.0; RECTS = [(0.0, 0.0, 5000.0, 7000.0), (-3000.0, -2000.0, 2000.0, 0.0), (-1000.0, 0.0, 0.0, 1000.0)]
KINDS = ['hatch', 'mini', 'family', 'suv', 'bigsuv', 'estate', 'saloon', 'mpv', 'van', 'panelvan']; CARW = [15, 10, 21, 16, 16, 8, 8, 3]; VANW = [8, 3, 5, 6, 66, 10, 2, 0]
def write(path, magic, head, arrays):
    blob = b''; lst = []
    for name, code, a in arrays: a = np.asarray(a).astype(RC.CODE[code]); lst.append([name, code, int(a.size)]); blob += a.tobytes()
    h = json.dumps(dict(head, arrays=lst)).encode(); open(path, 'wb').write(magic + struct.pack('<I', len(h)) + h + zlib.compress(blob, 9)); return os.path.getsize(path) / 1e6
def thin(t, s, tol):
    keep = np.zeros(len(t), bool); keep[0] = keep[-1] = True; st = [(0, len(t) - 1)]
    while st:
        a, b = st.pop()
        if b <= a + 1: continue
        e = np.abs(s[a + 1:b] - (s[a] + (s[b] - s[a]) * (t[a + 1:b] - t[a]) / (t[b] - t[a]))); k = int(np.argmax(e))
        if e[k] > tol: keep[a + 1 + k] = True; st += [(a, a + 1 + k), (a + 1 + k, b)]
    return keep
class Lanes:
    def __init__(s):
        J = json.load(gzip.open(os.path.join(HERE, 'lanes.json.gz'))); s.names = [l[0] for l in J['lanes']]; s.i = {n: k for k, n in enumerate(s.names)}; s.glen = np.array([l[1] for l in J['lanes']]); s.slen = np.array([l[2] for l in J['lanes']]); s.next = J['next']; s.memo = {}; s.edge = [n.rsplit('_', 1)[0] for n in s.names]; s.beside = collections.defaultdict(list)
        for n in s.names: s.beside[n.rsplit('_', 1)[0]].append(n)
        s.bent = json.load(open(os.path.join(WORK, 'exits.json'))); s.bent.pop('bus', None)          # the bent exits of l2_net: {exit curve: [the ring's own curve, metres on it, metres along the exit curve where the change is, length of both]}
        for b, (a, c, q, m) in s.bent.items():
            ring = next(k for k in s.names if a in s.next.get(k, ())); s.next[ring] = [b] + [x for x in s.next[ring] if x != b]; old = next(k for k in s.names if k != ring and b in s.next.get(k, ())); s.next[old] = [x for x in s.next[old] if x != b]; s.glen[s.i[b]] = s.slen[s.i[b]] = m
    def pieces(s, n, at, driven, change):
        """how the game draws a lane: [(number, metres along it, metres driven there, 1 = change of lane)]"""
        if n not in s.bent: return [(s.i[n], at, driven, change)]
        a, c, q, m = s.bent[n]; return [(s.i[a], at, driven, change), (s.i[n], q, driven + c - at, 1)] if at < c - .5 else [(s.i[n], q + at - c, driven, 1)]
    def path(s, a, b, maxd=12, far=60.0):
        """the lanes from a to b, b included; None if none within so many metres"""
        k = (a, b)
        if k in s.memo: return s.memo[k]
        fr = [(a, [], 0.0)]; out = None
        for _ in range(maxd):
            nx = []
            for x, p, d in fr:
                for y in s.next.get(x, ()):
                    if y == b: out = p + [y]; break
                    d2 = d + s.glen[s.i[y]]
                    if d2 <= far: nx.append((y, p + [y], d2))
                if out: break
            if out: break
            fr = nx
        s.memo[k] = out; return out
def drawn(x, y): return any(a <= x <= c and b <= y <= d for a, b, c, d in RECTS)
def well_in(x, y, m=60.0): return drawn(x, y) and all(drawn(x + u, y + v) for u, v in ((m, 0), (-m, 0), (0, m), (0, -m)))
def main(label, drop=()):
    L = Lanes(); N = RC.Net(); Z = np.load(os.path.join(WORK, 'sim_%s.npz' % label)); V, I, P, C = Z['v'], Z['l'], Z['p'], Z['n']; LN = [str(x) for x in Z['lanes']]; vt = [str(x) for x in Z['vtype']]; names = [str(x) for x in Z['veh']]; nsteps = len(C); step = np.repeat(np.arange(nsteps), C); o = np.argsort(V, kind='stable'); V, I, P, step = V[o], I[o], P[o], step[o]; b0 = np.r_[0, np.flatnonzero(np.diff(V)) + 1]; b1 = np.r_[b0[1:], len(V)]
    lid = np.array([L.i[n] for n in LN]); gl = L.glen[lid]; sc = gl / np.maximum(L.slen[lid], 1e-6); edge = [L.edge[k] for k in lid]; rng = random.Random(int(label)); vehs = []; cut = jumps = nlc = 0; drop = set(drop)
    for a, b in zip(b0, b1):
        v = int(V[a]); st, ll = step[a:b], I[a:b]; pp = P[a:b].astype(float) * sc[ll]; n = b - a; s = np.zeros(n); pieces = [(int(lid[ll[0]]), pp[0], 0.0, 0)] if LN[ll[0]] not in L.bent else L.pieces(LN[ll[0]], pp[0], 0.0, 0); end = n; ch = np.flatnonzero((np.diff(ll) != 0) | (np.diff(st) != 1)) + 1; prev = 0
        for k in list(ch) + [n]:          # between two changes of lane the metres driven are simply the metres along it
            if k > prev + 1: s[prev + 1:k] = s[prev] + np.maximum.accumulate(np.maximum(0.0, pp[prev + 1:k] - pp[prev]))
            if k == n: break
            if st[k] != st[k - 1] + 1: end = k; cut += 1; break
            na, nb = LN[ll[k - 1]], LN[ll[k]]; rest = max(0.0, gl[ll[k - 1]] - pp[k - 1]); prev = k
            if edge[ll[k]] == edge[ll[k - 1]] and pp[k] >= pp[k - 1] - 3: s[k] = s[k - 1] + max(0.0, pp[k] - pp[k - 1]); pieces += L.pieces(LN[ll[k]], pp[k], s[k], 1); nlc += 1; continue
            p = L.path(na, nb); side = None
            if p is None:          # a change of lane and the end of the road in one half second, before it or after it
                for n2 in L.beside[edge[ll[k]]]:
                    p3 = L.path(na, n2) if n2 != nb else None
                    if p3: side = ('after', n2, p3); break
                if side is None and rest < 20:
                    for n2 in L.beside[edge[ll[k - 1]]]:
                        p3 = L.path(n2, nb) if n2 != na else None
                        if p3: side = ('before', n2, p3); break
                if side is None: end = k; cut += 1; jumps += 1; break
                p = side[2]
            acc = s[k - 1]
            if side and side[0] == 'before': pieces.append((L.i[side[1]], pp[k - 1], acc, 1)); nlc += 1
            acc += rest
            for q in p[:-1]: pieces += L.pieces(q, 0.0, acc, 0); acc += L.glen[L.i[q]]
            pieces += L.pieces(p[-1], 0.0, acc, 0); s[k] = acc + pp[k]
            if side and side[0] == 'after': pieces.append((L.i[nb], pp[k], s[k], 1)); nlc += 1
        if end < 4: continue
        t = st[:end] * DTK; s = s[:end]
        if s[-1] - s[0] < .5 and end < 40 or names[v] in drop: continue
        keep = thin(t, s, TOL); kind = KINDS.index(vt[v]) if vt[v] in KINDS else 0
        vehs.append(dict(kind=kind, col=rng.choices(range(8), VANW if kind >= 8 else CARW)[0], seed=rng.randrange(256), t=t[keep], s=s[keep], pieces=[q for q in pieces if q[2] <= s[-1] + 1e-6], name=names[v]))
    kp, pc, kt, ks, pl, po, ps, pf = [0], [0], [], [], [], [], [], []
    for q in vehs:
        kt.append(np.round(q['t'] / DTK)); ks.append(q['s']); kp.append(kp[-1] + len(q['t'])); L4 = q['pieces']; pl += [x[0] for x in L4]; po += [x[1] for x in L4]; ps += [x[2] for x in L4]; pf += [x[3] for x in L4]; pc.append(pc[-1] + len(L4))
    assert max(po) * 50 < 65535, 'a lane is too long for the file form'
    kt, ks, pl, po, ps, pf = np.concatenate(kt), np.concatenate(ks), np.array(pl), np.array(po), np.array(ps), np.array(pf); nb = int(math.ceil(nsteps * DTK / BUCKET)); nx, ny = int((XMAX - XMIN) / CELL), int((YMAX - YMIN) / CELL); cells = collections.defaultdict(set); fl = []; Tend = nsteps * DTK
    for vi, q in enumerate(vehs):
        tt = np.arange(q['t'][0], q['t'][-1] + 1e-6, 2.5); m = np.interp(tt, q['t'], q['s']); a, b = pc[vi], pc[vi + 1]; k = a + np.clip(np.searchsorted(ps[a:b], m + 1e-9, side='right') - 1, 0, None); X = N.at(pl[k], (po[k] + m - ps[k]) * 100.0); x, y = X[:, 0] / 100 + 3000, 3000 - X[:, 1] / 100
        for z in set(zip((tt // BUCKET).astype(int).tolist(), np.clip((x - XMIN) // CELL, 0, nx - 1).astype(int).tolist(), np.clip((y - YMIN) // CELL, 0, ny - 1).astype(int).tolist())): cells[z].add(vi)
        fl.append((1 if q['t'][0] > 1.0 and well_in(x[0], y[0]) else 0) | (2 if q['t'][-1] < Tend - 2.0 and well_in(x[-1], y[-1]) else 0))
    cs, cv = [0], []
    for bk in range(nb):
        for j in range(ny):
            for i in range(nx): c = sorted(cells.get((bk, i, j), ())); cv += c; cs.append(len(cv))
    head = dict(what='moving traffic, %s:%s + %d min, Monday 14 Dec 2026 (simulated with Eclipse SUMO, demand fitted to DfT counts) | job 30: traffic lights that change, buses of day c3 in the simulation' % (label[:2], label[2:], round(nsteps * DTK / 60)), clock=float(Z['t0']), seconds=nsteps * DTK, dt=DTK, vehicles=len(vehs), kinds=KINDS, cell_m=CELL, bucket_s=BUCKET, x0=XMIN, y0=YMIN, rects=[list(r) for r in RECTS], nx=nx, ny=ny, buckets=nb, lc_blend_m=LCD, pos_unit_cm=2,
                note='as ../now/traffic_1730.bin; lights_%s.bin says what every light shows at the same seconds' % label)
    mb = write(os.path.join(WORK, 'traffic_%s.bin' % label), b'BRKTVEH1', head, [('kind', 'B', [q['kind'] for q in vehs]), ('col', 'B', [q['col'] for q in vehs]), ('seed', 'B', [q['seed'] for q in vehs]), ('fl', 'B', fl), ('key0', 'I', kp), ('pc0', 'I', pc), ('kt', 'H', kt), ('ks', 'f', ks), ('pl', 'H', pl), ('po', 'H', np.minimum(65535, np.round(po * 50))), ('ps', 'f', ps), ('pf', 'B', pf), ('cs', 'I', cs), ('cv', 'H', cv)])
    json.dump([q['name'] for q in vehs], open(os.path.join(WORK, 'names_%s.json' % label), 'w'))
    print('%s: %d vehicles, %d keys, %d pieces, %d changes of lane, %d records cut (%d of them jumps), %d left out, %.1f MB' % (label, len(vehs), len(kt), len(pl), nlc, cut, jumps, len(drop), mb)); return vehs
if __name__ == '__main__': main(sys.argv[1], json.load(open(sys.argv[2])) if len(sys.argv) > 2 else ())
