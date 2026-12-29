"""True insides for the train and the buses one rides in, and the new outside of the trains: materials, pictures and meshes into the project, and the hidden sets into the map.     Claude (helper ride_inside), 26 December 2026, for Project Bracknell.
In my hidden editor with the newest map open:   import ride_inside_import_r1 as R; R.run()   R.state()          only some sets:  R.run(['train701'])          new files only, in HOME; actors 'T4 ride ...' in the new map only
A set that has been mended since:   R.run(['train701'], again=True)   or only some of its meshes   again=['SM_In_train701', 'SM_In_train701_glass']      they come in beside the old ones (folder ..._r2, _r3) and the waiting sets in the map take the newest; for the outside of trains call train_look_r1.use('today') afterwards
Files: Data/Incoming/Claude_2026-12-24/ride_inside (common/materials.json + textures, <set>/parts.json + fbx).  Own shapes and own pictures after photos that were only looked at; no logos, no operator's names, no copied seat patterns.
The train (first version, 07:25) has run in Unreal, map v4.3; the buses and again= are rehearsed on the stand-in only."""
import importlib, json, os, unreal
try: import round3 as r3; m = r3.m
except ImportError: r3 = m = None          # on the stand-in
t = importlib.import_module('import_town_into_unreal_2026-12-25_r10')
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(os.path.dirname(HERE), 'ride_inside'); HOME = '/Game/Bracknell_v3/Vehicles/Ride_20261226'; LAB = 'T4 ride '; FOLD = 'Town v4/Riding'; LAMPS = 8
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
WHITE = 3.2          # sunlit white paper at exposure 0 (as in winter_r1): everything that glows is a share of this, ride_r2 keeps it right as the eye opens
START = dict(Lamp=.30 * WHITE * 2.0 ** -.35, Day=1.5 * WHITE * 2.0 ** -.35, White=WHITE * 2.0 ** -.35, Page=2.0, Stop=0.0, StopPage=0.0)          # noon; ride_r2 sets them while playing
def _say(s): m.say(s) if m else print(s)
def sets(): return sorted(d for d in os.listdir(SRC) if os.path.isfile(os.path.join(SRC, d, 'parts.json')))
def table(): return json.load(open(os.path.join(SRC, 'common', 'materials.json'), encoding='utf-8'))


# ------------------------------------------------------------------ pictures and materials
def pictures():
    F = HOME + '/Textures'; J = table()['materials']; need = sorted({q[k] for q in J.values() for k in ('pic', 'normal') if k in q}); out = {}; todo = [n for n in need if not EAL.does_asset_exist(F + '/' + n)]; L = []
    for n in todo: k = unreal.AssetImportTask(); k.filename = os.path.normpath(os.path.join(SRC, 'common', 'textures', n + '.png')); k.destination_path = F; k.destination_name = n; k.automated = True; k.save = False; k.replace_existing = False; L.append(k)
    if L: AT.import_asset_tasks(L)
    for n in need:
        x = unreal.load_asset(F + '/' + n)
        if x is None: raise RuntimeError('ride_inside: this picture did not come in: ' + n)
        if n in todo:
            t.setp(x, 'srgb', not n.endswith('_Normal'))
            if n.endswith('_Normal'): t.setp(x, 'compression_settings', t.enum('TextureCompressionSettings', 'TC_NORMALMAP')); t.setp(x, 'flip_green_channel', False)          # green down, as Unreal expects
            EAL.save_asset(F + '/' + n, only_if_is_dirty=False)
        out[n] = x
    return out


def collection():
    p = HOME + '/MPC_Ride'
    if not EAL.does_asset_exist(p):
        c = AT.create_asset('MPC_Ride', HOME, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); L = []
        for n, v in START.items(): q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', v); L.append(q)
        c.set_editor_property('scalar_parameters', L); q = unreal.CollectionVectorParameter(); q.set_editor_property('parameter_name', 'Tint'); q.set_editor_property('default_value', unreal.LinearColor(1.0, 1.0, 1.0, 1.0)); c.set_editor_property('vector_parameters', [q]); EAL.save_asset(p, only_if_is_dirty=False)
    return unreal.load_asset(p)
def _coll(M, C, name, x, y): return t.node(M, 'MaterialExpressionCollectionParameter', x, y, collection=C, parameter_name=name)
def _new(name):
    p = HOME + '/Materials/' + name
    return (p, None) if EAL.does_asset_exist(p) else (p, AT.create_asset(name, HOME + '/Materials', unreal.Material, unreal.MaterialFactoryNew()))
def solid(T, kind):
    """what does not shine.  Its colour: a parameter, or kept in the corners (square root), or a picture.  The second UV channel holds what the lamps (u) and the open sky (v) give each corner, worked out beforehand by a small ray tracer:
    moving things get poor bounced light in Unreal, so the material brings its own.  Things outside (Inside 0) take Unreal's light and use u for the dirt, v for how much sky they see"""
    p, M = _new('M_Ride_' + kind)
    if M is None: return unreal.load_asset(p)
    C = collection(); n, s, w = t.node, t.scalar, t.wire; col = t.vector(M, 'Colour', (.5, .5, .5), -1500, 0); u1 = n(M, 'MaterialExpressionTextureCoordinate', -1500, 700, coordinate_index=1); u0 = n(M, 'MaterialExpressionTextureCoordinate', -1500, 600, coordinate_index=0)
    ins = s(M, 'Inside', 1., -1500, 800); rough = s(M, 'Roughness', .6, -400, 420); met = s(M, 'Metallic', 0., -400, 520); spe = s(M, 'Specular', .3, -400, 620); own = s(M, 'Own', .02, -1500, 900); dirt = s(M, 'Dirt', 0., -1500, 1000); dyn = s(M, 'Real', .55, -1500, 1100)
    if kind == 'Corners':
        vc = n(M, 'MaterialExpressionVertexColor', -1500, 180); base = t.custom(M, 'return V.rgb * V.rgb * C * 2.0;', 'CMOT_FLOAT3', ['V', 'C'], -1200, 0, 'colour from the corners'); w(vc, base, 'V', ''); w(col, base, 'C', 'RGB')
    elif kind.startswith('Picture'):
        tx = t.texture_param(M, 'Picture', T['T_RI_fabric_Color'], 'SAMPLERTYPE_COLOR', -1500, 180); base = t.custom(M, 'return V.rgb * C * 2.0;', 'CMOT_FLOAT3', ['V', 'C'], -1200, 0, 'the picture'); w(tx, base, 'V', 'RGB'); w(col, base, 'C', 'RGB')
        if kind == 'Picture': nt = t.texture_param(M, 'Normal', T['T_RI_fabric_Normal'], 'SAMPLERTYPE_NORMAL', -1500, 400); b = s(M, 'Bump', 1., -1200, 520); nn = t.custom(M, 'return normalize(float3(N.xy * B, N.z));', 'CMOT_FLOAT3', ['N', 'B'], -900, 420, 'weave and grain'); w(nt, nn, 'N', 'RGB'); w(b, nn, 'B'); t.to_property(nn, 'MP_NORMAL')
    else: base = t.custom(M, 'return C * 2.0;', 'CMOT_FLOAT3', ['C'], -1200, 0, 'one colour'); w(col, base, 'C', 'RGB')
    c2 = t.custom(M, 'float n = 0.5 + 0.25 * (sin(6.28318 * 2.0 * U.x + 1.7 * sin(6.28318 * U.y)) + sin(6.28318 * 5.0 * U.y + 2.1 * sin(6.28318 * 3.0 * U.x))); return lerp(C, float3(0.150, 0.128, 0.100), saturate(L.x * D * (0.5 + n)) * (1.0 - I));', 'CMOT_FLOAT3', ['C', 'U', 'L', 'D', 'I'], -900, 0, 'rail dirt, only outside')
    for a, pin in ((base, 'C'), (u0, 'U'), (u1, 'L'), (dirt, 'D'), (ins, 'I')): w(a, c2, pin)
    bc = t.custom(M, 'return C * lerp(1.0, K, I);', 'CMOT_FLOAT3', ['C', 'K', 'I'], -600, 0, 'inside the coach a part of the light is the baked one'); [w(a, bc, q) for a, q in ((c2, 'C'), (dyn, 'K'), (ins, 'I'))]
    lamp, day, tint = _coll(M, C, 'Lamp', -1500, 1200), _coll(M, C, 'Day', -1500, 1300), _coll(M, C, 'Tint', -1500, 1400)
    em = t.custom(M, 'return C * (I * (1.0 - 0.45 * M) * (float3(1.0, 0.965, 0.90) * (L.x * A) + T.rgb * (L.y * B)) + O * I * B);', 'CMOT_FLOAT3', ['C', 'I', 'L', 'A', 'B', 'T', 'O', 'M'], -600, 700, 'lamplight and daylight on every corner')
    for a, pin in ((c2, 'C'), (ins, 'I'), (u1, 'L'), (lamp, 'A'), (day, 'B'), (tint, 'T'), (own, 'O'), (met, 'M')): w(a, em, pin)
    ao = t.custom(M, 'return lerp(saturate(L.y * 1.9), 0.25, I);', 'CMOT_FLOAT1', ['L', 'I'], -600, 1000, 'how much of the sky it sees'); w(u1, ao, 'L'); w(ins, ao, 'I')
    for e, q in ((bc, 'MP_BASE_COLOR'), (rough, 'MP_ROUGHNESS'), (met, 'MP_METALLIC'), (spe, 'MP_SPECULAR'), (em, 'MP_EMISSIVE_COLOR'), (ao, 'MP_AMBIENT_OCCLUSION')): t.to_property(e, q)
    t.finish_material(M, p, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')); return M
PAGE = 'float p = floor(P + 0.5); float r = floor(p / N); return float2((p - r * N + U.x) / N, (r + U.y) / R);'
def shining(T, kind):
    """Glow: lamps and light strips.  Screen: pages on one picture, the page is told by ride_r2.  Led: the page follows from the way the coach looks (no script needed)"""
    p, M = _new('M_Ride_' + kind)
    if M is None: return unreal.load_asset(p)
    C = collection(); n, s, w = t.node, t.scalar, t.wire; col = t.vector(M, 'Colour', (1., 1., 1.), -1100, 0); glow = s(M, 'Glow', 1., -1100, 300); white = _coll(M, C, 'White', -1100, 400); rough = s(M, 'Roughness', .35, -400, 420); src = None
    if kind != 'Glow':
        u0 = n(M, 'MaterialExpressionTextureCoordinate', -1500, 600, coordinate_index=0); nc = s(M, 'Columns', 1., -1500, 700); nr = s(M, 'Rows', 1., -1500, 800)
        if kind == 'Screen': page = _coll(M, C, 'Page', -1500, 900)
        elif kind == 'Still': page = n(M, 'MaterialExpressionConstant', -1500, 900, r=0.0)
        elif kind == 'Stops': page = _coll(M, C, 'StopPage', -1500, 900)
        elif kind == 'Bell': page = _coll(M, C, 'Stop', -1500, 900)
        else:
            x = n(M, 'MaterialExpressionConstant3Vector', -2100, 900, constant=unreal.LinearColor(1.0, 0.0, 0.0, 1.0)); f = n(M, 'MaterialExpressionTransform', -1900, 900); t.setp(f, 'transform_source_type', t.enum('MaterialVectorCoordTransformSource', 'TRANSFORMSOURCE_LOCAL')); t.setp(f, 'transform_type', t.enum('MaterialVectorCoordTransform', 'TRANSFORM_WORLD')); w(x, f, 'Input' if 'Input' in [str(q) for q in MEL.get_material_expression_input_names(f)] else [str(q) for q in MEL.get_material_expression_input_names(f)][0])
            ax = t.vector(M, 'Axis', (1., 0., 0.), -1900, 1100); a = s(M, 'PageAhead', 0., -1900, 1250); b = s(M, 'PageBack', 1., -1900, 1350); page = t.custom(M, 'return dot(F.xy, X.xy) >= 0.0 ? A : B;', 'CMOT_FLOAT1', ['F', 'X', 'A', 'B'], -1700, 1000, 'which way does it look?'); w(f, page, 'F'); w(ax, page, 'X', 'RGB'); w(a, page, 'A'); w(b, page, 'B')
        uv = t.custom(M, PAGE, 'CMOT_FLOAT2', ['P', 'N', 'R', 'U'], -1250, 700, 'the page'); [w(a, uv, q) for a, q in ((page, 'P'), (nc, 'N'), (nr, 'R'), (u0, 'U'))]; tx = t.texture_param(M, 'Picture', T['T_RI_led_Color' if kind == 'Led' else 'T_RI_scr_big_Color'], 'SAMPLERTYPE_COLOR', -1000, 600); w(uv, tx, [str(q) for q in MEL.get_material_expression_input_names(tx)][0]); src = tx
    em = t.custom(M, 'return C%s * (G * W);' % (' * V' if src else ''), 'CMOT_FLOAT3', ['C', 'G', 'W'] + (['V'] if src else []), -700, 200, 'as bright to the eye by day and by night'); w(col, em, 'C', 'RGB'); w(glow, em, 'G'); w(white, em, 'W'); src and w(src, em, 'V', 'RGB')
    k = n(M, 'MaterialExpressionConstant3Vector', -700, 0, constant=unreal.LinearColor(.02, .02, .02, 1.0)); t.to_property(k, 'MP_BASE_COLOR'); t.to_property(rough, 'MP_ROUGHNESS'); t.to_property(em, 'MP_EMISSIVE_COLOR'); t.finish_material(M, p, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')); return M
def glass():
    """clear straight on, a mirror at a flat angle; seen from both sides"""
    p, M = _new('M_Ride_Glass')
    if M is None: return unreal.load_asset(p)
    t.setp(M, 'blend_mode', t.enum('BlendMode', 'BLEND_TRANSLUCENT')); t.setp(M, 'translucency_lighting_mode', t.enum('TranslucencyLightingMode', 'TLM_SURFACE_PER_PIXEL_LIGHTING', 'TLM_SURFACE')); t.setp(M, 'screen_space_reflections', True); t.setp(M, 'two_sided', True)
    n, s, w = t.node, t.scalar, t.wire; col = t.vector(M, 'Colour', (.012, .016, .016), -700, 0); rough = s(M, 'Roughness', .04, -700, 200); spe = s(M, 'Specular', 1., -700, 300); lo = s(M, 'Clear', .2, -900, 400); hi = s(M, 'Edge', .85, -900, 500); fr = n(M, 'MaterialExpressionFresnel', -900, 600, exponent=4.0, base_reflect_fraction=.04); mix = n(M, 'MaterialExpressionLinearInterpolate', -600, 500); w(lo, mix, 'A'); w(hi, mix, 'B'); w(fr, mix, 'Alpha')
    t.to_property(col, 'MP_BASE_COLOR', 'RGB'); t.to_property(rough, 'MP_ROUGHNESS'); t.to_property(spe, 'MP_SPECULAR'); t.to_property(mix, 'MP_OPACITY'); t.finish_material(M, p, ('MATUSAGE_INSTANCED_STATIC_MESHES',)); return M
def nothing():
    """what the vehicle's own simple inside gets while one sits in the true one: a material with holes everywhere"""
    p, M = _new('M_Ride_None')
    if M is None: return unreal.load_asset(p)
    t.setp(M, 'blend_mode', t.enum('BlendMode', 'BLEND_MASKED')); k = t.node(M, 'MaterialExpressionConstant', -400, 0, r=0.0); t.to_property(k, 'MP_OPACITY_MASK'); t.finish_material(M, p, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')); return M
def _instance(name, par, vec=None, num=None, tex=None):
    p = HOME + '/Materials/' + name
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    i = AT.create_asset(name, HOME + '/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, par)
    for k, v in (vec or {}).items(): MEL.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(v[0], v[1], v[2] if len(v) > 2 else 0.0, 1.0))
    for k, v in (num or {}).items(): MEL.set_material_instance_scalar_parameter_value(i, k, float(v))
    for k, v in (tex or {}).items(): MEL.set_material_instance_texture_parameter_value(i, k, v)
    MEL.update_material_instance(i); EAL.save_asset(p, only_if_is_dirty=False); return i
def materials():
    """slot name -> material.  The paint (tz_...) has one set for every scheme: MI_Ride_<scheme>_<slot>"""
    J = table(); T = pictures(); out = {}; half = lambda c: [v * .5 for v in c]; nothing()
    for n, q in sorted(J['materials'].items()):
        k = q['kind']; base = dict(Roughness=q.get('rough', .6), Metallic=q.get('metal', 0.), Inside=q.get('inside', 1.), Specular=.25 if q.get('inside', 1.) else .5)
        if k == 'plain': out[n] = _instance('MI_Ride_' + n, solid(T, 'Plain'), dict(Colour=half(q['colour'])), base)
        elif k == 'corners': out[n] = _instance('MI_Ride_' + n, solid(T, 'Corners'), dict(Colour=[.5, .5, .5]), base)
        elif k == 'picture': out[n] = _instance('MI_Ride_' + n, solid(T, 'Picture' if 'normal' in q else 'PictureFlat'), dict(Colour=half(q['colour'])), dict(base, **({'Bump': q.get('bump', 1.)} if 'normal' in q else {})), dict(Picture=T[q['pic']], **({'Normal': T[q['normal']]} if 'normal' in q else {})))
        elif k == 'glow': out[n] = _instance('MI_Ride_' + n, shining(T, 'Glow'), dict(Colour=q['colour']), dict(Glow=q['glow']))
        elif k in ('screen', 'stops', 'bell', 'still'): out[n] = _instance('MI_Ride_' + n, shining(T, dict(screen='Screen', stops='Stops', bell='Bell', still='Still')[k]), dict(Colour=q.get('colour', [1., 1., 1.])), dict(Glow=q['glow'], Columns=q['columns'], Rows=q['rows']), dict(Picture=T[q['pic']]))
        elif k == 'led':
            v = dict(Colour=[1., 1., 1.], Axis=q['axis'] + [0.]); w = dict(Glow=q['glow'], Columns=q['columns'], Rows=q['rows']); out[n] = _instance('MI_Ride_' + n, shining(T, 'Led'), v, dict(w, PageAhead=q['page_ahead'], PageBack=q['page_back']), dict(Picture=T[q['pic']])); _instance('MI_Ride_%s_turned' % n, shining(T, 'Led'), v, dict(w, PageAhead=q['page_back'], PageBack=q['page_ahead']), dict(Picture=T[q['pic']]))
        elif k == 'glass': out[n] = _instance('MI_Ride_' + n, glass(), None, dict(Clear=q['clear'], Edge=q.get('edge', .85)))
    for scheme, P in J['paint'].items():
        for n, c in P.items(): i = _instance('MI_Ride_%s_%s' % (scheme, n), solid(T, 'Plain'), dict(Colour=half(c)), dict(Roughness=.22, Metallic=0., Inside=0., Specular=.5, Dirt=.42)); out['%s/%s' % (scheme, n)] = i
    return out


# ------------------------------------------------------------------ meshes
def _lods(sm, L):
    """for what has glass in it (no Nanite): thinner nets for further away, made by Unreal.  L: (share of the picture's height, share of the triangles)"""
    S = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); o = unreal.StaticMeshReductionOptions(); o.set_editor_property('auto_compute_lod_screen_size', False); q = []
    for size, share in [(1.0, 1.0)] + [tuple(k) for k in L]: r = unreal.StaticMeshReductionSettings(); r.set_editor_property('percent_triangles', float(share)); r.set_editor_property('screen_size', float(size)); q.append(r)
    o.set_editor_property('reduction_settings', q); S.set_lods_with_notification(sm, o, True); return len(q)
def newest(s, name):
    """path of the newest version of a mesh of the set s, or None"""
    return next((p for p in ['%s/%s_r%d/%s' % (HOME, s, k, name) for k in range(30, 1, -1)] + ['%s/%s/%s' % (HOME, s, name)] if EAL.does_asset_exist(p)), None)
def _next(s): return next('%s/%s_r%d' % (HOME, s, k) for k in range(2, 31) if not EAL.does_directory_exist('%s/%s_r%d' % (HOME, s, k)))
def bring(names=None, again=False):
    """materials and meshes, saved one by one"""
    for f in (HOME, HOME + '/Materials', HOME + '/Textures'):
        if not EAL.does_directory_exist(f): EAL.make_directory(f)
    I = materials(); yield
    ui = t.fbx_options(combine=True); n = have = 0; odd = []
    for s in names or sets():
        N = _next(s) if again else None
        for name, q in sorted(json.load(open(os.path.join(SRC, s, 'parts.json'), encoding='utf-8')).items()):
            fresh = again is True or (again and name in again); F = N if fresh else HOME + '/' + s; p = F + '/' + name; scheme = q.get('paint', 'today')
            if EAL.does_asset_exist(p): have += 1; continue
            if not EAL.does_directory_exist(F): EAL.make_directory(F)
            sm = unreal.load_asset(t.import_fbx(os.path.join(SRC, s, q['file'].replace('/', os.sep)), F, name, ui)[0]); L = []; b = sm.get_bounding_box(); got = (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)
            if max(abs(x - y) for x, y in zip(got, q['box_cm'])) > 1.5: raise RuntimeError('ride_inside: %s came in the wrong size or the wrong way round: %s, wanted %s' % (name, [round(v, 1) for v in got], q['box_cm']))
            for k in sm.get_editor_property('static_materials'):
                k = k.copy(); a = str(k.get_editor_property('material_slot_name')).split('.')[0]; i = I.get(a) or I.get('%s/%s' % (scheme, a))
                if i: k.set_editor_property('material_interface', i)
                else: odd.append('%s: no material %s' % (name, a))
                L.append(k)
            sm.set_editor_property('static_materials', L); t.set_nanite(sm, q['nanite'], None, False, 6)
            if q.get('lods'): _lods(sm, q['lods']); t.setp(sm, 'lod_for_collision', len(q['lods']))
            k = t.triangles(sm); n += 1; b = sm.get_editor_property('body_setup')
            if q.get('solid') and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            if abs(k - q['triangles']) > .02 * q['triangles'] + 2: odd.append('%s: %d triangles, %d in the file' % (name, k, q['triangles']))
            EAL.save_asset(p, only_if_is_dirty=False); yield
    _say('ride_inside: %d meshes new, %d were there; odd: %s' % (n, have, odd[:8] or 'nothing'))


# ------------------------------------------------------------------ the hidden sets in the map
def _there():
    e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = {a.get_actor_label() for a in e.get_all_level_actors()}
    try: d = unreal.WorldPartitionBlueprintLibrary.get_actor_descs(); d = d[1] if isinstance(d, tuple) else d; L |= {str(q.label) for q in d}
    except Exception as x: print('ride_inside: the list of what is not loaded cannot be read (%s)' % str(x)[:60])
    return L
def put(names=None, again=False):
    """Python cannot make things in the running game: one true inside of every kind and LAMPS lamps stand ready in the map, hidden, under the ground; ride_r2 fetches them when he gets on"""
    e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); there = _there(); byname = {a.get_actor_label(): a for a in e.get_all_level_actors()}; n = k = x = 0; at = lambda i: unreal.Vector(2500.0 * i, 4000.0, 2500.0)
    for i, s in enumerate(sets()):
        if names and s not in names: continue
        for name, q in sorted(json.load(open(os.path.join(SRC, s, 'parts.json'), encoding='utf-8')).items()):
            if not name.startswith('SM_In_'): continue
            l = LAB + 'inside ' + name[6:]          # 'T4 ride inside train701', 'T4 ride inside train701_glass'
            m_ = unreal.load_asset(newest(s, name))
            if l in there:
                k += 1; o = byname.get(l)
                if o and o.static_mesh_component.get_editor_property('static_mesh') != m_: o.static_mesh_component.set_static_mesh(m_); x += 1
                continue
            a = e.spawn_actor_from_class(unreal.StaticMeshActor, at(i)); a.set_actor_label(l); a.set_folder_path(FOLD); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(m_); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); a.set_actor_enable_collision(False)
            if name.endswith('_glass'): c.set_cast_shadow(False)
            t.setp(c, 'affect_distance_field_lighting', False); a.set_actor_hidden_in_game(True); a.set_editor_property('is_spatially_loaded', False); n += 1
    for i in range(LAMPS):
        l = LAB + 'lamp %d' % (i + 1)
        if l in there: k += 1; continue
        a = e.spawn_actor_from_class(unreal.SpotLight, at(i)); a.set_actor_label(l); a.set_folder_path(FOLD); a.set_editor_property('is_spatially_loaded', False); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(0.0); c.set_light_color(unreal.LinearColor(1.0, .965, .90, 1.0)); c.set_visibility(False); n += 1
        for key, v in dict(use_inverse_squared_falloff=False, light_falloff_exponent=2.0, attenuation_radius=330.0, outer_cone_angle=80.0, inner_cone_angle=40.0, source_radius=12.0, specular_scale=.6, cast_shadows=False, indirect_lighting_intensity=0.0, volumetric_scattering_intensity=0.0).items(): t.setp(c, key, v)
    w = m.save_some() if m else 0; _say('ride_inside: %d things put in, %d were there, %d of them got a newer mesh; files saved %s; still unsaved %s' % (n, k, x, w, len(m.dirty()) if m else '?')); yield
def take_out():
    e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); L = [a for a in e.get_all_level_actors() if a.get_actor_label().startswith((LAB + 'inside ', LAB + 'lamp '))]; [e.destroy_actor(a) for a in L]; print('ride_inside: %d things taken out; save the map' % len(L))


def _steps(f, *a):
    """my rounds run one plain call per step: this one goes through a generator to its end"""
    def g():
        m.S['busy'] = True          # the importer lets the editor's clock run on
        try:
            for _ in f(*a): pass
        finally: m.S['busy'] = False
    g.__name__ = f.__name__; return g
def run(names=None, again=False): r3.run([_steps(bring, names, again), _steps(put, names)])
def state(): r3.state()
