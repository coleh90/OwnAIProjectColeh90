"""The new platform boards for map v4.3 (open editor, no game running): Martins Heron (instead of the ones of 26 December) and Bracknell station (three on platform 1 instead of the plain black screens, one on platform 2).   Claude, for Project Bracknell, 27 December 2026.   NOT RUN YET.
Order:  w9_lamp_paints and w9_board_paints windowless, scan ->  check()  kit()  stand()  faces()  old_out('old')  old_out('old_bs')  -> script(): copies the game's script (keeps the one before) -> a later job: look(), save -> pictures.
kit(): the case on its three kinds of hanger;  stand(): six of them;  faces(): the lamps' faces, and the band of the running line on a movable piece of its own;  old_out(): the white frames with the black boxes come out of Martins Heron's piece, the plain black screens out of Bracknell station's (cut copies, only the actors in v4.3 wear them)."""
import json, os, sys, math, shutil, time, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); R16 = B + r'\unreal_scripts_r16'
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', R16, HERE):
    if p not in sys.path: sys.path.insert(0, p)
import cuts_r1 as cr
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Boards_20261227'; LP = T3 + '/Lamps_20261227/MI_T43_lp_'; FOLD = dict(martins_heron='Town v4/Martins Heron', bracknell='Town v4/Bracknell station'); SHORT = dict(martins_heron='MH', bracknell='BS')
PAINT = dict(white=LP + 'white', zinc=LP + 'zinc', pipe=LP + 'shaft', bolt=LP + 'bolt', joint=LP + 'joint', border=LP + 'black', label=LP + 'white', case=T3 + '/Train_boards_20261226/MI_T43_board_case')
def J(): return json.load(open(os.path.join(HERE, 'boards7_shapes.json')))
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def scan(): unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H, T3 + '/Lamps_20261227'], True)
OLD = dict(old=('Under_the_footbridge_steel_fences_train', 'B7'), old_bs=('Station_floor_walls_white_band', 'B7s'))
def piece(k='old'): return next((a for a in ea().get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and OLD[k][0] in a.get_actor_label().replace(' ', '_')), None)
def check():
    scan(); D = J(); M = [k for k, p in PAINT.items() if not E.does_asset_exist(p)] + [p for p in ['T_Boards7_martins_heron', 'T_Boards7_bracknell'] + ['MI_T43_Board7_face_' + b['station'] for b in D['boards']] + ['MI_T43_Board7_line_%s_%s_%d' % (b['station'], b['side'], i) for b in D['boards'] for i in (0, 1)] if not E.does_asset_exist(H + '/' + p)]; A = [piece(k) for k in OLD]; print('missing:', M, '| station pieces:', [(a and a.get_actor_label(), a and a.static_mesh_component.get_editor_property('static_mesh').get_path_name()) for a in A], '| boards there now:', [q.get_actor_label() for q in ea().get_all_level_actors() if '_Board_' in q.get_actor_label() and q.get_actor_label().startswith('T4_')]); return not M and all(A)
def buffers(dm, slot, P, N, U, F):
    V3 = unreal.Vector; b = unreal.GeometryScriptSimpleMeshBuffers(); [b.set_editor_property(k, v) for k, v in (('vertices', [V3(*p) for p in P]), ('normals', [V3(*n) for n in N]), ('uv0', [unreal.Vector2D(*u) for u in U]), ('triangles', [unreal.IntVector(*f) for f in F]))]; X.append_buffers_to_mesh(dm, b, slot)
def asset(dm, name, nanite, solid):
    if not E.does_directory_exist(H): E.make_directory(H)
    p = H + '/' + name
    if E.does_asset_exist(p):
        i = 2
        while E.does_asset_exist(p + '_v%d' % i): i += 1
        p += '_v%d' % i          # never swap a mesh that something may wear
    o = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for k, v in (('enable_collision', solid), ('enable_nanite', nanite), ('enable_recompute_normals', False)):
        try: o.set_editor_property(k, v)
        except Exception as e: print(k, str(e)[:80])
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, o); return unreal.load_asset(p)
def kit():
    for name, D in J()['frames'].items():
        dm = unreal.DynamicMesh(); K = list(D); n = 0
        for i, s in enumerate(K): q = D[s]; m = len(q['p']) // 3; n += m // 3; t3 = lambda L: [L[3 * j:3 * j + 3] for j in range(m)]; buffers(dm, i, t3(q['p']), t3(q['n']), [q['u'][2 * j:2 * j + 2] for j in range(m)], [(j, j + 1, j + 2) for j in range(0, m, 3)])
        sm = asset(dm, name, True, True); [sm.set_material(i, unreal.load_asset(PAINT[s])) for i, s in enumerate(K)]
        try: ns = sm.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); sm.set_editor_property('nanite_settings', ns)
        except Exception as e: print('nanite', str(e)[:80])
        E.save_loaded_asset(sm, False); b = sm.get_bounds().box_extent; print(sm.get_name(), n, 'faces, half size', round(b.x), round(b.y), round(b.z))
def put(sm, label, folder, at, yaw=0.0, solid=False, shadow=False, movable=False, tags=()):
    for a in ea().get_all_level_actors():
        if a.get_actor_label() == label: ea().destroy_actor(a)
    a = ea().spawn_actor_from_object(sm, unreal.Vector(*at), unreal.Rotator(roll=0, pitch=0, yaw=yaw)); a.set_actor_label(label); a.set_folder_path(folder); c = a.static_mesh_component
    if movable: c.set_mobility(unreal.ComponentMobility.MOVABLE)          # so that Unreal hands on how fast the running line moves
    c.set_editor_property('cast_shadow', shadow); c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); a.tags = [unreal.Name(t) for t in tags]
    try: a.set_editor_property('is_spatially_loaded', False)
    except Exception as e: print('spatially loaded', str(e)[:60])
    return a
def newest(name):
    L = [str(p).split('.')[0] for p in E.list_assets(H, False) if str(p).split('/')[-1].split('.')[0].startswith(name)]; return unreal.load_asset(sorted(L, key=lambda p: (len(p), p))[-1])
def stand():
    w = cr.world(); SL = unreal.SystemLibrary
    for b in J()['boards']:
        x, y, z = b['at']; a = put(newest(b['frame']), 'T4_%s_Board_frame_%s' % (SHORT[b['station']], b['name']), FOLD[b['station']], (x, y, z), b['yaw'], True, True); r = SL.line_trace_single(w, unreal.Vector(x + 25, y + 25, z + 60), unreal.Vector(x + 25, y + 25, z - 200), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [a], unreal.DrawDebugTrace.NONE, True); c = [sum(q[j] for f in b['face'] for q in f) / 8 for j in range(3)]; u = SL.line_trace_single(w, unreal.Vector(c[0], c[1], c[2] + 26), unreal.Vector(c[0], c[1], c[2] + 160), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [a], unreal.DrawDebugTrace.NONE, True); L = SL.box_overlap_actors(w, unreal.Vector(*c), unreal.Vector(80, 80, 20), [], unreal.StaticMeshActor, [a]); print(b['station'], b['name'], 'floor below the foot, cm:', round(z - r.to_tuple()[4].z, 1) if r else None, '| above the case, cm:', round(u.to_tuple()[4].z - c[2] - 22.5, 1) if u else 'open', '| near the case:', [q.get_actor_label() for q in (L or [])][:6])
def quads(name, Q, paints):
    """flat faces, seen from one side only: Q [(four corners from top left with their place in the picture, outward)]"""
    dm = unreal.DynamicMesh(); o = Q[0][0][0][:3]
    for i, (q, n) in enumerate(Q):
        F = []
        for t in ((0, 1, 2), (0, 2, 3)):
            a, b, c = (q[j][:3] for j in t); e, f = [b[j] - a[j] for j in range(3)], [c[j] - a[j] for j in range(3)]; k = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; F.append(t if sum(k[j] * n[j] for j in range(3)) < 0 else (t[0], t[2], t[1]))          # Unreal's front: the cross product looks inwards
        buffers(dm, i, [[p[j] - o[j] for j in range(3)] for p in q], [n] * 4, [p[3:] for p in q], F)
    sm = asset(dm, name, False, False); [sm.set_material(i, unreal.load_asset(H + '/' + p)) for i, p in enumerate(paints)]; E.save_loaded_asset(sm, False); return sm, o
def faces():
    for b in J()['boards']:
        n, side, nm = b['station'], b['side'], b['name']; h = SHORT[n]; sm, o = quads('SM_%s_Board7_%s' % (h, nm), list(zip(b['face'], b['out'])), ['MI_T43_Board7_face_' + n] * 2); a = put(sm, 'T4_%s_Board_%s' % (h, nm), FOLD[n], o, tags=('T4Board', n, side))
        sl, o2 = quads('SM_%s_Board7_line_%s' % (h, nm), [(q['quad'], k) for q, k in zip(b['strip'], b['out'])], ['MI_T43_Board7_line_%s_%s_%d' % (n, side, i) for i in (0, 1)]); l = put(sl, 'T4_%s_Board_%s_line' % (h, nm), FOLD[n], o2, movable=True, tags=('T4Board', n, side))
        for c in (a.static_mesh_component, l.static_mesh_component):
            for k in ('affect_dynamic_indirect_lighting', 'affect_distance_field_lighting', 'visible_in_ray_tracing'):
                try: c.set_editor_property(k, False)
                except Exception: pass
        print(n, nm, 'face', [c.get_name() for c in a.static_mesh_component.get_materials()], 'running line', [c.get_name() for c in l.static_mesh_component.get_materials()])
def old_out(k):
    """k 'old' = Martins Heron, 'old_bs' = Bracknell station; one after the other, each looks before it cuts"""
    a = piece(k); l = a.get_actor_label(); M = J()[k]; W = os.path.join(HERE, 'boards7_dump_%s.json' % k); Q = []
    for x, y, z in M:          # boxes round the old things
        b = next((q for q in Q if q[0] - 200 < x < q[2] + 200 and q[1] - 200 < y < q[3] + 200), None)
        if b is None: Q.append([x, y, x, y])
        else: b[:] = [min(b[0], x), min(b[1], y), max(b[2], x), max(b[3], y)]
    cr.dump({l: [(q[0] - 40, q[1] - 40, q[2] + 40, q[3] + 40) for q in Q]}, W); D = json.load(open(W))[l]; G = {}
    V = J()[k + '_v']; gone = {}; slots = {}; up = 0.0
    for dz in (0.0, 2.0, 1.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 15.0, 16.0, -2.0):          # some landmarks stand a little higher in the map than in their own file
        G = {}; [G.setdefault((round(q[0] / 4), round(q[1] / 4), round((q[2] + dz) / 4)), []).append((q[0], q[1], q[2] + dz)) for q in V]
        def corner(c): m = [round(v / 4) for v in c]; return any(max(abs(c[j] - q[j]) for j in range(3)) < .6 for e in range(-1, 2) for f in range(-1, 2) for g in range(-1, 2) for q in G.get((m[0] + e, m[1] + f, m[2] + g), ()))          # corners, not middles: Unreal has split some quads the other way round (27 Dec, 17:15)
        g_ = {}; s_ = {}
        for i, s, t in D['tris']:
            if all(corner(c) for c in t): g_[i] = []; s_[s] = s_.get(s, 0) + 1
        if len(g_) > len(gone): gone, slots, up = g_, s_, dz
        if len(gone) >= .97 * len(M): break
    print('found with the model', up, 'cm higher')
    print(l, len(Q), 'places: old faces found', len(gone), 'of', len(M), slots)
    if not .9 * len(M) < len(gone) < 1.1 * len(M) or any(not any(w in s for w in ('white', 'black', 'orange', 'screen')) for s in slots): print('NOT cut: look first'); return
    cr.apply({l: dict(asset=D['asset'], n=D['n'], gone=gone)}, OLD[k][1])
def script():
    p = R16 + r'\boards_r1.py'; q = R16 + r'\boards_r1_before_1227.py'
    if not os.path.exists(q): shutil.copy2(p, q)
    shutil.copy2(os.path.join(HERE, 'boards_r1_new.py'), p); print('the game reads the new boards script; before:', q)
def look(): print([(a.get_actor_label(), a.static_mesh_component.get_editor_property('static_mesh').get_name(), [str(t) for t in a.tags]) for a in ea().get_all_level_actors() if a.get_actor_label().startswith(('T4_MH_Board_', 'T4_BS_Board_'))])
