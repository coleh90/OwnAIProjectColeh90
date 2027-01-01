"""Where people may walk (job 47): the town's paths as a net, cut wherever one would have to go along a road.

Everything in metres of the game: x = east - 488000, y = 168000 - north (Unreal's centimetres divided by 100).
Paths and pavements: ../satnav/paths.json.gz (OpenStreetMap contributors, ODbL).  Roads: the lanes on which the recorded cars drive (../traffic/odd/traffic_net_r2.bin) and, for yards and service roads without recorded cars, the lines of ../satnav/roads.json.gz.
A path may lead over a road only from one side to the other: a crossing, one Edge of its own.  One that ends in a road ends at its kerb here.  Left out: steps (the figures have no movement for them), ways through houses, private ground.

W = Ways()      W.nodes [(x, y)]   W.edges [Edge]   W.areas [(polygon, height above or below ground)]: squares and shopping streets, where one may walk as one likes"""
import collections, gzip, itertools, json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union, substring
from shapely.strtree import STRtree
from shapely import contains_xy
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); TR = os.path.join(B, 'traffic'); sys.path[:0] = [os.path.join(TR, 'odd'), os.path.join(TR, 'lights')]
import recording as RC
E0, N0 = 488000.0, 168000.0
RECTS = ((485000.0, 165000.0, 490000.0, 172000.0), (482000.0, 163000.0, 487000.0, 165000.0), (484000.0, 165000.0, 485000.0, 166000.0))          # what is drawn: the town, Crowthorne, the piece between them
HALF = dict(service=2.2, residential=2.75, living_street=2.5, unclassified=3.0, tertiary=3.4, tertiary_link=3.0, secondary=3.6, secondary_link=3.2, primary=3.8, primary_link=3.4, trunk=4.0, trunk_link=3.6, busway=3.2)          # m, half the width of a road that no recorded lane covers (my guess)
MAIN = ('trunk', 'trunk_link', 'primary', 'primary_link', 'secondary', 'secondary_link')
KERB = .6          # m that people keep from the edge of a road where a path ends at it
FAR = 26.0          # m, the longest way over a road in one go
HALFWAY = dict(footway=.55, path=.5, cycleway=.9, pedestrian=1.2, track=1.0, bridleway=.8, crossing=.9)          # m from the middle of a way that one keeps to (half its usual width without the shoulders)
def uu(p): return p[0] - E0, N0 - p[1]
def cm(p): return round(p[0] * 100), round(p[1] * 100)
DRAWN = unary_union([box(a - E0, N0 - d, c - E0, N0 - b) for a, b, c, d in RECTS])
class Edge:
    """a, b: numbers of its nodes; line; kind: footway, cycleway ... or 'crossing'; under: an underpass or a footbridge; square: a line across a square
    only for crossings: lanes [(lane, cm along it, m along the edge, half its width in m)], big: what kind of road, marked: the map has a crossing there, men: the group of lights with the little green man"""
    def __init__(s, a, b, line, kind, **k): s.a, s.b, s.line, s.kind, s.L = a, b, line, kind, line.length; s.under = s.square = s.marked = False; s.lanes = (); s.big = s.men = s.name = None; s.__dict__.update(k)
def apart(t): return bool(t.get('tunnel') or t.get('bridge') or str(t.get('layer', '0')) not in ('0', ''))          # not at the height of the ground
def load(name): return json.load(gzip.open(os.path.join(B, 'satnav', name)))['ways']
class Ways:
    def __init__(s, say=print):
        s.N = N = RC.Net(os.path.join(TR, 'odd', 'traffic_net_r2.bin')); s.count = collections.Counter(); s.nodes = []; s.edges = []; s.areas = []; s.windows = []; s.rooms = {}
        s.lane, s.lane_no, s.lane_poly = [], [], []
        for l in range(len(N.start) - 1):
            P = N.pts[N.start[l]:N.start[l + 1], :2] / 100.0
            if len(P) > 1 and N.len[l] > 5.0: q = LineString(P); s.lane.append(q); s.lane_no.append(l); s.lane_poly.append(q.buffer(N.width[l] / 2, cap_style='flat'))
        s.lane_tree = STRtree(s.lane_poly); s.road = []; s.on = collections.defaultdict(list)
        for w in load('roads.json.gz'):
            L = [uu(p) for p in w['points']]
            if len(L) < 2 or LineString(L).length < .1: continue
            [s.on[cm(p)].append(len(s.road)) for p in w['points']]; s.road.append((LineString(L), w['tags']))
        s.road_poly = [q.buffer(HALF.get(t.get('highway'), 2.5), cap_style='flat') for q, t in s.road]; s.road_tree = STRtree(s.road_poly); s.road_line = STRtree([q for q, _ in s.road])
        use = s._choose(load('paths.json.gz')); off, on = s._cut(use); s._join(off, on); s._men(); s._index()
        say('%d ways used, %d squares; left out: %s' % (len(use), len(s.areas), dict(s.count))); say('%d nodes, %d edges, %.1f km; %d crossings, %d of them marked in the map, %d with a green man; %.1f km under or over a road' % (len(s.nodes), len(s.edges), sum(e.L for e in s.edges) / 1000, sum(e.kind == 'crossing' for e in s.edges), sum(e.marked for e in s.edges), sum(bool(e.men) for e in s.edges), sum(e.L for e in s.edges if e.under) / 1000))
    # ------------------------------------------------ which ways at all
    def _choose(s, W):
        use = []
        for w in W:
            t = w['tags']; h = t['highway']; P = [uu(p) for p in w['points']]; L = LineString(P)
            why = 'private' if t.get('foot') == 'no' or t.get('access') in ('private', 'no') and t.get('foot') not in ('yes', 'designated', 'permissive') else 'steps' if h == 'steps' else 'through a house' if t.get('tunnel') == 'building_passage' else 'outside what is drawn' if not DRAWN.intersects(L) else None
            if why: s.count[why] += 1; continue
            if h == 'pedestrian' and len(P) > 3 and cm(w['points'][0]) == cm(w['points'][-1]): s.areas.append((Polygon(P).buffer(0), w)); continue
            use.append(w)
        out = []; ends = {cm(p) for w in use for p in (w['points'][0], w['points'][-1])}; on = {cm(p) for w in use for p in w['points']}
        for A, w in s.areas:          # across a square: from every place where a way comes in, straight to every other
            In = A.buffer(.3); P = {cm(p): p for p in w['points'] if cm(p) in on}
            for v in use:
                for p in v['points']:
                    if cm(p) in ends and cm(p) not in P and In.covers(Point(uu(p))): P[cm(p)] = p
            new = lambda p, q: out.append(dict(tags=dict(highway='pedestrian', square='yes', **({'layer': w['tags']['layer']} if 'layer' in w['tags'] else {})), points=[p, q]))
            for p, q in itertools.combinations(P.values(), 2):
                L = LineString([uu(p), uu(q)])
                if 4.0 < L.length < 160.0 and In.covers(L): new(p, q); s.count['lines across squares'] += 1
            I = A.buffer(-1.3)          # and to places along its walls, where the shop windows are
            for g in getattr(I, 'geoms', [I]):
                if g.is_empty or g.area < 150: continue
                X = g.exterior; n = int(X.length / 9); S = [X.interpolate(k * X.length / n) for k in range(n)]; S = [(round(q.x + E0, 2), round(N0 - q.y, 2)) for q in S]; s.windows += [cm(q) for q in S]; s.count['places before windows'] += n
                for k, q in enumerate(S):
                    V = sorted((math.dist(p, q), p) for p in P.values()); V = [p for d, p in V if 2.5 < d < 75.0 and In.covers(LineString([uu(p), uu(q)]))][:3]; [new(p, q) for p in V]
                    if In.covers(LineString([uu(q), uu(S[k - 1])])): new(S[k - 1], q)
        s.open = unary_union([A for A, _ in s.areas]).buffer(0); s.inner = s.open.buffer(-.7); return use + out
    # ------------------------------------------------ on and off the roads
    def on_road(s, L):
        """the stretches of line L on a road: [[from, to, {numbers of roads there}, {numbers of lanes there}]] in metres along it"""
        I = []
        for T, G, n in ((s.lane_tree, s.lane_poly, 3), (s.road_tree, s.road_poly, 2)):
            for k in T.query(L, predicate='intersects'):
                x = L.intersection(G[k])
                for g in getattr(x, 'geoms', [x]):
                    if g.length > .05: m = [L.project(Point(c)) for c in (g.coords[0], g.coords[-1])]; q = [min(m), max(m), set(), set()]; q[n].add(int(k)); I.append(q)
        I.sort(key=lambda q: q[0]); out = []
        for a, b, K, M in I:
            if out and a < out[-1][1] + 1.0: out[-1][1] = max(out[-1][1], b); out[-1][2] |= K; out[-1][3] |= M
            else: out.append([a, b, K, M])
        return out
    def _cut(s, use):
        """every way in pieces between the places where ways meet, and each of these in pieces beside and on the roads: (beside, on), lists of (key of one end, key of the other, line, way, lanes, does it share a point with a road there)"""
        n = collections.Counter(); off, on = [], []
        for w in use: n.update({cm(p) for p in w['points']}); n.update((cm(w['points'][0]), cm(w['points'][-1])))
        for w in use:
            P = w['points']; i = 0
            for j in range(1, len(P)):
                if j < len(P) - 1 and n[cm(P[j])] < 2: continue
                Q = P[i:j + 1]; a, b = cm(Q[0]), cm(Q[-1]); i = j; L = LineString([uu(p) for p in Q])
                if L.length < .05 or not DRAWN.covers(L): s.count['leads out of what is drawn'] += L.length >= .05; continue
                if apart(w['tags']): off.append((a, b, L, w, None)); continue
                at = [L.project(Point(uu(p))) for p in Q if cm(p) in s.on]; cut = [0.0]; kind = []
                for u, v, K, M in s.on_road(L):
                    level = any(u - 1.0 <= m <= v + 1.0 for m in at)
                    if not level and K and all(apart(s.road[k][1]) for k in K): continue          # the road is on a bridge here, or under the ground
                    u = 0.0 if u < .3 else u; v = L.length if v > L.length - .3 else v; kind.append((u, v, M, level))
                keys = {0.0: a, L.length: b}; last = 0.0
                for u, v, M, level in kind + [(L.length, None, None, None)]:
                    for m in (u, v):
                        if m is not None and m not in keys: keys[m] = (*a, *b, len(off), len(on), round(m * 100))
                    if u > last + .05: off.append((keys[last], keys[u], substring(L, last, u), w, None))
                    if v is None: break
                    on.append((keys[u], keys[v], substring(L, u, v), w, M, level)); last = v
                    if v >= L.length: break
        return off, on
    # ------------------------------------------------ crossings
    def _join(s, off, on):
        """the pieces beside roads become edges; over every road that they meet go crossings, from one side to the other"""
        at = {}; num = {}
        for a, b, L, *_ in off + on: at[a] = L.coords[0]; at[b] = L.coords[-1]
        road = {k for a, b, *_ in on for k in (a, b)}; beside = collections.defaultdict(list); [beside[k].append(i) for i, (a, b, *_) in enumerate(off) for k in (a, b)]
        def node(k, i):          # on a road every piece has an end of its own, at the kerb
            q = (k, i) if k in road else k
            if q not in num: num[q] = len(s.nodes); s.nodes.append(None)
            return num[q]
        for i, (a, b, L, w, _) in enumerate(off):
            t = w['tags']; u = KERB if a in road and not apart(t) else 0.0; v = KERB if b in road and not apart(t) else 0.0
            if L.length < u + v + .1: u = v = 0.0
            M = substring(L, u, L.length - v) if u or v else L; x, y = node(a, i), node(b, i); s.nodes[x] = M.coords[0]; s.nodes[y] = M.coords[-1]; s.edges.append(Edge(x, y, M, t['highway'], under=bool(t.get('tunnel') or t.get('bridge') or apart(t) and t['highway'] != 'pedestrian'), square=bool(t.get('square')), name=t.get('name')))
        # the pieces on the road that hang together, and everything beside it that touches them
        nb = collections.defaultdict(list); [(nb[a].append((b, j)), nb[b].append((a, j))) for j, (a, b, *_) in enumerate(on)]; seen = set()
        for k0 in sorted(road, key=str):
            if k0 in seen: continue
            comp = []; todo = [k0]; seen.add(k0)
            while todo:
                k = todo.pop(); comp.append(k)
                for m, j in nb[k]:
                    if m not in seen: seen.add(m); todo.append(m)
            doors = [(k, i) for k in comp for i in beside[k]]; known = any(on[j][5] for k in comp for m, j in nb[k])          # one point that the map gives to both a path and a road: then they are at one height
            for (k, i), (m, j) in itertools.combinations(doors, 2):
                if i == j: continue
                W = s._over(k, m, nb, on, at)
                if W is None: continue
                P, ways, lanes = W; x, y = node(k, i), node(m, j); P = [s.nodes[x]] + P + [s.nodes[y]]; L = LineString([p for p, q in zip(P, P[1:] + [None]) if q is None or math.dist(p, q) > .02])
                e = s._beside(x, y, ways) or s._crossing(x, y, L, ways, lanes, known)
                if e: s.edges.append(e)
    def _over(s, a, b, nb, on, at):
        """the shortest way on the road between two places at its edge: (points, ways, lanes)"""
        import heapq
        best = {a: 0.0}; back = {}; H = [(0.0, str(a), a)]
        while H:
            d, _, k = heapq.heappop(H)
            if k == b: break
            if d > best[k] or d > FAR: continue
            for m, j in nb[k]:
                if d + on[j][2].length < best.get(m, 1e9): best[m] = d + on[j][2].length; back[m] = (k, j); heapq.heappush(H, (best[m], str(m), m))
        if b not in best or best[b] > FAR: return None
        P = []; ways = []; lanes = set(); k = b
        while k != a: m, j = back[k]; C = list(on[j][2].coords); C = C if on[j][1] == k else C[::-1]; P = C + P[1:] if P else C; ways.append(on[j][3]); lanes |= on[j][4]; k = m
        return P or [at[a]], ways, lanes
    def _beside(s, x, y, ways):
        """a pavement that the map draws so near to the road that it touches it: straight on along the kerb"""
        C = LineString([s.nodes[x], s.nodes[y]])
        if not .05 < C.length < 40.0: return None
        G = unary_union([T[k] for t, T in ((s.lane_tree, s.lane_poly), (s.road_tree, s.road_poly)) for k in t.query(C.buffer(1.0), predicate='intersects')]).buffer(-.5)
        if C.intersection(G).length > .2: return None
        s.count['along the kerb'] += 1; return Edge(x, y, C, ways[0]['tags']['highway'] if ways else 'footway')
    def _crossing(s, x, y, L, ways, lanes, known):
        """an edge over the road, if it leads from one side to the other and not along it; None if not"""
        if not known: s.count['not known whether at the same height'] += 1; return None
        p, q = L.coords[0], L.coords[-1]; d = math.dist(p, q)
        if d < 1.0 or L.length > 1.35 * d + 1.0 or L.length > FAR: s.count['along the road, or a corner'] += 1; return None
        ux, uy = (q[0] - p[0]) / d, (q[1] - p[1]) / d; big = None; middle = 0; C = LineString([p, q])
        for k in s.road_line.query(C.buffer(.2), predicate='intersects'):
            r, t = s.road[k]
            if apart(t): continue
            m = r.project(C.interpolate(.5, normalized=True) if not C.intersects(r) else C.intersection(r).centroid); a, b = r.interpolate(max(0, m - 2)), r.interpolate(min(r.length, m + 2)); l = math.hypot(b.x - a.x, b.y - a.y)
            if l < .1: continue
            f = abs(ux * (b.y - a.y) - uy * (b.x - a.x)) / l
            if f < .5: s.count['too slanting'] += 1; return None          # less than 30 degrees to the road
            if C.intersects(r) and L.length > 1.5 * d * f + 2.0: s.count['too far along the road'] += 1; return None
            middle += C.intersects(r); h = t.get('highway'); big = h if big is None or (h in MAIN, h in ('tertiary', 'unclassified')) > (big in MAIN, big in ('tertiary', 'unclassified')) else big
        Q = []
        for k in lanes:
            c = s.lane[k]; x_ = c.intersection(L)
            if x_.is_empty: pt = c.interpolate(c.project(L.interpolate(.5, normalized=True))); m = L.project(pt)
            else: pt = x_.centroid; m = L.project(pt); middle += 1
            Q.append((s.lane_no[k], round(c.project(pt) * 100, 1), round(m, 2), s.N.width[s.lane_no[k]] / 2))
        if not middle: s.count['back to the same side'] += 1; return None
        marked = any('crossing' in (w['tags'].get('footway'), w['tags'].get('cycleway'), w['tags'].get('path'), w['tags'].get('bridleway')) for w in ways)
        if big in MAIN and not marked: s.count['over a main road where the map has no crossing'] += 1; return None
        return Edge(x, y, L, 'crossing', lanes=tuple(sorted(Q, key=lambda q: q[2])), big=big or 'service', marked=marked)
    def _men(s):
        h, A = RC.read(os.path.join(TR, 'full', 'lights_1400.bin')); H = json.load(open(os.path.join(TR, 'lights', 'heads.json'), encoding='utf-8')); s.men = {}
        for g in h['groups']:
            if g['kind'] == 'walkers': s.men[g['id']] = [(q['at'][0] / 100, q['at'][1] / 100) for q in H if q['site'] == g['site'] and q['approach'] in g['approaches']]
        for e in s.edges:
            if e.kind == 'crossing':
                c = e.line.interpolate(.5, normalized=True); d = sorted((min(math.hypot(x - c.x, y - c.y) for x, y in P), i) for i, P in s.men.items() if P)
                if d and d[0][0] < 9.0 + e.L / 2: e.men = d[0][1]
    def room(s, i):
        """how far one may go to the side on edge i, every metre from its beginning: (to the right, as a negative number; to the left), not onto a road and not nearer than 70 cm to the walls of a shopping street"""
        if i not in s.rooms:
            e = s.edges[i]; n = max(2, int(e.L) + 2); m = np.linspace(0, e.L, n); P = np.array([e.line.interpolate(v).coords[0] for v in m]); Q = np.array([e.line.interpolate(min(e.L, v + .5)).coords[0] for v in m]) - np.array([e.line.interpolate(max(0, v - .5)).coords[0] for v in m]); d = Q / np.maximum(np.hypot(*Q.T), 1e-6)[:, None]; left = np.c_[d[:, 1], -d[:, 0]]; w = HALFWAY.get(e.kind, .5); O = np.arange(.1, 4.01, .15); R = np.full((n, 2), w)
            inside = e.kind != 'crossing' and not e.under and contains_xy(s.open, P[:, 0], P[:, 1]).mean() > .7
            near = [] if e.under or e.kind == 'crossing' else [T[k] for t, T in ((s.lane_tree, s.lane_poly), (s.road_tree, s.road_poly)) for k in t.query(e.line.buffer(2.5), predicate='intersects')]; G = unary_union(near).buffer(.25) if near else None
            for z, f in ((0, -1.0), (1, 1.0)):
                X = P[:, None] + left[:, None] * (f * O)[None, :, None]; ok = np.ones(X.shape[:2], bool)
                if G is not None: ok &= ~contains_xy(G, X[..., 0], X[..., 1])
                if inside: ok &= contains_xy(s.inner, X[..., 0], X[..., 1])
                else: ok &= O[None] <= w + .45          # .45: to go round somebody
                R[:, z] = np.where(ok.all(1), O[-1], np.where(ok[:, 0], O[np.argmin(ok, 1) - 1], 0.0))
            if G is not None and not inside:          # the line itself lies on the kerb: he keeps away from it
                c = contains_xy(G, P[:, 0], P[:, 1])
                for j in np.flatnonzero(c):
                    for o in np.arange(.15, 1.3, .15):
                        A = [f for f in (1, -1) if not contains_xy(G, *(P[j] + left[j] * f * o))]
                        if A: R[j] = (o, o + .3) if A[0] == 1 else (-o - .3, -o); break          # here both are on the same side: from, to
            s.rooms[i] = np.c_[np.where(R[:, 0] > 0, -R[:, 0], R[:, 0]) if not (G is not None and not inside and c.any()) else np.where(c, R[:, 0], -np.abs(R[:, 0])), R[:, 1]], inside, w
        return s.rooms[i]
    def kerb(s, x, y, r=1.6):
        """is a road nearer than r metres?"""
        q = Point(x, y); return len(s.lane_tree.query(q, predicate='dwithin', distance=r)) > 0 or len(s.road_tree.query(q, predicate='dwithin', distance=r)) > 0
    def _index(s):
        s.at = collections.defaultdict(list); [(s.at[e.a].append(i), s.at[e.b].append(i)) for i, e in enumerate(s.edges)]; s.tree = STRtree([e.line for e in s.edges])
if __name__ == '__main__': Ways()
