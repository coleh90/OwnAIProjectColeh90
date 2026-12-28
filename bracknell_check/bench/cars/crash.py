"""a careless driver between two walls, rows of parked cars and posts, for ten minutes: nothing may go through anything, nothing may stay stuck for good"""
import sys, math, random; sys.argv = [__file__, sys.argv[1], 'none'] + sys.argv[2:]; exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'dt.py')).read().split("if __name__ == '__main__':")[0])
import numpy as np
class V:
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
class Hit:
    def __init__(s, t, p, n, inside): s.t = (True, inside, t, t * 100., V(*p), V(*p), V(*n), V(*n), None, None, None)
    def to_tuple(s): return s.t
WY = 1000.
def trace(w, a, b, half, rot, *rest):
    s_, c_ = math.sin(math.radians(rot.yaw)), math.cos(math.radians(rot.yaw)); reach = half.x * abs(s_) + half.y * abs(c_); best = None
    for sg in (1, -1):
        g0, g1 = WY - (sg * a.y + reach), WY - (sg * b.y + reach); sx = half.x * (1 if s_ * sg > 0 else -1); sy = half.y * (1 if c_ * sg > 0 else -1); p = (a.x + sx * c_ - sy * s_, sg * WY, a.z)
        if g0 <= 0: return Hit(0., p, (0, -sg, 0), True)
        if g1 <= 0: t = g0 / (g0 - g1); best = (t, p, sg) if best is None or t < best[0] else best
    return Hit(best[0], best[1], (0, -best[2], 0), False) if best else None
unreal.SystemLibrary.box_trace_single = staticmethod(trace); D.scan = lambda *a, **k: None; D.surface = lambda x, y: 0
O = []
for i in range(-60, 61):
    for sg in (1, -1):
        if (i * 7 + sg) % 4: a = math.radians(3 * ((i * 13) % 5 - 2)); O.append((i * 620. + 40 * sg, sg * 420., math.hypot(200, 80), 1, (200., 80., math.cos(a), math.sin(a)), 0., 150., ('car', i, sg)))
        if i % 4 == 0: O.append((i * 620. + 300, sg * 640., 9., 0, None, 0., 500., ('post', i, sg)))
def depth(c):
    """cm that the car stands inside something"""
    b = c['K']['box']; hl, hw = b['length'] / 2 - 3, b['width'] / 2 - 3; A = c['yaw'] * D.D2R; cs, sn = math.cos(A), math.sin(A); m = 0.
    for o in O:
        dx, dy = o[0] - c['x'], o[1] - c['y']
        if abs(dx) > 700 or not D._hit(dx, dy, cs, sn, hl - 1.5, hw - 1.5, o): continue
        k = 1.5
        while D._hit(dx, dy, cs, sn, hl - k, hw - k, o) and k < 60: k += 1.
        m = max(m, k)
    r = hl * abs(sn) + hw * abs(cs); return max(m, abs(c['y']) + r - WY)
for kind, dt, seed in (('hatch', 1 / 60, 1), ('panelvan', 1 / 45, 2), ('saloon', 1 / 30, 3), ('mini', 1 / 110, 4)):
    g, c = fresh(kind); D.S['near'] = [dict(near=O)]; R = random.Random(seed); T_ = 0.; worst = 0.; stuck = longest = 0.; keys = ['W']; left = 0.; far = 0.; x0 = (0, 0); touch = 0; moved = 0.; n = 0; vm = 0; spin = 0
    while T_ < 600:
        left -= dt
        if left <= 0:
            p = R.random(); keys = [R.choice(['W', 'W', 'W', 'S', ''])] + [R.choice(['A', 'D', '', ''])] + (['SpaceBar'] if p < .06 else []); keys = [k for k in keys if k]; left = R.uniform(.2, 1.6)
            if abs(c['x']) > 33000: keys = ['W']; c['yaw'] = 180. if c['x'] > 0 else 0.
        px, py = c['x'], c['y']; g.step(*keys, dt=dt); T_ += dt; n += 1; m = math.dist((px, py), (c['x'], c['y'])); moved += m; touch += bool(c['why']); vm = max(vm, abs(c['v']) * MPH)
        assert all(math.isfinite(c[k]) for k in ('x', 'y', 'yaw', 'v', 'vy', 'r', 'pitch', 'roll', 'zb')), (kind, T_)
        if m > max(60., abs(c['v']) * 100 * dt * 2 + 20): spin += 1
        worst = max(worst, depth(c)) if n % 5 == 0 else worst
        if math.dist(x0, (c['x'], c['y'])) > 40: x0 = (c['x'], c['y']); stuck = 0.
        else: stuck += dt; longest = max(longest, stuck)
    print('%s at %d pictures a second: %.1f km in ten minutes, most %d mph, touching %d %% of the time, deepest %.1f cm inside something, longest in one place %.0f s, jumps %d, Python %.3f ms a picture' % (kind, round(1 / dt), moved / 1e5, vm, 100 * touch / n, worst, longest, spin, 1000 * np.mean(g.cpu)))
