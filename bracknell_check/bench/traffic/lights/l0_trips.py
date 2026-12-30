"""l0: trips that begin or end in the middle of a main road, joined (job 30).   python3 l0_trips.py   -> work/base_<time>.rou.xml

The trips were made to fit the traffic counts, so more than half of them begin or end somewhere on a main road, and there a car would appear or vanish before the player's eyes.
Here the end of one trip is joined to the beginning of another one near it (the same car simply drives on: every counted road gets what it had).  What finds no partner goes on into a street of an estate,
or out of the town if that is nearer; what begins on a main road comes out of such a street."""
import collections, gzip, heapq, json, os, random, re, sys, xml.etree.ElementTree as ET
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import l1_lines as L1
WORK = L1.WORK; TIMES = ('0800', '1400', '1730'); REACH = 100.0; LONGEST = 3000.0; NEAR = 900.0          # s from one trip's end to the next one's beginning, s a whole journey, m within which nobody comes by the same road twice
class Town:
    def __init__(s):
        root = ET.parse(L1.net_file()).getroot(); s.E = {}; s.type = {}; s.len = {}; s.time = {}; s.xy = {}
        for e in root.findall('edge'):
            if e.get('function') == 'internal': continue
            L = [l for l in e.findall('lane') if not l.get('allow') or 'passenger' in l.get('allow')]; i = e.get('id')
            if not L or all('passenger' in (l.get('disallow') or '') for l in L): continue
            s.type[i] = e.get('type') or ''; s.len[i] = float(L[0].get('length')); s.time[i] = s.len[i] / float(L[0].get('speed')) + 2.0; P = [[float(v) for v in p.split(',')[:2]] for p in L[0].get('shape').split()]; s.xy[i] = (P[0], P[-1])
        s.out = collections.defaultdict(list); s.back = collections.defaultdict(list)
        for c in root.findall('connection'):
            a, b = c.get('from'), c.get('to')
            if a in s.len and b in s.len and c.get('dir') != 't' and b != other(a) and b not in s.out[a]: s.out[a].append(b); s.back[b].append(a)
    def big(s, e): return any(k in s.type[e] for k in ('trunk', 'primary', 'secondary', 'tertiary', 'motorway'))
    def reach(s, e, far, G):
        """{road: (seconds from the end of e to the beginning of that road, the road before)}; on s.back the other way round"""
        h = [(0.0, y, e) for y in G[e]]; heapq.heapify(h); got = {}
        while h:
            d, x, p = heapq.heappop(h)
            if x in got or d > far: continue
            got[x] = (d, p)
            for y in G[x]:
                if y not in got: heapq.heappush(h, (d + s.time[x], y, x))
        return got
def way(got, e, x):
    """the roads between e and x"""
    p = got[x][1]; out = []
    while p != e: out.append(p); p = got[p][1]
    return out[::-1]
other = lambda e: e[1:] if e.startswith('-') else '-' + e
def tail(T, E, far=NEAR):
    d = 0.0; out = []
    for e in E:
        out.append(e); d += T.len[e]
        if d > far: break
    return out
def inside(x, y, m=60.0):
    R = [(0.0, 0.0, 5000.0, 7000.0), (-3000.0, -2000.0, 2000.0, 0.0), (-1000.0, 0.0, 0.0, 1000.0)]; ok = lambda u, v: any(a <= u <= c and b <= v <= d for a, b, c, d in R); return ok(x, y) and all(ok(x + u, y + v) for u, v in ((m, 0), (-m, 0), (0, m), (0, -m)))
def home(T, e, G, q, bans, end):
    """from the main road e into a quiet street (or, on T.back, out of one), or over the edge of the town if that is nearer: the roads after e"""
    if (e, end) not in _reach: g = T.reach(e, 400.0, G); _reach[e, end] = (g, sorted(g, key=lambda x: g[x][0]))
    got, near = _reach[e, end]
    for strict in (True, False):          # not back by the way he came; if there is no other, at least not twice over the same road
        best = []; quiet = {}
        for x in near:
            p = got[x][1]; quiet[x] = 0.0 if T.big(x) else quiet.get(p, 0.0) + T.len[x]; gone = T.big(x) and not G[x] and not inside(*T.xy[x][1 if end else 0])
            if best and got[x][0] > best[0][0] + 25.0: break
            if not (gone or quiet[x] > 80.0 and T.len[x] > 12.0 or quiet[x] > 30.0 and not G[x]): continue
            W = way(got, e, x) + [x]
            if any(w in bans or strict and other(w) in bans for w in W) or len(set(w.lstrip('-') for w in W)) < len(W): continue
            best.append((got[x][0], W))
        if best: return q.choice(best)[1]
def main():
    from scipy.optimize import linear_sum_assignment
    T = Town()
    for label in TIMES:
        q = random.Random(int(label)); V = []; turned = 0
        for k in ('fit', 'local'):
            for i, a, d, b, E in re.findall(r'<vehicle id="([^"]+)" ([^>]*?)depart="([\d.]+)"([^>]*)>\s*<route edges="([^"]+)"', gzip.open(os.path.join(HERE, '%s_%s.rou.xml.gz' % (label, k)), 'rt').read()):
                E = E.split(); d = float(d); n = 0; P = [[E[0]]]          # who turns round on the spot (most at the edge of the town, where the net has nothing else) is two cars: one goes, one comes
                for x, y in zip(E, E[1:]):
                    if y in T.out[x]: P[-1].append(y)
                    else: P.append([y])
                for w in P: V.append(['%s%s' % (i, 'abcdefgh'[n] if n else ''), a, d % 2400.0, b, w]); d += 1.2 * sum(T.time[e] for e in w); n += 1
                turned += n - 1
        first = [i for i, v in enumerate(V) if T.big(v[4][0]) and (T.back[v[4][0]] or inside(*T.xy[v[4][0]][0]))]; last = [i for i, v in enumerate(V) if T.big(v[4][-1]) and (T.out[v[4][-1]] or inside(*T.xy[v[4][-1]][1]))]
        firsts, lasts = set(first), set(last); by = collections.defaultdict(list); [by[V[j][4][0]].append((n, j)) for n, j in enumerate(first)]; R = {}; C = np.full((len(last), len(first)), 1e4); heads = {j: tail(T, V[j][4]) for j in first}
        for m, i in enumerate(last):
            E = V[i][4]; x = E[-1]
            if x not in R: R[x] = T.reach(x, REACH, T.out)
            old = set(tail(T, E[::-1])); old |= {other(e) for e in old}
            for y in [x] + [y for y in by if y in R[x] and y != x]:
                if y != x and y in old or y != x and other(y) in old: continue
                W = way(R[x], x, y) if y != x else []; c = 0.0 if y == x else R[x][y][0] + 5.0
                if any(w in old for w in W): continue
                seen = old | set(W) | {other(w) for w in W}
                for n, j in by.get(y, ()):
                    if j != i and not any(h in seen for h in heads[j][1 if y == x else 0:]): C[m, n] = c + q.random() * 4.0
        A, B = linear_sum_assignment(C); nxt = {last[a]: (first[b], float(C[a, b])) for a, b in zip(A, B) if C[a, b] < 5e3}; took = [sum(T.time[e] for e in v[4]) for v in V]
        def cut(L):          # L: a chain that is a ring or too long: its dearest link goes
            nxt.pop(max((i for i in L if i in nxt), key=lambda i: nxt[i][1]))
        first_n = len(nxt)
        while True:
            before = {j: i for i, (j, c) in nxt.items()}; done = set(); again = False
            for i in range(len(V)):
                if i in done: continue
                a = i; seen = [i]
                while a in before and before[a] not in seen: a = before[a]; seen.append(a)
                ring = a in before; L = [a]
                while L[-1] in nxt and nxt[L[-1]][0] not in L: L.append(nxt[L[-1]][0])
                done |= set(L)
                if ring or sum(took[k] for k in L) > LONGEST and len(L) > 1: cut(L); again = True
            if not again: break
        out = []; joined = len(nxt); ends = starts = none = 0; extra = 0.0
        for i, v in enumerate(V):
            if i in before: continue
            E = list(v[4]); a = i; parts = 1
            while a in nxt: b = nxt[a][0]; x, y = V[a][4][-1], V[b][4][0]; E += (way(R[x], x, y) + V[b][4]) if x != y else V[b][4][1:]; a = b; parts += 1
            if a in lasts:
                W = home(T, E[-1], T.out, q, set(tail(T, E[::-1])), True); ends += W is not None; none += W is None
                if W: E += W; extra += sum(T.len[e] for e in W)
            if i in firsts:
                W = home(T, E[0], T.back, q, set(tail(T, E)), False); starts += W is not None; none += W is None
                if W: E = W[::-1] + E; extra += sum(T.len[e] for e in W)
            out.append((v[2], v[0], v[1], v[3], E, parts))
        out.sort(key=lambda o: o[0]); assert all(y in T.out[x] for o in out for x, y in zip(o[4], o[4][1:]))
        early = []          # who would be on the way already when the simulation begins
        for d, i, a, b, E, n in out:
            c = np.cumsum([1.3 * T.time[e] for e in E]); k = int(np.searchsorted(c, 2400.0 - d))
            if k < len(E) - 1: early.append((round(q.uniform(0.0, 120.0), 1), 'early.' + i, a, b.replace('"random"', '"base"'), E[k:], 0))
        early.sort(key=lambda o: o[0])
        with open(os.path.join(WORK, 'base_%s.rou.xml' % label), 'w') as h: h.write('<routes>\n'); [h.write('<vehicle id="%s" %sdepart="%.1f"%s><route edges="%s"/></vehicle>\n' % (i, a, d, b, ' '.join(E))) for d, i, a, b, E, n in out + early]; h.write('</routes>\n')
        big = lambda e, G, k: T.big(e) and (G[e] or inside(*T.xy[e][k])); left = (sum(bool(big(o[4][0], T.back, 0)) for o in out), sum(bool(big(o[4][-1], T.out, 1)) for o in out)); L = [sum(T.time[e] for e in o[4]) for o in out]
        print('%s: %d trips (%d times somebody turned round on the spot: two trips now); %d began and %d ended on a main road in town; %d pairs joined (of %d possible; %.0f m between them on average), %d ends and %d beginnings moved into a street or over the edge (%.0f m each), %d without a way; now %d journeys of %.1f trips and %.0f s of free driving (longest %.0f), %d begin and %d end on a main road, %d are on the way when it begins; km driven %.0f -> %.0f'
              % (label, len(V), turned, len(first), len(last), joined, first_n, np.mean([sum(T.len[e] for e in way(R[V[i][4][-1]], V[i][4][-1], V[j][4][0])) if V[i][4][-1] != V[j][4][0] else 0.0 for i, (j, c) in nxt.items()]), ends, starts, extra / max(1, ends + starts), none, len(out), len(V) / len(out), np.mean(L), max(L), *left, len(early), sum(T.len[e] for v in V for e in v[4]) / 1000, sum(T.len[e] for o in out for e in o[4]) / 1000))
_reach = {}
if __name__ == '__main__': main()
