"""the stage 'signals' for go_all.py, which reads this file by itself: traffic lights and signal crossings of the whole town in the British arrangement (next/signals).   Claude, 27 December 2026, for Project Bracknell
Beside it in w3: signals.json, signals_base_road.npy, signals_base_pave.npy, w9_signals.py, w9_signals_pc.py, and int_rows' w9_r27.py, w9_r27_pc.py and w9_settle.py.  After r27islands, r27centre, r27route2 (posts stand on their ground) and opladen (its red surfacing).
May be run again with a newer signals.json.  It takes the generator's own signal posts out; route2's 14, the bus link's 4 and everything of w9_move_poles stay."""
def signals():
    import importlib
    for k in ('r27islands', 'r27centre', 'r27route2', 'opladen'):
        if not done().get(k): raise Stop('signals: first the stage ' + k)
    L = 'import w9_signals as i; '; o = ue('signals check', 'import importlib, w9_signals as i; importlib.reload(i); i.check()', 300, want=r'paints missing: \[\] \| street pieces not in the map: \[\]'); n = int(re.search(r'squares to stand (\d+)', o)[1])
    ue('signals dump', L + 'i.dump()', 1800, want=r'dump done'); [sys.modules.pop(k, None) for k in ('w9_signals_pc', 'w9_r27_pc', 'w9_settle')]; say('  signals on the ground of the map:', importlib.import_module('w9_signals_pc').settle())
    ue('signals shapes', L + 'i.kit()', 900, want=r'kit done'); ue('signals old lines cut', L + 'i.cut()', 1200, want=r'cut done')
    ue('signals kerbs dump', L + 'i.dump_drop()', 900, want=r'dump done'); say('  signals:', importlib.import_module('w9_signals_pc').drops()); ue('signals kerbs out', L + 'i.cut_drop()', 900, want=r'cut done'); ue('signals lay', L + 'i.lay()', 900, want=r'laid \d+', bad=r'NOT laid'); ue('signals heights of the posts', L + 'i.heights()', 600, want=r'rows done'); ue('signals bollards', L + 'i.bollards()', 300, want=r'bollards on my islands')
    for a in range(0, n, 8): ue('signals stand %d' % a, L + 'i.stand(%d, %d)' % (a, a + 8), 600, want=r'squares of', bad=r'NOT placed')
    ue('signals old posts out', L + 'i.take()', 900, want=r'taken out'); time.sleep(20); ue('signals count', L + 'i.count()', 300, want=r'not as planned \{\}'); ue('signals look', L + 'i.look()')
