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
def connections():
    """lane -> lanes that follow it"""
    succ = collections.defaultdict(set); txt = open(T.WORK + '/net/town.net.xml').read()
    for m in re.finditer(r'<connection from="([^"]+)" to="([^"]+)" fromLane="(\d+)" toLane="(\d+)"(?: via="([^"]+)")?', txt):
        a = m.group(1) + '_' + m.group(3); b = m.group(2) + '_' + m.group(4); succ[a].add(m.group(5) or b)
    return succ
def settle_short(names, dense, idx, zl, zr, TL, TR_, G):
    """lanes that lie wholly under or on a bridge (two road levels at every point): the level that meets their neighbours"""
    Zl = G.levels(np.vstack(TL)); amb = {}
    for i in range(len(dense)):
        q = Zl[idx[i]:idx[i + 1]]; two = q[:, 1] - q[:, 0] > 1.2
        if two.all(): amb[names[i]] = i
    if not amb: print('lanes wholly under or on a bridge: 0'); return
    succ = connections(); pred = collections.defaultdict(set); N = {n: i for i, n in enumerate(names)}; nfix = 0; Zr = G.levels(np.vstack([TR_[i] for i in amb.values()])); o = 0; at = {}
    for i in amb.values(): at[i] = Zr[o:o + len(TR_[i])]; o += len(TR_[i])
    for a, L in succ.items():
        for b in L: pred[b].add(a)
    done = set()
    for _ in range(4):
        for n, i in amb.items():
            if i in done: continue
            ends = [(0, float(zl[idx[N[p] + 1] - 1])) for p in pred[n] if p in N and (N[p] not in amb.values() or N[p] in done)] + [(-1, float(zl[idx[N[q]]])) for q in succ.get(n, ()) if q in N and (N[q] not in amb.values() or N[q] in done)]
            if not ends: continue
            q = Zl[idx[i]:idx[i + 1]]; lv = min((0, 1), key=lambda k: sum(abs(q[e, k] - z) for e, z in ends)); new = q[:, lv]
            if abs(new - zl[idx[i]:idx[i + 1]]).max() > .5: nfix += 1
            zl[idx[i]:idx[i + 1]] = new; r = at[i][:, lv]; zr[idx[i]:idx[i + 1]] = np.where(np.isnan(r), new, r); done.add(i)
    print('lanes wholly under or on a bridge:', len(amb), 'changed', nfix, 'left as they were', len(amb) - len(done), flush=True)
def do_net():
    import sumolib
    import heights          # ../buses/scripts/heights.py (mended 26 Dec: faces that are a point in plan no longer count as road)
    os.makedirs(OUT, exist_ok=True); net = sumolib.net.readNet(T.WORK + '/net/town.net.xml', withInternal=True); G = heights.Ground()
    names = []; shapes = []; slen = []; wid = []
    for e in net.getEdges(withInternal=True):
        for l in e.getLanes(): names.append(l.getID()); shapes.append(np.array([p[:2] for p in l.getShape()], float)); slen.append(l.getLength()); wid.append(l.getWidth())
    # dense points, heights under both wheel tracks
    dense = []; idx = [0]
    for P in shapes:
        c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(1, int(math.ceil(c[-1] / 2.0))); s = np.unique(np.concatenate([np.linspace(0, c[-1], n + 1), c])); Q = np.c_[np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])]
        dense.append(Q); idx.append(idx[-1] + len(Q))
    if T.REGION == 'town': dense = on_the_bridge(names, dense)          # the town's net of 25 December still has the road beside the bridge
    dense = bend_round_parked(names, dense, wid)
    if os.environ.get('LIST_ONLY') == '1': return
    A = np.vstack(dense); nrm = np.zeros_like(A)
    for i, Q in enumerate(dense):
        d = np.gradient(Q, axis=0) if len(Q) > 1 else np.array([[1.0, 0]]); n = np.hypot(d[:, 0], d[:, 1]); n[n == 0] = 1; nrm[idx[i]:idx[i + 1]] = np.c_[-d[:, 1] / n, d[:, 0] / n]
    # (crow_moving) each wheel track as a whole: where a bridge passes over it, or it runs over one, the level is the one that goes on without a jump (heights.Ground.tracks); before: any hit, then a filter for decks
    TL = [A[idx[i]:idx[i + 1]] + 0.75 * nrm[idx[i]:idx[i + 1]] for i in range(len(dense))]; TR_ = [A[idx[i]:idx[i + 1]] - 0.75 * nrm[idx[i]:idx[i + 1]] for i in range(len(dense))]
    zz_, ss_, ndp = G.tracks(TL + TR_); nl = len(dense); zl = np.concatenate(zz_[:nl]); zr = np.concatenate(zz_[nl:]); sl = np.concatenate(ss_[:nl]); sr = np.concatenate(ss_[nl:]); print('wheel tracks', 2 * nl, 'where the level had to be chosen:', ndp, flush=True)
    settle_short(names, dense, idx, zl, zr, TL, TR_, G)
    # (crow_moving) a wheel beside the road (verge, the edge of a subway ramp) takes the height of the other wheel's road, or of the middle of the lane
    one = (sl != 0) & (sr == 0); zl[one] = zr[one]; two_ = (sr != 0) & (sl == 0); zr[two_] = zl[two_]; b_ = np.nonzero((sl != 0) & (sr != 0))[0]
    if len(b_): zm = G.levels(A[b_])[:, :2]; r_ = (zl[b_] + zr[b_]) / 2; h_ = np.where(np.abs(zm[:, 0] - r_) < np.abs(zm[:, 1] - r_), zm[:, 0], zm[:, 1]); k_ = ~np.isnan(h_); zl[b_[k_]] = zr[b_[k_]] = h_[k_]; print('points with one wheel beside the road %d, both %d (there the middle of the lane is on the road: %d)' % (one.sum() + two_.sum(), len(b_), k_.sum()), flush=True)
    z = (zl + zr) / 2; off = (sl != 0).astype(float) + (sr != 0)     # wheel tracks not on a road surface of the model
    lanes = {}; pts = []; start = [0]; cums = []; nfix = 0; offm = 0.0; totm = 0.0; offrows = []
    for i, Q in enumerate(dense):
        zz = z[idx[i]:idx[i + 1]].copy(); c = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
        if len(zz) > 4:
            zz = np.convolve(np.r_[zz[0], zz, zz[-1]], [0.25, 0.5, 0.25], 'valid')
        P3 = np.c_[Q, zz]; keep = simplify3(P3, 0.025); P3 = P3[keep]
        cg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P3[:, :2], axis=0), axis=1))])
        o2 = off[idx[i]:idx[i + 1]]; seg = np.diff(c); m = float((seg * (o2[:-1] + o2[1:]) / 4).sum()) if len(c) > 1 else 0.0; offm += m; totm += c[-1]
        if m > 3: offrows.append((names[i], round(m, 1), round(float(c[-1]), 1), round(float(Q[len(Q) // 2, 0])), round(float(Q[len(Q) // 2, 1]))))
        lanes[names[i]] = dict(i=i, P=P3, cum=cg, glen=float(cg[-1]), slen=float(slen[i]), w=float(wid[i]), off=m)
        pts.append(np.c_[(P3[:, 0] - 3000.0) * 100.0, (3000.0 - P3[:, 1]) * 100.0, P3[:, 2] * 100.0]); cums.append(cg * 100.0); start.append(start[-1] + len(P3))
    # (crow_moving) places on a lane are kept in two bytes, 2 cm a step: 1,310 m.  A longer lane gets a second entry for what lies beyond TAIL metres; do_time() uses it for cars that come on to the lane there (in the data of 25 December 90 cars wrapped round to the lane's beginning)
    wid = list(wid); nn_ = len(names)
    for n_ in names[:nn_]:
        v = lanes[n_]
        if v['glen'] <= LONG: continue
        m_ = v['cum'] > TAIL + .01; p0_ = [np.interp(TAIL, v['cum'], v['P'][:, k]) for k in range(3)]; P3 = np.vstack([p0_, v['P'][m_]]); cg = np.r_[0.0, v['cum'][m_] - TAIL]; lanes[n_ + '~tail'] = dict(i=len(start) - 1, P=P3, cum=cg, glen=float(cg[-1]), slen=v['slen'] * float(cg[-1]) / v['glen'], w=v['w'], off=v['off'] * float(cg[-1]) / v['glen'], of=v['i'])
        pts.append(np.c_[(P3[:, 0] - 3000.0) * 100.0, (3000.0 - P3[:, 1]) * 100.0, P3[:, 2] * 100.0]); cums.append(cg * 100.0); start.append(start[-1] + len(P3)); wid.append(v['w']); print('lane too long for the file form, second entry from %.0f m on: %s (%.0f m)' % (TAIL, n_, v['glen']))
    succ = connections()          # which lane follows which (connections of the network, with the junction curves between)
    pickle.dump(dict(lanes=lanes, names=names, succ={k: sorted(v) for k, v in succ.items()}), open(T.WORK + '/lanes.pkl', 'wb'))
    write(OUT + '/traffic_net.bin', b'BRKTNET1', dict(what='lanes and junction curves of Bracknell and Crowthorne as polylines, Unreal cm (x east, y south, z up); lane i = points start[i]..start[i+1]-1; cum = cm along the lane', lanes=len(start) - 1), [('start', 'I', start), ('pts', 'f', np.vstack(pts)), ('cum', 'f', np.concatenate(cums)), ('width', 'B', np.round(np.array(wid) * 20))])
    with open(T.OUT + '/lanes_off_the_road.csv', 'w') as f:
        f.write('lane,metres of wheel track not on a road surface of the model,lane length,x,y\n')
        for r in sorted(offrows, key=lambda r: -r[1]): f.write('%s,%s,%s,%s,%s\n' % r)
    print('lanes', len(names), 'points', start[-1], 'km', totm / 1000, '| wheel-track km not on a road surface of the model: %.2f' % (offm / 1000), '')
def on_the_bridge(names, dense):
    """the town's own net (25 December) has New Forest Ride 2.9 to 3.9 m west of the hand-made bridge's tarmac: its lanes are moved over by as much as the road's middle line is (../buses/scripts/b1c_shift.py)"""
    import b1c_shift as DK
    c0, c1 = DK.C0, DK.C1; L = float(np.hypot(*(c1 - c0))); u = (c1 - c0) / L; n = np.array([-u[1], u[0]]); old = pickle.load(open('/home/claude/bracknell/next/buses_north/work/net_all.pkl', 'rb'))['links']; S_ = []; info = pickle.load(open(T.WORK + '/net/edges.pkl', 'rb'))['info']
    for l in old:
        P = np.asarray(l['P'], float)[:, :2]; s = (P - c0) @ u; d = (P - c0) @ n
        if l['nm'] == 'New Forest Ride' and ((s > -DK.RAMP) & (s < L + DK.RAMP) & (np.abs(d) < 12)).any(): c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, c[-1], .5); Q = np.c_[np.interp(q, c, P[:, 0]), np.interp(q, c, P[:, 1])]; S_.append(np.c_[(Q - c0) @ u, (Q - c0) @ n])
    S_ = np.vstack(S_); S_ = S_[(np.abs(S_[:, 1]) < 12) & (S_[:, 0] > -DK.RAMP - 2) & (S_[:, 0] < L + DK.RAMP + 2)]; S_ = S_[np.argsort(S_[:, 0])]; out = []; k = 0; m = 0.0
    for nm, Q in zip(names, dense):
        s = (Q - c0) @ u; d = (Q - c0) @ n; on = (s > -DK.RAMP) & (s < L + DK.RAMP); i = info.get(nm.rsplit('_', 1)[0])
        if on.any() and (i is None or i['nm'] == 'New Forest Ride'):
            d0 = np.interp(s, S_[:, 0], S_[:, 1]); near = on & (np.abs(d - d0) < 5.5)
            if near.any(): w = np.clip(np.minimum((s + DK.RAMP) / (DK.RAMP + 4.0), (L + DK.RAMP - s) / (DK.RAMP + 4.0)), 0, 1); w = w * w * (3 - 2 * w); mv = np.where(near, d0 * w, 0.0); Q = Q - n * mv[:, None]; k += 1; m = max(m, float(np.abs(mv).max()))
        out.append(Q)
    print('lanes moved on to the bridge of New Forest Ride: %d, by up to %.1f m' % (k, m)); return out
LONG = 1305.0; TAIL = 1200.0
AIR = 0.35; HALF = 1.0; RAMP = 12.0; ENDS = 5.0      # m: air at the mirrors, half a car with its mirrors, length of the ramps, taper to nothing at a lane's ends
def used_lanes(names):
    """names of the lanes that the simulated cars of any time use: from this work folder and, while its simulations are not all there, from those named in USED_ALSO (work_v1:work_town)"""
    import glob
    U = set()
    for d in [T.WORK] + [T.ROOT + '/' + q for q in os.environ.get('USED_ALSO', '').split(':') if q]:
        if not os.path.exists(d + '/lanes.pkl'): continue
        ui = set()
        for f in glob.glob(d + '/veh_*.pkl'):
            for q in pickle.load(open(f, 'rb')): ui.update(p[0] for p in q['pieces'])
        if ui: U |= {n for n, v in pickle.load(open(d + '/lanes.pkl', 'rb'))['lanes'].items() if v['i'] in ui}
    if os.environ.get('USED_ROUTES') == '1':          # every lane that a planned trip of any of the nine times may use (work/dem/*): known before the simulations are
        E_ = set()
        for f in glob.glob(T.WORK + '/dem/*/*.rou.xml'):
            for m in re.finditer(r'<route edges="([^"]+)"', open(f).read()): E_.update(m.group(1).split())
        U |= {n for n in names if n.rsplit('_', 1)[0] in E_}; k0 = len(U)
        for a_, L_ in connections().items():
            if a_.rsplit('_', 1)[0] not in E_: continue
            for b_ in L_:
                if b_.startswith(':'): U.add(b_)
        print('edges of all planned trips', len(E_), '| lanes', k0, 'and curves', len(U) - k0)
    U &= set(names); return U or None
def bend_round_parked(names, dense, wid):
    """Moves the line of every lane that traffic uses sideways where a parked car of the town stands in it (away from the kerb as a rule), with raised-cosine ramps; neighbours merge into one bend.
    What cannot be passed with AIR to spare goes to out/parked_cars_to_take_out.csv. Returns the new dense lines."""
    import glob, json
    from scipy.spatial import cKDTree
    K = json.load(open(T.DRIVE_KINDS))['kinds']; info = pickle.load(open(T.WORK + '/net/edges.pkl', 'rb'))['info']; cars = []
    for f, dx, dy, lst in T.parked_lists():
        if 1:
            for k, c in enumerate(lst):
                x, y, yaw = float(c[1]) + dx, float(c[2]) + dy, float(c[4])          # (kind, x, y, z, yaw in radians)
                b = K.get(c[0], K['hatch'])['box']; hl = b['length'] / 200.0; hw = b['width'] / 200.0; ca, sa = math.cos(yaw), math.sin(yaw)
                cars.append(dict(kind=c[0], x=x, y=y, sq=f, k=k, C=np.array([(x + ca * u - sa * w, y + sa * u + ca * w) for u, w in ((hl, hw), (hl, -hw), (-hl, -hw), (-hl, hw), (0, 0), (hl, 0), (-hl, 0))])))
    gone_ = T.ROOT + '/out_lists/parked_cars_to_take_out_%s.csv' % T.bl.GDIR.replace('ground_tile_', ''); GONE = None          # (crow_moving) the list that is agreed for a ground (the union of all nets, made with LIST_ONLY): those cars are not in the map any more
    if os.path.exists(gone_) and os.environ.get('LIST_ONLY') != '1':
        import csv
        GONE = {(r['ground square file'], int(r['index in its cars list'])) for r in csv.DictReader(open(gone_))}; n0 = len(cars); cars = [c for c in cars if (c['sq'], c['k']) not in GONE]; print('parked cars that are taken out of the map already:', n0 - len(cars), 'of', len(GONE), 'on the list')
    tree = cKDTree(np.array([(c['x'], c['y']) for c in cars])); used = used_lanes(names)
    print('lanes that cars use:', len(used) if used is not None else 'not known, all are taken', 'of', len(names))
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
            C_ = np.asarray(i['P'])[:, :2]; k_ = cKDTree(C_).query(Q)[1]; t_ = np.gradient(C_, axis=0) if len(C_) > 1 else np.array([[1.0, 0]]); m_ = np.hypot(t_[:, 0], t_[:, 1]); m_[m_ == 0] = 1; t_ = t_ / m_[:, None]          # (crow_moving) measured: how far left of the road's middle this lane runs (before: worked out from the lane's number, counted from the wrong side on two-way roads with two lanes a side)
            off = float(np.median((Q[:, 0] - C_[k_, 0]) * -t_[k_, 1] + (Q[:, 1] - C_[k_, 1]) * t_[k_, 0])); left_kerb = i['w'] / 2 - off; right_kerb = i['w'] / 2 + off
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
    tail = {v['of']: v['i'] for v in lanes.values() if 'of' in v}
    nv = len(vehs); kp = [0]; pc = [0]; kt = []; ks = []; pl = []; po = []; ps = []; pf = []
    for q in vehs:
        kt.append(np.round(q['t'] / DTK)); ks.append(q['s']); kp.append(kp[-1] + len(q['t']))
        for (li, p0, s0, f) in q['pieces']: far = p0 > LONG and li in tail; pl.append(tail[li] if far else li); po.append(p0 - TAIL if far else p0); ps.append(s0); pf.append(f)
        pc.append(pc[-1] + len(q['pieces']))
    assert not po or max(po) * 50 < 65535, 'a lane is too long for the file form'
    # where is who: for each 10 s and each 250 m square the vehicles that touch it
    nb = int(math.ceil(nsteps * DTK / BUCKET)); nx = int((T.XMAX - T.XMIN) / CELL); ny = int((T.YMAX - T.YMIN) / CELL); cells = collections.defaultdict(set); byi = {v['i']: v for v in lanes.values()}
    def xy_at(q, sv):
        pcs = q['pieces']; k = 0
        for j in range(len(pcs)):
            if pcs[j][2] <= sv + 1e-9: k = j
            else: break
        li, p0, s0, f = pcs[k]; la = byi[li]; d = min(max(p0 + sv - s0, 0.0), la['glen']); return np.interp(d, la['cum'], la['P'][:, 0]), np.interp(d, la['cum'], la['P'][:, 1])
    for vi, q in enumerate(vehs):
        tt = np.arange(q['t'][0], q['t'][-1] + 1e-6, 2.5); ss = np.interp(tt, q['t'], q['s'])
        for t1, s1 in zip(tt, ss):
            x, y = xy_at(q, s1); cells[(int(t1 // BUCKET), min(nx - 1, max(0, int((x - T.XMIN) // CELL))), min(ny - 1, max(0, int((y - T.YMIN) // CELL))))].add(vi)
    # where a record begins or ends in the middle of the town (not at its edge, not with the 20 minutes): bit 1 begins so, bit 2 ends so; the player keeps such moments out of his sight
    fl = []; Tend = nsteps * DTK
    def mid(q, sv): x, y = xy_at(q, sv); return bool(T.drawn(x, y)) and T.edge_dist(x, y) > 60.0
    for q in vehs: fl.append((1 if q['t'][0] > 1.0 and mid(q, q['s'][0]) else 0) | (2 if q['t'][-1] < Tend - 2.0 and mid(q, q['s'][-1]) else 0))
    cs = [0]; cv = []
    for bk in range(nb):
        for j in range(ny):
            for i in range(nx): c = sorted(cells.get((bk, i, j), ())); cv += c; cs.append(cs[-1] + len(c))
    os.makedirs(OUT, exist_ok=True)
    head = dict(what='moving traffic, %s:%s + 20 min, Monday 14 Dec 2026 (simulated with Eclipse SUMO, demand fitted to DfT counts)' % (label[:2], label[2:]), clock=float(Z['t0']), seconds=nsteps * DTK, dt=DTK, vehicles=nv, kinds=KINDS,
                cell_m=CELL, bucket_s=BUCKET, x0=T.XMIN, y0=T.YMIN, rects=[list(r) for r in T.RECTS], nx=nx, ny=ny, buckets=nb, lc_blend_m=LCD, pos_unit_cm=2, note='vehicle i: keys key0[i]..key0[i+1]-1 (kt in steps of dt, ks metres driven); pieces pc0[i]..: lane pl, place on the lane po (units of 2 cm) where ks = ps (m), pf 1 = came over from the lane beside (blend over lc_blend_m each side); cell index: cs[(bucket*ny + j)*nx + i] .. into cv; x = (X_ue/100 + 3000 - x0), y = (3000 - Y_ue/100 - y0), metres from the box corner; rects = the drawn parts in town metres (E - 485000, N - 165000)')
    write(OUT + '/traffic_%s.bin' % label, b'BRKTVEH1', head, [('kind', 'B', [q['kind'] for q in vehs]), ('col', 'B', [q['col'] for q in vehs]), ('seed', 'B', [q['seed'] for q in vehs]), ('fl', 'B', fl), ('key0', 'I', kp), ('pc0', 'I', pc), ('kt', 'H', np.concatenate(kt)), ('ks', 'f', np.concatenate(ks)),
                                                        ('pl', 'H', pl), ('po', 'H', np.minimum(65535, np.round(np.array(po) * 50))), ('ps', 'f', ps), ('pf', 'B', pf), ('cs', 'I', cs), ('cv', 'H', cv)])
    pickle.dump(vehs, open(T.WORK + '/veh_%s.pkl' % label, 'wb'))
    print(label, 'left out by the overlap filter', len(DROP), '| begin in mid-town', sum(1 for f in fl if f & 1), 'end in mid-town', sum(1 for f in fl if f & 2))
    print(label, 'vehicles', nv, 'keys', kp[-1], 'pieces', pc[-1], 'lane changes', nlc, '| records cut (teleport or jump)', cut, 'of them unexplained jumps', jumps)
if __name__ == '__main__':
    for a in sys.argv[1:]: do_net() if a == 'net' else do_time(a)
