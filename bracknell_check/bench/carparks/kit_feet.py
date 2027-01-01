"""Feet for a car park: a wall under the edge of its lowest floors, down into the ground, so that nobody looks in under it from the street (kit_under.py tests that).     Claude, 1 January 2027, for Project Bracknell.
The ground of the game has to lie lower inside the outline than outside.  Between the pavement and the lowest floor a slit would open, or a deep step where the ground slopes."""
import gzip
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
from kit_round import strip
def feet(X, ring, ground, mat, hide=('arms_down', 'closed', 'blinds', 'slats', 'hedge'), deep=1.4, step=1.5, thick=.16, piece='feet'):
    """ring: [(E, N)], the line it stands on, a little inside the building's edge.  ground: the survey's ground (csv.gz: E, N, height).  Its top lies 8 cm under the floor there, inside the slab; where no floor is near, 3 cm under the ground outside."""
    P = Polygon(ring).buffer(0); C = np.array(P.exterior.coords); C = C if P.exterior.is_ccw else C[::-1]; G = np.loadtxt(gzip.open(ground, 'rt'), delimiter=',', skiprows=1); G = G[~contains_xy(P.buffer(.5), G[:, 0], G[:, 1])]
    T = np.concatenate([np.array(d['v'], float)[np.array(d['f'], int)] for p, q in X.P.items() if p not in hide for d in q.values()]) + np.array([X.o[0], X.o[1], 0.0]); n2 = (T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]); T = T[n2 > 1e-6]; n2 = n2[n2 > 1e-6]          # what looks up
    def floors(E, N):
        """the heights of all floors at this place"""
        a, b, c = T[:, 0], T[:, 1], T[:, 2]; u = ((b[:, 0] - a[:, 0]) * (N - a[:, 1]) - (b[:, 1] - a[:, 1]) * (E - a[:, 0])) / n2; v = ((E - a[:, 0]) * (c[:, 1] - a[:, 1]) - (N - a[:, 1]) * (c[:, 0] - a[:, 0])) / n2; k = (u >= -1e-9) & (v >= -1e-9) & (u + v <= 1 + 1e-9); return (a[:, 2] + v * (b[:, 2] - a[:, 2]) + u * (c[:, 2] - a[:, 2]))[k]
    for p, q in zip(C, C[1:]):
        L = float(np.hypot(*(q - p))); t = (q - p) / L; m = np.array([t[1], -t[0]]); S = np.linspace(0, L, max(2, int(np.ceil(L / step)) + 1)); top, low = [], []
        for s in S:
            w = p + t * s; o = w + m * 1.2; r = np.hypot(G[:, 0] - o[0], G[:, 1] - o[1]); k = np.argsort(r)[:4]; g = 1 / (r[k] + .2); z = float((G[k, 2] * g).sum() / g.sum()); F = []
            for d in (.1, -.15, -.4, -.7):
                for e in (-.5, 0.0, .5): h = floors(*(w + m * d + t * min(max(e, .02 - s), L - s - .02))); h = h[h < z + .9]; F += [float(h.max())] if len(h) else []
            F = [f for f in F if f > z - 2.5]; top.append(min(F) - .08 if F else z - .03); low.append(z - deep)
        top = [min(top[max(0, i - 1):i + 2]) for i in range(len(top))]; low = [min(a, b - .3) for a, b in zip(low, top)]; f = lambda A: (lambda c, S=S, A=A: float(np.interp(c, S, A))); strip(X, piece, mat, [p + t * s for s in S], thick, f(low), f(top))
