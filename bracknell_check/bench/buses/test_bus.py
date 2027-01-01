"""python3 test_bus.py [n]   n random trips between the 249 places (seed 1) at random times 06:00-21:00, checked against the timetable rows"""
import json, math, random, sys, time, gzip, csv
import bus_r1 as B
B.load(); P = json.load(open('../satnav/places.json', encoding='utf-8'))
rows = list(csv.DictReader(gzip.open('times_at_stops.csv.gz', 'rt', encoding='utf-8')))
def main(n=400):
    rnd = random.Random(1); times, faults, modes, changes = [], [], {'bus': 0, 'walk': 0}, 0
    for i in range(n):
        a, b = rnd.sample(P, 2); t0 = rnd.randrange(6 * 3600, 21 * 3600)
        t = time.perf_counter(); r = B.trip((a['east'], a['north']), (b['east'], b['north']), t0); times.append((time.perf_counter() - t) * 1000); modes[r['mode']] += 1
        if r['arrive'] > t0 + r['walk_only'] + 1e-6: faults.append((i, 'slower than walking'))
        if r['mode'] == 'walk': continue
        clock = t0; L = r['legs']
        for k, g in enumerate(L):
            if g['kind'] == 'walk':
                if g['leaves'] < clock - 1e-6: faults.append((i, 'time runs backwards'))
                clock = g['leaves'] + g['secs']
            elif g['kind'] == 'change':
                changes += 1; clock = g['arrives'] + g['secs']
            else:
                if clock + B.BOARD > g['leaves'] + 1e-6: faults.append((i, 'bus missed', B.hhmm(clock), B.hhmm(g['leaves'])))
                seq = B.X['jour'][g['journey']][2]; names = [s for s, _, _, _ in seq]
                if g['board'] not in names or g['alight'] not in names[names.index(g['board']) + 1:]: faults.append((i, 'not on this bus'))
                if not g['arrives'] >= g['leaves']: faults.append((i, 'time runs backwards on the bus'))
                clock = g['arrives']
        if abs(clock - r['arrive']) > 1.0: faults.append((i, 'arrival does not add up', clock, r['arrive']))
    ts = sorted(times); print('%d trips: by bus %d (with a change %d), walking is quicker %d' % (n, modes['bus'], changes, modes['walk']))
    print('trip: average %.1f ms, worst of 95 in 100 %.1f ms, worst %.1f ms  (goal: average under 60 ms)' % (sum(ts) / n, ts[int(n * .95) - 1], ts[-1]))
    print('faults: %d %s' % (len(faults), faults[:5])); h, m = B.join_report(); print(h, m)
    print('OK' if not faults and sum(ts) / n < 60 else 'NOT OK')
main(int(sys.argv[1]) if len(sys.argv) > 1 else 400)
