"""Thatch paints (windowless).   Claude, for Project Bracknell, 27 December 2026"""
import os, time, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9g.txt'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Thatch_20261227'; like = unreal.load_asset('/Game/Bracknell_v3/Town_v4_1/Ground/MI/MI_T4_rt_greybrown'); par = unreal.load_asset('/Game/Bracknell_v3/Town_v4_1/Ground/M_T4_Wall'); CS = unreal.TextureCompressionSettings
    if not E.does_directory_exist(H): E.make_directory(H)
    X = {}
    for nm in ('T_thatch_C', 'T_thatch_N', 'T_thatch_ridge_C', 'T_thatch_ridge_N'):
        k = unreal.AssetImportTask()
        for a_, b_ in dict(filename=B + r'\w3\%s.png' % nm, destination_path=H, destination_name=nm, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
        AT.import_asset_tasks([k]); x = unreal.load_asset(H + '/' + nm); n = nm.endswith('_N')
        for a_, b_ in dict(compression_settings=CS.TC_NORMALMAP if n else CS.TC_DEFAULT, srgb=not n, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD_NORMAL_MAP if n else unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(a_, b_)
        E.save_asset(H + '/' + nm, only_if_is_dirty=False); X[nm] = x; say(nm, x.blueprint_get_size_x())
    for nm in ('thatch', 'thatch_ridge'):
        q = H + '/MI_T43_' + nm; i_ = AT.create_asset('MI_T43_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
        for s in ML.get_scalar_parameter_names(par): ML.set_material_instance_scalar_parameter_value(i_, s, ML.get_material_instance_scalar_parameter_value(like, s))
        for k_, v_ in dict(TileU=2.0, TileV=2.0, Roughness=.98, GrainAmount=.35, GrainRelief=.3, VariationAmount=.10).items(): ML.set_material_instance_scalar_parameter_value(i_, k_, v_)
        for s in ML.get_texture_parameter_names(par): ML.set_material_instance_texture_parameter_value(i_, s, ML.get_material_instance_texture_parameter_value(like, s))
        ML.set_material_instance_texture_parameter_value(i_, 'Color', X['T_%s_C' % nm]); ML.set_material_instance_texture_parameter_value(i_, 'Normal', X['T_%s_N' % nm]); ML.update_material_instance(i_); E.save_asset(q, False); say(q)
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
