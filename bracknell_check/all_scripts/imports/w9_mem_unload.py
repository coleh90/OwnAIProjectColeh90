"""Lets go of the volumes that the building scripts brought into the open editor (load_actors) and never gave back.  They stay in the map as they are: only this editor's memory forgets them, the game still brings them in round the player.      Claude, 27 December 2026, for Project Bracknell.   NOT RUN IN UNREAL YET (tried with a pretend editor).
After every stage that is SAVED:
    import w9_mem_unload as u; u.go()            all ' kit ' volumes;  u.go(None) everything that should only come near the player;  it refuses while somebody plays or anything is unsaved
    (next job, some seconds later)   import w9_mem_unload as u; u.state()        how many are left, how much came back
    u.again()                                    brings the same ones back
Calls: WorldPartitionBlueprintLibrary.unload_actors (Epic's Python pages 5.8), the counterpart of load_actors."""
import json, os, sys, time
import unreal
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.append(HERE)
import w9_mem_look as look
W = unreal.WorldPartitionBlueprintLibrary; LIST = os.path.join(look.OUT, 'let_go.json'); S = globals().get('S') or dict(before=None, words=None, n=0)
def loose(words=(' kit ',)):
    """[(label, guid)] of what is in the memory although it should only come near the player"""
    here = {a.get_editor_property('actor_guid').to_string() for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()}; L = []
    for d in look.descs():
        g = d.get_editor_property('guid'); l = str(d.get_editor_property('label'))
        if d.get_editor_property('is_spatially_loaded') and g.to_string() in here and (words is None or any(w in l for w in words)): L.append((l, g))
    return L
def unsaved():
    X = unreal.EditorLoadingAndSavingUtils; return [p.get_name() for p in list(X.get_dirty_map_packages()) + list(X.get_dirty_content_packages())]
def go(words=(' kit ',), unpin=False):
    if look.playing(): print('somebody is playing: not now'); return 0
    bad = unsaved()
    if bad: print('NOT let go: %d things are unsaved, save first (damp_r1.save): %s' % (len(bad), bad[:4])); return 0
    L = loose(words); S.update(before=look.memory(), words=words, n=len(L))
    if not L: print('nothing to let go'); return 0
    os.makedirs(look.OUT, exist_ok=True); json.dump([[l, g.to_string()] for l, g in L], open(LIST, 'w'))
    if unpin: W.unpin_actors([g for _, g in L])          # only if state() still finds them afterwards: a pin set by hand in the Outliner goes too
    W.unload_actors([g for _, g in L]); unreal.PCGBlueprintHelpers.flush_pcg_cache(); unreal.SystemLibrary.collect_garbage(); n = len(L); L = None
    print('asked to let go: %d;  before: left %.1f GB, this Unreal %.1f;  look with state() in the next job' % (n, S['before']['left'], S['before']['unreal'])); return n
def state():
    m = look.memory(); L = loose(S['words'] if S['before'] else (' kit ',)); print('still in the memory: %d %s;  left %.1f GB, this Unreal %.1f' % (len(L), [l for l, _ in L[:4]], m['left'], m['unreal']))
    if S['before']: b = S['before']; print('let go %d: %+.1f GB left, this Unreal %+.1f GB' % (S['n'] - len(L), m['left'] - b['left'], m['unreal'] - b['unreal']))
def again():
    want = {g for _, g in json.load(open(LIST))} if os.path.exists(LIST) else set(); G = [d.get_editor_property('guid') for d in look.descs()]; G = [g for g in G if g.to_string() in want]; W.load_actors(G); print('brought back', len(G)); return len(G)
