"""python3 walk_bus.py lion|south|brackl   in the way of walk.py: walk into a standing bus, get up, walk about (up and down the stairs), sit on every seat, try the door while it drives, get off where it stands"""
import sys, math, types, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
KIND = sys.argv[1] if len(sys.argv) > 1 else 'lion'
import unreal as U
class World:
    def get_path_name(s): return '/w'
w = World(); W7 = types.ModuleType('walk_r7'); W7.S = {}; W7.fly = lambda *a: None; sys.modules['walk_r7'] = W7
import ride_r2 as RR, ride_r1 as R1, aboard_bus_r1 as AB
TICK = AB.wrap(RR.tick); YAW = [20.0]
bus = U.StaticMeshActor('SM_Bus_%s__686' % KIND, (5000.0, 3000.0, 0.0), YAW[0], 'Bus 686'); U.GAME.append(bus)
def binv(x, y): q = U.MathLibrary.inverse_transform_location(bus.get_actor_transform(), U.Vector(x, y, 0)); return q.x, q.y
def ground(x, y):
    L = [(0.0, None)]; bx, by = binv(x, y)
    if -300 < bx < 1000 and -900 < by < -128: L.append((15.0, None))          # the pavement on the left
    if -280 < bx < R1.AXLE.get(KIND, 600) + 240 and abs(by) < 127: L.append((34.0, bus))
    return L
class Hit:
    pass
U.FLOORS.append(lambda x, y: [(z, o) for z, o in ground(x, y) if o is not None] or [])
ROAD = lambda x, y: max(z for z, o in ground(x, y))
keys = set()
class PC:
    r = U.Rotator()
    def is_input_key_down(s, k): return k.k in keys
    def get_control_rotation(s): return U.Rotator(yaw=s.r.yaw, pitch=s.r.pitch)
    def set_control_rotation(s, r): s.r = r
    def set_ignore_move_input(s, v): pass
    def reset_ignore_move_input(s): pass
pc = PC(); dt = 1 / 40.; V = [0.0]; TURN = [0.0]; worst = dict(step=0.0, bad=0, where=None); prev = [None]
def bpos(x, y, z): return U.MathLibrary.transform_location(bus.get_actor_transform(), U.Vector(x, y, z))
p0 = bpos(R1.AXLE.get(KIND, 600) + 130, -320, 15 + 165); p = U.Actor(at=(p0.x, p0.y, p0.z))
def rel():
    q = U.MathLibrary.inverse_transform_location(bus.get_actor_transform(), p.get_actor_location()); return q.x, q.y, q.z
def step(n, press=False, b=False, key='V'):
    for i in range(n):
        y = math.radians(bus.yaw); bus.yaw += TURN[0] * dt; bus.loc = [bus.loc[0] + math.cos(y) * V[0] * dt, bus.loc[1] + math.sin(y) * V[0] * dt, 0.0]
        if press and i == 0: keys.add(key)
        r = TICK(w, pc, p, dt, b and i == 0, False, False)
        if press and i == 0: keys.discard(key)
        if not r:          # on foot outside: the test walks him
            f = ('W' in keys) - ('S' in keys); s = ('D' in keys) - ('A' in keys); q = p.get_actor_location()
            if f or s: a = math.radians(pc.r.yaw); h = math.hypot(f, s); sp = 170 * dt / h; q = U.Vector(q.x + (f * math.cos(a) - s * math.sin(a)) * sp, q.y + (f * math.sin(a) + s * math.cos(a)) * sp, q.z)
            p.set_actor_location(U.Vector(q.x, q.y, q.z + (ROAD(q.x, q.y) + 165 - q.z) * min(1, dt * 11)), 0, 0)
        if RR.S['bus'] is not None and AB.A['at'] is not None and AB.A['foot'] and AB.A['to'] is None:
            P = AB._plan(); x, y, z = rel()
            if not AB.free(P, x, y, AB.A['deck'], (x, y)) and not (P['door'][0] <= x <= P['door'][1] and y < 0):
                worst['bad'] += 1; worst['where'] = worst['where'] or (round(x), round(y), AB.A['deck'])
            if prev[0]: worst['step'] = max(worst['step'], math.dist(prev[0], (x, y, z)))
            prev[0] = (x, y, z)
        else: prev[0] = None
def go(x, y, n=900):
    """walk with W towards (x, y) in the bus"""
    keys.clear(); keys.add('W')
    for i in range(n):
        q = rel()
        if math.hypot(x - q[0], y - q[1]) < 8: break
        pc.r = U.Rotator(yaw=bus.yaw + math.degrees(math.atan2(y - q[1], x - q[0]))); step(1)
    keys.clear(); q = rel(); return math.hypot(x - q[0], y - q[1])
def say(s): x, y, z = rel(); print('%-44s bus %s  at (%d, %d, %d) deck %s  %s' % (s, 'on' if RR.S['bus'] else 'off', x, y, z, AB.A['deck'], (U.SAID[-1][:50] if U.SAID else '')))
P = AB.plan(KIND); ax = R1.AXLE.get(KIND, 600); d = (P['door'][0] + P['door'][1]) / 2; ok = True
pc.r = U.Rotator(yaw=bus.yaw + 90); keys.add('W'); step(160); keys.clear(); say('walked in at the door'); assert RR.S['bus'] is not None
keys.add('W'); step(4); keys.clear(); step(40); say('W: up from the seat'); assert AB.A['at'] is not None and AB.A['foot']
z_seat = rel()[2]
if P['two']:
    sx0, sx1, sy = P['stairs']; ym = (sy + P['wall']) / 2
    assert go(sx1 + 30, 0) < 9; say('upstairs, at the top of the stairs')
    e1 = go(sx1 + 30, ym); say('at the head of the stairs %.0f' % e1); e2 = go(sx0 - 12, ym); assert e1 < 9 and e2 < 9, (e1, e2); step(30); say('down the stairs'); assert AB.A['deck'] == 0 and abs(rel()[2] - 34 - 165) < 2
    assert go(sx0 - 12, ym) < 9 and go(sx1 + 30, ym) < 9; step(30); say('up again'); assert AB.A['deck'] == 1 and abs(rel()[2] - 238 - 165) < 2
    err = go(sx1 + 30, 0); say('under the stairs from upstairs: not possible'); 
    go(sx1 + 30, ym); go(sx0 - 12, ym); go(sx0 - 12, 0); assert AB.A['deck'] == 0
    go(sx0 + 100, 0); e = go(sx0 + 100, ym, 200); say('into the stairs from the side: not possible'); assert e > 20 and AB.A['deck'] == 0
assert go(P['rear'] + 120, 0) < 9; say('to the back of the gangway')
assert go(d, 0) < 9; say('by the door')
V[0] = 600.0; TURN[0] = 4.0; step(80); go(d, -200, 160); step(5); say('the bus drives: the door stays shut'); assert RR.S['bus'] is not None
x, y, z = rel(); assert y >= -P['wall'] - 1, y
# sitting on every seat (from the gangway next to it), while it drives
seated = 0; miss = []
for q in P['seats']:
    prev[0] = None; AB.A.update(at=[q[0], 0.0, (P['up'] if q[3] else P['floor']) + 165], to=None, foot=True, deck=q[3])
    inner = sorted((o for o in P['seats'] if o[3] == q[3] and abs(o[0] - q[0]) < 25 and o[1] * q[1] > 0 and abs(o[1]) < abs(q[1]) - 10), key=lambda o: abs(o[1])); a = (inner or [q])[0]
    pc.r = U.Rotator(yaw=bus.yaw + math.degrees(math.atan2(a[1], a[0] - q[0] if abs(a[1]) > 1 else 1.0))); step(2, press=True); step(50)
    for o in sorted((o for o in P['seats'] if o[3] == q[3] and abs(o[0] - q[0]) < 25 and o[1] * q[1] > 0 and abs(o[1]) < abs(q[1]) - 10), key=lambda o: abs(o[1])): step(2, press=True); step(50)          # V again: one seat over, towards the window
    x, y, z = rel()
    if math.dist((x, y, z), (q[0], q[1], q[2] + 78)) < 1.0: seated += 1
    else: miss.append((q, (round(x), round(y), round(z))))
    step(2, press=True, key='E'); step(50)
    if not (AB.A['foot'] and abs(rel()[2] - ((P['up'] if q[3] else P['floor']) + 165)) < 1.5): miss.append(('not up', q))
print('sat on %d of %d seats and got up again' % (seated, len(P['seats'])), miss[:3])
prev[0] = None; AB.A.update(at=[d, 0.0, P['floor'] + 165], to=None, foot=True, deck=0); step(10)
V[0] = 0.0; TURN[0] = 0.0; step(60); go(d, -260, 200); step(20); say('the bus stands: out through the door')
out = RR.S['bus'] is None; q = rel(); print('outside on the pavement:', out, 'at y %.0f' % q[1])
print('steps outside the room to stand: %d %s; biggest step in one picture %.1f cm' % (worst['bad'], worst['where'], worst['step']))
warn = [x for x in U.WARN if 'true inside' not in x and 'light inside' not in x]; print('warnings', warn, 'switched off', AB.A['off'])
assert out and q[1] < -128 and worst['bad'] == 0 and seated == len(P['seats']) and not miss and not warn and not AB.A['off'] and worst['step'] < 10
print('FINE', KIND)
