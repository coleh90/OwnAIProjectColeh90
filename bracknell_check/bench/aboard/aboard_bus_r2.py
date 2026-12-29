"""Walking about in a bus, second version.     Claude, 29 December 2026, for Project Bracknell.   (after aboard_r1, which does the same for trains)
Mended since aboard_bus_r1 (job 21, round2/CHECK.md; 988 of 4,000 random scenes showed one of these):
  he stood in the middle seat of the back row; the hour changed the bus and he was on the front seat upstairs, wherever he had been; on the stairs he slipped off their side to the floor below or above;
  at the stairs' wall he hung in the gangway; the doors shut and he stayed in the doorway, or was moved 35 cm in one picture; whoever walked in at the door found himself upstairs on the front seat.
In a bus he no longer only gets a seat: W A S D gets up and walks along the gangway, up and down the stairs of a double-decker, V or E sits down on the nearest seat he looks at (V once more on a gangway seat: over to the window; E or walking: up again), and he gets off by walking out through the door, but only while the bus stands.  B and V of ride_r1 work as before.
Frame of every number here: cm from the middle of the back axle on the road, x forward, y to the right (the door is on the left, y < 0), z up; eyes 165 cm over the floor standing, 78 over the cushion sitting.
The sizes are in TABLE.md; what comes from bus_insides/inbus.py and ride_r1 is marked there, the rest is assumed because busbody.py (the bodies' own numbers) is not in this repository.
ride_r2 (or a test) calls wrap(tick) around its tick; nothing in the project or the map is changed."""
import math, sys, unreal
import ride_r1 as R1
S = R1.S; EYE, SITEYE, BODY = 165.0, 78.0, 25.0          # eye over the floor and over the cushion; half the width of a body
DOUBLE = ('lion', 'flight', 'redd', 'plaind')
def plan(kind):
    """doors, gangway, seats and stairs of one kind of bus"""
    ax = R1.AXLE.get(kind, 600); two = kind in DOUBLE
    P = dict(two=two, floor=34.0, up=238.0, wall=113.0, aisle=(0.0, 24.0), rear=-255.0 if two else -265.0, front=ax + 230.0, door=(ax + 70.0, ax + 190.0), cab=(ax + 60.0, 40.0))
    seats = []
    def row(x, side, z, deck): seats.extend([(x, side * 54.0, z, deck), (x, side * 98.0, z, deck)])
    if two:
        sx1 = ax - 40.0; sx0 = sx1 - 200.0; P['stairs'] = (sx0, sx1, 30.0)          # on the right, rising to the front, 8 steps
        x = ax - 120.0
        while x > P['rear'] + 110.0: row(x, -1, 80.0, 0); x -= 78.0
        x = sx0 - 60.0
        while x > P['rear'] + 110.0: row(x, 1, 80.0, 0); x -= 78.0
        for side in (-1, 1):
            x = ax + 132.0
            while x > P['rear'] + 100.0:
                if not (side > 0 and sx0 - 40.0 < x < sx1 + 60.0): row(x, side, 282.0, 1)
                x -= 75.0
        seats += [(P['rear'] + 45.0, y, 284.0, 1) for y in (-90.0, -45.0, 0.0, 45.0, 90.0)]
    else:
        P['stairs'] = None; x = ax - 60.0
        while x > P['rear'] + 110.0:
            row(x, 1, 80.0, 0)
            if x < ax - 210.0: row(x, -1, 80.0, 0)          # in front of that on the left: room for wheelchairs and prams
            x -= 78.0
    seats += [(P['rear'] + 45.0, y, 125.0 if not two else 80.0, 0) for y in (-90.0, -45.0, 0.0, 45.0, 90.0)]
    for q in R1.SEATS.get(kind, ()):          # the seats ride_r1 gives (eye heights) take the place of those made up here
        if q[3] == R1.OUTSIDE[3]: continue
        d = 1 if q[2] > 300 else 0; seats = [s for s in seats if not (s[3] == d and math.hypot(s[0] - q[0], s[1] - q[1]) < 40.0)] + [(float(q[0]), float(q[1]), float(q[2]) - SITEYE, d)]
    P['seats'] = seats; return P
PLANS = {}
def _plan():
    k = S['kind']
    if k not in PLANS: PLANS[k] = plan(k)
    return PLANS[k]
A = globals().get('A') or dict(at=None, to=None, deck=0, foot=True, down=set(), off=False, bus=None, mesh='')
SIT0 = getattr(R1, '_sit_bus_0', None) or R1._sit; R1._sit_bus_0 = SIT0
def _sit(p):
    if A['at'] is None or S['kind'] == 'train' or S['bus'] is None: return SIT0(p)
    p.set_actor_relative_location(unreal.Vector(*A['at']), False, True)
R1._sit = _sit
KEYS = {}
def _down(pc, n):
    if n not in KEYS: k = unreal.Key(); k.set_editor_property('key_name', n); KEYS[n] = k
    return bool(pc.is_input_key_down(KEYS[n]))

def floor_at(P, x, y, deck):
    """height of the floor under (x, y) and on which deck one is then; None where one can't stand"""
    st = P['stairs']
    if st and st[0] <= x <= st[1] and y >= st[2]: return P['floor'] + (P['up'] - P['floor']) * (x - st[0]) / (st[1] - st[0]), deck
    return (P['up'] if deck else P['floor']), deck
def free(P, x, y, deck, old):
    """may one stand at (x, y)?  old: where one stood, for the stairs (entered and left only at their ends)"""
    if not (P['rear'] + BODY <= x <= (P['front'] - BODY if not deck else P['front'] - 60.0) and abs(y) <= P['wall'] - BODY): return False
    if not deck and x > P['cab'][0] and y > P['cab'][1] - BODY: return False          # the driver's cab
    st = P['stairs']
    if st:
        on, was = st[0] <= x <= st[1] and y >= st[2] - BODY, st[0] <= old[0] <= st[1] and old[1] >= st[2] - BODY
        if on and y < st[2] + BODY - 1.0: return False          # the wall beside the stairs, from the gangway and from the steps
        if on and not was and not ((deck == 0 and x < st[0] + 30.0) or (deck == 1 and x > st[1] - 30.0)): return False
        if was and not on and st[0] < x < st[1]: return False          # off the side of the stairs
    way = abs(y - P['aisle'][0]) <= P['aisle'][1]
    for sx, sy, sz, sd in P['seats']:          # a seat with its back: 45 deep, 44 wide; those beside the gangway leave it free, the one in the middle of the back row doesn't
        if sd == deck and abs(x - sx) < 22.0 + BODY - 8.0 and abs(y - sy) < 22.0 + BODY - 8.0 and not (way and abs(sy - P['aisle'][0]) > P['aisle'][1]): return False
    return True

def _aboard(w, pc, p, dt, press):
    """one moment in the bus; True when he has walked out"""
    P = _plan(); b = S['bus']; f = _down(pc, 'W') - _down(pc, 'S'); s = _down(pc, 'D') - _down(pc, 'A'); at = A['at']
    if at is None:          # on the seat ride_r1 gave him: walking keys make him get up
        if not (f or s): return False
        q = R1._seats()[S['seat'] % len(R1._seats())]
        if q[3] == R1.OUTSIDE[3]: return False
        deck = 1 if q[2] > 300 else 0; at = A['at'] = [float(q[0]), float(q[1]), float(q[2])]; A.update(deck=deck, foot=True, to=(q[0], P['aisle'][0], floor_at(P, q[0], 0.0, deck)[0] + EYE))
    if press:
        if A['foot']:
            look = pc.get_control_rotation().yaw - b.get_actor_rotation().yaw; E = [q for q in P['seats'] if q[3] == A['deck'] and math.hypot(q[0] - at[0], q[1] - at[1]) < 250.0]
            def score(q): return math.hypot(q[0] - at[0], q[1] - at[1]) + 2.0 * abs((math.degrees(math.atan2(q[1] - at[1], q[0] - at[0])) - look + 180.0) % 360.0 - 180.0)          # the nearest seat he looks at
            n = min(E, key=score) if E else None
            if n:
                A.update(to=(n[0], n[1], n[2] + SITEYE), foot=False, stand=(at[0], at[1])); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-4.0, yaw=b.get_actor_rotation().yaw)); R1._say(w, 'V or E: get up', 4.0)
        else:
            n = sorted((q for q in P['seats'] if q[3] == A['deck'] and abs(q[0] - at[0]) < 25.0 and q[1] * at[1] > 0 and abs(q[1]) > abs(at[1]) + 10.0), key=lambda q: abs(q[1]))
            if press == {'V'} and n: q = n[0]; A['to'] = (q[0], q[1], q[2] + SITEYE); R1._say(w, 'V: get up   E: get up', 3.0)          # V again: one seat over, towards the window
            else: _up(P)
    elif (f or s) and not A['foot']: _up(P)
    if A['to'] is not None:          # sitting down or getting up
        k = min(1.0, dt * 9.0); T = A['to']; A['at'] = at = [at[i] + (T[i] - at[i]) * k for i in range(3)]
        if math.dist(at, T) < 1.5: A['at'] = list(T); A['to'] = None
        return False
    if not A['foot']: return False
    z0, A['deck'] = floor_at(P, at[0], at[1], A['deck']); at[2] += (z0 + EYE - at[2]) * min(1.0, dt * 11.0); inside = -(P['wall'] - BODY); shut = S['still'] <= .5
    if shut and at[1] < inside: at[1] = min(inside, at[1] + 420.0 * min(dt, .05))          # it moves off: in from the doorway, as on the trains
    if not (f or s): return False
    yaw = math.radians(pc.get_control_rotation().yaw - b.get_actor_rotation().yaw); v = (300.0 if _down(pc, 'LeftShift') else 150.0) * min(dt, .05) / math.hypot(f, s); dx = (f * math.cos(yaw) - s * math.sin(yaw)) * v; dy = (f * math.sin(yaw) + s * math.cos(yaw)) * v
    x, y = at[0] + dx, at[1] + dy; d0, d1 = P['door']
    if A['deck'] == 0 and d0 + BODY <= x <= d1 - BODY and y < inside:          # into the doorway
        if not shut and y < -(P['wall'] + 20.0): R1._off(w, pc, p, 'off the bus'); _leave(p, b, (x, -(P['wall'] + 120.0))); return True
        at[0], at[1] = x, min(inside, at[1]) if shut else y; return False          # the doors are shut while it moves
    if at[1] < inside and A['deck'] == 0: at[1] = min(inside, max(at[1], y)); return False          # beside the doorway is the wall: only back in
    old = (at[0], at[1])
    mid = at[1] + max(-abs(dx), min(abs(dx), P['aisle'][0] - at[1]))          # a corner in the gangway: past it on the free side
    for nx, ny in ((x, y), (x, at[1])) + (((x, mid), (at[0], mid)) if abs(dx) > abs(dy) and abs(at[1] - P['aisle'][0]) <= P['aisle'][1] + 1.0 else ()) + ((at[0], y),):          # slide along what is in the way
        if free(P, nx, ny, A['deck'], old): at[0], at[1] = nx, ny; break
    st = P['stairs']
    if st and st[0] <= old[0] <= st[1] and old[1] >= st[2] - BODY and not (st[0] <= at[0] <= st[1]): A['deck'] = 1 if at[0] > st[1] else 0          # off the stairs at the top or the bottom
    return False
def _up(P):
    x, y = A.get('stand') or (A['at'][0], P['aisle'][0]); A.update(to=(x, y, floor_at(P, x, y, A['deck'])[0] + EYE), foot=True, stand=None)
def _leave(p, b, q):
    """out on the pavement beside the door"""
    o = unreal.MathLibrary.transform_location(b.get_actor_transform(), unreal.Vector(q[0], q[1], EYE)); p.set_actor_location(o, False, True); A.update(at=None, to=None, deck=0, foot=True)

def _walked_in(w, pc, p, q, look):
    """he came in on foot: he stands by the door, not upstairs on the front seat"""
    P = _plan(); v = unreal.MathLibrary.inverse_transform_location(S['bus'].get_actor_transform(), q); d0, d1 = P['door']
    A.update(bus=S['bus'], mesh=S['mesh'], at=[max(d0 + BODY, min(d1 - BODY, v.x)), max(-(P['wall'] - BODY), min(P['aisle'][0], v.y)), P['floor'] + EYE], to=None, deck=0, foot=True, down={'E', 'V'}, stand=None)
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
                if A['bus'] is not S['bus']: A.update(bus=S['bus'], mesh=S['mesh'], at=None, to=None, deck=0, foot=True, stand=None)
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
