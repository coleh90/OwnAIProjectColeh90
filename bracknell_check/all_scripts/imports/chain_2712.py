"""the long run of the night of 27 December 2026: every stage in order, each saved by the driver; a stage that stops is told and passed over, unless the memory is short or Unreal is gone.   Claude"""
import sys, os, time, re
W3 = os.path.dirname(os.path.abspath(__file__)); W3 in sys.path or sys.path.insert(0, W3)
import go_all as g
IN = ['golden_retriever','sainsburys','waitrose','morrisons','lidl','aldi','mands','spar_binfield_rd','coop_bucklers','coop_crowthorne','tesco_mh','tesco_warfield','shell','bp_bagshot_rd','sainsburys_fuel','esso_binfield_rd','esso_downshire','bp_wokingham_rd','esso_london_rd','bp_crowthorne','tesco_warfield_fuel']
def near():
    import p27_stage; return 'p27:' + ','.join(k for k in p27_stage.which('near')[0] if k != 'mh_bridge')
A = ['in2:' + p for p in IN] + ['in2:' + ','.join(IN), 'shells', 'opladen', 'r27islands', 'r27centre', 'r27lamps', 'r27poles', 'r27route2', 'r27subway', 'signals', 'p27paints', 'NEAR', 'mh_road', 'p27:again', 'p27:crowthorne', 'r27stations', 'rails', 'r27small', 'solids', 'faults', 'faults_late']
def alive(limit=600):
    t = time.time()
    while time.time() - t < limit:
        try: g.ue('is the map there', 'import unreal\nprint("READY", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name())', 60, want=r'READY Bracknell_v4_3'); return True
        except Exception as e: time.sleep(8)
    return False
def go(L=None, limit=600):
    out = []; t0 = time.time(); g.say('CHAIN starts')
    if not alive(limit): g.say('CHAIN: Unreal does not answer'); print('UNREAL DOES NOT ANSWER'); return
    for n in L or A:
        n = near() if n == 'NEAR' else n
        if g.done().get(n): continue
        t = time.time(); ok = g.run(n); k = '%s %s %.0f s left %.1f GB' % (n[:40], 'ok' if ok else 'STOPPED', time.time() - t, g.free()); out.append(k)
        if not ok:
            last = [l for l in open(g.LOG, encoding='utf-8', errors='replace').read()[-6000:].splitlines() if 'STOPPED' in l][-1:]; out.append('     ' + (last[0] if last else '')[-420:])
            if last and re.search(r'GB of memory left', last[0]): out.append('MEMORY SHORT: open Unreal again, then go on'); break
            if not alive(120): out.append('UNREAL DOES NOT ANSWER'); break
            try: g.save()
            except Exception as e: out.append('not saved: ' + str(e)[-160:]); break
    g.say('CHAIN ends'); print('\n'.join(out)); print('%.0f min' % ((time.time() - t0) / 60))

B = ['shells', 'p27:bracknell', 'p27:crowthorne', 'mh_road', 'r27stations', 'buses3', 'r27route2_later', 'grass12', 'r27grass', 'NEAR', 'p27:again', 'rails', 'r27small', 'solids', 'faults', 'faults_late', 'cars3', 'trees', 'woods', 'p27plants', 'r27undergrowth', 'rooms', 'menu']
def quiet(L=None, limit=600):
    """the same, but only the short list at the end is printed (everything stands in go_all.txt)"""
    import io, contextlib, builtins; b = io.StringIO(); say = g.say
    with contextlib.redirect_stdout(b): go(L, limit)
    t = b.getvalue(); i = t.rfind('CHAIN ends'); print(t[i:][-3500:] if i >= 0 else t[-1500:])
