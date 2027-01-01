"""the stages 'paints1228' and 'drive3' for go_all.py, which reads this file by itself.   Claude, 28 December 2026
Files first: w3\\w9_paints_1228.py, w9_drive3.py and this one; unreal_scripts_r16\\drive_new\\drive_r1.py (the old one kept as drive_r1_before_1229.py), nav_r1.py, satnav.bin."""
def paints1228():
    win('w9_paints_1228.py', 'w9p28', want=r'DONE'); scan('Rail_signals_20261228', 'Drive_20261228')
def drive3():
    if not done().get('paints1228'): paints1228(); mark('paints1228')
    L = 'import importlib, w9_drive3 as i; importlib.reload(i); '; ue('cars check', L + 'i.check()', 300, want=(r'map lines there True', r'paints missing \[\]', r'map on the screen True')); ue('cars screen', L + 'i.screen()', 300, want=r'screen made True'); ue('cars ready', L + 'i.ready()', 300, want=r'screens in the map 2 of 2')
