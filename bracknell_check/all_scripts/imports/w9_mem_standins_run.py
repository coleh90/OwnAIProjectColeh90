"""Works through mem\\standins.json in an Unreal without a window: a smaller stand-in net for each mesh (see w9_mem_standins.py), saves it, goes on for at most 12 minutes, then ends; the next start goes on where this one stopped.      Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
Started by w9_mem_standins_night.py (windowless.run) while NO other Unreal is open: an open editor holds these files."""
import json, os, time, traceback
P = os.environ.get('BRK_P') or r'C:\Town'; W = os.path.join(P, 'Saved', 'Claude_2026-12-24'); LOG = os.path.join(W, 'workers', 'w9si.txt'); PLAN = os.path.join(W, 'mem', 'standins.json'); DONE = os.path.join(W, 'mem', 'standins_done.json')
SHARE = .01; MOST = 720.0
if os.path.exists(LOG): os.remove(LOG)
def say(*a):
    with open(LOG, 'a', encoding='utf-8') as h: h.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
def note(d):
    with open(DONE + '.t', 'w') as h: json.dump(d, h)
    os.replace(DONE + '.t', DONE)
try:
    import unreal
    E = unreal.EditorAssetLibrary; J = json.load(open(PLAN)); D = json.load(open(DONE)) if os.path.exists(DONE) else {}; back = bool(J.get('back')); t0 = time.time(); word = 'back' if back else 'small'
    T = [q for q in J['meshes'] if (D.get(q['asset']) or ['no'])[0] != word and not (back and q['asset'] not in D)]; say('to do', len(T), 'of', len(J['meshes']), word); bad = []; n = 0
    for q in T:
        if time.time() - t0 > MOST: break
        a = q['asset']; m = unreal.load_asset(a)
        if m is None: bad.append((a.split('/')[-1], 'not found')); D[a] = ['no', 'not found']; continue
        before = m.get_num_nanite_triangles(); ns = m.get_editor_property('nanite_settings').copy()
        if not back and abs(before - q['nanite']) > max(2, .001 * q['nanite']): bad.append((q['label'], 'is another mesh than planned: %d, %d' % (before, q['nanite']))); continue
        ns.set_editor_property('fallback_target', getattr(unreal.NaniteFallbackTarget, q['target'] if back else 'PERCENT_TRIANGLES')); ns.set_editor_property('fallback_percent_triangles', q['share'] if back else SHARE)
        m.modify(); m.set_editor_property('nanite_settings', ns); after, net = m.get_num_nanite_triangles(), m.get_num_triangles(0)          # the setting builds the mesh once; asking for the numbers waits for it
        if abs(after - before) > max(2, .001 * before) or (not back and net > .1 * q['net'] + 400): bad.append((q['label'], 'NOT saved: Nanite %d, was %d, net %d' % (after, before, net))); D[a] = ['no', 'not as expected']; note(D); m = ns = None; continue          # not saved: the file stays as it was
        if not E.save_asset(a, only_if_is_dirty=False): bad.append((q['label'], 'could not be saved')); m = ns = None; continue
        D[a] = [word, net]; n += 1; k = m.get_outermost(); m = ns = None; unreal.EditorLoadingAndSavingUtils.unload_packages([k]); k = None
        if n % 20 == 0: note(D); say('%d done, %.0f s, last %s net %d of %d' % (n, time.time() - t0, q['label'], net, after))
        if n % 40 == 0: unreal.SystemLibrary.collect_garbage()
    note(D); left = sum((D.get(q['asset']) or ['?'])[0] not in (word, 'no') for q in J['meshes']) if not back else sum((D.get(q['asset']) or ['back'])[0] == 'small' for q in J['meshes'])
    say('made', n, 'in %.0f s' % (time.time() - t0), 'not as expected', bad[:8] or 'none'); say('LEFT', left); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
