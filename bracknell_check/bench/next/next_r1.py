"""No more long waits: on a platform or at a bus stop Q says what comes next, and Q once more moves the clock to just before it.     Claude, 30 December 2026, for Project Bracknell (job 24)
Q          "Next train: Reading, platform 2, 14:32, in 12 minutes.   Q again skips the wait"
Q again    within 6 s: buses, trains, cars and the light go to 40 s before the train stands at the platform, or 25 s before the bus is at the stop.  Never back, never more than 90 minutes on; nothing if nothing comes.
Only on foot: in the air Q is the key for "down", and while the list of places is open it is a letter.
In walk_r7, after the lines that import places_r1:          import next_r1; next_r1.wrap(PLACES)
Needs next_times.json beside it (made by make_next.py from the boards' trains, the trains' own file and times_at_stops.csv.gz).  walk_r7's own clock() moves buses and trains; what else has to be told stands in _skip().  Nothing in the project or the map is changed."""
import json, math, os, sys
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); DAY = 86400.0
AT_STOP, WIDE, LOW, HIGH = 800.0, 900.0, 150.0, 420.0          # cm: so near a stop; so far from the middle of the track the platform reaches; so high over the rails the eye is of who stands on it (its floor is 92 cm up)
BEFORE = dict(train=40.0, bus=25.0); AGAIN, MOST, HINT = 6.0, 5400.0, 5.0          # s: how long before it he arrives; how long the second Q counts; the longest skip; he has stood there so long: the hint
S = globals().get('S') or dict(data=None, down=True, left=0.0, what=None, hint=False, stood=0.0, look=0.0, game=0.0, off=False)
KEY = []

# ---------------------------------------------------------------- what comes
def load():
    if S['data'] is None:
        with open(os.path.join(HERE, 'next_times.json'), encoding='utf-8') as f: D = json.load(f)
        D['at'] = {(p['station'], p['side']): p for p in D['platforms']}; D['stop'] = {s['name']: s for s in D['stops']}; G = D['grid'] = {}
        for s in D['stops']: G.setdefault((int(s['at'][0] // 5000), int(s['at'][1] // 5000)), []).append(s)
        S['data'] = D
    return S['data']
def _next(L, now):
    """the first of L (come, leave, ...) that hasn't left yet at second 'now' of the day, and in how many seconds it comes (below 0: it stands there).  The day begins again after midnight, as in the game"""
    best = None
    for q in L:
        w = (q[1] - now) % DAY
        if best is None or w < best[0]: best = (w, q)
    return best and (best[1], best[0] - (best[1][1] - best[1][0]))
def next_train(station, side, now):
    """station and side as in boards7_*.json (and 'crowthorne', 'east' or 'west'), now in seconds after midnight -> dict(kind, to, plat, comes, leaves, wait) or None"""
    p = load()['at'].get((station, side)); r = p and _next(p['trains'], now)
    return r and dict(kind='train', name=p['name'], to=r[0][2], plat=p['plat'], comes=r[0][0] % DAY, leaves=r[0][1] % DAY, wait=r[1])
def next_bus(stop, now):
    """stop: a name of times_at_stops.csv.gz -> dict(kind, route, to, comes, leaves, wait) or None.  Only buses that stop there"""
    D = load(); s = D['stop'].get(stop); r = s and _next(s['buses'], now)
    return r and dict(kind='bus', name=s['name'], route=r[0][2], to=D['dests'][r[0][3]], comes=r[0][0] % DAY, leaves=r[0][1] % DAY, wait=r[1])

# ---------------------------------------------------------------- where he stands
def platform(x, y, z):
    """(station, side) of the platform the eye at x, y, z (Unreal cm) is on, else None"""
    for p in load()['platforms']:
        L = p['line']; m = L[len(L) // 2]
        if abs(m[0] - x) > 20000.0 or abs(m[1] - y) > 20000.0: continue
        best = None
        for i, (a, b) in enumerate(zip(L, L[1:]), 1):
            dx, dy = b[0] - a[0], b[1] - a[1]; k = ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)
            if not (0.0 if i == 1 else -.1) <= k <= (1.0 if i == len(L) - 1 else 1.1): continue          # .1: on the outside of a bend there is a gap between two pieces
            left = ((x - a[0]) * dy - (y - a[1]) * dx) / math.hypot(dx, dy)          # y goes south: so the left of the way the train goes is above 0
            if best is None or abs(left) < abs(best[0]): best = (left, a[2] + (b[2] - a[2]) * k)
        if best and 80.0 < best[0] < WIDE and LOW < z - best[1] < HIGH: return p['station'], p['side']
    return None
def stops(x, y):
    """the stops within 8 m, the nearest first"""
    G = load()['grid']; i, j = int(x // 5000), int(y // 5000); L = [(math.hypot(s['at'][0] - x, s['at'][1] - y), s['name']) for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1) for s in G.get((a, b), ())]
    return [n for d, n in sorted(L) if d <= AT_STOP]
def here(x, y, z, now):
    """what comes next where he stands; None if he is neither on a platform nor at a stop"""
    p = platform(x, y, z)
    if p: return next_train(*p, now)
    L = [next_bus(n, now) for n in stops(x, y)]; return next((q for q in L if q['wait'] - BEFORE['bus'] <= MOST), L[0] if L else None)          # two stops side by side: the nearer one, if a bus still comes there

# ---------------------------------------------------------------- the game
def _hm(t): return '%02d:%02d' % (t // 3600 % 24, t // 60 % 60)
def _say(w, s, secs): unreal.SystemLibrary.print_string(w, s, True, False, unreal.LinearColor(1.0, .95, .75, 1.0), secs, 'walknext')
def words(q, skip):
    """the line on the screen"""
    m = round(q['wait'] / 60.0); when = 'it is here' if q['wait'] <= 0.0 else 'in less than a minute' if m < 1 else 'in a minute' if m == 1 else 'in %d minutes' % m if m < 100 else 'in %d hours' % round(q['wait'] / 3600.0)
    who = 'Next train: %s, platform %d' % (q['to'], q['plat']) if q['kind'] == 'train' else 'Next bus: %s to %s' % (q['route'], q['to'])
    return '%s, %s, %s' % (who, _hm(q['leaves']), when) + ('.   Q again skips the wait' if skip else '')
def _target(q, now):
    """the second to go to, or None: it comes too soon, or not within an hour and a half"""
    d = q['wait'] - BEFORE[q['kind']]; return now + d if 1.0 < d <= MOST else None
def _players(G):
    """the hours each of the moving players has: {label: {5, 6, ..}}"""
    L = {}
    for n, f in (G.get('RUNS') or {}).items():
        try:
            with open(f, encoding='utf-8') as h: L[n] = {int(k) for k in json.load(h)['hours']}
        except Exception: pass          # this one is not in the map
    return L
def _hour(H, t):
    """the hour of the player's own list for second t: after midnight the buses go on with 24, the trains begin with 0"""
    h = int(t // 3600) % 24; return h + 24 if h + 24 in H else h if h in H else None
def _can(G, q, t):
    """do the buses' player, whose time everything follows, and the train's own have this hour?"""
    P = _players(G); mine = ['Live buses player'] + ([] if q['kind'] == 'bus' else ['Live trains player Crowthorne' if q['name'] == 'Crowthorne' else 'Live trains player']); return all(_hour(P.get(n, ()), t) is not None for n in mine)
def _light(SKY, hour):
    """what the sky should be at this hour.  The game begins with the light as it was built, which is not that of two o'clock: in the two hours after it the difference fades, or the first skip would throw the shadows round"""
    def at(h): e, a = SKY.sun(h); p, y = SKY.shine(e, a); s, k, b = SKY.keyed(e); return dict(pitch=p, yaw=y, sun=s, sky=k, bias=b, h=e)
    q = at(hour); i = SKY.S['i']; f = 1.0 - abs(hour - 14.0) / 2.0
    if SKY.TIMES[i][1] is not None or f <= 0.0: return q
    W, o = SKY._look(SKY.S['a'], i), at(14.0); return {n: q[n] + (SKY._turn(o[n], W[n]) if n in ('pitch', 'yaw') else W[n] - o[n]) * f for n in q}
def _skip(w, G, t):
    """the whole game to second t of the day"""
    for h in sorted({_hour(H, t) for H in _players(G).values()} - {None}, reverse=True): G['clock'](w, h + t % 3600.0 / 3600.0)          # buses and trains, the older trains too
    hour = t / 3600.0 % 24.0; T, CW, SKY = G.get('TRAFFIC'), G.get('CW'), G.get('SKY')
    if CW: CW.S['hour'] = hour          # walk_r7 asks here first which hour the cars keep
    if SKY and SKY.S.get('now') and G['S'].get('sky'): SKY.S.update(goal=_light(SKY, hour), t=0.0, quick=False); SKY.S['from'] = dict(SKY.S['now'])          # the sun stands still between two presses of T: now it moves on
    R = sys.modules.get('sound_r2')
    if R:          # it looks at the clock once a second only; what is left of an announcement belongs to the old time
        for v in R.S.get('pav') or (): v['c'] and R._end(v['c'])
        R.S.update(clk=None, ask=0.0, paq=[], pav=[])
    if T and T.S.get('veh'):          # the cars: the recording of that time, at the second that goes with the buses
        lab = T.label_for(hour); T._clear(); L = sys.modules.get('lights_r1'); D = L and L.load(lab)
        if lab != T.S['label']: T.load(lab)
        a = int(lab[:2]) * 3600 + int(lab[2:]) * 60 + (8 if lab == '1127' else 0); T.S['t'] = (t - a) % (D['T'] if D else T.S['veh']['T'])
        if D: L.S['step'] = dict(label=lab, wait=.5, now=None, behind=None)          # job 30's in_step looks again when the buses are there
def _free(G):
    """on foot, on the ground, and the picture is there"""
    R, C, T, A = (G.get(k) for k in ('RIDE', 'CAR', 'TOUR', 'ARRIVE')); return bool(R) and R.S.get('bus') is None and not (C and C.S.get('car')) and not (T and T.S.get('on')) and not (A and A.busy()) and not G['S'].get('fly') and G['S'].get('clk') is None
def tick(w, pc, p, dt, G, typing=False):
    """once a picture; G: walk_r7's own names; typing: the keys belong to the list of places"""
    if not KEY: k = unreal.Key(); k.set_editor_property('key_name', 'Q'); KEY.append(k)
    down = bool(pc.is_input_key_down(KEY[0])); hit = down and not S['down']; S['down'] = down; S['left'] -= dt; S['look'] -= dt
    if not hit and S['look'] > 0.0: return
    S['look'] = .5; g = unreal.GameplayStatics.get_time_seconds(w)
    if g < S['game'] - .5: S.update(hint=False, stood=0.0, what=None, left=0.0)          # a new game
    S['game'] = g
    if not hit and S['hint']: return
    if typing or not _free(G): S['stood'] = 0.0; return
    a = p.get_actor_location()
    if not hit:          # who has stood there for a while and still waits is told of the key, once a game
        S['stood'] = S['stood'] + .5 if platform(a.x, a.y, a.z) or stops(a.x, a.y) else 0.0
        if S['stood'] >= HINT: S['hint'] = True; _say(w, 'Q: what comes next, and no waiting for it', 6.0)
        return
    now = G['RIDE']._clock(w)
    if now is None: return          # nothing moves in this map
    if S['left'] > 0.0 and S['what']:          # the second Q
        t = S['what']['comes'] - BEFORE[S['what']['kind']]; d = (t - now) % DAY; S['left'] = 0.0
        if 1.0 < d <= MOST: _skip(w, G, now + d); _say(w, '%s      %s' % (_hm(now + d), 'the train is coming' if S['what']['kind'] == 'train' else 'the bus is coming'), 5.0)
        return
    q = here(a.x, a.y, a.z, now)
    if q is None: return
    S['hint'] = True; t = _target(q, now); ok = t is not None and _can(G, q, t); S.update(what=q if ok else None, left=AGAIN if ok else 0.0); _say(w, words(q, ok), AGAIN if ok else 5.0)
def wrap(PL):
    """PL: places_r1, whose tick() walk_r7 calls in every picture with its own names.  Once is enough; twice does no harm"""
    if getattr(PL.tick, 'skips', False): return
    load(); old, lines = PL.tick, PL.lines
    def both(w, pc, p, dt, new, G):
        r = old(w, pc, p, dt, new, G)
        if not S['off']:
            try: tick(w, pc, p, dt, G, bool(PL.S.get('open')))
            except Exception as e: S['off'] = True; unreal.log_warning('no skipping of waits: %r' % e)
        return r
    both.__dict__.update(old.__dict__); both.skips = True; PL.tick = both; PL.lines = lambda: lines() + ([] if S['off'] else ['Q  on a platform or at a bus stop: what comes next   (Q again: no waiting for it)'])
