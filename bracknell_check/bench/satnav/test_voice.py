"""500 random trips driven at the speed limit.   python3 test_voice.py [trips]"""
import json
import math
import os
import random
import sys

import route_r1
import voice_r1 as V

os.chdir(V.HERE)
if not os.path.exists('route.bin'):
    route_r1.build('roads.json.gz', 'route.bin')
nav = route_r1.load('route.bin')
pieces = set(json.load(open('sentences.json', encoding='utf-8'))['pieces'])


def drive(route, dt=0.2):
    """-> [(time each turn is passed)], the log"""
    pts, dist, turns = route['points'], route['_dist'], route['turns']
    t, m, passed = 0.0, 0.0, []
    while True:
        i = max(0, min(__import__('bisect').bisect_right(dist, m) - 1, len(pts) - 2))
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        x, y = route_r1._point_at(pts, dist, m)
        mph = V.limit_at(x, y, route_r1.bearing(bx - ax, by - ay))
        V.say(route, m, mph, now=t)
        t += dt
        m = min(route['metres'], m + mph * route_r1.MPH * dt)
        while len(passed) < len(turns) and turns[len(passed)]['at'] <= m:
            passed.append(t)
        if m >= route['metres']:
            for k in range(20):          # standing at the end
                V.say(route, m, 0.0, now=t + k)
            return passed, route['_voice']['log']


def main(trips):
    r = random.Random(1)
    nodes = list(zip(nav.node_x, nav.node_y))
    done = turns = 0
    early_enough = []
    late, never, short, overlap, after, unknown, short_at_start = 0, 0, 0, 0, 0, 0, 0
    worst = []
    while done < trips:
        (ax, ay), (bx, by) = r.choice(nodes), r.choice(nodes)
        route = route_r1.find(ax / 100, ay / 100, r.uniform(0, 360), bx / 100, by / 100)
        if not route or route['metres'] < 200:
            continue
        done += 1
        passed, log = drive(route)
        for a, b in zip(log, log[1:]):
            overlap += b[0] < a[0] + V.seconds_to_play(a[4]) - 1e-6
        first = {}
        for when, m, kind, which, out in log:
            unknown += sum(p not in pieces for p in out)
            for k in which:
                first.setdefault(k, when)
                after += m > route['turns'][k]['at'] + 1.0
        for k, turn in enumerate(route['turns']):
            turns += 1
            if k not in first:
                never += 1
                continue
            lead = passed[min(k, len(passed) - 1)] - first[k]
            early_enough.append(lead)
            if lead < 4.0:
                reach = V._at_time(route['_voice']['at'], route['_voice']['secs'], turn['at'])
                if reach < 4.5:
                    short_at_start += 1
                else:
                    short += 1
                    worst.append((round(lead, 1), turn['kind'], round(turn['at']), round(route['metres'])))
    early_enough.sort()
    print('%d trips, %d turns (arrivals included)' % (done, turns))
    print('never announced          %d' % never)
    print('under 4 s before         %d  (and %d more that lie under 4 s from where the trip starts)' % (short, short_at_start))
    print('overlapping              %d' % overlap)
    print('after its turn           %d' % after)
    print('pieces not in the list   %d' % unknown)
    print('seconds of warning: 1st %.1f, middle %.1f' % (early_enough[len(early_enough) // 100], early_enough[len(early_enough) // 2]))
    for w in sorted(worst)[:5]:
        print('  short:', w)
    return never or short or overlap or after or unknown


if __name__ == '__main__':
    sys.exit(1 if main(int(sys.argv[1]) if len(sys.argv) > 1 else 500) else 0)
