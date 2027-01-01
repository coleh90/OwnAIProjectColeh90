"""python3 test_hours.py [folder]          job 26: are the numbers those of the department, do the estimates hold, is share() right, is counting in the recordings right?
folder: the files make_hours.py reads, and dft_aadf_local_authority_id_180.csv, .._113, .._179, .._135 from the same address (downloads/aadf/...): the department's own yearly averages, which nothing here is made from.  Without the folder only the last two parts run."""
import glob, json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import flows_r1 as F
J = json.load(open(os.path.join(HERE, 'flow_hours.json'), encoding='utf-8')); FAULTS = []; KINDS = ('cars', 'vans', 'lorries', 'motorcycles')
def put(name, ok, what=''): FAULTS.extend([] if ok else [name]); print('%-62s %-5s %s' % (name, 'ok' if ok else 'FAULT', what))
def against_the_files(folder):
    import pandas as pd
    R = pd.concat([pd.read_csv(f, low_memory=False) for f in glob.glob(os.path.join(folder, 'dft_rawcount_*.csv'))]); R = R[R.easting.between(482000, 491000) & R.northing.between(163000, 173000)]; col = dict(cars='cars_and_taxis', vans='lgvs', lorries='all_hgvs', motorcycles='two_wheeled_motor_vehicles', buses='buses_and_coaches', cycles='pedal_cycles'); n = bad = 0; last = []
    G = {k: g.sort_values('hour') for k, g in R.groupby(['count_point_id', 'count_date', 'direction_of_travel'])}
    for p in J['points']:
        for w, D in p['counted'].items():
            g = G[p['id'], p['date'], w]
            for k, L in D.items(): n += 12; bad += list(g[col[k]]) != L or list(g.hour) != J['counted_hours']
            bad += list(g.all_motor_vehicles) != [sum(D[k][i] for k in KINDS + ('buses',)) for i in range(12)]
        q = R[R.count_point_id.isin(p['ids']) & ~R.count_date.between('2020-03-17', '2021-07-18')]; last.append(q.count_date.max() == p['date'] and set(q[q.count_date == p['date']].direction_of_travel) == set(p['counted']))
    put('as counted: every number against the raw counts', not bad and all(last) and {i for p in J['points'] for i in p['ids']} == set(R.count_point_id), '%d numbers, %d wrong; every place is there, with its last day outside the Covid rules' % (n, bad))
    A = pd.concat([pd.read_csv(f, low_memory=False) for f in glob.glob(os.path.join(folder, 'dft_aadf_local*.csv'))]); q = []
    for p in J['points']:
        a = A[(A.count_point_id == p['id']) & (A.year == int(p['date'][:4]))].iloc[0]; assert a.estimation_method == 'Counted'; q.append((sum(F.flow(h, d, p['id']) for h in range(24) for d in range(7)) / 7, int(a.all_motor_vehicles - a.buses_and_coaches)))
    r = sorted(a / b for a, b in q); put("the estimates: a day of the whole week against the department's", .95 < sum(a for a, b in q) / sum(b for a, b in q) < 1.05 and r[0] > .9 and r[-1] < 1.2, '%.3f of its yearly averages for the same counts, together; the %d places from %.2f to %.2f, half of them within %.0f %%' % (sum(a for a, b in q) / sum(b for a, b in q), len(r), r[0], r[-1], 100 * sorted(abs(v - 1) for v in r)[len(r) // 2]))
def shares():
    N, H, E = J['national'], J['counted_hours'], J['estimated_hours']; far = 0.0; every = [F.share(h, d, p) for p in F.points() for d in range(7) for h in range(24)]
    for p in J['points']:          # on the weekday it was counted share() gives back what stands in the file, by day and by night
        both = lambda part, i: sum(D[k][i] for D in p[part].values() for k in KINDS)
        for part, hours in (('counted', H), ('estimated', E)): far = max(far, *(abs(F.flow(h, p['weekday'], p['id']) - both(part, i)) for i, h in enumerate(hours)))
    put('flow() on the day of the count is what the file says', far < .6, 'at most %.2f vehicles an hour off (the estimates are rounded)' % far)
    town = [p['id'] for p in J['points'] if 485000 <= p['east'] <= 490000 and 165000 <= p['north'] <= 172000]; put('the town is the sum of its places', all(abs(sum(F.flow(h, d, i) for i in town) - F.flow(h, d)) < 1e-6 for h in range(24) for d in range(7)), '%d places' % len(town))
    put('Monday eight to nine is 1, everywhere', all(F.share(8, 0, p) == 1.0 for p in F.points()) and F.share(8, 0) == F.share(8.99, 7) == 1.0 and all(0 < v < 20 for v in every), 'the others from %.3f to %.2f' % (min(every), max(every)))
    print('    the town, the hours from 0 to 23:'); [print('    %s  %s' % (n, ' '.join('%.2f' % F.share(h, d) for h in range(24)))) for d, n in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'))]
    F.X.clear(); t = time.perf_counter(); F.share(8, 0); a = time.perf_counter() - t; t = time.perf_counter(); [F.share(17.5, 4, 6910) for _ in range(100000)]; print('    the first question %.0f ms, every other one %.5f ms' % (a * 1e3, (time.perf_counter() - t) * 1e3 / 1e5))
def counting():
    """the same cars counted in another way: by the lanes the recording says they drive on, without working out where they are"""
    import numpy as np, compare_counts as K, recording as RC
    N = RC.Net(); R = RC.Rec(os.path.join(K.TR, 'now', 'traffic_1730.bin'), N); G = [g for g, *_ in K.gates()]; D = K.passed(R, G); worst = 0.0
    for g, d in zip(G, D):
        x, y = (g['e'] - 488000) * 100, (168000 - g['n']) * 100; L = {}; n = [0, 0]
        for l in range(len(N.len)):
            q = N.pts[N.start[l]:N.start[l + 1]]
            if q[:, 0].min() > x + 3000 or q[:, 0].max() < x - 3000 or q[:, 1].min() > y + 3000 or q[:, 1].max() < y - 3000: continue
            al = (q[:, 0] - x) * g['c'] + (q[:, 1] - y) * g['s']; la = (q[:, 1] - y) * g['c'] - (q[:, 0] - x) * g['s']; c = N.cum[N.start[l]:N.start[l + 1]]
            for i in np.flatnonzero((al[:-1] < 0) != (al[1:] < 0)):
                f = -al[i] / (al[i + 1] - al[i])
                if -g['left'] * 100 - 60 < la[i] + f * (la[i + 1] - la[i]) < g['right'] * 100 + 60: L[l] = (c[i] + f * (c[i + 1] - c[i]), 0 if al[i] < 0 else 1)
        for i in range(R.n):
            for q in range(R.p0[i], R.p0[i + 1]):
                at = L.get(int(R.pl[q]))
                if at and R.po[q] <= at[0] < R.po[q] + ((R.ps[q + 1] if q + 1 < R.p0[i + 1] else R.ks[R.k0[i + 1] - 1]) - R.ps[q]) * 100: n[at[1]] += 1
        worst = max(worst, *(abs(n[k] * 3600 / R.T - d[k] - d[k + 2]) for k in (0, 1)))
    put('counting at the gates against counting by lanes, now/traffic_1730', worst <= 12.1, 'at most %.0f cars an hour apart at any of the %d gates (one car in the 20 minutes counts as 3)' % (worst, len(G)))
if __name__ == '__main__':
    if len(sys.argv) > 1: against_the_files(sys.argv[1])
    shares(); counting(); print('\n' + ('all right' if not FAULTS else '%d FAULTS: %s' % (len(FAULTS), FAULTS))); sys.exit(bool(FAULTS))
