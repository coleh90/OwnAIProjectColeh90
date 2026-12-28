"""the stage 'rail_signals' for go_all.py, which reads this file by itself: seven railway signals that change with the trains (next/rail_signals).   Claude, 28 December 2026.   Beside it in w3: rail_signals.json, w9_rail_signals.py; in unreal_scripts_r16: rail_signals.json, rail_signals_r1.py and the walk_r7 that calls it."""
def rail_signals():
    if not done().get('paints1228'): paints1228(); mark('paints1228')          # in drive3_stage.py
    L = 'import importlib, w9_rail_signals as i; importlib.reload(i); '
    ue('railway signals check', L + 'i.check()', 300, want=r'paints missing \[\]'); ue('railway signals shapes', L + 'i.kit()', 600, want=r'kit done 4'); ue('railway signals stand', L + 'i.stand()', 600, want=r'stands (\d+) of \1')
