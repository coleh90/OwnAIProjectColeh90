"""walkers_r1.py rehearsed with a stand-in for Unreal (job 47).     python3 test_walkers.py [1400]        needs numpy, scipy, shapely; WALKERS names a folder with other files of people
1  the editor: the figures come in, the hidden actors go into the map, again, out
2  look_over(): a made-up town with hills, houses, bridges over the underpasses and lamp posts in the middle of some pavements: is the ground right, and is everybody left out who would walk into something, and nobody else
3  'two' at the stop: they stand there, free of a shelter, and cost nothing
4  'all': on foot in the shopping streets, looking round; down a street; by car; jumps; another time of day; the hour ends and begins again.  Picture after picture: is everybody where the file says, on the ground, with the right movement; does anybody appear or go where the player can see it; never more than 60; nobody walks through the player
5  Play is stopped and pressed again, in a world of the same name
6  the time a picture takes"""
import collections, json, math, os, random, shutil, statistics, sys, tempfile, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, unreal as U
from shapely.geometry import Point, LineString
import check_walkers as CK, ways as WY
SRC = os.environ.get('WALKERS', HERE); LAB = next((a for a in sys.argv[1:] if a.isdigit()), '1400'); bad = []; T = tempfile.mkdtemp(prefix='walk_'); os.makedirs(T + '/traffic'); FPS = 60.0
def must(ok, what):
    if not ok: bad.append(what); print('   WRONG: ' + what, flush=True)
    return ok
shutil.copy(os.path.join(HERE, 'walkers_r1.py'), T); L_ = [l for l in ('0800', '1400', '1730', '2135') if os.path.exists(os.path.join(SRC, 'walkers_%s.bin' % l))]; [shutil.copy(os.path.join(SRC, 'walkers_%s.bin' % l), T + '/traffic') for l in L_]; os.symlink(os.path.join(HERE, '..', 'traffic', 'odd', 'traffic_net_r2.bin'), T + '/traffic/traffic_net.bin'); sys.path.insert(0, T); sys.modules.pop('walkers_r1', None); import importlib.util
q = importlib.util.spec_from_file_location('walkers_r1', T + '/walkers_r1.py'); W = importlib.util.module_from_spec(q); q.loader.exec_module(W)
# ---------------------------------------------------------------- 1
def editor():
    print('1. the editor', flush=True); U.PLAYING[0] = False; P = os.path.join(HERE, '..', 'people')
    for f, d in (('rocketbox', 'rb'), ('r2', 'r2')):
        for n, v in json.load(open(os.path.join(P, f, 'out', 'fbx', 'walk.json'))).items(): U.SECONDS[n] = dict(walk=v['seconds'], stand=v.get('stand', 8.0), **{k: m['seconds'] for k, m in v.get('moves', {}).items()})
    must(W.bring_in(P), 'the figures did not come in'); n = W.prepare(); must(n == sum(W.FIGURES.values()) == len([a for a in U.ACTORS if W.TAG in a.tags]), 'not all actors'); must(W.prepare() == n and len(U.ACTORS) == n, 'prepare() a second time'); must(all(a.hidden and a.c.loc.z < -1e5 for a in U.ACTORS), 'they can be seen'); W.unprepare(); must(not U.ACTORS, 'unprepare()'); W.prepare(); print('   %d actors of %d figures, out and in again' % (n, len(W.FIGURES)))
# ---------------------------------------------------------------- 2
def hills(N):
    """made-up ground that goes up and down with the real roads: their heights, smoothed to squares of 40 m"""
    from scipy.ndimage import gaussian_filter
    P = N.N.pts; c = 4000.0; x0, y0 = -610000.0, -410000.0; nx, ny = 210, 240; i, j = ((P[:, 0] - x0) // c).astype(int).clip(0, nx - 1), ((P[:, 1] - y0) // c).astype(int).clip(0, ny - 1); a = np.zeros((nx, ny)); b = a.copy(); np.add.at(a, (i, j), P[:, 2]); np.add.at(b, (i, j), 1.0); a, b = gaussian_filter(a, 2.0), gaussian_filter(b, 2.0); far = gaussian_filter(a, 25), gaussian_filter(b, 25); H = np.where(b > 1e-3, a / np.maximum(b, 1e-3), far[0] / np.maximum(far[1], 1e-12)); H = gaussian_filter(H, 1.0).tolist()
    def ground(x, y):
        u = min(max((x - x0) / c - .5, 0.0), nx - 1.001); v = min(max((y - y0) / c - .5, 0.0), ny - 1.001); i = int(u); j = int(v); u -= i; v -= j; A = H[i]; B = H[i + 1]; return (A[j] * (1 - v) + A[j + 1] * v) * (1 - u) + (B[j] * (1 - v) + B[j + 1] * v) * u
    return ground
def town():
    """the made-up town: everything that isn't on a path"""
    N = WY.Ways(say=lambda *a: None); q = random.Random(47); S = U.SCENE; S.ground = hills(N); decks = houses = 0
    for e in N.edges:
        if e.under and e.L > 6:          # something lies over an underpass: 2.4 to 3 m above the path
            c = e.line.interpolate(.5, normalized=True); x, y = c.x * 100, c.y * 100; g = S.ground(x, y); S.add(U.Wall(x - 400, y - 400, x + 400, y + 400, g + 265, g + 310, 'SM_Bridge')); decks += 1
    P = [e.line for e in N.edges]; E = list(N.edges)
    for _ in range(9000):
        e = q.choice(E); m = e.line.interpolate(q.random(), normalized=True); a = q.uniform(0, 2 * math.pi); d = q.uniform(6, 22); x, y = m.x + d * math.cos(a), m.y + d * math.sin(a); w, h = q.uniform(2.5, 6), q.uniform(2.5, 6); B = WY.box(x - w, y - h, x + w, y + h)
        if len(N.tree.query(B.buffer(3.2), predicate='intersects')) or len(N.lane_tree.query(B, predicate='intersects')) or N.open.intersects(B.buffer(.3)): continue
        g = S.ground(x * 100, y * 100); S.add(U.Wall((x - w) * 100, (y - h) * 100, (x + w) * 100, (y + h) * 100, g - 300, g + q.choice((180, 560, 800)), q.choice(('SM_House', 'SM_House', 'SM_Hedge', 'SM_Window_glass')))); houses += 1
    return N, decks, houses
def aside(G, i, t):
    """how far to the right of his way he goes at the seconds t (m), to get round something"""
    b0, bt, bh = G['round']; a, e = b0[i], b0[i + 1]; t = np.atleast_1d(np.asarray(t, float)); out = np.zeros(len(t))
    for j in range(a, e - 1):
        u, v = bt[j] / 16, bt[j + 1] / 16; z = (t >= u) & (t < v); f = (t[z] - u) / max(v - u, 1e-6); out[z] = (bh[j] + (bh[j + 1] - bh[j]) * f * f * (3 - 2 * f)) / 100
    return out
def look_over(N, decks, houses):
    R = CK.People(os.path.join(SRC, 'walkers_%s.bin' % LAB)); q = random.Random(3); posts = []; w0 = time.time()
    for _ in range(25):          # lamp posts where somebody will walk
        i = q.randrange(R.N); k = np.flatnonzero(~np.isnan(R.x[i])); j = int(q.choice(k.tolist())); x, y = R.x[i, j] * 100, R.y[i, j] * 100; g = U.SCENE.ground(x, y); U.SCENE.add(U.Wall(x - 8, y - 8, x + 8, y + 8, g - 20, g + 600, 'SM_Lamp')); posts.append((x / 100, y / 100))
    U.PLAYING[0] = False; out = W.look_over((LAB,), at_once=True); G = W.load(LAB); must(G['Z'] is not None, 'no ground'); K = [(float(v[1][a]), float(v[2][a])) for v in R.K for a in range(0, len(v[1]), 7)]; zz = []; n = 0
    for i, v in enumerate(R.K):
        for a in range(0, len(v[1]), 7) if not G['out'][i] else (): zz.append(abs(G['Z'][G['k0'][i] + a] - U.SCENE.ground(v[1][a] * 100, v[2][a] * 100)))
    zz = np.array(zz); print('2. look_over: a town with %d houses and hedges, %d bridges over paths, %d lamp posts in the way: %.0f s' % (houses, decks, len(posts), time.time() - w0)); far = (zz > 3).mean(); print('   ground: %.4f of the keys more than 3 cm off, the most %.0f cm' % (far, zz.max())); must(far < .002, 'the ground is wrong')
    hit = np.zeros(R.N, bool); near = np.zeros(R.N, bool); F = CK.People(os.path.join(SRC, 'walkers_%s.bin' % LAB), .1)
    for x, y in posts: d = np.hypot(F.x - x, F.y - y); m = np.nanmin(np.where(np.isnan(d), 9e9, d), axis=1); hit |= m < .16; near |= m < .62
    o = np.array([bool(v) for v in G['out']]); stay = still = 0
    for i in np.flatnonzero(hit & ~o):          # those who stay: do they go round it?
        k = np.flatnonzero(~np.isnan(F.x[i])); X, Y, A, t = F.x[i, k].copy(), F.y[i, k].copy(), F.a[i, k], F.T[k]; stay += 1
        f = aside(G, i, t); X -= np.sin(A) * f; Y += np.cos(A) * f
        still += min(np.hypot(X - x, Y - y).min() for x, y in posts) < .2
    print('   %d people would walk into a post: %d of them are left out, %d go round it, %d still touch it; left out without a post near them: %d (walkers_blocked.json names: %s)' % (hit.sum(), (hit & o).sum(), stay, still, (o & ~near).sum(), collections.Counter(v[2] for v in out.values()).most_common(3))); must(still == 0, 'somebody will walk into a post'); must((o & ~near).sum() == 0, 'people are left out for nothing'); return R
# ---------------------------------------------------------------- 3
def two():
    print('3. the two at the bus stop', flush=True); U.PLAYING[0] = True; w, p = U.World(), U.Actor('player'); g = U.SCENE.ground(8890.0, 83380.0); W.CROWN['z'] = g; a = W.CROWN['up'] / W.R2D; u, v = W.TWO[0][:2]; x, y = 8890 + math.cos(a) * u - math.sin(a) * v, 83380 + math.sin(a) * u + math.cos(a) * v; U.SCENE.add(U.Wall(x - 30, y - 30, x + 30, y + 30, g, g + 250, 'SM_Shelter')); W.reset(); W.show('two'); p.loc = U.Vector(8890.0, 83380.0, g + 165.0); p.rot = U.Rotator(0.0, 0.0, 106.0); ms = []
    for k in range(600): U.NOW[0] += 1 / FPS; t0 = time.perf_counter(); n = W.tick(w, p, k / FPS, LAB, 1 / FPS); ms.append((time.perf_counter() - t0) * 1000)
    L = [(m.fig, m.c) for m in W.S['two']]; must(n == 2 and len(L) == 2, 'not two of them: %d' % n); d = [math.hypot(c.loc.x - p.loc.x, c.loc.y - p.loc.y) for _, c in L]; print('   %s, %s from the player, a shelter stood where the first one wanted to stand; moved %d times each; %.4f ms a picture' % (' and '.join(f for f, _ in L), ' and '.join('%.1f m' % (v / 100) for v in d), max(c.moves for _, c in L) - 1, statistics.mean(ms[10:]))); must(all(abs(c.loc.z - U.SCENE.ground(c.loc.x, c.loc.y)) < 1 and c.anim.path.endswith('stand') and -100 < (c.rot.yaw - 106 + 180) % 360 - 180 < 10 for _, c in L), 'they do not stand as they should'); must(math.hypot(L[0][1].loc.x - L[1][1].loc.x, L[0][1].loc.y - L[1][1].loc.y) > 60, 'they stand in each other')
# ---------------------------------------------------------------- 4
def sees(p, x, y, z):
    """can the player see somebody there?  reckoned anew, not as the script does it"""
    dx, dy = x - p.loc.x, y - p.loc.y; d = math.hypot(dx, dy); a = abs((math.degrees(math.atan2(dy, dx)) - p.rot.yaw + 180) % 360 - 180)
    if d > 29900 or a > 75 and d > 150: return False
    for h in (165.0, 100.0):
        q = U.SCENE.ray((p.loc.x, p.loc.y, p.loc.z), (x, y, z + h))
        if q is None or 'glass' in q[3].mesh: return True
    return False
FIT = collections.defaultdict(list); AT = {}
def fits(was, m):
    """how far the pose in which one movement ends is from the one in which the next begins, in seconds of film"""
    if not AT: [AT.update(json.load(open(os.path.join(WY.B, 'people', f, 'out', 'fbx', 'walk.json')))) for f in ('r2', 'rocketbox')]
    st, pos, an = was; q = AT[m.fig]['moves']; L = an['walk'][1]; near = lambda u, l: min(u % l, l - u % l)
    if st == W.WALK and m.st in (W.STOPS, W.HALTS): FIT['walk to stop'].append(near(pos - q[W.NAMES[m.st]]['from'] * L, L))
    if st in (W.STOPS, W.HALTS) and m.st == W.STAND: FIT['stop to stand'].append(abs(an[W.NAMES[st]][1] - pos) + near(m.c._now(), an['stand'][1]))
    if (st, m.st) == (W.STAND, W.SETS_OFF): FIT['stand to go'].append(near(pos, an['stand'][1]))
    if (st, m.st) == (W.SETS_OFF, W.WALK): FIT['go to walk'].append(abs(an['go'][1] - pos) + near(m.c._now() - q['go']['to'] * L, L))
def film(R, what, secs, way, t0, label=None, buses=True, still=None, quiet=False):
    """way(t) -> x, y (m), yaw"""
    w = U.World(); p = U.Actor('player'); label = label or LAB; was = {}; res = collections.Counter(); off = []; foot = []; rates = []; most = 0; close = 1e9; ms = []; jump = []; step = R.T[1] - R.T[0]; t = t0; at = {}; fast = (0.0, None); stood = {}
    for k in range(int(secs * FPS)):
        U.NOW[0] += 1 / FPS; x, y, yaw = way(k / FPS); p.loc = U.Vector(x * 100, y * 100, U.SCENE.ground(x * 100, y * 100) + 165.0); p.rot = U.Rotator(0.0, 0.0, yaw); t += 1 / FPS
        if t >= 3600.0: t -= 3600.0; res['the hour began again'] += 1
        o0 = W.S['open']; old = {id(m): (m.st, m.c._now(), m.an) for m in W.S['shown'].values() if m.own and m.i >= 0 and not m.done}; a = time.perf_counter(); n = W.tick(w, p, t, label, 1 / FPS, buses); ms.append((time.perf_counter() - a) * 1000); most = max(most, n); now = {id(m): m for m in W.S['shown'].values()}; opened = W.S['open'] > 0 or o0 > 0; [fits(old[j], m) for j, m in now.items() if j in old and old[j][0] != m.st and not m.done and m.i >= 0]
        for j, m in now.items():
            q = (m.c.loc.x, m.c.loc.y, m.c.loc.z); o = at.get(j)
            if o is None or j not in was: at[j] = (q, k)
            elif o[0][:2] != q[:2]: v = math.hypot(q[0] - o[0][0], q[1] - o[0][1]) / 100 * FPS / (k - o[1]); at[j] = (q, k); fast = max(fast, (v if k - o[1] < 4 else 0.0, (m.i, round(t, 2))))          # how fast he really moves from one picture to the next
            if j not in was:
                res['shown'] += 1; door = buses and R.A['door'][m.i] & 1 and t - R.K[m.i][0][0] < 1.6
                if not opened and not door and sees(p, *q): res['appeared before his eyes'] += 1; quiet or res['appeared before his eyes'] < 4 and print('      appeared: person %d at %.1f s, %.0f m away' % (m.i, t, math.hypot(q[0] - p.loc.x, q[1] - p.loc.y) / 100))
            must(not m.a.hidden and m.c.ticks, 'shown but hidden') if k % 97 == 0 else None
        for j, (m, i, q) in was.items():
            if j not in now:
                res['gone'] += 1; i = i if i >= 0 else -1 - i; door = buses and R.A['door'][i] & 2 and t > R.K[i][0][-1] - .2
                if not opened and not door and sees(p, *q): res['went before his eyes'] += 1; quiet or res['went before his eyes'] < 4 and print('      went: person %d at %.1f s, %.0f m away' % (i, t, math.hypot(q[0] - p.loc.x, q[1] - p.loc.y) / 100))
        was = {j: (m, m.i, (m.c.loc.x, m.c.loc.y, m.c.loc.z)) for j, m in now.items()}
        if k % 11 == 0:
            f = t / step; c = int(f); f -= c
            for m in now.values():          # the truth straight from the keys
                if m.i < 0 or m.done or c + 1 >= len(R.T): continue
                K = R.K[m.i]; ex, ey = np.interp(t, K[0], K[1]), np.interp(t, K[0], K[2])
                if not K[0][0] <= t <= K[0][-1]: continue
                s_ = float(aside(W.S['rec'][label], m.i, t)[0]); a_ = float(np.interp(t, K[0], K[3])); ex -= math.sin(a_) * s_; ey += math.cos(a_) * s_; jump.append(s_)
                d = math.hypot(m.c.loc.x / 100 - ex, m.c.loc.y / 100 - ey); me = math.hypot(m.c.loc.x - p.loc.x, m.c.loc.y - p.loc.y); aside_ = me < 330 or m.ox or m.oy; (None if aside_ else off.append(d)); d > .12 and not aside_ and os.environ.get('SAY') and print('      off %.2f m: person %d at %.2f s, key %d of %d..%d, piece %.2f to %.2f, state %d, moved every %d, %.0f m away, s_ %.2f' % (d, m.i, t, m.k, W.S['rec'][label]['k0'][m.i], m.last, m.t0, m.t1, m.st, m.every, me / 100, s_)); stood.update({id(m): k}) if m.st == 1 else None; close = min(close, me) if k - stood.get(id(m), -99) > 60 else close;          # (who has stood beside him and sets off has a second to step aside)
                foot.append(abs(m.c.loc.z - U.SCENE.ground(m.c.loc.x, m.c.loc.y))); st = int(R.st[m.i, c]); name = m.c.anim.path.rsplit('_', 1)[1]; res['wrong movement'] += (st == 1) != (name == 'stand') and st in (0, 1) and int(R.st[m.i, min(c + 1, len(R.T) - 1)]) == st
                if st == 0 and name == 'walk' and m.own: v = math.hypot(m.vx, m.vy) / 100; an = m.an['walk']; rates.append(m.c.rate * an[2] / 100 / an[1] / max(v, .05)) if v > .5 else None
    must(W.S['fail'] == 0 and not [l for l in U.TOLD if 'walkers_r1' in l], 'faults: %s' % U.TOLD[-2:]); U.TOLD.clear(); off, foot, rates = (np.array(v or [0.0]) for v in (off, foot, rates)); print('   %-46s %3d shown at most, %4d came, %4d went, before his eyes %d and %d; %.2f m from the file on average, %.2f at most; feet %.1f cm off the ground (1 in 100 over %.0f); steps %.2f to %.2f of his pace; wrong movement %d; nobody faster than %.1f m/s; %.2f ms' % (what, most, res['shown'], res['gone'], res['appeared before his eyes'], res['went before his eyes'], off.mean(), off.max(), foot.mean(), np.percentile(foot, 99), np.percentile(rates, 1), np.percentile(rates, 99), res['wrong movement'], fast[0], statistics.mean(ms)), flush=True); q = [way(k / FPS)[:2] for k in range(0, 600, 20)]; run = statistics.median(math.hypot(b[0] - a[0], b[1] - a[1]) * FPS / 20 for a, b in zip(q, q[1:])); must(fast[0] < (4.3 if run < 3 else 6.0), what + ': somebody leaps (person, second): %s' % (fast,))          # (whom he runs into at 6 m/s is pushed aside faster)
    must(most <= 60, what + ': more than 60'); must(not res['appeared before his eyes'] and not res['went before his eyes'], what + ': somebody appeared or went before his eyes'); must(off.max() < .12, what + ': not where the file says'); must(np.percentile(foot, 99) < 6, what + ': not on the ground'); must(.85 < np.percentile(rates, 1) and np.percentile(rates, 99) < 1.15 or len(rates) < 50, what + ': the feet slide'); must(res['wrong movement'] <= 2, what + ': wrong movement'); still and must(close > 62, what + ': through the player (%.0f cm)' % close); still and print('      nobody who walks came nearer to him than %.0f cm' % close); return ms, most
def game(R):
    print('4. the game', flush=True); W.show(None); W.reset(); W.show('all'); W.share(1.0); far = np.nanmedian(R.x, axis=0), np.nanmedian(R.y, axis=0); circle = lambda cx, cy, r, v: lambda t: (cx + r * math.cos(v * t / r), cy + r * math.sin(v * t / r), math.degrees(v * t / r) + 90 + 50 * math.sin(t / 3)); line = lambda x0, y0, x1, y1, v: (lambda d, L: lambda t: (x0 + d[0] * min(v * t, L), y0 + d[1] * min(v * t, L), math.degrees(math.atan2(d[1], d[0])) + 25 * math.sin(t / 2)))(((x1 - x0) / math.hypot(x1 - x0, y1 - y0), (y1 - y0) / math.hypot(x1 - x0, y1 - y0)), math.hypot(x1 - x0, y1 - y0)); stand = lambda x, y, v=0.0: lambda t: (x, y, v * t)
    film(R, 'standing in Union Square, looking round slowly', 90, stand(-931.5, -1352.0, 12.0), 600.0, still=True); film(R, 'standing there, always looking the same way', 90, stand(-931.5, -1352.0), 900.0, still=True); film(R, 'along The Avenue on foot', 100, line(-1080, -1500, -870, -1470, 1.7), 1500.0); film(R, 'down to Princess Square, running', 40, line(-931, -1354, -966, -1180, 6.2), 2000.0); film(R, 'round the bus station', 90, circle(-1040, -1030, 38, 1.7), 1000.0); film(R, 'by car through the town at 30 mph', 60, line(-1100, -1380, -1060, -600, 13.4), 2500.0)
    spots = [(-931, -1354), (88, 833), (-1078, -985), (-2200, 950), (-490, 640), (1600, -1400)]; film(R, 'jumps across the town', 60, lambda t: (*spots[int(t // 10) % 6], 40 * (t % 10)), 300.0); film(R, 'the hour ends and begins again', 50, stand(-931.5, -1352.0, 5.0), 3575.0); film(R, 'the buses are out of step: nobody gets on', 60, circle(-1040, -1030, 38, 1.7), 1200.0, buses=False)
    print('   from one movement to the next, seconds of film between the two poses: ' + '; '.join('%s %d times, half under %.2f, 9 in 10 under %.2f' % (k, len(v), statistics.median(v), sorted(v)[int(len(v) * .9)]) for k, v in FIT.items())); [must(sorted(v)[int(len(v) * .9)] < .09, k + ': the pose jumps') for k, v in FIT.items()]
    W.share(.5); film(R, 'half of them', 30, stand(-931.5, -1352.0, 12.0), 700.0); W.share(1.0); w, p = U.World(), U.Actor('player'); p.loc = U.Vector(-93150.0, -135200.0, 7765.0); far = gone = 0
    for k in range(600):          # the key C: the cars go, and their clock stands still; he is moved every third picture at least
        U.NOW[0] += 1 / FPS; was = {id(m): (m, m.c.loc.x, m.c.loc.y) for m in W.S['shown'].values()}; W.tick(w, p, 1100.0 + min(k, 120) / FPS, LAB, 1 / FPS)
        if k > 200: now = {id(m) for m in W.S['shown'].values()}; far = max([far] + [math.hypot(m.c.loc.x - x, m.c.loc.y - y) for j, (m, x, y) in was.items() if j in now]); gone += sum(m.c.loc.x != x for j, (m, x, y) in was.items() if j in now)
    print('   the cars are switched off: people walk on (%d moves), nobody by more than %.0f cm from one picture to the next' % (gone, far)); must(gone > 2000 and far < 21, 'with the cars switched off nobody walks, or somebody leaps')
    for l in ('2345', None): n = W.tick(w, p, 100.0, l, 1 / FPS); must(n == 0 and not W.S['shown'], 'people at a time without a file'); U.TOLD.clear()
    W.show(None); n = W.tick(w, p, 100.0, LAB, 1 / FPS); must(n == 0 and all(a.hidden for a in U.ACTORS if W.TAG in a.tags), 'show(None) leaves somebody'); print("   a time without a file, show(None): nobody; free actors %d of %d" % (sum(map(len, W.S['pool']['free'].values())) if W.S['pool'] else -1, sum(W.FIGURES.values())))
# ---------------------------------------------------------------- 5
class Gone:
    """an actor, or a part of one, whose game is over"""
    def __getattribute__(s, n): raise Exception('this object belonged to a game that is over')
def again():
    """the world has the same name in every Play, so the script can't notice it by itself: walk_r7 calls reset() (step 13 of round4/install/install_r4.py)"""
    print('5. Play once more', flush=True)
    for told in (False, True):
        W.reset(); U.TOLD.clear(); W.show('all'); W.share(1.0); w, p = U.World(), U.Actor('player'); p.loc = U.Vector(-93150.0, -135200.0, 7765.0); n = [0, 0]
        for g in (0, 1):
            for k in range(600): U.NOW[0] += 1 / FPS; n[g] = max(n[g], W.tick(w, p, 1100.0 + k / FPS, LAB, 1 / FPS))
            if g: break
            for i, a in enumerate(U.ACTORS):
                b = U.ACTORS[i] = U.SkeletalMeshActor(a.c.mesh); b.tags = list(a.tags); b.hidden = True; a.c.__class__ = Gone; a.__class__ = Gone
            w = U.World()
            if told: W.reset()
        print('   %s reset(): %d people in the first game, %d in the second; %s' % ('with' if told else 'without', *n, U.TOLD[-1] if U.TOLD else 'no warning')); must(n[0] > 20 and (n[1] == n[0] and not U.TOLD if told else n[1] < n[0]), 'people in the second game')
# ---------------------------------------------------------------- 6
def timing(R):
    print('6. the time in Python, ms a picture (this machine; what Unreal needs for its own calls is not in it)'); U.FLAT[0] = True; U.CHECK = False; Z = W.S['rec'][LAB]['Z']
    for q in range(len(Z)): Z[q] = 7600.0          # the stand-in's rays say 7600 everywhere now
    for share, name in ((1.0, 'all of the file'), (.5, 'half of them, as set')):
        for what, x, y, v in (('Union Square', -931.5, -1352.0, 0.0), ('The Avenue, walking', -1080.0, -1500.0, 1.7), ('bus station', -1040.0, -1030.0, 1.0), ('by car past the centre', -1100.0, -1380.0, 13.4), ('a quiet street', -1100.0, 1600.0, 1.7)):
            W.show('all'); W.share(share); w = U.World(); p = U.Actor('p'); ms = []; n = []
            for k in range(int(FPS * 40)):
                U.NOW[0] += 1 / FPS; t = 1200.0 + k / FPS; p.loc = U.Vector((x + v * k / FPS * .96) * 100, (y + v * k / FPS * .2) * 100, 7765.0); p.rot = U.Rotator(0.0, 0.0, 9.0 * k / FPS); a = time.thread_time(); W.tick(w, p, t, LAB, 1 / FPS); b = time.thread_time()          # (its own time: on a busy machine the clock on the wall also counts the others' turns, 4 ms each)
                if k > 120: ms.append((b - a) * 1000); n.append(len(W.S['shown']))
            ms.sort(); print('   %-22s %-24s %2.0f shown: %.3f on average, %.3f in 95 of 100 at most, %.2f the slowest' % (name, what, statistics.mean(n), statistics.mean(ms), ms[int(len(ms) * .95)], ms[-1]), flush=True); must(statistics.mean(ms) < .4, '%s: %.2f ms' % (what, statistics.mean(ms)))
    a = time.perf_counter(); W.S['rec'].clear(); W.load(LAB); print('   reading the file, once: %.0f ms' % ((time.perf_counter() - a) * 1000)); U.FLAT[0] = False
if __name__ == '__main__':
    t0 = time.time(); editor(); R = look_over(*town()); two(); game(R); again(); timing(R); shutil.rmtree(T); print('\n%s   (%.0f s)' % ('all right' if not bad else '%d WRONG: %s' % (len(bad), '; '.join(bad[:8])), time.time() - t0)); sys.exit(bool(bad))
