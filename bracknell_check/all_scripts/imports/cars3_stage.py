"""stage for go_all.py: the new car bodies of next/cars3 (27 Dec).  NOT RUN YET in Unreal.  Needs w3\\cars3\\ (set.json + 24 FBX), w9_cars3_import.py, w9_cars3.py.  After every stage that takes cars out or puts volumes in (sites, p27, r27); it adds and moves nothing.
Twelve kit volumes at a time, each lot saved and marked, so it can be stopped and begun again.  Way back: ue('cars back', 'import w9_cars3 as c; c.back()', 1800), then save().
The cars one drives (SM_Drive_*) are another set: see next/cars3/NOTES.md."""
def cars3():
    win('w9_cars3_import.py', 'w9c3', want=r'DONE', limit=2400); scan('Cars_20261227'); L = 'import w9_cars3 as c; '
    o = ue('cars check', L + 'c.check()', 300, want=r'new meshes missing: \[\]'); n = int(re.search(r'kit volumes (\d+)', o)[1])
    for i in range(0, n, 12):
        if done().get('cars3:%d' % i): continue
        ue('cars %d' % i, L + 'c.go(%d, %d)' % (i, i + 12), 900, want=r'piece counts kept'); time.sleep(3); ue('cars count %d' % i, L + 'c.count(%d, %d)' % (i, i + 12), 300, want=r'old 0\b'); save(); mark('cars3:%d' % i)
