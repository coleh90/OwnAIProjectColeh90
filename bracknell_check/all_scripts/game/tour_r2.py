"""J in the walk: a guided tour.  Goes from place to place by itself, each with its name on black first (meanwhile windows, plants and cars of that part of the town come in), then a slow look round: a rise over the roofs outside, a quiet walk forward in the woods and indoors.  Any walking key, J, X or a number key ends it where it stands.     Claude, 25 December 2026, for Project Bracknell.
Used by walk_r7 (TOUR.tick); nothing is saved or changed in the project."""
import math, unreal
NAMES = ('Bracknell station', 'The Bull and The Lexicon', 'Union Square', 'Princess Square', 'Holy Trinity Church', 'The Old Manor', 'The college', 'Garth Hill College', 'Garth Hill College, the Inner Link', 'Meadow Vale Primary School', "Meadow Vale's hall", 'Point Royal', 'Leisure centre', 'Harmans Water Square',
         'Martins Heron', 'South Hill Park', "St Michael's Church", 'Coral Reef', 'The Look Out', 'Forest by The Look Out', 'Main ride in the forest', "Buckler's Park", 'Crowthorne, High Street', 'Crowthorne, St John the Baptist', 'Pyegrove Chase')
WALKED = {'Garth Hill College, the Inner Link', "Meadow Vale's hall", 'Forest by The Look Out', 'Main ride in the forest', 'Pyegrove Chase', 'Princess Square', 'Crowthorne, High Street', "Buckler's Park"}          # at eye height, forwards; everywhere else the camera rises
BLACK, SHOW, FADE = 2.4, 12.0, .7; EYE = 165.0; ENDS = ('W', 'A', 'S', 'D', 'X', 'M', 'G', 'F', 'B', 'K', 'P', 'Up', 'Down', 'Left', 'Right', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Zero')
S = dict(on=False, i=0, t=0.0, q=None, log=[])
V = unreal.Vector; TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NO = unreal.DrawDebugTrace.NONE
try: import arrive_r1 as A
except Exception: A = None
def _key(n): k = unreal.Key(); k.set_editor_property('key_name', n); return k
def _ray(w, a, b, p, r=0.0):
    """how far one gets from a to b (0..1), and where it was"""
    h = unreal.SystemLibrary.sphere_trace_single(w, V(*a), V(*b), r, TT, True, [p], NO, True) if r else unreal.SystemLibrary.line_trace_single(w, V(*a), V(*b), TT, True, [p], NO, True)
    if not h: return 1.0, None
    q = h.to_tuple()[5 if not r else 4]; d = math.dist(a, b); return min(1.0, math.dist(a, (q.x, q.y, q.z)) / max(d, 1.0)), h.to_tuple()[5].z
def _floor(w, x, y, z, p):
    f, g = _ray(w, (x, y, z + 40.0), (x, y, z - 1500.0), p); return g
def _fade(pc, a, b, s, hold):
    try: pc.get_editor_property('player_camera_manager').start_camera_fade(a, b, s, unreal.LinearColor(0.0, 0.0, 0.0, 1.0), False, hold)
    except Exception as e: S['nofade'] = repr(e)
def _spots(L): return {s[0]: s for part in L for s in (part.values() if isinstance(part, dict) else part)}
def _begin(w, pc, p, L):
    s = _spots(L)[NAMES[S['i']]]; S['t'] = 0.0; S['q'] = None; S['spot'] = s
    _fade(pc, 1.0, 1.0, .05, True); A and A.go(w, pc, fade=False); p.set_actor_location(V(s[1], s[2], s[3]), False, True); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=s[5], yaw=s[4]))
    unreal.SystemLibrary.print_string(w, '%s          (tour, %d of %d; walk to end it)' % (s[0], S['i'] + 1, len(NAMES)), True, False, unreal.LinearColor(1.0, .95, .75, 1.0), BLACK + SHOW, 'walktour')
def _plan(w, p):
    """where the camera goes: worked out when the place has come in"""
    s = S['spot']; g = _floor(w, s[1], s[2], s[3], p); z = (g + EYE) if g is not None else s[3]; a = (s[1], s[2], z); y = math.radians(s[4]); f = (math.cos(y), math.sin(y))
    if s[0] in WALKED:
        k, _ = _ray(w, a, (a[0] + f[0] * 2200.0, a[1] + f[1] * 2200.0, z + 2200.0 * math.sin(math.radians(min(2.0, max(-2.0, s[5]))))), p, 30.0); d = max(0.0, min(1500.0, k * 2200.0 - 260.0)); return dict(kind='walk', a=a, f=f, d=d, z=z, look=None)
    best = None
    for back, up in ((900.0, 950.0), (450.0, 1000.0), (0.0, 1000.0), (1100.0, 500.0)):
        b = (a[0] - f[0] * back, a[1] - f[1] * back, z + up); k, _ = _ray(w, a, b, p, 60.0); k = 1.0 if k >= 1.0 else max(0.0, k - 80.0 / math.dist(a, b)); q = k * up
        if best is None or q > best[0] + 60.0: best = (q, tuple(a[i] + (b[i] - a[i]) * k for i in range(3)))
        if k == 1.0: break
    return dict(kind='rise', a=a, b=best[1], f=f, look=(a[0] + f[0] * 3200.0, a[1] + f[1] * 3200.0, z + 3200.0 * math.tan(math.radians(s[5])) * .6), d=math.dist(a, best[1]))
def stop(w, pc, p, why=''):
    if not S['on']: return
    S['on'] = False
    try: pc.get_editor_property('player_camera_manager').stop_camera_fade()
    except Exception: pass
    q = S['q']; s = S.get('spot')
    if q: p.set_actor_location(V(*(q['at'] if q['kind'] == 'walk' and 'at' in q else q['a'])), False, True)
    if s: pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=s[5], yaw=s[4]))
    unreal.SystemLibrary.print_string(w, why or 'the tour ends here: you are on foot again', True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 5.0, 'walktour')
def reset(): S.update(on=False, i=0, t=0.0, q=None)
def tick(w, pc, p, dt, pressed, L):
    """True while the tour moves the camera"""
    if pressed and not S['on']: S.update(on=True, i=0, log=[]); _begin(w, pc, p, L); return True
    if not S['on']: return False
    if pressed or any(pc.is_input_key_down(_key(k)) for k in ENDS): stop(w, pc, p); return False
    S['t'] += dt; t = S['t']; mv = p.get_component_by_class(unreal.FloatingPawnMovement)
    if mv: mv.set_editor_property('velocity', V(0.0, 0.0, 0.0))
    if t < BLACK or (A and A.busy() and t < BLACK + 18.0):
        if t >= BLACK: S['t'] = BLACK          # the clock of this place starts when it is complete
        s = S['spot']; p.set_actor_location(V(s[1], s[2], s[3]), False, True); return True
    if S['q'] is None: S['q'] = _plan(w, p); S['log'].append((S['spot'][0], S['q']['kind'], round(S['q']['d']))); _fade(pc, 1.0, 0.0, FADE, False)
    q = S['q']; k = min(1.0, (t - BLACK) / SHOW); e = k * k * (3.0 - 2.0 * k); s = S['spot']
    if q['kind'] == 'walk':
        x, y = q['a'][0] + q['f'][0] * q['d'] * e, q['a'][1] + q['f'][1] * q['d'] * e; g = _floor(w, x, y, q['z'] - EYE + 60.0, p); z = (g + EYE) if g is not None else q['z']; q['z'] += max(-dt * 160.0, min(dt * 160.0, z - q['z'])); q['at'] = (x, y, q['z'])
        p.set_actor_location(V(*q['at']), False, True); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=s[5], yaw=s[4] + 14.0 * math.sin(k * 2.0 * math.pi) * (.5 if q['d'] > 300.0 else 1.6)))
    else:
        c = tuple(q['a'][i] + (q['b'][i] - q['a'][i]) * e for i in range(3)); d = tuple(q['look'][i] - c[i] for i in range(3)); p.set_actor_location(V(*c), False, True)
        pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), yaw=math.degrees(math.atan2(d[1], d[0])) + 7.0 * math.sin(k * 2.0 * math.pi)))
    if t > BLACK + SHOW - FADE and not q.get('dark'): q['dark'] = True; _fade(pc, 0.0, 1.0, FADE, True)
    if t >= BLACK + SHOW:
        S['i'] += 1
        if S['i'] >= len(NAMES): stop(w, pc, p, 'that was the tour: you are in %s, on foot again' % s[0]); return False
        _begin(w, pc, p, L)
    return True
