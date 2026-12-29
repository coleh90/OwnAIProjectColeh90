"""Puts the buses' day c2 into map v4.3 in place of c1 and tells the walking script about it.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.   Order: buses_worker_c2 (windowless) -> on() -> script() -> save"""
import unreal, os, sys, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); R16 = os.path.join(B, 'unreal_scripts_r16'); sys.path[:0] = [p for p in (HERE, R16) if p not in sys.path]
def on():
    import live_buses_c2 as LB
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([LB.DEST], True); LB.DRY_RUN = False; LB.MAP = '/Game/Maps/Bracknell_v4_3_Landscape2m'; print('buses', str(LB.on('08:00'))[:300])
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a, unreal.LevelSequenceActor): print('  %s plays %s' % (a.get_actor_label(), a.get_sequence().get_path_name()))
def script():
    """the walking script reads which hours exist from the day's own list"""
    for p in (os.path.join(R16, 'walk_r7.py'), os.path.join(HERE, 'walk_r7_look.py')):
        if not os.path.exists(p): continue
        s = open(p, encoding='utf-8').read(); n = s.count("'buses_live_c1'")
        if n: q = p[:-3] + '_before_c2.py'; os.path.exists(q) or shutil.copy2(p, q); open(p, 'w', encoding='utf-8').write(s.replace("'buses_live_c1'", "'buses_live_c2'"))
        print(os.path.basename(p), 'places changed', n)
