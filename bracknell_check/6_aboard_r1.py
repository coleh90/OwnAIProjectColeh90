"""Walking on to a train.     Claude, 28 December 2026, for Project Bracknell.   (27 Dec, 23:56, the owner, watching a friend play: "He tried to get on the train and the train left without him whilst he was on it", "He also couldn't sit down on a seat")
Whoever walks in through a door is taken along: W A S D walks about in the coach and on into the next one, V or E sits down on the nearest seat and gets up again, and at a station one walks out through a door.
A bus that stands still and is walked into gives the front seat, as B does.   Left Shift + B, B and V work as before (ride_r1, ride_r2).
Also: whoever flies down to the ground with Q stands on his feet again (he ended with his eyes in the grass), and walls right in front of the eye stay shut (church tower, Easthampstead).
ride_r2 calls wrap() at its end; nothing in the project or the map is changed."""
import math, sys, unreal
import ride_r1 as R1
S = R1.S; STAND, SIT = 275.0, 236.0          # eye over the rails, on foot and on a seat (floor 110)
WEST = -399000.0                             # E 485010: the town ends here, the train goes on into nothing
AISLE, WIDE = 18.0, 90.0                     # how far from the middle one gets between the seats and by the doors
DOORS = {'SM_Train701_M': (-473.0, 473.0), 'SM_Train701_DM': (-473.0, 470.0)}; ENDS = {'SM_Train701_M': (-1000.0, 1000.0), 'SM_Train701_DM': (-1000.0, 700.0)}
_E = [(-9.27, 1), (-7.78, -1), (-7.02, -1), (-6.20, -1), (6.20, 1), (7.02, 1), (7.78, 1), (9.27, -1)]          # the rows of in701.py: foot of the back, way one looks; 1 = left side
_M = {1: [(-2.74, 1), (-1.97, 1), (-1.20, 1), (.32, -1), (1.08, -1), (1.84, -1), (2.60, -1)], -1: [(-2.60, 1), (-1.84, 1), (-1.08, 1), (-.32, 1), (1.20, -1), (1.97, -1), (2.74, -1)]}
SEATS = [(100.0 * b + 25.0 * d, -100.0 * sg * y, d) for sg in (1, -1) for b, d in _E + _M[sg] for y in (.56, .98)]
A = globals().get('A') or dict(at=None, to=None, foot=True, t=0.0, down=set(), off=False, bus=None)
SIT0 = getattr(R1, '_sit_0', None) or R1._sit; R1._sit_0 = SIT0
def _sit(p):
    if A['at'] is None or S['kind'] != 'train': return SIT0(p)
    p.set_actor_relative_location(unreal.Vector(*A['at']), False, True)
R1._sit = _sit


def _key(n): k = unreal.Key(); k.set_editor_property('key_name', n); return k
def _down(pc, n): return bool(pc.is_input_key_down(_key(n)))
def _mesh(a):
    c = a.static_mesh_component if isinstance(a, unreal.StaticMeshActor) else None; m = c.get_editor_property('static_mesh') if c else None; return m.get_name() if m else ''
def _trace(w, p, q, up, down): return unreal.SystemLibrary.line_trace_single(w, unreal.Vector(q[0], q[1], q[2] + up), unreal.Vector(q[0], q[1], q[2] - down), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True)
def _under(w, p, q):
    """the vehicle on whose floor somebody with his eyes at this place stands: (actor, mesh name)"""
    h = _trace(w, p, q, 0.0, 240.0)
    if not h: return None
    c = h.to_tuple()[10]; o = c.get_owner() if c else None
    for _ in range(3):
        if o is None: return None
        n = _mesh(o)
        if n in ENDS or n in ('SM_Train165_M', 'SM_Train165_DM') or (n.startswith('SM_Bus_') and '__' in n): return o, n
        o = o.get_attach_parent_actor()
    return None
def _in(body, q): v = unreal.MathLibrary.inverse_transform_location(body.get_actor_transform(), unreal.Vector(*q)); return v.x, v.y, v.z
def _out(body, q): v = unreal.MathLibrary.transform_location(body.get_actor_transform(), unreal.Vector(*q)); return v.x, v.y, v.z
def limit(mesh, x):
    """how far from the middle of the coach one can stand here"""
    d = min(abs(x - q) for q in DOORS[mesh]); return WIDE if d < 80.0 else max(AISLE, WIDE - (WIDE - AISLE) * (d - 80.0) / 42.0)


def _notice(w, pc, p):
    """has he walked into a vehicle?"""
    W7 = sys.modules.get('walk_r7')
    if W7 is not None and W7.S.get('fly'): return False
    a = p.get_actor_location(); q = (a.x, a.y, a.z); u = _under(w, p, q)
    if u is None: return False
    body, mesh = u; x, y, z = _in(body, q); b = body.get_actor_location(); k = (b.x, b.y, body.get_name()); still = A['bus'] is not None and A['bus'][2] == k[2] and math.dist(A['bus'][:2], k[:2]) < 6.0; A['bus'] = k
    if not still: return False          # what drives past (or over the track he stands on) takes nobody along
    if mesh in ENDS:
        if not (ENDS[mesh][0] - 20.0 <= x <= ENDS[mesh][1] + 20.0 and abs(y) <= 128.0 and 225.0 <= z <= 330.0): return False
        r = pc.get_control_rotation(); d = min(DOORS[mesh], key=lambda q: abs(q - x)); A.update(at=[x, y, z], to=None, foot=True, down={'E', 'V'}, home=_out(body, (d, -235.0, 250.0)) + (body.get_actor_rotation().yaw,)); R1._on(w, pc, p, body, mesh); pc.set_control_rotation(r)
        R1._say(w, '%s     you are on board: W A S D walk about, V or E sit down; at a station walk out through a door' % S['name'], 12.0); return True
    if abs(y) > 125.0: return False
    if mesh.startswith('SM_Bus_') or mesh in ('SM_Train165_M',): R1._on(w, pc, p, body, mesh); return True
    return False


def _platform(w, p, x, side):
    """height of the platform beside this door over the rails, or None"""
    b = S['bus']; q = _out(b, (x, side * 175.0, STAND)); h = _trace(w, p, q, 0.0, 330.0)
    if not h: return None
    t = h.to_tuple(); m = t[10].get_editor_property('static_mesh') if isinstance(t[10], unreal.StaticMeshComponent) else None
    if m is not None and m.get_name().startswith('SM_Train'): return None
    g = _in(b, (q[0], q[1], t[5].z))[2]; return g if 45.0 <= g <= 135.0 else None          # not the track, not a wall
def _leave(w, pc, p):
    q = _out(S['bus'], A['at']); R1._off(w, pc, p, 'off the train'); p.set_actor_location(unreal.Vector(*q), False, True); A.update(at=None, to=None, foot=True, t=-.6, edge=None)


def _change(w, pc, p, body, mesh):
    """through the gangway into the next coach"""
    q = _out(S['bus'], A['at']); x, y, z = _in(body, q); lo, hi = ENDS[mesh]; a = body.get_actor_location()
    A['at'] = [max(lo + 1.0, min(hi - 1.0, x)), max(-AISLE, min(AISLE, y)), z]; S.update(bus=body, mesh=mesh, at=(a.x, a.y, a.z), yaw=body.get_actor_rotation().yaw); R1._hold(p, body)


def _aboard(w, pc, p, dt, press):
    """one moment in the coach; True when he has walked out"""
    b, mesh = S['bus'], S['mesh']; f = _down(pc, 'W') - _down(pc, 'S'); s = _down(pc, 'D') - _down(pc, 'A'); at = A['at']
    if at is None:          # he sits on the seat Left Shift + B gave him: walking keys make him get up
        if not (f or s) or mesh not in ENDS: return False
        q = R1._seats()[S['seat'] % len(R1._seats())]; at = A['at'] = [q[0], q[1], q[2]]; A.update(to=(q[0], 0.0, STAND), foot=True)
    if press:
        if A['foot']:
            y = math.radians(pc.get_control_rotation().yaw - b.get_actor_rotation().yaw); L = [(at[0] + 90.0 * math.cos(y), at[1] + 90.0 * math.sin(y)), (at[0], at[1])]; n = min(SEATS, key=lambda q: math.hypot(q[0] - L[0][0], q[1] - L[0][1]))
            if math.hypot(n[0] - L[0][0], n[1] - L[0][1]) > 120.0: n = min(SEATS, key=lambda q: math.hypot(q[0] - at[0], q[1] - at[1]))          # the seat he looks at, else the nearest one
            if math.hypot(n[0] - at[0], n[1] - at[1]) < 330.0:
                A.update(to=(n[0], n[1], SIT), foot=False); r = pc.get_control_rotation(); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-4.0, yaw=b.get_actor_rotation().yaw + (0.0 if n[2] > 0 else 180.0))); R1._say(w, 'V or E: get up', 4.0)
        else: A.update(to=(at[0], 0.0, STAND), foot=True)
    elif (f or s) and not A['foot']: A.update(to=(at[0], 0.0, STAND), foot=True)
    if A['to'] is not None:          # sitting down or getting up
        k = min(1.0, dt * 9.0); T = A['to']; A['at'] = at = [at[i] + (T[i] - at[i]) * k for i in range(3)]
        if math.dist(at, T) < 1.5: A['at'] = list(T); A['to'] = None
        return False
    if not A['foot']: return False
    edge = A.get('edge'); at[2] += ((edge[1] + 165.0 if edge and abs(at[1]) > 104.0 else STAND) - at[2]) * min(1.0, dt * 11.0)
    if abs(at[1]) > 104.0 and S['still'] <= .5: at[1] = math.copysign(max(104.0, abs(at[1]) - 420.0 * min(dt, .05)), at[1])          # it moves off: in from the doorway
    if not (f or s): return False
    y = math.radians(pc.get_control_rotation().yaw - b.get_actor_rotation().yaw); v = (300.0 if _down(pc, 'LeftShift') else 150.0) * min(dt, .05) / math.hypot(f, s); dx = (f * math.cos(y) - s * math.sin(y)) * v; dy = (f * math.sin(y) + s * math.cos(y)) * v
    lo, hi = ENDS[mesh]; x = at[0] + dx
    if not lo + 8.0 <= x <= hi - 8.0:          # the end of the coach
        sg = 1.0 if x > 0 else -1.0; u = _under(w, p, _out(b, (sg * 1120.0, 0.0, STAND))) if abs(x) > 900.0 else None
        if u and u[0] is not b and u[1] in ENDS and u[0].get_name() != b.get_name(): at[0] = x; _change(w, pc, p, *u); return False
        x = max(lo + 8.0, min(hi - 8.0, x))
        if u is None and abs(x) > 925.0: x = sg * 925.0
    m = limit(mesh, x); yy = at[1] + dy; d = min(abs(x - q) for q in DOORS[mesh])
    if abs(yy) > 104.0 and d < 60.0:
        side = 1.0 if yy > 0 else -1.0
        if S['still'] <= .5: A['edge'] = None; at[0] = x; return False
        if not edge or edge[0] != side: g = _platform(w, p, x, side); edge = A['edge'] = (side, g) if g is not None else None
        if edge is None: yy = side * 104.0
        elif abs(yy) > 152.0:
            yy = side * 152.0
            if abs(at[2] - edge[1] - 165.0) < 4.0: at[0], at[1], at[2] = x, yy, edge[1] + 165.0; _leave(w, pc, p); return True
    elif d < 60.0: A['edge'] = None          # in the doorway, inside
    elif abs(yy) > m:
        yy = math.copysign(max(m, abs(at[1]) - 420.0 * min(dt, .05)), yy)
        if abs(yy) > m + 6.0: x = at[0]          # first to the middle, then on between the seats
    at[0], at[1] = x, yy; return False


def _land(w, pc, p):
    """Q right down to the ground: on foot again"""
    W7 = sys.modules.get('walk_r7')
    if W7 is None or not W7.S.get('fly') or W7.S.get('rise', 0.0) > 0.0 or not _down(pc, 'Q'): return
    a = p.get_actor_location(); h = _trace(w, p, (a.x, a.y, a.z), 0.0, 160.0)
    if h: W7.fly(w, p, p.get_component_by_class(unreal.FloatingPawnMovement))


def _first(w):
    """once in every game: the eye may come close to a wall without looking through it (Unreal leaves out what is nearer than 10 cm), and no blur when one turns (switched off by his friend, 27 Dec)"""
    A['world'] = w.get_path_name(); A['game'] = A.get('game', 0) + 1
    for c in ('r.SetNearClipPlane 3', 'r.MotionBlurQuality 0'): unreal.SystemLibrary.execute_console_command(w, c)


try: import doors_r1 as REEF          # the doors of Coral Reef let one through
except Exception as e: REEF = None; unreal.log_warning('no doors at Coral Reef: %r' % e)


def wrap(inner):
    def tick(w, pc, p, dt, pressed=False, other=False, train=False):
        if not A['off']:
            try:
                if A.get('pawn') != p.get_name() or A.get('world') != w.get_path_name(): A['pawn'] = p.get_name(); _first(w)
                R2 = sys.modules.get('ride_r2')
                if R2 is not None: R2.X['w'] = w
                if S['bus'] is None:
                    A['at'] = A['to'] = None; A['t'] += dt; _land(w, pc, p)
                    if not pressed and A['t'] > .1: A['t'] = 0.0; _notice(w, pc, p)
                elif S['kind'] == 'train' and R1._alive(S['bus']):
                    now = {k for k in ('E', 'V') if _down(pc, k)}; new = now - A['down']; A['down'] = now; mine = A['at'] is not None
                    if _aboard(w, pc, p, dt, mine and bool(new)): return False
                    if mine or A['at'] is not None: other = False
                    if pressed and (S['bell'] or S['still'] > .5): A['at'] = A['to'] = None
            except Exception as e: A['off'] = True; A['at'] = A['to'] = None; unreal.log_warning('walking on to trains stopped: %r' % e)
        if REEF and not REEF.A['off']:
            try:
                REEF.tick(w, p, dt); W8 = sys.modules.get('walk_r7')
                if S['bus'] is None and not (W8 is not None and W8.S.get('fly')): REEF.unstick(w, pc, p, dt)
                elif REEF.U['free']: REEF._back()
            except Exception as e: REEF.A['off'] = True; unreal.log_warning('doors of Coral Reef stopped: %r' % e)
        was = S['bus'] is not None and S['kind'] == 'train'; q = p.get_actor_location() if pressed and not was else None
        r = inner(w, pc, p, dt, pressed, other, train)
        try:
            if q is not None and S['bus'] is not None and S['kind'] == 'train': A['home'] = (q.x, q.y, q.z, pc.get_control_rotation().yaw)          # Left Shift + B: where he stood
            W7 = sys.modules.get('walk_r7')
            if was and A.get('home') and W7 is not None and ((S['bus'] is None and S['lost'] > 2.0) or (S['bus'] is not None and S['at'] and S['at'][0] < WEST)):          # the train has left the map: back to the platform
                if S['bus'] is not None: R1._off(w, pc, p, 'off the train')
                h = A['home']; A.update(at=None, to=None, home=None, t=-1.0); W7.jump(pc, p, ('back at the station', h[0], h[1], h[2], h[3], 0.0)); R1._say(w, 'The map ends here, so you are back where you got on.     The trains to London call at Martins Heron', 10.0); return False
        except Exception as e: A['off'] = True; unreal.log_warning('walking on to trains stopped: %r' % e)
        return r
    return tick
