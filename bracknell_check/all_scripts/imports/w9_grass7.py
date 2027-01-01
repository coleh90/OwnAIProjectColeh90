"""Paints for courts and pitches, and the grass pictures _w6 (map v4.3, 27 December 2026).   Windowless.   Claude, for Project Bracknell"""
import os, sys, time, traceback, json, importlib, glob
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9c.txt'
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); T3 = '/Game/Bracknell_v3/Town_v4_3'; P3 = T3 + '/Pitches_20261227'
    par = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface')
    if not E.does_directory_exist(P3): E.make_directory(P3)
    def plain(nm, c, size=.35, tone=.5, clouds=.7, relief=.25, rough=.88, c2=None):
        q = P3 + '/MI_T43_' + nm
        if E.does_asset_exist(q): E.delete_asset(q)
        i_ = AT.create_asset('MI_T43_' + nm, P3, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i_, par)
        for k_, v_ in dict(GrainSize=size, GrainTone=tone, Clouds=clouds, GrainRelief=relief, Roughness=rough, PatternOn=0.0, GrainRough=.2).items(): ML.set_material_instance_scalar_parameter_value(i_, k_, v_)
        for k_, v_ in (('Colour', c), ('Colour2', c2 or c)): ML.set_material_instance_vector_parameter_value(i_, k_, unreal.LinearColor(*v_, 1.0))
        ML.update_material_instance(i_); E.save_asset(q, False)
    TA, CS = unreal.TextureAddress, unreal.TextureCompressionSettings; GT = '/Game/Bracknell_v3/Grass_v1_20261226/Textures'
    for f in sorted([B + r'\w3\T_Grass_D_E487_N166_w7.png']):
        nm = os.path.basename(f)[:-4]; k = unreal.AssetImportTask()
        for a_, b_ in dict(filename=f, destination_path=GT, destination_name=nm, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
        AT.import_asset_tasks([k]); x = unreal.load_asset(GT + '/' + nm)
        for a_, b_ in dict(compression_settings=CS.TC_GRAYSCALE, srgb=False, address_x=TA.TA_CLAMP, address_y=TA.TA_CLAMP, filter=unreal.TextureFilter.TF_BILINEAR, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(a_, b_)
        E.save_asset(GT + '/' + nm, only_if_is_dirty=False); say(nm, x.blueprint_get_size_x())
    old = unreal.load_asset(GT + '/T_Grass_H_E487_N166'); keys = ('address_x', 'address_y', 'filter', 'mip_gen_settings', 'lod_group', 'srgb', 'never_stream', 'compression_no_alpha', 'compression_settings'); nm = 'T_Grass_H_E487_N166_w7'; k = unreal.AssetImportTask()
    for a_, b_ in dict(filename=B + r'\w3\T_Grass_H_E487_N166_w7.png', destination_path=GT, destination_name=nm, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
    AT.import_asset_tasks([k]); x = unreal.load_asset(GT + '/' + nm)
    for a_ in keys: x.set_editor_property(a_, old.get_editor_property(a_))
    E.save_asset(GT + '/' + nm, only_if_is_dirty=False); say(nm, x.blueprint_get_size_x())
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1800:])
