"""Makes what the buses say (job 35): the list of pieces, and for every bus of the recorded Monday when it says what.   Not for the game; run once.

    python make_bus_voice.py words                    pieces.txt and WORDS.md
    python ../../nav/voice/make_voice.py C pieces.txt voice_bus        the recording: voice_bus.zip, voice_bus.json
    python make_bus_voice.py plan                     bus_voice.json, which bus_voice_r1.py reads

When a bus stands and leaves is taken from the recording that moves it in the game (../../sound/sound2/buses.bin), not from the timetable alone: the two agree to the second for most stops, and are up to six
seconds apart at the others.  Everything is worked out here, so that the game has nothing to decide: at such a second these pieces, one after the other."""
import array, bisect, collections, csv, gzip, itertools, json, math, os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); BUSES = os.path.join(HERE, '..'); BENCH = os.path.join(BUSES, '..'); sys.path[:0] = [HERE, BUSES, os.path.join(BENCH, 'nav', 'voice')]; import words as WO, names
GAP = .09                       # s between two pieces of a sentence
OPEN, SHUT = 1.4, 3.2           # s after it stands the doors open, s before it leaves they begin to shut (sound_r2)
BEFORE = 5.0; SPARE = .4        # s before the doors open every sentence is over; and a little more
AFTER = 3.0                     # s after it has left: the next stop
AGAIN, LONG, REST = 200.0, 500.0, 12.0          # m before the stop it is said once more, if the way from the last one is so long and so many s have passed
THIRD = 3                       # number and destination at every third stop at most
hms = lambda t: int(t[:2]) * 3600 + int(t[3:5]) * 60 + int(t[6:8])
def places():
    """name in the timetable -> dict(east, north, name, locality), for all three days and the west"""
    import bus_r2 as B; out = {}
    S = json.load(open(os.path.join(BUSES, 'weekend', 'stops_r2.json'), encoding='utf-8'))['stops']; key = collections.defaultdict(list)
    for s in S:
        for k in B._keys(s): key[k].append(s)
    def find(n):
        if n not in out:
            c = key.get(B._norm(n)); q = B.EXTRA.get(n)
            if q: s = next((x for x in c or () if True), None); nm = WO.spoken(n.split('Bracknell ')[-1].split('Forest Park ')[-1]); out[n] = dict(east=q[0], north=q[1], name=nm, locality='Bracknell' if 'Bracknell' in n else 'Forest Park')
            elif c: s = next((x for x in c if not x['indicator']), c[0]); out[n] = dict(east=s['east'], north=s['north'], name=WO.spoken(s['name']), locality=s['locality'])
            else: raise SystemExit('no such stop: ' + n)
        return out[n]
    return find
def journeys(table):
    """{key: rows} of a day"""
    J = collections.OrderedDict()
    for r in csv.DictReader(gzip.open(table, 'rt', encoding='utf-8')): J.setdefault('%s %s %s' % (r['route'], r['table'], r['journey']), []).append(r)
    return J
def heads(day):
    H = json.load(open(os.path.join(BENCH, 'next', 'heads.json'), encoding='utf-8'))['heads'] if day == 'game' else json.load(open(os.path.join(BUSES, 'weekend', 'heads.json'), encoding='utf-8'))[day]; return H
DAYS = {'game': os.path.join(BUSES, 'times_at_stops.csv.gz'), **{d: os.path.join(BUSES, 'weekend', 'times_%s.csv.gz' % d) for d in ('monday', 'saturday', 'sunday')}}
HOME = ('Bracknell Bus Station', 'Bracknell High Street', 'Bracknell')
def calls(rows):
    """the stops where it really stops, and always the first and the last one"""
    return [r for i, r in enumerate(rows) if r['stops_here'] == '1' or i in (0, len(rows) - 1)]
def ends_here(rows, head, P):
    """is the last stop of the table the end of the line, or does the bus only leave the drawn town there?"""
    p = P(rows[-1]['stop']); return head[1] in HOME and p['locality'] == 'Bracknell' or p['name'] == head[1]
def goal(C, k, head, P):
    """where it goes, said at stop k: the words on its front; on a round trip, before its furthest point, that place 'and back to' the end"""
    a, z = P(C[0]['stop']), P(C[-1]['stop']); far = lambda p, q: math.dist((p['east'], p['north']), (q['east'], q['north']))
    if head[1] in HOME and far(a, z) < 500:
        D = [far(P(c['stop']), z) for c in C]; m = max(range(len(C)), key=lambda i: D[i]); there = P(C[m]['stop'])['locality']
        if k < m and D[m] > 700 and P(C[k]['stop'])['locality'] != there: return [WO.PLACE.get(there, there), WO.BACK, WO.spoken(head[1])]
    return [WO.spoken(head[1])]
def all_pieces():
    P = places(); names_ = collections.OrderedDict(); routes, goals, ends = set(), set(), set(); used = collections.Counter()
    for s in json.load(open(os.path.join(BUSES, 'weekend', 'stops_r2.json'), encoding='utf-8'))['stops']: names_.setdefault(WO.spoken(s['name']), set()).add(s['name'])
    for day, f in DAYS.items():
        H = heads(day)
        for key, rows in journeys(f).items():
            h = H.get(key) or [key.split()[0], WO.spoken('Bracknell Bus Station') if P(rows[-1]['stop'])['locality'] == 'Bracknell' else None]
            if h[1] is None: raise SystemExit('nothing on the front of ' + key)
            C = calls(rows); routes.add(h[0])
            for k in range(len(C) - 1): goals.update(goal(C, k, h, P))
            for c in C[1:]: used[P(c['stop'])['name']] += day == 'game'; names_.setdefault(P(c['stop'])['name'], set())
            if ends_here(rows, h, P): ends.add(P(C[-1]['stop'])['name'])
    goals.discard(WO.BACK); num = lambda r: (int(''.join(c for c in r if c.isdigit())), r)
    return dict(numbers=[WO.number(r) for r in sorted(routes, key=num)], goals=sorted(goals), fixed=[WO.BACK, WO.NEXT], names=sorted(names_), ends=[n + WO.LAST for n in sorted(ends)]), names_, used
def words():
    A, wrote, used = all_pieces(); L = list(dict.fromkeys(A['numbers'] + A['fixed'] + A['goals'] + A['names'] + A['ends'])); SAY = {WO.number(r): 'ðɪs ɪz ðə %s tˌuː' % ' '.join(WO.SOUND[w] for w in WO.NUMBER[r].replace('-', ' ').split()) for r in WO.NUMBER}; open(os.path.join(HERE, 'pieces.txt'), 'w', encoding='utf-8').write(''.join('%s\n' % (p + '\t/' + SAY[p] + '/' if p in SAY else p) for p in L)); doubt = lambda n: '; '.join('%s: %s' % (w, names.DOUBT[w]) for w in names.DOUBT if w in n.replace(',', ' ').split())
    o = ['# What the buses say', '', 'All the words, to look through. A sentence is put together from these pieces. **Please look at column three:** there I guess how the name is said.', '', '## Sentences', '', '- At a stop, doors open: "This is the 194 to Camberley Railway Station." On a round trip, on the way out: "This is the 150 to Hanworth and back to Bracknell Bus Station."', '- After leaving a stop: "The next stop is Fencote." On a long way once more, 200 m before it.', '- Before the last stop: "The next stop is Bracknell Bus Station, where this bus terminates."', '', '## Numbers', '', '| on the bus | said |', '|---|---|'] + ['| %s | This is the %s to |' % (r[12:-3], WO.NUMBER[r[12:-3]]) for r in A['numbers']]
    o += ['', '## Where they go (the words on the front, and the far end of the round trips)', '', ', '.join(A['goals']) + '.', '', '## End of the line', '', '; '.join(A['ends']) + '.', '', '## Stops', '', '%d names for the 548 poles. Not said: "adj", "opp", "W-bound", bay numbers, "inbound" and "outbound", "H & R".' % len(A['names']), '', '| said | on the pole, if different | how she says it, if I had to guess |', '|---|---|---|']
    for n in A['names']: w = sorted(x for x in wrote.get(n, ()) if x != n); o.append('| %s | %s | %s |' % (n, '; '.join(w), doubt(n)))
    open(os.path.join(HERE, 'WORDS.md'), 'w', encoding='utf-8').write('\n'.join(o) + '\n'); print('%d pieces: %d numbers, %d places on the front, %d stop names, %d ends of a line' % (len(L), len(A['numbers']), len(A['goals']), len(A['names']), len(A['ends'])))
class Day:
    """the recorded day: every bus second by second"""
    def __init__(s):
        s.f = open(os.path.join(BENCH, 'sound', 'sound2', 'buses.bin'), 'rb'); n = struct.unpack('<I', s.f.read(12)[8:])[0]; s.H = json.loads(s.f.read(n).decode()); s.base = 12 + n; s.h = {}; s.st = {}
    def hour(s, h):
        if h not in s.h:
            q = s.H['hours'].get('%02d' % h); out = s.h[h] = []
            if q:
                s.f.seek(s.base + q[0]); a = array.array('h'); a.frombytes(zlib.decompress(s.f.read(q[1]))); o = 0
                for k, t0, m in q[2]: out.append((h * 3600 + t0, m, *[array.array('h', itertools.accumulate(a[o + m * i:o + m * i + m])) for i in range(2)])); o += 3 * m
        return s.h[h]
    def stands(s, h, k):
        """where and when one piece of the recording stands: [since, until, x, y, number in the piece, cut off at its beginning, at its end]"""
        if (h, k) not in s.st:
            t0, m, X, Y = s.hour(h)[k]; L = s.st[h, k] = []; i = 0
            while i < m - 1:
                if abs(X[i + 1] - X[i]) + abs(Y[i + 1] - Y[i]) < 1:
                    j = i
                    while i < m - 1 and abs(X[i + 1] - X[i]) + abs(Y[i + 1] - Y[i]) < 1: i += 1
                    z = L[-1] if L else None
                    if z and t0 + j - z[1] <= 4 and math.hypot(X[j] / 4.0 - z[2], Y[j] / 4.0 - z[3]) < 1.5: L[-1] = (z[0], t0 + i, z[2], z[3], z[4], z[5], i >= m - 1)          # it only rolled a hand's breadth
                    elif i + 1 - j >= 2: L.append((t0 + j, t0 + i, X[j] / 4.0, Y[j] / 4.0, j, j == 0, i >= m - 1))
                else: i += 1
        return s.st[h, k]
    def match(s, C, P, slack=260, begins=()):
        """the real stands of a journey's calls.  The recording may run up to some minutes before or behind the timetable, and an hour has several pieces of every bus: the piece counts in which most of the
        journey's stops are found.  C: all calls of one bus in a day; begins: the numbers of those with which a journey begins.  -> for each call (since, until, second 200 m before), False where the bus drives through without stopping, None where the recording has no such bus"""
        cand = []; votes = collections.Counter(); by = {}
        for c in C:
            a, l = hms(c['arrives']), hms(c['leaves']); p = P(c['stop']); x, y = p['east'] - 488000, 168000 - p['north']; L = []; near = False
            for h in {(a - slack) // 3600, l // 3600, (l + slack) // 3600}:
                for k, q in enumerate(s.hour(h)):
                    if q[0] > l + slack or q[0] + q[1] < a - slack: continue
                    for z in s.stands(h, k):
                        if math.hypot(z[2] - x, z[3] - y) < 40 and (abs(z[0] - a) <= slack or abs(z[1] - l) <= slack or z[0] <= a and z[1] >= l): L.append((h, k, z, min(abs(z[0] - a), abs(z[1] - l))))
            cand.append(L); votes.update({(h, k) for h, k, _, _ in L})
        off = lambda q, a, l: (q[2][1] - l) if not q[2][6] and (q[2][5] or abs(q[2][1] - l) <= abs(q[2][0] - a)) else q[2][0] - a          # s that the recording is behind the timetable here
        def ended(z, q):
            """has the piece of z come to its end when q begins?  (at the full hour, or because the bus goes on in the next piece)"""
            u, v = s.hour(z[0])[z[1]], s.hour(q[0])[q[1]]; return u[0] + u[1] <= max(q[2][0], v[0]) + 5
        best = {(-1, None): (0.0, None, None, None)}          # the chain of stands that fits best together: one bus all the way, always the same bit before or behind the timetable, never backwards
        done = [best]
        for n, (c, L) in enumerate(zip(C, cand)):
            a, l = hms(c['arrives']), hms(c['leaves']); new = {}
            for key, (cost, z, o, _) in done[-1].items(): new[n, None, key] = (cost + 2.6, z, o, key)
            for m, q in enumerate(L):
                w = off(q, a, l); b = None
                for key, (cost, z, o, _) in done[-1].items():
                    same = z is not None and q[2] is z[2] and n in begins          # it stands once: the end of one journey and the beginning of the next
                    if z is not None and q[2][0] < z[2][1] - 1 and not same: continue
                    k = cost + (abs(w) / 60.0 if z is None else min(6.0, abs(w - o) / 12.0) + abs(w) / 300.0 + (0.0 if q[:2] == z[:2] else .2 if ended(z, q) else 9.0)) - .1 * min(5, votes[q[:2]])
                    if b is None or k < b[0]: b = (k, q, w, key)
                if b: new[n, m, None] = b
            keep = sorted(new.items(), key=lambda q: q[1][0])[:40]; done.append(dict(keep))
        chosen = [None] * len(C); key = min(done[-1], key=lambda k: done[-1][k][0])
        for n in range(len(C) - 1, -1, -1):
            chosen[n] = cand[n][key[1]] if key[1] is not None else None; key = done[n + 1][key][3]
        for n, c in enumerate(C):          # not found, but the stops before and behind are: did it stand a little further off, between these two?
            if chosen[n] is not None or n in (0, len(C) - 1): continue
            u = next((chosen[k] for k in range(n - 1, -1, -1) if chosen[k]), None); v = next((chosen[k] for k in range(n + 1, len(C)) if chosen[k]), None); a = hms(c['arrives']); p = P(c['stop']); x, y = p['east'] - 488000, 168000 - p['north']
            L = [(math.hypot(z[2] - x, z[3] - y), h, k, z) for h, k in {q[:2] for q in (u, v) if q} for z in s.stands(h, k) if (not u or z[0] >= u[2][1]) and (not v or z[1] <= v[2][0]) and abs(z[0] - a) < 300]; L = [q for q in L if q[0] < 100]
            if L: q = min(L); chosen[n] = (q[1], q[2], q[3], 0.0)
        out = []
        for c, q in zip(C, chosen):
            a, l = hms(c['arrives']), hms(c['leaves']); p = P(c['stop']); x, y = p['east'] - 488000, 168000 - p['north']
            if q:
                h, k, z, _ = q; t0, m, X, Y = s.hour(h)[k]; d = 0.0; i = z[4]
                while i > 0 and d < AGAIN: d += math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]) / 4.0; i -= 1
                out.append((z[0] if not z[5] else min(a, z[1]), z[1] if not z[6] else max(l, z[0]), t0 + i if d >= AGAIN else None)); continue
            passes = any(min((math.hypot(q[2][i] / 4.0 - x, q[3][i] / 4.0 - y) for i in range(max(0, a - 40 - q[0]), min(q[1], l + 40 - q[0]))), default=99) < 25 and votes[h, k] > 2 for h in {a // 3600, l // 3600} for k, q in enumerate(s.hour(h))); out.append(False if passes else None)
        s.chosen = chosen; return out
    def whole_day(s, JJ, P):
        """JJ: the journeys of one bus, [(leaves, key, rows)] -> {key: (calls, stands, pieces of the recording)}"""
        A = [(key, calls(rows)) for _, key, rows in JJ]; C = [c for _, L in A for c in L]; n = 0; B = set(); out = {}
        for _, L in A: B.add(n); n += len(L)
        T = s.match(C, P, begins=B); X = s.chosen; n = 0
        for key, L in A: out[key] = (L, T[n:n + len(L)], X[n:n + len(L)]); n += len(L)
        return out
def speakers():
    """three loudspeakers in the ceiling of each deck, a sixth, a half and five sixths along it, beside the gangway in turn: kind of bus -> [deck below, deck above], each [[x, y, z] cm in the bus]"""
    R = json.load(open(os.path.join(BENCH, 'aboard', 'bus_rooms.json'), encoding='utf-8')); out = {}
    for k, r in R['rooms'].items():
        D = []
        for deck, (ceil, front) in enumerate(((r['ceil'], r['front']), (r['ceil_up'], r['front_up']))):
            x = [s[0] for s in r['seats'] if s[3] == deck]
            if ceil and x: a, b = min(x) - 40.0, front - 60.0; D.append([[round(a + (b - a) * f), y, round(ceil - 3)] for f, y in ((1 / 6, 45), (1 / 2, -45), (5 / 6, 45))])
        out[k] = D
    out.update({a: out[b] for a, b in R['same'].items()}); return out
def loudness_a(f):
    """mean A-weighted level of the pieces, dB under full scale: the measure of sound2/levels.json"""
    import io, zipfile, numpy as np, soundfile; Z = zipfile.ZipFile(f); L = []
    for n in Z.namelist():
        a, sr = soundfile.read(io.BytesIO(Z.read(n))); X = np.abs(np.fft.rfft(a)) ** 2; F = np.maximum(np.fft.rfftfreq(len(a), 1 / sr), 1.0); A = 12194.0 ** 2 * F ** 4 / ((F ** 2 + 20.6 ** 2) * np.sqrt((F ** 2 + 107.7 ** 2) * (F ** 2 + 737.9 ** 2)) * (F ** 2 + 12194.0 ** 2)) * 1.2589; L.append(10 * np.log10(2 * (X * A ** 2).sum() / len(a) ** 2))
    return round(float(np.mean(L)), 2)
def plan():
    V = json.load(open(os.path.join(HERE, 'voice_bus.json'), encoding='utf-8')); L = list(V['pieces']); idx = {p: i for i, p in enumerate(L)}; sec = [V['pieces'][p][1] for p in L]; P = places(); H = heads('game'); day = Day(); cars = collections.defaultdict(list); N = collections.Counter()
    for key, rows in journeys(DAYS['game']).items(): cars[rows[0]['vehicle']].append((hms(rows[0]['leaves']), key, rows))
    long_ = lambda S: sum(sec[i] for i in S) + GAP * (len(S) - 1); buses = {}; stops = {}; late = []
    for v, JJ in cars.items():
        JJ.sort(key=lambda q: q[0]); W = day.whole_day(JJ, P); E, K = [], []; since = THIRD; busy = -1e9
        for _, key, rows in JJ:
            head = H.get(key) or [key.split()[0], 'Bracknell Bus Station']; C, T, _ = W[key]; Q = []; end = ends_here(rows, head, P)
            known = [n for n, s in enumerate(T) if s]
            for n, (c, s) in enumerate(zip(C, T)):
                a, l = hms(c['arrives']), hms(c['leaves']); inside = known and known[0] < n < known[-1]; N['stands as recorded' if s else 'drives through in the recording' if s is False or inside else 'beyond the recording'] += 1
                if s: Q.append([*s, c]); continue
                if s is False and 0 < n < len(C) - 1 or inside: continue          # it doesn't stop there
                d = 0 if not known else (lambda k: min(T[k][1] - hms(C[k]['leaves']), T[k][0] - hms(C[k]['arrives']), key=abs))(known[0] if n < known[0] else known[-1])          # where the recording has no such bus: the timetable, as much before or behind as at the nearest stop that is known
                Q.append([a + d, l + d, None, c])
            for q0, q1 in zip(Q, Q[1:]):
                if q1[0] < q0[1] + 8: q1[0] = q0[1] + max(15, hms(q1[3]['arrives']) - hms(q0[3]['leaves'])); q1[1] = max(q1[1], q1[0] + 5)          # never there before it has left the last one
            while E and Q and E[-1][0] + long_(E[-1][1:]) > Q[0][1] - 1: E.pop()          # it was late: the new journey begins before the last one is over
            busy = E[-1][0] + long_(E[-1][1:]) if E else -1e9
            for k, (a, l, t200, c) in enumerate(Q):
                if k == len(Q) - 1: break
                g = [idx[WO.number(head[0])]] + [idx[x] for x in goal(C, C.index(c), head, P)]; D = long_(g); long_stand = l - a > 40 or k == 0
                s = max(a + OPEN + 1.2, l - D - 12.0) if long_stand else a + OPEN + 1.2          # at the stand it speaks shortly before it leaves, else as soon as the doors are open
                if since >= THIRD and s + D < l - SHUT + 1.0 and s > busy: E.append([s, *g]); busy = s + D; since = 0; N['number and destination'] += 1
                since += 1; a2, l2, t2, c2 = Q[k + 1]; p2 = P(c2['stop']); last = end and k + 1 == len(Q) - 1; n = [idx[WO.NEXT], idx[p2['name'] + WO.LAST if last else p2['name']]]; D = long_(n); must = a2 + OPEN - BEFORE - SPARE
                if p2['name'] == P(c['stop'])['name'] and a2 - l < 120: continue          # only to another bay
                s = l + AFTER
                if s + D > must: s = must - D
                if s < busy + .5: s = busy + .5
                if s + D > must + .05: late.append((v, key, c['stop'], c2['stop'], l, a2, round(D, 1))); N['no time'] += 1
                E.append([s, *n]); busy = s + D; N['next stop'] += 1; K.append([a2, l2, n[1]]); way = math.dist((P(c['stop'])['east'], P(c['stop'])['north']), (p2['east'], p2['north']))
                t2 = t2 if t2 is not None else a2 - 27
                if way > LONG and t2 > busy + REST and t2 + D <= must: E.append([t2, *n]); busy = t2 + D; N['once more'] += 1
        buses[v] = [[round(e[0], 1), *e[1:]] for e in E]; stops[v] = K
    json.dump(dict(what='made by make_bus_voice.py: what each bus of the recorded Monday says, and when. pieces: [words, seconds]; the sound of piece i is T5_bv_%04d. buses: number of the bus -> [second of the day, piece, piece ...]', gap=GAP, voice=V['voice'], la=loudness_a(os.path.join(HERE, 'voice_bus.zip')), speakers=speakers(), pieces=[[p, s] for p, s in zip(L, sec)], buses=buses), open(os.path.join(HERE, 'bus_voice.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('%d buses, %d sentences: %s; %.0f KB' % (len(buses), sum(len(b) for b in buses.values()), dict(N), os.path.getsize(os.path.join(HERE, 'bus_voice.json')) / 1000)); [print('   too late:', x) for x in late[:20]]
if __name__ == '__main__': {'words': words, 'plan': plan}[sys.argv[1]]()
