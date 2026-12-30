"""l3: the buses on the lanes (job 30).   python3 l3_buses.py   -> work/buses_<time>.json

The buses drive by the timetable and nothing can change that.  For SUMO each needs a way through the net and, second by second, the lane it is on and how far along; for the lights,
the second at which it crosses each stop line.  A bus that leaves the lanes (the bus station, a lay-by further than 4.5 m away) is taken out there and comes back as a new one;
so is one that stands so far beside its lane that a car gets past (BESIDE).
buses_0800.json: [{id, bus, len, wid, edges: [...], t: [s after the start of the hour], lane: [...], pos: [...]}], lines: [[second, group, bus]] and stands: [[from, to, lane, metres along it, bus]], where one stands in a lane for STANDS seconds or more"""
import collections, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import l1_lines as L1
WORK = L1.WORK; NET2 = os.path.join(WORK, 'lights.net.xml'); START = {'0800': 28800, '1400': 50400, '1730': 63000}; WARM, REC = 1200, 3600; BESIDE = 2.2; STANDS = 45.0          # m from the middle of the lane (half a bus and half a car); s
def rests(T, least=20.0, far=1.5):
    """where a track (t, x, y ...) stays within so many metres for so long: [(first sample, last sample)]"""
    out = []; k = 0
    while k < len(T):
        j = k
        while j + 1 < len(T) and math.hypot(T[j + 1, 1] - T[k, 1], T[j + 1, 2] - T[k, 2]) < far: j += 1
        if T[j, 0] - T[k, 0] >= least: out.append((k, j))
        k = j + 1
    return out
class Net:
    """lanes of the new net with their successors, curves included"""
    def __init__(s):
        import sumolib
        from scipy.spatial import cKDTree
        s.net = sumolib.net.readNet(NET2, withInternal=True); s.L = {}; P, W = [], []; s.names = []; s.next = collections.defaultdict(list)
        for e in s.net.getEdges(withInternal=True):
            for l in e.getLanes():
                S = np.array([p[:2] for p in l.getShape()], float); c = np.r_[0, np.cumsum(np.hypot(*np.diff(S, axis=0).T))]; n = max(1, int(math.ceil(c[-1]))); q = np.linspace(0, c[-1], n + 1); X = np.c_[np.interp(q, c, S[:, 0]), np.interp(q, c, S[:, 1])]; d = np.gradient(X, axis=0); i = len(s.names); s.names.append(l.getID()); s.L[l.getID()] = dict(edge=e.getID(), len=l.getLength(), k=l.getLength() / max(c[-1], 1e-6), i=i); P.append(X); W += [(i, a, b) for a, b in zip(q, np.arctan2(d[:, 1], d[:, 0]))]
                for c_ in l.getOutgoing():
                    v = c_.getViaLaneID(); t = c_.getToLane().getID(); s.next[l.getID()].append(v or t)
        s.P = np.vstack(P); s.W = np.array(W); s.T = cKDTree(s.P); s.side = collections.defaultdict(list)
        for n in s.names: s.side[s.L[n]['edge']].append(n)
    def off(s, n, p, x, y):
        """how far (x, y) lies beside lane n at p metres along it"""
        i = s.L[n]['i']; m = np.flatnonzero(s.W[:, 0] == i); j = m[int(np.argmin(np.abs(s.W[m, 1] * s.L[n]['k'] - p)))]; b = s.W[j, 2]; u, v = s.P[j] - (x, y); return abs(v * math.cos(b) - u * math.sin(b))
    def near(s, x, y, a, far=4.5):
        """{lane: (metres off, metres along)}"""
        out = {}; ca, sa = math.cos(a), math.sin(a)
        for j in s.T.query_ball_point((x, y), far + .8):
            i, q, b = s.W[j]
            if abs((b - a + math.pi) % (2 * math.pi) - math.pi) > .75: continue
            u, v = s.P[j] - (x, y); lon = u * ca + v * sa; lat = abs(v * ca - u * sa); n = s.names[int(i)]
            if lat <= far and abs(lon) < 1.0 and (n not in out or abs(lon) < out[n][2]): out[n] = (lat, (q - lon) * s.L[n]['k'], abs(lon))
        return {n: (v[0], min(max(v[1], 0.0), s.L[n]['len'])) for n, v in out.items()}
def dense(T, far=4.0):
    """the track with a sample at least every 4 m: on straight pieces the file has one every 100 m"""
    out = [T[0]]
    for a, b in zip(T, T[1:]):
        n = int(math.hypot(b[1] - a[1], b[2] - a[2]) // far); dh = (b[3] - a[3] + 180) % 360 - 180
        for i in range(1, n + 1): f = i / (n + 1); out.append(np.array([a[0] + f * (b[0] - a[0]), a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]), (a[3] + f * dh) % 360]))
        out.append(b)
    return np.array(out)
def match(N, T):
    """[(first sample, last sample, [(lane, metres along) a sample])] for the pieces of the track that run on lanes; the cheapest way through all samples (Viterbi)"""
    out = []; keep = []; last = None          # samples at least 1.5 m apart, or 5 s
    for k in range(len(T)):
        if last is None or math.hypot(T[k, 1] - T[last, 1], T[k, 2] - T[last, 2]) >= 1.5 or k == len(T) - 1: keep.append(k); last = k
    cost = {}; back = []; first = None; done = []
    def finish():
        if first is None or len(back) < 4: return
        n = min(cost, key=cost.get); way = []
        for i in range(len(back) - 1, -1, -1): way.append((back[i][1], n, back[i][0][n][1])); n = back[i][0][n][0]
        done.append(way[::-1])
    step = 0.0; prev = None; t1 = 0.0
    for k in keep:
        t, x, y, h = T[k]; C = N.near(x, y, math.radians(90 - h)) if -3000 < x < 5000 and -2000 < y < 7000 else {}
        if first is not None: step += math.hypot(x - prev[0], y - prev[1])
        prev = (x, y)
        if first is not None and (step > 75.0 or t - t1 > 60.0 and step > 20.0): finish(); cost, back, first = {}, [], None          # too long away from the lanes
        if not C: continue          # a bus that cuts a corner: the next sample decides
        if first is None: first = k; cost = {n: v[0] ** 2 for n, v in C.items()}; back = [({n: (None, v[1]) for n, v in C.items()}, k)]; step = 0.0; t1 = t; continue
        new, frm = {}, {}
        for n0, c0 in cost.items():
            p0 = back[-1][0][n0][1]; todo = [(n0, -p0, 0)]; seen = {n0}          # how far is it from there to each lane's beginning
            cand = {n0: (-p0, 0)}
            for m in N.side[N.L[n0]['edge']]:
                if m != n0: cand[m] = (-p0, 1); todo.append((m, -p0, 1)); seen.add(m)
            while todo:
                n, d, ch = todo.pop(0)
                if d + N.L[n]['len'] > step * 1.15 + 14.0: continue
                for m in N.next.get(n, ()):
                    if m not in seen: seen.add(m); cand[m] = (d + N.L[n]['len'], ch); todo.append((m, d + N.L[n]['len'], ch))
            for n, (d, ch) in cand.items():
                if n not in C: continue
                gone = d + C[n][1]
                if gone < -1.2: continue
                c = c0 + C[n][0] ** 2 + .15 * abs(gone - step) + (2.5 if ch else 0.0)
                if c < new.get(n, 1e18): new[n] = c; frm[n] = (n0, C[n][1])
        if not new: continue
        cost = new; back.append((frm, k)); step = 0.0; t1 = t
    finish(); return done
def ways(N, way):
    """the lanes one after the other, those between two samples filled in, with the metres driven at the beginning of each"""
    seq = [[way[0][1], way[0][0], way[0][2]]]          # lane, first sample, metres along
    for k, n, p in way[1:]:
        if n == seq[-1][0]: continue
        a = seq[-1][0]; fr = [(a, [])]; hit = None
        for m in N.side[N.L[a]['edge']]:
            if m == n: hit = [n]
        if hit is None:
            seen = {a}
            for m in N.side[N.L[a]['edge']]: fr.append((m, [m] if m != a else [])) if m != a else None; seen.add(m)
            for _ in range(25):
                nx = []
                for q, path in fr:
                    for m in N.next.get(q, ()):
                        if m == n: hit = path + [m]; break
                        if m not in seen: seen.add(m); nx.append((m, path + [m]))
                    if hit: break
                if hit: break
                fr = nx
        for m in hit or [n]: seq.append([m, k, 0.0])
    return seq
def line_points(N, G):
    """for every group the spots where its lanes are stopped: [(x, y, way driven)]"""
    out = {}
    for g in G:
        L = []
        for l, off in g['now'].items():
            v = N.net.getLane(l); S = np.array([p[:2] for p in v.getShape()], float); c = np.r_[0, np.cumsum(np.hypot(*np.diff(S, axis=0).T))]; q = (v.getLength() - off) * c[-1] / max(v.getLength(), 1e-6); a = [float(np.interp(q, c, S[:, i])) for i in (0, 1)]; b = [float(np.interp(max(0.0, q - 2.0), c, S[:, i])) for i in (0, 1)]; e = [float(np.interp(min(c[-1], max(2.0, q)), c, S[:, i])) for i in (0, 1)]; L.append((a[0], a[1], math.atan2(e[1] - b[1], e[0] - b[0])))
        out[g['id']] = L
    return out
def crossed(L, T):
    """seconds at which a track (dense, t, x, y, heading) crosses a line made of such spots, driving its way: [(second, m/s)]"""
    out = []
    for x, y, a in L:
        ca, sa = math.cos(a), math.sin(a); lon = (T[:, 1] - x) * ca + (T[:, 2] - y) * sa; lat = (T[:, 2] - y) * ca - (T[:, 1] - x) * sa
        for i in np.nonzero((lon[:-1] < 0) & (lon[1:] >= 0) & (np.abs(lat[:-1]) < 2.2) & (np.diff(lon) < 9.0))[0]:
            if abs((math.radians(90 - T[i, 3]) - a + math.pi) % (2 * math.pi) - math.pi) > .8: continue
            f = -lon[i] / (lon[i + 1] - lon[i]); t = T[i, 0] + f * (T[i + 1, 0] - T[i, 0])
            if not any(abs(t - q[0]) < 6 for q in out): out.append((float(t), float((lon[i + 1] - lon[i]) / max(T[i + 1, 0] - T[i, 0], .05))))
    return out
def main():
    N = Net(); G = json.load(open(os.path.join(WORK, 'groups.json')))['groups']; B = json.load(open(os.path.join(HERE, 'bus_tracks.json')))['buses']; Z = np.load(os.path.join(HERE, 'bus_tracks.npz')); stop = {}
    for g in G:
        for l, off in g['now'].items(): stop[l] = (g['id'], N.L[l]['len'] - off)
    LP = line_points(N, G)
    for label, t0 in START.items():
        out, lines, byeye, stands = [], [], [], []; odd = 0
        for bi, b in enumerate(B):
            T = Z['b%d' % bi].astype(float)
            if T[-1, 0] < t0 - WARM or T[0, 0] > t0 + REC: continue
            T = dense(T); T = T[(T[:, 0] >= t0 - WARM - 5) & (T[:, 0] <= t0 + REC + 5)]
            if len(T) < 5: continue
            for g, L in LP.items(): byeye += [[round(t - t0, 2), g, b['id'], round(v, 1)] for t, v in crossed(L, T)]
            for pi, way in enumerate(match(N, T)):
                seq = ways(N, way); lane = [s[0] for s in seq]; edges = [e for e in (N.L[n]['edge'] for n in lane) if not e.startswith(':')]; edges = [e for i, e in enumerate(edges) if i == 0 or e != edges[i - 1]]
                if not edges: continue
                m = lane[-1]
                while m.startswith(':') and N.next.get(m): m = N.next[m][0]
                if lane[-1].startswith(':') and N.L[m]['edge'] != edges[-1]: edges.append(N.L[m]['edge'])          # it ends on a curve: the road the curve leads to
                more = [q.getID() for q in N.net.getEdge(edges[-1]).getOutgoing()]; edges = edges + more[:1]          # one road further, so that SUMO doesn't take it out at the end
                if lane[0].startswith(':'):          # it begins on a curve: SUMO wants the road before
                    e0 = next((n for n in N.next if not n.startswith(':') and any(m == lane[0] for m in N.next[n])), None) or next((N.L[n]['edge'] for n in N.next if any(m == lane[0] for m in N.next[n]) and not n.startswith(':')), None)
                    if e0 and N.L[e0]['edge'] != edges[0]: edges = [N.L[e0]['edge']] + edges
                # metres driven at every sample: positions on the lanes, laid one behind the other
                start = {}; acc = 0.0; where = []; j = 0; begin = [0.0]
                for i in range(1, len(seq)):
                    same = N.L[lane[i]]['edge'] == N.L[lane[i - 1]]['edge']; begin.append(begin[-1] if same else begin[-1] + N.L[lane[i - 1]]['len'])
                ks, ds = [], []; i = 0
                for k, n, p in way:
                    while i < len(seq) - 1 and lane[i] != n: i += 1
                    ks.append(k); ds.append(begin[i] + p)
                ds = np.maximum.accumulate(np.array(ds)); all_k = np.arange(ks[0], ks[-1] + 1); d = np.interp(all_k, ks, ds)          # (standing samples left out above lie on the line between)
                tt = T[all_k, 0] - t0; at = np.searchsorted(np.array(begin), d, side='right') - 1; ln, po = [], []
                for q, i in zip(d, at): n = lane[i]; ln.append(n); po.append(round(float(min(q - begin[i], N.L[n]['len'])), 2))
                v = dict(id='b%d_%d' % (bi, pi), bus=b['id'], len=b['len'], wid=b['wid'], edges=edges, t=[round(float(x), 2) for x in tt], lane=ln, pos=po); X = T[all_k]; from_ = 0
                for n, (i, j) in enumerate(rests(X)):
                    h = math.radians(90 - X[i, 3])          # (a track gives the nose of the bus)
                    if min(N.off(ln[i], po[i] - q, X[i, 1] - q * math.cos(h), X[i, 2] - q * math.sin(h)) for q in (0.0, b['len'] * .45, b['len'] * .9)) > BESIDE:          # cars get past: nobody has to wait
                        if i - from_ > 3: out.append(dict(v, id='%s%s' % (v['id'], 'xyzuvw'[n % 6] + str(n)), t=v['t'][from_:i + 1], lane=ln[from_:i + 1], pos=po[from_:i + 1]))
                        from_ = j; continue
                    if tt[j] - tt[i] >= STANDS and tt[j] > -WARM: stands.append([round(float(tt[i]), 1), round(float(tt[j]), 1), ln[i], po[i], b['id']])
                if len(tt) - from_ > 3: out.append(dict(v, t=v['t'][from_:], lane=ln[from_:], pos=po[from_:]))
                for i, n in enumerate(lane):
                    if n in stop:
                        s = begin[i] + stop[n][1]
                        if d[0] < s <= d[-1]: h = int(np.searchsorted(d, s)); f = (s - d[h - 1]) / max(d[h] - d[h - 1], 1e-6); lines.append([round(float(tt[h - 1] + f * (tt[h] - tt[h - 1])), 2), stop[n][0], v['id'], round(float((d[min(h + 1, len(d) - 1)] - d[max(0, h - 2)]) / max(tt[min(h + 1, len(d) - 1)] - tt[max(0, h - 2)], .1)), 1)])
                c = N.net.getEdge(edges[0]) if edges else None
                for a, e in zip(edges, edges[1:]): odd += 0 if any(q.getID() == e for q in N.net.getEdge(a).getOutgoing()) else 1
        lines.sort(); byeye.sort(); miss = [q for q in byeye if not any(abs(q[0] - r[0]) < 8 and q[1] == r[1] for r in lines)]; more = [r for r in lines if not any(abs(q[0] - r[0]) < 8 and q[1] == r[1] for q in byeye)]; print('   crossings from the track alone %d; not among those from the lanes %d %s; only from the lanes %d %s' % (len(byeye), len(miss), miss[:3], len(more), more[:3]))
        lines = byeye          # what the track itself says counts
        json.dump(dict(buses=out, lines=lines, stands=sorted(stands)), open(os.path.join(WORK, 'buses_%s.json' % label), 'w'))
        print('%s: %d pieces of %d buses, %d crossings of stop lines, %d steps that no road joins; metres a piece %s; stands in a lane %s' % (label, len(out), len({v['bus'] for v in out}), len(lines), odd, sorted(len(v['edges']) for v in out)[::12], [(round(q[0]), round(q[1] - q[0]), q[2]) for q in sorted(stands)]))
if __name__ == '__main__': main()
