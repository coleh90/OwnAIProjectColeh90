"""the new handling on the stand-in: python -I dt.py old|new flat|bend|hand|wall ..."""
import sys, os, json, math, time
R = os.path.dirname(os.path.abspath(sys.argv[0])) + '/'; which = sys.argv[1]; sys.path.insert(0, R); FILE = os.environ.get('DRIVE', 'drive_r1.py')          # DRIVE=my_version.py python dt.py new flat van
import importlib.util
import numpy as np, world as W, unreal
sp = importlib.util.spec_from_file_location('drive_r1', R + FILE); D = importlib.util.module_from_spec(sp); sys.modules['drive_r1'] = D; sp.loader.exec_module(D); D.DATA = R + 'unreal_drive'
import drive_test as T; assert T.D is D; MPH = 2.236936; DT = 1 / 60.
def fresh(kind, world=None): g = T.Game(world or W.Flat(), 0., 0., 165.); D.S['ground'] = (0, 0, 0, 0, b''); return g, T.sit(g, kind)
def bend(kind):
    for v in (15, 30, 50, 70):
        g, c = fresh(kind); c['v'] = v / MPH; Q = []
        for i in range(int(4 / DT)): g.step('D', *(['W'] if c['v'] * MPH < v else [])); Q.append((c['r'] * c['v'], math.degrees(c['d']), c.get('slip', 0), c['yaw'], c['v'] * MPH, c['roll']))
        Q = np.array(Q); t9 = next((i * DT for i in range(len(Q)) if abs(Q[i, 0]) > .9 * abs(Q[60:, 0]).max()), None); g2, c2 = fresh(kind); c2['v'] = v / MPH; g2.run(.15, 'D', 'W'); g2.run(1.35, 'W'); print('  %d mph held: %.1f m/s2 (%.2f g) after %.2f s, wheel %.1f deg, back slips %.1f deg, roll %.1f, speed then %.0f | a tap of .15 s: turns %.1f deg, %.2f m to the side in 1.5 s' % (v, abs(Q[-60:, 0]).mean(), abs(Q[-60:, 0]).mean() / 9.81, t9, Q[-1, 1], math.degrees(Q[-60:, 2].max()), Q[-1, 5], Q[-1, 4], c2['yaw'], c2['y'] / 100))
def hand(kind):
    for v, soft in ((25, 0), (35, 0), (45, 0), (35, 1)):
        g, c = fresh(kind); c['v'] = v / MPH; c['soft'] = soft; D.S['ground'] = (0, 0, 0, 0, b'')
        if soft: D.surface = lambda x, y: 2
        else: D.surface = lambda x, y: 0
        g.run(.45, 'D'); y0 = c['yaw']; tot = 0.; last = c['yaw']; most = 0; t = 0
        while abs(c['v']) + abs(c.get('vy', 0)) > .2 and t < 8: g.step('D', 'SpaceBar'); tot += D.norm(c['yaw'] - last); last = c['yaw']; most = max(most, abs(math.degrees(math.atan2(c.get('vy', 0), max(.5, abs(c['v'])))))); t += DT
        print('  handbrake and D at %d mph%s: turns %.0f deg in %.1f s, sideways at most %.0f deg, stands %s' % (v, ' on grass' if soft else '', tot, t, most, c['v'] == 0))
    D.surface = lambda x, y: 0
class Wall(W.Flat):
    """a straight wall: everything beyond y = 600 cm"""
    y = 600.
def walls(kind):
    old = unreal.SystemLibrary.box_trace_single
    class V:
        def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
    class Hit:
        def __init__(s, t, p, n, inside): s.t = (True, inside, t, t * 100., V(*p), V(*p), V(*n), V(*n), None, None, None)
        def to_tuple(s): return s.t
    def trace(w, a, b, half, rot, *rest):
        cs, sn = abs(math.cos(math.radians(rot.yaw))), abs(math.sin(math.radians(rot.yaw))); reach = half.x * sn + half.y * cs; g0, g1 = Wall.y - (a.y + reach), Wall.y - (b.y + reach); s_ = math.sin(math.radians(rot.yaw)); c_ = math.cos(math.radians(rot.yaw)); sx = half.x * (1 if s_ > 0 else -1); sy = half.y * (1 if c_ > 0 else -1); px, py = a.x + sx * c_ - sy * s_, Wall.y
        if g0 <= 0: return Hit(0., (px, py, a.z), (0, -1, 0), True)
        if g1 > 0: return None
        return Hit(g0 / (g0 - g1), (px, py, a.z), (0, -1, 0), False)
    unreal.SystemLibrary.box_trace_single = staticmethod(trace)
    try:
        for deg, v in ((5, 30), (15, 30), (30, 30), (45, 25), (70, 20), (90, 20)):
            g, c = fresh(kind); c['yaw'] = float(deg); c['v'] = v / MPH; t = 0; hit = None; Q = []
            for i in range(int(4 / DT)):
                g.step('W'); 
                if c['why'] and hit is None: hit = (i * DT, c['v'] * MPH)
                Q.append((c['x'], c['y'], c['yaw'], c['v'] * MPH, c.get('vy', 0), c['pitch']))
            Q = np.array(Q); k = int(hit[0] / DT) if hit else 0; bad = np.isnan(Q).any(); x1 = c['x']; g.run(1.5, 'S'); g.run(1.5, 'S'); back = c['y']; g.run(.6); print('  wall at %d deg, %d mph: touches after %.1f s; a second later %.0f mph, heading %.0f deg; after 4 s %.0f mph, heading %.0f, %.0f m along the wall; then S: %.1f m away from it%s' % (deg, v, hit[0] if hit else -1, Q[min(k + 60, len(Q) - 1), 3], Q[min(k + 60, len(Q) - 1), 2], Q[-1, 3], Q[-1, 2], (Q[-1, 0] - Q[k, 0]) / 100, (Wall.y - back) / 100, ' NAN' if bad else ''))
    finally: unreal.SystemLibrary.box_trace_single = old
if __name__ == '__main__':
    K = sys.argv[3:] or ['hatch']
    for k in K:
        print(which, k); {'flat': lambda q: T.flat(q), 'wet': lambda q: T.flat(q, 1.), 'bend': bend, 'hand': hand, 'wall': walls}[sys.argv[2]](k)
