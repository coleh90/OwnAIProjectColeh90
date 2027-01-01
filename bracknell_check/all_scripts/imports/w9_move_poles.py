"""Bus-stop poles, lamps, a signal cabinet and some garden fences out of the way of our own buses and cars (27 December 2026).   Claude, for Project Bracknell.   NOT RUN YET.
Needs beside it: move_poles.json, the new stops7.json and lamps3_rows.json (they hold the same new places), w9_stops7.py, w9_stops_again.py (with w9_stop_glass.py), w9_lamps3.py, w9_put.py.
Open editor, no game running:   import w9_move_poles as m;   m.check()   m.go()   (when it prints AGAIN: 20 s later, in a new job, m.go() once more)   -> later job: m.look()   -> pictures from m.spots() -> save.        m.back() puts every piece back where it stood.
The pieces are moved inside their volumes ('T4 stops <square>', 'T4 lamps <square>'); no volume is made anew.  Signs, timetables and the light on the ground follow.
Any order with w9_stops_again and w9_lamps_rust is right: go() runs w9_stops_again first when its five squares do not fit the new list yet, and what stands at its new place already is left alone."""
import json, os, math, copy, unreal, w9_stops7 as s, w9_lamps3 as L
wp = s.wp; HERE = os.path.dirname(os.path.abspath(__file__)); WAS = os.path.join(HERE, 'move_poles_was.json')          # what go() did, for back()
def data(): return s.J('move_poles.json')
def was(): return json.load(open(WAS)) if os.path.exists(WAS) else []
def puts(): return json.load(open(s.PUT)) if os.path.exists(s.PUT) else {}
def label(q): return ('T4 stops ' if q['list'] == 'stops7' else 'T4 lamps ') + q['sq']
def volumes():
    W_ = unreal.WorldPartitionBlueprintLibrary; W_.load_actors([d.guid for w in ('T4 stops ', 'T4 lamps ') for d in wp.descs(w)]); return {a.get_actor_label(): a for a in s.ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith(('T4 stops ', 'T4 lamps '))}
def same(name, what):
    """is this mesh the piece meant?  (a second version ends in _v2, a shelter's panes in _glass, a rust-brown lamp in _rust)"""
    w = 'SM_Street_Cabinet_S' if what == 'cab' else what if what.startswith('SM_') else 'SM_Stop_' + what; return name == w or name.startswith((w + '_v', w + '_glass', w + '__')) or name == w + '_rust'
def find(a, what, x, y, r=6.0):
    """[(component, number, transform)] of this kind of piece within r cm of a place"""
    out = []
    if a is None: return out
    for c in a.get_components_by_class(wp.ISM):
        m = c.get_editor_property('static_mesh')
        if not m or not same(m.get_name(), what): continue
        for i in range(c.get_instance_count()):
            t = c.get_instance_transform(i, True); p = t.translation
            if abs(p.x - x) < r and abs(p.y - y) < r: out.append((c, i, t))
    return out
def unfit(V):
    """squares of w9_stops_again that were not stood with the new list yet"""
    import w9_stops_again as g; R = s.J('stops7.json'); Z = puts(); return [q for q in g.SQ if q in R and (len(Z.get(q, ())) != len(R[q]) or any(not find(V.get('T4 stops ' + q), t['k'], t['x'], t['y']) for t in R[q]))]
def check():
    D = data(); V = volumes(); n = dict(old=0, new=0); lost = []
    for q in D['moves']:
        a = V.get(label(q))
        if find(a, q['what'], *q['at']): n['old'] += 1
        elif find(a, q['what'], *q['to']): n['new'] += 1
        else: lost.append((q['list'], q['what'], q['at'], q['why'][:40]))
    t = sum(bool(find(V.get(label(q)), q['thing']['k'], q['thing']['x'], q['thing']['y'])) for q in D['take']); print('moves', len(D['moves']), '| still at the old place', n['old'], '| at the new place already', n['new'], '| NOT FOUND', lost, '| to take out', t, 'of', len(D['take']), '| squares for w9_stops_again first', unfit(V), '| small pieces to go', len(D['out'])); return not lost
def heights(q, z, D7):
    """the ground under the thing at its new place, as w9_stops7.stand() and w9_lamps3.volume() take it; None when there is no ground"""
    x, y = q['to']; f = D7[q['what']]['foot'] if q['list'] == 'stops7' else None
    if f is None: return z(x, y)
    c, d = math.cos(math.radians(q['yaw'])), math.sin(math.radians(q['yaw'])); g = []
    for u, v in ([(f[0] * .8 + (f[1] - f[0]) * .8 * i / 2, f[2] + (f[3] - f[2]) * k) for i in (0, 1, 2) for k in (.15, .85)] if f[1] - f[0] > 100 else ((0, 0), (12, 0), (-12, 0), (0, 12), (0, -12))):
        h = z(x + c * u - d * v, y + d * u + c * v)
        if h is not None: g.append(h)
    g.sort(); return g[len(g) // 2] if g else None
def put(c, i, t, x, y, h, yaw):
    v = t.scale3d; return c.update_instance_transform(i, unreal.Transform(location=unreal.Vector(x, y, h), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(v.x, v.y, v.z)), True, True, True)
def lenses(q, xy, h, yaw, T):
    """where the light of a lamp hangs (as w9_lamps3.volume() writes it down)"""
    if q['list'] != 'lamps3' or q['what'] not in T: return []
    sz, sxy = q['scale']; c, d = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return [[round(xy[0] + c * p[0] * sxy - d * p[1] * sxy), round(xy[1] + d * p[0] * sxy + c * p[1] * sxy), round(h + p[2] * sz - 4)] for p in T[q['what']]['lens']]
def light(q, xy0, h0, yaw0, xy1, h1, yaw1, lit, T):
    A, B_ = lenses(q, xy0, h0, yaw0, T), lenses(q, xy1, h1, yaw1, T); n = 0
    for a, b in zip(A, B_):
        L_ = [e for e in lit.get(q['sq'], ()) if abs(e[0] - a[0]) < 25 and abs(e[1] - a[1]) < 25]
        for e in L_[:1]: e[0:3] = b; n += 1
    return n
def signs(R):
    """all signs and timetables again, and the lamps in the shelters, from a list of stops (w9_stops7 reads its own file, so it is given this list for the moment)"""
    keep = s.J; s.J = lambda n: R if n == 'stops7.json' else keep(n)
    try: s.words(); s.night()
    finally: s.J = keep
def gone(P):
    """small pieces that go for good: two parked cars in our made-up bays where a shelter really is, and garden fences that closed plots across a road at the edge of a map square.   P [[beginning of the mesh's name, x, y, yaw]] -> [(volume, mesh, transform, yaw)] of what went"""
    if not P: return []
    W_ = unreal.WorldPartitionBlueprintLibrary; want = set()
    for n, x, y, w in P:
        for e in (-1, 1):
            for f in (-1, 1): X, Y = 488000 + x / 100 + e, 168000 - y / 100 + f; want |= {'E%d_N%d' % (X // 250 * 250, Y // 250 * 250), 'E%d_N%d' % (X // 1000, Y // 1000), 'E%d_N%d' % (X // 1000 * 1000, Y // 1000 * 1000)}
    W_.load_actors([d.guid for d in (W_.get_actor_descs() or []) if str(d.label).split(' ')[-1] in want and ' trees ' not in str(d.label)]); out = []
    for a in s.ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or ' trees E' in a.get_actor_label() or a.get_actor_label().startswith(('T4 lamps ', 'T4 stops ')): continue
        o, e = a.get_actor_bounds(False); Q = [q for q in P if abs(o.x - q[1]) < e.x + 300 and abs(o.y - q[2]) < e.y + 300]
        if not Q: continue
        for c in a.get_components_by_class(wp.ISM):
            m = c.get_editor_property('static_mesh'); k = m.get_name() if m else ''; N = [q for q in Q if k.startswith(q[0])]
            if not N: continue
            T = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True); v = t.translation; q = next((q for q in N if abs(v.x - q[1]) < 15 and abs(v.y - q[2]) < 15), None)
                if q: T.append((i, t, q[3]))
            if T: a.modify(); c.modify(); c.remove_instances([i for i, t, w in T]); out += [(a.get_actor_label(), k, t, w) for i, t, w in T]
    return out
def go():
    D = data(); V = volumes(); bad = unfit(V)
    if bad:          # new volumes get their pieces only when this editor job has ended
        print('first w9_stops_again for', bad); import w9_stops_again as g; g.go(); print('AGAIN: the five squares are filled after this job; call go() once more in the next one (20 s later)'); return False
    R = s.J('stops7.json'); Z = puts(); D7 = s.J('stops7_shapes.json'); T = L.J('lamps3.json'); lit = json.load(open(L.LIT)) if os.path.exists(L.LIT) else {}; W = was(); z = wp.ground([a for a in s.ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]); n = dict(moved=0, there=0, lights=0); lost = []; odd = []
    for q in D['moves']:
        a = V.get(label(q)); F = find(a, q['what'], *q['at'])
        if not F:
            if find(a, q['what'], *q['to']): n['there'] += 1
            else: lost.append((q['list'], q['what'], q['at'], q['why'][:40]))
            continue
        h0 = F[0][2].translation.z; h = heights(q, z, D7); want = h0 + q['step'] if q.get('step') is not None else None
        if h is None or abs(h - h0) > 80: odd.append((q['what'], q['to'], 'ground', h, 'stood at', round(h0, 1))); h = want if want is not None else h0
        a.modify()
        for c, i, t in F: c.modify(); put(c, i, t, *q['to'], h, q['yaw'])
        n['moved'] += 1; n['lights'] += light(q, q['at'], h0, q['was_yaw'], q['to'], h, q['yaw'], lit, T); k = next((k for k, t in enumerate(R[q['sq']]) if t['k'] == q['what'] and abs(t['x'] - q['to'][0]) < 6 and abs(t['y'] - q['to'][1]) < 6), None) if q['list'] == 'stops7' else None
        if k is not None and len(Z.get(q['sq'], ())) == len(R[q['sq']]): Z[q['sq']][k] = round(h, 1)
        W.append(dict(q, h0=h0, h1=h, row=k))
    for q in D['take']:
        t = q['thing']; a = V.get(label(q)); F = find(a, t['k'], t['x'], t['y'])
        for c, i, tr in F: a.modify(); c.modify(); W.append(dict(q, h0=tr.translation.z)); c.remove_instances([i])
        n['taken'] = n.get('taken', 0) + len(F)
    C = gone(D['out']); W += [dict(small=True, vol=a, mesh=m, x=t.translation.x, y=t.translation.y, z=t.translation.z, yaw=w, s=[t.scale3d.x, t.scale3d.y, t.scale3d.z]) for a, m, t, w in C]; n['small pieces out (of %d)' % len(D['out'])] = len(C)
    json.dump(W, open(WAS, 'w')); json.dump(Z, open(s.PUT, 'w'))
    if lit: json.dump(lit, open(L.LIT, 'w')); L.night()
    signs(R); print('done', n, '| NOT FOUND', lost, '| ground odd (height taken from the list)', odd); return not lost
def look():
    """in a later job than go(): are all stops there, and does everything stand at its new place?"""
    s.look(); return check()
def back():
    """everything as it stood before go() (the shelters of w9_stops_again stay as they are)"""
    W = was()
    if not W: print('nothing to put back'); return
    V = volumes(); R = copy.deepcopy(s.J('stops7.json')); Z = puts(); T = L.J('lamps3.json'); lit = json.load(open(L.LIT)) if os.path.exists(L.LIT) else {}; A = {a.get_actor_label(): a for a in s.ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)}; n = {}; tr = lambda x, y, h, yaw, v: unreal.Transform(location=unreal.Vector(x, y, h), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(*v))
    for q in reversed(W):
        if q.get('small') or 'thing' in q:
            a = A.get(q['vol'] if q.get('small') else label(q)); what = q['mesh'] if q.get('small') else q['thing']['k']; x, y, h, yaw, v = (q['x'], q['y'], q['z'], q['yaw'], q['s']) if q.get('small') else (q['thing']['x'], q['thing']['y'], q['h0'], q['thing']['yaw'], (1, 1, 1))
            for c in (a.get_components_by_class(wp.ISM) if a else ()):
                m = c.get_editor_property('static_mesh')
                if m and (m.get_name() == what or not q.get('small') and same(m.get_name(), what)): a.modify(); c.modify(); c.add_instance(tr(x, y, h, yaw, v), True); n['put back'] = n.get('put back', 0) + 1; break
            if 'thing' in q: R[q['sq']].insert(q['row'], q['thing']); Z[q['sq']].insert(q['row'], round(q['h0'], 1))
            continue
        a = V.get(label(q)); F = find(a, q['what'], *q['to'])
        if F: a.modify()
        for c, i, t in F: c.modify(); put(c, i, t, *q['at'], q['h0'], q['was_yaw'])
        n['moved back'] = n.get('moved back', 0) + bool(F); light(q, q['to'], q['h1'], q['yaw'], q['at'], q['h0'], q['was_yaw'], lit, T)
        for k, t in enumerate(R[q['sq']] if q['list'] == 'stops7' else ()):
            if t['k'] == q['what'] and abs(t['x'] - q['to'][0]) < 6 and abs(t['y'] - q['to'][1]) < 6: t['x'], t['y'] = q['at']; t['yaw'] = q['was_yaw']; Z[q['sq']][k] = round(q['h0'], 1)
    if lit: json.dump(lit, open(L.LIT, 'w')); L.night()
    json.dump(Z, open(s.PUT, 'w')); signs(R); os.replace(WAS, WAS[:-5] + '_undone.json'); print('back', n, '(the lists stops7.json and lamps3_rows.json keep the new places)')
def spots():
    """places to look from: [name, x, y, z, yaw, pitch], eye height, about 9 m away on the road's side of each moved thing"""
    V = volumes(); O = []
    for q in data()['moves']:
        F = find(V.get(label(q)), q['what'], *q['to'])
        if F: h = F[0][2].translation.z; dx, dy = q['at'][0] - q['to'][0], q['at'][1] - q['to'][1]; l = math.hypot(dx, dy) or 1; O.append([q['why'][:28], round(q['to'][0] + dx / l * 900), round(q['to'][1] + dy / l * 900), round(h + 165), round(math.degrees(math.atan2(-dy, -dx)), 1), -4])
    return O
