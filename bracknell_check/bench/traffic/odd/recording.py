"""A recording of the traffic, read and placed as the game does it, but many moments at once (numpy; for tests only).   jobs 29 and 30

Net(path)          traffic_net.bin: every lane as a line in Unreal cm
Rec(path, net)     traffic_1730.bin: v.path(i, t) and v.place(i, t) are traffic_r1's _at() and _place() for vehicle i at an array of seconds
Buses(clock)       the timetable's buses as outlines at any second of the day (lights/bus_tracks.*)
hits(...)          which outlines overlap
python3 recording.py checks it against traffic_r1 itself."""
import json, math, os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.path.join(HERE, '..'); CODE = {'f': '<f4', 'H': '<u2', 'I': '<u4', 'B': 'u1', 'h': '<i2'}
def read(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[8:12])[0]; head = json.loads(b[12:12 + n]); raw = zlib.decompress(b[12 + n:]); o = 0; A = {}
    for name, code, count in head['arrays']: a = np.frombuffer(raw, CODE[code], count, o); o += a.nbytes; A[name] = a
    return head, A
BIG = 1e7          # cm: more than any lane is long, so that all lanes lie on one long line
class Net:
    def __init__(s, path=None):
        s.head, A = read(path or os.path.join(TR, 'now', 'traffic_net.bin')); s.start = A['start'].astype(np.int64); s.pts = A['pts'].reshape(-1, 3).astype(np.float64); s.cum = A['cum'].astype(np.float64); s.width = A['width'] / 20.0; n = len(s.start) - 1
        s.of = np.repeat(np.arange(n), np.diff(s.start)); s.key = s.of * BIG + s.cum; s.len = s.cum[s.start[1:] - 1]          # cm
    def at(s, l, d):
        """points at d cm along lanes l (arrays); before the beginning and beyond the end: the end itself"""
        l = np.asarray(l, np.int64); d = np.clip(np.asarray(d, float), 0.0, s.len[l]); a = s.start[l]; b = s.start[l + 1] - 1; i = np.clip(np.searchsorted(s.key, l * BIG + d, side='right') - 1, a, np.maximum(a, b - 1)); j = np.minimum(i + 1, b); c0, c1 = s.cum[i], s.cum[j]; w = c1 - c0; f = np.where(w > 0, (d - c0) / np.where(w > 0, w, 1), 0.0)[..., None]; return s.pts[i] + (s.pts[j] - s.pts[i]) * np.clip(f, 0, 1)
def kinds():
    K = json.load(open(os.path.join(TR, 'unreal_drive', 'drive_kinds.json'), encoding='utf-8'))['kinds']; out = {}
    for n, k in K.items(): W = k['wheels']; f = (W['fl'][0] + W['fr'][0]) / 2; r = (W['rl'][0] + W['rr'][0]) / 2; out[n] = dict(nose=k['box']['x1'], f=f, r=r, wb=f - r, hl=k['box']['length'] / 2, hw=k['box']['width'] / 2)
    return out
class Rec:
    def __init__(s, path, net):
        s.net = net; s.head, A = read(path); s.n = s.head['vehicles']; s.dt = s.head['dt']; s.T = s.head['seconds']; s.clock = s.head['clock']; s.D = s.head['lc_blend_m']; s.kt = A['kt'].astype(np.float64) * s.dt; s.ks = A['ks'].astype(np.float64); s.k0 = A['key0'].astype(np.int64); s.p0 = A['pc0'].astype(np.int64); s.pl = A['pl'].astype(np.int64); s.po = A['po'].astype(np.float64) * 2.0; s.ps = A['ps'].astype(np.float64); s.pf = A['pf']; s.kind = A['kind']; s.fl = A.get('fl', np.zeros(s.n, np.uint8)); s.A = A
        K = kinds(); s.K = [K[k] for k in s.head['kinds']]; s.t0 = s.kt[s.k0[:-1]]; s.t1 = s.kt[s.k0[1:] - 1]
    def driven(s, i, t): a, b = s.k0[i], s.k0[i + 1]; return np.interp(t, s.kt[a:b], s.ks[a:b])
    def when(s, i, m):
        """the first second at which vehicle i has driven m metres"""
        a, b = s.k0[i], s.k0[i + 1]; k = np.searchsorted(s.ks[a:b], m, side='left')
        if k == 0: return s.kt[a]
        if k >= b - a: return None
        u, v = s.ks[a + k - 1], s.ks[a + k]; return s.kt[a + k - 1] + (m - u) / (v - u) * (s.kt[a + k] - s.kt[a + k - 1]) if v > u else s.kt[a + k]
    def path(s, i, m):
        """traffic_r1._at: the points of vehicle i's way at m metres driven (array); also the piece each lies on"""
        a, b = s.p0[i], s.p0[i + 1]; PS = s.ps[a:b]; m = np.asarray(m, float); k = np.clip(np.searchsorted(PS, m, side='right') - 1, 0, None); q = a + k; ds = m - PS[k]; P = s.net.at(s.pl[q], s.po[q] + ds * 100.0); n = b - a; nxt = np.minimum(k + 1, n - 1); last = k + 1 >= n
        come = (s.pf[q] > 0) & (k > 0)
        if come.any():
            c = np.nonzero(come)[0]; kc = k[c]; Da = np.where(last[c], s.D, PS[nxt[c]] - PS[kc]); Da = np.minimum(Da, s.D); ok = ds[c] < Da; c = c[ok]
            if len(c): kc = k[c]; w = .5 + ds[c] / (2 * Da[ok]); w = (w * w * (3 - 2 * w))[:, None]; P2 = s.net.at(s.pl[a + kc - 1], s.po[a + kc - 1] + (m[c] - PS[kc - 1]) * 100.0); P[c] = P2 + (P[c] - P2) * w
        go = ~last & (s.pf[a + nxt] > 0)
        if go.any():
            c = np.nonzero(go)[0]; kc = k[c]; Db = np.minimum(PS[kc + 1] - PS[kc], s.D); left = PS[kc + 1] - m[c]; ok = (left < Db) & (Db > 0); c = c[ok]
            if len(c): kc = k[c]; w = .5 - left[ok] / (2 * Db[ok]); w = (w * w * (3 - 2 * w))[:, None]; P2 = s.net.at(s.pl[a + kc + 1], np.maximum(0.0, s.po[a + kc + 1] + (m[c] - PS[kc + 1]) * 100.0)); P[c] = P[c] + (P2 - P[c]) * w
        return P, q
    def place(s, i, t):
        """traffic_r1._place at seconds t (array): dict(x, y, z of the middle on the road, c, s: which way it points, m driven, front, rear: the axles)"""
        K = s.K[s.kind[i]]; m = s.driven(i, t); sf = m - (K['nose'] - K['f']) / 100.0; F, q = s.path(i, sf); R, _ = s.path(i, sf - K['wb'] / 100.0); d = F - R; n = np.hypot(d[:, 0], d[:, 1]); ok = n > 1.0; c = np.where(ok, d[:, 0] / np.where(ok, n, 1), 1.0); e = np.where(ok, d[:, 1] / np.where(ok, n, 1), 0.0)
        if not ok.all():          # it keeps the way it pointed before
            j = np.maximum.accumulate(np.where(ok, np.arange(len(n)), 0)); c, e = c[j], e[j]
        a = -K['r'] / K['wb']; X = R + d * a; return dict(x=X[:, 0], y=X[:, 1], z=X[:, 2], c=c, s=e, m=m, front=F, rear=R, hl=K['hl'], hw=K['hw'], piece=q)
def film(R, t0, t1, step):
    """every vehicle at every moment between: arrays i, k (moment), x, y, z, c, s, hl, hw, m"""
    T = np.arange(t0, t1 + 1e-9, step); out = []
    for i in np.nonzero((R.t0 <= t1) & (R.t1 >= t0))[0]:
        a = int(np.ceil((max(R.t0[i], t0) - t0) / step - 1e-9)); b = int(np.floor((min(R.t1[i], t1) - t0) / step + 1e-9))
        if b < a: continue
        k = np.arange(a, b + 1); p = R.place(i, T[k]); o = np.ones(len(k)); out.append(np.c_[o * i, k, p['x'], p['y'], p['z'], p['c'], p['s'], o * p['hl'], o * p['hw'], p['m']])
    return (np.vstack(out) if out else np.zeros((0, 10))), T
class Buses:
    def __init__(s):
        D = os.path.join(TR, 'lights'); s.B = json.load(open(os.path.join(D, 'bus_tracks.json')))['buses']; Z = np.load(os.path.join(D, 'bus_tracks.npz')); s.T = [Z['b%d' % i].astype(float) for i in range(len(s.B))]
        for T in s.T: T[:, 3] = np.degrees(np.unwrap(np.radians(T[:, 3])))
    def at(s, c):
        """outlines at second c of the day: rows (-1 - number, x, y, cos, sin, half length, half width) in Unreal cm"""
        out = []
        for i, (b, T) in enumerate(zip(s.B, s.T)):
            if not T[0, 0] <= c <= T[-1, 0]: continue
            x, y, h = (np.interp(c, T[:, 0], T[:, q]) for q in (1, 2, 3)); a = math.radians(90 - h); u, v = math.cos(a), math.sin(a); x -= u * b['len'] / 2; y -= v * b['len'] / 2; out.append((-1 - i, (x - 3000) * 100, (3000 - y) * 100, u, -v, b['len'] * 50, b['wid'] * 50))
        return np.array(out) if out else np.zeros((0, 7))
def over(a, b, slim=15.0):
    """do the outlines a and b (rows id, x, y, c, s, hl, hw), slim cm smaller all round, overlap? row by row"""
    dx, dy = b[:, 1] - a[:, 1], b[:, 2] - a[:, 2]; ok = np.ones(len(a), bool)
    for p, q in ((a, b), (b, a)):
        for ax, ay, half in ((p[:, 3], p[:, 4], p[:, 5]), (-p[:, 4], p[:, 3], p[:, 6])): ok &= np.abs(dx * ax + dy * ay) < half - slim + np.abs(q[:, 3] * ax + q[:, 4] * ay) * (q[:, 5] - slim) + np.abs(-q[:, 4] * ax + q[:, 3] * ay) * (q[:, 6] - slim)
    return ok
def hits(R, slim=15.0):
    """pairs of rows (id, x, y, c, s, hl, hw) whose outlines, slim cm smaller all round, overlap"""
    from scipy.spatial import cKDTree
    if len(R) < 2: return np.zeros((0, 2), int)
    P = cKDTree(R[:, 1:3]).query_pairs(1300.0 if (R[:, 0] < 0).any() else 620.0, output_type='ndarray')
    if not len(P): return P
    return P[over(R[P[:, 0]], R[P[:, 1]], slim)]
def main():
    sys.path[:0] = [TR]; import traffic_r1 as T; T.DATA = os.path.join(TR, 'now'); T.KINDS_FILE = os.path.join(TR, 'unreal_drive', 'drive_kinds.json'); T.load_net(); V = T.load('1730'); N = Net(); R = Rec(os.path.join(TR, 'now', 'traffic_1730.bin'), N); q = np.random.default_rng(1); worst = 0.0; n = 0; turn = 0.0
    for i in q.integers(0, R.n, 400):
        t = np.sort(q.uniform(R.t0[i] + .01, R.t1[i] - .01, 40)); p = R.place(i, t); v = T._new(int(i))
        for j, u in enumerate(t):
            T._place(v, u / V['dt']); worst = max(worst, math.dist((v.x, v.y, v.z), (p['x'][j], p['y'][j], p['z'][j]))); turn = max(turn, abs(v.cy - p['c'][j]) + abs(v.sy - p['s'][j]) if j else 0.0); n += 1
    print('%d places of 400 vehicles against traffic_r1._place: at most %.3f cm apart, way they point at most %.5f different' % (n, worst, turn))
if __name__ == '__main__': main()
