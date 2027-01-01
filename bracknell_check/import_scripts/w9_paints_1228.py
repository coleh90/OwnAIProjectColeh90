"""New paints of 28 December, windowless: the lamps of the railway signals (red, yellow, green), the picture on the screen in the car, grain and cloth for the car's cabin.   Claude, for Project Bracknell.   NOT RUN YET."""
import os, time, traceback
LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9p28.txt'; B = r'C:\Town\Data\Incoming\Claude_2026-12-24'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
GRAIN = """float3 A = abs(N); float2 uv; float3 U, V;
if (A.x > A.y && A.x > A.z) { uv = P.yz; U = float3(0,1,0); V = float3(0,0,1); } else if (A.y > A.z) { uv = P.xz; U = float3(1,0,0); V = float3(0,0,1); } else { uv = P.xy; U = float3(1,0,0); V = float3(0,1,0); }
uv /= Size; float fw = max(length(ddx(uv)), length(ddy(uv))); float k = saturate(1.6 - 2.2 * fw);
struct Fn {
 float2 h2(float2 p) { p = float2(dot(p, float2(127.1, 311.7)), dot(p, float2(269.5, 183.3))); return frac(sin(p) * 43758.5453); }
 float grain(float2 p) { float2 i = floor(p), f = frac(p); float a = 8., b = 8.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { float2 g = float2(x, y); float2 r = g + h2(i + g) - f; float d = dot(r, r); if (d < a) { b = a; a = d; } else if (d < b) b = d; } return saturate((sqrt(b) - sqrt(a)) * 1.6); }
 float weave(float2 p) { float2 c = floor(p); float o = abs(fmod(c.x + c.y, 2.)); float2 f = frac(p) - .5; return o < .5 ? sqrt(saturate(1. - 4. * f.y * f.y)) : sqrt(saturate(1. - 4. * f.x * f.x)); }
 float H(float2 p, float w) { return w > .5 ? weave(p) : grain(p); }
}; Fn q; float e = .07; float h = q.H(uv, Weave), hx = q.H(uv + float2(e, 0), Weave), hy = q.H(uv + float2(0, e), Weave);
float3 n = normalize(N - (U * (hx - h) + V * (hy - h)) / e * Depth * k); return float4(n, lerp(.5, h, k));"""
try:
    import unreal, sys, importlib
    for p in (B + r'\unreal_scripts_r16', B + r'\w1', B + r'\w2', B + r'\w3'):
        if p not in sys.path: sys.path.insert(0, p)
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); T3 = '/Game/Bracknell_v3/Town_v4_3'; R, D = T3 + '/Rail_signals_20261228', T3 + '/Drive_20261228'; mpc = unreal.load_asset('/Game/Bracknell_v3/Town_v4_0/Night/MPC_Town_Night'); say('night switch', bool(mpc))
    for h in (R, D):
        if not E.does_directory_exist(h): E.make_directory(h)
    def new(folder, name): p = folder + '/' + name; [E.delete_asset(p) for _ in (0,) if E.does_asset_exist(p)]; return AT.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew()), p
    def night(M, x, y): n = t.node(M, 'MaterialExpressionCollectionParameter', x, y); n.set_editor_property('collection', mpc); n.set_editor_property('parameter_name', 'Night'); return n
    def inst(folder, name, parent, vec=(), sca=()):
        p = folder + '/' + name; [E.delete_asset(p) for _ in (0,) if E.does_asset_exist(p)]; i = AT.create_asset(name, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i, parent)
        for k, v in dict(vec).items(): ML.set_material_instance_vector_parameter_value(i, k, unreal.LinearColor(*v, 1.0))
        for k, v in dict(sca).items(): ML.set_material_instance_scalar_parameter_value(i, k, v)
        ML.update_material_instance(i); E.save_asset(p, False); say('paint', name, E.does_asset_exist(p))
    # 1. signal lamps: they shine by day as well, after dark less, so that they do not glare
    M, p = new(R, 'M_T43_rail_led'); c = t.vector(M, 'Light', (1., 0., 0.), -900, 0); st, an, ro = t.scalar(M, 'Strength', 14., -900, 250), t.scalar(M, 'AtNight', .22, -900, 350), t.scalar(M, 'Roughness', .2, -900, 450); em = t.custom(M, 'return C * (S * lerp(1.0, A, saturate(N)));', 'CMOT_FLOAT3', ['C', 'S', 'A', 'N'], -500, 200, 'lamp'); t.wire(c, em, 'C', 'RGB'); t.wire(st, em, 'S'); t.wire(an, em, 'A'); t.wire(night(M, -900, 550), em, 'N')
    da = t.custom(M, 'return C * .2;', 'CMOT_FLOAT3', ['C'], -500, 0, 'lens'); t.wire(c, da, 'C', 'RGB'); t.to_property(da, 'MP_BASE_COLOR'); t.to_property(ro, 'MP_ROUGHNESS'); t.to_property(em, 'MP_EMISSIVE_COLOR'); t.finish_material(M, p, ('MATUSAGE_NANITE',)); say('M_T43_rail_led pixel instructions', ML.get_statistics(M).get_editor_property('num_pixel_shader_instructions'))
    for k, v in dict(red=(1.0, .010, .006), yellow=(1.0, .36, .008), green=(.012, .80, .36)).items(): inst(R, 'MI_T43_rail_' + k, M, dict(Light=v))
    # 2. the screen in the car: shows the picture nav_r1 draws; dark until then
    M, p = new(D, 'M_T43_drive_screen'); tx = t.texture_param(M, 'Screen', unreal.load_asset('/Engine/EngineResources/Black'), 'SAMPLERTYPE_COLOR', -900, 0); st, an, ro = t.scalar(M, 'Strength', 2.4, -900, 300), t.scalar(M, 'AtNight', .10, -900, 400), t.scalar(M, 'Roughness', .22, -900, 500); em = t.custom(M, 'return C * (S * lerp(1.0, A, saturate(N)));', 'CMOT_FLOAT3', ['C', 'S', 'A', 'N'], -500, 200, 'picture'); t.wire(tx, em, 'C', 'RGB'); t.wire(st, em, 'S'); t.wire(an, em, 'A'); t.wire(night(M, -900, 600), em, 'N')
    k = t.node(M, 'MaterialExpressionConstant', -500, 0, r=.012); t.to_property(k, 'MP_BASE_COLOR'); t.to_property(ro, 'MP_ROUGHNESS'); t.to_property(em, 'MP_EMISSIVE_COLOR'); t.finish_material(M, p, ()); say('M_T43_drive_screen pixel instructions', ML.get_statistics(M).get_editor_property('num_pixel_shader_instructions'))
    # 3. the cabin: a fine grain or a woven cloth that belongs to the car (its own axes) and fades before it can flicker
    M, p = new(D, 'M_T43_cabin'); M.set_editor_property('tangent_space_normal', False); wp = t.node(M, 'MaterialExpressionWorldPosition', -1700, 0); lp = t.node(M, 'MaterialExpressionTransformPosition', -1450, 0); lp.set_editor_property('transform_source_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD); lp.set_editor_property('transform_type', unreal.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL); t.wire(wp, lp, '')
    vn = t.node(M, 'MaterialExpressionVertexNormalWS', -1700, 200); ln = t.node(M, 'MaterialExpressionTransform', -1450, 200); ln.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD); ln.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_LOCAL); t.wire(vn, ln, '')
    sz, dp, we, ro, tone = t.scalar(M, 'Size', .11, -1450, 400), t.scalar(M, 'Depth', .22, -1450, 500), t.scalar(M, 'Weave', 0., -1450, 600), t.scalar(M, 'Roughness', .6, -500, 500), t.scalar(M, 'Tone', .35, -1000, 700); g = t.custom(M, GRAIN, 'CMOT_FLOAT4', ['P', 'N', 'Size', 'Depth', 'Weave'], -1050, 100, 'grain or cloth')
    for a, b in ((lp, 'P'), (ln, 'N'), (sz, 'Size'), (dp, 'Depth'), (we, 'Weave')): t.wire(a, g, b)
    nl = t.custom(M, 'return normalize(G.xyz);', 'CMOT_FLOAT3', ['G'], -750, 0, 'its direction'); t.wire(g, nl, 'G'); nw = t.node(M, 'MaterialExpressionTransform', -500, 0); nw.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL); nw.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); t.wire(nl, nw, ''); t.to_property(nw, 'MP_NORMAL')
    c = t.vector(M, 'Colour', (.02, .02, .021), -1000, 850); bc = t.custom(M, 'return C * (1.0 + (G.w - .5) * T);', 'CMOT_FLOAT3', ['C', 'G', 'T'], -500, 250, 'darker between the grains'); t.wire(c, bc, 'C', 'RGB'); t.wire(g, bc, 'G'); t.wire(tone, bc, 'T'); t.to_property(bc, 'MP_BASE_COLOR'); t.to_property(ro, 'MP_ROUGHNESS'); t.finish_material(M, p, ('MATUSAGE_NANITE',)); say('M_T43_cabin pixel instructions', ML.get_statistics(M).get_editor_property('num_pixel_shader_instructions'))
    for k, col, q in (('inside', (.0175, .0178, .0190), dict(Size=.13, Depth=.24, Roughness=.62)), ('trim', (.0260, .0262, .0275), dict(Size=.07, Depth=.12, Roughness=.48)), ('seat', (.040, .042, .047), dict(Size=.16, Depth=.42, Weave=1., Roughness=.92, Tone=.9)), ('lining', (.36, .345, .31), dict(Size=.10, Depth=.20, Weave=1., Roughness=.96, Tone=.25))): inst(D, 'MI_T43_cab_' + k, M, dict(Colour=col), q)
    say('DONE')
except BaseException: say('STOPPED ' + traceback.format_exc()[-1800:])
