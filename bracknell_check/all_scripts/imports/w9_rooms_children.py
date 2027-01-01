"""Windowless: every paint that the stage 'rooms' may need for the windows of known fronts, made beforehand (in the open editor each one costs 25 seconds and memory).   28 December 2026.   Claude"""
import unreal, sys, os, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); HERE in sys.path or sys.path.insert(0, HERE)
import w9_window_rooms as r
LOG = os.path.join(os.path.dirname(r.LOG), 'w9rc.txt')
def say(*a):
    with open(LOG, 'a', encoding='utf-8') as f: f.write(time.strftime('%H:%M:%S ') + ' '.join(map(str, a)) + '\n')
try:
    if os.path.exists(LOG): os.remove(LOG)
    ar = unreal.AssetRegistryHelpers.get_asset_registry(); ar.scan_paths_synchronous(['/Game/Bracknell_v3'], False); D = r.J(); M = r.newest(r.MASTER); K = {}; n = seen = 0
    for a in ar.get_assets_by_path('/Game/Bracknell_v3', True) or []:
        if str(a.asset_class_path.asset_name) != 'StaticMesh': continue
        seen += 1; k = r.kind_of(str(a.asset_name))
        if isinstance(k, tuple): nm, q = r.numbers(k, D); K[nm] = q
    say('shapes', seen, 'paints wanted', len(K), 'parent', M.get_name())
    for nm, q in sorted(K.items()):
        if nm and not r.have('MI_T43_WinRoom_' + nm): r.child(nm, q, M); n += 1
    say('made', n); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
