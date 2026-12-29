"""5,000 short random scenes of boarding.   python3 fuzz_aboard.py [module] [scenes] [first seed]
module: aboard_r1 (default) or aboard_fixed.  Every scene is rebuilt from its seed alone."""
import contextlib, io, importlib, math, os, random, sys, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else 'aboard_r1'
import unreal as U

U.SystemLibrary.sphere_trace_single = staticmethod(lambda *a: None)          # the stand-in has no walls to the sides


class World:
    def get_path_name(s): return '/w'


w = World()
W7 = types.ModuleType('walk_r7'); W7.S = {}; W7.fly = lambda *a: None
sys.modules['walk_r7'] = W7


def jump(pc, p, s):
    p.set_actor_location(U.Vector(s[1], s[2], s[3]), False, True)


W7.jump = jump
sys.modules['aboard_r1'] = importlib.import_module(MOD)
import ride_r2 as RR
import ride_r1 as R1
SK = RR.ABOARD
FRESH = dict(at=None, to=None, foot=True, t=0.0, down=set(), off=False, bus=None)
SETS = dict(t701=('SM_Train701_DM', 'SM_Train701_M', 2000.0, 473.0), t458=('SM_Train458_DM', 'SM_Train458_M', 2000.0, 472.0),
            t165B=('SM_Train165B_DM', 'SM_Train165B_M', 2340.0, 487.0))
T2 = 700.0          # the second track


class Line:
    """the track: an arc of radius R (huge = straight).  s along, t to the right"""
    def __init__(s, R): s.R = R

    def xy(s, a, t):
        q = a / s.R
        return (s.R - t) * math.sin(q), s.R - (s.R - t) * math.cos(q)

    def st(s, x, y):
        return s.R * math.atan2(x, s.R - y), s.R - math.hypot(x, s.R - y)


class Train:
    def __init__(s, G, kind, track, d, older=False):
        dm, m, gap, _ = SETS[kind]
        s.track = track; s.d = d; s.v = 0.0; s.acc = 0.0; s.vmax = 2500.0; s.gap = gap
        s.cars = [U.StaticMeshActor(n, (0, 0, 0), 0.0, 'c') for n in (dm, m, m)]
        s.off = [gap, 0.0, -gap]
        U.GAME.extend(s.cars); G.trains.append(s); s.place(G)

    def along(s, i): return s.d + s.off[i] * (1 if s.track == 0 else -1)

    def place(s, G):
        for i, a in enumerate(s.cars):
            x, y = G.line.xy(s.along(i), 0.0 if s.track == 0 else T2)
            a.loc = [x, y, 7400.0]; a.yaw = math.degrees(s.along(i) / G.line.R) + (0.0 if s.track == 0 else 180.0)


class Scene:
    def __init__(s, seed):
        r = s.r = random.Random(seed); s.seed = seed
        U.GAME.clear(); U.FLOORS.clear(); U.SAID.clear(); U.WARN.clear()
        SK.A.clear(); SK.A.update(FRESH, down=set()); R1.reset(); R1.S.update(kind='', mesh='', name='', seat=0, at=None)
        s.kind = r.choice(list(SETS)); s.line = Line(r.choice((1e8, 1e8, 30000.0, -30000.0, 45000.0)))
        s.trains = []; s.plat = U.StaticMeshActor('SM_Walk', (0, 0, 0)); s.track = U.StaticMeshActor('SM_Track', (0, 0, 0))
        s.first = Train(s, s.kind, 0, 0.0)
        if r.random() < .35: Train(s, r.choice(list(SETS)), 1, r.uniform(-500, 500))
        s.side2 = r.random() < .5          # a platform on the other side of the first train too, further on
        U.FLOORS.append(s.ground)
        s.keys = keys = set()

        class PC:
            rot = U.Rotator(); ig = False
            def is_input_key_down(q, k): return k.k in keys
            def get_control_rotation(q): return U.Rotator(yaw=q.rot.yaw, pitch=q.rot.pitch)
            def set_control_rotation(q, v): q.rot = v
            def set_ignore_move_input(q, v): q.ig = v
            def reset_ignore_move_input(q): q.ig = False
        s.pc = PC()
        _, _, s.gap, s.door = SETS[s.kind]
        s.car = r.choice((0, 1, 1, 2)); s.dx = r.choice((-s.door, s.door))
        x, y = s.line.xy(s.first.along(s.car) + s.dx + r.uniform(-25, 25), -r.uniform(170, 230))
        s.p = U.Actor(at=(x, y, 7645.0)); s.fps = r.uniform(20, 144); s.time = 0.0; s.log = []
        s.inside_t = 0.0; s.left = False; s.faults = {}; s.last = None; s.bpress = False

    def ground(s, x, y):
        a, t = s.line.st(x, y); L = [(7380.0, s.track)]
        first = -900 <= t <= -148 and any(c - 3500 < a < c + 3500 for c in (0, 30000, 60000))
        other = s.side2 and 148 <= t <= 500 and 26500 < a < 33500
        second = T2 + 148 <= t <= T2 + 900 and -3500 < a < 3500
        if first or other or second: L.append((7480.0, s.plat))
        for T in s.trains:
            for c in T.cars:
                q = U.MathLibrary.inverse_transform_location(c.get_actor_transform(), U.Vector(x, y, 0))
                lo, hi = SK.ENDS[c.static_mesh_component.get_editor_property('static_mesh').get_name()]
                if lo - 20 <= q.x <= hi + 20 and abs(q.y) < 130: L.append((7515.0, c))
        return L

    def fault(s, name, more=''):
        s.faults.setdefault(name, '%.2f s, %.0f pictures a second %s' % (s.time, s.fps, more))

    def local(s):
        b = R1.S['bus']
        return U.MathLibrary.inverse_transform_location(b.get_actor_transform(), s.p.get_actor_location())

    def mytrain(s, body):
        return next((T for T in s.trains if body in T.cars), None)

    def frame(s, press=(), b=False):
        dt = 1.0 / s.fps
        if s.r.random() < .002: dt = s.r.uniform(.1, .4)          # a hitch
        s.time += dt
        for T in s.trains:
            T.v = max(0.0, min(T.vmax, T.v + T.acc * dt)); T.d += T.v * dt * (1 if T.track == 0 else -1); T.place(s)
        S = R1.S; p = s.p; keys = s.keys; pc = s.pc
        was = S['bus']; train = s.mytrain(was) if was is not None else None
        prev = None
        if was is not None and SK.A['at'] is not None and train is not None: prev = s.local()
        bell = S['bell']
        for k in press: keys.add(k)
        rode = RR.tick(w, pc, p, dt, b, 'V' in press, 'LeftShift' in keys)
        for k in press: keys.discard(k)
        if not rode:
            f = ('W' in keys) - ('S' in keys); side = ('D' in keys) - ('A' in keys)
            q = p.get_actor_location()
            if (f or side) and p.par is None:
                y = math.radians(pc.rot.yaw); h = math.hypot(f, side); v = 170 * min(dt, .1) / h
                p.set_actor_location(U.Vector(q.x + (f * math.cos(y) - side * math.sin(y)) * v, q.y + (f * math.sin(y) + side * math.cos(y)) * v, q.z), 0, 0)
            if p.par is None:
                q = p.get_actor_location(); hit = U.SystemLibrary.line_trace_single(w, U.Vector(q.x, q.y, q.z - 25), U.Vector(q.x, q.y, q.z - 3000), 0, 0, 0, 0, 0)
                if hit: z = hit.to_tuple()[5].z + 165; p.set_actor_location(U.Vector(q.x, q.y, q.z + (z - q.z) * min(1, dt * 11)), 0, 0)
        s.bpress = b
        s.check(was, train, prev, b and bell, dt, bell)

    def check(s, was, train, prev, twice_b, dt, bell):
        S = R1.S; A = SK.A; p = s.p; now = S['bus']
        if A['off'] or U.WARN: s.fault('exception', str(U.WARN[:1]))
        if now is not None and A['at'] is not None and A['foot'] and A['to'] is None and s.mytrain(now) is not None:
            q = s.local(); m = S['mesh']; c, half = SK.limit(m, q.x); lo, hi = SK.ENDS[m]
            door = min(abs(q.x - d) for d in SK.DOORS[m]) < 61 and abs(q.y) <= 153
            if not (lo - 1 <= q.x <= hi + 31 and (abs(q.y) <= 106 or abs(q.y - c) <= half + 15 or door)): s.fault('carried along outside', '%s x %.0f y %.0f' % (m, q.x, q.y))
            if was is now and prev is not None and math.dist((q.x, q.y, q.z), (prev.x, prev.y, prev.z)) > 40 + 750 * min(dt, .15): s.fault('jumps about', '%.0f cm' % math.dist((q.x, q.y, q.z), (prev.x, prev.y, prev.z)))
        if was is not None and now is None and train is not None and prev is not None and not twice_b:          # walked out, or was put out
            moving = train.v > 12.0          # .12 m/s, the game's own idea of moving
            if moving: s.fault('out of a moving train', '%.0f cm/s, y %.0f' % (train.v, prev.y))
            q = p.get_actor_location(); hit = U.SystemLibrary.line_trace_single(w, U.Vector(q.x, q.y, q.z), U.Vector(q.x, q.y, q.z - 600), 0, 0, 0, 0, 0)
            if not moving and not s.bpress and not bell and (not hit or hit.to_tuple()[10].get_owner() is not s.plat): s.fault('put out where no platform is', 'from y %.0f' % prev.y)          # B gets one off anywhere a train stands: ride_r1 means it to
        # left behind: stood inside a standing train for long enough, then it left without him
        if now is None:
            q = p.get_actor_location(); inside = None
            for T in s.trains:
                for c in T.cars:
                    l = U.MathLibrary.inverse_transform_location(c.get_actor_transform(), q); m = c.static_mesh_component.get_editor_property('static_mesh').get_name()
                    if SK.ENDS[m][0] <= l.x <= SK.ENDS[m][1] and abs(l.y) <= 110 and 225 <= l.z <= 330: inside = T
            if inside is not None and inside.v == 0.0: s.inside_t += dt; s.last = inside
            elif s.last is not None and s.last.v > 30.0 and s.inside_t > .45 and not s.left:
                s.left = True; s.fault('left behind inside', 'had stood in it %.2f s' % s.inside_t)
            elif inside is None: s.inside_t = 0.0; s.last = None
        else: s.inside_t = 0.0; s.last = None

    def play(s, seconds, press=(), b=False):
        for i in range(max(1, int(seconds * s.fps))):
            s.frame(press if i == 0 else (), b and i == 0)

    # ------------------------------------------------------------ what happens
    def walk(s, yaw, seconds, keys=('W',)):
        b = R1.S['bus']; s.pc.rot = U.Rotator(yaw=yaw + (b.yaw if b is not None else s.first.cars[s.car].yaw))
        s.keys.clear(); s.keys.update(keys); s.play(seconds); s.keys.clear()

    def station(s, at=0.0):
        """the first train stands again, at a station"""
        T = s.first; T.v = T.acc = 0.0; T.d = at; T.place(s)

    def go(s):
        s.first.acc = s.r.choice((30.0, 60.0, 100.0, 150.0))

    def run(s):
        r = s.r; what = s.what = r.choice(('move off', 'doorway', 'bend', 'keys', 'next station', 'older', 'elsewhere', 'fast'))
        s.play(.3)
        if what == 'move off':
            when = r.uniform(0, 3.0); s.pc.rot = U.Rotator(yaw=90 + s.first.cars[s.car].yaw); s.keys.add('W')
            for i in range(int(4 * s.fps)):
                if i == int(when * s.fps): s.go()
                if i == int((when + r.uniform(0, 1.5)) * s.fps): s.keys.clear()
                s.frame()
            s.keys.clear(); s.play(1.0); return
        s.walk(90, r.uniform(1.3, 1.9))          # in through the door
        if what == 'doorway':
            s.walk(-90, r.uniform(0, .9)); s.play(r.uniform(.2, 1.2)); s.go(); s.play(r.uniform(0, 2))
            for _ in range(4): s.walk(r.choice((-90, 90, 0, 180)), r.uniform(.1, .8))
        elif what == 'bend':
            s.go(); s.play(1.0); s.walk(0 if r.random() < .5 else 180, 1.0); head = r.choice((0, 180))
            for _ in range(5): s.walk(head + r.uniform(-25, 25), r.uniform(.5, 3.0), r.choice((('W',), ('W', 'LeftShift'))))
        elif what in ('keys', 'older', 'elsewhere'):
            if r.random() < .7: s.go()
            for i in range(r.randint(4, 10)):
                q = r.random()
                if what == 'older' and i == 2: s.older()
                if what == 'elsewhere' and i == 2: s.elsewhere()
                if q < .2: s.play(.02, ('V',))
                elif q < .3: s.play(.02, ('E',))
                elif q < .38: s.play(.02, (), True)
                elif q < .46: s.first.acc = r.choice((-200.0, 100.0, 0.0))
                s.walk(r.choice((0, 90, -90, 180, r.uniform(-180, 180))), r.uniform(0, 1.0), r.sample(['W', 'A', 'S', 'D'], r.choice((0, 1, 1, 2))))
            if what != 'keys': s.play(3.0)
        elif what == 'next station':
            s.walk(-90, r.uniform(.3, 1.0)); s.go(); s.play(r.uniform(.3, 2.0))
            if r.random() < .5: s.walk(r.choice((-90, 90)), r.uniform(0, .6))
            s.station(30000.0); s.play(r.uniform(.8, 1.5))
            for _ in range(3): s.walk(r.choice((-90, 90)), r.uniform(.5, 1.6))
        elif what == 'fast':          # the clock running fast, or a very fast train
            s.first.vmax = 6000.0; s.first.v = r.uniform(4200, 6000); s.play(r.uniform(1, 2.5)); s.walk(-90, 1.5); s.walk(90, .8)
        s.stuck()

    def older(s):
        old = s.r.choice(('t458', 't165B', 't701')); T = s.first; d, v, a = T.d, T.v, T.acc
        for c in T.cars: U.GAME.remove(c)
        s.trains.remove(T); n = Train(s, old, 0, d); n.v, n.acc = v, a; s.first = n

    def elsewhere(s):
        """a new game pawn: walk_r7 lets go of the ride and he starts somewhere else"""
        x, y = s.line.xy(1500.0, -500.0); s.p = U.Actor(at=(x, y, 7645.0)); RR.reset(); s.pc.ig = False

    def stuck(s):
        S = R1.S; A = SK.A
        if S['bus'] is None or A['at'] is None or s.mytrain(S['bus']) is None: return
        start = (s.local().x, s.local().y); far = 0.0
        for yaw in (0, 180, 90, -90):
            if S['bus'] is None: return
            s.walk(yaw, 1.0)
            if S['bus'] is None or A['at'] is None: return
            q = s.local(); far = max(far, math.hypot(q.x - start[0], q.y - start[1]))
        if far < 10: s.fault('stuck', 'x %.0f y %.0f foot %s' % (start[0], start[1], A['foot']))


def scene(seed):
    s = Scene(seed)
    try:
        with contextlib.redirect_stdout(io.StringIO()): s.run()
    except Exception as e:
        s.fault('exception', '%s: %s' % (type(e).__name__, str(e)[:100]))
    return s


if __name__ == '__main__':
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 5000; first = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    count = {}; example = {}
    for seed in range(first, first + n):
        s = scene(seed)
        for k, v in s.faults.items():
            count[k] = count.get(k, 0) + 1
            if k not in example or s.time < example[k][0]: example[k] = (s.time, seed, getattr(s, 'what', '?'), s.kind, v)
    print('%s: %d scenes, %d faults' % (MOD, n, sum(count.values())))
    for k in sorted(count): print('  %-30s %5d   e.g. seed %d (%s, %s) at %s' % ((k, count[k]) + example[k][1:]))
