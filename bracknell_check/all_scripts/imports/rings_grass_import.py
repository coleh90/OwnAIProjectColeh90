"""rings_grass_import.py : the grass pictures of the squares with the new gardens (made by rings_pc.grass) come into the project under new names (..._w31).   Windowless; the older pictures stay.   Claude, 27 December 2026, for Project Bracknell"""
import os, time, json, traceback
P = os.environ.get('BRK_P') or r'C:\Town'; S_ = os.sep; W3 = S_.join((P, 'Data', 'Incoming', 'Claude_2026-12-24', 'w3')); LOG = S_.join((P, 'Saved', 'Claude_2026-12-24', 'workers', 'w9rg.txt'))
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal, re
    J = json.load(open(W3 + S_ + 'rings_grass_job.json')); E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); GT = '/Game/Bracknell_v3/Grass_v1_20261226/Textures'; keys = ('address_x', 'address_y', 'filter', 'mip_gen_settings', 'lod_group', 'srgb', 'never_stream', 'compression_no_alpha', 'compression_settings')
    for q in J['pictures']:
        nm = q['name']; like = next((n for n in (q['like'], re.sub(r'_w\d+$', '', q['like'])) if E.does_asset_exist(GT + '/' + n)), q['like']); old = unreal.load_asset(GT + '/' + like)          # (a picture that lies in w3 but was never brought in: the settings of the first one are the same)
        if old is None: raise RuntimeError('not in the project: ' + q['like'])
        k = unreal.AssetImportTask(); [k.set_editor_property(a, b) for a, b in dict(filename=q['file'].replace('/', S_), destination_path=GT, destination_name=nm, automated=True, save=False, replace_existing=True).items()]; AT.import_asset_tasks([k]); x = unreal.load_asset(GT + '/' + nm)
        if x is None: raise RuntimeError('did not come in: ' + nm)
        for a in keys: x.set_editor_property(a, old.get_editor_property(a))          # the same settings as the picture whose place it takes
        E.save_asset(GT + '/' + nm, only_if_is_dirty=False); say(nm, x.blueprint_get_size_x(), 'like', q['like'], old.blueprint_get_size_x())
    say('DONE')
except BaseException: say('STOPPED', traceback.format_exc()[-1500:])
