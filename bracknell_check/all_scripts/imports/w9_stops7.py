"""New bus stops in map v4.3 (the owner, 27 December 2026: "Maybe include more realistic bus stops, where you can recognise that the bus stop is from Bracknell and also has readable bus times?").   Claude, for Project Bracknell.   NOT RUN YET.
Order (open editor, no game running):  w9_lamp_paints, then w9_stop_paints windowless, scan ->  check()  kit()  -> old_out(0, 60)  old_out(60, 120)  old_out(120, 180)  names_out()  -> stand(0, 11)  stand(11, 22)  stand(22, 33)  -> words()  night()  script()  -> a later job: look(), save -> pictures.
kit(): 18 kinds of shelter, pole and lamp-post fitting (the clear panes are a mesh of their own, because Nanite knows no glass);  old_out(): the old poles and shelters come out of the kit volumes, and the T4_Shelter_... of 26 December, except nine of brick, timber and the like;  names_out(): the names that hung on the old flags;  stand(): 351 things in 33 volumes 'T4 stops ...';  words(): signs, timetables and posters, one mesh a square;  night(): the lamps in the shelters light the ground."""
import json, os, sys, math, shutil, time, hashlib, unreal, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); R16 = B + r'\unreal_scripts_r16'
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', R16, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import w9_put as wp
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Stops_20261227'; GLASS = '/Game/Bracknell_v3/Houses/Houses_town10t_20261225/Kit/SM_Street_Shelter_B_glass'; PUT = os.path.join(HERE, 'stops7_put.json'); FOLD = 'Town v4/Bus stops'
OLD = ('SM_Street_BusStop', 'SM_Street_Shelter_A', 'SM_Street_Shelter_B', 'SM_Street_Shelter_B_glass')
def J(n): return json.load(open(os.path.join(HERE, n)))
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def scan(): unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H, T3 + '/Lamps_20261227'], True)
def path(s): return T3 + '/Lamps_20261227/MI_T43_lp_plate' if s == 'dome' else H + '/MI_T43_st_' + s
def load(w): L = wp.descs(w); unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in L]); return len(L)
def check():
    scan(); D = J('stops7_shapes.json'); S = sorted({s for d in D.values() for s in d['parts'] if s != 'glass'}); miss = [s for s in S if not E.does_asset_exist(path(s))] + [q for q in ('M_T43_Stop_words', 'M_T43_Stop_poster') if not E.does_asset_exist(H + '/' + q)] + ([] if E.does_asset_exist(GLASS) else ['glass']); R = J('stops7.json'); O = J('stops7_old.json')
    n = load('T4_Shelter_'); L = {a.get_actor_label() for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Shelter_')}
    print(len(D), 'kinds; paints missing:', miss, '| things', sum(map(len, R.values())), 'squares', len(R), '| shelters of 26 December:', n, len(L), 'to stay but not found:', [k for k in O['keep'] if k not in L], '| names:', len(wp.descs('SM_Stops_E')), '| volumes there:', len(wp.descs('T4 stops ')), '| lamp volumes with the new posts:', len(wp.descs('T4 lamps ')), 'new posts made:', E.does_asset_exist(T3 + '/Lamps_20261227/SM_Lamp_Street_Post')); return not miss
def asset(name, parts, paints, nanite, uv1=False, solid=True):
    """parts {slot: (points, normals, uv, second uv)} in local cm, front faces the way Unreal wants them"""
    p = H + '/' + name
    if E.does_asset_exist(p):
        i = 2
        while E.does_asset_exist(p + '_v%d' % i): i += 1
        p += '_v%d' % i          # never swap a mesh that something may wear
    dm = unreal.DynamicMesh(); n = 0; V3, V2 = unreal.Vector, unreal.Vector2D
    for i, (s, (P, N, U, U1)) in enumerate(parts.items()):
        m = len(P) // 3; n += m // 3; b = unreal.GeometryScriptSimpleMeshBuffers(); L = [('vertices', [V3(P[3 * j], P[3 * j + 1], P[3 * j + 2]) for j in range(m)]), ('normals', [V3(N[3 * j], N[3 * j + 1], N[3 * j + 2]) for j in range(m)]), ('uv0', [V2(U[2 * j], U[2 * j + 1]) for j in range(m)]), ('triangles', [unreal.IntVector(j, j + 1, j + 2) for j in range(0, m, 3)])]
        if U1: L.append(('uv1', [V2(U1[2 * j], U1[2 * j + 1]) for j in range(m)]))
        for k, v in L: b.set_editor_property(k, v)
        X.append_buffers_to_mesh(dm, b, i)
    o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in (('enable_collision', solid), ('enable_nanite', nanite), ('enable_recompute_normals', False)):
        try: o.set_editor_property(k, v)
        except Exception as e: print(k, str(e)[:80])
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, o); sm = unreal.load_asset(p); [sm.set_material(i, paints[s]) for i, s in enumerate(parts)]
    if nanite:
        try: ns = sm.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); sm.set_editor_property('nanite_settings', ns)
        except Exception as e: print('nanite', str(e)[:80])
    E.save_asset(p, False); return sm, n
def newest(name):
    p = H + '/' + name; i = 2
    if not E.does_asset_exist(p): return None
    while E.does_asset_exist(H + '/%s_v%d' % (name, i)): p = H + '/%s_v%d' % (name, i); i += 1
    return unreal.load_asset(p)
def kit(again=False):
    D = J('stops7_shapes.json'); gl = unreal.load_asset(GLASS).get_material(0)
    for k, d in D.items():
        if newest('SM_Stop_' + k) and not again: print(k, 'is there already'); continue
        Q = {s: (q['p'], q['n'], q['u'], None) for s, q in d['parts'].items()}; g = {s: Q.pop(s) for s in ('glass',) if s in Q}; sm, n = asset('SM_Stop_' + k, Q, {s: unreal.load_asset(path(s)) for s in Q}, True); b = sm.get_bounds().box_extent; m = asset('SM_Stop_%s_glass' % k, g, dict(glass=gl), False)[1] if g else 0
        print(k, n, 'faces', len(Q), 'paints, glass', m, 'half size', round(b.x), round(b.y), round(b.z), 'nanite', sm.get_editor_property('nanite_settings').get_editor_property('enabled'))
def old_out(i0, i1):
    """the old poles and shelters out of the kit volumes of these small squares (177 in all)"""
    O = J('stops7_old.json'); want = set(O['squares'][i0:i1]); W_ = unreal.WorldPartitionBlueprintLibrary; W_.load_actors([d.guid for d in W_.get_actor_descs() if ' kit ' in str(d.label) and str(d.label).split(' ')[-1] in want]); n = {}; v = 0
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or ' kit ' not in l or l.split(' ')[-1] not in want: continue
        v += 1
        for c in a.get_components_by_class(wp.ISM):
            m = c.get_editor_property('static_mesh'); k = m.get_name().split('__')[0] if m else ''
            if k in OLD and c.get_instance_count(): a.modify(); c.modify(); n[k] = n.get(k, 0) + c.get_instance_count(); c.clear_instances()
    f = os.path.join(HERE, 'stops7_out.json'); T = json.load(open(f)) if os.path.exists(f) else {}
    for k, q in n.items(): T[k] = T.get(k, 0) + q
    json.dump(T, open(f, 'w')); print('squares', len(want), 'volumes', v, 'taken out', n, '| so far', T, '| expected', O['expect'])
def names_out():
    O = J('stops7_old.json'); keep = tuple(O['keep']); a_ = load('SM_Stops_E'); b_ = load('T4_Shelter_'); n = s = f = 0
    for a in list(ea().get_all_level_actors()):
        l = a.get_actor_label()
        if 'SM_Stops_E' in l and isinstance(a, unreal.StaticMeshActor): ea().destroy_actor(a); n += 1
        elif l.startswith('T4_Shelter_'):
            if 'floor' in l: f += 1; continue          # the hard standing under them stays
            if l.startswith(keep): continue
            ea().destroy_actor(a); s += 1
    print('names of the old flags out', n, 'of', a_, '| shelters and poles of 26 December out', s, 'of', b_, '| floors left', f)
def volume(label, rows, cull):
    """rows [(mesh, shadow, [[x, y, z, yaw]])]: one volume with its own graph, everything at the height given"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); home = H + '/Graphs'
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label() == label: ea().destroy_actor(a)
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []
    for sm, shadow, R in rows:
        Q = []
        for i, (x, y, z, yaw) in enumerate(R):
            p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(x, y, z), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(1, 1, 1))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); Q.append(p); A.append((x, y, z))
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', shadow), ('affect_distance_field_lighting', False), ('cast_shadow', shadow), ('instance_end_cull_distance', cull)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); P, Q, Z = zip(*A); x0, x1, y0, y1 = min(P) - 900, max(P) + 900, min(Q) - 900, max(Q) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(FOLD); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
    vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 500) / max(ext.z, 1e-3))); c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True)
def stand(i0, i1):
    """squares i0 to i1 of 33; every thing goes onto the ground that is really there"""
    R = J('stops7.json'); D = J('stops7_shapes.json'); K = sorted(R)[i0:i1]; V = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]; ground = wp.ground(V); Z = json.load(open(PUT)) if os.path.exists(PUT) else {}; odd = []
    for sq in K:
        rows, hs = {}, []
        for q in R[sq]:
            c, s = math.cos(math.radians(q['yaw'])), math.sin(math.radians(q['yaw'])); x0, x1, y0, y1 = D[q['k']]['foot']; big = x1 - x0 > 100; g = []
            for u, v in ([(x0 * .8 + (x1 - x0) * .8 * i / 2, y0 + (y1 - y0) * k) for i in (0, 1, 2) for k in (.15, .85)] if big else ((0, 0), (12, 0), (-12, 0), (0, 12), (0, -12))):
                h = ground(q['x'] + c * u - s * v, q['y'] + s * u + c * v)
                if h is not None and abs(h - q['z']) < 150: g.append(h)
            g.sort(); h = g[len(g) // 2] if g else q['z']
            if not g or abs(h - q['z']) > 40 or g[-1] - g[0] > 22: odd.append((q['k'], q['name'], round(q['x']), round(q['y']), round(h - q['z']) if g else 'no ground', round(g[-1] - g[0]) if g else ''))
            hs.append(round(h, 1)); rows.setdefault(q['k'], []).append([q['x'], q['y'], h, q['yaw']])
        L = []
        for k, r in rows.items():
            L.append((newest('SM_Stop_' + k), True, r)); gl = newest('SM_Stop_%s_glass' % k)
            if gl: L.append((gl, False, r))
        volume('T4 stops ' + sq, L, 90000); Z[sq] = hs
    json.dump(Z, open(PUT, 'w')); print('squares', len(K), 'done so far', len(Z), 'things', sum(map(len, Z.values())), '| steep or odd ground', len(odd)); [print('  ', *o) for o in odd[:25]]
def words():
    """signs, timetables and posters: one mesh a square (two triangles for a page; no Nanite, no shadow)"""
    R = J('stops7.json'); Z = json.load(open(PUT)); wm, pm = unreal.load_asset(H + '/M_T43_Stop_words'), unreal.load_asset(H + '/M_T43_Stop_poster'); there = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Stop_words_')}; n = 0
    for a in there.values(): ea().destroy_actor(a)
    for sq in sorted(R):
        o = (R[sq][0]['x'], R[sq][0]['y'], Z[sq][0]); parts = {}
        for q, h in zip(R[sq], Z[sq]):
            c, s = math.cos(math.radians(q['yaw'])), math.sin(math.radians(q['yaw']))
            for it in q['w']:
                C = [(q['x'] + c * p[0] - s * p[1] - o[0], q['y'] + s * p[0] + c * p[1] - o[1], h + p[2] - o[2]) for p in it[0]]; uv = it[2] if it[1] < 0 else (0.0, 0.0, 1.0, 1.0); U = [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]; e1, e2 = [C[1][i] - C[0][i] for i in range(3)], [C[3][i] - C[0][i] for i in range(3)]; m = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = math.sqrt(sum(v * v for v in m)) or 1.0; P, N, U0, U1 = parts.setdefault('poster' if it[1] < 0 else 'words', ([], [], [], []))
                for i in (0, 2, 1, 0, 3, 2): P.extend(C[i]); N.extend(v / l for v in m); U0.extend(U[i]); U1.extend((float(max(0, it[1])), 0.0))
                n += 1
        if not parts: continue
        sm, _ = asset('SM_Stop_words_' + sq, parts, dict(words=wm, poster=pm), False, True, False); a = ea().spawn_actor_from_object(sm, unreal.Vector(*o)); a.set_actor_label('T4_Stop_words_' + sq); a.set_folder_path(FOLD); k = a.static_mesh_component; k.set_collision_profile_name('NoCollision'); k.set_editor_property('cast_shadow', False)
        try: a.set_editor_property('is_spatially_loaded', False)
        except Exception: pass
    print('pages and posters', n)
def night():
    """the round lamps under the shelters' roofs: a small light on the ground after dark (sky_r1 reads the list)"""
    R = J('stops7.json'); D = J('stops7_shapes.json'); Z = json.load(open(PUT)); L = []
    for sq in R:
        for q, h in zip(R[sq], Z[sq]):
            p = D[q['k']].get('lamp')
            if p: c, s = math.cos(math.radians(q['yaw'])), math.sin(math.radians(q['yaw'])); L.append([round(q['x'] + c * p[0] - s * p[1]), round(q['y'] + s * p[0] + c * p[1]), round(h + p[2]), 0, .22, 4000])
    json.dump(L, open(R16 + r'\street_lamps_stops.json', 'w')); print('lamps in shelters', len(L), '(the game reads them with the new sky_r1.py of w9_lamps3)')
WALK = '5bd187a6382d8a002d9c256ebffdbcc6a49c234f7e550a02173435db273733e3'          # the walk_r7.py that the new one was made from
def script():
    a = R16 + r'\walk_r7.py'; h = hashlib.sha256(open(a, 'rb').read()).hexdigest()
    if h != WALK: print('walk_r7.py is not the one the new one was made from: NOT replaced; put the look_r1 lines in by hand'); return
    keep = R16 + r'\walk_r7_before_1227.py'
    if not os.path.exists(keep): shutil.copy2(a, keep)
    shutil.copy2(HERE + r'\look_r1.py', R16 + r'\look_r1.py'); shutil.copy2(HERE + r'\walk_r7_look.py', a); print('Z and the right mouse button look closer from the next start of the game (reload look_r1 and walk_r7)')
def look():
    D = J('stops7_shapes.json'); R = J('stops7.json'); want = {}; n = {}
    for L in R.values():
        for q in L: want[q['k']] = want.get(q['k'], 0) + 1
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith('T4 stops '):
            for c in a.get_components_by_class(wp.ISM): m = c.get_editor_property('static_mesh'); k = m.get_name() if m else '?'; n[k] = n.get(k, 0) + c.get_instance_count()
    bad = {k: (v, sum(q for m, q in n.items() if m == 'SM_Stop_' + k or m.startswith('SM_Stop_%s_v' % k))) for k, v in want.items()}; print('all there' if all(a == b for a, b in bad.values()) else 'WRONG (wanted, there): %s' % {k: v for k, v in bad.items() if v[0] != v[1]}, sum(n.values()), 'pieces with the panes | words', sum(a.get_actor_label().startswith('T4_Stop_words_') for a in ea().get_all_level_actors()))
    try:
        import crownwood_r1 as cw; s = cw.SPOT; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); r = unreal.SystemLibrary.capsule_overlap_components(w, unreal.Vector(s[1], s[2], s[3] - 60), 25, 90, [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1], unreal.StaticMeshComponent, []); print('starting spot of P', s[1:5], 'touches', [c.get_owner().get_actor_label() for c in (r or [])][:6])
    except Exception as e: print('spot of P not looked at:', str(e)[:120])
