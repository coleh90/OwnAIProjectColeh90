"""Pedestrian guard rails and steel crash barriers where the laser survey of January 2020 shows them and our ground agrees.   Map v4.3.   Claude (helper "rails"), 27 December 2026, for Project Bracknell.   NOT RUN YET (run against a pretend editor only).
Order (open editor, no game running), after the stage 'lamps' (its paints):  check()  ->  kit()  ->  stand(0, 8), stand(8, 16) ... (check() prints how many squares)  ->  save  ->  a later job: count()
kit(): the shapes in use as meshes with Nanite;  stand(): one volume per kilometre square, label 'T4 rails E..._N...';  stand_waiting(name): a group held back until somebody has looked (see rails_rows.json 'waiting');  out(): takes all of it away again.   Everything may be run again with newer files.
Data in the folder rails beside this file: rails_kit.json {name: {parts: {paint: {p, n, u}}, length}} (cm, as lamps3.json), rails_rows.json {rows: {square: {mesh: [[x, y, z, yaw, pitch, sx, sz]]}}}.
A row's z is the height of the piece's beginning as the cloud's copy of our ground has it.  In the editor the ground is looked for under the MIDDLE of each piece: if it lies within 60 cm of where the row has the piece's middle, the whole piece is lifted or lowered by the difference; else the row's own height stays (and is counted).  The pitch always comes from the row."""
import unreal, json, os, sys, math, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE)
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', B + r'\unreal_scripts_r16', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import w9_put as wp
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; T3 = '/Game/Bracknell_v3/Town_v4_3'; HOME = T3 + '/Rails_20261227'; FOLD = 'Town v4/Rails and barriers'; WORD = 'T4 rails '; FAR = 60000
RF = '/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Paints/MI_Reef_'; LP = T3 + '/Lamps_20261227/MI_T43_lp_'; PR = T3 + '/Parades_20261227/MI_T43_pr_'
PAINT = dict(lp_zinc=(RF + 'Galvanised', LP + 'zinc'), lp_steel=(LP + 'steel', RF + 'Galvanised'), lp_bolt=(LP + 'bolt', RF + 'Galvanised'), lp_black=(PR + 'black', LP + 'black'))          # the first that the project has
_D = {}
def J(n):
    if n not in _D: _D[n] = json.load(open(os.path.join(HERE, 'rails', n)))
    return _D[n]
def paint(s):
    for p in PAINT.get(s, ()):
        if E.does_asset_exist(p):
            m = unreal.load_asset(p)
            if m is not None: return m
    return None
def squares(): return sorted(J('rails_rows.json')['rows'])
def used(): D = J('rails_rows.json'); return sorted({m for q in D['rows'].values() for m in q} | {m for g in D.get('waiting', {}).values() for q in g['rows'].values() for m in q})
def check():
    K = J('rails_kit.json'); R = J('rails_rows.json')['rows']; S = sorted({s for m in used() if m in K for s in K[m]['parts']}); n = {}
    for q in R.values():
        for m, v in q.items(): n[m] = n.get(m, 0) + len(v)
    print('paints missing:', [s for s in S if paint(s) is None], '| shapes not in the kit:', [m for m in n if m not in K]); print('pieces', n, 'squares to stand', len(R), 'volumes there now:', len(wp.descs(WORD)), '| waiting groups:', {k: sum(len(v) for q in g['rows'].values() for v in q.values()) for k, g in J('rails_rows.json').get('waiting', {}).items()})
def kit():
    K = J('rails_kit.json')
    if not E.does_directory_exist(HOME): E.make_directory(HOME)
    for name in used():
        d = K[name]; p = HOME + '/' + name
        if E.does_asset_exist(p): print(name, 'is there already'); continue
        S = list(d['parts']); dm = unreal.DynamicMesh(); n = 0; V3 = unreal.Vector
        for i, s in enumerate(S):
            q = d['parts'][s]; P, N, U = q['p'], q['n'], q['u']; m = len(P) // 3; Bf = unreal.GeometryScriptSimpleMeshBuffers(); n += m // 3
            for k, v in (('vertices', [V3(P[3 * j], P[3 * j + 1], P[3 * j + 2]) for j in range(m)]), ('normals', [V3(N[3 * j], N[3 * j + 1], N[3 * j + 2]) for j in range(m)]), ('uv0', [unreal.Vector2D(U[2 * j], U[2 * j + 1]) for j in range(m)]), ('triangles', [unreal.IntVector(j, j + 1, j + 2) for j in range(0, m, 3)])): Bf.set_editor_property(k, v)
            X.append_buffers_to_mesh(dm, Bf, i)
        op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        for k, v in (('enable_collision', True), ('enable_nanite', True), ('enable_recompute_normals', False)):
            try: op.set_editor_property(k, v)
            except Exception as e: print(k, str(e)[:80])
        unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = unreal.load_asset(p); [sm.set_material(i, paint(s)) for i, s in enumerate(S)]
        try: ns = sm.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); sm.set_editor_property('nanite_settings', ns)
        except Exception as e: print('nanite', str(e)[:80])
        E.save_asset(p, False); b = sm.get_bounds().box_extent; print(name, n, 'faces', len(S), 'paints, half size', round(b.x), round(b.y), round(b.z))
    print('kit done', len(used()))
def volume(label, rows):
    """rows {mesh asset: (length of the shape in cm, [[x, y, z, yaw, pitch, sx, sz]])}: one volume with its own graph; returns (pieces, on the ground found, on their own height)"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); V = [a for a in wp.ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]
    for a in V:
        if a.get_actor_label() == label: wp.ea().destroy_actor(a)
    z = wp.ground([a for a in V if a.get_actor_label() != label]); home = HOME + '/Volumes'
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []; tr = own = 0
    for sm, (ln, R) in rows.items():
        Q = []
        for i, (x, y, z0, yaw, pitch, sx, sz) in enumerate(R):
            half = ln * sx / 2; cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); zm = z0 + half * sp; h = z(x + math.cos(math.radians(yaw)) * half * cp, y + math.sin(math.radians(yaw)) * half * cp)
            if h is None or abs(h - zm) > 60: h = z0; own += 1
            else: h = z0 + (h - zm); tr += 1
            p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(x, y, h), rotation=unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw), scale=unreal.Vector(sx, 1.0, sz))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); Q.append(p); A.append((x, y, h))
        if not Q: continue
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', True), ('instance_end_cull_distance', FAR)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    if not A: print(label, 'nothing to put'); return 0, 0, 0
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); P, Q, Z = zip(*A); x0, x1, y0, y1 = min(P) - 900, max(P) + 900, min(Q) - 900, max(Q) + 900; vol = wp.ea().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(FOLD); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d(); vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 500) / max(ext.z, 1e-3)))
    c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); return len(A), tr, own
def _stand(R, S, word, total):
    K = J('rails_kit.json'); M = {m: unreal.load_asset(HOME + '/' + m) for m in sorted({m for q in R.values() for m in q})}; miss = [m for m, a in M.items() if a is None]
    if miss: print('no mesh (kit() first):', miss); return
    tot = [0, 0, 0]
    for sq in S:
        n, tr, own = volume(word + sq, {M[m]: (K[m]['length'], v) for m, v in R[sq].items()}); tot = [tot[0] + n, tot[1] + tr, tot[2] + own]; print(word + sq, n, 'pieces,', tr, 'on the ground found,', own, 'on their own height')
    print(len(S), 'squares of', total, 'done:', tot[0], 'pieces,', tot[2], 'on their own height')
def stand(i0, i1):
    """squares i0 to i1 of squares()"""
    _stand(J('rails_rows.json')['rows'], squares()[i0:i1], WORD, len(squares()))
def stand_waiting(name):
    """a group that is held back until somebody has looked (rails_rows.json 'waiting': its 'why' says what is not known); volumes 'T4 rails wait <name> E..._N...'"""
    W_ = J('rails_rows.json').get('waiting', {})
    if name not in W_: print('no such group; there are', sorted(W_)); return
    print(W_[name]['why']); R = W_[name]['rows']; _stand(R, sorted(R), WORD + 'wait ' + name + ' ', len(R))
def count():
    R = J('rails_rows.json')['rows']; want = {}; n = {}
    for q in R.values():
        for m, v in q.items(): want[m] = want.get(m, 0) + len(v)
    unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in wp.descs(WORD)])
    for a in wp.ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith(WORD + 'E'):          # not the groups that waited
            for c in a.get_components_by_class(wp.ISM):
                m = c.get_editor_property('static_mesh'); k = m.get_name() if m else '?'; n[k] = n.get(k, 0) + c.get_instance_count()
    print('pieces', n, sum(n.values()), '| not as planned', {k: (n.get(k, 0), v) for k, v in want.items() if n.get(k, 0) != v})
def out():
    """takes every volume of the rails away (the shapes stay)"""
    unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in wp.descs(WORD)]); n = 0
    for a in list(wp.ea().get_all_level_actors()):
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith(WORD): wp.ea().destroy_actor(a); n += 1
    print('volumes taken away', n)
