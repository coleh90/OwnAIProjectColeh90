"""The time on the screen, always: the clock of the buses, the trains and the boards at the stations.   Claude, 29 December 2026, for Project Bracknell ("I have no idea what time it is until going to a train station").
walk_r7 calls tick() in every picture; it writes anew twice a second.  Left Shift + T goes back in time and T goes on, as before.  Nothing in the map or the project is changed."""
import unreal
S = globals().get('S') or {}
def reset(): S.update(world=None, wait=0.0, text='')
reset()
def words(s):
    """62700.4 -> '17:25'"""
    s = int(s) % 86400; return '%02d:%02d' % (s // 3600, s % 3600 // 60)
def tick(w, dt, clock):
    if S['world'] != w.get_path_name(): reset(); S['world'] = w.get_path_name()
    S['wait'] -= dt
    if S['wait'] > 0.0: return
    S['wait'] = .5; c = clock(w)
    if c is None: return
    S['text'] = words(c); unreal.SystemLibrary.print_string(w, S['text'], True, False, unreal.LinearColor(1.0, 1.0, 1.0, 1.0), 1.4, 'walktime')
