"""python3 walk_bus_r3.py [kind ...]     one long walk through each kind of bus (all ten without a name), after walk_bus.py; -v tells every line of it
python3 walk_bus_r3.py cost             what the module costs in one picture: ride_r2 alone, and with it
In at the door, to the back over the two steps, into the wheelchair's bay, up the stairs and to both ends of the upper deck, not into the stairs from the side and not off them, down again, the door while it drives, on every seat on foot and up again, out at the stop.
It walks the ways of t_bus_r3.py and under its judge: whoever comes too near to anything solid, jumps, falls or floats has failed."""
import math, sys, time
TELL = '-v' in sys.argv; sys.argv = [a for a in sys.argv if a != '-v']
import t_bus_r3 as Q
T, AB, S, U = Q.T, Q.AB, Q.S, Q.U; ALL = list(T.KINDS)
class Walk(Q.Scene):
    def __init__(s, kind):
        T.KINDS = [kind]; super().__init__(1); s.dt = 1 / 40.0; s.fps = 40; s.bad = []
        if s.other is not None: U.GAME.remove(s.other); s.other = None
    def say(s, what, ok=True):
        if not ok: s.bad.append(what)
        if TELL or not ok: x, y, z = s.rel(); print('   %-58s %s at x %4.0f y %4.0f z %4.0f deck %d%s' % (what, 'yes' if ok else 'NO ', x, y, z, AB.A['deck'], '  (%s)' % s.faults if s.faults else ''))
    def let(s, secs, **k):
        for i in range(round(secs / s.dt)): s.tick(s.dt, **(k if i == 0 else {}))
    def to(s, L, secs=60.0):
        """W towards one point after the other; True when he gets there"""
        t = s.t + secs
        while L and s.t < t and not s.faults and S['bus'] is not None:
            x, y, z = s.rel()
            if math.hypot(L[0][0] - x, L[0][1] - y) < 8.0: L = L[1:]; continue
            s.pc.keys = {'W'}; s.pc.yaw = s.bus.yaw + math.degrees(math.atan2(L[0][1] - y, L[0][0] - x)); s.tick(s.dt)
        s.pc.keys = set(); s.let(.6); return not L
    def way(s, xy, deck): return s.to(s.go(xy, deck))
    def stands(s, floor):
        """does he stand on this floor?  His eye is 165 over it, or 14 under the ceiling where that is lower: after solid_r3.py, not after the module"""
        q = Q.SOLID[s.kind]; return abs(s.rel()[2] - min(floor + Q.EYE, (q.zu if AB.A['deck'] else q.zc) - 14.0)) < 1.5
def walk(kind):
    s = Walk(kind); P = s.P; q = Q.SOLID[kind]; N = {n[0]: n for n in s.nodes()}; near = lambda a, b: abs(a - b) < 1.5
    s.pc.keys = {'W'}; s.pc.yaw = s.bus.yaw + 90.0
    for _ in range(200):
        s.tick(s.dt)
        if S['bus'] is not None and s.rel()[1] > -60: break
    s.pc.keys = set(); s.let(.8); s.say('walks in at the door and stands there', S['bus'] is s.bus and AB.A['foot'] and s.stands(q.low))
    s.say('to the back, over the two steps', s.way(*N['back'][1:]) and s.stands(q.high)); s.say('into the bay for wheelchairs', s.way(*N['bay'][1:]) and s.stands(q.low)); s.say('back to the door', s.way(*N['door'][1:]))
    if P['two']:
        W = s.stairs(); st = P['stairs']; ym = sum(st['flights'][-1]['y']) / 2; xm = sum(st['well']) / 2
        s.way((min(W[0][0], xm), 0.0), 0); e = s.to([(xm, 0.0), (xm, ym)], 5.0); s.say('from below into the stairs from the side: not possible', not e and AB.A['deck'] == 0 and not AB.A['on'])
        s.say('up the stairs', s.way(W[-1], 1) and s.stands(q.up)); s.say('to the front upstairs', s.way(*N['up front'][1:]) and AB.A['deck'] == 1); s.say('to the back upstairs', s.way(*N['up back'][1:]) and s.stands(q.up))
        s.to([(xm, 0.0)]); e = s.to([(xm, ym)], 5.0); s.say('from above over the guard into the stairs: not possible', not e and AB.A['deck'] == 1 and not AB.A['on'])
        L = s.go(W[0], 0); s.to(L[:-2] if st['forward'] else L[:-1]); half = [xm, ym]; s.say('down the stairs and to the door', s.way(*N['door'][1:]) and s.stands(q.low))
        s.to(W[1:2] if st['forward'] else [W[1]]); s.to([half], 9.0); on = AB.A['on']; e = s.to([(xm, 0.0)], 4.0); s.say('from the middle of the stairs through the board: not possible', on and not e and AB.A['on']); s.say('and down again', s.way(*N['door'][1:]) and s.stands(q.low))
    s.way(*N['door'][1:]); s.want = 6.0; s.acc = 1.2; s.turn = 4.0; s.let(5.0); e = s.to([(s.door, -300.0)], 4.0); s.say('it drives: the door stays shut', not e and S['bus'] is s.bus and s.rel()[1] > -P['wall'] + 20.0)
    done = 0
    for q in P['seats']:          # (q from here on: the seat) on every seat, on foot from the gangway, while it drives
        inner = sorted((o for o in P['seats'] if o[3] == q[3] and abs(o[0] - q[0]) < 25 and o[1] * q[1] > 0 and abs(o[1]) < abs(q[1]) - 10), key=lambda o: abs(o[1])); a = (inner or [q])[0]
        if not s.way((max(s.rear[q[3]] + 2.0, min(q[0], P['front_up' if q[3] else 'front'] - 6.0)), 0.0), q[3]): s.say('to the gangway beside the seat at x %.0f y %.0f' % (q[0], q[1]), False); break
        x, y, z = s.rel(); s.pc.yaw = s.bus.yaw + math.degrees(math.atan2(a[1] - y, a[0] - x)); s.let(1.2, press=('V',))
        for _ in inner: s.let(1.2, press=('V',))          # V again: one seat over, towards the window
        sat = math.dist(s.rel(), q[:3]) < 1.0; s.let(1.2, press=('E',)); up = AB.A['foot'] and AB.A['to'] is None and near(s.rel()[2], AB.eye(P, *s.rel()[:2], q[3])); done += sat and up
        if not (sat and up): s.say('sits on the seat at x %.0f y %.0f deck %d and gets up' % (q[0], q[1], q[3]), False)
        if s.faults: break
    s.say('sat on %d of %d seats and got up again' % (done, len(P['seats'])), done == len(P['seats'])); s.way(*N['door'][1:]); s.want = 0.0; s.acc = 2.5; s.let(8.0); s.to([(s.door, -400.0)], 6.0); s.let(1.0)
    s.say('it stands: out through the door', S['bus'] is None and s.rel()[1] < -P['wall'] - 10); warn = [x for x in U.WARN if 'true inside' not in x and 'light inside' not in x]; s.say('no warning, nothing switched off', not warn and not AB.A['off'])
    print('%-7s %s: %d seats, %.0f s on board%s' % (kind, 'FINE' if not s.bad and not s.faults else 'NOT WELL', len(P['seats']), s.t, '' if not s.faults else '  %s' % s.faults)); return not s.bad and not s.faults
def cost():
    """sitting still, and walking to and fro on the upper deck and on the stairs, 60 pictures a second"""
    for kind in ('lion', 'redd', 'south'):
        for what in ('ride_r2 alone, sitting', 'walking'):
            s = Walk(kind); s.dt = 1 / 60.0; s.pc.keys = {'W'}; s.pc.yaw = s.bus.yaw + 90.0; L = []
            for _ in range(300): s.tick(s.dt)
            tick = T.RR.tick if what != 'walking' else T.TICK; T.AB.A.update(at=None if what != 'walking' else T.AB.A['at']); W = []
            for i in range(6000):
                if what == 'walking':
                    if not W: W = s.go(s.q.choice(s.nodes())[1:][0], s.q.choice((0, 1)) if s.P['two'] else 0)
                    x, y, z = s.rel()
                    if math.hypot(W[0][0] - x, W[0][1] - y) < 9.0 or i % 600 == 0: W.pop(0)
                    s.pc.keys = {'W'}
                    if W: s.pc.yaw = s.bus.yaw + math.degrees(math.atan2(W[0][1] - y, W[0][0] - x))
                else: s.pc.keys = set()
                t = time.perf_counter(); tick(T.w, s.pc, s.p, s.dt, False, False, False); L.append(time.perf_counter() - t)
            L.sort(); print('%-6s %-24s %.4f ms a picture, 95 in 100 under %.4f, the slowest %.3f' % (kind, what, 1e3 * sum(L) / len(L), 1e3 * L[int(.95 * len(L))], 1e3 * L[-1]))
if __name__ == '__main__':
    if Q.ARGS[:1] == ['cost']: sys.exit(cost())
    ok = [walk(k) for k in (Q.ARGS or ALL)]; print('%d of %d kinds are fine' % (sum(ok), len(ok))); sys.exit(0 if all(ok) else 1)
