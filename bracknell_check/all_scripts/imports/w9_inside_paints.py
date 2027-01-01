"""Paints of the insides (pub, supermarkets, petrol stations) for map v4.3, windowless Unreal.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
Reads "paints" out of every file in w3\\insides: {name: {color: [r, g, b] 0..255, rough, metal, emit, texture, size [m, m] of the picture, tint, glass}}; clear glass is a copy of the college's; plain matt ones wear the map's own plain paint, the rest one of three small paints of their own."""
import os, time, json, gzip, glob, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9in.txt'; F = B + r'\w3\insides'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal, sys
    for p in (B + r'\unreal_scripts_r16', B + r'\w1', B + r'\w2', B + r'\w3'):
        if p not in sys.path: sys.path.insert(0, p)
    import importlib; t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Insides_20261227'
    if not E.does_directory_exist(H): E.make_directory(H)
    CLEAR = '/Game/Bracknell_v3/Landmarks/Garth_inside_v6_20261226/Materials/MI_gi_glass'; lin = lambda c: [((v / 255) / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c]; reef = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface'); P = {}
    for f in sorted(glob.glob(F + r'\*.json.gz')):
        for k, v in (json.loads(gzip.open(f).read()).get('paints') or {}).items():
            if k in P and {a: b for a, b in P[k].items() if a != 'texture'} != {a: b for a, b in v.items() if a != 'texture'}: say('two different', k, 'in', os.path.basename(f), '- the first one counts')
            v = dict(v); v.setdefault('texture', v.get('tex')); P.setdefault(k, v)
    TX = {}
    for n in sorted({v['texture'] for v in P.values() if v.get('texture')}):
        k = unreal.AssetImportTask(); [k.set_editor_property(a, b) for a, b in dict(filename=F + '\\' + n, destination_path=H, destination_name=os.path.splitext(n)[0], automated=True, save=False, replace_existing=True).items()]; AT.import_asset_tasks([k]); TX[n] = unreal.load_asset(H + '/' + os.path.splitext(n)[0]); E.save_asset(H + '/' + os.path.splitext(n)[0], only_if_is_dirty=False); say('picture', n, bool(TX[n]))
    def master(name, pic, glow):
        p = H + '/' + name
        if E.does_asset_exist(p): return unreal.load_asset(p)
        M = AT.create_asset(name, H, unreal.Material, unreal.MaterialFactoryNew()); c = t.vector(M, 'Colour', (.5, .5, .5), -900, 0); col = c
        if pic: x = t.texture_param(M, 'Picture', next(iter(TX.values())), 'SAMPLERTYPE_COLOR', -900, 260); uv = t.node(M, 'MaterialExpressionTextureCoordinate', -1700, 260); su, sv = t.scalar(M, 'WideM', 1.0, -1700, 380), t.scalar(M, 'HighM', 1.0, -1700, 480); dv = t.custom(M, 'return UV / float2(U, V);', 'CMOT_FLOAT2', ['UV', 'U', 'V'], -1300, 300, 'picture is so many metres wide and high'); t.wire(uv, dv, 'UV'); t.wire(su, dv, 'U'); t.wire(sv, dv, 'V'); t.wire(dv, x, 'UVs'); col = t.custom(M, 'return C * P;', 'CMOT_FLOAT3', ['C', 'P'], -560, 60, 'picture and tone'); t.wire(c, col, 'C', 'RGB'); t.wire(x, col, 'P', 'RGB')
        ro, me = t.scalar(M, 'Rough', .5, -560, 320), t.scalar(M, 'Metal', 0.0, -560, 430)
        if col is c: t.to_property(c, 'MP_BASE_COLOR', 'RGB')
        else: t.to_property(col, 'MP_BASE_COLOR')
        t.to_property(ro, 'MP_ROUGHNESS'); t.to_property(me, 'MP_METALLIC')
        if glow: em = t.scalar(M, 'Emit', 1.0, -560, 560); g = t.custom(M, 'return C * E;', 'CMOT_FLOAT3', ['C', 'E'], -300, 480, 'glow'); (t.wire(c, g, 'C', 'RGB') if col is c else t.wire(col, g, 'C')); t.wire(em, g, 'E'); t.to_property(g, 'MP_EMISSIVE_COLOR')
        t.finish_material(M, p, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')); q = ML.get_statistics(M); say(name, 'pixel instructions', q.get_editor_property('num_pixel_shader_instructions')); return M
    n = {}
    for k, v in P.items():
        q = H + '/MI_T43_' + k; pic, glow, metal = v.get('texture'), float(v.get('emit') or 0), float(v.get('metal') or 0); ti = v.get('tint'); c = (list(ti) if ti and max(ti) <= 12 else lin(ti or (255, 255, 255))) if pic else lin(v.get('color') or ti or (255, 255, 255))
        if E.does_asset_exist(q): n['there'] = n.get('there', 0) + 1; continue
        if v.get('glass') or 'glass' in k and 'edge' not in k:
            m = E.duplicate_asset(CLEAR, q); N_ = [str(x) for x in ML.get_vector_parameter_names(m)]; tint = [x for x in N_ if any(w in x.lower() for w in ('tint', 'colour', 'color'))]; g = max(v.get('color') or (230, 230, 230)) / 235.0
            if g < .85 and tint: o = ML.get_material_instance_vector_parameter_value(m, tint[0]); ML.set_material_instance_vector_parameter_value(m, tint[0], unreal.LinearColor(o.r * g * g, o.g * g * g, o.b * g * g, o.a))
            ML.update_material_instance(m); E.save_asset(q, False); n['glass'] = n.get('glass', 0) + 1; say('glass', k, N_, 'darker' if g < .85 else ''); continue
        like = v.get('like')
        if like and not pic and not glow:                 # brick, paving, render, slabs: the town's own paint of that name, worn as it is
            cand = [q_ + like for q_ in ('/Game/Bracknell_v3/Town_v4_1/Ground/MI/MI_T4_', '/Game/Bracknell_v3/Houses/Houses_town19_20261225/Materials/MI_House_', '/Game/Bracknell_v3/Houses/Houses_town10t_20261225/Materials/MI_House_', '/Game/Bracknell_v3/Landmarks/Garth_inside_v6_20261226/Materials/MI_')] + ['/Game/Bracknell_v3/Town_v4_3/Ground/MI/MI_T43_%s_E487_N166_r2' % like]; par = next((unreal.load_asset(q_) for q_ in cand if E.does_asset_exist(q_)), None)
            if par is not None:
                m = AT.create_asset('MI_T43_' + k, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, par); ML.update_material_instance(m); E.save_asset(q, False); n['town'] = n.get('town', 0) + 1; continue
            say('no paint of the town called', like, 'for', k)
        m = AT.create_asset('MI_T43_' + k, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); S = ML.set_material_instance_scalar_parameter_value; V = ML.set_material_instance_vector_parameter_value
        if not pic and not glow and metal < .05:
            ML.set_material_instance_parent(m, reef); [S(m, a, b) for a, b in dict(GrainSize=.9, GrainTone=.10, Clouds=.20, GrainRelief=.12, Roughness=float(v.get('rough', .6)), PatternOn=0.0, GrainRough=.2).items()]; d = [x * .62 for x in c]; [V(m, a, unreal.LinearColor(*d, 1.0)) for a in ('Colour', 'Colour2')]; w = 'plain'
        else:
            ML.set_material_instance_parent(m, master('M_T43_in' + ('_picture' if pic else '') + ('_glow' if glow else ''), bool(pic), glow > 0)); d = [x * (.80 if pic else .62) for x in c]; V(m, 'Colour', unreal.LinearColor(*d, 1.0)); S(m, 'Rough', float(v.get('rough', .5))); S(m, 'Metal', metal); w = 'picture' if pic else 'glow' if glow else 'metal'
            if glow: S(m, 'Emit', glow)
            if pic: ML.set_material_instance_texture_parameter_value(m, 'Picture', TX[pic]); w_, h_ = v.get('size') or (1.0, 1.0); S(m, 'WideM', float(w_)); S(m, 'HighM', float(h_))
        ML.update_material_instance(m); E.save_asset(q, False); n[w] = n.get(w, 0) + 1
    say('paints', len(P), n); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
