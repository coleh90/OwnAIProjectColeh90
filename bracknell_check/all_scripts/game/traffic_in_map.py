"""The moving traffic into the new map: one actor with the hidden cars, ten headlights (next/traffic/out/traffic_r1.py).     Claude, 25 December 2026, for Project Bracknell.   Used by round6 in my second editor"""
import importlib, os, sys, unreal, round3 as r3
m = r3.m; BASE = r3.BASE; OWN = '/Game/Bracknell_v3/Vehicles/Traffic_20261225_r1'
def usage():
    """these few materials are worn by instances: said beforehand, or the editor would do it in the first game and leave them unsaved"""
    E, ME = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary; n = 0
    for a in E.list_assets(OWN, recursive=True, include_folder=False):
        o = unreal.load_asset(str(a).split('.')[0])
        if not isinstance(o, unreal.Material): continue
        for u in ('MATUSAGE_INSTANCED_STATIC_MESHES', 'MATUSAGE_NANITE'):
            v = getattr(unreal.MaterialUsage, u, None)
            if v is not None and not ME.has_material_usage(o, v): ME.set_material_usage(o, v); n += 1
        E.save_loaded_asset(o, only_if_is_dirty=True)
    return n
def traffic():
    p = os.path.join(BASE, 'traffic_r1')
    if p not in sys.path: sys.path.insert(0, p)
    import traffic_r1 as TR; importlib.reload(TR); m.say('   traffic from ' + TR.__file__ + ', material uses set: %d' % usage()); r3.quiet(TR.prepare); m.save_some()
