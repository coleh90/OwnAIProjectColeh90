"""Pictures out of the running game, one after another (time of day, weather, place).   Claude, 25 December 2026, for Project Bracknell.   Used for checking only; saves nothing in the project.
import game_look as g; g.go([('pye_dusk', 0, 4, None)], 'd1')          name, place (number in walk_r5.SPOTS, or a tuple x, y, z, yaw, pitch, or None), entry of sky_r1.TIMES or None, weather or None"""
import os, unreal, walk_r5 as W
OUT = r'C:\Town\Saved\Claude_2026-12-24\shots'
S = dict(h=None, q=[], n=0, tag='', wait=0, done=[], st=0, size=(1280, 720))
def go(q, tag, wait=2.6, size=(1280, 720)):
    S.update(q=list(q), tag=tag, wait=wait, done=[], st=0, n=0.0, size=size)
    if S['h'] is None: S['h'] = unreal.register_slate_post_tick_callback(_t)
def stop():
    if S['h'] is not None: unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
def _t(dt):
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w or not S['q']: stop(); return
        name, spot, t, wx = S['q'][0][:4]; pc = unreal.GameplayStatics.get_player_controller(w, 0); p = pc.get_controlled_pawn(); S['n'] += dt
        if S['st'] == 0:
            if spot is not None: s = W.SPOTS[spot] if isinstance(spot, int) else W.MORE[-1 - spot[0]] if len(spot) == 1 else ('there',) + tuple(spot); W.jump(pc, p, s)
            if t is not None: W.SKY.go(t, True)
            if wx: W.RAIN.go(wx)
            if len(S['q'][0]) > 4: S['q'][0][4](w)          # something of your own first
            S['st'] = 1; S['n'] = 0.0
        elif S['st'] == 1 and S['n'] > S['wait'] + (4.2 if wx else 0.0):
            f = os.path.join(OUT, '%s_%s.png' % (S['tag'], name)); unreal.AutomationLibrary.take_high_res_screenshot(S['size'][0], S['size'][1], f); S['st'] = 2; S['n'] = 0.0; S['f'] = f
        elif S['st'] == 2 and (os.path.exists(S['f']) or S['n'] > 8.0) and S['n'] > .9: S['done'].append((name, os.path.exists(S['f']))); S['q'].pop(0); S['st'] = 0
    except Exception as e: unreal.log_warning('game_look: %r' % e); stop()


# ---------------------------------------------------------------- trying the car without a hand on the keys
HANDS = set()
class _Pc:
    """the player's controller with keys that a script holds down"""
    def __init__(s, pc): s.__dict__['pc'] = pc
    def is_input_key_down(s, k): return str(k.get_editor_property('key_name')) in HANDS or s.pc.is_input_key_down(k)
    def __getattr__(s, n): return getattr(s.pc, n)
def hands_on():
    """W.CAR then sees the keys in HANDS as pressed; hands_off() ends it"""
    if not hasattr(W.CAR, '_own_tick'): W.CAR._own_tick = W.CAR.tick
    W.CAR.tick = lambda w, pc, p, dt: W.CAR._own_tick(w, _Pc(pc), p, dt)
def hands_off():
    HANDS.clear()
    if hasattr(W.CAR, '_own_tick'): W.CAR.tick = W.CAR._own_tick
R_ = dict(h=None, q=[], n=0.0, log=[])
def run(steps):
    """[(seconds, {'W'}, picture name or None), ...]: holds the keys for so long, then takes the picture and notes where the car is"""
    R_.update(q=list(steps), n=0.0, log=[]); hands_on(); HANDS.clear(); HANDS.update(R_['q'][0][1]) if R_['q'] else None
    if R_['h'] is None: R_['h'] = unreal.register_slate_post_tick_callback(_r)
def _r(dt):
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w or not R_['q']: unreal.unregister_slate_post_tick_callback(R_['h']); R_['h'] = None; hands_off(); return
        R_['n'] += dt; s, k, pic = R_['q'][0]
        if R_['n'] < s: return
        c = W.CAR.S['car']; R_['log'].append((sorted(k), None if c is None else dict(kind=c['kind'], x=round(c['x']), y=round(c['y']), z=round(c['z']), yaw=round(c['yaw'], 1), mph=round(c['v'] * 2.237, 1))))
        if pic: unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, os.path.join(OUT, pic + '.png'))
        R_['q'].pop(0); R_['n'] = 0.0; HANDS.clear(); HANDS.update(R_['q'][0][1]) if R_['q'] else None
    except Exception as e: unreal.log_warning('run: %r' % e); unreal.unregister_slate_post_tick_callback(R_['h']); R_['h'] = None; hands_off()
def beside_a_car(kind='hatch', far=60000.0):
    """puts the player beside the nearest parked car of this kind"""
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(); pc = unreal.GameplayStatics.get_player_controller(w, 0); p = pc.get_controlled_pawn(); a = p.get_actor_location(); best = None
    for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PCGVolume):
        for c in v.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property('static_mesh'); n = m.get_name() if m else ''
            if not n.startswith('SM_Car_%s' % kind) or n.endswith('_glass'): continue
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True)
                if t is None: continue
                q = t.translation; d = (q.x - a.x) ** 2 + (q.y - a.y) ** 2
                if best is None or d < best[0]: best = (d, q, W.CAR.yaw_of(t.rotation), n)
    if best is None: print('no', kind); return None
    import math
    q, y = best[1], best[2]; b = math.radians(y + 90.0); W.jump(pc, p, ('beside a car', q.x + math.cos(b) * 150.0, q.y + math.sin(b) * 150.0, q.z + 165.0, y - 90.0, -12.0)); print(best[3], '%.0f m away' % (best[0] ** .5 / 100), q, 'yaw %.0f' % y); return best
