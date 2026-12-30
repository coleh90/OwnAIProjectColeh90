"""Walking about in a bus, third version.     Claude, 30 December 2026, for Project Bracknell.   (after aboard_r1, which does the same for trains)
The rooms are the true ones now (job 22): bus_rooms.json, worked out by sizes.py from the bodies' own numbers: two steps up to the high floor in the back, wheel boxes, raised places, the cab, the wheelchair's bay, every seat, and
two kinds of stairs: rising to the front (lion, flight), and three steps to the side on to the box over the wheel, then up to the back (redd, plaind).  Under a low ceiling and the hanging next-stop screen one ducks.
In a bus he no longer only gets a seat: W A S D gets up and walks along the gangway and on the stairs, V or E sits down on the nearest seat he looks at (V once more on a gangway seat: over to the window; E or walking: up again), and
he gets off by walking out through the door, but only while the bus stands.  B and V of ride_r1 work as before.
Frame of every number here: cm from the middle of the back axle on the road, x forward, y to the right (the door is on the left, y < 0), z up; eyes 165 cm over the floor standing, 124 sitting.
ride_r2 (or a test) calls wrap(tick) around its tick; nothing in the project or the map is changed.  Needs bus_rooms.json beside this file, read once when it is imported."""
import json, math, os, unreal
import ride_r1 as R1
S = R1.S; EYE, BODY, HEAD = 165.0, 25.0, 14.0          # eye over the floor; the eye's distance from a wall, and from what is overhead
WALK, RUN, CLIMB, STOOP = 150.0, 300.0, 110.0, 60.0          # cm/s in the gangway, with shift, on the stairs, and there under a ceiling that is low
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bus_rooms.json'); ROOMS, SAME, PLANS = {}, {}, {}
def load():
    if os.path.isfile(FILE): J = json.load(open(FILE, encoding='utf-8')); ROOMS.update(J['rooms']); SAME.update(J['same']); PLANS.clear()
def ready(P):
    """a room of the file with what is needed at once in every picture"""
    st = P['stairs']; P['blocks'] = [[tuple(q[:4]) for q in L] for L in P['blocks']]
    if st: a, b = st['well']; P['low'] = [(a - 1.0, a + m) if st['forward'] else (b - m, 999.0) for m in (12.0, 17.0)]          # where on the stairs the upper floor is overhead or its edge near: for him who comes from below, and from above
    return P
def plan(kind):
    if not ROOMS: load()
    k = SAME.get(kind, kind); k = k if k in ROOMS else 'south'
    if k not in PLANS: PLANS[k] = ready(ROOMS[k])
    return PLANS[k]
def _plan(): return plan(S['kind'])
A = globals().get('A') or dict(at=None, to=None, deck=0, on=False, fall=False, foot=True, seat=None, down=set(), off=False, bus=None, mesh='')          # deck 0 or 1; on: on the stairs; fall: on his way down them; seat: number of the seat he sits on
SIT0 = getattr(R1, '_sit_bus_0', None) or R1._sit; R1._sit_bus_0 = SIT0
def _sit(p):
    if A['at'] is None or S['kind'] == 'train' or S['bus'] is None: return SIT0(p)
    p.set_actor_relative_location(unreal.Vector(*A['at']), False, True)
R1._sit = _sit
KEYS = {}
def _down(pc, n):
    if n not in KEYS: k = unreal.Key(); k.set_editor_property('key_name', n); KEYS[n] = k
    return bool(pc.is_input_key_down(KEYS[n]))

# ---------------------------------------------------------------- the room
def _flight(P, x, y):
    """the piece of the stairs (x, y) lies on, or None"""
    for F in P['stairs']['flights'] if P['stairs'] else ():
        if F['x'][0] <= x <= F['x'][1] and F['y'][0] <= y <= F['y'][1]: return F
    return None
def floor_at(P, x, y, deck, on=False):
    """height of the floor under (x, y); on the stairs a slope through the middle of the steps"""
    if on:
        F = _flight(P, x, y)
        if F: (a, u), (b, v) = F['z']; return u + (v - u) * max(0.0, min(1.0, ((x if F['axis'] == 'x' else y) - a) / (b - a)))
    if deck: return P['up']
    return P['floor'] + (P['high'] - P['floor']) * max(0.0, min(1.0, (P['edge'] + P['tread'] / 2 - x) / (P['tread'] * (2 if abs(y) < 32.0 else 1))))          # two steps up to the back in the gangway, one tall one beside it
def eye(P, x, y, deck, on=False, fall=False):
    """where the eye of somebody is who stands there: 165 over the floor, lower where something hangs overhead"""
    top = P['ceil_up'] if deck or on else P['ceil']
    if on and P['low'][fall][0] <= x <= P['low'][fall][1]: top = P['ceil']
    if top == P['ceil']:
        for a, b, c, d, z, *_ in P['duck']:
            if a < x < b and c < y < d: top = min(top, z)
    return min(floor_at(P, x, y, deck, on) + EYE, top - HEAD)
def free(P, x, y, deck):
    """may one stand at (x, y) of this deck, the stairs aside?"""
    if abs(y) > P['wall_up' if deck else 'wall'] - BODY or x > P['front_up' if deck else 'front']: return False
    for a, b, c, d in P['blocks'][deck]:
        if a < x < b and c < y < d: return False
    return True
def step(P, x, y, deck, on, nx, ny):
    """from (x, y) to (nx, ny): (deck, on the stairs) there, or None if that can't be.  The stairs are entered and left only at their two ends, and nobody climbs more than a step at once"""
    st = P['stairs']
    if not on:
        if free(P, nx, ny, deck): return deck, False
        if not st: return None
        F = st['flights'][-1 if deck else 0]
        if not (F['x'][0] <= nx <= F['x'][1] and F['y'][0] <= ny <= F['y'][1]): return None
        if deck: ok = x > F['x'][1] if st['forward'] else x < F['x'][0]          # from the top
        else: ok = x < F['x'][0] if st['forward'] else y < F['y'][0]          # from below: the first step lies before him, or beside the gangway
        return (deck, True) if ok else None
    if _flight(P, nx, ny): return (deck, True) if abs(floor_at(P, nx, ny, deck, True) - floor_at(P, x, y, deck, True)) < 14.0 + math.hypot(nx - x, ny - y) else None
    F, G = st['flights'][0], st['flights'][-1]
    if (nx < F['x'][0] if st['forward'] else ny < F['y'][0]) and free(P, nx, ny, 0): return 0, False
    if (nx > G['x'][1] if st['forward'] else nx < G['x'][0]) and free(P, nx, ny, 1): return 1, False
    return None
def move(P, x, y, deck, on, dx, dy):
    """one step of a walk: straight on, or along what is in the way, or round a corner up to 30 cm beside him -> (x, y, deck, on)"""
    v = math.hypot(dx, dy); long = abs(dx) >= abs(dy); lx, ly, sx, sy = (dx, 0.0, 0.0, dy) if long else (0.0, dy, dx, 0.0)
    for a, b in ((dx, dy), (lx, ly)):
        r = step(P, x, y, deck, on, x + a, y + b)
        if r: return x + a, y + b, *r
    if v < 1e-6: return x, y, deck, on
    way = (sy if long else sx) or (-y if long else 0.0)          # which side to look at first: the one he leans to, else the middle of the gangway
    for k in range(3, 31, 3):
        for g in (1.0, -1.0) if way >= 0 else (-1.0, 1.0):
            c, e = (0.0, g * k) if long else (g * k, 0.0)
            r = step(P, x, y, deck, on, x + c, y + e)
            if not r or not step(P, x + c, y + e, *r, x + c + lx, y + e + ly): continue
            m = min(v, k) / k; r = step(P, x, y, deck, on, x + c * m, y + e * m)
            if r: return x + c * m, y + e * m, *r
    r = step(P, x, y, deck, on, x + sx, y + sy)
    return (x + sx, y + sy, *r) if r else (x, y, deck, on)
def near(P, x, y, deck, along=True):
    """(for sizes.py) the nearest free place to stand beside a seat, 2 cm from everything"""
    ty = max(-8.0, min(8.0, y)) if along else y - math.copysign(45.0, y); best = None
    for i in range(-50, 51):
        for j in range(-60, 61):
            a, b = x + 2.0 * i, ty + j; c = 3.0 * abs(2.0 * i) + abs(j)
            if (best is None or c < best[0]) and all(free(P, a + u, b + w, deck) for u, w in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2))): best = (c, round(a, 1), round(b, 1))
    return best and [best[1], best[2]]

# ---------------------------------------------------------------- the player
def _stand(P, i):
    """up from seat i: he goes to the place beside it"""
    x, y = P['stand'][i]; d = P['seats'][i][3]; A.update(to=(x, y, eye(P, x, y, d)), foot=True, seat=None, deck=d, on=False)
def _nearest(P, q, deck): return min((i for i, s in enumerate(P['seats']) if s[3] == deck), key=lambda i: math.dist(P['seats'][i][:3], q[:3]))
def _aboard(w, pc, p, dt, press):
    """one moment in the bus; True when he has walked out"""
    P = _plan(); b = S['bus']; f = _down(pc, 'W') - _down(pc, 'S'); s = _down(pc, 'D') - _down(pc, 'A'); at = A['at']
    if at is None:          # on the seat ride_r1 gave him: walking keys make him get up
        if not (f or s): return False
        q = R1._seats()[S['seat'] % len(R1._seats())]
        if q[3] == R1.OUTSIDE[3]: return False
        at = A['at'] = [float(q[0]), float(q[1]), float(q[2])]; _stand(P, _nearest(P, q, 1 if P['two'] and q[2] > 300 else 0))
    if press and not A['on']:
        if A['foot']:
            yaw = b.get_actor_rotation().yaw; look = pc.get_control_rotation().yaw - yaw; best = None
            for i, q in enumerate(P['seats']):          # the nearest seat he looks at
                if q[3] != A['deck']: continue
                d = math.hypot(q[0] - at[0], q[1] - at[1])
                if d < 250.0: d += 2.0 * abs((math.degrees(math.atan2(q[1] - at[1], q[0] - at[0])) - look + 180.0) % 360.0 - 180.0); best = min(best, (d, i)) if best else (d, i)
            if best: q = P['seats'][best[1]]; A.update(to=tuple(q[:3]), foot=False, seat=best[1]); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-4.0, yaw=yaw + q[4])); R1._say(w, 'V or E: get up', 4.0)
        else:
            i = A['seat']; n = sorted((abs(q[1]), j) for j, q in enumerate(P['seats']) if q[3] == A['deck'] and abs(q[0] - at[0]) < 25.0 and q[1] * at[1] > 0 and abs(q[1]) > abs(at[1]) + 10.0) if press == {'V'} else ()
            if n: q = P['seats'][n[0][1]]; A.update(to=tuple(q[:3]), seat=n[0][1]); R1._say(w, 'V: get up   E: get up', 3.0)          # V again: one seat over, towards the window
            else: _stand(P, i)
    elif (f or s) and not A['foot']: _stand(P, A['seat'])
    if A['to'] is not None:          # sitting down or getting up
        k = min(1.0, dt * 9.0); T = A['to']; A['at'] = at = [at[i] + (T[i] - at[i]) * k for i in range(3)]
        if math.dist(at, T) < 1.5: A['at'] = list(T); A['to'] = None
        return False
    if not A['foot']: return False
    z = eye(P, at[0], at[1], A['deck'], A['on'], A['fall']); at[2] += (z - at[2]) * min(1.0, dt * 11.0); wall = -(P['wall'] - BODY); shut = S['still'] <= .5; hall = A['deck'] == 0 and not A['on']
    if shut and hall and at[1] < wall: at[1] = min(wall, at[1] + 420.0 * min(dt, .05))          # it moves off: in from the doorway, as on the trains
    if not (f or s): return False
    yaw = math.radians(pc.get_control_rotation().yaw - b.get_actor_rotation().yaw); g = floor_at(P, at[0], at[1], A['deck'], A['on']); v = ((CLIMB if z > g + 120.0 else STOOP) if A['on'] else RUN if _down(pc, 'LeftShift') else WALK) * min(dt, .05) / math.hypot(f, s)
    if A['on']: v *= max(.1, min(1.0, 1.2 - (at[2] - z) / 50.0))          # under the edge of the upper floor first the head goes down, then he goes on
    dx = (f * math.cos(yaw) - s * math.sin(yaw)) * v; dy = (f * math.sin(yaw) + s * math.cos(yaw)) * v; x, y = at[0] + dx, at[1] + dy; d0, d1 = P['door'][0] + BODY, min(P['door'][1] - BODY, P['front'])
    if hall and d0 <= x <= d1 and y < wall:          # into the doorway
        if not shut and y < -(P['wall'] + 20.0): R1._off(w, pc, p, 'off the bus'); _leave(p, b, (x, -(P['wall'] + 120.0))); return True
        at[0], at[1] = x, min(wall, at[1]) if shut else y; return False          # the doors are shut while it moves
    if hall and at[1] < wall: at[1] = min(wall, max(at[1], y)); return False          # beside the doorway is the wall: only back in
    x, y, A['deck'], A['on'] = move(P, at[0], at[1], A['deck'], A['on'], dx, dy)
    if A['on'] and (x, y) != (at[0], at[1]): A['fall'] = floor_at(P, x, y, A['deck'], True) < g
    at[0], at[1] = x, y; return False
def _leave(p, b, q):
    """out on the pavement beside the door"""
    o = unreal.MathLibrary.transform_location(b.get_actor_transform(), unreal.Vector(q[0], q[1], EYE)); p.set_actor_location(o, False, True); A.update(at=None, to=None, deck=0, on=False, foot=True, seat=None)
def _walked_in(w, pc, p, q, look):
    """he came in on foot: he stands by the door, not upstairs on the front seat"""
    P = _plan(); v = unreal.MathLibrary.inverse_transform_location(S['bus'].get_actor_transform(), q); x = max(P['door'][0] + BODY, min(P['door'][1] - BODY, P['front'] - 1.0, v.x)); y = max(-(P['wall'] - BODY), min(-20.0, v.y))
    A.update(bus=S['bus'], mesh=S['mesh'], at=[x, y, eye(P, x, y, 0)], to=None, deck=0, on=False, foot=True, seat=None, down={'E', 'V'})
    R1._sit(p); pc.set_control_rotation(look); R1._say(w, '%s     you are on board: W A S D walk about, V or E sit down; where it stands, walk out through the door' % S['name'], 12.0)
def wrap(inner):
    def tick(w, pc, p, dt, pressed=False, other=False, train=False):
        q, look = (p.get_actor_location(), pc.get_control_rotation()) if S['bus'] is None and not pressed and not A['off'] else (None, None)
        r = _tick(w, pc, p, dt, pressed, other, train)
        if q is not None and S['bus'] is not None and S['kind'] != 'train':
            try: _walked_in(w, pc, p, q, look)
            except Exception as e: A['off'] = True; A['at'] = A['to'] = None; unreal.log_warning('walking about in buses stopped: %r' % e)
        return r
    def _tick(w, pc, p, dt, pressed, other, train):
        if not A['off'] and S['bus'] is not None and S['kind'] != 'train' and R1._alive(S['bus']):
            try:
                if A['bus'] is not S['bus'] and A['at'] is not None and A['mesh'] == S['mesh']: A['bus'] = S['bus']          # each hour has its own buses: this is the same one again, and he stays where he was
                if A['bus'] is not S['bus']: A.update(bus=S['bus'], mesh=S['mesh'], at=None, to=None, deck=0, on=False, foot=True, seat=None)
                a = S['bus'].get_actor_location()          # 'still' lags behind; S['at'] is where the bus was a picture ago
                if math.dist((a.x, a.y, a.z), S['at']) > 12.0 * max(dt, 1e-3): S['still'] = 0.0
                now = {k for k in ('E', 'V') if _down(pc, k)}; new = now - A['down']; A['down'] = now; mine = A['at'] is not None
                if _aboard(w, pc, p, dt, new if mine else set()): A['bus'] = None; return False
                if mine or A['at'] is not None: other = False
                if other or (pressed and (S['bell'] or S['still'] > .5)): A['at'] = A['to'] = None          # V: ride_r1's next seat; B: off
            except Exception as e: A['off'] = True; A['at'] = A['to'] = None; unreal.log_warning('walking about in buses stopped: %r' % e)
        elif S['bus'] is None: A.update(at=None, to=None, bus=None)
        return inner(w, pc, p, dt, pressed, other, train)
    return tick
load()
