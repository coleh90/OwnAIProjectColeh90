"""Starts Bracknell for PLAYING with one copy of the town in the memory instead of two: Unreal opens on its own small empty map, presses Play by itself, and the running game goes on to v4.3.  All keys, buses, weather and grass are the same scripts as always (walk_r7).      Claude, 27 December 2026, for Project Bracknell.   NOT RUN IN UNREAL YET (tried with a pretend editor).
Runs once from "Walk round Bracknell v4.3 light.cmd"; ends with the window; nothing is saved.
Why not Unreal's -game mode or a packaged game: Epic says Python works only in the editor, and the whole walk (keys, jumps, cars, buses, weather, grass) is Python.
Calls: LevelEditorSubsystem.editor_request_begin_play, GameplayStatics.open_level, UnrealEditorSubsystem.get_game_world (Epic's Python pages 5.8)."""
import sys, unreal
MAP = '/Game/Maps/Bracknell_v4_3_Landscape2m'; NAME = MAP.split('/')[-1]
B = r'C:/Town/Data/Incoming/Claude_2026-12-24'; R16 = B + '/unreal_scripts_r16'
for q in (R16, R16 + '/drive_new', B + '/w3'):
    if q not in sys.path: sys.path.insert(0, q) if q.startswith(R16) else sys.path.append(q)
S = dict(h=None, step='editor', n=0, walk=None, asked=0)
SAY = ('Bracknell is being loaded: this takes about a minute, the picture stands still meanwhile', 'then it stays black for some seconds until windows, doors, trees and grass are there')
def _say(w, l, secs):
    for i, s in enumerate(reversed(l)): unreal.SystemLibrary.print_string(w, s, True, False, unreal.LinearColor(1.0, .95, .75, 1.0), secs, 'light%d' % i)
def _go(step): S.update(step=step, n=0)
def _tick(dt):
    S['n'] += 1; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); here = w.get_name() if w else ''
    if S['step'] == 'editor':          # the window comes first
        if S['n'] < 120: return
        try: import w9_mem_light; w9_mem_light.on()
        except Exception as e: unreal.log_warning('light settings: %r' % e)
        unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play(); _go('small map')
    elif S['step'] == 'small map':          # the game runs on the empty map
        if here == NAME: _go('there')
        elif w and S['n'] == 20: _say(w, SAY, 300.0)
        elif w and S['n'] == 60: S['asked'] += 1; unreal.GameplayStatics.open_level(w, MAP); _go('on the way')
        elif w is None and S['n'] > 1200: _go('waiting')
    elif S['step'] == 'on the way':          # Unreal loads; the walk may only begin in the town, or it would look for sky and buses on the empty map
        if here == NAME: _go('there')
        elif w is None: _go('waiting')
        elif S['n'] > 3600: _say(w, ('The town did not come. Press Esc and tell Claude.',), 60.0); unreal.log_warning('light start: still on ' + here); _go('stuck')
    elif S['step'] == 'there':
        import walk_r7; walk_r7.on(); S['walk'] = walk_r7; _go('town')
    elif w is None and S['step'] in ('town', 'stuck'):          # Esc
        if S['walk']: S['walk'].off(); S['walk'] = None
        _go('waiting')
    elif S['step'] == 'waiting' and w: _go('small map')          # he pressed Play (Alt+P) again
def start():
    if S['h'] is None: S['h'] = unreal.register_slate_post_tick_callback(_tick)
def stop():
    if S['h'] is not None: unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
def state(): print(S['step'], 'frames', S['n'], 'journeys', S['asked'])
if __name__ != 'w9_mem_play_test':
    try:          # the file queue for this session only, as in walk_start_v8: Claude can look in; it ends with the window
        exec(compile(open(B + '/render_jobs/ueq_session.py', encoding='utf-8').read(), 'ueq_session.py', 'exec'), {'__name__': '__claude_ueq_start__'})
    except Exception as e: unreal.log_warning('no queue for Claude: %r' % e)
    start()
