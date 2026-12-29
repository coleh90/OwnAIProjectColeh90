"""Stands buildings with their insides in map v4.3: w3\\insides\\<place>.json.gz (form in next/insides/RULES.md, section 6) and the shared parts shopkit_*.json.gz, petrol_kit*.json.gz.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
Order (open editor, no game running):  w9_inside_paints windowless, scan -> kit(file) for every kit file -> check(places) -> near(places), stage the near_a_*.json, run place/all_inside.py in the cloud, commit insides_cut.json -> cut_all(tag) once -> for each place: go(p)  clear(p)  rows(p)  lamps(p)
-> later job count() -> damp_r1.save() -> pictures.   out(p) takes a place away again (the town's old block comes back when the cut meshes' first assets are set again)."""
import unreal, json, gzip, os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, cuts_r1 as cr, w9_blocks as bl, w9_near as nr, w9_edges as ed
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; load = unreal.load_asset; MAP = 'Bracknell_v4_3_Landscape2m'; T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Insides_20261227'; GI = '/Game/Bracknell_v3/Landmarks/Garth_inside_v6_20261226/Materials/MI_'; F = os.path.join(HERE, 'insides'); PUT = os.path.join(F, 'put.json'); SLOTS = os.path.join(F, 'kit_slots.json')
CLEAR = ('glass', 'pane', 'window'); GLOW = ('glow', 'lamp', 'light'); FAR = 26000
def world(): w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); assert w.get_name() == MAP, w.get_name(); assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'somebody is playing'; return w
def data(p):
    J = json.loads(gzip.open(os.path.join(F, p + '.json.gz')).read())
    if J.get('from'):                                     # a list of names: the shapes lie in one small binary file
        if F not in sys.path: sys.path.insert(0, F)
        import read_kit; J['kit'] = read_kit.load(os.path.join(F, J['from']), J['names'])
    return J
def scan(): unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H], True)
def paint(s): return load(GI + s if s.startswith('gi_') else H + '/MI_T43_' + s)
def isglass(k): return any(q in k for q in ('glass', 'pane_clear')) and 'glass_edge' not in k
def slots(J): return {s for g in ('pieces', 'kit') for d in (J.get(g) or {}).values() for s in d}
def check(p):
    if isinstance(p, (list, tuple)): [check(q) for q in p]; return
    scan(); J = data(p); S = sorted(slots(J)); K = {m for m in (J.get('rows') or {})}; own = set(J.get('kit') or {}); print(p, len(J.get('pieces') or {}), 'pieces', sum(len(d['t']) for q in J['pieces'].values() for d in q.values()), 'faces', len(S), 'paints, missing', [s for s in S if paint(s) is None], '| kit pieces', sum(map(len, (J.get('rows') or {}).values())), 'of', len(K), 'kinds, without a mesh', [m for m in K if m not in own and newest(m) is None], '| lamps', len(J.get('lamps') or []))
def newest(n):
    p = H + '/' + n; i = 2
    if not E.does_asset_exist(p): return None
    while E.does_asset_exist(H + '/%s_v%d' % (n, i)): p = H + '/%s_v%d' % (n, i); i += 1
    return load(p)
def mesh(name, D, solid, nanite, home=True):
    """in the file (p1 - p0) x (p2 - p0), worked out with the file's own numbers, points to the side one sees; home: origin at the first point, else the piece's own origin"""
    p = H + '/' + name; i = 2
    while E.does_asset_exist(p): p = H + '/%s_v%d' % (name, i); i += 1
    if not E.does_directory_exist(H): E.make_directory(H)
    K = [k for k in D if D[k]['t']]; o = D[K[0]]['t'][0][0] if home else (0., 0., 0.); dm = unreal.DynamicMesh(); V3, V2, IV = unreal.Vector, unreal.Vector2D, unreal.IntVector
    for i, k in enumerate(K):
        V, N, U, T = [], [], [], []
        S = D[k].get('n')                                     # soft edges: a normal for each corner, else one for the face
        for q, (t, u) in enumerate(zip(D[k]['t'], D[k]['uv'])):
            a, c, d = t; e1 = [c[j] - a[j] for j in range(3)]; e2 = [d[j] - a[j] for j in range(3)]; n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = max(1e-9, sum(x * x for x in n) ** .5); n = V3(*[x / l for x in n]); j = len(V)
            for r in (0, 2, 1): V.append(V3(t[r][0] - o[0], t[r][1] - o[1], t[r][2] - o[2])); N.append(V3(*S[q][r]) if S else n); U.append(V2(*u[r]))
            T.append(IV(j, j + 1, j + 2))
        b = unreal.GeometryScriptSimpleMeshBuffers(); [b.set_editor_property(x, v) for x, v in (('vertices', V), ('normals', N), ('uv0', U), ('triangles', T))]; X.append_buffers_to_mesh(dm, b, i)
    op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for a, b in (('enable_collision', solid), ('enable_nanite', nanite), ('enable_recompute_normals', False)):
        try: op.set_editor_property(a, b)
        except Exception as e: print(a, str(e)[:60])
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = load(p); [sm.set_material(i, paint(k)) for i, k in enumerate(K)]; b = sm.get_editor_property('body_setup')
    if solid and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    E.save_asset(p, False); return sm, o, K
def split(D): g = {k: v for k, v in D.items() if isglass(k)}; return {k: v for k, v in D.items() if k not in g}, g
def kit(p, only=None):
    """the shared parts of a kit file, each a mesh of its own; clear panes apart (<name>_clear), because Nanite knows no glass"""
    world(); scan(); J = data(p); n = 0; t = time.time(); O = json.load(open(SLOTS)) if os.path.exists(SLOTS) else {}
    for m, D in (J.get('kit') or {}).items():
        if only and m not in only: continue
        a, g = split(D)
        if a: O[m] = mesh(m, a, True, True, False)[2]; n += 1
        if g: O[m + '_clear'] = mesh(m + '_clear', g, False, False, False)[2]; n += 1
    json.dump(O, open(SLOTS, 'w')); print(p, n, 'meshes', round(time.time() - t), 's')
def go(p):
    world(); scan(); J = data(p); miss = [s for s in slots(J) if paint(s) is None]
    if miss: print('paints missing', miss); return
    ea = w9.ea(); lab = 'T4_In_%s__' % p; [ea.destroy_actor(a) for a in list(ea.get_all_level_actors()) if a.get_actor_label().startswith(lab) and not isinstance(a, unreal.PCGVolume)]; n = 0; t = time.time()
    for name, D in J['pieces'].items():
        for part, d in (('', split(D)[0]), ('_clear', split(D)[1])):
            if not d: continue
            soft = part or any(q in name.lower() for q in GLOW); sm, o, K = mesh('SM_In_%s_%s%s' % (p, name, part), d, not soft, not part); a = ea.spawn_actor_from_object(sm, unreal.Vector(*o)); a.set_actor_label(lab + name + part); a.set_folder_path('Town v4/Insides/' + p); c = a.static_mesh_component; c.set_collision_profile_name('NoCollision' if soft else 'BlockAll'); c.set_editor_property('cast_shadow', not soft); a.set_editor_property('is_spatially_loaded', False); n += 1
    if J.get('kit'): kit(p)
    print(p, n, 'pieces', round(time.time() - t), 's')
def box(p, m=60): J_ = data(p); P = [q for g in (feet(J_) or [J_['area']]) for q in g] + [q for c in J_.get('drop') or [] for q in c['outline']]; return min(q[0] for q in P) - m, min(q[1] for q in P) - m, max(q[0] for q in P) + m, max(q[1] for q in P) + m
def around(J): return feet(J) + [q['ring'] for q in J.get('foot_more') or []] + ((J['pave'] if isinstance(J['pave'][0][0], (list, tuple)) else [J['pave']]) if J.get('pave') else [])          # all that must be free of the generator's things
def feet(J): f = J['foot']; return [] if not f else f if isinstance(f[0][0], (list, tuple)) else [f]
def near(P):
    """what stands and lies there now, for the cloud's all_inside.py; and how high his landscape is under each floor"""
    P = [P] if isinstance(P, str) else P; w = world(); SL = unreal.SystemLibrary; nr.near({p: box(p) for p in P}, 'a', skip=('Sky', 'Landscape', 'Cloud', 'BRK', 'T4_In_', ' lamps ', 'T4 ')); L = {}
    other = [a for a in w9.ea().get_all_level_actors() if isinstance(a, (unreal.StaticMeshActor, unreal.PCGVolume))]
    for p in P:
        b = box(p, 0); J = data(p); f = J['floor']; hi = []; x = b[0] + 100
        near_ = [a for a in other if (lambda o, e: o.x - e.x < b[2] and o.x + e.x > b[0] and o.y - e.y < b[3] and o.y + e.y > b[1])(*a.get_actor_bounds(False))]
        while x < b[2]:
            y = b[1] + 100
            while y < b[3]:
                h = SL.line_trace_single(w, unreal.Vector(x, y, f + 1500), unreal.Vector(x, y, f - 1500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, near_, unreal.DrawDebugTrace.NONE, True)
                if h: q = h.to_tuple(); hi.append([round(x), round(y), round(q[4].z, 1), q[9].get_class().get_name()[:24] if q[9] else ''])
                y += 400
            x += 400
        L[p] = hi; print(p, 'landscape points', len(hi), 'over the floor', sum(1 for q in hi if 'Landscape' in q[3] and q[2] > f - 1.5))
    json.dump(L, open(os.path.join(HERE, 'insides_land.json'), 'w')); print('near done', len(P))
def cut_all(tag):
    """begun again, or a piece that the surgery has cut since: back to the faces the list was made from, then the whole list (it holds the surgery's faces too: join_cuts.py)"""
    D = json.load(open(os.path.join(F, 'insides_cut.json'))); L = cr.actors(); back = 0
    for l, d in D.items():
        c = L[l].static_mesh_component; m = c.get_editor_property('static_mesh')
        if m.get_path_name() == d['asset']: continue
        assert m.get_name().split('__')[0] == d['asset'].split('.')[-1].split('__')[0], (l, m.get_path_name()); ov = list(c.get_editor_property('override_materials')); c.set_static_mesh(load(d['asset'].split('.')[0])); c.set_editor_property('override_materials', ov); back += 1
    cr.apply(D, tag); print('begun from the first faces again:', back, '| cut', {k[-26:]: len(v['gone']) for k, v in D.items()})
def clear(p, grow=30):
    """windows, doors, porches, garden fences, plants, parked cars and signs of the generated town inside the shop, under the canopy and on the forecourt, and trees that stand right in it; street lamps, bus stops and other places' own things stay"""
    w_ = world(); b = box(p); J = data(p); P = []; W_ = unreal.WorldPartitionBlueprintLibrary; X_ = [q for r in around(J) for q in r]
    if X_: b = (min(b[0], min(q[0] for q in X_)), min(b[1], min(q[1] for q in X_)), max(b[2], max(q[0] for q in X_)), max(b[3], max(q[1] for q in X_)))
    want = {'E%d_N%d' % (e, m) for e in range(int((488000 + b[0] / 100) // 250) * 250, int(488000 + b[2] / 100) + 1, 250) for m in range(int((168000 - b[3] / 100) // 250) * 250, int(168000 - b[1] / 100) + 1, 250)}; W_.load_actors([a.guid for a in W_.get_actor_descs() if ' kit ' in str(a.label) and str(a.label).split(' ')[-1] in want])
    for r in around(J): xs, ys = [q[0] for q in r], [q[1] for q in r]; P.append((r, min(xs) - grow, max(xs) + grow, min(ys) - grow, max(ys) + grow))
    def inside(p_, x, y, g):
        c = near = False; j = len(p_) - 1
        for i in range(len(p_)):
            ax, ay, bx, by = *p_[j][:2], *p_[i][:2]; dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
            if math.hypot(x - ax - t * dx, y - ay - t * dy) < g: near = True
            if (ay > y) != (by > y) and x < (ax - bx) * (y - by) / (ay - by) + bx: c = not c
            j = i
        return c or near
    out = {}
    for a in w9.ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not (' kit ' in l or ' trees E' in l): continue          # only the generator's own things
        g = 0 if ' trees E' in l else grow
        o, e = a.get_actor_bounds(False); N = [q for q in P if o.x - e.x < q[2] and o.x + e.x > q[1] and o.y - e.y < q[4] and o.y + e.y > q[3]]
        if not N: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh'); k = c.get_instance_count()
            if not m or k > 400000 or m.get_name().startswith(('SM_Street_Lamp', 'SM_Street_BusStop', 'SM_Street_Shelter')): continue
            R = [i for i in range(k) for t in (c.get_instance_transform(i, True).translation,) if any(q[1] < t.x < q[2] and q[3] < t.y < q[4] and inside(q[0], t.x, t.y, g) for q in N)]
            if R: a.modify(); c.modify(); c.remove_instances(R); out[m.get_name()] = out.get(m.get_name(), 0) + len(R)
    print(p, 'old small things out', sum(out.values()), dict(sorted(out.items(), key=lambda q: -q[1])[:14]))
def volume(label, fold, out, cull):
    """out [(mesh, [paint or None per slot] or None, shadow, [[x, y, z, yaw]])] -> one volume with its own graph (after w9_edges.volume, but with other paints where a store wants them)"""
    import importlib; t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); home = H + '/Graphs'; T = unreal.Transform; V = unreal.Vector; Ro = unreal.Rotator; ea = w9.ea()
    for a in list(ea.get_all_level_actors()):
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label() == label: ea.destroy_actor(a)
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []; other = 0
    for sm, mats, shadow, R in out:
        Q = []
        for i, r in enumerate(R): q = unreal.PCGPoint(); q.set_editor_property('transform', T(location=V(r[0], r[1], r[2]), rotation=Ro(roll=0.0, pitch=0.0, yaw=r[3]), scale=V(1, 1, 1))); q.set_editor_property('density', 1.0); q.set_editor_property('seed', i + 1); Q.append(q); A.append(r[:3])
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', shadow), ('instance_end_cull_distance', cull)): t.setp(d, k_, v_)
        if mats:
            try: d.set_editor_property('override_materials', [m if m else sm.get_material(i) for i, m in enumerate(mats)]); other += 1
            except Exception as x: print('other colours refused:', sm.get_name(), str(x)[:120])
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    if not A: print(label, 'nothing to put'); return 0
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); P, Q, Z = zip(*A); x0, x1, y0, y1 = min(P) - 900, max(P) + 900, min(Q) - 900, max(Q) + 900; vol = ea.spawn_actor_from_class(unreal.PCGVolume, V((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(fold); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
    vol.set_actor_scale3d(V(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 700) / max(ext.z, 1e-3))); c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True)
    old = ed.PUT; ed.PUT = PUT; ed.note(label, len(A)); ed.PUT = old; print(label, len(A), 'pieces of', len(out), 'kinds, in other colours', other); return len(A)
def rows(p):
    world(); J = data(p); R = J.get('rows') or {}; out = []; none = []; O = json.load(open(SLOTS)) if os.path.exists(SLOTS) else {}; W = J.get('paint_swaps') or {}
    for m, r in R.items():
        if not r: continue
        got = False
        for part in ('', '_clear'):
            sm = newest(m + part)
            if not sm: continue
            got = True; sw = {**W.get('*', {}), **W.get(m, {})}; K = O.get(m + part) or []; mats = [paint(sw[k]) if k in sw else None for k in K]; out.append((sm, mats if any(mats) else None, not part, r))
        if not got: none.append(m)
    volume('T4 inside ' + p, 'Town v4/Insides/' + p, out, FAR); print('no mesh:', none)
def lamps(p, k=1.0):
    world(); J = data(p); lab = 'T4_In_%s__lamp_' % p; [w9.ea().destroy_actor(a) for a in list(w9.ea().get_all_level_actors()) if a.get_actor_label().startswith(lab)]
    for i, r in enumerate(J.get('lamps') or []):
        a = w9.ea().spawn_actor_from_class(unreal.RectLight, unreal.Vector(r['x'], r['y'], r['z']), (unreal.Rotator(roll=0.0, pitch=math.degrees(math.asin(max(-1.0, min(1.0, r['look'][2])))), yaw=math.degrees(math.atan2(r['look'][1], r['look'][0]))) if r.get('look') else unreal.Rotator(roll=0.0, pitch=-90.0, yaw=float(r.get('yaw', 0))))); a.set_actor_label(lab + '%02d' % i); a.set_folder_path('Town v4/Insides/%s/Lamps' % p); a.set_editor_property('is_spatially_loaded', True); c = a.get_component_by_class(unreal.LocalLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', unreal.LightUnits.LUMENS); c.set_intensity(r['lumens'] * .10 * 1.7 * (r.get('share') or .10) * k)
        for n, v in (('use_temperature', True), ('temperature', float(r.get('kelvin', 4000)) * 1.5), ('attenuation_radius', float(r['radius'])), ('cast_shadows', True), ('source_width', float(r['depth'])), ('source_height', float(r['width'])), ('barn_door_angle', 88.0), ('max_draw_distance', 9000.0), ('max_distance_fade_range', 1500.0)): c.set_editor_property(n, v)
    print(p, len(J.get('lamps') or []), 'lamps')
def count():
    old = ed.PUT; ed.PUT = PUT
    try: ed.count('T4 inside ')
    finally: ed.PUT = old
def out(p):
    n = 0
    for a in list(w9.ea().get_all_level_actors()):
        if a.get_actor_label().startswith('T4_In_%s__' % p) or a.get_actor_label() == 'T4 inside ' + p: w9.ea().destroy_actor(a); n += 1
    print(p, 'taken away', n)
