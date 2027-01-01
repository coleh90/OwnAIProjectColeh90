"""Weather while you walk round Bracknell: fair, cloudy, rain with wet streets.     Claude, 25 December 2026, for Project Bracknell.
In the game:  R  next weather      (walk_r4 calls tick())
In the editor, once per map:   import rain_r1 as r; r.prepare('town12')        materials() wet streets and roofs, streaks() the falling rain, clouds need nothing
Only my own materials are changed (the parents in the Houses_..._20261225 folders); in the map one volume more, 'T4 rain'.  In the game everything is changed in the game's own copy only."""
import math, random, unreal
HOME = '/Game/Bracknell_v3/Town_v4_0/Night'; FOLD = 'Town v4/Night'
KINDS = ('fair', 'cloudy', 'rain')
# share of the sun that comes through, size of the sun's disc (soft shadows), sky, clouds: cover and storm, fog, wet
LOOK = dict(fair=dict(sun=1.0, direct=1.0, disc=.5357, sky=1.0, cover=-.2, storm=0.0, fog=1.0, wet=0.0, expo=0.0, temp=6500.0, wind=1.4), cloudy=dict(sun=1.0, direct=0.0, disc=.5357, sky=2.1, cover=.34, storm=.04, fog=2.0, wet=0.0, expo=.5, temp=7700.0, wind=1.9), rain=dict(sun=1.0, direct=0.0, disc=.5357, sky=1.8, cover=.62, storm=.22, fog=3.5, wet=1.0, expo=.55, temp=8200.0, wind=2.4))
WIND = (.8, -.6)          # the way the clouds go: east and a little north (the usual south-westerly); Unreal's x is east, its y south
DEG = .00091          # the material's own 'placement' for one degree straight overhead (measured 26 Dec 2026: .005 moves them by 46 of 480 pixels, 5.5 degrees). wind = degrees a second overhead
WETS = ('g_', 'gf_', 'rt_', 'ridge_', 'rf_', 'k_step', 'k_sill', 'k_canopy', 'lx_pav', 'lx_sett', 'lx_step', 'st_pav', 'st_plat', 'pr_pav', 'sq_pav')          # what lies out in the rain
DAMP = .28          # December: the ground never dries out between showers (the owner, 26 Dec 2026: the town "looks like its in a drought"); only what one sees, the rain and its sound go by 'wet'
S = globals().get('S') or dict(world=None, i=0, a=None, now=None, frm=None, goal=None, t=1.0, wet=0.0, under=0.0, chk=0.0)


def share(m):
    """how much of the wet a surface shows: hard ground all of it, roofs half (they shine like tin otherwise), grass and earth a third (no puddles like mirrors on a lawn)"""
    if m.startswith(('rt_', 'ridge_', 'rf_', 'k_canopy')): return .5
    if m.startswith(('g_grass', 'g_lawn', 'g_lc_turf', 'g_lc_wornturf', 'g_bed', 'g_soil', 'g_woodfloor', 'gf_bark', 'gf_wood')): return .33
    return 1.0
def _node(t, m): return t.node, t.scalar, t.custom, t.wire, t.to_property
def wet_parent(t, path, C, usual=0.0):
    """adds the wet to a parent material: only for surfaces that look up, only where the instance says Wets = 1"""
    MEL = unreal.MaterialEditingLibrary; E = unreal.EditorAssetLibrary; m = unreal.load_asset(path)
    if m is None or 'Wets' in [str(n) for n in MEL.get_scalar_parameter_names(m)]: return False
    P = unreal.MaterialProperty; n, s, cu, wire, prop = _node(t, m); got = {}
    for k in ('MP_BASE_COLOR', 'MP_ROUGHNESS', 'MP_NORMAL', 'MP_SPECULAR'):
        e = MEL.get_material_property_input_node(m, getattr(P, k)); got[k] = (e, str(MEL.get_material_property_input_node_output_name(m, getattr(P, k))) if e else '')
    if not got['MP_BASE_COLOR'][0] or not got['MP_ROUGHNESS'][0]: return False
    ok = s(m, 'Wets', usual, 200, 700); w = n(m, 'MaterialExpressionCollectionParameter', 200, 800, collection=C, parameter_name='Wet'); up = n(m, 'MaterialExpressionVertexNormalWS', 200, 900); wp = n(m, 'MaterialExpressionWorldPosition', 200, 1000); tm = n(m, 'MaterialExpressionTime', 200, 1100)
    k = cu(m, t._NOISE + 'S s; float a = W * O * saturate(N.z * 1.6 - 0.5); float2 q = WP.xy / 100.0; float p = smoothstep(0.56, 0.70, s.n(q * 0.42) * 0.62 + s.n(q * 1.15 + 5.0) * 0.38) * smoothstep(0.985, 0.998, N.z); return float2(a, a * p);', 'CMOT_FLOAT2', ['W', 'O', 'N', 'WP'], 500, 800, 'how wet, and where puddles stand')
    wire(w, k, 'W'); wire(ok, k, 'O'); wire(up, k, 'N'); wire(wp, k, 'WP')
    c = cu(m, 'return C * lerp(1.0, 0.60, K.x) * lerp(1.0, 0.75, K.y);', 'CMOT_FLOAT3', ['C', 'K'], 800, 0, 'wet is darker'); wire(got['MP_BASE_COLOR'][0], c, 'C', got['MP_BASE_COLOR'][1]); wire(k, c, 'K'); prop(c, 'MP_BASE_COLOR')
    r = cu(m, 'return lerp(lerp(R, min(R, 0.34), K.x), 0.05, K.y);', 'CMOT_FLOAT1', ['R', 'K'], 800, 200, 'wet shines'); wire(got['MP_ROUGHNESS'][0], r, 'R', got['MP_ROUGHNESS'][1]); wire(k, r, 'K'); prop(r, 'MP_ROUGHNESS')
    if got['MP_NORMAL'][0]:          # rings of the drops in the puddles
        o = cu(m, t._NOISE + 'S s; float2 q = WP.xy / 14.0; float2 g = 0; for (int i = 0; i < 2; i++) { float2 c = floor(q + i * 0.5), f = frac(q + i * 0.5) - 0.5; float h = s.h(c + i * 17.0); float a = frac(T * 1.1 + h); float2 d = f - 0.5 * (float2(s.h(c + 3.1), s.h(c + 9.7)) - 0.5); float l = length(d); float x = l - a * 0.42; g += d / max(l, 0.02) * sin(x * 60.0) * exp(-abs(x) * 26.0) * (1.0 - a) * 0.35; }'
                  ' float3 F = normalize(float3(g, 1.0)); return normalize(lerp(A, F, K.y));', 'CMOT_FLOAT3', ['A', 'K', 'WP', 'T'], 800, 400, 'puddles are flat, drops make rings'); wire(got['MP_NORMAL'][0], o, 'A', got['MP_NORMAL'][1]); wire(k, o, 'K'); wire(wp, o, 'WP'); wire(tm, o, 'T'); prop(o, 'MP_NORMAL')
    MEL.recompile_material(m); E.save_asset(path, only_if_is_dirty=False); return True
def materials(tag):
    """every set the new map uses: parents get the wet, the instances out in the rain are told so"""
    import workers_r1 as w; t = w.t; t.use(tag); J = t.read_json(); E = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; C = unreal.load_asset(HOME + '/MPC_Town_Night'); par = set(); n = 0
    import re; REG = unreal.AssetRegistryHelpers.get_asset_registry(); L = {(m, w.mat_path(J, m)) for m in J['colours'] if m.startswith(WETS) and not m.startswith('g_lf_')}
    for d in REG.get_assets_by_path('/Game/Bracknell_v3/Houses', recursive=True):          # the older sets' roofs, walls and cars stand in the map as well
        r = re.match(r'/Game/Bracknell_v3/Houses/Houses_town\w*/Materials/MI_House_(\w+)$', str(d.package_name))
        if r and r.group(1).startswith(WETS) and not r.group(1).startswith('g_lf_'): L.add((r.group(1), str(d.package_name)))
    for m, p in sorted(L):
        a = unreal.load_asset(p)
        if isinstance(a, unreal.Material): print('   wet:', p, wet_parent(t, p, C, 1.0)); continue          # the forest floor has no instance
        q = a and a.get_editor_property('parent')
        if q is None or not isinstance(q, unreal.Material): continue
        pp = unreal.SystemLibrary.get_path_name(q).split('.')[0]
        if not pp.startswith('/Game/Bracknell_v3/'): continue
        if pp not in par: par.add(pp); print('   wet:', pp, wet_parent(t, pp, C))
        if abs(MEL.get_material_instance_scalar_parameter_value(a, 'Wets') - share(m)) < .01: continue          # done before
        MEL.set_material_instance_scalar_parameter_value(a, 'Wets', share(m)); MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); n += 1
        if n % 40 == 0: unreal.SystemLibrary.collect_garbage()          # 18:13 on 25 December: 500 in one go filled 100 GB
    print('out in the rain: %d materials, %d parents' % (n, len(par)))
def streaks(tag, N=5200, L=1150.0, H=1150.0):
    """falling rain round the eye: thin streaks, each falls from top to bottom and comes back somewhere else"""
    import workers_r1 as w, bracknell_map_r1 as m; t = w.t; t.use(tag); E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); C = unreal.load_asset(HOME + '/MPC_Town_Night'); path = HOME + '/M_Rain_Streak'
    if not E.does_asset_exist(path):
        M = AT.create_asset('M_Rain_Streak', HOME, unreal.Material, unreal.MaterialFactoryNew()); M.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT); M.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_UNLIT); M.set_editor_property('two_sided', True)
        r = t.node(M, 'MaterialExpressionPerInstanceRandom', -900, 0); T = t.node(M, 'MaterialExpressionTime', -900, 100); uv = t.node(M, 'MaterialExpressionTextureCoordinate', -900, 200); lum = t.node(M, 'MaterialExpressionCollectionParameter', -900, 300, collection=C, parameter_name='Spare')
        o = t.custom(M, 'float p = T * %.4f + R * 7.0; float c = floor(p), f = p - c; float a = frac(sin(c * 12.9898 + R * 78.233) * 43758.5453), b = frac(sin(c * 39.346 + R * 11.135) * 24634.6345); return float3((a - 0.5) * %.1f + f * 70.0, (b - 0.5) * %.1f + f * 25.0, -f * %.1f);' % (860.0 / H, L, L, H), 'CMOT_FLOAT3', ['T', 'R'], -600, 0, 'each streak falls and comes back somewhere else'); t.wire(T, o, 'T'); t.wire(r, o, 'R'); t.to_property(o, 'MP_WORLD_POSITION_OFFSET')
        c = t.custom(M, 'return float3(0.78, 0.86, 0.95) * B;', 'CMOT_FLOAT3', ['B'], -600, 200, 'as bright as the grey sky'); t.wire(lum, c, 'B'); t.to_property(c, 'MP_EMISSIVE_COLOR')
        a = t.custom(M, 'float x = abs(UV.x - 0.5) * 2.0, y = abs(UV.y - 0.5) * 2.0; return 0.20 * (1.0 - x) * (1.0 - y * y);', 'CMOT_FLOAT1', ['UV'], -600, 400, 'soft edges'); t.wire(uv, a, 'UV'); t.to_property(a, 'MP_OPACITY')
        t.finish_material(M, path, ('MATUSAGE_INSTANCED_STATIC_MESHES',))
    mesh = HOME + '/SM_Rain_Streak'
    if not E.does_asset_exist(mesh):
        a = E.duplicate_asset('/Engine/BasicShapes/Plane', mesh); a.set_material(0, unreal.load_asset(path)); E.save_asset(mesh, only_if_is_dirty=False)
    if 'T4 rain' in m.names(): print('the rain stands already'); return
    g = HOME + '/G_T4_rain'; random.seed(5)
    if E.does_asset_exist(g): E.delete_asset(g)
    G = AT.create_asset('G_T4_rain', HOME, unreal.PCGGraph, unreal.PCGGraphFactory()); out = G.get_editor_property('output_node'); Q = []
    for i in range(N):
        p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector((random.random() - .5) * L, (random.random() - .5) * L, 0.0), rotation=unreal.Rotator(roll=90.0, pitch=0.0, yaw=random.random() * 360.0), scale=unreal.Vector(.0085, .30, 1.0))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1)
        p.set_editor_property('bounds_min', unreal.Vector(-50, -50, -50)); p.set_editor_property('bounds_max', unreal.Vector(50, 50, 50)); Q.append(p)
    r1 = G.add_node_of_type(unreal.PCGCreatePointsSettings); nc, sc = (r1[0], r1[1]) if isinstance(r1, tuple) else (r1, r1.get_settings()); sc.set_editor_property('points_to_create', Q); sc.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.LOCAL_COMPONENT); sc.set_editor_property('cull_points_outside_volume', False)
    r2 = G.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ss = (r2[0], r2[1]) if isinstance(r2, tuple) else (r2, r2.get_settings()); ss.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ss.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor')
    d.set_editor_property('static_mesh', unreal.load_asset(mesh))
    for k, v in (('cast_shadow', False), ('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False)):
        try: d.set_editor_property(k, v)
        except Exception as x: print('  ', k, str(x)[:90])
    e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); G.add_edge(nc, 'Out', ns, 'In'); G.add_edge(ns, 'Out', out, 'Out'); E.save_asset(g, only_if_is_dirty=False)
    ed = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); v = ed.spawn_actor_from_class(unreal.PCGVolume, unreal.Vector(0, 0, 0)); v.set_actor_label('T4 rain'); v.set_folder_path(FOLD); v.set_editor_property('is_spatially_loaded', False); c = v.get_component_by_class(unreal.PCGComponent); c.set_graph(G); c.set_editor_property('generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); v.set_actor_hidden_in_game(True)
    print('rain: %d streaks' % N); movable()
def movable():
    """the rain goes with the player: a volume that may move, and its streaks too"""
    v = next((a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == 'T4 rain'), None)
    if v is None: print('no rain in the map'); return
    v.modify(); L = v.get_components_by_class(unreal.SceneComponent)
    for c in L: c.modify(); c.set_mobility(unreal.ComponentMobility.MOVABLE)
    print('may move:', [(c.get_name(), str(c.get_editor_property('mobility'))[-12:]) for c in L])
def prepare(tag): materials(tag); streaks(tag); movable()


# ---------------------------------------------------------------- in the game
def _find(w):
    G = unreal.GameplayStatics; one = lambda cls, lab=None: next((a for a in G.get_all_actors_of_class(w, cls) if lab is None or a.get_actor_label() == lab), None)
    A = dict(sun=one(unreal.DirectionalLight, 'Sun'), sky=one(unreal.SkyLight), clouds=one(unreal.VolumetricCloud), fog=one(unreal.ExponentialHeightFog), rain=one(unreal.PCGVolume, 'T4 rain'), mpc=unreal.load_asset(HOME + '/MPC_Town_Night')); A['mid'] = None
    if A['clouds']:
        c = A['clouds'].get_component_by_class(unreal.VolumetricCloudComponent); A['mid'] = unreal.MaterialLibrary.create_dynamic_material_instance(w, c.get_editor_property('material')); c.set_material(A['mid']); A['mid'].set_vector_parameter_value('Layout_WindControls', unreal.LinearColor(0.0, 0.0, .5, .3333))          # their shapes change slowly; how they travel is _drift
    A['fog0'] = A['fog'].get_component_by_class(unreal.ExponentialHeightFogComponent).get_editor_property('fog_density') if A['fog'] else 0.0; return A
def _drift(A, q, dt):
    """the clouds travel with the wind (the owner, 26 Dec 2026: "the clouds aren't moving"): the whole field is pushed along, so that no cloud boils"""
    S['way'] = S.get('way', 0.0) + q.get('wind', 1.4) * DEG * min(dt, .25); A['mid'].set_vector_parameter_value('Layout_GlobalTexturePlacement', unreal.LinearColor(S['way'] * WIND[0], S['way'] * WIND[1], 0.0, 0.0))
def factors(): return S['now'] or LOOK['fair']          # sky_r1 multiplies its sun, sky and exposure with these
def _apply(w, A, q, bias):
    if A['mid']: A['mid'].set_scalar_parameter_value('Cloud_GlobalCoverage', q['cover']); A['mid'].set_scalar_parameter_value('StormClouds', q['storm'])
    if A['fog']: A['fog'].get_component_by_class(unreal.ExponentialHeightFogComponent).set_fog_density(A['fog0'] * q['fog'])
    if A['sun']: A['sun'].light_component.set_editor_property('light_source_angle', q['disc'])
    if A['mpc']: unreal.MaterialLibrary.set_scalar_parameter_value(w, A['mpc'], 'Wet', max(q['wet'], DAMP)); unreal.MaterialLibrary.set_scalar_parameter_value(w, A['mpc'], 'Spare', 1.7 / 2.0 ** bias)
def go(kind):
    """for tests: as if R had been pressed until this kind of weather comes"""
    S['i'] = (KINDS.index(kind) - 1) % len(KINDS); S['press'] = True
def tick(w, pc, p, dt, pressed=False, bias=.35):
    """called in every frame; returns True while the weather is changing (the sky script then sets its lights again)"""
    if S['world'] != w.get_path_name() or S['a'] is None: S.update(world=w.get_path_name(), i=0, a=_find(w), now=dict(LOOK['fair']), t=1.0, goal=None, fresh=True)
    A = S['a']
    if S.pop('fresh', False) and A['mpc']: unreal.MaterialLibrary.set_scalar_parameter_value(w, A['mpc'], 'Wet', DAMP)
    if A['mid']: _drift(A, S['now'] or LOOK['fair'], dt)
    if pressed or S.pop('press', False): S['i'] = (S['i'] + 1) % len(KINDS); S['frm'] = {**LOOK['fair'], **S['now']}; S['goal'] = LOOK[KINDS[S['i']]]; S['t'] = 0.0; unreal.SystemLibrary.print_string(w, KINDS[S['i']], True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 4.0, 'walkweather')
    moving = S['t'] < 1.0
    if moving: S['t'] = min(1.0, S['t'] + dt / 4.0); k = S['t'] * S['t'] * (3 - 2 * S['t']); S['now'] = {n: S['frm'][n] + (S['goal'][n] - S['frm'][n]) * k for n in S['goal']}; _apply(w, A, S['now'], bias)
    if A['rain']:
        S['chk'] += dt; a = p.get_actor_location()
        if S['chk'] > .25: S['chk'] = 0.0; h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(a.x, a.y, a.z + 30.0), unreal.Vector(a.x, a.y, a.z + 4000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True); S['under'] = 1.0 if h or S.get('inside') else 0.0; A['mpc'] and S['now']['wet'] > 0 and unreal.MaterialLibrary.set_scalar_parameter_value(w, A['mpc'], 'Spare', 1.7 / 2.0 ** bias)
        show = S['now']['wet'] > .5 and not S['under']; A['rain'].set_actor_hidden_in_game(not show)
        if show: A['rain'].set_actor_location(unreal.Vector(a.x, a.y, a.z + 520.0), False, True)
    return moving
