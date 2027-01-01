"""Unseen solid pieces, so that one no longer walks through shelves, tills, counters, tables and shop windows of the insides, the medical centre and the rooms behind the shop fronts.   Map v4.3.   Claude, 27 December 2026, for Project Bracknell.   Tried against a pretend editor only.
Files: w3\\solids\\solid_<place>.json.gz (parts form of w9_inside; upright prisms from 15 cm under the floor to 190 cm over it).  One mesh a place, unseen like the town's SM_Walk sheets (visible off, hidden in game, collision on, its own faces).
The name has to begin with SM_Rail_E: walk_r7.held() feels only SM_Subway, SM_Rail_E and SM_Bridge with its ray at knee height; the ball at eye height feels them by itself.
check()   go(places)   back(places)   state()
A place gets its solids only when the inside (or the rooms behind the windows) stands in the map, else one would bump into nothing one can see."""
import unreal, json, gzip, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; load = unreal.load_asset; MAP = 'Bracknell_v4_3_Landscape2m'; H = w9.T3 + '/Solids_20261227'; F = os.path.join(HERE, 'solids'); LAB = 'T4_Solid_'; FOLD = 'Town v4/Insides/Solids (unseen)'; PRE = 'SM_Rail_E_solid_'
def world(): w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); assert w.get_name() == MAP, w.get_name(); assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'somebody is playing'; return w
def places(): return sorted(f[6:-8] for f in os.listdir(F) if f.startswith('solid_') and f.endswith('.json.gz'))
def data(p): return json.loads(gzip.open(os.path.join(F, 'solid_%s.json.gz' % p)).read())
def labels(): return {a.get_actor_label(): a for a in w9.ea().get_all_level_actors() if isinstance(a, unreal.StaticMeshActor)}
def needs(p, L, J=None):
    """does the thing stand in the map that these solids belong to"""
    if p == 'forest_end': return any(l.startswith('T4_Forest_End_') for l in L)
    if p.startswith('edge_'): return any(l in L for l in ((J or data(p)).get('info') or {}).get('needs') or [])                      # outside: walls along the rims of a place, only when the place itself stands
    return any(l.startswith('T4_In_%s__' % p) for l in L)
def check(P=None):
    L = labels(); ready = []; wait = []
    for p in P or places(): J = data(p); n = sum(len(q['t']) for d in J['pieces'].values() for q in d.values()); (ready if needs(p, L, J) else wait).append(p); print(p, J.get('boxes'), 'boxes', n, 'faces', 'stands already' if LAB + p in L else '')
    print('can go in:', ready); print('their inside is not in the map yet:', wait); return ready
def mesh(p, T):
    """one mesh out of its own faces; in the file (p1 - p0) x (p2 - p0) points outwards"""
    q = H + '/' + PRE + p; i = 2
    while E.does_asset_exist(q): q = H + '/%s%s_v%d' % (PRE, p, i); i += 1
    if not E.does_directory_exist(H): E.make_directory(H)
    o = T[0][0]; V, N, U, I = [], [], [], []; V3 = unreal.Vector
    for t in T:
        a, c, d = t; e1 = [c[j] - a[j] for j in range(3)]; e2 = [d[j] - a[j] for j in range(3)]; n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = sum(x * x for x in n) ** .5
        if l < 1e-6: continue
        n = V3(*[x / l for x in n]); j = len(V)
        for r in (0, 2, 1): V.append(V3(t[r][0] - o[0], t[r][1] - o[1], t[r][2] - o[2])); N.append(n); U.append(unreal.Vector2D(0, 0))
        I.append(unreal.IntVector(j, j + 1, j + 2))
    dm = unreal.DynamicMesh(); b = unreal.GeometryScriptSimpleMeshBuffers(); [b.set_editor_property(x, v) for x, v in (('vertices', V), ('normals', N), ('uv0', U), ('triangles', I))]; X.append_buffers_to_mesh(dm, b, 0); op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for a, v in (('enable_collision', True), ('enable_nanite', False), ('enable_recompute_normals', False)):
        try: op.set_editor_property(a, v)
        except Exception as e: print(a, str(e)[:60])
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, q, op); sm = load(q); s = sm.get_editor_property('body_setup')
    if s is None: raise RuntimeError(p + ': the mesh has no collision')
    s.modify(); s.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); E.save_asset(q, False); return sm, o
def go(P=None, force=False):
    world(); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H], True); L = labels(); n = 0; t = time.time(); left = []
    for p in ([P] if isinstance(P, str) else P or places()):
        if not force and not needs(p, L): left.append(p); continue
        J = data(p); T = [f for d in J['pieces'].values() for q in d.values() for f in q['t']]
        if not T: print(p, 'nothing solid in the file'); continue
        sm, o = mesh(p, T); old = L.get(LAB + p)
        if old is not None: w9.ea().destroy_actor(old)
        a = w9.ea().spawn_actor_from_object(sm, unreal.Vector(*o), unreal.Rotator(0.0, 0.0, 0.0)); a.set_actor_label(LAB + p); a.set_folder_path(FOLD); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.STATIC); c.set_visibility(False); c.set_hidden_in_game(True); c.set_cast_shadow(False); c.set_collision_profile_name('BlockAll')
        for k in ('affect_distance_field_lighting', 'affect_dynamic_indirect_lighting', 'visible_in_ray_tracing', 'visible_in_reflection_captures', 'visible_in_real_time_sky_captures', 'receives_decals', 'can_ever_affect_navigation'):          # as bracknell_map_r2.unseen()
            try: c.set_editor_property(k, False)
            except Exception as e: print(k, str(e)[:60])
        a.set_editor_property('is_spatially_loaded', False); n += 1
    print('solids stand:', n, 'of', n + len(left), round(time.time() - t, 1), 's; inside not in the map:', left)
def feel(p, x, y, z):
    """is the piece really felt: a ray along the floor at 72 cm in four directions, from a free place; says the names it meets"""
    w = world(); out = []
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, z + 72), unreal.Vector(x + dx * 900, y + dy * 900, z + 72), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if h: t = h.to_tuple(); m = t[10].get_editor_property('static_mesh') if isinstance(t[10], unreal.StaticMeshComponent) else None; out.append((m.get_name()[:40] if m else '?', round(((t[5].x - x) ** 2 + (t[5].y - y) ** 2) ** .5)))
        else: out.append(('-', 900))
    print(p, 'felt at knee height:', out); return out
def back(P=None):
    world(); n = 0; W = None if P is None else {LAB + p for p in ([P] if isinstance(P, str) else P)}
    for l, a in labels().items():
        if l.startswith(LAB) and (W is None or l in W): w9.ea().destroy_actor(a); n += 1
    print('solids taken away:', n)
def state(): L = labels(); print('solids in the map:', sorted(l[len(LAB):] for l in L if l.startswith(LAB)))
