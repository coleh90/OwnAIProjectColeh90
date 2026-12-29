"""What the sat-nav says. Python 3.11, standard library only.

    mph = limit_at(east, north, heading)
    pieces = say(route, metres, mph)          a list of pieces to play one after another, or []

`route` is what route_r1.find gives. Every piece is in sentences.json (python3 sentences.py).
"""
import bisect
import gzip
import json
import math
import os
import time

import route_r1

HERE = os.path.dirname(os.path.abspath(__file__))
NEAR, FAR = 6.0, 30.0          # seconds before the turn
CELL = 60.0
YARD = 0.9144
DISTANCES = ((50, 'in 50 yards'), (100, 'in 100 yards'), (150, 'in 150 yards'), (200, 'in 200 yards'),
             (300, 'in 300 yards'), (400, 'in 400 yards'), (440, 'in a quarter of a mile'),
             (880, 'in half a mile'), (1320, 'in three quarters of a mile'), (1760, 'in one mile'),
             (3520, 'in two miles'), (5280, 'in three miles'))
ORDINALS = ('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth')
DIRECTIONS = {'left': 'turn left', 'right': 'turn right', 'slight left': 'bear left',
              'slight right': 'bear right', 'sharp left': 'turn sharp left',
              'sharp right': 'turn sharp right', 'turn round': 'turn round when you can',
              'straight on': 'carry straight on'}
EXITS = tuple('at the roundabout, take the %s exit' % o for o in ORDINALS)
AROUND, ONTO, THEN = 'go round the roundabout', 'onto', 'then'
COMING, ARRIVED = 'you will reach your destination', 'you have arrived'
_grid = None


# ---------------------------------------------------------------- speed limits

def mph_of(tags):
    """the posted limit, else the usual rule for that kind of road"""
    text = tags.get('maxspeed', '')
    try:
        v = float(text.split()[0])
        return v if 'mph' in text else v / 1.609344
    except (ValueError, IndexError):
        pass
    kind = tags.get('highway', '').replace('_link', '')
    if kind == 'motorway':
        return 70.0
    if kind == 'service':
        return 10.0
    if kind == 'living_street':
        return 20.0
    if kind == 'residential':
        return 30.0
    dual = tags.get('dual_carriageway') == 'yes' or (
        kind in ('trunk', 'primary') and tags.get('oneway') == 'yes' and tags.get('junction') != 'roundabout')
    if dual:
        return 70.0
    if tags.get('lit') == 'no' or (kind == 'trunk' and tags.get('lit') != 'yes'):
        return 60.0
    return 30.0          # street lamps: a restricted road


def _ways():
    with gzip.open(os.path.join(HERE, 'roads.json.gz'), 'rt', encoding='utf-8') as f:
        return [w for w in json.load(f)['ways'] if not route_r1.closed(w['tags'])]


def _load():
    global _grid
    _grid = {}
    for w in _ways():
        tags = w['tags']
        one = tags.get('oneway')
        way = -1 if one == '-1' else 1 if one in ('yes', '1', 'true') or tags.get('junction') == 'roundabout' else 0
        v = mph_of(tags)
        for (ax, ay), (bx, by) in zip(w['points'], w['points'][1:]):
            seg = (ax, ay, bx - ax, by - ay, way, v)
            for x in range(int((min(ax, bx) - 30) // CELL), int((max(ax, bx) + 30) // CELL) + 1):
                for y in range(int((min(ay, by) - 30) // CELL), int((max(ay, by) + 30) // CELL) + 1):
                    _grid.setdefault((x, y), []).append(seg)


def limit_at(east, north, heading):
    """mph on the road one is on; heading in degrees from north, clockwise. 30 away from any road."""
    if _grid is None:
        _load()
    hx, hy = math.sin(math.radians(heading)), math.cos(math.radians(heading))
    best, limit = 30.0, 30.0
    for ax, ay, dx, dy, way, v in _grid.get((int(east // CELL), int(north // CELL)), ()):
        sq = dx * dx + dy * dy
        if not sq:
            continue
        t = max(0.0, min(1.0, ((east - ax) * dx + (north - ay) * dy) / sq))
        d = math.hypot(east - ax - t * dx, north - ay - t * dy)
        along = (hx * dx + hy * dy) / math.sqrt(sq)
        # a road crossing above or below, or the other carriageway, counts as further off
        d += 12.0 * (1.0 - abs(along)) + (15.0 if way * along < -0.3 else 0.0)
        if d < best:
            best, limit = d, v
    return limit


# ---------------------------------------------------------------- words

def spoken(label):
    """'Broad Lane (B3430)' -> 'Broad Lane';  'A329;A322' -> 'the A329'"""
    if not label:
        return ''
    if label.endswith(')') and ' (' in label:
        return label[:label.rindex(' (')]
    first = label.split(';')[0]
    if first[:1] in 'ABM' and first[1:2].isdigit():
        return 'the ' + first
    return label


def seconds_to_play(pieces):
    return sum(0.6 + 0.4 * len(p.split()) for p in pieces)


def phrase(turn):
    if turn['kind'] == 'arrive':
        return [COMING]
    if turn['kind'] == 'roundabout':
        n = turn['exit']
        out = [EXITS[n - 1] if n and n <= len(EXITS) else AROUND]
    else:
        out = [DIRECTIONS[turn['kind']]]
    road = spoken(turn['road'])
    if road:
        out += [ONTO, road]
    return out


def sentence(turns):
    out = phrase(turns[0])
    for t in turns[1:]:
        out += [THEN] + phrase(t)
    return out


# ---------------------------------------------------------------- when

def _prepare(route):
    """seconds along the route at the speed limit, and the turns that share a sentence"""
    pts, dist = route['points'], route['_dist']
    at, secs = [0.0], [0.0]
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        length = dist[i + 1] - dist[i]
        heading = route_r1.bearing(bx - ax, by - ay)
        n = max(1, math.ceil(length / 15.0))
        for k in range(n):
            f = (k + 0.5) / n
            v = limit_at(ax + (bx - ax) * f, ay + (by - ay) * f, heading) * route_r1.MPH
            at.append(dist[i] + length * (k + 1) / n)
            secs.append(secs[-1] + length / n / v)
    groups = []
    turns = route['turns']
    start = 0.0          # when the sentence of the last group begins to play
    for i, t in enumerate(turns):
        when = _at_time(at, secs, t['at'])
        free = 0.0
        if groups:
            free = start + seconds_to_play(sentence([turns[k] for k in groups[-1]]))
            if when < free + 4.6:          # no room to say it on its own 4 s before
                groups[-1].append(i)
                continue
        groups.append([i])
        start = max(free, when - NEAR)
    return {'at': at, 'secs': secs, 'groups': groups, 'next': 0, 'far': -1, 'busy': 0.0,
            'arrived': False, 'log': []}


def _at_time(at, secs, m):
    i = max(1, min(bisect.bisect_left(at, m), len(at) - 1))
    span = at[i] - at[i - 1]
    return secs[i - 1] + (secs[i] - secs[i - 1]) * ((m - at[i - 1]) / span if span else 1.0)


def _distance(yards):
    return min(DISTANCES, key=lambda d: abs(math.log(d[0] / max(yards, 1.0))))[1]


def say(route, metres, mph, now=None):
    """which pieces to play now, or []. `now` in seconds, the clock of the computer if not given"""
    now = time.monotonic() if now is None else now
    v = route.get('_voice')
    if v is None:
        v = route['_voice'] = _prepare(route)
    if now < v['busy']:
        return []
    turns, groups, at, secs = route['turns'], v['groups'], v['at'], v['secs']
    # a sentence whose first turn is behind us is of no use any more
    while v['next'] < len(groups) and turns[groups[v['next']][0]]['at'] < metres - 1.0 \
            and turns[groups[v['next']][0]]['at'] > 0.0:
        v['next'] += 1
    out, which, kind = [], [], None
    g = v['next']
    if g < len(groups):
        first = turns[groups[g][0]]
        i = max(1, min(bisect.bisect_left(at, metres), len(at) - 1))
        here = (at[i] - at[i - 1]) / max(secs[i] - secs[i - 1], 1e-9)          # limit here, m/s
        rate = max(mph, 10.0) * route_r1.MPH / max(here, 0.1)
        left = (_at_time(at, secs, first['at']) - _at_time(at, secs, metres)) / rate
        those = [turns[k] for k in groups[g]]
        if left <= NEAR:
            out, which, kind = sentence(those), groups[g], 'near'
            v['next'] += 1
        elif v['far'] < g and left <= FAR and (g == 0 or metres > turns[groups[g - 1][-1]]['at']):
            far = [_distance((first['at'] - metres) / YARD)] + sentence(those)
            if left - NEAR > seconds_to_play(far) + 0.5:          # done before the turn's own call
                out, which, kind = far, groups[g], 'far'
                v['far'] = g
    if not out and not v['arrived'] and route['metres'] - metres <= 10.0 and v['next'] >= len(groups):
        out, kind, v['arrived'] = [ARRIVED], 'arrived', True
    if out:
        v['busy'] = now + seconds_to_play(out)
        v['log'].append((now, metres, kind, list(which), out))
    return out
