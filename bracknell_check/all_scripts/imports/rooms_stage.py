"""Stage file for go_all.py (the driver's more() reads it in): rooms behind the windows of the homes.   Claude (helper window_rooms), 27 December 2026, for Project Bracknell.
NOT RUN YET (tried with the driver itself against the strict pretend editor: next/window_rooms/test/strict_w9.py).   Notes: next/window_rooms/NOTES.md
Needs beside it in w3: w9_window_rooms.py, window_rooms.json, T_WindowRooms_atlas.png, T_WindowRooms_ground.png.
g.run('rooms')        paint, pictures and children (windowless), check, then forty kit volumes a job: overrides set, saved, let go again.  May be stopped and run again: it only adds what is missing.
                      A kit volume that is made anew afterwards has no overrides: run g.run('rooms', again=True) once more at the end of a session (after r27, p27 and the like).
g.run('rooms_back')   takes the overrides off again: the old dim boxes are back.  The new files stay and harm nobody."""
def rooms():
    win('w9_window_rooms.py', 'w9wr', want=r'made: paint'); scan('Window_rooms_20261227'); L = 'import w9_window_rooms as r; '          # scan() waits until the paint is compiled in the open editor and stops if it stays at 0 instructions: then nothing is placed
    o = ue('rooms check', L + 'r.check()', 300, want=r'missing: \[\]'); n = int(re.search(r'kit volumes (\d+)', o)[1]); tot = 0
    for a in range(0, n, 40):
        o = ue('rooms %d' % a, L + 'r.go(%d, %d)' % (a, a + 40), 600, want=r'windows set \d+', bad=(r'NOT set', r'stopped:')); tot += int(re.search(r'windows set (\d+)', o)[1]); save(); ue('rooms let go %d' % a, L + 'r.let_go(%d, %d)' % (a, a + 40), 300)
    say('  rooms: %d kinds of window piece newly painted in %d kit volumes' % (tot, n))
def rooms_back():
    L = 'import w9_window_rooms as r; '; o = ue('rooms check', L + 'r.check()', 300); n = int(re.search(r'kit volumes (\d+)', o)[1])
    for a in range(0, n, 40): ue('rooms off %d' % a, L + 'r.back(%d, %d)' % (a, a + 40), 600, want=r'overrides taken off \d+', bad=(r'NOT taken off', r'stopped:')); save(); ue('rooms let go %d' % a, L + 'r.let_go(%d, %d)' % (a, a + 40), 300)
