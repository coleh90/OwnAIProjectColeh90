"""python3 place_facts.py   writes place_facts.json for all 249 places from jobs 1 (car), 6 (on foot) and 7 (buses), and prints the oddest values"""
import gzip, json, math, os, sys
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'buses'))
import route_r1 as RT, walk_route_r1 as W, bus_r1 as B
if not os.path.exists('route.bin'): RT.build('roads.json.gz', 'route.bin')
if not os.path.exists('walk.bin'): W.build('paths.json.gz', 'walk.bin', 'roads.json.gz')
RT.load('route.bin'); W.load('walk.bin'); B.load('walk.bin')
P = json.load(open('places.json', encoding='utf-8')); BY = {p['name']: p for p in P}
GOALS = {'Bracknell station': BY['Bracknell station'], 'The Lexicon': BY['M&S, The Lexicon']}
CENTRE = BY['M&S, The Lexicon']
ROADS = [w for w in json.load(gzip.open('roads.json.gz', 'rt', encoding='utf-8'))['ways'] if w['tags'].get('name') or w['tags'].get('ref')]
def street(e, n):
    best, nm = 1e9, None
    for w in ROADS:
        pts = w['points']
        if not (min(x for x, _ in pts) - 300 < e < max(x for x, _ in pts) + 300 and min(y for _, y in pts) - 300 < n < max(y for _, y in pts) + 300): continue
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy; t = max(0.0, min(1.0, ((e - ax) * dx + (n - ay) * dy) / q)) if q else 0.0; d = math.hypot(e - ax - t * dx, n - ay - t * dy)
            if d < best: best, nm = d, w['tags'].get('name') or w['tags'].get('ref')
    return (nm, best) if best <= 300 else (None, None)
def side(e, n):
    dx, dy = e - CENTRE['east'], n - CENTRE['north']; d = math.hypot(dx, dy)
    if d < 500: return 'centre', d
    return ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][int(((math.degrees(math.atan2(dx, dy)) + 360 + 22.5) % 360) // 45)], d
out = []
for p in P:
    e, n = p['east'], p['north']; nm, d = street(e, n); reach = B._reach(e, n, 1800.0); stop = min(reach.items(), key=lambda q: q[1]) if reach else (None, None)
    f = dict(name=p['name'], east=e, north=n, street=nm, street_metres=None if d is None else round(d), nearest_stop=stop[0], stop_walk_min=None if stop[1] is None else round(stop[1] / 60, 1))
    s, dc = side(e, n); f.update(side=s, km_from_centre=round(dc / 1000, 2))
    for g, q in GOALS.items():
        w = W.find(e, n, 0.0, q['east'], q['north']); c = RT.find(e, n, 0.0, q['east'], q['north'])
        f['walk_min_' + g] = None if w is None else round(w['metres'] / W.SPEED / 60, 1)
        f['car_min_' + g] = None if c is None else round(c['seconds'] / 60, 1)
        f['car_km_' + g] = None if c is None else round(c['metres'] / 1000, 2)
    out.append(f)
json.dump(out, open('place_facts.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
odd = []
for f in out:
    for g, q in GOALS.items():
        line = math.hypot(f['east'] - q['east'], f['north'] - q['north'])
        if f['car_min_' + g] is None: odd.append((99, f['name'], 'no car route to ' + g))
        elif f['walk_min_' + g] is not None and f['car_min_' + g] > f['walk_min_' + g] and line > 50: odd.append((5 + f['car_min_' + g] - f['walk_min_' + g], f['name'], 'car %.1f min slower than walking %.1f min to %s' % (f['car_min_' + g], f['walk_min_' + g], g)))
        if f['car_km_' + g] and line > 300 and f['car_km_' + g] * 1000 > 2.5 * line: odd.append((f['car_km_' + g] * 1000 / line, f['name'], 'car way %.1f km for %.1f km straight to %s' % (f['car_km_' + g], line / 1000, g)))
    if f['stop_walk_min'] is None: odd.append((50, f['name'], 'no bus stop within 30 min walk'))
    elif f['stop_walk_min'] > 8: odd.append((f['stop_walk_min'] / 2, f['name'], 'nearest bus stop %.1f min walk (%s)' % (f['stop_walk_min'], f['nearest_stop'])))
    if f['street_metres'] is None: odd.append((40, f['name'], 'no named road within 300 m'))
    elif f['street_metres'] > 60: odd.append((f['street_metres'] / 30, f['name'], 'nearest named street %s is %d m away' % (f['street'], f['street_metres'])))
odd.sort(reverse=True); seen = {}; pick = []
for o in odd:          # at most four of each kind, so that twenty show more than one thing
    k = o[2].split(' ')[0] + o[2].split(' ')[1]
    if seen.get(k, 0) < 4: seen[k] = seen.get(k, 0) + 1; pick.append(o)
nostop = [o[1] for o in odd if o[2].startswith('no bus stop')]; print('no bus stop within 30 min: %d places' % len(nostop))
S = list(B.X['stops'].values()); print('timetable stops reach E %.0f..%.0f, N %.0f..%.0f' % (min(s['east'] for s in S), max(s['east'] for s in S), min(s['north'] for s in S), max(s['north'] for s in S)))
odd = pick
print('places: %d; facts with a gap: %d' % (len(out), sum(1 for f in out for v in f.values() if v is None)))
X0 = min(x for w in ROADS for x, _ in w['points']); print('roads data reaches west to E %.0f' % X0)
for s, n, w in odd[:20]: print('%-45s %s  (E %.0f N %.0f)' % (n[:45], w, BY[n]['east'], BY[n]['north']))
