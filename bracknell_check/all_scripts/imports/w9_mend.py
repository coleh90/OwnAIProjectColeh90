"""Small gaps closed: the paving by The Bull and the open steps at the Crown Wood stop (map v4.3, 27 December 2026).   Claude, for Project Bracknell"""
import unreal, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4 = w5.T4; H = T3 + '/Mends_20261227'; load = unreal.load_asset; J = lambda n: json.load(open(HERE + '\\' + n))
def wears(label, slot):
    """the paint an actor wears on a slot now"""
    for a in w9.ea().get_all_level_actors():
        if a.get_actor_label() == label:
            c = a.static_mesh_component; i = c.get_material_index(slot); return c.get_material(i) if i >= 0 else None
def go():
    old = {a.get_actor_label(): a for a in w9.ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Mend_')}
    pave = wears('T4_Place_lexicon_The_Lexicon_Lexicon_streets_and_squares_pale_paving', 'M_LM_LX_lx_pave'); print('paving there', pave.get_path_name() if pave else None); D = J('bull_patch.json')
    if pave: sm, o, K = w1.mesh(H, 'SM_Mend_Bull', dict(pave=D['pave']), None, both=False, collide=True); w1.stand(sm, o, K, dict(pave=pave), 'T4_Mend_Bull', 'Town v4/Mended', True, False, old)
    D = J('stop_patch.json'); P = dict(pave=wears('T4_SM_Streets_E488000_N167000', 'g_pavement'), hard=load(T4 + 'st_concrete'), grass=load(T4 + 'tr_earth')); print({k: v.get_name() if v else None for k, v in P.items()}); L = {k: D[k] for k in ('pave', 'hard', 'grass') if D[k]}
    sm, o, K = w1.mesh(H, 'SM_Mend_Crown_Wood_stop', L, {k: D['uv'][k] for k in L}, both=True, collide=False); w1.stand(sm, o, K, P, 'T4_Mend_Crown_Wood_stop', 'Town v4/Mended', False, False, old); print('mended', {k: len(v) for k, v in L.items()})
