"""Small pieces of ground of our own in map v4.3 (a slope, a filled hole, a skin over a wall): every piece from a file of faces.     28 December 2026.   Claude, for Project Bracknell
go('strip.json', 'Reef_edge')   file in w3\\patches: dict(paints={slot: path of the paint}, pieces={name: dict(paint=slot or [..], t=[[[x,y,z]*3]..], uv=[[[u,v]*3]..], solid=True, shadow=True)})
back('Reef_edge')               takes these pieces out of the map again.  Nothing else of the map is touched."""
import unreal, json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); EAL = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; load = unreal.load_asset; MAP = 'Bracknell_v4_3_Landscape2m'
HOME = '/Game/Bracknell_v3/Town_v4_3/Mended_20261228'; FOLD = 'Town v4/Mended'; ea = lambda: unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def world(): w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); assert w.get_name() == MAP, w.get_name(); assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'somebody is playing'; return w
def mesh(p, D, solid, nanite=True):
    V, N, U, F = [], [], [], []; o = D['t'][0][0]; V3, V2, IV = unreal.Vector, unreal.Vector2D, unreal.IntVector
    for t, u in zip(D['t'], D['uv']):
        a, c, d = t; e1 = [c[j] - a[j] for j in range(3)]; e2 = [d[j] - a[j] for j in range(3)]; n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = max(1e-9, sum(x * x for x in n) ** .5); n = V3(*[x / l for x in n]); j = len(V)
        for r in (0, 2, 1): V.append(V3(t[r][0] - o[0], t[r][1] - o[1], t[r][2] - o[2])); N.append(n); U.append(V2(*u[r]))
        F.append(IV(j, j + 1, j + 2))
    if D.get('smooth', True):          # one normal for all corners that share a place
        S = {}
        for v, m in zip(V, N): k = (round(v.x, 1), round(v.y, 1), round(v.z, 1)); q = S.setdefault(k, [0.0, 0.0, 0.0]); q[0] += m.x; q[1] += m.y; q[2] += m.z
        for i, v in enumerate(V): q = S[(round(v.x, 1), round(v.y, 1), round(v.z, 1))]; l = max(1e-9, (q[0] ** 2 + q[1] ** 2 + q[2] ** 2) ** .5); N[i] = V3(q[0] / l, q[1] / l, q[2] / l)
    dm = unreal.DynamicMesh(); B = unreal.GeometryScriptSimpleMeshBuffers(); [B.set_editor_property(x, v) for x, v in (('vertices', V), ('normals', N), ('uv0', U), ('triangles', F))]; X.append_buffers_to_mesh(dm, B, 0)
    op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions(); op.set_editor_property('enable_collision', solid); unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = load(p); b = sm.get_editor_property('body_setup')
    s = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); q = s.get_lod_build_settings(sm, 0); q.set_editor_property('use_full_precision_u_vs', True); s.set_lod_build_settings(sm, 0, q)
    if solid and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if nanite: k = sm.get_editor_property('nanite_settings'); k.set_editor_property('enabled', True); s.set_nanite_settings(sm, k, True)
    EAL.save_loaded_asset(sm, only_if_is_dirty=False); return sm, o, len(F)
def drop(D, w):
    """heights for faces that were drawn flat: the walking ground straight under every corner, less D['drop'] centimetres"""
    SL = unreal.SystemLibrary; Q = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; Z = {}; bad = 0
    for t in D['t']:
        for p in t:
            k = (p[0], p[1])
            if k not in Z:
                skip = []; z = None
                for _ in range(8):
                    h = SL.line_trace_single(w, unreal.Vector(k[0], k[1], 12000.0), unreal.Vector(k[0], k[1], 5000.0), Q, True, skip, unreal.DrawDebugTrace.NONE, True)
                    if not h: break
                    q = h.to_tuple(); a = q[9]
                    if a and '_SM_Walk_' in a.get_actor_label(): z = q[5].z; break
                    skip.append(a)
                Z[k] = z
    known = [v for v in Z.values() if v is not None]; print('corners', len(Z), 'without ground', len(Z) - len(known))
    for k, v in list(Z.items()):
        if v is None: n = min((q for q in Z if Z[q] is not None), key=lambda q: (q[0] - k[0]) ** 2 + (q[1] - k[1]) ** 2); Z[k] = Z[n]
    D['t'] = [[[p[0], p[1], Z[(p[0], p[1])] - D['drop']] for p in t] for t in D['t']]
def go(file, tag, only=None):
    w_ = world(); J = json.load(open(os.path.join(HERE, 'patches', file))); M = {k: load(p) for k, p in J['paints'].items()}; miss = [k for k in M if M[k] is None]; assert not miss, miss; EAL.does_directory_exist(HOME) or EAL.make_directory(HOME); A = {a.get_actor_label(): a for a in ea().get_all_level_actors()}; t0 = time.time(); n = f = 0; stamp = time.strftime('%H%M')
    for name, D in J['pieces'].items():
        if (only and name not in only) or not D['t']: continue
        if D.get('drop') is not None: drop(D, w_)
        solid = D.get('solid', True); l = 'T4_Mend_%s_%s' % (tag, name); p = HOME + '/SM_Mend_%s_%s_%s' % (tag, name, stamp); sm, o, k = mesh(p, D, solid, D.get('nanite', True))
        if l in A: ea().destroy_actor(A[l])
        a = ea().spawn_actor_from_object(sm, unreal.Vector(*o)); a.set_actor_label(l); a.set_folder_path(FOLD); c = a.static_mesh_component; c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); c.set_editor_property('cast_shadow', bool(D.get('shadow', True))); c.set_material(0, M[D['paint']]); a.set_editor_property('is_spatially_loaded', False); n += 1; f += k
    print(tag, n, 'pieces', f, 'faces', round(time.time() - t0, 1), 's')
def back(tag):
    n = 0
    for a in ea().get_all_level_actors():
        if a.get_actor_label().startswith('T4_Mend_%s_' % tag): ea().destroy_actor(a); n += 1
    print(tag, 'taken out', n)
