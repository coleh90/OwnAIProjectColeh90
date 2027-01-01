"""New lamps in map v4.3 (the owner, 27 December 2026, on the lamp over the board at Martins Heron: "Light doesn't look realistic enough - then again i haven't seen it at night").   Claude, for Project Bracknell.   NOT RUN YET.
Order:  w9_lamp_paints windowless, scan the folder ->  check()  kit()  station()  old_out()  -> street(0, 8), street(8, 16) ... street(32, 40)  -> night()  -> a later job: count(), save
kit(): nine lamps as meshes with Nanite;  station(): 32 lamps on the platforms at Martins Heron;  old_out(): the box lamps come out of the station's piece (a cut copy, only the actor in v4.3 wears it);  street(): the 40 volumes 'T4 lamps ...' anew with the new shapes;  night(): the light on the ground goes to the lamps' real places."""
import json, os, sys, math, time, unreal, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); R16 = B + r'\unreal_scripts_r16'
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', R16, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import cuts_r1 as cr, w9_put as wp
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; T3 = '/Game/Bracknell_v3/Town_v4_3'; HOME = T3 + '/Lamps_20261227'; FOLD = 'Town v4/Martins Heron/Platform lamps'; LIT = os.path.join(HERE, 'lamps3_lit.json')
def J(n): return json.load(open(os.path.join(HERE, n)))
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def paint(s): return unreal.load_asset(HOME + '/MI_T43_' + s)
def piece():
    L = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and 'Platform_lamps_name_boards' in a.get_actor_label()]; return next((a for a in L if a.get_actor_label().endswith('shelters_and_') or 't_lamp_head' in str([k.get_editor_property('material_slot_name') for k in a.static_mesh_component.get_editor_property('static_mesh').get_editor_property('static_materials')])), None)
def check():
    D = J('lamps3.json'); S = sorted({s for d in D.values() for s in d['parts']}); print(len(D), 'lamps; paints missing:', [s for s in S if paint(s) is None]); M = J('lamps_mh.json'); R = J('lamps3_rows.json'); print('platform', len(M['stand']), 'streets', sum(len(v) for q in R.values() for k, v in q.items() if k != 'cab'), 'squares', len(R)); a = piece(); print('piece with the old lamps:', a and a.get_actor_label(), a and a.static_mesh_component.get_editor_property('static_mesh').get_path_name()); print('volumes there:', len(wp.descs('T4 lamps ')))
def kit():
    D = J('lamps3.json')
    if not E.does_directory_exist(HOME): E.make_directory(HOME)
    for name, d in D.items():
        p = HOME + '/' + name
        if E.does_asset_exist(p): print(name, 'is there already'); continue
        K = list(d['parts']); dm = unreal.DynamicMesh(); n = 0
        for i, s in enumerate(K):
            q = d['parts'][s]; P, N, U = q['p'], q['n'], q['u']; m = len(P) // 3; V3 = unreal.Vector; Bf = unreal.GeometryScriptSimpleMeshBuffers(); n += m // 3
            for k, v in (('vertices', [V3(P[3 * j], P[3 * j + 1], P[3 * j + 2]) for j in range(m)]), ('normals', [V3(N[3 * j], N[3 * j + 1], N[3 * j + 2]) for j in range(m)]), ('uv0', [unreal.Vector2D(U[2 * j], U[2 * j + 1]) for j in range(m)]), ('triangles', [unreal.IntVector(j, j + 1, j + 2) for j in range(0, m, 3)])): Bf.set_editor_property(k, v)
            X.append_buffers_to_mesh(dm, Bf, i)
        op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        for k, v in (('enable_collision', True), ('enable_nanite', True), ('enable_recompute_normals', False)):
            try: op.set_editor_property(k, v)
            except Exception as e: print(k, str(e)[:80])
        unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = unreal.load_asset(p); [sm.set_material(i, paint(s)) for i, s in enumerate(K)]
        try: ns = sm.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); sm.set_editor_property('nanite_settings', ns)
        except Exception as e: print('nanite', str(e)[:80])
        E.save_asset(p, False); b = sm.get_bounds().box_extent; print(name, n, 'faces', len(K), 'paints, half size', round(b.x), round(b.y), round(b.z), 'nanite', sm.get_editor_property('nanite_settings').get_editor_property('enabled'))
def station():
    M = J('lamps_mh.json'); old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_MH_Lamp_')}
    for l in old.values(): ea().destroy_actor(l)
    off = []; SL = unreal.SystemLibrary; w = cr.world()
    def under(x, y, h, me):          # what the foot really stands on
        r = SL.line_trace_single(w, unreal.Vector(x, y, h + 60), unreal.Vector(x, y, h - 250), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [me], unreal.DrawDebugTrace.NONE, True)
        if not r: return None
        q = r.to_tuple(); return round(h - q[4].z, 1), (q[9].get_actor_label() if q[9] else '?')[-28:]
    for n, m, x, y, h, yaw in M['stand']:
        a = ea().spawn_actor_from_object(unreal.load_asset(HOME + '/' + m), unreal.Vector(x, y, h), unreal.Rotator(roll=0, pitch=0, yaw=yaw)); a.set_actor_label('T4_MH_Lamp_' + n); a.set_folder_path(FOLD); a.static_mesh_component.set_collision_profile_name('BlockAll')
        try: a.set_editor_property('is_spatially_loaded', False)
        except Exception: pass
        off.append((n, under(x + 17 * math.cos(math.radians(yaw)), y + 17 * math.sin(math.radians(yaw)), h, a)))
    print('platform lamps', len(M['stand']), 'foot over what lies under it in cm (should be about 0):'); [print('  ', *q) for q in off]
def old_out():
    """faces whose three corners are corners of the old lamps (their middles do not do: Unreal has split some quads the other way round)"""
    a = piece(); l = a.get_actor_label(); Z = J('lamps_mh.json'); M = Z['old']; W = os.path.join(HERE, 'lamps_mh_dump.json'); cr.dump({l: [(60000, -46000, 90000, -30000)]}, W); D = json.load(open(W))[l]; G = {}
    for q in Z['oldv']: G.setdefault(tuple(round(v / 4) for v in q), []).append(q)
    def corner(c): k = [round(v / 4) for v in c]; return any(abs(c[0] - q[0]) < .6 and abs(c[1] - q[1]) < .6 and abs(c[2] - q[2]) < .6 for e in range(-1, 2) for f in range(-1, 2) for g in range(-1, 2) for q in G.get((k[0] + e, k[1] + f, k[2] + g), ()))
    gone = {}; slots = {}
    for i, s, t in D['tris']:
        if all(corner(c) for c in t): gone[i] = []; slots[s] = slots.get(s, 0) + 1
    print('old lamps: faces found', len(gone), 'of', len(M), slots)
    if not .95 * len(M) < len(gone) < 1.03 * len(M): print('NOT cut: not the number expected, look first'); return
    cr.apply({l: dict(asset=D['asset'], n=D['n'], gone=gone)}, 'L1')
def volume(label, folder, home, rows, cull, lit):
    """like w9_put.volume(), but it also writes down where each light hangs"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); V = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]
    for a in V:
        if a.get_actor_label() == label: ea().destroy_actor(a)
    z = wp.ground([a for a in V if a.get_actor_label() != label])
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []; none = 0
    for (sm, lens, power), R in rows:
        Q = []
        for i, (x, y, yaw, sz, sxy) in enumerate(R):
            h = z(x, y)
            if h is None: none += 1; continue
            p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(x, y, h), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(sxy, sxy, sz))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); Q.append(p); A.append((x, y, h)); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            for q in lens: lit.append([round(x + c * q[0] * sxy - s * q[1] * sxy), round(y + s * q[0] * sxy + c * q[1] * sxy), round(h + q[2] * sz - 4), 0, power, 4000])
        if not Q: continue
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', True), ('instance_end_cull_distance', cull)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    if not A: print(label, 'nothing to put, without ground', none); return
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); P, Q, Z = zip(*A); x0, x1, y0, y1 = min(P) - 900, max(P) + 900, min(Q) - 900, max(Q) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(folder); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d(); vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 500) / max(ext.z, 1e-3)))
    c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); print(label, len(A), 'without ground', none)
def street(i0, i1):
    """squares i0 to i1 of 40.  The two old meshes (cabinet, and the plain lamp for three high masts) are taken from the volume that stands there now"""
    R = J('lamps3_rows.json'); D = J('lamps3.json'); K = sorted(R)[i0:i1]; W_ = unreal.WorldPartitionBlueprintLibrary; W_.load_actors([d.guid for d in wp.descs('T4 lamps ')]); O = {}
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith('T4 lamps '):
            for c in a.get_components_by_class(wp.ISM):
                m = c.get_editor_property('static_mesh')
                if m: O.setdefault(m.get_name(), m)
    M = wp.meshes({'SM_Street_Lamp', 'SM_Street_Cabinet_S'}) if 'SM_Street_Cabinet_S' not in O or 'SM_Street_Lamp' not in O else {}; O.update({k: v for k, v in M.items() if k not in O})
    if 'SM_Street_Cabinet_S' not in O: print('no cabinet mesh loaded', list(O)); return
    lit = json.load(open(LIT)) if os.path.exists(LIT) else {}
    for sq in K:
        rows, L = [((O['SM_Street_Cabinet_S'], (), 0), R[sq].get('cab', []))], []
        for n, p in (('SM_Lamp_Street_Post', 1.0), ('SM_Lamp_Street_Arm', 1.5), ('SM_Lamp_Street_Twin', 1.8), ('SM_Lamp_Street_Twin_Low', .9)): rows.append(((unreal.load_asset(HOME + '/' + n), D[n]['lens'], p), R[sq].get(n, [])))
        if R[sq].get('old') and 'SM_Street_Lamp' in O: rows.append(((O['SM_Street_Lamp'], ((48.0, 0.0, 597.0),), 2.5), R[sq]['old']))
        volume('T4 lamps ' + sq, 'Town v4/Street lights', T3 + '/Street_lights_20261227', rows, 90000, L); lit[sq] = L
    json.dump(lit, open(LIT, 'w')); print('squares done', len(lit), 'lights', sum(len(v) for v in lit.values()))
def night():
    """the lists the game reads after dark: every street light where its lamp hangs now, and the platforms (the four lamps on the footbridge too)"""
    lit = json.load(open(LIT)); A = [q for v in lit.values() for q in v]; json.dump(A, open(R16 + r'\street_lamps_v43.json', 'w')); S = J('lamps_mh.json')['lit']; json.dump(S, open(R16 + r'\street_lamps_stations.json', 'w')); print('street lights', len(A), 'squares', len(lit), 'platforms', len(S))
def count():
    n = {}
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith('T4 lamps '):
            for c in a.get_components_by_class(wp.ISM): m = c.get_editor_property('static_mesh'); k = m.get_name() if m else '?'; n[k] = n.get(k, 0) + c.get_instance_count()
    print(n, sum(n.values()))
