"""What the playback itself does to the cars (job 29).   python3 play.py traffic_fast.py|traffic_r2.py recording.bin [--net net.bin] [--lights] [--way 30] [--secs 240] [--at twin_bridges,met_office]

odd.py looks at a recording by its own clock.  In the game every car has a clock of its own, which runs slower while something is in its way.  Here the script of the cars runs through the stand-in for Unreal, 60 pictures a second,
a player beside the road at big junctions (nearest place 6 m or more from every lane), or with --way for so many seconds in the middle of the lane that carries most cars there, then beside it again.  Counted:
 behind      seconds the cars run behind their clock                 together    two cars in one place (outlines 15 cm slimmer), seconds a minute, pairs
 red         cars whose nose passes a line at red, of how many       jumps       moves of more than 120 cm in a picture"""
import collections, importlib.util, json, math, os, re, statistics, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); LI = os.path.join(UP, 'lights'); sys.path[:0] = [HERE, UP, LI]
import numpy as np, unreal as U, recording as RC
FPS = 60; OVER = 60.0          # cars stand with their noses at the line, a few cm this side or that: only who comes 60 cm over it has passed it
def cars(which, rec, net, lights=False):
    """the script of the cars on a folder of its own with this recording and this net"""
    d = tempfile.mkdtemp(); os.makedirs(d + '/traffic'); lab = re.search(r'(\d{4})\.bin', rec).group(1); f = next(q for q in (which, os.path.join(HERE, which), os.path.join(UP, which)) if os.path.isfile(q)); more = [(os.path.join(LI, n), 'traffic/' + n) for n in ('lights_%s.bin' % lab, 'stops.json')] if lights else []
    for a, b in [(rec, 'traffic/traffic_%s.bin' % lab), (net, 'traffic/traffic_net.bin'), (os.path.join(UP, 'unreal_drive'), 'unreal_drive')] + more: os.symlink(os.path.abspath(a), os.path.join(d, b))
    g = d + '/traffic_r1.py'; open(g, 'w', encoding='utf-8').write(open(f, encoding='utf-8').read()); s = importlib.util.spec_from_file_location('traffic_r1', g); m = importlib.util.module_from_spec(s); sys.modules['traffic_r1'] = m; s.loader.exec_module(m); m.TIMES = (lab,); return m, lab
def world(T):
    del U.ACTORS[:]; a = U.Actor(T.LABEL)
    for n, (path, paint, count) in sorted(T.comp_names().items()): a._comps.append(U.InstancedStaticMeshComponent('TR_' + n, path.split('/')[-1], 'MI_House_cr_paint_' + paint if paint else None, count))
    U.ACTORS.append(a); U.ACTORS.extend(U.SpotLight(T.LIGHT + str(i + 1)) for i in range(T.POOL)); T.reset(); T.S['label'] = None; T.S['veh'] = None; return U.World()
def stand(N, x, y):
    """a place beside the road near x, y"""
    P = N.pts[:, :2]; near = P[(abs(P[:, 0] - x) < 9000) & (abs(P[:, 1] - y) < 9000)]
    for r in range(0, 8000, 100):
        for a in range(0, 360, 15):
            q = np.array([x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))])
            if np.hypot(*(near - q).T).min() > 600.0: return q
    raise SystemExit('no place beside the road')
class Shown:
    """light by group and second"""
    def __init__(s, lab):
        h, A = RC.read(os.path.join(LI, 'lights_%s.bin' % lab)); s.g = {g['id']: i for i, g in enumerate(h['groups'])}; s.dt = h['dt']; s.g0, s.t, s.c = A['g0'], A['t'], A['c']; s.lines = [(s.g[g['id']], x, y, c, q) for g in json.load(open(os.path.join(LI, 'lines.json'))) for _, x, y, c, q, *_ in g['at'] if g['id'] in s.g]
    def at(s, g, t): a, b = s.g0[g], s.g0[g + 1]; return int(s.c[a + np.searchsorted(s.t[a:b], t / s.dt, side='right') - 1])
def run(T, lab, N, where, busy, secs, way, L, t0=600.0):
    w = world(T); p = U.Actor('player'); hour = int(lab[:2]) + int(lab[2:]) / 60.0; p.loc = U.Vector(where[0], where[1], 7000.0); T.tick(w, p, 1 / FPS, hour, 0.0); t0 = min(t0, T.S['veh']['T'] - secs - 5.0); T.S['t'] = t0; T._clear(); last = {}; R = collections.Counter(); lag = []; ms = []; pairs = set(); red = []; far = 0.0
    lines = [q for q in L.lines if math.hypot(q[1] - where[0], q[2] - where[1]) < 30000.0] if L else []
    for k in range(int(secs * FPS)):
        t = k / FPS; q = busy if way and 5.0 <= t < 5.0 + way else where; p.loc = U.Vector(float(q[0]), float(q[1]), 7000.0); a = time.perf_counter(); T.tick(w, p, 1 / FPS, hour, 0.0); ms.append((time.perf_counter() - a) * 1000)
        if k < 60: continue
        now = {}
        for v in T.S['shown'].values():
            f = v.slot[0].c.inst[v.slot[1]]
            if f is None or f.translation.z < -1e5: continue
            now[v.i] = (f.translation.x, f.translation.y, v.cy, v.sy, v.K['_hl'], v.K['_hw'], v.lag)
        for i, q in now.items():
            if i in last:
                m = math.hypot(q[0] - last[i][0], q[1] - last[i][1]); far = max(far, m); R['jumps'] += m > 120.0
                if L and m > 0.0:
                    x1, y1 = q[0] + q[2] * q[4], q[1] + q[3] * q[4]; x0, y0 = last[i][0] + last[i][2] * q[4], last[i][1] + last[i][3] * q[4]
                    for g, lx, ly, c, s in lines:
                        if (x1 - lx) * c + (y1 - ly) * s >= OVER > (x0 - lx) * c + (y0 - ly) * s and abs((y1 - ly) * c - (x1 - lx) * s) < 160.0 and q[2] * c + q[3] * s > .7:
                            z = L.at(g, T.S['t']); R['line'] += 1; R['late'] += q[6] > .3; R['red'] += z in (1, 2)
                            if z in (1, 2): red.append((round(T.S['t'], 1), i, round(q[6], 1)))
        if k % 6 == 0 and len(now) > 1:
            I = list(now); Q = np.array([now[i] for i in I]); lag += list(Q[:, 6]); A = np.c_[I, Q[:, :6]]; d = np.hypot(Q[:, None, 0] - Q[None, :, 0], Q[:, None, 1] - Q[None, :, 1]); r = Q[:, 4] + Q[:, 5]; u, w_ = np.nonzero(np.triu(d < r[:, None] + r[None, :], 1))
            if len(u):
                h = RC.over(A[u], A[w_])
                for a_, b_ in zip(u[h], w_[h]): R['together'] += 1; pairs.add((I[a_], I[b_])); R['together late'] += max(Q[a_, 6], Q[b_, 6]) > .3
        last = now
    lag = np.array(lag); return dict(R, pairs=len(pairs), lag=lag, ms=ms, far=far, secs=secs, fail=T.S['fail'], reds=red)
def main():
    a = sys.argv[1:]; opt = lambda n, d=None: a[a.index(n) + 1] if n in a else d; which = next(q for q in a if q.endswith('.py')); recs = [q for q in a if q.endswith('.bin') and q != opt('--net')]; net = opt('--net', os.path.join(UP, 'now', 'traffic_net.bin')); way = float(opt('--way', 0)); secs = float(opt('--secs', 240)); N = RC.Net(net)
    H = json.load(open(os.path.join(LI, 'heads.json'), encoding='utf-8'))
    print('| %s%s | behind its clock, half / 95 in 100 / most, s | together, s a minute (of these with a late car), pairs | past a line, of these late, at red | jumps | ms a picture, 95 in 100 |\n|---|---|---|---|---|---|' % (which, ', %g s in the way' % way if way else ''))
    for rec in recs:
        T, lab = cars(which, rec, net, '--lights' in a); L = Shown(lab) if '--lights' in a else None; h, A = RC.read(rec); K = np.bincount(A['pl'], minlength=len(N.start) - 1)
        for site in opt('--at', 'twin_bridges,met_office,sports_centre').split(','):
            X = np.array([q['at'][:2] for q in H if q['site'] == site]).mean(0); mid = np.array([N.pts[(N.start[l] + N.start[l + 1]) // 2, :2] for l in range(len(N.start) - 1)]); near = np.hypot(*(mid - X).T) < 15000.0; l = int(np.argmax(np.where(near, K, -1))); where = stand(N, *X); r = run(T, lab, N, where, mid[l], secs, way, L); lag = r['lag']; m = secs / 60.0
            print('| %s %s | %.1f / %.1f / %.1f | %.1f (%.1f), %d | %s | %d, longest %.0f cm | %.2f, %.2f%s |' % (os.path.basename(rec), site, np.median(lag), np.percentile(lag, 95), lag.max(), r.get('together', 0) * .1 / m, r.get('together late', 0) * .1 / m, r['pairs'], '%d, %d, **%d**' % (r.get('line', 0), r.get('late', 0), r.get('red', 0)) if L else '-', r.get('jumps', 0), r['far'], statistics.mean(r['ms']), sorted(r['ms'])[int(len(r['ms']) * .95)], ', %d FAULTS' % r['fail'] if r['fail'] else ''), flush=True)
if __name__ == '__main__': main()
