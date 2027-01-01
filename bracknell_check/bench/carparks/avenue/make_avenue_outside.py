"""The Avenue car park's outside (job 50): timber planks in four tiers before both ramps, planted walls on white braces between them, two stair towers with a round end.     Claude, 1 January 2027, for Project Bracknell.
    python make_avenue_outside.py          needs numpy, shapely, mapbox-earcut          writes out/avenue_outside_r2.json.gz and materials.json (for the inside and the outside together)

Measured (in/laser_avenue.csv.gz): the front's line, how high the planks, the planting and the towers reach, that the bands follow the ramps, the planted walls' section, both round ends.  Seen in pictures (RESULTS.md says which): what it is made of, how the planks stand, how many there are, colours, braces, shutter, hedge.
It is laid over the inside (make_avenue_r2.py) and takes the height of every band from the ramp behind it.  Distances before the front: o, metres outwards from the line in in/avenue_outside.json."""
import json, math, os, random, sys
import mapbox_earcut as EC
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import make_avenue_r2 as IN
from kit import Frame, PAINT, Shape, STUFF, materials
from kit_parts import on
X = Shape((487040.0, 169540.0)); J = json.load(open(os.path.join(HERE, '..', 'in', 'avenue_outside.json'), encoding='utf-8')); E0, N0 = 487000.0, 169000.0; RND = random.Random(50)
STUFF.update({'timber': ((141, 119, 98), .82, 'planks before the ramps and round the towers, weathered brown, moss at their feet.  pictures/timber_colour.jpg and timber_normal.jpg, a tile of 3.50 x 3.50 m with 14 planks side by side; u and v are in metres, v = 0 at every plank\'s foot, upwards: Unreal counts v from a picture\'s upper edge, so turn it round (1 - v / 3.50), or the moss sits at the heads'),
              'band': ((58, 72, 82), .45, 'steel channels between the tiers of planks, dark blue-grey'), 'white_steel': ((222, 224, 224), .45, 'braces before the planted walls, white'), 'ivy': ((85, 120, 47), .85, 'planted walls and hedges: ivy.  pictures/ivy_colour.jpg and ivy_normal.jpg, a tile of 1.60 x 1.60 m; u and v are in metres'),
              'louvre': ((72, 78, 82), .50, 'the closed part under the planting: dark grey metal blades'), 'sign_avenue': ((0, 152, 64), .45, 'the long green board over the way in'), 'panel_white': ((214, 213, 208), .65, 'plain white panels, east side over the roof next door')})
Z = IN.Z; DECKS = [Z[2], Z[3], Z[4], Z[5]]; TOP = 87.0          # the planted walls begin at floor 1 (74.97) and reach up to 87.0
# ---------------------------------------------------------------- lines along the front
class Line:
    """points along the front, every 5 cm; n looks outwards.  P: [(E, N)] in metres from (487000, 169000), from east to west"""
    def __init__(s, P, soft=.45):
        P = np.array(P, float); d = np.hypot(*np.diff(P, axis=0).T); P = P[np.r_[True, d > 1e-6]]; d = np.hypot(*np.diff(P, axis=0).T); c = np.r_[0, np.cumsum(d)]; s.L = c[-1]; s.c = np.linspace(0, s.L, max(2, int(s.L / .05) + 1)); s.P = np.c_[np.interp(s.c, c, P[:, 0]), np.interp(s.c, c, P[:, 1])]; t = np.gradient(s.P, s.c, axis=0)
        if soft: k = np.exp(-.5 * (np.arange(-30, 31) * .05 / soft) ** 2); k /= k.sum(); t = np.c_[[np.convolve(np.pad(t[:, i], 30, 'edge'), k, 'valid') for i in (0, 1)]].T
        s.t = t / np.linalg.norm(t, axis=1)[:, None]; s.n = np.c_[s.t[:, 1], -s.t[:, 0]]          # going west, outwards is to the right: north
    def _i(s, c): return min(max(c / s.L * (len(s.c) - 1), 0), len(s.c) - 1)
    def _at(s, A, c): x = s._i(c); i = min(int(x), len(s.c) - 2); return A[i] * (1 - x + i) + A[i + 1] * (x - i)
    def at(s, c, o=0.0): p = s._at(s.P, c) + s.nor(c) * o; return E0 + p[0], N0 + p[1]
    def nor(s, c): n = s._at(s.n, c); return n / np.hypot(*n)
    def tan(s, c): n = s.nor(c); return np.array([-n[1], n[0]])
    def find(s, E=None, N=None): return float(s.c[np.argmin(np.abs(s.P[:, 0] - E) if N is None else np.abs(s.P[:, 1] - N) if E is None else np.hypot(s.P[:, 0] - E, s.P[:, 1] - N))])
F = J['north_front']['line']; i0, i1 = F.index([76.23, 573.84]), F.index([46.2, 574.22]); j0, j1 = F.index([36.54, 574.87]), F.index([7.03, 575.06]); HALF = dict(E=Line(F[i0:i1 + 1]), W=Line(F[j0:j1 + 1]))
GREEN = dict(east=Line([(95.0, 573.37), (76.30, 573.84)], 0), gap=Line([(46.12, 574.5), (36.78, 574.8)], 0), west=Line([(6.88, 575.05), (-.72, 575.1)], 0))
GROUND = lambda E: float(np.interp(E, (0, 7, 36, 47, 76, 94), (68.48, 68.50, 68.68, 68.76, 69.00, 69.03)))          # the pavement at the foot of the front, from the survey
# ---------------------------------------------------------------- shapes
def hexa(p, mat, L, U):
    """a solid between four corners and the four above them, whichever way round they are given"""
    d = sum((L[i][0] - L[i - 1][0]) * (L[i][1] + L[i - 1][1]) for i in range(4)); X.hexa(p, mat, L[::1 if d < 0 else -1], U[::1 if d < 0 else -1])
def cut(P): P = np.array(P, float); t = EC.triangulate_float64(P[:, :2], np.array([len(P)], np.uint32)).reshape(-1, 3); a = lambda i, j, k: (P[j, 0] - P[i, 0]) * (P[k, 1] - P[i, 1]) - (P[j, 1] - P[i, 1]) * (P[k, 0] - P[i, 0]); return [(i, j, k) if a(i, j, k) > 0 else (i, k, j) for i, j, k in t.tolist()]
def sweep(p, mat, L, C, prof, high, shut=False):
    """a closed body along line L at the metres C: prof [(o, dz)], counter-clockwise when one looks west along the line with outwards on the right; high(c): the height of dz = 0.  prof may be a function of c.  shut: the line is a ring"""
    R = []; q = prof if callable(prof) else lambda c: prof
    for c in C: z = high(c) if callable(high) else high; R.append([(*L.at(c, o), z + d) for o, d in q(c)])
    n = len(R[0]); w = np.r_[0, np.cumsum([math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(q(C[0]), q(C[0])[1:] + q(C[0])[:1])])]
    for i in range(len(C) - (0 if shut else 1)):
        a, b = R[i], R[(i + 1) % len(C)]; u, v = C[i], C[i + 1] if i + 1 < len(C) else C[i] + (C[1] - C[0])
        for j in range(n): k = (j + 1) % n; X.add(p, mat, [a[j], b[j], b[k], a[k]], [(0, 1, 2, 3)], [(u, w[j]), (v, w[j]), (v, w[j + 1]), (u, w[j + 1])])
    if not shut: T = cut(q(C[0])); uv = lambda c: [(o % 100, d % 100) for o, d in q(c)]; X.add(p, mat, R[0], [t for t in T], uv(C[0])); X.add(p, mat, R[-1], [t[::-1] for t in T], uv(C[-1]))
def plank(p, at, axis, z0, z1, deep=.25, thick=.048, slant=0.0):
    """an upright plank: at its middle (E, N), axis the direction of its depth in plan, slant: so much higher is its outer edge's top.  One of the picture's 14 planks is on it"""
    x, y = np.array(axis) / np.hypot(*axis); h, t = deep / 2, thick / 2; C = [(at[0] + x * a - y * b, at[1] + y * a + x * b) for a, b in ((-h, -t), (h, -t), (h, t), (-h, t))]; u0 = .25 * RND.randrange(14); W_ = [(0, deep), (deep - thick, deep), (deep, 0), (thick, 0)]; L, U = [(*c, z0) for c in C], [(*c, z1 + s) for c, s in zip(C, (-slant, slant, slant, -slant))]
    X.add(p, 'timber', U, [(0, 1, 2, 3)], [(u0, 2.9), (u0 + deep, 2.9), (u0 + deep, 2.95), (u0, 2.95)]); X.add(p, 'timber', L[::-1], [(0, 1, 2, 3)], [(u0, 0), (u0 + deep, 0), (u0 + deep, .05), (u0, .05)])
    for i, (a, b) in enumerate(W_): j = (i + 1) % 4; X.add(p, 'timber', [L[i], L[j], U[j], U[i]], [(0, 1, 2, 3)], [(u0 + a, 0), (u0 + b, 0), (u0 + b, U[j][2] - z0), (u0 + a, U[i][2] - z0)])
CHANNEL = [(-.32, 0), (-.01, 0), (-.01, .03), (-.05, .03), (-.05, .25), (-.01, .25), (-.01, .28), (-.32, .28)]          # a band: its lower edge at dz = 0
# ---------------------------------------------------------------- the ramps' outer edge: what the bands follow
def edge(w, k, E, N):
    """how high the ramp from floor k up lies at its outer edge next to (E, N)"""
    L, TAB = IN.RAMP[w]; P = np.array([q[:2] for q in L]); s = np.array([q[4] for q in L]); d = np.diff(P, axis=0); l2 = (d ** 2).sum(1); t = np.clip((((E, N) - P[:-1]) * d).sum(1) / l2, 0, 1); r = np.hypot(*(P[:-1] + d * t[:, None] - (E, N)).T); i = int(r.argmin()); m = s[i] + (s[i + 1] - s[i]) * t[i]; q0 = L[0] if w == 'W' else L[-1]; far = m if w == 'W' else s[-1] - m; D = -IN.OUTER - .15
    return Z[k + 1] + on(TAB, m) - on(IN.BANK[w], m) * D + ((IN.zt(*IN.side(q0, D)) - Z[5]) * max(0.0, 1 - far / 6.0) if k == 4 else 0.0)
BAND = lambda w, k: (lambda c, L=HALF[w]: edge(w, k, *L.at(c, -.17)) - .10 - .28)          # the lower edge of a band: its top lies 0.10 m under the ramp's surface
# ---------------------------------------------------------------- planks, bands, posts before the ramps
PITCH, OUT = .35, -.17
def half(w):
    L = HALF[w]; n = int((L.L - .36) / PITCH); g = (L.L - n * PITCH) / 2; sgn = 1 if w == 'E' else -1; C = [0.0]
    while C[-1] < L.L - 1e-6: a = C[-1]; C.append(min(L.L, a + (.55 if abs(np.cross(L.nor(a), L.nor(min(a + .55, L.L)))) > .02 else 1.1)))
    for k in range(5): sweep('bands', 'band', L, C, CHANNEL, BAND(w, k))
    for k in range(5):          # the tier that stands on band k; on the highest one only 1.15 m over the ramp
        turn = sgn * (1 if k in (1, 3) else -1); lo = BAND(w, k); hi = BAND(w, k + 1) if k < 4 else lambda c: BAND(w, 4)(c) + .38 + 1.15
        for i in range(n):
            c = g + (i + .5) * PITCH; a = math.radians(45 + RND.uniform(-2, 2)); u = -L.nor(c) * math.cos(a) + L.tan(c) * turn * math.sin(a); plank('slats', L.at(c, OUT), u, lo(c) + .23, hi(c) + (.05 if k < 4 else 0.0), slant=.03 if k == 4 else 0.0)
            if k < 4 and i % 20 == 10: e = c + PITCH / 2; t = L.tan(e); hexa('bands', 'galvanised', *[[(*(np.array(L.at(e, o)) + t * s), z) for o, s in ((-.27, .05), (-.13, .05), (-.13, -.05), (-.27, -.05))] for z in (lo(e) + .23, hi(e) + .05)])
# ---------------------------------------------------------------- planting
def wave(seed):
    """soft noise over (u, z), about -1 to 1"""
    r = random.Random(seed); W = [(r.uniform(.5, 2.6), r.uniform(.5, 2.6), r.uniform(0, 6.3), r.choice((-1, 1))) for _ in range(9)]; return lambda u, z: sum(math.sin(a * u + s * b * z + f) for a, b, f, s in W) / 4.2
BULGE = [(-1.25, -.12), (-1.02, .10), (-.45, .10), (0.0, -.02), (.50, -.20), (1.10, -.33), (1.81, -.20)]; MORE_ = (0.0, .04, .20, .02)          # how far the plants stand out, by the height over a floor: they hang down from a trough at every floor; furthest at floor 3, where they cover the braces
def strands(L, n, hang, seed):
    """single shoots that hang over the white channel, each a thin body that gets narrower; hang: how far the longest reach under it"""
    r = random.Random(seed)
    for i in range(n):
        c = L.L * (i + r.uniform(.2, .8)) / n; w = r.uniform(.10, .24); h = hang * r.uniform(.25, 1) ** 1.5; o = .36 + r.uniform(0, .03); s = r.uniform(-.06, .06); R = []; u0 = r.uniform(0, 1.3)
        for a, z, b, g, d in ((-.02, 75.34, w * .8, 0, .05), (o, 75.03 + r.uniform(0, .05), w, .1, .05), (o + .01, 74.93 - h * .5, w * .75, .6, .045), (o, 74.93 - h, .025, 1, .02)): up = (0, d) if g == 0 else (d * .7, d * .7) if g == .1 else (d, 0); R.append([(*L.at(c + s * g + b * e, a + up[0] * f), z + up[1] * f) for e, f in ((-1, 0), (1, 0), (1, 1), (-1, 1))])
        v = 0.0
        for A_, B_ in zip(R, R[1:]):
            l = math.dist(A_[0], B_[0])
            for j in range(4): k = (j + 1) % 4; e = (0, 2 * w, 2 * w + .05, 4 * w + .05, 4 * w + .1); X.add('planting', 'ivy', [A_[j], A_[k], B_[k], B_[j]], [(0, 1, 2, 3)], [(u0 + e[j], -v), (u0 + e[j + 1], -v), (u0 + e[j + 1], -v - l), (u0 + e[j], -v - l)])
            v += l
        X.add('planting', 'ivy', R[0][::-1], [(0, 1, 2, 3)], [(0, 0), (.2, 0), (.2, .05), (0, .05)]); X.add('planting', 'ivy', R[-1], [(0, 1, 2, 3)], [(0, 0), (.05, 0), (.05, .02), (0, .02)])
def planting(L, name, hang, seed):
    """from floor 1 up to the top deck: a curtain of plants, its back flat"""
    nz_ = wave(seed); nu = max(4, round(L.L / .48)); zs = [None] + list(np.arange(DECKS[0] + .28, 84.95, .36)); U = [L.L * i / nu for i in range(nu + 1)]; BACK = -.43; r = random.Random(seed); ragged = {u: r.uniform(-.16, .16) for u in U}; low = [DECKS[0] - .05 - (.12 * r.random() if 0 < i < nu else 0) for i in range(nu + 1)]
    def out(u, z):
        z = z + .62 * nz_(u * 2.3 + 30, 0.0) + ragged[u]; i = next((i for i, d in enumerate(DECKS) if z - d < 1.81), 3); h = z - DECKS[i]; return float(np.interp(h, *zip(*BULGE))) + MORE_[i] * math.exp(-((h + .35) / .75) ** 2) + .09 * nz_(u, z) + r.uniform(-.04, .04)          # (the edges of what hangs down are ragged)
    G = [[(*L.at(u, max(BACK + .04, out(u, low[i] if z is None else z))), low[i] if z is None else z + .05 * nz_(u + 7, z)) for z in zs] for i, u in enumerate(U)]; B = [[(*L.at(u, BACK), G[i][j][2]) for j in range(len(zs))] for i, u in enumerate(U)]; m = len(zs)
    for i in range(nu):
        for j in range(m - 1): X.add('planting', 'ivy', [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]], [(0, 1, 2, 3)], [(U[a], G[a][b][2]) for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))])
        X.add('planting', 'ivy', [G[i][m - 1], G[i + 1][m - 1], B[i + 1][m - 1], B[i][m - 1]], [(0, 1, 2, 3)], [(U[i], 0), (U[i + 1], 0), (U[i + 1], .4), (U[i], .4)]); X.add('planting', 'ivy', [G[i + 1][0], G[i][0], B[i][0], B[i + 1][0]], [(0, 1, 2, 3)], [(U[i + 1], 0), (U[i], 0), (U[i], .4), (U[i + 1], .4)])
    for j in range(m - 1): X.add('planting', 'ivy', [B[0][j], G[0][j], G[0][j + 1], B[0][j + 1]], [(0, 1, 2, 3)], [(0, B[0][j][2]), (.4, B[0][j][2]), (.4, B[0][j + 1][2]), (0, B[0][j + 1][2])]); X.add('planting', 'ivy', [G[nu][j], B[nu][j], B[nu][j + 1], G[nu][j + 1]], [(0, 1, 2, 3)], [(0, B[nu][j][2]), (.4, B[nu][j][2]), (.4, B[nu][j + 1][2]), (0, B[nu][j + 1][2])])
    K = [(i, 0) for i in range(nu + 1)] + [(nu, j) for j in range(1, m)] + [(i, m - 1) for i in range(nu - 1, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]; V = [B[i][j] for i, j in K]; Q = [(U[i], B[i][j][2]) for i, j in K]; X.add('planting', 'ivy', V, [t[::-1] for t in cut(Q)], Q)
def crown(p, L, C, o0, o1, lo0, lo1, top, seed, mat='ivy', bush=False):
    """a hedge: between o0 (inside) and o1 (outside), its feet at lo0 and lo1, its top at 'top' (functions of c), a little uneven.  bush: not clipped, round on top and more uneven"""
    w = wave(seed); r = random.Random(seed)
    def prof(c, M={}):
        if c not in M:
            a, b, t = lo0(c), lo1(c), top(c); q = lambda v: .05 * w(c * 1.3, v * 4) + r.uniform(-.02, .02); hb, ha = t - b, t - a
            if bush: m, e = (o0 + o1) / 2, (o1 - o0) / 2; hb, ha = hb + .28 * w(c * 2.1, 9), ha + .28 * w(c * 2.1, 9); M[c] = [(o0 + .05, a), (o1 - .05, b)] + [(m + e * x + q(f), b + hb * f) for x, f in ((1, .25), (.96, .55), (.62, .86), (0, 1), (-.62, .86), (-.96, .55), (-1, .25))]; return M[c]
            P = [(o0, a), (o1 - .03, b)] + [(o1 + q(f), b + hb * f) for f in (.28, .55, .80)] + [(o1 - .09 + q(.9), t - .03 + q(3) * .6), ((o0 + o1) / 2, t + q(4) * .7), (o0 + .08, t - .03 + q(5) * .6), (o0 + q(6) * .4, a + ha * .62), (o0 + q(7) * .4, a + ha * .3)]; M[c] = P
        return M[c]
    sweep(p, mat, L, C, prof, 0.0)
def steps(a, b, d): n = max(1, round(abs(b - a) / d)); return [a + (b - a) * i / n for i in range(n + 1)]
def greens():
    for i, (n, L) in enumerate(GREEN.items()):
        planting(L, n, dict(east=.35, gap=1.0, west=.7)[n], 7 + i); crown('planting', L, steps(.0, L.L, .5), -1.16, -.06, lambda c: 83.95, lambda c: 84.72, lambda c: TOP, 20 + i)          # on the top deck it is 1.1 m thick
        strands(L, dict(east=15, gap=11, west=8)[n], dict(east=.40, gap=1.25, west=.9)[n], 70 + i); m = dict(east=4, gap=2, west=2)[n]; a, b = (1.5, L.L - .35) if n == 'east' else (.25, L.L - .25) if n == 'gap' else (.25, L.L - 1.0); K = [a + (b - a) * i / m for i in range(m + 1)]; P = lambda c, z, o=.24: (*L.at(c, o), z)          # the braces: an X in every field
        for u, v in zip(K, K[1:]): X.rod('braces', 'white_steel', P(u, 75.02), P(v, 87.04), .055); X.rod('braces', 'white_steel', P(v, 75.02, .262), P(u, 87.04, .262), .055)
        X.rod('braces', 'white_steel', P(a - .1, 87.06, .25), P(b + .1, 87.06, .25), .045); sweep('braces', 'white_steel', L, [a - .2, b + .2], [(-.05, -.07), (.33, -.07), (.33, .05), (-.05, .05)], 74.93)
    for L, s in ((Line([(68.0, 572.95), (46.3, 572.95)], 0), 31), (Line([(36.6, 573.55), (14.6, 573.55)], 0), 32)): crown('planting', L, steps(0.0, L.L, .55), -.50, .50, lambda c: 84.12, lambda c: 84.12, lambda c: 85.32, s, bush=True)          # bushes along the top deck's edge behind both ramps, a metre wide and about as high, as the laser has them
# ---------------------------------------------------------------- what closes the front under the planting
def shutter():
    DOOR = IN.DOOR
    def field(L, a, b, z0, z1):
        c0, c1 = L.find(a), L.find(b); t = L.tan((c0 + c1) / 2); n = max(1, round((z1 - z0) / .115)); d = (z1 - z0) / n; q = lambda c, o, z: (*L.at(c, o), z)
        hexa('shutter', 'dark_steel', [q(c0, -.418, z0), q(c0, -.392, z0), q(c1, -.392, z0), q(c1, -.418, z0)], [q(c0, -.418, z1), q(c0, -.392, z1), q(c1, -.392, z1), q(c1, -.418, z1)])          # (a dark sheet behind the blades)
        for i in range(n): z = z0 + d * (i + .5); hexa('shutter', 'louvre', [q(c0 + .01, -.385, z + .030), q(c0 + .01, -.29, z - .046), q(c1 - .01, -.29, z - .046), q(c1 - .01, -.385, z + .030)], [q(c0 + .01, -.385, z + .044), q(c0 + .01, -.29, z - .032), q(c1 - .01, -.29, z - .032), q(c1 - .01, -.385, z + .044)])
    def post(L, E, z0, z1): c = L.find(E); q = lambda s, o, z: (*L.at(c + s, o), z); hexa('shutter', 'louvre', *[[q(-.05, -.44, z), q(-.05, -.27, z), q(.05, -.27, z), q(.05, -.44, z)] for z in (z0, z1)])
    G, Wt = GREEN['gap'], GREEN['west']; top = 74.84
    for L, a, b, z in ((G, 46.04, 36.86, 68.585), (Wt, 6.80, DOOR[1] + .14, 68.385), (Wt, DOOR[0] - .14, -.64, 68.385)): c0, c1 = L.find(a), L.find(b); q = lambda c, o, z: (*L.at(c, o), z); hexa('shutter', 'step', *[[q(c0, -.45, h), q(c0, -.26, h), q(c1, -.26, h), q(c1, -.45, h)] for h in (67.9, z)])          # a plinth, so that they don't hang in the air where the ground is lower
    for a, b in ((46.0, 44.5), (44.4, 38.5), (38.4, 36.9)): field(G, a, b, 68.60, top)
    for E in (46.06, 44.45, 38.45, 36.84): post(G, E, 68.45, top + .02)
    for a, b, z in ((6.75, 4.35, 68.40), (4.25, DOOR[1] + .12, 68.40), (DOOR[1] + .02, DOOR[0] - .02, 70.98), (DOOR[0] - .12, -.66, 68.40)): field(Wt, a, b, z, top)
    for E in (6.81, 4.30, DOOR[1] + .07, DOOR[0] - .07): post(Wt, E, 68.25, top + .02)
    f = Frame(E0, N0, -1.0, 0.0); X.box('shutter', 'dark_steel', f, -DOOR[1] - .02, -DOOR[0] + .02, 574.665, 574.735, 70.90, 71.0); X.box('shutter', 'dark_steel', f, -DOOR[0] - .045, -DOOR[0] - .005, 574.80, 575.85, 68.72, 70.86)          # a door to the stairs, open
def sign():
    """the board over the way in, with the car park's name in plain letters"""
    L = GREEN['east']; c0, c1 = .35, L.L - .25; n = L.nor(3); q = lambda c, o, z: (*L.at(c, o), z); hexa('sign', 'sign_avenue', *[[q(c0, .04, z), q(c0, .16, z), q(c1, .16, z), q(c1, .04, z)] for z in (73.45, 74.80)]); r = L.tan(3)
    X.write('sign', 'white', q((c0 + c1) / 2 - .6, .16 + PAINT, 74.13), (*r, 0), (0, 0, 1), .44, 'THE AVENUE CAR PARK'); c = c1 - .85; hexa('sign', 'sign_blue', *[[q(c - .42, .15, z), q(c - .42, .19, z), q(c + .42, .19, z), q(c + .42, .15, z)] for z in (73.62, 74.66)]); X.write('sign', 'white', q(c, .19 + PAINT, 74.14), (*r, 0), (0, 0, 1), .62, 'P', .18)
    c = L.find(77.0); hexa('sign', 'frame', *[[q(c - .25, -.40, z), q(c - .25, .10, z), q(c + .25, .10, z), q(c + .25, -.40, z)] for z in (68.3, 73.47)])          # the column at its west end
def hedges():
    for i, (w, e0, e1) in enumerate((('E', 70.4, 46.35), ('W', 36.4, 12.25))):
        L = HALF[w]; a = L.find(e0, 578.85 if w == 'E' else 575.3); b = L.find(e1, 574.4 if w == 'E' else 579.95); g = lambda c, L=L: GROUND(L.at(c)[0] - E0) - .95; t = lambda c, L=L, w=w: max(BAND(w, 0)(c) - .02, GROUND(L.at(c)[0] - E0) + .28); crown('hedge', L, steps(a, b, .55), -.34, .14, g, g, t, 40 + i)
def paving():
    """the ground under both open corners, as high as the pavement before them: the ground of the game has to lie lower inside the outline"""
    for w, e0, e1, n, z in (('E', 70.1, 76.4, 573.45, 68.96), ('W', 6.8, 12.5, 574.15, 68.51)):
        L = HALF[w]; P = [(float(x), float(y)) for x, y in L.P[::12] if e0 <= x <= e1]; P = sorted(P); Q = [(E0 + P[0][0], N0 + n)] + [(E0 + P[-1][0], N0 + n)] + [(E0 + x, N0 + y + .05) for x, y in P[::-1]]; X.prism('paving', 'step', Q, 67.9, z)
# ---------------------------------------------------------------- the stair towers
RT, CAP = 2.69, 86.94          # the planks' middles stand on this radius; the roof's rim begins at CAP
def tower(T, ground, end, over=None, earth=None):
    """planks upright to the wall, a band at every floor, a rim round the roof.  end: as far round as the planks go on the side of the planted wall, degrees.  over: (a from, to, v to) where the roof reaches out over the door to the decks.  earth: (E, N, z): east of E and south of N the ground outside is nearly as high as z"""
    f, v = T.f, -T.side; path = lambda r, a0, deg, back=None: [f.at(a, v * r) for a in np.linspace(a0, 0, 5)[:-1]] + [f.at(r * math.sin(t), v * r * math.cos(t)) for t in np.radians(np.linspace(0, deg, max(3, int(deg / 7.5) + 1)))] + ([f.at(a, -v * r) for a in np.linspace(0, back, 5)[1:]] if back is not None else []); rel = lambda P: [(p[0] - E0, p[1] - N0) for p in P]
    def line(P):          # outwards has to be on the right when one goes along it
        P = rel(P); return Line(P if v * 1 < 0 else P[::-1], .12)
    a0 = -T.closed; L = line(path(RT, a0, end)); n = round(L.L / .37); floors = [Z[k] - .23 for k in (1, 2, 3, 4)] + [Z[5] - .33]; C = steps(0, L.L, .42)
    for z in floors: sweep('stair_heads', 'band', L, C, [(-.15, 0), (.19, 0), (.19, .03), (.15, .03), (.15, .25), (.19, .25), (.19, .28), (-.15, .28)], z)
    for z0, z1 in zip([ground - .24] + [z + .23 for z in floors], [z + .05 for z in floors] + [CAP + .05]):
        for i in range(n): c = L.L * (i + .5) / n; plank('stair_heads', L.at(c), -L.nor(c), z0, z1)
        for i in range(2, n, 4): c = L.L * i / n; t = L.tan(c); hexa('stair_heads', 'galvanised', *[[(*(np.array(L.at(c, o)) + t * s), z) for o, s in ((-.205, .04), (-.135, .04), (-.135, -.04), (-.205, -.04))] for z in (z0, z1)])
    low = T.base; B = line(path(RT, a0, 180)); high = lambda c: earth[2] if earth and B.at(c)[0] > earth[0] and B.at(c)[1] < earth[1] else Z[0] - .08; sweep('stair_heads', 'step', B, steps(0, B.L, .42), lambda c: [(-.36, low), (-.22, low), (-.22, high(c)), (-.36, high(c))], 0.0)          # the foot behind the planks: down into the ground, and up to where the ground outside reaches
    R = line(path(RT, -T.L - .05, 180, -T.L - .05)); D = steps(0, R.L, .45)
    for prof, z, m in (([(-.30, 0), (.17, 0), (.17, .03), (.12, .03), (.12, .24), (.17, .24), (.17, .27), (-.30, .27)], CAP, 'band'), ([(-.24, 0), (.05, 0), (.05, .22), (-.24, .22)], CAP + .255, 'band')): sweep('stair_heads', m, R, D, prof, z)
    for z, h, o0, o1 in ((CAP, .27, 2.30, 2.86), (CAP + .255, .22, 2.36, 2.74)): X.box('stair_heads', 'band', f, -T.L - .05 - (.17 if h > .25 else .05), -T.L + .25, -o1 + .004, o1 - .004, z + .004, z + h - .004)          # the same along its flat end
    if over: a0, a1, v1 = over; X.box('stair_heads', 'frame', f, a0, a1, T.side * 2.45, T.side * (v1 - .05), CAP + .06, CAP + .24); [X.box('stair_heads', 'band', f, *q, *(T.side * w for w in (u, v)), CAP + .01, CAP + .45) for q, u, v in (((a0 - .06, a1 + .06), v1 - .24, v1), ((a1 - .13, a1 + .05), 2.50, v1 - .23), ((a0 - .05, a0 + .13), 2.50, v1 - .23))]
def east_wall():
    """over the roof next door: plain panels, and the planting of the top deck above them.  The laser shows only the planting"""
    E = lambda N: 91.42 + .1766 * (N - 550.0); L = Line([(E(564.15), 564.15), (E(541.0), 541.0)], 0); L.n *= -1; L2 = Line([(E(541.0), 541.0), (E(564.15), 564.15)], 0); crown('east_wall', L2, steps(0, L2.L, .55), -.52, .58, lambda c: 84.0, lambda c: 84.55, lambda c: TOP, 60); sweep('east_wall', 'panel_white', L2, steps(0, L2.L, 3.8), [(.18, 0), (.36, 0), (.36, 10.35), (.18, 10.35)], 74.3)
def west_wall():
    """the closed west side, next to the department store: a plain wall up to 2.4 m over the top deck.  The laser shows its top; that it goes down to the ground is my guess"""
    E = lambda N: IN.WESTW(N - 500.0); L = Line([(E(566.56), 566.56), (E(526.35), 526.35)], 0); sweep('west_wall', 'panel_white', L, steps(0, L.L, 4.0), [(-.22, 67.0), (.22, 67.0), (.22, 86.57), (-.22, 86.57)], 0.0); X.box('west_wall', 'panel_white', Frame(E0, N0, 0.0, 1.0), 526.36, 526.64, -11.9, E(526.5) + .1, 67.9, 86.56)
def build():
    half('E'); half('W'); greens(); shutter(); sign(); hedges(); paving(); tower(IN.NW, 68.48, 144); tower(IN.NE, 69.02, 118, (-7.05, -3.5, 3.36), (E0 + 97.5, N0 + 571.2, 71.15)); east_wall(); west_wall()
if __name__ == '__main__':
    build(); used = {m for S in (X, IN.X) for q in S.P.values() for m in q}; MORE = dict(ivy=dict(picture='pictures/ivy_colour.jpg', normal='pictures/ivy_normal.jpg', tile_m=1.60), timber=dict(picture='pictures/timber_colour.jpg', normal='pictures/timber_normal.jpg', tile_m=3.50)); json.dump([dict(m, **MORE.get(m['name'], {})) for m in materials(used)], open(os.path.join(HERE, 'materials.json'), 'w'), indent=1); os.makedirs(os.path.join(HERE, 'out'), exist_ok=True); X.save(os.path.join(HERE, 'out', 'avenue_outside_r2.json.gz')); by = {p: sum(len(m['f']) for m in q.values()) for p, q in X.P.items()}; print('%d triangles: %s' % (X.n, ', '.join('%s %d' % z for z in by.items())))
