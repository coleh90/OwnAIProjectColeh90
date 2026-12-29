"""What the sat-nav says, second version: voice_r1 with the faults of job 21 mended and the slow part cut into slices (job 23).   Python 3.11, standard library only.

    mph = limit_at(east, north, heading)          as before
    pieces = say(route, metres, mph, now)         as before; [] when there is nothing to say
    steps = prepare_steps(route)                  next(steps) until StopIteration; afterwards say() costs next to nothing

Changed since voice_r1:
  "turn round when you can" without the name of the road he is on already; "carry straight on along", not "on onto";
  after a roundabout no road that is called "... Roundabout"; three turns or more in one sentence: only the last road is named;
  "in 500 yards" and "in 600 yards", so that a distance is never more than a quarter wrong beyond 100 yards;
  the last sentence may say on which side the place lies (route['side'] = 'left', 'right' or None).
Every piece is in sentences_r2.json (python3 sentences_r2.py).
"""
import bisect
import math
import time

import route_r1
import voice_r1 as V1
from voice_r1 import (ARRIVED, AROUND, COMING, DIRECTIONS, EXITS, FAR, NEAR, ONTO, THEN, YARD, _at_time, limit_at, mph_of,  # noqa: F401
                      seconds_to_play, spoken)

ALONG = 'along'
SIDES = {'left': 'your destination is on the left', 'right': 'your destination is on the right'}
DISTANCES = tuple(sorted(V1.DISTANCES + ((500, 'in 500 yards'), (600, 'in 600 yards'))))
SLICE = 0.0006          # seconds of work between two yields


def _load():
    """the roads with their limits; costs about 0.1 s once"""
    if V1._grid is None:
        V1._load()


# ---------------------------------------------------------------- words

def phrase(turn, named=True):
    kind = turn['kind']
    if kind == 'arrive':
        return [COMING]
    if kind == 'turn round':
        return [DIRECTIONS[kind]]          # he is on that road already
    road = spoken(turn['road']) if named else ''
    if kind == 'roundabout':
        n = turn['exit']
        if not n or n > len(EXITS):
            return [AROUND]
        out = [EXITS[n - 1]]
        if 'oundabout' in road:          # "the second exit onto Twin Bridges Roundabout" says nothing
            road = ''
    else:
        out = [DIRECTIONS[kind]]
    if road:
        out += [ALONG if kind == 'straight on' else ONTO, road]
    return out


def sentence(turns):
    """three turns or more: nobody remembers three names, so only the last one is said"""
    last = len(turns) - 1
    if last > 0 and turns[last]['kind'] == 'arrive':
        last -= 1
    many = len(turns) > 2
    out = []
    for i, t in enumerate(turns):
        out += ([THEN] if i else []) + phrase(t, not many or i == last)
    return out


def arrived(route):
    side = SIDES.get(route.get('side'))
    return [ARRIVED] + ([side] if side else [])


# ---------------------------------------------------------------- when

def prepare_steps(route, slice_s=SLICE):
    """voice_r1._prepare in slices: yields None while working, the result is StopIteration.value"""
    clock = time.perf_counter
    due = clock() + slice_s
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
            if clock() > due:
                yield
                due = clock() + slice_s
    groups = []
    turns = route['turns']
    start = 0.0          # when the sentence of the last group begins to play
    for i, t in enumerate(turns):
        if clock() > due:
            yield
            due = clock() + slice_s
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


def _prepare(route):
    steps = prepare_steps(route, math.inf)
    while True:
        try:
            next(steps)
        except StopIteration as done:
            return done.value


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
    # a turn that is behind us is of no use any more, but the others of its sentence may still come
    while v['next'] < len(groups):
        g = groups[v['next']]
        rest = [k for k in g if turns[k]['at'] >= metres - 1.0 or (turns[k]['at'] <= 0.0 and metres < 15.0)]
        if rest:
            groups[v['next']] = rest
            break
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
        out, kind, v['arrived'] = arrived(route), 'arrived', True
    if out:
        v['busy'] = now + seconds_to_play(out)
        v['log'].append((now, metres, kind, list(which), out))
    return out
