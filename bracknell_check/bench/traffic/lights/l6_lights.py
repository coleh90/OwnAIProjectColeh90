"""l6: what every light shows (job 30).   python3 l6_lights.py 0800   -> work/lights_0800.bin   (after l4_run.py)

The file is made like the recordings: 8 bytes "BRKLITE1", the length of the head, the head (JSON), then the arrays named in head['arrays'], packed with zlib.
head: clock (second of the day at which it begins), seconds, dt (a step of the times, 0.5 s), states ["off", "red", "red+amber", "green", "amber"],
      groups [{id: "twin_bridges/s0.0", site, approaches, kind}]: lights that always show the same; kind "junction", "crossing" (cars at a crossing for walkers), "walkers" (the little men there: red or green), "off"
arrays: head (for every light of heads.json, in its order, the number of its group), g0 (where each group's changes begin; one number more than groups), t (at which step), c (which state from then on).
The first change of every group is at step 0, so it is always known what a light shows.
lines.json (the same for all times): where each group's stop line crosses the lanes it is for: [{id, at: [[lane, x, y, cos, sin]]}], Unreal cm; for check_lights.py and odd.py"""
import collections, gzip, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import l1_lines as L1, l5_export as L5, plans
WORK = L1.WORK; STATES = ['off', 'red', 'red+amber', 'green', 'amber']; CODE = {'R': 1, 'X': 2, 'G': 3, 'A': 4}; STEP = .5
MAN = (2.0, 8.0)          # the green man comes 2 s after red and goes 8 s before its end: whoever has begun to cross gets over
def lines(G):
    """where the stop lines cross the lanes of traffic_net.bin"""
    import recording as RC
    N = RC.Net(); I = {l[0]: (i, l[1] / max(l[2], 1e-6)) for i, l in enumerate(json.load(gzip.open(os.path.join(HERE, 'lanes.json.gz')))['lanes'])}; out = []
    for g in G:
        at = []
        for l, (s, e, how) in sorted(g['lanes'].items()): i, k = I[l]; d = s * k * 100.0; P = N.at([i, i], [d - 60.0, d + 60.0]) if d + 60 < N.len[i] else N.at([i, i], [N.len[i] - 120.0, N.len[i]]); p = N.at([i], [d])[0]; v = P[1] - P[0]; a = float(np.hypot(v[0], v[1])) or 1.0; at.append([l, round(float(p[0]), 1), round(float(p[1]), 1), round(float(v[0]) / a, 4), round(float(v[1]) / a, 4)])
        out.append(dict(id=g['id'], at=at))
    open(os.path.join(HERE, 'lines.json'), 'w').write('[\n' + ',\n'.join(json.dumps(o, separators=(',', ':')) for o in out) + '\n]\n'); return out
def main(label):
    G = json.load(open(os.path.join(WORK, 'groups.json')))['groups']; Z = json.load(open(os.path.join(WORK, 'shown_%s.json' % label))); H = L1.heads(); start = {'0800': 28800, '1400': 50400, '1730': 63000}[label]; groups, runs = [], []; head = np.full(len(H), 65535)
    walk = {i for c in plans.controllers(G) if c['kind'] == 'walk' for i in c['stages'][0]}
    for i, g in enumerate(G):
        q = Z['shown'].get(g['id']); kind = 'off' if g['site'] in plans.OFF else 'crossing' if i in walk else 'junction'
        if q is None and kind != 'off': raise SystemExit('nothing known of ' + g['id'])
        for h in g['heads']: head[h] = len(groups)
        groups.append(dict(id=g['id'], site=g['site'], approaches=sorted({a for a, n in g['legs']}), kind=kind)); runs.append([(int(round(t / STEP)), CODE[s]) for t, s in q] if kind != 'off' else [(0, 0)])
    for c in plans.controllers(G):          # the little men
        if c['kind'] != 'walk': continue
        q = Z['shown'][G[c['stages'][0][0]]['id']]; L = [(0, 1)]
        for (t, s), (t2, s2) in zip(q, q[1:] + [[Z['seconds'], '-']]):
            if s == 'R' and t2 - t > sum(MAN) + 1.0: L += [(int((t + MAN[0]) / STEP), 3), (int((t2 - MAN[1]) / STEP), 1)]
        groups.append(dict(id=c['id'], site=c['site'], approaches=sorted({a for i in c['stages'][0] for a, n in G[i]['legs']}), kind='walkers')); runs.append(L)
    assert (head < 65535).all(), 'a light without a group'
    lines(G); g0 = np.r_[0, np.cumsum([len(r) for r in runs])]; t = [a for r in runs for a, b in r]; s = [b for r in runs for a, b in r]
    mb = L5.write(os.path.join(WORK, 'lights_%s.bin' % label), b'BRKLITE1', dict(what='what the 529 traffic lights of Bracknell and Crowthorne show while traffic_%s.bin plays (job 30)' % label, clock=start, seconds=Z['seconds'], dt=STEP, states=STATES, heads=len(H), given_up=len(Z.get('given_up', [])), groups=groups), [('head', 'H', head), ('g0', 'I', g0), ('t', 'H', t), ('c', 'B', s)])
    n = collections.Counter(x['kind'] for x in groups); print('lights_%s.bin: %d lights in %d groups (%s), %d changes, %.0f kB' % (label, len(H), len(groups), ', '.join('%d %s' % (v, k) for k, v in n.items()), len(t), mb * 1000)); return groups, runs
if __name__ == '__main__': main(sys.argv[1])
