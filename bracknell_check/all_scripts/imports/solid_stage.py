"""stage file for go_all.py (read in there: only functions without arguments, everything else stays inside them).   Claude, walktest, 27 December 2026, for Project Bracknell.   Tried with the real driver against a pretend editor only.
solids        unseen solid pieces for shelves, tills, counters, tables and shop windows of the 21 insides (w9_solid.py, w3\\solids\\solid_*.json.gz): one no longer walks through them.  After in2 (and shells); only places whose inside stands in the map get theirs, so run it again after more insides have come: g.run('solids', again=True)
solids_out    all of them out again.   Nothing in walk_r7.py has to change (the names of the meshes begin with SM_Rail_E)."""
def solids():
    L = 'import w9_solid as w; '; o = ue('solids which', L + 'R = w.check(); print("READY " + w.json.dumps(R))', 300, want=r'can go in'); R = json.loads(re.search(r'READY (\[.*\])', o)[1]); f = os.path.join(W3, 'solids', 'felt.json'); S = json.load(open(f)) if os.path.exists(f) else {}
    if not R: raise Stop('solids: no inside stands in the map yet (in2, medical2 or the rooms behind the windows first)')
    for i in range(0, len(R), 6): Q = R[i:i + 6]; ue('solids ' + ' '.join(Q)[:60], L + 'w.go(%r)' % (Q,), 900, want=r'solids stand: %d of %d' % (len(Q), len(Q)))
    save(); time.sleep(5)
    for p in R:          # from one free place in each room the ray at knee height must meet a solid
        if p in S: ue('solids felt in ' + p, L + 'w.feel(%r, %r, %r, %r)' % (p, *S[p]), 60, want=r'SM_Rail_E_solid')
def solids_out():
    ue('solids out', 'import w9_solid as w; w.back()', 300, want=r'solids taken away')
