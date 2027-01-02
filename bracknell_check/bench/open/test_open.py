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
t = time.time(); wrong = []; n_ = 0; NIGHT = J['night']
check('every kind of place has a number for the night', {e['kind'] for e in P.values()} <= set(NIGHT) and all(0 <= v <= 1 for k, v in NIGHT.items() if k != 'what'))
for n in P:
    shut = 0.0 if not any('-' in h for k in (P[n].get('any_of') or [n]) for h in P[k].get('hours', {}).values()) else NIGHT[P[n]['kind']]          # for good
    for day in range(7):
        for m in range(1440):
            n_ += 3
            if OP.is_open(n, day, m * 60 + 30) != plain(n, day, m): wrong.append((n, day, m, 'open'))
            g = 1.0 if plain(n, day, m, 30, 45, ('hours', 'lit')) else shut
            if OP.glow(n, day, m * 60 + 30) != g: wrong.append((n, day, m, 'glow'))
            if OP.lights(n, day, m * 60 + 30) != (g >= .5): wrong.append((n, day, m, 'lit'))
check('every minute of the week, %d questions' % n_, not wrong, str(wrong[:5]) if wrong else 'the same as the plain reading (%.0f s)' % (time.time() - t))
# 3. by hand: after midnight, round the end of the week, round the clock, lunch, unknown
H = lambda s: sum(int(x) * k for x, k in zip(s.split(':'), (3600, 60, 1)))
for n, d, s, o, l in (('The Old Manor', 4, '23:30', True, True), ('The Old Manor', 5, '00:30', True, True), ('The Old Manor', 5, '00:59:59', True, True), ('The Old Manor', 5, '01:00', False, True), ('The Old Manor', 5, '01:44:59', False, True), ('The Old Manor', 5, '01:45', False, False), ('The Old Manor', 5, '07:29:59', False, False), ('The Old Manor', 5, '07:30', False, True), ('The Old Manor', 5, '08:00', True, True),
        ('The Old Manor, the lounge', 0, '00:30', False, True), ('The Old Manor', 0, '00:44:59', False, True), ('The Old Manor', 0, '00:45', False, False), ('The Market Inn', 6, '00:59', True, True), ('The Market Inn', 0, '00:59', False, False), ('Esso, Binfield Road', 0, '00:10', False, True), ('Esso, Binfield Road', 0, '04:31', False, True), ('Esso, Binfield Road', 0, '04:29', False, True), ('BP, Wokingham Road', 6, '23:59:59', True, True), ('BP, Wokingham Road', 0, '00:00', True, True),
        ('Whitegrove, library and youth centre', 0, '13:30', False, True), ('Whitegrove, library and youth centre', 6, '12:00', False, True), ('Whitegrove, library and youth centre', 0, '20:44', False, True), ('Whitegrove, library and youth centre', 0, '20:46', False, False), ("The Jack o'Newbury", 0, '20:00', False, False), ('The Downshire Arms, Downshire Way', 5, '20:00', False, False), ('Great Hollands Square', 0, '20:30', True, True), ('Great Hollands Square, Morrisons Daily', 0, '20:30', False, True), ('Great Hollands Square, Morrisons Daily', 0, '03:00', False, True), ("Sainsbury's", 6, '23:30', False, True), ('The Lexicon', 0, '23:45', False, True), ('The library, Town Square', 0, '21:00', False, False), ('Garth Hill College', 0, '10:00', None, None), ('nowhere', 0, '10:00', None, None)):
    a = OP.is_open(n, d, H(s)), OP.lights(n, d, H(s))
    if a != (o, l): check('%s, %s %s' % (n, D[d], s), False, '%s instead of %s' % (a, (o, l)))
check('34 cases by hand', bad == 0)
R = random.Random(1); check('over midnight and back', all(OP.is_open(n, d, s) == OP.is_open(n, (d + 1) % 7, s - 86400) == OP.is_open(n, (d - 2) % 7, s + 2 * 86400) for n, d, s in ((R.choice(list(P)), R.randrange(7), R.randrange(86400)) for _ in range(20000))))
# 4. the lamps inside The Lexicon's shops, with a stand-in for sky_r1: 320 lamps, four to a room, some hours of a Monday second by second
class V:
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
class Lamp:
    def __init__(s, x, y, z): s.p = V(x, y, z); s.i = 0.0; s.gone = False; s.seen = 0.0
    def get_world_location(s):
        if s.gone: raise RuntimeError('unloaded')
        return s.p
    def set_intensity(s, v):
        if s.gone: raise RuntimeError('unloaded')
        s.i = v
class SKY:
    S = dict(shops=None); there = []; anew = 0
    @staticmethod
    def _shops(w, again=False):
        S = SKY.S
        if again or S.get('shops') is None: S['shops'] = [(l, .75 if k % 2 else .38) for k, l in enumerate(SKY.there) if not l.gone]; SKY.anew += 1
        try:
            for c, q in S['shops']: c.set_intensity(4.8 * q)
        except Exception: S['shops'] = None
def room(l): return int(l.p.x // OP.ROOM), int(l.p.y // OP.ROOM), int(l.p.z // 400)
R = random.Random(7); ROOMS = [(a * 1100.0 + 550.0, b * 1100.0 + 550.0, c) for a in range(-100, -90) for b in range(-142, -138) for c in (7800.0, 8300.0)]; SKY.there = [Lamp(x + dx, y + dy, z) for x, y, z in ROOMS for dx, dy in ((-200, -200), (200, -200), (-200, 200), (200, 200))]
def hour(h0, h1, step=1 / 3):          # the game: a picture every 'step' s, a new list every 3 s
    t = h0 * 3600; last = -9; jumps = 0; was = [l.i for l in SKY.there]
    while t < h1 * 3600:
        if t - last > 3: last = t; SKY._shops(None, True)
        OP.shop_lamps(SKY, 0, t); now = [l.i for l in SKY.there]; jumps += sum(a != b for a, b in zip(was, now)); was = now; t += step
    return jumps, now
full = [4.8 * (.75 if k % 2 else .38) for k in range(len(SKY.there))]; share = lambda I: [round(i / f, 2) for i, f in zip(I, full)]
j, I = hour(14.0, 14.02); check('14:00, open: every lamp as it was', share(I) == [1.0] * len(I) and j == len(I), '%d lamps' % len(I))
j, I = hour(18.0, 18.24); check('18:00 to 18:14, just shut: still all', share(I) == [1.0] * len(I) and j == 0)
j, I = hour(18.24, 19.25); N = share(I); check('18:14 to 19:15: room after room goes dark or is turned down, each lamp once', j == sum(n < 1 for n in N), '%d of %d lamps, one change each' % (j, len(N)))
by = {}; [by.setdefault(room(l), set()).add(n) for l, n in zip(SKY.there, N)]; c = {k: sum(v == {k} for v in by.values()) for k in (1.0, .33, 0.0)}
check('20:20: whole rooms, most of them lit', all(len(v) == 1 for v in by.values()) and sum(c.values()) == len(by) and c[1.0] > .45 * len(by) and c[0.0] < .28 * len(by), '%d rooms: %d fully lit, %d at a third, %d dark' % (len(by), c[1.0], c[.33], c[0.0]))
j, I = hour(23.5, 24.5); check('through midnight nothing changes', j == 0 and share(I) == N)
j, I = hour(7.5, 9.1); check('7:30 to 9:06: they all come back before the shops open, each once', share(I) == [1.0] * len(I) and j == sum(n < 1 for n in N))
hour(22.0, 22.01); t0 = time.perf_counter(); [OP.shop_lamps(SKY, 0, 22 * 3600 + 40 + k * .001) for k in range(20000)]; a = (time.perf_counter() - t0) / 20000 * 1e3; t0 = time.perf_counter(); [(SKY._shops(None, True), OP.shop_lamps(SKY, 0, 22 * 3600 + 41)) for _ in range(50)]; b = (time.perf_counter() - t0) / 50 * 1e3
for l in SKY.there[:12]: l.gone = True          # he walks on, twelve lamps are unloaded
OP.shop_lamps(SKY, 0, 22 * 3600 + 120); SKY._shops(None, True); OP.shop_lamps(SKY, 0, 22 * 3600 + 123); J_ = share([l.i for l in SKY.there])
check('lamps that are unloaded: no fault, the others keep their share', J_[12:] == N[12:] and OP.R['off'] == 0)
old = SKY.there; SKY.there = [Lamp(l.p.x, l.p.y, l.p.z) for l in old]; [setattr(l, 'gone', True) for l in old]; SKY.S['shops'] = None          # Play is pressed again: new lamps, and sky_r1 begins without a list
j, I = hour(14.0, 14.01); two = share(I); j, I = hour(22.2, 22.21); check('a second Play: the new lamps all lit at 14:00, and shared out at 22:12 as in the first', two == [1.0] * len(I) and share(I) == N and OP.R['off'] == 0)
B = [room(l) for l in SKY.there]; rnd = [OP._chance(a * 1100.0 + 1, b * 1100.0 + 1, 7800.0, 1) for a in range(-130, -60) for b in range(-170, -100)]; check('over 4,900 rooms: as many dark and dim ones as they should be', abs(sum(r < OP.DARK for r in rnd) / 4900 - OP.DARK) < .02 and abs(sum(r < OP.DIM for r in rnd) / 4900 - OP.DIM) < .02, '%.1f %% dark, %.1f %% at a third' % (sum(r < OP.DARK for r in rnd) / 49, sum(OP.DARK <= r < OP.DIM for r in rnd) / 49))
print('      a picture %.4f ms, with a new list of 320 lamps (every 3 s, only while the shops are shut) %.2f ms in Python here' % (a, b))
# 5. what it costs
OP.O.clear(); t = time.perf_counter(); OP.is_open('Waitrose', 0, 0); a = time.perf_counter() - t; Q = [(R.choice(used), R.randrange(7), R.uniform(0, 86400)) for _ in range(100000)]; t = time.perf_counter()
for q in Q: OP.lights(*q)
print('      the first question with reading the list %.1f ms, every other one %.2f microseconds' % (a * 1e3, (time.perf_counter() - t) * 10))
print('OK' if not bad else '%d WRONG' % bad)
