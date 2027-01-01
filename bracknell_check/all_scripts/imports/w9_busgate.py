"""The bus link, footways, island, lines, signs and planting between Bracknell bus station and The Ring (the owner, 26 December 2026: "the road design between the bus station and the high street car park is off").   Map v4.3.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
Order (open editor, no game running):  near() -> stage near_a_busgate.json, run things_bg.py with it in the cloud, commit busgate.json and busgate_cut.json -> cut()  lay()  take() -> later job: plants()  look() -> w9_busgate_grass (windowless), '_w11' first in grass_r1.py -> save -> pictures."""
import unreal, json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr, w9_near as nr, w9_junction as j5
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; P2 = T3 + '/Pitches_20261226/MI_T43_'; PR = T3 + '/Parades_20261227/MI_T43_pr_'; LP = T3 + '/Lamps_20261227/MI_T43_lp_'; H = T3 + '/Bus_link_20261227'; SQ = 'E486750_N169000'; ea = w9.ea; load = unreal.load_asset
PAINT = dict(white=P2 + 'line_white', yellow=P2 + 'line_yellow', brick=T4 + 'br_redbrown', coping=T4 + 'br_darkred', post=RF + 'Galvanised', sign_white=RF + 'Paint_white', sign_blue=PR + 'navy', sign_red=PR + 'red', black=PR + 'black', amber=PR + 'orange', lens_green=PR + 'green', lens_amber=PR + 'orange', lens_red=PR + 'red', sign_yellow=P2 + 'line_yellow', timber=T4 + 'k_fence', slab=T4 + 'g_pavement', earth=T4 + 'tr_earth', bark=T4 + 'tr_earth', tact_buff=RF + 'Block_paving_buff', tact_red=T4 + 'br_redbrown')
def data(): return json.load(open(HERE + r'\busgate.json'))
def near(): nr.near({'busgate': (-109800, -116500, -103200, -106900)}, 'a', skip=('Sky', 'Landscape', 'Cloud', 'BRK', 'T4_Site_', 'T4_Bus_link', 'Houses', 'Princess', 'Lexicon'))
def check():
    J = data(); S = j5.slots('T4_SM_Streets_' + SQ); V = j5.slots('T4_SM_Verges_' + SQ); print('paints missing:', [k for k in list(J['things']) + list(J['ground']) if k in PAINT and load(PAINT[k]) is None], '| ground paints', {k: bool(S.get(k) or V.get(k) or w5.GROUND.get(k)) for k in J['ground'] if k not in PAINT})
def cut(tag='bg1'):
    D = json.load(open(HERE + r'\busgate_cut.json')); cr.apply(D, tag); print('cut', {k[-28:]: len(v['gone']) for k, v in D.items()})
def lay():
    J = data(); old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Bus_link')}; S = j5.slots('T4_SM_Streets_' + SQ); V = j5.slots('T4_SM_Verges_' + SQ); g = lambda k: load(PAINT[k]) if k in PAINT else S.get(k) or V.get(k) or load(w5.GROUND[k])
    sm, o, K = w1.mesh(H, 'SM_Bus_link_ground', J['ground']); w1.stand(sm, o, K, {k: g(k) for k in K}, 'T4_Bus_link_ground', 'Town v4/Bus link', True, True, old); print('ground', {k: g(k).get_name() for k in K})
    T = J['things']; line = j5.slots('T4_SM_Paint_' + SQ).get('g_line') or load(w5.GROUND['g_line'])
    for n, ks in dict(lines=[k for k in ('white', 'yellow') if k in T], things=[k for k in T if k not in ('white', 'yellow')]).items():
        sm, o, K = w1.mesh(H, 'SM_Bus_link_' + n, {k: T[k]['t'] for k in ks}, {k: T[k]['uv'] for k in ks}, both=n == 'things', collide=n == 'things'); w1.stand(sm, o, K, {k: line if k == 'white' and line else load(PAINT[k]) for k in K}, 'T4_Bus_link_' + n, 'Town v4/Bus link', n == 'things', n == 'things', old)
    print('things', {k: len(T[k]['t']) for k in T})
def take():
    """old street furniture, parked cars and plants out of the new road and footways"""
    J = data()['take']; Z = J['zone']; Z = [Z] if not isinstance(Z[0][0], list) else Z; W_ = unreal.WorldPartitionBlueprintLibrary; W_.load_actors([d.guid for d in W_.get_actor_descs() if ' kit ' in str(d.label) and str(d.label).split(' ')[-1] in (SQ, 'E486750_N168750')]); out = {}; bx = (-108800, -115300, -103300, -106400)
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or ' lamps ' in l or ' stops ' in l or 'Grass' in l: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m or c.get_instance_count() > 60000: continue
            n = m.get_name(); post = n.startswith(('SM_Street_Belisha', 'SM_Street_Signal_Button')); R = []
            for i in range(c.get_instance_count()):
                q = c.get_instance_transform(i, True).translation
                if not (bx[0] < q.x < bx[2] and bx[1] < q.y < bx[3]): continue
                if post or any(j5.inside(p, q.x, q.y) for p in Z): R.append(i)
            if R: a.modify(); c.modify(); c.remove_instances(R); out[n] = out.get(n, 0) + len(R)
    print('taken out', out)
def plants():
    J = data()['plants']; M = j5.found(set(J)); print('no mesh:', [k for k in J if k not in M])
    for a in [a for a in ea().get_all_level_actors() if a.get_actor_label() == 'T4 bus link plants']: ea().destroy_actor(a)
    import w9_edges as ed; old = ed.rule, ed.FOLD, ed.H, ed.PUT; ed.rule = lambda n: (16000, True); ed.FOLD = 'Town v4/Bus link'; ed.H = H; ed.PUT = os.path.join(HERE, 'busgate_put.json')
    try: ed.volume('T4 bus link plants', {k: (M[k], [[q[0], q[1], q[2], q[3], q[4], q[5]] for q in r]) for k, r in J.items() if k in M})
    finally: ed.rule, ed.FOLD, ed.H, ed.PUT = old
def look(): print([(a.get_actor_label(), a.static_mesh_component.get_editor_property('static_mesh').get_name()) for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Bus_link')])
