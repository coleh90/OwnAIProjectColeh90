"""t6: the player rehearsed with the stand-in for the running game (standin/game/unreal.py): time per picture, braking for the walker and for his car, no jumps.
Run: python bench.py [traffic_fast.py]      (python bench.py ... fast: without the type checks of the stand-in)"""
import sys, os, math, time, statistics
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); WHICH = next((x for x in sys.argv[1:] if x.endswith('.py')), 'traffic_r1.py')
import importlib.util; _s = importlib.util.spec_from_file_location('traffic_r1', os.path.join(HERE, WHICH)); _m = importlib.util.module_from_spec(_s); sys.modules['traffic_r1'] = _m; _s.loader.exec_module(_m)
import unreal as U, traffic_r1 as TR
label = next((a for a in sys.argv[1:] if a.isdigit()), '0800'); U.CHECK = 'fast' not in sys.argv
hour = int(label[:2]) + int(label[2:]) / 60.0
def ue(x, y): return (x - 3000.0) * 100.0, (3000.0 - y) * 100.0
def world():
    del U.ACTORS[:]; a = U.Actor(TR.LABEL)
    for n, (path, paint, count) in sorted(TR.comp_names().items()): a._comps.append(U.InstancedStaticMeshComponent('TR_' + n, path.split('/')[-1], 'MI_House_cr_paint_' + paint if paint else None, count))
    U.ACTORS.append(a); U.ACTORS.extend(U.SpotLight(TR.LIGHT + str(i + 1)) for i in range(TR.POOL)); TR.reset(); TR.S['label'] = None; TR.S['veh'] = None; return U.World(), a
def run(w, p, secs, night=0.0, fps=60.0, t0=None, each=None):
    ms = []; n = int(secs * fps)
    for i in range(n):
        a = time.perf_counter(); k = TR.tick(w, p, 1.0 / fps, hour, night); ms.append((time.perf_counter() - a) * 1000.0)
        if each: each(i)
    return ms
def body_boxes():
    """(vehicle, x, y, cos, sin, half length, half width) of every shown vehicle (cm), from the transforms that were sent"""
    out = []
    for v in TR.S['shown'].values():
        t = v.slot[0].c.inst[v.slot[1]]
        if t is None or t.translation.z < -1e5: continue
        yaw = math.radians(t.rotation.yaw); out.append((v, t.translation.x, t.translation.y, math.cos(yaw), math.sin(yaw), v.K['_hl'], v.K['_hw']))
    return out
def dist_box(px, py, b):
    v, x, y, c, s, hl, hw = b; dx = px - x; dy = py - y; u = dx * c + dy * s; w_ = -dx * s + dy * c; return math.hypot(max(abs(u) - hl, 0.0), max(abs(w_) - hw, 0.0))
out = []
def say(*a): s = ' '.join(str(x) for x in a); print(s); out.append(s)
# ---- 1. time per picture at busy places
for name, (x, y) in (('Bagshot Road by the Sports Centre roundabout', (2330, 2640)), ('Twin Bridges roundabout', (1265, 3935)), ('a quiet street (Ringwood)', (700, 1400))):
    w, act = world(); p = U.Actor('player'); px, py = ue(x, y); p.loc = U.Vector(px, py, 7000.0); U.CALLS.clear()
    run(w, p, 6.0); ms = run(w, p, 20.0); st = TR.S['stats']; n = len(ms)
    say('%s, %s: %d vehicles shown; %.2f ms a picture on average, %.2f worst of 95 in 100, %.2f worst; %d transforms and %d batch calls a picture' % (name, label, st['shown'], statistics.mean(ms), sorted(ms)[int(n * .95)], max(ms), U.CALLS.get('transforms', 0) / (26 * 60), U.CALLS.get('batch', 0) / (26 * 60)))
# ---- 2. no jumps: every body's move from one picture to the next
w, act = world(); p = U.Actor('player'); px, py = ue(2330, 2640); p.loc = U.Vector(px, py, 7000.0); run(w, p, 3.0); last = {}; worst = [0.0, 0.0, 0]
def watch(i):
    for b in body_boxes():
        v = b[0]; q = last.get(v.i)
        if q is not None and q[3] == i - 1:
            d = math.hypot(b[1] - q[0], b[2] - q[1]); dyaw = abs((math.degrees(math.atan2(b[4], b[3])) - q[2] + 180) % 360 - 180)
            if d > worst[0]: worst[0] = d
            if dyaw > worst[1] and d > 2.0: worst[1] = dyaw
            if d > 120.0: worst[2] += 1
        last[v.i] = (b[1], b[2], math.degrees(math.atan2(b[4], b[3])), i)
seen = {}; pops = [0, 0, 0, 0]
def watch2(i):
    watch(i); now = {}
    for b in body_boxes():
        v = b[0]; dx = b[1] - px; dy = b[2] - py; d = math.hypot(dx, dy); now[v.i] = (d < TR.UNSEEN and (d < 500 or dx > TR.VIEW * d))          # he looks east (yaw 0)
    for k, front in now.items():
        if k not in seen and i > 0: pops[0] += 1; pops[1] += front
    for k, front in seen.items():
        if k not in now: pops[2] += 1; pops[3] += front
    seen.clear(); seen.update(now)
run(w, p, 120.0, each=watch2)
say('appearing and vanishing in 2 minutes (he stands and looks east): %d cars appeared, %d of them within 150 m in front of him; %d vanished, %d of them within 150 m in front of him; standing parked after their record ended: %d' % (pops[0], pops[1], pops[2], pops[3], sum(1 for v in TR.S['shown'].values() if v.park)))
say('no jumps (120 s, cars within 200 m move every picture, others every second one): largest move in one picture %.0f cm (30 mph = 22 cm, 70 mph = 52 cm, doubled when far), largest turn in one picture %.1f degrees, moves over 120 cm: %d' % (worst[0], worst[1], worst[2]))
# ---- 3. the walker steps into the road ahead of a moving car
def step_in(as_car=False):
    w, act = world(); p = U.Actor('player'); px, py = ue(2330, 2640); p.loc = U.Vector(px, py, 7000.0); run(w, p, 4.0)
    best = None
    for v in TR.S['shown'].values():
        if v.v > 8.0 and v.d2 < 15000.0 ** 2:
            x, y, z = TR._at(v, v.s + 38.0, False)
            if best is None or v.v > best[0].v: best = (v, x, y)
    if best is None: say('no fast car near to test with'); return
    v, x, y = best; p.loc = U.Vector(x, y, 7000.0)
    if as_car:
        import types; m = types.ModuleType('drive_r1'); h = math.radians(v.yaw + 90.0); m.S = dict(car=dict(x=x, y=y, yaw=v.yaw + 90.0, v=0.0, K=TR.kinds()['family'])); sys.modules['drive_r1'] = m
    closest = [1e9]; v0 = v.v; stopped = [None]; behind = set()
    def each(i):
        for b in body_boxes():
            if as_car:
                c = sys.modules['drive_r1'].S['car']; K = c['K']; yaw = math.radians(c['yaw']); d = min(dist_box(c['x'] + math.cos(yaw) * u, c['y'] + math.sin(yaw) * u, b) for u in (-K['box']['length'] / 2, -100, 0, 100, K['box']['length'] / 2)) - K['box']['width'] / 2
            else: d = dist_box(x, y, b) - 30.0
            if d < closest[0]: closest[0] = d
        if stopped[0] is None and v.v < 0.01: stopped[0] = i / 60.0
        for o in TR.S['shown'].values():
            if o.lag > 0.5 and o is not v: behind.add(o.i)
    run(w, p, 25.0, each=each); lag = v.lag; s_wait = v.s
    say('%s stands in the way of a car doing %.0f mph, 38 m ahead: it stops after %s s; nearest any car came to him in 25 s: %.2f m; cars waiting behind it: %d' % ('his car (across the lane)' if as_car else 'the walker', v0 * 2.237, 'never' if stopped[0] is None else '%.1f' % stopped[0], closest[0] / 100.0, len(behind)))
    p.loc = U.Vector(px, py, 7000.0); sys.modules.pop('drive_r1', None); run(w, p, 8.0)
    say('   he steps off: 8 s later the car has driven %.0f m on and does %.0f mph; it runs %.1f s behind its clock' % (v.s - s_wait, v.v * 2.237, v.lag))
    return closest[0]
a = step_in(False); b = step_in(True)
# ---- 4. after dark
w, act = world(); p = U.Actor('player'); px, py = ue(2330, 2640); p.loc = U.Vector(px, py, 7000.0); run(w, p, 5.0, night=1.0); lit = sum(1 for l in U.ACTORS if isinstance(l, U.SpotLight) and l.light_component.vis); glow = sum(len(c.tf) for n, c in TR.S['comps'].items() if n.startswith('glow'))
ms = run(w, p, 10.0, night=1.0); say('after dark: %d spot lights lit, %d cars with glowing lamps of %d shown, %.2f ms a picture' % (lit, glow, len(TR.S['shown']), statistics.mean(ms)))
run(w, p, 2.0, night=0.0); say('day again: %d spot lights lit, %d glowing' % (sum(1 for l in U.ACTORS if isinstance(l, U.SpotLight) and l.light_component.vis), sum(len(c.tf) for n, c in TR.S['comps'].items() if n.startswith('glow'))))
TR.off(); used = sum(len(c.tf) for c in TR.S['comps'].values()); say('C (off): %d instances still in use; faults: %d; warnings: %d' % (used, TR.S['fail'], len(U.LOG)))
print('done')
