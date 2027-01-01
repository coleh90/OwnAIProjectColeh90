"""Look closer: hold Z (or the right mouse button) for a narrower view, to read the times at a bus stop, a station board or a sign from where one stands.   Claude, 27 December 2026, for Project Bracknell.   NOT TRIED IN UNREAL YET.
walk_r7 calls tick() in every picture.  The view goes from its own width to CLOSE degrees and back; letting go gives the width back to the game ('FOV 0' unlocks it)."""
import math, unreal
CLOSE, SECS = 30.0, 0.22          # how narrow, and how long it takes
S = dict(f=0.0, base=None)
def _key(n):
    k = unreal.Key(); k.set_editor_property('key_name', n); return k
def reset(): S.update(f=0.0, base=None)
def tick(w, pc, dt):
    want = 1.0 if pc.is_input_key_down(_key('Z')) or pc.is_input_key_down(_key('RightMouseButton')) else 0.0
    if want == 0.0 and S['f'] == 0.0: return
    if S['base'] is None: S['base'] = pc.get_editor_property('player_camera_manager').get_fov_angle()
    st = dt / SECS; S['f'] = min(1.0, max(0.0, S['f'] + max(-st, min(st, want - S['f'])))); f = S['f']
    if f == 0.0: unreal.SystemLibrary.execute_console_command(w, 'FOV 0', pc); S['base'] = None; return
    g = f * f * (3.0 - 2.0 * f); a = math.tan(math.radians(S['base'] / 2)); b = math.tan(math.radians(CLOSE / 2)); v = 2.0 * math.degrees(math.atan(a * (b / a) ** g))
    unreal.SystemLibrary.execute_console_command(w, 'FOV %.2f' % v, pc)
