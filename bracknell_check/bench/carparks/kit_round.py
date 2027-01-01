"""Stair towers with a round end, as The Avenue car park has two (job 50): two flights a storey, the half landing in the half circle, open behind slats.     Claude, 1 January 2027, for Project Bracknell.
Only the inside is made here; slats, bands and the roof's rim are in avenue/make_avenue_outside.py.
Frame f: its zero is the middle of the half circle, a goes outwards to the round end, b to the right of it.  v is b, but positive on the side of the decks."""
import math
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
from kit import PAINT, STUFF
from kit_parts import area, lamp, plate, slab
STUFF.setdefault('grille', ((128, 131, 133), .45, 'guard rails in the round stair towers: upright thin bars of galvanised steel.  The pieces are thin closed sheets: make them see-through with a mask, solid where (u modulo 0.10 m) is below 0.018 m; u and v are in metres'))
GO, FIRST, IN, WALL, FACE = .28, .10, 2.46, 2.62, 2.80          # depth of a step; where the landing begins (a = -FIRST); the floors reach to IN; the wall by the decks has its outer face at WALL, the closed white part of the outer side at FACE


def strip(X, piece, mat, P, thick, z0, z1, u0=0.0):
    """an upright closed sheet along the line P [(E, N)]; z0, z1 numbers or functions of the metres along it; u runs along it in metres, v is the height"""
    P = np.asarray(P, float); P = P[np.r_[True, np.hypot(*np.diff(P, axis=0).T) > 1e-3]]; d = np.diff(P, axis=0); L = np.hypot(*d.T); d = d / L[:, None]; s = np.r_[0, np.cumsum(L)]; n = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]]); n = np.c_[-n[:, 1], n[:, 0]] / np.linalg.norm(n, axis=1)[:, None]; h = lambda z, q: z(q) if callable(z) else z
    for i in range(1, len(P) - 1): n[i] /= max(.5, n[i] @ np.array([-d[i][1], d[i][0]]))
    A, B = P + n * thick / 2, P - n * thick / 2; lo, hi = [h(z0, q) for q in s], [h(z1, q) for q in s]; f = lambda *q: X.add(piece, mat, [w[0] for w in q], [(0, 1, 2, 3)], [w[1] for w in q]); v = lambda Q, i, z: ((*Q[i], z), (u0 + s[i], z % 100.0))
    for i in range(len(P) - 1): j = i + 1; f(v(B, i, lo[i]), v(B, j, lo[j]), v(B, j, hi[j]), v(B, i, hi[i])); f(v(A, j, lo[j]), v(A, i, lo[i]), v(A, i, hi[i]), v(A, j, hi[j])); f(v(B, i, hi[i]), v(B, j, hi[j]), v(A, j, hi[j]), v(A, i, hi[i])); f(v(B, j, lo[j]), v(B, i, lo[i]), v(A, i, lo[i]), v(A, j, lo[j]))
    m = len(P) - 1; f(v(A, 0, lo[0]), v(B, 0, lo[0]), v(B, 0, hi[0]), v(A, 0, hi[0])); f(v(B, m, lo[m]), v(A, m, lo[m]), v(A, m, hi[m]), v(B, m, hi[m]))


class RoundStair:
    """zs: its floors; side: +1 if the decks lie at b > 0, else -1; L: from the middle of the half circle back to its flat end; closed: as far as the closed white part of the outer side reaches (a from -L to -closed); door: the door to the decks, a from .. to, in the wall at v = WALL; base: how low its walls go; top: the underside of its roof"""
    def __init__(s, X, name, f, zs, side, L=7.05, closed=5.45, door=(-6.55, -5.45), base=67.8, top=86.98, names=None, slab=.18, piece='cores', head='roof_heads', wall='wall_white', colour='green'):
        s.X, s.name, s.f, s.zs, s.side, s.L, s.closed, s.door, s.base, s.top, s.names, s.slab, s.piece, s.head, s.wall, s.colour = X, name, f, zs, side, L, closed, door, base, top, names, slab, piece, head, wall, colour
        s.m = [round((b - a) / .17 / 2) for a, b in zip(zs, zs[1:])]; s.foot = [FIRST + GO * (m - 1) for m in s.m]; s.all = s.shape(WALL, -L, FACE)
    def disc(s, r, n=8): return Point(*s.f.at(0, 0)).buffer(r, n)
    def box2(s, a0, a1, v0, v1): return area(s.f, a0, a1, *sorted((s.side * v0, s.side * v1)))
    def shape(s, r, back, outer=None): return unary_union([s.disc(r).intersection(s.box2(0, 9, -9, 9)), s.box2(back, .001, -(outer or r), r)])
    def arc(s, r, n=14, a0=-FIRST): return [s.f.at(a0, -s.side * r)] + [s.f.at(r * math.sin(math.pi * i / n), -s.side * r * math.cos(math.pi * i / n)) for i in range(n + 1)] + [s.f.at(a0, s.side * r)]
    def build(s):
        X, f, zs, P, R, w, c = s.X, s.f, s.zs, s.piece, s.head, s.wall, s.colour; n = len(zs); B = lambda mat, a0, a1, v0, v1, z0, z1, p=P, **m: X.box(p, mat, f, a0, a1, s.side * v0, s.side * v1, z0, z1, m or None); cut = zs[-1] + 1.0; L = s.L; d0, d1 = s.door
        def tall(a0, a1, v0, v1, z0=None): B(w, a0, a1, v0, v1, s.base if z0 is None else z0, cut); B(w, a0 + .004, a1 - .004, min(v0, v1) + .004, max(v0, v1) - .004, cut - .05, s.top + .03, R)
        tall(-L, -L + .18, -FACE, WALL); tall(-L + .17, d0, WALL - .18, WALL - .002); tall(d1, 0, WALL - .18, WALL - .002); tall(-L + .17, -s.closed, -FACE + .002, -IN + .02)
        slab(X, R, s.shape(WALL + .02, -L - .02, FACE + .02), s.top, s.top + .20, 'frame')
        for k, z in enumerate(zs):
            last = k == n - 1; p = R if last else P; up = s.top if last else zs[k + 1] - s.slab; back = s.foot[min(k, n - 2)] if k == 0 else s.foot[k - 1]
            g = s.shape(IN, -L + .1) if k == 0 else s.box2(-L + .1, -back, -IN, IN + .02)          # the lowest floor goes on under the stairs
            slab(X, P, g, z - s.slab, z, 'step', bottom='ceiling', side='frame'); B('step', d0 - .03, d1 + .03, IN + .01, WALL - .022, z - s.slab + .012, z, P)
            B(w, d0 - .02, d1 + .02, WALL - .17, WALL - .012, z + 2.08, min((zs[k + 1] if not last else s.top + .02) - .02, s.top), p)
            B(c, d1 - .04, d1 + .01, WALL - 1.06, WALL - .16, z + .02, z + 2.03, p); B(c, d0 - .05, d0 + .02, WALL - .24, WALL + .05, z + .003, z + 2.09, p); B(c, d1 - .02, d1 + .05, WALL - .24, WALL + .05, z + .003, z + 2.09, p); B(c, d0 - .04, d1 + .04, WALL - .23, WALL + .04, z + 2.03, z + 2.10, p); B('galvanised', d1 - .08, d1 - .03, WALL - .98, WALL - .94, z + .9, z + 1.2, p)
            plate(X, p, f, d1 + .75, s.side * (WALL - .18), 0, -s.side, z + 1.65, .5, .5, s.names[k], .26 if len(s.names[k]) > 1 else .34); lamp(X, p, f, -4.6, 0, up, 1.3, True)
            e0, e1 = -s.closed - .02, (-back - .03 if k else 0.0); s.guard(p, [f.at(e0, -s.side * (IN - .07)), f.at(e1, -s.side * (IN - .07))] if k else [f.at(e0, -s.side * (IN - .07)), *s.arc(IN - .07, a0=0.0)[1:]], z)          # a guard rail where the floor ends behind the slats
            if k: q = [(-back - .06, .32), (-back - .06, WALL - .2)]; last and s.guard(p, [f.at(a, s.side * v) for a, v in q], z)          # the highest floor: no stairs go on
            if k: s.guard(p, [f.at(-back - .06, -s.side * .28), f.at(-back - .06, s.side * .30)], z)
        for k in range(n - 1): s.flights(k)
    def guard(s, p, L, z, h=1.10): L = np.asarray(L, float); X = s.X; strip(X, p, 'grille', L, .012, z + .10, z + h - .04); strip(X, p, 'galvanised', L, .05, z + h - .05, z + h); strip(X, p, 'galvanised', L, .03, z + .06, z + .11)
    def flights(s, k):
        X, f, p = s.X, s.f, s.piece; z0, z1, m = s.zs[k], s.zs[k + 1], s.m[k]; r = (z1 - z0) / (2 * m); h = z0 + r * m; foot = s.foot[k]; B = lambda mat, a0, a1, v0, v1, lo, hi: X.box(p, mat, f, a0, a1, s.side * v0, s.side * v1, lo, hi); N = lambda a0, a1, v0, v1, z: X.up(p, 'nosing', f, [(a0, s.side * v0), (a1, s.side * v0), (a1, s.side * v1), (a0, s.side * v1)], z)
        slab(X, p, s.shape(IN, -FIRST), h - .28, h, 'step', bottom='ceiling', side='frame'); s.guard(p, s.arc(IN - .07), h); lamp(X, p, f, 1.1, 0, h - .28, 1.3, True)
        for i in range(m - 1):
            a = -foot + GO * i; t = z0 + r * (i + 1); B('step', a, a + GO + .02, .30, IN - .03, t - .22, t); N(a + .005, a + .05, .32, IN - .05, t)          # up along the wall by the decks
            a = -FIRST - GO * i; t = h + r * (i + 1); B('step', a - GO - .02, a, -IN + .03, -.30, t - .22, t); N(a - .05, a - .005, -IN + .05, -.32, t)          # and back behind the slats
        for v, a0, lo, a1, hi in ((.27, -foot + .05, z0 + r, -FIRST, h), (-.27, -FIRST - .05, h + r, -foot, z1), (-IN + .07, -FIRST - .05, h + r, -foot, z1)):
            for q, t in ((1.0, .05), (.72, .03), (.44, .03)): X.bar(p, 'galvanised', (*f.at(a0, s.side * v), lo + q), (*f.at(a1, s.side * v), hi + q), t, t)
            for e in (.06, .5, .94): a = a0 + (a1 - a0) * e; t = lo + (hi - lo) * e; B('galvanised', a - .02, a + .02, v - .02, v + .02, t - .12, t + .99)
    def ways(s, out):
        """the ways on foot from every floor to the street; out: where one goes after the lowest floor's door to the decks [(E, N)]"""
        R = []; m = (s.door[0] + s.door[1]) / 2; at = lambda a, v: s.f.at(a, s.side * v)
        for k, z in enumerate(s.zs):
            L = [at(m, WALL + 1.9), at(m, 1.0), at(-4.6, 1.0)]
            for j in range(k, 0, -1): q = -s.foot[j - 1] - .62; L += [at(q, 1.36), at(q, -1.36), at(.95, -1.36), at(.95, 1.36), at(-s.foot[j - 1] - .62, 1.36)]
            L += [at(-4.6, 1.0), at(m, 1.0), at(m, WALL + .9)] + [tuple(p) for p in out]; R.append(dict(core=s.name, deck=k, way=[[round(float(v), 3) for v in p] for p in L], z=round(z, 3)))
        return R
