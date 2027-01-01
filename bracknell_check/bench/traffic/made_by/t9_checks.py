"""t9: the checks for one time of day, on the data the game gets (positions through traffic_r1's own functions).
Out: out/checks/flows_<label>.csv, out/checks/checks_<label>.txt, one line in out/checks/summary.csv
Run: python -I scripts/t9_checks.py 0800 [...]     |  python -I scripts/t9_checks.py parked   (parked cars that stand in a driving lane)"""
import sys, os, pickle, math, re, csv, collections, glob, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import tcommon as T, numpy as np
sys.path.insert(0, T.ROOT + '/standin/game'); sys.path.insert(0, T.OUT); import unreal as U, traffic_r1 as TR
from scipy.spatial import cKDTree
CH = T.OUT + '/checks'; os.makedirs(CH, exist_ok=True)
def edgedata(label):
    R = {}
    for m in re.finditer(r'<edge id="([^"]+)"([^>]*)/>', open(T.WORK + '/sim/%s_ed.xml' % label).read()): R[m.group(1)] = {k: float(v) for k, v in re.findall(r'(\w+)="([^"]*)"', m.group(2))}
    return R
def sat(a, b):
    """do two rectangles (x, y, c, s, hl, hw) overlap (arrays)"""
    ok = np.ones(len(a[0]), bool)
    for (x1, y1, c1, s1, l1, w1), (x2, y2, c2, s2, l2, w2) in ((a, b), (b, a)):
        dx = x2 - x1; dy = y2 - y1
        for ax, ay, half in ((c1, s1, l1), (-s1, c1, w1)):
            d = np.abs(dx * ax + dy * ay); r2 = np.abs((c2 * ax + s2 * ay)) * l2 + np.abs((-s2 * ax + c2 * ay)) * w2; ok &= d < half + r2
    return ok
def main(label):
    info = pickle.load(open(T.WORK + '/net/edges.pkl', 'rb'))['info']; out = []; say = lambda *a: (out.append(' '.join(str(x) for x in a)), print(out[-1]))
    say('CHECKS %s:%s to +20 min, Monday 14 December 2026 (simulated)' % (label[:2], label[2:]))
    # 1. counted against simulated
    sys.path.insert(0, HERE); import t2_demand as D2
    ED = edgedata(label); fr = D2.frac_at(label); rows = []; trunk = [(d.get('sampledSeconds', 0), d.get('speed', 0)) for e, d in ED.items() if e in info and info[e]['ref'] == 'A322' and not info[e]['rb'] and info[e]['len'] > 150]; a322 = sum(a * b for a, b in trunk) / max(sum(a for a, b in trunk), 1e-9) * 2.237
    for c in D2.count_edges(info):
        e = c['edge']; want = (int(c['cars']) + int(c['lgvs'])) * fr; d = ED.get(e, {}); got = (d.get('entered', 0) + d.get('departed', 0)) * 3.0; geh = math.sqrt(2 * (got - want) ** 2 / max(got + want, 1e-9)); rows.append([c['count_point_id'], c['road_name'], c['nm'], c['dir'], c['year'], c['method'], int(c['cars']) + int(c['lgvs']), round(want), round(got), round(got - want), round(geh, 1), round(d.get('speed', 0) * 2.237, 1) if d else ''])
    with open(CH + '/flows_%s.csv' % label, 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['count point', 'road', 'our name', 'direction', 'year', 'DfT method', 'AADF cars+vans (counted/estimated by DfT)', 'wanted veh/h at this time (AADF x hourly share, share partly ASSUMED)', 'simulated veh/h (20 min x 3)', 'difference', 'GEH', 'simulated mph there']); w.writerows(rows)
    W = np.array([r[7] for r in rows], float); G = np.array([r[8] for r in rows], float); geh = np.array([r[10] for r in rows])
    dm = pickle.load(open(T.WORK + '/dem/%s/demand.pkl' % label, 'rb')); say('0. demand put on the roads: %.0f%% of what the counts give for this time (share of the day in an hour %.4f, limited to %.4f)' % (100 * dm['frac'] / dm.get('frac_real', dm['frac']), dm.get('frac_real', dm['frac']), dm['frac']))
    say('1. flows at %d DfT points x directions: wanted %d veh/h in all, simulated %d (%.0f%%); GEH under 5 at %d of %d, under 10 at %d; worst: %s' % (len(rows), W.sum(), G.sum(), 100 * G.sum() / max(W.sum(), 1), (geh < 5).sum(), len(rows), (geh < 10).sum(), '; '.join('%s %s %s wanted %d got %d' % (r[1], r[2], r[3], r[7], r[8]) for r in sorted(rows, key=lambda r: -r[10])[:3])))
    say('   A322, pieces over 150 m between junctions: mean %.0f mph' % a322)
    # 2. speeds by class
    cl = collections.defaultdict(lambda: [0.0, 0.0, 0.0])
    for e, d in ED.items():
        i = info.get(e)
        if i and d.get('sampledSeconds', 0) > 0: q = cl[i['cls'] if not i['rb'] else 'roundabout']; q[0] += d['sampledSeconds']; q[1] += d['sampledSeconds'] * d.get('speed', 0); q[2] += d['sampledSeconds'] * i['mph']
    say('2. mean speed (mph; limit of the roads driven): ' + ', '.join('%s %.0f (%.0f)' % (k, q[1] / q[0] * 2.237, q[2] / q[0]) for k, q in sorted(cl.items(), key=lambda kv: -kv[1][0]) if q[0] > 600))
    # 3. queues: most vehicles standing on one road piece at one moment
    Z = np.load(T.WORK + '/sim/' + label + '.npz'); V = Z['v']; L = Z['l']; Pp = Z['p']; N = Z['n']; LN = [str(x) for x in Z['lanes']]; step = np.repeat(np.arange(len(N)), N); o = np.argsort(V, kind='stable'); V = V[o]; L = L[o]; Pp = Pp[o]; step = step[o]
    still = np.zeros(len(V), bool); still[1:] = (V[1:] == V[:-1]) & (L[1:] == L[:-1]) & (np.abs(Pp[1:] - Pp[:-1]) < 0.05)
    edge_of = np.array([hash(n.rsplit('_', 1)[0]) for n in LN]); names = {hash(n.rsplit('_', 1)[0]): n.rsplit('_', 1)[0] for n in LN}; m = still & (step % 20 == 0); key = edge_of[L[m]]; st = step[m]; best = {}
    if m.any():
        pair, cnt = np.unique(np.stack([key, st], 1), axis=0, return_counts=True)
        for (k, s_), c in zip(pair, cnt):
            if c > best.get(k, (0, 0))[0]: best[k] = (int(c), int(s_))
    top = sorted(best.items(), key=lambda kv: -kv[1][0])[:6]; qs = []
    for k, (c, s_) in top:
        e = names[k]; i = info.get(e); qs.append('%d standing on %s (%s, %d lanes, %d m long, at x %d y %d) %d s in' % (c, (i['nm'] or i['ref'] or e) if i else 'a junction', e, i['n'] if i else 0, i['len'] if i else 0, i['P'][-1][0] if i else 0, i['P'][-1][1] if i else 0, s_ / 2))
    say('3. longest queues: ' + ('; '.join(qs) if qs else 'none: nobody stands still'))
    ss = open(T.WORK + '/sim/%s.log' % label).read(); tp = re.search(r'Teleports: (\d+)', ss); say('   vehicles the simulation gave up on after 3 min of waiting (taken out, their record ends there): %s; inserted %s' % (tp.group(1) if tp else 0, re.search(r'Inserted: (\d+)', ss).group(1)))
    # 4. overlaps, from the game's data and the player's own arithmetic, every half second (as t5_filter.py: outlines 0.15 m slimmer; buses of the timetable too)
    import t5_filter as F5
    pairs, bush, where, vm = F5.overlaps(label); Vh = TR.S['veh']; A = Vh['A']; nv = Vh['h']['vehicles']; K0 = A['key0']; over = {k: c for k, c in pairs.items() if c > 0.5}
    dp = pickle.load(open(T.WORK + '/drop_%s.pkl' % label, 'rb')) if os.path.exists(T.WORK + '/drop_%s.pkl' % label) else dict(names=[], of=nv)
    say('4. overlaps (outlines 0.15 m slimmer, every half second, %d vehicle-seconds): taken out by the filter %d of %d vehicles; left: %d pairs over 0.5 s (%.1f pair-seconds in all pairs, %d pairs touch for one half second), %d vehicles inside a bus (%.1f s); %s' % (vm, len(dp['names']), dp.get('of', nv), len(over), sum(pairs.values()), len(pairs) - len(over), len(bush), sum(bush.values()), '; '.join('%.1f s at x %d y %d' % (c, where[k][0], where[k][1]) for k, c in pairs.most_common(3)) or 'none'))
    with open(CH + '/overlaps_%s.csv' % label, 'w') as f:
        f.write('vehicle a,vehicle b (or bus),seconds,x,y,first second\n')
        for k, c in pairs.most_common(): f.write('%d,%d,%.1f,%.0f,%.0f,%.1f\n' % (k[0], k[1], c, *where[k]))
        for k, c in bush.most_common(): f.write('%d,bus,%.1f,%.0f,%.0f,%.1f\n' % (k, c, *where[k]))
    # 5. wheels on the road, 6. nobody on the right
    Lz = pickle.load(open(T.WORK + '/lanes.pkl', 'rb')); byi = {v['i']: (n, v) for n, v in Lz['lanes'].items()}; PS = A['ps']; PL = A['pl']; PC = A['pc0']; KS = A['ks']; drv = collections.Counter()
    for i in range(nv):
        s0 = KS[K0[i]]; s1 = KS[K0[i + 1] - 1]
        for k in range(PC[i], PC[i + 1]):
            a = max(PS[k], s0); b = min(PS[k + 1], s1) if k + 1 < PC[i + 1] else s1
            if b > a: drv[PL[k]] += b - a
    tot = sum(drv.values()); offm = sum(d * min(1.0, byi[l][1]['off'] / max(byi[l][1]['glen'], 1e-6)) for l, d in drv.items()); wrong = 0.0; nwrong = 0
    for l, d in drv.items():
        n, la = byi[l]; e = n.rsplit('_', 1)[0]; i = info.get(e)
        if not i or i['ow']: continue
        P = la['P']; k = len(P) // 2; C = i['P']; j = int(np.argmin(np.hypot(C[:, 0] - P[k, 0], C[:, 1] - P[k, 1]))); a = C[min(j + 1, len(C) - 1)] - C[max(j - 1, 0)]; side = a[0] * (P[k, 1] - C[j, 1]) - a[1] * (P[k, 0] - C[j, 0])
        if side < 0: wrong += d; nwrong += 1
    say('5. wheels on the road: %.1f km driven in all; %.2f km of it (%.1f%%) on lane metres where a wheel track is not over a road surface of the model (kerbs, islands, roads the town does not draw; list: out/lanes_off_the_road.csv)' % (tot / 1000, offm / 1000, 100 * offm / max(tot, 1)))
    say('6. on the right-hand side of a two-way road: %.1f m driven on %d lanes (lanes of two-way roads checked against the centre line; junction curves not checked)' % (wrong, nwrong))
    kb = os.path.getsize(T.OUT + '/traffic/traffic_%s.bin' % label) / 1e6; say('7. file traffic_%s.bin: %.2f MB, %d vehicles, at most %d at once' % (label, kb, nv, int(N.max())))
    open(CH + '/checks_%s.txt' % label, 'w').write('\n'.join(out) + '\n')
    row = dict(time=label, a322_mph=round(a322), demand_share='%.0f%%' % (100 * dm['frac'] / dm.get('frac_real', dm['frac'])), vehicles=nv, at_once_max=int(N.max()), wanted_vph=int(W.sum()), simulated_vph=int(G.sum()), geh_under_5='%d of %d' % ((geh < 5).sum(), len(rows)), given_up=tp.group(1) if tp else 0, taken_out_by_filter=len(dp['names']), overlap_pairs_over_half_s=len(over), overlap_pair_seconds=round(sum(pairs.values()), 1), in_a_bus=len(bush), km_driven=round(tot / 1000, 1), km_off_road_surface=round(offm / 1000, 2), m_on_right_side=round(wrong, 1), file_MB=round(kb, 2))
    p = CH + '/summary.csv'; old = [r for r in csv.DictReader(open(p))] if os.path.exists(p) else []; old = [r for r in old if r['time'] != label] + [row]
    with open(p, 'w', newline='') as f: w = csv.DictWriter(f, list(row)); w.writeheader(); w.writerows(sorted(old, key=lambda r: r['time']))
def parked():
    import shapely
    from shapely.geometry import LineString, Polygon
    K = json.load(open(T.ROOT + '/../cars/out/unreal_drive/drive_kinds.json'))['kinds']; Lz = pickle.load(open(T.WORK + '/lanes.pkl', 'rb')); used = set()
    for f in glob.glob(T.WORK + '/veh_*.pkl'):
        for q in pickle.load(open(f, 'rb')): used.update(p[0] for p in q['pieces'])
    lanes = [(n, v) for n, v in Lz['lanes'].items() if v['i'] in used and len(v['P']) > 1]; G = [LineString(v['P'][:, :2]).buffer(0.92, cap_style='flat') for n, v in lanes]; tree = shapely.STRtree(G); rows = []; ncar = 0
    for gdir, dy in (('/home/claude/bracknell/houses/work/ground_tile_w2', 0.0), ('/home/claude/bracknell/houses_n/work/ground_tile_w1', 5000.0)):
        for f in sorted(glob.glob(gdir + '/g_*.pkl')):
            for k, c in enumerate(pickle.load(open(f, 'rb')).get('cars') or []):
                kind, x, y, ang = c[0], float(c[1]), float(c[2]) + dy, math.degrees(float(c[4])); ncar += 1          # (kind, x, y, z, yaw in radians)
                if y > T.YMAX: continue
                b = K.get(kind, K['hatch'])['box']; hl = b['length'] / 200.0; hw = b['width'] / 200.0; a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); R = Polygon([(x + ca * u - sa * w, y + sa * u + ca * w) for u, w in ((hl, hw), (hl, -hw), (-hl, -hw), (-hl, hw))])
                best = None
                for j in tree.query(R):
                    ar = G[j].intersection(R).area
                    if ar > 0.15 and (best is None or ar > best[0]): best = (ar, lanes[j][0])
                if best: rows.append((os.path.basename(f), k, kind, round(x, 2), round(y, 2), round(ang, 1), best[1], round(best[0], 2)))
    with open(T.OUT + '/parked_cars_in_a_lane.csv', 'w') as f:
        f.write('ground square file,index in its cars list,kind,x,y,angle,lane (SUMO id),square metres of the car inside the swept lane (lane centre +-0.92 m)\n')
        for r in rows: f.write(','.join(str(v) for v in r) + '\n')
    print('parked cars looked at', ncar, '| standing in a lane that traffic uses (more than 0.15 m2 inside the swept width):', len(rows), '| lanes used', len(lanes))
if __name__ == '__main__':
    for a in sys.argv[1:]: parked() if a == 'parked' else main(a)
