"""The sounds of sound_r2 as assets (370 small ones: buses, trains, old trains, rooms, station loudspeakers).  Windowless, log workers/sound2.txt.   Claude, 28 December 2026, for Project Bracknell.   NOT RUN YET."""
import sys, os, time, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\sound2.txt'; sys.path.insert(0, B + r'\unreal_scripts_r16')
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(q) for q in a) + '\n')
try:
    import builtins; builtins.print = say
    import unreal; unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/Bracknell_v3/Town_v4_0/Sound'], True)
    import sound_r2 as S; t = time.time(); S.prepare(); import json; L = json.load(open(os.path.join(S.FILES, 'levels.json'), encoding='utf-8')); lack = [n for n in L if not unreal.EditorAssetLibrary.does_asset_exist(S.DEST + '/T5_' + n)]; say('sounds', len(L), 'missing', len(lack), lack[:5], '%.0f s' % (time.time() - t)); say('DONE' if not lack else 'STOPPED some are missing')
except BaseException: say('STOPPED ' + traceback.format_exc()[-1800:])
