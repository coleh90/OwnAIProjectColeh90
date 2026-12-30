"""traffic_r2.py under strain (job 29).   python3 test_r2.py [scenes 60]
1. Random scenes of 40 s: a player on foot or in a car, on the road, beside it, driving along a lane at 0 to 40 mph, jumping across the town, pictures of 7 to 50 ms with a long one now and then, the cars switched off and on, another
   time of day.  After every picture: no fault, nobody ahead of his clock, no car moves further than it drives, every shown car owns its parts; now and then: does a car touch the player who stands still?
2. He holds up a main road for a minute: how long until everybody is back in time?"""
import math, os, random, statistics, sys, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); LI = os.path.join(UP, 'lights'); sys.path[:0] = [HERE, UP]
import numpy as np, unreal as U, play as PL, recording as RC
bad = []
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG:', what)
def main():
    n = next((int(a) for a in sys.argv[1:] if a.isdigit()), 60); net = os.path.join(UP, 'now', 'traffic_net.bin'); N = RC.Net(net); T, _ = PL.cars('traffic_r2.py', os.path.join(LI, 'traffic_0800.bin'), net, True); d = os.path.dirname(T.__file__) + '/traffic/'; [os.symlink(os.path.join(LI, f % '1730'), d + f % '1730') for f in ('traffic_%s.bin', 'lights_%s.bin')]
    T.TIMES = ('0800', '1730'); U.CHECK = False; rng = random.Random(29); pl = RC.read(os.path.join(LI, 'traffic_0800.bin'))[1]['pl']; w = PL.world(T); p = U.Actor('player'); hour = 8.0; most = 0.0; pics = 0; late = 0; touch = 0; worst = 0.0; t_all = 0.0
    for scene in range(n):
        l = int(rng.choice(pl)); s = rng.uniform(0, N.len[l]); how = rng.choice(('on foot on the road', 'on foot beside it', 'in a car that stands', 'in a car that drives', 'across the town')); fps = rng.choice((20, 30, 60, 60, 144)); v = rng.uniform(1, 18) if how.endswith('drives') else 0.0; side = rng.uniform(-60, 60) if 'road' in how else rng.uniform(150, 500); t = before = 0.0; last = {}; hour = rng.choice((8.0, 17.5)) if rng.random() < .15 else hour; sys.modules.pop('drive_r1', None)
        if 'car' in how: K = T.kinds()['family']; m = types.ModuleType('drive_r1'); m.S = dict(car=dict(K=K, x=0.0, y=0.0, yaw=0.0, v=v)); sys.modules['drive_r1'] = m
        while t < 40.0:
            dt = 1 / fps * rng.uniform(.8, 1.3) if rng.random() > .003 else rng.uniform(.1, .6); t += dt; s += v * 100 * dt
            if s > N.len[l]: s = 0.0; l = int(rng.choice(pl))
            q = N.at([l, l], [max(0.0, s - 50), min(N.len[l], s + 50)]); a = math.atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]); x, y = (q[0][0] + q[1][0]) / 2 - math.sin(a) * side, (q[0][1] + q[1][1]) / 2 + math.cos(a) * side
            if how == 'across the town' and rng.random() < .004: l = int(rng.choice(pl)); s = rng.uniform(0, N.len[l])
            p.loc = U.Vector(x, y, 7000.0); p.rot = U.Rotator(0, 0, rng.uniform(-180, 180) if rng.random() < .01 else p.rot.yaw)
            if 'car' in how: sys.modules['drive_r1'].S['car'].update(x=x, y=y, yaw=math.degrees(a))
            if rng.random() < .0005: T.toggle(); T.toggle() if rng.random() < .8 else None
            if not T.S['on'] and rng.random() < .02: T.toggle()
            a0 = time.perf_counter(); T.tick(w, p, dt, hour, rng.choice((0.0, 1.0)) if rng.random() < .002 else 0.0); t_all += time.perf_counter() - a0; pics += 1; now = {}; Z = T.S['t']
            for c in T.S['shown'].values():
                f = c.slot[0].c.inst[c.slot[1]] if c.slot[1] < len(c.slot[0].tf) else None; must(f is not None and c.slot[0].own[c.slot[1]] is c, 'a car without its body in scene %d' % scene); must(c.lag >= 0.0 and c.v >= 0.0, 'ahead of his clock by %.3f s, scene %d' % (-c.lag, scene)); o = last.get(c.i); now[c.i] = (c.x, c.y, c.lag, Z); most = max(most, c.lag); late += c.lag > .25
                if o and o[3] < Z:          # far cars are only moved every second picture, the late ones by twice its length
                    go = math.hypot(c.x - last[c.i][0], c.y - last[c.i][1]) / 100; lim = 33.0 * (Z - o[3] + (max(before, Z - o[3] if c.lag else 0.0) if c.d2 > .8 * T.HALF ** 2 else 0.0)) * 1.1 + .35; worst = max(worst, go / lim); must(go < lim, 'car %d jumps %.1f m in %.3f s, scene %d (%s), lag %.2f' % (c.i, go, Z - last[c.i][3], scene, how, c.lag))
                    if v == 0.0 and c.v > .5 and go > .01 and 'beside' not in how and abs(side) < 60:
                        dx, dy = x - c.x, y - c.y; al, ac = dx * c.cy + dy * c.sy, -dx * c.sy + dy * c.cy; touch += abs(al) < c.K['_hl'] and abs(ac) < c.K['_hw'] and t > 3.0
            last = now; before = dt
            if len(bad) > 12: print('too many'); return 1
        must(T.S['fail'] == 0, 'faults in scene %d (%s): %s' % (scene, how, U.LOG[-2:])); T.S['fail'] = 0
        for c in T.S['comps'].values(): must(len(c.tf) == len(c.own), 'parts and owners differ')
    print('1. %d scenes, %d pictures, %.2f ms a picture on average; faults %d; longest behind %.0f s, cars late %.1f at a time; nobody moved more than %.2f of what is allowed; a moving car touched him in %d pictures' % (n, pics, t_all / pics * 1000, len(U.LOG), most, late / pics, worst, touch))
    sys.modules.pop('drive_r1', None); T.TIMES = ('0800',); K = np.bincount(pl, minlength=len(N.start) - 1); mid = np.array([N.pts[(N.start[l] + N.start[l + 1]) // 2, :2] for l in range(len(N.start) - 1)]); print('2. a minute in the way, then how many cars are more than half a second late, and the latest')
    for what, l in (('Twin Bridges', int(np.argmax(np.where(np.hypot(*(mid - np.array([(486265 - 488000) * 100.0, (168000 - 168935) * 100.0])).T) < 9000, K, 0)))), ('the busiest lane of the town', int(np.argmax(K)))):
        w = PL.world(T); p.loc = U.Vector(float(mid[l][0]), float(mid[l][1]), 7000.0); T.S['on'] = True; T.tick(w, p, 1 / 60, 8.0, 0.0); T.S['t'] = 900.0; T._clear(); out = []
        for k in range(60 * 420):
            if k == 3600: q = PL.stand(N, *mid[l]); p.loc = U.Vector(float(q[0]), float(q[1]), 7000.0)
            T.tick(w, p, 1 / 60, 8.0, 0.0)
            if k >= 3600 and k % 1800 == 0: L = [c.lag for c in T.S['shown'].values() if c.lag > .5]; out.append('%d s: %d, %.0f s' % (k // 60 - 60, len(L), max(L or [0])))
        print('   %s: %s' % (what, ';  '.join(out))); must(T.S['fail'] == 0, 'faults')
    print('all right' if not bad else '%d things wrong' % len(bad)); return len(bad)
if __name__ == '__main__': sys.exit(bool(main()))
