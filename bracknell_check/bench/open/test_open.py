"""Checks open_hours.json and open_r1.py:  python3 test_open.py"""
import json, os, re, sys, time, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import open_r1 as OP
J = json.load(open(os.path.join(HERE, 'open_hours.json'), encoding='utf-8')); P = J['places']; D = OP.DAYS; bad = 0
NAMES = [p['name'] for p in json.load(open(os.path.join(HERE, '..', 'satnav', 'places.json'), encoding='utf-8'))]
def check(what, ok, more=''):
    global bad; bad += not ok; print(('ok    ' if ok else 'WRONG ') + what + (': ' + more if more else ''))
# 1. the list itself
used = [n for e in P.values() for n in e['names']]
check('every name is one of places.json, none twice', set(used) <= set(NAMES) and len(used) == len(set(used)), '%d names in %d entries' % (len(used), len(P)))
form = re.compile(r'closed|\d\d:\d\d-\d\d:\d\d( \d\d:\d\d-\d\d:\d\d)?'); odd = []
for n, e in P.items():
    for w in [e[k] for k in ('hours', 'lit') if k in e]:
        if list(w) != list(D) or any(not form.fullmatch(s) for s in w.values()): odd.append(n)
        for s in w.values():
            for a, b in re.findall(r'(\d\d:\d\d)-(\d\d:\d\d)', s):
                if not ('00:00' <= a < '24:00' and '00:00' < b <= '24:00' and int(a[3:]) < 60 and int(b[3:]) < 60): odd.append(n)
    if 'any_of' in e: odd += [n for k in e['any_of'] if k not in P or 'hours' not in P[k]]
    elif not (str(e.get('address', '')).startswith('http') and re.fullmatch(r'2026-12-\d\d', e.get('read', '')) and e.get('how')): odd.append(n)
check('seven days with proper times, a source with its address and the day it was read', not odd, ', '.join(odd))
words = re.compile(r'Tesco|Sainsbury|Waitrose|Morrisons|Lidl|Aldi|M&S|Spar,|Co-op|Shell|BP,|Esso|petrol|shops|Square|Centre$|Golden Retriever|Manor(,|$)|Bull,|Market Inn|Red Lion|Boot,|pub |Plough|Stag|White Horse|Horse and Groom|Green Man|Downshire Arms|Woodcutters|Crown Wood$|Victoria|Newbury|medical centre|library|Look Out(,|$)|South Hill Park$|Leisure|Coral|health club|splash|pavilion|ski|Hotel|Lexicon|hub$')
print('      shops, pubs and the like in places.json without an entry:', [n for n in NAMES if words.search(n) and n not in used] or 'none')
# 2. minute by minute against a plain reading of the list, day by day
def plain(n, day, m, before=0, after=0, keys=('hours',)):
    e = P[n]
    for x in [P[k] for k in e.get('any_of', ())] or [e]:
        for w in [x[k] for k in keys if k in x]:
            for back in (-1, 0, 1):          # yesterday's evening, today, tomorrow's morning
                s = w[D[(day + back) % 7]]
                for p in [] if s == 'closed' else s.split():
                    a, b = [int(q[:2]) * 60 + int(q[3:]) for q in p.split('-')]; b += 1440 * (b <= a)
                    if a - before <= m - 1440 * back < b + after: return True
    return False
t = time.time(); wrong = []; n_ = 0
for n in P:
    for day in range(7):
        for m in range(1440):
            n_ += 2
            if OP.is_open(n, day, m * 60 + 30) != plain(n, day, m): wrong.append((n, day, m, 'open'))
            if OP.lights(n, day, m * 60 + 30) != plain(n, day, m, 30, 45, ('hours', 'lit')): wrong.append((n, day, m, 'lit'))
check('every minute of the week, %d questions' % n_, not wrong, str(wrong[:5]) if wrong else 'the same as the plain reading (%.0f s)' % (time.time() - t))
# 3. by hand: after midnight, round the end of the week, round the clock, lunch, unknown
H = lambda s: sum(int(x) * k for x, k in zip(s.split(':'), (3600, 60, 1)))
for n, d, s, o, l in (('The Old Manor', 4, '23:30', True, True), ('The Old Manor', 5, '00:30', True, True), ('The Old Manor', 5, '00:59:59', True, True), ('The Old Manor', 5, '01:00', False, True), ('The Old Manor', 5, '01:44:59', False, True), ('The Old Manor', 5, '01:45', False, False), ('The Old Manor', 5, '07:29:59', False, False), ('The Old Manor', 5, '07:30', False, True), ('The Old Manor', 5, '08:00', True, True),
        ('The Old Manor, the lounge', 0, '00:30', False, True), ('The Old Manor', 0, '00:44:59', False, True), ('The Old Manor', 0, '00:45', False, False), ('The Market Inn', 6, '00:59', True, True), ('The Market Inn', 0, '00:59', False, False), ('Esso, Binfield Road', 0, '00:10', False, True), ('Esso, Binfield Road', 0, '04:31', False, True), ('Esso, Binfield Road', 0, '04:29', False, False), ('BP, Wokingham Road', 6, '23:59:59', True, True), ('BP, Wokingham Road', 0, '00:00', True, True),
        ('Whitegrove, library and youth centre', 0, '13:30', False, True), ('Whitegrove, library and youth centre', 6, '12:00', False, True), ('Whitegrove, library and youth centre', 0, '20:44', False, True), ('Whitegrove, library and youth centre', 0, '20:46', False, False), ("The Jack o'Newbury", 0, '20:00', False, False), ('The Downshire Arms, Downshire Way', 5, '20:00', False, False), ('Great Hollands Square', 0, '20:30', True, True), ('Great Hollands Square, Morrisons Daily', 0, '20:30', False, True), ('Garth Hill College', 0, '10:00', None, None), ('nowhere', 0, '10:00', None, None)):
    a = OP.is_open(n, d, H(s)), OP.lights(n, d, H(s))
    if a != (o, l): check('%s, %s %s' % (n, D[d], s), False, '%s instead of %s' % (a, (o, l)))
check('30 cases by hand', bad == 0)
R = random.Random(1); check('over midnight and back', all(OP.is_open(n, d, s) == OP.is_open(n, (d + 1) % 7, s - 86400) == OP.is_open(n, (d - 2) % 7, s + 2 * 86400) for n, d, s in ((R.choice(list(P)), R.randrange(7), R.randrange(86400)) for _ in range(20000))))
# 4. what it costs
OP.O.clear(); t = time.perf_counter(); OP.is_open('Waitrose', 0, 0); a = time.perf_counter() - t; Q = [(R.choice(used), R.randrange(7), R.uniform(0, 86400)) for _ in range(100000)]; t = time.perf_counter()
for q in Q: OP.lights(*q)
print('      the first question with reading the list %.1f ms, every other one %.2f microseconds' % (a * 1e3, (time.perf_counter() - t) * 10))
print('OK' if not bad else '%d WRONG' % bad)
