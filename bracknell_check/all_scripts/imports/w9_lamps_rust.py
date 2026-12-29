"""Rust-brown lamp columns round the bus station (27 December 2026).   Claude, for Project Bracknell.   NOT RUN YET.
Street View (May 2025): the tall lamps on Station Road, The Ring and the way into the bus station are painted rust brown, only the thick foot is grey; ours are grey all over.  The short posts at the crossings are grey in reality too and stay.
Needs lamps_rust.json (next/mend/lamps_rust.py), lamps3.json, lamps3_rows.json and w9_lamps3.py beside it.  Open editor, no game running:   import w9_lamps_rust as r;  r.check()  r.go()  -> 20 s later, new job: r.look() -> save.   Run it again after any new w9_lamps3.street() of the squares E486_N169 and E487_N169 (street() alone would make them grey again).
The black old-style lanterns of Crowthorne High Street and the Plough and Harrow go in the same way with lamps_black.json (next/mend/lamps_black.py):   r.check('lamps_black.json')  r.go('lamps_black.json')   (squares E484_N163, E484_N164, E487_N171).
Only the lamp volumes of the squares in the list are made anew; the light on the ground follows."""
import json, os, unreal, w9_lamps3 as L
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; ML = unreal.MaterialEditingLibrary; HOME = L.HOME; POWER = {'SM_Lamp_Street_Post': 1.0, 'SM_Lamp_Street_Arm': 1.5, 'SM_Lamp_Street_Twin': 1.8, 'SM_Lamp_Street_Twin_Low': .9}; RUST = HOME + '/MI_T43_lp_rust'
def data(f): return L.J(f)
def check(f='lamps_rust.json'):
    D = data(f); S = sorted({s for d in D['shapes'].values() for s in d['parts']} - {'lp_rust'}); R = L.J('lamps3_rows.json'); miss = [s for s in S if L.paint(s) is None] + [n for n in POWER if not E.does_asset_exist(HOME + '/' + n)]
    lost = [(sq, k, q) for sq, m in D['swap'].items() for k, Q in m.items() for q in Q if q not in [r[:2] for r in R[sq].get(k, [])]]; print('missing:', miss, '| lamps not in the list any more:', lost, '| to be painted', {sq: {k[15:]: len(v) for k, v in m.items()} for sq, m in D['swap'].items()}); return not miss and not lost
def paint():
    if not E.does_asset_exist(RUST):
        m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_T43_lp_rust', HOME, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface'))
        for a, b in dict(GrainSize=.35, GrainTone=.10, Clouds=.5, GrainRelief=.12, Roughness=.55, PatternOn=0.0, GrainRough=.15).items(): ML.set_material_instance_scalar_parameter_value(m, a, b)
        for a in ('Colour', 'Colour2'): ML.set_material_instance_vector_parameter_value(m, a, unreal.LinearColor(.205, .078, .030, 1.0))
        ML.update_material_instance(m); E.save_asset(RUST, False)
    return unreal.load_asset(RUST)
def kit(f='lamps_rust.json'):
    D = data(f)['shapes']; r = paint() if any('lp_rust' in d['parts'] for d in D.values()) else None
    for name, d in D.items():
        p = HOME + '/' + name
        if E.does_asset_exist(p): print(name, 'is there already'); continue
        K = list(d['parts']); dm = unreal.DynamicMesh(); n = 0
        for i, s in enumerate(K):
            q = d['parts'][s]; P, N, U = q['p'], q['n'], q['u']; m = len(P) // 3; V3 = unreal.Vector; b = unreal.GeometryScriptSimpleMeshBuffers(); n += m // 3
            for k, v in (('vertices', [V3(P[3 * j], P[3 * j + 1], P[3 * j + 2]) for j in range(m)]), ('normals', [V3(N[3 * j], N[3 * j + 1], N[3 * j + 2]) for j in range(m)]), ('uv0', [unreal.Vector2D(U[2 * j], U[2 * j + 1]) for j in range(m)]), ('triangles', [unreal.IntVector(j, j + 1, j + 2) for j in range(0, m, 3)])): b.set_editor_property(k, v)
            X.append_buffers_to_mesh(dm, b, i)
        o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
        for k, v in (('enable_collision', True), ('enable_nanite', True), ('enable_recompute_normals', False)):
            try: o.set_editor_property(k, v)
            except Exception as e: print(k, str(e)[:80])
        unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, o); sm = unreal.load_asset(p); [sm.set_material(i, r if s == 'lp_rust' else L.paint(s)) for i, s in enumerate(K)]
        try: ns = sm.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); sm.set_editor_property('nanite_settings', ns)
        except Exception as e: print('nanite', str(e)[:80])
        E.save_asset(p, False); print(name, n, 'faces', len(K), 'paints')
def stand(f='lamps_rust.json'):
    """the lamp volumes of the squares with rust-brown columns, as w9_lamps3.street() makes them, only that these lamps wear the new meshes"""
    D = data(f); M = D.get('mesh') or {n: n + '_rust' for n in POWER}; T = L.J('lamps3.json'); R = L.J('lamps3_rows.json'); W_ = unreal.WorldPartitionBlueprintLibrary; W_.load_actors([d.guid for d in L.wp.descs('T4 lamps ')]); O = {}
    for a in L.ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label().startswith('T4 lamps '):
            for c in a.get_components_by_class(L.wp.ISM):
                m = c.get_editor_property('static_mesh')
                if m: O.setdefault(m.get_name(), m)
    if 'SM_Street_Cabinet_S' not in O: print('no cabinet mesh loaded:', list(O), 'nothing changed'); return False
    lit = json.load(open(L.LIT)) if os.path.exists(L.LIT) else {}
    for sq, sw in D['swap'].items():
        rows, G, gone = [((O['SM_Street_Cabinet_S'], (), 0), R[sq].get('cab', []))], [], 0
        for n, p in POWER.items():
            t = {tuple(q) for q in sw.get(n, [])}; A = R[sq].get(n, []); rows.append(((unreal.load_asset(HOME + '/' + n), T[n]['lens'], p), [r for r in A if tuple(r[:2]) not in t])); B = [r for r in A if tuple(r[:2]) in t]
            if B: m = M[n]; h = [q for q in D.get('drop', {}).get(sq, ())]; rows.append(((unreal.load_asset(HOME + '/' + m), D['shapes'][m].get('lens') or T[n]['lens'], p), [r for r in B if r[:2] not in h])); gone += sum(r[:2] in h for r in B)
        if R[sq].get('old') and 'SM_Street_Lamp' in O: rows.append(((O['SM_Street_Lamp'], ((48.0, 0.0, 597.0),), 2.5), R[sq]['old']))
        L.volume('T4 lamps ' + sq, 'Town v4/Street lights', L.T3 + '/Street_lights_20261227', rows, 90000, G); G += [e for e in lit.get(sq, ()) if any(abs(e[0] - q[0]) < 140 and abs(e[1] - q[1]) < 140 for q in D.get('drop', {}).get(sq, ()))]; lit[sq] = G; print(sq, 'lamps', sum(len(b) for a, b in rows), 'of them with the new look', sum(map(len, sw.values())), 'left out', gone)
    json.dump(lit, open(L.LIT, 'w')); return True
def go(f='lamps_rust.json'):
    if not check(f): print('stopped: nothing changed'); return
    kit(f); ok = stand(f); print('done; look() in a later job (20 s)' if ok else 'NOT DONE'); return ok
def look(): L.count()
