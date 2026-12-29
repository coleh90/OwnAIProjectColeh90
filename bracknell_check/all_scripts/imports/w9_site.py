"""Stands ready-made places (site_<name>.json: buildings with their paints, outlines to clear) in map v4.3 and takes the town's plain blocks out.   27 December 2026.   Claude, for Project Bracknell
Order: near(names) -> stage near_a_*.json, run old.py in the cloud, commit site_*.json -> go(name, tag) -> pieces(name) in a later job -> damp_r1.save()"""
import unreal, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr, w9_blocks as bl
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; H = T3 + '/Parades_20261227'; PR = H + '/MI_T43_pr_'; load = unreal.load_asset
PAINT = dict(s_brick=T4 + 'br_pinkbuff', s_pillar=T4 + 'br_tan', s_roof=T4 + 'rt_brown', ridge=T4 + 'rt_brown', s_dark=PR + 'darkbrown', gutter=H10 + 'gutter', soffit=H10 + 'fascia', frame=PR + 'darkbrown', glass=H19 + 'sd_glass', sill=T4 + 'st_concrete', lead=PR + 'lead', s_pave=T4 + 'st_concrete', kerb=T4 + 'st_concrete',
             b_navy=PR + 'navy', f_navy=PR + 'navy', b_white=RF + 'Paint_white', f_white=H19 + 'sd_frame_white', b_grey=PR + 'slate', f_grey=PR + 'slate', b_red=PR + 'red', f_red=PR + 'red', steel=H19 + 'sd_frame_silver', post_red=PR + 'postred', p_brick=T4 + 'br_redbrown', p_roof=T4 + 'rt_brown', p_dark=PR + 'black', p_green=PR + 'canopy', p_timber=PR + 'bench', fence=T4 + 'k_fence', pot=T4 + 'rt_red', p_board=PR + 'cream', n_brick=T4 + 'br_redbrown', n_band=T4 + 'br_darkred', flat=H10 + 'rf_flat',
             c_brick=T4 + 'br_redbrown', c_roof=T4 + 'rt_brown', c_ridge=T4 + 'rt_brown', c_dark=PR + 'darkbrown', b_dark=PR + 'slate', b_pink=PR + 'pink', b_plum=PR + 'plum', b_green=PR + 'green', p_cream=PR + 'cream', p_red=PR + 'red', p_pale=PR + 'pale', p_orange=PR + 'orange', shutter=T3 + '/Garages_20261226/MI_T43_garage_shutter', panel_grey=PR + 'grey', clad=PR + 'clad', c_red=PR + 'doorred', slab=T4 + 'g_pavement', metal=PR + 'metal', canopy=PR + 'canopygrey', w_clad=PR + 'offwhite', w_flat=PR + 'pale', y_brick=T4 + 'br_yellowbrown', stone=PR + 'stone', stone_warm=T4 + 'LM_LX_r2_buffstone', t_brick=T4 + 'br_redbrown', c_tile='/Game/Bracknell_v3/Town_v4_3/Smokehouse_20261227/MI_T43_tiles_old', louvre=H19 + 'sd_frame_dark', h_lower=PR + 'greige', h_upper=RF + 'Paint_white', h_tile=T4 + 'rt_brown', hang=T4 + 'rt_redbrown', o_brick=T4 + 'br_buffbrown', b_boards=PR + 'boards', wood_dark=PR + 'boards_dark', b_clad=PR + 'churchboard', b_clad2=PR + 'churchboard_joint', g_brick=T4 + 'br_buffbrown', m_brick=T4 + 'br_redbrown', lint=T4 + 'br_darkred', gold=PR + 'gold', slate=T4 + 'rt_greybrown', canopy_w=PR + 'offwhite', p_lime=PR + 'lime', wood=PR + 'bench', bench_top=PR + 'benchtop', soil=T4 + 'tr_earth', blk=PR + 'black',
             lo_brick=T4 + 'br_orange', y_band=H19 + 'sd_yellow', bh_brick=T4 + 'br_red', old_board=PR + 'oldboard',
             cw_row=T4 + 'br_yellowbrown', cw_red=T4 + 'br_red', gw_brick=T4 + 'br_tan', soffit_d=PR + 'boards', roof_dg=T4 + 'rt_dkgrey', door_blue=H19 + 'sd_door_blue', me_brick=T4 + 'br_red', grey_board=H10 + 'cl_board_grey', mi_brick=T4 + 'br_orange', flue_dark=PR + 'grey',
             ct_buff=T4 + 'br_buff', ct_black=H10 + 'cl_board_black', ct_redbrown=T4 + 'br_redbrown', ct_yellowbuff=T4 + 'br_yellowbuff', ct_red=T4 + 'br_red', ct_white=T4 + 'cl_board', ct_render=T4 + 'cl_render',
             fin=PR + 'finblue', glass_b=PR + 'blueglass', stone_p=PR + 'palestone', redroad=PR + 'redroad', redpatch=PR + 'redpatch', yd_grass=T4 + 'g_grass', yline=T3 + '/Pitches_20261226/MI_T43_line_yellow', busway=T4 + 'g_drive_conc')
def data(s): return json.load(open(HERE + r'\site_%s.json' % s))
def check(names):
    need = sorted({k for s in names for n, d in data(s).items() if n[0] != '_' for k in d['parts']}); print('not in the list', [k for k in need if k not in PAINT], 'no paint', [(k, PAINT[k]) for k in need if k in PAINT and load(PAINT[k]) is None])
def go(s, tag):
    J = data(s); old = {a.get_actor_label(): a for a in w9.ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Site_')}
    for n, d in J.items():
        if n[0] == '_': continue
        D = d['parts']; miss = [k for k in D if load(PAINT[k]) is None]
        if miss: print(n, 'no paint', miss); return
        sm, o, K = w1.mesh(H, 'SM_' + n, {k: v['t'] for k, v in D.items()}, {k: v['uv'] for k, v in D.items()}, both=True, collide=True); w1.stand(sm, o, K, {k: load(PAINT[k]) for k in K}, 'T4_Site_' + n, 'Town v4/Buildings put right', True, True, old)
    if J.get('_gone'): cr.apply(J['_gone'], tag)
    xs = [p[0] for n, d in J.items() if n[0] != '_' for q in d['clear'] for p in q]; ys = [p[1] for n, d in J.items() if n[0] != '_' for q in d['clear'] for p in q]; want = {'E%d_N%d' % (e, m) for e in range(int((488000 + min(xs) / 100) // 250) * 250, int(488000 + max(xs) / 100) + 1, 250) for m in range(int((168000 - max(ys) / 100) // 250) * 250, int(168000 - min(ys) / 100) + 1, 250)}
    W_ = unreal.WorldPartitionBlueprintLibrary; g = [a.guid for a in W_.get_actor_descs() if ' kit ' in str(a.label) and str(a.label).split(' ')[-1] in want]; W_.load_actors(g); print(s, 'squares', sorted(want), 'kit volumes', len(g))
def pieces(s):
    J = data(s); keep = bl.data; bl.data = lambda: dict(cut=[[s, p] for n, d in J.items() if n[0] != '_' for p in d['clear']] + [[s, p] for p in J.get('_sweep') or []])
    try: bl.pieces([s])
    finally: bl.data = keep
