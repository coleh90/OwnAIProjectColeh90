"""t4: the data for the game.
  python -I scripts/t4_export.py net      -> out/traffic/traffic_net.bin (every lane and junction curve as a 3D polyline, Unreal cm) + work/lanes.pkl
  python -I scripts/t4_export.py 0800 ... -> out/traffic/traffic_0800.bin (vehicles: kind, colour, lanes, distance-against-time keys, where-is-who index) + work/veh_0800.pkl
Format (both files): 8 bytes magic, uint32 length of a JSON header, the header, then zlib of the arrays named in header['arrays'] = [[name, typecode, count], ...] one after another, little endian."""
import sys, os, pickle, math, json, zlib, struct, re, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np
OUT = T.OUT + '/traffic'; DTK = 0.5; TOL = 0.12; CELL = 250.0; BUCKET = 10.0; LCD = 12.0
CARW = [15, 10, 21, 16, 16, 8, 8, 3]   # grey, dark grey, black, blue, white, silver, red, green: the parked cars' shares (cars/out/unreal2/cars3.json)
VANW = [8, 3, 5, 6, 66, 10, 2, 0]      # ASSUMED: vans mostly white
KINDS = ['hatch', 'mini', 'family', 'suv', 'bigsuv', 'estate', 'saloon', 'mpv', 'van', 'panelvan']
def write(path, magic, head, arrays):
    import array
    blob = b''; lst = []
    for name, code, a in arrays:
        a = np.asarray(a).astype({'f': '<f4', 'H': '<u2', 'I': '<u4', 'B': 'u1', 'h': '<i2'}[code]); lst.append([name, code, int(a.size)]); blob += a.tobytes()
    head = dict(head, arrays=lst); h = json.dumps(head).encode(); z = zlib.compress(blob, 6)
    open(path, 'wb').write(magic + struct.pack('<I', len(h)) + h + z); print(os.path.basename(path), '%.2f MB' % (os.path.getsize(path) / 1e6), '(arrays %.1f MB before packing)' % (len(blob) / 1e6))
def simplify3(P, tol):
    keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True; st = [(0, len(P) - 1)]
    while st:
        a, b = st.pop()
        if b <= a + 1: continue
        d = P[b] - P[a]; n = np.linalg.norm(d); Q = P[a + 1:b] - P[a]
        dist = np.linalg.norm(np.cross(Q, d), axis=1) / n if n > 1e-9 else np.linalg.norm(Q, axis=1)
        k = int(np.argmax(dist))
        if dist[k] > tol: keep[a + 1 + k] = True; st.append((a, a + 1 + k)); st.append((a + 1 + k, b))
    return keep
def opening(z, k):
    from scipy.ndimage import minimum_filter1d, maximum_filter1d
    return maximum_filter1d(minimum_filter1d(z, 2 * k + 1, mode='nearest'), 2 * k + 1, mode='nearest')
def do_net():
    import sumolib
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/bn'); import heights
    os.makedirs(OUT, exist_ok=True); net = sumolib.net.readNet(T.WORK + '/net/town.net.xml', withInternal=True); G = heights.Ground()
    names = []; shapes = []; slen = []; wid = []
    for e in net.getEdges(withInternal=True):
        for l in e.getLanes(): names.append(l.getID()); shapes.append(np.array([p[:2] for p in l.getShape()], float)); slen.append(l.getLength()); wid.append(l.getWidth())
    # dense points, heights under both wheel tracks
    dense = []; idx = [0]
    for P in shapes:
        c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(1, int(math.ceil(c[-1] / 2.0))); s = np.unique(np.concatenate([np.linspace(0, c[-1], n + 1), c])); Q = np.c_[np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])]
        dense.append(Q); idx.append(idx[-1] + len(Q))
    dense = bend_round_parked(names, dense, wid)
    A = np.vstack(dense); nrm = np.zeros_like(A)
    for i, Q in enumerate(dense):
        d = np.gradient(Q, axis=0) if len(Q) > 1 else np.array([[1.0, 0]]); n = np.hypot(d[:, 0], d[:, 1]); n[n == 0] = 1; nrm[idx[i]:idx[i + 1]] = np.c_[-d[:, 1] / n, d[:, 0] / n]
    o = np.argsort((A[:, 0] // 1000) * 100 + A[:, 1] // 1000, kind='stable')     # square by square: the ground squares are big
    zl = np.empty(len(A)); zr = np.empty(len(A)); sl = np.empty(len(A), np.int8); sr = np.empty(len(A), np.int8)
    zl[o], sl[o] = G(A[o] + 0.75 * nrm[o]); zr[o], sr[o] = G(A[o] - 0.75 * nrm[o])
    z = (zl + zr) / 2; off = (sl != 0).astype(float) + (sr != 0)     # wheel tracks not on a road surface of the model
    lanes = {}; pts = []; start = [0]; cums = []; nfix = 0; offm = 0.0; totm = 0.0; offrows = []
    for i, Q in enumerate(dense):
        zz = z[idx[i]:idx[i + 1]].copy(); c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
        if len(zz) > 4:
            op = opening(zz, 8); bad = zz - op > 1.0          # a deck above this road (bridge): take the road underneath
            if bad.any() and not bad.all(): zz[bad] = np.interp(c[bad], c[~bad], zz[~bad]); nfix += int(bad.sum())
            zz = np.convolve(np.r_[zz[0], zz, zz[-1]], [0.25, 0.5, 0.25], 'valid')
        P3 = np.c_[Q, zz]; keep = simplify3(P3, 0.025); P3 = P3[keep]
        cg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P3[:, :2], axis=0), axis=1))])
        o2 = off[idx[i]:idx[i + 1]]; seg = np.diff(c); m = float((seg * (o2[:-1] + o2[1:]) / 4).sum()) if len(c) > 1 else 0.0; offm += m; totm += c[-1]
        if m > 3: offrows.append((names[i], round(m, 1), round(float(c[-1]), 1), round(float(Q[len(Q) // 2, 0])), round(float(Q[len(Q) // 2, 1]))))
        lanes[names[i]] = dict(i=i, P=P3, cum=cg, glen=float(cg[-1]), slen=float(slen[i]), w=float(wid[i]), off=m)
        pts.append(np.c_[(P3[:, 0] - 3000.0) * 100.0, (3000.0 - P3[:, 1]) * 100.0, P3[:, 2] * 100.0]); cums.append(cg * 100.0); start.append(start[-1] + len(P3))
    # which lane follows which (connections of the network, with the junction curves between)
    succ = collections.defaultdict(set); txt = open(T.WORK + '/net/town.net.xml').read()
    for m in re.finditer(r'<connection from="([^"]+)" to="([^"]+)" fromLane="(\d+)" toLane="(\d+)"(?: via="([^"]+)")?', txt):
        a = m.group(1) + '_' + m.group(3); b = m.group(2) + '_' + m.group(4); succ[a].add(m.group(5) or b)
    pickle.dump(dict(lanes=lanes, names=names, succ={k: sorted(v) for k, v in succ.items()}), open(T.WORK + '/lanes.pkl', 'wb'))
    write(OUT + '/traffic_net.bin', b'BRKTNET1', dict(what='lanes and junction curves of Bracknell as polylines, Unreal cm (x east, y south, z up); lane i = points start[i]..start[i+1]-1; cum = cm along the lane', lanes=len(names)), [('start', 'I', start), ('pts', 'f', np.vstack(pts)), ('cum', 'f', np.concatenate(cums)), ('width', 'B', np.round(np.array(wid) * 20))])
    with open(T.OUT + '/lanes_off_the_road.csv', 'w') as f:
        f.write('lane,metres of wheel track not on a road surface of the model,lane length,x,y\n')
        for r in sorted(offrows, key=lambda r: -r[1]): f.write('%s,%s,%s,%s,%s\n' % r)
    print('lanes', len(names), 'points', start[-1], 'km', totm / 1000, '| wheel-track km not on a road surface of the model: %.2f' % (offm / 1000), '| points under a deck mended', nfix)
AIR = 0.35; HALF = 1.0; RAMP = 12.0; ENDS = 5.0      # m: air at the mirrors, half a car with its mirrors, length of the ramps, taper to nothing at a lane's ends
def bend_round_parked(names, dense, wid):
    """Moves the line of every lane that traffic uses sideways where a parked car of the town stands in it (away from the kerb as a rule), with raised-cosine ramps; neighbours merge into one bend.
    What cannot be passed with AIR to spare goes to out/parked_cars_to_take_out.csv. Returns the new dense lines."""
    import glob, json
    from scipy.spatial import cKDTree
    K = json.load(open(T.ROOT + '/../cars/out/unreal_drive/drive_kinds.json'))['kinds']; info = pickle.load(open(T.WORK + '/net/edges.pkl', 'rb'))['info']; cars = []
    for gdir, dy in (('/home/claude/bracknell/houses/work/ground_tile_w2', 0.0), ('/home/claude/bracknell/houses_n/work/ground_tile_w1', 5000.0)):
        for f in sorted(glob.glob(gdir + '/g_*.pkl')):
            for k, c in enumerate(pickle.load(open(f, 'rb')).get('cars') or []):
                x, y, yaw = float(c[1]), float(c[2]) + dy, float(c[4])          # (kind, x, y, z, yaw in radians)
                if y > T.YMAX + 5: continue
                b = K.get(c[0], K['hatch'])['box']; hl = b['length'] / 200.0; hw = b['width'] / 200.0; ca, sa = math.cos(yaw), math.sin(yaw)
                cars.append(dict(kind=c[0], x=x, y=y, sq=os.path.basename(f), k=k, C=np.array([(x + ca * u - sa * w, y + sa * u + ca * w) for u, w in ((hl, hw), (hl, -hw), (-hl, -hw), (-hl, hw), (0, 0), (hl, 0), (-hl, 0))])))
    tree = cKDTree(np.array([(c['x'], c['y']) for c in cars])); used = None
    try:
        old = pickle.load(open(T.WORK + '/lanes.pkl', 'rb'))['lanes']; ui = set()
        for f in glob.glob(T.WORK + '/veh_*.pkl'):
            for q in pickle.load(open(f, 'rb')): ui.update(p[0] for p in q['pieces'])
        used = {n for n, v in old.items() if v['i'] in ui} if ui else None
    except Exception: used = None
    out = list(dense); bent = set(); take = {}; nlane = 0; worst = 0.0
    def ramp(u): return 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0.0, 1.0))
    for li, Q in enumerate(dense):
        n_ = names[li]
        if (used is not None and n_ not in used) or len(Q) < 3: continue
        near = set()
        for hit in tree.query_ball_point(Q[::2], 4.2): near.update(hit)
        if not near: continue
        c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); d = np.gradient(Q, axis=0); nn = np.hypot(d[:, 0], d[:, 1]); nn[nn == 0] = 1; tx = d / nn[:, None]; nr = np.c_[-tx[:, 1], tx[:, 0]]          # left of the direction of travel
        e = n_.rsplit('_', 1)[0]; i = info.get(e); lw = wid[li]
        if i is None: room_r = room_l = 1.6          # junction curve
        else:
            j = int(n_.rsplit('_', 1)[1]); off = (lw / 2 + j * lw) if not i['ow'] else ((i['n'] - 1) / 2.0 - j) * lw; left_kerb = (i['w'] / 2 - off) if not i['ow'] else (i['w'] / 2 - off)          # metres from this lane's line to the kerb on its left
            if not i['ow']: left_kerb = i['w'] / 2 - off; right_kerb = i['w'] / 2 + off
            else: left_kerb = i['w'] / 2 - off; right_kerb = i['w'] / 2 + off
            room_l = max(0.0, left_kerb - HALF); room_r = max(0.0, right_kerb - HALF)
        neg = np.zeros(len(Q)); pos = np.zeros(len(Q)); mine = []
        for ci in near:
            car = cars[ci]; S_ = []; D_ = []
            for pt in car['C']:
                k = int(np.argmin((Q[:, 0] - pt[0]) ** 2 + (Q[:, 1] - pt[1]) ** 2)); v = pt - Q[k]; S_.append(c[k] + v[0] * tx[k, 0] + v[1] * tx[k, 1]); D_.append(v[0] * nr[k, 0] + v[1] * nr[k, 1])
            s0, s1 = min(S_[:4]), max(S_[:4]); d0, d1 = min(D_[:4]), max(D_[:4]); dc = D_[4]
            if s1 < -0.5 or s0 > c[-1] + 0.5 or d0 > HALF + AIR or d1 < -(HALF + AIR): continue
            nr_ = d0 - (HALF + AIR); nl_ = d1 + (HALF + AIR)          # pass it on its right (away from the kerb: over the middle line if need be) or on its left
            if -nr_ <= room_r and (dc >= -0.3 or nl_ > room_l): need = nr_
            elif nl_ <= room_l: need = nl_
            else: take[ci] = 'no room to pass (%.1f m to the right or %.1f m to the left needed)' % (-nr_, nl_); continue
            g = need * ramp(1.0 - np.maximum(np.maximum(s0 - 2.0 - c, c - s1 - 2.0), 0.0) / RAMP); mine.append((ci, s0, s1, need))
            if need < 0: neg = np.minimum(neg, g)
            else: pos = np.maximum(pos, g)
        if not mine: continue
        both = (neg < -0.05) & (pos > 0.05)
        if both.any():          # parked on both sides of this lane: the one away from the kerb goes
            for ci, s0, s1, need in mine:
                if need > 0: take[ci] = 'parked cars on both sides'
            pos[:] = 0
        dl = (neg + pos) * ramp(c / ENDS) * ramp((c[-1] - c) / ENDS)
        for ci, s0, s1, need in mine:
            if ci in take: continue
            m = (c >= s0 - 1.0) & (c <= s1 + 1.0)
            if not m.any() or (np.abs(dl[m]) < abs(need) - 0.06).any(): take[ci] = 'too near the end of the lane (junction) for a bend'
            else: bent.add(ci)
        if np.abs(dl).max() > 0.02: out[li] = Q + nr * dl[:, None]; nlane += 1; worst = max(worst, float(np.abs(dl).max()))
    bent -= set(take)
    with open(T.OUT + '/parked_cars_to_take_out.csv', 'w') as f:
        f.write('x_ue_cm,y_ue_cm,part,why,x_town_m,y_town_m,ground square file,index in its cars list\n')
        for ci, why in sorted(take.items()): c_ = cars[ci]; f.write('%.1f,%.1f,SM_Car_%s,%s,%.2f,%.2f,%s,%d\n' % ((c_['x'] - 3000) * 100, (3000 - c_['y']) * 100, c_['kind'], why, c_['x'], c_['y'], c_['sq'], c_['k']))
    with open(T.OUT + '/parked_cars_bent_round.csv', 'w') as f:
        f.write('x_town_m,y_town_m,kind\n')
        for ci in sorted(bent): f.write('%.2f,%.2f,%s\n' % (cars[ci]['x'], cars[ci]['y'], cars[ci]['kind']))
    import collections as _c
    print('parked cars', len(cars), '| lanes bent', nlane, 'largest move %.2f m' % worst, '| parked cars bent round', len(bent), '| to take out', len(take), dict(_c.Counter(w.split(' (')[0] for w in take.values())))
    return out
def rdp_ts(t, s, tol):
    keep = np.zeros(len(t), bool); keep[0] = keep[-1] = True; st = [(0, len(t) - 1)]
    while st:
        a, b = st.pop()
        if b <= a + 1: continue
        e = np.abs(s[a + 1:b] - (s[a] + (s[b] - s[a]) * (t[a + 1:b] - t[a]) / (t[b] - t[a]))); k = int(np.argmax(e))
        if e[k] > tol: keep[a + 1 + k] = True; st.append((a, a + 1 + k)); st.append((a + 1 + k, b))
    return keep
def do_time(label):
    Lz = pickle.load(open(T.WORK + '/lanes.pkl', 'rb')); lanes = Lz['lanes']; succ = Lz['succ']
    Z = np.load(T.WORK + '/sim/' + label + '.npz'); V = Z['v']; L = Z['l']; Pp = Z['p']; N = Z['n']; LN = [str(x) for x in Z['lanes']]; vt = [str(x) for x in Z['vtype']]; nsteps = len(N)
    step = np.repeat(np.arange(nsteps), N); o = np.argsort(V, kind='stable'); V = V[o]; L = L[o]; Pp = Pp[o]; step = step[o]; bounds = np.flatnonzero(np.diff(V)) + 1; b0 = np.r_[0, bounds]; b1 = np.r_[bounds, len(V)]
    lid = np.array([lanes[n]['i'] for n in LN]); gl = np.array([lanes[n]['glen'] for n in LN]); sc = np.array([lanes[n]['glen'] / max(lanes[n]['slen'], 1e-6) for n in LN]); edge = [n.rsplit('_', 1)[0] for n in LN]
    sidx = {n: k for k, n in enumerate(LN)}
    def path(a, b, maxd=9, far=45.0):
        """lanes between a and b (names) through the connections, b included (short pieces of road and junction curves can be passed within one half second); None if none within `far` metres"""
        fr = [(a, [], 0.0)]
        for _ in range(maxd):
            nx = []
            for x, p, d in fr:
                for y in succ.get(x, ()):
                    if y == b: return p + [y]
                    d2 = d + lanes[y]['glen']
                    if d2 <= far: nx.append((y, p + [y], d2))
            fr = nx
            if not fr: break
        return None
    DROP = set(pickle.load(open(T.WORK + '/drop_%s.pkl' % label, 'rb'))['names']) if os.path.exists(T.WORK + '/drop_%s.pkl' % label) and os.environ.get('NO_DROP') != '1' else set()          # taken out by t5_filter.py (inside another car or a bus)
    rng = random.Random(int(label)); vehs = []; cut = 0; jumps = 0; nlc = 0
    for a, b in zip(b0, b1):
        v = int(V[a]); st = step[a:b]; ll = L[a:b]; pp = Pp[a:b].astype(float) * sc[ll]
        pieces = [(int(lid[ll[0]]), pp[0], 0.0, 0)]; s = np.zeros(b - a); cur_end = gl[ll[0]]; end = b - a
        for k in range(1, b - a):
            if st[k] != st[k - 1] + 1: end = k; cut += 1; break
            if ll[k] == ll[k - 1]: s[k] = s[k - 1] + max(0.0, pp[k] - pp[k - 1]); continue
            na, nb = LN[ll[k - 1]], LN[ll[k]]; rest = max(0.0, gl[ll[k - 1]] - pp[k - 1])
            if edge[ll[k]] == edge[ll[k - 1]]:       # change of lane on the same road
                s[k] = s[k - 1] + max(0.0, pp[k] - pp[k - 1]); pieces.append((int(lid[ll[k]]), pp[k], s[k], 1)); nlc += 1; continue
            p = path(na, nb)
            if p is None:
                # out of the junction into the lane beside and over to this one within the half second
                done = False
                for n2 in (edge[ll[k]] + '_%d' % j for j in range(8)):
                    if n2 == nb or n2 not in lanes: continue
                    p3 = path(na, n2)
                    if p3:
                        acc = s[k - 1] + rest
                        for n3 in p3[:-1]: pieces.append((lanes[n3]['i'], 0.0, acc, 0)); acc += lanes[n3]['glen']
                        pieces.append((lanes[n2]['i'], 0.0, acc, 0)); s[k] = acc + pp[k]; pieces.append((lanes[nb]['i'], pp[k], s[k], 1)); nlc += 1; done = True; break
                if done: continue
                # perhaps a change of lane and the end of the road in one step
                alt = [n for n in (edge[ll[k - 1]] + '_%d' % j for j in range(8)) if n in lanes and n != na]; p2 = None
                for n2 in alt:
                    p2 = path(n2, nb)
                    if p2: break
                if p2 and rest < 20:
                    s0 = s[k - 1]; pieces.append((lanes[n2]['i'], pp[k - 1], s0, 1)); nlc += 1; acc = s0 + rest
                    for n3 in p2[:-1]: pieces.append((lanes[n3]['i'], 0.0, acc, 0)); acc += lanes[n3]['glen']
                    pieces.append((lanes[nb]['i'], 0.0, acc, 0)); s[k] = acc + pp[k]; continue
                end = k; cut += 1; jumps += 1; break
            acc = s[k - 1] + rest
            for n3 in p[:-1]: pieces.append((lanes[n3]['i'], 0.0, acc, 0)); acc += lanes[n3]['glen']
            pieces.append((lanes[nb]['i'], 0.0, acc, 0)); s[k] = acc + pp[k]
        if end < 4: continue
        t = st[:end] * DTK; s = s[:end]; keep = rdp_ts(t, s, TOL)
        if s[-1] - s[0] < 0.5 and end < 40: continue
        kind = KINDS.index(vt[v]) if vt[v] in KINDS else 0
        if str(Z['veh'][v]) in DROP: continue
        vehs.append(dict(kind=kind, col=rng.choices(range(8), VANW if kind >= 8 else CARW)[0], seed=rng.randrange(256), t=t[keep], s=s[keep], pieces=[q for q in pieces if q[2] <= s[-1] + 1e-6], name=str(Z['veh'][v])))
    # arrays
    nv = len(vehs); kp = [0]; pc = [0]; kt = []; ks = []; pl = []; po = []; ps = []; pf = []
    for q in vehs:
        kt.append(np.round(q['t'] / DTK)); ks.append(q['s']); kp.append(kp[-1] + len(q['t']))
        for (li, p0, s0, f) in q['pieces']: pl.append(li); po.append(p0); ps.append(s0); pf.append(f)
        pc.append(pc[-1] + len(q['pieces']))
    # where is who: for each 10 s and each 250 m square the vehicles that touch it
    nb = int(math.ceil(nsteps * DTK / BUCKET)); nx = int(T.XMAX / CELL); ny = int(T.YMAX / CELL); cells = collections.defaultdict(set); byi = {v['i']: v for v in lanes.values()}
    def xy_at(q, sv):
        pcs = q['pieces']; k = 0
        for j in range(len(pcs)):
            if pcs[j][2] <= sv + 1e-9: k = j
            else: break
        li, p0, s0, f = pcs[k]; la = byi[li]; d = min(max(p0 + sv - s0, 0.0), la['glen']); return np.interp(d, la['cum'], la['P'][:, 0]), np.interp(d, la['cum'], la['P'][:, 1])
    for vi, q in enumerate(vehs):
        tt = np.arange(q['t'][0], q['t'][-1] + 1e-6, 2.5); ss = np.interp(tt, q['t'], q['s'])
        for t1, s1 in zip(tt, ss):
            x, y = xy_at(q, s1); cells[(int(t1 // BUCKET), min(nx - 1, max(0, int(x // CELL))), min(ny - 1, max(0, int(y // CELL))))].add(vi)
    # where a record begins or ends in the middle of the town (not at its edge, not with the 20 minutes): bit 1 begins so, bit 2 ends so; the player keeps such moments out of his sight
    fl = []; Tend = nsteps * DTK
    def mid(q, sv): x, y = xy_at(q, sv); return 60.0 < x < T.XMAX - 60.0 and 60.0 < y < T.YMAX - 60.0
    for q in vehs: fl.append((1 if q['t'][0] > 1.0 and mid(q, q['s'][0]) else 0) | (2 if q['t'][-1] < Tend - 2.0 and mid(q, q['s'][-1]) else 0))
    cs = [0]; cv = []
    for bk in range(nb):
        for j in range(ny):
            for i in range(nx): c = sorted(cells.get((bk, i, j), ())); cv += c; cs.append(cs[-1] + len(c))
    os.makedirs(OUT, exist_ok=True)
    head = dict(what='moving traffic, %s:%s + 20 min, Monday 14 Dec 2026 (simulated with Eclipse SUMO, demand fitted to DfT counts)' % (label[:2], label[2:]), clock=float(Z['t0']), seconds=nsteps * DTK, dt=DTK, vehicles=nv, kinds=KINDS,
                cell_m=CELL, bucket_s=BUCKET, nx=nx, ny=ny, buckets=nb, lc_blend_m=LCD, pos_unit_cm=2, note='vehicle i: keys key0[i]..key0[i+1]-1 (kt in steps of dt, ks metres driven); pieces pc0[i]..: lane pl, place on the lane po (units of 2 cm) where ks = ps (m), pf 1 = came over from the lane beside (blend over lc_blend_m each side); cell index: cs[(bucket*ny + j)*nx + i] .. into cv; x = (X_ue/100 + 3000), y = (3000 - Y_ue/100)')
    write(OUT + '/traffic_%s.bin' % label, b'BRKTVEH1', head, [('kind', 'B', [q['kind'] for q in vehs]), ('col', 'B', [q['col'] for q in vehs]), ('seed', 'B', [q['seed'] for q in vehs]), ('fl', 'B', fl), ('key0', 'I', kp), ('pc0', 'I', pc), ('kt', 'H', np.concatenate(kt)), ('ks', 'f', np.concatenate(ks)),
                                                        ('pl', 'H', pl), ('po', 'H', np.round(np.array(po) * 50)), ('ps', 'f', ps), ('pf', 'B', pf), ('cs', 'I', cs), ('cv', 'H', cv)])
    pickle.dump(vehs, open(T.WORK + '/veh_%s.pkl' % label, 'wb'))
    print(label, 'left out by the overlap filter', len(DROP), '| begin in mid-town', sum(1 for f in fl if f & 1), 'end in mid-town', sum(1 for f in fl if f & 2))
    print(label, 'vehicles', nv, 'keys', kp[-1], 'pieces', pc[-1], 'lane changes', nlc, '| records cut (teleport or jump)', cut, 'of them unexplained jumps', jumps)
if __name__ == '__main__':
    for a in sys.argv[1:]: do_net() if a == 'net' else do_time(a)
