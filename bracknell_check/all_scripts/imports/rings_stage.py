"""Stages for go_all.py: the hand-made streets round Pyegrove Chase (ring 1 and 2: Hope Avenue, Tarnbrook Way, Slaidburn Green, Bowland Drive, Cabin Moss, Burn Moor Chase, Wyresdale, Bruton Way ...).   Claude, 27 December 2026, for Project Bracknell.   NOT RUN IN UNREAL YET (tried with the real driver against a pretend editor that holds a copy of these squares: next/rings_set/test).
The driver reads this file in by itself: the functions without arguments are the stages, the others are their helpers (names begin with rings_).  In this order:
    g.run('rings12_import')     windowless, the map is not touched: FBX files, 181 paints, 34 groups of homes, 1,019 small parts
    g.run('rings12')            the change itself: reads the map, does its sums on the PC, a second windowless run for the ground, then square by square (250 m): old out, new in; every square is saved and marked, so the stage can be stopped and begun again
    g.run('rings12_look')       counts everything; takes out hedges, fences, plants that another stage has put into the new gardens since: after next/hedges once more with again=True
    g.run('rings12_grass')      the game's blades of grass: none through the new drives and patios, some on the new lawns; after grass12
Way back:  g.run('rings12_back')      old meshes and paints on again, every window, fence, plant and car back in its place, ours away.  What the map held before stands in w3\\rings_back_12.json"""
NEED.setdefault('rings', 5.)          # GB of memory that must be left before one of these stages starts
RINGS_UE = 'import importlib, rings_ue as r; importlib.reload(r); '
RINGS_OK = r'homes missing \[\] \| parts missing \[\] \| pieces of the map missing \[\] \| volumes missing \[\]'
def rings12_import(): rings_bring('12')
def rings12(): rings_change('12')
def rings12_look(): rings_need('rings12'); rings_seen('12')
def rings12_grass(): rings_blades('12')
def rings12_back(): rings_undo('12')
# ---------------------------------------------------------------- helpers
def rings_need(k):
    if not done().get(k): raise Stop('first the stage ' + k)
def rings_sums(n):
    """the sums on the PC, read afresh"""
    for k in ('rings_pc', 'rings_settle', 'rings_carve'): sys.modules.pop(k, None)
    if W3 not in sys.path: sys.path.insert(0, W3)
    import rings_pc as p
    if not os.path.exists(p.p_('rings_%s.json.gz' % n)): raise Stop('rings_%s.json.gz is not in w3' % n)
    return p
def rings_win(n, limit):
    """windowless Unreal brings in what the project has not yet"""
    s = rings_sums(n).J(n)['set']; json.dump(dict(set=s), open(os.path.join(W3, 'rings_job.json'), 'w')); win('rings_import.py', 'w9ri', want=(r'missing 0 ', r'DONE'), limit=limit); ue('rings new files', 'unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([%r], True); print("ok")' % ('/Game/Bracknell_v3/Houses/Houses_%s_20261225' % s), 300, want='ok')
def rings_bring(n): p = rings_sums(n); say('  rings:', p.unpack(n)); say('  rings:', p.fbx(n)); rings_win(n, 5400); ue('rings check', RINGS_UE + 'r.check(%r)' % n, 600, want=RINGS_OK)
def rings_change(n):
    rings_need('rings%s_import' % n); D = done(); D.pop('rings%s_back' % n, None) and json.dump(D, open(DONE, 'w')); p = rings_sums(n); T = ['E%d_N%d' % tuple(t) for t in p.J(n)['tiles']]; M = 'rings%s:' % n; ue('rings check', RINGS_UE + 'r.check(%r)' % n, 600, want=RINGS_OK)
    if not any(done().get(M + t) for t in T): ue('rings old windows', RINGS_UE + 'r.windows(%r)' % n, 900, want=r'old homes found \d+')
    if not done().get(M + 'sums'):          # only once: after the first square the map is no longer what these sums were made from
        ue('rings old homes', RINGS_UE + "r.near(%r, ('homes',))" % n, 1800, want=r'near done'); ue('rings old ground', RINGS_UE + "r.near(%r, ('ground',))" % n, 1800, want=r'near done'); o = p.homes(n); say('  rings:', o)
        if not o.endswith('too many not found: {}'): raise Stop('rings: old homes are not where they should be, look first: ' + o[-600:])
        say('  rings:', p.ground(n)); say('  rings:', p.fbx(n, ['p_ground.bin'])); mark(M + 'sums')
    if not done().get(M + 'ground'): rings_win(n, 1800); mark(M + 'ground')
    for t in T:
        if done().get(M + t): continue
        ue('rings %s old faces out' % t, RINGS_UE + 'r.cut(%r, %r)' % (n, t), 1200, want=r'cut done'); ue('rings %s stand' % t, RINGS_UE + 'r.stand(%r, %r)' % (n, t), 600, want=r'stand done', bad=r'NOT stood'); ue('rings %s old things out' % t, RINGS_UE + 'r.take(%r, %r)' % (n, t), 1200, want=r'taken out'); ue('rings %s windows, fences, plants' % t, RINGS_UE + 'r.rows(%r, %r)' % (n, t), 1200, want=r'rows done', bad=r'NOT put')
        time.sleep(3); save(); mark(M + t)
    time.sleep(25); rings_seen(n)
def rings_seen(n): ue('rings count', RINGS_UE + 'r.count(%r)' % n, 600, want=r'not as planned \{\}'); ue('rings look', RINGS_UE + 'r.look(%r)' % n, 600, want=(r'lost \[\]', r'without a paint \[\]')); ue('rings strangers', RINGS_UE + 'r.strangers(%r)' % n, 900, want=r'strangers \d+'); ue('rings covers', RINGS_UE + 'r.cover(%r)' % n, 900, want=r'covers put on')
def rings_blades(n):
    rings_need('rings%s' % n)
    if not os.path.exists(os.path.join(W3, 'rings_%s_grass.npz' % n)): raise Stop('rings_%s_grass.npz is not in w3' % n)
    p = rings_sums(n); say('  rings:', p.grass(n)); win('rings_grass_import.py', 'w9rg', want=r'DONE'); newest_grass('_w31'); say('  rings:', p.cells(n))
def rings_undo(n):
    if done().get('rings%s_grass' % n):
        say('  rings:', rings_sums(n).cells(n, True))
        for d in ('grass_v1', 'unreal_scripts_r16'):          # the game reads the pictures from before again
            q = os.path.join(B, d, 'grass_r1.py'); s = open(q, encoding='utf-8').read()
            if "'_w31', " in s: open(q, 'w', encoding='utf-8').write(s.replace("'_w31', ", '', 1))
    ue('rings back', RINGS_UE + 'r.back(%r)' % n, 3000, want=r'could not \[\]'); D = {k: v for k, v in done().items() if not (k.startswith('rings%s:' % n) or k in ('rings%s' % n, 'rings%s_look' % n, 'rings%s_grass' % n))}; json.dump(D, open(DONE, 'w'))
