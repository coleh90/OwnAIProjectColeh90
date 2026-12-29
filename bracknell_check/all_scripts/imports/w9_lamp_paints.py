"""Paints for the new lamps (windowless Unreal): fourteen plain ones, and one that shines after dark for the LEDs.   Claude, for Project Bracknell, 27 December 2026.   NOT RUN YET."""
import os, time, traceback
LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9lp.txt'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Lamps_20261227'; par = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface')
    if not E.does_directory_exist(H): E.make_directory(H)
    for u in ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'):          # my own parent of 26 December must be allowed on instanced Nanite meshes
        g = getattr(unreal.MaterialUsage, u)
        try:
            if not ML.has_material_usage(par, g): say('parent gets', u, ML.set_material_usage(par, g)); E.save_loaded_asset(par, False)
            else: say('parent has', u)
        except Exception as e: say('usage', u, str(e)[:120])
    W = dict(rough=.45, relief=.10, clouds=.25)          # colours are linear and a good deal darker than by eye: the running map shows them lighter
    P = dict(steel=((.170, .182, .188), dict(rough=.5, clouds=.5)), zinc=((.290, .310, .322), dict(rough=.45, clouds=.4)), black=((.0115, .0120, .0132), dict(rough=.5)), white=((.420, .430, .420), {}), bolt=((.150, .155, .155), dict(rough=.4)), joint=((.010, .010, .011), dict(rough=.8)), sensor=((.260, .272, .280), {}),
             grey=((.290, .306, .318), dict(rough=.45)), window=((.018, .020, .023), dict(rough=.12, relief=.0, clouds=.05)), shaft=((.400, .420, .432), dict(rough=.42, clouds=.35)), foot=((.140, .154, .170), dict(rough=.5, clouds=.45)), cream=((.360, .340, .270), dict(rough=.55, clouds=.5)))
    for nm, (c, kw) in P.items():
        k = {**W, **kw}; q = H + '/MI_T43_lp_' + nm
        if E.does_asset_exist(q): say(nm, 'is there already'); continue
        i_ = AT.create_asset('MI_T43_lp_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
        for a, b in dict(GrainSize=.35, GrainTone=.08, Clouds=k['clouds'], GrainRelief=k['relief'], Roughness=k['rough'], PatternOn=0.0, GrainRough=.12).items(): ML.set_material_instance_scalar_parameter_value(i_, a, b)
        for a in ('Colour', 'Colour2'): ML.set_material_instance_vector_parameter_value(i_, a, unreal.LinearColor(*c, 1.0))
        ML.update_material_instance(i_); E.save_asset(q, False)
    # what the LEDs are painted with: by day a plain glossy face, after dark it shines (the number Night comes from sky_r1)
    m_ = H + '/M_T43_LED'; mpc = unreal.load_asset('/Game/Bracknell_v3/Town_v4_0/Night/MPC_Town_Night')
    if not E.does_asset_exist(m_):
        m = AT.create_asset('M_T43_LED', H, unreal.Material, unreal.MaterialFactoryNew()); N = lambda c, x, y: ML.create_material_expression(m, c, x, y)
        col = N(unreal.MaterialExpressionVectorParameter, -900, 0); col.set_editor_property('parameter_name', 'Colour'); col.set_editor_property('default_value', unreal.LinearColor(.5, .5, .45, 1))
        glow = N(unreal.MaterialExpressionVectorParameter, -900, 260); glow.set_editor_property('parameter_name', 'Light'); glow.set_editor_property('default_value', unreal.LinearColor(1.0, .90, .76, 1))
        def scal(n, v, y): s = N(unreal.MaterialExpressionScalarParameter, -900, y); s.set_editor_property('parameter_name', n); s.set_editor_property('default_value', v); return s
        rough, k = scal('Roughness', .2, 520), scal('Strength', 100.0, 640); night = N(unreal.MaterialExpressionCollectionParameter, -900, 760); night.set_editor_property('collection', mpc); night.set_editor_property('parameter_name', 'Night')
        a = N(unreal.MaterialExpressionMultiply, -600, 700); b = N(unreal.MaterialExpressionMultiply, -350, 400); ok = [ML.connect_material_expressions(night, '', a, 'A'), ML.connect_material_expressions(k, '', a, 'B'), ML.connect_material_expressions(glow, '', b, 'A'), ML.connect_material_expressions(a, '', b, 'B')]
        ok += [ML.connect_material_property(col, '', unreal.MaterialProperty.MP_BASE_COLOR), ML.connect_material_property(rough, '', unreal.MaterialProperty.MP_ROUGHNESS), ML.connect_material_property(b, '', unreal.MaterialProperty.MP_EMISSIVE_COLOR)]; say('wires', ok)
        for u in ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES'): r = ML.set_material_usage(m, getattr(unreal.MaterialUsage, u)); say(u, r)
        ML.recompile_material(m); E.save_asset(m_, False)
    led = unreal.load_asset(m_)
    for nm, c, r, k in (('led', (.52, .48, .28), .22, 420.0), ('lens', (.36, .355, .27), .12, 420.0), ('cup', (.40, .41, .41), .25, 240.0), ('plate', (.36, .37, .365), .35, 160.0), ('board', (.085, .093, .098), .3, 170.0)):
        q = H + '/MI_T43_lp_' + nm
        if E.does_asset_exist(q): say(nm, 'is there already'); continue
        i_ = AT.create_asset('MI_T43_lp_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, led); ML.set_material_instance_vector_parameter_value(i_, 'Colour', unreal.LinearColor(*c, 1.0)); ML.set_material_instance_scalar_parameter_value(i_, 'Roughness', r); ML.set_material_instance_scalar_parameter_value(i_, 'Strength', k); ML.update_material_instance(i_); E.save_asset(q, False)
    say('paints', len(P) + 5, 'collection', bool(mpc)); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
