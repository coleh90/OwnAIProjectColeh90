"""The buses' day c3: the sequences, made by a windowless Unreal while the editor stays free.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.   log: Saved\\Claude_2026-12-24\\workers\\buses_c3.txt
May be run again: a day that is complete is left alone; what an interrupted run left (only /Game/Bracknell_v3/Town_v4_3/Buses_day_c3, only its own LS_Buses_ files) is removed and made afresh."""
import sys, os, time, json, traceback, unreal
P = os.environ.get('BRK_P') or r'C:\Town'; B = os.path.join(P, 'Data', 'Incoming', 'Claude_2026-12-24'); sys.path[:0] = [os.path.join(B, 'unreal_scripts_r16'), os.path.join(B, 'w3')]; LOG = os.path.join(P, 'Saved', 'Claude_2026-12-24', 'workers', 'buses_c3.txt'); os.makedirs(os.path.dirname(LOG), exist_ok=True)
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(q) for q in a) + '\n')
try:
    import live_buses_c3 as LB
    LB.say = say; LB.warn = lambda s: say('WARNING', s); LB.DRY_RUN = False; t0 = time.time(); say('START', LB.SET, LB.DEST, LB.DATA); E = unreal.EditorAssetLibrary; H = sorted(LB.meta()['hours']); N = ['LS_Buses_H%s' % h for h in H] + ['LS_Buses_Day']
    made = LB._made_hours(); there = [n for n in N if E.does_asset_exist(LB.DEST + '/' + n)]
    if made == H and len(there) == len(N): say('complete already: %d hours' % len(H))
    else:
        for n in there: say('left by an interrupted run, removed:', n, E.delete_asset(LB.DEST + '/' + n))
        f = os.path.join(LB.DATA, 'made_in_unreal.json')
        if os.path.exists(f): os.remove(f)
        LB.make(hours='all'); there = [n for n in N if E.does_asset_exist(LB.DEST + '/' + n)]
        if len(there) != len(N): raise RuntimeError('only %d of %d sequences are there' % (len(there), len(N)))
        i = json.load(open(f)); say('hours made %d, bus parts missing: %s' % (len(i['hours']), i['missing']))
    say('made in %.0f s' % (time.time() - t0)); say('DONE')
except BaseException: say('STOPPED ' + traceback.format_exc()[-2500:])
