"""Route finder for the car screen. Python 3.11, standard library only.

    build('roads.json.gz', 'route.bin')          once, outside the game
    nav = load('route.bin')
    route = find(east, north, heading, to_east, to_north)     None, or a dict
    steps = find_steps(...)   next(steps) until StopIteration; e.value is the route
    along, away, turn = where(route, east, north)

`find`, `find_steps` use the file given to the last `load`.
"""
import array
import bisect
import gzip
import heapq
import json
import math
import struct
import sys
import time

MPH = 0.44704
MAX_SPEED = 70 * MPH
CLOSED_KEYS = ('access', 'vehicle', 'motor_vehicle', 'motorcar')
PRIVATE = {'private', 'destination', 'customers', 'delivery', 'permit'}
LOCAL_SERVICE = {'driveway', 'parking_aisle', 'drive-through', 'emergency_access'}
DEFAULT_MPH = {'trunk': 50, 'trunk_link': 40, 'primary': 40, 'primary_link': 30,
               'secondary': 40, 'secondary_link': 30, 'tertiary': 30, 'tertiary_link': 25,
               'unclassified': 30, 'residential': 25, 'living_street': 10, 'service': 10}
RANK = {'trunk': 6, 'primary': 5, 'secondary': 4, 'tertiary': 3, 'unclassified': 2,
        'residential': 2, 'living_street': 1, 'service': 0}
GIVE_WAY, RIGHT_TURN, LEFT_TURN, ROUNDABOUT, U_TURN = 4.0, 4.0, 1.0, 6.0, 30.0
START_TURN = 25.0
JUNCTION_GROUP = 30.0
SLICE = 0.0006          # seconds of work between yields
F_FWD, F_BACK, F_PRIVATE, F_RING = 1, 2, 4, 8
# per directed edge
SRC_OK, DST_OK = 1, 2
MAGIC = b'BKRT1\n'
SECTIONS = (('node_x', 'i'), ('node_y', 'i'), ('e_a', 'i'), ('e_b', 'i'), ('e_p0', 'i'),
            ('e_n', 'i'), ('e_time', 'f'), ('e_len', 'f'), ('e_flags', 'B'), ('e_name', 'H'),
            ('px', 'i'), ('py', 'i'), ('s0', 'i'), ('s_to', 'i'), ('s_cost', 'f'),
            ('ok', 'B'), ('lm_from', 'f'), ('lm_to', 'f'))


# ---------------------------------------------------------------- tags

def closed(tags):
    if tags.get('highway') == 'busway' or tags.get('service') in ('bus', 'busway'):
        return True
    return any(tags.get(k) == 'no' for k in CLOSED_KEYS)


def private(tags):
    return (tags.get('service') in LOCAL_SERVICE
            or any(tags.get(k) in PRIVATE for k in CLOSED_KEYS))


def speed(tags):
    text = tags.get('maxspeed', '')
    try:
        v = float(text.split()[0]) * (MPH if 'mph' in text else 1 / 3.6)
    except (ValueError, IndexError):
        v = DEFAULT_MPH.get(tags.get('highway'), 25) * MPH
    if tags.get('service') in ('parking_aisle', 'drive-through', 'driveway'):
        v = min(v, 8 * MPH)
    return max(v, 2.0)


def label(tags):
    name, ref = tags.get('name'), tags.get('ref')
    if name and ref:
        return '%s (%s)' % (name, ref)
    return name or ref or ''


def bearing(dx, dy):
    return math.degrees(math.atan2(dx, dy)) % 360.0


def turn_angle(before, after):
    """Degrees turned; right is positive."""
    return (after - before + 180.0) % 360.0 - 180.0


# ---------------------------------------------------------------- build

def build(src, dst):
    opener = gzip.open if str(src).endswith('.gz') else open
    with opener(src, 'rt', encoding='utf-8') as f:
        ways = json.load(f)['ways']
    ways = [w for w in ways if not closed(w['tags'])]
    lines = []
    uses = {}
    for w in ways:
        pts = []
        for e, n in w['points']:
            p = (round(e * 100), round(n * 100))
            if not pts or pts[-1] != p:
                pts.append(p)
        if len(pts) < 2:
            continue
        lines.append((w['tags'], pts))
        for p in pts:
            uses[p] = uses.get(p, 0) + 1
        for p in (pts[0], pts[-1]):
            uses[p] += 1

    nodes, names = {}, {'': 0}
    s = {name: array.array(code) for name, code in SECTIONS}
    e_speed, e_rank = [], []

    def node(p):
        if p not in nodes:
            nodes[p] = len(nodes)
            s['node_x'].append(p[0])
            s['node_y'].append(p[1])
        return nodes[p]

    for tags, pts in lines:
        flags = F_FWD | F_BACK
        one = tags.get('oneway')
        if one in ('yes', '1', 'true') or tags.get('junction') == 'roundabout':
            flags = F_FWD
        elif one == '-1':
            flags = F_BACK
        if tags.get('junction') in ('roundabout', 'circular'):
            flags |= F_RING
        if private(tags):
            flags |= F_PRIVATE
        v = speed(tags)
        rank = RANK.get(tags.get('highway', '').replace('_link', ''), 1)
        name = names.setdefault(label(tags), len(names))
        start = 0
        for i in range(1, len(pts)):
            if uses[pts[i]] < 2 and i != len(pts) - 1:
                continue
            part = pts[start:i + 1]
            start = i
            length = sum(math.dist(part[k], part[k + 1]) for k in range(len(part) - 1)) / 100
            s['e_a'].append(node(part[0]))
            s['e_b'].append(node(part[-1]))
            s['e_p0'].append(len(s['px']))
            s['e_n'].append(len(part))
            s['px'].extend(p[0] for p in part)
            s['py'].extend(p[1] for p in part)
            s['e_len'].append(length)
            s['e_time'].append(length / v)
            s['e_flags'].append(flags)
            s['e_name'].append(name)
            e_speed.append(v)
            e_rank.append(rank)

    ne, nn = len(s['e_a']), len(nodes)
    out = [[] for _ in range(nn)]          # directed edges leaving each node
    arms = [[] for _ in range(nn)]         # edges touching each node
    for e in range(ne):
        a, b, fl = s['e_a'][e], s['e_b'][e], s['e_flags'][e]
        arms[a].append(e)
        arms[b].append(e)
        if fl & F_FWD:
            out[a].append(2 * e)
        if fl & F_BACK:
            out[b].append(2 * e + 1)

    def heading(de, at_end):
        e = de >> 1
        p0, n = s['e_p0'][e], s['e_n'][e]
        idx = list(range(p0, p0 + n))
        if de & 1:
            idx.reverse()
        if at_end:
            idx.reverse()
        x0, y0 = s['px'][idx[0]], s['py'][idx[0]]
        for i in idx[1:]:
            x, y = s['px'][i], s['py'][i]
            if math.hypot(x - x0, y - y0) >= 1200:
                break
        return bearing(x0 - x, y0 - y) if at_end else bearing(x - x0, y - y0)

    succ = []
    for de in range(2 * ne):
        e = de >> 1
        fl = s['e_flags'][e]
        rows = []
        if fl & (F_BACK if de & 1 else F_FWD):
            v = s['e_a'][e] if de & 1 else s['e_b'][e]
            h_in = heading(de, True)
            onward = [d for d in out[v] if d != de ^ 1]
            for d in onward:
                nxt = d >> 1
                nfl = s['e_flags'][nxt]
                cost = 0.0
                angle = turn_angle(h_in, heading(d, False))
                if nfl & F_RING and not fl & F_RING:
                    cost += ROUNDABOUT
                elif not fl & F_RING and len(arms[v]) > 2:
                    if max(e_rank[x] for x in arms[v] if x != e) > e_rank[e]:
                        cost += GIVE_WAY
                    if angle > 45:
                        cost += RIGHT_TURN
                    elif angle < -45:
                        cost += LEFT_TURN
                if abs(angle) > 150:
                    cost += U_TURN
                rows.append((d, cost))
            stuck = not onward or (not fl & F_PRIVATE and
                                   all(s['e_flags'][d >> 1] & F_PRIVATE for d in onward))
            if stuck and (de ^ 1) in out[v]:
                rows.append((de ^ 1, U_TURN))
        succ.append(rows)

    s['s0'].append(0)
    for rows in succ:
        for d, c in rows:
            s['s_to'].append(d)
            s['s_cost'].append(c)
        s['s0'].append(len(s['s_to']))

    _usable(s, succ, ne)
    _landmarks(s, out, nn)

    text = json.dumps(sorted(names, key=names.get)).encode('utf-8')
    head = json.dumps({'names': len(text), 'sizes': [len(s[n]) for n, _ in SECTIONS],
                       'order': sys.byteorder}).encode('ascii')
    with open(dst, 'wb') as f:
        f.write(MAGIC + struct.pack('<I', len(head)) + head + text)
        for n, _ in SECTIONS:
            s[n].tofile(f)


def _usable(s, succ, ne):
    """Mark the directed edges a trip can start on, and those it can end on.

    A state is (directed edge, phase). Phase 0 is the private first part,
    1 the public roads, 2 the private last part."""
    fl = s['e_flags']

    def states(de, phase):
        for d, _ in succ[de]:
            if fl[d >> 1] & F_PRIVATE:
                yield d, 0 if phase == 0 else 2
            elif phase < 2:
                yield d, 1

    pub = [de for de in range(2 * ne)
           if not fl[de >> 1] & F_PRIVATE and fl[de >> 1] & (F_BACK if de & 1 else F_FWD)]
    forward = {(d, 1): list(states(d, 1)) for d in pub}
    todo = list(forward)
    for de in range(2 * ne):
        if fl[de >> 1] & F_PRIVATE and fl[de >> 1] & (F_BACK if de & 1 else F_FWD):
            todo += [(de, 0), (de, 2)]
    for st in todo:
        forward[st] = list(states(*st))
    back = {}
    for st, nxt in forward.items():
        for n in nxt:
            back.setdefault(n, []).append(st)

    def reach(starts, graph, allowed=None):
        seen = set(starts)
        stack = list(seen)
        while stack:
            for n in graph.get(stack.pop(), ()):
                if n not in seen and (allowed is None or n[1] == allowed):
                    seen.add(n)
                    stack.append(n)
        return seen

    # the main network: the largest set of public edges that can all reach each other
    left = {(d, 1) for d in pub}
    main = set()
    while len(left) > len(main):
        first = next(iter(left))
        group = reach([first], forward, 1) & reach([first], back, 1)
        left -= group
        if len(group) > len(main):
            main = group
    s['ok'] = array.array('B', bytes(2 * ne))
    for d, phase in reach(main, back):
        if phase != 2:
            s['ok'][d] |= SRC_OK
    for d, phase in reach(main, forward):
        if phase != 0:
            s['ok'][d] |= DST_OK


def _landmarks(s, out, nn, count=6):
    """Travel times from and to a few far corners, for the A* estimate."""
    fwd = [[] for _ in range(nn)]
    rev = [[] for _ in range(nn)]
    for u in range(nn):
        for de in out[u]:
            e = de >> 1
            v = s['e_a'][e] if de & 1 else s['e_b'][e]
            fwd[u].append((v, s['e_time'][e]))
            rev[v].append((u, s['e_time'][e]))

    def dijkstra(graph, src):
        dist = [math.inf] * nn
        dist[src] = 0.0
        heap = [(0.0, src)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            for v, w in graph[u]:
                if d + w < dist[v]:
                    dist[v] = d + w
                    heapq.heappush(heap, (d + w, v))
        return dist

    cx = sum(s['node_x']) / nn
    cy = sum(s['node_y']) / nn
    seed = min(range(nn), key=lambda i: math.hypot(s['node_x'][i] - cx, s['node_y'][i] - cy))
    a, b = dijkstra(fwd, seed), dijkstra(rev, seed)
    main = [i for i in range(nn) if a[i] < math.inf and b[i] < math.inf]
    best = [a[i] for i in range(nn)]
    frm, to = [], []
    for _ in range(count):
        lm = max(main, key=best.__getitem__)
        frm.append(dijkstra(fwd, lm))
        to.append(dijkstra(rev, lm))
        best = [min(best[i], frm[-1][i]) for i in range(nn)]
    s['lm_from'] = array.array('f', (frm[k][i] for i in range(nn) for k in range(count)))
    s['lm_to'] = array.array('f', (to[k][i] for i in range(nn) for k in range(count)))


# ---------------------------------------------------------------- load

_nav = None


class Nav:
    pass


def load(path):
    global _nav
    with open(path, 'rb') as f:
        if f.read(len(MAGIC)) != MAGIC:
            raise ValueError('not a route file: %s' % path)
        head = json.loads(f.read(struct.unpack('<I', f.read(4))[0]))
        nav = Nav()
        nav.names = json.loads(f.read(head['names']))
        for (name, code), size in zip(SECTIONS, head['sizes']):
            a = array.array(code)
            a.fromfile(f, size)
            if head['order'] != sys.byteorder:
                a.byteswap()
            setattr(nav, name, a)
    s0, to, cost = nav.s0, nav.s_to.tolist(), nav.s_cost.tolist()
    nav.succ = [tuple(zip(to[s0[i]:s0[i + 1]], cost[s0[i]:s0[i + 1]]))
                for i in range(len(s0) - 1)]
    nav.k = len(nav.lm_from) // len(nav.node_x)
    grid = {}
    px, py = nav.px, nav.py
    for e in range(len(nav.e_a)):
        p0 = nav.e_p0[e]
        for i in range(p0, p0 + nav.e_n[e] - 1):
            x0, x1 = px[i] // 10000, px[i + 1] // 10000
            y0, y1 = py[i] // 10000, py[i + 1] // 10000
            if x0 == x1 and y0 == y1:
                grid.setdefault((x0, y0), []).append((e, i))
                continue
            for x in range(min(x0, x1), max(x0, x1) + 1):
                for y in range(min(y0, y1), max(y0, y1) + 1):
                    grid.setdefault((x, y), []).append((e, i))
    nav.grid = grid
    _nav = nav
    return nav


# ---------------------------------------------------------------- find

def _snap(nav, east, north, need, heading=None):
    """Nearest usable road: (edge, point index, fraction, x, y, distance) or None."""
    x, y = east * 100, north * 100
    cx, cy = int(x // 10000), int(y // 10000)
    px, py, ok = nav.px, nav.py, nav.ok
    best, found = 1e18, None
    for ring in range(0, 7):                 # up to about 600 m
        if best <= (ring - 1) * 10000:
            break
        for gx in range(cx - ring, cx + ring + 1):
            for gy in range(cy - ring, cy + ring + 1):
                if max(abs(gx - cx), abs(gy - cy)) != ring:
                    continue
                for e, i in nav.grid.get((gx, gy), ()):
                    if not (ok[2 * e] | ok[2 * e + 1]) & need:
                        continue
                    ax, ay = px[i], py[i]
                    dx, dy = px[i + 1] - ax, py[i + 1] - ay
                    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
                    d = math.hypot(x - ax - t * dx, y - ay - t * dy)
                    score = d
                    if heading is not None:  # prefer the road the car is lined up with
                        off = abs(turn_angle(heading, bearing(dx, dy)))
                        fl = nav.e_flags[e]
                        if fl & F_FWD and fl & F_BACK:
                            off = min(off, 180 - off)
                        elif fl & F_BACK:
                            off = 180 - off
                        score += off / 90 * 600
                    if score < best:
                        best = score
                        found = (e, i, t, ax + t * dx, ay + t * dy, d / 100)
    return found


def _along(nav, snap):
    """Metres from the start of the edge to the snapped point."""
    e, i, t = snap[0], snap[1], snap[2]
    px, py, p0 = nav.px, nav.py, nav.e_p0[e]
    m = sum(math.hypot(px[k + 1] - px[k], py[k + 1] - py[k]) for k in range(p0, i))
    return (m + t * math.hypot(px[i + 1] - px[i], py[i + 1] - py[i])) / 100


def find(east, north, heading, to_east, to_north):
    steps = find_steps(east, north, heading, to_east, to_north, slice_s=math.inf)
    while True:
        try:
            next(steps)
        except StopIteration as done:
            return done.value


def find_steps(east, north, heading, to_east, to_north, slice_s=SLICE):
    """Yields None while working; the route (or None) is StopIteration.value."""
    nav = _nav
    clock = time.perf_counter
    due = clock() + slice_s
    src = _snap(nav, east, north, SRC_OK, heading)
    if clock() > due:
        yield
        due = clock() + slice_s
    dst = _snap(nav, to_east, to_north, DST_OK)
    if src is None or dst is None:
        return None
    if clock() > due:
        yield
        due = clock() + slice_s

    e_flags, e_time, e_len, e_a, e_b = nav.e_flags, nav.e_time, nav.e_len, nav.e_a, nav.e_b
    succ, ok = nav.succ, nav.ok
    se, de_ = src[0], dst[0]
    s_at = min(1.0, _along(nav, src) / max(e_len[se], 1e-9))
    d_at = min(1.0, _along(nav, dst) / max(e_len[de_], 1e-9))

    # where the trip can finish: directed edge -> time along it to the point
    goals = {}
    for d, part in ((2 * de_, d_at), (2 * de_ + 1, 1 - d_at)):
        if ok[d] & DST_OK:
            goals[d] = part * e_time[de_]

    k, lm_from, lm_to = nav.k, nav.lm_from, nav.lm_to
    targets = []
    for d, part in goals.items():
        t = e_b[de_] if d & 1 else e_a[de_]
        targets.append((t, part, lm_from[t * k:t * k + k].tolist(),
                        lm_to[t * k:t * k + k].tolist()))
    tx, ty = dst[3], dst[4]
    node_x, node_y = nav.node_x, nav.node_y
    estimates = {}

    def estimate(v):
        h = estimates.get(v)
        if h is None:
            vf = lm_from[v * k:v * k + k]
            vt = lm_to[v * k:v * k + k]
            h = 1e9
            for _, part, tf, tt in targets:
                low = 0.0
                for a, b, c, d in zip(tf, vf, vt, tt):
                    x = a - b
                    if low < x < 1e7:
                        low = x
                    x = c - d
                    if low < x < 1e7:
                        low = x
                if low + part < h:
                    h = low + part
            straight = math.hypot(node_x[v] - tx, node_y[v] - ty) / 100 / MAX_SPEED
            estimates[v] = h = max(h, straight)
        return h

    # state = directed edge * 3 + phase; the cost is at the end of that edge
    g, parent, heap, done = {}, {}, [], set()
    both = [d for d, f in ((2 * se, F_FWD), (2 * se + 1, F_BACK))
            if e_flags[se] & f and ok[d] & SRC_OK]
    turned = {}
    for d in both:
        along = src[1], src[1] + 1
        dx = nav.px[along[1]] - nav.px[along[0]]
        dy = nav.py[along[1]] - nav.py[along[0]]
        if d & 1:
            dx, dy = -dx, -dy
        turned[d] = abs(turn_angle(heading, bearing(dx, dy))) > 90
        extra = START_TURN if turned[d] else 0.0
        phase = 0 if e_flags[se] & F_PRIVATE else 1
        part = s_at if d & 1 else 1 - s_at
        st = d * 3 + phase
        g[st] = part * e_time[se] + extra
        parent[st] = None
        heapq.heappush(heap, (g[st] + estimate(e_a[se] if d & 1 else e_b[se]), g[st], st))
        if d in goals:
            ahead = (s_at - d_at) if d & 1 else (d_at - s_at)
            if ahead >= 0:
                cost = ahead * e_time[se] + extra
                heapq.heappush(heap, (cost, cost, -1 - d))

    direct = {-1 - d: None for d in goals}
    final = None
    count = 0
    while heap:
        _, cost, st = heapq.heappop(heap)
        if st < 0:
            final = st
            break
        if st in done:
            continue
        done.add(st)
        count += 1
        if not count & 7 and clock() > due:
            yield
            due = clock() + slice_s
        d, phase = divmod(st, 3)
        for nd, turn in succ[d]:
            e = nd >> 1
            if e_flags[e] & F_PRIVATE:
                np_ = 0 if phase == 0 else 2
            elif phase < 2:
                np_ = 1
            else:
                continue
            c = cost + turn
            part = goals.get(nd)
            if part is not None and np_ != 0 or part is not None and e_flags[se] & F_PRIVATE:
                key = -1 - nd
                if direct[key] is None or c + part < direct[key][0]:
                    direct[key] = (c + part, st)
                    heapq.heappush(heap, (c + part, c + part, key))
            ns = nd * 3 + np_
            c += e_time[e]
            if ns not in g or c < g[ns]:
                g[ns] = c
                parent[ns] = st
                v = e_a[e] if nd & 1 else e_b[e]
                heapq.heappush(heap, (c + estimate(v), c, ns))
    if final is None:
        return None
    yield
    due = clock() + slice_s

    last = -1 - final
    path = [last]
    st = direct[final][1] if direct[final] and direct[final][0] == cost else None
    while st is not None:
        path.append(st // 3)
        st = parent[st]
    path.reverse()

    # the points, and the distance along the route at every junction passed
    pts, dist, joins = [], [], []

    def add(x, y):
        if pts:
            step = math.hypot(x - pts[-1][0], y - pts[-1][1])
            if step < 0.005:
                return
            dist.append(dist[-1] + step)
        else:
            dist.append(0.0)
        pts.append((x, y))

    px, py = nav.px, nav.py
    for n, d in enumerate(path):
        e = d >> 1
        p0, num = nav.e_p0[e], nav.e_n[e]
        # positions count along the edge in the way it is driven
        lo, hi = 0.0, float(num - 1)
        if n == 0:
            lo = src[1] - p0 + src[2]
            if d & 1:
                lo = num - 1 - lo
        if n == len(path) - 1:
            hi = dst[1] - p0 + dst[2]
            if d & 1:
                hi = num - 1 - hi

        def point(i):
            j = p0 + (num - 1 - i if d & 1 else i)
            return px[j] / 100, py[j] / 100

        def between(pos):
            i = min(int(pos), num - 2)
            (ax, ay), (bx, by), t = point(i), point(i + 1), pos - i
            return ax + (bx - ax) * t, ay + (by - ay) * t

        add(*between(lo))
        for i in range(int(lo) + 1, math.ceil(hi)):
            add(*point(i))
        add(*between(max(hi, lo)))
        if n < len(path) - 1:
            joins.append(dist[-1])
        if clock() > due:
            yield
            due = clock() + slice_s
    if len(pts) == 1:
        pts.append(pts[0])
        dist.append(0.0)

    yield
    # a start at the very end of a piece may set off on another one, which needs no turning
    first = bearing(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1])
    turn_first = turned.get(path[0], False) and abs(turn_angle(heading, first)) >= 75
    turns = yield from _turns(nav, path, joins, pts, dist, turn_first, slice_s)
    yield
    due = clock() + slice_s

    cells = {}
    for i in range(len(pts) - 1):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        for x in range(int((min(ax, bx) - 20) // 40), int((max(ax, bx) + 20) // 40) + 1):
            for y in range(int((min(ay, by) - 20) // 40), int((max(ay, by) + 20) // 40) + 1):
                cells.setdefault((x, y), []).append(i)
        if not i & 7 and clock() > due:
            yield
            due = clock() + slice_s
    return {'points': pts, 'metres': dist[-1], 'seconds': cost, 'turns': turns,
            '_dist': dist, '_cells': cells, '_ats': [t['at'] for t in turns], '_last': 0.0}


def _point_at(pts, dist, m):
    i = max(0, min(bisect.bisect_right(dist, m) - 1, len(pts) - 2))
    span = dist[i + 1] - dist[i]
    t = max(0.0, min(1.0, (m - dist[i]) / span)) if span else 0.0
    (ax, ay), (bx, by) = pts[i], pts[i + 1]
    return ax + (bx - ax) * t, ay + (by - ay) * t


def _change(pts, dist, first, last, reach=15.0):
    """Turn from the way one comes into `first` to the way one leaves `last`."""
    end = dist[-1]
    a, b = _point_at(pts, dist, max(0.0, first - reach)), _point_at(pts, dist, first)
    c, d = _point_at(pts, dist, last), _point_at(pts, dist, min(end, last + reach))
    if first < 1.0 or end - last < 1.0:
        return None
    return turn_angle(bearing(b[0] - a[0], b[1] - a[1]), bearing(d[0] - c[0], d[1] - c[1]))


def kind_of(angle):
    side = 'right' if angle > 0 else 'left'
    a = abs(angle)
    if a < 20:
        return 'straight on'
    if a < 50:
        return 'slight ' + side
    if a < 135:
        return side
    if a < 165:
        return 'sharp ' + side
    return 'turn round'


def _turns(nav, path, joins, pts, dist, turn_first, slice_s):
    clock = time.perf_counter
    due = clock() + slice_s
    name = [nav.names[nav.e_name[d >> 1]] for d in path]
    ring = [bool(nav.e_flags[d >> 1] & F_RING) for d in path]
    events = []             # ('turn', from, to, name) or ('ring', from, to, name, exit)
    if turn_first:
        events.append(('start', 0.0, 0.0, name[0]))
    i = 0
    n = len(path)
    while i < n:
        if clock() > due:
            yield
            due = clock() + slice_s
        if ring[i]:
            entry = joins[i - 1] if i else 0.0
            exits = 0
            j = i
            while j < n and ring[j]:
                leaving = j + 1 < n and not ring[j + 1]
                public = any(not nav.e_flags[d >> 1] & (F_RING | F_PRIVATE)
                             for d, _ in nav.succ[path[j]])
                if leaving or (public and j + 1 < n):
                    exits += 1
                j += 1
            if j < n:
                events.append(('ring', entry, joins[j - 1], name[j], exits))
            else:
                events.append(('ring', entry, dist[-1], name[-1], None))
            i = j
            continue
        if i + 1 < n and not ring[i + 1]:
            at = joins[i]
            d, nd = path[i], path[i + 1]
            if nd == d ^ 1:
                events.append(('uturn', at, at, name[i + 1]))
            else:
                others = [o for o, _ in nav.succ[d] if o != nd and o != d ^ 1]
                if others and _needs_telling(nav, d, nd, others, name[i], name[i + 1]):
                    events.append(('turn', at, at, name[i + 1], name[i]))
        i += 1

    groups = []
    for ev in events:
        if groups and ev[1] - groups[-1][-1][2] <= JUNCTION_GROUP:
            prev = groups[-1]
            # two roundabouts close together keep one instruction each
            if not (ev[0] == 'ring' and any(p[0] == 'ring' for p in prev)):
                prev.append(ev)
                continue
        groups.append([ev])

    turns = []
    for group in groups:
        if clock() > due:
            yield
            due = clock() + slice_s
        first, last, road = group[0][1], group[-1][2], group[-1][3]
        rings = [ev for ev in group if ev[0] == 'ring']
        if rings:
            turns.append({'at': rings[0][1], 'kind': 'roundabout', 'exit': rings[0][4],
                          'road': road})
            continue
        if group[0][0] == 'start':
            turns.append({'at': 0.0, 'kind': 'turn round', 'exit': None, 'road': road})
            continue
        angle = _change(pts, dist, first, last)
        if angle is None:
            continue
        if any(ev[0] == 'uturn' for ev in group):
            kind = 'turn round'
        else:
            kind = kind_of(angle)
        came_from = next((ev[4] for ev in group if ev[0] == 'turn'), None)
        if kind == 'straight on' and came_from == road:
            continue
        turns.append({'at': first, 'kind': kind, 'exit': None, 'road': road})
    turns.append({'at': dist[-1], 'kind': 'arrive', 'exit': None, 'road': name[-1]})
    return turns


def _node_heading(nav, de, at_end):
    e = de >> 1
    p0, n = nav.e_p0[e], nav.e_n[e]
    back = bool(de & 1) != at_end           # walk the stored points from the far end
    first = p0 + n - 1 if back else p0
    step = -1 if back else 1
    px, py = nav.px, nav.py
    x0, y0 = px[first], py[first]
    for k in range(1, n):
        x, y = px[first + k * step], py[first + k * step]
        if (x - x0) ** 2 + (y - y0) ** 2 >= 1200 ** 2:
            break
    return bearing(x0 - x, y0 - y) if at_end else bearing(x - x0, y - y0)


def _needs_telling(nav, d, nd, others, name, new_name):
    h = _node_heading(nav, d, True)
    mine = turn_angle(h, _node_heading(nav, nd, False))
    same = bool(name) and name == new_name
    public = [o for o in others if not nav.e_flags[o >> 1] & F_PRIVATE
              or nav.e_flags[nd >> 1] & F_PRIVATE]
    if same and abs(mine) < 60 and not any(
            nav.names[nav.e_name[o >> 1]] == name for o in public):
        return False                        # the road goes round a bend
    if abs(mine) >= 45:
        return True
    for o in public:                        # a fork: another way looks as straight
        theirs = abs(turn_angle(h, _node_heading(nav, o, False)))
        if theirs < abs(mine) + 15 and theirs < 50:
            return True
    return False


# ---------------------------------------------------------------- where

def where(route, east, north):
    """(metres along, metres away, next turn dict or None)."""
    pts, dist = route['points'], route['_dist']
    near = route['_cells'].get((int(east // 40), int(north // 40)))
    last = route['_last']
    best_d, best_a, best_score = 1e18, 0.0, 1e18
    if near:
        for i in near:
            ax, ay = pts[i]
            bx, by = pts[i + 1]
            dx, dy = bx - ax, by - ay
            sq = dx * dx + dy * dy
            t = ((east - ax) * dx + (north - ay) * dy) / sq if sq else 0.0
            t = 0.0 if t < 0.0 else 1.0 if t > 1.0 else t
            ex, ey = east - ax - t * dx, north - ay - t * dy
            d = math.sqrt(ex * ex + ey * ey)
            a = dist[i] + t * (dist[i + 1] - dist[i])
            # where the route passes a place twice, stay on the pass we were on
            score = d if last - 30 <= a <= last + 200 else d + 8
            if score < best_score:
                best_d, best_a, best_score = d, a, score
    if best_d > 20:                          # off the route: a rough answer, quickly
        step = max(1, len(pts) // 32)
        for i in range(0, len(pts), step):
            d = math.hypot(east - pts[i][0], north - pts[i][1])
            if d < best_d:
                best_d, best_a = d, dist[i]
    else:
        route['_last'] = best_a
    j = bisect.bisect_right(route['_ats'], best_a + 1.0)
    turns = route['turns']
    return best_a, best_d, turns[min(j, len(turns) - 1)] if turns else None


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'roads.json.gz',
          sys.argv[2] if len(sys.argv) > 2 else 'route.bin')
