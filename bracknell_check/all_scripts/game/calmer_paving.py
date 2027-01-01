"""windowless: the pale paving of The Lexicon a quarter darker (it was as bright as the white walls in the sun).   Claude, 25 December 2026"""
import time, traceback, unreal
L = open(r'C:\Town\Saved\Claude_2026-12-24\workers\paving.txt', 'a', encoding='utf-8')
def say(*a): L.write(time.strftime('%H:%M:%S ') + ' '.join(str(q) for q in a) + '\n'); L.flush()
try:
    MEL, E = unreal.MaterialEditingLibrary, unreal.EditorAssetLibrary; D = '/Game/Bracknell_v3/Landmarks/Places_town13_20261225/Materials/'; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([D[:-1]], True)
    for n, k in (('MI_LM_LX_lx_pave', .74), ('MI_LM_LX_lx_pave_buff', .78), ('MI_LM_LX_bw_pavelight', .72), ('MI_LM_TE_t_platpave', .85)):
        m = unreal.load_asset(D + n); c = MEL.get_material_instance_vector_parameter_value(m, 'Tint'); say(n, 'before', c.r, c.g, c.b, [str(q) for q in MEL.get_vector_parameter_names(m)])
        MEL.set_material_instance_vector_parameter_value(m, 'Tint', unreal.LinearColor(k, k, k, 1.0)); MEL.update_material_instance(m); c = MEL.get_material_instance_vector_parameter_value(m, 'Tint'); say('   now', round(c.r, 3), 'saved', E.save_loaded_asset(m, only_if_is_dirty=False))
    say('DONE')
except BaseException: say('STOPPED ' + traceback.format_exc()[-900:])
L.close()
