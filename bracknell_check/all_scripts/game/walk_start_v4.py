"""Claude, 25 Dec 2026: runs once when Unreal was opened with "Walk round Bracknell v4.0.cmd": switches walking on and brings the camera to Pyegrove Chase.  Ends with the editor; nothing is saved."""
import sys, unreal
P = r'C:/Town/Data/Incoming/Claude_2026-12-24/unreal_scripts_r15'
if P not in sys.path: sys.path.insert(0, P)
W = dict(n=0, h=None)
def _once(dt):
    W['n'] += 1
    if W['n'] < 120: return          # the editor and the map come first
    unreal.unregister_slate_post_tick_callback(W['h'])
    import walk_r3; walk_r3.on()
    try: unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(unreal.Vector(37360.0, 104760.0, 8540.0), unreal.Rotator(roll=0.0, pitch=2.0, yaw=-8.0))
    except Exception as e: unreal.log_warning('camera not set: %r' % e)
W['h'] = unreal.register_slate_post_tick_callback(_once)
