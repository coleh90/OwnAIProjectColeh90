"""St Joseph's Catholic Church, Stanley Walk, in map v4.3 (27 December 2026): takes the town's plain block out and stands the real shape.   Claude, for Project Bracknell"""
import unreal, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr, w9_blocks as bl
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; H = T3 + '/St_Joseph_20261227'; M2 = T3 + '/Medical_centre_20261226/MI_T43_'; load = unreal.load_asset
PAINT = dict(j_brick=T4 + 'br_brown', glass=H19 + 'sd_glass', frame=H19 + 'sd_frame_white', white=RF + 'Paint_white', dash=T4 + 'cl_dash', flat=H10 + 'rf_flat', dark=H19 + 'sd_frame_dark', step=T4 + 'st_concrete', roof=T4 + 'rt_brown', soffit=H10 + 'fascia', gutter=H10 + 'gutter', ridge=T4 + 'rt_brown', screen=T4 + 'sw_buffconc', steel=H19 + 'sd_frame_silver', stone=T4 + 'LM_LX_r2_buffstone', marble=RF + 'Paint_white')
def data(): return json.load(open(HERE + r'\joseph.json'))
def go(tag='q1'):
    J = data(); no = [k for k, p in PAINT.items() if load(p) is None]; print('no paint for', no)
    if no: return
    old = {a.get_actor_label(): a for a in w9.ea().get_all_level_actors() if a.get_actor_label() == 'T4_St_Joseph'}; D = J['parts']; sm, o, K = w1.mesh(H, 'SM_St_Joseph', {k: v['t'] for k, v in D.items()}, {k: v['uv'] for k, v in D.items()}, both=True, collide=True); w1.stand(sm, o, K, {k: load(PAINT[k]) for k in K}, 'T4_St_Joseph', 'Town v4/Buildings put right', True, True, old)
    cr.apply(J['gone'], tag); W_ = unreal.WorldPartitionBlueprintLibrary; g = [d.guid for d in W_.get_actor_descs() if ' kit ' in str(d.label) and str(d.label).split(' ')[-1] == 'E487000_N169000']; W_.load_actors(g); print('kit volumes', len(g))
def pieces():
    keep = bl.data; bl.data = data
    try: bl.pieces(['joseph'])
    finally: bl.data = keep
