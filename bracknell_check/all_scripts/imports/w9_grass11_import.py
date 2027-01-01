"""The grass picture _w11 (map v4.3, 27 December 2026).   Windowless, log workers/w9g11.txt.   Afterwards '_w11' has to stand first in the list of versions in both copies of grass_r1.py.   Claude, for Project Bracknell"""
import os, time, traceback, glob
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9g11.txt'
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); TA, CS = unreal.TextureAddress, unreal.TextureCompressionSettings; GT = '/Game/Bracknell_v3/Grass_v1_20261226/Textures'
    for f in sorted(glob.glob(B + r'\w3\grass11\T_Grass_D_*_w11.png')):
        nm = os.path.basename(f)[:-4]; k = unreal.AssetImportTask()
        for a_, b_ in dict(filename=f, destination_path=GT, destination_name=nm, automated=True, save=False, replace_existing=True).items(): k.set_editor_property(a_, b_)
        AT.import_asset_tasks([k]); x = unreal.load_asset(GT + '/' + nm)
        for a_, b_ in dict(compression_settings=CS.TC_GRAYSCALE, srgb=False, address_x=TA.TA_CLAMP, address_y=TA.TA_CLAMP, filter=unreal.TextureFilter.TF_BILINEAR, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE, lod_group=unreal.TextureGroup.TEXTUREGROUP_WORLD).items(): x.set_editor_property(a_, b_)
        E.save_asset(GT + '/' + nm, only_if_is_dirty=False); say(nm, x.blueprint_get_size_x())
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1800:])
