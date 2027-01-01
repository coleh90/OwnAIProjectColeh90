"""Tests walk_route_r1.py against paths.json.gz and roads.json.gz themselves, not against its own graph.
    python3 test_walk.py [n_starts]     60 random points on the walkers' network (seed 1) to all 249 places"""
import gzip, json, math, random, sys, time, collections
import walk_route_r1 as W, route_r1 as RT
WAYS = []
for f, road in (('paths.json.gz', False), ('roads.json.gz', True)):
    WAYS += [(w, road) for w in json.load(gzip.open(f, 'rt', encoding='utf-8'))['ways']]
PLACES = json.load(open('places.json', encoding='utf-8'))
cm = lambda p: (round(p[0] * 100), round(p[1] * 100))
SEG = {}          # raw piece -> tags, both ways round
for w, road in WAYS:
    for a, b in zip(w['points'], w['points'][1:]): SEG[(cm(a), cm(b))] = SEG[(cm(b), cm(a))] = (w['tags'], road)
def bad_tags(t, road): return (road and t.get('highway') in ('trunk', 'trunk_link', 'motorway', 'motorway_link', 'busway')) or t.get('foot') == 'no'
def check_pieces(r, faults, steps):
    P = [cm(p) for p in r['points']]
    for i in range(1, len(P) - 2):          # the first and last piece are parts of a piece
        s = SEG.get((P[i], P[i + 1]))
        if s is None: faults['piece not in the data'] += 1
        elif bad_tags(*s): faults['trunk road or no walking'] += 1
        elif not steps and s[0].get('highway') == 'steps': faults['steps although without steps'] += 1
def fits(kind, a):
    if a is None: return True
    want = RT.kind_of(a); return kind == want or abs(abs(a) - {'straight on': 0, 'slight left': 35, 'slight right': 35, 'left': 90, 'right': 90, 'sharp left': 150, 'sharp right': 150, 'turn round': 180}[kind]) < 25
def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    t = time.perf_counter(); W.load('walk.bin'); load_s = time.perf_counter() - t
    rnd = random.Random(1); ok_ways = [w for w, road in WAYS if not bad_tags(w['tags'], road)]; starts = []
    while len(starts) < n:
        w = rnd.choice(ok_ways); i = rnd.randrange(len(w['points']) - 1); a, b = w['points'][i], w['points'][i + 1]; f = rnd.random(); starts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
    times, none, faults, short, kinds, wrong_kind, trips = [], collections.Counter(), collections.Counter(), [], collections.Counter(), [], {}
    for si, (x, y) in enumerate(starts):
        for pi, p in enumerate(PLACES):
            t = time.perf_counter(); r = W.find(x, y, 0.0, p['east'], p['north']); times.append((time.perf_counter() - t) * 1000)
            if r is None: none[p['name']] += 1; continue
            check_pieces(r, faults, True); line = math.hypot(p['east'] - x, p['north'] - y)
            d0 = math.dist(r['points'][0], (x, y)) + math.dist(r['points'][-1], (p['east'], p['north']))
            if r['metres'] + d0 < line - 1.0: short.append((si, p['name'], r['metres'], line))
            trips[(si, pi)] = r['metres'] + d0
            for tt in r['turns'][1:-1]:
                kinds[tt['kind']] += 1; a = RT._change(r['points'], r['_dist'], tt['at'], tt['at'])
                if not fits(tt['kind'], a): wrong_kind.append((tt['kind'], round(a)))
    # no steps: 300 trips
    ns = 0
    for k in range(300):
        (x, y), p = rnd.choice(starts), rnd.choice(PLACES); r = W.find(x, y, 0.0, p['east'], p['north'], steps=False)
        if r: check_pieces(r, faults, False); ns += 1
    # the way back, for 300 trips: from the place to the start
    back = []
    for k in range(300):
        si, pi = rnd.randrange(n), rnd.randrange(len(PLACES))
        if (si, pi) not in trips: continue
        (x, y), p = starts[si], PLACES[pi]; r = W.find(p['east'], p['north'], 0.0, x, y)
        if r and r['metres'] > 2 * trips[(si, pi)] + 50: back.append((si, p['name'], round(trips[(si, pi)]), round(r['metres'])))
    ts = sorted(times); avg = sum(ts) / len(ts)
    print('walk.bin loaded in %.3f s' % load_s)
    print('1. trips: %d, with a way %d, without: %d  %s' % (len(times), len(trips), sum(none.values()), none.most_common(5)))
    print('2. faults (with steps, and %d trips without steps): %s' % (ns, dict(faults) or 'none'))
    print('3. find: average %.1f ms, worst of 95 in 100 %.1f ms, worst %.1f ms  (goal: average under 40 ms)' % (avg, ts[int(len(ts) * .95) - 1], ts[-1]))
    print('4. shorter than the straight line: %d %s;  way back more than twice as long (of 300): %d %s' % (len(short), short[:3], len(back), back[:5]))
    print('5. turns: %d, kind not fitting the points: %d %s;  kinds %s' % (sum(kinds.values()), len(wrong_kind), wrong_kind[:5], dict(kinds)))
    print('OK' if not faults and not short and not wrong_kind and avg < 40 else 'NOT OK')
if __name__ == '__main__': main()
