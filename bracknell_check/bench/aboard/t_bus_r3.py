"""python3 t_bus_r3.py [scenes 3000] [first seed 0] [cores: all]     the random scenes of job 21 (round2/t_bus.py) for aboard_bus_r3, in all ten kinds of bus
python3 t_bus_r3.py one SEED                            one scene, told step by step

What the bus and the player do is t_bus.py's: stops, drives, bends, brakes up to 6 m/s2, vanishes, is changed for the next hour's; he walks, sits, climbs, wanders, presses anything, 4 to 200 pictures a second.
New are the ways (both kinds of stairs, the wheelchair's bay, the places before the stairs) and the judge: solid_r3.py, boxes of everything solid built from the bodies' own numbers without a look at bus_rooms.json."""
import collections, math, multiprocessing, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.argv = ['t_bus.py', 'aboard_bus_r3']; sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'round2')]
import t_bus as T, solid_r3
AB, S, U, FX = T.AB, T.S, T.U, T.aboard_fixed; SOLID = {k: solid_r3.Solid(k) for k in T.KINDS}; EYE = 165.0
SEEN = collections.Counter(); LEAST = {}          # what was done in the scenes; the nearest anybody came to anything
class Scene(T.Scene):
    def __init__(s, seed, tell=False):
        super().__init__(seed, tell); AB.A.update(on=False, fall=False, seat=None, mesh=''); s.wait = 0.0; s.still_ = 0.0; s.climbs = False; s.ends()
    def ends(s): P = s.P; s.rear = [next(x for x in range(-400, 400) if AB.free(P, float(x), 0.0, d)) if d == 0 or P['two'] else None for d in (0, 1)]
    # -------------------------------------------------------------- the ways
    def nodes(s):
        P, q = s.P, s.q; b = P['bay']; N = [('back', (s.rear[0] + 2.0, 0.0), 0), ('middle', (q.uniform(s.rear[0] + 5, s.door - 20), 0.0), 0), ('door', (s.door, 0.0), 0), ('bay', ((b[0] + b[1]) / 2, 50.0 * b[2]), 0)]
        if P['two']: N += [('up back', (s.rear[1] + 2.0, 0.0), 1), ('up front', (P['front_up'] - 4.0, 0.0), 1), ('up middle', (q.uniform(s.rear[1] + 5, P['front_up'] - 5), 0.0), 1)]; W = s.stairs(); N += [('before the stairs', W[0 if not P['stairs']['forward'] else 1], 0), ('at their head', W[-2], 1)]
        return N
    def stairs(s):
        """the way by the stairs, from the gangway below to the one above"""
        st = s.P['stairs']; F = st['flights']; a, b = F[-1]['x']
        if st['forward']: y = sum(F[0]['y']) / 2; return [(a - 14.0, 0.0), (a - 14.0, y), (b + 14.0, y), (b + 14.0, 0.0)]
        u, v = sum(F[0]['x']) / 2, F[0]['y'][1] - 9.0; return [(u, 0.0), (u, v), (a - 14.0, v), (a - 14.0, 0.0)]
    def go(s, xy, deck):
        P, A = s.P, AB.A; x, y, z = s.rel(); L = []; at = A['deck']
        if A['on']:
            W = s.stairs(); first = not P['stairs']['forward'] and x > P['stairs']['flights'][0]['x'][0]; L = W[1 if first else 2:] if deck else W[0 if first else 1::-1]; at = deck
        elif abs(y) > 14: L = [(max(x, s.rear[at] + 2.0), 0.0)]          # from between seats, from the bay: first into the gangway
        if at != deck: W = s.stairs(); L += W if deck else W[::-1]
        return L + ([(xy[0], 0.0)] if abs(xy[1]) > 14 else []) + [xy]
    # -------------------------------------------------------------- the judge
    def judge(s, dt, was, x0, mode0, b):
        P, Q, A = s.P, SOLID[s.kind], AB.A; s.fast = s.fast + dt if s.v > .5 else 0.0
        if was is not None and S['bus'] is None:
            s.last = None; SEEN['got off'] += 1
            if s.gone is None and s.v > .3 and not (b or s.bb > s.t - 3.0): s.fault('out of a bus that drives', 'at %.1f m/s, %.2f s after it began to move' % (s.v, s.fast))
            if s.pc.ignore: s.fault('cannot walk after getting off', '')
            if s.gone is None: x, y, z = s.rel(); (abs(y) < P['wall'] and -300 < x < P['front'] + 50) and s.fault('put off inside the bus', 'at x %.0f y %.0f' % (x, y))
            s.lastoff = s.t; return
        if S['bus'] is None or s.bus not in U.GAME or S['bus'] is not s.bus or A['at'] is None: s.last = None; s.wait = 0.0; return
        x, y, z = s.rel(); where = 'at x %.0f y %.0f z %.0f deck %d%s' % (x, y, z, A['deck'], ' on the stairs' if A['on'] else '')
        if any(math.isnan(v) for v in (x, y, z)): s.fault('a place that is no number', ''); return
        if A['to'] is not None:          # sitting down or getting up
            s.wait += dt; s.last = None; s.wait > 2.5 and s.fault('neither sits nor stands', where); return
        s.wait = 0.0
        if not A['foot']:          # he sits: on a seat, and nothing round his head
            s.last = None; k = [i for i, w in enumerate(Q.what) if w == 'seat' and Q.B[i][0] <= x <= Q.B[i][1] and Q.B[i][2] <= y <= Q.B[i][3] and 60 < z - Q.B[i][5] < 95] or [i for i, w in enumerate(Q.what) if w == 'folded seat' and Q.B[i][0] <= x <= Q.B[i][1] and max(Q.B[i][2] - y, y - Q.B[i][3]) < 32]; e = Q.near(x, y, z)
            if not k: s.fault('sits where no seat is', where)
            if e[0] < 5.0: s.fault('sits with his head in: ' + e[1], where)
            SEEN['pictures sitting'] += 1; return
        door = P['door'][0] - 5 <= x <= P['door'][1] + 5 and y < 0 and A['deck'] == 0 and not A['on']; g = Q.ground(x, y, z); heel = Q.foot(x, y, z) if A['on'] or s.climbs else (g, g); s.climbs = A['on']; e, f = Q.near(x, y, z, door), Q.feet(x, y, g, z); SEEN['pictures on foot'] += 1; SEEN['pictures on the stairs'] += A['on']; SEEN['pictures upstairs'] += A['deck'] == 1
        for name, v in (('eye', e), ('body', f)):
            if v[0] < LEAST.get(name, (99,))[0]: LEAST[name] = (round(v[0], 1), v[1], s.kind, where)
        if e[0] < 4.0: s.fault('his head in: ' + e[1], '%.0f cm, %s' % (e[0], where))
        if f[0] < 1.5: s.fault('stands in: ' + f[1], where)
        if door and y < -(P['wall'] - 25) - 3 and s.fast > 1.0: s.fault('stands in the closed door while it drives', '%.0f s after it began to move, %s' % (s.fast, where))
        h = z - g; s.slow = s.slow + dt if h > EYE + 28 or h < 78 else 0.0
        if s.slow > .4 and not (door and y < -90): s.fault('floats or sinks', 'his eye %.0f over the floor, %s' % (h, where))
        if s.last:
            step = math.hypot(x - s.last[0], y - s.last[1]); s.still_ = 0.0 if step > 8.0 * dt else s.still_ + dt
            if step > 300.0 * min(dt, .05) + 8.0 + (420.0 * dt if door else 0.0): s.fault('jumps', '%.0f cm in one picture, %s' % (step, where))
            a, b = s.last[3]          # more than one tall step (30 cm) at once, from what is under his whole foot to what is under it now
            if max(heel[0] - b, a - heel[1]) > 1.3 * step + 30.0: s.fault('falls', 'the floor under his feet goes from %.0f..%.0f to %.0f..%.0f in one picture, %s' % (a, b, *heel, where))
            if s.still_ > 1.2 and h < EYE - (19.0 if A['on'] else 15.0):          # he stoops (more than the slope and the steps differ: half a step, and the 5 cm of ground()): is there something over him?
                B = Q.B; over = (B[:, 0] - 56 < x) & (x < B[:, 1] + 56) & (B[:, 2] - 56 < y) & (y < B[:, 3] + 56) & (B[:, 4] > z) & (B[:, 4] < g + EYE + 16)
                if not over.any(): s.fault('stoops where nothing hangs', 'his eye %.0f over the floor, %s' % (h, where))
        else: s.still_ = 0.0
        s.last = (x, y, z, heel)
    def tick(s, dt, b=False, press=(), other=False):
        kind = s.kind; super().tick(dt, b, press, other)
        if s.kind != kind: s.ends()          # he got into the other one

def reach(kind):
    """from the door on foot in steps of 5 cm by the module's own rules: where can he get to and back from, on which seats can he sit?"""
    P = AB.plan(kind); start = (round((P['door'][0] + P['door'][1]) / 10), -4, 0, False); seen = {start}; todo = [start]; back = {}
    while todo:
        c = todo.pop(); x, y, d, on = c
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            r = AB.step(P, x * 5.0, y * 5.0, d, on, (x + i) * 5.0, (y + j) * 5.0)
            if not r: continue
            n = (x + i, y + j, *r); back.setdefault(n, []).append(c)
            if n not in seen: seen.add(n); todo.append(n)
    home = {start}; todo = [start]
    while todo:
        for n in back.get(todo.pop(), ()):
            if n not in home: home.add(n); todo.append(n)
    C = [(x * 5.0, y * 5.0, d) for x, y, d, on in seen & home if not on]; miss = []; alone = sum(AB.free(P, x * 5.0, y * 5.0, d) and (x, y, d, False) not in seen for d in ((0, 1) if P['two'] else (0,)) for x in range(-80, 190) for y in range(-26, 27))
    for q in P['seats']:
        near = [c for c in C if c[2] == q[3] and math.hypot(c[0] - q[0], c[1] - q[1]) < 240.0]; ok = False; inner = [o for o in P['seats'] if o[3] == q[3] and abs(o[0] - q[0]) < 25.0 and o[1] * q[1] > 0 and abs(o[1]) < abs(q[1]) - 10.0]
        for c in random.Random(1).sample(near, min(60, len(near))):
            look = math.degrees(math.atan2(q[1] - c[1], q[0] - c[0])); E = [o for o in P['seats'] if o[3] == c[2] and math.hypot(o[0] - c[0], o[1] - c[1]) < 250.0]
            n = min(E, key=lambda o: math.hypot(o[0] - c[0], o[1] - c[1]) + 2.0 * abs((math.degrees(math.atan2(o[1] - c[1], o[0] - c[0])) - look + 180.0) % 360.0 - 180.0))
            if n == q or n in inner: ok = True; break
        if not ok: miss.append(q)
    return len(P['seats']), miss, len(seen), sum(1 for c in seen if c[3]), sum(1 for c in seen if c[2] and not c[3]), len(seen - home), alone

def some(R):
    """a handful of scenes, in a process of its own"""
    SEEN.clear(); LEAST.clear(); L = []
    for seed in R: s = Scene(seed); s.run(s.q.uniform(20, 60)); SEEN['seconds'] += s.t; L.append((seed, s.kind, s.faults))
    return L, dict(SEEN), dict(LEAST)
def main(count, first, cores=os.cpu_count()):
    t0 = time.perf_counter(); ex = {}; bad = 0; kinds = collections.Counter(); seen_ = collections.Counter(); least = {}
    print('who gets where, in steps of 5 cm from the door')
    for k in T.KINDS: n, miss, seen, on, up, trap, alone = reach(k); print('  %-7s seats %2d, out of reach %d %s; places to stand %4d (%d on the stairs, %d upstairs), without a way back %d, free but cut off %d' % (k, n, len(miss), miss[:2], seen, on, up, trap, alone))
    with multiprocessing.Pool(cores) as pool:
        for L, a, b in pool.imap_unordered(some, [range(k, min(k + 25, first + count)) for k in range(first, first + count, 25)]):
            seen_.update(a)
            for k, v in b.items(): least[k] = min(least.get(k, v), v)
            for seed, kind, faults in L:
                kinds[kind] += 1; bad += bool(faults)
                for k, v in faults.items(): ex.setdefault(k, []).append((seed, v))
    print('aboard_bus_r3: %d scenes (%s), %d with a fault, %.0f s' % (count, ', '.join('%s %d' % z for z in sorted(kinds.items())), bad, time.perf_counter() - t0))
    print('   ' + ', '.join('%s %d' % z for z in sorted(seen_.items())))
    for k, v in least.items(): print('   nearest to anything solid, %s: %.1f cm from: %s (%s, %s)' % (k, *v))
    for k, l in sorted(ex.items(), key=lambda z: -len(z[1])): print('  %-52s %4d   e.g. %s' % (k, len(l), '; '.join('seed %d: %s' % e for e in l[:2])))
    return bad
if __name__ == '__main__':
    if ARGS[:1] == ['one']: s = Scene(int(ARGS[1]), True); print(s.kind, s.fps, s.P['door'], s.P['stairs']); s.run(s.q.uniform(20, 60)); print(s.faults or 'no fault')
    else: sys.exit(1 if main(*map(int, ARGS or [3000]), *([0] if len(ARGS) < 2 else [])) else 0)
