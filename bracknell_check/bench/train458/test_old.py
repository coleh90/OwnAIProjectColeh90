"""Rehearsal of out/scripts/trains_old_r1.py on the strict stand-in of ../ride_inside (this is not Unreal).    python3 -I test_old.py"""
import os, sys, time, types, json, shutil
B = '/home/claude/bracknell/'; H = B + 'next/trains_old/'; RI = B + 'next/ride_inside/'; T = H + 'work/pc/Project Bracknell/Data/Incoming/Claude_2026-12-24/'; shutil.rmtree(H + 'work/pc', ignore_errors=True); os.makedirs(T + 'ride_inside/common/textures'); os.makedirs(T + 'unreal_scripts')
for f in os.listdir(RI + 'out/ride_inside/common/textures'): os.symlink(RI + 'out/ride_inside/common/textures/' + f, T + 'ride_inside/common/textures/' + f)
for f in os.listdir(H + 'out/ride_inside/common/textures'): os.symlink(H + 'out/ride_inside/common/textures/' + f, T + 'ride_inside/common/textures/' + f)
shutil.copy2(H + 'out/ride_inside/common/materials.json', T + 'ride_inside/common/'); [os.symlink(H + 'out/ride_inside/' + s, T + 'ride_inside/' + s) for s in ('train458', 'train165b')]
for f in ('ride_inside_import_r1.py',): shutil.copy2(RI + 'out/scripts/' + f, T + 'unreal_scripts/')
for f in ('ride_r1.py', 'ride_r2.py'): shutil.copy2(B + 'integrate/r16/' + f, T + 'unreal_scripts/')
shutil.copy2(H + 'out/scripts/trains_old_r1.py', T + 'unreal_scripts/')
for k in ('458', '165'): os.makedirs(T + 'trains_old_%s/live' % k); [shutil.copy2(H + 'out/trains_old_%s/live/%s' % (k, f), T + 'trains_old_%s/live/' % k) for f in os.listdir(H + 'out/trains_old_%s/live' % k) if f in ('live_trains.json', 'h08.bin', 'h09.bin')]
os.environ.update(STANDIN_ROOT=H + 'work/pc/Project Bracknell', STANDIN_PLAY=''); sys.dont_write_bytecode = True; sys.path[:0] = [RI + 'standin', T + 'unreal_scripts', B + 'unreal_check/fixed_r10']; import unreal as U
U.LEVEL['path'] = '/Game/Maps/Bracknell_v4_0_Landscape2m'
def notes(what): N = list(U.NOTES); U.NOTES.clear(); print('--', what, '| notes:', sorted(set(N))[:10] or 'none')
import world_ride as G, ride_inside_import_r1 as R; S = [s for s in ('train458', 'train165b') if os.path.isfile(T + 'ride_inside/%s/parts.json' % s)]; [None for _ in R.bring(S)]; notes('bring'); [None for _ in R.put(S)]; notes('put')
for p, a in sorted(U.ASSETS.items()):
    if isinstance(a['obj'], U.StaticMesh): assert all(m._p['material_interface'] for m in a['obj']._p['static_materials']), p
print('meshes', sorted(p.split('/')[-1] for p, a in U.ASSETS.items() if isinstance(a['obj'], U.StaticMesh))); [a.update(dirty=False) for a in U.ASSETS.values()]; U.LEVEL['dirty'] = False
import trains_old_r1 as OLD; OLD.DRY_RUN = False
for k in OLD.LINES:
    OLD.line(k); M = OLD.meta(); lists = dict(made=[], missing=set()); U.EditorAssetLibrary.make_directory(OLD.DEST); need = {K['mesh'] for K in M['kinds'].values()} | {q['mesh'] for K in M['kinds'].values() for q in K['parts']}; print(k, 'needs', sorted(need), 'not found', sorted(n for n in need if not OLD.find(n)))
[a.update(dirty=False) for a in U.ASSETS.values()]; OLD.make_all('08'); notes('make_all 08'); [a.update(dirty=False) for a in U.ASSETS.values()]; OLD.put_all(); notes('put_all'); print([a.get_actor_label() for a in U.ACTORS if 'player' in a.get_actor_label()])
# ---- three names the stand-in does not know; walk_r7.clock() uses them in the running game of v4.3, so Unreal has them
class _Params(dict):
    def set_editor_property(s, k, v): assert k in ('time', 'position_type', 'update_method'), k; s[k] = v
    def get_editor_property(s, k): return s[k]
U.MovieSceneSequencePlaybackParams = _Params; U.MovieScenePositionType = types.SimpleNamespace(TIME=1); U.UpdatePositionMethod = types.SimpleNamespace(JUMP=1)
# ---- the switch with two make-believe players a line
class P:
    def __init__(s, n): s.n, s.t, s.on = n, 0., False
    def get_current_time(s):
        class E(dict):
            def get_editor_property(e, k): return e[k]
        return E(time=E(frame_number=E(value=int(s.t * 30))), rate=E(numerator=30, denominator=1))
    def set_playback_position(s, q): s.t = float(q.get_editor_property('time'))
    def play(s): s.on = True
    def stop(s): s.on = False
Q = {l: P(l) for L in OLD.LINES.values() for l in (L['today'], L['player'])}; OLD._players = lambda w: Q
for L in OLD.LINES.values(): Q[L['today']].on = True; Q[L['today']].t = 754.
print(OLD.toggle(None), {k: (v.on, v.t) for k, v in Q.items()}); assert all(Q[L['player']].on and abs(Q[L['player']].t - 754.) < .1 and not Q[L['today']].on for L in OLD.LINES.values()); print(OLD.toggle(None), {k: v.on for k, v in Q.items()}); assert all(Q[L['today']].on and not Q[L['player']].on for L in OLD.LINES.values())
OLD.toggle(None); [setattr(Q[L['today']], 'on', True) for L in OLD.LINES.values()]; OLD.after_clock(None, 8.25); print({k: (v.on, v.t) for k, v in Q.items()}); assert all(Q[L['player']].t == 900. and not Q[L['today']].on for L in OLD.LINES.values())
# ---- getting on
import ride_r1 as R1, ride_r2 as RR; OLD.patch_ride(RR.R1, RR)
for a in U.ACTORS: G.GAME.append(a)
w = G.world(); p = G.actor(U.Pawn, 'player', at=(-120000, -95000, 9000)); pc = G.actor(U.PlayerController, 'pc'); sky = types.ModuleType('sky_r1'); sky.S = dict(bias=.2, night=0., now=dict(h=40.)); sys.modules['sky_r1'] = sky
for s, mesh in (('train458', 'SM_Train458_M'), ('train165b', 'SM_Train165B_M')):
    path = '%s/%s/%s' % (R.HOME, s, mesh)
    if path not in U.ASSETS: print('no', path); continue
    bus = G.actor(U.StaticMeshActor, 'Train U0830 coach 3', U.ASSETS[path]['obj'], (-120000, -95300, 8900)); RR.reset(); RR.tick(w, pc, p, .016, True, False, True); on = RR.X['on']; assert on and on['K']['set'] == s, 'inside not put on'; c = bus.static_mesh_component; print(s, 'hidden slots', [str(q._p['material_slot_name']) for i, q in enumerate(c._mesh._p['static_materials']) if c.get_material(i).get_name() == 'M_Ride_None'], 'seats', RR.R1._seats())
    for f in range(40): RR.tick(w, pc, p, .033, False, f == 20, False)
    RR.tick(w, pc, p, .016, True, False, False); assert RR.S['bus'] is None; object.__setattr__(bus, '_loc', U.Vector(9e6, 9e6, 0))
notes('ride'); print('ALL RIGHT')
