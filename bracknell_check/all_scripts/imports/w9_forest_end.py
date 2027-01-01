"""The medical centre by Sainsbury's (Forest End) with its inside, in map v4.3.   27 December 2026.   Claude, for Project Bracknell
Rooms, doors and window heights read off the public planning drawing PA/2026/1062 (existing floor plan; looked at, nothing copied); outside against Street View, May 2024; furniture guessed.
NOT RUN YET.  Order, with the map open and nobody playing:
  check() -> dump() -> stage near_a_forest_end.json and forest_end_land.json, run next/forestend/cutfloor.py in the cloud, commit forest_end_cut.json -> go('v1') -> cut('f1') -> later job: clear() -> lamps() -> damp_r1.save()"""
import unreal, json, os, sys, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w5_put4 as w5, cuts_r1 as cr, w9_blocks as bl, w9_near as nr
EAL = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; load = unreal.load_asset; MAP = 'Bracknell_v4_3_Landscape2m'
T3 = '/Game/Bracknell_v3/Town_v4_3'; HOME = T3 + '/Medical_centre_20261227'; M2 = T3 + '/Medical_centre_20261226/MI_T43_'; GI = '/Game/Bracknell_v3/Landmarks/Garth_inside_v6_20261226/Materials/MI_'; GR = T3 + '/Ground/MI/MI_T43_%s_E487_N166_r2'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF
PAINT = dict(brick=T4 + 'br_yellowbrown', brick_d=T4 + 'br_brown', brick_w=T4 + 'cl_render', frame_d=H19 + 'sd_frame_dark', white=H19 + 'sd_trim_white', gutter=H10 + 'gutter', capping=H19 + 'sd_frame_dark', steel=M2 + 'cabin', soffit=H10 + 'soffit', column=M2 + 'column', tiles=T4 + 'rt_brown', ridge=H10 + 'ridge_rt_brown', clad=M2 + 'clad_grey', flat=H10 + 'rf_flat', rail=RF + 'Galvanised', slab=RF + 'Paving_buff', kerb=GR % 'g_kerb', tarmac=GR % 'g_parking', bay=T3 + '/Pitches_20261226/MI_T43_line_yellow')
LAB = 'T4_Forest_End_'; FOLD = 'Town v4/Medical centre'; NOWALK = ('glass', 'glow', 'blinds'); NOSHADOW = ('glass', 'glow')
def world(): w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); assert w.get_name() == MAP, w.get_name(); assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'somebody is playing'; return w
def data(): return json.load(open(HERE + r'\forest_end.json'))
def paint(s): return load(GI + s if s.startswith('gi_') else PAINT[s])
def check():
    S = data()['slots']; print(len(S), 'paints; missing:', [s for s in S if (not s.startswith('gi_') and s not in PAINT) or paint(s) is None])
def box():
    J = data(); P = [q for p in [J['foot'], J['bay'], *J['paving']] for q in p]; return min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)
def dump():
    """the town's faces near the building (for the cut under the floor), the landscape's height there, and what stands on the new paving"""
    world(); b = box(); nr.near({'forest_end': (b[0] - 50, b[1] - 50, b[2] + 50, b[3] + 50)}, 'a', skip=('Sky', 'Landscape', 'Cloud', 'BRK', 'Walk', 'Forest_End')); SL = unreal.SystemLibrary; w = world(); L = []; other = [a for a in w9.ea().get_all_level_actors() if isinstance(a, (unreal.StaticMeshActor, unreal.PCGVolume)) and (lambda o, e: o.x - e.x < b[2] and o.x + e.x > b[0] and o.y - e.y < b[3] and o.y + e.y > b[1])(*a.get_actor_bounds(False))]; t = time.time()
    x = b[0]
    while x <= b[2]:
        y = b[1]
        while y <= b[3]:
            h = SL.line_trace_single(w, unreal.Vector(x, y, 11000), unreal.Vector(x, y, 8500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, other, unreal.DrawDebugTrace.NONE, True)
            if h: q = h.to_tuple(); a = q[9]; L.append([round(x), round(y), round(q[4].z, 1), a.get_actor_label()[:24] if a else ''])
            y += 100
        x += 100
    json.dump(L, open(HERE + r'\forest_end_land.json', 'w')); print('landscape', len(L), 'points', round(time.time() - t, 1), 's', {k: sum(1 for q in L if q[3] == k) for k in {q[3] for q in L}})
def mesh(name, D, solid):
    """one piece; the faces already look the right way: front = the side its normal points to"""
    p = HOME + '/SM_FE_' + name
    if EAL.does_asset_exist(p): EAL.delete_asset(p)
    K = [k for k in D if D[k]['t']]; o = D[K[0]]['t'][0][0]; dm = unreal.DynamicMesh(); V3, V2, IV = unreal.Vector, unreal.Vector2D, unreal.IntVector
    for i, k in enumerate(K):
        V, N, U, F = [], [], [], []
        for t, u in zip(D[k]['t'], D[k]['uv']):
            a, c, d = t; e1 = [c[j] - a[j] for j in range(3)]; e2 = [d[j] - a[j] for j in range(3)]; n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = max(1e-9, sum(x * x for x in n) ** .5); n = V3(*[x / l for x in n]); j = len(V)
            for r in (0, 2, 1): V.append(V3(t[r][0] - o[0], t[r][1] - o[1], t[r][2] - o[2])); N.append(n); U.append(V2(*u[r]))
            F.append(IV(j, j + 1, j + 2))
        B = unreal.GeometryScriptSimpleMeshBuffers(); [B.set_editor_property(x, v) for x, v in (('vertices', V), ('normals', N), ('uv0', U), ('triangles', F))]; X.append_buffers_to_mesh(dm, B, i)
    op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions(); op.set_editor_property('enable_collision', solid); unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = load(p); b = sm.get_editor_property('body_setup')
    if solid and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    return sm, o, K
def go(only=None):
    """the pieces; the first version's building and slabs (26 December) leave this map"""
    world(); J = data(); ea = w9.ea(); EAL.does_directory_exist(HOME) or EAL.make_directory(HOME); A = {a.get_actor_label(): a for a in ea.get_all_level_actors()}; M = {s: paint(s) for s in J['slots']}; miss = [s for s in M if M[s] is None]; assert not miss, miss; t = time.time(); n = 0
    for name, D in J['pieces'].items():
        if only and name not in only: continue
        solid = name not in NOWALK; sm, o, K = mesh(name, D, solid); l = LAB + name
        if l in A: ea.destroy_actor(A[l])
        a = ea.spawn_actor_from_object(sm, unreal.Vector(*o)); a.set_actor_label(l); a.set_folder_path(FOLD); c = a.static_mesh_component; c.set_collision_profile_name('BlockAll' if solid else 'NoCollision'); c.set_editor_property('cast_shadow', name not in NOSHADOW); [c.set_material(i, M[k]) for i, k in enumerate(K)]; a.set_editor_property('is_spatially_loaded', False); n += 1
    if not only:
        for l in ('T4_Medical_centre', 'T4_Medical_centre_slabs'):
            if l in A: ea.destroy_actor(A[l]); print('taken out', l)
    print(n, 'pieces', round(time.time() - t, 1), 's')
def cut(tag): cr.apply(json.load(open(HERE + r'\forest_end_cut.json')), tag)
def clear():
    """windows and doors of the town's plain block inside the outline; parked cars on the new paving"""
    world(); J = data(); W_ = unreal.WorldPartitionBlueprintLibrary; W_.load_actors([a.guid for a in W_.get_actor_descs() if ' kit ' in str(a.label) and str(a.label).endswith('E487500_N166750')]); keep = bl.data; bl.data = lambda: dict(cut=[['fe', J['foot']], ['fe', J['ramp']]])
    try: bl.pieces(['fe'])
    finally: bl.data = keep
    P = J['paving'] + [J['foot']]; out = {}
    def inside(p, x, y):
        c = False; j = len(p) - 1
        for i in range(len(p)):
            (ax, ay), (bx, by) = p[j], p[i]
            if (ay > y) != (by > y) and x < (ax - bx) * (y - by) / (ay - by) + bx: c = not c
            j = i
        return c
    for a in w9.ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or 'lamps' in l: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh'); R = []
            if not m or c.get_instance_count() > 60000: continue
            for i in range(c.get_instance_count()):
                q = c.get_instance_transform(i, True).translation
                if any(inside(p, q.x, q.y) for p in P): R.append(i)
            if R:
                k = l.split(' E4')[0] + ' ' + m.get_name()[:26]; out[k] = out.get(k, 0) + len(R)
                if 'car' in m.get_name().lower() or 'car' in l.lower().split() or 'trees' in l: a.modify(); c.modify(); c.remove_instances(R)
    print('on the new paving (cars and trees were taken out):', out)
def lamps(k=1.0):
    J = data(); A = {a.get_actor_label(): a for a in w9.ea().get_all_level_actors()}
    for r in J['lamps']:
        l = LAB + r['name']
        if l in A: w9.ea().destroy_actor(A[l])
        a = w9.ea().spawn_actor_from_class(unreal.RectLight, unreal.Vector(r['x'], r['y'], r['z']), unreal.Rotator(roll=0.0, pitch=-90.0, yaw=-39.6)); a.set_actor_label(l); a.set_folder_path(FOLD + '/Lamps'); a.set_editor_property('is_spatially_loaded', True); c = a.get_component_by_class(unreal.LocalLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', unreal.LightUnits.LUMENS); c.set_intensity(r['lumens'] * .10 * 1.7 * r['share'] * k)
        for n, v in (('use_temperature', True), ('temperature', 6000.0), ('attenuation_radius', float(r['radius'])), ('cast_shadows', True), ('source_width', float(r['depth'])), ('source_height', float(r['width'])), ('barn_door_angle', 88.0), ('max_draw_distance', 9000.0), ('max_distance_fade_range', 1500.0)): c.set_editor_property(n, v)
    print(len(J['lamps']), 'lamps')
