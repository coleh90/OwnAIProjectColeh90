"""l4: an hour of traffic with lights that change and cars that obey them (job 30).   python3 l4_run.py 0800 [seconds to keep 3600] [share of the trips 1.0] [seed]   -> work/sim_0800.npz, work/shown_0800.json

SUMO drives the cars, half a second at a time.  This script plays the policeman: it moves the buses to where the timetable has them and works the lights.
Lights.  Every controller of plans.py looks once a second at its roads (cars within 110 m of a line, as loops in the road would tell), at the space behind the junction and at the timetable:
  - a bus that will cross a line in T seconds has green by then, and early enough for the cars before it to be gone (6 s and 2.1 s a car); no stage begins that couldn't be over in time;
  - the big roundabouts and the lights between them run in step, 60 s a round, with the times of l3_plan.py; after a bus they fall into step again;
  - elsewhere a stage lasts at least its shortest time, goes on while cars come, and ends for a longer queue or after its longest time; a round takes 60 to 90 s;
  - a ring whose waiting room is nearly full gets green at once, and nobody is let into a full one.
Crossings for walkers turn red for 20 s every two to four minutes, in a gap of the traffic if one comes within 15 s."""
import array, collections, json, math, os, random, re, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import l1_lines as L1, plans
import libsumo as S
from libsumo import constants as K
WORK = L1.WORK; NET2 = os.path.join(WORK, 'lights.net.xml'); WARM, DT = int(os.environ.get('WARM', 1200)), .5; HOW = json.loads(os.environ.get('HOW') or '{}'); START = L1.START; REACH = 110.0; SLOW = float(os.environ.get('SLOW', '2.0'))          # m/s
CAP = json.loads(os.environ.get('CAP') or '{}')          # junction -> share of the count that its lights can pass; of the journeys through it no more are taken, in the rest of the town as many as asked for
LESS = json.loads(os.environ.get('LESS') or '{"twin_bridges/s8.0": 0.12, "martins_heron/s4.0": 0.1}')          # where the lights can't pass all who come: this share of those cars stays at home
def kinds():
    """vtypes.add.xml with drivers who brake gently (3 m/s2 instead of 4) and keep an even foot (sigma 0.15 instead of 0.4): with these the fewest cars got stuck and the fewest braked hard.
    A second to the car before them instead of 1.2 s: about 1800 cars an hour and lane pass a green light then, which is what British lights are planned with; with 1.2 s it was 1500 and Twin Bridges filled up"""
    s = open(os.path.join(HERE, 'vtypes.add.xml')).read().replace('lcStrategic="2"', os.environ.get('LC') or 'lcStrategic="2"').replace(' tau="1.2"', ' tau="%s"' % (os.environ.get('TAU') or '1.0')).replace(' decel="4.0"', ' decel="%s"' % (os.environ.get('DECEL') or '3.0')).replace(' sigma="0.4"', ' sigma="%s"' % (os.environ.get('SIGMA') or '0.15')); f = os.path.join(WORK, 'vtypes.xml'); open(f, 'w').write(s); return f
def trips(label, end, share, seed=5):
    """the trips of 40 minutes twice over, the second time shuffled, so that the same cars don't meet again; and those that are on the way when it begins"""
    q = random.Random(seed); V = re.findall(r'<vehicle id="([^"]+)" ([^>]*?)depart="([\d.]+)"([^>]*)>\s*<route edges="([^"]+)"', open(os.path.join(WORK, '%s.rou.xml' % label)).read()); stay = {}; n0 = len(V)
    for g in json.load(open(os.path.join(WORK, 'groups.json')))['groups']:
        for l in g['links'] if g['id'] in LESS else (): stay[l[0].rsplit('_', 1)[0], l[1].rsplit('_', 1)[0]] = LESS[g['id']]
    lit = {}
    for g in json.load(open(os.path.join(WORK, 'groups.json')))['groups']:
        for l in g['links'] if CAP.get(g['site'], 9.0) < share else (): lit[l[0].rsplit('_', 1)[0], l[1].rsplit('_', 1)[0]] = g['site']
    n1 = len(V); where = [list(dict.fromkeys(lit[p] for p in zip(E, E[1:]) if p in lit)) for E in (v[4].split() for v in V)]; through = collections.Counter(c for w in where for c in w); f = dict.fromkeys(through, 1.0)
    for _ in range(100 if f else 0):          # a journey may meet two or three full junctions: factors for each of them, so that every one gets just what it can pass, and not less
        got = dict.fromkeys(f, 0.0)
        for w in where:
            x = share * math.prod(f[c] for c in w)
            for c in w: got[c] += x
        for c in f: f[c] = min(1.0, f[c] * CAP[c] * through[c] / got[c])
    V = [v for v, w in zip(V, where) if not w or q.random() < math.prod(f[c] for c in w)]; print('%d of %d trips left out because a junction on their way is full: %s' % (n1 - len(V), n1, CAP)); n0 = len(V)
    V = [v for v in V if not any(q.random() < stay[p] for E in [v[4].split()] for p in zip(E, E[1:]) if p in stay)]; print('%d of %d trips left out where the lights cannot pass them' % (n0 - len(V), n0))
    out = [(float(v[2]), v[0], v[1], v[3], v[4]) for v in V if v[0].startswith('early') and q.random() < share]; V = [v for v in V if not v[0].startswith('early')]
    for n in range(int(math.ceil(end / 2400.0))):
        D = [float(v[2]) for v in V]
        if n: q.shuffle(D)
        for v, d in zip(V, D):
            if share < 1 and q.random() > share: continue
            out.append((d + 2400.0 * n, '%s%s' % (v[0], '' if not n else '.%d' % n), v[1], v[3], v[4]))
    out.sort(); f = os.path.join(WORK, 'trips_%s.rou.xml' % label)
    with open(f, 'w') as h: h.write('<routes>\n'); [h.write('<vehicle id="%s" %sdepart="%.2f"%s><route edges="%s"/></vehicle>\n' % (i, a, d, b, e)) for d, i, a, b, e in out if d < end]; h.write('</routes>\n')
    return f, sum(o[0] < end for o in out)
class Roads:
    """for every group: the lanes before its line with their distance to it, and the room behind it"""
    def __init__(s, G):
        Y = json.load(open(os.path.join(WORK, 'ways.json'))); s.next = Y['next']; s.len = Y['length']; back = collections.defaultdict(list); s.G = G; ctl = {l: i for i, g in enumerate(G) for l in g['now']}
        for l, L in s.next.items():
            for q in L: back[q[1]].append((l, q[0], q[2]))
        s.before, s.behind, s.owner, s.ring, s.after, s.row = [], [], {}, [], [], []; s.into = {q[0]: l for l, L in s.next.items() for q in L if q[0]}; s.into.update(Y['second'])          # curve -> the lane before it (the second half of a turn: the first)
        for i, g in enumerate(G):
            for l in g['links'] + g['follow']: s.owner.setdefault(l[2], i)
        for i, g in enumerate(G):
            out = {}; row = {}; line = 999.0          # lane -> distance of its beginning from the line, and which lane at the line it leads to
            for l, off in g['now'].items(): out[l] = s.len[l] - off; row[l] = l
            for l0, off in g['now'].items():
                todo = [(l0, s.len[l0] - off)]; seen = set()
                while todo:
                    l, d = todo.pop()
                    if l in seen or d > REACH: continue
                    seen.add(l)
                    for u, via, n in back.get(l, ()):
                        if u in ctl and ctl[u] != i: line = min(line, d + n); continue          # up to the line before
                        if via: out[via] = max(out.get(via, 0), d + n); row.setdefault(via, l0)
                        out[u] = max(out.get(u, 0), d + n + s.len[u]); row.setdefault(u, l0); todo.append((u, d + n + s.len[u]))
            s.before.append(out); s.row.append(row); s.ring.append(line)          # metres of queue that fit into a lane between the line before and this one (999: a long road)
            room = {}; todo = [(l, 0.0) for l in g['now']]; seen = set(); nxt = set(); far = 45.0 if g['site'] in plans.STEP or HOW.get('oldroom') else 75.0
            while todo:
                l, d = todo.pop()
                if l in seen: continue
                seen.add(l)
                for q in s.next.get(l, ()):
                    if q[0]: room[q[0]] = q[2]
                    if d < far: room[q[1]] = q[3]
                    if q[1] in ctl: nxt.add(ctl[q[1]])
                    if q[1] not in ctl and d + q[2] + q[3] < far: todo.append((q[1], d + q[2] + q[3]))
            if far > 45.0: room = {q: m for q, m in room.items() if not q.startswith(':') and m > 12.0}          # at a crossroads the crossing itself is always full of those who have green just now: what counts is the road behind it
            s.behind.append(room); s.after.append(nxt - {i})
RING = set(); _head = {}; _shape = {}
def heading(e):
    """middle and direction of a road"""
    if e not in _head:
        P = S.lane.getShape(e + '_0'); a, b = P[0], P[-1]; n = math.hypot(b[0] - a[0], b[1] - a[1]); _head[e] = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (b[0] - a[0]) / n, (b[1] - a[1]) / n) if n > 1.0 else None
    return _head[e]
class Strays:
    """drivers who stand in the wrong lane at its very end, or come up to a red light in it: they follow the lane and find another way from there, as people do (SUMO's would stand there, beyond the line, until somebody lets them in, and nobody can)"""
    def __init__(s, R, stands=()):
        s.R = R; bus = set(json.load(open(os.path.join(WORK, 'exits.json'))).get('bus', [])); s.next = {l: [q for q in L if q[0] not in bus] for l, L in R.next.items()}; s.free = set(); s.shut = []; s.asked = set(); s.round_ = 0; s.q = random.Random(1); s.on = {q[0]: q[1] for L in R.next.values() for q in L if q[0]}
        for a, b, l, p, i in stands: s.shut.append((a, b, (s.on.get(l, l)).rsplit('_', 1)[0]))
        Y = json.load(open(os.path.join(WORK, 'ways.json')))['second']; s.on.update({w: s.on[v] for w, v in Y.items() if v in s.on}); s.second = {v: w for w, v in Y.items()}; s.slow = {}; s.live = {}; s.n = 0; s.where = collections.Counter()
    def look(s, v, l, p, w, red):
        if w > 1.0: s.slow.pop(v, None); s.free.discard(v); return
        n = s.slow[v] = s.slow.get(v, 0) + 1
        if n >= 3 and n % 2 and not red and s.R.len.get(l, 99.0) - p < 15.0 and s.mend(v, l, p) is False: s.free.add(v)          # (at red it was done when he came, or he stands beyond the line and waits for green)
        if n % 8 == 0 and not red:          # behind a bus that stands: over to the lane beside
            a = S.vehicle.getLeader(v, 15.0)
            if a and a[0] in s.buses: s.free.add(v)
    def round_about(s, clock, V):
        """who is on his way to a road that a bus blocks for longer looks for another way, if that is quicker than waiting"""
        for n, (a, b, e) in enumerate(s.shut):
            if not a - 30.0 < clock < b - 20.0: continue
            for v in V:
                if (v, n) in s.asked or v in s.buses: continue
                E = S.vehicle.getRoute(v); k = S.vehicle.getRouteIndex(v)
                if e not in E[k + 2:]: continue
                there = clock + S.vehicle.getDrivingDistance(v, e, .1) / 11.0; s.asked.add((v, n))
                if there > b - 5.0 or there < a - 5.0 or there < clock: continue          # (or he comes too early or too late to be held up)
                S.vehicle.setAdaptedTraveltime(v, e, b - there + 10.0, 0, 1e6); S.vehicle.rerouteTraveltime(v, False); s.round_ += S.vehicle.getRoute(v) != E
    def round_here(s, E, k, R):
        """would he turn round on the spot, at a place that is no roundabout?  He comes back within 60 m on the other side of the road that he came by"""
        A = []; d = 0.0
        for e in reversed(E[:k + 1]):          # the last road of some length before the junction
            if s.R.len.get(e + '_0', 0.0) > 8.0: A.append(e)
            if len(A) > 1: break
        for e in R[:14]:
            if d > 90.0: break
            for a in A:
                u, w = heading(a), heading(e)
                if u and w and u[2] * w[2] + u[3] * w[3] < -.9 and math.hypot(u[0] - w[0], u[1] - w[1]) < 45.0 and e not in RING: return True
            d += s.R.len.get(e + '_0', 0.0)
        return False
    def loops(s, l, R):
        """would he drive once round the middle of a crossroads, across his own way, to turn left from the lane for turning right?"""
        shape = lambda q: _shape.get(q) or _shape.setdefault(q, list(S.lane.getShape(q))); P = shape(l)[-2:]; d = 0.0
        for e in R[:14]:
            N = [q for q in s.next.get(l, ()) if q[1].rsplit('_', 1)[0] == e]
            if not N or d > 90.0: break
            for w in (N[0][0], s.second.get(N[0][0])): P = P + (shape(w) if w else [])
            l = N[0][1]; P = P + shape(l); d += N[0][2] + N[0][3]
        Q = [P[0]] + [b for a, b in zip(P, P[1:]) if math.hypot(a[0] - b[0], a[1] - b[1]) > .3]; side = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return any(side(Q[i], Q[i + 1], Q[j]) * side(Q[i], Q[i + 1], Q[j + 1]) < 0 and side(Q[j], Q[j + 1], Q[i]) * side(Q[j], Q[j + 1], Q[i + 1]) < 0 for i in range(len(Q) - 3) for j in range(i + 2, len(Q) - 1))
    def mend(s, v, l, p, short=15.0):
        E = S.vehicle.getRoute(v); k = S.vehicle.getRouteIndex(v); edge = lambda q: q.rsplit('_', 1)[0]
        if k < 0: return
        d = s.R.len.get(l, 0.0) - p; now = k
        if l.startswith(':'):
            l = s.on.get(l)
            if l is None or k + 1 >= len(E) or edge(l) != E[k + 1]: return
            k += 1; d += s.R.len[l]
        todo = [(l, k, d)]; dead = None
        if short is None: todo = []; dead = (l, k) if k + 1 < len(E) and not any(edge(q[1]) == E[k + 1] for q in s.next.get(l, ())) else None          # only this lane is asked
        if short is None and dead is None: return
        while todo:
            l, k, d = todo.pop()
            if d > short or k + 1 >= len(E): return          # there is still room to change lanes, or it arrives here
            N = [q for q in s.next.get(l, ()) if edge(q[1]) == E[k + 1]]
            if not N: dead = dead or (l, k); continue
            todo += [(q[1], k + 1, d + q[2] + q[3]) for q in N]
        l, k = dead; best = None
        if not s.next.get(l): return False          # the lane ends in nothing
        for goal in [E[-1]] + [S.vehicle.getRoute(u)[-1] for S_ in [sorted(u for u in s.slow if u in s.live)] for u in s.q.sample(S_, min(8, len(S_)))]:          # (there may be no way from here to where he wants to go: then to where somebody else goes)
            for q in s.next[l]:
                try: r = S.simulation.findRoute(edge(q[1]), goal)
                except Exception: continue
                if set(r.edges[:12]) & set(E[max(0, k - 5):k + 1]) or s.round_here(E, k, r.edges) or s.loops(l, r.edges): continue          # not round and round on a crossroads
                if len(r.edges) and (best is None or r.travelTime < best[0]): best = (r.travelTime, list(r.edges))
            if best: break
        if best:
            try: S.vehicle.setRoute(v, list(E[now:k + 1]) + best[1]); s.n += 1; s.where[l] += 1; s.slow[v] = 0; return True
            except Exception as x: bad_bus['stray: ' + re.sub(r"'[^']*'", '..', str(x))[:80]] += 1
        return False
class Bus:
    """one piece of a bus's way, moved by hand; put in anew whenever SUMO loses it"""
    def __init__(s, b, R): s.b = b; s.R = R; s.k = 0; s.id = None; s.n = 0; s.v = 0.0; s.last = None; s.e = 0
    def road(s, l):
        while l.startswith(':') and l in s.R.into: l = s.R.into[l]
        return l.rsplit('_', 1)[0]
    def route(s, k): return s.b['edges'][s.e:]
    def at(s, clock):
        T, b = s.b['t'], s.b; k = s.k
        while k < len(T) - 2 and T[k + 1] <= clock: k += 1
        s.k = k; j = min(k + 1, len(T) - 1); f = min(1.0, max(0.0, (clock - T[k]) / max(T[j] - T[k], 1e-3))); l, p = b['lane'][k], b['pos'][k]
        if b['lane'][j] == l: p += f * (b['pos'][j] - p)
        elif f > .5: l, p = b['lane'][j], b['pos'][j]; k = j
        return l, min(p, s.R.len.get(l, 1e9) - .01), k
    def move(s, clock):
        l, p, k = s.at(clock); E = s.b['edges']; e = s.road(l)
        if E[s.e] != e and e in E[s.e:]: s.e = E.index(e, s.e)
        if s.last and s.last[0] == l: s.v = max(0.0, (p - s.last[1]) / DT)
        s.last = (l, p)
        for again in (0, 1):
            try:
                if s.id is None:
                    s.n += 1; i = '%s.%d' % (s.b['id'], s.n); S.route.add('r' + i, s.route(k)); S.vehicle.add(i, 'r' + i, typeID='bus', depart='now', departPos='0', departSpeed='0'); s.id = i; S.vehicle.setLength(i, s.b['len']); S.vehicle.setWidth(i, s.b['wid']); S.vehicle.setSpeedMode(i, 0); S.vehicle.setLaneChangeMode(i, 0)
                S.vehicle.setSpeed(s.id, s.v); S.vehicle.moveTo(s.id, l, p); return
            except Exception as x: bad_bus[re.sub(r"'[^']*'", '..', str(x))[:110]] += 1; bus_err.append((clock, s.b['id'], str(x)[:140])); s.off()
    def off(s):
        if s.id is not None:
            try: S.vehicle.remove(s.id)
            except Exception: pass
        s.id = None
class Light:
    """one controller"""
    def __init__(s, c, G, R, lines, q, plan):
        s.H = dict(HOW, **HOW.get(c['site'], {})); s.plan = plan if plan and plan['step'] else None; s.skip = -1.0; s.keep = None; s.c = c; s.G = G; s.R = R; s.q = q; s.st = c['stages']; s.k = 0; s.since = -30.0 * q.random(); s.to = None; s.at = 0.0; s.all = sorted({i for z in s.st for i in z}); s.walk = c['kind'] == 'walk'; s.round = s.since; s.call = q.uniform(20.0, plans.WALK['every'][1]); s.allred = c['allred'] if c['site'] not in HOW.get('press', ()) else s.H.get('allred', c['allred'])
        if c['site'] in plans.STEP: s.allred = s.H.get('allred_ring', c['allred'])
        s.allred += min(3.0, max([max(0.0, max([x[6] for x in G[i]['follow']] or [0.0]) - 12.0) / 8.0 for z in c['stages'] for i in z] or [0.0]) // .5 * .5)          # a long way over the junction: a little more all red
        s.bus = collections.defaultdict(list); s.n = len(s.st); own = {G[i]['id']: i for i in s.all}
        for t, g, b, v in lines:
            if g in own: s.bus[own[g]].append(t)
        s.letters = []          # what SUMO is told in each stage: G has the way, g gives way to somebody who may come
        for z in s.st:
            d = {}
            for i in z: d[i], d['f', i] = (''.join('g' if any(R.owner.get(v) is None or R.owner[v] in z for v in l[4]) else 'G' for l in G[i][w]) for w in ('links', 'follow'))
            s.letters.append(d)
        main = max(range(s.n), key=lambda k: sum(len(G[i]['now']) for i in s.st[k])) if not s.walk else 0; s.main = main; lost = s.n * (5.0 + s.allred); rest = plans.LONGEST.get(c['site'], plans.CYCLE[1]) - lost; e = [k for k in range(s.n) if not s.st[k]]
        s.least = [(16.0 if k == main else 9.0 if s.n > 2 else 11.0) for k in range(s.n)]; s.most = [rest - sum(s.least[j] for j in range(s.n) if j != k) for k in range(s.n)]
        for k in e: s.least[k] = s.most[k] = 14.0
        s.most = [min(m, 45.0 if c['site'] not in plans.LONGEST else 60.0) for m in s.most]
        if s.n > 2: s.least = [8.0] * s.n; s.most = [max(9.0, round(v * 1.1)) for v in plan['green']]
        if s.plan:
            at = 0.0; s.begin = []          # when in the round each stage's amber begins
            for v in s.plan['green']: s.begin.append((at - 5.0 - s.allred) % s.plan['round']); at += v + 5.0 + s.allred
        s.seen = {}; s.turn = None; s.told = {}; s.state = {i: 'G' if i in s.st[0] else 'R' for i in s.all}; s.log = {i: [] for i in s.all}; s.early = 0
    def amber(s, t):
        """how long amber still lasts at the second t"""
        return max(0.0, plans.AMBER - (t - s.at)) if s.to is not None else 0.0
    def show(s, t, d):
        for i, c in d.items():
            if s.state[i] != c: s.state[i] = c; s.log[i].append((t, c)); s.dirty.add(i)
    def tell(s, i):
        n = len(s.G[i]['links'])
        if not n: return None
        c = s.state[i]; return {'R': 'r', 'A': 'y', 'X': 'u'}.get(c, '') * n if c != 'G' else s.letters[s.k if s.to is None or i not in s.letters[s.to] else s.to].get(i) or 'g' * n
    def tell_follow(s, i):
        """the junction's own links behind a line: open as long as the line, and until the last car is through; then whoever is still there goes as soon as nobody comes"""
        n = len(s.G[i]['follow'])
        if not n: return None
        if s.state[i] in 'GA': return s.letters[s.k if s.to is None or s.state[i] == 'A' or i not in s.letters[s.to] else s.to].get(('f', i)) or 'g' * n
        return 'g' * n
    def next_bus(s, i, t):
        for T in s.bus.get(i, ()):
            if T > t - 1.0: return T
        return 1e9
    def lead(s, i, load): return min(38.0, 6.0 + 2.1 * load['row'][i])
    def step(s, t, load):
        """load: per group cars waiting, cars coming, the longest row, how full it is behind"""
        s.dirty = set()
        if s.to is not None:          # in the middle of a change
            e = t - s.at; old, new = set(s.st[s.k]), set(s.st[s.to]); d = {i: 'A' if e < plans.AMBER else 'R' for i in old - new}; ra = plans.AMBER + s.ar
            d.update({i: 'R' if e < ra else 'X' for i in new - old})
            if e >= ra + plans.REDAMBER: s.k, s.to = s.to, None; s.since = t; s.show(t, {i: 'G' if i in new else 'R' for i in s.all}); s.round = t if s.k == s.main else s.round; return
            s.show(t, d); return
        if t % 1.0: return
        g = t - s.since; now = set(s.st[s.k]); change = 5.0 + s.allred; must = None
        for i in s.all:
            T = s.next_bus(i, t)
            if i in now or T > t + 60: continue
            if T - s.lead(i, load) <= t + change and (must is None or T < must[0]): must = (T, i)
        hold = min([T for i in now for T in [s.next_bus(i, t)]] or [1e9])
        if must:
            j = next(k for k in range(s.n) if must[1] in s.st[k])
            leaving = min([s.next_bus(i, t) for i in now - set(s.st[j])] or [1e9])
            if leaving < must[0]:          # two buses one after the other from different sides: the first goes over, then at once
                if must[0] - leaving >= change + 1.0: return
                if t < leaving - 2.6: return          # (hardly any time between them: the first one passes on amber)
                s.go(t, j, max(0.0, min(s.allred, must[0] - t - 5.2))); s.early += 1; return
            s.go(t, j); return
        if s.walk: s.walkers(t, g, load, hold); return
        if s.c['site'] in HOW.get('press', ()): s.press(t, g, load, change, now); return
        if s.plan: s.in_step(t, g, load, change, now); return
        need = [load['wait'][i] + load['come'][i] for i in range(len(s.G))]; full = lambda k: any(load['full'][i] > .85 for i in s.st[k]); D = [sum(need[i] for i in z) if z else 1.5 for z in s.st]; order = [(s.k + q) % s.n for q in range(1, s.n)]
        want = [k for k in order if D[k] > 0 and not full(k)]
        if g < s.least[s.k]: return
        empty = not s.st[s.k]
        if not want and not empty:
            if s.k != s.main and D[s.k] == 0: want = [s.main]
            else: return
        if not want: want = [s.main]
        j = want[0]
        if s.k == s.main and t + change + sum(change + s.least[z] for z in want) < s.round + plans.CYCLE[0] and not any(load['fill'][i] > .8 for i in s.st[j]): return          # a round of at least a minute, unless a short road fills up
        back = t + change + s.least[j] + change          # when these could have green again
        if any(s.next_bus(i, t) - s.lead(i, load) < back for i in set(s.all) - set(s.st[j])): return
        going = sum(load['come'][i] + load['wait'][i] for i in now - set(s.st[j])); jam = any(load['fill'][i] > .75 for i in s.st[j])
        if empty or g >= s.most[s.k] or going == 0 or full(s.k) or jam or D[j] > 1.4 * D[s.k] + 3 and g > s.least[s.k] + 6: s.go(t, j)
    def in_step(s, t, g, load, change, now):
        """a round of 60 s by the clock.  What keeps a roundabout from locking comes first: a short road between two lines that is filling up gets green at once and keeps it until it is nearly empty,
        and nobody is let into a short road that is full.  No change while a bus of this stage is near"""
        p = (t - s.plan['offset']) % s.plan['round']; k = min(range(s.n), key=lambda j: (p - s.begin[j]) % s.plan['round']); short = s.R.ring
        mine = lambda z: max([load['fill'][i] for i in s.st[z] if short[i] < 110] or [0.0]); on = lambda z: max([load['fill'][a] for i in s.st[z] for a in s.R.after[i] if short[a] < 110] or [0.0]); entry = lambda z: s.st[z] and all(short[i] >= 110 for i in s.st[z])
        H = s.H
        if s.keep is not None and (mine(s.keep) < H.get('empty', .25) or t > s.skip): s.keep = None
        if s.keep is None:
            o = max((z for z in range(s.n) if z != s.k), key=mine)
            if mine(o) > H.get('filling', .55) and mine(o) > mine(s.k) + H.get('more', .1): s.keep = o; s.skip = t + H.get('keep', 30.0)
            elif k != s.k and mine(s.k) > H.get('rest', .3) and mine(k) < .5 and g < s.plan['green'][s.k] + H.get('over', 20.0): k = s.k          # not empty yet: a little longer
        if s.keep is not None: k = s.keep
        if g < H.get('least_ring', 7.0): return
        if k != s.k and entry(k) and on(k) > H.get('noroom', .6): return          # no room behind: they wait
        if k == s.k and entry(k) and on(k) > H.get('stop', .75): k = next((z for z in range(s.n) if z != k and s.st[z] and not entry(z)), k)
        if k == s.k or any(s.next_bus(i, t) - s.lead(i, load) < t + 2 * change + 7.0 for i in set(s.all) - set(s.st[k])): return
        s.go(t, k)
    def press(s, t, g, load, change, now):
        """who has the most to gain: every second each stage is worth the cars that can go through at once, less those that would find no room behind the line; a short road between two lines counts more the fuller it is"""
        H = s.H; short = s.R.ring
        def worth(k):
            v = 0.0
            for i in s.st[k]:
                lanes = max(1, len(s.G[i]['now'])); room = load['full'][i]
                if room > H.get('nofit', .9): continue
                q = min(load['wait'][i] + H.get('come', .7) * load['come'][i], lanes * H.get('most', 5.0)) * (1.0 if room < H.get('tight', .6) else (H.get('nofit', .9) - room) / (H.get('nofit', .9) - H.get('tight', .6)))
                if short[i] < 110: q *= 1.0 + H.get('ring', 1.0) * load['fill'][i] ** 2
                else: q *= H.get('entry', 1.0) * (1.0 + min(g if i not in now else 0.0, 60.0) * H.get('age', .01))
                v += q
            return v
        s.seen[s.k] = t; late = [k for k in range(s.n) if k != s.k and t - s.seen.setdefault(k, t) > H.get('red', 1e9) and sum(load['wait'][i] for i in s.st[k]) > 0 and any(load['full'][i] <= H.get('nofit', .9) for i in s.st[k])]
        if late and g >= min(H.get('least', 7.0), H.get('short', 12.0)):          # somebody has stood at red too long: a short green for him
            j = min(late, key=lambda k: s.seen[k])
            if not any(s.next_bus(i, t) - s.lead(i, load) < t + 2 * change + 7.0 for i in set(s.all) - set(s.st[j])): s.turn = j; s.go(t, j); return
        W = [worth(k) if s.st[k] else 0.0 for k in range(s.n)]; j = max(range(s.n), key=lambda k: W[k])
        if g < (H.get('least', 7.0) if s.k != s.turn else min(H.get('least', 7.0), H.get('short', 12.0))) or j == s.k: return
        s.turn = None
        if W[j] < W[s.k] * H.get('hold', 1.25) + H.get('step', 1.0) and g < H.get('longest', 40.0): return
        if any(s.next_bus(i, t) - s.lead(i, load) < t + 2 * change + 7.0 for i in set(s.all) - set(s.st[j])): return
        s.go(t, j)
    def walkers(s, t, g, load, hold):
        if s.k == 1:
            if g >= s.green_man: s.go(t, 0)
            return
        if t < s.call: return
        red = plans.WALK['red']
        if hold < t + red + 14.0: return          # a bus comes: they wait
        near = sum(load['close'][i] for i in s.st[0])
        if near and t < s.call + 15.0: return
        s.green_man = red - 2 * s.allred - plans.AMBER - plans.REDAMBER; s.call = t + s.q.uniform(*plans.WALK['every']); s.go(t, 1)
    def go(s, t, j, allred=None): s.to = j; s.at = t; s.ar = s.allred if allred is None else allred; s.show(t, {i: 'A' for i in set(s.st[s.k]) - set(s.st[j])})
def main(label, rec=3600, share=1.0, seed=None, look=None):
    D = json.load(open(os.path.join(WORK, 'groups.json'))); G = D['groups']; R = Roads(G); BJ = json.load(open(os.path.join(WORK, 'buses_%s.json' % label))); end = WARM + rec; f, nt = trips(label, end, share); q = random.Random(int(label)); PL = json.load(open(os.path.join(WORK, 'plan_%s.json' % label)))['controllers']; C = [Light(c, G, R, [(t + WARM, g, b, v) for t, g, b, v in BJ['lines']], q, PL.get(c['id'])) for c in plans.controllers(G)]
    back = {}          # a piece of a cut road -> the lane of traffic_net.bin and where on it the piece begins
    for L in D['parts'].values(): back.update({p[1]: (p[0], p[2]) for p in L})
    S.start([os.path.join(__import__('sumo').SUMO_HOME, 'bin', 'sumo'), '-n', NET2, '-r', f, '-a', kinds(), '--lanechange.duration', os.environ.get('LCD', '0'), '--step-length', str(DT), '-b', '0', '-e', str(end), '--time-to-teleport', '180', '--time-to-teleport.remove', 'true', '--no-step-log', 'true', '--ignore-route-errors', 'true', '--max-depart-delay', '90', '--seed', str(seed or int(label)),
             '--collision.action', 'none', '--collision.mingap-factor', '0', '--default.speeddev', '0.08', '--time-to-impatience', os.environ.get('IMP', '90'), '--ignore-junction-blocker', os.environ.get('BLOCK', '20'), '--extrapolate-departpos', 'true', '--no-warnings', os.environ.get('WARN', 'true'), '--duration-log.statistics', 'true', '--log', os.path.join(WORK, 'sim_%s.log' % label), '--tripinfo-output', os.path.join(WORK, 'trips_%s.xml' % label), '--xml-validation', 'never'])
    lid, LN, vid, VN, vt = {}, [], {}, [], []; rv, rl, rp, ry, rn = array.array('i'), array.array('i'), array.array('f'), array.array('b'), []; tw = time.time(); live = {}; due = sorted(BJ['buses'], key=lambda b: b['t'][0]); nd = 0; given = []; still = {}; done = sent = 0; A = {}; most = 0; load = None
    for c in C:
        c.dirty = set(c.all)
        for i in c.all:
            s = c.tell(i)
            if s: S.trafficlight.setRedYellowGreenState(G[i]['id'], s)
    held = set(); asked = {}; stray = Strays(R, [(a + WARM, b + WARM, l, p, i) for a, b, l, p, i in BJ.get('stands', [])]); waits = {}; mouth = {q: i for i, g in enumerate(G) for l in g['links'] for q in ([l[2], l[1]] if l[2].startswith(':cut:') else [l[2]])}; near_lane = collections.defaultdict(list)          # which groups look at a lane, and how far its beginning is from their line
    for i, b in enumerate(R.before):
        for l, d in b.items(): near_lane[l].append((i, d, R.row[i][l]))
    room = collections.defaultdict(list)
    for i, b in enumerate(R.behind):
        for l in b: room[l].append(i)
    boss = {i: c for c in C for i in c.all}; close_to = {l: [(i, d) for i, d, l0 in L if i in boss] for l, L in near_lane.items()}          # who changes lanes so near a red light that he can't stop any more is let through by SUMO: not allowed
    space = [max(8.0, sum(b.values())) for b in R.behind]; VARS = [K.VAR_LANE_ID, K.VAR_LANEPOSITION, K.VAR_SPEED, K.VAR_LANEPOSITION_LAT]
    for st in range(int(end / DT) + 1):
        t = st * DT; clock = t - WARM
        while nd < len(due) and due[nd]['t'][0] <= clock: live[due[nd]['id']] = Bus(due[nd], R); nd += 1
        for i in list(live):
            if clock > live[i].b['t'][-1]: live.pop(i).off()
            else: live[i].move(clock)
        buses = stray.buses = {v.id for v in live.values()}
        if t % 5.0 == 0 and load: stray.round_about(t, A)
        for c in C:
            c.step(t, load) if load else None
            for i in getattr(c, 'dirty', ()):
                s = c.tell(i)
                if s: S.trafficlight.setRedYellowGreenState(G[i]['id'], s)
            for i in c.all:
                s = c.tell_follow(i)
                if s and s != c.told.get(i): S.trafficlight.setRedYellowGreenState('follow:' + G[i]['id'], s); c.told[i] = s
        S.simulationStep(); done += S.simulation.getArrivedNumber() if t >= WARM else 0; sent += S.simulation.getDepartedNumber() if t >= WARM else 0
        if look: look(clock, S, C, load)
        for v in S.simulation.getDepartedIDList(): S.vehicle.subscribe(v, VARS)
        A = stray.live = S.vehicle.getAllSubscriptionResults(); full_second = t % 1.0 == 0
        for v in [v for v in still if v not in A]:          # stood three minutes and could not go on: SUMO took him away
            t0, l = still.pop(v)
            if t >= WARM and clock - t0 > 170.0 and v not in buses: given.append((clock, v, l))
        if full_second: load = dict(wait=[0] * len(G), come=[0] * len(G), row=[0] * len(G), full=[0.0] * len(G), close=[0] * len(G), fill=[0.0] * len(G)); rows = collections.Counter(); tails = collections.Counter()
        n = 0; keep = t >= WARM
        for v, r in A.items():
            l = r[K.VAR_LANE_ID]
            if not l: continue
            p = r[K.VAR_LANEPOSITION]; w = r[K.VAR_SPEED]; bus = v in buses
            red = not bus and any(d - p < 4.0 + w * 1.2 + w * w / 6.0 and boss[i].state[i] != 'G' for i, d in close_to.get(l, ())); fix = red or w < SLOW and v not in stray.free          # nobody changes lanes while standing or crawling: a car can't go sideways
            if red and asked.get(v) != l: asked[v] = l; stray.mend(v, l, p, None)
            if w > .1: still.pop(v, None)
            elif v not in still: still[v] = (clock, l)
            if v in waits:
                if boss[waits[v]].state[waits[v]] == 'G': S.vehicle.setSpeed(v, -1.0); S.vehicle.setSpeedMode(v, 31); del waits[v]
                else: S.vehicle.setSpeed(v, max(0.0, w - 2.25))
            elif w < 6.0 and not bus:          # who rolls up a little too fast and would come over the line when it is red, or stands there with his nose just over it: he brakes and waits all the same (SUMO would let him go on)
                i = next((i for i, d in close_to.get(l, ()) if (-1.5 < d - p < 1.0 if w < .5 else 0.0 < d - p < w * w / 6.0 + .4 and d - p > w * boss[i].amber(t + DT))), mouth.get(l) if p < 1.5 and w < .5 else None)          # (who rolls on and is over it already went by before it was red)
                if i in boss and (boss[i].state[i] in 'RX' or boss[i].state[i] == 'A' and w >= .5): S.vehicle.setSpeedMode(v, 27); S.vehicle.setSpeed(v, max(0.0, w - 2.25)); waits[v] = i
            if fix and not bus and v not in held: S.vehicle.setLaneChangeMode(v, 512); held.add(v)
            elif not fix and v in held: S.vehicle.setLaneChangeMode(v, 1621); held.discard(v)
            if full_second:
                if not bus: stray.look(v, l, p, w, red)
                for i, d, l0 in near_lane.get(l, ()):
                    d -= p
                    if d < -1.0: continue
                    if w < 2.0: load['wait'][i] += 1; rows[i, l0] += 1; tails[i, l0] += 1.8 if bus else 1
                    elif d < max(25.0, w * 6.0): load['come'][i] += 1; rows[i, l0] += .5
                    if d < max(10.0, w * 3.0): load['close'][i] += 1
                for i in room.get(l, ()): load['full'][i] += (12.5 if bus else 6.8) * (1.0 if w < 4.0 else .3) / space[i]
            if not keep or v in buses: continue
            k = vid.get(v)
            if k is None: k = vid[v] = len(VN); VN.append(v); vt.append(S.vehicle.getTypeID(v))
            o = back.get(l)
            if o: l, p = o[0], p + o[1]
            m = lid.get(l)
            if m is None: m = lid[l] = len(LN); LN.append(l)
            rv.append(k); rl.append(m); rp.append(p); ry.append(max(-120, min(120, int(round(r[K.VAR_LANEPOSITION_LAT] * 50))))); n += 1
        if full_second:
            for (i, l), x in rows.items(): load['row'][i] = max(load['row'][i], x)
            for (i, l), x in tails.items(): load['fill'][i] = max(load['fill'][i], x * 6.6 / R.ring[i])          # how far the longest row of standing cars reaches back towards the line before
        if keep: rn.append(n); most = max(most, n)
        if st % 1200 == 0: print('%5d s: %d cars, %d buses, %d waiting to start, %.0f s of computing' % (clock, len(A) - len(live), len(live), len(S.simulation.getPendingVehicles()) if hasattr(S.simulation, 'getPendingVehicles') else -1, time.time() - tw)); sys.stdout.flush()
    if os.environ.get('SHORT'): L = open(os.path.join(WORK, 'trips_%s.rou.xml' % label)).read(); want = sum(WARM <= float(d) < end for d in re.findall(r'depart="([\d.]+)"', L)); hr = 3600.0 / rec; print('STRAYS %d' % stray.n); print('RESULT wanted %.0f an hour, came in %.0f (%.0f %%), arrived %.0f (%.0f %%); on the road at the end %d; given up %d' % (want * hr, sent * hr, 100 * sent / want, done * hr, 100 * done / want, len(A) - len(live), len(given)))
    if os.environ.get('SHORT') == '1': S.close(); return
    S.close()
    np.savez_compressed(os.path.join(WORK, 'sim_%s.npz' % label), v=np.array(rv, np.int32), l=np.array(rl, np.int32), p=np.array(rp, np.float32), y=np.array(ry, np.int8), n=np.array(rn, np.int32), lanes=np.array(LN), veh=np.array(VN), vtype=np.array(vt), t0=START[label], dt=DT)
    shown = {}
    for c in C:
        for i in c.all:
            first = 'G' if i in c.st[0] else 'R'; L = [[-1e9, first]] + [[round(t - WARM, 1), x] for t, x in c.log[i]]; k = max(j for j, (t, x) in enumerate(L) if t <= 0); shown[G[i]['id']] = [[0.0, L[k][1]]] + [q for q in L[k + 1:] if q[0] <= rec]
    rounds = {}
    for c in C:
        if c.c['kind'] == 'stages': i = c.st[c.main][0]; X = [t for t, x in c.log[i] if x == 'G' and t >= WARM]; rounds[c.c['id']] = [round(b - a) for a, b in zip(X, X[1:])]
    json.dump(dict(label=label, seconds=rec, shown=shown, rounds=rounds, early=sum(c.early for c in C), given_up=given), open(os.path.join(WORK, 'shown_%s.json' % label), 'w'))
    print('%s: %d trips, %d cars seen, at most %d at once, %d on average; bus faults %s' % (label, nt, len(VN), most, np.mean(rn), dict(bad_bus.most_common(4)))); print('   %d times a driver followed his lane instead of his way: %s; %d took another way round a standing bus' % (stray.n, stray.where.most_common(12), stray.round_)); print('   %d cars given up (they stood three minutes): %s' % (len(given), collections.Counter(q[2] for q in given).most_common(12))); A = [x for v in rounds.values() for x in v]; print('   rounds of the junctions: %.0f s in the middle, 1 in 10 under %.0f, 1 in 10 over %.0f' % tuple(np.percentile(A, [50, 10, 90]))); print(open(os.path.join(WORK, 'sim_%s.log' % label)).read()[-1100:])
bad_bus = collections.Counter(); bus_err = []
if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3600, float(sys.argv[3]) if len(sys.argv) > 3 else 1.0, int(sys.argv[4]) if len(sys.argv) > 4 else None)
