"""Two switches that save memory and cannot be seen.  For this session of Unreal only: nothing is written to a settings file, a restart puts everything back.      Claude, 27 December 2026, for Project Bracknell.   NOT RUN IN UNREAL YET (tried with a pretend editor).
    import w9_mem_light as l; l.on()        l.off() puts back what was there       l.state()
1. r.PurgeEditorSceneDuringPIE 1: while somebody plays, the editor's own picture of the town leaves the memory and comes back when the game ends (Epic, Console Variables Reference 5.8).  The game itself is the same; after Esc the editor needs a moment longer.
2. pcg.Cache.Editor.MemoryBudgetMB 256 instead of 6144: what PCG keeps of volumes that were made in this session.  Making a volume again takes a little longer, the volume is the same."""
import importlib, json, os, sys, time
import unreal
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.append(HERE)
import w9_mem_look as look
SL = unreal.SystemLibrary; NOTE = os.path.join(look.OUT, 'light_before.json')
SET = (('r.PurgeEditorSceneDuringPIE', '1'), ('pcg.Cache.Editor.MemoryBudgetMB', '256'), ('pcg.Cache.MemoryBudgetMB', '256'))          # the last one is the name of older versions; a name this Unreal does not know is left alone
S = globals().get('S') or dict(before=None)
def value(k): return SL.get_console_variable_string_value(k)
def _put(k, v): SL.execute_console_command(look.worlds()[0], '%s %s' % (k, v)); return value(k)
def line(m): return 'left %.1f GB of %.1f, this Unreal %.1f' % (m['left'], m['limit'], m['unreal'])
def on():
    if look.playing(): print('somebody is playing: do it before Play'); return False
    was = {k: value(k) for k, _ in SET}; os.makedirs(look.OUT, exist_ok=True); S['before'] = look.memory()
    if not os.path.exists(NOTE) or any(was[k] not in ('', v) for k, v in SET): json.dump(was, open(NOTE, 'w'))
    now = {k: _put(k, v) for k, v in SET if was[k] != ''}; bad = [k for k, v in SET if k in now and float(now[k] or -1) != float(v)]; empty = unreal.PCGBlueprintHelpers.flush_pcg_cache(); SL.collect_garbage()
    print('light: %s;  not known here: %s;  not taken: %s;  PCG store emptied: %s;  before: %s' % (now, [k for k in was if was[k] == ''], bad, empty, line(S['before']))); return not bad
def off():
    was = json.load(open(NOTE)) if os.path.exists(NOTE) else {}; print('back to', {k: _put(k, v) for k, v in was.items() if v != ''}); return bool(was)
def state():
    m = look.memory(); print('now: %s   %s' % (line(m), {k: value(k) for k, _ in SET})); S['before'] and print('since on(): %+.1f GB left' % (m['left'] - S['before']['left']))
