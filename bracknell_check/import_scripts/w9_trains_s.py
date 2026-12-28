"""The trains at Bracknell and Martins Heron once more, the day of the wide map, but trains to London stop 32 m further back at Bracknell, in front of the signal; sequences of their own.  Windowless, log workers/trains_s.txt.   Claude, 28 December 2026, for Project Bracknell.   NOT RUN YET."""
import sys, os, time, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\trains_s.txt'
for p in (B + r'\trains_live', B + r'\unreal_scripts_r16'): sys.path.insert(0, p)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(q) for q in a) + '\n')
try:
    import builtins; builtins.print = say
    import unreal, live_trains_r1 as LT
    LT.say = say; LT.warn = lambda s: say('WARNING', s); LT.DRY_RUN = False; LT.DEST = '/Game/Bracknell_v3/Town_v4_3/Trains_day_s'; LT.MESHES = '/Game/Bracknell_v3/Houses'; LT.DATA = B + r'\trains_live_v43s\live'
    t = time.time(); say('begin', LT.DEST); LT.make(hours='all'); say('made %.0f s' % (time.time() - t))
    import train_look_r1 as K
    K.ROOTS = (LT.DEST,); K.use('today', dry=True); n = K.use('today'); K.show(); say('look', n, '%.0f s' % (time.time() - t)); say('DONE')
except BaseException: say('STOPPED ' + traceback.format_exc()[-2500:])
