"""python3 test_signals.py [module]   (default: both)   A fault: a lamp shows yellow or green while the timetable says
red, or while a train is in the stretch behind it."""
import bisect, importlib, json, random, sys, types
import unreal

D = json.load(open('rail_signals.json', encoding='utf-8'))
DAY = {k: ([q[0] for q in v], [q[1] for q in v]) for k, v in D['day'].items()}
NEXT = dict(U455='U532', U532='U624', D715='D578', D578='D486', D486='D409')          # D532 never changes


def data(n, t):
    T, C = DAY[n]
    return C[max(0, bisect.bisect_right(T, t % 86400.0) - 1)]


def reds(n):
    T, C = DAY[n]
    return [T[i] for i in range(1, len(T)) if C[i] == 'R' and C[i - 1] != 'R']


# a train is in n's stretch from when n turns red until the signal ahead turns red behind it
IN = {n: [(a, reds(m)[bisect.bisect_right(reds(m), a)]) for a in reds(n) if bisect.bisect_right(reds(m), a) < len(reds(m))] for n, m in NEXT.items()}


def occupied(n, t):
    L = IN.get(n, ())
    i = bisect.bisect_right(L, (t % 86400.0, 1e9)) - 1
    return i >= 0 and t % 86400.0 < L[i][1]


class Game:
    """the clock of the buses, the sound script's copy of it, and the lamps"""
    def __init__(s, name, parts=None):
        unreal.MISSING.clear(); unreal.WARNINGS.clear()
        s.t = 0.0; s.clock_on = True; s.sound_dead = False; s.clk = None; s.ask = 0.0
        s.new_world(parts)
        ride = types.ModuleType('ride_r2'); ride._clock = lambda w: s.t if s.clock_on else None; sys.modules['ride_r2'] = ride
        s.sound = types.ModuleType('sound_r2'); s.sound.S = dict(clk=None); sys.modules['sound_r2'] = s.sound
        sys.modules.pop(name, None); s.m = importlib.import_module(name)
        s.bad = 0; s.run = 0.0; s.longest = 0.0

    def new_world(s, parts=None):
        for a in unreal.ACTORS:
            if a.comp: a.comp.dead = True
        unreal.ACTORS[:] = [unreal.Actor(n, parts.get(n, True) if parts else True) for n in DAY]
        s.w = unreal.World()

    def picture(s, dt, moving=True):
        if moving: s.t = (s.t + dt) % 86400.0
        if not s.sound_dead:          # sound_r2._clock: adds dt, asks the player once a second
            if s.clk is not None: s.clk += dt
            s.ask -= dt
            if s.ask <= 0.0:
                s.ask = 1.0; q = s.t if s.clock_on else None
                if q is None or s.clk is None or abs(q - s.clk) > .25: s.clk = q
            s.sound.S['clk'] = s.clk
        s.m.tick(s.w, dt)
        wrong = False
        for a in unreal.ACTORS:
            if a.comp and not a.comp.dead and a.comp.shown in 'YG' and (not s.clock_on or data(a.name, s.t) == 'R' or occupied(a.name, s.t)):
                wrong = True
        if wrong: s.bad += 1; s.run += dt; s.longest = max(s.longest, s.run)
        else: s.run = 0.0

    def play(s, seconds, fps=20):
        for _ in range(int(seconds * fps)): s.picture(1.0 / fps)


def whole_day(name):
    g = Game(name); g.play(86400); return g


def jumps(name):
    g = Game(name); r = random.Random(1)
    for _ in range(3000):
        g.t = r.uniform(21000, 86000) if r.random() < .5 else max(0, g.t + r.uniform(-900, 900))
        g.play(r.uniform(.05, 3.0), r.choice((20, 45, 60, 144)))
    return g


def midnight(name):
    g = Game(name); g.t = 86300.0; g.play(400); g.t = 100.0; g.play(5); g.t = 86399.0; g.play(30); return g


def sound_stops(name):
    """the sound script falls silent: its copy of the clock stands still (also what an old-train ride without sound does)"""
    g = Game(name); g.t = 22000.0; g.play(20); g.sound_dead = True; g.play(3600); return g


def older_trains(name):
    """same timetable, same clock: switching only moves the clock the way the T key does"""
    g = Game(name); r = random.Random(2); g.t = 30000.0
    for _ in range(200):
        g.play(r.uniform(1, 20)); g.t = r.choice((g.t, g.t - g.t % 3600 + 1800, 61200.0))
    return g


def actor_without_mesh(name):
    g = Game(name, parts={'U624': False}); g.t = 21000.0; g.play(5000); return g


def actor_dies(name):
    g = Game(name); g.t = 23120.0; g.play(20); unreal.ACTORS[3].comp.dead = True; g.play(3600); return g


def paint_missing(colour):
    def go(name):
        g = Game(name); unreal.MISSING.add('/Game/Bracknell_v3/Town_v4_3/Rail_signals_20261228/MI_T43_rail_' + colour)
        g.t = 21000.0; g.play(7200); return g
    go.__name__ = 'paint_missing_' + colour
    return go


def play_again(name):
    g = Game(name); g.t = 23140.0; g.play(10); g.new_world(); g.t = 40000.0; g.play(3600); return g


def clock_goes(name):
    g = Game(name); g.t = 23140.0; g.play(10); g.clock_on = False; g.play(60); return g


ALL = [whole_day, jumps, midnight, sound_stops, older_trains, actor_without_mesh, actor_dies,
       paint_missing('red'), paint_missing('yellow'), paint_missing('green'), play_again, clock_goes]

if __name__ == '__main__':
    both = {n for n, L in DAY.items()}
    early = [(n, a) for n, m in NEXT.items() for a, b in IN[n] for t in (a, (a + b) / 2, b - .1) if data(n, t) != 'R']
    print('timetable alone: %d stretches looked at, %d times not red with a train in it' % (sum(map(len, IN.values())), len(early)))
    for name in sys.argv[1:] or ['rail_signals_r1', 'rail_signals_fixed']:
        print('---', name)
        for f in ALL:
            g = f(name)
            if f is whole_day:
                changed = sum(a.comp.shown == data(a.name, g.t) for a in unreal.ACTORS)
                assert changed == len(DAY), 'lamps do not follow the day'
            right = sum(bool(a.comp) and not a.comp.dead and a.comp.shown == data(a.name, g.t) for a in unreal.ACTORS)
            print('%-22s pictures wrong %7d, longest %8.2f s, lamps right at the end %d/8%s' % (f.__name__, g.bad, g.longest, right, '   warnings %d' % len(unreal.WARNINGS) if unreal.WARNINGS else ''))
