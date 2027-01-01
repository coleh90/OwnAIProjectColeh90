"""Stair towers that stand outside a car park's block (jobs 43 to 45).     Claude, 1 January 2027, for Project Bracknell.
Like Tower in kit_parts.py, whose stairs it uses, but the size comes from outside (the laser saw the real ones): any length and depth, with or without lifts, the door to the deck where it has to be, and the whole tower mirrored if its lifts belong on the other side."""
import numpy as np
from kit import Frame, PAINT, Shape
from kit_parts import Tower, area, dirn, lamp, plate, slab


def parapet(X, p, f, a0, a1, b0, b1, z, top, mat='brick', thick=.20, out=.06, sides='abAB', coping='coping'):
    """a low wall round a flat roof: its foot at z, its coping's top at 'top'; out: so far outside a0..b1; sides: a = at a0, A = at a1, b = at b0, B = at b1"""
    a0, a1, b0, b1 = a0 - out, a1 + out, b0 - out, b1 + out; u0, u1 = a0 + (thick - .03 if 'a' in sides else 0), a1 - (thick - .03 if 'A' in sides else 0)
    for k, q in (('a', (a0, a0 + thick, b0, b1)), ('A', (a1 - thick, a1, b0, b1)), ('b', (u0, u1, b0, b0 + thick)), ('B', (u0, u1, b1 - thick, b1))):
        if k in sides: d = .004 if k in 'bB' else 0.0; X.box(p, mat, f, *q, z, top - .05 - d); X.box(p, coping, f, q[0] - .04, q[1] + .04, q[2] - .04 + d, q[3] + .04 - d, top - .07, top - d)


class Mirror(Shape):
    """Collects what is built along frame f and turns left into right (u becomes long - u) when it goes into another Shape.  Letters stay readable"""
    def __init__(s, X, f, long): super().__init__((X.o[0], X.o[1])); s.X, s.f, s.L, s.texts = X, f, long, []
    def write(s, piece, mat, at, right, up, high, text, **k): s.texts.append((piece, mat, at, right, up, high, text, k))
    def turn(s, p): p = np.array(p, float); c = np.array([s.f.c, s.f.s]); u = (p[..., :2] - (s.f.E, s.f.N)) @ c; p[..., :2] += (s.L - 2 * u)[..., None] * c; return p
    def done(s):
        for p, q in s.P.items():
            for m, d in q.items(): s.X.add(p, m, s.turn(np.array(d['v']) + s.o), [t[::-1] for t in d['f']], d['uv'])
        for p, m, at, r, up, h, t, k in s.texts: r = np.array(r, float); c = np.array([s.f.c, s.f.s, 0.0]); r = r - 2 * (r @ c) * c; s.X.write(p, m, s.turn(np.array(at, float)[None])[0], -r, up, h, t, **k)


class Stair(Tower):
    """u along the front, w from the front inwards; the front's outer face at w .20, the deck side's at w = deep.  Stairs u .2-2.9, lobby from 3.05 on, lifts (if any) behind u 6.1.
    zs: its floors.  deck: the door to the deck, from u to u.  front: (height of the ground before it, u, u) a door to the street on the lowest floor, or None; if the ground lies more than 0.3 m lower, steps go down to it from the lobby.  reach: its floors go on to this w (the edge of the deck).  notch: (u, w) from u on its front stands further in, at w; lift_w: where the lifts begin; head_wall: another material for the walls from 1 m over the highest floor on; blind: floors without a door to a deck; street: the floor whose door in the front leads to the street, if it isn't the lowest"""
    def __init__(s, X, name, f, zs, long, deep, deck=(4.0, 5.1), front=None, lifts=True, reach=None, base=None, sign=6.6, top=3.0, wall='brick', door='green', words='WAY OUT', slab=.16, piece='cores', head='roof_heads', first=0, names=None, mirror=False, notch=None, lift_w=(.75, 2.75), blind=(), street=0, head_wall=None):
        s.X, s.name, s.f, s.zs, s.L, s.deep, s.deck, s.front, s.lifts, s.reach, s.sign, s.top, s.wall, s.door, s.words, s.slab, s.piece, s.head, s.first, s.mirror, s.notch, s.lw, s.blind, s.street, s.head_wall = X, name, f, zs, long, deep, deck, front, lifts, reach or deep, sign, top, wall, door, words, slab, piece, head, first, mirror, notch, lift_w, blind, street, head_wall or wall
        s.drop = zs[0] - front[0] if front and not street and zs[0] - front[0] > .3 else 0.0; s.down = max(2, int(np.ceil(s.drop / .175 - .01))); s.foot = 1.35 + .25 * (s.down - 1)
        s.names = names or [str(first + k) for k in range(len(zs))]; s.base = base if base is not None else zs[0] - .3; s.m = [max(4, round((b - a) / .168 / 2)) for a, b in zip(zs, zs[1:])]; s.land = 1.3 + .25 * (max(s.m) - 1)
    def build(s):
        X0 = s.X; s.X = X = Mirror(X0, s.f, s.L) if s.mirror else X0; f, zs, wall, P, R, L, dp, d = s.f, s.zs, s.wall, s.piece, s.head, s.L, s.deep, s.door; top = zs[-1] + s.top; cut = zs[-1] + 1.0; d0, d1 = s.deck; n = len(zs)
        B = lambda mat, u0, u1, w0, w1, z0, z1, p=P, **m: X.box(p, mat, f, u0, u1, w0, w1, z0, z1, m or None)
        def tall(u0, u1, w0, w1, z0=None, mat=wall): z0 = s.base if z0 is None else z0; B(mat, u0, u1, w0, w1, z0, cut); q = s.head_wall if mat == wall else mat; e = .004 if q == mat else .0155; B(q, u0 + e, u1 - e, w0 + e, w1 - e, cut - .05, top, R)
        if s.front:          # the front, with a door to the street
            g, e0, e1 = s.front; zf = zs[s.street]; z = g if s.drop else max(g, zf); tall(.2, e0, .20, .38); tall(e1, L - .2, .20, .38); tall(e0 - .02, e1 + .02, .21, .37, z + 2.1); B(wall, e0 - .02, e1 + .02, .21, .37, s.base, min(g, zf) - .01)
            B(d, e1 - .06, e1 - .01, .39, 1.38, z + .02, z + 2.03); B(d, e0 - .05, e0 + .02, .16, .42, g + .003, z + 2.12); B(d, e1 - .02, e1 + .05, .16, .42, g + .003, z + 2.12); B(d, e0 - .04, e1 + .04, .17, .41, z + 2.05, z + 2.13); B('step', e0 - .25, e1 + .25, -.95, .205, g - .5, g)
        elif s.notch: u, w = s.notch; tall(.2, u, .20, .38); tall(u - .18, u - .002, .37, w + .18); tall(u - .01, L - .2, w, w + .18)
        else: tall(.2, L - .2, .20, .38)
        tall(0, .2, .20, dp); tall(L - .2, L, s.notch[1] if s.notch else .20, dp); tall(.18, d0, dp - .18, dp); tall(d1, L - .18, dp - .18, dp); tall(2.9, 3.05, .36, s.land); s.lifts and tall(6.1, 6.3, s.notch[1] + .16 if s.notch else .36, dp - .16); roof = area(f, -.05, L + .05, .15, dp + .10); roof = roof.difference(area(f, s.notch[0] + .05, L + 9, -9, s.notch[1] - .05)) if s.notch else roof; slab(X, R, roof, top - .02, top + .16, 'frame')
        for k, z in enumerate(zs):
            last = k == n - 1; p = R if last else P; up = top if last else zs[k + 1] - s.slab; g = area(f, .1, L - .1, .30, dp - .1)
            if s.notch: g = g.difference(area(f, s.notch[0] - .1, L + 9, -9, s.notch[1] + .1))
            if k: g = g.difference(area(f, .17, 2.93, .36, s.land))
            elif s.drop: g = g.difference(area(f, s.front[1] - .11, s.front[2] + .11, .2, s.foot))
            slab(X, P, g, z - s.slab, z, 'step', bottom='ceiling'); s.reach > dp and slab(X, P, area(f, .03, L - .03, dp - .105, s.reach), z - s.slab - .002, z - .002, 'step', bottom='ceiling')
            B(s.head_wall if last else wall, d0 - .02, d1 + .02, dp - .17, dp - .01, z + 2.08, min((zs[k + 1] if not last else top + .02) - .02, top), p)          # over the door to the deck
            if k in s.blind: B(wall, d0 - .02, d1 + .02, dp - .17, dp - .01, s.base if k == 0 else z - .1, z + 2.10, p)
            else: B(d, d1 - .04, d1 + .01, dp - 1.06, dp - .16, z + .02, z + 2.03, p); B(d, d0 - .05, d0 + .02, dp - .24, dp + .05, z + .003, z + 2.09, p); B(d, d1 - .02, d1 + .05, dp - .24, dp + .05, z + .003, z + 2.09, p); B(d, d0 - .04, d1 + .04, dp - .23, dp + .04, z + 2.03, z + 2.10, p); B('galvanised', d1 - .08, d1 - .03, dp - .98, dp - .94, z + .9, z + 1.2, p)
            plate(X, p, f, 3.05, 1.8, 1, 0, z + 1.75, .6, .6, s.names[k], .40 if len(s.names[k]) < 2 else .30); lamp(X, p, f, min(4.5, (3.05 + L) / 2), 2.2, up, 1.2, True); s.words and k not in s.blind and plate(X, p, f, s.sign, dp, 0, 1, z + 1.82, .155 * len(s.words) + .25, .40, s.words, .17, 'sign_green')
            if s.lifts:
                for w in s.lw: B('lift_steel', 6.04, 6.12, w - .12, w + 1.42, z + .003, z + 2.25, p); B('lift_steel', 6.02, 6.06, w, w + .645, z + .01, z + 2.1, p); B('lift_steel', 6.02, 6.06, w + .655, w + 1.3, z + .01, z + 2.1, p); B('black', 6.03, 6.10, w + .35, w + .95, z + 2.30, z + 2.45, p); X.write(p, 'line_yellow', (*f.at(6.03 - PAINT, w + .65), z + 2.375), dirn(f, 0, 1), (0, 0, 1), .09, s.names[k])
                B('dark_steel', 6.05, 6.12, s.lw[1] - .43, s.lw[1] - .27, z + 1.0, z + 1.35, p)
            half = (z + zs[k + 2] - zs[k + 1] + (zs[k + 1] - zs[k]) * .5 - .18 if k + 2 < n else zs[k + 1] + s.top - .02 if k + 1 < n else 0)          # the ceiling over this half landing
            half > z and lamp(X, p, f, 1.5, .9, half - .013, 1.2, True)
        if s.drop:          # the street lies well below the lowest floor: steps go down from the lobby to the door
            g, e0, e1 = s.front; r = s.drop / s.down; u0, u1 = e0 - .07, e1 + .07; B('step', u0, u1, .15, 1.37, g - .12, g); [B(wall, a, b, .37, s.foot, s.base, zs[0] + .95) for a, b in ((u0 - .10, u0 + .02), (u1 - .02, u1 + .10))]
            for i in range(1, s.down): w = s.foot - .25 * (s.down - i); t = g + r * i; B('step', u0, u1, w, s.foot + .02 if i == s.down - 1 else w + .27, g - .12, t); X.up(P, 'nosing', f, [(u0 + .03, w + .005), (u1 - .03, w + .005), (u1 - .03, w + .05), (u0 + .03, w + .05)], t)
        for k in range(n - 1): s.flight(zs[k], zs[k + 1], s.m[k])
        z5 = zs[-1]; [X.bar(R, d, (*f.at(.2, s.land - .04), z5 + q), (*f.at(1.55, s.land - .04), z5 + q), .05, .05) for q in (.95, .5)]
        if s.mirror: X.done()
        s.X = X0
    def at(s, u, w): return s.f.at(s.L - u if s.mirror else u, w)
    def ways(s, out=()):
        """the ways on foot from every floor to the street; out: where one goes after the lowest floor's door to the deck, if there is none in the front [(u, w)]"""
        R = []; q = max(s.land + .60, s.foot + .45 if s.drop else 0.0); m = (s.deck[0] + s.deck[1]) / 2
        for k, z in enumerate(s.zs):
            if k in s.blind: continue
            L = [(m, s.deep + (1.9 if s.front else 3.9)), (m, q), (2.2, q)]
            for j in range(k, s.street, -1): L += [(2.25, q - .3), (2.25, .86), (.85, .86), (.85, q), (2.25, q)]
            for j in range(k, s.street): L += [(.85, q - .3), (.85, .86), (2.25, .86), (2.25, q), (.85, q)]
            if s.front: e = (s.front[1] + s.front[2]) / 2; L += [(e, q), (e, -.6)]
            else: L += [(m, q), *out]
            R.append(dict(core=s.name, deck=k + s.first, way=[[round(v, 3) for v in s.at(u, w)] for u, w in L], z=round(z, 3)))
        return R
