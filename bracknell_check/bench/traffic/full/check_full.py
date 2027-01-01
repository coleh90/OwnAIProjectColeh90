"""Before and after (job 32): the recordings of job 30 and the fuller ones, measured by the same three checks: ../hours/compare_counts.py, ../lights/check_lights.py, ../odd/odd.py.

    python3 check_full.py 1730 [0800 1400]          -> checks_<time>.json and a table; the new files lie in this folder, those of job 30 in ../lights
    python3 check_full.py 2345 [0430 ...]           the seven times of job 46: nothing of job 30 to compare them with; what is counted comes from f0_demand.in_hour (at night the count's estimates)

odd.py keeps every car of the hour in memory, a fifth of a second at a time; with fuller roads that is more than 7 GB.  So it runs here two and a half minutes at a time, each in a process of its own, and the lists are put together."""
import collections, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.environ.get('TRAFFIC') or os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(TR, d) for d in ('odd', 'lights', 'hours')]; STEP = 150
def plain(o): return o.item() if hasattr(o, 'item') else sorted(o) if isinstance(o, set) else str(o)          # numpy's own numbers
def files(label, folder=None):
    old = tuple(os.path.join(TR, 'lights', '%s_%s.bin' % (k, label)) for k in ('traffic', 'lights')); new = tuple(os.path.join(folder or HERE, '%s_%s.bin' % (k, label)) for k in ('traffic', 'lights')); return {'job 30': old, 'job 32': new} if os.path.exists(old[0]) else {'job 46': new}
def odd_part(path, lights, a, b):
    import odd as O, recording as RC, check_lights as CL
    o, i, _ = O.scan(path, RC.Net(os.environ.get('NET') or None), O.Town(), a, b, RC.Buses(), CL.Shown(lights)); print('@' + json.dumps([o, i], default=plain))
SMOOTH = os.path.join(TR, 'odd', 'traffic_net_r2.bin')          # the lanes of job 29, which the game uses once step 1 of the installer is in
def odd_all(path, lights, net=''):
    import recording as RC, odd as O; T = RC.read(path)[0]['seconds']; out = {k: [] for k in O.KINDS}; I = collections.Counter(); a = 0
    while a < T - 1:
        b = min(T, a + STEP); r = subprocess.run([sys.executable, os.path.abspath(__file__), '--odd', path, lights, str(a), str(b)], capture_output=True, text=True, env=dict(os.environ, NET=net)); L = next((l for l in r.stdout.split('\n') if l.startswith('@')), None)
        if not L: raise SystemExit(r.stdout[-800:] + r.stderr[-2000:])
        o, i = json.loads(L[1:]); [out[k].extend(v) for k, v in o.items()]; I.update({k: v for k, v in i.items() if k in ('vehicle_hours', 'km')}); a = b
    n = RC.read(path)[0]['vehicles']; return dict(cars=n, minutes=T / 60, vehicle_hours=round(I['vehicle_hours'], 1), km=round(I['km']), counts={k: len(v) for k, v in out.items()}, one_place_s=round(sum(e['size'] for e in out['one_place']), 1), per_1000={k: round(1000 * len(v) / n, 2) for k, v in out.items()})
def lights_part(path, lights):
    import check_lights as CL; L = []; res, R, S = CL.report(path, lights, say=L.append); print('@' + json.dumps([res, L], default=plain))
def lights_all(path, lights):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), '--lights', path, lights], capture_output=True, text=True); L = next((l for l in r.stdout.split('\n') if l.startswith('@')), None)
    if not L: raise SystemExit(r.stdout[-800:] + r.stderr[-2000:])
    return json.loads(L[1:])
def counts(label, F):
    import compare_counts as CC, recording as RC; from f0_demand import in_hour; G = CC.gates(); N = RC.Net(); out = {}; rows = []
    for whose, (path, _) in F.items():
        D = CC.passed(RC.Rec(path, N), [g for g, *_ in G]); S = collections.Counter()
        for (g, p, a, b), d in zip(G, D):
            for k, w in enumerate((a, b)):
                if w is None: continue
                c = in_hour(p, w, label); r = d[k] + d[k + 2]; kind = 'A roads' if p['road'][0] == 'A' else 'other roads'; rows.append((whose, p['id'], p['road'], p['name'], w, round(c), round(r)))
                for z in ('all', kind): S[z, 'counted'] += c; S[z, 'recorded'] += r
        out[whose] = {z: round(S[z, 'recorded'] / S[z, 'counted'], 3) for z in ('all', 'A roads', 'other roads')}
    return out, rows
def main(label, folder=None):
    F = files(label, folder); f = os.path.join(folder or HERE, 'checks_%s.json' % label); old = json.load(open(f)) if os.path.exists(f) else {}; C, rows = counts(label, F); J = dict(counts=C, places=rows)
    for whose, (p, l) in F.items():          # what was measured on the same file is not measured again
        q = old.get(whose, {}); b = os.path.getsize(p); q = q if q.get('bytes') == b else {}; J[whose] = dict(bytes=b, megabytes=round(b / 1e6, 1), lights=q.get('lights') or lights_all(p, l), odd=q.get('odd') or odd_all(p, l), odd_smooth=q.get('odd_smooth') or odd_all(p, l, SMOOTH)); json.dump({**old, **J}, open(f, 'w'), indent=0, default=plain)
    json.dump(J, open(f, 'w'), indent=0, default=plain); L = lambda q: q['lights'][0]; O = lambda q: q['odd']; Z = lambda q: q['odd_smooth']; print('\n%s:%s\n| | %s |\n|---|%s' % (label[:2], label[2:], ' | '.join(F), '---|' * len(F)))
    def row(name, f): print('| %s | %s |' % (name, ' | '.join(f(J[w], w) for w in F)))
    row('cars in the hour', lambda q, w: '%d' % O(q)['cars']); row('of the counted cars: all places; A roads; other roads', lambda q, w: '%.0f %%; %.0f %%; %.0f %%' % tuple(100 * C[w][z] for z in ('all', 'A roads', 'other roads')))
    row('cars over a stop line; at red', lambda q, w: '%d; **%d**' % (L(q)['cars']['passed'], L(q)['cars']['red'])); row('buses over a stop line; at red', lambda q, w: '%d; **%d**' % (L(q)['buses']['passed'], L(q)['buses']['red']))
    row("two cars in one place, for every 1,000 cars: December's lanes; smooth lanes", lambda q, w: '%.0f; %.0f' % (O(q)['per_1000']['one_place'], Z(q)['per_1000']['one_place'])); row('a car in a bus', lambda q, w: '%d; %d' % (O(q)['counts']['in_bus'], Z(q)['counts']['in_bus']))
    for k, name in (('close', 'less than 1 m behind somebody at more than 5 m/s'), ('crossing', 'crosses less than 1 s behind another'), ('brake', 'brakes harder than 4 m/s2'), ('sideways', 'jumps or slides to the side'), ('crab', 'points more than 20 degrees away from where it goes'), ('spin', 'turns faster than 60 degrees a second'), ('idle', 'stands 40 s for no reason'), ('waits', 'waits at a free junction')): row(name + ', for every 1,000 cars', lambda q, w: '%.0f; %.0f' % (O(q)['per_1000'][k], Z(q)['per_1000'][k]))
    row('hours that all cars drive or wait', lambda q, w: '%.0f' % O(q)['vehicle_hours']); row('waiting at lights, s a car; stands of more than 90 s', lambda q, w: '%.0f; %d' % (L(q)['wait']['mean'], L(q)['wait']['over_90'])); row('longest queues', lambda q, w: ', '.join('%s %d m' % (g.split('/')[0].replace('_', ' '), m) for g, m, n, k in L(q)['queue'][:3])); row('given up in the simulation', lambda q, w: '%s' % L(q).get('given_up', '-')); row('MB', lambda q, w: '%.1f' % q['megabytes'])
    return J
if __name__ == '__main__':
    if sys.argv[1] == '--odd': odd_part(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]))
    elif sys.argv[1] == '--lights': lights_part(sys.argv[2], sys.argv[3])
    else: [main(l, os.environ.get('FOLDER')) for l in sys.argv[1:]]
