"""Where the live buses are just now.   Claude, 29 December 2026, for Project Bracknell.
Used by the cars (traffic_r1: they stop for a bus), by getting on at the door (aboard_r1), and to keep the solid boxes round the buses out of sight: on the evening of 29 December they stood there as grey boxes.
walk_r7 calls tick() once a picture, before the traffic.  Nothing in the map or the project is changed."""
import math, unreal
R2D = 180.0 / math.pi
# cm along the bus from the middle of its rear axle: tail and nose; the middle of the door (left side)
ENDS = {'lion': (-255.0, 870.0), 'flight': (-255.0, 870.0), 'redd': (-255.0, 810.0), 'plaind': (-255.0, 810.0), 'south': (-265.0, 877.0), 'plain': (-265.0, 877.0), 'red': (-265.0, 877.0), 'brack': (-265.0, 620.0), 'brackl': (-265.0, 808.0), 'x94': (-265.0, 820.0)}
AXLE = {'lion': 640, 'flight': 640, 'redd': 580, 'plaind': 580, 'south': 647, 'plain': 647, 'red': 647, 'brack': 390, 'brackl': 578, 'x94': 590}
WIDE = 128.0          # cm: half the width
FAR = 22000.0         # cm: buses further from the player are only looked at when the list is made anew
class Bus:
    __slots__ = ('a', 'name', 'mesh', 'kind', 'x', 'y', 'z', 'yaw', 'c', 's', 'v', 'still', 'discs', 'd')
S = globals().get('S') or {}
def reset(): S.update(world=None, wait=0.0, L=[], hid=0, told=False)
reset()
def _mesh(a):
    c = a.static_mesh_component; m = c.get_editor_property('static_mesh') if c else None; return m.get_name() if m else ''
def _alive(a):
    try: return bool(a) and bool(unreal.SystemLibrary.is_valid(a))
    except Exception: return False
def _look(w):
    """the list anew: new buses come with every journey; and a box that can be seen is hidden again"""
    old = {b.name: b for b in S['L']}; L = []
    for a in unreal.GameplayStatics.get_all_actors_of_class_with_tag(w, unreal.StaticMeshActor, 'SequencerActor'):
        n = _mesh(a)
        if n.startswith('SM_Bus_') and '__' in n:
            k = a.get_name(); b = old.get(k)
            if b is None or b.mesh != n: b = Bus(); b.name, b.mesh, b.kind = k, n, n.split('__')[0][len('SM_Bus_'):]; b.x = None; b.v = 0.0; b.still = 0.0; b.discs = []; b.d = 0.0; b.z = b.yaw = b.s = 0.0; b.c = 1.0
            b.a = a; L.append(b)
        elif n == 'Cube' and not a.get_editor_property('hidden'):
            p = a.get_attach_parent_actor()
            if isinstance(p, unreal.StaticMeshActor) and _mesh(p).startswith(('SM_Bus_', 'SM_Train')):
                a.set_actor_hidden_in_game(True); S['hid'] += 1
                if not S['told']: S['told'] = True; unreal.log_warning('near_buses_r1: the box round %s was in sight, hidden again' % _mesh(p))
    S['L'] = L
def tick(w, p, dt):
    if S['world'] != w.get_path_name(): reset(); S['world'] = w.get_path_name()
    S['wait'] -= dt
    if S['wait'] <= 0.0: S['wait'] = 2.0; _look(w)
    q = p.get_actor_location(); px, py = q.x, q.y; gone = False
    for b in S['L']:
        if b.x is not None and (b.x - px) ** 2 + (b.y - py) ** 2 > 4.0 * FAR * FAR and S['wait'] < 1.9: b.d = 9e9; continue          # far away: only when the list is new
        if not _alive(b.a): b.d = 9e9; gone = True; continue
        l = b.a.get_actor_location(); yaw = b.a.get_actor_rotation().yaw
        if b.x is None: b.v = 0.0
        else:
            m = math.hypot(l.x - b.x, l.y - b.y); v = m / max(dt, 1e-3); b.v = v if v < 4000.0 else 0.0          # (cm a second; a jump of the clock is no driving)
        b.still = b.still + dt if b.v < 12.0 and b.x is not None else 0.0
        b.x, b.y, b.z, b.yaw = l.x, l.y, l.z, yaw; b.c, b.s = math.cos(yaw / R2D), math.sin(yaw / R2D); b.d = math.hypot(b.x - px, b.y - py)
        if b.d < FAR:
            t, n = ENDS.get(b.kind, (-255.0, 850.0)); t += WIDE; n -= WIDE; k = max(2, int(math.ceil((n - t) / 210.0)) + 1)
            b.discs = [(b.x + b.c * (t + (n - t) * i / (k - 1)), b.y + b.s * (t + (n - t) * i / (k - 1)), WIDE) for i in range(k)]
        else: b.discs = []
    if gone: S['L'] = [b for b in S['L'] if b.d < 8e9 or _alive(b.a)]
def near(): return [b for b in S['L'] if b.discs]
def in_the_way(b, x, y, c, s):
    """does a car at x, y with its nose along c, s have to mind this bus?  Not one that comes up behind it in the same direction"""
    along = (x - b.x) * b.c + (y - b.y) * b.s; same = c * b.c + s * b.s
    return not (same > .5 and along > ENDS.get(b.kind, (-255.0, 850.0))[1] - 150.0)
def door(b): t = AXLE.get(b.kind, 600) + 130.0; return b.x + b.c * t + b.s * WIDE, b.y + b.s * t - b.c * WIDE          # its middle, on the bus's left side
def beside(b, x, y):
    """where somebody stands as seen from the door: (along the bus, out from its side) in cm"""
    dx, dy = x - b.x, y - b.y; return dx * b.c + dy * b.s - (AXLE.get(b.kind, 600) + 130.0), (dx * b.s - dy * b.c) - WIDE
