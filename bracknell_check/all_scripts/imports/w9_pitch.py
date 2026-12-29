"""Pitches and courts of 27 December 2026 (map v4.3): draws the orders of pitches.json on the ground that is there.   Claude, for Project Bracknell"""
import unreal, json, math, os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5
T3 = '/Game/Bracknell_v3/Town_v4_3'; P2 = T3 + '/Pitches_20261226/'; P3 = T3 + '/Pitches_20261227/'; T4 = w5.T4; RF = w5.RF; G2 = T3 + '/Garages_20261226/MI_T43_garage_'; ea = w9.ea
PAINT = dict(white=P2 + 'MI_T43_line_white', yellow=P2 + 'MI_T43_line_yellow', post=RF + 'Paint_white', net=P2 + 'MI_T43_netting', mesh=P2 + 'M_T43_Weldmesh', fence=P2 + 'MI_T43_fence_green', mast=RF + 'Galvanised', board=P2 + 'MI_T43_board_dark', hoop=G2 + 'red', pad=G2 + 'blue', carpet=P2 + 'MI_T43_carpet', mown=T4 + 'g_grass', slab=T4 + 'st_concrete', gravel=T4 + 'tr_gravel', edging=T4 + 'g_kerb', strip=P3 + 'MI_T43_wicket', clay=P3 + 'MI_T43_court_clay', tarmac=P3 + 'MI_T43_court_tarmac', **{k: P3 + 'MI_T43_' + k for k in ('court_green', 'court_lightgreen', 'court_blue', 'court_red', 'court_purple', 'carpet_sand', 'carpet_lime', 'carpet_blue', 'ramp', 'ramp_side')})
SHEETS = ('carpet', 'carpet_sand', 'carpet_lime', 'carpet_blue', 'court_green', 'court_lightgreen', 'court_blue', 'court_red', 'court_purple', 'clay', 'tarmac', 'mown', 'strip', 'slab', 'gravel', 'edging'); LINES = ('line_white', 'line_yellow'); SEE = ('net',); WIRE = ('mesh',)
def plane(Q):
    """least squares z = p a + q b + r, points far off left out in turn"""
    for turn in range(5):
        n = len(Q); S = [[0.] * 4 for _ in range(3)]
        for a, b, z in Q:
            f = (a, b, 1.)
            for i in range(3):
                for j in range(3): S[i][j] += f[i] * f[j]
                S[i][3] += f[i] * z
        for i in range(3):
            p = max(range(i, 3), key=lambda r: abs(S[r][i])); S[i], S[p] = S[p], S[i]
            for r in range(3):
                if r != i: m = S[r][i] / S[i][i]; S[r] = [x - m * y for x, y in zip(S[r], S[i])]
        P = [S[i][3] / S[i][i] for i in range(3)]; E = sorted(abs(z - P[0] * a - P[1] * b - P[2]) for a, b, z in Q); lim = max(.03, E[int(len(E) * .9)]); N = [q for q in Q if abs(q[2] - P[0] * q[0] - P[1] * q[1] - P[2]) <= lim]
        if len(N) == len(Q) or len(N) < 12: break
        if turn < 4: Q = N
    return P
class Site:
    def __init__(s, d, z):
        s.d = d; s.hard = d['hard'] and not d.get('bulge'); s.P = {}; c, u, v = d['c'], d['u'], d['v']; s.xy = lambda a, b: ((c[0] + u[0] * a + v[0] * b) * 100, (c[1] + u[1] * a + v[1] * b) * 100); L, W = d['L'], d['W']; s.bad = 0
        if s.hard:
            st = max(1.5, min(L, W) / 12); na, nb = max(4, int((2 * L - 1) / st)), max(4, int((2 * W - 1) / st)); Q = []
            for i in range(na + 1):
                for j in range(nb + 1):
                    a, b = -L + .5 + (2 * L - 1) * i / na, -W + .5 + (2 * W - 1) * j / nb; h = z(*s.xy(a, b))
                    if h is None: s.bad += 1
                    else: Q.append((a, b, h / 100))
            s.n = len(Q)
            if s.n < 12: s.f = None; return
            p = plane(Q); R = sorted(h - p[0] * a - p[1] * b - p[2] for a, b, h in Q); up = min(R[int(len(R) * .985)], .30) + .018; s.up = up; s.lo = R[0]; s.poke = (R[int(len(R) * .985)], R[-1], sum(r > up for r in R)); s.f = lambda a, b: p[0] * a + p[1] * b + p[2] + up; s.fall = (p[0], p[1])
        else:
            st = 1. if d.get('bulge') else 2.; na, nb = max(2, int(2 * (L + 4) / st) + 1), max(2, int(2 * (W + 4) / st) + 1); da, db = 2 * (L + 4) / na, 2 * (W + 4) / nb; g = {}; last = None
            for i in range(na + 1):
                for j in range(nb + 1):
                    h = z(*s.xy(-L - 4 + da * i, -W - 4 + db * j))
                    if h is None: s.bad += 1; h = last
                    else: last = h
                    g[i, j] = h
            f0 = next((h for h in g.values() if h is not None), None); s.n = len(g)
            if f0 is None: s.f = None; return
            g = {k: (f0 if h is None else h) / 100 for k, h in g.items()}; s.up = 0
            if d.get('bulge'):          # a court whose ground stands above the level in places: level where it can be, up over the ground where it must
                s.lo = -.5; q = plane([(-L - 4 + da * i, -W - 4 + db * j, h) for (i, j), h in g.items()]); g = {(i, j): max(g.get((i + m, j + n), -9e9) for m in (-1, 0, 1) for n in (-1, 0, 1)) for i, j in g}; g = {(i, j): max(h, q[0] * (-L - 4 + da * i) + q[1] * (-W - 4 + db * j) + q[2]) + .02 for (i, j), h in g.items()}
            def f(a, b):
                x, y = min(max((a + L + 4) / da, 0), na - 1e-6), min(max((b + W + 4) / db, 0), nb - 1e-6); i, j = int(x), int(y); x -= i; y -= j; return (g[i, j] * (1 - x) + g[i + 1, j] * x) * (1 - y) + (g[i, j + 1] * (1 - x) + g[i + 1, j + 1] * x) * y
            s.f = f
    def pt(s, a, b, z): x, y = s.xy(a, b); return [x, y, (s.f(a, b) + z) * 100]
    def quad(s, k, L, uv): Q = s.P.setdefault(k, ([], [])); T = [s.pt(*p) for p in L]; Q[0].append([T[0], T[1], T[2]]); Q[1].append([uv[0], uv[1], uv[2]]); Q[0].append([T[0], T[2], T[3]]); Q[1].append([uv[0], uv[2], uv[3]])
    def draw(s):
        hard = s.hard; lz = .012 if hard else .05; st = 30. if hard else (1.2 if s.d.get('bulge') else 2.4)
        for o in s.d['o']:
            t, k = o[0], o[1]; v = o[2:]
            if t == 'l':
                a0, b0, a1, b1, w = v; l = math.hypot(a1 - a0, b1 - b0)
                if l < .01: continue
                d = ((a1 - a0) / l, (b1 - b0) / l); m = (-d[1] * w / 2, d[0] * w / 2); n = max(1, math.ceil(l / st))
                for i in range(n):
                    p, q = l * i / n, l * (i + 1) / n; A, B = (a0 + d[0] * p, b0 + d[1] * p), (a0 + d[0] * q, b0 + d[1] * q); s.quad('line_' + k, [(A[0] - m[0], A[1] - m[1], lz), (B[0] - m[0], B[1] - m[1], lz), (B[0] + m[0], B[1] + m[1], lz), (A[0] + m[0], A[1] + m[1], lz)], [(p, 0), (q, 0), (q, w), (p, w)])
            elif t == 'c':
                a, b, r, t0, t1, w = v; n = max(6, math.ceil(abs(t1 - t0) / max(3., min(20., 40. / max(r, .3))))); q0, q1 = max(0., r - w / 2), r + w / 2
                for i in range(n):
                    x, y = math.radians(t0 + (t1 - t0) * i / n), math.radians(t0 + (t1 - t0) * (i + 1) / n); s.quad('line_' + k, [(a + q0 * math.cos(x), b + q0 * math.sin(x), lz), (a + q1 * math.cos(x), b + q1 * math.sin(x), lz), (a + q1 * math.cos(y), b + q1 * math.sin(y), lz), (a + q0 * math.cos(y), b + q0 * math.sin(y), lz)], [(0, 0), (w, 0), (w, .3), (0, .3)])
            elif t == 'r':
                a0, b0, a1, b1, z = v; na, nb = (max(1, math.ceil((a1 - a0) / st)), max(1, math.ceil((b1 - b0) / st))) if not hard else (1, 1); z += 0 if hard else .01
                for i in range(na):
                    for j in range(nb): x0, x1, y0, y1 = a0 + (a1 - a0) * i / na, a0 + (a1 - a0) * (i + 1) / na, b0 + (b1 - b0) * j / nb, b0 + (b1 - b0) * (j + 1) / nb; s.quad(k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
            elif t == 't':
                p, q, r, n = v[:3], v[3:6], v[6], int(v[7]); d = [q[i] - p[i] for i in range(3)]; l = math.sqrt(sum(x * x for x in d)); d = [x / l for x in d]; h = (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0); e = (d[1] * h[2] - d[2] * h[1], d[2] * h[0] - d[0] * h[2], d[0] * h[1] - d[1] * h[0]); m = math.sqrt(sum(x * x for x in e)); e = [x / m for x in e]; f = (d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0])
                for i in range(n):
                    x, y = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; R0, R1 = [tuple(r * (math.cos(w) * e[j] + math.sin(w) * f[j]) for j in range(3)) for w in (x, y)]; s.quad(k, [tuple(p[j] + R0[j] for j in range(3)), tuple(p[j] + R1[j] for j in range(3)), tuple(q[j] + R1[j] for j in range(3)), tuple(q[j] + R0[j] for j in range(3))], [(x * r, 0), (y * r, 0), (y * r, l), (x * r, l)])
            elif t == 'b':
                a0, a1, b0, b1, z0, z1 = v
                for F in ([(a0, b0, z0), (a1, b0, z0), (a1, b0, z1), (a0, b0, z1)], [(a1, b1, z0), (a0, b1, z0), (a0, b1, z1), (a1, b1, z1)], [(a1, b0, z0), (a1, b1, z0), (a1, b1, z1), (a1, b0, z1)], [(a0, b1, z0), (a0, b0, z0), (a0, b0, z1), (a0, b1, z1)], [(a0, b0, z1), (a1, b0, z1), (a1, b1, z1), (a0, b1, z1)], [(a0, b1, z0), (a1, b1, z0), (a1, b0, z0), (a0, b0, z0)]): s.quad(k, F, [(0, 0), (math.dist(F[0], F[1]), 0), (math.dist(F[0], F[1]), math.dist(F[1], F[2])), (0, math.dist(F[1], F[2]))])
            elif t == 's':
                F = [tuple(v[i:i + 3]) for i in (0, 3, 6, 9)]; x, y = math.dist(F[0], F[1]), math.dist(F[0], F[3]) or math.dist(F[1], F[2]); s.quad(k, F, [(0, 0), (x, 0), (x, y), (0, y)])
        if s.d['pl']:
            L, W = s.d['pl']; z = min(-.45, s.lo - s.up - .2)
            for F in ([(-L, -W), (L, -W)], [(L, -W), (L, W)], [(L, W), (-L, W)], [(-L, W), (-L, -W)]): x = math.dist(*F); s.quad('edging', [(*F[0], z), (*F[1], z), (*F[1], 0.), (*F[0], 0.)], [(0, -z), (x, -z), (x, 0), (0, 0)])
def pitches(only=None):
    J = json.load(open(HERE + r'\pitches.json')); acts = ea().get_all_level_actors(); old = {a.get_actor_label(): a for a in acts if a.get_actor_label().startswith('T4_Pitches27_')}; z = w9.ground([a for l, a in old.items()]); SQ = {}
    for d in J['sites']:
        if only and d['sq'] not in only: continue
        s = Site(d, z)
        if s.f is None: print(d['n'], 'NO GROUND', s.bad); continue
        s.draw()
        if s.hard: print(d['n'], d['sq'], 'hard' if s.hard else 'grass', 'raised %.2f' % s.up, ('lowest %.2f fall %.3f %.3f' % (s.lo, *s.fall) + ('   POKES %.2f %.2f at %d' % s.poke if s.poke[2] else '')) if s.hard else '', 'no ground at %d of %d' % (s.bad, s.bad + s.n) if s.bad else '')
        Q = SQ.setdefault(d['sq'], {})
        for k, (t, uv) in s.P.items(): q = Q.setdefault(k, ([], [])); q[0].extend(t); q[1].extend(uv)
    H = P3[:-1]; load = unreal.load_asset; PA = dict(PAINT, line_white=PAINT['white'], line_yellow=PAINT['yellow']); PA['white'] = RF + 'Paint_white'
    for sq, Q in sorted(SQ.items()):
        S = {'': ([k for k in Q if k in SHEETS], True, False, True), '_lines': ([k for k in Q if k in LINES], False, False, False), '_things': ([k for k in Q if k not in SHEETS + LINES + SEE + WIRE], True, True, True), '_mesh': ([k for k in Q if k in WIRE], True, True, False), '_nets': ([k for k in Q if k in SEE], False, True, False)}
        for suf, (K, solid, both, shadow) in S.items():
            if not K: continue
            sm, o, KK = w1.mesh(H, 'SM_Pitches27_' + sq + suf, {k: Q[k][0] for k in K}, {k: Q[k][1] for k in K}, both=both, collide=solid); M = {k: load(PA[k]) for k in KK}
            if any(m is None for m in M.values()): print(sq, suf, 'NO PAINT', [k for k in M if M[k] is None])
            w1.stand(sm, o, KK, M, 'T4_Pitches27_' + sq + suf, 'Town v4/Pitches', solid, shadow, old)
        print(sq, {k: len(v[0]) for k, v in Q.items() if k in SHEETS}, 'lines', sum(len(Q[k][0]) for k in Q if k in LINES))
def clear(only=None, kit=True):
    """trees and other pieces that stood on what are pitches now"""
    J = json.load(open(HERE + r'\pitches.json')); PL = [(d['sq'], [(x * 100, y * 100) for x, y in d['clear']]) for d in J['sites'] if not only or d['sq'] in only]; B = [(p, min(a for a, _ in p), max(a for a, _ in p), min(b for _, b in p), max(b for _, b in p)) for _, p in PL]; n = {}
    def inside(P, x, y):
        c = False; j = len(P) - 1
        for i in range(len(P)):
            if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
            j = i
        return c
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or ' kit E' in l or 'Grass' in l: continue
        o, e = a.get_actor_bounds(False); N = [b for b in B if o.x - e.x < b[2] and o.x + e.x > b[1] and o.y - e.y < b[4] and o.y + e.y > b[3]]
        if not N: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m: continue
            out = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True).translation
                if any(b[1] < t.x < b[2] and b[3] < t.y < b[4] and inside(b[0], t.x, t.y) for b in N): out.append(i)
            if out: a.modify(); c.modify(); c.remove_instances(out); k = l.split(' E')[0] + ' ' + m.get_name()[:14]; n[k] = n.get(k, 0) + len(out)
    print('taken out', n)
    if kit: w9.clear_places(J['gone'], {}, [])
