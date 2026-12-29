"""Three more plain paints for the new buildings (map v4.3, 27 December 2026).   Windowless.   Claude, for Project Bracknell"""
import time, traceback
LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9b.txt'
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); P = '/Game/Bracknell_v3/Town_v4_3/Blocks_20261227'; par = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface')
    if not E.does_directory_exist(P): E.make_directory(P)
    for nm, c, rough in (('terracotta', (.205, .078, .050), .7), ('panel_white', (.60, .61, .60), .5), ('clad_bluegrey', (.150, .185, .230), .45), ('clad_light', (.50, .52, .53), .45), ('clad_greygreen', (.165, .185, .180), .5)):
        q = P + '/MI_T43_' + nm
        if E.does_asset_exist(q): E.delete_asset(q)
        i_ = AT.create_asset('MI_T43_' + nm, P, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
        for k_, v_ in dict(GrainSize=.8, GrainTone=.25, Clouds=.5, GrainRelief=.1, Roughness=rough, PatternOn=0.0, GrainRough=.2).items(): ML.set_material_instance_scalar_parameter_value(i_, k_, v_)
        for k_ in ('Colour', 'Colour2'): ML.set_material_instance_vector_parameter_value(i_, k_, unreal.LinearColor(*c, 1.0))
        ML.update_material_instance(i_); E.save_asset(q, False)
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
