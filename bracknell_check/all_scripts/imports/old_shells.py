"""The old plain blocks that still stand half inside the 14 parades, pubs and churches of 27 December 2026: whole houses go, not single faces.   Claude, for Project Bracknell.   Runs in the PC's own Python (numpy), next to go_all.py; what happens inside Unreal is in w9_old.py.   Tried against a pretend editor with the town's real houses only.
    import go_all as g, old_shells as o
    o.run(g)                      all places that have something left      o.run(g, 'easths', 'bullbrook')   only these
    o.run(g, *o.insides())        the same for the pub, the shops and the petrol stations: only AFTER in2:<places> (their insides_cut.json must have been applied first; it reaches only 60 cm round the shops, the old canopies are closed brick boxes round the new pumps)
    o.look('easths')              what the last run found (no Unreal needed)
    o.back(g, 'easths')           the meshes of before, the added parts out (old windows that were taken out do not come back)
Why: go_all.old() takes a face only when all three corners lie inside the new outline (+ 25 cm).  Roofs with their eaves and long walls reach further out and stayed.
Rule here: which old house stands under a new one was decided in the cloud, house by house, with the laser survey (old_parades.json.gz); a face goes when its three corners are corners of such a house, or when it lies wholly inside that house's outline and wears its paint (later cuts); never when all its corners belong to a neighbour that stays.
Files in w3: old_parades.json.gz, w9_old.py, old_shells.py.   Writes near_a_old_<place>.json, old_cut_<place>.json, old_report.json"""
import json, gzip, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); _D = {}
SKIP = ('Sky', 'Landscape', 'Cloud', 'BRK', 'SM_Walk', 'SM_Streets', 'SM_Verges', 'SM_Gardens', 'SM_Paint', 'SM_Forest', 'T4_Site_', 'T4_In_', 'T4_Place_', ' lamps ', 'T4_Islands', 'T4_Stop', 'T4_Solid', 'T4 ')
def insides(): return [k for k in data() if k.startswith('in_')]
def parades(): return [k for k in data() if not k.startswith('in_')]
def data():
    if not _D: _D.update(json.loads(gzip.open(os.path.join(HERE, 'old_parades.json.gz')).read()))
    return _D
CRUMB = [[1.0, 0.0, 0.0], [0.99, 0.01, 0.0], [0.99, 0.0, 0.01]]
class Corners:
    """is a point one of these corners (within about a centimetre)"""
    def __init__(s, P, c=2.0): s.c = c; s.k = np.unique(s.key(np.asarray(P, float).reshape(-1, 3))) if len(P) else np.zeros(0, np.int64)
    def key(s, P, d=(0, 0, 0)): q = np.floor(P / s.c + .5).astype(np.int64) + np.array(d) + (1 << 20); return (q[:, 0] << 42) | (q[:, 1] << 21) | q[:, 2]
    def has(s, P):
        P = np.asarray(P, float).reshape(-1, 3); r = np.zeros(len(P), bool)
        if len(s.k):
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    for c in (-1, 0, 1): r |= np.isin(s.key(P, (a, b, c)), s.k)
        return r
def ring_in(P, R, m=0.0):
    """points inside a ring or no more than m outside it"""
    R = np.asarray(R, float); x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool); near = np.zeros(len(P), bool)
    for a, b in zip(np.roll(R, 1, 0), R):
        k = (a[1] > y) != (b[1] > y)
        with np.errstate(all='ignore'): c ^= k & (x < (a[0] - b[0]) * (y - b[1]) / (a[1] - b[1]) + b[0])
        if m > 0: d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d + 1e-9), 0, 1); near |= np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]) <= m
    return c | near
def rings_in(P, L, m=0.0):
    r = np.zeros(len(P), bool)
    for q in L: r |= ring_in(P, q, m)
    return r
def area(T): return np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2e4
def gone(s, D, d=None):
    """D: near_a_old_<s>.json as read -> ({label: {asset, n, gone {number: []}}}, report)"""
    d = d or data()[s]; out = {}; rep = []; keep = Corners(d['keep']); found = {h['id']: 0. for h in d['go']}; H = [(h, Corners(h['corners'])) for h in d['go']]; left = []; tot = [0, 0.]
    for l, v in D.items():
        if 'SM_Houses' not in l or not v.get('tris'): continue
        T = np.array([t[2] for t in v['tris']], float).reshape(-1, 3, 3); slot = np.array([str(t[1]) for t in v['tris']]); P = T.reshape(-1, 3); a = area(T); K = keep.has(P).reshape(-1, 3); go = np.zeros(len(T), bool); known = {}
        for h, C in H:
            w = C.has(P).reshape(-1, 3).all(1) & rings_in(P[:, :2], h['rings'], 15.).reshape(-1, 3).all(1) & ~K.all(1); found[h['id']] += float(a[w].sum()); go |= w
            if w.any(): known[h['id']] = set(slot[w])
        later = np.zeros(len(T), bool)
        for h, C in H:
            w = rings_in(P[:, :2], h['rings'], 6.).reshape(-1, 3).all(1) & ~go & ~K.any(1) & (T[..., 2].min(1) > h['z'][0] - 40) & (T[..., 2].max(1) < h['z'][1] + 40); p = known.get(h['id'], set()); y = w & np.isin(slot, sorted(p)) if p else np.zeros(len(T), bool); later |= y
            for i in np.flatnonzero(w & ~y): left.append((l, str(slot[i]), round(float(a[i]), 1), 'inside an old outline, but not a face of that house and another paint'))
        go |= later; c = T.mean(1); ins = rings_in(c[:, :2], d['new'], 0.) & ~go & (T[..., 2].max(1) > d['base'] + 60)
        for i in np.flatnonzero(ins): left.append((l, str(slot[i]), round(float(a[i]), 1), 'a neighbour that stays' if K[i].any() else 'over or in the new building, belongs to no house of the list'))
        if go.any():
            out[l] = dict(asset=v['asset'], n=v['n'], gone={str(v['tris'][i][0]): [] for i in np.flatnonzero(go)})
            if go.sum() >= v['n']: i = int(T[..., 2].max(1).argmin()); out[l]['gone'][str(v['tris'][i][0])] = [CRUMB]          # a mesh must not become empty: the lowest face stays as a crumb of 1 per cent
            tot[0] += int(go.sum()); tot[1] += float(a[go].sum()); rep.append('%s: %d faces, %.0f m2 go (%d of them later cuts)' % (l, go.sum(), a[go].sum(), later.sum()))
    for h in d['go']: rep.append('  old house %s: %.0f m2 of faces found, %.0f expected, %.0f before the first cut' % (h['id'], found[h['id']], h['left'], h['m2']))
    G = {}
    for l, k, m, why in left: q = G.setdefault((l, why), [0, 0., set()]); q[0] += 1; q[1] += m; q[2].add(k)
    for (l, why), q in G.items(): rep.append('  LEFT %s: %d faces, %.0f m2, %s: %s' % (l, q[0], q[1], sorted(q[2])[:4], why))
    rep += ['  stays: ' + q for q in d.get('stays') or []]; exp = sum(h['left'] for h in d['go']); return out, dict(place=s, faces=tot[0], m2=round(tot[1], 1), expected=round(exp, 1), left_inside=round(sum(q[2] for q in left if 'belongs to no' in q[3]), 1), text=rep)
def report(s, r):
    f = os.path.join(HERE, 'old_report.json'); R = json.load(open(f)) if os.path.exists(f) else {}; R[s] = dict(r, time=time.strftime('%H:%M:%S')); json.dump(R, open(f, 'w'), indent=1)
def look(*S):
    f = os.path.join(HERE, 'old_report.json'); R = json.load(open(f)) if os.path.exists(f) else {}
    for s in S or R: print(s, {k: v for k, v in R.get(s, {}).items() if k != 'text'}); [print('   ', q) for q in R.get(s, {}).get('text', [])]
def near(g, s): b = data()[s]['box']; g.ue('old %s: what is there' % s, 'import w9_near as n; n.near({%r: %r}, "a", skip=%r)' % ('old_' + s, tuple(b), SKIP), 600, want=r'done'); return json.load(open(os.path.join(HERE, 'near_a_old_%s.json' % s)))
def one(g, s):
    d = data()[s]
    if not d['go'] and not d['add']: g.say('  %s: nothing of the old block is left there; %s' % (s, '; '.join(d['stays']))); report(s, dict(place=s, faces=0, m2=0, expected=0, left_inside=0, text=d['stays'])); return
    L = 'import w9_old as w; '; C, r = gone(s, near(g, s)); [g.say('  ' + q) for q in r['text']]
    if r['expected'] > 30 and r['m2'] < (.2 if s.startswith('in_') else .5) * r['expected'] and not g.done().get('old:' + s):          # insides: the cut list of 20:34 has taken some of their large flat faces already (BP Bagshot Road: one of 152 m2)
        raise g.Stop('%s: only %.0f m2 of the old block found, %.0f expected: look first' % (s, r['m2'], r['expected']))
    if r['m2'] > 1.6 * sum(h['m2'] for h in d['go']) + 20: raise g.Stop('%s: %.0f m2 would go, more than the old houses ever had: look first' % (s, r['m2']))
    if C: json.dump(C, open(os.path.join(HERE, 'old_cut_%s.json' % s), 'w')); g.ue('old %s: cut' % s, L + 'w.cut(%r, %r)' % (s, 'o' + time.strftime('%d%H%M%S')), 900, want=r'cut done')
    if d['add']: g.ue('old %s: closed parts' % s, L + 'w.stand(%r)' % s, 300, want=r'standing', bad=r'no paint')
    if C: g.ue('old %s: old windows' % s, L + 'w.sweep(%r)' % s, 600, want=r'old windows out')
    C2, r2 = gone(s, near(g, s)); r['after'] = dict(faces=r2['faces'], m2=r2['m2'], left_inside=r2['left_inside']); report(s, r)
    if r2['m2'] > 1: raise g.Stop('%s: %.0f m2 of the old block still there after the cut: look first' % (s, r2['m2']))
    g.say('  %s: %d faces, %.0f m2 of the old block out, %d new parts, over the new building still from others: %.0f m2' % (s, r['faces'], r['m2'], len(d['add']), r2['left_inside']))
def run(g, *S, again=False):
    for s in S or parades():
        if s.startswith('in_') and not any(k == 'in:' + s[3:] for k in g.done()): g.say('old %s: the stage in2 with %s first' % (s, s[3:])); return False
        if g.done().get('old:' + s) and not again: g.say('old', s, 'was done at', g.done()['old:' + s]); continue
        t = time.time(); g.say('STAGE old:' + s)
        try: g.first(); one(g, s); g.save(); g.mark('old:' + s); g.say('STAGE old:%s DONE in %.0f s' % (s, time.time() - t))
        except g.Stop as e: g.say('STAGE old:%s STOPPED: %s' % (s, e)); return False
    return True
def back(g, *S):
    for s in S: g.ue('old %s: back' % s, 'import w9_old as w; w.back(%r)' % s, 400, want=r'back done'); q = g.done(); q.pop('old:' + s, None); json.dump(q, open(g.DONE, 'w'))
    g.save()
