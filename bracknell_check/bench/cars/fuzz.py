"""random 30 s drives among walls, parked cars and posts at any angle, on flats and hills, dry and wet, 20 to 144 pictures a second.
python3 fuzz.py [drives] [--shrink]        DRIVE=drive_fixed.py python3 fuzz.py 2000
The same seed gives the same drive.  Depth is measured against the boxes the car itself checks with (walls: length/2-5, width/2-4; known things: -3, -3)."""
import sys, os, math, random, copy, collections, multiprocessing
ARGS = sys.argv[1:]; N = next((int(a) for a in ARGS if a.isdigit()), 2000); SHRINK = '--shrink' in ARGS
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = [os.path.join(HERE, 'fuzz.py'), 'new']
exec(open(os.path.join(HERE, 'dt.py')).read().split("if __name__ == '__main__':")[0])
import io, contextlib
SEED = 1000; SECS = 30.0; DEEP = 3.0
NAMES = {'exception': 'exception', 'nan': 'not a number', 'wall': 'deeper than 3 cm in a wall', 'car': 'deeper than 3 cm in a parked car or post', 'stuck': 'cannot get away', 'jump': 'jumps', 'fast': 'too fast', 'self': 'moves by itself'}


class V:
    def __init__(s, x, y, z): s.x, s.y, s.z = x, y, z
class Hit:
    def __init__(s, t, p, n): s.t = (True, t <= 0.0, t, t * 100.0, V(*p), V(*p), V(*n), V(*n), None, None, None)
    def to_tuple(s): return s.t
class Ground:
    walls = []; things = []; slope = (0.0, 0.0); grass = False
G = Ground


def rect(x, y, a, hl, hw): return (x, y, math.cos(a), math.sin(a), hl, hw)
def axes_of(r): return ((r[2], r[3]), (-r[3], r[2]))
def span(r, ax): return r[4] * abs(r[2] * ax[0] + r[3] * ax[1]) + r[5] * abs(-r[3] * ax[0] + r[2] * ax[1])
def depth_of(a, b):
    """cm the two rectangles stand in each other (0: apart)"""
    best = 1e9
    for ax in axes_of(a) + axes_of(b):
        deep = span(a, ax) + span(b, ax) - abs((b[0] - a[0]) * ax[0] + (b[1] - a[1]) * ax[1])
        if deep <= 0: return 0.0
        best = min(best, deep)
    return best
def sweep_rect(a, b, mx, my):
    """rectangle a moves by (mx, my): (share of the way at which it meets b, the way out) or None"""
    t0, t1, n = -1e18, 1e18, None; least = (1e18, None)
    for ax in axes_of(a) + axes_of(b):
        d = (a[0] - b[0]) * ax[0] + (a[1] - b[1]) * ax[1]; m = mx * ax[0] + my * ax[1]; R = span(a, ax) + span(b, ax)
        if R - abs(d) < least[0]: s = 1.0 if d >= 0 else -1.0; least = (R - abs(d), (ax[0] * s, ax[1] * s))
        if abs(m) < 1e-12:
            if abs(d) >= R: return None
            continue
        u, v = (-R - d) / m, (R - d) / m
        if u > v: u, v = v, u
        if u > t0: t0, s = u, -1.0 if m > 0 else 1.0; n = (ax[0] * s, ax[1] * s)
        t1 = min(t1, v)
        if t0 >= t1: return None
    if t0 > 1.0 or t1 <= 0.0: return None
    return (0.0, least[1]) if t0 <= 0.0 else (t0, n)
def corners(r):
    x, y, c, s, hl, hw = r; return [(x + u * c - v * s, y + u * s + v * c) for u, v in ((hl, hw), (hl, -hw), (-hl, hw), (-hl, -hw))]
def inside(p, r, m=6.0): dx, dy = p[0] - r[0], p[1] - r[1]; return abs(dx * r[2] + dy * r[3]) < r[4] + m and abs(-dx * r[3] + dy * r[2]) < r[5] + m
def trace(w, a, b, half, rot, *rest):
    car = rect(a.x, a.y, math.radians(rot.yaw), half.x, half.y); mx, my = b.x - a.x, b.y - a.y; best = None
    reach = math.hypot(half.x, half.y) + math.hypot(mx, my)
    for W_ in G.walls:
        if abs((a.x - W_[0]) * -W_[3] + (a.y - W_[1]) * W_[2]) > reach + W_[5]: continue
        h = sweep_rect(car, W_, mx, my)
        if h and (best is None or h[0] < best[0]): best = (h[0], h[1], W_)
    if best is None: return None
    t, n, W_ = best; moved = (car[0] + mx * t,) + (car[1] + my * t,) + car[2:]
    P = [p for p in corners(moved) if inside(p, W_)] + [p for p in corners(W_) if inside(p, moved)] or [(W_[0], W_[1])]
    return Hit(t, (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P), a.z), (n[0], n[1], 0.0))
def height(x, y): return G.slope[0] * x + G.slope[1] * y
def feel(w, x, y, z, up=45.0, down=170.0): h = height(x, y); return h if z - down <= h <= z + up else None
unreal.SystemLibrary.box_trace_single = staticmethod(trace); D.scan = lambda *a, **k: None; D.surface = lambda x, y: 2 if G.grass else 0; D.feel = feel


def parked(x, y, a, i): return (x, y, math.hypot(200, 80), 1, (200.0, 80.0, math.cos(a), math.sin(a)), height(x, y) - 50.0, height(x, y) + 160.0, ('car', i))
def post(x, y, i): return (x, y, 9.0, 0, None, height(x, y) - 100.0, height(x, y) + 500.0, ('post', i))
def make(seed):
    """one drive: the kind, the weather, the ground, what stands about, and what he presses in every picture"""
    R = random.Random(seed); kind = R.choice(sorted(D.kinds())); wet = R.choice([0.0, 0.0, 1.0, R.random()])
    hill = R.random() < .35; a = R.uniform(0, 2 * math.pi); g = R.uniform(.02, .12) if hill else 0.0; scene = dict(kind=kind, wet=wet, slope=(g * math.cos(a), g * math.sin(a)), grass=R.random() < .1, walls=[], cars=[], posts=[])
    B = D.kinds()[kind]['box']; start = rect(0.0, 0.0, 0.0, B['length'] / 2 + 25, B['width'] / 2 + 25); tight = R.random() < .5
    def spot(): d = R.uniform(150, 900 if tight else 3000); q = R.uniform(0, 2 * math.pi); return d * math.cos(q), d * math.sin(q)
    for i in range(R.randint(0, 7)):
        x, y = spot(); W_ = (x, y, R.uniform(0, math.pi), R.uniform(50, 1200), R.uniform(8, 25))
        if not depth_of(start, rect(*W_)): scene['walls'].append(W_)
    for i in range(R.randint(0, 14)):
        x, y = spot(); q = (x, y, R.uniform(0, 2 * math.pi))
        if not depth_of(start, rect(*q, 200, 80)): scene['cars'].append(q)
    for i in range(R.randint(0, 5)):
        x, y = spot()
        if not depth_of(start, rect(x, y, 0.0, 10, 10)): scene['posts'].append((x, y))
    fps = R.choice([20, 25, 30, 45, 60, 90, 120, 144, R.uniform(20, 144)]); uneven = R.random() < .4; T_ = 0.0; segs = []
    while T_ < SECS:
        keys = [k for k in (R.choice(['W', 'W', 'W', 'S', 'S', '']), R.choice(['A', 'D', '', ''])) if k] + (['SpaceBar'] if R.random() < .07 else [])
        long_ = R.uniform(.15, 4.0 if R.random() < .15 else 1.6); dts = []; t = 0.0
        while t < long_:
            d = 1.0 / (R.uniform(20, 144) if uneven else fps)
            if R.random() < .003: d = R.uniform(.08, .6)          # a hitch
            dts.append(d); t += d
        segs.append((tuple(keys), tuple(dts))); T_ += t
    return scene, segs


def depths(c):
    B = c['K']['box']; a = math.radians(c['yaw']); R = B['length'] / 2; thing = rect(c['x'], c['y'], a, B['length'] / 2 - 3, B['width'] / 2 - 3)
    mid = D.at(D.axes(c['gp'], c['yaw'], c['gr']), (c['x'], c['y'], 0.0), (0.0, 0.0, (30.0 + B['height'] - 14.0) / 2)); wall = rect(mid[0], mid[1], a, B['length'] / 2 - 5, B['width'] / 2 - 4)          # leaning with the ground, as the game's trace box does
    dw = max([depth_of(wall, w) for w in G.walls if abs((mid[0] - w[0]) * -w[3] + (mid[1] - w[1]) * w[2]) < R + w[5]] or [0.0]); dc = 0.0
    for o in G.things:
        if (o[0] - c['x']) ** 2 + (o[1] - c['y']) ** 2 > (R + o[2] + 20) ** 2: continue
        if o[3]: dc = max(dc, depth_of(thing, rect(o[0], o[1], math.atan2(o[4][3], o[4][2]), o[4][0], o[4][1])))
        else:
            dx, dy = o[0] - c['x'], o[1] - c['y']; u, v = dx * thing[2] + dy * thing[3], -dx * thing[3] + dy * thing[2]; d = math.hypot(u - max(-thing[4], min(u, thing[4])), v - max(-thing[5], min(v, thing[5])))
            dc = max(dc, o[2] - d if d else o[2] + min(thing[4] - abs(u), thing[5] - abs(v)))
    return dw, dc
def way_free(c, sign, far=60.0):
    B = c['K']['box']; a = math.radians(c['yaw']); me = rect(c['x'], c['y'], a, B['length'] / 2 - 1, B['width'] / 2 - 1); mx, my = sign * far * me[2], sign * far * me[3]
    others = list(G.walls) + [rect(o[0], o[1], math.atan2(o[4][3], o[4][2]), o[4][0], o[4][1]) if o[3] else rect(o[0], o[1], 0.0, o[2], o[2]) for o in G.things]
    return not any(sweep_rect(me, o, mx, my) for o in others)
def cannot_leave(g, c):
    """a way is free straight ahead or behind, and 4 s of the keys do not take it there: which way, else None"""
    keep = {k: copy.copy(v) for k, v in c.items() if k not in ('a', 'K', 'l', 'lit')}; S_ = {k: copy.copy(D.S.get(k)) for k in ('t', 'tell', 'down', 'fail')}; t0 = W.GAME['t']; n = len(g.log)
    def back(): c.update({k: copy.copy(v) for k, v in keep.items()}); D.S.update(S_); W.GAME['t'] = t0
    def tries(*plan):
        back(); x, y = c['x'], c['y']; far = 0.0
        for key, secs in plan:
            for _ in range(int(secs * 30)): g.step(key, dt=1 / 30); far = max(far, math.hypot(c['x'] - x, c['y'] - y))
        return far > 25.0
    bad = None
    for sign, key, other in ((1, 'W', 'S'), (-1, 'S', 'W')):
        if way_free(keep_at(c, keep), sign) and not tries((key, 4.0)) and not tries((other, 1.0), (key, 3.0)): bad = 'forward' if sign > 0 else 'back'; break
        back()
    back(); del g.log[n:]; return bad
def keep_at(c, keep): c.update(x=keep['x'], y=keep['y'], yaw=keep['yaw']); return c


def run(scene, segs, want=None):
    """drives it; returns the faults {kind: (seconds, words)} (the first of each kind), or stops at the first `want`"""
    G.walls = [rect(*w) for w in scene['walls']]; G.slope = scene['slope']; G.grass = scene['grass']; G.things = [parked(x, y, a, i) for i, (x, y, a) in enumerate(scene['cars'])] + [post(x, y, i) for i, (x, y) in enumerate(scene['posts'])]
    D.wet = lambda: scene['wet']
    with contextlib.redirect_stdout(io.StringIO()): g, c = fresh(scene['kind'])
    D.S['near'] = [dict(near=G.things)]; D.S['fail'] = 0; found = {}; flat = G.slope == (0.0, 0.0); K = c['K']; top = K['top_speed_mph'] / MPH
    c['w'] = [height(*K['wheels'][n][:2]) for n in ('fl', 'fr', 'rl', 'rr')]; c['ws'] = list(c['w']); h, c['gp'], c['gr'] = D.plane(c, c['w']); c.update(z=h, hz=h, zb=h, pitch=c['gp'], roll=c['gr'])          # parked on the slope, not level above it
    T_ = 0.0; still = 0.0; asked = -9.0
    def fault(k, words):
        found.setdefault(k, (round(T_, 2), words))
    for keys, dts in segs:
        for d in dts:
            b = (c['x'], c['y'], c['yaw'], c['v'], c['vy'], c['r'], c['zb'])
            try:
                with contextlib.redirect_stdout(io.StringIO()) as out: g.step(*keys, dt=d)
            except Exception as e: fault('exception', repr(e)); return found
            T_ += d; e = min(max(d, .001), .05)
            if D.S['fail'] or D.S['car'] is None: fault('exception', out.getvalue()[-200:]); return found
            if not all(math.isfinite(c[k]) for k in ('x', 'y', 'yaw', 'v', 'vy', 'r', 'pitch', 'roll', 'zb')): fault('nan', ''); return found
            moved = math.hypot(c['x'] - b[0], c['y'] - b[1]); speed = max(math.hypot(b[3], b[4]), math.hypot(c['v'], c['vy'])); spin = max(abs(b[5]), abs(c['r']))
            turn = abs(D.norm(c['yaw'] - b[2])); allowed = (speed + 2.5 * spin) * 100 * e * 1.2 + 6.0
            if moved > allowed or turn > math.degrees(spin + .5) * e * 1.2 + 2.0 or abs(c['zb'] - b[6]) > 12.0 + speed * 100 * e * .3: fault('jump', 'moved %.1f cm (speed allows %.1f), turned %.1f deg, body up %.1f cm' % (moved, allowed, turn, c['zb'] - b[6]))
            if flat and (c['v'] > top + 1.0 or c['v'] < -6.0): fault('fast', '%.1f mph' % (c['v'] * MPH))          # on hills, rolling down is allowed to be faster
            if flat and 'W' not in keys and 'S' not in keys:
                if b[3] == 0 and b[4] == 0 and b[5] == 0 and moved > .5: fault('self', 'stood, then moved %.1f cm' % moved)
                elif abs(c['v']) > abs(b[3]) + .5 and not c['why']: fault('self', 'no pedal, speed %.2f to %.2f m/s' % (b[3], c['v']))
            dw, dc = depths(c)
            if dw > DEEP: fault('wall', '%.1f cm' % dw)
            if dc > DEEP: fault('car', '%.1f cm' % dc)
            still = still + d if abs(c['v']) < .1 and ('W' in keys or 'S' in keys) else 0.0
            if still > 1.0 and T_ - asked > 3.0 and 'stuck' not in found:
                asked = T_; w = cannot_leave(g, c)
                if w: fault('stuck', 'free %s at %.0f, %.0f cm heading %.0f' % (w, c['x'], c['y'], c['yaw']))
            if want in found: return found
    if 'stuck' not in found:
        w = cannot_leave(g, c)
        if w: fault('stuck', 'free %s at %.0f, %.0f cm heading %.0f' % (w, c['x'], c['y'], c['yaw']))
    return found
def one(seed):
    scene, segs = make(seed); return seed, scene['kind'], run(scene, segs)


def shrink(seed, k):
    """the same fault with as little as possible: fewer things, level and dry, fewer key presses"""
    scene, segs = make(seed)
    def bad(sc, sg): return k in run(sc, sg, k)
    for key, plain in (('slope', (0.0, 0.0)), ('wet', 0.0), ('grass', False)):
        if scene[key] != plain and bad(dict(scene, **{key: plain}), segs): scene = dict(scene, **{key: plain})
    for name in ('walls', 'cars', 'posts'):
        for x in list(scene[name]):
            sc = dict(scene, **{name: [y for y in scene[name] if y is not x]})
            if bad(sc, segs): scene = sc
    size = max(1, len(segs) // 2)
    while size:
        i = 0
        while i < len(segs):
            sg = segs[:i] + segs[i + size:]
            if sg and bad(scene, sg): segs = sg
            else: i += size
        size //= 2
    return scene, segs, run(scene, segs, k)[k]
def tell(scene, segs, at):
    fps = [1 / d for _, dts in segs for d in dts]
    print('      %s, wet %.2f, slope %.3f %.3f, grass %s; %.0f-%.0f pictures a second; fault at %.2f s: %s' % (scene['kind'], scene['wet'], *scene['slope'], scene['grass'], min(fps), max(fps), at[0], at[1]))
    for name in ('walls', 'cars', 'posts'):
        if scene[name]: print('      %s: %s' % (name, ' '.join('(' + ', '.join('%.4g' % v for v in q) + ')' for q in scene[name])))
    print('      keys: ' + ', '.join('%s %.2f s' % ('+'.join(k) or 'nothing', sum(d)) for k, d in segs))


if __name__ == '__main__':
    with multiprocessing.get_context('fork').Pool(os.cpu_count()) as P: R = P.map(one, range(SEED, SEED + N), 4)
    by = collections.defaultdict(list)
    for seed, kind, found in R:
        for k, v in found.items(): by[k].append((seed, kind, v))
    print('%s: %d drives of %.0f s, seeds %d to %d, %d with a fault' % (os.environ.get('DRIVE', 'drive_r1.py'), N, SECS, SEED, SEED + N - 1, sum(bool(f) for *_, f in R)))
    for k, name in NAMES.items():
        L = by.get(k, [])
        print('  %-42s %4d drives%s' % (name, len(L), '   seeds ' + ' '.join(str(s) for s, *_ in L[:8]) if L else ''))
        if L and SHRINK:
            seed, _, v = min(L, key=lambda q: q[2][0]); sc, sg, at = shrink(seed, k); print('    shortest found, from seed %d:' % seed); tell(sc, sg, at)
