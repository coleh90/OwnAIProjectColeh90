"""Dense edges for the woods in map v4.3 (the owner, 27 December 2026: "Compare foliage/tree density to street view photos").   Claude, for Project Bracknell.   NOT RUN YET.
Order (open editor, no game running):  w9_edge_import windowless, scan ->  check()  -> stand(0, 6)  stand(6, 12) ... stand(42, 48)  -> ivy(0, 24)  ivy(24, 48)  -> north(0, 5)  north(5, 10)  -> shelter()  -> later job  count()  -> save -> pictures.
stand(): shrubs, young trees, brambles and ground cover, one volume a square, every plant on the ground that is really there; nothing grows where one of our own things of 26 and 27 December stands.
ivy(): ivy on trunks; it takes the tree's own place, turn and size.   north(): the ordinary undergrowth for the woods of Binfield, Warfield and Whitegrove, which had none.   out(word) takes volumes away again."""
import json, gzip, os, sys, math, time, unreal, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE)
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', B + r'\unreal_scripts_r16', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import w9_put as wp, cuts_r1 as cr
E = unreal.EditorAssetLibrary; T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Wood_edges_20261227'; FOLD = 'Town v4/Wood edges'; F = os.path.join(HERE, 'edges'); PUT = os.path.join(F, 'put.json')
OURS = ('T4_Site_', 'T4_Pitches', 'T4_Play', 'T4_ParkHomes', 'T4_Forest_End', 'T4_Medical', 'T4_St_Joseph', 'T4_Holy_Ghost', 'T4_Arches', 'T4_Bridge', 'T4_Thatch', 'T4_Old_inn', 'T4_Shelter', 'T4_Openings', 'T4_Low_pieces', 'T4_Chimney', 'T4_Garage')
CULL = (('SM_Edge_Ground', 22000, False), ('SM_Edge_Bramble', 45000, True), ('SM_Edge_Ivy', 40000, False), ('SM_Edge_', 95000, True), ('SM_Forest_W_H', 60000, True), ('SM_Forest_W_R', 60000, True), ('SM_Forest_W_Bramble', 30000, True), ('SM_Forest_W_', 14000, False))
def data(n): return json.loads(gzip.open(os.path.join(F, n)).read())
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def scan(): unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H], True)
def rule(n): return next((c, s) for k, c, s in CULL if n.startswith(k))
def note(k, n): D = json.load(open(PUT)) if os.path.exists(PUT) else {}; D[k] = n; json.dump(D, open(PUT, 'w'))
def ground():
    """height of the ground under a place, or None where one of our own things or a house stands"""
    SL = unreal.SystemLibrary; w = cr.world(); skip = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]; V = unreal.Vector; Q = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; D = unreal.DrawDebugTrace.NONE
    def z(x, y):
        top = 14000
        for _ in range(8):
            h = SL.line_trace_single(w, V(x, y, top), V(x, y, 2500), Q, True, skip, D, True)
            if not h: return None
            q = h.to_tuple(); l = q[9].get_actor_label() if q[9] else ''
            if l.startswith(OURS) or 'SM_Houses' in l: return None
            if 'SM_Walk' in l or 'CoralReef' in l or 'David_Lloyd' in l or 'Landscape' in l: return q[4].z
            top = q[4].z - 1
        return None
    return z
def volume(label, rows, z=None, sink=2.0):
    """rows {mesh name: (mesh, [[x, y, yaw, sz, sxy(, z)]])}: one volume with its own graph; heights from z(x, y), or given in the row"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); home = H + '/Graphs'; T = unreal.Transform; V = unreal.Vector; Ro = unreal.Rotator
    for a in list(ea().get_all_level_actors()):
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label() == label: ea().destroy_actor(a)
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []; none = 0; per = {}
    for n, (sm, R) in rows.items():
        cull, shadow = rule(n); Q = []
        for i, r in enumerate(R):
            h = r[5] if len(r) > 5 else z(r[0], r[1])
            if h is None: none += 1; continue
            p = unreal.PCGPoint(); p.set_editor_property('transform', T(location=V(r[0], r[1], h - (0 if len(r) > 5 else sink)), rotation=Ro(roll=0.0, pitch=0.0, yaw=r[2]), scale=V(r[4], r[4], r[3]))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); Q.append(p); A.append((r[0], r[1], h))
        if not Q: continue
        per[n] = len(Q); r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', shadow), ('instance_end_cull_distance', cull)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    if not A: print(label, 'nothing to put, without ground', none); return 0
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); P, Q, Z = zip(*A); x0, x1, y0, y1 = min(P) - 900, max(P) + 900, min(Q) - 900, max(Q) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, V((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(FOLD); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
    vol.set_actor_scale3d(V(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 700) / max(ext.z, 1e-3))); c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True)
    note(label, len(A)); print(label, len(A), 'without ground or in the way', none, per if len(per) < 5 else ''); return len(A)
def check():
    scan(); J = json.load(open(os.path.join(F, 'edges.json'))); miss = [n for n in J['shapes'] if not E.does_asset_exist(H + '/' + n)]; P, I, N = data('plants.json.gz'), data('ivy.json.gz'), data('north.json.gz'); c = lambda D: sum(len(r) for o in D.values() for r in o.values()); M = sorted({k for o in N.values() for k in o}); have = wp.meshes(set(M))
    print('shapes missing', miss, '| squares', len(P), 'plants', c(P), '| ivy', c(I), '| north', len(N), 'squares', c(N), 'of', len(M), 'kinds, not loaded yet:', [m for m in M if m not in have], '| volumes there already', len(wp.descs('T4 wood edge')), len(wp.descs('T4 wood ivy')), len(wp.descs('T4 wood floor')))
def shapes(D, i0, i1): K = sorted(D)[i0:i1]; return K, {n: unreal.load_asset(H + '/' + n) for n in {k for q in K for k in D[q]}}
def stand(i0, i1):
    D = data('plants.json.gz'); K, M = shapes(D, i0, i1); z = ground(); t = time.time()
    for k in K: volume('T4 wood edge ' + k, {n: (M[n], r) for n, r in D[k].items()}, z)
    print(len(K), 'squares of', len(D), round(time.time() - t), 's')
def ivy(i0, i1):
    D = data('ivy.json.gz'); K, M = shapes(D, i0, i1)
    for k in K: volume('T4 wood ivy ' + k, {n: (M[n], r) for n, r in D[k].items()})
def north(i0, i1):
    D = data('north.json.gz'); K = sorted(D)[i0:i1]; want = {n for k in K for n in D[k]}; M = wp.meshes(want); miss = sorted(want - set(M))
    if miss: print('load a kit volume of a southern wood first, these are not loaded:', miss); return
    z = ground()
    for k in K: volume('T4 wood floor ' + k, {n: (M[n], r) for n, r in D[k].items()}, z, 1.0)
def count(word='T4 wood '):
    W = unreal.WorldPartitionBlueprintLibrary; W.load_actors([d.guid for d in wp.descs(word)]); D = json.load(open(PUT)); bad = {}; n = v = 0
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not l.startswith(word): continue
        q = sum(c.get_instance_count() for c in a.get_components_by_class(wp.ISM)); n += q; v += 1
        if q != D.get(l): bad[l] = (q, D.get(l))
    print('volumes', v, 'of', len(D), 'pieces', n, 'of', sum(D.values()), 'not as planned', bad)
def out(word):
    if not word.startswith('T4 wood '): print('only T4 wood ... volumes'); return
    n = 0
    for a in list(ea().get_all_level_actors()):
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith(word): ea().destroy_actor(a); n += 1
    print('taken away', n)
def shelter():
    """the three little brick shelters in their second version (Street View, Savernake Way, May 2025); the hard standing under them stays"""
    import w9_stops7 as s7
    J = json.load(open(os.path.join(F, 'shelter_br.json'))); PL = json.load(open(os.path.join(F, 'edges.json')))['shelter']; paint = {k: unreal.load_asset(p) for k, p in PL.items()}; miss = [k for k in J if not paint.get(k)]
    if miss: print('paints missing', miss); return
    parts = {}
    for k, v in J.items():
        P, N, U = [], [], []
        for t, u in zip(v['t'], v['uv']):
            a, b, c = t; e, f = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]; n = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; l = max(1e-12, math.sqrt(sum(q * q for q in n)))
            for q, w in zip(t, u): P += [q[0] * 100, -q[1] * 100, q[2] * 100]; N += [n[0] / l, -n[1] / l, n[2] / l]; U += w
        parts[k] = (P, N, U, None)
    sm = s7.asset('SM_Shelter_br2', {k: v for k, v in parts.items() if k != 'casebox'}, paint, True)[0]; blue = s7.asset('SM_Shelter_br2_case', {k: v for k, v in parts.items() if not k.startswith('bin')}, paint, True)[0]; S = [q for q in json.load(open(B + r'\w2\shelters2.json'))['shelters'] if q['kind'] == 'br']; wp_ = unreal.WorldPartitionBlueprintLibrary; wp_.load_actors([d.guid for d in wp.descs('T4_Shelter_')])
    SL = unreal.SystemLibrary; w = cr.world(); done = 0
    for q in S:
        old = [a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Shelter_C%d_' % q['i']) and 'floor' not in a.get_actor_label()]; skip = old + [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]
        h = SL.line_trace_single(w, unreal.Vector(q['x'], q['y'], q['z'] + 260), unreal.Vector(q['x'], q['y'], q['z'] - 420), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, skip, unreal.DrawDebugTrace.NONE, True); z = h.to_tuple()[4].z if h else q['z']
        a = ea().spawn_actor_from_object(blue if q['i'] == 157 else sm, unreal.Vector(q['x'], q['y'], z), unreal.Rotator(roll=0.0, pitch=0.0, yaw=q['yaw_ue'])); a.set_actor_label('T4_Shelter_C%d_%s_r2' % (q['i'], q['sq'])); a.set_folder_path('Town v4/Bus stops')
        try: a.set_editor_property('is_spatially_loaded', False)
        except Exception as e: print(str(e)[:60])
        for o in old: print('out', o.get_actor_label()); ea().destroy_actor(o)
        print(q['name'], 'ground', round(z), 'before', round(q['z'])); done += 1
    print('brick shelters', done)
