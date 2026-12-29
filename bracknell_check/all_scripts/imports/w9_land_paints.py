"""Water for the lakes, ponds and brooks of map v4.3 that have a bed (windowless Unreal): one material of the kind "Single Layer Water" and three paints of it.   Claude, for Project Bracknell, 27 December 2026.   NOT RUN YET.
Brown-green lowland water: clear where it is a hand deep, the bed gone from about a metre down; small wind ripples (the same sums as M_T43_Pond of 26 December, which the editor has compiled); the shine fades out where the water gets thinner than "Edge" centimetres, so that it has no hard line on the mud.
Epic's pages (next/land/DOCS.md, part D): Blend Mode Opaque, Shading Model SingleLayerWater, the output node "Single Layer Water Material" with Scattering Coefficients, Absorption Coefficients, PhaseG, Color Scale Behind Water; Opacity "controls the ratio between the volume's BSDF and the surface's BRDF".
The beds themselves take paints the town has already: MI_T4_tr_earth (mud), MI_T4_tr_gravel (gravel), MI_T43_g_woodfloor_damp (dark floor with leaves): nothing new is loaded for them."""
import os, time, traceback
LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9ld.txt'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
RIPPLES = '''struct F { float h(float2 p) { p = frac(p * float2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
float n(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3.0 - 2.0 * f); return lerp(lerp(h(i), h(i + float2(1, 0)), f.x), lerp(h(i + float2(0, 1)), h(i + float2(1, 1)), f.x), f.y); } }; F f;
float2 p = WP.xy * 0.01; float foot = D * 0.01 * 0.0009 / max(0.04, abs(V.z));
float g = f.n(p * 0.045 + T * float2(0.035, 0.02)) * 0.65 + f.n(p * 0.17 + T * float2(0.08, 0.05)) * 0.35; g = lerp(0.12, 1.0, smoothstep(0.32, 0.72, g)) * K;
float2 q = p + (float2(f.n(p * 0.8 + 3.1), f.n(p * 0.8 + 17.7)) - 0.5) * 0.9; float2 z = 0; float lost = 0;
for (int i = 0; i < 9; i++) {
  float a = 0.55 + (frac(sin(i * 12.9898 + 4.1) * 43758.5453) - 0.5) * 2.3, l = 0.13 * pow(1.36, i), k = 6.2832 / l, m = 0.0125 * g; float2 d = float2(cos(a), sin(a));
  float s = saturate(1.6 - 3.2 * foot / l); z += d * cos(dot(d, q) * k - sqrt(9.81 * k + 0.000073 * k * k * k) * T + i * 1.7) * m * s; lost += 0.5 * m * m * (1.0 - s * s); }
return float4(normalize(float3(-z, 1.0)), lost);'''
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Lakes_20261227'; MP = unreal.MaterialProperty
    if not E.does_directory_exist(H): E.make_directory(H)
    m_ = H + '/M_T43_Lake'
    if E.does_asset_exist(m_): say('M_T43_Lake is there already')
    else:
        m = AT.create_asset('M_T43_Lake', H, unreal.Material, unreal.MaterialFactoryNew()); m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_SINGLE_LAYER_WATER); m.set_editor_property('tangent_space_normal', False)          # the blend mode stays Opaque, as the page asks
        N = lambda c, x, y: ML.create_material_expression(m, c, x, y); ok = []
        def scal(n, v, y): s = N(unreal.MaterialExpressionScalarParameter, -1500, y); s.set_editor_property('parameter_name', n); s.set_editor_property('default_value', v); return s
        def vec(n, c, y): s = N(unreal.MaterialExpressionVectorParameter, -1500, y); s.set_editor_property('parameter_name', n); s.set_editor_property('default_value', unreal.LinearColor(c[0], c[1], c[2], 1.0)); return s
        def custom(code, out, names, x, y, desc):
            c = N(unreal.MaterialExpressionCustom, x, y); c.set_editor_property('code', code); c.set_editor_property('output_type', getattr(unreal.CustomMaterialOutputType, out)); c.set_editor_property('description', desc); L = []
            for n in names: i = unreal.CustomInput(); i.set_editor_property('input_name', n); L.append(i)
            c.set_editor_property('inputs', L); return c
        def wire(a, b, name, out=''): ok.append((name, ML.connect_material_expressions(a, out, b, name)))
        def to(a, p, out=''): ok.append((p, ML.connect_material_property(a, out, getattr(MP, p))))
        wp, ti, pd, cv = N(unreal.MaterialExpressionWorldPosition, -1500, 0), N(unreal.MaterialExpressionTime, -1500, 150), N(unreal.MaterialExpressionPixelDepth, -1500, 300), N(unreal.MaterialExpressionCameraVectorWS, -1500, 450)
        sd = N(unreal.MaterialExpressionSceneDepthWithoutWater, -1500, 1500); sd.set_editor_property('fallback_depth', 100000.0)          # where that picture is missing the water is taken as deep: no fading
        rip = custom(RIPPLES, 'CMOT_FLOAT4', ['WP', 'T', 'D', 'V', 'K'], -1100, 100, 'ripples')
        for a, n in ((wp, 'WP'), (ti, 'T'), (pd, 'D'), (cv, 'V'), (scal('Ripples', 0.8, 600), 'K')): wire(a, rip, n)
        nn = custom('return A.xyz;', 'CMOT_FLOAT3', ['A'], -700, 100, 'normal'); wire(rip, nn, 'A'); to(nn, 'MP_NORMAL')
        ro = custom('return clamp(pow(R * R * R * R + 2.0 * A.w, 0.25), 0.03, 0.5);', 'CMOT_FLOAT1', ['A', 'R'], -700, 300, 'rough'); wire(rip, ro, 'A'); wire(scal('Roughness', 0.05, 750), ro, 'R'); to(ro, 'MP_ROUGHNESS')
        ed = custom('float t = saturate((SD - D) / max(E, 0.1)); return S * t * t * (3.0 - 2.0 * t);', 'CMOT_FLOAT1', ['SD', 'D', 'E', 'S'], -700, 1300, 'the shine fades where the water is thin')
        wire(sd, ed, 'SD'); wire(pd, ed, 'D'); wire(scal('Edge', 12.0, 1650), ed, 'E'); wire(scal('Specular', 0.26, 1800), ed, 'S'); to(ed, 'MP_SPECULAR')
        to(vec('Colour', (.020, .024, .012), 900), 'MP_BASE_COLOR'); to(scal('Opacity', 0.0, 1050), 'MP_OPACITY')          # opacity 0: all light goes into the water
        wo = N(unreal.MaterialExpressionSingleLayerWaterMaterialOutput, -300, 2000); names = [str(q) for q in ML.get_material_expression_input_names(wo)]; say('water node inputs', names)
        def pin(word):
            q = [n for n in names if word in n.replace(' ', '').lower()]
            if len(q) != 1: raise RuntimeError('water node: no single input for %s in %s' % (word, names))
            return q[0]
        # per centimetre of water: the page's own example for clear water is absorption 0.0033, 0.0016, 0.0011; a peaty lowland pond takes blue and red much sooner and scatters on silt
        wire(vec('Scatter', (.0045, .0050, .0030), 2000), wo, pin('scattering')); wire(vec('Absorb', (.0110, .0070, .0200), 2150), wo, pin('absorption')); wire(scal('PhaseG', 0.5, 2300), wo, pin('phaseg')); wire(scal('Behind', 0.9, 2450), wo, pin('behind'))
        say('wires not made:', [k for k, v in ok if not v])
        for u in ('MATUSAGE_INSTANCED_STATIC_MESHES',):
            try: say(u, ML.set_material_usage(m, getattr(unreal.MaterialUsage, u)))
            except Exception as e: say('usage', u, str(e)[:120])
        say('compile:', [str(q)[:200] for q in (ML.recompile_material(m) or [])][:4]); E.save_asset(m_, False)
        if [k for k, v in ok if not v]: raise RuntimeError('wires missing')
    par = unreal.load_asset(m_)
    # lake: as above;  pond: browner and cloudier (small, leafy, still);  brook: thin and clear over gravel, livelier
    P = dict(lake=dict(), pond=dict(Scatter=(.0065, .0065, .0035), Absorb=(.0140, .0100, .0260), Ripples=0.5), brook=dict(Scatter=(.0020, .0022, .0016), Absorb=(.0060, .0040, .0100), Ripples=1.1, Edge=6.0))
    for nm, kw in P.items():
        q = H + '/MI_T43_' + nm
        if E.does_asset_exist(q): say(nm, 'is there already'); continue
        i_ = AT.create_asset('MI_T43_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
        for k, v in kw.items():
            if isinstance(v, tuple): ML.set_material_instance_vector_parameter_value(i_, k, unreal.LinearColor(v[0], v[1], v[2], 1.0))
            else: ML.set_material_instance_scalar_parameter_value(i_, k, v)
        ML.update_material_instance(i_); E.save_asset(q, False)
    say('paints', len(P), 'scalars', sorted(str(q) for q in ML.get_scalar_parameter_names(par)), 'vectors', sorted(str(q) for q in ML.get_vector_parameter_names(par))); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
