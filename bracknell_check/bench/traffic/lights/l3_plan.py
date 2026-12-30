"""l3: the times of the programmes that run in step (job 30).   python3 l3_plan.py   -> work/plan_<time>.json

Who drives where is known from the trips: how many cars an hour each light must pass, and which light they come to next, after how many seconds.
Green is shared out by that (never under 8 s); the offsets are then moved to and fro, two seconds at a time, until the cars that leave one light meet the fewest reds at the next (a small TRANSYT).
Reds in a ring count four times: there is only room for a few cars."""
import collections, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import l1_lines as L1, plans
WORK = L1.WORK; ROUND = 60.0; SAT = 1700.0
def main():
    G = json.load(open(os.path.join(WORK, 'groups.json')))['groups']; Y = json.load(open(os.path.join(WORK, 'ways.json'))); ln = Y['length']; C = plans.controllers(G); lane_edge = lambda l: l.rsplit('_', 1)[0]; elen = {}; speed = {}
    for l, m in ln.items(): elen.setdefault(lane_edge(l), m)
    curve = {}          # (road, next road) -> metres between
    links = collections.defaultdict(set)
    for l, L in Y['next'].items():
        for q in L: curve.setdefault((lane_edge(l), lane_edge(q[1])), q[2])
    of = {}
    for i, g in enumerate(G):
        for q in g['links']: of.setdefault((lane_edge(q[0]), lane_edge(q[1])), i)
    where = {}
    for ci, c in enumerate(C):
        for k, z in enumerate(c['stages']):
            for i in z: where.setdefault(i, []).append((ci, k))
    for label in ('0800', '1400', '1730'):
        flow = collections.Counter(); after = collections.Counter(); far = {}
        for k in ('fit', 'local'):
            for m in re.finditer(r'<route edges="([^"]+)"', open(os.path.join(WORK, '%s_%s.rou.xml' % (label, k))).read()):
                E = m[1].split(); last = None; d = 0.0
                for a, b in zip(E, E[1:]):
                    d += elen.get(a, 0.0); i = of.get((a, b))
                    if i is not None:
                        flow[i] += 1.5
                        if last is not None and d < 1300: after[last, i] += 1.5; far[last, i] = d
                        last, d = i, 0.0
                    d += curve.get((a, b), 0.0)
        out = {}; S = {}
        for ci, c in enumerate(C):
            if c['kind'] != 'stages': continue
            y = [max([flow[i] / max(1, len(G[i]['now'])) / SAT for i in z if not (k and i in c['stages'][0])] or [0.0]) for k, z in enumerate(c['stages'])]; n = len(y); lost = n * (5.0 + c['allred']); T = ROUND if c['site'] in plans.STEP else min(90.0, max(60.0, lost + 11.0 * n + 14)); spare = T - lost - 8.0 * n; w = [v + .01 for v in y]; g = [8.0 + spare * v / sum(w) for v in w]
            if len(c['stages'][-1]) == 0: g = [T - lost - 10.0, 10.0]
            g = [round(v) for v in g]; g[w.index(max(w))] += T - lost - sum(g); out[c['id']] = dict(round=T, green=g, y=[round(v, 3) for v in y], step=c['site'] in plans.STEP, offset=0.0); S[ci] = out[c['id']]
        def window(ci, i, o):
            """green of group i in its controller, seconds from the offset: [(from, to)]"""
            c, p = C[ci], S[ci]; t = o; W = []
            for k, z in enumerate(c['stages']):
                if i in z: W.append((t, t + p['green'][k]))
                t += p['green'][k] + 5.0 + c['allred']
            if len(W) == 2 and abs(W[0][1] + 5.0 + c['allred'] - W[1][0]) < .1: W = [(W[0][0], W[1][1])]
            return W
        ring = {i for i, g in enumerate(G) if sum(ln[l] - off for l, off in g['now'].items()) / max(1, len(g['now'])) < 60 and g['links']}
        pairs = [(a, b, f, far[a, b]) for (a, b), f in after.items() if where.get(a) and where.get(b) and S.get(where[a][0][0], {}).get('step') and S.get(where[b][0][0], {}).get('step') and where[a][0][0] != where[b][0][0]]
        def cost(o, only=None):
            z = 0.0
            for a, b, f, d in pairs:
                ca, cb = where[a][0][0], where[b][0][0]
                if only is not None and ca != only and cb != only: continue
                tt = 2.0 + d / 10.5; Wb = window(cb, b, o[cb]); w = 0.0; n = 0
                for u, v in window(ca, a, o[ca]):
                    for q in (.05, .2, .35, .5, .7, .9):          # most leave early in the green
                        t = (u + q * (v - u) + tt); n += 1; w += min([0.0 if (t - x) % ROUND < y - x else (x - t) % ROUND for x, y in Wb] or [30.0])
                z += f * (4.0 if b in ring else 1.0) * (1.0 if d < 400 else .5) * w / max(n, 1)
            return z
        o = {ci: 0.0 for ci in S}; step = [ci for ci in S if S[ci]['step']]
        for start in range(3):          # from three beginnings, the best counts
            import random
            q = random.Random(start); p = {ci: float(q.randrange(0, 60, 2)) if start else 0.0 for ci in S}
            for _ in range(12):
                was = dict(p)
                for ci in step: p[ci] = min((cost({**p, ci: float(x)}, ci), float(x)) for x in range(0, 60, 2))[1]
                if was == p: break
            if start == 0 or cost(p) < best[0]: best = (cost(p), dict(p))
        for ci in step: S[ci]['offset'] = best[1][ci]
        json.dump(dict(controllers=out, flow={G[i]['id']: round(f) for i, f in flow.items()}), open(os.path.join(WORK, 'plan_%s.json' % label), 'w'), indent=0); tot = sum(f for a, b, f, d in pairs)
        print('%s: %d pairs of lights one after the other, %.0f cars an hour between them; wait at the next light %.1f s on average (all offsets 0: %.1f)' % (label, len(pairs), tot, best[0] / max(tot, 1), cost({ci: 0.0 for ci in S}) / max(tot, 1)))
        if label == '0800': [print('   %-24s round %.0f offset %2.0f green %s  y %s' % (i, v['round'], v['offset'], v['green'], v['y'])) for i, v in out.items() if v['step']]
if __name__ == '__main__': main()
