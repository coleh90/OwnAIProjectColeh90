"""the stage 'trees' of go_all.py (its more() takes this file by itself): after every stage that clears trees for its own place (sites, land, rails, r27, p27), before 'woods'.
46 squares of a kilometre; every square is saved and marked, so the stage can be stopped and begun again.  At its end the list of the ivy (w3\\edges\\ivy.json.gz) is exchanged, so that 'woods' hangs it on the right trunks; the old list stays beside it as ivy_before_trees.json.gz.
Way back: ue('trees back', 'import w9_trees as t; t.back()') and the old ivy list.   Without the 9,700 crowns that the laser saw and the map never had: t.go(square, more=False)"""
def trees():
    import json, shutil
    win('w9_tree_import.py', 'w9tr', want=r'DONE'); scan('Trees_20261227'); L = 'import w9_trees as t; '
    ue('trees check', L + 't.check()', 300, want=r'shapes missing: \[\] \| volumes missing: \[\]'); o = ue('trees squares', L + 'print("SQ " + t.json.dumps(t.squares()))', 200, want=r'SQ \['); Q = json.loads(re.search(r'SQ (\[.*\])', o)[1])
    for q in Q:
        if done().get('trees:' + q): continue
        ue('trees ' + q, L + 't.go(%r)' % q, 900, want=r'new pieces|there already')
        for i in range(12):
            time.sleep(3); o = ue('trees count ' + q, L + 't.count(%r)' % q, 300)
            if re.search(r'not as planned \{\}', o): break
        else: raise Stop('trees %s: not all pieces came: %s' % (q, o[-300:]))
        save(); mark('trees:' + q)
    a, b, c = [os.path.join(W3, *p) for p in (('edges', 'ivy.json.gz'), ('edges', 'ivy_before_trees.json.gz'), ('trees', 'ivy.json.gz'))]
    if not os.path.exists(b): shutil.copy2(a, b)
    shutil.copy2(c, a); say('  ivy list exchanged, for the stage woods')
