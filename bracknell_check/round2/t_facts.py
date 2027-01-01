"""python3 t_facts.py [file place_facts.json] [places 20] [seed 21]     the facts about the places, worked out again from the raw data (job 21)

Nothing of place_facts.py, route_r1 or walk_route_r1 is used.  Then two things for all 249: the street in the place's own name, and stops where no bus ever stops."""
import collections, heapq, json, math, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SAT = os.path.join(HERE, '..', 'bench', 'satnav'); sys.argv, ARG = [sys.argv[0], 'bus_r2'], sys.argv[1:]
import raw, t_buses as TB
F = json.load(open(ARG[0] if ARG else os.path.join(SAT, 'place_facts.json'), encoding='utf-8')); N = int(ARG[1]) if len(ARG) > 1 else 20; SEED = int(ARG[2]) if len(ARG) > 2 else 21
BY = {f['name']: f for f in F}; P = {p['name']: p for p in raw.places()}; ROADS = raw.ways('roads'); NAMED = [w for w in ROADS if w['tags'].get('name') or w['tags'].get('ref')]; SEG = raw.Segs(NAMED)
PED = {}
for w in raw.ways('paths'):
    if w['tags'].get('name') and w['tags']['highway'] == 'pedestrian': PED.setdefault(w['tags']['name'], []).append(w)
PED = {k: raw.Segs(v) for k, v in PED.items()}
USUAL = {'motorway': 70, 'trunk': 60, 'primary': 40, 'secondary': 40, 'tertiary': 30, 'residential': 30, 'unclassified': 40, 'living_street': 10, 'service': 12}
class Car:
    """fastest way by car over the raw roads, every point a node: the posted limit or the usual one times 0.87, 1.5 s at each junction; private ground only at the two ends"""
    def __init__(s):
        s.ws = [w for w in ROADS if not raw.car_closed(w['tags'])]; s.out = collections.defaultdict(list); back = collections.defaultdict(list)
        for w in s.ws:
            d, sp, pr = raw.way_dir(w['tags']), s.mps(w['tags']), raw.car_private(w['tags'])
            for p, q in zip(w['points'], w['points'][1:]):
                a, b = s.cm(p), s.cm(q); m = math.dist(p, q)
                if a == b: continue
                if d >= 0: s.out[a].append((b, m, m / sp, pr)); back[b].append(a)
                if d <= 0: s.out[b].append((a, m, m / sp, pr)); back[a].append(b)
        def reach(start, near):
            seen, todo = {start}, [start]
            while todo:
                for y in near(todo.pop()):
                    if y not in seen: seen.add(y); todo.append(y)
            return seen
        hub = s.cm(next(w for w in s.ws if w['tags'].get('name') == 'Met Office Roundabout')['points'][0]); s.good = reach(hub, lambda x: [o[0] for o in s.out.get(x, ())]) & reach(hub, lambda x: back.get(x, ()))
        s.seg = raw.Segs([w for w in s.ws if all(s.cm(p) in s.good for p in w['points'])])
    def cm(s, p): return round(p[0] * 100), round(p[1] * 100)
    def mps(s, t): return .87 * (raw.limit(t) or USUAL.get(t.get('highway', '').replace('_link', ''), 25)) * .44704
    def minutes(s, a, b):
        r = s.way(a, b, False); return r if r[0] < 1e6 else s.way(a, b, True)          # public ground that only private ground joins to the rest
    def way(s, a, b, free):
        def at(p): d, t = s.seg.dist(*p); i = int(d.argmin()); u, v = s.seg.a[i], s.seg.a[i] + s.seg.d[i]; tags = s.seg.ws[s.seg.k[i]]['tags']; return s.cm(u), s.cm(v), float(t[i]) * math.dist(u, v), math.dist(u, v), raw.way_dir(tags), s.mps(tags), float(d[i])
        u, v, f, L, d, sp, off = at(a); U, V, g, M, D, SP, off2 = at(b); heap = []; best = (1e9, 0.0)
        if d >= 0: heap.append(((L - f) / sp, L - f, 0, v))
        if d <= 0: heap.append((f / sp, f, 0, u))
        if (u, v) == (U, V) and (g >= f and d >= 0 or g <= f and d <= 0): best = (abs(g - f) / sp, abs(g - f))
        fin = {}
        if D >= 0: fin[U] = (g / SP, g)
        if D <= 0: fin[V] = ((M - g) / SP, M - g)
        heapq.heapify(heap); seen = set()
        while heap:
            c, m, ph, x = heapq.heappop(heap)
            if (x, ph) in seen: continue
            seen.add((x, ph))
            if c >= best[0]: break
            if x in fin: best = min(best, (c + fin[x][0], m + fin[x][1]))
            for y, mm, sec, pr in s.out.get(x, ()):
                for ph2 in range(ph, 3):
                    if (ph2 == 1) == bool(pr) and not free: continue
                    if (y, ph2) not in seen: heapq.heappush(heap, (c + sec + (1.5 if len(s.out.get(y, ())) > 2 else 0), m + mm, ph2, y))
        return best[0] / 60, best[1] / 1000, off, off2
def main():
    car, foot = Car(), TB.Foot(); q = random.Random(SEED); L = q.sample(sorted(P), N); goals = {'Bracknell station': P['Bracknell station'], 'The Lexicon': P['M&S, The Lexicon']}; bad = collections.defaultdict(list)
    for n in L:
        p, f = P[n], BY[n]; e, no = p['east'], p['north']; d, k, *_ = SEG.nearest(e, no); st = NAMED[k]['tags'].get('name') or NAMED[k]['tags'].get('ref'); D = foot.from_(e, no, 14000.0); W = {}
        for s, z in TB.B.X['stops'].items():
            if s in TB.OUT and math.dist((e, no), (z['east'], z['north'])) < 2430:
                m = foot.to(D[0], D, z['east'], z['north'])
                if m is not None and m / 81 <= 30: W[s] = m / 81          # minutes at 1.35 m/s
        near = min(W, key=W.get) if W else None; own = [s for s in re.split(r',\s*', n) if f['street'] and s in f['street']]; out = ['%-36s' % n[:36]]
        def say(what, ok, text): out.append(('' if ok else '** ') + text); ok or bad[what].append((n, text))
        say('street', f['street'] == st or own or f['street'] in PED and PED[f['street']].nearest(e, no)[0] < d - 19, '%s%s' % (f['street'], '' if f['street'] == st else ' (nearest named road: %s, %.0f m)' % (st, d)))
        say('stop', f['nearest_stop'] == near or (near and f['nearest_stop'] in W and W[f['nearest_stop']] - W[near] < 1.5), '%s %s%s' % (f['nearest_stop'], f['stop_walk_min'], '' if f['nearest_stop'] == near else ' (I find %s %.1f)' % (near, W[near]) if near else ''))
        for g, z in goals.items():
            m = foot.to(D[0], D, z['east'], z['north']); mine = m / 81 if m is not None else None; said = f['walk_min_' + g]; say('on foot', mine is None or n == g or -.6 < said - mine < max(3.0, .2 * mine), 'on foot %s (shortest %.0f)' % (said, mine))
            c = car.minutes((e, no), (z['east'], z['north'])); said = f['car_min_' + g]; far = max(c[2], c[3])
            if said is None: say('no way by car', False, 'no way by car, I %.1f min' % c[0]); continue
            say('by car', n == g or abs(said - c[0]) < max(1.5, .3 * c[0]), 'car %s min %s km (I %.1f, %.2f%s)' % (said, f['car_km_' + g], c[0], c[1], '; its road ends %.0f m away' % far if far > 100 else ''))
        dx, dy = e - goals['The Lexicon']['east'], no - goals['The Lexicon']['north']; r = math.hypot(dx, dy); s = 'centre' if r < 500 else ('north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west')[round(math.degrees(math.atan2(dx, dy)) / 45) % 8]; say('side', f['side'] == s and abs(f['km_from_centre'] - r / 1000) < .02, '%s %.2f km' % (f['side'], f['km_from_centre'])); print(' | '.join(out))
    print('%d places at random (seed %d): %s' % (N, SEED, {k: len(v) for k, v in bad.items()} or 'nothing wrong'))
    # all 249: the street that the place's own name gives, and stops without buses
    have = {w['tags']['name'] for w in ROADS if w['tags'].get('name')}; other = []
    for f in F:
        for part in re.split(r',\s*', f['name']):
            if part in have and f['street'] != part:
                i = [w for w in ROADS if w['tags'].get('name') == part]; d = raw.Segs(i).nearest(f['east'], f['north'])[0]; other.append((round(d), f['name'], part, f['street'], f['street_metres']))
    print('all %d: another street than the one in the place\'s own name: %d' % (len(F), len(other))); [print('    ', o) for o in sorted(other)]
    none = [(f['name'], f['nearest_stop'], f['stop_walk_min']) for f in F if f['nearest_stop'] and f['nearest_stop'] not in TB.OUT]; print('nearest stop is one where nobody can get on a bus: %d' % len(none)); [print('    ', o) for o in none[:12]]
    print('no street %d, no stop %d, no way by car %d, no way on foot %d' % tuple(sum(1 for f in F if f[k] is None) for k in ('street', 'nearest_stop', 'car_min_Bracknell station', 'walk_min_Bracknell station')))
if __name__ == '__main__': main()
