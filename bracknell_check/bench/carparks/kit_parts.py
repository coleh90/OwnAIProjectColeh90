"""What the drum and The Avenue have in common (jobs 39 and 40): stair towers with lifts, a pair of straight ramps, lamps, signs, rows of bays, ways to drive.     Claude, 31 December 2026, for Project Bracknell.
Used by make_drum.py and make_avenue.py together with kit.py (the High Street car park has its own, a little older)."""
import math
import numpy as np
from shapely.geometry import LineString, Polygon, box as rect
from shapely.ops import unary_union
from kit import Frame, PAINT
def poly(f, P): return Polygon([f.at(a, b) for a, b in P])
def area(f, a0, a1, b0, b1): return poly(f, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
def dirn(f, a, b): return a * f.c + b * f.s, a * f.s - b * f.c, 0.0
def soft(a0, z0, a1, z1, n=3.0):
    """a ramp from (a0, z0) to (a1, z1) with a softer piece of n metres at both ends, half as steep as the middle"""
    d = 1 if a1 > a0 else -1; L = abs(a1 - a0); s = (z1 - z0) / (L - n); return [(a0, z0), (a0 + d * n, z0 + s / 2 * n), (a1 - d * n, z1 - s / 2 * n), (a1, z1)]
def on(L, a):
    L = sorted(L)
    if a <= L[0][0]: return L[0][1]
    for (p, z), (q, y) in zip(L, L[1:]):
        if a <= q: return z + (y - z) * (a - p) / (q - p)
    return L[-1][1]
def rings(g): g = g.simplify(.004); return [g] if g.geom_type == 'Polygon' else [q for q in getattr(g, 'geoms', []) if q.geom_type == 'Polygon' and q.area > .02]
def slab(X, piece, g, z0, z1, mat='deck', **m):
    for q in rings(g):
        if q.area > .02: X.prism(piece, mat, list(q.exterior.coords)[:-1], z0, z1, [list(h.coords)[:-1] for h in q.interiors], m)
def lamp(X, piece, f, a, b, under, long=1.5, across=False, wide=.14):
    """a strip lamp under a ceiling"""
    h, w = long / 2, wide / 2; q = (a - w, a + w, b - h, b + h) if across else (a - h, a + h, b - w, b + w); X.box(piece, 'lamp_body', f, *q, under - .075, under + .01); X.face(piece, 'lamp', [(*f.at(*c), under - .081) for c in ((q[0] + .015, q[2] + .015), (q[1] - .015, q[2] + .015), (q[1] - .015, q[3] - .015), (q[0] + .015, q[3] - .015))])
def rail(X, p, f, a, b, z, h=1.05, mat='galvanised', gap=2.4):
    """a guard rail of two bars on posts"""
    d = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(d / gap)); [X.bar(p, mat, (*f.at(*a), z + q), (*f.at(*b), z + q), .05, .05) for q in (h, h * .55)]
    for i in range(n + 1): t = min(max(i / n, .03 / d), 1 - .03 / d); u = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; X.box(p, mat, f, u[0] - .03, u[0] + .03, u[1] - .03, u[1] + .03, z - .02, z + h + .02)
def board(X, p, f, a, b, da, db, under, text, mat='sign_blue', high=.17):
    """a sign that hangs over a way, read by whoever goes along (da, db)"""
    w = high * .94 * len(text) + .35; z0, z1 = under - high * 1.6, under + .02; g = Frame(*f.at(a, b), *dirn(f, da, db)[:2]); X.box(p, mat, g, -.02, .02, -w / 2, w / 2, z0, z1); X.write(p, 'white', (*g.at(-.026, 0), (z0 + under) / 2), dirn(g, 0, 1), (0, 0, 1), high, text)
def plate(X, p, f, a, b, da, db, z, w, h, text, high, mat='sign_blue', ink='white', thick=.03):
    """a plate on a wall or a column at (a, b), looking to (da, db)"""
    g = Frame(*f.at(a, b), *dirn(f, da, db)[:2]); X.box(p, mat, g, -.015, thick, -w / 2, w / 2, z - h / 2, z + h / 2); text and X.write(p, ink, (*g.at(thick + PAINT, 0), z), dirn(g, 0, -1), (0, 0, 1), high, text)


class Tower:
    """a stair tower: u along the front, w from the front inwards; zs its floors.  Stairs u .2-2.9, lobby 3.05-6.1, two lifts behind u 6.1, the door to the deck at u 4.0-5.1 (side w 4.8).
    street = (height of the ground at its door in the front, number of the floor above it) or None"""
    def __init__(s, X, name, f, zs, street=None, top=2.75, wall='tiles', door='green', words='WAY OUT LIFTS', slab=.16, piece='cores', head='roof_heads', first=1, long=9.6, names=None):
        s.X, s.name, s.f, s.zs, s.street, s.top, s.wall, s.door, s.words, s.slab, s.piece, s.head, s.first, s.long = X, name, f, zs, street, top, wall, door, words, slab, piece, head, first, long; s.names = names or [str(first + k) for k in range(len(zs))]
        s.m = [max(4, round((b - a) / .165 / 2)) for a, b in zip(zs, zs[1:])]; s.land = 1.3 + .25 * (max(s.m) - 1); s.all = area(f, 0, long, 0, 4.8); s.hole = area(f, .17, 2.93, .36, s.land); s.exit = area(f, 3.36, 4.64, -.5, 3.32); s.drop = zs[street[1]] - street[0] if street else 0
    def holes(s, k):
        """what has to be cut out of floor k (0 = the lowest)"""
        H = [s.hole] if k else []
        if s.street and s.street[1] == k and s.drop > .3: H.append(s.exit)
        return H
    def build(s):
        X, f, zs, wall, P, R = s.X, s.f, s.zs, s.wall, s.piece, s.head; low = zs[0] - .14; top = zs[-1] + s.top; cut = zs[-1] + 1.0; B = lambda mat, u0, u1, w0, w1, z0, z1, p=P, **m: X.box(p, mat, f, u0, u1, w0, w1, z0, z1, m or None); ex = s.street; dn = min(low, ex[0] - .12) if ex else low; e0, e1 = 3.4, 4.6; L = s.long
        def tall(mat, u0, u1, w0, w1, z0=None): z0 = dn if z0 is None else z0; B(mat, u0, u1, w0, w1, z0, cut); B(mat, u0 + .004, u1 - .004, w0 + .004, w1 - .004, cut - .05, top, R)
        if ex: tall(wall, .2, e0, .20, .38); tall(wall, e1, L - .2, .20, .38); tall(wall, e0 - .02, e1 + .02, .21, .37, ex[0] + 2.1); ex[0] - .5 > low and B(wall, e0 - .02, e1 + .02, .21, .37, dn, ex[0] - .01)
        else: tall(wall, .2, L - .2, .20, .38)
        tall(wall, 0, .2, .20, 4.8); tall(wall, L - .2, L, .20, 4.8); tall(wall, .18, 4.0, 4.62, 4.8); tall(wall, 5.1, L - .18, 4.62, 4.8); tall(wall, 2.9, 3.05, .36, s.land); tall(wall, 6.1, 6.3, .36, 4.64); B('frame', -.05, L + .05, .15, 4.9, top - .02, top + .16, R)
        for k, z in enumerate(zs): B(wall, 3.98, 5.12, 4.63, 4.79, z + 2.08, min((zs[k + 1] if k + 1 < len(zs) else top + .02) - .02, top), R if k == len(zs) - 1 else P)
        if s.street and s.drop > .3:          # straight down from the lobby to the door in the front
            z = zs[ex[1]]; n = max(2, round(s.drop / .165)); r = s.drop / n
            for i in range(n - 1): w = 3.3 - .25 * i; t = z - r * (i + 1); B('step', 3.38, 4.62, w - .25, w + .02, ex[0] - .06, t); X.up(P, 'nosing', f, [(3.40, w - .245), (4.60, w - .245), (4.60, w - .20), (3.40, w - .20)], t)
            B('step', 3.27, 4.73, .12, 3.3 - .25 * (n - 1) + .02, ex[0] - .1, ex[0]); B(wall, 3.26, 3.38, .37, 3.34, ex[0] - .112, z + .95); B(wall, 4.62, 4.74, .37, 3.34, ex[0] - .112, z + .95)
        elif s.street and ex[0] > zs[ex[1]] + .01: B('step', 3.30, 4.70, .12, .75, zs[ex[1]] - .12, ex[0])
        for k in range(len(zs) - 1): s.flight(zs[k], zs[k + 1], s.m[k])
        z5 = zs[-1]; [X.bar(R, s.door, (*f.at(.2, s.land - .04), z5 + q), (*f.at(1.55, s.land - .04), z5 + q), .05, .05) for q in (.95, .5)]
        for k, z in enumerate(zs):
            last = k == len(zs) - 1; p = R if last else P; up = (top if last else zs[k + 1] - s.slab)
            for w in (.75, 2.75):
                B('lift_steel', 6.04, 6.12, w - .12, w + 1.42, z + .003, z + 2.25, p); B('lift_steel', 6.02, 6.06, w, w + .645, z + .01, z + 2.1, p); B('lift_steel', 6.02, 6.06, w + .655, w + 1.3, z + .01, z + 2.1, p); B('black', 6.03, 6.10, w + .35, w + .95, z + 2.30, z + 2.45, p); X.write(p, 'line_yellow', (*f.at(6.03 - PAINT, w + .65), z + 2.375), dirn(f, 0, 1), (0, 0, 1), .09, s.names[k])
            B('dark_steel', 6.05, 6.12, 2.32, 2.48, z + 1.0, z + 1.35, p); d = s.door
            B(d, 5.06, 5.11, 3.74, 4.64, z + .02, z + 2.03, p); B(d, 3.95, 4.02, 4.56, 4.85, z + .003, z + 2.09, p); B(d, 5.08, 5.15, 4.56, 4.85, z + .003, z + 2.09, p); B(d, 3.96, 5.14, 4.57, 4.84, z + 2.03, z + 2.10, p); B('galvanised', 5.02, 5.07, 3.82, 3.86, z + .9, z + 1.2, p)
            plate(X, p, f, 3.05, 1.8, 1, 0, z + 1.75, .6, .6, s.names[k], .40); lamp(X, p, f, 4.5, 2.2, up, 1.2, True); plate(X, p, f, 6.6, 4.80, 0, 1, z + 1.82, .155 * len(s.words) + .25, .40, s.words, .17, 'sign_green')
            half = z + (zs[k + 1] - z if not last else 0) + (.5 * (zs[min(k + 2, len(zs) - 1)] - zs[k + 1]) - .18 if k + 2 < len(zs) else (s.top - .02 if not last else -9)); half > z and lamp(X, p, f, 1.5, .9, half - .013, 1.2, True)
        if ex: z = ex[0]; d = s.door; B(d, e1 - .06, e1 - .01, .39, 1.45, z + .02, z + 2.03); B(d, e0 - .05, e0 + .02, .16, .42, z + .003, z + 2.12); B(d, e1 - .02, e1 + .05, .16, .42, z + .003, z + 2.12); B(d, e0 - .04, e1 + .04, .17, .41, z + 2.05, z + 2.13)
    def flight(s, z0, z1, m):
        """2 x m rises: from the landing by the lobby to the half landing at the front, and back"""
        X, f, p = s.X, s.f, s.piece; r = (z1 - z0) / (2 * m); wl = s.land; w1 = wl - .25 * (m - 1); h = z0 + r * m; B = lambda mat, u0, u1, w0, w1_, a, b: X.box(p, mat, f, u0, u1, w0, w1_, a, b)
        for i in range(m - 1): w = wl - .25 * i; t = z0 + r * (i + 1); B('step', .19, 1.50, w - .27, w, t - .22, t); X.up(p, 'nosing', f, [(.21, w - .05), (1.49, w - .05), (1.49, w - .005), (.21, w - .005)], t)
        B('step', .19, 2.91, .36, w1 + .02, h - .18, h)
        for i in range(m - 1): w = w1 + .25 * i; t = h + r * (i + 1); B('step', 1.62, 2.91, w, w + .27, t - .22, t); X.up(p, 'nosing', f, [(1.63, w + .005), (2.89, w + .005), (2.89, w + .05), (1.63, w + .05)], t)
        def bar(u, w0, a, w2, b, posts): [X.bar(p, s.door, (*f.at(u, w0), a + q), (*f.at(u, w2), b + q), .05, .05) for q in (.92, .50)]; [B(s.door, u - .02, u + .02, w - .02, w + .02, a + (b - a) * (w - w0) / (w2 - w0) - .08, a + (b - a) * (w - w0) / (w2 - w0) + .91) for w in posts]
        bar(1.53, wl - .06, z0 + r, w1, h, (wl - .1, w1 + .06)); bar(1.59, w1 + .04, h + r, wl - .06, z1, (w1 + .1, wl - .1))
    def ways(s):
        """the ways on foot from every floor to the street: [{core, deck, way, z}]"""
        out = []; f = s.f; wl = s.land; q = wl + .60
        for k, z in enumerate(s.zs):
            L = [(4.55, 6.6), (4.55, q), (2.2, q)]; e = s.street[1] if s.street else 0
            for j in range(k, e, -1): L += [(2.25, q - .3), (2.25, .86), (.85, .86), (.85, q), (2.25, q)]
            for j in range(k, e): L += [(.85, q - .3), (.85, .86), (2.25, .86), (2.25, q), (.85, q)]
            L += [(4.0, q), (4.0, 3.6), (4.0, .48)]; out.append(dict(core=s.name, deck=k + s.first, way=[[round(v, 3) for v in f.at(u, w)] for u, w in L], z=z))
        return out


class Bays:
    """rows of bays with their lines; places for cars"""
    def __init__(s, X, wide=2.4, deep=4.8): s.X, s.w, s.d, s.L, s.done = X, wide, deep, [], set()
    def row(s, piece, deck, f, nose, aisle, start, n, z, along='a', skip=(), blue=(), line='line'):
        """n bays from 'start' on, along a or b of frame f; their noses at 'nose', open at 'aisle'.  skip: numbers, or (from, to) in metres"""
        X = s.X; P = (lambda x, y: (x, y)) if along == 'a' else (lambda x, y: (y, x)); d = 1 if aisle > nose else -1; cut = [q for q in skip if isinstance(q, tuple)]; free = [i for i in range(n) if i not in skip and not any(u < start + (i + 1) * s.w - .05 and start + i * s.w + .05 < v for u, v in cut)]
        for i in range(n + 1):
            key = (piece, nose, round(start + i * s.w, 1), along)          # the line between two rows that meet is painted once
            if (i in free or i - 1 in free) and key not in s.done: s.done.add(key); X.line(piece, line, f, P(start + i * s.w, nose + d * .35), P(start + i * s.w, aisle), .10, z)
        for i in free:
            m = start + (i + .5) * s.w; E, N = f.at(*P(m, (nose + aisle) / 2)); s.L.append(dict(E=round(E, 2), N=round(N, 2), z=round(z, 2), heading=round(f.heading(*P(0, -d)), 1), deck=deck, blue=i in blue))
            if i in blue: X.up(piece, 'line_blue', f, [P(m - .5, aisle - d * 1.0), P(m + .5, aisle - d * 1.0), P(m + .5, aisle - d * 2.0), P(m - .5, aisle - d * 2.0)], z)
        return len(free)
    def hatch(s, piece, f, a0, a1, b0, b1, z, mat='line_yellow'):
        R = rect(a0, b0, a1, b1); w = b1 - b0; s.X.line(piece, mat, f, (a0, b0), (a0, b1), .1, z) if False else None
        for i in range(int((a1 - a0 + w) / .9) + 1):
            g = LineString([(a0 - w + i * .9 + .3, b0), (a0 + i * .9 + .3, b1)]).intersection(R)
            if g.length > .4: s.X.line(piece, mat, f, *g.coords, .10, z)


def way(P, r=5.2, d=.1):
    """a line through the corners P (E, N[, r]) whose corners are rounded, as points every d metres.  A corner may bring its own radius"""
    R = [p[2] if len(p) > 2 else r for p in P]; P = [np.array(p[:2], float) for p in P]; out = [P[0]]
    for i in range(1, len(P) - 1):
        u = (P[i - 1] - P[i]) / np.linalg.norm(P[i - 1] - P[i]); v = (P[i + 1] - P[i]) / np.linalg.norm(P[i + 1] - P[i]); w = math.acos(max(-1, min(1, u @ v)))
        if w > 3.13: out.append(P[i]); continue
        t = R[i] / math.tan(w / 2); a, b = P[i] + u * t, P[i] + v * t; c = P[i] + (u + v) / np.linalg.norm(u + v) * R[i] / math.sin(w / 2); a0 = math.atan2(*(a - c)[::-1]); a1 = math.atan2(*(b - c)[::-1]); s = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; n = max(2, int(abs(s) * R[i] / d)); out += [c + R[i] * np.array([math.cos(a0 + s * j / n), math.sin(a0 + s * j / n)]) for j in range(n + 1)]
    out.append(P[-1]); Q = np.array(out); s = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; keep = np.r_[True, np.diff(s) > 1e-6]; Q, s = Q[keep], s[keep]; t = np.arange(0, s[-1], d); return np.c_[np.interp(t, s, Q[:, 0]), np.interp(t, s, Q[:, 1])]
