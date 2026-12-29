"""Ride along on one of the buses that drive round the town (live_buses_r1) or on a train (live_trains_r1).     Claude, 25 December 2026, for Project Bracknell.
B      get on the nearest bus; when none is near, you are taken to the nearest one in town
B      on board: rings the bell, you get off when the bus stands still; B once more: off at once
Left Shift + B   the same with the nearest train: a window seat in one of its middle coaches
V      another seat (upstairs at the front, further back, from outside)          mouse: look round
walk_r5 calls tick() in every frame.  Nothing is saved or changed in the project."""
import json, math, os, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, '..', 'buses_live_c1', 'live', 'live_buses.json')
# where one sits, by kind of bus: cm from the middle of the rear axle on the road (forward, right, up), read out of the models' own seats (next/ride/seats.py); the eye is 78 cm over the cushion
UP = 'upstairs, front seat'; FRONT = 'front seat'
SEATS = {'lion': ((772, -99, 360, UP), (697, 57, 360, 'upstairs, second row')), 'flight': ((772, -99, 360, UP), (697, 57, 360, 'upstairs, second row')), 'redd': ((715, -99, 360, UP), (640, 57, 360, 'upstairs, second row')), 'plaind': ((715, -99, 360, UP), (640, 57, 360, 'upstairs, second row')),
         'south': ((625, -92, 191, FRONT), (468, 48, 154, 'low seat, second row')), 'plain': ((625, -92, 191, FRONT), (468, 48, 154, 'low seat, second row')), 'red': ((625, -92, 191, FRONT), (468, 48, 154, 'low seat, second row')), 'brack': ((367, -92, 191, FRONT), (250, -92, 154, 'low seat, second row')),
         'brackl': ((467, 55, 160, FRONT), (317, -97, 159, 'seat on the left')), 'x94': ((480, 57, 160, FRONT), (255, -100, 160, 'seat on the left'))}
AXLE = {'lion': 640, 'flight': 640, 'redd': 580, 'plaind': 580, 'south': 647, 'plain': 647, 'red': 647, 'brack': 390, 'brackl': 578, 'x94': 590}          # the front axle; the door is ahead of it on the left
OUTSIDE = (-900.0, -330.0, 420.0, 'from outside')
SEATS['train'] = ((-95, -98, 236, 'window seat on the left'), (-95, 98, 236, 'window seat on the right')); AXLE['train'] = 365          # from the middle of the coach, on top of the rails; the door is 1.3 m further on
S = globals().get('S') or dict(bus=None, kind='', name='', mesh='', seat=0, yaw=0.0, at=None, v=0.0, bell=False, still=0.0, lost=0.0, words=None, max=None)
KEEP = unreal.AttachmentRule.KEEP_WORLD; OFF = unreal.DetachmentRule.KEEP_WORLD
def _say(w, s, secs=5.0): unreal.SystemLibrary.print_string(w, s, True, False, unreal.LinearColor(1.0, .95, .75, 1.0), secs, 'walkbus')
def _norm(a): return (a + 180.0) % 360.0 - 180.0
def _alive(a):
    try: return bool(a) and bool(unreal.SystemLibrary.is_valid(a))
    except Exception: return False
def bodies(w, train=False):
    """the buses that are on the road (or the middle coaches of the trains that are on the line) just now: [(actor, mesh name)]"""
    L = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
        c = a.static_mesh_component; m = c.get_editor_property('static_mesh') if c else None; n = m.get_name() if m else ''
        if (n in ('SM_Train701_M', 'SM_Train165_M')) if train else (n.startswith('SM_Bus_') and '__' in n): L.append((a, n))
    return L
def words(bus):
    """'4 to Central Reading', read off the display; a train by its name in the timetable ('Train U0830 coach 4')"""
    if S['kind'] == 'train':
        q = bus.get_actor_label().split(); q = q[1] if len(q) > 1 and len(q[1]) == 5 and q[1][1:].isdigit() else ''
        return ('The %s:%s from Crowthorne %s' % (q[1:3], q[3:], 'to Reading' if q[0] == 'R' else 'towards Guildford') if q[0] in 'GR' else 'The %s:%s from Bracknell to %s' % (q[1:3], q[3:], 'Reading' if q[0] == 'D' else 'London Waterloo')) if q else 'Train'
    if S['words'] is None:
        try: S['words'] = {t['slug']: t for t in json.load(open(DATA, encoding='utf-8'))['texts']}
        except Exception: S['words'] = {}
    for c in bus.get_attached_actors():
        q = getattr(c, 'static_mesh_component', None); m = q.get_editor_property('static_mesh') if q else None; n = m.get_name() if m else ''
        if '_text_' in n:
            t = S['words'].get(n.split('_text_', 1)[1])
            if t: return ('Bus %s to %s' % (t['route'], t['destination'])) if t['route'] else t['destination']
    return 'Bus'
SEATS['train165'] = ((5, -98, 243, 'window seat on the left'), (5, 98, 243, 'window seat on the right'))          # the diesel unit through Crowthorne
def _seats(): return SEATS.get('train165' if S['mesh'] == 'SM_Train165_M' else S['kind'], SEATS['south']) + (() if S['kind'] == 'train' else (OUTSIDE,))
def _sit(p): q = _seats()[S['seat'] % len(_seats())]; p.set_actor_relative_location(unreal.Vector(q[0], q[1], q[2]), False, True)
def _hold(p, bus): p.attach_to_actor(bus, '', KEEP, KEEP, KEEP, False); _sit(p)
def _on(w, pc, p, bus, mesh):
    mv = p.get_component_by_class(unreal.FloatingPawnMovement); mv and mv.stop_movement_immediately(); S.update(bus=bus, mesh=mesh, kind='train' if mesh.startswith('SM_Train') else mesh.split('__')[0][len('SM_Bus_'):], seat=0, bell=False, still=0.0, lost=0.0, v=0.0); pc.set_ignore_move_input(True); _hold(p, bus)
    r = bus.get_actor_rotation(); S['yaw'] = r.yaw; a = bus.get_actor_location(); S['at'] = (a.x, a.y, a.z); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-4.0, yaw=r.yaw - (50.0 if S['kind'] == 'train' else 0.0))); S['name'] = words(bus); _say(w, '%s   (%s)   V another seat   B get off at the next %s' % (S['name'], _seats()[0][3], 'station' if S['kind'] == 'train' else 'stop'), 8.0)
def _off(w, pc, p, why=''):
    bus = S['bus']; ok = _alive(bus); p.detach_from_actor(OFF, OFF, OFF); pc.reset_ignore_move_input()
    if ok: t = bus.get_actor_transform(); q = unreal.MathLibrary.transform_location(t, unreal.Vector(AXLE.get(S['kind'], 600) + 130.0, -125.0 - 110.0, 300.0 if S['kind'] == 'train' else 200.0))          # beside the door, on the left (platforms are on the left as well)
    else: q = unreal.Vector(S['at'][0], S['at'][1], S['at'][2] + 200.0)
    p.set_actor_location(q, False, True); S['bus'] = None; _say(w, why or 'off the %s' % ('train' if S['kind'] == 'train' else 'bus'))
def reset(): S.update(bus=None, bell=False, lost=0.0, v=0.0)
def tick(w, pc, p, dt, pressed=False, other=False, train=False):
    """True while he sits in a bus: no walking then"""
    if S['bus'] is None:
        if not pressed: return False
        L = bodies(w, train); what = 'train' if train else 'bus'
        if not L: _say(w, 'no %s is %s just now' % (what, 'on the line' if train else 'on the road')); return False
        a = p.get_actor_location(); d, bus, mesh = min(((math.hypot(b.get_actor_location().x - a.x, b.get_actor_location().y - a.y), b, n) for b, n in L), key=lambda q: q[0]); _on(w, pc, p, bus, mesh)
        if d > 12000.0: unreal.SystemLibrary.print_string(w, 'the nearest %s was %.1f km away' % (what, d / 1e5), True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 8.0, 'walkbus2')
        return True
    bus = S['bus']
    if not _alive(bus):          # each hour has its own buses, and T sends them to another time: look for the same one again where it was
        S['lost'] += dt; x, y, z = S['at']; near = [(math.hypot(b.get_actor_location().x - x, b.get_actor_location().y - y), b) for b, n in bodies(w, S['kind'] == 'train') if n == S['mesh']] if S['lost'] % .3 < dt else []
        near = sorted((q for q in near if q[0] < 4000.0), key=lambda q: q[0])
        if near: S['bus'] = near[0][1]; S['lost'] = 0.0; _hold(p, S['bus']); S['yaw'] = S['bus'].get_actor_rotation().yaw; return True
        if S['lost'] > 2.0: _off(w, pc, p, 'this %s has gone' % ('train' if S['kind'] == 'train' else 'bus')); return False
        return True
    a = bus.get_actor_location(); v = math.dist((a.x, a.y, a.z), S['at']) / 100.0 / max(dt, 1e-3); S['at'] = (a.x, a.y, a.z); S['v'] += ((v if v < 40.0 else 0.0) - S['v']) * min(1.0, dt * 4.0); yaw = bus.get_actor_rotation().yaw; r = pc.get_control_rotation(); r.yaw += _norm(yaw - S['yaw']); S['yaw'] = yaw; pc.set_control_rotation(r)
    if other: S['seat'] = (S['seat'] + 1) % len(_seats()); _say(w, _seats()[S['seat']][3], 3.0)
    _sit(p); S['still'] = S['still'] + dt if S['v'] < .12 else 0.0
    if pressed:
        if S['bell'] or S['still'] > .5: _off(w, pc, p); return False
        S['bell'] = True; _say(w, 'STOPPING     (B once more: off at once)', 60.0)
    if S['bell'] and S['still'] > 1.0: _off(w, pc, p); return False
    return True
