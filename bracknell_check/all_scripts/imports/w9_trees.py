"""All changes to the trees of map v4.3 in one stage (27 December 2026): which are evergreen and which bare in winter, from the laser survey of January 2020, and every tree that was seen on Street View, in papers or in the way of a new place.   Claude, for Project Bracknell.   NOT RUN YET in Unreal; tried against next/stage_test's strict pretend editor.
Before it: w9_tree_import.py windowless (three new shapes and their leaf paints), then scan /Game/Bracknell_v3/Town_v4_3/Trees_20261227.
check()                what is there, what is missing
go('E488_N167')        one square of a kilometre: finds every tree of the list in the town's own volume by its place, puts the new ones into a volume of their own ('T4 ever trees E488000_N167000': the word ' trees ' lets winter_r1 take their leaves off), then takes the old ones out
count('E488_N167')     in the NEXT job (the pieces come after the job): are all there?   Then save.
back('E488_N167')      the old trees stand again, exactly as they were; back() all squares
squares()              the names, the ones with most changes in sight first
Nothing is made anew: the town's own volumes and graphs stay, only pieces go out of them.  What went out stands in trees\\was_<square>.json."""
import gzip, json, math, os, sys, time, importlib, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE)
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', B + r'\unreal_scripts_r16', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import w9_put as wp
E = unreal.EditorAssetLibrary; ISM = wp.ISM; H = '/Game/Bracknell_v3/Town_v4_3/Trees_20261227'; F = os.path.join(HERE, 'trees'); FOLD = 'Town v4/Trees'; NEW = 'T4 ever trees '; CEN = 'T4 r27 centre trees'; PUT = os.path.join(F, 'put.json'); ea = wp.ea
def data():
    global _D
    try: return _D
    except NameError: _D = json.loads(gzip.open(os.path.join(F, 'trees.json.gz')).read()); return _D
def squares(): D = data()['squares']; return sorted(D, key=lambda k: -D[k]['seen'])
def whole(k): return '%s000_%s000' % tuple(k.split('_'))
def note(k, v):
    D = json.load(open(PUT)) if os.path.exists(PUT) else {}
    if v is None: D.pop(k, None)
    else: D[k] = v
    json.dump(D, open(PUT, 'w'))
def noted(): return json.load(open(PUT)) if os.path.exists(PUT) else {}
def labels(word): return {str(d.label): d for d in wp.descs(word)}
def stands(lab): return lab in labels(' trees ') or any(a.get_actor_label() == lab for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume))          # a volume that is not saved yet has no entry in the map's list
def load(names):
    """brings volumes into the editor that are in the map but not in the memory; answers {label: actor}"""
    D = labels(' trees '); [D.update(labels(w)) for w in ('T4 giant redwoods', CEN, 'T4 wood ivy ')]; L = [D[n].guid for n in names if n in D]
    if L: unreal.WorldPartitionBlueprintLibrary.load_actors(L)
    return {a.get_actor_label(): a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume) and a.get_actor_label() in names}
def check():
    J = data(); S = J['squares']; miss = [n for n, p in J['paths'].items() if not E.does_asset_exist(p)]; L = labels(' trees '); vol = [S[k]['vol'] for k in S if S[k]['vol'] not in L]; here = {a.get_actor_label() for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)}; done = [k for k in S if NEW + whole(k) in L or NEW + whole(k) in here]
    print('shapes missing:', miss, '| volumes missing:', vol, '| squares', len(S), 'done already', len(done), '| other kind', sum(len(s['kind']) for s in S.values()), 'out', sum(len(s['out']) for s in S.values()), 'new', sum(len(s['new']) for s in S.values()), 'crowns the map lacked', sum(len(s.get('more') or ()) for s in S.values()))
def pieces(a):
    """every tree of a volume: (component, number, mesh name, x, y, z, scale xy, scale z)"""
    for c in a.get_components_by_class(ISM):
        m = c.get_editor_property('static_mesh')
        if not m or not m.get_name().startswith('SM_Tree_'): continue
        n = m.get_name()
        for i in range(c.get_instance_count()): t = c.get_instance_transform(i, True); p = t.translation; s = t.scale3d; yield c, i, n, p.x, p.y, p.z, s.x, s.z
def find(a, rows):
    """each row's own tree: at its place (8 cm), or up to 3.2 m off when an earlier step moved it (same shape, same height); answers {number of the row: piece}, and the rows that are not there"""
    G = {}
    for q in pieces(a): G.setdefault((int(q[3] // 100), int(q[4] // 100)), []).append(q)
    got = {}; none = []; used = set()
    for k, r in enumerate(rows):
        n, x, y, sz = r[0], r[1], r[2], r[5]; cx, cy = int(x // 100), int(y // 100); best = None
        for q in (q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in G.get((cx + i, cy + j), ())):
            if q[2] == n and abs(q[3] - x) < 8 and abs(q[4] - y) < 8 and (id(q[0]), q[1]) not in used: best = q; break
        if best is None:
            L = [q for i in range(-4, 5) for j in range(-4, 5) for q in G.get((cx + i, cy + j), ()) if q[2] == n and abs(q[7] - sz) < .004 * sz + .0005 and math.hypot(q[3] - x, q[4] - y) < 320 and (id(q[0]), q[1]) not in used]
            if L: best = min(L, key=lambda q: math.hypot(q[3] - x, q[4] - y))
        if best is None: none.append(k); continue
        used.add((id(best[0]), best[1])); got[k] = best
    return got, none
def volume(label, rows):
    """rows {mesh name: [[x, y, z, yaw, sxy, sz], ...]}: one volume with its own graph, made as the town's own tree volumes are (bracknell_map_r2.volume)"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); P = data()['paths']; home = H + '/Graphs'; V = unreal.Vector; A = []; M = {n: unreal.load_asset(P[n]) for n in rows}; bad = [n for n, m in M.items() if m is None]
    if bad: raise RuntimeError('look first: shapes not imported: %s' % bad)
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); nm0 = nm; i = 1
    while E.does_asset_exist(home + '/' + nm): i += 1; nm = '%s_%d' % (nm0, i)          # twice within one second
    graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node')
    for n in sorted(rows):
        Q = []
        for i, (x, y, z, yaw, sxy, sz) in enumerate(rows[n]):
            p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=V(x, y, z), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=V(sxy, sxy, sz))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); p.set_editor_property('bounds_min', V(-100.0, -100.0, 0.0)); p.set_editor_property('bounds_max', V(100.0, 100.0, 200.0)); Q.append(p); A.append((x, y, z))
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', M[n])
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); X, Y, Z = zip(*A); x0, x1, y0, y1 = min(X) - 900, max(X) + 900, min(Y) - 900, max(Y) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, V((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(FOLD); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
    vol.set_actor_scale3d(V(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(3000.0, (max(Z) - min(Z)) / 2 + 3000) / max(ext.z, 1e-3))); c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); return len(A)
def go(k, least=.9, more=True):
    """more=False leaves out the crowns that the laser saw and the map never had (rows 'more')"""
    J = data(); S = J['squares'][k]; lab = NEW + whole(k); ivy = 'T4 wood ivy ' + k
    if stands(lab): print(k, 'is there already:' if k in noted() else 'look first: half done, back(%r) first:' % k, lab); return
    A = load([S['vol'], 'T4 giant redwoods', CEN, ivy]); a = A.get(S['vol'])
    if a is None: print('look first: no volume', S['vol']); return
    there = {w: bool(wp.descs(w)) or any(w in b.get_actor_label() for b in ea().get_all_level_actors()) for w in {r[6] for r in S['out'] if len(r) > 6}}; rows = S['kind'] + [r for r in S['out'] if len(r) < 7 or there[r[6]]]; nk = len(S['kind'])          # a tree with a word goes only where the thing of that name stands in the map (the new reservoir, whose outline is a guess)
    got, none = find(a, rows); before = sum(c.get_instance_count() for c in a.get_components_by_class(ISM))
    if rows and len(got) < least * len(rows): print('look first: only %d of %d trees of the list found in %s (%d pieces)' % (len(got), len(rows), S['vol'], before)); return
    put = {}; was = []; far = 0; z = wp.ground([q for q in ea().get_all_level_actors() if isinstance(q, unreal.PCGVolume)])
    for i, q in got.items():
        r = rows[i]; was.append([q[2], round(q[3], 1), round(q[4], 1), round(q[5], 1), r[3], round(q[6], 4), round(q[7], 4)]); far += math.hypot(q[3] - r[1], q[4] - r[2]) > 8
        if i >= nk: continue
        n, yaw, sxy, sz, x, y = r[6:12]; f = min(1.0, q[6] / r[4]) if r[4] else 1.0; f = f if f < .97 else 1.0          # an earlier step drew its crown in (trees by the railway): the new one too
        if x is None: x, y, h = q[3], q[4], q[5]
        else: h = z(x, y); h = q[5] if h is None or abs(h - q[5]) > 150 else h - 5.0
        put.setdefault(n, []).append([x, y, h, yaw, sxy * f, sz])
    red = [(q[2], q[3], q[4], l == CEN) for l, v in A.items() for q in pieces(v) if l == CEN or 'Wellingtonia' in q[2]] if any(r[7] for r in S['new']) else []; skip = low = held = 0          # the stage r27centre may have planted the town centre's small trees already: then mine stay out
    for soft, (n, x, y, zz, yaw, sxy, sz, unless) in [(False, r) for r in S['new']] + [(True, r) for r in (S.get('more') or ()) if more]:
        if unless and any((c or m == n) and math.hypot(p - x, q - y) < unless for m, p, q, c in red): skip += 1; continue
        h = z(x, y, True)
        if h is None or (zz and abs(h - zz) > 150):
            if soft: held += 1; continue          # a house or a new place stands there now
            low += 1; h = zz
        if not h: continue
        put.setdefault(n, []).append([x, y, h - 5.0, yaw, sxy, sz])
    made = volume(lab, put) if put else 0; json.dump(dict(vol=S['vol'], rows=was), open(os.path.join(F, 'was_%s.json' % k), 'w')); R = {}          # first the new ones stand, then the list of the old ones is written, then the old ones go
    for q in got.values(): R.setdefault(id(q[0]), (q[0], []))[1].append(q[1])
    a.modify()
    for c, L in R.values(): c.modify(); c.remove_instances(sorted(L))
    left = sum(c.get_instance_count() for c in a.get_components_by_class(ISM)); gone = 0; v = A.get(ivy)
    if v is not None:          # ivy on a trunk that is another tree now, or none
        P = {(round(w[1] / 20), round(w[2] / 20)) for w in was}
        for c in v.get_components_by_class(ISM):
            D = [i for i in range(c.get_instance_count()) for p in (c.get_instance_transform(i, True).translation,) if any((round(p.x / 20) + i_, round(p.y / 20) + j_) in P for i_ in (-1, 0, 1) for j_ in (-1, 0, 1))]
            if D: v.modify(); c.modify(); c.remove_instances(D); gone += len(D)
    note(k, dict(new=made, before=before, left=left, out=len(got))); print('%s: %d of %d trees found (%d had been moved before), %d new pieces, %d stood there already, %d on the height of the list, %d left out (something stands there now); old volume %d -> %d; ivy off %d; not found %s' % (k, len(got), len(rows), far, made, skip, low, held, before, left, gone, [[rows[i][0][8:], rows[i][1], rows[i][2]] for i in none[:4]]))
def count(k=None):
    D = noted(); L = [k] if k else sorted(D)
    if k and k not in D: print(k, 'is not done yet'); return
    A = load([NEW + whole(q) for q in L] + [data()['squares'][q]['vol'] for q in L]); bad = {}; n = 0
    for q in L:
        w = A.get(NEW + whole(q)); have = sum(c.get_instance_count() for c in w.get_components_by_class(ISM)) if w else 0; o = A.get(data()['squares'][q]['vol']); left = sum(c.get_instance_count() for c in o.get_components_by_class(ISM)) if o else -1; n += have
        if have != D[q]['new'] or left != D[q]['left']: bad[q] = (have, D[q]['new'], left, D[q]['left'])
    print('squares', len(L), 'new pieces', n, 'not as planned', bad)
def back(k=None):
    J = data()
    for q in ([k] if k else sorted(noted())):
        f = os.path.join(F, 'was_%s.json' % q)
        if not os.path.exists(f):          # stopped before the old ones went out: only the new volume goes
            w = load([NEW + whole(q)]).get(NEW + whole(q)); print(q, 'new volume taken away, the old trees had not been touched' if w else 'nothing to bring back')
            if w: ea().destroy_actor(w)
            note(q, None); continue
        W = json.load(open(f)); A = load([NEW + whole(q), W['vol']]); a = A.get(W['vol']); C = {}
        if a is None: print('look first: no volume', W['vol']); continue
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh')
            if m: C.setdefault(m.get_name(), c)
        miss = sorted({r[0] for r in W['rows']} - set(C))
        if miss: print('look first: the volume holds no piece of', miss); continue
        a.modify(); here = {(p[2], round(p[3]), round(p[4])) for p in pieces(a)}; n_ = 0          # one that is still there (a stop half way) does not come twice
        for n, x, y, z, yaw, sxy, sz in W['rows']:
            if any((n, round(x) + i, round(y) + j) in here for i in (-1, 0, 1) for j in (-1, 0, 1)): continue
            c = C[n]; c.modify(); n_ += 1; c.add_instance(unreal.Transform(location=unreal.Vector(x, y, z), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(sxy, sxy, sz)), True)
        w = A.get(NEW + whole(q))
        if w: ea().destroy_actor(w)
        note(q, None); os.replace(f, f[:-5] + '_back.json'); print(q, 'back:', n_, 'of', len(W['rows']), 'trees')
def look():
    """places worth a picture: [name, x, y, z, yaw, pitch] for the driver's cameras"""
    print(json.dumps(data()['look']))
