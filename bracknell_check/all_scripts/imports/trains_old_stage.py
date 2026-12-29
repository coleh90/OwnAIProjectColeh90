"""One more stage for go_all.py: the trains of about 2010 as a second choice (next/trains_old/NOTES.md, "How to switch", step 2).  It waits until the import has really ended: trains_old_r1.bring() goes on in the editor's own ticks after it has returned, and make_all() straight after it would make plain boxes for coaches and leave them alone for ever.
Files first (NOTES.md, step 1).  In go_all.more(), one more pair in the list:  ('', 'trains_old_stage')     then  g.run('trains_old')
stage_test, 27 December 2026.   NOT RUN IN UNREAL; tried with the real go_all.py against the strict pretend editor, with three hours of the day instead of eighteen."""
import re, time
L = 'import trains_old_r1 as OLD; OLD.DRY_RUN = False\n'
PARTS = L + """lack = []
for k in OLD.LINES: OLD.line(k); M = OLD.meta(); lack += sorted({n for K in M['kinds'].values() for n in [K['mesh']] + [q['mesh'] for q in K['parts']] if not OLD.find(n)})
print('parts missing', lack)"""
def go(G, hours='06-23', limit=3600):
    ue = G.ue; ue('older trains, import starts', L + 'OLD.bring()', 300, want=r'round three'); t = G.time.time()
    while True:          # bring() goes on in the editor's own ticks after it has returned
        G.time.sleep(15); o = ue('older trains, import', 'import round3 as r3; r3.state(); print("FAULT", r3.S["err"][-600:] if r3.S["err"] else "none")', 300)
        if 'FAULT none' not in o: raise G.Stop('older trains: the import stopped: ' + o[-700:])
        if 'not running' in o: break
        if G.time.time() - t > limit: raise G.Stop('older trains: the import still runs after %d s' % limit)
    ue('older trains, parts', PARTS, 300, want=r'parts missing \[\]')          # with a part missing make_all() would make plain boxes, and leave them alone for ever
    G.save(); ue('older trains, their day', L + 'OLD.make_all(%r)' % hours, limit, want=r'made \d+ hour sequences|is there already', bad=r'NOT found'); ue('older trains, two sleeping players', L + 'OLD.put_all()', 300, want=r'2 players put in')
def stages(mod): return dict(trains_old=lambda: go(mod))
