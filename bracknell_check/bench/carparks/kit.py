"""Shapes for the insides of the three car parks (jobs 38 to 40): solids, markings, simple letters, and the file they go into.     Claude, 31 December 2026, for Project Bracknell.
Needs numpy and mapbox-earcut (pip); the game needs neither, it only gets the files in out/.

Everything that has a body is a closed solid, standing at least 5 mm inside whatever carries it, so that no two faces lie in one plane.  Only paint (lines on the floor, letters on signs) is flat: single faces 6 mm above the ground they are on.
File: {"origin": [E, N, 0], "pieces": {piece: {material: {"v": [[x, y, z]], "f": [[a, b, c]], "uv": [[u, v]]}}}}, x east, y north, z metres above Ordnance Datum, faces counter-clockwise from outside, uv in metres."""
import gzip, json, math
import numpy as np
PAINT = .006          # paint stands so far off what it is on


class Frame:
    """a building's own axes: a along it, b to the right of a (seen from above), both in metres from (E, N)"""
    def __init__(s, E, N, ax, ay): n = math.hypot(ax, ay); s.E, s.N, s.c, s.s = E, N, ax / n, ay / n
    def at(s, a, b): return s.E + a * s.c + b * s.s, s.N + a * s.s - b * s.c
    def ab(s, E, N): x, y = E - s.E, N - s.N; return x * s.c + y * s.s, x * s.s - y * s.c
    def heading(s, da, db): return math.degrees(math.atan2(da * s.c + db * s.s, da * s.s - db * s.c)) % 360.0          # compass
WORLD = Frame(0.0, 0.0, 0.0, 1.0)          # a = north, b = east


class Shape:
    def __init__(s, origin): s.o = np.array([origin[0], origin[1], 0.0]); s.P = {}; s.n = 0
    def add(s, piece, mat, V, F, UV):
        """V in (E, N, z); F triangles or fours into V"""
        m = s.P.setdefault(piece, {}).setdefault(mat, dict(v=[], f=[], uv=[])); k = len(m['v']); m['v'] += [[round(float(q), 3) + 0.0 for q in p - s.o] for p in np.asarray(V, float).reshape(-1, 3)]; m['uv'] += [[round(float(q), 3) + 0.0 for q in p] for p in UV]
        for f in F:
            f = [k + int(i) for i in f]; m['f'] += [[f[0], f[1], f[2]]] + ([[f[0], f[2], f[3]]] if len(f) == 4 else []); s.n += len(f) - 2
    def face(s, piece, mat, P, uv=None):
        """one flat face of three or four corners, counter-clockwise from outside; uv in metres along its first edge"""
        P = np.asarray(P, float)
        if uv is None: u = P[1] - P[0]; L = np.linalg.norm(u); u = u / (L or 1.0); n = np.cross(u, P[2] - P[0]); w = np.cross(n / (np.linalg.norm(n) or 1.0), u); o = _corner(P); uv = [[(p - P[0]) @ u + o[0], (p - P[0]) @ w + o[1]] for p in P]
        s.add(piece, mat, P, [tuple(range(len(P)))], uv)

    # ---------------------------------------------------------------- solids
    def hexa(s, piece, mat, L, U, mats=None):
        """a solid between four corners below (L) and the four above them (U), both counter-clockwise from above.  mats: other materials for 'top', 'bottom', or for the side that begins at corner 0 to 3"""
        L, U = np.asarray(L, float), np.asarray(U, float); m = mats or {}; s.face(piece, m.get('top', mat), U, _flat(U)); s.face(piece, m.get('bottom', mat), L[::-1], _flat(L[::-1]))
        for i in range(4): j = (i + 1) % 4; s.face(piece, m.get(i, mat), [L[i], L[j], U[j], U[i]])
    def box(s, piece, mat, f, a0, a1, b0, b1, z0, z1, mats=None):
        """along the axes of frame f; z0 and z1 numbers, or functions of (a, b).  Sides: 0 at b1, 1 at a1, 2 at b0, 3 at a0"""
        a0, a1 = min(a0, a1), max(a0, a1); b0, b1 = min(b0, b1), max(b0, b1); C = [(a0, b1), (a1, b1), (a1, b0), (a0, b0)]; h = lambda z, a, b: z(a, b) if callable(z) else z
        s.hexa(piece, mat, [(*f.at(a, b), h(z0, a, b)) for a, b in C], [(*f.at(a, b), h(z1, a, b)) for a, b in C], mats)
    def bar(s, piece, mat, p, q, w, h, up=(0, 0, 1)):
        """a square bar from p to q (E, N, z), w wide and h high, its middle on the line"""
        p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; d /= np.linalg.norm(d); r = np.cross(d, up if abs(d @ np.asarray(up, float)) < .99 else (1.0, 0.0, 0.0)); r /= np.linalg.norm(r); u = np.cross(r, d); r = r * w / 2; u = u * h / 2; s.hexa(piece, mat, [p - r - u, p + r - u, q + r - u, q - r - u], [p - r + u, p + r + u, q + r + u, q - r + u])
    def rod(s, piece, mat, p, q, r, n=6):
        """a round bar with n sides"""
        p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; L = np.linalg.norm(d); d /= L; x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); R = [r * (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) for k in range(n)]; P = [p + c for c in R] + [q + c for c in R]; w = 2 * r * math.sin(math.pi / n)
        for k in range(n): j = (k + 1) % n; s.add(piece, mat, [P[k], P[j], P[n + j], P[n + k]], [(0, 1, 2, 3)], [[k * w, 0], [k * w + w, 0], [k * w + w, L], [k * w, L]])
        s.add(piece, mat, P[:n], [(0, k + 1, k) for k in range(1, n - 1)], [[0, 0]] * n); s.add(piece, mat, P[n:], [(0, k, k + 1) for k in range(1, n - 1)], [[0, 0]] * n)
    def prism(s, piece, mat, poly, z0, z1, holes=(), mats=None):
        """a slab: poly and holes as [(E, N)], z0 and z1 numbers or functions of (E, N).  mats: 'top', 'bottom', 'side', 'hole' (the sides of the holes)"""
        import mapbox_earcut as EC
        m = mats or {}; R = [_turn(poly, True)] + [_turn(h, False) for h in holes]; V = np.array([p for r in R for p in r], float); ends = np.cumsum([len(r) for r in R]); T = EC.triangulate_float64(V, ends.astype(np.uint32)).reshape(-1, 3); h = lambda z, p: z(p[0], p[1]) if callable(z) else z
        if len(T) and _area2(V[T[0]]) < 0: T = T[:, ::-1]
        top = np.array([(p[0], p[1], h(z1, p)) for p in V]); low = np.array([(p[0], p[1], h(z0, p)) for p in V]); s.add(piece, m.get('top', mat), top, [tuple(t) for t in T], V % 1000.0); s.add(piece, m.get('bottom', mat), low, [tuple(t[::-1]) for t in T], V % 1000.0); k = 0
        for i, r in enumerate(R):
            for q in range(len(r)): a, b = k + q, k + (q + 1) % len(r); s.face(piece, m.get('hole' if i else 'side', m.get('side', mat)), [low[a], low[b], top[b], top[a]])
            k += len(r)
    def along(s, piece, mat, f, L, thick, b0, b1, mats=None, skirt=None):
        """a ramp or any strip along a: L = [(a, z of its top)], from b0 to b1; skirt: its underside is level at this height instead of 'thick' under the top"""
        if L[0][0] > L[-1][0]: L = L[::-1]
        b0, b1 = min(b0, b1), max(b0, b1); m = mats or {}; under = [skirt if skirt is not None else z - thick for a, z in L]; P = lambda i, b, z: (*f.at(L[i][0], b), z); u = 0.0
        for i in range(len(L) - 1):
            j = i + 1; d = math.hypot(L[j][0] - L[i][0], L[j][1] - L[i][1]); uv = [[u, 0], [u + d, 0], [u + d, b1 - b0], [u, b1 - b0]]; u += d
            s.face(piece, m.get('top', mat), [P(i, b1, L[i][1]), P(j, b1, L[j][1]), P(j, b0, L[j][1]), P(i, b0, L[i][1])], uv); s.face(piece, m.get('bottom', mat), [P(i, b0, under[i]), P(j, b0, under[j]), P(j, b1, under[j]), P(i, b1, under[i])], uv)
            s.face(piece, m.get('side', mat), [P(i, b1, under[i]), P(j, b1, under[j]), P(j, b1, L[j][1]), P(i, b1, L[i][1])]); s.face(piece, m.get('side', mat), [P(j, b0, under[j]), P(i, b0, under[i]), P(i, b0, L[i][1]), P(j, b0, L[j][1])])
        n = len(L) - 1; s.face(piece, m.get('side', mat), [P(0, b0, under[0]), P(0, b1, under[0]), P(0, b1, L[0][1]), P(0, b0, L[0][1])]); s.face(piece, m.get('side', mat), [P(n, b1, under[n]), P(n, b0, under[n]), P(n, b0, L[n][1]), P(n, b1, L[n][1])])

    # ---------------------------------------------------------------- paint
    def line(s, piece, mat, f, p, q, w, z, lift=PAINT):
        """a painted line on the floor from p to q (a, b); z a number or a function of (a, b)"""
        d = math.hypot(q[0] - p[0], q[1] - p[1]); x, y = (q[0] - p[0]) / d * w / 2, (q[1] - p[1]) / d * w / 2; h = z if callable(z) else lambda a, b: z; C = [(p[0] + y, p[1] - x), (p[0] - y, p[1] + x), (q[0] - y, q[1] + x), (q[0] + y, q[1] - x)]
        s.up(piece, mat, f, C, h, lift)
    def up(s, piece, mat, f, C, h, lift=PAINT):
        """a flat face of three or four corners (a, b) that looks up"""
        z = h if callable(h) else lambda a, b: h; P = [(*f.at(a, b), z(a, b) + lift) for a, b in C]
        if _area2([p[:2] for p in P]) < 0: P = P[::-1]
        s.face(piece, mat, P)
    def arrow(s, piece, mat, f, a, b, da, db, z, long=2.4, wide=.75):
        """an arrow on the floor whose middle is at (a, b), pointing to (da, db)"""
        n = math.hypot(da, db); da, db = da / n, db / n; P = lambda u, v: (a + u * da - v * db, b + u * db + v * da); h = long / 2; s.up(piece, mat, f, [P(-h, -.09), P(h - .8, -.09), P(h - .8, .09), P(-h, .09)], z); s.up(piece, mat, f, [P(h - .8, -wide / 2), P(h, 0.0), P(h - .8, wide / 2)], z)
    def write(s, piece, mat, at, right, up, high, text, bold=.16, middle=True):
        """simple letters on a flat place: at = its middle (or its left lower corner), right and up = directions, high = metres.  Every stroke is one flat face; they look towards right x up"""
        r, u = (np.asarray(v, float) / np.linalg.norm(v) for v in (right, up)); n = np.cross(r, u); o = np.asarray(at, float); k = high / 6.0; W = sum(GLYPH[c][0] + 1.6 for c in text) - 1.6; o = o - r * W * k / 2 - u * high / 2 if middle else o; x = 0.0; t = bold * high / 2
        for c in text:
            w, L = GLYPH[c]
            for run in _runs(L):
                closed = len(run) > 2 and run[0] == run[-1]; A = [np.array(p) * k for p in (run[:-1] if closed else run)]; m = len(A); E = []
                for i, p in enumerate(A):          # both edges of the stroke at this corner
                    a = A[i - 1] if i or closed else None; b = A[(i + 1) % m] if i < m - 1 or closed else None; d0 = _unit(p - a) if a is not None else _unit(b - p); d1 = _unit(b - p) if b is not None else d0; n0, n1 = np.array([-d0[1], d0[0]]), np.array([-d1[1], d1[0]]); q = _unit(n0 + n1) if n0 @ n1 > -.99 else n0; g = t / max(q @ n1, .45); e = p - (d1 * t * .6 if a is None else 0) + (d0 * t * .6 if b is None else 0); E.append((e - q * g, e + q * g))
                for i in range(m if closed else m - 1): (a0, a1), (b0, b1) = E[i], E[(i + 1) % m]; s.face(piece, mat, [o + r * (x * k + z[0]) + u * z[1] for z in (a0, b0, b1, a1)])
            x += w + 1.6
    def save(s, path):
        d = dict(origin=[float(s.o[0]), float(s.o[1]), 0], pieces=s.P)
        with open(path, 'wb') as g: g.write(gzip.compress(json.dumps(d, separators=(',', ':')).encode(), 9, mtime=0))
def _unit(v): return v / np.linalg.norm(v)
def _runs(L):
    """strokes that go on from each other as one line"""
    R = []
    for x0, y0, x1, y1 in L: R[-1].append((x1, y1)) if R and R[-1][-1] == (x0, y0) else R.append([(x0, y0), (x1, y1)])
    return R
def _corner(P): return (P[0][0] + P[0][1]) % 100.0, P[0][2] % 100.0          # so that a pattern doesn't begin anew on every face
def _flat(P): return [[p[0] % 1000.0, p[1] % 1000.0] for p in P]
def _area2(P): return sum((P[i][0] - P[i - 1][0]) * (P[i][1] + P[i - 1][1]) for i in range(len(P))) * -1.0
def _turn(P, left): P = [tuple(p[:2]) for p in P]; return P if (_area2(P) > 0) == left else P[::-1]


# ---------------------------------------------------------------- letters of straight strokes, six units high: {letter: (width, [(x0, y0, x1, y1)])}
def _g(w, t):
    L = []
    for run in t.split(','): P = [(float(p[0]) / (2 if len(p) > 2 else 1), float(p[1])) for p in run.split()]; L += [(*p, *q) for p, q in zip(P, P[1:])]
    return w, L
GLYPH = {'0': _g(3, '10 01 05 16 26 35 31 20 10'), '1': _g(1.4, '04 1.6 10') if False else (1.4, [(0, 4.8, 1.4, 6), (1.4, 6, 1.4, 0)]), '2': _g(3, '05 16 26 35 34 00 30'), '3': _g(3, '05 16 26 35 34 23 13,23 32 31 20 10 01'), '4': _g(3, '20 26 02 32'), '5': _g(3, '36 06 03 23 32 31 20 10 01'), '6': _g(3, '35 26 16 05 01 10 20 31 32 23 03'), '7': _g(3, '06 36 10'), '8': _g(3, '13 04 05 16 26 35 34 23 13 02 01 10 20 31 32 23'), '9': _g(3, '01 10 20 31 35 26 16 05 04 13 33'),
         'A': (3.4, [(0, 0, 1.7, 6), (1.7, 6, 3.4, 0), (.6, 2, 2.8, 2)]), 'B': _g(3, '00 06 26 35 34 23 03,23 32 31 20 00'), 'C': _g(3, '35 26 16 05 01 10 20 31'), 'D': _g(3, '00 06 16 34 32 10 00'), 'E': _g(2.6, '30 00 06 36,03 23'), 'F': _g(2.6, '00 06 36,03 23'), 'G': _g(3, '35 26 16 05 01 10 20 31 33 23'), 'H': _g(3, '00 06,30 36,03 33'), 'I': (0, [(0, 0, 0, 6)]), 'K': _g(3, '00 06,36 03 30'), 'L': _g(2.6, '06 00 30'),
         'M': (4, [(0, 0, 0, 6), (0, 6, 2, 2.4), (2, 2.4, 4, 6), (4, 6, 4, 0)]), 'N': _g(3, '00 06 30 36'), 'O': _g(3, '10 01 05 16 26 35 31 20 10'), 'P': _g(3, '00 06 26 35 34 23 03'), 'R': _g(3, '00 06 26 35 34 23 03,13 30'), 'S': _g(3, '35 26 16 05 04 13 23 32 31 20 10 01'), 'T': (3.2, [(1.6, 0, 1.6, 6), (0, 6, 3.2, 6)]), 'U': _g(3, '06 01 10 20 31 36'), 'V': (3.2, [(0, 6, 1.6, 0), (1.6, 0, 3.2, 6)]),
         'W': (4.6, [(0, 6, 1.1, 0), (1.1, 0, 2.3, 4.6), (2.3, 4.6, 3.5, 0), (3.5, 0, 4.6, 6)]), 'X': _g(3, '00 36,06 30'), 'Y': (3.2, [(0, 6, 1.6, 3), (3.2, 6, 1.6, 3), (1.6, 3, 1.6, 0)]), ' ': (1.4, []), '.': (.2, [(0, 0, .2, 0)]), '<': _g(3, '23 03,25 03 21') if False else (3.4, [(3.4, 3, 0, 3), (1.6, 4.8, 0, 3), (0, 3, 1.6, 1.2)]), '>': (3.4, [(0, 3, 3.4, 3), (1.8, 4.8, 3.4, 3), (3.4, 3, 1.8, 1.2)]), '^': (3, [(1.5, 0, 1.5, 6), (0, 4.2, 1.5, 6), (1.5, 6, 3, 4.2)]), 'v': (3, [(1.5, 6, 1.5, 0), (0, 1.8, 1.5, 0), (1.5, 0, 3, 1.8)])}


# ---------------------------------------------------------------- materials
STUFF = {          # name: (colour 0-255, roughness, what it is)
 'deck': ((118, 116, 111), .86, 'concrete floor of the decks, dull, darker where cars drive and stand'),
 'top_deck': ((84, 84, 86), .92, 'asphalt on the open top deck'),
 'frame': ((156, 152, 143), .82, 'concrete of columns, beams, walls and ramps, with the marks of its boards'),
 'ceiling': ((168, 164, 154), .84, 'underside of the decks, concrete once painted white'),
 'kerb': ((139, 137, 131), .85, 'kerbs and low walls, concrete'),
 'line': ((214, 213, 205), .60, 'white paint on the floor, worn'),
 'line_yellow': ((212, 172, 46), .60, 'yellow paint on the floor'),
 'line_blue': ((44, 88, 150), .60, 'blue paint on the floor, blue-badge bays'),
 'galvanised': ((158, 161, 163), .42, 'galvanised steel: crash rails, posts, handrails'),
 'dark_steel': ((52, 54, 57), .50, 'dark painted steel'),
 'green': ((38, 98, 66), .48, 'green paint on doors and door frames'),
 'red': ((176, 34, 32), .45, 'red paint'),
 'white': ((226, 226, 221), .45, 'white paint on steel'),
 'yellow': ((226, 178, 34), .50, 'yellow paint on posts and the height bar'),
 'black': ((26, 26, 27), .60, 'black rubber and plastic'),
 'lift_steel': ((172, 174, 176), .28, 'brushed steel of the lift doors'),
 'tiles': ((186, 178, 160), .35, 'small glazed tiles in the stair towers'),
 'step': ((132, 130, 126), .80, 'stairs, terrazzo-like concrete'),
 'nosing': ((224, 206, 74), .60, 'yellow strip at the edge of a step'),
 'glass': ((150, 168, 172), .08, 'glass, to be made see-through'),
 'lamp': ((255, 247, 226), .40, 'the shining part of a strip lamp: it should glow, 4000 K'),
 'lamp_body': ((208, 208, 202), .50, 'body of a strip lamp, white steel gone grey'),
 'sign_blue': ((22, 72, 142), .45, 'blue of the signs'),
 'sign_green': ((18, 112, 72), .45, 'green of the signs for people on foot'),
 'pipe': ((120, 122, 122), .60, 'rainwater pipes, grey plastic'),
 'fence': ((166, 169, 170), .45, 'mesh fences of the closed car park, galvanised'),
 'board': ((176, 146, 104), .80, 'chipboard over doors of the closed car park'),
}
def materials(used):
    assert not set(used) - set(STUFF), 'no entry in STUFF for %s' % (set(used) - set(STUFF))
    return [dict(name=k, colour=list(STUFF[k][0]), roughness=STUFF[k][1], what=STUFF[k][2]) for k in STUFF if k in used]
