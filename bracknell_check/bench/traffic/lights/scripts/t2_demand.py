"""t2: demand. (a) pools of routed trips, once: work/dem/local.pkl (home trips), work/dem/cand.rou.xml (through and town trips, candidates);
(b) for one time of day: counts wanted on the DfT edges, home trips sampled, the rest fitted to the counts with SUMO's routeSampler.
Run: python -I scripts/t2_demand.py pools | python -I scripts/t2_demand.py 0800 [...]"""
import sys, os, pickle, math, random, subprocess, csv, collections, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np
D = T.WORK + '/dem'; NET = T.WORK + '/net/town.net.xml'
WARM, REC = 1200, 1200; SPAN = WARM + REC
# ASSUMED (remembered shape of DfT table TRA0307, weekday, all vehicles, average hour = 100; the table itself could not be read today)
IDX = [18, 12, 10, 12, 20, 44, 95, 150, 162, 145, 140, 145, 150, 150, 158, 172, 186, 184, 146, 105, 76, 58, 44, 30]
DEC = 0.97          # ASSUMED: December weekday against the yearly average day
HOMES_PER_M = 1 / 7.0   # ASSUMED: one home for every 7 m of estate street (both sides together)
CAP = float(os.environ.get('CAP', '0.032'))         # WEAK: no more than this share of the day in one hour is put on the roads (08:00 and 17:30 would be 0.081 and 0.084, 14:00 0.062): with the full peak the give-way junctions on the A322 and the big roundabouts locked up (25 Dec, five tries)
HOME_AB, HOME_U = 0.70, 0.95    # ASSUMED: the largest share of a counted road's cars that are trips of people who live here (A and B roads; other roads)
_POOL = None
TRIPS_HOME = 2.6    # ASSUMED: car-driver trips a day that start or end at a home (about 1.07 a person, 2.4 people)
def hour_fraction():
    """share of the day's flow (AADF) in each clock hour: 07-18 as counted on the A322 (point 6910, 8 May 2024), the other hours by the national shape"""
    loc = collections.Counter()
    for r in csv.DictReader(open(T.WORK + '/dft_raw_6910_20240508.csv')): loc[int(r['hour'])] += int(r['all_mv'])
    aadf = 20084 + 18298; f = [0.0] * 24
    for h in range(7, 19): f[h] = loc[h] / aadf
    day = sum(f); rest = sum(IDX[h] for h in range(24) if not 7 <= h <= 18); s = (1.04 - day) / rest    # ASSUMED: a weekday carries 1.04 of the average day
    for h in range(24):
        if not 7 <= h <= 18: f[h] = IDX[h] * s
    return [x * DEC for x in f]
def frac_at(label):
    f = hour_fraction(); t = int(label[:2]) + int(label[2:]) / 60 + 1 / 6 - 0.5   # middle of the 20 minutes, against mid-hours
    h0 = int(math.floor(t)) % 24; a = t - math.floor(t); return f[h0] * (1 - a) + f[(h0 + 1) % 24] * a
def load_info(): return pickle.load(open(T.WORK + '/net/edges.pkl', 'rb'))['info']
MOVED = {'946631': (-985.0, 738.0), '36959': (-2975.0, -1105.0), '36959_south': (-2790.0, -1685.0)}          # town metres.  ASSUMED: these two were counted on the same road a little way outside our edge (Nine Mile Ride B3430 at E 482861 N 165509, 1.1 km further west; Lower Wokingham Road A321 at E 481870 N 164412, 0.5 km further north-west) and are taken for the road just inside it
def count_edges(info):
    """each DfT point and direction -> our edge"""
    ids = list(info); mid = []; hd = []
    for e in ids:
        P = info[e]['P']; mid.append(P); 
    out = []
    RR = list(csv.DictReader(open(T.WORK + '/dft_aadf_dir.csv'))); RR += [dict(r, count_point_id=r['count_point_id'] + '_south') for r in RR if r['count_point_id'] == '36959']          # ASSUMED: the A321's count holds for both sides of the Wellingtonia roundabout (so that a car driving through on it passes two counts, as the route sampler asks)
    for r in RR:
        x, y = MOVED.get(r['count_point_id'], (float(r['easting']) - 485000, float(r['northing']) - 165000)); want = {'N': (0, 1), 'S': (0, -1), 'E': (1, 0), 'W': (-1, 0)}[r['dir']]; best = None
        for e, P in zip(ids, mid):
            if abs(P[0, 0] - x) > 400 or abs(P[0, 1] - y) > 400: continue
            d = np.hypot(P[:, 0] - x, P[:, 1] - y); k = int(np.argmin(d))
            if d[k] > 90: continue
            a = P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]; n = math.hypot(*a) or 1; c = (a[0] * want[0] + a[1] * want[1]) / n
            if c < 0.25: continue
            i = info[e]; road = r['road_name']; pen = 0
            if road[0] in 'AB' and road[1:].isdigit(): pen = 0 if (i['ref'] or '').replace(' ', '') == road else 60
            elif i['ref'] and i['ref'][0] == 'A': pen = 60
            if i['rb']: pen += 40
            sc = d[k] + pen - 10 * c
            if best is None or sc < best[0]: best = (sc, e, d[k])
        out.append(dict(r, edge=best[1] if best else None, dist=best[2] if best else None, x=x, y=y, nm=info[best[1]]['nm'] if best else ''))
    return out
def fringe(net):
    IN = []; OUTE = []
    for n in net.getNodes():
        x, y = n.getCoord(); atb = T.edge_dist(x, y) < 45
        if not (n.getID().startswith('cut') or (atb and len(set(e.getFromNode().getID() for e in n.getIncoming()) | set(e.getToNode().getID() for e in n.getOutgoing())) == 1)): continue
        IN += [e.getID() for e in n.getOutgoing()]; OUTE += [e.getID() for e in n.getIncoming()]
    return IN, OUTE
CW = {'trunk': 12, 'trunk_link': 2, 'primary': 8, 'primary_link': 2, 'secondary': 4, 'tertiary': 2, 'unclassified': 0.5, 'residential': 0.25, 'living_street': 0.1}
def duar(trips, out, rnd=None):
    cmd = [T.BIN + '/duarouter', '-n', NET, '--route-files', trips, '-o', out, '--ignore-errors', 'true', '--no-warnings', 'true', '--no-step-log', 'true', '--routing-threads', '1', '--seed', '7']
    if rnd: cmd += ['--weights.random-factor', str(rnd)]
    r = subprocess.run(cmd, capture_output=True, text=True); print('duarouter', os.path.basename(out), r.stderr[-300:])
def read_routes(f):
    R = []
    for m in re.finditer(r'<vehicle id="([^"]+)"[^>]*>\s*<route edges="([^"]+)"', open(f).read()): R.append((m.group(1), m.group(2).split()))
    return R
def pools():
    import sumolib
    os.makedirs(D, exist_ok=True); rng = random.Random(11); info = load_info(); net = sumolib.net.readNet(NET); IN, OUTE = fringe(net)
    have = {e.getID() for e in net.getEdges()}; ok = [e for e in info if e in have and info[e]['len'] > 12]
    homes = [e for e in ok if info[e]['cls'] in ('residential', 'living_street')]; hw = [info[e]['len'] for e in homes]
    town = [e for e in ok if info[e]['cls'] in ('tertiary', 'secondary', 'unclassified', 'primary') and not info[e]['rb']]; tw = [info[e]['len'] * (1 if info[e]['cls'] != 'primary' else 0.3) for e in town]
    iw = [CW[info[e]['cls']] * info[e]['n'] for e in IN]; ow = [CW[info[e]['cls']] * info[e]['n'] for e in OUTE]
    print('fringe in', len(IN), 'out', len(OUTE), 'home edges', len(homes), 'km', sum(hw) / 1000, 'homes assumed', int(sum(hw) * HOMES_PER_M))
    # home trips: kind 'o' from home, 'i' to home
    n = 44000          # (town alone: 36,000)
    with open(D + '/local.trips.xml', 'w') as f:
        f.write('<routes>\n')
        for k in range(n):
            h = rng.choices(homes, hw)[0]; out = k % 2 == 0
            if rng.random() < 0.45: other = rng.choices(OUTE if out else IN, ow if out else iw)[0]
            else: other = rng.choices(town, tw)[0]
            a, b = (h, other) if out else (other, h)
            f.write('<trip id="%s%d" depart="%d" from="%s" to="%s"/>\n' % ('o' if out else 'i', k, k, a, b))
        f.write('</routes>\n')
    duar(D + '/local.trips.xml', D + '/local.rou.xml'); R = read_routes(D + '/local.rou.xml'); pickle.dump(R, open(D + '/local.pkl', 'wb')); print('home trips routed', len(R), 'of', n)
    # candidates for the counted traffic: through, in, out, town to town
    n = 76000          # (town alone: 60,000)
    with open(D + '/cand.trips.xml', 'w') as f:
        f.write('<routes>\n')
        for k in range(n):
            u = rng.random()
            if u < 0.45: a = rng.choices(IN, iw)[0]; b = rng.choices(OUTE, ow)[0]
            elif u < 0.65: a = rng.choices(IN, iw)[0]; b = rng.choices(town, tw)[0]
            elif u < 0.85: a = rng.choices(town, tw)[0]; b = rng.choices(OUTE, ow)[0]
            else: a = rng.choices(town, tw)[0]; b = rng.choices(town, tw)[0]
            if a == b or a.lstrip('-') == b.lstrip('-'): continue
            f.write('<trip id="c%d" depart="%d" from="%s" to="%s"/>\n' % (k, k, a, b))
        f.write('</routes>\n')
    duar(D + '/cand.trips.xml', D + '/cand.rou.xml', rnd=1.6)
    # no route that comes in and leaves by the same road, none that passes one edge twice
    R = read_routes(D + '/cand.rou.xml'); keep = 0
    with open(D + '/cand2.rou.xml', 'w') as f:
        f.write('<routes>\n')
        for i, e in R:
            if len(set(e)) < len(e) or len({x.lstrip('-') for x in e}) < len(e): continue
            f.write('<vehicle id="%s" depart="0"><route edges="%s"/></vehicle>\n' % (i, ' '.join(e))); keep += 1
        f.write('</routes>\n')
    print('candidate routes', keep, 'of', n)
    ce = count_edges(info)
    with open(T.WORK + '/count_edges.csv', 'w') as f:
        w = csv.writer(f); w.writerow(['count_point_id', 'year', 'road', 'dir', 'aadf_all', 'aadf_cars_lgv', 'edge', 'our name', 'm from the point'])
        for c in ce: w.writerow([c['count_point_id'], c['year'], c['road_name'], c['dir'], c['all_mv'], int(c['cars']) + int(c['lgvs']), c['edge'], c['nm'], '' if c['dist'] is None else round(c['dist'], 1)])
    print('count rows', len(ce), 'without an edge', sum(c['edge'] is None for c in ce))
def period(label, seed=1):
    info = load_info(); rng = random.Random(1000 + int(label) + seed); fr_real = frac_at(label); R = pickle.load(open(D + '/local.pkl', 'rb'))
    fr = min(fr_real, CAP)        # the simulated junctions cannot pass more: see CAP
    ce = [c for c in count_edges(info) if c['edge']]
    want = {}
    for c in ce: want[c['edge']] = want.get(c['edge'], 0) + (int(c['cars']) + int(c['lgvs'])) * fr * SPAN / 3600.0     # cars and vans only (lorries and buses are not simulated)
    homes = sum(info[e]['len'] for e in info if info[e]['cls'] in ('residential', 'living_street') and info[e]['fwd']) * HOMES_PER_M
    hr = int(label[:2]) + int(label[2:]) / 60; share_out = 0.8 if 5 <= hr < 9.5 else 0.5 if hr < 15.5 else 0.3 if hr < 19 else 0.2 if hr < 23 else 0.4   # ASSUMED share of home trips that leave home
    nloc = homes * TRIPS_HOME * fr * SPAN / 3600.0
    Ro = [r for r in R if r[0][0] == 'o']; Ri = [r for r in R if r[0][0] == 'i']
    def flows(sel):
        c = collections.Counter()
        for _, e in sel:
            for x in e:
                if x in want: c[x] += 1
        return c
    # scale the home trips down where they alone would exceed what is counted on the minor roads
    sel = rng.sample(Ro, min(len(Ro), int(nloc * share_out))) + rng.sample(Ri, min(len(Ri), int(nloc * (1 - share_out))))
    c = flows(sel); minor = [x['edge'] for x in ce if not x['road_name'].startswith('A')]
    sw = sum(want[e] for e in minor); sc = sum(c[e] for e in minor); k = min(1.0, 0.85 * sw / sc) if sc else 1.0
    if k < 1: sel = rng.sample(sel, int(len(sel) * k))
    # (crow_moving) road by road: on no counted road may the trips of residents alone be more than HOME_AB (A and B roads) or HOME_U (other roads) of what is counted there (Bracknell Road in Crowthorne had 221 of them for a count of 133)
    lim = {}
    for x in ce: lim[x['edge']] = HOME_AB if x['road_name'][0] in 'AB' else HOME_U
    n0 = len(sel)
    for _ in range(8):
        c = flows(sel); over = sorted(((c[e] / max(want[e], 1e-9), e) for e in want if c[e] > lim[e] * want[e] + 1), reverse=True)
        if not over: break
        drop = set(); S_ = [set(r) for _, r in sel]
        for _, e in over:
            ix = [i for i in range(len(sel)) if i not in drop and e in S_[i]]; extra = len(ix) - int(lim[e] * want[e])
            if extra > 0: drop |= set(rng.sample(ix, extra))
        sel = [q for i, q in enumerate(sel) if i not in drop]
    print(label, 'residents\' trips taken out where they alone were more than the count allows: %d of %d' % (n0 - len(sel), n0))
    c = flows(sel)
    os.makedirs(D + '/' + label, exist_ok=True); P = D + '/' + label + '/'
    with open(P + 'counts.xml', 'w') as f:
        f.write('<data>\n<interval id="c" begin="0" end="%d">\n' % SPAN)
        for e, v in want.items(): f.write('<edge id="%s" entered="%d"/>\n' % (e, max(0, round(v - c[e]))))
        f.write('</interval>\n</data>\n')
    cmd = [sys.executable, '-I', T.SUMO_HOME + '/tools/routeSampler.py', '-r', D + '/cand2.rou.xml', '--edgedata-files', P + 'counts.xml', '-o', P + 'fit.rou.xml', '-b', '0', '-e', str(SPAN), '--prefix', 'f', '--attributes', 'type="car" departLane="best" departSpeed="max" departPos="base"', '--seed', str(seed + int(label)), '--mismatch-output', P + 'mismatch.xml', '--min-count', '2']
    env = dict(os.environ, PYTHONPATH=T.LIB + ':' + T.SUMO_HOME + '/tools')
    cmd.remove('-I'); r = subprocess.run(cmd, capture_output=True, text=True, env=env); print(r.stdout[-600:], r.stderr[-800:])
    # (crow_moving) what the sampler left open: more trips of the same pool, taken only if they fill a gap and overfill no other counted road by more than 5 %
    fit = [r for _, r in read_routes(P + 'fit.rou.xml')]; have = collections.Counter(c)
    for r in fit:
        for x in r:
            if x in want: have[x] += 1
    global _POOL
    if _POOL is None: _POOL = [r for _, r in read_routes(D + '/cand2.rou.xml')]
    by = collections.defaultdict(list)
    for i, r in enumerate(_POOL):
        for x in set(r):
            if x in want: by[x].append(i)
    more = []; gap0 = sum(max(0.0, want[e] - have[e]) for e in want)
    for e in sorted(want, key=lambda e: want[e] - have[e], reverse=True):
        for i in rng.sample(by[e], len(by[e])):
            if have[e] >= want[e] - .5: break
            E_ = [x for x in _POOL[i] if x in want]
            if all(have[x] + 1 <= want[x] * 1.05 + .5 for x in E_):
                more.append(('m%d_%d' % (len(more), i), _POOL[i]))
                for x in E_: have[x] += 1
    print(label, 'gaps against the counts after the sampler: %.0f vehicles, after %d more trips: %.0f; GEH under 5 (an hour): %d of %d' % (gap0, len(more), sum(max(0.0, want[e] - have[e]) for e in want), sum(math.sqrt(2 * ((have[e] - want[e]) * 3600 / SPAN) ** 2 / max(1e-9, (have[e] + want[e]) * 3600 / SPAN)) < 5 for e in want), len(want)))
    sel = [(i, e) for i, e in sel] + more
    sel = sorted(((rng.uniform(0, SPAN), i, e) for i, e in sel), key=lambda q: q[0])
    with open(P + 'local.rou.xml', 'w') as f:
        f.write('<routes>\n')
        for t, i, e in sel: f.write('<vehicle id="h%s" depart="%.1f" type="car" departLane="best" departSpeed="max" departPos="%s"><route edges="%s"/></vehicle>\n' % (i, t, 'random' if i[0] == 'o' else 'base', ' '.join(e)))
        f.write('</routes>\n')
    pickle.dump(dict(want=want, home=dict(c), frac=fr, frac_real=fr_real, nloc=len(sel), k=k, share_out=share_out), open(P + 'demand.pkl', 'wb'))
    print(label, 'share of the day in an hour %.4f (counted %.4f)' % (fr, fr_real), '| home trips', len(sel), '(factor %.2f)' % k, '| counted edges', len(want), 'wanted there', int(sum(want.values())), 'of which home trips', sum(c.values()))
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a == 'pools': pools()
        else: period(a)
