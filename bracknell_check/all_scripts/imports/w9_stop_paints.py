"""Paints for the new bus stops (windowless Unreal, about a quarter of a minute; run w9_lamp_paints first): the words of all signs and timetables out of one picture of data, the lit poster, frosted panes, and seventeen plain ones.   Claude, for Project Bracknell, 27 December 2026.   NOT RUN YET."""
import os, sys, time, traceback, json, importlib
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; W3 = B + r'\w3'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9sp.txt'
if os.path.exists(LOG): os.remove(LOG)
for p in (r'\unreal_scripts_r16', r'\render_jobs', r'\w1', r'\w2', r'\w3'): sys.path.insert(0, B + p)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Stops_20261227'
    n, s, w, cu, prop = t.node, t.scalar, t.wire, t.custom, t.to_property
    if not E.does_directory_exist(H): E.make_directory(H)
    def picture(f, name, data):
        k = unreal.AssetImportTask()
        for a_, b_ in dict(filename=f, destination_path=H, destination_name=name, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
        AT.import_asset_tasks([k]); x = unreal.load_asset(H + '/' + name)
        if data:          # exact numbers, not a photo: nothing may be squeezed, blurred or left out
            x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_VECTOR_DISPLACEMENTMAP); x.set_editor_property('srgb', False)
            for a_, b_ in dict(address_x=unreal.TextureAddress.TA_CLAMP, address_y=unreal.TextureAddress.TA_CLAMP, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, filter=unreal.TextureFilter.TF_NEAREST, never_stream=True, lod_group=unreal.TextureGroup.TEXTUREGROUP_UI).items(): x.set_editor_property(a_, b_)
        E.save_asset(H + '/' + name, only_if_is_dirty=False); say('picture', name, x.blueprint_get_size_x(), x.blueprint_get_size_y()); return x
    wt, pt = picture(W3 + r'\T_Stops7_words.png', 'T_Stops7_words', True), picture(W3 + r'\T_Stops7_posters.png', 'T_Stops7_posters', False)
    mpc = unreal.load_asset('/Game/Bracknell_v3/Town_v4_0/Night/MPC_Town_Night'); say('night switch', bool(mpc)); INST = ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')
    def new(name):
        p = H + '/' + name
        if E.does_asset_exist(p): E.delete_asset(p)
        return AT.create_asset(name, H, unreal.Material, unreal.MaterialFactoryNew()), p
    def end(M, p, uses):
        t.finish_material(M, p, uses)
        try: q = ML.get_statistics(M); say(p.split('/')[-1], 'pixel instructions', q.get_editor_property('num_pixel_shader_instructions'))          # 0 would mean it did not compile
        except Exception as e: say(p, 'statistics', str(e)[:120])
    # the words: UV = place on the page, second UV = the number of the page
    M, p = new('M_T43_Stop_words'); code = json.load(open(W3 + r'\stops7_paint.json'))['words']
    uv, up, pd, cv, vn = (n(M, 'MaterialExpression' + k, -1500, y) for k, y in (('TextureCoordinate', 0), ('TextureCoordinate', 130), ('PixelDepth', 260), ('CameraVectorWS', 390), ('VertexNormalWS', 520))); up.set_editor_property('coordinate_index', 1)
    tx = n(M, 'MaterialExpressionTextureObjectParameter', -1500, 650); tx.set_editor_property('parameter_name', 'Words'); tx.set_editor_property('texture', wt); tx.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); sh, to = s(M, 'Sharp', .70, -1500, 800), s(M, 'Tone', .78, -1500, 900)
    ins = dict(UV=uv, PageUV=up, Dp=pd, V=cv, N=vn, Words=tx, Sharp=sh, Tone=to); i = code.rindex('return lerp(paper, ink, on);'); c = cu(M, 'float Page = PageUV.x;\n' + code[:i] + 'return lerp(paper, ink, on) * Tone;', 'CMOT_FLOAT3', list(ins), -900, 200, 'words on paper'); [w(x, c, k) for k, x in ins.items()]
    prop(c, 'MP_BASE_COLOR'); prop(s(M, 'Roughness', .42, -600, 700), 'MP_ROUGHNESS'); prop(s(M, 'Specular', .35, -600, 800), 'MP_SPECULAR'); end(M, p, ())
    # the poster in its lit case
    M, p = new('M_T43_Stop_poster'); x = t.texture_param(M, 'Poster', pt, 'SAMPLERTYPE_COLOR', -1100, 0); N = n(M, 'MaterialExpressionCollectionParameter', -1100, 400); N.set_editor_property('collection', mpc); N.set_editor_property('parameter_name', 'Night')
    P = dict(C=x, Night=N, Tone=s(M, 'Tone', .50, -1100, 520), Day=s(M, 'Day', .20, -1100, 620), AtNight=s(M, 'AtNight', 2.2, -1100, 720)); c = cu(M, 'return C * Tone;', 'CMOT_FLOAT3', ['C', 'Tone'], -600, 0, 'print'); w(x, c, 'C', 'RGB'); w(P['Tone'], c, 'Tone'); prop(c, 'MP_BASE_COLOR')
    c = cu(M, 'return C * lerp(Day, AtNight, saturate(Night));', 'CMOT_FLOAT3', ['C', 'Night', 'Day', 'AtNight'], -600, 300, 'lit from behind'); w(x, c, 'C', 'RGB'); [w(P[k], c, k) for k in ('Night', 'Day', 'AtNight')]; prop(c, 'MP_EMISSIVE_COLOR'); prop(s(M, 'Roughness', .12, -600, 600), 'MP_ROUGHNESS'); end(M, p, ())
    # frosted panes: solid to the eye, but the sun behind them shows through
    M, p = new('M_T43_Frosted'); M.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE); wp = n(M, 'MaterialExpressionWorldPosition', -1100, 0); C, T = t.vector(M, 'Colour', (.40, .425, .41), -1100, 150), t.vector(M, 'Through', (.34, .37, .355), -1100, 330); D = s(M, 'Dirt', .22, -1100, 520)
    NOISE = """struct Q { float h(float3 p) { p = frac(p * 0.3183099 + float3(0.71, 0.113, 0.419)); p *= 17.0; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float n(float3 x) { float3 i = floor(x), f = frac(x); f = f * f * (3.0 - 2.0 * f); return lerp(lerp(lerp(h(i), h(i + float3(1, 0, 0)), f.x), lerp(h(i + float3(0, 1, 0)), h(i + float3(1, 1, 0)), f.x), f.y), lerp(lerp(h(i + float3(0, 0, 1)), h(i + float3(1, 0, 1)), f.x), lerp(h(i + float3(0, 1, 1)), h(i + float3(1, 1, 1)), f.x), f.y), f.z); } };
Q q; float3 a = fmod(P, 20000.0); float v = q.n(a / 31.0) * 0.55 + q.n(a / 7.0) * 0.30 + q.n(a * float3(0.5, 0.5, 0.035)) * 0.15; return Colour * (1.0 - Dirt * v);"""
    for k, pr in ((C, 'MP_BASE_COLOR'), (T, 'MP_SUBSURFACE_COLOR')): c = cu(M, NOISE, 'CMOT_FLOAT3', ['P', 'Colour', 'Dirt'], -600, 0 if k is C else 330, 'a little dirt'); w(wp, c, 'P'); w(k, c, 'Colour'); w(D, c, 'Dirt'); prop(c, pr)
    prop(s(M, 'Roughness', .38, -600, 600), 'MP_ROUGHNESS'); prop(s(M, 'Specular', .4, -600, 700), 'MP_SPECULAR'); end(M, p, INST); fro = M
    par = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface')
    for u in INST:
        g = getattr(unreal.MaterialUsage, u)
        try:
            if not ML.has_material_usage(par, g): say('parent gets', u, ML.set_material_usage(par, g)); E.save_loaded_asset(par, False)
        except Exception as e: say('usage', u, str(e)[:120])
    def kind(nm, parent, colours, numbers):
        q = H + '/MI_T43_st_' + nm
        if E.does_asset_exist(q): E.delete_asset(q)
        m = AT.create_asset('MI_T43_st_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, parent)
        for a, b in numbers.items(): ML.set_material_instance_scalar_parameter_value(m, a, b)
        for a, b in colours.items(): ML.set_material_instance_vector_parameter_value(m, a, unreal.LinearColor(*b, 1.0))
        ML.update_material_instance(m); E.save_asset(q, False)
    for nm, c, g, r in (('milk', (.44, .465, .445), (.36, .385, .365), .42), ('pane', (.41, .44, .43), (.38, .41, .40), .36), ('roofpane', (.23, .255, .24), (.26, .29, .27), .40)): kind(nm, fro, dict(Colour=c, Through=g), dict(Roughness=r, Dirt=.30 if nm == 'roofpane' else .20))
    W = dict(rough=.45, relief=.10, clouds=.30)          # linear, and a good deal darker than by eye: the running map shows them lighter
    L = dict(steel=((.030, .034, .029), {}), dark=((.0085, .0095, .0095), dict(rough=.42)), seal=((.0050, .0050, .0050), dict(rough=.8)), roof=((.036, .040, .034), dict(rough=.5, clouds=.5)), red=((.200, .013, .009), dict(rough=.40)), back=((.420, .420, .400), dict(rough=.7, clouds=.2)), joint=((.0070, .0074, .0078), dict(rough=.7)), flagedge=((.300, .320, .335), {}), green=((.0065, .054, .043), dict(rough=.42)),
             roofbar=((.090, .100, .097), dict(rough=.5)), caseyellow=((.50, .31, .018), dict(rough=.42)), timber=((.038, .036, .036), dict(rough=.7, clouds=.6)), alu=((.235, .248, .248), dict(rough=.42)), dkgreen=((.0045, .030, .019), dict(rough=.42)), vault=((.022, .036, .029), dict(rough=.4, clouds=.4)), pole=((.330, .352, .365), dict(rough=.45, clouds=.35)), zinc=((.235, .252, .264), dict(rough=.45, clouds=.4)), caseblue=((.0085, .018, .120), dict(rough=.4)), casegreen=((.0050, .075, .034), {}))
    for nm, (c, kw) in L.items(): k = {**W, **kw}; kind(nm, par, dict(Colour=c, Colour2=c), dict(GrainSize=.35, GrainTone=.08, Clouds=k['clouds'], GrainRelief=k['relief'], Roughness=k['rough'], PatternOn=0.0, GrainRough=.12))
    say('plain paints', len(L)); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1800:])
