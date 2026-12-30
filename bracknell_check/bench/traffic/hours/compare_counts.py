"""python3 compare_counts.py          do as many vehicles pass the count points in the recordings as the Department for Transport counted there? (job 26)
Every vehicle of a recording is followed as the game shows it (../odd/recording.py) and counted where it drives through a gate across the road at a count point (../lights/count_points.json, check_lights.count).
Writes recorded.csv, one row for each place, direction and recording: cars and vans an hour, counted and recorded.  The recordings have no lorries and no motorcycles, and their buses come from the timetable, so only cars and vans are compared.
Counted is the hour the recording lies in: 8 to 9, 14 to 15, 17 to 18; for the new recording from 17:30 to 18:30 the middle between 17 to 18 and 18 to 19."""
import collections, csv, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(TR, 'odd'), os.path.join(TR, 'lights')]
import recording as RC, check_lights as CL
RECORDINGS = [('0800', 'game', 'traffic/traffic_0800.bin', 'traffic/traffic_net.bin', (8,)), ('0800', 'job 30', 'lights/traffic_0800.bin', None, (8,)), ('1400', 'game', 'now/traffic_1400.bin', None, (14,)), ('1400', 'job 30', 'lights/traffic_1400.bin', None, (14,)), ('1730', 'game', 'now/traffic_1730.bin', None, (17,)), ('1730', 'job 30', 'lights/traffic_1730.bin', None, (17, 18))]
def gates():
    """[(gate, count point, the letter that is forward, the other one or None)] for every gate where was counted by the hour"""
    J = json.load(open(os.path.join(HERE, 'flow_hours.json'), encoding='utf-8')); at = {i: p for p in J['points'] for i in p['ids']}; out = []
    for g in CL.points():
        p = next((at[i] for i in g['ids'] if i in at), None)
        if not p: print('no count by the hour at', g['ids'], g['road'], g['name']); continue
        same = {w: math.cos(math.radians(a - g['forward'])) for w, a in dict(N=0, E=90, S=180, W=270).items() if w in p['counted']}; assert all(abs(c) > .3 for c in same.values()) and len({c > 0 for c in same.values()}) == len(same), (g['id'], g['forward'], same)
        out.append((g, p, next((w for w, c in same.items() if c > 0), None), next((w for w, c in same.items() if c < 0), None)))
    return out
def passed(R, P):
    """[[cars forward, cars back, vans forward, vans back] an hour]"""
    C = [[[0, 0] for _ in P] for _ in range(2)]; van = [n in ('van', 'panelvan') for n in R.head['kinds']]
    for i in range(R.n):
        t = np.arange(R.t0[i], R.t1[i], 1.0)
        if len(t) > 1: p = R.place(i, t); CL.gates(P, p['x'], p['y'], C[van[R.kind[i]]])
    return [[v * 3600.0 / R.T for v in a + b] for a, b in zip(*C)]
def main():
    G = gates(); rows = []; nets = {}
    for label, whose, f, net, hours in RECORDINGS:
        if net not in nets: nets[net] = RC.Net(net and os.path.join(TR, net))
        R = RC.Rec(os.path.join(TR, f), nets[net]); D = passed(R, [g for g, *_ in G])
        for (g, p, a, b), d in zip(G, D):
            for k, w in enumerate((a, b)):
                if w is None: continue          # Winkfield Row: only one direction was counted
                n = {q: sum(p['counted'][w][q][h - 7] for h in hours) / len(hours) for q in ('cars', 'vans')}; rows.append(dict(time=label, recording=whose, point=p['id'], road=p['road'], name=p['name'], to=w, counted_on=p['date'], counted_cars=round(n['cars']), counted_vans=round(n['vans']), recorded_cars=round(d[k]), recorded_vans=round(d[k + 2])))
    with open(os.path.join(HERE, 'recorded.csv'), 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
    return rows
def tables(rows):
    tot = lambda r, w: r[w + '_cars'] + r[w + '_vans']; S = collections.OrderedDict(); T = collections.OrderedDict()
    for r in rows:
        for D, k in ((S, (r['time'], r['recording'], 'all')), (S, (r['time'], r['recording'], 'A roads' if r['road'][0] == 'A' else 'other roads')), (T.setdefault((r['point'], r['road'], r['name'], r['counted_on'][:4]), {}), (r['time'], r['recording']))): q = D.setdefault(k, [0, 0]); q[0] += tot(r, 'counted'); q[1] += tot(r, 'recorded')
    print('| time | recording | counted, all %d places | recorded | share | A roads | other roads |\n|---|---|---|---|---|---|---|' % len(T))
    for t, w in dict.fromkeys((r['time'], r['recording']) for r in rows): c, d = S[t, w, 'all']; print('| %s:%s | %s | %d | %d | **%.0f %%** | %.0f %% | %.0f %% |' % (t[:2], t[2:], w, c, d, 100 * d / c, *(100 * S[t, w, k][1] / S[t, w, k][0] for k in ('A roads', 'other roads'))))
    print('\n| place | counted in | 08:00 counted | game | job 30 | 14:00 counted | game | job 30 | 17:30 counted | game | job 30 |\n|---|---|---|---|---|---|---|---|---|---|---|')
    for (i, road, name, y), D in sorted(T.items(), key=lambda q: -q[1]['0800', 'game'][0]): print('| %s (%d) | %s | %s |' % (' '.join(filter(None, (road if len(road) > 1 else '', name))), i, y, ' | '.join('%d | %d | %d' % (D[t, 'game'][0], D[t, 'game'][1], D[t, 'job 30'][1]) for t in ('0800', '1400', '1730'))))
if __name__ == '__main__': tables(main())
