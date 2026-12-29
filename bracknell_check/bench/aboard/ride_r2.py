"""Riding with the true insides: everything of ride_r1 (B bus, Left Shift + B train, V another seat), and while he sits in a vehicle its simple inside is changed for the true one, lit for the time of day, with screens that name the next station or the next stop.     Claude (helper ride_inside), 26 December 2026, for Project Bracknell.
In walk_r7:   import ride_r2 as RIDE     (instead of ride_r1; ride_r1.py must lie beside it, in whatever version: this script only adds to it)
ride_inside_import_r1.py must have run once (meshes, materials, the hidden sets 'T4 ride inside ...' and lamps 'T4 ride lamp ...' in the map).  A kind whose set is not there is ridden as before.
Only the game's own copy of the world changes; when he gets off everything is put back.   The ride on the train (first version, 07:25) has run in Unreal, map v4.3; the buses are rehearsed on the stand-in only."""
import bisect, json, math, os, sys, unreal
import ride_r1 as R1
S = R1.S; SEATS = R1.SEATS; AXLE = R1.AXLE; bodies = R1.bodies; words = R1.words
HOME = '/Game/Bracknell_v3/Vehicles/Ride_20261226'; LAB = 'T4 ride '; WHITE = 3.2; NIGHT_EXPO = 6.0
SNAP = unreal.AttachmentRule.SNAP_TO_TARGET
# kind (as S['kind'], or by the mesh) -> the set, the lamps (cm in the vehicle, shining down), slots of the vehicle's own inside that go (starts of names)
KINDS = {'SM_Train701_M': dict(set='train701', lamps=[(x, 0, 332) for x in (-780, -470, -160, 160, 470, 780)], hide=('ri_', 'rl_', 'tr_glass', 'tr_seat', 'tr_floor', 'tr_lining', 'tr_inlight'))}
BUS = ('cr_inside', 'cr_panel', 'cr_floor', 'cr_yellow', 'cr_lining', 'cr_light', 'cr_seat', 'cr_vinyl', 'cr_fabric', 'cr_shell', 'cr_wood', 'cr_pole', 'cr_slate', 'cr_cream', 'cr_str_', 'cr_nosing', 'cr_lamp_red', 'cr_black')          # these are inside things (cr_black and cr_lamp_red also a wiper and a rear lamp: he does not see them from his seat)
for _k, _s, _x, _z in (('lion', 'lion', (740, 600, 440, 280, 120, -40), 402), ('flight', 'flight', (740, 600, 440, 280, 120, -40), 402), ('redd', 'redd', (690, 550, 400, 250, 100, -50), 402), ('plaind', 'redd', (690, 550, 400, 250, 100, -50), 402),
                       ('south', 'south', (680, 520, 360, 200, 40, -120), 236), ('plain', 'south', (680, 520, 360, 200, 40, -120), 236), ('red', 'south', (680, 520, 360, 200, 40, -120), 236), ('brack', 'brack', (420, 310, 200, 90, -20, -130), 236), ('brackl', 'brackl', (620, 480, 340, 200, 60, -100), 233), ('x94', 'x94', (640, 490, 340, 190, 40, -110), 241)):
    KINDS['SM_Bus_' + _k] = dict(set=_s, lamps=[(x, 0, _z) for x in _x], hide=BUS)
_UP, _UP2, _DN = 'upstairs, front seat', 'upstairs, second row on the right', 'downstairs, by the window'; _FR, _LOW, _HI = 'raised front seat', 'low seat by the window', 'high seat at the back'
SEATS_NEW = {'lion': ((772, -95.5, 360, _UP), (697, 51.5, 360, _UP2), (380, -98, 157.5, _DN)), 'redd': ((715, -95.5, 360, _UP), (640, 51.5, 360, _UP2), (280, -98, 157.5, _DN)), 'south': ((625, -95.5, 194, _FR), (473, -95.5, 156.5, _LOW), (-9, 95.5, 185, _HI)), 'brack': ((367.5, -95.5, 194, _FR), (239, -95.5, 156.5, _LOW), (0, 95.5, 185, _HI)),
             'brackl': ((317.5, -94.5, 156.5, _LOW), (547.5, 94.5, 194, _FR + ' behind the driver')), 'x94': ((255, -96, 157.5, _LOW), (560, 96, 194, _FR + ' behind the driver'))}          # where the seats of the true insides are (ride_r1's own places lie a hand's breadth beside them)
SEATS_NEW.update(flight=SEATS_NEW['lion'], plaind=SEATS_NEW['redd'], plain=SEATS_NEW['south'], red=SEATS_NEW['south'])
# where the middle coaches stand at the platforms: along the line in cm, counted the way the train goes (from the timetable's own keys), with the pages of the screens: 'next ...', 'this is ...'.  Last: the next one beyond, the page with the destination, the page with all the stops
LINES = {'U': (1.0, 0.0, 0.0, 0.0, (('Bracknell', -123800.0, -98700.0, 1, 6), ('Martins Heron', 69000.0, 86600.0, 2, 7)), 3, 0, 8), 'D': (-1.0, 0.0, 0.0, 0.0, (('Martins Heron', -86600.0, -69000.0, 2, 7), ('Bracknell', 98700.0, 123800.0, 1, 6)), 5, 4, 9),
         'G': (.36, .933, -570700.0, 428600.0, (('Crowthorne', -4500.0, 4500.0, 10, 12),), 11, None, None), 'R': (-.36, -.933, -570700.0, 428600.0, (('Crowthorne', -4500.0, 4500.0, 10, 12),), 5, None, None)}
X = globals().get('X') or dict(orig=None, on=None, sets=None, lamps=None, was=[], look=None, page=None, t=0.0, world='', w=None, stood=None, panes=[], clock=None, stops=None, stop=None, out=False)
def _alive(a): return R1._alive(a)
def _find(w):
    """the hidden sets and lamps of the running game, looked up once per game"""
    if X['sets'] is not None and X['world'] == w.get_path_name() and all(_alive(a) for a in list(X['sets'].values())[:3]): return
    X.update(sets={}, lamps=[], world=w.get_path_name(), on=None, was=[], panes=[])
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
        l = a.get_actor_label()
        if l.startswith(LAB + 'inside '): X['sets'][l[len(LAB + 'inside '):]] = a
    X['lamps'] = sorted((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.SpotLight) if a.get_actor_label().startswith(LAB + 'lamp ')), key=lambda a: a.get_actor_label())
def _load(path): n = path.split('/')[-1]; return unreal.load_object(None, '%s.%s' % (path, n))
def _mesh_name(a): c = a.static_mesh_component; m = c.get_editor_property('static_mesh') if c else None; return m.get_name() if m else ''
def kind(mesh): return KINDS.get(mesh) or KINDS.get(mesh.split('__')[0])
def _undress():
    """everything back as it was"""
    for c, i, mat in X['was']:
        try: c.set_material(i, mat)
        except Exception: pass          # the vehicle has gone with its hour
    X['was'] = []
    for a in X.get('panes') or ():
        if _alive(a): a.set_actor_hidden_in_game(False)
    X['panes'] = []
    if X['on']:
        for a in X['on']['parts']:
            if _alive(a): a.set_actor_hidden_in_game(True); a.detach_from_actor(R1.OFF, R1.OFF, R1.OFF); a.set_actor_location(unreal.Vector(0.0, 4000.0, 2500.0), False, True)
        for a in X['lamps'] or ():
            if _alive(a): a.light_component.set_visibility(False); a.detach_from_actor(R1.OFF, R1.OFF, R1.OFF)
    X['on'] = None; X['look'] = None
def _dress(w, body, mesh, again=None):
    """the true inside goes on to the vehicle he sits in"""
    _undress(); _find(w); K = kind(mesh)
    if not K or K['set'] not in X['sets']: return False
    parts = [X['sets'][n] for n in (K['set'], K['set'] + '_glass') if n in X['sets']]
    for a in parts: a.attach_to_actor(body, '', SNAP, SNAP, R1.KEEP, False); a.set_actor_relative_location(unreal.Vector(0.0, 0.0, 0.0), False, True); a.set_actor_hidden_in_game(False)
    c = body.static_mesh_component; none = _load(HOME + '/Materials/M_Ride_None')
    if none:
        for i, q in enumerate(c.get_editor_property('static_mesh').get_editor_property('static_materials')):
            if str(q.get_editor_property('material_slot_name')).startswith(tuple(K['hide'])): X['was'].append((c, i, c.get_material(i))); c.set_material(i, none)
    X['panes'] = [a for a in body.get_attached_actors() if isinstance(a, unreal.StaticMeshActor) and a not in parts and _mesh_name(a).startswith('SM_Bus_') and _mesh_name(a).endswith('_glass')]          # the true inside brings clear panes of its own
    for a in X['panes']: a.set_actor_hidden_in_game(True)
    for a, q in zip(X['lamps'], K['lamps']): a.attach_to_actor(body, '', R1.KEEP, R1.KEEP, R1.KEEP, False); a.set_actor_relative_location(unreal.Vector(*[float(v) for v in q[:3]]), False, True); a.set_actor_relative_rotation(unreal.Rotator(roll=0.0, pitch=-90.0, yaw=0.0), False, True); a.light_component.set_visibility(True)
    X['on'] = dict(body=body, mesh=mesh, parts=parts, K=K); X['look'] = None; X['page'] = None; X['stop'] = None; X['out'] = False; X['stood'] = None if again is None else X['stood']; return True


# ------------------------------------------------------------------ light and screens
def _sky(): return getattr(sys.modules.get('sky_r1'), 'S', None) or {}
def levels():
    """lamplight, daylight and the white of what glows, for the exposure of the picture just now: shares of white paper as the eye sees them (looked at in the helper's pictures)"""
    q = _sky(); b = float(q.get('bias', .35)); n = max(0.0, min(1.0, float(q.get('night') or 0.0))); h = float((q.get('now') or {}).get('h', 45.0)); W = WHITE * 2.0 ** -b
    P = ((-12.0, .0), (-6.0, .05), (0.0, .55), (6.0, .9), (15.0, 1.0)); d = P[0][1] if h <= P[0][0] else P[-1][1]
    for (a, u), (z, v) in zip(P[:-1], P[1:]):
        if a < h <= z: d = u + (v - u) * (h - a) / (z - a)
    return dict(Lamp=(.30 + .50 * n) * W, Day=1.35 * d * W, White=W), b, n
def _light(w):
    """every moment: the light inside follows the time of day; the lit windows of all trains and buses with it"""
    L, b, n = levels(); k = (round(b, 2), round(n, 2), round(L['Day'], 4))
    if X['look'] == k: return
    X['look'] = k; c = _load(HOME + '/MPC_Ride')
    if c:
        for name, v in L.items(): unreal.MaterialLibrary.set_scalar_parameter_value(w, c, name, v)
    if X['on']:
        for a in X['lamps']: a.light_component.set_intensity((.045 + .02 * n) * 2.0 ** (NIGHT_EXPO - b))
def _set(w, name, v):
    c = _load(HOME + '/MPC_Ride')
    if c: unreal.MaterialLibrary.set_scalar_parameter_value(w, c, name, float(v))
def _line(body):
    """which way this train goes: in the running game the coaches have plain names, so by the way they point (+X = forward)"""
    y = math.radians(body.get_actor_rotation().yaw); f = (math.cos(y), math.sin(y)); K = [k for k in ('GR' if _mesh_name(body).startswith('SM_Train165') else 'UD') if k in LINES] or ['U']
    return max(K, key=lambda k: LINES[k][0] * f[0] + LINES[k][1] * f[1])
GOAL = dict(U='London Waterloo', D='Reading', R='Reading', G='Guildford')
def page(body, still, t):
    """which page the screens in the coach show: from the way the train goes, where it is and whether it has stood at the platform, and every few seconds another one"""
    L = LINES[_line(body)]; a = body.get_actor_location(); x = (a.x - L[2]) * L[0] + (a.y - L[3]) * L[1]; nxt = L[5]; slow = False; turn = int(t / 7.0) % 3; goal = L[6] if L[6] is not None else None
    for name, lo, hi, ahead, here in L[4]:
        if x > hi + 1500.0: continue
        if x > lo - 1500.0:
            if still: X['stood'] = name; return here if turn != 1 or L[7] is None else L[7]
            if X['stood'] == name: continue          # it has called here and rolls out: the next one
        nxt = ahead; slow = S['v'] < 9.0 and x > lo - 25000.0; break
    return (nxt, 13 if slow else nxt, nxt if goal is None or slow else goal)[turn]
def _clock(w):
    """the time of day of the moving buses in seconds, read off their player; None if it cannot be had"""
    if X['clock'] is None or X['clock'][0] != w.get_path_name():
        X['clock'] = (w.get_path_name(), None, [])
        for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.LevelSequenceActor):
            if a.get_actor_label() != 'Live buses player': continue
            f = os.path.join(os.path.dirname(R1.DATA), 'made_in_unreal.json'); H = [int(h) for h in json.load(open(f, encoding='utf-8'))['hours']]; X['clock'] = (w.get_path_name(), a.get_sequence_player() if hasattr(a, 'get_sequence_player') else a.get_editor_property('sequence_player'), H)
    _, P, H = X['clock']
    if P is None or not H: return None
    q = P.get_current_time(); r = q.get_editor_property('rate'); t = q.get_editor_property('time').get_editor_property('frame_number').get_editor_property('value') * r.get_editor_property('denominator') / float(r.get_editor_property('numerator')); i = min(len(H) - 1, max(0, int(t // 3600))); return H[i] * 3600.0 + t - i * 3600.0
def _number(bus):
    """'686': the running game gives its actors plain names ('Static Mesh Actor154'), so the number is read off the part with the bus's own number on it"""
    for c in bus.get_attached_actors():
        n = _mesh_name(c) if isinstance(c, unreal.StaticMeshActor) else ''
        if '_id_' in n: return n.split('_id_', 1)[1]
    q = bus.get_actor_label().split(); return q[1] if len(q) > 1 else ''
def next_stop(bus, now):
    """(page, name) of the stop that comes next for this bus: the list is made from the same recorded day that moves the buses"""
    if X['stops'] is None:
        try: X['stops'] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ride_inside', 'common', 'next_stops.json'), encoding='utf-8'))
        except Exception as e: X['stops'] = dict(buses={}, names=['']); unreal.log_warning('no list of next stops: %r' % e)
    L = X['stops']['buses'].get(_number(bus), ()); i = bisect.bisect_right([t for t, _ in L], now) - 1; p = L[i][1] if i >= 0 else 0; return p, X['stops']['names'][p]
def _screens(w, dt):
    X['t'] += dt; on = X['on']
    if not on: return
    if S['kind'] == 'train':
        p = page(on['body'], S['still'] > .5, X['t'])
        if p != X['page']: X['page'] = p; _set(w, 'Page', p)
    else:
        p = 1.0 if S['bell'] else 0.0
        if p != X['page']: X['page'] = p; _set(w, 'Stop', p)
        if X['stop'] is None or int(X['t'] * 2) != int((X['t'] - dt) * 2):          # twice a second
            now = _clock(w); p, name = next_stop(on['body'], now) if now is not None else (0, '')
            if X['stop'] != p:
                _set(w, 'StopPage', p)
                if name and X['stop'] is not None and not S['bell']: R1._say(w, 'Next stop: ' + name, 5.0)
                X['stop'] = p


def _ahead():
    """', Martins Heron': where he gets off when he has just pressed B, if it is known"""
    on = X['on']
    if not on: return ''
    if S['kind'] == 'train':
        L = LINES[_line(on['body'])]; a = on['body'].get_actor_location(); x = (a.x - L[2]) * L[0] + (a.y - L[3]) * L[1]
        return next((', ' + n for n, lo, hi, _, _ in L[4] if x <= hi + 1500.0 and X['stood'] != n), '')          # beyond the last one on the map the line ends
    n = (X['stops'] or {}).get('names', [''])[X['stop'] or 0]; return ', ' + n if n else ''


# ------------------------------------------------------------------ ride_r1's own calls, with the inside put on and off
def _hold(p, bus):
    X['orig']['_hold'](p, bus)
    if not X['on'] or X['on']['body'] is not bus:
        try: _dress(X['w'], bus, S['mesh'], X['on'])
        except Exception as e: unreal.log_warning('true inside not put on: %r' % e); _undress()
def _off(w, pc, p, why=''): _undress(); X['orig']['_off'](w, pc, p, why)
def reset():
    try: _undress()
    except Exception: pass
    X.update(sets=None, lamps=None, on=None, was=[], look=None, page=None, panes=[], clock=None, stop=None, out=False); X['orig']['reset']()
def tick(w, pc, p, dt, pressed=False, other=False, train=False):
    X['w'] = w; rang = S['bell'] and S['bus'] is not None; r = X['orig']['tick'](w, pc, p, dt, pressed, other, train)
    try:
        if S['bus'] is not None and S['kind'] != 'train' and _alive(S['bus']):          # seen from outside the bus is whole again
            L = R1._seats(); out = L[S['seat'] % len(L)][3] == R1.OUTSIDE[3]
            if out and X['on']: _undress(); X['out'] = True
            elif not out and X['out']: X['out'] = False; _dress(w, S['bus'], S['mesh'], True)
        _light(w); _screens(w, dt)
        if S['bus'] is not None and S['bell'] and not rang: R1._say(w, 'You get off at the next %s%s     (B once more: off at once)' % (('station', _ahead()) if S['kind'] == 'train' else ('stop', _ahead())), 60.0)
    except Exception as e: unreal.log_warning('light inside stopped: %r' % e); X['look'] = X['look'] or 'off'
    return r
if X['orig'] is None or X['orig']['tick'] is not R1.tick:          # also right when ride_r1 has been loaded anew
    X['orig'] = {n: getattr(R1, n) for n in ('_hold', '_off', 'reset', 'tick')}
if not hasattr(R1, '_words_1226'): R1._words_1226 = R1.words
def _words(bus):
    if S['kind'] == 'train':
        try: return 'Train to ' + GOAL[_line(bus)]
        except Exception: return 'Train'
    return R1._words_1226(bus)
R1.words = _words
R1._hold, R1._off = _hold, _off          # ride_r1 calls these two by name; tick and reset are called from outside, on this module
for _k, _v in SEATS_NEW.items(): SEATS[_k] = _v
try:          # walking on to a train, sitting down where one likes (28 December 2026)
    import aboard_r1 as ABOARD; tick = ABOARD.wrap(tick)
except Exception as e: unreal.log_warning('no walking on to trains: %r' % e)
