"""Garth Hill College's covered street (and later its other rooms), version two: pictures, materials, meshes, parts and lamps as a set of its own beside the town set.     Claude, 26 December 2026, for Project Bracknell.
In my hidden editor with the newest map open:   import garth_r3 as g; g.run()    g.state()        new files only, in HOME; in the map the actors 'T4_GI_...' and the volume 'T4_GI kit'; version one's inside (T4_SM_GarthInside, its lamps, its rows) leaves this map
Files: Data/Incoming/Claude_2026-12-24/garth_inside_v2 (next/garth_in2/out/street2 of the cloud: every wall and deck a mesh of its own, for Lumen): drawn by hand from photos and plans that were only looked at; no names, no crest."""
import csv, importlib, json, math, os, re, time, unreal
import round3 as r3
m = r3.m; t = importlib.import_module('import_town_into_unreal_2026-12-25_r10')
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(os.path.dirname(HERE), 'garth_inside_v2b'); HOME = '/Game/Bracknell_v3/Landmarks/Garth_inside_v2b_20261226'; LAB = 'T4_GI_'; FOLD = 'Town v4/Garth Hill inside'
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
GLOW = dict(gi_panel=1.3, gi_panel_sq=1.3, gi_bulb=4.0, gi_exit=.9, gi_exit_white=1.4, gi_segment=1.2)          # as bright on the screen as this many sheets of sunlit white paper, whatever the eye has got used to
PAPER = 1.0          # what one such sheet is worth on the screen (before the film curve)
LUM = 2.4          # all lamps together a little up or down (first look, 07:26: too dark beside daylight)
WHITER = 1.50          # the picture is balanced for daylight, but eyes indoors take the lamps for white: 3,600 K is shown as 5,400 K
FAR = 16000.0


def J(): return json.load(open(os.path.join(SRC, 'garth_inside.json'), encoding='utf-8'))
def tex(name, kind):
    """one picture; kind: color, linear, normal"""
    n = os.path.splitext(name)[0]; p = HOME + '/Textures/' + n
    if not EAL.does_asset_exist(p):
        k = unreal.AssetImportTask()
        for a, b in dict(filename=os.path.join(SRC, 'textures', name), destination_path=HOME + '/Textures', destination_name=n, automated=True, save=False, replace_existing=False).items(): k.set_editor_property(a, b)
        AT.import_asset_tasks([k]); x = unreal.load_asset(p)
        if x is None: raise RuntimeError('picture not imported: ' + name)
        C = unreal.TextureCompressionSettings; t.setp(x, 'srgb', kind == 'color'); t.setp(x, 'compression_settings', C.TC_NORMALMAP if kind == 'normal' else C.TC_DEFAULT); t.setp(x, 'flip_green_channel', False); EAL.save_loaded_asset(x, only_if_is_dirty=False)
    return unreal.load_asset(p)
UVM = 'float2 q = float2(UV.x, 1.0 - UV.y); return float2(q.x / U, 1.0 - q.y / V);'          # the meshes' own places are metres with v upwards (Unreal turned them over on the way in): picture upright, its foot at 0
def parent(kind):
    """kind: plain, pic, mask, leaf, glass, glow; with '_two' behind it for things seen from both sides"""
    n_ = 'M_GI_' + kind; p = HOME + '/Materials/' + n_
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    M = AT.create_asset(n_, HOME + '/Materials', unreal.Material, unreal.MaterialFactoryNew()); n, s, v, w, cu, prop = t.node, t.scalar, t.vector, t.wire, t.custom, t.to_property; two = kind.endswith('_two'); k = kind.replace('_two', '')
    if two or k in ('leaf', 'mask', 'glass'): t.setp(M, 'two_sided', True)
    col = v(M, 'Colour', (.5, .5, .5), -1500, 0); rough = s(M, 'Roughness', .5, -700, 500); met = s(M, 'Metallic', 0., -700, 600); spe = s(M, 'Specular', .5, -700, 700); use = ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')
    if k in ('plain', 'pic', 'mask'):
        rnd = n(M, 'MaterialExpressionPerInstanceRandom', -1500, 250); wp = n(M, 'MaterialExpressionWorldPosition', -1500, 350); base = col
        if k != 'plain':
            uv = n(M, 'MaterialExpressionTextureCoordinate', -2300, 0); su, sv = s(M, 'SizeU', 1., -2300, 120), s(M, 'SizeV', 1., -2300, 220); u = cu(M, UVM, 'CMOT_FLOAT2', ['UV', 'U', 'V'], -2050, 50, 'metres to picture'); w(uv, u, 'UV'); w(su, u, 'U'); w(sv, u, 'V')
            c = t.texture_param(M, 'Picture', tex('T_GI_board_white_Color.png', 'color'), 'SAMPLERTYPE_COLOR', -1800, 0); r = t.texture_param(M, 'RoughPicture', tex('T_GI_Paint_Rough.png', 'linear'), 'SAMPLERTYPE_LINEAR_COLOR', -1800, 500); q = t.texture_param(M, 'Relief', tex('T_GI_Flat_Normal.png', 'normal'), 'SAMPLERTYPE_NORMAL', -1800, 250)
            for e in (c, r, q): w(u, e, 'UVs')
            wo, wz = v(M, 'WearPlace', (0., 0., 0.), -2300, 700), s(M, 'WearOn', 0., -1500, 700); ws = v(M, 'WearSize', (58., 36., 0.), -2300, 850); wu = cu(M, 'float2 q = float2(UV.x, 1.0 - UV.y); float2 a = (q - O.xy) / S.xy; return float2(a.x, 1.0 - a.y);', 'CMOT_FLOAT2', ['UV', 'O', 'S'], -2050, 750, 'one picture over the whole hall')
            w(uv, wu, 'UV'); w(wo, wu, 'O', 'RGB'); w(ws, wu, 'S', 'RGB'); wt = t.texture_param(M, 'Wear', tex('T_GI_FloorWear_Macro.png', 'linear'), 'SAMPLERTYPE_LINEAR_COLOR', -1800, 750); w(wu, wt, 'UVs')
            base = cu(M, 'return P * lerp(1.0, 2.0 * W, saturate(On));', 'CMOT_FLOAT3', ['P', 'W', 'On'], -1300, 0, 'worn where people walk'); w(c, base, 'P', 'RGB'); w(wt, base, 'W', 'R'); w(wz, base, 'On'); ro, rs = s(M, 'RoughOn', 0., -1500, 850), None
            rr = cu(M, 'return lerp(R, saturate(T), saturate(On));', 'CMOT_FLOAT1', ['R', 'T', 'On'], -500, 500, 'roughness'); w(rough, rr, 'R'); w(r, rr, 'T', 'R'); w(ro, rr, 'On'); prop(rr, 'MP_ROUGHNESS'); prop(q, 'MP_NORMAL', 'RGB')
            if k == 'mask':
                t.setp(M, 'blend_mode', t.enum('BlendMode', 'BLEND_MASKED')); mk = t.texture_param(M, 'Holes', tex('T_GI_Perf_Mask.png', 'linear'), 'SAMPLERTYPE_LINEAR_COLOR', -1800, 1000); w(u, mk, 'UVs'); prop(mk, 'MP_OPACITY_MASK', 'R')
        else: prop(rough, 'MP_ROUGHNESS')
        out = cu(M, 'return C * (0.975 + 0.05 * R) * (1.0 + 0.02 * sin(WP.x * 0.011 + 1.7 * sin(WP.y * 0.013)) * sin(WP.y * 0.017 + WP.z * 0.021));', 'CMOT_FLOAT3', ['C', 'R', 'WP'], -900, 0, 'no two pieces quite alike'); w(base, out, 'C', 'RGB' if base is col else ''); w(rnd, out, 'R'); w(wp, out, 'WP')
        prop(out, 'MP_BASE_COLOR'); prop(met, 'MP_METALLIC'); prop(spe, 'MP_SPECULAR')
    elif k == 'leaf':
        t.setp(M, 'shading_model', t.enum('MaterialShadingModel', 'MSM_TWO_SIDED_FOLIAGE')); c2 = v(M, 'Colour2', (.1, .2, .04), -1500, 150); wp = n(M, 'MaterialExpressionWorldPosition', -1500, 350)
        out = cu(M, 'float n = 0.5 + 0.5 * sin(WP.x * 0.31 + 1.7 * sin(WP.z * 0.23)) * sin(WP.y * 0.29 + WP.z * 0.37); return lerp(A, B, n);', 'CMOT_FLOAT3', ['A', 'B', 'WP'], -900, 0, 'leaf by leaf'); w(col, out, 'A', 'RGB'); w(c2, out, 'B', 'RGB'); w(wp, out, 'WP')
        sub = cu(M, 'return C * float3(0.55, 0.62, 0.25);', 'CMOT_FLOAT3', ['C'], -500, 250, 'light through the leaf'); w(out, sub, 'C'); prop(out, 'MP_BASE_COLOR'); prop(sub, 'MP_SUBSURFACE_COLOR'); prop(rough, 'MP_ROUGHNESS'); prop(spe, 'MP_SPECULAR')
    elif k == 'glass':
        t.setp(M, 'blend_mode', t.enum('BlendMode', 'BLEND_TRANSLUCENT')); t.setp(M, 'translucency_lighting_mode', t.enum('TranslucencyLightingMode', 'TLM_SURFACE_PER_PIXEL_LIGHTING', 'TLM_SURFACE')); t.setp(M, 'screen_space_reflections', True)
        lo, hi = s(M, 'Clear', .07, -1500, 300), s(M, 'Edge', .85, -1500, 400); fr = n(M, 'MaterialExpressionFresnel', -1500, 500, exponent=4.5, base_reflect_fraction=.04); mix = n(M, 'MaterialExpressionLinearInterpolate', -900, 350); w(lo, mix, 'A'); w(hi, mix, 'B'); w(fr, mix, 'Alpha')
        prop(col, 'MP_BASE_COLOR', 'RGB'); prop(rough, 'MP_ROUGHNESS'); prop(spe, 'MP_SPECULAR'); prop(mix, 'MP_OPACITY'); use = ('MATUSAGE_INSTANCED_STATIC_MESHES',)
    elif k == 'glow':
        uv = n(M, 'MaterialExpressionTextureCoordinate', -2300, 0); su, sv = s(M, 'SizeU', 1., -2300, 120), s(M, 'SizeV', 1., -2300, 220); u = cu(M, UVM, 'CMOT_FLOAT2', ['UV', 'U', 'V'], -2050, 50, 'metres to picture'); w(uv, u, 'UV'); w(su, u, 'U'); w(sv, u, 'V')
        c = t.texture_param(M, 'Picture', tex('T_GI_LampPanel_Glow.png', 'color'), 'SAMPLERTYPE_COLOR', -1800, 0); w(u, c, 'UVs'); on, gl = s(M, 'PictureOn', 0., -1500, 300), s(M, 'Glow', 1., -1500, 400); e = cu(M, 'return C * lerp(float3(1.0, 1.0, 1.0), P, On) * G;', 'CMOT_FLOAT3', ['C', 'P', 'On', 'G'], -1100, 100, 'what shines')
        w(col, e, 'C', 'RGB'); w(c, e, 'P', 'RGB'); w(on, e, 'On'); w(gl, e, 'G'); X = getattr(unreal, 'MaterialExpressionEyeAdaptationInverse', None)
        if X is not None:
            i = n(M, 'MaterialExpressionEyeAdaptationInverse', -800, 100); names = [str(q) for q in MEL.get_material_expression_input_names(i)]; w(e, i, names[0]); one = n(M, 'MaterialExpressionConstant', -1000, 300, r=1.0); w(one, i, names[1]) if len(names) > 1 else None; prop(i, 'MP_EMISSIVE_COLOR')
        else: m.say('garth: no node for the eye: lamps glow by the day value'); prop(e, 'MP_EMISSIVE_COLOR')
        b = cu(M, 'return C * 0.4;', 'CMOT_FLOAT3', ['C'], -800, -100, 'cover'); w(col, b, 'C', 'RGB'); prop(b, 'MP_BASE_COLOR'); prop(rough, 'MP_ROUGHNESS')
    t.finish_material(M, p, use); return M


def instances():
    D = J(); out = {}; W = D.get('floor_wear') or {}
    for name, q in sorted(D['materials'].items()):
        p = HOME + '/Materials/MI_' + name
        if EAL.does_asset_exist(p): out[name] = unreal.load_asset(p); continue
        k = {'plain': 'plain', 'picture': 'mask' if q.get('masked') else 'pic', 'glass': 'glass', 'glow': 'glow', 'leaf': 'leaf'}.get(q['kind'], 'plain'); par = parent(k + ('_two' if q.get('two_sided') and k in ('plain', 'pic') else ''))
        i = AT.create_asset('MI_' + name, HOME + '/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, par); c = q.get('colour') or [1, 1, 1]; num = lambda a, b: MEL.set_material_instance_scalar_parameter_value(i, a, float(b)); vec = lambda a, b: MEL.set_material_instance_vector_parameter_value(i, a, unreal.LinearColor(b[0], b[1], b[2], 1.0)); pic = lambda a, f, kd: MEL.set_material_instance_texture_parameter_value(i, a, tex(f, kd))
        if k == 'glass': g = q['tint']; vec('Colour', [.030 * g[0] ** 3, .034 * g[1] ** 2, .032 * g[2] ** 2]); num('Roughness', q['roughness']); num('Specular', 1.0); num('Clear', .07 if q['roughness'] < .1 else .22)
        elif k == 'leaf': vec('Colour', q['colour_1']); vec('Colour2', q['colour_2']); num('Roughness', q['roughness'])
        else:
            vec('Colour', c); num('Roughness', q.get('roughness', .5)); T = q.get('textures') or {}
            if k == 'glow':
                num('Glow', GLOW.get(name, 1.0) * PAPER); num('Roughness', .4)
                if T.get('glow'): pic('Picture', T['glow'], 'color'); num('PictureOn', 1.0); num('SizeU', q['size_m'][0]); num('SizeV', q['size_m'][1])
            else: num('Metallic', q.get('metallic', 0)); num('Specular', q.get('specular', .5))
            if k in ('pic', 'mask'):
                pic('Picture', T['color'], 'color'); num('SizeU', q['size_m'][0]); num('SizeV', q['size_m'][1])
                if T.get('normal'): pic('Relief', T['normal'], 'normal')
                if T.get('rough_map'): pic('RoughPicture', T['rough_map'], 'linear'); num('RoughOn', 1.0)
                if T.get('mask'): pic('Holes', T['mask'], 'linear')
                if name in (W.get('materials') or ()): num('WearOn', 1.0); vec('WearPlace', list(W['origin_uv_m']) + [0.]); vec('WearSize', list(W['size_m']) + [0.])
        MEL.update_material_instance(i); EAL.save_asset(p, only_if_is_dirty=False); out[name] = i
    return out


def bring():
    for f in (HOME, HOME + '/Materials', HOME + '/Textures', HOME + '/Meshes', HOME + '/Kit'):
        if not EAL.does_directory_exist(f): EAL.make_directory(f)
    D = J(); M = D['materials']; I = instances(); yield
    ui = t.fbx_options(combine=True); n = 0; odd = []; P = dict(D['parts'])
    if D.get('courts'): P['SM_GarthCourts'] = D['courts']
    P.update(D['kit'])
    for name, q in sorted(P.items()):
        p = HOME + '/Meshes/' + name
        if EAL.does_asset_exist(p): continue
        sm = unreal.load_asset(t.import_fbx(os.path.join(SRC, *q['file'].split('/')), HOME + '/Meshes', name, ui)[0]); L = []; kinds = set()
        for k in sm.get_editor_property('static_materials'):
            k = k.copy(); s = str(k.get_editor_property('material_slot_name')).split('.')[0]
            if s in I: k.set_editor_property('material_interface', I[s]); kinds.add(M[s]['kind'])
            else: odd.append('%s: no material %s' % (name, s))
            L.append(k)
        sm.set_editor_property('static_materials', L); clear = 'glass' in kinds or bool(q.get('glass')); t.set_nanite(sm, not clear, t.enum('NaniteShapePreservation', 'PRESERVE_AREA') if 'palm' in name or 'hedge' in name else None, True, 6); b = sm.get_editor_property('body_setup')
        if (name in D['parts'] or q is D.get('courts')) and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        k = t.triangles(sm); n += 1
        if abs(k - q['triangles']) > .02 * q['triangles'] + 2: odd.append('%s: %d triangles, %d in the file' % (name, k, q['triangles']))
        EAL.save_asset(p, only_if_is_dirty=False)
        if n % 8 == 0: yield
    m.say('garth inside: %d materials, %d meshes new of %d; odd: %s' % (len(I), n, len(P), odd[:8]))


def _all(): d = unreal.WorldPartitionBlueprintLibrary.get_actor_descs(); return d[1] if isinstance(d, tuple) else d
def out_with_the_old():
    """version one's inside: its mesh and its lamps leave this map (its rows sit in the town's own volume and go with the next town set)"""
    e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); W = re.compile(r'T4_SM_GarthInside|T4_Lamp_garth_|T4_GI[_ ]'); g = [d.guid for d in _all() if W.match(str(d.label))]; unreal.WorldPartitionBlueprintLibrary.load_actors(g) if g else None; yield
    n = 0
    for a in list(e.get_all_level_actors()):
        if W.match(a.get_actor_label()): e.destroy_actor(a); n += 1
        if n % 30 == 29: yield
    m.say('garth inside: %d older things taken out of this map' % n); m.save_some(); yield
def volume(rows):
    """all the parts as one volume with a graph of its own (as the town's windows and doors)"""
    P = {}
    for r in rows: P.setdefault(r['part'], []).append(r)
    name = 'G_GI_kit_' + time.strftime('%H%M%S'); g = HOME + '/Kit'; graph = AT.create_asset(name, g, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); f = lambda r, k: float(r[k])
    for part in sorted(P):
        Q = []
        for i, r in enumerate(P[part]):
            p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(f(r, 'x_ue_cm'), f(r, 'y_ue_cm'), f(r, 'z_ue_cm')), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=f(r, 'yaw_deg')), scale=unreal.Vector(f(r, 'scale_x'), f(r, 'scale_y'), f(r, 'scale_z')))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1)
            p.set_editor_property('bounds_min', unreal.Vector(-50.0, -50.0, 0.0)); p.set_editor_property('bounds_max', unreal.Vector(50.0, 50.0, 100.0)); Q.append(p)
        r1 = graph.add_node_of_type(unreal.PCGCreatePointsSettings); ncp, scp = (r1[0], r1[1]) if isinstance(r1, tuple) else (r1, r1.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r2 = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); nsp, ssp = (r2[0], r2[1]) if isinstance(r2, tuple) else (r2, r2.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); sm = unreal.load_asset(HOME + '/Meshes/' + part)
        if sm is None: raise RuntimeError('not imported: ' + part)
        d.set_editor_property('static_mesh', sm); small = max(sm.get_bounds().box_extent.to_tuple()) < 12.0
        for k, v in (('instance_start_cull_distance', int(FAR * (.18 if small else .8))), ('instance_end_cull_distance', int(FAR * (.25 if small else 1.0))), ('affect_dynamic_indirect_lighting', not small), ('affect_distance_field_lighting', not small), ('cast_shadow', True)): t.setp(d, k, v)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(ncp, 'Out', nsp, 'In'); graph.add_edge(nsp, 'Out', outn, 'Out')
    EAL.save_asset(g + '/' + name, only_if_is_dirty=False); X, Y, Z = ([f(r, k) for r in rows] for k in ('x_ue_cm', 'y_ue_cm', 'z_ue_cm')); x0, x1, y0, y1 = min(X) - 300, max(X) + 300, min(Y) - 300, max(Y) + 300
    vol = m.eas().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label('T4_GI kit'); vol.set_folder_path(FOLD); m.setp(vol, 'is_spatially_loaded', True); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d(); vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * 1500.0 / max(ext.z, 1e-3)))
    c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); m.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); return vol
def put():
    m.in_new(); D = J(); there = {str(d.label) for d in _all()} | {a.get_actor_label() for a in m.eas().get_all_level_actors()}
    for name, q in sorted(D['parts'].items()) + ([('SM_GarthCourts', D['courts'])] if D.get('courts') else []):
        if LAB + name in there: continue
        a = m.stand(unreal.load_asset(HOME + '/Meshes/' + name), LAB + name, FOLD, q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm']); a.static_mesh_component.set_collision_profile_name('BlockAll')
        if q.get('glass'): a.static_mesh_component.set_cast_shadow(False)
    yield
    if 'T4_GI kit' not in there:
        R = list(csv.DictReader(open(os.path.join(SRC, *D['kit_file'].split('/')), encoding='utf-8'))); v = volume(R); yield
        for _ in m.settle([v], [len(R)]): yield
        m.say('garth inside: %d parts stand' % m.counted(v))
    n = 0
    for r in csv.DictReader(open(os.path.join(SRC, *D['lights'].split('/')), encoding='utf-8')):
        l = LAB + 'lamp_' + r['name']
        if l in there: continue
        down = r['kind'] == 'down'; a = m.eas().spawn_actor_from_class(unreal.RectLight if down else unreal.PointLight, unreal.Vector(float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm'])), unreal.Rotator(roll=0.0, pitch=-90.0 if down else 0.0, yaw=float(r['yaw_deg']) if down else 0.0)); a.set_actor_label(l); a.set_folder_path(FOLD + '/Lamps'); m.setp(a, 'is_spatially_loaded', True); c = a.get_component_by_class(unreal.LocalLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE); m.setp(c, 'intensity_units', unreal.LightUnits.LUMENS); c.set_intensity(float(r['lumens']) * t.LAMPS * LUM); m.setp(c, 'use_temperature', True); m.setp(c, 'temperature', min(6500.0, float(r['kelvin']) * WHITER)); m.setp(c, 'attenuation_radius', float(r['radius_cm'])); m.setp(c, 'cast_shadows', '_key_' in r['name'] or (down and float(r['z_ue_cm']) < 7002.0))          # the bells, and the box lamps under the first floor: shadows under tables and lockers
        if down: m.setp(c, 'source_width', float(r['depth_cm'])); m.setp(c, 'source_height', float(r['width_cm'])); m.setp(c, 'barn_door_angle', 88.0)          # a lamp's width runs along its own y: the long side lies along the yaw
        else: m.setp(c, 'source_radius', float(r['source_cm']))
        m.setp(c, 'max_draw_distance', 9000.0); m.setp(c, 'max_distance_fade_range', 1500.0); n += 1
    m.say('garth inside: %d lamps' % n); w = m.save_some(); m.say('garth inside: files saved %d; still unsaved %d' % (w, len(m.dirty()))); yield


m.STEPS.update(gi_bring=bring, gi_out=out_with_the_old, gi_put=put)          # as steps of the map builder: it hands back to Unreal between two bits of work, or the parts would never be made (26 Dec, 07:16)
def run(only=('gi_bring', 'gi_out', 'gi_put')): m.go('garth_inside', only=only)
state = m.state
