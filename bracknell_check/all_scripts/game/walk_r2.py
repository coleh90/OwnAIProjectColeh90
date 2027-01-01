"""Walk through a test level at eye height.   Claude, 25 December 2026, for Project Bracknell.
In Unreal: open a test level, then in the Output Log's Python line (or let Claude do it):   import walk_r2; walk_r2.on()
Press Play (Alt+P).  W A S D to walk, mouse to look, hold Left Shift to go faster, Esc to stop.  walk_r2.off() puts Play back to flying.
Nothing is saved or changed in the project: while the game runs this keeps the player 1.65 m above whatever is underfoot, indoors too (r2: slim enough for doors, and low beams are not taken for the floor)."""
import unreal
EYE, WALK, RUN, SLIM = 165.0, 170.0, 620.0, 16.0
S = dict(h=None, who=None, n=0, last=None)
def _tick(dt):
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w:
            S['who'] = None; return
        pc = unreal.GameplayStatics.get_player_controller(w, 0); p = pc.get_controlled_pawn() if pc else None
        if not p:
            return
        mv = p.get_component_by_class(unreal.FloatingPawnMovement)
        if S['who'] != p.get_name():
            S['who'] = p.get_name(); S['n'] = 0
            sp = p.get_component_by_class(unreal.SphereComponent)
            if sp:
                sp.set_sphere_radius(SLIM, True)
            if mv:
                mv.set_editor_property('acceleration', 1400.0); mv.set_editor_property('deceleration', 2200.0)
        if mv:
            mv.set_editor_property('max_speed', RUN if pc.is_input_key_down(unreal.InputLibrary.key_from_name('LeftShift') if hasattr(unreal.InputLibrary, 'key_from_name') else _key('LeftShift')) else WALK)
        a = p.get_actor_location(); up = -25.0 if S['n'] > 2 else 30.0
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(a.x, a.y, a.z + up), unreal.Vector(a.x, a.y, a.z - 3000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True)
        if h:
            z = h.to_tuple()[5].z + EYE; k = 1.0 if S['n'] <= 2 else min(1.0, dt * 11.0)
            p.set_actor_location(unreal.Vector(a.x, a.y, a.z + (z - a.z) * k), False, False); S['last'] = (a.x, a.y, z)
        S['n'] += 1
    except Exception as e:
        unreal.log_warning('walk stopped: %r' % e); off()
def _key(n):
    k = unreal.Key(); k.set_editor_property('key_name', n); return k
def on():
    if S['h'] is None:
        S['h'] = unreal.register_slate_post_tick_callback(_tick)
    print('walking is on: press Play')
def off():
    if S['h'] is not None:
        unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
    print('walking is off')
