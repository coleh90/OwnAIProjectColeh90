"""The old inn at 79 High Street in map v4.3 (27 December 2026): takes the plain white block out of the Lexicon's details and stands the new building.   Claude, for Project Bracknell"""
import unreal, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; H = T3 + '/Smokehouse_20261227'; M2 = T3 + '/Medical_centre_20261226/MI_T43_'; load = unreal.load_asset
PAINT = dict(smoke_blue=H + '/MI_T43_smoke_blue', glass=H19 + 'sd_glass', frame=H19 + 'sd_frame_white', dark=H19 + 'sd_frame_dark', step=T4 + 'st_concrete', rt_old=T4 + 'rt_redbrown', gutter=H10 + 'gutter', ridge=T4 + 'rt_redbrown', soffit=H10 + 'fascia', br_old=T4 + 'br_redbrown', pot=T4 + 'rt_clay', lead=M2 + 'clad_grey', mould=H19 + 'sd_frame_dark', slate=T4 + 'rt_flatgrey', ridge_l=M2 + 'clad_grey', boards=T4 + 'cl_board_brown', flat=H10 + 'rf_flat', yard=T4 + 'st_concrete')
def ready(): print('no paint for', [k for k, p in PAINT.items() if load(p) is None])
def cut(tag='m1'): cr.apply(json.load(open(HERE + r'\smoke_cut.json')), tag)
def stand(name='SM_Old_inn'):
    D = json.load(open(HERE + r'\smoke.json'))['parts']; old = {a.get_actor_label(): a for a in w9.ea().get_all_level_actors() if a.get_actor_label() == 'T4_Old_inn_High_Street'}
    sm, o, K = w1.mesh(H, name, {k: v['t'] for k, v in D.items()}, {k: v['uv'] for k, v in D.items()}, both=True, collide=True); M = {k: load(PAINT[k]) for k in K}
    if None in M.values(): print('NO PAINT', [k for k in M if M[k] is None]); return
    w1.stand(sm, o, K, M, 'T4_Old_inn_High_Street', 'Town v4/Buildings put right', True, True, old); print('stands', sum(len(v['t']) for v in D.values()), 'faces', len(K), 'paints')
