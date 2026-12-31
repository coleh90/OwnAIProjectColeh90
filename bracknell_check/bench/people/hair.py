"""Hair (job 42): a round form over the skull, combed: fine ridges run from the crown down, so that it shines and falls like hair and not like a helmet."""
import numpy as np
from kit import *
RND = Noise(7)
def comb(P, crown, turn=0., curl=0.):
    """the number of the strand a point belongs to (as an angle round the crown), and how far down it lies"""
    q = P - crown; a = np.arctan2(q[:, 1], q[:, 0]); d = np.linalg.norm(q, axis=1); return a + turn * d + curl * RND(P, .05), d
def strands(P, crown, turn=0., curl=0., seed=0):
    """-1 .. 1: valleys and ridges of the combed hair, coarse locks with fine ones on them"""
    a, d = comb(P, crown, turn, curl); r = np.maximum(np.hypot(P[:, 1] - crown[1], P[:, 0] - crown[0]), .02); q = np.c_[np.cos(a), np.sin(a), d * 1.6]; s = lambda n, w: RND(np.c_[q[:, :2] * n, d * w] + 3.3 * seed + n, 1.); return .55 * s(5.5, 5.) + .45 * s(12., 7.) + .30 * s(30., 9.)
EDGE = dict(          # the hair's edge seen from the side: x (forward), z (up), from the forehead down before the ear, round it and down to the nape
 man=[(.060, .083), (.045, .080), (.030, .068), (.014, .062), (-.004, .044), (-.016, .022), (-.020, -.004), (-.032, -.006), (-.036, .018), (-.044, .042), (-.060, .050), (-.076, .036), (-.082, .008), (-.084, -.022), (-.092, -.050), (-.110, -.066), (-.20, -.070)],
 woman=[(.060, .083), (.044, .081), (.026, .070), (.008, .060), (-.008, .040), (-.020, .014), (-.034, .012), (-.044, .040), (-.060, .048), (-.076, .034), (-.084, .000), (-.092, -.036), (-.110, -.058), (-.20, -.064)],
 thin=[(-.004, .150), (.008, .128), (.024, .100), (.016, .080), (.006, .060), (-.012, .030), (-.020, .000), (-.032, -.004), (-.036, .018), (-.044, .042), (-.060, .050), (-.076, .036), (-.082, .008), (-.084, -.022), (-.092, -.050), (-.110, -.066), (-.20, -.070)],
 crown=[(-.150, .098), (-.110, .088), (-.070, .080), (-.036, .066), (-.020, .040), (-.020, .008), (-.032, .002), (-.036, .018), (-.044, .042), (-.060, .050), (-.076, .036), (-.082, .008), (-.084, -.022), (-.092, -.050), (-.110, -.066), (-.20, -.070)])
def line(k, P):
    """how far a point of the skull lies inside the hair's edge, in metres (below 0 = bare skin)"""
    kind = k['hair'][0]; E = EDGE[dict(receding='thin', fringe='crown').get(kind, 'woman' if k['sex'] == 'f' else 'man')]; import shapely
    Q = np.array(E + [(-.25, -.07), (-.25, .25), (.12, .25), (.12, E[0][1])] if kind != 'fringe' else E + [(-.25, -.07), (-.25, .102)], float); poly = shapely.Polygon(Q); f = np.where(np.abs(P[:, 1]) < .040, .009 * (1 - (P[:, 1] / .040) ** 2), 0.) * (P[:, 2] > .06); q = shapely.points(P[:, 0] - (0 if kind != 'receding' else .018 * np.exp(-(P[:, 1] / .016) ** 2)), P[:, 2] + .5 * f * 0 + .0022 * RND(P, .010) + .0015 * RND(P, .004)); d = shapely.distance(poly.boundary, q); return np.where(shapely.contains(poly, q), d, -d)
def make(k, Bh, bald, scale=1., h=.0020):
    """k: person; Bh: the head's Field (its own frame) -> (Field or None, crown)"""
    kind = k['hair'][0]; fem = k['sex'] == 'f'; g = lambda n: 0.; crown = np.array([-.085, .012 if kind in ('short', 'receding') else 0., .150]); W = 1 + .05 * k['face'].get('wide', 0) - .02 * k['face'].get('narrow', 0)
    if kind in ('crop', 'fringe', 'receding', 'short'):
        thick = dict(crop=.0050, fringe=.0065, receding=.0095, short=.0150)[kind]; B = Field((-.185, -.105, -.10), (.075, .105, .175), h)
        def shell(P): d = bald.at(P); e = line(k, P); t = np.clip((e - .0035) / .026, -.12, 1); t = np.sign(t) * np.abs(t) ** .85; up = step(P[:, 2], .02, .11); th = thick * (.45 + .55 * up if kind != 'crop' else .8 + .2 * up); return d - th * t + .003 * (e < 0)
        B.do(shell, None, None, lambda a, b: b)
        if kind == 'short':          # the front is brushed up and to the side
            B.egg((.026, -.012, .108), (.034, .050, .018), .014); B.egg((-.02, .0, .137), (.06, .055, .018), .02)
        if kind == 'receding': B.egg((-.055, 0, .124), (.060, .058, .018), .03)
        B.push((lambda P: .0011 * np.clip(RND(P, .0055) + .7 * RND(P + 5, .003), -2, 2)) if kind == 'crop' else (lambda P: dict(short=.0030, receding=.0022, fringe=.0020)[kind] * strands(P, crown + ([.03, .02, 0] if kind == 'short' else 0), 5. if kind == 'short' else 2., .25, sum(map(ord, k['name'])))), near=.02); return B, crown
    long_ = dict(bob=-.095, long=-.215, tail=-.02, bun=-.02)[kind]; B = Field((-.215, -.135, long_ - .06), (.085, .135, .185), h)
    def cap(P):
        d = bald.at(P); e = line(k, P); t = np.clip((e - dict(long=0., bob=.004).get(kind, .005)) / dict(long=.016, bob=.036).get(kind, .034), -.12, 1); t = np.sign(t) * np.abs(t) ** dict(long=.55, bob=.75).get(kind, .9); th = dict(bob=.021, long=.017, tail=.0125, bun=.0125)[kind]; th = th * (1 - (.40 if kind in ('bob', 'long') else .15) * step(P[:, 2], .115, .165)); return d - th * t + .004 * (e < 0)
    B.do(cap, None, None, lambda a, b: b)
    if kind in ('bob', 'long'):
        w = .078 * W + (.016 if kind == 'bob' else .014)
        for s in (1, -1):          # what falls at the sides, past the face, and behind
            P0 = [(-.012, s * (w - .012), .070), (-.014, s * (w + .004), .020), (-.018, s * (w + .006), -.040), (-.012 if kind == 'bob' else -.030, s * (w - (.020 if kind == 'bob' else .004)), long_ - .012)]
            for a, b, r in zip(P0, P0[1:], (.017, .019, .020)): B.rod(a, b, r, r + .001, .016, .55, (0, 1, 0))
            Q0 = [(-.075, s * (w - .004), .060), (-.080, s * (w + .002), .0), (-.085, s * w, -.060), (-.085, s * (w - .012), long_ - .012)]
            for a, b, r in zip(Q0, Q0[1:], (.034, .036, .034)): B.rod(a, b, r, r, .03, .55, (0, 1, 0))
        B.rod((-.135, 0, .03), (-.128 if kind == 'long' else -.118, 0, long_ + .03), .060, .050, .04, .62, (1, 0, 0)); B.do(lambda P: long_ + .010 * RND(P * [1, 1, 0], .03) - P[:, 2], None, None, 'both', .006)
        if k['name'] == 'woman_25' or kind == 'long':          # a fringe over the forehead
            B.do(lambda P: np.maximum(np.maximum(np.abs(Bh.at(P) - .0040) - (.0030 + .17 * np.clip(P[:, 2] - .052, 0, .055)), (.0480 + .0030 * RND(P * [0, 1, 0], .007) + .0025 * RND(P * [0, 1, 0], .003) + .20 * np.maximum(np.abs(P[:, 1]) - .040, 0)) - P[:, 2]), np.maximum(np.abs(P[:, 1]) - .074, -.020 - P[:, 0])), (-.03, -.09, .03), (.09, .09, .12), 'join', .010)
        inner = (lambda P: Bh.at(P) + .0015) if kind == 'long' else (lambda P: np.maximum(Bh.at(P) + .0015, P[:, 2] - .052)); B.do(inner, None, None, 'cut', .001)
        B.do(lambda P: np.maximum(np.abs(P[:, 1]) - (.058 * W + .10 * np.maximum(P[:, 0] - .0, 0) * 0), np.maximum(-.004 - P[:, 0], P[:, 2] - .046)), None, None, 'cut', .008)          # the face stays free
    if kind == 'tail': B.egg((-.150, 0, .062), (.020, .022, .022), .008); [B.rod(a, b, ra, rb, .012) for a, b, ra, rb in (((-.155, 0, .060), (-.185, 0, .035), .015, .024), ((-.185, 0, .035), (-.190, .004, -.040), .024, .022), ((-.190, .004, -.040), (-.178, .008, -.075), .022, .007))]
    if kind == 'bun': B.egg((-.150, 0, .098), (.034, .040, .036), .010); B.push(lambda P: .0030 * np.sin(16 * np.arctan2(P[:, 1], P[:, 2] - .098) + 70 * (P[:, 0] + .15)) * step(-P[:, 0], .125, .145), (-.21, -.06, .04), (-.11, .06, .15))
    if kind in ('tail', 'bun'): B.push(lambda P: -.0022 * np.exp(-((P[:, 1] - .012 - .004 * RND(P * [1, 0, 0], .03)) / .0020) ** 2) * step(P[:, 0], -.09, -.05) * (P[:, 2] > .06))          # the parting
    c = np.array([-.150, 0, .070]) if kind in ('tail', 'bun') else np.array([-.055, .010, .152]); st = (lambda P: strands(P, c, 0., .15, 3)) if kind in ('bob', 'long') else (lambda P: strands(P, c, 0., .05, 5)); B.push(lambda P: dict(bob=.0036, long=.0034, tail=.0027, bun=.0026)[kind] * st(P), near=.025); return B, c
