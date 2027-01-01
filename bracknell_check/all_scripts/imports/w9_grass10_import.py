"""Black for timbers, and the grass picture _w10 (map v4.3, 27 December 2026).   Windowless.   Claude, for Project Bracknell"""
import os, sys, time, traceback, json, importlib, glob
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9t.txt'
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); T3 = '/Game/Bracknell_v3/Town_v4_3'; P3 = ''
    MI = '/Game/Bracknell_v3/Town_v4_1/Ground/MI/MI_T4_'; HS = T3 + '/Smokehouse_20261227'; par = unreal.load_asset('/Game/Bracknell_v3/Town_v4_1/Ground/M_T4_Wall'); l = unreal.load_asset(MI + 'cl_board_black')
    i_ = AT.create_asset('MI_T43_black', HS, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
    for s in ML.get_scalar_parameter_names(par): v = ML.get_material_instance_scalar_parameter_value(l, s); ML.set_material_instance_scalar_parameter_value(i_, s, v * (.42 if str(s) == 'ShadeBase' else 1.))
    for s in ML.get_texture_parameter_names(par): ML.set_material_instance_texture_parameter_value(i_, s, ML.get_material_instance_texture_parameter_value(l, s))
    ML.update_material_instance(i_); E.save_asset(HS + '/MI_T43_black', False); say('black')
    TA, CS = unreal.TextureAddress, unreal.TextureCompressionSettings; GT = '/Game/Bracknell_v3/Grass_v1_20261226/Textures'
    for f in sorted(glob.glob(B + r'\w3\grass10\T_Grass_D_*_w10.png')):
        nm = os.path.basename(f)[:-4]; k = unreal.AssetImportTask()
        for a_, b_ in dict(filename=f, destination_path=GT, destination_name=nm, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
        AT.import_asset_tasks([k]); x = unreal.load_asset(GT + '/' + nm)
        for a_, b_ in dict(compression_settings=CS.TC_GRAYSCALE, srgb=False, address_x=TA.TA_CLAMP, address_y=TA.TA_CLAMP, filter=unreal.TextureFilter.TF_BILINEAR, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(a_, b_)
        E.save_asset(GT + '/' + nm, only_if_is_dirty=False); say(nm, x.blueprint_get_size_x())
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1800:])
