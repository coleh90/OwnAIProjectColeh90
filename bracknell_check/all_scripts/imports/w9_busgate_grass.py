"""The grass pictures of the town centre square with the bus link in them (_w11).   Windowless.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET."""
import os, time, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9bg.txt'; F = B + r'\w3\grass11b'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); TA, CS = unreal.TextureAddress, unreal.TextureCompressionSettings; GT = '/Game/Bracknell_v3/Grass_v1_20261226/Textures'; keys = ('address_x', 'address_y', 'filter', 'mip_gen_settings', 'lod_group', 'srgb', 'never_stream', 'compression_no_alpha', 'compression_settings')
    for nm in ('T_Grass_D_E486_N169_w11', 'T_Grass_H_E486_N169_w11'):
        k = unreal.AssetImportTask(); [k.set_editor_property(a, b) for a, b in dict(filename=F + '\\' + nm + '.png', destination_path=GT, destination_name=nm, automated=True, save=False, replace_existing=True).items()]; AT.import_asset_tasks([k]); x = unreal.load_asset(GT + '/' + nm)
        if '_D_' in nm:
            for a, b in dict(compression_settings=CS.TC_GRAYSCALE, srgb=False, address_x=TA.TA_CLAMP, address_y=TA.TA_CLAMP, filter=unreal.TextureFilter.TF_BILINEAR, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(a, b)
        else: old = unreal.load_asset(GT + '/T_Grass_H_E486_N169'); [x.set_editor_property(a, old.get_editor_property(a)) for a in keys]
        E.save_asset(GT + '/' + nm, only_if_is_dirty=False); say(nm, x.blueprint_get_size_x())
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
