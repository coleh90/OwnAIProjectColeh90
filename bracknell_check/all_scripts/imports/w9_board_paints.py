"""Paints for the new platform boards (windowless Unreal; run w9_lamp_paints first): the picture with all the words, the lamps' face, and a band for the line that runs, which really moves, so that Unreal keeps its letters sharp.   Claude, for Project Bracknell, 27 December 2026.   NOT RUN YET."""
import os, sys, time, traceback, json, importlib
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; W3 = B + r'\w3'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9bp.txt'
if os.path.exists(LOG): os.remove(LOG)
for p in (r'\unreal_scripts_r16', r'\render_jobs', r'\w1', r'\w2', r'\w3'): sys.path.insert(0, B + p)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Boards_20261227'
    n, s, w, cu, prop = t.node, t.scalar, t.wire, t.custom, t.to_property
    if not E.does_directory_exist(H): E.make_directory(H)
    J = json.load(open(W3 + r'\boards7_shapes.json')); code = json.load(open(W3 + r'\boards7_paint.json'))
    def picture(f, name):
        k = unreal.AssetImportTask()
        for a_, b_ in dict(filename=f, destination_path=H, destination_name=name, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
        AT.import_asset_tasks([k]); x = unreal.load_asset(H + '/' + name); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_GRAYSCALE); x.set_editor_property('srgb', False)
        for a_, b_ in dict(address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, filter=unreal.TextureFilter.TF_NEAREST, never_stream=True, lod_group=unreal.TextureGroup.TEXTUREGROUP_UI).items(): x.set_editor_property(a_, b_)
        E.save_asset(H + '/' + name, only_if_is_dirty=False); return x
    board = picture(W3 + r'\T_Boards7_martins_heron.png', 'T_Boards7_martins_heron'); say('picture', board.blueprint_get_size_x(), board.blueprint_get_size_y())
    for st in ('bracknell',):
        if os.path.exists(W3 + r'\T_Boards7_%s.png' % st): picture(W3 + r'\T_Boards7_%s.png' % st, 'T_Boards7_' + st); say('picture for', st)
    mpc = unreal.load_asset('/Game/Bracknell_v3/Town_v4_0/Night/MPC_Town_Night'); say('night switch', bool(mpc))
    LAMP = """float w = Dp * 0.0010 * 0.8391 / ResolvedView.ViewToClip[0][0] / max(0.15, abs(dot(N, V))) / 0.525; float2 f = frac(UV * float2(256, 64)) - 0.5; float r = length(f); float lamp = saturate((0.42 - r) / max(w, 0.08) + 0.5); lamp = lerp(lamp, 0.55, smoothstep(0.45, 1.1, w)); """
    def make(name, moving):
        p = H + '/' + name
        if E.does_asset_exist(p): E.delete_asset(p)
        M = AT.create_asset(name, H, unreal.Material, unreal.MaterialFactoryNew())
        if moving: M.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); M.set_editor_property('opacity_mask_clip_value', .5)
        uv, pd, cv, ti, vn = (n(M, 'MaterialExpression' + k, -1500, y) for k, y in (('TextureCoordinate', 0), ('PixelDepth', 150), ('CameraVectorWS', 300), ('Time', 450), ('VertexNormalWS', 550)))
        tx = n(M, 'MaterialExpressionTextureObjectParameter', -1500, 650); tx.set_editor_property('parameter_name', 'Board'); tx.set_editor_property('texture', board); tx.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_GRAYSCALE)
        N = n(M, 'MaterialExpressionCollectionParameter', -1500, 760); N.set_editor_property('collection', mpc); N.set_editor_property('parameter_name', 'Night')
        names = [('First', 76.0), ('Length', 800.0), ('ScrollStart', 0.0)] + ([] if moving else [('Second', 88.0), ('Third', 100.0), ('Clock', 50400.0), ('Platform', 1.0), ('Own', 0.0)]) + [('Sharp', .6), ('Strength', 5.0), ('AtNight', .30)]
        P = {k: s(M, k, d, -1500, 860 + 90 * i) for i, (k, d) in enumerate(names)}; ins = dict(UV=uv, Dp=pd, V=cv, N=vn, T=ti, Board=tx, Night=N, **P)
        c = cu(M, code['strip' if moving else 'face'] + LAMP + 'return float3(0.86, 0.94, 1.0) * (Strength * lerp(1.0, AtNight, saturate(Night)) * on * lamp);', 'CMOT_FLOAT3', list(ins), -900, 200, 'lamps that shine'); [w(x, c, k) for k, x in ins.items()]; prop(c, 'MP_EMISSIVE_COLOR')
        c = cu(M, LAMP + 'return lerp(float3(0.0050, 0.0050, 0.0055), float3(0.030, 0.030, 0.027), lamp);', 'CMOT_FLOAT3', ['UV', 'Dp', 'V', 'N'], -900, 700, 'lamps that are off'); [w(ins[k], c, k) for k in ('UV', 'Dp', 'V', 'N')]; prop(c, 'MP_BASE_COLOR'); prop(s(M, 'Roughness', .40, -600, 900), 'MP_ROUGHNESS'); prop(s(M, 'Specular', .35, -600, 1000), 'MP_SPECULAR')
        if moving:
            c = cu(M, code['mask'], 'CMOT_FLOAT1', ['UV', 'T', 'Length', 'ScrollStart'], -900, 1100, 'only inside the window'); [w(ins[k], c, k) for k in ('UV', 'T', 'Length', 'ScrollStart')]; prop(c, 'MP_OPACITY_MASK')
            st = t.vector(M, 'Step', (0.525, 0.0, 0.0), -1500, 1900); c = cu(M, code['wpo'], 'CMOT_FLOAT3', ['T', 'Length', 'ScrollStart', 'Step'], -900, 1300, 'the line runs, a lamp at a time'); [w(ins[k], c, k) for k in ('T', 'Length', 'ScrollStart')]; w(st, c, 'Step'); prop(c, 'MP_WORLD_POSITION_OFFSET')
        t.finish_material(M, p, ())
        try: q = ML.get_statistics(M); say(name, 'pixel instructions', q.get_editor_property('num_pixel_shader_instructions'), 'vertex', q.get_editor_property('num_vertex_shader_instructions'))          # 0 would mean it did not compile
        except Exception as e: say(name, 'statistics', str(e)[:120])
        return M
    face, line = make('M_T43_Board7_face', False), make('M_T43_Board7_line', True)
    def kind(nm, parent, tex, step=None):
        p = H + '/' + nm
        if E.does_asset_exist(p): E.delete_asset(p)
        m = AT.create_asset(nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, parent); ML.set_material_instance_texture_parameter_value(m, 'Board', tex)
        if step: ML.set_material_instance_vector_parameter_value(m, 'Step', unreal.LinearColor(*step, 0.0))
        ML.update_material_instance(m); E.save_asset(p, False); say(nm, step or '')
    for st in sorted({b_['station'] for b_ in J['boards']}): kind('MI_T43_Board7_face_' + st, face, unreal.load_asset(H + '/T_Boards7_' + st))
    for b_ in {(q['station'], q['side']): q for q in J['boards']}.values():          # boards of one platform share their paints
        for i, q in enumerate(b_['strip']): kind('MI_T43_Board7_line_%s_%s_%d' % (b_['station'], b_['side'], i), line, unreal.load_asset(H + '/T_Boards7_' + b_['station']), q['step'])
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1800:])
