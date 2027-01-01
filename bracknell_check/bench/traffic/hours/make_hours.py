"""python3 make_hours.py folder berkshire.osm.pbf          writes flow_hours.json (job 26)
folder: what the Department for Transport counted and estimates, all Open Government Licence v3.0
  dft_rawcount_local_authority_id_180.csv and the same with 113 (Wokingham), 179 (Windsor and Maidenhead), 135 (Surrey)
                 https://storage.googleapis.com/dft-statistics/road-traffic/downloads/rawcount/local_authority_id/<name>          the raw counts: every hour from 7:00 to 19:00, by direction and kind
  tra0307.ods    https://assets.publishing.service.gov.uk/media/6a0b7e78c510c3913d8267ce/tra0307-traffic-distribution-by-time-of-day.ods          Great Britain by hour and day of the week, all motor vehicles
  tra0308.ods    https://assets.publishing.service.gov.uk/media/6a0b7ea0fcae986635db9142/tra0308-traffic-distribution-by-time-of-day-and-selected-vehicle-type.ods          the same for cars, vans, lorries
berkshire.osm.pbf (see ../../buses/weekend/west_lines.py): the names of the roads
Needs pandas and odfpy."""
import csv, datetime, glob, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BOX = (482000, 163000, 491000, 173000)
KINDS = dict(cars='cars_and_taxis', vans='lgvs', lorries='all_hgvs', motorcycles='two_wheeled_motor_vehicles', buses='buses_and_coaches', cycles='pedal_cycles'); DAY = list(range(7, 19)); NIGHT = list(range(19, 24)) + list(range(7))
RULES = ('2020-03-17', '2021-07-18')          # the months of the Covid restrictions: a third of the traffic in April 2020; no count of these days is used
YEAR = 2025          # of the national table

def counts(folder):
    """{id: {date: {direction: {hour: row}}}} inside the box, and {id: (east, north, road, between)} as last given"""
    C, W = {}, {}
    for f in sorted(glob.glob(os.path.join(folder, 'dft_rawcount_*.csv'))):
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            e, n = int(r['easting']), int(r['northing'])
            if BOX[0] <= e <= BOX[2] and BOX[1] <= n <= BOX[3]:
                i, d = int(r['count_point_id']), r['count_date'][:10]; C.setdefault(i, {}).setdefault(d, {}).setdefault(r['direction_of_travel'], {})[int(r['hour'])] = r
                if d >= W.get(i, ('',))[0]: W[i] = (d, e, n, r['road_name'], [r['start_junction_road_name'], r['end_junction_road_name']] if r['start_junction_road_name'] else None)
    return C, W
def national(folder):
    """{kind: 24 rows (hours) of 7 (Monday to Sunday)}: the index of the table, average hour of the year = 100"""
    import pandas as pd
    out = {}
    for f, names in (('tra0307', {None: 'all'}), ('tra0308', {'Cars and Taxis': 'cars', 'Light Commercial Vehicles': 'vans', 'Heavy Goods Vehicles': 'lorries'})):
        for row in pd.read_excel(os.path.join(folder, f + '.ods'), engine='odf', sheet_name=f.upper(), header=None).itertuples(index=False):
            v = [str(x).strip() for x in row]
            if v[0] == str(YEAR): out.setdefault(names[None if f == 'tra0307' else v[2]], {})[int(v[1][:2])] = [float(x) for x in v[-7:]]
    assert set(out) == {'all', 'cars', 'vans', 'lorries'} and all(sorted(q) == list(range(24)) for q in out.values()); return {k: [q[h] for h in range(24)] for k, q in out.items()}
def names(pbf, places):
    """the name of the road at each place: for A and B roads the nearest with that number, else and if there is none within 40 m the nearest at all; '' if that is farther, too"""
    sys.path.insert(0, os.path.join(HERE, '..', '..', 'buses', 'weekend')); import west_lines as L
    W = [(t, [q[1:] for q in P]) for _, t, P in L.ways(pbf)[0] if t['highway'] not in ('footway', 'path', 'cycleway', 'steps', 'pedestrian', 'track', 'service', 'bridleway', 'construction', 'proposed')]; out = []
    def far(P, x, y):
        best = 1e9
        for (a, b), (c, d) in zip(P, P[1:]): v = (c - a) ** 2 + (d - b) ** 2; k = max(0.0, min(1.0, ((x - a) * (c - a) + (y - b) * (d - b)) / v)) if v else 0.0; best = min(best, math.hypot(a + (c - a) * k - x, b + (d - b) * k - y))
        return best
    for e, n, road in places:
        near = sorted((far(P, e, n), i) for i, (t, P) in enumerate(W) if abs(P[0][0] - e) < 3000 and abs(P[0][1] - n) < 3000); near = [(road not in W[i][0].get('ref', '').replace(' ', '').split(';') if road[1:2].isdigit() else False, d, i) for d, i in near if d <= 40]
        out.append(W[min(near)[2]][0].get('name', '') if near else '')
    return out
def main(folder, pbf):
    C, W = counts(folder); N = national(folder); at = {}
    for i, (d, e, n, road, between) in W.items(): at.setdefault((e, n), []).append(i)          # the department gives a place a new number now and then
    P = []; left = []
    for (e, n), ids in sorted(at.items(), key=lambda q: min(q[1])):
        D = [(d, i) for i in ids for d in C[i] if not RULES[0] <= d <= RULES[1]]
        if not D: left.append(ids); continue
        d, i = max(D); q = C[i][d]; w = datetime.date.fromisoformat(d).weekday(); assert w < 5 and all(sorted(h) == DAY for h in q.values()), (i, d); counted, night = {}, {}
        for way, H in sorted(q.items()):
            counted[way] = {k: [int(H[h][c]) for h in DAY] for k, c in KINDS.items()}; est = night[way] = {}
            for k in ('cars', 'vans', 'lorries', 'motorcycles'): t = N.get(k, N['all']); est[k] = [round(sum(counted[way][k]) * t[h][w] / sum(t[g][w] for g in DAY), 1) for h in NIGHT]
        P.append(dict(id=i, ids=sorted(ids), road=W[i][3], name='', between=W[i][4], east=e, north=n, date=d, weekday=w, days_counted=len(set(D)), counted=counted, estimated=night))
    for p, name in zip(P, names(pbf, [(p['east'], p['north'], p['road']) for p in P])): p['name'] = name
    J = dict(what='vehicles an hour at every place in E 482000 to 491000, N 163000 to 173000 where the Department for Transport has counted by the hour. counted: as counted on one weekday, twelve numbers, the hours that begin at 7, 8 .. 18. estimated: twelve numbers, the hours that begin at 19 .. 23 and 0 .. 6: not counted; what was counted that day, spread over the night as in the national table of %d for that day of the week. N, S, E, W: the way they drive. No estimate for buses (the timetable knows) and cycles (no table)' % YEAR,
        source="Department for Transport, road traffic statistics, Open Government Licence v3.0: raw counts, https://roadtraffic.dft.gov.uk/downloads ; tables TRA0307 and TRA0308, https://www.gov.uk/government/statistical-data-sets/road-traffic-estimates-tra ; read on 30 December 2026. Names of the roads (c) OpenStreetMap contributors, ODbL 1.0", counted_hours=DAY, estimated_hours=NIGHT, kinds=list(KINDS), national=N, points=P)
    s = json.dumps(J, ensure_ascii=False, separators=(',', ':')); [s := s.replace(a, '\n' + a) for a in ('{"id":', '"counted":{', '"estimated":{', '"national":')]; f = os.path.join(HERE, 'flow_hours.json'); open(f, 'w', encoding='utf-8').write(s + '\n'); assert json.load(open(f, encoding='utf-8')) == J
    print('flow_hours.json: %d places (%d numbers of the department), counted between %s and %s, %d of them since 2022; %d bytes; left out, counted only while the rules held: %s' % (len(P), sum(len(p['ids']) for p in P), min(p['date'] for p in P), max(p['date'] for p in P), sum(p['date'] >= '2022' for p in P), len(s), left)); print('without the name of a road:', [(p['id'], p['road']) for p in P if not p['name']])
if __name__ == '__main__': main(*sys.argv[1:3])
