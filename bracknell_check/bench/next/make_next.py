"""python3 make_next.py [timetable.csv.gz]          writes next_times.json, the only file next_r1.py reads (job 24)
python3 make_next.py ../buses/weekend/times_saturday.csv.gz          the same for another day (job 25); the trains stay the Monday's
python3 make_next.py heads cut.json.gz           writes heads.json: number and words on the front of each bus of the recorded Monday, from the operators' own timetable data (../buses/weekend/gtfs.py cuts them out)
Trains: when they leave and where to from boards7_*.json, when they come to a stand and where the track runs from ../sound/sound2/trains.bin (the file that moves them, the trains at Crowthorne included).
Buses: ../buses/times_at_stops.csv.gz (or another file with the same columns), the stops' places from ../buses/stops.json.
All places in Unreal cm, all times in seconds after midnight of the recorded Monday."""
import array, collections, csv, gzip, itertools, json, math, os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..'); sys.path[:0] = [os.path.join(B, 'buses'), os.path.join(B, 'satnav'), os.path.join(B, 'buses', 'weekend')]
DAY = 86400; LONG, EVERY = 16000.0, 1000.0          # cm: how far each way from the middle of the standing train a platform may reach; a point of its line every so often
SIDES = {('bracknell', 'U'): ('north', 1), ('bracknell', 'D'): ('south', 2), ('martins_heron', 'U'): ('north', 1), ('martins_heron', 'D'): ('south', 2), ('crowthorne', 'G'): ('east', 1), ('crowthorne', 'R'): ('west', 2)}
NAMES = dict(bracknell='Bracknell', martins_heron='Martins Heron', crowthorne='Crowthorne'); GOAL = dict(G='Guildford', R='Reading')          # as ride_r2 says it
hms = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8])
cm = lambda e, n: [round((e - 488000.0) * 100), round((168000.0 - n) * 100)]

def trains():
    """[(name, first second, [(x, y, z) every second] of three coaches, stops)]"""
    b = open(os.path.join(B, 'sound', 'sound2', 'trains.bin'), 'rb').read(); n = struct.unpack('<I', b[8:12])[0]; T = json.loads(b[12:12 + n]); a = array.array('h'); a.frombytes(zlib.decompress(b[12 + n:])); o = 0; out = []
    if sys.byteorder != 'little': a.byteswap()
    for name, kind, t0, m, stops in T['trains']:
        W = []
        for _ in range(3): P = [list(itertools.accumulate(a[o + m * j:o + m * j + m])) for j in range(3)]; W.append([tuple(v * T['unit_cm'] for v in p) for p in zip(*P)]); o += 3 * m
        out.append((name, t0, W, stops))
    return out
def platforms():
    boards = {n: json.load(open(os.path.join(HERE, 'boards7_%s.json' % n), encoding='utf-8')) for n in ('bracknell', 'martins_heron')}; G = {}
    T = trains(); track = collections.defaultdict(list)
    for name, t0, W, stops in T: track[name[0]] += [p for w in W for p in w]
    for name, t0, W, stops in T:
        for a, b in stops:
            P = [w[int(a - t0) + 5] for w in W]; at = 'crowthorne' if name[0] in 'GR' else 'martins_heron' if P[1][0] > 0 else 'bracknell'; G.setdefault((at, name[0]), []).append((a, b, name, P))
    out = []
    for (at, k), L in sorted(G.items()):
        side, plat = SIDES[at, k]; P = L[0][3]; mx, my, _ = P[1]; dx, dy = P[0][0] - P[2][0], P[0][1] - P[2][1]; d = math.hypot(dx, dy); dx, dy = dx / d, dy / d; bins = collections.defaultdict(list)
        for x, y, z in track[k]:          # the line of the track, from every place a coach was at in any second
            u, v = (x - mx) * dx + (y - my) * dy, (x - mx) * dy - (y - my) * dx
            if abs(u) < LONG + EVERY and abs(v) < 3000.0: bins[round(u / EVERY)].append((u, v, z))
        line = []
        for i in sorted(bins): q = [sum(c) / len(c) for c in zip(*bins[i])]; line.append([round(mx + q[0] * dx + q[1] * dy), round(my + q[0] * dy - q[1] * dx), round(q[2])])
        if at in boards:          # the boards know when a train leaves and where to; every one of them must be a train that runs, and the other way round
            J = boards[at]['trains'][side]; run = {b % DAY: a for a, b, _, _ in L}; assert boards[at]['plat'][side] == plat and sorted(run) == sorted(t['s'] % DAY for t in J), (at, side)
            R = [[t['s'] - (t['s'] % DAY - run[t['s'] % DAY]), t['s'], t['dest']] for t in J]
        else: R = [[a, b, GOAL[k]] for a, b, _, _ in L]
        out.append(dict(station=at, name=NAMES[at], side=side, plat=plat, line=line, trains=sorted(R)))
    return out
def stops(table):
    import bus_r2 as BUS
    table = os.path.abspath(table); d, f = os.path.split(table); week = f[6:-7] if os.path.exists(os.path.join(d, 'stops_r2.json')) else None          # job 25's days have their own stops and words beside them
    BUS.load(table=table, stops=os.path.join(d, 'stops_r2.json') if week else 'stops.json'); where = BUS.X['stops']; rows = list(csv.DictReader(gzip.open(table, 'rt', encoding='utf-8'))); J = collections.OrderedDict()
    for r in rows: J.setdefault((r['route'], r['table'], r['journey']), []).append(r)
    H = json.load(open(os.path.join(d if week else HERE, 'heads.json'), encoding='utf-8'))[week or 'heads']; G = {}; dests = []; lost = set()
    for (route, tab, journey), L in J.items():
        for i, r in enumerate(L):
            ends = i == len(L) - 1 and r['stop'].startswith(('Bracknell Bus Station', 'Bracknell High Street'))          # here everybody gets off; elsewhere the last row is only the model's edge
            if r['stops_here'] != '1' or ends: continue
            if r['stop'] not in where: lost.add(r['stop']); continue
            number, to = H.get(' '.join((route, tab, journey))) or (route, None); to = head(to, where, L, i)
            if to not in dests: dests.append(to)
            G.setdefault(r['stop'], []).append([hms(r['arrives']), hms(r['leaves']), number, dests.index(to)])
    out = []
    for n, L in sorted(G.items()): s = where[n]; out.append(dict(name=n, at=cm(s['east'], s['north']), buses=sorted(L)))
    if lost: print('stops without a place:', sorted(lost))
    return out, dests
def loop(where, L):
    """a round trip: it ends where it began"""
    a, b = (where.get(L[k]['stop']) for k in (0, -1)); return bool(a and b) and math.dist((a['east'], a['north']), (b['east'], b['north'])) < 600.0
def head(front, where, L, i):
    """where the bus goes from its stop i: the words on its front; on a round trip the part of the town farthest from its end, as long as it still drives away from that"""
    end = where.get(L[-1]['stop']); bare = L[-1]['stop'].split(' (')[0]
    if not loop(where, L): return front or bare
    if any(r['stop'].startswith('Bracknell Bus Station') for r in L[i + 1:]): bare = 'Bracknell Bus Station'          # some go one stop farther, to the High Street
    far = lambda r: math.dist((where[r['stop']]['east'], where[r['stop']]['north']), (end['east'], end['north'])) if r['stop'] in where else 0.0
    m = max(L[i + 1:], key=far, default=L[-1]); return where[m['stop']]['locality'] or bare if far(m) > far(L[i]) + 300.0 else bare
def heads(cut):
    """for each recorded journey the trip of an ordinary Monday in January that agrees best: the same route, at the most of its stops within two minutes, else the same way round at any time"""
    import bus_r2 as BUS
    from weekend import SHORT          # the words whole that the data cut off after 19 letters
    BUS.load(); where = BUS.X['stops']; C = json.load(gzip.open(cut, 'rt', encoding='utf-8')); day = '20270118'; S, X = C['services'], C['dates']; runs = lambda s: X.get(s, {}).get(day, 0) == 1 or X.get(s, {}).get(day, 0) != 2 and s in S and S[s]['monday'] == '1' and S[s]['start_date'] <= day <= S[s]['end_date']
    T = collections.defaultdict(list)
    for t in C['trips'].values():
        if runs(t['service']): n = C['routes'][t['route']]['name']; T['4' if n == '4a' else n].append(({s[1]: hms(s[3]) for s in t['stops']}, [s[1] for s in t['stops']], (n, SHORT.get(t['head'], t['head']))))          # the recorded table has 4 for both
    J = collections.OrderedDict(); H = {}; how = collections.Counter(); left = []
    for r in csv.DictReader(gzip.open(os.path.join(B, 'buses', 'times_at_stops.csv.gz'), 'rt', encoding='utf-8')): J.setdefault((r['route'], r['table'], r['journey']), []).append(r)
    for key, L in J.items():
        if loop(where, L): how['round trips'] += 1; continue
        P = [(where[r['stop']]['code'], hms(r['published_leave'])) for r in L if r['stop'] in where]; best = max(T[key[0]], key=lambda t: sum(abs(t[0].get(c, -1e9) - s) <= 120 for c, s in P), default=None); n = best and sum(abs(best[0].get(c, -1e9) - s) <= 120 for c, s in P)
        if best and n >= min(3, len(P)): H[' '.join(key)] = best[2]; how['same time'] += 1; continue
        way = collections.Counter(h for _, O, h in T[key[0]] if P[0][0] in O and P[-1][0] in O and O.index(P[0][0]) < O.index(P[-1][0]))
        if way: H[' '.join(key)] = way.most_common(1)[0][0]; how['same way'] += 1
        else: how['none'] += 1; left.append((key, L[0]['stop'], L[-1]['stop']))
    f = os.path.join(HERE, 'heads.json'); s = json.dumps(dict(what='number and words on the front of the buses of the recorded Monday (route, table, journey); from the Bus Open Data Service, South East GTFS version %s, Open Government Licence v3.0' % C['info']['feed_version'], heads=H), ensure_ascii=False); open(f, 'w', encoding='utf-8').write(s.replace('], "', '],\n"') + '\n'); print('heads.json:', dict(how), collections.Counter(H.values()).most_common(40)); left and print('without:', left[:10])
if __name__ == '__main__':
    if sys.argv[1:2] == ['heads']: heads(sys.argv[2]); sys.exit()
    P = platforms(); S, D = stops(sys.argv[1] if len(sys.argv) > 1 else os.path.join(B, 'buses', 'times_at_stops.csv.gz'))
    J = dict(what='made by make_next.py for next_r1.py. platforms: the line of the track beside each (x, y, z of the rails, Unreal cm, the way the trains go; the platform is on its left) and its trains [comes to a stand, leaves, where to]. stops: place, and the buses that stop there [comes, leaves, route, number in dests]. Seconds after midnight; 86400 and more: after the next midnight', platforms=P, dests=D, stops=S)
    f = os.path.join(HERE, 'next_times.json'); open(f, 'w', encoding='utf-8').write(json.dumps(J, separators=(',', ':'), ensure_ascii=False)); print('%s: %d bytes; %s; %d stops with %d buses, %d destinations' % (os.path.basename(f), os.path.getsize(f), ', '.join('%s %s %d trains, %d points' % (p['name'], p['side'], len(p['trains']), len(p['line'])) for p in P), len(S), sum(len(s['buses']) for s in S), len(D)))
