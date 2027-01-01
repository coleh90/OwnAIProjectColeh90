"""Darker paints for the old inn and the thatched roofs (windowless).   Claude, for Project Bracknell, 27 December 2026"""
import os, time, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9s2.txt'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); CS = unreal.TextureCompressionSettings; T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Smokehouse_20261227'; TH = T3 + '/Thatch_20261227'; MI = '/Game/Bracknell_v3/Town_v4_1/Ground/MI/MI_T4_'
    par = unreal.load_asset('/Game/Bracknell_v3/Town_v4_1/Ground/M_T4_Wall'); X = {}
    for nm in ('T_smoke_blue_r2_C', 'T_smoke_blue_r2_N'):
        k = unreal.AssetImportTask()
        for a_, b_ in dict(filename=B + r'\w3\%s.png' % nm, destination_path=H, destination_name=nm, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
        AT.import_asset_tasks([k]); x = unreal.load_asset(H + '/' + nm); n = nm.endswith('_N')
        for a_, b_ in dict(compression_settings=CS.TC_NORMALMAP if n else CS.TC_DEFAULT, srgb=not n, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if n else unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(a_, b_)
        E.save_asset(H + '/' + nm, only_if_is_dirty=False); X[nm] = x; say(nm, x.blueprint_get_size_x())
    for folder, nm, like, scal, tex in ((H, 'smoke_blue_r2', H + '/MI_T43_smoke_blue', {}, {'Color': X['T_smoke_blue_r2_C'], 'Normal': X['T_smoke_blue_r2_N']}), (H, 'tiles_old', MI + 'rt_redbrown', {'ShadeBase': .56}, {}), (H, 'tiles_old_ridge', MI + 'rt_redbrown', {'ShadeBase': .50}, {}), (TH, 'thatch_r2', TH + '/MI_T43_thatch', {'ShadeBase': .74}, {}), (TH, 'thatch_ridge_r2', TH + '/MI_T43_thatch_ridge', {'ShadeBase': .74}, {})):
        l = unreal.load_asset(like); i_ = AT.create_asset('MI_T43_' + nm, folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
        for s in ML.get_scalar_parameter_names(par): v = ML.get_material_instance_scalar_parameter_value(l, s); ML.set_material_instance_scalar_parameter_value(i_, s, v * scal.get(str(s), 1.))
        for s in ML.get_texture_parameter_names(par): ML.set_material_instance_texture_parameter_value(i_, s, tex.get(str(s)) or ML.get_material_instance_texture_parameter_value(l, s))
        ML.update_material_instance(i_); E.save_asset(folder + '/MI_T43_' + nm, False); say(nm, {str(s): round(ML.get_material_instance_scalar_parameter_value(i_, s), 3) for s in ML.get_scalar_parameter_names(par)})
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
