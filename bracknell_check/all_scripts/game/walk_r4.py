"""Walk round Bracknell at eye height, jump to a place with a number key, change the time of day.   Claude, 25 December 2026, for Project Bracknell.
In Unreal: open the map, then in the Output Log's Python line (or let Claude do it):   import walk_r4; walk_r4.on()
Press Play (Alt+P) and click into the picture.  W A S D to walk, mouse to look, hold Left Shift to go faster, H shows the list, Esc to stop.
Number keys jump: 1 to 9 and 0; with Left Ctrl held the second list; M is Meadow Vale.  T is the next time of day (sky_r1).  walk_r4.off() puts Play back to flying.
Nothing is saved or changed in the project: while the game runs this keeps the player 1.65 m above whatever is underfoot, indoors too (slim enough for doors, and low beams are not taken for the floor)."""
import importlib, unreal
try: import sky_r1 as SKY
except Exception as e: SKY = None; unreal.log_warning('no time of day: %r' % e)
try: import rain_r1 as RAIN
except Exception as e: RAIN = None; unreal.log_warning('no weather: %r' % e)
EYE, WALK, RUN, SLIM = 165.0, 170.0, 620.0, 16.0
# name, x, y, z of the eye (Unreal cm; the height is put right by the ground), which way (yaw), up or down (pitch)
SPOTS = (('Pyegrove Chase', 37360.0, 104760.0, 8540.0, -8.0, 2.0), ('Forest by The Look Out', -40100.0, 185900.0, 10570.0, 53.3, 0.0), ('The Old Manor', -65930.0, -131380.0, 8435.0, -124.7, 4.0), ('The college', -68220.0, -131260.0, 8493.0, -9.6, 5.0),
         ('The Bull and The Lexicon', -102500.0, -136450.0, 7490.0, -126.0, 5.0), ('Princess Square', -96840.0, -118460.0, 7704.0, 120.9, 4.0), ('Bracknell station', -113781.0, -95373.0, 7765.0, -19.1, 6.0), ('South Hill Park', -92417.0, 113307.0, 8130.0, 78.2, 5.0),
         ('Coral Reef', -11000.0, 158800.0, 9760.0, -40.0, 3.0), ('Point Royal', -116140.0, -3590.0, 7843.0, 147.1, 8.0))
MORE = (('The Look Out', -28970.0, 188170.0, 10550.0, 128.2, 3.0), ('Main ride in the forest', -16550.0, 217050.0, 10690.0, -125.4, 1.0), ('Union Square', -93079.0, -135407.0, 7787.0, -79.8, 3.0), ('Holy Trinity Church', -65850.0, -128770.0, 8365.0, 157.5, 6.0),
        ('Bus station', -103300.0, -100650.0, 7958.0, -71.1, 2.0), ('Martins Heron', 68245.0, -45701.0, 7366.0, 7.8, 2.0), ("St Michael's Church", -170210.0, 36410.0, 7915.0, -19.7, 10.0), ('Harmans Water Square', 22330.0, -20670.0, 8171.0, -22.1, 6.0), ('Leisure centre', -75240.0, 29160.0, 8125.0, 122.2, 5.0), ('Garth Hill College', -101380.0, -163690.0, 6667.0, -58.7, 5.0))
THIRD = {'M': ('Meadow Vale Primary School', -226600.0, -205050.0, 5844.0, 60.0, -2.0)}
KEYS = ('One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Zero')
S = dict(h=None, who=None, n=0, last=None, down=set(), hold=0, sky=True)
def _key(n):
    k = unreal.Key(); k.set_editor_property('key_name', n); return k
def _tell(w):
    L = ['WASD walk   mouse look   Left Shift faster   H this list   Esc stop'] + ['%d  %s' % ((i + 1) % 10, s[0]) for i, s in enumerate(SPOTS)] + ['Ctrl + %d  %s' % ((i + 1) % 10, s[0]) for i, s in enumerate(MORE) if s[3]] + ['%s  %s' % (k, v[0]) for k, v in THIRD.items()] + (['T  next time of day   (Left Shift + T  back)'] if SKY else []) + (['R  next weather'] if RAIN else [])
    for i, l in enumerate(reversed(L)): unreal.SystemLibrary.print_string(w, l, True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 14.0, 'walk%02d' % i)
def jump(pc, p, s):
    p.set_actor_location(unreal.Vector(s[1], s[2], s[3]), False, True); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=s[5], yaw=s[4])); S['n'] = 0; S['hold'] = 40
    unreal.SystemLibrary.print_string(pc.get_world(), s[0], True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 4.0, 'walkto')
def _tick(dt):
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w:
            S['who'] = None; return
        pc = unreal.GameplayStatics.get_player_controller(w, 0); p = pc.get_controlled_pawn() if pc else None
        if not p: return
        mv = p.get_component_by_class(unreal.FloatingPawnMovement)
        if S['who'] != p.get_name():
            S['who'] = p.get_name(); S['n'] = 0; S['down'] = set(); S['sky'] = True; sp = p.get_component_by_class(unreal.SphereComponent)
            if sp: sp.set_sphere_radius(SLIM, True)
            if mv: mv.set_editor_property('acceleration', 1400.0); mv.set_editor_property('deceleration', 2200.0)
            unreal.SystemLibrary.execute_console_command(w, 'r.Shadow.Virtual.AllowScreenOverflowMessages 0'); _tell(w)          # (a technical yellow line about shadows stays off the picture)
        if mv: mv.set_editor_property('max_speed', RUN if pc.is_input_key_down(_key('LeftShift')) else WALK)
        now = {k for k in KEYS + ('H', 'T', 'R') + tuple(THIRD) if pc.is_input_key_down(_key(k))}; new = now - S['down']; S['down'] = now
        if 'H' in new: _tell(w)
        for k in new & set(THIRD): jump(pc, p, THIRD[k])
        if SKY and S['sky']:
            try:
                wet = RAIN.tick(w, pc, p, dt, 'R' in new, SKY.S['bias']) if RAIN else False
                SKY.tick(w, pc, p, dt, 'T' in new, pc.is_input_key_down(_key('LeftShift')), RAIN.factors() if RAIN else None, wet)
            except Exception as e: S['sky'] = False; unreal.log_warning('time of day and weather stopped: %r' % e)
        for k in new & set(KEYS):
            L = MORE if pc.is_input_key_down(_key('LeftControl')) else SPOTS; i = KEYS.index(k)
            if i < len(L) and L[i][3]: jump(pc, p, L[i])
        a = p.get_actor_location(); up = -25.0 if S['n'] > 2 else 30.0
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(a.x, a.y, a.z + up), unreal.Vector(a.x, a.y, a.z - 3000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True)
        if h:
            z = h.to_tuple()[5].z + EYE; k = 1.0 if S['n'] <= 2 else min(1.0, dt * 11.0)
            p.set_actor_location(unreal.Vector(a.x, a.y, a.z + (z - a.z) * k), False, False); S['last'] = (a.x, a.y, z)
        S['n'] += 1
    except Exception as e:
        unreal.log_warning('walk stopped: %r' % e); off()
def on():
    if S['h'] is None: S['h'] = unreal.register_slate_post_tick_callback(_tick)
    print('walking is on: press Play')
def off():
    if S['h'] is not None:
        unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
    print('walking is off')
