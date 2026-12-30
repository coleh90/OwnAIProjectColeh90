"""python3 weekend.py cut.json.gz naptan.csv          job 25: the buses of a normal Monday, Saturday and Sunday in January 2027, and the proof
cut.json.gz   made by gtfs.py from the timetable data of the Bus Open Data Service
naptan.csv    https://naptan.api.dft.gov.uk/v1/access-nodes?dataFormat=csv&atcoAreaCodes=035,036,038   (the bus stops, Open Government Licence v3.0)
Writes times_monday.csv.gz, times_saturday.csv.gz, times_sunday.csv.gz   everything that stops inside E 482000 to 491000, N 163000 to 173000, with the columns of ../times_at_stops.csv.gz
       heads.json      the number and the words on the front of each bus
       stops_r2.json   ../stops.json and the stops it lacks
       workings.json   which buses are out that day, on which routes and how long, and a bus of the game's Monday for each
and prints how the Monday compares with the one the game runs."""
import collections, csv, datetime, gzip, io, json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BUSES = os.path.dirname(HERE); sys.path.append(BUSES)
DAYS = dict(monday='20270111', saturday='20270116', sunday='20270117'); BOX = (482000.0, 163000.0, 491000.0, 173000.0)
COLS = ('route', 'table', 'journey', 'vehicle', 'stop', 'timing_point', 'published_arrive', 'published_leave', 'arrives', 'leaves', 'leaves_minus_published_s', 'stops_here')
BEFORE = ('adj', 'opp', 'opposite', 'at', 'nr', 'near', 'in', 'on', 'outside', 'o/s', 'before', 'after', 'by', 'behind', 'inside')          # words that go in front of a stop's name
hms = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8])

# ---------------------------------------------------------------- the timetable
def runs(C, service, day):
    x = C['dates'].get(service, {}).get(day, 0); s = C['services'].get(service)
    if x: return x == 1
    return bool(s) and s[datetime.datetime.strptime(day, '%Y%m%d').strftime('%A').lower()] == '1' and s['start_date'] <= day <= s['end_date']
def editions(C, L):
    """the journeys of one day without those of an older edition of the same operator's timetable, and how many these were.  Thames Valley Buses' January stands in the data twice: once in the file that was valid until the new year and once in the
    one from 2 January.  Each file has a run of journey numbers of its own; the file whose services begin last is the one that holds"""
    G = collections.defaultdict(list); keep = []; old = []; num = lambda t: int(t['code']) if t['code'].isdigit() else 0
    for t in L: G[C['routes'][t['route']]['noc']].append(t)
    for noc, L in G.items():
        L.sort(key=num); F = [[L[0]]]
        for a, b in zip(L, L[1:]): (F[-1].append(b) if num(b) - num(a) < 5000 else F.append([b]))
        F.sort(key=lambda q: max(C['services'].get(t['service'], {}).get('start_date', '') for t in q)); routes = lambda q: {t['route'] for t in q}
        assert all(routes(q) <= routes(F[-1]) for q in F), 'a route that the newest edition of %s lacks' % noc
        keep += F[-1]; old += [t for q in F[:-1] for t in q]
    return keep, old
def in_box(s): return BOX[0] <= s[1] <= BOX[2] and BOX[1] <= s[2] <= BOX[3]
def journeys(C, day):
    """[(route, table, journey, trip)]: the journeys of this day that stop inside the box, numbered like the columns of a printed timetable"""
    L, old = editions(C, [t for t in C['trips'].values() if runs(C, t['service'], day)]); ST = C['stops']; G = collections.defaultdict(list); out = []
    for t in L:
        if any(in_box(ST[s[1]]) for s in t['stops']): G[C['routes'][t['route']]['name'], t['dir']].append(t)
    for i, (r, d) in enumerate(sorted(G)):
        table = 1 + sorted(q for n, q in G if n == r).index(d)
        for j, t in enumerate(sorted(G[r, d], key=lambda t: (hms(t['stops'][0][3]), t['code'])), 1): out.append((r, str(table), str(j), t))
    return out, len(old)

# ---------------------------------------------------------------- the stops
def name(r):
    """as the game's table has it: 'Easthampstead, opp Saffron Road', 'Crownwood Shops (N-bound)'"""
    loc, n, ind = r['LocalityName'], r['CommonName'], r['Indicator'].strip(); has = loc.lower().replace(' ', '') in n.lower().replace(' ', '')
    if not has and ind.lower() in BEFORE: return '%s, %s %s' % (loc, ind.lower(), n)
    if not has: n = '%s %s' % (loc, n)
    return '%s (%s)' % (n, ind) if ind else n
def names(C, naptan):
    """({code: name}, ../stops.json with the new ones): the names of the game's table where it has the stop"""
    import bus_r2 as BUS
    BUS.load(); mine = {s['code']: n for n, s in BUS.X['stops'].items()}; mine['0380H760H027'] = 'New Forest Ride'          # two poles of one name, ten metres apart
    N = {r['ATCOCode']: r for r in csv.DictReader(open(naptan, encoding='utf-8-sig'))}; J = json.load(open(os.path.join(BUSES, 'stops.json'), encoding='utf-8')); have = {s['code'] for s in J['stops']}; out = {}
    same = sum(name(N[c]) == n for c, n in mine.items()); new = 0
    for c, s in C['stops'].items():
        if not in_box(s): continue
        r = N[c]; out[c] = mine.get(c) or name(r); assert math.dist((float(r['Easting']), float(r['Northing'])), s[1:3]) < 5.0, c
        if c not in have: J['stops'].append(dict(east=float(r['Easting']), north=float(r['Northing']), locality=r['LocalityName'], name=r['CommonName'], indicator=r['Indicator'], code=c)); new += 1
    twice = [n for n, k in collections.Counter(out.values()).items() if k > 1]; print('stops inside the box: %d, %d of them with a name in the game (the rule for new names gives %d of its %d names), %d new in stops_r2.json; names used twice: %s' % (len(out), sum(c in mine for c in out), same, len(mine), new, twice)); return out, J

# ---------------------------------------------------------------- the files
SHORT = {'Bracknell Bus Stn': 'Bracknell Bus Station', 'Bracknell Bus Stati': 'Bracknell Bus Station', 'Camberley Railway S': 'Camberley Railway Station', 'Wexham Pk Hosp': 'Wexham Park Hospital', 'Wexham Park Hospita': 'Wexham Park Hospital', 'Heathrow T5': 'Heathrow Terminal 5', 'Heatherwood Hospital - Stop B': 'Heatherwood Hospital', 'Farnborough, Kingsm': 'Farnborough, Kingsmead', 'Wokingham Station I': 'Wokingham Station', 'Wokingham Stn': 'Wokingham Station', 'Hilton St Annes Hot': 'Hilton St Annes Hotel', 'Crowthorne, The Pri': 'Crowthorne', 'High Street': 'Bracknell High Street'}          # cut off after 19 letters in the data
# routes that share their buses, as the recorded Monday shows it (the last ones aren't in the game yet: a guess)
GROUPS = dict(local=('108', '150', '156', '157', '158'), **{'171': ('171', '172'), '194': ('194',), '53': ('53',), '703': ('703',), '701': ('701',), '4': ('4', '4a'), 'X94': ('X94',)}, wokingham=('121', '124', '125', '125A', '125B', '151', '151A'))
def workings(C, L):
    """{id of the journey: 'local-2'}: which bus does it.  Whoever ends where this journey begins and has waited longest takes it; first of all the bus that did the journey before it in the operator's own block (these blocks go by one route each and leave gaps, though the buses change routes)"""
    group = {r: g for g, R in GROUPS.items() for r in R}; at = lambda s: C['stops'][s[1]][1:3]; free = collections.defaultdict(list); n = collections.Counter(); out = {}
    for t in sorted((q[3] for q in L), key=lambda t: (hms(t['stops'][0][3]), t['code'])):
        g = group[C['routes'][t['route']]['name']]; a, z = t['stops'][0], t['stops'][-1]; F = [b for b in free[g] if b[0] <= hms(a[3]) and math.dist(b[1], at(a)) < 450.0]
        b = min(F, key=lambda b: (b[2] != t['block'] or not t['block'], b[0]), default=None)
        if b: free[g].remove(b)
        else: n[g] += 1; b = (0, 0, 0, '%s-%d' % (g, n[g]))
        out[id(t)] = b[3]; free[g].append((hms(z[2]), at(z), t['block'], b[3]))
    return out
def table(C, L, label, W):
    rows = []
    for r, tb, j, t in L:
        for _, c, a, l, up, down, tp in t['stops']:
            if in_box(C['stops'][c]): rows.append(dict(zip(COLS, (r, tb, j, W[id(t)], label[c], tp, a, l, a, l, '0', '0' if up == down == '1' else '1'))))
    return rows
def write(path, rows):
    b = io.StringIO(newline=''); w = csv.DictWriter(b, COLS); w.writeheader(); w.writerows(rows)
    with open(path, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0) as g: g.write(b.getvalue().encode('utf-8'))
def proof(C, L, label):
    """every journey of the game's Monday against the best of this Monday's: the same stops, each to the minute?"""
    J = collections.OrderedDict(); P = collections.defaultdict(list); n = collections.Counter(); left = {id(t): (r, tb, j, t) for r, tb, j, t in L}; bad = []; rows = 0
    for r in csv.DictReader(gzip.open(os.path.join(BUSES, 'times_at_stops.csv.gz'), 'rt', encoding='utf-8')): J.setdefault((r['route'], r['table'], r['journey']), []).append(r)
    for r, tb, j, t in L: P[{'4a': '4'}.get(r, r)].append(({}, t))
    for D, t in (q for L_ in P.values() for q in L_):
        for i, s in enumerate(t['stops']): D.setdefault(label.get(s[1]), []).append((s[2], s[3]))
    for k, R in J.items():
        D, t = max(P[k[0]], key=lambda q: sum((r['published_arrive'], r['published_leave']) in q[0].get(r['stop'], ()) for r in R)); hit = [(r['published_arrive'], r['published_leave']) in D.get(r['stop'], ()) for r in R]; rows += sum(hit)
        off = [min(abs(hms(l) - hms(r['published_leave'])) for a, l in D[r['stop']]) if r['stop'] in D else None for r in R]; ok = left.pop(id(t), None) is not None
        w = 'at every stop to the minute' if all(hit) and ok else 'one minute off at small stops' if ok and all(o is not None and o <= 60 and (o == 0 or r['timing_point'] == '0') for o, r in zip(off, R)) else 'otherwise'; n[w] += 1; w == 'otherwise' and bad.append((k, off[:12]))
    return n, len(J), rows, sum(map(len, J.values())), bad, collections.Counter(q[0] for q in left.values())
def monday():
    """{vehicle: {route: how many journeys}} of the recorded Monday, and its journeys one after the other"""
    drove = collections.defaultdict(collections.Counter); seen = {}
    for r in csv.DictReader(gzip.open(os.path.join(BUSES, 'times_at_stops.csv.gz'), 'rt', encoding='utf-8')): seen.setdefault((r['route'], r['table'], r['journey']), r['vehicle'])
    for (r, _, _), v in seen.items():
        if v[0] != 'x': drove[v][r] += 1
    return drove, seen
def buses(L, W):
    """for every bus of the day one of the recorded Monday's that drove these routes, the one that drove them most first"""
    drove, _ = monday(); Q = collections.defaultdict(list); out = {}; used = set(); hm = lambda s: '%02d:%02d' % (s // 3600, s // 60 % 60)
    for r, tb, j, t in L: Q[W[id(t)]].append((r, t))
    for w, q in sorted(Q.items(), key=lambda q: -len(q[1])):
        R = GROUPS[w.rsplit('-', 1)[0]]; v = max((v for v in drove if v not in used and sum(drove[v][r] for r in R) > 1), key=lambda v: sum(drove[v][r] for r in R), default=None); used.add(v)
        out[w] = dict(routes=sorted({r for r, t in q}), begins=hm(min(hms(t['stops'][0][3]) for r, t in q)), ends=hm(max(hms(t['stops'][-1][2]) for r, t in q)), journeys=len(q), bus=v)
    return dict(sorted(out.items(), key=lambda q: (q[0].rsplit('-', 1)[0], int(q[0].rsplit('-', 1)[1]))))
if __name__ == '__main__':
    C = json.load(gzip.open(sys.argv[1], 'rt', encoding='utf-8')); label, J = names(C, sys.argv[2]); H = {}; WK = {}
    json.dump(J, open(os.path.join(HERE, 'stops_r2.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    for day, date in DAYS.items():
        L, old = journeys(C, date); W = workings(C, L); rows = table(C, L, label, W); write(os.path.join(HERE, 'times_%s.csv.gz' % day), rows); H[day] = {'%s %s %s' % q[:3]: [q[0], SHORT.get(q[3]['head'], q[3]['head'])] for q in L}; WK[day] = buses(L, W)
        at = [(hms(t['stops'][0][3]), hms(t['stops'][-1][2])) for *_, t in L]; most = max(range(0, 97200, 60), key=lambda m: sum(a <= m <= b for a, b in at))
        print('%s %s: %d journeys, %d rows, %d stops, %d buses (%d without a body), at most %d buses out at once (%02d:%02d), %s to %s; %d journeys of an older edition left out' % (day, date, len(L), len(rows), len({r['stop'] for r in rows}), len(WK[day]), sum(q['bus'] is None for q in WK[day].values()), sum(a <= most <= b for a, b in at), most // 3600, most // 60 % 60, min(r['leaves'] for r in rows), max(r['arrives'] for r in rows), old))
        print('   ', ', '.join('%s: %d' % q for q in sorted(collections.Counter(q[0] for q in L).items(), key=lambda q: (len(q[0]), q[0]))))
        if day == 'monday':
            n, k, hit, all_, bad, left = proof(C, L, label); print('the proof: of the %d journeys of the game\'s Monday %s; %d of %d times at stops the same; not in the game: %s' % (k, dict(n), hit, all_, dict(left))); bad and print('   ', bad[:10])
            older = [t for t in C['trips'].values() if runs(C, t['service'], date)]; new, _ = editions(C, older); older = [t for t in older if not any(t is u for u in new)] + [t for t in new if C['routes'][t['route']]['noc'] != 'CTNY']; n, *_ = proof(C, [(C['routes'][t['route']]['name'], '1', str(i), t) for i, t in enumerate(older)], label); print('    with the older edition instead: %s' % dict(n))
    s = json.dumps(dict(what='number and words on the front of each bus (route, table, journey of times_*.csv.gz); Bus Open Data Service, South East GTFS version %s, Open Government Licence v3.0' % C['info']['feed_version'], **H), ensure_ascii=False); open(os.path.join(HERE, 'heads.json'), 'w', encoding='utf-8').write(s.replace('], "', '],\n"') + '\n')
    json.dump(dict(what='the "vehicle" of times_*.csv.gz: no real numbers, nobody knows them beforehand; journeys chained by weekend.py so that each bus goes on from where it has arrived. "bus": a bus of the recorded Monday on the same routes, so that it has a body', **WK), open(os.path.join(HERE, 'workings.json'), 'w', encoding='utf-8'), indent=0)
