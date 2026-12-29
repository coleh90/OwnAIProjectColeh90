"""Every road in its own true tone: tarmac for v4.3.      Claude, 26 December 2026, for Project Bracknell.
Until v4.2 all roads were one grey.  Now each spot takes its tone from the laser survey of January 2020 (tone_maps.py: fresh tarmac dark, old tarmac pale), the hue of the pale stretches from what Street View shows (buff or red-brown chippings, worn through to grey),
silt and leaves gather along the kerbs and under trees, moss at the backs of the footways.  Pictures: Data/Incoming/Claude_2026-12-24/tone_v1/out (T_Tone_A/C/F_<square>.png, tone_squares.json) and ground_tex (T_GD_Leaves_C, _R).
In my hidden editor with the newest map open:   import ground_r3 as G; G.run()    G.state()        new files only, in HOME; only pieces of the newest map are told to wear them"""
import importlib, json, os, re, sys, time, unreal
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
import ground_r1 as R, ground_r2 as G2, bracknell_map_r2 as m
MEL, E, AT = R.MEL, R.E, R.AT; HOME = '/Game/Bracknell_v3/Town_v4_3/Ground'; SRC = os.path.join(os.path.dirname(HERE), 'tone_v1', 'out'); TARMAC = HOME + '/M_T43_Tarmac_b'; MPC = HOME + '/MPC_Ground'
CAR = ('g_road', 'g_service', 'g_parking', 'g_patch_a', 'g_patch_b'); FOOT = ('g_pavement', 'g_footpath', 'g_drive_tarmac'); LAYERS = CAR + FOOT
LEAVES = .45          # summer: what the sweeper left; winter: 1 (walk script)
ROUND = open(os.path.join(SRC, 'round.txt')).read().strip() if os.path.exists(os.path.join(SRC, 'round.txt')) else ''          # the hues are looked up bit by bit: each round of pictures gets names of its own
S = dict(squares={})
def folder(p):
    if not E.does_directory_exist(p): E.make_directory(p)
def picture(name, path, dest, kind):
    p = dest + '/' + name
    if not E.does_asset_exist(p):
        k = unreal.AssetImportTask()
        for a, b in dict(filename=path, destination_path=dest, destination_name=name, automated=True, save=False, replace_existing=False).items(): k.set_editor_property(a, b)
        AT.import_asset_tasks([k]); x = unreal.load_asset(p)
        if x is None: raise RuntimeError('picture not imported: ' + path)
        C = unreal.TextureCompressionSettings; x.set_editor_property('srgb', kind == 'color'); x.set_editor_property('compression_settings', C.TC_BC7 if kind == 'map' else C.TC_DEFAULT); x.set_editor_property('compression_no_alpha', kind != 'map')
        if kind == 'map':
            for a, b in (('address_x', unreal.TextureAddress.TA_CLAMP), ('address_y', unreal.TextureAddress.TA_CLAMP)): x.set_editor_property(a, b)
        E.save_loaded_asset(x, only_if_is_dirty=False)
    return unreal.load_asset(p)
def collection():
    if not E.does_asset_exist(MPC):
        c = AT.create_asset('MPC_Ground', HOME, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); L = []
        for n, v in (('Leaves', LEAVES), ('Moss', 1.0)): q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', v); L.append(q)
        c.set_editor_property('scalar_parameters', L); E.save_asset(MPC, only_if_is_dirty=False)
    return unreal.load_asset(MPC)
def pictures():
    folder(HOME); folder(HOME + '/Tone'); folder(HOME + '/MI'); D = json.load(open(os.path.join(SRC, 'tone_squares.json'))); n = 0
    for f, k in (('T_GD_Leaves_C', 'color'), ('T_GD_Leaves_R', 'linear')): picture(f, os.path.join(HERE, 'ground_tex', f + '.png'), HOME, k)
    for q in D:
        a, b, f = (picture('T_Tone_%s_%s%s' % (c, q['square'], ROUND), os.path.join(SRC, 'T_Tone_%s_%s.png' % (c, q['square'])), HOME + '/Tone', 'map') for c in 'ACF'); S['squares'][q['square']] = (a, b, float(q['x_ue_cm']), float(q['y_ue_cm']) - 102400.0, f); n += 1; yield
    collection(); m.say('tone: %d squares' % n)
BLOCK = (.2317, .1753, .1294)          # the mean of the picture of blocks: divided out, so that only the difference from block to block is left
TONE = ('S s; float2 m = WP.xy / 100.0; float n1 = s.n(m * 0.55) * 0.6 + s.n(m * 2.1 + 3.0) * 0.4;'          # n1: patches of a metre or two
        ' float b = max(10.0 + 120.0 * lerp(A.g, A.r, Car), 14.0); float a = lerp(0.082 * pow(b / 52.0, 0.32), 0.0825 * pow(b / 37.0, 0.70), Car) * Tint; float3 grey = a * lerp(float3(1.0, 1.0, 0.985), float3(1.03, 1.0, 0.955), Car);'          # carriageway: laser 37 = the middle of the town's roads = the tarmac of v4.2.  Footways: moss and dust look pale to the laser and dark to the eye, so their tone follows it only a little
        ' float h = saturate(B.r + B.g); float blk = smoothstep(0.4, 0.6, B.a); float3 hue = (B.r * float3(1.24, 1.0, 0.74) + B.g * float3(1.46, 0.92, 0.74)) / max(h, 0.001); float w = h * saturate((n1 - 0.26) * 3.4); float3 chip = lerp(grey * lerp(1.0, 0.72, h), a * 1.08 * hue, w);'          # chippings, worn through to the grey below
        ' float bb = lerp(0.115, 0.0825 * pow(b / 37.0, 0.70), Car); float3 stone = bb * 1.10 * lerp(float3(1.0, 1.0, 0.97), hue, h) * lerp(0.9, 1.1, n1) * P / float3(0.2317, 0.1753, 0.1294); return float4(lerp(chip, stone, blk), blk);')          # blocks: every one a little different
DIRT = ('S s; float2 m = WP.xy / 100.0; float sd = B.b * 4.0 - 1.0; float t = A.a; float n2 = s.n(m * 1.3 + 11.0) * 0.55 + s.n(m * 4.7 + 5.0) * 0.45; float p = s.n(m * 0.21 + 2.0) * 0.6 + s.n(m * 0.55 + 7.0) * 0.4;'
        ' float g = smoothstep(0.46, 0.05, sd + (n2 - 0.5) * 0.34) * lerp(0.45, 1.0, t);'          # silt along the kerb
        ' float e = smoothstep(0.36, 0.02, sd + (n2 - 0.5) * 0.22); float dens = e * smoothstep(0.30, 0.68, p + 0.30 * t) * lerp(0.62, 1.25, t) + t * 0.11 * smoothstep(0.35, 0.75, p) + 0.006; dens = saturate(dens * L * lerp(0.55, 1.0, Car));'          # leaves: blown to the kerb, under branches everywhere a few
        ' float moss = (1.0 - Car) * M * smoothstep(0.24, 0.02, sd + (n2 - 0.5) * 0.24) * smoothstep(0.42, 0.70, p + 0.28 * t) * 0.8 + Car * M * t * 0.25 * smoothstep(0.30, 0.02, sd + (n2 - 0.5) * 0.2) * smoothstep(0.5, 0.75, p); return float4(g, dens, saturate(moss), sd);')
def tarmac():
    if E.does_asset_exist(TARMAC): return unreal.load_asset(TARMAC)
    t = R._t(); M = AT.create_asset('M_T43_Tarmac_b', HOME, unreal.Material, unreal.MaterialFactoryNew()); g = lambda n: unreal.load_asset(R.DEST + '/T_GD_' + n); n, s, cu, wire, prop = t.node, t.scalar, t.custom, t.wire, t.to_property; wrap = t.enum('SamplerSourceMode', 'SSM_WRAP_WORLD_GROUP_SETTINGS'); clamp = t.enum('SamplerSourceMode', 'SSM_CLAMP_WORLD_GROUP_SETTINGS')
    uv = n(M, 'MaterialExpressionTextureCoordinate', -2600, 0); wp = n(M, 'MaterialExpressionWorldPosition', -2600, 300); one = next(iter(S['squares'].values()))
    U = [cu(M, 'return UV / 1.28;', 'CMOT_FLOAT2', ['UV'], -2300, -500, 'chippings: 1.28 m'), cu(M, R.ROT % (.93 / 1.28), 'CMOT_FLOAT2', ['UV'], -2300, -350, 'the same turned, so that no repeat shows'), cu(M, 'return UV / 10.24;', 'CMOT_FLOAT2', ['UV'], -2300, -200, 'wear: 10.24 m'),
         cu(M, 'float2 p = UV; return float2(0.7880 * p.x + 0.6157 * p.y, -0.6157 * p.x + 0.7880 * p.y) * %.5f + float2(0.37, 0.11);' % (.71 / 10.24), 'CMOT_FLOAT2', ['UV'], -2300, -50, 'wear once more, turned and larger')]
    for q in U: wire(uv, q, 'UV')
    corner = t.vector(M, 'Corner', (one[2], one[3], 0.), -2600, 600); sq = cu(M, 'return (WP.xy - C.xy) / 102400.0;', 'CMOT_FLOAT2', ['WP', 'C'], -2300, 550, 'place in the square'); wire(wp, sq, 'WP'); wire(corner, sq, 'C', 'RGB'); lu = cu(M, 'float2 p = WP.xy / 100.0; return float2(p.x * 0.9553 - p.y * 0.2955, p.x * 0.2955 + p.y * 0.9553) / 2.56;', 'CMOT_FLOAT2', ['WP'], -2300, 750, 'leaves: 2.56 m'); wire(wp, lu, 'WP')
    bu = cu(M, 'return UV / 2.8284;', 'CMOT_FLOAT2', ['UV'], -2300, 950, 'blocks: 2.83 m, laid at 45 degrees'); wire(uv, bu, 'UV')
    def pic(tx, pn, smp, u, y, mode=wrap):
        e = t.texture_param(M, pn, tx, smp, -1950, y); wire(u, e, 'UVs')
        if mode is not None: t.setp(e, 'sampler_source', mode)
        return e
    L = 'SAMPLERTYPE_LINEAR_COLOR'; D1, D2 = pic(g('Stones_D'), 'Detail', L, U[0], -700), pic(g('Stones_D'), 'Detail', L, U[1], -480); N1, N2 = pic(g('Stones_N'), 'DetailNormal', 'SAMPLERTYPE_NORMAL', U[0], -260), pic(g('Stones_N'), 'DetailNormal', 'SAMPLERTYPE_NORMAL', U[1], -40); W1, W2 = pic(g('Wear'), 'Wear', L, U[2], 180), pic(g('Wear'), 'Wear', L, U[3], 400)
    TA, TB = pic(one[0], 'ToneA', L, sq, 620, clamp), pic(one[1], 'ToneB', L, sq, 840, clamp); PB, NB = pic(unreal.load_asset(R.DEST + '/Bricks/T_BR_g_road_block_D'), 'Blocks', 'SAMPLERTYPE_COLOR', bu, 1700), pic(unreal.load_asset(R.DEST + '/Bricks/T_BP_Blocks_N'), 'BlocksRelief', 'SAMPLERTYPE_NORMAL', bu, 1920); LC, LR = pic(unreal.load_asset(HOME + '/T_GD_Leaves_C'), 'LeafColour', 'SAMPLERTYPE_COLOR', lu, 1060), pic(unreal.load_asset(HOME + '/T_GD_Leaves_R'), 'LeafRank', L, lu, 1280)
    K = cu(M, t._NOISE + 'S s; float2 m = WP.xy / 100.0; float M = saturate((s.n(m * 0.9) * 0.7 + s.n(m * 2.1 + 3.0) * 0.3) * 6.0 - 2.5); float b = s.n(m * 0.045) * 0.7 + s.n(m * 0.11 + 9.0) * 0.3;'
           ' float slow = 0.95 + 0.10 * (s.n(m * 0.12) * 0.7 + s.n(m * 0.35 + 5.0) * 0.3); return float4(M, saturate(b * 9.0 - 4.2), saturate(4.2 - b * 9.0), slow);', 'CMOT_FLOAT4', ['WP'], -1950, 1500, 'which copy, where cracks are, slow change of tone'); wire(wp, K, 'WP')
    P = {k: s(M, nm, v, -1500, y) for k, nm, v, y in (('DA', 'DetailAmount', 1.0, -380), ('NA', 'DetailNormalAmount', 1.0, -300), ('CR', 'CrackAmount', 1.0, -220), ('WE', 'WearAmount', 1.0, -140), ('DU', 'DustAmount', 1.0, -60), ('R', 'Roughness', .88, 20), ('CA', 'Carriageway', 1.0, 100), ('TI', 'Tint', 1.0, 180))}
    CO = collection(); le, mo = (n(M, 'MaterialExpressionCollectionParameter', -1500, y, collection=CO, parameter_name=k) for k, y in (('Leaves', 260), ('Moss', 340)))
    col = cu(M, t._NOISE + TONE, 'CMOT_FLOAT4', ['WP', 'A', 'B', 'Car', 'Tint', 'P'], -1200, 600, 'the tone the laser saw, the hue of the chippings'); dirt = cu(M, t._NOISE + DIRT, 'CMOT_FLOAT4', ['WP', 'A', 'B', 'Car', 'L', 'M'], -1200, 850, 'silt, leaves, moss, way to the edge')
    for x in (col, dirt): wire(wp, x, 'WP'); wire(TA, x, 'A', 'RGBA'); wire(TB, x, 'B', 'RGBA'); wire(P['CA'], x, 'Car')
    wire(PB, col, 'P', 'RGB'); wire(P['TI'], col, 'Tint'); wire(le, dirt, 'L'); wire(mo, dirt, 'M'); leaf = cu(M, 'return smoothstep(1.0 - D.y - 0.03, 1.0 - D.y + 0.03, R.r) * step(0.004, D.y) * step(0.02, R.r);', 'CMOT_FLOAT1', ['D', 'R'], -900, 1000, 'where a leaf lies'); wire(dirt, leaf, 'D'); wire(LR, leaf, 'R', 'RGB')
    c = cu(M, 'float k = C.a; float3 d = lerp(float3(1.0, 1.0, 1.0), lerp(D1, D2, K.x) * 4.0, DA * (1.0 - k) * 0.85); float old = saturate((dot(C.rgb, float3(0.33, 0.34, 0.33)) - 0.055) * 14.0) * (1.0 - k); float cr = saturate(max(W1.r * K.y, W2.r * K.z) * CR * lerp(0.15, 1.0, old)); float du = 0.5 * (W1.a + W2.a);'
           ' float f = (1.0 + (du - 0.54) * 0.36 * DU) * (1.0 - 0.20 * WE * W1.g * old) * (1.0 - 0.5 * WE * saturate(W1.b + W2.b)) * (1.0 - 0.74 * cr) * K.w; float3 q = C.rgb * d * f * lerp(float3(1.0, 1.0, 1.0), float3(1.04, 1.0, 0.93), saturate(du * DU));'
           ' q = lerp(q, float3(0.118, 0.098, 0.072) * lerp(0.8, 1.2, du), 0.55 * D.x); q = lerp(q, float3(0.040, 0.052, 0.020) * lerp(0.7, 1.3, du), 0.85 * D.z); float g = dot(LC, float3(0.35, 0.5, 0.15)); return lerp(q * lerp(1.0, 0.72, saturate(D.y * 0.5)), lerp(float3(g, g, g), LC, 0.72) * 0.80, V);',
           'CMOT_FLOAT3', ['D1', 'D2', 'W1', 'W2', 'K', 'C', 'DA', 'CR', 'WE', 'DU', 'D', 'LC', 'V'], -600, -400, 'chippings, cracks, lost stones, oil, dust, silt, moss, leaves')
    for e, i, o in ((D1, 'D1', 'RGB'), (D2, 'D2', 'RGB'), (W1, 'W1', 'RGBA'), (W2, 'W2', 'RGBA'), (K, 'K', ''), (col, 'C', ''), (P['DA'], 'DA', ''), (P['CR'], 'CR', ''), (P['WE'], 'WE', ''), (P['DU'], 'DU', ''), (dirt, 'D', ''), (LC, 'LC', 'RGB'), (leaf, 'V', '')): wire(e, c, i, o)
    nn = cu(M, 'float3 b = float3(0.4226 * B.x + 0.9063 * B.y, -0.9063 * B.x + 0.4226 * B.y, B.z); float3 n = lerp(lerp(A, b, K.x), Q, C.a); n.xy *= lerp(NA, 1.0, C.a) * (1.0 - 0.65 * V) * (1.0 - 0.4 * D.x); return normalize(n);', 'CMOT_FLOAT3', ['A', 'B', 'K', 'NA', 'V', 'D', 'Q', 'C'], -600, 0, 'relief; the turned copy turned back')
    for e, i, o in ((N1, 'A', 'RGB'), (N2, 'B', 'RGB'), (K, 'K', ''), (P['NA'], 'NA', ''), (leaf, 'V', ''), (dirt, 'D', ''), (NB, 'Q', 'RGB'), (col, 'C', '')): wire(e, nn, i, o)
    r = cu(M, 'return lerp(saturate(R - 0.22 * saturate(W1.b + W2.b) * WE + 0.06 * (0.5 * (W1.a + W2.a) - 0.5)), 0.78, V);', 'CMOT_FLOAT1', ['R', 'W1', 'W2', 'WE', 'V'], -600, 300, 'oil shines a little')
    for e, i, o in ((P['R'], 'R', ''), (W1, 'W1', 'RGBA'), (W2, 'W2', 'RGBA'), (P['WE'], 'WE', ''), (leaf, 'V', '')): wire(e, r, i, o)
    sky = s(M, 'Sky', 1.0, -200, 450); prop(sky, 'MP_AMBIENT_OCCLUSION'); prop(c, 'MP_BASE_COLOR'); prop(nn, 'MP_NORMAL'); prop(r, 'MP_ROUGHNESS'); t.finish_material(M, TARMAC, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'))
    import rain_r1 as RN; m.say('tarmac made; rain on it: %s' % RN.wet_parent(t, TARMAC, unreal.load_asset(RN.HOME + '/MPC_Town_Night'), 1.0)); E.save_asset(TARMAC, only_if_is_dirty=False); return M
def instance(k, sq):
    """this layer's tarmac on this square of a kilometre"""
    p = HOME + '/MI/MI_T43_%s_%s%s' % (k, sq, ROUND)
    if E.does_asset_exist(p): return unreal.load_asset(p)
    a = AT.create_asset('MI_T43_%s_%s%s' % (k, sq, ROUND), HOME + '/MI', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(a, tarmac()); f, da, na, cr, we, du, _ = R.T[k]; A, B, x, y, F_ = S['squares'][sq]; B = B if k in CAR else F_; tx, num = MEL.set_material_instance_texture_parameter_value, MEL.set_material_instance_scalar_parameter_value
    tx(a, 'Detail', unreal.load_asset(R.DEST + '/T_GD_' + f + '_D')); tx(a, 'DetailNormal', unreal.load_asset(R.DEST + '/T_GD_' + f + '_N')); tx(a, 'ToneA', A); tx(a, 'ToneB', B); MEL.set_material_instance_vector_parameter_value(a, 'Corner', unreal.LinearColor(x, y, 0.0, 0.0))
    for n_, v in (('DetailAmount', da), ('DetailNormalAmount', na), ('CrackAmount', cr), ('WearAmount', we), ('DustAmount', du), ('Wets', 1.0), ('Carriageway', 1.0 if k in CAR else 0.0), ('Tint', .80 if k == 'g_patch_a' else 1.10 if k == 'g_patch_b' else 1.0)): num(a, n_, float(v))
    o = a.get_editor_property('base_property_overrides'); o.set_editor_property('override_two_sided', True); o.set_editor_property('two_sided', True); a.set_editor_property('base_property_overrides', o); MEL.update_material_instance(a); E.save_loaded_asset(a, only_if_is_dirty=False); return a
WHICH = re.compile(r'/Materials/MI_House_(\w+)$')
def remap():
    """tells every piece of the open map: tarmac in the square's own tone (ground_r3), everything else as ground_r2 does"""
    if not S['squares']:
        for _ in pictures(): yield
    tarmac(); yield
    if not E.does_directory_exist(G2.D): E.make_directory(G2.D)
    R.tarmac(); R.concrete(); f = os.path.join(R.TEX, 'bricks'); F = {q[len('T_BR_'):-len('_D.jpg')] for q in os.listdir(f) if q.endswith('_D.jpg')}; M = {}; n = c = 0; P = G2.pieces(); odd = set(); done = set()
    for j, a in enumerate(P):
        s = a.static_mesh_component; sm = s.get_editor_property('static_mesh'); hit = 0; ov = list(s.get_editor_property('override_materials')); q = re.search(r'E(\d+)_N(\d+)', a.get_actor_label()); sq = 'E%d_N%d' % (int(q.group(1)) // 1000, int(q.group(2)) // 1000) if q else ''
        if sm is None: continue
        k = len(sm.get_editor_property('static_materials'))
        for i in range(k):
            mm = sm.get_material(i); p = G2.path(mm); w_ = WHICH.search(p); lay = w_.group(1) if w_ else ''; key = (p, sq if lay in LAYERS else '')
            if key not in M:
                if lay in LAYERS and sq in S['squares']: M[key] = instance(lay, sq); done.add(lay)
                else: M[key] = G2.better(mm, F) if p else None
                if lay in LAYERS and sq not in S['squares']: odd.add(a.get_actor_label())
            w = M[key]; now = ov[i] if i < len(ov) else None
            if (w is None and now is None) or G2.path(w) == G2.path(now): continue
            if not hit: a.modify(); s.modify()
            s.set_material(i, w); hit += 1
        if len(ov) > k: a.modify(); s.modify(); s.set_editor_property('override_materials', list(s.get_editor_property('override_materials'))[:k]); hit += 1
        if hit: n += 1; c += hit
        if j % 60 == 59: yield
    m.say('tone: %d surfaces from %d materials, layers %s; pieces changed %d, places %d; without a square: %s' % (len({G2.path(x) for x in M.values() if x}), len(M), sorted(done), n, c, sorted(odd)[:4])); m.save_some(); yield
m.STEPS.update(tone_pictures=pictures, tone=remap)
def run(only=('tone_pictures', 'tone')): m.go('tone', only=only)
state = m.state
