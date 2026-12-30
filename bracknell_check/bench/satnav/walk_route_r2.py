"""Route finder on foot, second version. Python 3.11, standard library only.   Claude, 29 December 2026, for Project Bracknell.
walk_route_r1.py with its faults mended (job 21, see round2/CHECK.md): nobody walks round a big roundabout or along a dual carriageway
where there are paths; private ground only at the start and the end; trunk roads are charged wherever a path crosses them; a crossing
at road level costs more where an underpass is near; without steps a place is joined to what can be reached without steps.
Its file must be built with this version's build(); the functions and what they return are the same.

    build('paths.json.gz', 'walk_r2.bin', roads='roads.json.gz')     once, outside the game
    load('walk_r2.bin')
    route = find(east, north, heading, to_east, to_north, steps=True)      None, or a dict as route_r1 gives
    steps = find_steps(...)        next(steps) until StopIteration; e.value is the route
    along, away, turn = where(route, east, north)

Walking at 1.35 m/s on footpaths, cycleways, tracks, steps and all roads but trunk roads, motorways and busways.
Paths are preferred to roads, and underpasses to crossing big roads: crossing a road where it is level costs
extra seconds (tertiary 12, secondary 30, primary 45, trunk 90; at least 112 with an underpass of the same road within 150 m).
steps=False keeps off steps.
Every turn has 'text', the words for a person: "go through the underpass", "at the end turn left onto Ringmead".
"""
import array, gzip, heapq, json, math, struct, sys, time
import route_r1 as RT

SPEED = 1.35
SLICE = 0.0006
NO_ROADS = {'trunk', 'trunk_link', 'motorway', 'motorway_link', 'busway'}
BIG = {'trunk': 90.0, 'trunk_link': 90.0, 'primary': 45.0, 'primary_link': 30.0, 'secondary': 30.0, 'secondary_link': 20.0, 'tertiary': 12.0, 'tertiary_link': 8.0}
FACTOR = {'footway': 1.0, 'pedestrian': 1.0, 'path': 1.0, 'cycleway': 1.03, 'bridleway': 1.1, 'track': 1.1, 'steps': 2.0,
          'living_street': 1.05, 'residential': 1.1, 'service': 1.15, 'unclassified': 1.15, 'tertiary': 1.25, 'tertiary_link': 1.25,
          'secondary': 1.4, 'secondary_link': 1.4, 'primary': 1.6, 'primary_link': 1.6}
LANES = {'primary': 8.0, 'primary_link': 8.0, 'secondary': 3.0, 'secondary_link': 3.0, 'tertiary': 2.0, 'tertiary_link': 2.0}          # one-way carriageways and roundabouts of these
PRIVATE = 6.0          # ground marked private costs so many times more: used at the start and the end only
NEAR_M, NEAR = 150.0, 112.0          # with an underpass or bridge of the same road so near, crossing at road level costs at least this (two halves on a dual carriageway): a detour of up to 150 m
F_STEPS, F_TUNNEL, F_BRIDGE, F_ENDA, F_ENDB, F_ROAD = 1, 2, 4, 8, 16, 32
MAGIC = b'BKWK2\n'
SECTIONS = (('node_x', 'i'), ('node_y', 'i'), ('e_a', 'i'), ('e_b', 'i'), ('e_p0', 'i'), ('e_n', 'i'), ('e_len', 'f'), ('e_cost', 'f'),
            ('e_pa', 'f'), ('e_pb', 'f'), ('e_flags', 'B'), ('e_name', 'H'), ('px', 'i'), ('py', 'i'))
_nav = None


def walkable(tags, road):
    h = tags.get('highway', '')
    if tags.get('foot') == 'no' or tags.get('access') == 'no' and tags.get('foot') not in ('yes', 'designated', 'permissive'):
        return False
    return h not in NO_ROADS if road else True


def private(tags):
    return tags.get('access') in ('private', 'no') and tags.get('foot') not in ('yes', 'designated', 'permissive', 'destination')


def _near(W, ok, big, cm):
    """what it costs to cross at each point at road level: as big says, and more where an underpass or a bridge of the same road is near"""
    cells, over, dear = {}, {}, dict(big)
    key = lambda t: t.get('ref') or t.get('name') or t.get('highway')
    for w, road in W:
        if road and BIG.get(w['tags'].get('highway'), 0.0) >= 20.0:
            for p, q in zip(w['points'], w['points'][1:]):
                for gx in range(int(min(p[0], q[0]) // 50), int(max(p[0], q[0]) // 50) + 1):
                    for gy in range(int(min(p[1], q[1]) // 50), int(max(p[1], q[1]) // 50) + 1): cells.setdefault((gx, gy), []).append((p, q, key(w['tags'])))
    for w, road in ok:
        if road or private(w['tags']): continue
        for p, q in zip(w['points'], w['points'][1:]):
            for gx in range(int(min(p[0], q[0]) // 50), int(max(p[0], q[0]) // 50) + 1):
                for gy in range(int(min(p[1], q[1]) // 50), int(max(p[1], q[1]) // 50) + 1):
                    for a, b, k in cells.get((gx, gy), ()):
                        if {cm(p), cm(q)} & {cm(a), cm(b)}: continue
                        d = (q[0] - p[0]) * (b[1] - a[1]) - (q[1] - p[1]) * (b[0] - a[0])
                        if abs(d) < 1e-9: continue
                        t = ((a[0] - p[0]) * (b[1] - a[1]) - (a[1] - p[1]) * (b[0] - a[0])) / d; u = ((a[0] - p[0]) * (q[1] - p[1]) - (a[1] - p[1]) * (q[0] - p[0])) / d
                        if .001 < t < .999 and .001 < u < .999: over.setdefault(k, []).append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    for w, road in W:
        t = w['tags']
        if road and BIG.get(t.get('highway'), 0.0) >= 20.0 and key(t) in over:
            least = NEAR / 2 if t.get('oneway') in ('yes', '-1') or t.get('junction') == 'roundabout' else NEAR
            for p in w['points']:
                if any(abs(x - p[0]) < NEAR_M and math.hypot(x - p[0], y - p[1]) < NEAR_M for x, y in over[key(t)]): dear[cm(p)] = max(dear[cm(p)], least)
    return dear


def build(paths, dst, roads='roads.json.gz'):
    W = []
    for src, road in ((paths, False), (roads, True)):
        with gzip.open(src, 'rt', encoding='utf-8') as f:
            for w in json.load(f)['ways']:
                W.append((w, road))
    cm = lambda p: (round(p[0] * 100), round(p[1] * 100))
    big, use = {}, {}
    for w, road in W:          # how big a road crosses at each point (trunk roads too, though one may not walk along them)
        b = BIG.get(w['tags'].get('highway'), 0.0) if road else 0.0
        for p in w['points']:
            k = cm(p); use[k] = use.get(k, 0) + 1
            if b > big.get(k, 0.0): big[k] = b
    ok = [(w, road) for w, road in W if walkable(w['tags'], road) and len(w['points']) > 1]
    dear = _near(W, ok, big, cm)
    cnt = {}
    for w, _ in ok:
        pts = [cm(p) for p in w['points']]
        for i, k in enumerate(pts): cnt[k] = cnt.get(k, 0) + (2 if i in (0, len(pts) - 1) else 1)
    for w, road in W:          # a trunk road crossed in the middle of a path is a point of its own, so that it can be charged
        if road and w['tags'].get('highway') in ('trunk', 'trunk_link'):
            for p in w['points']:
                if cm(p) in cnt: cnt[cm(p)] += 1
    # road segments for "the path beside ..."
    grid = {}
    for w, road in ok:
        t = w['tags']; nm = t.get('name') or t.get('ref')
        if road and nm and t.get('highway') not in ('service',):
            for a, b in zip(w['points'], w['points'][1:]):
                for gx in range(int(min(a[0], b[0]) // 50) - 1, int(max(a[0], b[0]) // 50) + 2):
                    for gy in range(int(min(a[1], b[1]) // 50) - 1, int(max(a[1], b[1]) // 50) + 2): grid.setdefault((gx, gy), []).append((a, b, nm))
    for w, road in W:          # trunk roads are not walked, but paths beside them are named after them
        t = w['tags']; nm = t.get('name') or t.get('ref')
        if road and nm and t.get('highway') in ('trunk', 'trunk_link'):
            for a, b in zip(w['points'], w['points'][1:]):
                for gx in range(int(min(a[0], b[0]) // 50) - 1, int(max(a[0], b[0]) // 50) + 2):
                    for gy in range(int(min(a[1], b[1]) // 50) - 1, int(max(a[1], b[1]) // 50) + 2): grid.setdefault((gx, gy), []).append((a, b, nm))
    def beside(pts):
        best, name = 22.0, None
        for i in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[i], pts[i + 1]; L = math.hypot(bx - ax, by - ay)
            if L < 5: continue
            mx, my = (ax + bx) / 2, (ay + by) / 2
            for (cx, cy), (dx, dy), nm in grid.get((int(mx // 50), int(my // 50)), ()):
                ex, ey = dx - cx, dy - cy; q = ex * ex + ey * ey
                if not q: continue
                if abs(((bx - ax) * ex + (by - ay) * ey) / (L * math.sqrt(q))) < .9: continue
                t = max(0.0, min(1.0, ((mx - cx) * ex + (my - cy) * ey) / q)); d = math.hypot(mx - cx - t * ex, my - cy - t * ey)
                if 3.0 < d < best: best, name = d, nm
        return name
    names, nid = [], {}
    def name_id(s):
        if s not in nid: nid[s] = len(names); names.append(s)
        return nid[s]
    node, nx, ny = {}, array.array('i'), array.array('i')
    def nd(k):
        if k not in node: node[k] = len(nx); nx.append(k[0]); ny.append(k[1])
        return node[k]
    E = {n: array.array(c) for n, c in SECTIONS[2:]}
    for w, road in ok:
        t = w['tags']; h = t.get('highway', ''); pts = [cm(p) for p in w['points']]; fl = (F_STEPS if h == 'steps' else 0) | (F_TUNNEL if t.get('tunnel') in ('yes', 'building_passage') or (not road and t.get('layer', '').startswith('-')) else 0) | (F_BRIDGE if t.get('bridge') and not road else 0) | (F_ROAD if road else 0)
        mine = BIG.get(h, 0.0) if road else 0.0; nm = t.get('name') or t.get('ref')
        factor = LANES[h] if road and h in LANES and (t.get('oneway') in ('yes', '-1') or t.get('junction') == 'roundabout') else FACTOR.get(h, 1.2)
        if private(t): factor *= PRIVATE
        if fl & F_TUNNEL: label = 'the underpass'
        elif fl & F_STEPS: label = 'the steps'
        elif fl & F_BRIDGE: label = 'the footbridge'
        elif nm: label = nm
        else:
            b = beside(w['points']); kind = {'cycleway': 'cycle path', 'track': 'track', 'bridleway': 'bridleway', 'pedestrian': 'square', 'service': 'lane'}.get(h, 'path')
            label = ('the %s beside %s' % (kind, b)) if b else 'the %s' % kind
        start = 0
        for i in range(1, len(pts)):
            if i == len(pts) - 1 or cnt[pts[i]] > 1:
                seg = pts[start:i + 1]
                if len(seg) > 1 and seg[0] != seg[-1] or len(seg) > 2:
                    L = sum(math.hypot(seg[j + 1][0] - seg[j][0], seg[j + 1][1] - seg[j][1]) for j in range(len(seg) - 1)) / 100.0
                    E['e_a'].append(nd(seg[0])); E['e_b'].append(nd(seg[-1])); E['e_p0'].append(len(E['px'])); E['e_n'].append(len(seg))
                    for x, y in seg: E['px'].append(x); E['py'].append(y)
                    E['e_len'].append(L); E['e_cost'].append(L / SPEED * factor)
                    pa, pb = (dear.get(k, 0.0) / 2 if big.get(k, 0.0) > mine else 0.0 for k in (seg[0], seg[-1])); E['e_pa'].append(pa); E['e_pb'].append(pb)          # who walks along the big road itself crosses nothing
                    E['e_flags'].append(fl | (F_ENDA if start == 0 else 0) | (F_ENDB if i == len(pts) - 1 else 0)); E['e_name'].append(name_id(label))
                start = i
    head = {'order': sys.byteorder, 'names': 0, 'sizes': []}; nb = json.dumps(names).encode(); head['names'] = len(nb)
    arrs = [nx, ny] + [E[n] for n, _ in SECTIONS[2:]]; head['sizes'] = [len(a) for a in arrs]; hb = json.dumps(head).encode()
    with open(dst, 'wb') as f:
        f.write(MAGIC); f.write(struct.pack('<I', len(hb))); f.write(hb); f.write(nb)
        for a in arrs: a.tofile(f)


class Nav: pass


def load(path):
    global _nav
    with open(path, 'rb') as f:
        if f.read(len(MAGIC)) != MAGIC: raise ValueError('not a walking file: %s' % path)
        head = json.loads(f.read(struct.unpack('<I', f.read(4))[0])); nav = Nav(); nav.names = json.loads(f.read(head['names']))
        for (name, code), size in zip(SECTIONS, head['sizes']):
            a = array.array(code); a.fromfile(f, size)
            if head['order'] != sys.byteorder: a.byteswap()
            setattr(nav, name, a)
    adj = [[] for _ in range(len(nav.node_x))]
    for e in range(len(nav.e_a)):
        a, b, c = nav.e_a[e], nav.e_b[e], nav.e_cost[e]
        adj[a].append((b, c + nav.e_pa[e] + nav.e_pb[e], e)); adj[b].append((a, c + nav.e_pa[e] + nav.e_pb[e], e))
    nav.adj = adj; grid = {}; px, py = nav.px, nav.py
    for e in range(len(nav.e_a)):
        p0 = nav.e_p0[e]
        for i in range(p0, p0 + nav.e_n[e] - 1):
            for gx in range(min(px[i], px[i + 1]) // 5000, max(px[i], px[i + 1]) // 5000 + 1):
                for gy in range(min(py[i], py[i + 1]) // 5000, max(py[i], py[i + 1]) // 5000 + 1): grid.setdefault((gx, gy), []).append((e, i))
    fl = nav.e_flags
    def biggest(steps):          # the walker's network in one piece: places are joined to its biggest part only
        comp = [-1] * len(adj); sizes = []
        for s in range(len(adj)):
            if comp[s] >= 0: continue
            c = len(sizes); comp[s] = c; todo = [s]; k = 0
            while todo:
                n = todo.pop(); k += 1
                for m, _, e in adj[n]:
                    if comp[m] < 0 and (steps or not fl[e] & F_STEPS): comp[m] = c; todo.append(m)
            sizes.append(k)
        main = max(range(len(sizes)), key=sizes.__getitem__)
        return bytes(1 if comp[nav.e_a[e]] == main and (steps or not fl[e] & F_STEPS) else 0 for e in range(len(nav.e_a)))
    nav.main, nav.flat = biggest(True), biggest(False)          # flat: what can be reached without steps
    nav.grid = grid; _nav = nav; return nav


def _snap(nav, east, north, steps):
    x, y = east * 100, north * 100; cx, cy = int(x // 5000), int(y // 5000); px, py = nav.px, nav.py; best, found = 1e18, None; main = nav.main if steps else nav.flat
    for ring in range(0, 13):          # up to about 600 m
        if best <= (ring - 1) * 5000: break
        for gx in range(cx - ring, cx + ring + 1):
            for gy in range(cy - ring, cy + ring + 1):
                if max(abs(gx - cx), abs(gy - cy)) != ring: continue
                for e, i in nav.grid.get((gx, gy), ()):
                    if not main[e]: continue
                    ax, ay = px[i], py[i]; dx, dy = px[i + 1] - ax, py[i + 1] - ay; q = dx * dx + dy * dy
                    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / q)) if q else 0.0; d = math.hypot(x - ax - t * dx, y - ay - t * dy)
                    if d < best: best, found = d, (e, i, t, d / 100)
    return found


def _part(nav, s):
    """metres from the edge's first point to the snapped place"""
    e, i, t = s[0], s[1], s[2]; px, py, p0 = nav.px, nav.py, nav.e_p0[e]
    m = sum(math.hypot(px[k + 1] - px[k], py[k + 1] - py[k]) for k in range(p0, i)); return (m + t * math.hypot(px[i + 1] - px[i], py[i + 1] - py[i])) / 100


def find(east, north, heading, to_east, to_north, steps=True):
    g = find_steps(east, north, heading, to_east, to_north, steps, slice_s=math.inf)
    while True:
        try: next(g)
        except StopIteration as done: return done.value


def find_steps(east, north, heading, to_east, to_north, steps=True, slice_s=SLICE):
    """Yields None while working; the route (or None) is StopIteration.value.  heading is only used for the first instruction."""
    nav = _nav; clock = time.perf_counter; due = clock() + slice_s
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (east, north, to_east, to_north)): return None
    src, dst = _snap(nav, east, north, steps), _snap(nav, to_east, to_north, steps)
    if src is None or dst is None: return None
    if clock() > due: yield; due = clock() + slice_s
    es, ed = src[0], dst[0]; ms, md = _part(nav, src), _part(nav, dst); Ls, Ld = nav.e_len[es], nav.e_len[ed]
    rate_s, rate_d = nav.e_cost[es] / max(Ls, 1e-9), nav.e_cost[ed] / max(Ld, 1e-9)
    goal = {nav.e_a[ed]: md * rate_d + nav.e_pa[ed], nav.e_b[ed]: (Ld - md) * rate_d + nav.e_pb[ed]}
    tx, ty = to_east * 100, to_north * 100; NX, NY, adj = nav.node_x, nav.node_y, nav.adj; k = 1.0 / (100.0 * SPEED)
    best, best_node = math.inf, None
    if es == ed: best, best_node = abs(md - ms) * rate_s, -1
    g = {}; par = {}; heap = []
    for n, c in ((nav.e_a[es], ms * rate_s + nav.e_pa[es]), (nav.e_b[es], (Ls - ms) * rate_s + nav.e_pb[es])):
        if c < g.get(n, math.inf): g[n] = c; par[n] = (-1, es); heapq.heappush(heap, (c + math.hypot(NX[n] - tx, NY[n] - ty) * k, c, n))
    done = set(); count = 0
    while heap:
        f, c, n = heapq.heappop(heap)
        if f >= best: break
        if n in done: continue
        done.add(n)
        if n in goal and c + goal[n] < best: best, best_node = c + goal[n], n
        for m, w, e in adj[n]:
            if not steps and nav.e_flags[e] & F_STEPS: continue
            nc = c + w
            if nc < g.get(m, math.inf): g[m] = nc; par[m] = (n, e); heapq.heappush(heap, (nc + math.hypot(NX[m] - tx, NY[m] - ty) * k, nc, m))
        count += 1
        if not count & 63 and clock() > due: yield; due = clock() + slice_s
    if best_node is None: return None
    yield
    return (yield from _make(nav, src, dst, ms, md, best_node, par, best, heading))


def _edge_pts(nav, e, forward):
    p0, n = nav.e_p0[e], nav.e_n[e]; L = [(nav.px[i] / 100, nav.py[i] / 100) for i in range(p0, p0 + n)]; return L if forward else L[::-1]


def _cut(nav, s, m_from, m_to):
    """points of edge s[0] between two distances from its first point (either way round)"""
    e = s[0]; pts = _edge_pts(nav, e, True); d = [0.0]
    for a, b in zip(pts, pts[1:]): d.append(d[-1] + math.dist(a, b))
    def at(m):
        i = max(0, min(len(pts) - 2, next((j for j in range(len(d) - 1) if d[j + 1] >= m), len(d) - 2))); sp = d[i + 1] - d[i]; f = (m - d[i]) / sp if sp else 0.0
        return (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
    lo, hi = sorted((m_from, m_to)); out = [at(lo)] + [p for p, q in zip(pts, d) if lo < q < hi] + [at(hi)]; return out if m_from <= m_to else out[::-1]


def _make(nav, src, dst, ms, md, end, par, cost, heading):
    legs = []          # (edge, points) in walking order
    if end == -1: legs.append((src[0], _cut(nav, src, ms, md)))
    else:
        chain, n = [], end
        while True:
            p, e = par[n]; chain.append((p, e, n))
            if p == -1: break
            n = p
        chain.reverse(); first = chain[0]; e0 = first[1]
        legs.append((e0, _cut(nav, src, ms, 0.0 if first[2] == nav.e_a[e0] else nav.e_len[e0])))
        for p, e, n in chain[1:]: legs.append((e, _edge_pts(nav, e, nav.e_a[e] == p)))
        ed = dst[0]; legs.append((ed, _cut(nav, dst, 0.0 if end == nav.e_a[ed] else nav.e_len[ed], md)))
    pts, dist, idx = [], [], []          # idx: (edge, first point index in pts, forward)
    for e, P in legs:
        idx.append((e, max(0, len(pts) - 1)))
        for q in P:
            if pts and math.dist(pts[-1], q) < 1e-3: continue
            dist.append(dist[-1] + math.dist(pts[-1], q) if pts else 0.0); pts.append(q)
    if len(pts) == 1: pts.append(pts[0]); dist.append(0.0)
    yield
    turns = _turns(nav, legs, idx, pts, dist, heading)
    cells = {}
    for i in range(len(pts) - 1):
        if not i % 200: yield
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        for x in range(int((min(ax, bx) - 20) // 40), int((max(ax, bx) + 20) // 40) + 1):
            for y in range(int((min(ay, by) - 20) // 40), int((max(ay, by) + 20) // 40) + 1): cells.setdefault((x, y), []).append(i)
    return {'points': pts, 'metres': dist[-1], 'seconds': cost, 'turns': turns, 'edges': [e for e, _ in legs],
            '_dist': dist, '_cells': cells, '_ats': [t['at'] for t in turns], '_last': 0.0}


def _turns(nav, legs, idx, pts, dist, heading):
    """one instruction where the way one is on changes its name or kind; pieces under 15 m are run into the next"""
    groups = []          # [name, first point index, last edge, flags of first edge]
    for (e, P), (_, i0) in zip(legs, idx):
        nm = nav.names[nav.e_name[e]]
        if groups and groups[-1][0] == nm: groups[-1][2] = e; continue
        groups.append([nm, i0, e, nav.e_flags[e], e])
    keep = [groups[0]]          # short pieces are run into the next, and the same name either side of one is one piece
    for gi in range(1, len(groups)):
        nxt = groups[gi + 1][1] if gi + 1 < len(groups) else len(pts) - 1
        if dist[nxt] - dist[groups[gi][1]] < 15.0 and not groups[gi][3] & (F_TUNNEL | F_STEPS | F_BRIDGE): keep[-1][2] = groups[gi][2]; continue
        if groups[gi][0] == keep[-1][0] and not groups[gi][3] & (F_TUNNEL | F_STEPS | F_BRIDGE): keep[-1][2] = groups[gi][2]; continue
        keep.append(groups[gi])
    groups = keep; out = []
    for gi in range(1, len(groups)):
        nm, i0, _, fl, e_first = groups[gi]; at = dist[i0]
        a = RT._change(pts, dist, at, at); kind = RT.kind_of(a or 0.0)
        prev_e = groups[gi - 1][2]; flp = nav.e_flags[prev_e]; px_, py_ = pts[i0]; k = (round(px_ * 100), round(py_ * 100))
        ends = (flp & F_ENDB and (nav.node_x[nav.e_b[prev_e]], nav.node_y[nav.e_b[prev_e]]) == k) or (flp & F_ENDA and (nav.node_x[nav.e_a[prev_e]], nav.node_y[nav.e_a[prev_e]]) == k)
        if fl & F_TUNNEL: text = 'go through the underpass'
        elif fl & F_STEPS: text = 'take the steps'
        elif fl & F_BRIDGE: text = 'cross the footbridge'
        else:
            verb = {'straight on': 'carry straight on', 'turn round': 'turn round'}.get(kind, 'turn ' + kind if 'slight' not in kind else 'bear ' + kind.split()[1])
            text = '%s %s %s' % (verb, 'along' if nm.startswith('the ') else 'onto', nm)
            if ends and kind not in ('straight on',): text = 'at the end ' + text
        if out and at - out[-1]['at'] < 30.0 and out[-1]['kind'] != 'arrive':          # junctions close together: one instruction
            out[-1]['text'] += ', then ' + text; out[-1]['road'] = nm; continue
        out.append({'at': at, 'kind': kind, 'exit': None, 'road': nm, 'text': text})
    start = RT.kind_of(RT.turn_angle(heading, RT.bearing(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]))) if len(pts) > 1 and dist[-1] > 0 else 'straight on'
    first = groups[0][0]; out.insert(0, {'at': 0.0, 'kind': 'turn round' if start == 'turn round' else 'straight on', 'exit': None, 'road': first, 'text': ('turn round and walk along ' if start == 'turn round' else 'walk along ') + (first if first.startswith('the ') else first)})
    out.append({'at': dist[-1], 'kind': 'arrive', 'exit': None, 'road': '', 'text': 'you have arrived'})
    return out


def where(route, east, north):
    """(metres along, metres away, next turn dict or None)"""
    return RT.where(route, east, north)


if __name__ == '__main__':
    build('paths.json.gz', 'walk_r2.bin', 'roads.json.gz')
