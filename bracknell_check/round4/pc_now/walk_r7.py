"""Walk round Bracknell at eye height, get into a parked car and drive (F), jump to a place with a number key, change the time of day (T) and the weather (R).   Claude, 25 December 2026, for Project Bracknell.
In Unreal: open the map, then in the Output Log's Python line (or let Claude do it):   import walk_r7; walk_r7.on()
Press Play (Alt+P) and click into the picture.  W A S D to walk, mouse to look, hold Left Shift to go faster, H shows the list, Esc to stop.
Number keys jump: 1 to 9 and 0; with Left Ctrl held the second list; M is Meadow Vale's gate, Left Shift + M its hall, G the Inner Link inside Garth Hill.  T is the next time of day (sky_r1).  X flies over the roofs (a quick way across the town), X again comes down.  J is a guided tour that goes by itself.  K is Crowthorne: every press the next of its places (Left Shift + K the one before).  walk_r7.off() puts Play back to flying.
Nothing is saved or changed in the project: while the game runs this keeps the player 1.65 m above whatever is underfoot, indoors too (slim enough for doors, and low beams are not taken for the floor)."""
import importlib, unreal
try: import sky_r1 as SKY
except Exception as e: SKY = None; unreal.log_warning('no time of day: %r' % e)
if SKY: SKY.MORE_LAMPS = ('street_lamps_crow.json', 'street_lamps_lexicon.json')          # Crowthorne's lamp posts
try: import drive_r1 as CAR
except Exception as e: CAR = None; unreal.log_warning('no driving: %r' % e)
try: import rain_r1 as RAIN
except Exception as e: RAIN = None; unreal.log_warning('no weather: %r' % e)
try: import sound_r2 as SOUND          # 29 Dec 2026: buses, trains, station loudspeakers, rooms; it stands on sound_r1
except Exception as e:
    unreal.log_warning('only the first sounds: %r' % e)
    try: import sound_r1 as SOUND
    except Exception as e: SOUND = None; unreal.log_warning('no sound: %r' % e)
try: import rail_signals_r1 as RSIG          # the railway signals change with the trains
except Exception as e: RSIG = None; unreal.log_warning('the railway signals stay as they are: %r' % e)
try: import ride_r2 as RIDE
except Exception as e: RIDE = None; unreal.log_warning('no bus rides: %r' % e)
import os as _os, sys as _sys
_sys.path.append(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), 'traffic_c1'))
try: import traffic_r1 as TRAFFIC          # moving cars (Data\\Incoming\\Claude_2026-12-24\\traffic_r1)
except Exception as e: TRAFFIC = None; unreal.log_warning('no moving traffic: %r' % e)
try: import tour_r2 as TOUR          # J: a guided tour
except Exception as e: TOUR = None; unreal.log_warning('no guided tour: %r' % e)
try: import arrive_r1 as ARRIVE          # a new place stays black until its windows, doors and plants are there
except Exception as e: ARRIVE = None; unreal.log_warning('no waiting for a new place: %r' % e)
try: import winter_r1 as WINTER          # L: bare trees and the low sun of December, and back
except Exception as e: WINTER = None; unreal.log_warning('no winter: %r' % e)
try: import grass_r1 as GRASS          # real grass, true to size, as far as one can see a blade (O: off or on, only to compare)
except Exception as e: GRASS = None; unreal.log_warning('no grass: %r' % e)
try: import crownwood_r1 as CW          # P: the bus from the Crown Wood shops
except Exception as e: CW = None; unreal.log_warning('no bus from the Crown Wood shops: %r' % e)
try: import boards_r1 as BOARD          # the time and the next trains on the platforms
except Exception as e: BOARD = None; unreal.log_warning('no station boards: %r' % e)
try: import look_r1 as LOOK          # hold Z or the right mouse button: look closer
except Exception as e: LOOK = None; unreal.log_warning('no closer look: %r' % e)
try: import places_r1 as PLACES          # Tab: the list of all places; Y: the names of the streets; U: the older trains
except Exception as e: PLACES = None; unreal.log_warning('no list of places: %r' % e)
try: import time_r1 as NOW          # the time, always on the screen
except Exception as e: NOW = None; unreal.log_warning('no time on the screen: %r' % e)
try: import near_buses_r1 as BUSES          # where the live buses are: cars stop for them, and one gets on at the door
except Exception as e: BUSES = None; unreal.log_warning('the buses are not looked after: %r' % e)
if ARRIVE and GRASS and not hasattr(ARRIVE.complete, 'old'):          # a new place is complete when its grass stands too
    def _all_there(w, old=ARRIVE.complete): return old(w) and GRASS.ready()
    _all_there.old = ARRIVE.complete; ARRIVE.complete = _all_there
EYE, WALK, RUN, SLIM = 165.0, 170.0, 620.0, 16.0
# name, x, y, z of the eye (Unreal cm; the height is put right by the ground), which way (yaw), up or down (pitch)
SPOTS = (('Pyegrove Chase', 36143.0, 103616.0, 8545.0, -118.0, 3.0), ('Forest by The Look Out', -40100.0, 185900.0, 10570.0, 53.3, 0.0), ('The Old Manor', -65930.0, -131380.0, 8435.0, -124.7, 4.0), ('The college', -68220.0, -131260.0, 8493.0, -9.6, 5.0),
         ('The Bull and The Lexicon', -102350.0, -136900.0, 7500.0, -126.0, 5.0), ('Princess Square', -96840.0, -118460.0, 7704.0, 120.9, 4.0), ('Bracknell station', -113781.0, -95373.0, 7765.0, -19.1, 6.0), ('South Hill Park', -92417.0, 113307.0, 8130.0, 78.2, 5.0),
         ('Coral Reef', -11000.0, 158800.0, 9760.0, -40.0, 3.0), ('Point Royal', -116140.0, -3590.0, 7843.0, 147.1, 8.0))
MORE = (('The Look Out', -28970.0, 188170.0, 10550.0, 128.2, 3.0), ('Main ride in the forest', -16550.0, 217050.0, 10690.0, -125.4, 1.0), ('Union Square', -93079.0, -135407.0, 7787.0, -79.8, 3.0), ('Holy Trinity Church', -65850.0, -128770.0, 8365.0, 157.5, 6.0),
        ('Bus station', -103300.0, -100650.0, 7958.0, -71.1, 2.0), ('Martins Heron', 68245.0, -45701.0, 7366.0, 7.8, 2.0), ("St Michael's Church", -170210.0, 36410.0, 7915.0, -19.7, 10.0), ('Harmans Water Square', 22330.0, -20670.0, 8171.0, -22.1, 6.0), ('Leisure centre', -75240.0, 29160.0, 8125.0, 122.2, 5.0), ('Garth Hill College', -101380.0, -163690.0, 6667.0, -58.7, 5.0))
THIRD = {'M': ('Meadow Vale Primary School', -226600.0, -205050.0, 5844.0, 60.0, -2.0), 'G': ('Garth Hill College, the Inner Link', -98900.0, -173140.0, 6767.0, 0.0, 5.0)}
SHIFTED = {'M': ("Meadow Vale's hall", -224067.0, -201783.0, 5643.0, -79.0, 2.0)}
# Crowthorne (26 Dec, map v4.2): K goes from one to the next
CROW = (('Crowthorne, High Street', -392700.0, 409850.0, 9890.0, -66.5, 3.0), ('Crowthorne, St John the Baptist', -417400.0, 408400.0, 9432.0, -167.3, 7.0), ("Buckler's Park", -352450.0, 256000.0, 8122.0, -78.5, 3.0), ('Edgcumbe Park', -493850.0, 371000.0, 8218.0, -97.8, 3.0),
        ('Crowthorne station', -570000.0, 422850.0, 8140.0, 113.7, -6.0), ("Swinley Forest, the Devil's Highway", -193000.0, 355150.0, 11508.0, 169.5, 1.0))
KEYS = ('One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Zero')
S = dict(h=None, who=None, n=0, last=None, down=set(), hold=0, sky=True, car=True, snd=True, bus=True, traf=True, tour=True, win=True, gra=True)
KEYED = {}          # not KEYS: that is the list of the number keys (29 December: the game stood still because of it)
def _key(n):
    if n not in KEYED: k = unreal.Key(); k.set_editor_property('key_name', n); KEYED[n] = k
    return KEYED[n]
def _tell(w):
    L = ['WASD walk   mouse look   Left Shift faster   H this list   Esc stop'] + ['%d  %s' % ((i + 1) % 10, s[0]) for i, s in enumerate(SPOTS)] + ['Ctrl + %d  %s' % ((i + 1) % 10, s[0]) for i, s in enumerate(MORE) if s[3]] + ['%s  %s' % (k, v[0]) + ('   (Left Shift + %s  %s)' % (k, SHIFTED[k][0]) if k in SHIFTED else '') for k, v in THIRD.items()] + (['J  a guided tour of the town, by itself (walk to end it)'] if TOUR else []) + (['T  next time of day   (Left Shift + T  back)'] if SKY else []) + (['R  next weather'] if RAIN else []) + (['N  sound off or on'] if SOUND else []) + (['C  the cars on the roads off or on'] if TRAFFIC else []) + ['X  fly over the roofs, X again: down to the ground'] + (['B  get on the nearest bus, Left Shift + B  on the nearest train   (V another seat, B again: off at the next stop)'] if RIDE and any(a.get_actor_label() in RUNS for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.LevelSequenceActor)) else []) + (['F  get into the nearest parked car   (W A S D drive, Space handbrake, V view, F get out)'] if CAR else []) + (['P  the bus stop at the Crown Wood shops: the 172 to the bus station comes half a minute later (B to get on)'] if CW and RIDE else [])
    if PLACES: L[1:1] = PLACES.lines()
    if GRASS: L.append('O  the grass off or on (to compare)')
    if LOOK: L.append('Z or the right mouse button, held:  look closer (bus times, boards, signs)')
    L.append('K  %s   (K again: %s)' % (CROW[0][0], ', '.join(q[0].replace('Crowthorne, ', '') for q in CROW[1:])))
    if _inside(): L.append('I  into the pub, the shops and the petrol stations   (I again: the next one, Left Shift + I  back)')
    if WINTER: L.append('L  winter: bare trees, the low sun of 14 December, Christmas lights at The Lexicon (L again: summer)')
    for i, l in enumerate(reversed(L)): unreal.SystemLibrary.print_string(w, l, True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 14.0, 'walk%02d' % i)
def jump(pc, p, s):
    S['fly'] = False; p.set_actor_location(unreal.Vector(s[1], s[2], s[3]), False, True); pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=s[5], yaw=s[4])); S['n'] = 0; S['hold'] = 40
    if SKY: SKY.S['jump'] = True          # the eye is used to the light of the new place at once
    if ARRIVE and S.get('arr'): ARRIVE.go(pc.get_world(), pc)
    unreal.SystemLibrary.print_string(pc.get_world(), s[0], True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 4.0, 'walkto')
def _inside():
    """the pub, the shops and the petrol stations one can walk into (written when they are put into the map)"""
    f = os.path.join(HERE, 'inside_spots.json')
    try: return [tuple(q) for q in json.load(open(f))] if os.path.exists(f) else []
    except Exception: return []
# the buses and trains follow the clock of the T key: which hours their sequences hold stands in the file that made them
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); RUNS = {'Live buses player': os.path.join(HERE, '..', 'buses_live_c3', 'live', 'made_in_unreal.json'), 'Live trains player': os.path.join(HERE, '..', 'trains_live_v43s', 'live', 'made_in_unreal.json'), 'Live trains player Crowthorne': os.path.join(HERE, '..', 'trains_crow', 'live', 'made_in_unreal.json')}
def clock(w, hour):
    """puts the driving buses and trains to this time of the day (14.5 = half past two)"""
    n = 0
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.LevelSequenceActor):
        f = RUNS.get(a.get_actor_label())
        if not f or not os.path.isfile(f): continue
        H = json.load(open(f))['hours']; h = '%02d' % int(hour); P = a.get_sequence_player() if hasattr(a, 'get_sequence_player') else a.get_editor_property('sequence_player')
        if h not in H or P is None: continue
        q = unreal.MovieSceneSequencePlaybackParams(); q.set_editor_property('time', H.index(h) * 3600.0 + (hour % 1.0) * 3600.0); q.set_editor_property('position_type', unreal.MovieScenePositionType.TIME); q.set_editor_property('update_method', unreal.UpdatePositionMethod.JUMP); P.set_playback_position(q); P.play(); n += 1
    if PLACES: PLACES.after_clock(w, hour)          # the older trains, when they are chosen
    return n
# bridge railings, subway walls and the like are part of the ground's own meshes, which the slim player would walk through: feel ahead at knee height and slide along them
BLOCK = ('SM_Subway', 'SM_Rail_E', 'SM_Bridge')
def held(w, p, a, last):
    """last: eye of the frame before.  Gives the place the player may go to: the same, or slid along the railing"""
    dx, dy = a.x - last[0], a.y - last[1]; d = (dx * dx + dy * dy) ** .5
    if d < .2 or d > 250.0: return None
    z = last[2] - EYE + 72.0; k = (d + 26.0) / d
    h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(last[0], last[1], z), unreal.Vector(last[0] + dx * k, last[1] + dy * k, z), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True)
    if not h: return None
    t = h.to_tuple(); m = t[10].get_editor_property('static_mesh') if isinstance(t[10], unreal.StaticMeshComponent) else None
    if m is None or not m.get_name().startswith(BLOCK): return None
    nx, ny = t[7].x, t[7].y; q = (nx * nx + ny * ny) ** .5
    if q < .55: return None          # a slope or a step, not a railing
    nx, ny = nx / q, ny / q; o = dx * nx + dy * ny; sx, sy = dx - nx * o, dy - ny * o
    return (last[0] + sx * .98 + nx * .4, last[1] + sy * .98 + ny * .4)
def fly(w, p, mv):
    """X: up over the roofs, a quick way across the town; X again: down to whatever is underneath"""
    S['fly'] = not S.get('fly'); a = p.get_actor_location(); S['last'] = None
    if mv: mv.set_editor_property('acceleration', 9000.0 if S['fly'] else 1400.0); mv.set_editor_property('deceleration', 9000.0 if S['fly'] else 2200.0)
    if S['fly']: S['rise'] = 3500.0; S['wheel'] = 1.0
    else:
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(a.x, a.y, a.z + 50.0), unreal.Vector(a.x, a.y, a.z - 400000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True); S['n'] = 0
        if mv: mv.set_editor_property('velocity', unreal.Vector(0.0, 0.0, 0.0))
        if h: p.set_actor_location(unreal.Vector(a.x, a.y, h.to_tuple()[5].z + EYE), False, True)
    unreal.SystemLibrary.print_string(w, 'flying: W A S D and the mouse, E up, Q down, mouse wheel: faster or slower, Left Shift: much faster, X again: down to the ground' if S['fly'] else 'on foot again', True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 6.0, 'walkfly')
def wheel(w, pc):
    """up: a quarter faster, down: slower; from a walk (3.6 km/h) to 1,080 km/h"""
    k = 1.25 if pc.was_input_key_just_pressed(_key('MouseScrollUp')) else .8 if pc.was_input_key_just_pressed(_key('MouseScrollDown')) else 0.0
    if k: S['wheel'] = max(.04, min(12.0, S.get('wheel', 1.0) * k)); unreal.SystemLibrary.print_string(w, 'flying at %d km/h' % round(min(30000.0, 2500.0 * S['wheel']) * .036), True, False, unreal.LinearColor(1.0, .95, .75, 1.0), 2.5, 'walkfly')
def _tick(dt):
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w:
            S['who'] = None
            if GRASS and GRASS.S.get('world'): GRASS.forget()
            for X in (SKY, RAIN):
                if X: X.S['a'] = None; X.S.pop('press', None)          # the next game has a new sky
            return
        pc = unreal.GameplayStatics.get_player_controller(w, 0); p = pc.get_controlled_pawn() if pc else None
        if not p: return
        mv = p.get_component_by_class(unreal.FloatingPawnMovement)
        if S['who'] != p.get_name():
            S['who'] = p.get_name(); LOOK and LOOK.reset(); RSIG and RSIG.forget(); S['look'] = True; S['n'] = 0; S['down'] = set(); S['sky'] = True; S['car'] = True; S['snd'] = True; S['bus'] = True; S['traf'] = True; S['tour'] = True; S['win'] = True; S['gra'] = True; GRASS and GRASS.reset(); S['fly'] = False; S['clk'] = 0.0; S['arr'] = bool(ARRIVE); ARRIVE and (ARRIVE.reset(), ARRIVE.go(w, pc)); TOUR and TOUR.reset(); WINTER and WINTER.reset(SKY); TRAFFIC and TRAFFIC.reset(); CW and CW.reset(); S['board'] = True; BOARD and BOARD.reset(); RIDE and RIDE.reset(); CAR and CAR.reset(); SOUND and SOUND.forget(); sp = p.get_component_by_class(unreal.SphereComponent)
            if sp: sp.set_sphere_radius(SLIM, True)
            if mv: mv.set_editor_property('acceleration', 1400.0); mv.set_editor_property('deceleration', 2200.0)
            unreal.SystemLibrary.execute_console_command(w, 'r.Shadow.Virtual.AllowScreenOverflowMessages 0'); unreal.SystemLibrary.execute_console_command(w, 'r.LumenScene.SurfaceCache.AtlasSize 6144'); _tell(w)          # (a technical yellow line about shadows stays off the picture)
        if mv: mv.set_editor_property('max_speed', RUN if pc.is_input_key_down(_key('LeftShift')) else WALK)
        now = {k for k in KEYS + ('H', 'T', 'R', 'N', 'B', 'V', 'C', 'X', 'J', 'K', 'L', 'P', 'I') + tuple(THIRD) if pc.is_input_key_down(_key(k))}; new = now - S['down']; S['down'] = now
        if PLACES: new = PLACES.tick(w, pc, p, dt, new, globals())          # while the list is open the keys belong to it
        if LOOK and S.get('look', True):
            try: LOOK.tick(w, pc, dt)
            except Exception as e: S['look'] = False; unreal.log_warning('no closer look: %r' % e)
        if GRASS and S['gra']:          # before anything that returns early: grass is there from the bus and the car too
            try: GRASS.tick(w, pc, p, dt)
            except Exception as e: S['gra'] = False; GRASS.stop(); unreal.log_warning('grass stopped: %r' % e)
        if ARRIVE and S.get('arr'):
            try: ARRIVE.tick(w, pc, dt)
            except Exception as e: S['arr'] = False; unreal.log_warning('no waiting for a new place: %r' % e); pc.get_editor_property('player_camera_manager').stop_camera_fade()
        if CW:
            try: CW.tick(w, dt, bool(ARRIVE and S.get('arr') and ARRIVE.busy()), clock, TRAFFIC if S['traf'] else None)
            except Exception as e: CW.reset(); unreal.log_warning('the bus from the Crown Wood shops: %r' % e)
        if BOARD and RIDE and S.get('board', True):
            try: BOARD.tick(w, dt, RIDE._clock)
            except Exception as e: S['board'] = False; unreal.log_warning('station boards stopped: %r' % e)
        if NOW and RIDE and S.get('now', True):
            try: NOW.tick(w, dt, RIDE._clock)
            except Exception as e: S['now'] = False; unreal.log_warning('the time on the screen stopped: %r' % e)
        if BUSES and S.get('near', True):
            try: BUSES.tick(w, p, dt)
            except Exception as e: S['near'] = False; BUSES.reset(); unreal.log_warning('the buses are not looked after any more: %r' % e)
        if WINTER and S['win']:
            if 'L' in new and ARRIVE and S.get('arr'): ARRIVE.go(w, pc, more=lambda: not WINTER.S['todo'])          # some thousand trees change behind the black
            try: WINTER.tick(w, SKY if S['sky'] else None, 'L' in new)
            except Exception as e: S['win'] = False; unreal.log_warning('summer and winter stopped: %r' % e)
        if SKY and S['sky']:
            try:
                wet = RAIN.tick(w, pc, p, dt, 'R' in new, SKY.S['bias']) if RAIN else False
                SKY.S['fly'] = bool(S.get('fly')); SKY.tick(w, pc, p, dt, 'T' in new, pc.is_input_key_down(_key('LeftShift')), RAIN.factors() if RAIN else None, wet)
            except Exception as e: S['sky'] = False; unreal.log_warning('time of day and weather stopped: %r' % e)
            if ('T' in new or 'L' in new) and S['sky']:
                if CW: CW.reset()
                try: clock(w, SKY.TIMES[SKY.S['i']][1] or 14.0)          # the first entry has no clock of its own: early afternoon
                except Exception as e: unreal.log_warning('the buses kept their own time: %r' % e)
        if S.get('clk') is not None:          # one second after the start of the game buses and trains are put to the time the sky shows
            S['clk'] += dt
            if S['clk'] > 1.0:
                S['clk'] = None
                try: clock(w, (SKY.TIMES[SKY.S['i']][1] or 14.0) if SKY else 14.0)
                except Exception as e: unreal.log_warning('the buses kept their own time: %r' % e)
        if SOUND and S['snd']:
            try: c = CAR.S.get('car') if CAR else None; b = RIDE.S['v'] if RIDE and RIDE.S['bus'] and RIDE.S['kind'] != 'train' else None; SOUND.tick(w, p, dt, RAIN.S['now']['wet'] if RAIN and RAIN.S['now'] else 0.0, bool(RAIN and RAIN.S['under']), (SKY.TIMES[SKY.S['i']][1] or 14.0) if SKY else 14.0, c['v'] if c else b, 'N' in new)
            except Exception as e: S['snd'] = False; unreal.log_warning('sound stopped: %r' % e)
        if RSIG: RSIG.tick(w, dt)
        if TRAFFIC and S['traf']:
            if 'C' in new: TRAFFIC.toggle()
            try: TRAFFIC.tick(w, p, dt, (CW.hour() if CW else None) or ((SKY.TIMES[SKY.S['i']][1] or 14.0) if SKY else 14.0), SKY.S.get('night', 0.0) if SKY else 0.0)
            except Exception as e: S['traf'] = False; unreal.log_warning('traffic stopped: %r' % e)
        if RIDE and S['bus'] and not (CAR and CAR.S.get('car')):
            try: riding = RIDE.tick(w, pc, p, dt, 'B' in new, 'V' in new, pc.is_input_key_down(_key('LeftShift')))
            except Exception as e: riding = False; S['bus'] = False; RIDE.reset(); pc.reset_ignore_move_input(); unreal.log_warning('bus ride stopped: %r' % e)
            if RAIN: RAIN.S['inside'] = riding
            if riding:
                S['n'] = 0
                if 'H' in new: _tell(w)
                return          # he sits in a bus: no walking, no jumping
        if CAR and S['car']:
            try: driving = CAR.tick(w, pc, p, dt)
            except Exception as e: driving = False; S['car'] = False; unreal.log_warning('driving stopped: %r' % e)
            if driving: S['n'] = 0; return          # he sits in a car: no walking, no jumping
        if TOUR and S['tour']:
            try: touring = TOUR.tick(w, pc, p, dt, 'J' in new, (SPOTS, MORE, THIRD, SHIFTED, CROW))
            except Exception as e: touring = False; S['tour'] = False; TOUR.reset(); unreal.log_warning('the tour stopped: %r' % e)
            if touring: S['n'] = 0; S['last'] = None; S['fly'] = False; return
        if 'H' in new: _tell(w)
        for k in new & set(THIRD): jump(pc, p, SHIFTED[k] if k in SHIFTED and pc.is_input_key_down(_key('LeftShift')) else THIRD[k])
        for k in new & set(KEYS):
            L = MORE if pc.is_input_key_down(_key('LeftControl')) else SPOTS; i = KEYS.index(k)
            if i < len(L) and L[i][3]: jump(pc, p, L[i])
        if 'K' in new: S['k'] = (S.get('k', -1) + (-1 if pc.is_input_key_down(_key('LeftShift')) else 1)) % len(CROW); jump(pc, p, CROW[S['k']])
        if 'I' in new and _inside(): I_ = _inside(); S['i'] = (S.get('i', -1) + (-1 if pc.is_input_key_down(_key('LeftShift')) else 1)) % len(I_); jump(pc, p, I_[S['i']])
        if 'P' in new and CW and RIDE: jump(pc, p, CW.SPOT); CW.press()
        if 'X' in new: fly(w, p, mv)
        if S.get('fly'):
            wheel(w, pc); v = min(30000.0, (9000.0 if pc.is_input_key_down(_key('LeftShift')) else 2500.0) * S.get('wheel', 1.0))          # the mouse wheel sets how fast (the owner's friend, 28 Dec)
            if mv: mv.set_editor_property('max_speed', v); mv.set_editor_property('acceleration', max(9000.0, v)); mv.set_editor_property('deceleration', max(9000.0, v))
            r = min(S.get('rise', 0.0), dt * 2600.0)
            if r > 0.0: S['rise'] -= r; p.add_actor_world_offset(unreal.Vector(0.0, 0.0, r), False, False)
            return
        a = p.get_actor_location(); up = -25.0 if S['n'] > 2 else 30.0
        if S['n'] > 3 and S['last'] and S.get('held', True):
            try: q = held(w, p, a, S['last'])
            except Exception as e: q = None; S['held'] = False; unreal.log_warning('railings are not felt: %r' % e)
            if q: a = unreal.Vector(q[0], q[1], a.z)
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(a.x, a.y, a.z + up), unreal.Vector(a.x, a.y, a.z - 3000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True)
        if h:
            z = h.to_tuple()[5].z + EYE; k = 1.0 if S['n'] <= 2 else min(1.0, dt * 11.0)
            p.set_actor_location(unreal.Vector(a.x, a.y, a.z + (z - a.z) * k), False, False); S['last'] = (a.x, a.y, z)
        S['n'] += 1
    except Exception as e:
        import time; t = time.time(); S['bad'] = [q for q in S.get('bad', []) if t - q < 5.0] + [t]          # one bad frame does not end the walk
        if len(S['bad']) in (1, 60): unreal.log_warning('walk, fault %d: %r' % (len(S['bad']), e))
        if len(S['bad']) >= 60: S['bad'] = []; unreal.log_warning('walk stopped'); off()
def on():
    if S['h'] is None:
        S['who'] = None          # everything looks round anew
        for X in (SKY, RAIN):
            if X: X.S['a'] = None
        S['h'] = unreal.register_slate_post_tick_callback(_tick)
    print('walking is on: press Play')
def off():
    if S['h'] is not None:
        unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
    print('walking is off')
