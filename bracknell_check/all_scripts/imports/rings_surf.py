"""Bricks round windows, tiles, painted boards, block paving and render in Pyegrove Chase had one flat colour each: they keep their colour and get a surface (grain, flecks, relief) from four pictures drawn by hand (next/surf).
In my hidden host:   import surf_r1 as s; s.run()      only paints that the newest map alone uses (Houses_town20_20261225/Materials).      Claude, 26 December 2026, for Project Bracknell."""
import os, re, time, importlib, unreal
t = importlib.import_module('import_town_into_unreal_2026-12-25_r10')
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(os.path.dirname(HERE), 'surf_v1')
MAT = '/Game/Bracknell_v3/Houses/Houses_town20_20261225/Materials/'; HOME = '/Game/Bracknell_v3/Houses/Small_v1_20261226'
#            picture, metres a picture, turned, light and dark, clouds, relief, rough
KIND = dict(brick=('T_Surf_Brick', .64, 0, .95, .40, 1.0, .5), tile=('T_Surf_Tile', .64, 0, .85, .45, .8, .5), wood=('T_Surf_Wood', .64, 0, .60, .25, .55, .6), wood_v=('T_Surf_Wood', .64, 1, .60, .25, .55, .6), raw_v=('T_Surf_Wood', .64, 1, 1.35, .45, 1.0, .6), door=('T_Surf_Wood', .50, 1, .30, .15, .40, .4), sand=('T_Surf_Sand', .64, 0, .80, .45, .8, .5), block=('T_Surf_Sand', .52, 0, .85, .35, .9, .5), smooth=('T_Surf_Sand', .90, 0, .35, .35, .25, .3), iron=('T_Surf_Iron', .32, 0, 1.0, .35, 1.0, 1.0))
RULE = ((r'k_pg_drain', 'iron'), (r'(k_)?pg_(redb|buffb|yelb)\d?', 'brick'), (r'k_pg_airb', 'brick'), (r'(k_)?pg_(hung|plain|slates|tile|ridge).*', 'tile'), (r'(k_)?pg_(fencew|fenceb|shedred|shedblack)', 'raw_v'), (r'(k_)?pg_garbrown2?', 'wood_v'), (r'k_pg_leaf_.*', 'door'), (r'(k_)?pg_(maroon|brown2?|cream|cupb|batten|deck|pine|lattice|boardgrey|boarddk|soffitw)|sd_trim_(brown|cream)', 'wood'),
        (r'k_pg_(bl_|kerb|step).*', 'block'), (r'k_pg_(potwhite|planter)', 'smooth'), (r'(k_)?pg_(mortar|render|whitewall|postc|felt2?|verge|paveg|soil|joint(_dark)?|stump2?)', 'sand'))
def kind(n):
    for r, k in RULE:
        if re.fullmatch(r, n): return k
def tex(n):
    p = HOME + '/Textures/' + n
    if not E.does_asset_exist(p):
        k = unreal.AssetImportTask()
        for a, b in dict(filename=os.path.join(SRC, n + '.png'), destination_path=HOME + '/Textures', destination_name=n, automated=True, save=False, replace_existing=False).items(): k.set_editor_property(a, b)
        AT.import_asset_tasks([k]); x = unreal.load_asset(p)
        if x is None: raise RuntimeError('picture not imported: ' + n)
        t.setp(x, 'srgb', False); t.setp(x, 'compression_settings', unreal.TextureCompressionSettings.TC_BC7); E.save_loaded_asset(x, only_if_is_dirty=False)
    return unreal.load_asset(p)
def master():
    p = HOME + '/Materials/M_House_Surface'
    if E.does_asset_exist(p): return unreal.load_asset(p)
    M = AT.create_asset('M_House_Surface', HOME + '/Materials', unreal.Material, unreal.MaterialFactoryNew()); n, s, v, w, cu, prop = t.node, t.scalar, t.vector, t.wire, t.custom, t.to_property
    col = v(M, 'Colour', (.5, .5, .5), -900, 0); rough = s(M, 'Roughness', .85, -900, 300); vc = n(M, 'MaterialExpressionVertexColor', -1200, 150); amt = s(M, 'ShadeAmount', .36, -1200, 350); met = s(M, 'Metallic', 0., -600, 420); spe = s(M, 'Specular', .5, -600, 520); emi = s(M, 'Glow', 0., -600, 620); sky = s(M, 'Sky', 1., -600, 720)
    uv = n(M, 'MaterialExpressionTextureCoordinate', -2300, 0); size = s(M, 'SurfaceSize', .64, -2300, 100); turn = s(M, 'SurfaceTurn', 0., -2300, 200); rnd = n(M, 'MaterialExpressionPerInstanceRandom', -2300, 300); wp = n(M, 'MaterialExpressionWorldPosition', -2300, 400)
    a = cu(M, 'float2 q = UV / S; q = lerp(q, float2(q.y, -q.x), T); return q + frac(R * float2(7.13, 3.77));', 'CMOT_FLOAT2', ['UV', 'S', 'T', 'R'], -2000, 0, 'metres to picture'); w(uv, a, 'UV'); w(size, a, 'S'); w(turn, a, 'T'); w(rnd, a, 'R')
    b = cu(M, 'return float2(WP.x + 0.71 * WP.y, WP.z + 0.29 * WP.y) * 0.0031;', 'CMOT_FLOAT2', ['WP'], -2000, 300, 'clouds, three metres a picture'); w(wp, b, 'WP')
    d = t.texture_param(M, 'Surface', tex('T_Surf_Brick'), 'SAMPLERTYPE_LINEAR_COLOR', -1700, 0); w(a, d, 'UVs'); e = t.texture_param(M, 'SurfaceClouds', tex('T_Surf_Sand'), 'SAMPLERTYPE_LINEAR_COLOR', -1700, 300); w(b, e, 'UVs')
    k1, k2, k3, k4 = s(M, 'SurfaceTone', .9, -1700, 600), s(M, 'SurfaceCloudiness', .4, -1700, 700), s(M, 'SurfaceRelief', 1., -1700, 800), s(M, 'SurfaceRough', .5, -1700, 900)
    c = cu(M, 'return C * (V * M + 0.82) * lerp(1.0, 2.0 * A, K) * lerp(1.0, 2.0 * B, L);', 'CMOT_FLOAT3', ['C', 'V', 'M', 'A', 'B', 'K', 'L'], -600, 0, 'as painted, with a surface')
    for q, i, o in ((col, 'C', 'RGB'), (vc, 'V', 'R'), (amt, 'M', ''), (d, 'A', 'R'), (e, 'B', 'R'), (k1, 'K', ''), (k2, 'L', '')): w(q, c, i, o)
    r = cu(M, 'return saturate(R + (A - 0.5) * K);', 'CMOT_FLOAT1', ['R', 'A', 'K'], -600, 300, 'rougher in the pits'); w(rough, r, 'R'); w(d, r, 'A', 'A'); w(k4, r, 'K')
    g = cu(M, 'float2 q = (float2(X, Y) * 2.0 - 1.0) * K; q = lerp(q, float2(-q.y, q.x), T); return normalize(float3(q, 1.0));', 'CMOT_FLOAT3', ['X', 'Y', 'K', 'T'], -600, 800, 'relief'); w(d, g, 'X', 'G'); w(d, g, 'Y', 'B'); w(k3, g, 'K'); w(turn, g, 'T')
    gl = n(M, 'MaterialExpressionMultiply', -300, 500); w(col, gl, 'A', 'RGB'); w(emi, gl, 'B')
    prop(c, 'MP_BASE_COLOR'); prop(r, 'MP_ROUGHNESS'); prop(g, 'MP_NORMAL'); prop(met, 'MP_METALLIC'); prop(spe, 'MP_SPECULAR'); prop(sky, 'MP_AMBIENT_OCCLUSION'); prop(gl, 'MP_EMISSIVE_COLOR'); t.finish_material(M, p, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')); return M
def run():
    z = time.time(); M = master(); done = {}; left = []
    for a in E.list_assets(MAT, recursive=False):
        n = str(a).split('/')[-1].split('.')[0]
        if not n.startswith('MI_House_'): continue
        i = unreal.load_asset(str(a)); q = i.get_editor_property('parent')
        if q is None or q.get_name() not in ('M_House_Plain', 'M_House_Surface'): continue
        k = kind(n[9:])
        if k is None: left.append(n[9:]); continue
        c, r = ML.get_material_instance_vector_parameter_value(i, 'Colour'), ML.get_material_instance_scalar_parameter_value(i, 'Roughness'); pic, size, turn, tone, cl, rel, ro = KIND[k]
        if q != M: ML.set_material_instance_parent(i, M)
        ML.set_material_instance_texture_parameter_value(i, 'Surface', tex(pic))
        for a_, b_ in (('SurfaceSize', size), ('SurfaceTurn', turn), ('SurfaceTone', tone), ('SurfaceCloudiness', cl), ('SurfaceRelief', rel), ('SurfaceRough', ro)): ML.set_material_instance_scalar_parameter_value(i, a_, float(b_))
        ML.update_material_instance(i); c2, r2 = ML.get_material_instance_vector_parameter_value(i, 'Colour'), ML.get_material_instance_scalar_parameter_value(i, 'Roughness')
        if abs(c.r - c2.r) + abs(c.g - c2.g) + abs(c.b - c2.b) + abs(r - r2) > 1e-4: ML.set_material_instance_vector_parameter_value(i, 'Colour', c); ML.set_material_instance_scalar_parameter_value(i, 'Roughness', r); ML.update_material_instance(i); done.setdefault('colour put back', []).append(n[9:])
        E.save_loaded_asset(i, only_if_is_dirty=False); done.setdefault(k, []).append(n[9:])
    return '%s\nas they were: %s\n%.0f s' % ({k: len(v) for k, v in done.items()}, ' '.join(left), time.time() - z)
