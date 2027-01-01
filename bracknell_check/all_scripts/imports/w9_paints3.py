"""Plain paints for shop boards, frames and furniture of the shop parades (windowless).   Claude, for Project Bracknell, 27 December 2026.   Not run yet."""
import os, time, traceback
LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9p3.txt'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Parades_20261227'; par = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface')
    if not E.does_directory_exist(H): E.make_directory(H)
    W = dict(rough=.42, relief=.12, clouds=.2)
    P = dict(darkbrown=((.030, .018, .013), {}), black=((.013, .013, .014), {}), slate=((.040, .046, .058), {}), navy=((.012, .032, .125), {}), red=((.36, .020, .018), {}), postred=((.42, .010, .012), dict(rough=.3)), pink=((.45, .022, .17), {}), plum=((.090, .012, .045), {}), green=((.030, .130, .050), {}), gold=((.40, .28, .08), {}), greige=((.36, .335, .30), dict(rough=.7, relief=.2)), boards=((.085, .062, .046), dict(rough=.8, relief=.3, clouds=.45)), boards_dark=((.052, .038, .028), dict(rough=.8, relief=.3, clouds=.45)), churchboard=((.20, .135, .108), dict(rough=.7)), churchboard_joint=((.14, .092, .073), dict(rough=.7)), lime=((.23, .40, .045), {}), canopy=((.055, .125, .100), dict(rough=.5)), cream=((.60, .54, .41), dict(rough=.55)), pale=((.66, .66, .62), {}), orange=((.55, .17, .028), {}), grey=((.27, .28, .29), {}), canopygrey=((.25, .26, .27), {}), metal=((.17, .19, .21), dict(rough=.45, clouds=.5)), offwhite=((.50, .51, .51), dict(rough=.5, clouds=.4)), lead=((.20, .21, .225), dict(rough=.55, clouds=.6)), clad=((.115, .140, .125), dict(rough=.6, clouds=.4)), doorred=((.17, .014, .018), {}), bench=((.19, .155, .12), dict(rough=.8, relief=.5, clouds=.7)), benchtop=((.17, .23, .25), dict(rough=.7, relief=.4, clouds=.6)), oldboard=((.29, .235, .18), dict(rough=.85, relief=.5, clouds=.6)), finblue=((.10, .145, .20), dict(rough=.45)), blueglass=((.030, .060, .105), dict(rough=.10, relief=.0, clouds=.05)), palestone=((.50, .46, .39), dict(rough=.75, relief=.25, clouds=.5)), redroad=((.175, .070, .056), dict(rough=.92, relief=.5, clouds=.9)), redpatch=((.27, .060, .048), dict(rough=.9, relief=.4, clouds=.5)))
    for nm, (c, kw) in P.items():
        k = {**W, **kw}; q = H + '/MI_T43_pr_' + nm
        if E.does_asset_exist(q): say(nm, 'is there already'); continue
        i_ = AT.create_asset('MI_T43_pr_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
        for a, b in dict(GrainSize=.9, GrainTone=.12, Clouds=k['clouds'], GrainRelief=k['relief'], Roughness=k['rough'], PatternOn=0.0, GrainRough=.2).items(): ML.set_material_instance_scalar_parameter_value(i_, a, b)
        for a in ('Colour', 'Colour2'): ML.set_material_instance_vector_parameter_value(i_, a, unreal.LinearColor(*c, 1.0))
        ML.update_material_instance(i_); E.save_asset(q, False)
    wall = unreal.load_asset('/Game/Bracknell_v3/Town_v4_1/Ground/M_T4_Wall'); MI = '/Game/Bracknell_v3/Town_v4_1/Ground/MI/MI_T4_'
    for nm, like, scal in (('stone', MI + 'LM_LX_r2_buffstone', {'ShadeBase': .74}),):          # weathered grey stone of Easthampstead church: the town's own stone, darker
        q = H + '/MI_T43_pr_' + nm
        if E.does_asset_exist(q): say(nm, 'is there already'); continue
        l = unreal.load_asset(like); i_ = AT.create_asset('MI_T43_pr_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, wall)
        for s in ML.get_scalar_parameter_names(wall): ML.set_material_instance_scalar_parameter_value(i_, s, ML.get_material_instance_scalar_parameter_value(l, s) * scal.get(str(s), 1.))
        for s in ML.get_texture_parameter_names(wall): ML.set_material_instance_texture_parameter_value(i_, s, ML.get_material_instance_texture_parameter_value(l, s))
        ML.update_material_instance(i_); E.save_asset(q, False); say(nm, 'made')
    say('paints', len(P)); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
