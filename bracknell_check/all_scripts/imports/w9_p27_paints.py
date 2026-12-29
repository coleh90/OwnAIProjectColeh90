"""Paints of the places of 27 December 2026 (list: w3\\p27\\paints.json), windowless Unreal.   Claude, for Project Bracknell.   NOT RUN YET.   Can be run again with more colours: what is there is only set again, never made twice.
plain, pattern: children of the map's own plain paint M_Reef_Surface | tint: the town's brick, tile, render paints in another colour: one copy of M_T4_Wall whose colour is multiplied by `Tint` (as damp_r1.tarmac did it on 26 December) | picture: the stations' studded pavers"""
import os, time, json, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9p27.txt'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal, sys, importlib
    for p in (B + r'\unreal_scripts_r16', B + r'\w1', B + r'\w2', B + r'\w3'):
        if p not in sys.path: sys.path.insert(0, p)
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Places_p27'; WALL = '/Game/Bracknell_v3/Town_v4_1/Ground/M_T4_Wall'; reef = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface'); conc = unreal.load_asset('/Game/Bracknell_v3/Town_v4_1/Ground/MI/MI_T4_st_concrete')
    if reef is None or conc is None: raise Exception('a parent paint is missing: %s %s' % (reef, conc))
    if not E.does_directory_exist(H): E.make_directory(H)
    P = json.load(open(B + r'\w3\p27\paints.json')); n = {}; lost = []; PIC = {}
    MADE = {}
    def tinted(W):
        """a copy of one of the town's own parent paints (M_T4_Wall, M_T4_Landmark) with a colour to multiply it by; None where that cannot be done"""
        n = W.get_name(); p = H + '/' + n.replace('M_T4_', 'M_T43_') + '_tint'
        if n in MADE: return MADE[n]
        if E.does_asset_exist(p): MADE[n] = unreal.load_asset(p); return MADE[n]
        Q = unreal.MaterialProperty.MP_BASE_COLOR; e = ML.get_material_property_input_node(W, Q); MADE[n] = None
        if e is None: say('NO TINT for', n, ': it has no colour node, its paints stay as the town has them'); return None
        M = E.duplicate_asset(W.get_path_name().split('.')[0], p); e = ML.get_material_property_input_node(M, Q); o = ML.get_material_property_input_node_output_name(M, Q)
        v = t.vector(M, 'Tint', (1., 1., 1.), 900, -300); c = t.custom(M, 'return C * K;', 'CMOT_FLOAT3', ['C', 'K'], 1200, -200, 'another colour of the same wall'); t.wire(e, c, 'C', o); t.wire(v, c, 'K', 'RGB'); t.to_property(c, 'MP_BASE_COLOR'); t.finish_material(M, p, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')); E.save_asset(p, False); say(p.split('/')[-1], 'made from', n, e.get_name(), repr(o)); MADE[n] = M; return M
    def picture(f, normal):
        if f in PIC: return PIC[f]
        k = unreal.AssetImportTask(); [k.set_editor_property(a, b) for a, b in dict(filename=B + r'\w3\p27\%s.png' % f, destination_path=H, destination_name=f, automated=True, save=False, replace_existing=True).items()]; AT.import_asset_tasks([k]); x = unreal.load_asset(H + '/' + f); CS = unreal.TextureCompressionSettings; TG = unreal.TextureGroup
        [x.set_editor_property(a, b) for a, b in dict(compression_settings=CS.TC_NORMALMAP if normal else CS.TC_DEFAULT, srgb=not normal, lod_group=TG.TEXTUREGROUP_WORLD_NORMAL_MAP if normal else TG.TEXTUREGROUP_WORLD).items()]; E.save_asset(H + '/' + f, only_if_is_dirty=False); PIC[f] = x; say('picture', f, x.blueprint_get_size_x()); return x
    def child(s): q = H + '/MI_T43_p27_' + s; new = not E.does_asset_exist(q); return (AT.create_asset('MI_T43_p27_' + s, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()) if new else unreal.load_asset(q)), q, new
    S = ML.set_material_instance_scalar_parameter_value; V = ML.set_material_instance_vector_parameter_value; C = lambda c, k=1.: unreal.LinearColor(c[0] * k, c[1] * k, c[2] * k, 1.0)
    for s, d in sorted(P.items()):
        m = d.get('make')
        if not m:
            if unreal.load_asset(d['path']) is None: lost.append((s, d['path']))
            continue
        k = m['kind']; i, q, new = child(s)
        if k == 'tint' or k == 'picture':
            like = unreal.load_asset(m['like']) if k == 'tint' else conc
            if like is None: raise Exception('no paint ' + m['like'])
            W = like.get_base_material(); par = tinted(W) if k == 'tint' and W.get_name() in ('M_T4_Wall', 'M_T4_Landmark') else W if k == 'picture' and W.get_name() == 'M_T4_Wall' else None
            if par is not None:
                ML.set_material_instance_parent(i, par); has = [str(a) for a in ML.get_scalar_parameter_names(W)]
                for a in has: S(i, a, ML.get_material_instance_scalar_parameter_value(like, a))
                for a in ML.get_texture_parameter_names(W): ML.set_material_instance_texture_parameter_value(i, a, ML.get_material_instance_texture_parameter_value(like, a))
                if 'Roughness' in has: S(i, 'Roughness', float(m['rough']))
                if k == 'tint': V(i, 'Tint', C(m['tint']))
                else: [S(i, a, float(m['tile'])) for a in ('TileU', 'TileV')]; S(i, 'VariationAmount', .08); ML.set_material_instance_texture_parameter_value(i, 'Color', picture(m['color'], False)); ML.set_material_instance_texture_parameter_value(i, 'Normal', picture(m['normal'], True))
            else: ML.set_material_instance_parent(i, like); k = 'as the town has it'; say(s, 'cannot be tinted:', m.get('like'), like.get_base_material().get_name())
        else:
            ML.set_material_instance_parent(i, reef); pt = m.get('pattern'); [S(i, a, float(b)) for a, b in dict(GrainSize=.9, GrainTone=.12, Clouds=m.get('clouds', .3), GrainRelief=m.get('relief', .2), Roughness=m['rough'], GrainRough=.2, Metallic=float(m.get('metal') or 0.), PatternOn=1. if pt else 0., **(dict(PatternWide=pt[0], PatternHigh=pt[1], PatternOffset=pt[2], PatternJoint=pt[3], PatternRelief=.5) if pt else {})).items()]; V(i, 'Colour', C(m['rgb'])); V(i, 'Colour2', C(m['rgb'], .88 if pt else 1.))
            if pt: V(i, 'Joint', C(m['joint']))
        ML.update_material_instance(i); E.save_asset(q, False); n[k + (' new' if new else ' again')] = n.get(k + (' new' if new else ' again'), 0) + 1
    say('paints', len(P), n, 'MISSING IN THE PROJECT (w9_paints3.py brings them; places that wear them are left out):' if lost else 'none missing', [q[0] for q in lost]); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
