"""Rehearsal of drive_r1.py on my stand-in for Unreal's running game (standin/world.py):  python -I drive_test.py flat [kind]   |   town [cx cy]   |   out (get in, out, a second and third car)
flat: 0 to 60 mph, braking, turning circle, a turn at 20 mph -> work/drive_flat_<kind>.json;  town: drives by pressing keys along our own road lines among the real parked cars -> work/drive_town.json"""
import sys, os, json, math, time; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE; sys.path.insert(0, HERE); sys.path.insert(0, ROOT + '/standin')
import numpy as np, world as W, unreal, drive_r1 as D
MPH = 2.236936; DT = 1 / 60.
def setup(town, x, y, z, yaw=0.):
    D.reset(); D.S.update(vols={}, ground=None)
    if not any(a.get_actor_label().startswith('T4 drive') for a in unreal.ACTORS): D.prepare()
    return W.play(town, x, y, z, yaw)
class Game:
    def __init__(s, town, x, y, z, yaw=0.): s.w, s.pc, s.p = setup(town, x, y, z, yaw); s.log = []; s.cpu = []; s.calls = []
    def step(s, *keys, dt=DT):
        s.pc._down.clear(); s.pc._down.update(keys); W.GAME['t'] += dt; W.CALLS.clear(); t = time.process_time(); r = D.tick(s.w, s.pc, s.p, dt); s.cpu.append(time.process_time() - t); s.calls.append(dict(W.CALLS)); c = D.S['car']
        if c: s.log.append((W.GAME['t'], c['x'], c['y'], c['z'], c['yaw'], c['v'], c['d'], c['pitch'], c['roll'], c['zb'] - c['hz'], c['r'], c['acc'], c['lat'], c['soft'], c['why']))
        return r
    def run(s, secs, *keys):
        for _ in range(int(round(secs / DT))): r = s.step(*keys)
        return r
def sit(g, kind, x=0., y=0., z=0., yaw=0.):
    """puts him into a ready car without a parked one (for the flat road)"""
    D._same_game(g.w); D._find(g.w); c = D.S['sets'][0]; D._stand(c, kind, x, y, z, yaw); D.S['car'] = c; D.S['mine'] = [g.p]; D.S['near'] = []; c['from'] = None; return c
def flat(kind, rain=0.):
    D.wet = lambda: rain; out = {}; D.S['ground'] = (0, 0, 0, 0, b''); K = D.kinds()[kind]; name = lambda c: (c['x'] / 100, c['y'] / 100)
    def fresh(): g = Game(W.Flat(), 0., 0., 165.); D.S['ground'] = (0, 0, 0, 0, b''); return g, sit(g, kind)
    g, c = fresh(); L = []; t60 = None
    for i in range(60 * 60):
        g.step('W'); L.append((i * DT, c['v'] * MPH, c['x'] / 100, c['pitch']))
        if t60 is None and c['v'] * MPH >= 60: t60 = (i + 1) * DT
        if t60 and i * DT > t60 + 1: break
    out['go'] = L; out['t60'] = t60; g.run(60, 'W'); out['top'] = c['v'] * MPH; out['brake'] = {}
    for v in (20, 30, 40, 50, 60, 70):
        g, c = fresh(); c['v'] = v / MPH; g.run(.1, 'W'); c['v'] = v / MPH; x0 = c['x']; Q = []; i = 0
        while c['v'] > 0 and i < 1200: g.step('S'); i += 1; Q.append((i * DT, c['v'] * MPH, (c['x'] - x0) / 100, c['pitch']))
        out['brake'][v] = dict(metres=(c['x'] - x0) / 100, secs=i * DT, dip=min(q[3] for q in Q), run=Q)
    g, c = fresh(); g.run(1.5, 'D'); P = []; g.run(1.2, 'D', 'W')
    for i in range(60 * 24):
        g.step('D', *(['W'] if c['v'] < 1.6 else [])); a = D.axes(0, c['yaw'], 0); f = D.at(a, (c['x'], c['y'], 0), (*K['wheels']['fl'][:2], 0)); P.append((f[0] / 100, f[1] / 100))
    P = np.array(P); out['circle'] = float(max(np.ptp(P[:, 0]), np.ptp(P[:, 1]))); out['circle_wanted'] = K['turning_circle'] / 100
    g, c = fresh(); c['v'] = 20 / MPH; T = []; g.run(.5, 'W'); c['v'] = 20 / MPH
    for i in range(int(4 / DT)): g.step(*(['D'] if i * DT < 2.5 else []), *(['W'] if c['v'] * MPH < 20 else [])); T.append((i * DT, c['x'] / 100, c['y'] / 100, c['yaw'], math.degrees(c['d']), c['v'] * MPH, c['lat'], c['roll']))
    out['turn20'] = T; g, c = fresh(); g.run(4, 'S'); out['back'] = c['v'] * MPH; g.run(1.5); g.run(2, 'W'); out['then_forward'] = c['v'] * MPH; json.dump(out, open(ROOT + '/work/drive_flat_%s%s.json' % (kind, '_wet' if rain else ''), 'w'))
    code = {20: 6, 30: 14, 40: 24, 50: 38, 60: 55, 70: 75}; print(kind, '0-60 mph %.1f s (class %.1f), top %.0f mph (class %d), backwards %.0f mph' % (t60, K['zero_to_60_s'], out['top'], K['top_speed_mph'], -out['back']), '| braking m:', {v: '%.1f (Code %d)' % (q['metres'], code[v]) for v, q in out['brake'].items()}, '| dip %.1f deg' % out['brake'][30]['dip'], '| circle between kerbs %.1f m (class %.1f)' % (out['circle'], out['circle_wanted']), '| turn at 20 mph: %.0f deg in 2.5 s, sideways %.1f m/s2, lean %.1f deg, steering %.1f deg' % (max(t[3] for t in T), max(t[6] for t in T), min(t[7] for t in T), max(t[4] for t in T)))
    print('   per tick: %.2f ms of Python here, calls %s' % (1000 * np.mean(g.cpu), g.calls[-1])); return out
# ------------------------------------------------------------------ through our own streets
def roads(cx, cy, half):
    import pickle, glob, re; N, E = {}, {}
    for f in glob.glob(W.TILES + 'ctx_*.pkl'):
        for r in pickle.load(open(f, 'rb'))['RW']:
            if r['hw'] in ('footway', 'cycleway', 'path', 'track', 'service'): continue
            for a, p in zip(r['nd'], r['pts']): N[a] = p[:2]
            for a, b in zip(r['nd'][:-1], r['nd'][1:]):
                q = (r['w'], r['nm'], r['ow'], r['hw']); E.setdefault(a, {})[b] = q
                if not r['ow']: E.setdefault(b, {})[a] = q
    ok = lambda a: abs(N[a][0] - cx) < half and abs(N[a][1] - cy) < half; return {a: p for a, p in N.items() if ok(a)}, {a: {b: q for b, q in e.items() if ok(b)} for a, e in E.items() if ok(a)}
def route(N, E, start, metres, seed=3, avoid=()):
    """a way through the roads: straight on where possible, now and then a turn, no turning back"""
    import random; rng = random.Random(seed); best = []
    for _ in range(400):
        P, L, seen = [start], 0., {start, *avoid}
        while L < metres:
            a = P[-1]; opt = [b for b in E.get(a, {}) if b not in seen]
            if not opt: break
            b = rng.choice(opt); seen.add(b); P.append(b); L += math.dist(N[a], N[b])
        if not best or L > best[1]: best = (P, L)
        if L >= metres: break
    return best[0]
def line(N, E, P):
    """driven line: left of the middle, corners rounded, a point every metre, in Unreal's cm"""
    from shapely.geometry import LineString; p = np.array([N[a] for a in P]); w = [E[a][b][0] for a, b in zip(P[:-1], P[1:])]; ow = [E[a][b][2] for a, b in zip(P[:-1], P[1:])]; l = LineString(p); n = int(l.length); q = np.array([l.interpolate(k).coords[0] for k in range(n)]); cum = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; seg = np.clip(np.searchsorted(cum, np.arange(n), 'right') - 1, 0, len(w) - 1); off = np.array([0. if ow[i] else w[i] / 4 for i in seg])
    k = np.ones(9) / 9; sm = lambda a: np.convolve(np.r_[[a[0]] * 4, a, [a[-1]] * 4], k, 'valid'); q = np.c_[sm(q[:, 0]), sm(q[:, 1])]; off = sm(off); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); q = q + np.c_[-t[:, 1], t[:, 0]] * off[:, None]; q = np.c_[sm(q[:, 0]), sm(q[:, 1])]; names = [E[a][b][1] for a, b in zip(P[:-1], P[1:])]; return np.c_[(q[:, 0] - 3000) * 100, (3000 - q[:, 1]) * 100], [names[i] for i in seg]
def round_things(T, L, x0, y0, half_w):
    """moves the line sideways where parked cars, posts and fences leave no room (least detour, smooth)"""
    P = []
    for v in T.vol:
        for q in v._comps:
            if not isinstance(q, W.Ism): continue
            n = q._p['static_mesh']._name; r = D.rule(n)
            if not r: continue
            m = np.min([np.abs(q._xyz[:, None, :2] - L[None, ::12]).max(2).min(1)], 0) < 1500
            for k in np.flatnonzero(m):
                if q._T[k][4] < .05: continue
                x, y, z, yaw, sx, sy = q._T[k][:6]; b = q._p['static_mesh']._box; w = r[2] if len(r) > 2 else 1.
                if r[0] in ('post', 'bush'): P.append((x, y)); continue
                if b[1][2] - b[0][2] < 22: continue
                a = math.radians(yaw); hx, hy = (b[1][0] - b[0][0]) / 2 * sx, (b[1][1] - b[0][1]) / 2 * sy * w; mx, my = (b[1][0] + b[0][0]) / 2 * sx, (b[1][1] + b[0][1]) / 2 * sy
                for u in np.arange(-hx, hx + 1, 40): P += [(x + math.cos(a) * (mx + u) - math.sin(a) * (my + s * hy), y + math.sin(a) * (mx + u) + math.cos(a) * (my + s * hy)) for s in (-1, 1)]
                for u in np.arange(-hy, hy + 1, 40): P += [(x + math.cos(a) * (mx + s * hx) - math.sin(a) * (my + u), y + math.sin(a) * (mx + s * hx) + math.cos(a) * (my + u)) for s in (-1, 1)]
    from scipy.spatial import cKDTree; tr = cKDTree(np.array(P)); d = np.gradient(L, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nrm = np.c_[-d[:, 1], d[:, 0]]; O = np.arange(-120, 341, 20.); Q = L[:, None] + nrm[:, None] * O[None, :, None]; gap = tr.query(Q.reshape(-1, 2))[0].reshape(len(L), len(O)); cost = np.abs(O)[None] * .004 + np.clip(half_w + 45 - gap, 0, None) * .05 + (gap < half_w + 8) * 40.
    s0 = float((np.array([x0, y0]) - L[0]) @ nrm[0]); cost[0] = np.abs(O - s0) * 2; J = cost[0]; B = []; step = (O[:, None] - O[None]) ** 2 / 400. * .35; step[np.abs(O[:, None] - O[None]) > 41] = 1e6
    for k in range(1, len(L)): M = J[None] + step; b = M.argmin(1); B.append(b); J = M[np.arange(len(O)), b] + cost[k]
    k = int(J.argmin()); s = [k]
    for b in B[::-1]: k = int(b[k]); s.append(k)
    off = O[np.array(s[::-1])]; f = np.ones(7) / 7; off = np.convolve(np.r_[[off[0]] * 3, off, [off[-1]] * 3], f, 'valid'); return L + nrm * off[:, None], gap[np.arange(len(L)), np.array(s[::-1])]
def pilot(g, L, secs, top=28., stop_at_end=True):
    """presses W, S, A and D like a careful person following the line L"""
    c = D.S['car']; K = c['K']; i = 0; B = K['wheelbase'] / 100; d = np.gradient(L, axis=0); h = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); kap = np.abs(np.gradient(h)); kap = np.convolve(kap, np.ones(5) / 5, 'same'); stuck = wait = backs = 0; n0 = len(g.log); T0 = W.GAME['t']
    while W.GAME['t'] - T0 < secs:
        a = c['yaw'] * D.D2R; r = np.array([c['x'] + math.cos(a) * K['wheels']['rl'][0], c['y'] + math.sin(a) * K['wheels']['rl'][0]]); j = i + int(np.argmin(np.linalg.norm(L[i:i + 25] - r, axis=1))); i = max(i, j); s = max(c['v'], 0.); look = int(clampi(3.5 + .55 * s, 4, 16)); q = L[min(i + look, len(L) - 1)] - r; u, v = q @ (math.cos(a), math.sin(a)) / 100, q @ (-math.sin(a), math.cos(a)) / 100; D2 = u * u + v * v; want = math.atan(2 * v / max(D2, .5) * (B + D.UNDERSTEER * s * s)); keys = []
        far = 6 + s * s / 7.; k = kap[i:i + int(far) + 3].max(); vmax = min(top / MPH, math.sqrt(2.2 / max(k, 1e-4))); left = len(L) - 1 - i
        if stop_at_end: vmax = min(vmax, math.sqrt(max(0., 2 * 2.5 * (left - 3))))
        if s < vmax - .3: keys.append('W')
        elif s > vmax + .8: keys.append('S')
        e = want - c['d']
        if abs(e) > .012: keys.append('D' if e > 0 else 'A')
        elif abs(want) > .03: keys.append('D' if want > 0 else 'A') if W.GAME['t'] * 60 % 3 < 1.6 else None
        g.step(*[x for x in keys if x])
        if c['why']:
            stuck += 1; wait += 1
            if wait > 20:          # stuck: back a little with the wheel the other way, as anybody would
                wait = 0; side = 'A' if want > 0 else 'D'; backs += 1
                for _ in range(int(2.2 / DT)):
                    g.step('S', side)
                    if c['why']: break
                g.run(.4); i = max(0, i - 3)
        else: wait = max(0, wait - 1)
        if left < 4 and s < .2: break
    return i, stuck, backs
def w_ok(c, street): return c[5][1] == street
def clampi(v, a, b): return min(max(v, a), b)
def town(cx=3373.6, cy=1952.4, half=420., metres=1500., seed=3, kind=None):
    T = W.Town(cx, cy, half); N, E = roads(cx, cy, half - 40); print('roads: %d points' % len(N)); print('no size for', sorted(T.missing)[:12]) if T.missing else None
    # a car parked along the kerb near him
    from shapely.geometry import LineString; from shapely import STRtree; S_, A = [], []
    for a, e in E.items():
        for b, q in e.items(): S_.append(LineString([N[a], N[b]])); A.append((a, b, q))
    tr = STRtree(S_); C = []
    for v in T.vol:
        for q in v._comps:
            if isinstance(q, W.Ism) and q._p['static_mesh']._name.startswith('SM_Car_') and '_glass' not in q._p['static_mesh']._name:
                for r in q._T:
                    e, n = r[0] / 100 + 3000, 3000 - r[1] / 100
                    if abs(e - cx) > half - 60 or abs(n - cy) > half - 60: continue
                    from shapely.geometry import Point; j = int(tr.nearest(Point(e, n))); a, b, w = A[j]; d = S_[j].distance(Point(e, n)); u = np.array(N[b]) - np.array(N[a]); hd = math.degrees(math.atan2(-u[1], u[0])); x = D.norm(r[3] + 180 - hd); C.append((d, abs(x) if abs(x) < 90 else 180 - abs(x), q._p['static_mesh']._name, r, (a, b) if abs(x) < 90 else (b, a), w))
    C = [c for c in C if c[2][7:].split('__')[0].replace('_bars', '') in D.kinds()]; near_ = sorted([c for c in C if c[0] < 5.5 and c[1] < 20], key=lambda c: math.hypot(c[3][0] / 100 + 3000 - cx, 3000 - c[3][1] / 100 - cy)); print('parked cars that can be driven: %d, along a kerb %d' % (len(C), len(near_))); return T, N, E, C, near_
if __name__ == '__main__':
    if sys.argv[1] == 'flat': [flat(k) for k in (sys.argv[2:] or ['hatch'])]
    if sys.argv[1] == 'wet': [flat(k, 1.) for k in (sys.argv[2:] or ['hatch'])]
    if sys.argv[1] == 'town':
        T, N, E, C, NR = town(); n = int(sys.argv[2]) if len(sys.argv) > 2 else 0; d, x, name, r, (a, b), w = NR[n]; print('car', name, 'at', [round(v, 1) for v in r[:4]], 'on', w[1], '%.1f m from the middle of the road' % d); yaw = r[3] + 180; ya = math.radians(yaw)
        g = Game(T, r[0] - math.sin(ya) * 130, r[1] + math.cos(ya) * 130, r[2] + 165, 0.); print('near:', D.near(g.w, g.pc, g.p)); g.step(); g.step('F'); g.step(); c = D.S['car']; print('said:', W.GAME['said'][-4:]); print('in' if c else 'NOT IN', c and dict(kind=c['kind'], skip=len(c['skip']), slim=c['slim'], z=round(c['z'], 1), dz=round(c['z'] - r[2], 1), yaw=round(c['yaw'] - yaw, 2))); print('calls at F', g.calls[-2])
        P = [a] + route(N, E, b, 1500., int(sys.argv[3]) if len(sys.argv) > 3 else 3, (a,)); L, names = line(N, E, P); k0 = int(np.argmin(np.linalg.norm(L - (c['x'], c['y']), axis=1))); L, names = L[k0:], names[k0:]; L, gap = round_things(T, L, c['x'], c['y'], c['K']['box']['width'] / 2); print('least room beside the middle of the line: %.2f m' % (gap[8:].min() / 100)); print('way: %d m along %s' % (len(L), list(dict.fromkeys(names)))); t0 = time.time(); i, stuck, backs = pilot(g, L, 320.); G = g.log; why = {}
        for q in G:
            if q[14]: why[q[14]] = why.get(q[14], 0) + 1
        V = np.array([q[5] for q in G]) * MPH; Z = np.array([q[9] for q in G]); print('backed out %d times' % backs); print('drove %d of %d m in %.0f s (%.0f s here), mean %.0f mph, most %.0f; held up in %d of %d ticks: %s' % (i, len(L), len(G) * DT, time.time() - t0, V.mean(), V.max(), stuck, len(G), why)); print('body over the ground between %.1f and %.1f cm, pitch %.1f to %.1f, roll %.1f to %.1f' % (Z.min(), Z.max(), min(q[7] for q in G), max(q[7] for q in G), min(q[8] for q in G), max(q[8] for q in G))); print('Python per tick: mean %.2f ms, 99 of 100 under %.2f ms, longest %.1f ms' % (1000 * np.mean(g.cpu[5:]), 1000 * np.percentile(g.cpu[5:], 99), 1000 * max(g.cpu[5:])))
        cc = {}; [cc.__setitem__(k, cc.get(k, 0) + v) for q in g.calls[5:] for k, v in q.items()]; print('calls per tick', {k: round(v / len(g.calls), 1) for k, v in sorted(cc.items(), key=lambda q: -q[1])}); g.run(2, 'S') if c['v'] > 0 else None; g.run(.5); g.step('F'); g.run(3.); print('out:', D.S['car'] is None, 'at', [round(v / 100, 1) for v in (g.p._loc.x - c['x'], g.p._loc.y - c['y'], g.p._loc.z - c['z'])], W.GAME['said'][-2:]); json.dump(dict(log=G, line=L.tolist(), names=names, car=name, start=list(r[:4])), open(ROOT + '/work/drive_town.json', 'w'))
    if sys.argv[1] == 'out':          # three cars one after another with two ready sets; then Play again
        T, N, E, C, NR = town(half=200.); C = [c for c in C if c[0] < 30][:200]; import random; random.Random(4).shuffle(C); r = C[0][3]; g = Game(T, r[0], r[1], r[2] + 165); n0 = sum(1 for v in T.vol for q in v._comps if isinstance(q, W.Ism) for a in q._T if a[4] < .01)
        for k, (d, x, name, r, ab, w) in enumerate(C[:7]):
            ya = math.radians(r[3]); g.p.set_actor_location(unreal.Vector(r[0] - math.sin(ya) * 125, r[1] + math.cos(ya) * 125, r[2] + 165), False, True); g.step(); g.step('F'); g.step(); c = D.S['car']; print(k, name, 'in' if c else 'NOT IN %s' % W.GAME['said'][-1:], c and dict(set=c['n'], slim=c['slim'], skip=[q[1] for q in c['skip']])); x0 = c['x'], c['y']
            g.run(1.2, 'W'); g.run(1.0, 'W', 'D'); fw = math.dist(x0, (c['x'], c['y'])) / 100; why = {q[14] for q in g.log[-130:]} - {''}; g.run(.4, 'S'); g.run(3., 'S'); v = c['v'] * MPH; g.step('F'); g.run(3.); print('   went %.1f m forwards %s, then backwards at %.1f mph;' % (fw, why or '', v), 'out' if D.S['car'] is None else 'STILL IN %s' % W.GAME['said'][-1:], '%.2f m from the car, eye %.2f m over its ground' % (math.dist((g.p._loc.x, g.p._loc.y), (c['x'], c['y'])) / 100, (g.p._loc.z - c['z']) / 100), '| near now:', D.near(g.w, g.pc, g.p))
            if D.S['car']: g.p.set_actor_enable_collision(True); D.S['car'] = None
        S_ = D.S; print('sets', [(e['n'], e['out'], e['kind']) for e in S_['sets']], 'taken away', len(S_['taken']), 'parked cars missing in the town', sum(1 for v in T.vol for q in v._comps if isinstance(q, W.Ism) and q._p['static_mesh']._name.startswith('SM_Car_') and '_glass' not in q._p['static_mesh']._name for a in q._T if a[4] < .01), '| hidden before', n0); g.w, g.pc, g.p = W.play(T, r[0], r[1], r[2] + 165); g.step(); print('new Play: car', D.S['car'], 'taken', D.S['taken'], 'sets', D.S['sets'])
    if sys.argv[1] == 'lights':          # the lamps: map that already has the parts, day, night, both views, brakes, out, next car, new Play
        import types; n = D.prepare(); L = [a for a in unreal.ACTORS if isinstance(a, unreal.SpotLight)]; print('made', n, 'of them lights', len(L)); [unreal.ACTORS.remove(a) for a in L]; print('map with the parts only: prepare adds', D.prepare(), '; once more adds', D.prepare())
        on = lambda g: {a.get_actor_label()[9:]: round(a.light_component._p['intensity'], 3) for a in W.GAME['actors'] if isinstance(a, unreal.SpotLight) and a.light_component.is_visible()}; T, N, E, C, NR = town(half=150.); r = min((c for c in C if c[0] < 30), key=lambda c: -abs(c[3][7]))[3] if len(C[0][3]) > 8 else C[0][3]
        def at_car(r): ya = math.radians(r[3]); g.p.set_actor_location(unreal.Vector(r[0] - math.sin(ya) * 125, r[1] + math.cos(ya) * 125, r[2] + 165), False, True)
        def right(c):          # does every light that is on sit where it belongs in the car?
            A = D.axes(c['pitch'], c['yaw'], c['roll']); bad = 0.
            for q in D.lights(c['K']):
                a = c['l'][q['name']]
                if not a.light_component.is_visible(): continue
                p = D.at(A, (c['x'], c['y'], c['zb']), q['at']); f = D.axes(a._rot.pitch, a._rot.yaw, a._rot.roll)[0]; w = D.turned(A, q['pitch'], q['yaw'], 0.)[0]; bad = max(bad, math.dist(p, (a._loc.x, a._loc.y, a._loc.z)), 100 * math.dist(f, w))
            return round(bad, 6)
        g = Game(T, r[0], r[1], r[2] + 165); D.S['view'] = 0; at_car(r); g.step(); g.step('F'); g.step(); c = D.S['car']; print('in a', c['kind'], '| day, seat:', on(g), 'off by', right(c)); g.run(1., 'W'); print('   rolling, off by', right(c), 'calls per tick', g.calls[-1].get('set_actor_location_and_rotation')); g.run(.4, 'S'); print('   braking, seat:', on(g)); g.step('V'); g.step(); print('   from behind:', on(g)); g.run(.4, 'S'); print('   from behind, braking:', on(g), 'off by', right(c))
        sys.modules['sky_r1'] = types.SimpleNamespace(S=dict(night=1.0, bias=6.0)); g.run(.5); print('night, from behind:', on(g)); g.step('V'); g.run(.3, 'W', 'D'); print('night, seat:', on(g), 'off by', right(c), 'pitch %.1f roll %.1f' % (c['pitch'], c['roll']), 'calls per tick', g.calls[-1].get('set_actor_location_and_rotation'), 'ms %.2f' % (1000 * np.mean(g.cpu[-15:]))); g.run(3., 'S') if c['v'] > 3 else None; g.run(2., 'SpaceBar'); g.step('F'); g.run(3.); print('out:', D.S['car'] is None, on(g))
        sys.modules['sky_r1'].S.update(night=.35, bias=2.2); r2 = [q for q in C if math.dist(q[3][:2], r[:2]) > 800][0][3]; at_car(r2); g.step(); g.step('F'); g.step(); print('second car at dusk:', D.S['car'] and D.S['car']['kind'], on(g)); W.play(T, r[0], r[1], r[2] + 165); g.w, g.pc, g.p = W.GAME['w'], W.GAME['pc'], g.p; print('new Play, before anybody drives:', on(g))
    if sys.argv[1] == 'away':          # can each of them leave its place?
        T, N, E, C, NR = town(half=float(sys.argv[2]) if len(sys.argv) > 2 else 300.); C = [c for c in C if max(abs(c[3][0] / 100 + 3000 - 3373.6), abs(3000 - c[3][1] / 100 - 1952.4)) < T.half - 90]; import collections; R = collections.Counter(); bad = []; g = Game(T, 0., 0., 9000.)
        for k, (d, x, name, r, ab, w) in enumerate(C):
            ya = math.radians(r[3]); ok = False
            for sg in (1, -1):          # from either side
                g.p.set_actor_location(unreal.Vector(r[0] - sg * math.sin(ya) * 125, r[1] + sg * math.cos(ya) * 125, r[2] + 165), False, True); D.S['car'] = None; g.step(); L = D._all_cars(g.w, g.p._loc.x, g.p._loc.y, g.p._loc.z); g.step('F'); c = D.S['car']
                if c and math.dist((c['x'], c['y']), r[:2]) < 60: ok = True; break
                if c: g.p.set_actor_enable_collision(True); D.S['car'] = None
            if not ok: R['another car or none taken'] += 1; bad.append((name, [round(v) for v in r[:4]], 'not taken', W.GAME['said'][-1:])); continue
            best = {}; slim, skip = c['slim'], [q[1] for q in c['skip']]
            for key in ('W', 'S'):
                x0 = c['x'], c['y']; n0 = len(g.log); g.run(3.0, key); m = math.dist(x0, (c['x'], c['y'])) / 100; best[key] = (round(m, 1), sorted({q[14] for q in g.log[n0:]} - {''})); g.run(1.0, 'SpaceBar')
            m = max(q[0] for q in best.values()); R['gets away' if m > 1.0 else 'STUCK'] += 1; R['slimmer box' if slim < 1 else 'full box'] += 1; R['touching something'] += bool(skip)
            if m <= 1.0 or slim < .9: bad.append((name, [round(v) for v in r[:4]], best, 'slim %.2f' % slim, skip))
            g.p.set_actor_enable_collision(True); D.S['car'] = None
        print(dict(R)); [print('  ', *b) for b in bad[:16]]
    if sys.argv[1] == 'film':          # drive_test.py film cx cy half carnumber-or-name seconds,... : where every part and the eye are at those moments, for pictures
        cx, cy, half = [float(a) for a in sys.argv[2:5]]; T, N, E, C, NR = town(cx, cy, half); want = sys.argv[5]; d, x, name, r, (a, b), w = next(c for c in NR if want in c[2] and (len(sys.argv) < 8 or w_ok(c, sys.argv[7]))); ya = math.radians(r[3] + 180); g = Game(T, r[0] - math.sin(ya) * 130, r[1] + math.cos(ya) * 130, r[2] + 165, 0.); g.step(); g.step('F'); g.step(); c = D.S['car']; print(name, 'on', w[1], 'in' if c else 'NOT IN')
        P = [a] + route(N, E, b, 420., 5, (a,)); L, names = line(N, E, P); k0 = int(np.argmin(np.linalg.norm(L - (c['x'], c['y']), axis=1))); L = L[k0:]; L, gap = round_things(T, L, c['x'], c['y'], c['K']['box']['width'] / 2); at = [float(v) for v in sys.argv[6].split(',')]; F = []; t0 = W.GAME['t']; step0 = g.step
        def snap(*k, dt=DT):
            q = step0(*k, dt=dt); s = W.GAME['t'] - t0
            if at and s >= at[0]:
                at.pop(0); f = dict(t=round(s, 1), kind=c['kind'], car=name, mph=round(c['v'] * MPH, 1), parked=[float(v) for v in r[:4]], views={})
                f['parts'] = [dict(mesh=m, loc=[c['a'][n]._loc.x, c['a'][n]._loc.y, c['a'][n]._loc.z], rot=[c['a'][n]._rot.pitch, c['a'][n]._rot.yaw, c['a'][n]._rot.roll]) for n, m in zip(D.PARTS, D._meshes(c['kind']))]
                keep = dict(look=list(D.S['look']), ctrl=D.S['ctrl'], cam=D.S['cam'], pull=D.S.get('pull')); view = D.S['view']
                for vn, vi, look in (('seat', 0, (0., -4.)), ('seat_left', 0, (-52., -8.)), ('behind', 1, (0., 0.)), ('behind_side', 1, (38., 2.))): D.S.update(view=vi, look=list(look), ctrl=None, cam=None, pull=1.0); D._view(g.w, g.pc, g.p, c, 1e-6); q_ = g.pc._cr; f['views'][vn] = dict(loc=[g.p._loc.x, g.p._loc.y, g.p._loc.z], rot=[q_.pitch, q_.yaw, q_.roll])
                D.S.update(view=view, **keep); F.append(f)
            return q
        g.step = snap; i, stuck, backs = pilot(g, L, max(float(v) for v in sys.argv[6].split(',')) + 1., top=25., stop_at_end=False); print('drove %d m, held up %d ticks, %d pictures' % (i, stuck, len(F)), [(f['t'], f['mph'], [round(f['parts'][0]['loc'][0] / 100 + 3000, 1), round(3000 - f['parts'][0]['loc'][1] / 100, 1)]) for f in F]); json.dump(F, open(ROOT + '/work/drive_film_%s.json' % c['kind'], 'w'))
    if sys.argv[1] == 'look': town(*[float(a) for a in sys.argv[2:4]])
