"""Leaving cars out (job 32): the ranks in the recordings, and traffic_r4.py.   python3 test_share.py [1730 ...] [ranks] [same] [leaving]     the recordings lie in this folder or in the one FOLDER names

 1  a share of the cars left out by rank: as many everywhere?  (each square of 500 m with at least 300 cars, each ten minutes)
 2  holes in queues: places where two cars stand behind each other in the queue that is left, with room for a car or more between them where one was left out
 3  the older playbacks read the new files, and do the same with them as with a file without ranks
 4  traffic_r4.py: told to leave out a share; by itself, when the PC is slow; nobody goes or comes within 150 m where the player looks; and with all cars it does the same as traffic_r3.py"""
import collections, json, math, os, statistics, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); TR = os.environ.get('TRAFFIC') or os.path.join(HERE, '..'); FO = os.environ.get('FOLDER') or HERE; sys.path[:0] = [os.path.join(TR, d) for d in ('odd', 'lights', 'pc', '')]
import numpy as np, recording as RC, unreal as U, play as PL; U.log_warning = lambda *a: None
from scipy.spatial import cKDTree
bad = []
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what, flush=True)
    return ok
def rec(label): return os.path.join(FO, 'traffic_%s.bin' % label)
# ---------------------------------------------------------------- 1, 2
def evenly(label, N):
    h, A = RC.read(rec(label)); rk = np.array(A['rank']); n = len(rk); R = RC.Rec(rec(label), N); print('\n1. %s:%s, %d cars: left out by rank, and what is missing in each square of 500 m in each ten minutes (squares and times with at least 300 cars together)' % (label[:2], label[2:], n))
    cell = collections.defaultdict(lambda: np.zeros(256)); seen = collections.defaultdict(set)
    for a in np.arange(0.0, R.T - 1.0, 30.0):
        F, _ = RC.film(R, a, a + .1, 1.0)
        for f in F:
            i = int(f[0]); z = (int(f[2] // 50000), int(f[3] // 50000)); t = int(a // 600)
            for key in (('place', z), ('time', t)):
                if i not in seen[key]: seen[key].add(i); cell[key][rk[i]] += 1
    for leave in (.1, .2, .3, .4, .5):
        k = int(round(256 * leave)); P = [c[:k].sum() / c.sum() for key, c in cell.items() if key[0] == 'place' and c.sum() >= 300]; T = [c[:k].sum() / c.sum() for key, c in cell.items() if key[0] == 'time' and c.sum() >= 300]
        print('   %2.0f %% left out: %d of %d cars = %.1f %%; in the squares %.0f to %.0f %% (middle half %.0f to %.0f), in the ten-minute pieces %.0f to %.0f %%' % (leave * 100, (rk < k).sum(), n, 100 * (rk < k).mean(), 100 * min(P), 100 * max(P), *(100 * np.percentile(P, (25, 75))), 100 * min(T), 100 * max(T)))
        must(abs((rk < k).mean() - leave) < .01, 'not the share that was asked for'); must(max(abs(np.percentile(P, (10, 90)) - leave)) < .06 and max(abs(np.array(P) - leave)) < .1 + leave / 10, 'not even over the town')
    return R, rk
def holes(label, R, rk, step=20.0):
    """rows of standing cars, each with the next one behind it; a hole: after leaving out, the next one behind stands more than 3 m further away than the car left out between them is long"""
    print('\n2. holes in queues at %s:%s (looked at every %d s)' % (label[:2], label[2:], step)); res = {k: [0, 0, 0] for k in (.1, .2, .3, .4, .5)}; inside = 0; standing = 0
    for a in np.arange(5.0, R.T - 1.5, step):          # (l5_export.py counted at 0, 10, 20 ... s; here it is looked at in between)
        F, _ = RC.film(R, a, a + .1, 1.0); G, _ = RC.film(R, a + .5, a + .6, 1.0); go = {int(g[0]): g[9] for g in G}; f = F[np.array([abs(go.get(int(z[0]), 1e9) - z[9]) < .15 for z in F], bool)] if len(F) else F
        if len(f) < 2: continue
        nxt = {}
        for i, j in cKDTree(f[:, 2:4]).query_pairs(1500.0):
            for m, n in ((i, j), (j, i)):
                if f[m, 5] * f[n, 5] + f[m, 6] * f[n, 6] < .8 or abs(f[m, 4] - f[n, 4]) > 250: continue
                dx, dy = f[n, 2] - f[m, 2], f[n, 3] - f[m, 3]; al = -(dx * f[m, 5] + dy * f[m, 6]) - f[m, 7] - f[n, 7]; la = abs(dy * f[m, 5] - dx * f[m, 6])
                if -50 < al < 700 and la < 160 and (m not in nxt or al < nxt[m][0]): nxt[m] = (al, n)
        has = {n for _, n in nxt.values()}; standing += len(f)
        for m in nxt:
            if m in has: continue
            Q = [m]
            while Q[-1] in nxt and nxt[Q[-1]][1] not in Q: Q.append(nxt[Q[-1]][1])
            r = rk[[int(f[i, 0]) for i in Q]]; inside += len(Q)
            for lv in res:
                k = r >= int(round(256 * lv)); res[lv][1] += int((~k).sum())
                if k.any(): last = np.nonzero(k)[0].max(); res[lv][0] += int((~k[:last]).sum()); res[lv][2] += int((np.diff(np.nonzero(k)[0]) > 1).sum() + (not k[0]))
    print('   %d times a car stood, %d of them in a row of two or more' % (standing, inside))
    for lv, (hole, out, places) in res.items():
        print('   %2.0f %% left out: %d of the cars in rows were left out (%.0f %%); %d of these with somebody still standing behind them = %.1f %% of the rows\' cars' % (100 * lv, out, 100 * out / inside, hole, 100 * hole / inside)); must(hole / inside < (.01 if lv < .25 else .03), 'holes in queues')
# ---------------------------------------------------------------- 3, 4
R3 = os.path.join(TR, 'pc', 'traffic_r3.py'); R4 = os.path.join(HERE, 'traffic_r4.py'); NET = os.path.join(TR, 'now', 'traffic_net.bin'); FPS = 60; SPOT = (126500.0 - 300000.0, 300000.0 - 393500.0)          # Twin Bridges, as in bench.py
def without(label):
    """the same recording, its ranks taken away"""
    import struct, zlib
    b = open(rec(label), 'rb').read(); n = struct.unpack('<I', b[8:12])[0]; h = json.loads(b[12:12 + n]); raw = zlib.decompress(b[12 + n:]); o = 0; keep = []; size = {'B': 1, 'b': 1, 'H': 2, 'h': 2, 'I': 4, 'i': 4, 'f': 4}
    for name, code, count in h['arrays']:
        k = size[code] * count; keep += [raw[o:o + k]] if name != 'rank' else []; o += k
    h['arrays'] = [q for q in h['arrays'] if q[0] != 'rank']; H = json.dumps(h).encode(); d = tempfile.mkdtemp(); f = os.path.join(d, 'traffic_%s.bin' % label); open(f, 'wb').write(b[:8] + struct.pack('<I', len(H)) + H + zlib.compress(b''.join(keep), 1)); return f
class Play:
    """one script with one recording, the player at Twin Bridges, looking east"""
    def __init__(s, which, path, N, t0=900.0):
        PL.LI = os.path.dirname(path) if os.path.isfile(os.path.join(os.path.dirname(path), 'lights_%s.bin' % path[-8:-4])) else PL.LI
        s.T, lab = PL.cars(which, path, NET); s.hour = int(lab[:2]) + int(lab[2:]) / 60.0; s.w = PL.world(s.T); s.p = U.Actor('player'); x, y = PL.stand(N, *SPOT); s.p.loc = U.Vector(float(x), float(y), 7000.0); s.tick(); s.T.S['t'] = t0; s.T._clear(); s.ms = []
    def tick(s): a = time.perf_counter(); s.T.tick(s.w, s.p, 1 / FPS, s.hour, 0.0); return (time.perf_counter() - a) * 1000.0
    def seen(s): return {v.i: (round(v.x, 2), round(v.y, 2), round(v.yaw, 3)) for v in s.T.S['shown'].values()}
def same(label, N, secs=60):
    print('\n3. with and without ranks in the file, %d s at Twin Bridges, picture for picture' % secs); f = without(label)
    for name, a, b in (('traffic_r1.py', (os.path.join(TR, 'traffic_r1.py'), rec(label)), (os.path.join(TR, 'traffic_r1.py'), f)), ('traffic_r2.py', (os.path.join(TR, 'odd', 'traffic_r2.py'), rec(label)), (os.path.join(TR, 'odd', 'traffic_r2.py'), f)), ('traffic_r3.py', (R3, rec(label)), (R3, f)), ('traffic_r4.py with all cars, and traffic_r3.py', (R4, rec(label)), (R3, rec(label)))):
        x, y = Play(*a, N), Play(*b, N); n = 0
        if name.startswith('traffic_r4'): x.T.share(1.0)
        for k in range(secs * FPS):
            x.tick(); y.tick()
            if k % 5 == 0: n += x.seen() != y.seen()
        print('   %-48s %d cars shown, faults %d, pictures that differ: %d of %d' % (name, len(x.seen()), x.T.S['fail'], n, secs * FPS // 5)); must(n == 0 and x.T.S['fail'] == 0 and len(x.seen()) > 20, name + ' plays the new file in another way')
def seen_by(x, y, px, py, look):
    """nearer than 148 m and within 70 degrees of where he looks (the script itself reckons with 150 m and 80 degrees, from the car's nose; here x, y is its middle)"""
    dx, dy = x - px, y - py; d = math.hypot(dx, dy); return d < 14800.0 and dx * look[0] + dy * look[1] > .34 * d
def watch(P, secs, each=None):
    """plays on; who comes or goes before his eyes"""
    T = P.T; last = None; come = gone = 0; ms = []; n = []
    for k in range(int(secs * FPS)):
        if each: each(k)
        ms.append(P.tick()); now = {v.i: (v.x, v.y) for v in T.S['shown'].values()}; look = T._looks(P.p); px, py = P.p.loc.x, P.p.loc.y; n.append(len(now))
        if last is not None:
            come += sum(seen_by(*now[i], px, py, look) for i in now if i not in last); gone += sum(seen_by(*last[i], px, py, look) for i in last if i not in now)
        last = now
    return come, gone, ms, n
def leaving(label, N):
    print('\n4. leaving cars out while it plays, at Twin Bridges (he looks to one side for 30 s, then turns round)'); P = Play(R4, rec(label), N); watch(P, 20); n0 = len(P.seen())
    for x in (.8, .5, 1.0):
        P.T.share(x); c1, g1, _, n = watch(P, 30); P.p.rot.yaw = (P.p.rot.yaw + 180.0) % 360.0; watch(P, .2); c2, g2, ms, n = watch(P, 30); rk = P.T.S['veh']['A']['rank']; low = sum(rk[i] < P.T.S['leave'] for i in P.seen()); print('   told %3.0f %%: %d cars shown (all: %d), %d of them should be gone but he sees them; came or went within 150 m before his eyes: %d; %.2f ms' % (100 * x, n[-1], n0, low, c1 + g1 + c2 + g2, statistics.mean(ms))); must(c1 + g1 + c2 + g2 == 0, 'somebody came or went before his eyes')
    print('   by itself, on a PC that needs 3 thousandths of a ms more for each part it moves:'); P = Play(R4, rec(label), N); watch(P, 10); C = U.InstancedStaticMeshComponent; real = C.batch_update_instances_transforms
    def slow(s, *a):
        end = time.perf_counter() + 3e-6 * len(a[1])
        while time.perf_counter() < end: pass
        return real(s, *a)
    turn = lambda k: setattr(P.p.rot, 'yaw', (k // (8 * FPS)) * 120.0 % 360.0) if k % (8 * FPS) == 0 else None          # he looks somewhere else every 8 s
    try:
        C.batch_update_instances_transforms = slow
        for k in range(6): c, g, ms, n = watch(P, 16, turn); print('      after %3d s: %3.0f %% of the cars, %3d shown, %.2f ms a picture' % (16 * k + 16, 100 * P.T.S['share'], n[-1], statistics.mean(ms)), flush=True)
        must(statistics.mean(ms) < 1.1 * P.T.BUDGET or P.T.S['share'] <= P.T.LEAST + .001, 'it does not come down to its budget')
    finally: C.batch_update_instances_transforms = real
    for k in range(5): c, g, ms, n = watch(P, 16, turn)
    print('      the PC is quick again, 80 s later: %3.0f %% of the cars, %d shown, %.2f ms a picture;  %s' % (100 * P.T.S['share'], n[-1], statistics.mean(ms), P.T.status())); must(P.T.S['share'] > .75 or statistics.mean(ms) > .8 * P.T.BUDGET, 'the cars do not come back')
if __name__ == '__main__':
    N = RC.Net(NET); sys.argv = sys.argv if len(sys.argv) > 1 else sys.argv + ['ranks', 'same', 'leaving']; L = [a for a in sys.argv[1:] if a.isdigit()] or ['0800', '1400', '1730']
    some = [a for a in sys.argv[1:] if not a.isdigit()]
    if not some or 'ranks' in some:
        for l in L: R, rk = evenly(l, N); holes(l, R, rk)
    if not some or 'same' in some: same(L[-1], N)
    if not some or 'leaving' in some: leaving(L[-1], N)
    print('\n' + ('all right' if not bad else '%d WRONG: %s' % (len(bad), '; '.join(sorted(set(bad))))))
