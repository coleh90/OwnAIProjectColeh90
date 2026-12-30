"""Where to?     The list of places behind the Tab key tells the sat-nav in the car where to go (job 23).     Claude, 30 December 2026, for Project Bracknell
In a car Tab opens the same list as on foot, headed "WHERE TO?".  A number, or letters and Enter, and the screen in the dashboard guides him there; nobody jumps.  While it guides, the first line is "Stop guiding".
While the list is open in the car its keys belong to the list: the car rolls on without throttle, and the mouse and a gamepad work as before.  Who gets out meanwhile finds it closed.  On foot nothing changes at all.
Many places lie away from the road.  car_stops.json (made by car_stops.py) has for each the spot where a car may stop; at the end nav_r3 says on which side of it the place lies.
From outside the car the screen isn't seen: the next turn then stands in a line at the top, and the voice goes on (drive_r1 asks the sat-nav for nothing in that view).
In walk_r7, after the lines that import drive_r1 and places_r1:          import choose_r1; choose_r1.wrap(PLACES, CAR)
places_r1.py and drive_r1.py stay as they are; wrap() puts its own functions in front of theirs.  If one of these fails, the old ones come back and one warning is written."""
import json, math, os
import unreal
import nav_r3 as NAV
HERE = os.path.dirname(os.path.abspath(__file__)); FAR, MOVED, NEAR = 80.0, 40.0, 300.0          # m: from so far on the walk from the car is told; a place that has been moved so far since car_stops.json was made gets a new spot; how far that is looked for
C = globals().get('C') or dict(mine=False, hint=False, told=0, line=0.0, off=False, game=0.0)          # mine: the list was opened in the car
STOP = dict(name='Stop guiding'); OLD = {}
IN = {'car park': 'in the car park', 'petrol station': 'at the petrol station', 'service road': 'on the service road', 'road': 'on the road'}
try:
    with open(os.path.join(HERE, 'car_stops.json'), encoding='utf-8') as _f: STOPS = json.load(_f)['stops']
except Exception as e: STOPS = {}; unreal.log_warning('no spots for cars, the nearest roads will do: %r' % e)

# ---------------------------------------------------------------- where the car stops
def _en(x, y): return 488000.0 + x / 100.0, 168000.0 - y / 100.0          # Unreal cm -> metres east and north
def spot(r):
    """where a car may stop for this place: (east, north, metres on foot, the road)"""
    at = _en(r['at'][0], r['at'][1]); q = STOPS.get(r['name'])
    if q and math.dist(at, q[4:6]) < MOVED: return q[:4]
    return _nearest(*at) or (*at, 0.0, '')
def _nearest(e, n):
    """for a place that isn't in the file: the nearest piece of road that is slow enough and no roundabout (car_stops.py knows more: junctions, bus stops, what is private)"""
    RT = NAV.RT; nav = RT._nav if NAV.warm() else None; best = None
    if nav is None: return None
    x, y = e * 100, n * 100; seen = set(); far = NEAR * 100
    for gx in range(int((x - far) // 10000), int((x + far) // 10000) + 1):
        for gy in range(int((y - far) // 10000), int((y + far) // 10000) + 1):
            for d, i in nav.grid.get((gx, gy), ()):
                if (d, i) in seen or not (nav.ok[2 * d] | nav.ok[2 * d + 1]) & RT.DST_OK or nav.e_flags[d] & RT.F_RING or nav.e_len[d] / max(nav.e_time[d], .01) > 39.5 * RT.MPH: continue
                seen.add((d, i)); ax, ay = nav.px[i], nav.py[i]; dx, dy = nav.px[i + 1] - ax, nav.py[i + 1] - ay; k = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); m = math.hypot(x - ax - k * dx, y - ay - k * dy) / 100 + (60.0 if nav.e_flags[d] & RT.F_PRIVATE else 0.0)
                if best is None or m < best[0]: best = (m, (ax + k * dx) / 100, (ay + k * dy) / 100, nav.names[nav.e_name[d]])
    return best and (best[1], best[2], best[0] * 1.3, best[3] or 'road')
def itself(r):
    """where the place itself lies: the middle of what the list calls so, else 15 m before the eyes of who jumps there"""
    s = r.get('spot'); x, y, yaw = r['at'][0], r['at'][1], math.radians(r['at'][3] if len(r['at']) > 3 else 0.0)
    return _en(s[0], s[1]) if s else _en(x + 1500.0 * math.cos(yaw), y + 1500.0 * math.sin(yaw))

# ---------------------------------------------------------------- in front of places_r1
def wrap(PL, CAR):
    """PL: places_r1, CAR: drive_r1.  Once is enough; twice does no harm"""
    if getattr(PL.tick, 'choose', False): return
    OLD.update(tick=PL.tick, draw=PL._draw, go=PL._go); S = PL.S; CAR.NAV = NAV; NAV.warm(); C.update(mine=False, hint=False, off=False)
    def give_up(w, pc, e):
        unreal.log_warning('no more choosing in the car: %r' % e); C.update(mine=False, off=True)          # from now on the three functions below only pass on
        try: S['open'] and PL._close(w, pc)
        except Exception: S.update(open=False, lock=False)
    def draw():
        OLD['draw']()
        if not C['mine']: return
        d = NAV.guiding()
        if S['find'] or S['group'] is not None or not d: S['text'] = 'WHERE TO?      ' + S['text'].replace('PLACES      ', '', 1); return
        L, n = PL._page([('go', STOP)] + [('open', i) for i, (g, A) in enumerate(S['groups']) if A]); S['rows'] = L          # one line more than places_r1 has: pages of its own
        S['text'] = '\n'.join(['WHERE TO?      press a number, or type the beginning of a name' + ('      page %d of %d' % (S['page'] + 1, n) if n > 1 else '')] + ['%d   %s' % (i + 1, 'Stop guiding   (%s)' % d[0] if r is STOP else '%s   (%d)' % (S['groups'][r][0], len(S['groups'][r][1]))) for i, (what, r) in enumerate(L)] + [('0  more      ' if n > 1 else '') + 'Tab  close'])
    def go(w, pc, p, r, G):
        if not C['mine']: return OLD['go'](w, pc, p, r, G)
        PL._close(w, pc); C.update(mine=False, told=0)
        if r is STOP: NAV.stop(); PL._say(w, 'Guiding stopped', 3.0); return
        e, n, walk, road = spot(r)
        if not NAV.go_to(r['name'], e, n, itself(r)): PL._say(w, 'No way there by car: ' + r['name'], 5.0); return
        PL._say(w, 'Guiding to %s' % r['name'] + ('     you stop %s, from there it is %d min on foot' % (IN.get(road, 'in ' + road), max(1, round(walk / 81.0))) if walk > FAR else ''), 7.0)
    def line():
        """the next turn in words, for him who sees his car from outside"""
        d, r, t = NAV.G['dest'], NAV.G['route'], NAV.G['top']
        if d is None or r is None: return 'Finding the way to %s' % d[0] if d else ''
        left = max(0.0, r['metres'] - NAV.G['along']); t = t or r['turns'][-1]; m = max(0.0, t['at'] - NAV.G['along']); end = '      %s to go' % NAV.far(left)
        if t['kind'] == 'arrive': return '%s: %s%s' % (NAV.far(left), d[0], ', on the ' + r['side'] if r.get('side') else '')
        return ('' if m < 5.0 else NAV.far(m) + ': ') + ' '.join(NAV.VO.phrase(t)) + end
    def tick(w, pc, p, dt, new, G):
        if C['off']: return OLD['tick'](w, pc, p, dt, new, G)
        try:
            c = CAR.S.get('car'); t = unreal.GameplayStatics.get_time_seconds(w)
            if t < C['game'] - .5: C.update(mine=False, hint=False, told=0)          # a new game
            C['game'] = t
            if c is None:
                if C['mine']: C['mine'] = False; S['open'] and PL._close(w, pc)          # he has got out, the list was still open
            else:
                if not C['hint'] and S['places'] and not S['off']: C['hint'] = True; PL._say(w, 'Tab: where to?  The sat-nav shows the way', 6.0)
                if not S['open'] and not S['off'] and S['places'] and any(k not in S['down'] and pc.is_input_key_down(PL._key(k)) for k in ('Tab', 'Enter')) and not any(pc.is_input_key_down(PL._key(k)) for k in ('LeftAlt', 'RightAlt', 'LeftControl', 'RightControl')):
                    C['mine'] = True; S['down'] = {k for k in PL.TYPED if pc.is_input_key_down(PL._key(k))}; PL._open(w, pc); S.update(said=0.0, shown=S['text']); PL._put(w, S['text']); return set()
                if NAV.G['none'] > 0.0 and not C['told']: C['told'] = 1; PL._say(w, 'No way there by car', 5.0)
                if NAV.G['dest'] is not None and (CAR.S.get('view') or not c.get('scr')):          # nobody asks the sat-nav in this view
                    NAV.tick(w, None, c['x'], c['y'], c['yaw'], c['v'], dt); C['line'] -= dt
                    if C['line'] <= 0.0 and not S['open']: C['line'] = .3; PL._say(w, line(), .8, 'walknav')
        except Exception as e: give_up(w, pc, e)
        return OLD['tick'](w, pc, p, dt, new, G)
    tick.__dict__.update(OLD['tick'].__dict__); tick.choose = True; PL.tick, PL._draw, PL._go = tick, draw, go
