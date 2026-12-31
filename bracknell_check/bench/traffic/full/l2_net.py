"""l2: lights into the SUMO net (job 30).   python3 l2_net.py   -> work/lights.net.xml, work/groups.json, work/<time>.rou.xml   (after l0_trips.py)

Nothing is built anew: town.net.xml keeps every lane and every curve, so that the lane numbers of traffic_net.bin stay right.  Only this is added by hand:
  - a road whose stop line lies far from its end is cut in two there (E -> E, E~1 ...), with a curve of 10 cm between; groups.json says which piece is which part of the old lane;
  - every connection out of a lane with a light gets the light's name; the old programmes of four junctions go;
  - where the line lies up to 16 m before the road's end, the lane gets a stopOffset, so that cars stop at the paint.
A group is what always shows the same: all legs that stop the same lanes.  groups.json: [{id, legs, lanes, links: [[from, to, via, direction, must give way to (other links' vias)]]}]"""
import collections, gzip, json, math, os, re, sys, xml.etree.ElementTree as ET
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import l1_lines as L1, plans
WORK = L1.WORK; TIMES = L1.TIMES; GAP = .1; SHY = .3          # m of curve where a road is cut; m that cars stop before the paint
pts = lambda s: np.array([[float(v) for v in p.split(',')] for p in s.split()]); txt = lambda P: ' '.join('%.2f,%.2f' % (p[0], p[1]) for p in P)
def cut(P, a, b):
    """the piece of a line between two distances along it"""
    c = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; a, b = max(0.0, a), min(c[-1], b); q = np.r_[a, c[(c > a + .01) & (c < b - .01)], b]; return np.c_[np.interp(q, c, P[:, 0]), np.interp(q, c, P[:, 1])], c[-1]
def exits(root):
    """the ring's second lane may leave as well.  The game's net has no curve for that, but traffic_r1 can draw one: along the ring's own curve (A) for c metres, then a change of lane to the exit's curve (B) from q on.
    That very line becomes the SUMO curve.  The outer lane's way on along the ring is left to the buses.  -> {curve: [A, c, q, metres]}"""
    sys.path.insert(0, os.path.join(HERE, '..', 'odd')); import recording as RC
    N = RC.Net(); J = json.load(gzip.open(os.path.join(HERE, 'lanes.json.gz'))); I = {l[0]: k for k, l in enumerate(J['lanes'])}; ln = {l[0]: l[1] for l in J['lanes']}; at = lambda n, d: N.at(np.full(len(d), I[n]), np.asarray(d, float) * 100.0)[:, :2] / 100.0; out = {}; con = collections.defaultdict(list); lanes = {l.get('id'): l for l in root.iter('lane')}; Ju = {j.get('id'): j for j in root.findall('junction')}; end = {e.get('id'): e.get('to') for e in root.findall('edge')}
    for c in root.findall('connection'): con[c.get('from')].append(c)
    def bend(A, B, least=2.0):
        """along curve A for c metres, then over to curve B from q on, as the game draws a change of lane; the c with the gentlest bend"""
        PB = at(B, np.arange(0, ln[B], .1)); best = None
        for c in np.arange(min(least, ln[A] / 2), max(ln[A] / 2 + .1, min(12.0, ln[A] - .5)), .5):
            q = float(np.argmin(np.hypot(*(PB - at(A, [c])[0]).T)) * .1); rest = ln[B] - q; Da = min(rest, 12.0); m = np.r_[np.arange(0, c, .5), np.arange(c, c + rest, .5), c + rest]; b = m < c; w = np.where(b, .5 - (c - m) / (2 * min(c, 12.0)), .5 + np.minimum(m - c, Da) / (2 * Da)); w = (w * w * (3 - 2 * w))[:, None]; P = at(A, np.minimum(m, ln[A])) * (1 - w) + at(B, np.maximum(0.0, q + m - c)) * w
            d = np.diff(P[::2], axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); k = np.abs(np.diff(a)).max()
            if best is None or k < best[0]: best = (k, c, q, rest, P)
        return best
    def pace(P, *old):
        """how fast a car takes this curve: as l1_lines.net_file(), from the turn of the line between its axles (2.6 m) over a metre"""
        c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; X = lambda s: np.c_[np.interp(s, c, P[:, 0]), np.interp(s, c, P[:, 1])]; s = np.arange(0, max(c[-1] - 2.6, .3), .25); v = X(s + 2.6) - X(s); a = np.unwrap(np.arctan2(v[:, 1], v[:, 0])); n = min(4, len(a) - 1); w = max(float(np.abs(a[n:] - a[:-n]).max()) / max(n * .25, 1.0) if n else 0.0, 1e-4)
        return min([float(lanes[o].get('speed')) for o in old] + [max(3.0, min(math.sqrt(L1.SIDE[0] / w), .9 / w))])
    shape = lambda P: ' '.join('%.2f,%.2f' % (x + 3000.0, 3000.0 - y) for x, y in P)
    for ring, ex in plans.OUTER:
        C = con[ring]; c1 = next(c for c in C if c.get('to') == ex and c.get('toLane') == '1' and c.get('fromLane') == '0'); on = next(c for c in C if c.get('to') != ex and c.get('fromLane') == '1'); bus = next(c for c in C if c.get('to') == on.get('to') and c.get('fromLane') == '0'); side = next(c for L in con.values() for c in L if c.get('to') == ex and c.get('toLane') == '0' and not c.get('from').startswith(':')); A, B, Z, Q = on.get('via'), c1.get('via'), bus.get('via'), side.get('via')
        j = Ju[end[ring]]; new = B.rsplit('_', 2)[0] + '_%d_0' % (90 + len(out)); k, c, q, rest, P = bend(B, Q); out[new] = [B, round(float(c), 2), round(q, 2), round(float(c + rest), 2), Q, ring + '_0', ex + '_0']; e = ET.Element('edge', dict(id=new.rsplit('_', 1)[0], function='internal')); ET.SubElement(e, 'lane', dict(lanes[B].attrib, id=new, index='0', shape=shape(P), length='%.2f' % (c + rest))); kids = list(root); root.insert(max(i for i, x in enumerate(kids) if x.tag == 'edge' and x.get('function') == 'internal') + 1, e); lanes[new] = e.find('lane')
        k, c, q, rest, P = bend(A, B); out[B] = [A, round(float(c), 2), round(q, 2), round(float(c + rest), 2)]; c1.set('fromLane', '1'); lanes[B].set('shape', shape(P)); lanes[B].set('length', '%.2f' % (c + rest)); lanes[Z].set('allow', 'bus'); bus.set('state', 'm'); out.setdefault('bus', []).append(Z)
        old = j.get('intLanes').split(); order = [x for x in old if x != B]; order.insert(order.index(Z), new); order.insert(order.index(A), B); bits = {int(r.get('index')): r for r in j.findall('request')}; n = len(old); T = {old[i]: ({old[z] for z in range(n) if r.get('response')[-1 - z] == '1'}, {old[z] for z in range(n) if r.get('foes')[-1 - z] == '1'}, r.get('cont')) for i, r in bits.items() if i < n}
        T[new] = (set(T[B][0]), set(T[B][1]) | {Q}, '0')          # it meets everybody whom the way out has met so far, and the filter lane, which gives way
        for x in old:
            if B in T[x][1]: T[x][1].add(new)
            if B in T[x][0]: T[x][0].add(new)
        T[Q][1].add(new); T[Q][0].add(new); T[Z][1].add(B); T[Z][0].add(B); T[B][1].add(Z)          # a bus that goes on in the outer lane lets those out who leave from the second
        for r in list(bits.values()): j.remove(r)
        for i, x in enumerate(order): j.insert(i, ET.Element('request', dict(index=str(i), response=''.join('1' if y in T[x][0] else '0' for y in reversed(order)), foes=''.join('1' if y in T[x][1] else '0' for y in reversed(order)), cont=T[x][2])))
        j.set('intLanes', ' '.join(order)); kids = list(root); at0 = kids.index(bus); a1 = ET.Element('connection', dict(c1.attrib)); a1.set('fromLane', '0'); a1.set('toLane', '0'); a1.set('via', new); root.insert(at0, a1); con[ring].insert(0, a1); a2 = ET.Element('connection', {'from': new.rsplit('_', 1)[0], 'to': ex, 'fromLane': '0', 'toLane': '0', 'dir': 's', 'state': 'M'}); root.append(a2)
        side.set('state', 'm'); kids = list(root)
        if kids.index(c1) > kids.index(on): root.remove(c1); root.insert(list(root).index(on), c1)
    for ring, ex in plans.EXITS:
        C = con[ring]; c1 = next(c for c in C if c.get('to') == ex and c.get('toLane') == '1' and c.get('fromLane') == '0'); on = next(c for c in C if c.get('to') != ex and c.get('fromLane') == '1'); bus = next(c for c in C if c.get('to') == on.get('to') and c.get('fromLane') == '0'); A, B, Z = on.get('via'), c1.get('via'), bus.get('via'); PB = at(B, np.arange(0, ln[B], .1)); best = None
        for c in np.arange(2.0, min(12.0, ln[A] - .5), .5):
            q = float(np.argmin(np.hypot(*(PB - at(A, [c])[0]).T)) * .1); rest = ln[B] - q; Da = min(rest, 12.0); m = np.r_[np.arange(0, c, .5), np.arange(c, c + rest, .5), c + rest]; b = m < c; w = np.where(b, .5 - (c - m) / (2 * min(c, 12.0)), .5 + np.minimum(m - c, Da) / (2 * Da)); w = (w * w * (3 - 2 * w))[:, None]; P = at(A, np.minimum(m, ln[A])) * (1 - w) + at(B, np.maximum(0.0, q + m - c)) * w
            d = np.diff(P[::2], axis=0); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); k = np.abs(np.diff(a)).max()
            if best is None or k < best[0]: best = (k, c, q, rest, P)
        k, c, q, rest, P = best; out[B] = [A, round(float(c), 2), round(q, 2), round(float(c + rest), 2)]; c1.set('fromLane', '1'); lanes[B].set('shape', ' '.join('%.2f,%.2f' % (x + 3000.0, 3000.0 - y) for x, y in P)); lanes[B].set('length', '%.2f' % (c + rest)); lanes[Z].set('allow', 'bus') if ring not in plans.STILL else None; bus.set('state', 'm' if ring not in plans.STILL else 'M')
        j = Ju[end[ring]]; old = j.get('intLanes').split(); k = old.index(B); new = [x for x in old if x != B]; new.insert(new.index(A), B); perm = [old.index(x) for x in new]; bits = {int(r.get('index')): r for r in j.findall('request')}; n = len(old); T = {i: ([r.get('response')[-1 - z] for z in range(n)], [r.get('foes')[-1 - z] for z in range(n)], r.get('cont')) for i, r in bits.items()}
        for i, o in enumerate(perm):          # the junction numbers its links lane by lane
            a, f, cont = [T[o][0][z] for z in perm], [T[o][1][z] for z in perm], T[o][2]
            if new[i] == Z: a[new.index(B)] = f[new.index(B)] = '1'
            if new[i] == B: f[new.index(Z)] = '1'
            bits[i].set('response', ''.join(reversed(a))); bits[i].set('foes', ''.join(reversed(f))); bits[i].set('cont', cont)
        j.set('intLanes', ' '.join(new))
        L = [x for x in C if x.get('fromLane') == '1']; kids = list(root); i1, i2 = kids.index(c1), kids.index(on)          # in the file the exit comes first within the lane, as above
        if i1 > i2: raise SystemExit('order of the links of ' + ring)
        if ring not in plans.STILL: out.setdefault('bus', []).append(Z)
    # links that are new altogether
    lane = lambda c, w: c.get(w) + '_' + c.get(w + 'Lane'); named = {(lane(c, 'from'), lane(c, 'to')): c for L in con.values() for c in L if c.get('via')}; PS = lambda i: pts(lanes[i].get('shape'))[:, :2]
    def near(P, Q, skip):
        """the least distance of two lines, the first metres left out"""
        c = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; P = P[c > skip] if (c > skip).sum() > 1 else P[-2:]; a, b = Q[:-1], Q[1:]; d = b - a; f = np.clip(((P[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1); return float(np.hypot(*np.moveaxis(P[:, None] - (a + f[..., None] * d), 2, 0)).min())
    for n, (frm, to, (a0, a1), (b0, b1)) in enumerate(plans.SPIRAL + plans.TURNS):          # (a turn that waits in the middle of its junction has two curves: the connection names the first, the junction lists the second)
        cA, cB = named[a0, a1], named[b0, b1]; A, B = cA.get('via'), cB.get('via'); road, k0 = frm.rsplit('_', 1); goal, k1 = to.rsplit('_', 1); j = Ju[end[road]]; k, c, q, rest, P = bend(A, B); new = A.rsplit('_', 2)[0] + '_%d_0' % (90 + n); out[new] = [A, round(float(c), 2), round(q, 2), round(float(c + rest), 2), B, frm, to]
        e = ET.Element('edge', dict(id=new.rsplit('_', 1)[0], function='internal')); ET.SubElement(e, 'lane', dict(lanes[A].attrib, id=new, index='0', shape=shape(P), length='%.2f' % (c + rest), speed='%.2f' % pace(P, A, B))); kids = list(root); root.insert(max(i for i, x in enumerate(kids) if x.tag == 'edge' and x.get('function') == 'internal') + 1, e); lanes[new] = e.find('lane')
        old = j.get('intLanes').split(); order = list(old); half = lambda v: v if v in old else next(c_.get('via') for c_ in con[v.rsplit('_', 1)[0]] if c_.get('via')); A2, B2 = half(A), half(B); order.insert(order.index(A2), new); bits = {int(r.get('index')): r for r in j.findall('request')}; m = len(old); T = {old[i]: ({old[z] for z in range(m) if r.get('response')[-1 - z] == '1'}, {old[z] for z in range(m) if r.get('foes')[-1 - z] == '1'}, r.get('cont')) for i, r in bits.items() if i < m}; via = {half(c_.get('via')): c_ for q in {c_.get('from') for c_ in named.values() if end[c_.get('from')] == end[road]} for c_ in con[q] if c_.get('via')}; Q = PS(new); T[new] = (set(), set(), '0')
        for x in old:
            cx = via.get(x)
            if cx is not None and lane(cx, 'from') == frm: continue
            same = cx is not None and lane(cx, 'to') == to; beside = cx is not None and cx.get('from') == road; d = near(Q, np.vstack([PS(cx.get('via')), PS(x)]) if cx is not None and cx.get('via') != x else PS(x), 4.0 if beside else 0.0)
            if not same and d > 1.9: continue
            T[new][1].add(x); T[x][1].add(new)
            if beside or not (x in T[A2][0] or x in T[B2][0]): T[x][0].add(new)
            else: T[new][0].add(x)
        for r in list(bits.values()): j.remove(r)
        for i, x in enumerate(order): j.insert(i, ET.Element('request', dict(index=str(i), response=''.join('1' if y in T[x][0] else '0' for y in reversed(order)), foes=''.join('1' if y in T[x][1] else '0' for y in reversed(order)), cont=T[x][2])))
        j.set('intLanes', ' '.join(order)); a1_ = ET.Element('connection', dict(cA.attrib)); a1_.set('to', goal); a1_.set('toLane', k1); a1_.set('via', new); a1_.set('dir', 's'); a1_.set('state', 'M' if not T[new][0] else 'm'); root.insert(list(root).index(cA), a1_); con[road].append(a1_); named[frm, to] = a1_
        root.append(ET.Element('connection', {'from': new.rsplit('_', 1)[0], 'to': goal, 'fromLane': '0', 'toLane': k1, 'dir': 's', 'state': 'M'}))
        if os.environ.get('SAY'): print('%s > %s: %.1f m along %s, then %.1f m along %s; bends %.0f degrees a metre at most, %.0f mph (the two curves %.0f and %.0f); meets %s' % (frm, to, c, A, rest, B, math.degrees(k), 2.237 * pace(P, A, B), 2.237 * float(lanes[A].get('speed')), 2.237 * float(lanes[B].get('speed')), sorted(T[new][1])))
    for l in lanes.values():
        if l.get('id').rsplit('_', 1)[0] in plans.RINGS: l.set('changeLeft', 'bus')          # ('left' is towards the higher number, whichever side people drive on)
    for a, b in plans.CLOSED + [x for x in [tuple(q.split('>')) for q in os.environ.get('CLOSE', '').split()]]: lanes[named[a, b].get('via')].set('allow', 'bus'); named[a, b].set('state', 'm'); out.setdefault('bus', []).append(named[a, b].get('via'))
    return out
def main():
    N, H, R = L1.lines(); T = ET.parse(L1.net_file()); root = T.getroot(); by = {}; G = []; json.dump(exits(root), open(os.path.join(WORK, 'exits.json'), 'w'))
    for r in R:          # legs with the same lanes are one group
        k = tuple(sorted(l[0] for l in r['lanes'])); r['key'] = k
        g = next((g for g in G if k and g['site'] == r['site'] and any(l[0] in g['lanes'] and abs(g['lanes'][l[0]][0] - l[1]) < 5 for l in r['lanes'])), None)
        if g: g['legs'].append([r['approach'], r['leg']]); g['heads'] += r['heads']; continue
        G.append(dict(id='%s/%s.%d' % (r['site'], r['approach'], r['leg']), site=r['site'], legs=[[r['approach'], r['leg']]], heads=list(r['heads']), yaw=r['yaw'], x=r['x'], y=r['y'], lanes={l[0]: [l[1], l[2], l[3]] for l in r['lanes']}))
    # where roads are cut
    cuts = collections.defaultdict(list)
    for g in G:
        for l, (s, e, how) in g['lanes'].items():
            if how == 'split': cuts[l.rsplit('_', 1)[0]].append((s, g['id'], l))
    E = {e.get('id'): e for e in root.findall('edge')}; J = {j.get('id'): j for j in root.findall('junction')}; parts = {}; pos = {c: i for i, c in enumerate(root)}; new_e, new_j, new_i, new_c, ctl = [], [], [], [], {}
    for eid, L in cuts.items():
        at = []          # one line may stand at slightly different metres in each lane
        for s in sorted({g for _, g, _ in L}): v = [x for x, g, _ in L if g == s]; at.append((float(np.mean(v)), s))
        at.sort(); e = E[eid]; lanes = e.findall('lane'); n = len(at) + 1; ends = [0.0] + [a for a, _ in at] + [1e9]; ids = [eid] + ['%s~%d' % (eid, i) for i in range(1, n)]; parts[eid] = []
        for i in range(n):
            q = ET.Element('edge', dict(e.attrib)); q.set('id', ids[i]); q.set('from', e.get('from') if i == 0 else 'cut:' + ids[i]); q.set('to', e.get('to') if i == n - 1 else 'cut:' + ids[i + 1])
            if e.get('shape'): P = pts(e.get('shape')); f = float(np.hypot(*np.diff(P[:, :2], axis=0).T).sum()) / max(float(lanes[0].get('length')), .1); q.set('shape', txt(cut(P, ends[i] * f, ends[i + 1] * f)[0]))
            for l in lanes:
                P = pts(l.get('shape')); ln = float(l.get('length')); full = float(np.hypot(*np.diff(P[:, :2], axis=0).T).sum()); f = full / max(ln, .01); a, b = min(ends[i], ln - .5), min(ends[i + 1], ln); m = ET.SubElement(q, 'lane', dict(l.attrib)); m.set('id', '%s_%s' % (ids[i], l.get('index'))); m.set('shape', txt(cut(P, a * f, b * f)[0])); m.set('length', '%.2f' % max(.1, b - a - (GAP if i < n - 1 else 0)))
                parts[eid].append((l.get('id'), m.get('id'), round(a, 2)))
            new_e.append(q)
            if i:          # the junction between two pieces, with one curve of 10 cm a lane
                jid = 'cut:' + ids[i]; j = ET.Element('junction', dict(id=jid, type='traffic_light', incLanes=' '.join('%s_%s' % (ids[i - 1], l.get('index')) for l in lanes), intLanes=' '.join(':%s_0_%s' % (jid, l.get('index')) for l in lanes))); k = ET.Element('edge', dict(id=':%s_0' % jid, function='internal')); X = []
                for l in lanes:
                    P = pts(l.get('shape')); ln = float(l.get('length')); f = float(np.hypot(*np.diff(P[:, :2], axis=0).T).sum()) / max(ln, .01); a = ends[i]; S = cut(P, (a - GAP) * f, a * f)[0]; S = S if len(S) > 1 else np.vstack([S, S + .05]); X.append(S.mean(0)); ET.SubElement(k, 'lane', dict(id=':%s_0_%s' % (jid, l.get('index')), index=l.get('index'), speed=l.get('speed'), length='%.2f' % GAP, width=l.get('width') or '3.2', shape=txt(S)))
                    parts[eid].append((l.get('id'), ':%s_0_%s' % (jid, l.get('index')), round(a - GAP, 2)))
                    new_c.append(ET.Element('connection', {'from': ids[i - 1], 'to': ids[i], 'fromLane': l.get('index'), 'toLane': l.get('index'), 'via': ':%s_0_%s' % (jid, l.get('index')), 'dir': 's', 'state': 'M'})); new_c.append(ET.Element('connection', {'from': ':%s_0' % jid, 'to': ids[i], 'fromLane': l.get('index'), 'toLane': l.get('index'), 'dir': 's', 'state': 'M'}))
                    z = '0' * len(lanes); ET.SubElement(j, 'request', dict(index=l.get('index'), response=z, foes=z, cont='0'))
                c = np.mean(X, 0); j.set('x', '%.2f' % c[0]); j.set('y', '%.2f' % c[1]); j.set('shape', '%.2f,%.2f %.2f,%.2f' % (c[0] - 1, c[1], c[0] + 1, c[1])); new_j.append(j); new_i.append(k)
        for a, gid in at: i = [s for s, _ in at].index(a); ctl[gid] = ids[i]
        last = ids[-1]
        for c in root.findall('connection'):
            if c.get('from') == eid: c.set('from', last)
        jj = J[e.get('to')]; jj.set('incLanes', ' '.join(('%s_%s' % (last, x.rsplit('_', 1)[1]) if x.rsplit('_', 1)[0] == eid else x) for x in jj.get('incLanes').split()))
    # the lanes of a group as they are called now, and its links
    con = collections.defaultdict(list)
    for t in root.findall('tlLogic'): root.remove(t)
    for c in root.findall('connection'):
        for a in ('tl', 'linkIndex'): c.attrib.pop(a, None)
        con[c.get('from') + '_' + c.get('fromLane')].append(c)
    for c in new_c: con[c.get('from') + '_' + c.get('fromLane')].append(c)
    first = {}          # a turn that waits in the middle of the junction has two curves: the junction lists the second, the connection names the first
    for L in list(con.values()):
        for c in L:
            v = c.get('via')
            if not v or c.get('from').startswith(':'): continue
            w = v
            while True:
                z = next((k.get('via') for k in con.get(w, ()) if k.get('via')), None)
                if not z: break
                w = z
            first[w] = v
    req = {}; row = {}; lane_el = {l.get('id'): l for e in list(E.values()) + new_e for l in e.findall('lane')}; tls = []
    for j in list(J.values()) + new_j:
        I = j.get('intLanes', '').split(); n = len(I)
        for q in j.findall('request'):
            i = int(q.get('index'))
            if i < n: row[first.get(I[i], I[i])] = (q, i)
            if i < n: req[first.get(I[i], I[i])] = ([first.get(I[k], I[k]) for k in range(n) if q.get('response')[-1 - k] == '1'], [first.get(I[k], I[k]) for k in range(n) if q.get('foes')[-1 - k] == '1'], q.get('cont'))
    end_of = {e: L[-1][1].rsplit('_', 1)[0] for e, L in ((e, [p for p in L if not p[1].startswith(':')]) for e, L in parts.items())}; stop = collections.defaultdict(float)          # a cut road's last piece is the one that ends at the junction
    for g in G:
        g['now'] = {}; g['links'] = []
        for l, (s, e, how) in sorted(g['lanes'].items()):
            road, k = l.rsplit('_', 1); name = '%s_%s' % (end_of.get(road, road) if how == 'end' else ctl[g['id']], k); g['now'][name] = round(e, 2) if how == 'end' else 0.0; stop[name.rsplit('_', 1)[0]] = max(stop[name.rsplit('_', 1)[0]], e if how == 'end' else 0.0)
            for c in con[name]: c.set('tl', g['id']); c.set('linkIndex', str(len(g['links']))); r = req.get(c.get('via'), ([], [], '0')); g['links'].append([name, '%s_%s' % (c.get('to'), c.get('toLane')), c.get('via'), c.get('dir'), r[0], r[1]])
        if g['links']: t = ET.Element('tlLogic', dict(id=g['id'], type='static', programID='0', offset='0')); ET.SubElement(t, 'phase', dict(duration='86400', state='G' * len(g['links']))); tls.append(t)
    for l in lane_el.values():          # the same for all lanes of a road: who changes lanes at the line would else stand beyond it, and SUMO lets him go at red
        e = stop.get(l.get('id').rsplit('_', 1)[0])
        if e is not None and float(l.get('length')) > .9: ET.SubElement(l, 'stopOffset', dict(value='%.2f' % min(e + SHY, float(l.get('length')) - .15), vClasses='all'))
    # where the line lies well before the junction, the junction's own links behind it get a light that only SUMO knows ("follow:"): green with the line's, and some seconds longer
    ln = {l.get('id'): float(l.get('length')) for e in list(E.values()) + new_e for l in e.findall('lane')}; into = collections.defaultdict(set)
    for l, L in con.items():
        if not l.startswith(':'): [into['%s_%s' % (c.get('to'), c.get('toLane'))].add(l) for c in L]
    for g in G:
        mine = set(g['now']); g['follow'] = []; todo = [(l, 0.0) for l in g['now']]; seen = set()
        while todo:
            l, d = todo.pop(0)
            for c in con.get(l, ()):
                t = '%s_%s' % (c.get('to'), c.get('toLane')); q = d + ln.get(t, 99.0) + 8.0
                if t in seen or q > 48.0 or any(x.get('tl') for x in con.get(t, ())): continue
                if not into[t] <= mine | {x for x in into[t] if '~' in x and x in mine}: continue          # somebody else drives in here too
                seen.add(t); mine.add(t)
                if any(req.get(x.get('via'), ([], [], 0))[1] for x in con.get(t, ())):
                    for x in con[t]: r = req.get(x.get('via'), ([], [], '0')); g['follow'].append([t, '%s_%s' % (x.get('to'), x.get('toLane')), x.get('via'), x.get('dir'), r[0], r[1], round(q, 1), x])
                else: todo.append((t, q))
    boss = {i: c['id'] for c in plans.controllers(G) if c['kind'] == 'stages' for z in c['stages'] for i in z}; owner = {}
    for i, g in enumerate(G):
        for x in g['links'] + g['follow']: owner.setdefault(x[2], i)
    for i, g in enumerate(G):          # only where those that cross have their light from the same controller
        lanes = {x[0] for x in g['follow'] if any(owner.get(v, i) != i and boss.get(owner[v]) == boss.get(i, '-') for v in x[5])}; g['follow'] = [x for x in g['follow'] if x[0] in lanes]
        for k, x in enumerate(g['follow']): e = x.pop(); e.set('tl', 'follow:' + g['id']); e.set('linkIndex', str(k))
    # who gives way to whom when two sides have green together: he who turns right (netconvert had the main road first, whoever turned)
    together = collections.defaultdict(set); [together[i].add((c['id'], k)) for c in plans.controllers(G) if c['kind'] == 'stages' for k, z in enumerate(c['stages']) for i in z]; ways = {x[2]: (i, x) for i, g in enumerate(G) for x in g['links'] + g['follow']}; rank = dict(s=0, l=1, L=1, r=2, R=2, t=3); turned = 0
    for v, (i, x) in ways.items():
        for w in x[5]:
            if w not in ways or not v < w or ways[w][0] == i or not together[i] & together[ways[w][0]]: continue
            j, y = ways[w]; a, b = rank.get(x[3], 0), rank.get(y[3], 0); was = (w in x[4], v in y[4]); now = (a > b, b > a) if a != b else (i > j, j > i) if was == (True, True) else was
            if now == was: continue
            turned += 1
            for (p, q), yes in zip(((v, w), (w, v)), now):
                L = ways[p][1][4]; [L.remove(q)] if q in L and not yes else L.append(q) if yes and q not in L else None; e, k = row[p][0], row[q][1]; s = list(e.get('response')); s[-1 - k] = '1' if yes else '0'; e.set('response', ''.join(s))
    # an entry with a light, and the ring beside it without one: green means go here too, and those in the ring wait (they must have had a light in the real town: the map doesn't know it)
    named = {c.get('via'): c for L in con.values() for c in L if c.get('via')}; led = 0
    for g in G:
        for x in g['links'] if g['id'] in plans.WAY else ():
            for w in [w for w in x[4] if w not in ways]:
                x[4].remove(w); led += 1
                for p, q, yes in ((x[2], w, False), (w, x[2], True)): e, k = row[p][0], row[q][1]; s = list(e.get('response')); s[-1 - k] = '1' if yes else '0'; e.set('response', ''.join(s))
                named[w].set('state', 'm'); req[w][0].append(x[2])
    # at the roundabouts cars may wait on the junction itself: the roads between two lines are too short for SUMO's rule of keeping it clear, and l4 sees to it that nobody is let into a full one
    for g in G:
        if g['site'] in plans.STEP:
            for x in g['links']: [c.set('keepClear', '0') for c in con[x[0]] if c.get('via') == x[2]]
    for g in G:
        if g['follow']: t = ET.Element('tlLogic', dict(id='follow:' + g['id'], type='static', programID='0', offset='0')); ET.SubElement(t, 'phase', dict(duration='86400', state='G' * len(g['follow']))); tls.append(t)
    lit = {c.get('from') for L in con.values() for c in L if c.get('tl')}
    for e in list(E.values()):
        if e.get('id') in lit and e.get('id') not in cuts: J[e.get('to')].set('type', 'traffic_light')
    for j in J.values():
        if j.get('type') == 'traffic_light' and not any(x.rsplit('_', 1)[0] in lit for x in j.get('incLanes').split()): j.set('type', 'priority')
    # in the order SUMO wants: curves, roads, lights, junctions, connections
    kids = list(root); [root.remove(k) for k in kids]; order = collections.defaultdict(list)
    for k in kids:
        if k.tag == 'edge' and k.get('id') in cuts: continue
        order['inner' if k.tag == 'edge' and k.get('function') == 'internal' else k.tag].append(k)
    order['inner'] += new_i; order['edge'] += new_e; order['junction'] = [j for j in order['junction'] if j.get('type') != 'internal'] + new_j + [j for j in order['junction'] if j.get('type') == 'internal']; order['connection'] += new_c
    for k in ('location', 'type', 'inner', 'edge'): [root.append(x) for x in order.pop(k, [])]
    [root.append(t) for t in tls]
    for k in ('junction', 'connection', 'roundabout'): [root.append(x) for x in order.pop(k, [])]
    for L in order.values(): [root.append(x) for x in L]
    T.write(os.path.join(WORK, 'lights.net.xml')); json.dump(dict(groups=G, parts=parts), open(os.path.join(WORK, 'groups.json'), 'w'), indent=0)
    # for the plans: from every lane the ways on, [curve, next lane, length of both, what the curve crosses or joins, what it gives way to]
    lg = {i: float(l.get('length')) for e in root.findall('edge') for l in e.findall('lane') for i in [l.get('id')]}; nx = {}
    for l, L in con.items():
        if not l.startswith(':'): nx[l] = [[c.get('via'), '%s_%s' % (c.get('to'), c.get('toLane')), lg.get(c.get('via'), 0.0), lg['%s_%s' % (c.get('to'), c.get('toLane'))], req.get(c.get('via'), ([], [], 0))[1], req.get(c.get('via'), ([], [], 0))[0], c.get('dir')] for c in L]
    json.dump(dict(next=nx, length=lg, second={w: v for w, v in first.items() if w != v}), open(os.path.join(WORK, 'ways.json'), 'w'))
    ids = {e: [e] + [q for q in dict.fromkeys(p[1].rsplit('_', 1)[0] for p in L) if q != e and not q.startswith(':')] for e, L in parts.items()}
    for t in TIMES:
        s = open(os.path.join(WORK, 'base_%s.rou.xml' % t)).read(); s = re.sub(r'edges="([^"]+)"', lambda m: 'edges="%s"' % ' '.join(q for e in m[1].split() for q in ids.get(e, (e,))), s); open(os.path.join(WORK, '%s.rou.xml' % t), 'w').write(s)
    print('%d pairs of ways where now he gives way who turns right; %d where the ring waits for a green entry' % (turned, led)); print('%d legs in %d groups (%d without a road), %d roads cut at %d lines, %d links with a light; %d groups with a junction further on: %s' % (len(R), len(G), sum(not g['links'] for g in G), len(cuts), len(new_j), sum(len(g['links']) for g in G), sum(bool(g['follow']) for g in G), ' '.join('%s+%.0fm' % (g['id'], max(x[6] for x in g['follow'])) for g in G if g['follow'])))
if __name__ == '__main__': main()
