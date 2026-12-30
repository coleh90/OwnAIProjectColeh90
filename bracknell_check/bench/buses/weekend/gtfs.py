"""python3 gtfs.py south_east.zip [cut.json.gz]          cuts everything that stops round Bracknell out of the timetable data of the South East (274 MB zipped), once; weekend.py works with the cut
The zip: https://data.bus-data.dft.gov.uk/timetable/download/gtfs-file/south_east/  (Bus Open Data Service, Open Government Licence v3.0)
Kept is every trip with at least one stop inside E 482000 to 491000, N 163000 to 173000, with all of its stops, so that one knows where the bus comes from and goes to."""
import array, csv, gzip, io, json, math, os, sys, zipfile
BOX = (482000.0, 163000.0, 491000.0, 173000.0)

def grid(lat, lon):
    """WGS84 -> British National Grid (metres east, north) with Ordnance Survey's seven numbers; a few metres off, the same everywhere in a town (weekend.py takes that out with the stops whose places are known)"""
    la, lo = math.radians(lat), math.radians(lon); a, b = 6378137.0, 6356752.3141; e2 = 1 - b * b / a / a; v = a / math.sqrt(1 - e2 * math.sin(la) ** 2)
    x, y, z = v * math.cos(la) * math.cos(lo), v * math.cos(la) * math.sin(lo), v * (1 - e2) * math.sin(la)
    s = 1 + 20.4894e-6; rx, ry, rz = (math.radians(-q / 3600) for q in (.1502, .2470, .8421)); x, y, z = -446.448 + s * (x - rz * y + ry * z), 125.157 + s * (rz * x + y - rx * z), -542.060 + s * (-ry * x + rx * y + z)
    a, b = 6377563.396, 6356256.909; e2 = 1 - b * b / a / a; p = math.hypot(x, y); la = math.atan2(z, p * (1 - e2))
    for _ in range(6): v = a / math.sqrt(1 - e2 * math.sin(la) ** 2); la = math.atan2(z + e2 * v * math.sin(la), p)
    lo = math.atan2(y, x); F0, la0, lo0, N0, E0 = .9996012717, math.radians(49), math.radians(-2), -100000.0, 400000.0; n = (a - b) / (a + b)
    v = a * F0 / math.sqrt(1 - e2 * math.sin(la) ** 2); r = a * F0 * (1 - e2) * (1 - e2 * math.sin(la) ** 2) ** -1.5; h = v / r - 1; d, S = la - la0, la + la0
    M = b * F0 * ((1 + n + 1.25 * n ** 2 + 1.25 * n ** 3) * d - (3 * n + 3 * n ** 2 + 21 / 8 * n ** 3) * math.sin(d) * math.cos(S) + (15 / 8 * n ** 2 + 15 / 8 * n ** 3) * math.sin(2 * d) * math.cos(2 * S) - 35 / 24 * n ** 3 * math.sin(3 * d) * math.cos(3 * S))
    c, t, w = math.cos(la), math.tan(la), lo - lo0
    N = M + N0 + v / 2 * math.sin(la) * c * w ** 2 + v / 24 * math.sin(la) * c ** 3 * (5 - t * t + 9 * h) * w ** 4 + v / 720 * math.sin(la) * c ** 5 * (61 - 58 * t * t + t ** 4) * w ** 6
    E = E0 + v * c * w + v / 6 * c ** 3 * (v / r - t * t) * w ** 3 + v / 120 * c ** 5 * (5 - 18 * t * t + t ** 4 + 14 * h - 58 * t * t * h) * w ** 5
    return E, N
def rows(z, name):
    with z.open(name) as f: yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig', newline=''))
def cut(path):
    z = zipfile.ZipFile(path); info = next(rows(z, 'feed_info.txt')); stops = {}
    for r in rows(z, 'stops.txt'):
        e, n = grid(float(r['stop_lat']), float(r['stop_lon'])); stops[r['stop_id']] = (r['stop_name'], round(e, 1), round(n, 1), r['platform_code'])
    inside = {k for k, s in stops.items() if BOX[0] - 20 <= s[1] <= BOX[2] + 20 and BOX[1] - 20 <= s[2] <= BOX[3] + 20}; trips = {}; now, L, hit = None, [], False
    with z.open('stop_times.txt') as f:
        f = io.TextIOWrapper(f, encoding='utf-8'); head = next(f).rstrip().split(','); assert head[:5] == ['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence'] and head[-1] == 'timepoint', head
        for line in f:          # one trip after the other; the headsign between the quotes may hold a comma
            q = line.split(',', 5)
            if q[0] != now:
                if hit: trips.setdefault(now, []).extend(L)
                now, L, hit = q[0], [], False
            hit = hit or q[3] in inside; tail = line.rstrip().rsplit(',', 4); L.append((int(q[4]), q[3], q[1], q[2], tail[-4], tail[-3], tail[-1]))
        if hit: trips.setdefault(now, []).extend(L)
    T = {}
    for r in rows(z, 'trips.txt'):
        if r['trip_id'] in trips: T[r['trip_id']] = dict(route=r['route_id'], service=r['service_id'], head=r['trip_headsign'], dir=r['direction_id'], shape=r['shape_id'], block=r['block_id'], code=r['vehicle_journey_code'], stops=sorted(trips[r['trip_id']]))
    use = {t['route'] for t in T.values()}; ag = {r['agency_id']: (r['agency_name'], r['agency_noc']) for r in rows(z, 'agency.txt')}; R = {r['route_id']: dict(name=r['route_short_name'], agency=ag[r['agency_id']][0], noc=ag[r['agency_id']][1], type=r['route_type']) for r in rows(z, 'routes.txt') if r['route_id'] in use}
    sv = {t['service'] for t in T.values()}; cal = {r['service_id']: r for r in rows(z, 'calendar.txt') if r['service_id'] in sv}; days = {}
    for r in rows(z, 'calendar_dates.txt'):
        if r['service_id'] in sv: days.setdefault(r['service_id'], {})[r['date']] = int(r['exception_type'])
    want = {t['shape'] for t in T.values() if t['shape']}; shapes = {}
    with z.open('shapes.txt') as f:
        f = io.TextIOWrapper(f, encoding='utf-8'); next(f)
        for line in f:
            q = line.split(',')
            if q[0] in want: shapes.setdefault(q[0], []).append((int(q[3]), float(q[1]), float(q[2])))
    for k, L in shapes.items(): L.sort(); shapes[k] = [tuple(round(v, 1) for v in grid(a, b)) for _, a, b in L]
    seen = {s[1] for t in T.values() for s in t['stops']}
    return dict(info=info, box=BOX, stops={k: stops[k] for k in seen if k in stops}, routes=R, services=cal, dates=days, trips=T, shapes=shapes)
if __name__ == '__main__':
    J = cut(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 else 'cut.json.gz'
    with gzip.open(out, 'wt', encoding='utf-8') as f: json.dump(J, f)
    print('%s: %d trips of %d routes, %d stops, %d services, %d lines along the roads; version %s' % (out, len(J['trips']), len(J['routes']), len(J['stops']), len(J['services']), len(J['shapes']), J['info']['feed_version']))
