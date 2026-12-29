"""Ground, garden wall, pergola and tables round the old inn on the High Street (map v4.3, 27 December 2026).   Claude, for Project Bracknell"""
import unreal, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; H = T3 + '/Smokehouse_20261227'; load = unreal.load_asset
PAINT = dict(tarmac=T3 + '/Ground/MI/MI_T43_g_footpath_E486_N169_r2', gravel=T4 + 'g_pg_gravelb', g_brick=T4 + 'br_redbrown', g_dark=H + '/MI_T43_black', g_timber=H10 + 'cl_timber_brown', g_patio=T4 + 'g_patio', g_edge=T4 + 'st_concrete')
def go(tag='m2'):
    J = json.load(open(HERE + r'\inn_ground.json')); old = {a.get_actor_label(): a for a in w9.ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Old_inn_g')}; P = {k: load(v) for k, v in PAINT.items()}; print('no paint for', [k for k in P if P[k] is None])
    if None in P.values(): return
    sm, o, K = w1.mesh(H, 'SM_Old_inn_ground', J['parts'], None, both=False, collide=True); w1.stand(sm, o, K, P, 'T4_Old_inn_ground', 'Town v4/Buildings put right', True, False, old)
    D = J['stand']; sm, o, K = w1.mesh(H, 'SM_Old_inn_garden', {k: v['t'] for k, v in D.items()}, {k: v['uv'] for k, v in D.items()}, both=True, collide=True); w1.stand(sm, o, K, P, 'T4_Old_inn_garden', 'Town v4/Buildings put right', True, True, old); cr.apply(J['cut'], tag)
def black():
    m = load(H + '/MI_T43_black'); n = 0
    for a in w9.ea().get_all_level_actors():
        if a.get_actor_label() == 'T4_Old_inn_High_Street':
            c = a.static_mesh_component
            for i in range(c.get_num_materials()):
                k = c.get_material(i)
                if k and k.get_name() == 'MI_House_sd_frame_dark': c.set_material(i, m); n += 1
    print('black', n)
