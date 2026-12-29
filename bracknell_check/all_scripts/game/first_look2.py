"""Claude, 25 Dec 2026: more places for pictures of the joined map (editor view, nothing is saved): the north, insides, the lines between two squares.  z=None: 1.65 m above whatever is there."""
import unreal, first_look as f
R = f.R; T = lambda x, y: ((x - 3000.0) * 100.0, (3000.0 - y) * 100.0)
B = lambda x, y, z: ((x + 1960.0 - 3000.0) * 100.0, (3000.0 - (y + 4390.0)) * 100.0, z * 100.0)          # The Bull's own metres
MORE = dict(
 meadow=dict(eye=(-226600, -205050, 5844), target=(-225300, -202800, 5745), fov=72), moordale=dict(at=T(659.0, 5031.4), yaw=-15.6), windlesham=dict(at=T(969.7, 5056.5), yaw=-109.7), huson=dict(at=T(2125.2, 5518.1), yaw=124.1), allsaints=dict(at=T(3003.2, 5569.5), yaw=177.4), hebbe=dict(at=T(2199.5, 5692.8), yaw=-1.0), newell=dict(at=T(2314.9, 6152.5), yaw=-79.6), millgreen=dict(at=T(229.7, 5079.4), yaw=40.0), temple=dict(at=T(483.2, 5274.1), yaw=-132.8),
 garth=dict(eye=(-101380, -163690, 6667), rot=R(-58.7, 5), fov=80), bar_old=dict(eye=B(5.15, -7.48, 74.6), target=B(5.02, -.5, 74.2), fov=98), bar_hall=dict(eye=B(.81, 10.49, 74.6), target=B(16.6, 6.46, 74.8), fov=98), bar_hall2=dict(eye=B(15.96, 7.66, 74.6), target=B(-.24, 8.82, 74.8), fov=98), bar_front=dict(eye=B(3.59, -21.5, 74.5), target=B(4.68, -6.51, 75.5), fov=74),
 line1=dict(at=T(2149.7, 1986.0), yaw=-90.0), line2=dict(at=T(1986.0, 1277.7), yaw=0.0), line3=dict(at=T(2986.0, 3747.8), yaw=0.0), line4=dict(at=T(2450.0, 2986.0), yaw=-90.0), line5=dict(at=T(3064.8, 1986.0), yaw=-90.0),
 seam=dict(at=T(1500.0, 4985.0), yaw=-90.0), air_north=dict(eye=(-140000, -90000, 42000), target=(-120000, -260000, 6000), fov=62), air_school=dict(eye=(-243000, -188000, 13500), target=(-224000, -204000, 5700), fov=60))
def ground(x, y, top=30000.0):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); z = top
    for _ in range(12):          # through the leaves down to the first road, path or lawn
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x, y, z), unreal.Vector(x, y, -5000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: return None
        t = h.to_tuple(); p = t[5]; a = next((q for q in t if isinstance(q, unreal.Actor)), None); l = a.get_actor_label() if a else ''
        if 'Ground' in l or 'Streets' in l or 'Subways' in l or 'Plots' in l or 'Landscape' in l or a is None: return p.z
        z = p.z - 5.0
    return p.z
def ready(*names):
    for n in names or MORE:
        q = MORE[n]
        if 'at' in q and 'eye' not in q:
            x, y = q['at']; z = ground(x, y); q['eye'] = (x, y, (z if z is not None else 9000.0) + 165.0); q['rot'] = R(q['yaw'], 1.0); q.setdefault('fov', 78); print(n, 'ground', z)
        f.A[n] = {k: v for k, v in q.items() if k in ('eye', 'target', 'rot', 'fov')}
