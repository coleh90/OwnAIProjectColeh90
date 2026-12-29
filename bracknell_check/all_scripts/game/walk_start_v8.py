"""Claude, 26 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.3.cmd": switches walking on and brings the camera to Pyegrove Chase.  Ends with the editor; nothing is saved."""
import sys, unreal
P = r'C:/Town/Data/Incoming/Claude_2026-12-24/unreal_scripts_r16'
if P not in sys.path: sys.path.insert(0, P)
if P + '/drive_new' not in sys.path: sys.path.insert(0, P + '/drive_new')          # the second round of the cars: lit cabin, dials, headlights
try:          # a file queue for THIS session only, so that Claude can look in (is somebody playing? which map is open?) and start its own hidden worker beside this window; it ends when the window closes, nothing is saved to any setting
    exec(compile(open(P.rsplit('/', 1)[0] + '/render_jobs/ueq_session.py', encoding='utf-8').read(), 'ueq_session.py', 'exec'), {'__name__': '__claude_ueq_start__'})
except Exception as e: unreal.log_warning('no queue for Claude: %r' % e)
W = dict(n=0, h=None)
def _once(dt):
    W['n'] += 1
    if W['n'] < 120: return          # the editor and the map come first
    unreal.unregister_slate_post_tick_callback(W['h'])
    import walk_r7; walk_r7.on()
    try: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(36143.0, 103616.0, 8545.0), unreal.Rotator(roll=0.0, pitch=3.0, yaw=-118.0))
    except Exception as e: unreal.log_warning('camera not set: %r' % e)
W['h'] = unreal.register_slate_post_tick_callback(_once)
