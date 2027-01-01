"""python3 place_facts_r2.py     writes place_facts_r2.json for all 249 places.   Claude, 29 December 2026, for Project Bracknell.
The same facts and names as place_facts.json, with what was wrong put right (job 21, see round2/CHECK.md):
  street           pedestrian streets count too where no road is about as near (The Avenue, High Street); a street that stands in the place's
                   own name wins if it is within 60 m, or if the road data don't have it; "Bagshot Road" for the A322 where the place says so
  nearest_stop     only stops where somebody can get on a bus that day (11 places had one where none ever stops), with the three new ones
  walk_min_...     the way walk_route_r2 shows, with the steps from the door to the path
  car_min_...      whichever way round the car stands (r1 made half of them turn round first); where the road ends more than 100 m from the
                   place, because the road data end there, the rest at 20 mph, and "road_ends_m" says how far it is
"""
import gzip, json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); os.sys.path[:0] = [HERE, os.path.join(HERE, '..', 'buses')]
import route_r1 as RT, bus_r2 as B
W = B.W; RT.load(os.path.join(HERE, '..', 'nav', 'route.bin')); B.load()
P = json.load(open(os.path.join(HERE, 'places.json'), encoding='utf-8')); BY = {p['name']: p for p in P}
GOALS = {'Bracknell station': BY['Bracknell station'], 'The Lexicon': BY['M&S, The Lexicon']}; CENTRE = BY['M&S, The Lexicon']
def ways(f): return json.load(gzip.open(os.path.join(HERE, f), 'rt', encoding='utf-8'))['ways']
STREETS = [(w['tags'].get('name'), w['tags'].get('ref'), 0.0, w['points']) for w in ways('roads.json.gz') if w['tags'].get('name') or w['tags'].get('ref')] + [(w['tags']['name'], None, 20.0, w['points']) for w in ways('paths.json.gz') if w['tags'].get('name') and w['tags'].get('highway') == 'pedestrian' and 'Roundabout' not in w['tags']['name']]
WORDS = re.compile(r"([A-Z][\w']* )*(Road|Lane|Way|Drive|Close|Street|Avenue|Walk|Row|Crescent|Rose|Ride|Square)$"); HAVE = {s[0] for s in STREETS}
OWN = [(part, p['east'], p['north']) for p in P for part in re.split(r',\s*', p['name']) if WORDS.match(part) and part not in HAVE]          # streets that only the list of places knows
def away(pts, e, n):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy; t = max(0.0, min(1.0, ((e - ax) * dx + (n - ay) * dy) / q)) if q else 0.0; best = min(best, math.hypot(e - ax - t * dx, n - ay - t * dy))
    return best
def street(name, e, n):
    near = {}
    for nm, ref, more, pts in STREETS:          # more: a pedestrian street has to be 20 m nearer than a road
        if min(x for x, _ in pts) - 300 < e < max(x for x, _ in pts) + 300 and min(y for _, y in pts) - 300 < n < max(y for _, y in pts) + 300: k = (nm, ref if not nm else None); d = away(pts, e, n); near[k] = min(near.get(k, (1e9, 1e9)), (d + more, d))
    (nm, ref), (_, d) = min(near.items(), key=lambda q: q[1]) if near else ((None, None), (1e9, 1e9))
    for part in re.split(r',\s*', name):          # the street in the place's own name
        own = near.get((part, None), (1e9, 1e9))[1]
        if own <= 60: return part, own
        if WORDS.match(part) and (part not in HAVE or d > 200): return part, None
        if ref and not nm and part in HAVE: return '%s (%s)' % (part, ref), d
    if d <= 300: return nm or ref, d
    o = min(OWN, key=lambda o: math.hypot(o[1] - e, o[2] - n)); return (o[0], None) if math.hypot(o[1] - e, o[2] - n) < 300 else (None, None)
def side(e, n):
    dx, dy = e - CENTRE['east'], n - CENTRE['north']; d = math.hypot(dx, dy)
    return ('centre' if d < 500 else ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'][int(((math.degrees(math.atan2(dx, dy)) + 360 + 22.5) % 360) // 45)]), d
def main():
    out = []
    for p in P:
        e, n = p['east'], p['north']; nm, d = street(p['name'], e, n); reach = {s: t for s, t in B._reach(e, n, 1800.0).items() if s in B.X['dep']}; stop = min(reach.items(), key=lambda q: q[1]) if reach else (None, None)
        f = dict(name=p['name'], east=e, north=n, street=nm, street_metres=None if d is None else round(d), nearest_stop=stop[0], stop_walk_min=None if stop[1] is None else round(stop[1] / 60, 1))
        s, dc = side(e, n); f.update(side=s, km_from_centre=round(dc / 1000, 2)); gap = 0
        for g, q in GOALS.items():
            a, b = (e, n), (q['east'], q['north']); w = W.find(e, n, 0.0, *b); L = [r for h in (0.0, 90.0, 180.0, 270.0) for r in [RT.find(e, n, h, *b)] if r]
            c = min(L, key=lambda r: r['seconds']) if L else None
            f['walk_min_' + g] = None if w is None else round((w['metres'] + math.dist(w['points'][0], a) + math.dist(w['points'][-1], b)) / W.SPEED / 60, 1)
            if c is None: f['car_min_' + g] = f['car_km_' + g] = None; continue
            gap = math.dist(c['points'][0], a); more = gap if gap > 100 else 0.0; f['car_min_' + g] = round((c['seconds'] + more / 8.94) / 60, 1); f['car_km_' + g] = round((c['metres'] + more) / 1000, 2)
        if gap > 100: f['road_ends_m'] = round(gap)
        out.append(f)
    with open(os.path.join(HERE, 'place_facts_r2.json'), 'w', encoding='utf-8') as h: json.dump(out, h, indent=1, ensure_ascii=False)
    old = {f['name']: f for f in json.load(open(os.path.join(HERE, 'place_facts.json'), encoding='utf-8'))}
    print('%d places; another street %d, another stop %d; road ends over 100 m away %d' % (len(out), sum(f['street'] != old[f['name']]['street'] for f in out), sum(f['nearest_stop'] != old[f['name']]['nearest_stop'] for f in out), sum('road_ends_m' in f for f in out)))
    for f in out:
        o = old[f['name']]
        if f['street'] != o['street']: print('  %-44s %s -> %s (%s m)' % (f['name'][:44], o['street'], f['street'], f['street_metres']))
if __name__ == '__main__': main()
