"""l7: where the Department for Transport counted cars, as gates across the roads of traffic_net.bin.   python3 l7_points.py count_points_raw.json   -> count_points.json   (jobs 30 and 26)

count_points_raw.json: the answer of https://roadtraffic.dft.gov.uk/api/count-points?filter[local_authority_id]=180 (Open Government Licence v3.0).
Every place gets one gate: a straight line across the road at the point, as wide as the lanes that belong to it.  Which road that is, is looked up in OpenStreetMap (../../satnav/roads.json.gz): the number of the road for an A or B road, else the nearest one.
A gate: e, n (metres), c, s (the way "forward" points, Unreal axes), left, right (metres to both sides that belong to the road), forward (compass direction)"""
import gzip, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'odd')); import recording as RC
def crossings(P, x, y, c, s, far):
    """where a line of points crosses the gate through x, y (forward c, s): [(metres to the right, cos of its direction against forward)]"""
    d = P - (x, y); al = d[:, 0] * c + d[:, 1] * s; la = d[:, 1] * c - d[:, 0] * s; k = np.flatnonzero((al[:-1] < 0) != (al[1:] < 0)); out = []
    for i in k:
        f = -al[i] / (al[i + 1] - al[i]); q = la[i] + f * (la[i + 1] - la[i]); v = P[i + 1] - P[i]
        if abs(q) < far: out.append((q / 100, float((v[0] * c + v[1] * s) / (np.hypot(*v) + 1e-9))))
    return out
def main(raw):
    X = json.load(open(raw))['data']; N = RC.Net(); W = json.load(gzip.open(os.path.join(HERE, '..', '..', 'satnav', 'roads.json.gz'), 'rt'))['ways']; ways = []
    for w in W:
        t = w.get('tags', w); p = np.array(w.get('pts') or w.get('points') or w.get('p'), float)
        if len(p) > 1 and t.get('highway') in ('trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'): ways.append((t, np.c_[(p[:, 0] - 488000) * 100, (168000 - p[:, 1]) * 100]))
    out = []; seen = {}
    for p in sorted(X, key=lambda q: q['id']):
        e, n = p['easting'], p['northing']
        if not (485000 <= e <= 490000 and 165000 <= n <= 172000): continue
        if (e, n) in seen: seen[e, n]['ids'].append(p['id']); continue
        x, y = (e - 488000) * 100.0, (168000 - n) * 100.0; major = p['road_name'][0] in 'AB' and len(p['road_name']) > 1; best = None
        for t, q in ways:
            if major and p['road_name'] not in t.get('ref', '').replace(' ', '').split(';'): continue
            a, b = q[:-1], q[1:]; v = b - a; f = np.clip(((x - a[:, 0]) * v[:, 0] + (y - a[:, 1]) * v[:, 1]) / np.maximum((v ** 2).sum(1), 1e-9), 0, 1); z = a + v * f[:, None]; d = np.hypot(z[:, 0] - x, z[:, 1] - y); i = int(np.argmin(d))
            if best is None or d[i] < best[0]: best = (float(d[i]), t, z[i], v[i] / np.hypot(*v[i]))
        d, t, at, v = best; c, s = map(float, v); mark = t.get('ref') or t.get('name'); same = []
        for t2, q in ways:
            if (t2.get('ref') or t2.get('name')) != mark and t2 is not t: continue
            for la, co in crossings(q, at[0], at[1], c, s, 4000): same.append((la, abs(co), t2))
        same = [z for z in same if z[1] > .8]; lo, hi = min(z[0] for z in same), max(z[0] for z in same); lanes = []
        for l in range(len(N.len)):
            q = N.pts[N.start[l]:N.start[l + 1], :2]
            if np.min(np.abs(q[:, 0] - at[0])) > 4000 or np.min(np.abs(q[:, 1] - at[1])) > 4000: continue
            lanes += [(la, co, l) for la, co in crossings(q, at[0], at[1], c, s, 4000) if abs(co) > .8 and lo - 9 < la < hi + 9]
        g = dict(id=p['id'], ids=[p['id']], road=p['road_name'], name=t.get('name', ''), e=round(488000 + at[0] / 100, 1), n=round(168000 - at[1] / 100, 1), c=round(c, 4), s=round(s, 4), left=round(-min([z[0] for z in lanes] + [0]) + 1.8, 1), right=round(max([z[0] for z in lanes] + [0]) + 1.8, 1), forward=round(math.degrees(math.atan2(c, -s)) % 360), lanes=[sum(z[1] > 0 for z in lanes), sum(z[1] < 0 for z in lanes)])
        seen[e, n] = g; out.append(g); print(g['id'], g['road'], g['name'], '%.0f m from the point' % (d / 100), 'lanes forward/back', g['lanes'], 'from -%.1f to %.1f m' % (g['left'], g['right']), sorted('%.1f%s' % (z[0], '+' if z[1] > 0 else '-') for z in lanes))
    json.dump(dict(what="the Department for Transport's count points in the town (Open Government Licence v3.0, roadtraffic.dft.gov.uk), as gates across the roads: see l7_points.py", points=out), open(os.path.join(HERE, 'count_points.json'), 'w'), indent=0); print(len(out), 'places')
if __name__ == '__main__': main(sys.argv[1])
