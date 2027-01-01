"""Tarmac, paving and brick that stand a close look.      Claude, 25 December 2026, for Project Bracknell.
Before: every hard surface was one picture of 4 m by 4 m, 4 mm a pixel, so the road at your feet looked like grey plastic.  Now tarmac shows its chippings (0.6 mm a pixel), cracks, crazed places, lost stones, drips of oil and dust;
brick, tiles and paving keep their picture and get a fine grain on top.  The pictures (ground_tex) are drawn by formula: next/ground2/asphalt.py, no photo, no scan.
Without a window (nothing of this is open in the editor):   UnrealEditor-Cmd ... -run=pythonscript -script="ground_r1.py make"      textures and the tarmac parent, all new
                                                              ... "ground_r1.py apply"     my own surfaces of the Houses_town... folders get it (his editor closed)
Only my own materials are changed; back(): the old parents again (what each had is written down in ground_before.json)."""
import json, os, re, sys, unreal
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r'C:\Town\Data\Incoming\Claude_2026-12-24\unreal_scripts_r15'
if HERE not in sys.path: sys.path.insert(0, HERE)
MEL = unreal.MaterialEditingLibrary; E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
DEST = '/Game/Bracknell_v3/Town_v4_1/Ground'; TEX = os.path.join(HERE, 'ground_tex'); BEFORE = os.path.join(HERE, 'ground_before.json'); TARMAC = DEST + '/M_T4_Tarmac'
# surface: chippings, how strong they show, relief, cracks, wear, dust, colour (linear, the mean of the picture it had)
T = {'g_road': ('Stones', 1.0, 1.0, 1.0, 1.0, 1.0, (.0825, .0801, .0755)), 'g_service': ('Stones', 1.0, 1.0, 1.15, 1.1, 1.1, (.1108, .1053, .1001)), 'g_parking': ('Stones', .95, .9, 1.1, 1.3, 1.1, (.1210, .1177, .1139)),
     'g_pavement': ('Fine', 1.0, 1.0, .85, .7, 1.0, (.1096, .1047, .0988)), 'g_footpath': ('Fine', 1.0, 1.0, .75, .7, 1.1, (.1745, .1642, .1571)), 'g_drive_tarmac': ('Fine', 1.0, 1.0, .7, .8, .8, (.0780, .0755, .0740)),
     'g_patch_a': ('Stones', .9, 1.0, .0, .3, .5, (.0681, .0662, .0635)), 'g_patch_b': ('Stones', 1.0, 1.0, .35, .8, .8, (.0953, .0891, .0826)), 'tr_sand': ('Stones', 1.1, 1.1, .0, .45, 1.2, (.262, .206, .139)), 'tr_gravel': ('Stones', 1.2, 1.2, .0, .45, 1.0, (.215, .192, .158)), 'tr_earth': ('Fine', 1.0, 1.1, .0, .9, 1.2, (.128, .096, .064)),          # rides, tracks and trodden paths (houses_trails.py, 25 Dec, 23:05)
     'om_tarmac': ('Fine', 1.0, 1.0, .6, .8, .8, None), 'mh_tarmac': ('Fine', 1.0, 1.0, .5, .7, .8, None)}
GRAINY = re.compile(r'(br|rt|cl|k|g|gf|ks)_')          # of the surfaces with a picture: brick, tiles, boards, paving; all children of M_House_Textured
def say(*a): print('GROUND', *a); unreal.log('GROUND ' + ' '.join(str(q) for q in a))
def textures():
    if not E.does_directory_exist(DEST): E.make_directory(DEST)
    todo = []; NEW = set()
    for f in sorted(q for q in os.listdir(TEX) if q.endswith('.png')):
        n = os.path.splitext(f)[0]
        if E.does_asset_exist(DEST + '/' + n): continue
        NEW.add(n)
        k = unreal.AssetImportTask()
        for a, b in dict(filename=os.path.join(TEX, f), destination_path=DEST, destination_name=n, automated=True, save=False, replace_existing=False).items(): k.set_editor_property(a, b)
        todo.append(k)
    if todo: AT.import_asset_tasks(todo)
    C = unreal.TextureCompressionSettings
    for n in sorted(NEW):          # (files that are there already stay as they are: an open editor holds them)
        x = unreal.load_asset(DEST + '/' + n)
        if x is None: say('NOT IMPORTED', n); continue
        x.set_editor_property('compression_settings', C.TC_NORMALMAP if n.endswith('_N') else C.TC_BC7 if n.endswith('Wear') else C.TC_DEFAULT); x.set_editor_property('srgb', False); x.set_editor_property('compression_no_alpha', not n.endswith('Wear')); x.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if n.endswith('_N') else unreal.TextureGroup.TEXTUREGROUP_WORLD)
        E.save_loaded_asset(x, only_if_is_dirty=False)
    say('pictures new', len(NEW))
def bricks():
    """the brick pictures of next/ground2/bricks.py: colour for each kind, one relief for all"""
    D, F = DEST + '/Bricks', os.path.join(TEX, 'bricks')
    if not os.path.isdir(F): return say('no bricks')
    if not E.does_directory_exist(D): E.make_directory(D)
    L = sorted(f for f in os.listdir(F) if f.endswith(('.jpg', '.png'))); C = unreal.TextureCompressionSettings; n = 0
    for i in range(0, len(L), 12):
        todo = []
        for f in L[i:i + 12]:
            nm = os.path.splitext(f)[0]
            if E.does_asset_exist(D + '/' + nm): continue
            k = unreal.AssetImportTask()
            for a, b in dict(filename=os.path.join(F, f), destination_path=D, destination_name=nm, automated=True, save=False, replace_existing=False).items(): k.set_editor_property(a, b)
            todo.append((nm, k))
        if todo: AT.import_asset_tasks([k for _, k in todo])
        for nm, k in todo:
            x = unreal.load_asset(D + '/' + nm)
            if x is None: say('NOT IMPORTED', nm); continue
            rel = nm.endswith('_N'); x.set_editor_property('compression_settings', C.TC_NORMALMAP if rel else C.TC_DEFAULT); x.set_editor_property('srgb', not rel); x.set_editor_property('compression_no_alpha', True); x.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if rel else unreal.TextureGroup.TEXTUREGROUP_WORLD); E.save_loaded_asset(x, only_if_is_dirty=False); n += 1
        unreal.SystemLibrary.collect_garbage()
    say('bricks: pictures', len(L), 'new', n)
RELIEF = dict(g_drive_block='T_BP_Blocks_N', g_road_block='T_BP_Blocks_N', g_block_edge='T_BP_Blocks_N', g_path='T_BP_g_path_N', g_patio='T_BP_g_patio_N')          # block paving and slabs (next/ground2/blocks.py) have their own
def walls():
    """every brick surface of the sets and the landmarks gets its new picture"""
    D = DEST + '/Bricks'; F = os.path.join(TEX, 'bricks'); H = {f[len('T_BR_'):-len('_D.jpg')] for f in os.listdir(F) if f.endswith('_D.jpg')}; rel = unreal.load_asset(D + '/T_BR_Brick_N'); old = json.load(open(BEFORE)) if os.path.isfile(BEFORE) else {}; n = 0
    if rel is None: return say('no relief for the bricks')
    for k, p in [(k, p) for k, p in sets() if k in H] + [('LM_' + k, p) for k, p in places() if 'LM_' + k in H]:
        a = unreal.load_asset(p)
        if not isinstance(a, unreal.MaterialInstanceConstant): continue
        now = MEL.get_material_instance_texture_parameter_value(a, 'Color')
        if now is None or now.get_name() == 'T_BR_%s_D' % k: continue
        x = unreal.load_asset(D + '/T_BR_%s_D' % k)
        if x is None: continue
        q = MEL.get_material_instance_texture_parameter_value(a, 'Normal'); old['tex ' + p] = [unreal.SystemLibrary.get_path_name(v).split('.')[0] if v else '' for v in (now, q)]
        MEL.set_material_instance_texture_parameter_value(a, 'Color', x); MEL.set_material_instance_texture_parameter_value(a, 'Normal', unreal.load_asset(D + '/' + RELIEF[k]) if k in RELIEF else rel); MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); n += 1
        if n % 30 == 29: json.dump(old, open(BEFORE, 'w'), indent=0); unreal.SystemLibrary.collect_garbage()
    json.dump(old, open(BEFORE, 'w'), indent=0); say('walls with new bricks', n)
def _t():
    import workers_r1 as w; return w.t
ROT = 'float2 p = UV; return float2(0.4226 * p.x - 0.9063 * p.y, 0.9063 * p.x + 0.4226 * p.y) * %.5f;'
def tarmac():
    t = _t()
    if E.does_asset_exist(TARMAC): return unreal.load_asset(TARMAC)
    m = AT.create_asset('M_T4_Tarmac', DEST, unreal.Material, unreal.MaterialFactoryNew()); g = lambda n: unreal.load_asset(DEST + '/T_GD_' + n); n, s, cu, wire, prop = t.node, t.scalar, t.custom, t.wire, t.to_property; wrap = t.enum('SamplerSourceMode', 'SSM_WRAP_WORLD_GROUP_SETTINGS')
    uv = n(m, 'MaterialExpressionTextureCoordinate', -2400, 0); wp = n(m, 'MaterialExpressionWorldPosition', -2400, 300)
    U = [cu(m, 'return UV / 1.28;', 'CMOT_FLOAT2', ['UV'], -2100, -500, 'chippings: 1.28 m'), cu(m, ROT % (.93 / 1.28), 'CMOT_FLOAT2', ['UV'], -2100, -350, 'the same turned, so that no repeat shows'), cu(m, 'return UV / 10.24;', 'CMOT_FLOAT2', ['UV'], -2100, -200, 'wear: 10.24 m'),
         cu(m, 'float2 p = UV; return float2(0.7880 * p.x + 0.6157 * p.y, -0.6157 * p.x + 0.7880 * p.y) * %.5f + float2(0.37, 0.11);' % (.71 / 10.24), 'CMOT_FLOAT2', ['UV'], -2100, -50, 'wear once more, turned and larger')]
    for q in U: wire(uv, q, 'UV')
    def pic(name, pn, smp, u, y):
        e = t.texture_param(m, pn, g(name), smp, -1750, y); wire(u, e, 'UVs')
        if wrap is not None: t.setp(e, 'sampler_source', wrap)
        return e
    D1, D2 = pic('Stones_D', 'Detail', 'SAMPLERTYPE_LINEAR_COLOR', U[0], -700), pic('Stones_D', 'Detail', 'SAMPLERTYPE_LINEAR_COLOR', U[1], -480); N1, N2 = pic('Stones_N', 'DetailNormal', 'SAMPLERTYPE_NORMAL', U[0], -260), pic('Stones_N', 'DetailNormal', 'SAMPLERTYPE_NORMAL', U[1], -40)
    W1, W2 = pic('Wear', 'Wear', 'SAMPLERTYPE_LINEAR_COLOR', U[2], 180), pic('Wear', 'Wear', 'SAMPLERTYPE_LINEAR_COLOR', U[3], 400)
    K = cu(m, t._NOISE + 'S s; float2 m = WP.xy / 100.0; float M = saturate((s.n(m * 0.9) * 0.7 + s.n(m * 2.1 + 3.0) * 0.3) * 6.0 - 2.5); float b = s.n(m * 0.045) * 0.7 + s.n(m * 0.11 + 9.0) * 0.3;'
           ' float slow = 0.86 + 0.28 * (s.n(m * 0.12) * 0.7 + s.n(m * 0.35 + 5.0) * 0.3); return float4(M, saturate(b * 9.0 - 4.2), saturate(4.2 - b * 9.0), slow);', 'CMOT_FLOAT4', ['WP'], -1750, 650, 'which copy, where cracks are, slow change of tone'); wire(wp, K, 'WP')
    col = t.vector(m, 'Colour', (.0825, .0801, .0755), -1300, -500); P = {k: s(m, nm, v, -1300, y) for k, nm, v, y in (('DA', 'DetailAmount', 1.0, -380), ('NA', 'DetailNormalAmount', 1.0, -300), ('CR', 'CrackAmount', 1.0, -220), ('WE', 'WearAmount', 1.0, -140), ('DU', 'DustAmount', 1.0, -60), ('R', 'Roughness', .88, 20))}
    c = cu(m, 'float3 d = lerp(float3(1.0, 1.0, 1.0), lerp(D1, D2, K.x) * 4.0, DA); float cr = saturate(max(W1.r * K.y, W2.r * K.z) * CR); float du = 0.5 * (W1.a + W2.a);'
           ' float f = (1.0 + (du - 0.54) * 0.42 * DU) * (1.0 - 0.20 * WE * W1.g) * (1.0 - 0.5 * WE * saturate(W1.b + W2.b)) * (1.0 - 0.74 * cr) * K.w; return C * d * f * lerp(float3(1.0, 1.0, 1.0), float3(1.04, 1.0, 0.93), saturate(du * DU));',
           'CMOT_FLOAT3', ['D1', 'D2', 'W1', 'W2', 'K', 'C', 'DA', 'CR', 'WE', 'DU'], -900, -400, 'chippings, cracks, lost stones, oil, dust')
    for e, i, o in ((D1, 'D1', 'RGB'), (D2, 'D2', 'RGB'), (W1, 'W1', 'RGBA'), (W2, 'W2', 'RGBA'), (K, 'K', ''), (col, 'C', ''), (P['DA'], 'DA', ''), (P['CR'], 'CR', ''), (P['WE'], 'WE', ''), (P['DU'], 'DU', '')): wire(e, c, i, o)
    nn = cu(m, 'float3 b = float3(0.4226 * B.x + 0.9063 * B.y, -0.9063 * B.x + 0.4226 * B.y, B.z); float3 n = lerp(A, b, K.x); n.xy *= NA; return normalize(n);', 'CMOT_FLOAT3', ['A', 'B', 'K', 'NA'], -900, 0, 'relief; the turned copy turned back')
    for e, i, o in ((N1, 'A', 'RGB'), (N2, 'B', 'RGB'), (K, 'K', ''), (P['NA'], 'NA', '')): wire(e, nn, i, o)
    r = cu(m, 'return saturate(R - 0.22 * saturate(W1.b + W2.b) * WE + 0.06 * (0.5 * (W1.a + W2.a) - 0.5));', 'CMOT_FLOAT1', ['R', 'W1', 'W2', 'WE'], -900, 300, 'oil shines a little')
    for e, i, o in ((P['R'], 'R', ''), (W1, 'W1', 'RGBA'), (W2, 'W2', 'RGBA'), (P['WE'], 'WE', '')): wire(e, r, i, o)
    sky = s(m, 'Sky', 1.0, -500, 450); prop(sky, 'MP_AMBIENT_OCCLUSION'); prop(c, 'MP_BASE_COLOR'); prop(nn, 'MP_NORMAL'); prop(r, 'MP_ROUGHNESS'); t.finish_material(m, TARMAC, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    import rain_r1 as RN; say('rain on it:', RN.wet_parent(t, TARMAC, unreal.load_asset(RN.HOME + '/MPC_Town_Night'), 1.0)); E.save_asset(TARMAC, only_if_is_dirty=False); say('made', TARMAC); return m
CONC = DEST + '/M_T4_Concrete'; CONCRETE = ('g_kerb', 'g_kerb_low', 'g_cover_conc', 'k_step', 'k_sill', 'nb_concpost', 'ci_concrete', 'om_concrete', 'st_concrete', 'sw_conc', 'sw_paleconc', 'sw_buffconc', 'g_edge')          # plain colours so far: kerbs, steps, sills, posts, subway walls
def concrete():
    """plain concrete with sand, small holes, dust and spots; laid on from above or from the side, whichever way the face looks"""
    t = _t()
    if E.does_asset_exist(CONC): return unreal.load_asset(CONC)
    m = AT.create_asset('M_T4_Concrete', DEST, unreal.Material, unreal.MaterialFactoryNew()); n, s, cu, wire, prop = t.node, t.scalar, t.custom, t.wire, t.to_property; wrap = t.enum('SamplerSourceMode', 'SSM_WRAP_WORLD_GROUP_SETTINGS')
    wp = n(m, 'MaterialExpressionWorldPosition', -2200, 0); no = n(m, 'MaterialExpressionVertexNormalWS', -2200, 200); p = cu(m, 'float l = length(N.xy); float2 side = float2(dot(WP.xy, float2(-N.y, N.x)) / max(l, 0.001), WP.z); return (abs(N.z) > 0.6 ? WP.xy : side) / 100.0;', 'CMOT_FLOAT2', ['WP', 'N'], -1950, 0, 'metres on the face'); wire(wp, p, 'WP'); wire(no, p, 'N'); X = []
    for nm, f, smp, div, y in (('Grain', 'Grain_D', 'SAMPLERTYPE_LINEAR_COLOR', .8, -300), ('GrainNormal', 'Grain_N', 'SAMPLERTYPE_NORMAL', .8, 0), ('Wear', 'Wear', 'SAMPLERTYPE_LINEAR_COLOR', 10.24, 300)):
        u = cu(m, 'return P / %.2f;' % div, 'CMOT_FLOAT2', ['P'], -1700, y, 'repeats'); wire(p, u, 'P'); e = t.texture_param(m, nm, unreal.load_asset(DEST + '/T_GD_' + f), smp, -1450, y); wire(u, e, 'UVs'); X.append(e)
        if wrap is not None: t.setp(e, 'sampler_source', wrap)
    K = cu(m, t._NOISE + 'S s; float2 m = WP.xy / 100.0; return 0.84 + 0.32 * (s.n(m * 0.31) * 0.6 + s.n(m * 1.7 + 4.0) * 0.4);', 'CMOT_FLOAT1', ['WP'], -1450, 600, 'slow change of tone'); wire(wp, K, 'WP')
    col = t.vector(m, 'Colour', (.185, .178, .162), -1100, -400); g, d, r = s(m, 'GrainAmount', 1.0, -1100, -250), s(m, 'WearAmount', 1.0, -1100, -150), s(m, 'Roughness', .9, -1100, 400)
    c = cu(m, 'return C * lerp(float3(1.0, 1.0, 1.0), G * 4.0, A) * (1.0 + (W.a - 0.54) * 0.40 * D) * (1.0 - 0.40 * D * W.b) * (1.0 - 0.16 * D * W.g) * (1.0 - 0.35 * D * W.r) * K;', 'CMOT_FLOAT3', ['C', 'G', 'W', 'A', 'D', 'K'], -700, -200, 'grain, dust, spots, hair cracks')
    for e, i, o in ((col, 'C', ''), (X[0], 'G', 'RGB'), (X[2], 'W', 'RGBA'), (g, 'A', ''), (d, 'D', ''), (K, 'K', '')): wire(e, c, i, o)
    q = cu(m, 'return normalize(float3(G.xy * A, G.z));', 'CMOT_FLOAT3', ['G', 'A'], -700, 100, 'relief'); wire(X[1], q, 'G', 'RGB'); wire(g, q, 'A'); sky = s(m, 'Sky', 1.0, -500, 450); prop(sky, 'MP_AMBIENT_OCCLUSION'); prop(c, 'MP_BASE_COLOR'); prop(q, 'MP_NORMAL'); prop(r, 'MP_ROUGHNESS'); t.finish_material(m, CONC, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    import rain_r1 as RN; RN.wet_parent(t, CONC, unreal.load_asset(RN.HOME + '/MPC_Town_Night'), 1.0); E.save_asset(CONC, only_if_is_dirty=False); say('made', CONC); return m
def grain(path):
    """a fine grain on top of the picture: brick, tiles, blocks, slabs"""
    t = _t(); m = unreal.load_asset(path)
    if m is None or 'GrainAmount' in [str(q) for q in MEL.get_scalar_parameter_names(m)]: return False
    P = unreal.MaterialProperty; a, b = MEL.get_material_property_input_node(m, P.MP_BASE_COLOR), MEL.get_material_property_input_node(m, P.MP_NORMAL)
    if not a or not b: return False
    ao, bo = (str(MEL.get_material_property_input_node_output_name(m, q)) for q in (P.MP_BASE_COLOR, P.MP_NORMAL)); wrap = t.enum('SamplerSourceMode', 'SSM_WRAP_WORLD_GROUP_SETTINGS')
    uv = t.node(m, 'MaterialExpressionTextureCoordinate', 900, 900); u = t.custom(m, 'return UV / 0.8;', 'CMOT_FLOAT2', ['UV'], 1050, 900, 'grain: 0.8 m'); t.wire(uv, u, 'UV'); E_ = []
    for nm, f, smp, y in (('Grain', 'Grain_D', 'SAMPLERTYPE_LINEAR_COLOR', 800), ('GrainNormal', 'Grain_N', 'SAMPLERTYPE_NORMAL', 1050)):
        e = t.texture_param(m, nm, unreal.load_asset(DEST + '/T_GD_' + f), smp, 1250, y); t.wire(u, e, 'UVs'); E_.append(e)
        if wrap is not None: t.setp(e, 'sampler_source', wrap)
    ga, gn = t.scalar(m, 'GrainAmount', .85, 1250, 1300), t.scalar(m, 'GrainRelief', .8, 1250, 1400)
    c = t.custom(m, 'return C * lerp(float3(1.0, 1.0, 1.0), G * 4.0, A);', 'CMOT_FLOAT3', ['C', 'G', 'A'], 1600, 700, 'grain in the colour'); t.wire(a, c, 'C', ao); t.wire(E_[0], c, 'G', 'RGB'); t.wire(ga, c, 'A'); t.to_property(c, 'MP_BASE_COLOR')
    n = t.custom(m, 'return normalize(float3(N.xy + G.xy * A, N.z));', 'CMOT_FLOAT3', ['N', 'G', 'A'], 1600, 950, 'grain in the relief'); t.wire(b, n, 'N', bo); t.wire(E_[1], n, 'G', 'RGB'); t.wire(gn, n, 'A'); t.to_property(n, 'MP_NORMAL')
    MEL.recompile_material(m); E.save_asset(path, only_if_is_dirty=False); return True
FLAT = re.compile(r'(pave|paving|slab|sett|flag(?!white|blue|red)|tarmac|path|step|platform|_conc$|concrete|kerb)')          # paving of the landmarks (The Lexicon, station, South Hill Park ...)
def floors(path):
    """grain, dust and spots on the landmarks' paving, laid over the ground from above; walls keep GroundAmount = 0"""
    t = _t(); m = unreal.load_asset(path)
    if m is None or 'GroundAmount' in [str(q) for q in MEL.get_scalar_parameter_names(m)]: return False
    P = unreal.MaterialProperty; a, b = MEL.get_material_property_input_node(m, P.MP_BASE_COLOR), MEL.get_material_property_input_node(m, P.MP_NORMAL)
    if not a or not b: return False
    ao, bo = (str(MEL.get_material_property_input_node_output_name(m, q)) for q in (P.MP_BASE_COLOR, P.MP_NORMAL)); wrap = t.enum('SamplerSourceMode', 'SSM_WRAP_WORLD_GROUP_SETTINGS'); wp = t.node(m, 'MaterialExpressionWorldPosition', 1000, 900); E_ = []
    for nm, f, smp, div, y in (('Grain', 'Grain_D', 'SAMPLERTYPE_LINEAR_COLOR', 80.0, 800), ('GrainNormal', 'Grain_N', 'SAMPLERTYPE_NORMAL', 80.0, 1050), ('Wear', 'Wear', 'SAMPLERTYPE_LINEAR_COLOR', 1024.0, 1300)):
        u = t.custom(m, 'return WP.xy / %.1f;' % div, 'CMOT_FLOAT2', ['WP'], 1150, y, 'from above, in metres'); t.wire(wp, u, 'WP'); e = t.texture_param(m, nm, unreal.load_asset(DEST + '/T_GD_' + f), smp, 1350, y); t.wire(u, e, 'UVs'); E_.append(e)
        if wrap is not None: t.setp(e, 'sampler_source', wrap)
    ga = t.scalar(m, 'GroundAmount', 0.0, 1350, 1550); c = t.custom(m, 'return C * lerp(float3(1.0, 1.0, 1.0), G * 4.0, A) * (1.0 + (W.a - 0.54) * 0.32 * A) * (1.0 - 0.45 * A * W.b) * (1.0 - 0.12 * A * W.g);', 'CMOT_FLOAT3', ['C', 'G', 'W', 'A'], 1700, 700, 'grain, dust and spots')
    t.wire(a, c, 'C', ao); t.wire(E_[0], c, 'G', 'RGB'); t.wire(E_[2], c, 'W', 'RGBA'); t.wire(ga, c, 'A'); t.to_property(c, 'MP_BASE_COLOR')
    n = t.custom(m, 'return normalize(float3(N.xy + G.xy * A * 0.8, N.z));', 'CMOT_FLOAT3', ['N', 'G', 'A'], 1700, 1000, 'grain in the relief'); t.wire(b, n, 'N', bo); t.wire(E_[1], n, 'G', 'RGB'); t.wire(ga, n, 'A'); t.to_property(n, 'MP_NORMAL')
    MEL.recompile_material(m); E.save_asset(path, only_if_is_dirty=False); return True
def places():
    """the landmarks' own materials: (material, package)"""
    R = unreal.AssetRegistryHelpers.get_asset_registry(); R.scan_paths_synchronous(['/Game/Bracknell_v3'], False); L = []
    for d in R.get_assets_by_path('/Game/Bracknell_v3', recursive=True):
        r = re.match(r'/Game/Bracknell_v3/.+/Materials/MI_LM_(\w+)$', str(d.package_name))
        if r: L.append((r.group(1), str(d.package_name)))
    return sorted(L)
def paving():
    n = 0; par = set()
    for k, p in places():
        if not FLAT.search(k) or 'crossing' in k: continue
        a = unreal.load_asset(p); q = a.get_editor_property('parent') if isinstance(a, unreal.MaterialInstanceConstant) else None
        if q is None or q.get_name() != 'M_LM_Baked': continue
        qp = unreal.SystemLibrary.get_path_name(q).split('.')[0]
        if qp not in par: par.add(qp); floors(qp)
        if MEL.get_material_instance_scalar_parameter_value(a, 'GroundAmount') > .5: continue
        MEL.set_material_instance_scalar_parameter_value(a, 'GroundAmount', 1.0); MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); n += 1
        if n % 30 == 29: unreal.SystemLibrary.collect_garbage()
    say('paving of landmarks', n, 'parents', len(par))
def sets():
    """my own surfaces in all the sets the town uses: (surface, package)"""
    R = unreal.AssetRegistryHelpers.get_asset_registry(); R.scan_paths_synchronous(['/Game/Bracknell_v3/Houses'], True); L = []
    for d in R.get_assets_by_path('/Game/Bracknell_v3/Houses', recursive=True):
        r = re.match(r'/Game/Bracknell_v3/Houses/(?:Houses|Places)_\w+/Materials/MI_House_(\w+)$', str(d.package_name))
        if r: L.append((r.group(1), str(d.package_name)))
    return sorted(L)
def apply(walls=True):
    M = tarmac(); Q = concrete(); old = json.load(open(BEFORE)) if os.path.isfile(BEFORE) else {}; n = 0; par = set(); L = sets(); say('surfaces in the sets', len(L))
    for k, p in L:
        if k in T:
            a = unreal.load_asset(p); q = a.get_editor_property('parent'); qp = unreal.SystemLibrary.get_path_name(q).split('.')[0] if q else ''
            if qp == TARMAC: continue
            kind, da, na, cr, we, du, col = T[k]; old[p] = qp; json.dump(old, open(BEFORE, 'w'), indent=0)
            if col is None: v = MEL.get_material_instance_vector_parameter_value(a, 'Colour'); col = (v.r, v.g, v.b) if v and v.r + v.g + v.b > 0.02 else (.085, .082, .078)
            MEL.set_material_instance_parent(a, M); MEL.set_material_instance_vector_parameter_value(a, 'Colour', unreal.LinearColor(col[0], col[1], col[2], 1.0))
            for pn, f in (('Detail', kind + '_D'), ('DetailNormal', kind + '_N')): MEL.set_material_instance_texture_parameter_value(a, pn, unreal.load_asset(DEST + '/T_GD_' + f))
            for pn, v in (('DetailAmount', da), ('DetailNormalAmount', na), ('CrackAmount', cr), ('WearAmount', we), ('DustAmount', du), ('Wets', 1.0)): MEL.set_material_instance_scalar_parameter_value(a, pn, float(v))
            MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); n += 1
        elif k in CONCRETE:
            a = unreal.load_asset(p); q = a.get_editor_property('parent') if isinstance(a, unreal.MaterialInstanceConstant) else None; qp = unreal.SystemLibrary.get_path_name(q).split('.')[0] if q else ''
            if not qp or qp == CONC or qp.endswith(('M_House_Textured', 'M_House_Paint')): continue          # has a picture: gets the grain with the walls
            old[p] = qp; json.dump(old, open(BEFORE, 'w'), indent=0); MEL.set_material_instance_parent(a, Q); MEL.set_material_instance_scalar_parameter_value(a, 'Wets', 1.0 if k.startswith(('g_', 'k_step', 'k_sill')) else 0.0); MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); n += 1
        elif walls and GRAINY.match(k): par.add(re.sub(r'/MI_House_\w+$', '/M_House_Textured', p))
        if n % 30 == 29: unreal.SystemLibrary.collect_garbage()
    say('tarmac surfaces changed', n); g = 0
    for p in sorted(par):
        if E.does_asset_exist(p) and isinstance(unreal.load_asset(p), unreal.Material): g += bool(grain(p)); unreal.SystemLibrary.collect_garbage()
    say('parents with grain', g, 'of', len(par))
def back():
    """the tarmac as it was before"""
    old = json.load(open(BEFORE))
    for p, q in old.items():
        if p.startswith('tex '):
            a = unreal.load_asset(p[4:])
            for pn, v in zip(('Color', 'Normal'), q): v and MEL.set_material_instance_texture_parameter_value(a, pn, unreal.load_asset(v))
            MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); continue
        a = unreal.load_asset(p); MEL.set_material_instance_parent(a, unreal.load_asset(q)); MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False)
    say('put back', len(old))
if __name__ == '__main__' or (len(sys.argv) > 1 and sys.argv[-1] in ('make', 'apply', 'back')):
    J = sys.argv[-1] if len(sys.argv) > 1 else ''
    if J in ('make', 'apply'): textures(); bricks(); tarmac(); concrete()
    if J == 'apply': apply(); paving(); walls()
    if J == 'back': back()
    if J: say('DONE', J)
