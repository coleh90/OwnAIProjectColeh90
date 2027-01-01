"""python3 t_bus.py aboard_bus_r1 [scenes 3000] [first seed 0]     random scenes in all ten kinds of bus, written for job 21 without looking at walk_bus.py or fuzz_aboard.py
python3 t_bus.py aboard_bus_r1 one SEED                            one scene, told step by step

The bus stands at stops, drives, bends, brakes up to 6 m/s2, vanishes at the end of its run, is changed for another one of the next hour, or is somewhere else from one picture to the next.
The player walks in at the door or presses B, walks to a seat, up and down the stairs, to the door, sits down, gets up, presses anything; 4 to 200 pictures a second, also mixed.
Everything is judged from outside: where his eye is in the bus's own frame, against the sizes the module itself gives (plan)."""
import collections, importlib, math, os, random, sys, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(HERE, '..', 'bench', 'aboard'); sys.path[:0] = [HERE, B]
NAME = sys.argv[1] if len(sys.argv) > 1 else 'aboard_bus_r1'
import unreal as U
W7 = types.ModuleType('walk_r7'); W7.S = {}; W7.fly = lambda *a: None; W7.jump = lambda *a: None; sys.modules['walk_r7'] = W7
import aboard_fixed; sys.modules['aboard_r1'] = aboard_fixed          # the one that is in the game now
import ride_r2 as RR, ride_r1 as R1
AB = importlib.import_module(NAME); TICK = AB.wrap(RR.tick); KINDS = [k for k in R1.AXLE if k != 'train']; S = R1.S; EYE = 165.0
class World:
    def get_path_name(s): return '/w'
w = World()
class PC:
    def __init__(s): s.keys = set(); s.yaw = 0.0; s.ignore = False
    def is_input_key_down(s, k): return k.k in s.keys
    def get_control_rotation(s): return U.Rotator(yaw=s.yaw)
    def set_control_rotation(s, r): s.yaw = r.yaw
    def set_ignore_move_input(s, v): s.ignore = True
    def reset_ignore_move_input(s): s.ignore = False
class Scene:
    def __init__(s, seed, tell=False):
        s.q = q = random.Random(seed); s.tell = tell; s.t = 0.0; s.faults = {}; s.kind = q.choice(KINDS); U.GAME.clear(); U.FLOORS.clear(); U.SAID.clear(); U.WARN.clear(); s.pc = PC()
        s.bus = U.StaticMeshActor('SM_Bus_%s__%d' % (s.kind, seed % 900 + 100), (q.uniform(-5e4, 5e4), q.uniform(-5e4, 5e4), 1000.0), q.uniform(-180, 180), 'Bus 1'); U.GAME.append(s.bus); s.v = 0.0; s.want = 0.0; s.acc = 1.2; s.turn = 0.0; s.other = None
        if q.random() < .25: a = math.radians(s.bus.yaw); d = q.choice((-1400.0, 1400.0)); s.other = U.StaticMeshActor('SM_Bus_%s__%d' % (q.choice(KINDS), 77), (s.bus.loc[0] + d * math.cos(a), s.bus.loc[1] + d * math.sin(a), 1000.0), s.bus.yaw, 'Bus 2'); U.GAME.append(s.other)
        U.FLOORS.append(s.floors); s.P = AB.plan(s.kind); P = s.P; s.fps = q.choice((20, 30, 40, 60, 60, 90, 144, 200, 'mixed', 4)); s.door = (P['door'][0] + P['door'][1]) / 2; s.p = U.Actor(at=(0, 0, 0)); s.place(s.door, -(P['wall'] + 150.0), 15.0 + EYE); s.gone = None; s.event = None; s.last = None; s.slow = 0.0; s.path = []; s.act = ('idle', 0.0); s.still = 0.0; s.log = []; s.bb = -9.0; s.stuckt = 0.0; s.sp = None; s.fast = 0.0; s.lastoff = None
        for m in (R1.S, AB.A): m.update({k: v for k, v in dict(bus=None, at=None, to=None, deck=0, foot=True, down=set(), off=False, bell=False, still=0.0, lost=0.0, v=0.0, seat=0, stand=None).items() if k in m or k == 'stand'})
        aboard_fixed.A.update(at=None, to=None, foot=True, t=0.0, down=set(), off=False, bus=None, home=None, edge=None); RR.X.update(sets={}, world='/w', lamps=[], on=None, clock=('/w', None, []), stops=dict(buses={}, names=['']))
    # -------------------------------------------------------------- the world
    def frame(s, b, x, y): q = U.MathLibrary.inverse_transform_location(b.get_actor_transform(), U.Vector(x, y, 0)); return q.x, q.y
    def floors(s, x, y):
        L = []
        for b in (s.bus, s.other):
            if b is None or b not in U.GAME: continue
            bx, by = s.frame(b, x, y); k = b.static_mesh_component.m.n.split('__')[0][7:]; ax = R1.AXLE[k]
            if -270 < bx < ax + 240 and abs(by) < 125: L.append((1034.0, b)); L += [(1238.0, b)] if k in ('lion', 'flight', 'redd', 'plaind') else []
        return L
    def place(s, x, y, z): v = U.MathLibrary.transform_location(s.bus.get_actor_transform(), U.Vector(x, y, z)); s.p.set_actor_location(v, 0, 0)
    def rel(s): v = U.MathLibrary.inverse_transform_location(s.bus.get_actor_transform(), s.p.get_actor_location()); return v.x, v.y, v.z
    def drive(s, dt):
        s.v += max(-s.acc * dt, min(s.acc * dt, s.want - s.v)); a = math.radians(s.bus.yaw); s.bus.yaw += s.turn * dt * min(1.0, s.v / 3.0); s.bus.loc[0] += math.cos(a) * s.v * 100 * dt; s.bus.loc[1] += math.sin(a) * s.v * 100 * dt
    # -------------------------------------------------------------- the player
    def tick(s, dt, b=False, press=(), other=False):
        s.t += dt; was = S['bus']; x0 = s.rel() if s.bus in U.GAME else None; mode0 = (AB.A['at'] is not None, AB.A['foot'], AB.A['to'] is None, AB.A['deck']); held = set(s.pc.keys); s.pc.keys |= set(press); s.drive(dt); err = None
        try: r = TICK(w, s.pc, s.p, dt, b, 'V' in press, False)
        except Exception as e: err = e; r = False
        s.pc.keys = held
        if S['bus'] is s.other and s.other is not None: s.bus, s.other = s.other, s.bus; s.v = 0.0; s.kind = s.bus.static_mesh_component.m.n.split('__')[0][7:]; s.P = AB.plan(s.kind); s.door = (s.P['door'][0] + s.P['door'][1]) / 2; s.last = None; s.act = ('idle', 0.0)          # he got into the other one
        if err is not None: s.fault('exception', repr(err)[:90]); return
        if AB.A['off'] or aboard_fixed.A['off']: s.fault('switched itself off', U.WARN[-1][:90] if U.WARN else ''); return
        if not r and S['bus'] is None:          # on foot outside, the test walks him and lets him down to the pavement
            f, d = ('W' in held) - ('S' in held), ('D' in held) - ('A' in held); l = s.p.get_actor_location()
            if s.p.par is not None: s.fault('off the bus but still tied to it', ''); return
            if f or d: a = math.radians(s.pc.yaw); h = math.hypot(f, d); sp = 170 * dt / h; l = U.Vector(l.x + (f * math.cos(a) - d * math.sin(a)) * sp, l.y + (f * math.sin(a) + d * math.cos(a)) * sp, l.z)
            s.p.set_actor_location(U.Vector(l.x, l.y, l.z + (1015.0 + EYE - l.z) * min(1, dt * 11)), 0, 0)
        s.judge(dt, was, x0, mode0, b)
    def fault(s, kind, what):
        if kind not in s.faults: s.faults[kind] = '%.2f s, %s, %s pictures a second: %s' % (s.t, s.kind, s.fps, what)
        if s.tell: print('   *** %s: %s' % (kind, what))
    # -------------------------------------------------------------- the judge
    def judge(s, dt, was, x0, mode0, b):
        P = s.P; s.fast = s.fast + dt if s.v > .5 else 0.0
        if was is not None and S['bus'] is None:
            s.last = None; asked = b or s.bb > s.t - 3.0
            if s.gone is None and s.v > .3 and not asked: s.fault('out of a bus that drives', 'at %.1f m/s, %.2f s after it began to move' % (s.v, s.fast))
            if s.pc.ignore: s.fault('cannot walk after getting off', '')
            if s.gone is None: x, y, z = s.rel(); (abs(y) < P['wall'] and -300 < x < P['front'] + 50) and s.fault('put off inside the bus', 'at x %.0f y %.0f' % (x, y))
            s.lastoff = s.t; return
        if S['bus'] is None or s.bus not in U.GAME or S['bus'] is not s.bus: s.last = None; return
        A = AB.A
        if A['at'] is None: s.last = None; return
        x, y, z = s.rel(); foot = A['foot'] and A['to'] is None
        if any(math.isnan(v) for v in (x, y, z)): s.fault('a place that is no number', ''); return
        d0, d1 = P['door']; doorway = d0 - 5 <= x <= d1 + 5 and y < 0 and A['deck'] == 0
        if foot:
            for a, c, h, d in P['seats']:
                if d == A['deck'] and abs(x - a) < 20 and abs(y - c) < 20: s.fault('stands in a seat', 'at x %.0f y %.0f deck %d' % (x, y, d)); break
            if (abs(y) > P['wall'] - 5 and not doorway) or not P['rear'] + 5 < x < P['front'] - 5: s.fault('in a wall', 'at x %.0f y %.0f deck %d' % (x, y, A['deck']))
            if A['deck'] == 0 and x > P['cab'][0] + 5 and y > P['cab'][1] + 5: s.fault('in the driver\'s cab', 'at x %.0f y %.0f' % (x, y))
            if doorway and y < -(P['wall'] - 25) - 3 and s.fast > 1.0: s.fault('stands in the closed door while it drives', 'at y %.0f, wall at %.0f, %.0f s after it began to move' % (y, -P['wall'], s.fast))
            if s.last and s.last[3]:
                step = math.hypot(x - s.last[0], y - s.last[1]); dz = abs(z - s.last[2])
                if step > 300.0 * min(dt, .05) + 8.0 + (420.0 * dt if doorway else 0.0): s.fault('jumps', '%.0f cm in one picture to x %.0f y %.0f' % (step, x, y))
                g0, g1 = s.ground(s.last[0], s.last[1], s.last[4]), s.ground(x, y, A['deck'])          # the floor under him before and now
                if abs(g1 - g0) > 1.3 * step + 25.0: s.fault('falls off the stairs', 'the floor under him goes from %.0f to %.0f in one picture, x %.0f y %.0f' % (g0, g1, x, y))
        st = P['stairs']; ground = (P['floor'], P['up']) if P['two'] else (P['floor'],)
        if foot and not (st and st[0] - 30 <= x <= st[1] + 30 and y > 0):
            off = min(abs(z - EYE - g) for g in ground); s.slow = s.slow + dt if off > 12 else 0.0
            if s.slow > 1.0 and not (doorway and y < -90): s.fault('floats or sinks', 'eye %.0f over the road at x %.0f y %.0f' % (z, x, y))
        s.last = (x, y, z, foot, A['deck'])
    def ground(s, x, y, deck):
        P = s.P; st = P['stairs']
        if st and st[0] <= x <= st[1] and y >= st[2]: return P['floor'] + (P['up'] - P['floor']) * (x - st[0]) / (st[1] - st[0])
        return P['up'] if deck else P['floor']
    # -------------------------------------------------------------- what he wants
    def nodes(s):
        P = s.P; N = [('back', (P['rear'] + 125.0, 0.0), 0), ('middle', (s.q.uniform(P['rear'] + 130, s.door - 20), 0.0), 0), ('door', (s.door, 0.0), 0)]
        if P['two']: N += [('up back', (P['rear'] + 125.0, 0.0), 1), ('up front', (P['front'] - 90.0, 0.0), 1)]
        return N
    def go(s, xy, deck):
        """the way there as a list of points: along the gangway and by the stairs"""
        P = s.P; x, y, z = s.rel(); st = P['stairs']; at = AB.A['deck']; L = []
        if st and st[0] <= x <= st[1] and y >= st[2] - 25:          # he is on the stairs
            ym = (st[2] + P['wall']) / 2; L = [(st[0] - 14.0, ym), (st[0] - 14.0, 0.0)] if deck == 0 else [(st[1] + 14.0, ym), (st[1] + 14.0, 0.0)]; at = deck
        elif abs(y) > 24: L = [(max(x, P['rear'] + 110.0), 0.0)]          # from the back row first forwards, its middle seat is in the way
        if at != deck and st:
            ym = (st[2] + P['wall']) / 2; up = [(st[0] - 14.0, 0.0), (st[0] - 14.0, ym), (st[1] + 14.0, ym), (st[1] + 14.0, 0.0)]; L += up if deck else up[::-1]
        return L + [xy]
    def choose(s):
        q = s.q; A = AB.A; r = q.random(); s.stuckt = 0.0; s.sp = None
        if S['bus'] is None: s.act = ('in' if q.random() < .8 else 'b', q.uniform(3, 7)); return
        if r < .40 and A['at'] is not None and (not A['foot'] or A['to'] is not None): s.act = ('press W', .7)          # first on his feet, then he plans his way
        elif r < .40: n = q.choice(s.nodes()); s.path = s.go(n[1], n[2]) if A['at'] is not None else []; s.act = ('go', 40.0) if s.path else ('press W', .3)
        elif r < .60: s.act = ('wander', q.uniform(.5, 5)); s.keys = q.choice(({'W'}, {'S'}, {'A'}, {'D'}, {'W', 'A'}, {'W', 'D'}, {'S', 'D'}, {'W', 'LeftShift'}, {'W', 'A', 'LeftShift'})); s.spin = q.uniform(-120, 120)
        elif r < .72: s.act = ('V', q.uniform(.4, 2))
        elif r < .80: s.act = ('E', q.uniform(.4, 2))
        elif r < .84: s.act = ('B', q.uniform(.5, 2))
        elif r < .93: s.act = ('out', q.uniform(2, 6))
        else: s.act = ('idle', q.uniform(.5, 4))
    def run(s, secs):
        q = s.q; dt = 0.02; plan = 0.0; pressed = False
        s.event = (q.uniform(4, secs), q.choice(('vanish', 'swap', 'swap', 'jump'))) if q.random() < .30 else None
        s.want = 0.0; until = q.uniform(5, 16); s.choose()
        while s.t < secs and not s.faults:
            dt = q.uniform(.004, .25) if s.fps == 'mixed' else 1.0 / s.fps
            if s.t > until:          # the bus: stands, drives, bends, brakes
                if s.want > 0 and q.random() < .45: s.want = 0.0; s.acc = q.choice((1.2, 2.5, 6.0)); until = s.t + q.uniform(4, 14)
                else: s.want = q.uniform(3, 14); s.acc = q.uniform(.8, 1.8); s.turn = q.choice((0.0, 0.0, q.uniform(-25, 25))); until = s.t + q.uniform(2, 9)
            if s.event and s.t > s.event[0] and S['bus'] is s.bus:
                what = s.event[1]; s.event = None; at = list(AB.A['at']) if AB.A['at'] else None
                if s.tell: print('%7.2f  the bus: %s' % (s.t, what))
                if what == 'vanish': U.GAME.remove(s.bus); s.gone = s.t; s.p.detach_from_actor(); return s.after()
                if what == 'swap':
                    old = s.bus; new = U.StaticMeshActor(old.static_mesh_component.m.n, tuple(old.loc), old.yaw, 'Bus 1'); U.GAME.remove(old); s.p.detach_from_actor(); foot, deck = AB.A['foot'], AB.A['deck']
                    for _ in range(int(q.choice((0.0, .1, .8)) / dt)): TICK(w, s.pc, s.p, dt, False, False, False)          # for a moment there is none
                    U.GAME.append(new); s.bus = new; n = 0
                    while S['bus'] is not new and n < 200: TICK(w, s.pc, s.p, dt, False, False, False); n += 1; s.t += dt
                    if S['bus'] is not new: s.fault('left behind when the hour changed the bus', ''); return
                    TICK(w, s.pc, s.p, dt, False, False, False); x, y, z = s.rel()
                    if at and math.dist((x, y), at[:2]) > 60.0: s.fault('put on another seat when the hour changed the bus', 'he was at x %.0f y %.0f deck %d and is at x %.0f y %.0f' % (at[0], at[1], deck, x, y)); return
                    s.last = None
                if what == 'jump': s.bus.loc[0] += 20000.0; s.last = None
            kind, left = s.act
            if kind == 'go':
                if S['bus'] is None or AB.A['at'] is None: s.act = ('idle', 0.0); continue
                x, y, z = s.rel(); tx, ty = s.path[0]; d = math.hypot(tx - x, ty - y)
                if d < 9.0:
                    s.path.pop(0); s.stuckt = 0.0; s.sp = None
                    if not s.path: s.act = ('idle', 0.0); s.pc.keys = set()
                else:
                    s.pc.keys = {'W'}; s.pc.yaw = s.bus.yaw + math.degrees(math.atan2(ty - y, tx - x)); s.stuckt += dt
                    if s.stuckt > 4.0 or s.sp is None:
                        if s.sp is not None and math.hypot(x - s.sp[0], y - s.sp[1]) < 15.0: s.fault('stuck', 'at x %.0f y %.0f deck %d on the way to x %.0f y %.0f' % (x, y, AB.A['deck'], tx, ty)); break
                        s.stuckt = 0.0; s.sp = (x, y)
                s.tick(dt); s.act = (s.act[0], s.act[1] - dt)
            else:
                b = False; press = set()
                if kind == 'wander': s.pc.keys = set(s.keys); s.pc.yaw += s.spin * dt
                elif kind == 'in':
                    x, y, z = s.rel() if s.bus in U.GAME else (0, 0, 0); s.pc.keys = {'W'}; s.pc.yaw = s.bus.yaw + math.degrees(math.atan2(-y - 60.0, s.door - x))
                elif kind == 'out': s.pc.keys = {'W'}; s.pc.yaw = s.bus.yaw - 90.0
                elif kind == 'press W': s.pc.keys = {'W'}
                else: s.pc.keys = set()
                if kind in ('V', 'E') and not pressed: press = {kind}; pressed = True
                if kind in ('B', 'b') and not pressed: b = True; pressed = True; s.bb = s.t + 60.0
                s.tick(dt, b, press); s.act = (kind, left - dt)
            if s.act[1] <= 0.0:
                s.choose(); pressed = False
                if s.tell: r = s.rel(); print('%7.2f  bus %.1f m/s; %s; at x %.0f y %.0f z %.0f deck %d foot %s; next: %s' % (s.t, s.v, 'on board' if S['bus'] else 'outside', r[0], r[1], r[2], AB.A['deck'], AB.A['foot'], s.act[0]))
        if not s.faults: s.finish(dt)
    def after(s):
        """the bus has gone with him in it: within 3 s he stands on the road where it was"""
        loc = list(s.bus.loc)
        for _ in range(150): s.pc.keys = set(); TICK(w, s.pc, s.p, .02, False, False, False)
        l = s.p.get_actor_location(); d = math.hypot(l.x - loc[0], l.y - loc[1])
        if AB.A['off'] or aboard_fixed.A['off']: s.fault('switched itself off', U.WARN[-1][:90] if U.WARN else '')
        if S['bus'] is not None and S['bus'] is s.other: return          # it vanished in the middle of the other one, which has taken him along
        if S['bus'] is not None or s.p.par is not None: s.fault('the bus has gone and he is still in it', '')
        elif s.pc.ignore: s.fault('cannot walk after the bus has gone', '')
        elif d > 1200 or not 1000 < l.z < 1330: s.fault('the bus has gone and he is somewhere else', '%.0f m away, %.0f cm up' % (d / 100, l.z - 1000))
    def finish(s, dt):
        """the bus stops: whoever is in it must get to the door and out within a minute"""
        if S['bus'] is None: return
        s.want = 0.0; s.acc = 2.5; dt = min(dt, .05); s.pc.keys = set(); s.bb = -9.0; S['bell'] = False
        while s.v > 0: s.tick(dt)
        t0 = s.t
        if AB.A['at'] is None or not AB.A['foot'] or AB.A['to'] is not None:
            s.pc.keys = {'W'}
            for _ in range(int(1.2 / dt)): s.tick(dt)
        if S['bus'] is None or AB.A['at'] is None: return
        s.path = s.go((s.door, 0.0), 0) + [(s.door, -400.0)]; s.pc.keys = {'W'}
        while S['bus'] is not None and s.t < t0 + 60 and not s.faults:
            x, y, z = s.rel(); tx, ty = s.path[0]
            if math.hypot(tx - x, ty - y) < 9.0 and len(s.path) > 1: s.path.pop(0); continue
            s.pc.yaw = s.bus.yaw + math.degrees(math.atan2(ty - y, tx - x)); s.tick(dt)
        if S['bus'] is not None and not s.faults: x, y, z = s.rel(); s.fault('cannot get out of a bus that stands', 'after a minute at x %.0f y %.0f deck %d' % (x, y, AB.A['deck']))

def reach(kind):
    """from the door on foot in steps of 5 cm: which seats can he sit on, which part of the bus can he get to and back from?"""
    P = AB.plan(kind); start = (round((P['door'][0] + P['door'][1]) / 2 / 5), -8, 0); seen = {start}; todo = [start]; back = {}
    def nxt(c):
        x, y, d = c
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy); o = (x * 5.0, y * 5.0); a = (n[0] * 5.0, n[1] * 5.0)
            if not AB.free(P, a[0], a[1], d, o): continue
            dd = d; st = P['stairs']
            if st and st[0] <= o[0] <= st[1] and o[1] >= st[2] - AB.BODY and not st[0] <= a[0] <= st[1]: dd = 1 if a[0] > st[1] else 0
            yield (n[0], n[1], dd)
    while todo:
        c = todo.pop()
        for n in nxt(c):
            back.setdefault(n, []).append(c)
            if n not in seen: seen.add(n); todo.append(n)
    home = {start}; todo = [start]
    while todo:
        for n in back.get(todo.pop(), ()):
            if n not in home: home.add(n); todo.append(n)
    miss = []; C = [(x * 5.0, y * 5.0, d) for x, y, d in seen & home]
    for q in P['seats']:
        near = [c for c in C if c[2] == q[3] and math.hypot(c[0] - q[0], c[1] - q[1]) < 240.0]; ok = False; inner = [o for o in P['seats'] if o[3] == q[3] and abs(o[0] - q[0]) < 25.0 and o[1] * q[1] > 0 and abs(o[1]) < abs(q[1]) - 10.0]
        for c in random.Random(1).sample(near, min(60, len(near))):
            look = math.degrees(math.atan2(q[1] - c[1], q[0] - c[0])); E = [o for o in P['seats'] if o[3] == c[2] and math.hypot(o[0] - c[0], o[1] - c[1]) < 250.0]
            n = min(E, key=lambda o: math.hypot(o[0] - c[0], o[1] - c[1]) + 2.0 * abs((math.degrees(math.atan2(o[1] - c[1], o[0] - c[0])) - look + 180.0) % 360.0 - 180.0))
            if n == q or n in inner: ok = True; break
        if not ok: miss.append(q)
    trap = len(seen - home); inside = sum(1 for x, y, d in seen if any(o[3] == d and abs(x * 5.0 - o[0]) < 20 and abs(y * 5.0 - o[1]) < 20 for o in P['seats']))
    return len(P['seats']), miss, len(seen), trap, inside

def main(count, first):
    t0 = time.perf_counter(); tot = collections.Counter(); ex = {}; bad = 0
    print('%s: who gets where, in steps of 5 cm from the door' % NAME)
    for k in KINDS:
        n, miss, seen, trap, inside = reach(k); print('  %-7s seats %2d, out of reach %d %s; places to stand %4d, without a way back %d, inside a seat %d' % (k, n, len(miss), miss[:2], seen, trap, inside)); tot['reach'] += len(miss) + trap + inside
    for seed in range(first, first + count):
        s = Scene(seed); s.run(s.q.uniform(20, 60))
        if s.faults: bad += 1
        for k, v in s.faults.items(): tot[k] += 1; ex.setdefault(k, []).append((seed, v))
    print('%s: %d scenes, %d with a fault, %.0f s' % (NAME, count, bad, time.perf_counter() - t0))
    for k, l in sorted(ex.items(), key=lambda z: -len(z[1])): print('  %-52s %4d   e.g. %s' % (k, len(l), '; '.join('seed %d: %s' % e for e in l[:2])))
    return bad
if __name__ == '__main__':
    a = sys.argv[2:]
    if a[:1] == ['one']: s = Scene(int(a[1]), True); print(s.kind, s.fps, s.P['door'], s.P['stairs']); s.run(s.q.uniform(20, 60)); print(s.faults or 'no fault')
    else: sys.exit(1 if main(int(a[0]) if a else 3000, int(a[1]) if len(a) > 1 else 0) else 0)
