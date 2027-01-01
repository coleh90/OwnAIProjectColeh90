"""The raw data of roads, paths and places, read anew for job 21.  Nothing of route_r1, walk_route_r1, voice_r1 or place_facts is used here."""
import gzip, heapq, json, math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SAT = os.path.join(HERE, '..', 'bench', 'satnav')
def ways(name):
    with gzip.open(os.path.join(SAT, name + '.json.gz'), 'rt', encoding='utf-8') as f: return json.load(f)['ways']
def places():
    with open(os.path.join(SAT, 'places.json')) as f: return json.load(f)
CAR = ('access', 'vehicle', 'motor_vehicle', 'motorcar')
def car_closed(t): return t.get('highway') == 'busway' or t.get('service') in ('bus', 'busway') or any(t.get(k) == 'no' for k in CAR)
def car_private(t): return t.get('service') in ('driveway', 'parking_aisle', 'drive-through', 'emergency_access') or any(t.get(k) in ('private', 'destination', 'customers', 'delivery', 'permit') for k in CAR)
def way_dir(t):
    """1 only forwards, -1 only backwards, 0 both"""
    if t.get('oneway') == '-1': return -1
    return 1 if t.get('oneway') in ('yes', '1', 'true') or t.get('junction') == 'roundabout' else 0
def limit(t):
    """mph as posted, or None"""
    s = t.get('maxspeed', '').split()
    try: return float(s[0]) if 'mph' in s else float(s[0]) / 1.609344
    except (IndexError, ValueError): return None
class Segs:
    """every piece between two points of a list of ways; nearest() by plain arithmetic over all of them"""
    def __init__(s, ws):
        a, b, k = [], [], []
        for i, w in enumerate(ws):
            for p, q in zip(w['points'], w['points'][1:]):
                if p != q: a.append(p); b.append(q); k.append(i)
        s.ws = ws; s.a = np.array(a, float); s.d = np.array(b, float) - s.a; s.k = np.array(k); s.sq = (s.d ** 2).sum(1)
    def dist(s, e, n):
        t = np.clip(((e - s.a[:, 0]) * s.d[:, 0] + (n - s.a[:, 1]) * s.d[:, 1]) / s.sq, 0, 1); return np.hypot(e - s.a[:, 0] - t * s.d[:, 0], n - s.a[:, 1] - t * s.d[:, 1]), t
    def nearest(s, e, n, ok=None):
        """(metres, number of the way, east, north, compass of the piece)"""
        d, t = s.dist(e, n)
        if ok is not None: d = np.where(ok[s.k], d, 1e9)
        i = int(d.argmin()); x, y = s.a[i] + t[i] * s.d[i]; return float(d[i]), int(s.k[i]), float(x), float(y), math.degrees(math.atan2(s.d[i][0], s.d[i][1])) % 360
class CarNet:
    """what a car may drive along: nodes are points shared by two pieces; out[node] = [(node, metres, way, [points])]"""
    def __init__(s, ws):
        use = {}; keep = [w for w in ws if not car_closed(w['tags'])]
        for w in keep:
            for i, p in enumerate(w['points']): use[tuple(p)] = use.get(tuple(p), 0) + (2 if i in (0, len(w['points']) - 1) else 1)
        s.out = {}; s.ws = keep
        for k, w in enumerate(keep):
            P = [tuple(p) for p in w['points']]; d = way_dir(w['tags']); start = 0
            for i in range(1, len(P)):
                if use[P[i]] > 1 or i == len(P) - 1:
                    part = P[start:i + 1]; start = i; m = sum(math.dist(u, v) for u, v in zip(part, part[1:]))
                    if m <= 0: continue
                    if d >= 0: s.out.setdefault(part[0], []).append((part[-1], m, k, part))
                    if d <= 0: s.out.setdefault(part[-1], []).append((part[0], m, k, part[::-1]))
def bearing(p, q): return math.degrees(math.atan2(q[0] - p[0], q[1] - p[1])) % 360
def turned(a, b): return (b - a + 180) % 360 - 180
class Line:
    """a line of points with the metres along it"""
    def __init__(s, pts):
        s.p = [tuple(q) for i, q in enumerate(pts) if i == 0 or math.dist(q, pts[i - 1]) > .005] or [tuple(pts[0])]
        if len(s.p) == 1: s.p.append((s.p[0][0], s.p[0][1] + .01))
        s.d = [0.0]
        for u, v in zip(s.p, s.p[1:]): s.d.append(s.d[-1] + math.dist(u, v))
        s.m = s.d[-1]
    def at(s, m):
        """east, north, compass at so many metres"""
        import bisect
        i = max(0, min(bisect.bisect_right(s.d, m) - 1, len(s.p) - 2)); u, v = s.p[i], s.p[i + 1]; g = s.d[i + 1] - s.d[i]; f = max(0.0, min(1.0, (m - s.d[i]) / g)) if g else 0.0
        return u[0] + (v[0] - u[0]) * f, u[1] + (v[1] - u[1]) * f, bearing(u, v)
    def near(s, e, n, lo=0.0, hi=1e18):
        """metres along of the nearest spot between lo and hi, and how far away it is"""
        best = (1e18, 0.0)
        for i in range(len(s.p) - 1):
            if s.d[i + 1] < lo or s.d[i] > hi: continue
            (ax, ay), (bx, by) = s.p[i], s.p[i + 1]; dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy
            if not q: continue
            t = max(0.0, min(1.0, ((e - ax) * dx + (n - ay) * dy) / q)); a = min(max(s.d[i] + t * (s.d[i + 1] - s.d[i]), lo), hi)
            best = min(best, (math.hypot(e - ax - t * dx, n - ay - t * dy), a))
        return best[1], best[0]
