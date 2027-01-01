"""stages of 28 December's evening for go_all.py, which reads this file by itself: sounds, the trains' new stopping place, and the switch of the game's scripts.   Claude, 28 December 2026
Order: paints1228, sound2, trains_s (windowless, Unreal may be closed) - drive3, rail_signals, trains_s_on, trains_old (open editor) - switch1229 - pictures."""
def sound2(): win('w9_sound2.py', 'sound2', want=r'DONE', limit=2400)
def trains_s(): win('w9_trains_s.py', 'trains_s', want=(r'look', r'DONE'), limit=3000)
def trains_s_on():
    ue('trains new day: files', "unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/Bracknell_v3/Town_v4_3/Trains_day_s', '/Game/Bracknell_v3/Town_v4_0/Sound'], True); print('ok')", 300, want='ok')
    ue('trains new day: on', """import os, sys
B = r'%s'
for p in (B + r'\\trains_live', B + r'\\unreal_scripts_r16'):
    if p not in sys.path: sys.path.append(p)
import live_trains_r1 as LT
LT.say = print; LT.warn = lambda q: print('WARNING', q); LT.DRY_RUN = False; LT.DEST = '/Game/Bracknell_v3/Town_v4_3/Trains_day_s'; LT.DATA = B + r'\\trains_live_v43s\\live'
print('on:', LT.on('08:00', any_map=True))
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.LevelSequenceActor): print('player', a.get_actor_label(), a.get_sequence().get_path_name())
""" % B, 300, want=(r'on: True', r'player Live trains player /Game/Bracknell_v3/Town_v4_3/Trains_day_s/'))
def switch1229():
    """the game's scripts: the old ones stay beside the new ones as ..._before_1229.py; may be run again"""
    import shutil
    R = os.path.join(B, 'unreal_scripts_r16'); N = os.path.join(R, 'new_1229')
    for rel in ('walk_r7.py', 'aboard_r1.py', 'streets_r1.json', os.path.join('drive_new', 'drive_r1.py'), os.path.join('drive_new', 'nav_r1.py'), os.path.join('drive_new', 'satnav.bin'), 'rail_signals_r1.py', 'rail_signals.json'):
        a, b = os.path.join(N, os.path.basename(rel)), os.path.join(R, rel); q = b.replace('.py', '_before_1229.py')
        if os.path.exists(b) and b.endswith('.py') and not os.path.exists(q) and open(a, 'rb').read() != open(b, 'rb').read(): shutil.copy2(b, q)
        shutil.copy2(a, b); say('  in place:', rel)
def switch1229_back():
    import shutil
    R = os.path.join(B, 'unreal_scripts_r16')
    for rel in ('walk_r7.py', 'aboard_r1.py', os.path.join('drive_new', 'drive_r1.py')):
        b = os.path.join(R, rel); q = b.replace('.py', '_before_1229.py')
        if os.path.exists(q): shutil.copy2(q, b); say('  the old one again:', rel)
