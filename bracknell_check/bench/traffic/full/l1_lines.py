"""l1: which lanes stop at which lights (job 30).   python3 l1_lines.py [plot site ...]   -> work/lines.json

heads.json has the posts, not the stop lines.  The yaw of a head is the way the traffic drives that it is for.  A post that stands at the line ("left", "right", "line", "first") is laid square
across the lanes of town.net.xml that run its way; the line itself is taken 2 m before the post.  One approach can have two legs: a crossing with one number for both directions.
lines.json: [{site, approach, leg, heads: [numbers in heads.json], yaw, lanes: [[lane, metres along it where the line is, metres from there to its end]], x, y}]"""
import collections, gzip, json, math, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.environ.get('LIGHTS_WORK') or os.path.join(HERE, 'work'); os.makedirs(WORK, exist_ok=True)
BACK = 2.0          # m from the primary light back to the line
SIDE = tuple(float(v) for v in (os.environ.get('SIDE') or '3.5,4.0').split(','))          # m/s2 to the side: on the curves of junctions, on roads
NET = os.path.join(WORK, 'town.net.xml')
TIMES = tuple(sorted(f[5:9] for f in os.listdir(WORK) if f.startswith('base_') and f.endswith('.rou.xml'))) or tuple(sorted(f[:4] for f in os.listdir(HERE) if f.endswith('_fit.rou.xml.gz'))); START = {t: 41228 if t == '1127' else int(t[:2]) * 3600 + int(t[2:]) * 60 for t in TIMES}          # every time of day that has its trips here, and its first second (1127 begins at 11:27:08, with the 172 at the Crown Wood shops)
# at Martins Heron the way out to the south-east joins the road beside it; the net has a curve that goes back 60 m to the road's beginning and turns there on the spot.  The road begins where they join: {lane: (metres left out, the curve before it)}
SHORTCUT = {'-L4597_0': (55.0, ':6271736343_3_0')}
def bend(N, i, chord=260.0):
    """how sharply a car turns on lane i of traffic_net.bin, as the game shows it (the line between its two axles): radians a metre at the worst place"""
    L = N.len[i]
    if L < 350.0: P = N.at(np.full(5, i), np.linspace(0, L, 5))[:, :2]; v = np.diff(P, axis=0); n = 1; far = max(L / 100.0, 2.6)
    else: s = np.arange(0, L - chord + 1, 25.0); v = N.at(np.full(len(s), i), s + chord)[:, :2] - N.at(np.full(len(s), i), s)[:, :2]; n = 4 if len(s) > 4 else len(s) - 1; far = n * .25
    a = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); return (float(np.abs(a[n:] - a[:-n]).max()) if L >= 350.0 else abs(float(a[-1] - a[0]))) / max(far, 1.0)
def net_file():
    """town.net.xml with one thing put right: nobody takes a bend faster than people do (SUMO allows 5.5 m/s2 to the side on its own round curves; on ours that came to 8 and more).
    (job 32: the bends are those of job 29's smoothed lanes, on which the game plays, no longer those of the old net with its kinks: 6,240 lanes are quicker by it, among them the ways out of Martins Heron)
    The lanes keep SUMO's lengths, although some are a few metres longer or shorter on our streets: with ours Twin Bridges locked, because the pieces of its ring became too short to change lanes"""
    if os.path.exists(NET): return NET
    sys.path.insert(0, os.path.join(HERE, '..', 'odd')); import recording as RC
    N = RC.Net(os.path.join(HERE, '..', 'odd', 'traffic_net_r2.bin')); num = {l[0]: i for i, l in enumerate(json.load(gzip.open(os.path.join(HERE, 'lanes.json.gz')))['lanes'])}; s = gzip.open(os.path.join(HERE, 'town.net.xml.gz'), 'rt').read(); kind = dict(re.findall(r'<edge id="([^":][^"]*)"[^>]*? type="([^"]*)"', s)); slow = collections.Counter()
    def lane(m):
        n = m[1]; inner = n.startswith(':'); v = float(re.search(r' speed="([\d.]+)"', m[0])[1]); k = max(bend(N, num[n]), 1e-4); big = any(q in kind.get(n.rsplit('_', 1)[0], '') for q in ('trunk', 'primary', 'secondary', 'tertiary'))
        w = min(v, max(3.0, min(math.sqrt(SIDE[0] / k), .9 / k * SIDE[0] / 3.5)) if inner else max(.6 * v if big else 4.5, min(math.sqrt(SIDE[1] / k), .9 / k))); slow['curves' if inner else 'main roads' if big else 'streets'] += w < v - .1
        return re.sub(r' speed="[\d.]+"', ' speed="%.2f"' % w, m[0])
    for n, (off, before) in SHORTCUT.items():
        new = {}
        for l in (n, before): m = re.search(r'<lane id="%s"[^>]*>' % re.escape(l), s); P = np.array([[float(v) for v in p.split(',')[:2]] for p in re.search(r' shape="([^"]+)"', m[0])[1].split()]); new[l] = (m[0], P, float(re.search(r' length="([\d.]+)"', m[0])[1]))
        tag, P, long = new[n]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; a = off * c[-1] / long; Q = np.vstack([[np.interp(a, c, P[:, 0]), np.interp(a, c, P[:, 1])], P[c > a + .01]]); put = lambda tag, P, m: re.sub(r' length="[\d.]+"', ' length="%.2f"' % m, re.sub(r' shape="[^"]+"', ' shape="%s"' % ' '.join('%.2f,%.2f' % tuple(p) for p in P), tag)); s = s.replace(tag, put(tag, Q, long - off)).replace(new[before][0], put(new[before][0], np.vstack([new[before][1][:1], Q[:1]]), .2))
    s = re.sub(r'<lane id="([^"]+)"[^>]*>', lane, s); open(NET, 'w').write(s); print('town.net.xml: %d lanes, slower than before %s' % (len(num), {k: int(v) for k, v in slow.items()})); return NET
def heads(): return json.load(open(os.path.join(HERE, 'heads.json'), encoding='utf-8'))
def town(at): return at[0] / 100 + 3000.0, 3000.0 - at[1] / 100, math.radians(-at[3])          # x, y in the net's metres, and the way the traffic drives there
class Lanes:
    """every lane of the net as points a metre apart, to look up what lies near"""
    def __init__(s):
        import sumolib
        from scipy.spatial import cKDTree
        s.net = sumolib.net.readNet(net_file(), withInternal=True); P, W = [], []; s.L = []
        for e in s.net.getEdges(withInternal=True):
            for l in e.getLanes():
                S = np.array([p[:2] for p in l.getShape()], float); k = len(s.L); c = np.r_[0, np.cumsum(np.hypot(*np.diff(S, axis=0).T))]; n = max(1, int(math.ceil(c[-1]))); q = np.linspace(0, c[-1], n + 1); X = np.c_[np.interp(q, c, S[:, 0]), np.interp(q, c, S[:, 1])]; d = np.gradient(X, axis=0)
                s.L.append(dict(id=l.getID(), edge=e.getID(), inner=l.getID().startswith(':'), S=S, c=c, len=l.getLength(), w=l.getWidth(), k=l.getLength() / max(c[-1], 1e-6))); P.append(X); W += [(k, a, b) for a, b in zip(q, np.arctan2(d[:, 1], d[:, 0]))]
        s.P = np.vstack(P); s.W = np.array(W); s.T = cKDTree(s.P); s.by = {l['id']: l for l in s.L}
        s.up = collections.defaultdict(set)          # lane -> the lanes that lead into it
        for e in s.net.getEdges(withInternal=True):
            for l in e.getLanes():
                for c in l.getOutgoing():
                    v = c.getViaLaneID(); t = c.getToLane().getID()
                    if v: s.up[v].add(l.getID()); s.up[t].add(v)
                    else: s.up[t].add(l.getID())
    def across(s, x, y, a, far=17.0, bend=35.0):
        """{lane: (metres along it, how far to the left of the spot it runs)} for lanes that run the way a past the spot"""
        dx, dy = math.cos(a), math.sin(a); out = {}
        for i in s.T.query_ball_point((x, y), far):
            k, q, b = s.W[i]
            if abs((b - a + math.pi) % (2 * math.pi) - math.pi) > math.radians(bend): continue
            u, v = s.P[i] - (x, y); lon = u * dx + v * dy; lat = v * dx - u * dy
            if abs(lon) < 1.1 and (int(k) not in out or abs(lon) < out[int(k)][2]): out[int(k)] = (q - lon, lat, abs(lon))
        return {k: v[:2] for k, v in out.items()}
def legs(H):
    """the approaches, a crossing's two directions apart: {(site, approach, leg): [numbers of heads]}"""
    A = collections.OrderedDict()
    for i, h in enumerate(H): A.setdefault((h['site'], h['approach']), []).append(i)
    out = collections.OrderedDict()
    for (site, ap), I in A.items():
        G = []
        for i in I:
            if H[i]['where'] in ('beyond', 'second'): continue
            for g in G:
                if abs((H[g[0]]['at'][3] - H[i]['at'][3] + 180) % 360 - 180) < 60: g.append(i); break
            else: G.append([i])
        G = G or [[I[0]]]
        for i in I:          # the lights beyond go with the leg whose way they face
            if H[i]['where'] in ('beyond', 'second'):
                g = min(G, key=lambda g: abs((H[g[0]]['at'][3] - H[i]['at'][3] + 180) % 360 - 180))
                if i not in g: g.append(i)
        for n, g in enumerate(G): out[site, ap, n] = g
    return out
def match(N, H, I):
    """the lanes one leg controls {number of the lane: metres along it}: those that pass on the right of a left post and on the left of a right post"""
    near = [i for i in I if H[i]['where'] not in ('beyond', 'second')]; X = []
    for i in near: x, y, a = town(H[i]['at']); x -= BACK * math.cos(a); y -= BACK * math.sin(a); X.append((x, y, a, N.across(x, y, a, 18.0)))
    if not X: return {}, X
    q = lambda k: float(np.mean([p[3][k][0] for p in X if k in p[3]])); every = set.intersection(*[set(p[3]) for p in X])
    if len(X) > 1:          # between two posts
        L = {k: [p[3][k][1] for p in X] for k in every}; out = {k: q(k) for k, v in L.items() if min(v) < -.3 and max(v) > .3}
        if out: return out, X
    w = H[near[0]]['where']; C = X[0][3]; s = 1 if w == 'right' else -1          # one post: it stands on the left, and the lanes begin right beside it
    side = sorted((s * v[1], k) for k, v in C.items() if .4 < s * v[1] < 12.0); out = {}; last = None
    if not side: side = sorted((-s * v[1], k) for k, v in C.items() if .4 < -s * v[1] < 6.0)
    for d, k in side:
        if last is None and d > 6.0 or last is not None and d > last + 4.5: break
        out[k] = q(k); last = d
    return out, X
def place(N, k, q):
    """where cars can be made to stop for a line q metres along lane k: [(lane, metres along it, 'end' or 'split')].  A road's end is a junction and has a light in SUMO; a line far from any end needs the road cut in two"""
    l = N.L[k]; q = q * l['k']; ahead = l['len'] - q; out = []
    if not l['inner']:
        if ahead <= 12.0: return [(l['id'], max(0.0, q), 'end')]
        if q <= 4.0:
            for u in N.up.get(l['id'], ()): out += [(r, N.by[r]['len'], 'end') for r in (N.up.get(u, ()) if u.startswith(':') else (u,)) if not r.startswith(':')]
            if out: return out
        return [(l['id'], q, 'split')]
    nxt = [c for c in N.by if l['id'] in N.up.get(c, ())]; short = [c for c in nxt if not c.startswith(':') and N.by[c]['len'] + ahead <= 8.0]
    if q > 5.0 and short: return [(c, 0.0, 'end') for c in short]
    todo = [(l['id'], q)]; seen = set()
    while todo:
        m, d = todo.pop()
        if m in seen or d > 25.0: continue
        seen.add(m)
        for u in N.up.get(m, ()):
            if u.startswith(':'): todo.append((u, d + N.by[u]['len']))
            else: out.append((u, N.by[u]['len'], 'end'))
    return out
# legs that the rule doesn't get right: lanes by hand, after a look at the drawings.  None: the end of the lane.  An empty list: no such road in the net (the light still changes with its junction)
def _end(*L): return [(l, None, 'end') for l in L]
BY_HAND = {('birch_hill_rab', 's9', 0): _end('L2667_0', 'L2667_1'), ('birch_hill_rab', 's7', 0): _end('L2894_0', 'L2894_1'), ('birch_hill_rab', 's12', 0): _end('L2877_0', 'L2877_1'),
           ('crowthorne_ringmead', 's2', 0): [], ('crowthorne_ringmead', 's3', 0): [],          # Ringmead's two ends are not joined to Crowthorne Road here
           ('three_legged', 's2', 0): _end('L7129_0'), ('three_legged', 's0', 0): _end('-L7123_0'), ('pitts_bridge', 's0', 0): _end('L6802_0'), ('coral_crossing', 'x3', 0): [('L2908_0', 16.0, 'split')],
           ('hanworth_ringmead', 'n0', 0): [],          # the way north begins 56 m before it in one long curve of the junction
           ('hanworth', 's9', 0): _end('L2107_0', 'L2107_1'), ('hanworth', 's6', 0): _end('L1988_0', 'L1988_1', 'L1988_2'), ('hanworth', 's8', 0): [('L1923_%d' % i, q, 'end') for i, q in enumerate((19.7, 21.1, 22.5, 23.3))],
           ('hanworth', 's10', 0): _end('L2044_0', 'L2044_1', 'L2044_2', 'L2044_3'), ('hanworth', 's1', 0): _end('L2045_0', 'L2045_1', 'L2045_2'),
           ('nine_mile_crowthorne', 's0', 0): [('L24_0', 72.1, 'end'), ('L24_1', 72.0, 'end')], ('nine_mile_crowthorne', 's2', 0): [('L4772_0', 72.2, 'end')],          # ahead and left; the right turn has its own light
           ('coral_reef', 's0', 0): [('L3828_0', 65.0, 'end'), ('L3828_1', 65.0, 'end')], ('coral_reef', 's4', 0): [('L3828_2', 64.9, 'end')],
           ('nine_mile_crowthorne', 's5', 0): [('L357_0', 15.7, 'end'), ('L357_1', 15.5, 'end')], ('nine_mile_crowthorne', 's11', 0): _end('L366_0', 'L366_1', 'L366_2'),          # lights beyond the junction whose line is the crossing's
           ('martins_heron', 's6', 0): [('L4636_0', 42.7, 'split'), ('L4636_1', 42.7, 'split')], ('martins_heron', 's7', 0): [('L4646_0', 11.2, 'end'), ('L4646_1', 11.8, 'end')],
           ('newport', 'x0', 1): [('-L7006_0', .6, 'split')], ('binfield_n', 'x0', 0): _end('-L6542_0'), ('millennium', 's1', 0): [],          # (a right turn that the net doesn't have)
           ('wildridings_rab', 'n0', 0): [], ('wildridings_rab', 'n1', 0): []}          # the last two are switched off for good
def lines():
    N = Lanes(); H = heads(); R = []
    for (site, ap, n), I in legs(H).items():
        got, X = match(N, H, I); lanes = {}
        if (site, ap, n) in BY_HAND: lanes = {k: (N.by[k]['len'] if q is None else q, how) for k, q, how in BY_HAND[site, ap, n]}
        else:
            real = {k: v for k, v in got.items() if not N.L[k]['inner']}
            for k, q in got.items():
                if N.L[k]['inner'] and real: continue          # beside a road that reaches the line itself the curves of the junction tell nothing
                for m, s, how in place(N, k, q): lanes.setdefault(m, (s, how))
            for m in list(lanes):          # a road's other lanes stop too
                e = N.net.getEdge(N.by[m]['edge'])
                for l in e.getLanes(): lanes.setdefault(l.getID(), (min(lanes[m][0], l.getLength()), lanes[m][1]))
        if lanes and any(how == 'end' for s, how in lanes.values()) and max(N.by[k]['len'] - s for k, (s, how) in lanes.items()) < 16: lanes = {k: (s, 'end') for k, (s, how) in lanes.items()}          # one road, one kind
        x, y = (float(np.mean([q[0] for q in X])), float(np.mean([q[1] for q in X]))) if X else town(H[I[0]]['at'])[:2]
        R.append(dict(site=site, approach=ap, leg=n, heads=I, yaw=round(H[I[0]]['at'][3], 1), x=round(x, 1), y=round(y, 1), lanes=[[k, round(float(s), 2), round(float(N.by[k]['len'] - s), 2), how] for k, (s, how) in sorted(lanes.items())]))
    return N, H, R
def main():
    N, H, R = lines(); json.dump(R, open(os.path.join(WORK, 'lines0.json'), 'w'), indent=0); c = collections.Counter(len(r['lanes']) for r in R); print('%d legs of %d approaches; lanes a leg: %s' % (len(R), len({(r['site'], r['approach']) for r in R}), dict(sorted(c.items()))))
    print('without a lane:', [(r['site'], r['approach'], r['leg'], [H[i]['where'] for i in r['heads']]) for r in R if not r['lanes']])
    cut = [(r['site'], r['approach'], r['leg']) for r in R if any(l[3] == 'split' for l in r['lanes'])]; print('legs with a road to be cut at the line: %d; both kinds in one leg: %s' % (len(cut), [(r['site'], r['approach'], r['leg'], r['lanes']) for r in R if len({l[3] for l in r['lanes']}) > 1])); return N, H, R
def plot(N, H, R, sites, out):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    for site in sites:
        Q = [r for r in R if r['site'] == site]; I = [i for r in Q for i in r['heads']]; xs, ys = zip(*[town(H[i]['at'])[:2] for i in I]); x0, x1, y0, y1 = min(xs) - 25, max(xs) + 25, min(ys) - 25, max(ys) + 25; w = max(x1 - x0, y1 - y0); fig, ax = plt.subplots(figsize=(13, 13 * (y1 - y0) / w + 1) if x1 - x0 >= y1 - y0 else (13 * (x1 - x0) / w + 1, 13)); C = {l[0]: j for j, r in enumerate(Q) for l in r['lanes']}
        for l in N.L:
            S = l['S']
            if S[:, 0].max() < x0 or S[:, 0].min() > x1 or S[:, 1].max() < y0 or S[:, 1].min() > y1: continue
            ax.plot(S[:, 0], S[:, 1], '-', color='#bbbbbb' if l['inner'] else '#5577cc' if l['id'] not in C else plt.cm.tab20(C[l['id']] % 20), lw=.7 if l['inner'] else 1.2 if l['id'] not in C else 4)
        for j, r in enumerate(Q):
            for i in r['heads']: x, y, a = town(H[i]['at']); ax.plot([x], [y], 's' if H[i]['where'] in ('beyond', 'second') else 'o', color=plt.cm.tab20(j % 20), ms=6); ax.arrow(x, y, 4 * math.cos(a), 4 * math.sin(a), color=plt.cm.tab20(j % 20), head_width=1.2)
            ax.text(r['x'], r['y'], '%s.%d' % (r['approach'], r['leg']), fontsize=9, weight='bold')
            for l, q, e, how in r['lanes']: b = N.by[l]; g = q / b['k']; ax.plot([np.interp(g, b['c'], b['S'][:, 0])], [np.interp(g, b['c'], b['S'][:, 1])], 'x' if how == 'end' else 'P', color='red', ms=7)
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal'); ax.set_title(site); fig.savefig(os.path.join(out, 'lines_%s.png' % site), dpi=70, bbox_inches='tight'); plt.close(fig)
if __name__ == '__main__':
    q = main()
    if len(sys.argv) > 2 and sys.argv[1] == 'plot': plot(*q, sys.argv[2:], WORK)
