"""t1: SUMO network from our own carriageway centre lines, town and Crowthorne in one (../buses/work/net_all.pkl).   crow_moving, after next/traffic/scripts/t1_net.py: the region is no longer a box.
Out: work/net/plain.nod.xml, plain.edg.xml, work/net/town.net.xml, work/net/edges.pkl (what each SUMO edge came from)
Run: python -I scripts/t1_net.py"""
import sys, os, pickle, math, collections, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tcommon as T, numpy as np
DRIVE = {'trunk': 13, 'trunk_link': 12, 'primary': 12, 'primary_link': 11, 'secondary': 10, 'secondary_link': 9, 'tertiary': 8, 'tertiary_link': 7, 'unclassified': 5, 'residential': 4, 'living_street': 2}
# where a road crosses the two carriageways of another 6 m apart: one junction (cars stood across it and locked the Hanworth roundabout at 17:30)
PAIRS = dict(ringmead_hanworth_road=['6916775654', '6916775659'])
# the map's nodes where the carriageways of the two big crossroads cross (signals in reality; as give-way junctions a few metres apart they locked up)
TWO = dict(foresters_way=['3863995874', '8662101943', '8662101942', '8662101944', '13100925461', '13100925451'], bagshot_road=['3796377136', '8612352582', '12099422551', '3796377135', '8612352583', '12099422557', '12099422559', '12099422553'])
SLIP = 20.0          # m: a slip road (map class ..._link) of which so much, and more than 40 %, lies on no drawn road is left out
KEEP_SLIP = ()
# Ringmead at Crowthorne Road (E 485754 N 166542): the slip into it is not drawn; cars take the drawn mouth beside it, one way (in reality that mouth is for buses only: map access=no)
ONLY = {('387772130', '274807607'): 1}
JOIN = 38.0   # m: signal nodes nearer than this are one junction
ALAT = 2.0   # assumed: comfortable sideways pull in a bend, m/s2
def cum(P): return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
def inside(P): return T.bl.drawn(P[:, 0], P[:, 1])
def bend_speed(P):
    """lowest speed (m/s) the bends of this piece allow, from the radius over about 12 m of line"""
    c = cum(P)
    if c[-1] < 8 or len(P) < 5: return 99.0
    s = np.arange(0, c[-1], 2.0); X = np.interp(s, c, P[:, 0]); Y = np.interp(s, c, P[:, 1])
    if len(s) < 7: return 99.0
    k = 3; h = np.arctan2(Y[k:] - Y[:-k], X[k:] - X[:-k]); d = np.abs((np.diff(h) + np.pi) % (2 * np.pi) - np.pi) / 2.0   # rad per m
    if len(d) < 3: return 99.0
    d = np.convolve(d, np.ones(3) / 3, 'valid'); kmax = np.percentile(d, 95)
    return math.sqrt(ALAT / max(kmax, 1e-4))
def main():
    os.makedirs(T.WORK + '/net', exist_ok=True)
    N = pickle.load(open(T.NETPKL, 'rb')); L = []; MODE_ = os.environ.get('SIGNALS', 'two'); slips = []
    cutn = 0; nkind = N['nkind']
    for i, l in enumerate(N['links']):
        cls = l.get('cls') or l['hw']
        if cls not in DRIVE or not l.get('drawn', True): continue
        if MODE_ == 'two' and l['svc'] and cls.endswith('_link') and (l.get('off_m') or 0) >= SLIP and l['off_m'] > .4 * l['len'] and (l['a'], l['b']) not in KEEP_SLIP: slips.append((l['nm'] or l['ref'] or cls, round(l['len']), round(l['off_m']))); continue          # (crow_moving) a slip road that the ground does not draw: cars drove over the grass there
        only = ONLY.get((l['a'], l['b'])) if MODE_ == 'two' else None
        if only is None and (l.get('access') in ('private', 'no') or l.get('motor') in ('no', 'private')): continue
        if only: l = dict(l, ow=True, oneway=True, lanes_b=0)
        P = np.asarray(l['P'], float); m = inside(P)
        if m.sum() < 2: continue
        a, b = l['a'], l['b']
        if not m.all():
            idx = np.nonzero(m)[0]; runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1); r = max(runs, key=len)
            if len(r) < 2: continue
            if r[0] > 0: a = 'cut%d' % cutn; cutn += 1
            if r[-1] < len(P) - 1: b = 'cut%d' % cutn; cutn += 1
            P = P[r[0]:r[-1] + 1]
        if cum(P)[-1] < 0.5: continue
        L.append(dict(i=i, a=a, b=b, P=P, l=l, cls=cls))
    print('slip roads left out because the ground does not draw them:', slips)
    # largest connected part
    par = {}
    def find(x):
        while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
        return x
    for e in L: par[find(e['a'])] = find(e['b'])
    comp = collections.Counter(); 
    for e in L: comp[find(e['a'])] += cum(e['P'])[-1]
    big = comp.most_common(1)[0][0]; n0 = len(L); L = [e for e in L if find(e['a']) == big]
    print('links kept', len(L), 'of', n0, 'drivable in the box; km', sum(cum(e['P'])[-1] for e in L) / 1000, 'cut at the edge', cutn)
    deg = collections.Counter()
    for e in L: deg[e['a']] += 1; deg[e['b']] += 1
    node_xy = {}
    for e in L: node_xy[e['a']] = e['P'][0]; node_xy[e['b']] = e['P'][-1]
    # signals: junction nodes that are signals themselves or have a signal node on an arm within 35 m
    tls = set()
    for e in L:
        l = e['l']
        for q in (e['a'], e['b']):
            if nkind.get(q) == 'signals' and deg[q] >= 3: tls.add(q)
        for (d, kind, nid) in l.get('ctl', []):
            if kind != 'signals': continue
            if d < 35 and deg[e['a']] >= 3 and e['a'] == l['a']: tls.add(e['a'])
            if l['len'] - d < 35 and deg[e['b']] >= 3 and e['b'] == l['b']: tls.add(e['b'])
    # split long links where bends ask for a lower speed
    E = []; nsplit = 0; extra_nodes = {}
    for e in L:
        l = e['l']; P = e['P']; c = cum(P); v0 = l['mph'] * 0.44704
        pieces = [(0, len(P) - 1)]
        if c[-1] > 160 and bend_speed(P) < 0.8 * v0:
            n = int(math.ceil(c[-1] / 100.0)); cuts = [int(np.searchsorted(c, c[-1] * k / n)) for k in range(n + 1)]; cuts[0] = 0; cuts[-1] = len(P) - 1; cuts = sorted(set(cuts)); pieces = list(zip(cuts[:-1], cuts[1:]))
        elif c[-1] > 900:          # (crow_moving) no lane longer than the player's file form can hold (1,310 m)
            n = int(math.ceil(c[-1] / 600.0)); cuts = sorted(set([0, len(P) - 1] + [int(np.searchsorted(c, c[-1] * k / n)) for k in range(1, n)])); pieces = list(zip(cuts[:-1], cuts[1:]))
        for k, (i0, i1) in enumerate(pieces):
            a = e['a'] if k == 0 else 's%d_%d' % (e['i'], k); b = e['b'] if k == len(pieces) - 1 else 's%d_%d' % (e['i'], k + 1)
            Q = P[i0:i1 + 1]; extra_nodes[a] = Q[0]; extra_nodes[b] = Q[-1]
            vb = bend_speed(Q); v = min(v0, max(vb, 4.0))
            if e['cls'] in ('residential', 'living_street', 'unclassified'): v = min(v, 11.2 if e['cls'] != 'living_street' else 6.7)   # assumed: about 25 mph driven on estate roads, 15 mph on shared streets
            E.append(dict(id='L%d' % e['i'] + ('' if len(pieces) == 1 else 'p%d' % k), a=a, b=b, P=Q, src=e['i'], off=float(c[i0]), v=v, v0=v0, cls=e['cls'], l=l)); nsplit += len(pieces) > 1 and k > 0
    node_xy.update(extra_nodes)
    rbn = set()
    for e in L:
        if e['l']['rb']: rbn.add(e['a']); rbn.add(e['b'])
    NOSIG = set(open(T.WORK + '/no_signals.txt').read().split()) if os.path.exists(T.WORK + '/no_signals.txt') else set()
    # a main road cut straight through a roundabout ('hamburger'): its crossings with the ring keep their signals; other signals on roundabouts are left to give-way (ASSUMED: the guessed programmes jam them)
    ins = collections.defaultdict(list); outs = collections.defaultdict(list)
    for e in L:
        if e['l']['rb'] or not (e['l'].get('oneway') or e['l']['ow']): continue
        P = e['P']; outs[e['a']].append(P[min(3, len(P) - 1)] - P[0]); ins[e['b']].append(P[-1] - P[max(0, len(P) - 4)])
    cutn_ = set()
    for q in tls & rbn:
        for a in ins[q]:
            for b in outs[q]:
                na = math.hypot(*a); nb_ = math.hypot(*b)
                if na > 0 and nb_ > 0 and (a[0] * b[0] + a[1] * b[1]) / na / nb_ > 0.8: cutn_.add(q)
    print('signals on roundabout nodes:', len(tls & rbn), 'kept (main road cut through the ring):', len(cutn_)); tls -= (rbn - cutn_); tls -= NOSIG; single = cutn_ & tls
    # ASSUMED / weak: the other signal junctions are joined into one junction each but run as give-way junctions: netconvert's guessed programmes gridlocked the town at 08:00 (tried 25 Dec: actuated and static)
    joinset = set(tls) - single; print('signal junctions run as give-way junctions:', len(joinset))
    # ... except the big crossings drawn as several signal nodes (two carriageways): as give-way junctions they locked up inside (cars across each other), so they keep one fixed programme each
    big = set(); jl = sorted(joinset)
    for i, a_ in enumerate(jl):
        for b_ in jl[i + 1:]:
            if math.hypot(*(node_xy[a_] - node_xy[b_])) < JOIN: big.add(a_); big.add(b_)
    print('signal nodes of big crossings that keep signals:', len(big))
    MODE = os.environ.get('SIGNALS', 'two')      # 'two' (used since 26 Dec for the whole model); 'cut' (the town's net of 25 Dec): signals only where a main road cuts through a roundabout, nothing joined; 'big': + the big crossings joined, one programme each; 'all'
    if MODE == 'cut': tls = set(single); joinset = set()
    elif MODE == 'big': tls = set(single) | big
    elif MODE == 'two': tls = set(single); joinset = set()          # (crow_moving) 'cut' and the two big crossroads joined into one junction each, with signals
    with open(T.WORK + '/net/plain.nod.xml', 'w') as f:
        f.write('<nodes>\n')
        for q, p in node_xy.items(): f.write('<node id="%s" x="%.3f" y="%.3f"%s/>\n' % (q, p[0], p[1], ' type="traffic_light"' if q in tls else ''))
        # signal junctions drawn as several nodes (two carriageways crossing): one junction each, so that one programme serves it
        tl = sorted(joinset); par2 = {q: q for q in tl}
        def f2(x):
            while par2[x] != x: x = par2[x]
            return x
        for i, a in enumerate(tl):
            for b in tl[i + 1:]:
                if math.hypot(*(node_xy[a] - node_xy[b])) < JOIN: par2[f2(a)] = f2(b)
        gr = collections.defaultdict(list)
        for q in tl: gr[f2(q)].append(q)
        nj = 0
        for g in gr.values():
            if len(g) > 1: f.write('<join nodes="%s"/>\n' % ' '.join(g)); nj += 1
        if MODE == 'two':
            for nm, q_ in PAIRS.items(): f.write('<join id="J_%s" nodes="%s"/>\n' % (nm, ' '.join(q_))); nj += 1
            for nm, q_ in TWO.items():
                miss = [x for x in q_ if x not in node_xy]
                if miss: print('WARNING', nm, 'nodes not in the net:', miss)
                m_ = np.mean([node_xy[x][:2] for x in q_ if x in node_xy], 0); f.write('<join id="J_%s" nodes="%s" x="%.2f" y="%.2f" type="traffic_light"/>\n' % (nm, ' '.join(x for x in q_ if x in node_xy), *m_)); nj += 1
        print('signal clusters joined', nj)
        f.write('</nodes>\n')
    info = {}
    with open(T.WORK + '/net/plain.edg.xml', 'w') as f:
        f.write('<edges>\n')
        for e in E:
            l = e['l']; ow = bool(l.get('oneway', l['ow'])) or l['rb']; w = float(l['w'])
            nf = max(1, int(l.get('lanes_f') or 1)); nb = 0 if ow else max(1, int(l.get('lanes_b') or 1))
            if l['rb'] and l.get('lanes') is None: nf = 2 if w >= 7.5 else 1
            lw = min(3.65, max(2.1 if not ow else 2.4, w / (nf + nb))); lwb = lw
            if MODE == 'two':          # (crow_moving) as the ground paints them: the middle line in the middle of the carriageway, each half shared out among its lanes; one-way roads: the whole width
                if ow: lw = min(3.65, max(1.85, w / nf))
                else: lw = min(3.65, max(1.85, w / 2 / nf)); lwb = min(3.65, max(1.85, w / 2 / nb))
            pr = DRIVE[e['cls']] + (3 if l['rb'] else 0)
            def sh(Q): 
                Q = simplify(Q, 0.03); return ' '.join('%.2f,%.2f' % (x, y) for x, y in Q)
            com = 'priority="%d" speed="%.2f" width="%.2f" type="%s"' % (pr, e['v'], lw, e['cls'])
            comb = 'priority="%d" speed="%.2f" width="%.2f" type="%s"' % (pr, e['v'], lwb, e['cls'])
            f.write('<edge id="%s" from="%s" to="%s" numLanes="%d" %s spreadType="%s" shape="%s"/>\n' % (e['id'], e['a'], e['b'], nf, com, 'center' if ow else 'right', sh(e['P'])))
            info[e['id']] = dict(src=e['src'], fwd=True, nm=l['nm'], ref=l.get('ref'), cls=e['cls'], w=w, lw=lw, n=nf, ow=ow, rb=l['rb'], v=e['v'], mph=l['mph'], mph_src=l.get('mph_src'), len=float(cum(e['P'])[-1]), P=e['P'])
            if nb:
                f.write('<edge id="-%s" from="%s" to="%s" numLanes="%d" %s spreadType="right" shape="%s"/>\n' % (e['id'], e['b'], e['a'], nb, comb, sh(e['P'][::-1])))
                info['-' + e['id']] = dict(info[e['id']], fwd=False, n=nb, lw=lwb, P=e['P'][::-1])
        f.write('</edges>\n')
    pickle.dump(dict(info=info, tls=sorted(tls), node_xy=node_xy), open(T.WORK + '/net/edges.pkl', 'wb'))
    print('edges', len(info), 'pieces from bends', nsplit, 'signal junctions', len(tls), 'roundabout edges', sum(v['rb'] for v in info.values()))
    cmd = [T.BIN + '/netconvert', '-n', T.WORK + '/net/plain.nod.xml', '-e', T.WORK + '/net/plain.edg.xml', '-o', T.WORK + '/net/town.net.xml', '--lefthand', 'true',
           '--offset.disable-normalization', 'true', '--roundabouts.guess', 'true', '--no-turnarounds.except-deadend', 'true', '--junctions.corner-detail', '6', '--junctions.internal-link-detail', '9',
           '--tls.join', 'true', '--tls.join-dist', '45', '--tls.default-type', os.environ.get('TLS_TYPE', 'actuated' if MODE == 'two' else 'static'), '--tls.cycle.time', '72', '--tls.yellow.time', '3', '--junctions.limit-turn-speed', '5.5', '--geometry.min-radius.fix', 'false', '--ramps.guess', 'false',
           '--no-warnings', 'true', '--junctions.join', 'false'] + (['--junctions.right-before-left.speed-threshold', '0'] if MODE == 'two' else []) + [          # (crow_moving) no 'whoever comes from the side goes first' (1,098 junctions had it): the road that goes straight on has priority, as in Britain
            '--default.junctions.radius', '3', '--junctions.small-radius', '3', '--rectangular-lane-cut', 'false', '--keep-edges.min-speed', '0.1']
    r = subprocess.run(cmd, capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-3000:])
def simplify(P, tol):
    """Douglas-Peucker"""
    P = np.asarray(P); keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True; st = [(0, len(P) - 1)]
    while st:
        a, b = st.pop()
        if b <= a + 1: continue
        d = P[b] - P[a]; n = math.hypot(*d)
        Q = P[a + 1:b] - P[a]; dist = np.abs(Q[:, 0] * d[1] - Q[:, 1] * d[0]) / n if n > 1e-9 else np.hypot(Q[:, 0], Q[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > tol: keep[a + 1 + k] = True; st.append((a, a + 1 + k)); st.append((a + 1 + k, b))
    return P[keep]
if __name__ == '__main__': main()
