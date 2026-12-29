"""Tests route_r1.py against roads.json.gz itself, not against its own graph.

    python3 test_route.py            everything (about ten minutes)
    python3 test_route.py 5          only the first 5 starting points
"""
import bisect
import collections
import gzip
import json
import math
import random
import sys
import time

import route_r1 as r

with gzip.open('roads.json.gz', 'rt', encoding='utf-8') as f:
    WAYS = json.load(f)['ways']
PLACES = json.load(open('places.json', encoding='utf-8'))
CLOSED = [w for w in WAYS
          if w['tags'].get('highway') == 'busway'
          or any(w['tags'].get(k) == 'no'
                 for k in ('access', 'vehicle', 'motor_vehicle', 'motorcar'))]
CLOSED_IDS = {w['id'] for w in CLOSED}


def cm(p):
    return round(p[0] * 100), round(p[1] * 100)


def is_private(t):
    return (t.get('service') in ('driveway', 'parking_aisle', 'drive-through', 'emergency_access')
            or any(t.get(k) in ('private', 'destination', 'customers', 'delivery', 'permit')
                   for k in ('access', 'vehicle', 'motor_vehicle', 'motorcar')))


def directions(t):
    """(may drive along the points, may drive against them)"""
    if t.get('oneway') == 'yes' or t.get('junction') == 'roundabout':
        return True, False
    if t.get('oneway') == '-1':
        return False, True
    return True, True


EXACT = collections.defaultdict(list)       # (p, q) -> [(way, along the points?)]
GRID = collections.defaultdict(list)        # 50 m cell -> [(p, q, way)]
USES = collections.Counter()
ARMS = collections.defaultdict(set)
OUT = collections.defaultdict(list)         # point -> [(next point, way)] legal and open
for w in WAYS:
    pts = [cm(p) for p in w['points']]
    one, two = directions(w['tags'])
    for p, q in zip(pts, pts[1:]):
        if p == q:
            continue
        EXACT[p, q].append((w, True))
        EXACT[q, p].append((w, False))
        for x in range(min(p[0], q[0]) // 5000, max(p[0], q[0]) // 5000 + 1):
            for y in range(min(p[1], q[1]) // 5000, max(p[1], q[1]) // 5000 + 1):
                GRID[x, y].append((p, q, w))
        if w['id'] not in CLOSED_IDS:
            ARMS[p].add(q)
            ARMS[q].add(p)
            if one:
                OUT[p].append((q, w))
            if two:
                OUT[q].append((p, w))


def seg_dist(x, y, p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    t = max(0.0, min(1.0, ((x - p[0]) * dx + (y - p[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - p[0] - t * dx, y - p[1] - t * dy)


def matches(a, b):
    """Raw ways that the piece a -> b lies on, with its direction on each."""
    exact = EXACT.get((cm(a), cm(b)))
    if exact:
        return exact
    ax, ay, bx, by = a[0] * 100, a[1] * 100, b[0] * 100, b[1] * 100
    found = []
    for p, q, w in GRID.get((int((ax + bx) / 2 // 5000), int((ay + by) / 2 // 5000)), ()):
        if seg_dist(ax, ay, p, q) < 2 and seg_dist(bx, by, p, q) < 2:
            found.append((w, (bx - ax) * (q[0] - p[0]) + (by - ay) * (q[1] - p[1]) > 0))
    return found


def check_pieces(route, faults):
    pts = route['points']
    phases = []
    for a, b in zip(pts, pts[1:]):
        if math.dist(a, b) < 0.03:
            continue
        found = matches(a, b)
        if not found:
            faults['off road'].append((a, b))
            continue
        legal = [w for w, along in found if directions(w['tags'])[0 if along else 1]]
        if not legal:
            faults['wrong way'].append((a, b, found[0][0]['id']))
            continue
        usable = [w for w in legal if w['id'] not in CLOSED_IDS]
        if not usable:
            faults['closed road'].append((a, b, legal[0]['id']))
            continue
        hidden = all(is_private(w['tags']) for w in usable)
        if not phases or phases[-1] != hidden:
            phases.append(hidden)
    # allowed: private, public, private
    if phases.count(False) > 1:
        faults['private road in mid trip'].append((pts[0], pts[-1]))


def heading(a, b):
    return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360


def change(a, b):
    return (b - a + 180) % 360 - 180


BANDS = {'straight on': (-20, 20), 'slight right': (20, 50), 'right': (50, 135),
         'sharp right': (135, 165), 'slight left': (-50, -20), 'left': (-135, -50),
         'sharp left': (-165, -135)}
SLACK = 15


def fits(kind, angle):
    if kind == 'turn round':
        return abs(angle) > 165 - SLACK
    low, high = BANDS[kind]
    return low - SLACK <= angle <= high + SLACK


def at_metres(pts, dist, m):
    i = max(0, min(bisect.bisect_right(dist, m) - 1, len(pts) - 2))
    span = dist[i + 1] - dist[i]
    t = max(0.0, min(1.0, (m - dist[i]) / span)) if span else 0.0
    return tuple(pts[i][k] + (pts[i + 1][k] - pts[i][k]) * t for k in (0, 1))


RING = {}           # point -> next point round a roundabout
for w in WAYS:
    if w['tags'].get('junction') in ('roundabout', 'circular') and w['id'] not in CLOSED_IDS:
        pts = [cm(p) for p in w['points']]
        for p, q in zip(pts, pts[1:]):
            if p != q:
                RING.setdefault(p, []).append(q)


def anticlockwise_rings():
    bad, seen = [], set()
    for start in RING:
        if start in seen:
            continue
        walk, p = [], start
        while p in RING and p not in walk:
            walk.append(p)
            p = RING[p][0]
        seen.update(walk)
        if p in walk:
            loop = walk[walk.index(p):]
            area = sum((a[0] - start[0]) * (b[1] - start[1]) - (b[0] - start[0]) * (a[1] - start[1])
                       for a, b in zip(loop, loop[1:] + loop[:1]))
            if area > 0:
                bad.append(start)
    return bad


def check_roundabout(turn, pts, dist, faults):
    i = bisect.bisect_left(dist, turn['at'] - 0.02)
    if turn['at'] < 0.01:
        i = 0
    seen = 0
    j = i
    while j + 1 < len(pts) and any(
            w['tags'].get('junction') in ('roundabout', 'circular')
            for w, _ in matches(pts[j], pts[j + 1])):
        j += 1
        p = cm(pts[j])
        leaving = j + 1 < len(pts) and not any(
            w['tags'].get('junction') in ('roundabout', 'circular')
            for w, _ in matches(pts[j], pts[j + 1]))
        public_exit = any(w['tags'].get('junction') not in ('roundabout', 'circular')
                          and not is_private(w['tags']) for _, w in OUT.get(p, ()))
        if leaving or (public_exit and j + 1 < len(pts) and p in ARMS):
            seen += 1
    if j == i:
        faults['roundabout instruction not at a roundabout'].append((pts[i], turn))
    elif turn['exit'] is not None and seen != turn['exit']:
        faults['wrong exit number'].append((pts[i], turn['exit'], seen))


def check_turns(route, car_heading, faults, seen_kinds):
    pts = route['points']
    dist = [0.0]
    for a, b in zip(pts, pts[1:]):
        dist.append(dist[-1] + math.dist(a, b))
    end = dist[-1]
    nodes = [d for p, d in zip(pts, dist) if len(ARMS.get(cm(p), ())) > 2 or
             len(ARMS.get(cm(p), ())) == 2]
    junctions = [d for p, d in zip(pts, dist) if len(ARMS.get(cm(p), ())) > 2]
    for turn in route['turns']:
        kind, at = turn['kind'], turn['at']
        seen_kinds[kind] += 1
        if kind == 'arrive':
            if abs(at - end) > 0.5:
                faults['arrive not at the end'].append((at, end))
        elif kind == 'roundabout':
            check_roundabout(turn, pts, dist, faults)
        elif kind == 'turn round' and at < 0.01:
            j = next((i for i, d in enumerate(dist) if d > 0.5), len(pts) - 1)
            if abs(change(car_heading, heading(pts[0], pts[j]))) < 75:
                faults['needless turn round'].append((pts[0], car_heading))
        else:
            # one instruction may cover several junctions, each within 30 m of the last
            lasts = [at]
            for d in junctions:
                if d > lasts[-1] and d - lasts[-1] <= 30.5:
                    lasts.append(d)
            before = heading(at_metres(pts, dist, max(0, at - 15)), at_metres(pts, dist, at))
            angles = [change(before, heading(at_metres(pts, dist, d),
                                             at_metres(pts, dist, min(end, d + 15))))
                      for d in lasts if end - d > 0.5]
            if not any(fits(kind, a) for a in angles):
                faults['turn kind does not fit'].append(
                    (at_metres(pts, dist, at), kind, [round(a) for a in angles][:4]))
    del nodes


def random_starts(n=60, seed=1):
    rng = random.Random(seed)
    segs, total, upto = [], 0.0, []
    for w in WAYS:
        if w['id'] in CLOSED_IDS:
            continue
        for p, q in zip(w['points'], w['points'][1:]):
            total += math.dist(p, q)
            segs.append((p, q))
            upto.append(total)
    out = []
    for _ in range(n):
        p, q = segs[bisect.bisect_left(upto, rng.random() * total)]
        t = rng.random()
        out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, rng.uniform(0, 360)))
    return out


def spread(values):
    v = sorted(values)
    return 'average %.3f, 95 in 100 %.3f, worst %.3f' % (
        sum(v) / len(v), v[int(len(v) * 0.95)], v[-1])


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    t = time.perf_counter()
    r.build('roads.json.gz', 'route.bin')
    print('build %.2f s' % (time.perf_counter() - t))
    loads = []
    for _ in range(5):
        t = time.perf_counter()
        r.load('route.bin')
        loads.append(time.perf_counter() - t)
    print('load s: %s' % spread(loads))

    faults = collections.defaultdict(list)
    kinds = collections.Counter()
    times, missing, long_back, shorter, short_of_request = [], [], [], [], []
    trips = 0

    def trip(x, y, h, tx, ty):
        t = time.perf_counter()
        route = r.find(x, y, h, tx, ty)
        times.append((time.perf_counter() - t) * 1000)
        if route:
            check_pieces(route, faults)
            check_turns(route, h, faults, kinds)
        return route

    for s, (x, y, h) in enumerate(random_starts()[:count]):
        for place in PLACES:
            trips += 1
            route = trip(x, y, h, place['east'], place['north'])
            if not route:
                missing.append((s, place['name'], 'no route out'))
                continue
            pts = route['points']
            straight = math.dist(pts[0], pts[-1])
            if route['metres'] < straight - 0.05:
                shorter.append((s, place['name'], route['metres'], straight))
            asked = math.dist((x, y), (place['east'], place['north']))
            if route['metres'] < asked - 0.05:
                short_of_request.append(asked - route['metres'])
            # the way back: from where the car stopped, facing as it arrived
            j = len(pts) - 2
            while j > 0 and math.dist(pts[j], pts[-1]) < 0.5:
                j -= 1
            back = trip(pts[-1][0], pts[-1][1], heading(pts[j], pts[-1]), x, y)
            if not back:
                missing.append((s, place['name'], 'no route back'))
            else:
                a, b = route['metres'], back['metres']
                if max(a, b) > 2 * min(a, b):
                    long_back.append((s, place['name'], round(a), round(b)))
        print('start %d done' % s, file=sys.stderr)

    print('\n1. trips asked %d, without a route %d' % (trips, len(missing)))
    for row in missing:
        print('  ', row)
    used = []
    for p in PLACES:
        snap = r._snap(r._nav, p['east'], p['north'], r.DST_OK)
        if snap:
            used.append((snap[5], p['name']))
        else:
            nearest = min(
                (seg_dist(p['east'] * 100, p['north'] * 100, a, b) / 100, w['tags'].get('name', ''),
                 w['tags'].get('highway'))
                for w in WAYS if w['id'] not in CLOSED_IDS
                for a, b in zip([cm(q) for q in w['points']], [cm(q) for q in w['points']][1:])
                if a != b)
            print('   why: %s has no usable road within 600 m; the nearest open road is'
                  ' %.0f m away (%s %s)' % (p['name'], nearest[0], nearest[2], nearest[1]))
    print('   how far the road used is from each place, m: %s' % spread([d for d, _ in used]))
    for d, name in sorted(used, reverse=True):
        if d > 60:
            print('     %s: %.0f m' % (name, d))
    print('\n2. routes checked %d; faults:' % len(times))
    for k in ('off road', 'wrong way', 'closed road', 'private road in mid trip'):
        print('   %s: %d %s' % (k, len(faults[k]), faults[k][:3]))
    print('\n3. find, ms: %s (goal: average under 40)' % spread(times))
    print('\n4. routes shorter than the straight line between their ends: %d %s'
          % (len(shorter), shorter[:5]))
    print('   routes shorter than the line between the points asked for (which may be off'
          ' the road): %d, by at most %.0f m' % (len(short_of_request),
                                                 max(short_of_request, default=0)))
    with open('long_ways_back.txt', 'w', encoding='utf-8') as f:
        f.write('start\tplace\tmetres there\tmetres back\n')
        for row in long_back:
            f.write('%d\t%s\t%d\t%d\n' % row)
    print('   way back more than twice as long (or the reverse): %d, all in'
          ' long_ways_back.txt' % len(long_back))
    print('\n5. turns by kind: %s' % dict(kinds))
    for k in ('turn kind does not fit', 'needless turn round', 'arrive not at the end',
              'roundabout instruction not at a roundabout', 'wrong exit number'):
        places = {(round(f[0][0]), round(f[0][1])) for f in faults[k]
                  if isinstance(f[0], tuple)}
        print('   %s: %d, at %d different spots %s' % (k, len(faults[k]), len(places),
                                                       faults[k][:4]))
    print('   roundabouts in the raw data that run anticlockwise: %d' % len(anticlockwise_rings()))

    # the generator and where()
    rng = random.Random(2)
    steps_ms, over, differs, where_ms = [], 0, 0, []
    starts = random_starts()
    for _ in range(400):
        x, y, h = rng.choice(starts)
        p = rng.choice(PLACES)
        gen = r.find_steps(x, y, h, p['east'], p['north'])
        while True:
            t = time.perf_counter()
            try:
                next(gen)
            except StopIteration as done:
                route = done.value
                steps_ms.append((time.perf_counter() - t) * 1000)
                break
            steps_ms.append((time.perf_counter() - t) * 1000)
        whole = r.find(x, y, h, p['east'], p['north'])
        if (route and route['points']) != (whole and whole['points']):
            differs += 1
        if route:
            for _ in range(100):
                e, n = rng.choice(route['points'])
                off = rng.choice((3, 3, 3, 10, 200))
                e, n = e + rng.uniform(-off, off), n + rng.uniform(-off, off)
                t = time.perf_counter()
                r.where(route, e, n)
                where_ms.append((time.perf_counter() - t) * 1000)
    over = sum(s > 1 for s in steps_ms)
    print('\nfind_steps, ms a step: %s; %d of %d steps over 1 ms; different from find: %d'
          % (spread(steps_ms), over, len(steps_ms), differs))
    print('where, ms: %s; over 0.05 ms: %.2f %%'
          % (spread(where_ms), 100 * sum(w > 0.05 for w in where_ms) / len(where_ms)))


if __name__ == '__main__':
    main()
