"""Through the doors of Coral Reef.     Claude, 28 December 2026, for Project Bracknell.   (the owner, 28 Dec, 00:45: "He can't get inside ... I don't think he can get through the doors")
Coral Reef is the owner's own model: its doors are shut and solid.  In the running game they let a walker through: the door leaves everywhere, the main entrance only in front of its own doors.  Nothing in the map or in his model is changed.
aboard_r1 calls tick() in every frame."""
import json, math, os, re, unreal
O = (-4384.7, 153088.6); C, Z = math.cos(math.radians(-120.2590026)), math.sin(math.radians(-120.2590026))
LEAVES = re.compile('interactive_doors|ground_floor_doors|plant_room_doors|cubicle_doors|toilet_doors|pool_door', re.I)
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reef_doors.json')          # zones: [x0, x1, y0, y1 in the building's own frame (cm), [ends of the names of the pieces that let one through there]]
A = globals().get('A') or dict(world=None, t=9.0, look=0.0, reef={}, zones=None, on=set(), off=False)
def local(x, y): dx, dy = x - O[0], y - O[1]; return dx * C + dy * Z, -dx * Z + dy * C
def _let(a, free): a.static_mesh_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE if free else unreal.CollisionResponseType.ECR_BLOCK)
def _find(w):
    R = {}
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
        c = a.static_mesh_component; m = c.get_editor_property('static_mesh') if c else None; n = m.get_name() if m else ''
        if n.startswith(('SM_CoralReef', 'SM_ReefClear')): R[n] = a          # his pieces, and the clear panes taken out of them
    return R
def tick(w, p, dt):
    A['t'] += dt; A['look'] += dt
    if A['off'] or A['t'] < .1: return
    A['t'] = 0.0; q = p.get_actor_location()
    if math.hypot(q.x - O[0], q.y - O[1]) > 14000.0: return
    if A['world'] != w.get_path_name() or (len(A['reef']) < 100 and A['look'] > 6.0):
        if A['zones'] is None: A['zones'] = json.load(open(F, encoding='utf-8'))
        A.update(world=w.get_path_name(), look=0.0, reef=_find(w), on=set())
        for n, a in A['reef'].items():
            if LEAVES.search(n): _let(a, True)
    x, y = local(q.x, q.y); want = {n for z in A['zones'] if z[0] <= x <= z[1] and z[2] <= y <= z[3] for n in A['reef'] if n.endswith(tuple(z[4]))}
    for n in want - A['on']: _let(A['reef'][n], True)
    for n in A['on'] - want: _let(A['reef'][n], False)
    A['on'] = want


# ------------------------------------------------------------------ out of a pillar one has got stuck in
U = globals().get('U') or dict(still=0.0, last=None, free=[], t=0.0, at=None, n=0)          # (some pillars and walls have faces that look inwards: one walks in, and is held from the inside.  the owner, 28 Dec, 00:56: "a friend keeps getting stuck in this one particular pillar in the town centre")
def _key(n): k = unreal.Key(); k.set_editor_property('key_name', n); return k
def _back():
    for c in U['free']:
        try: c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_BLOCK)
        except Exception: pass          # its square has gone
    U['free'] = []; U['at'] = None
def unstick(w, pc, p, dt):
    """he presses a walking key, does not move, and there is a wall on every side: the walls right around him let him through until he is out"""
    q = p.get_actor_location(); a = (q.x, q.y, q.z)
    if U['free']:
        U['t'] += dt
        if U['t'] > 4.0 or math.dist(a[:2], U['at'][:2]) > 110.0: _back()
        U['last'] = a; U['still'] = 0.0; return
    if not any(pc.is_input_key_down(_key(k)) for k in ('W', 'A', 'S', 'D')): U['still'] = 0.0; U['last'] = a; return
    if U['last'] is not None and math.dist(a[:2], U['last'][:2]) > 40.0 * dt: U['still'] = 0.0; U['last'] = a; return
    U['last'] = a; U['still'] += dt
    if U['still'] < .7: return
    U['still'] = 0.0; H = []; n = 0
    for k in range(12):
        y = math.radians(30.0 * k); hs = unreal.SystemLibrary.sphere_trace_single(w, q, unreal.Vector(q.x + 60.0 * math.cos(y), q.y + 60.0 * math.sin(y), q.z), 15.0, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True)
        if hs: n += 1; H.append(hs.to_tuple()[10])
    if n < 11: return          # there is a way out: he only leans against a wall
    U.update(free=list({c.get_path_name(): c for c in H if c}.values()), t=0.0, at=a, n=U['n'] + 1)
    for c in U['free']: c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
