"""The junction of Coral Reef, David Lloyd and Nine Mile Ride as Street View shows it (the owner, 27 December 2026).   Map v4.3.   Claude, for Project Bracknell"""
import unreal, json, os, sys, math, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; P2 = T3 + '/Pitches_20261226/MI_T43_'; G2 = T3 + '/Garages_20261226/MI_T43_garage_'; SITE = 'SM_CoralReef_v300_Site_Car_park_part1'; ea = w9.ea
PAINT = dict(white=P2 + 'line_white', yellow=P2 + 'line_yellow', cobble=RF + 'Block_paving_buff', iron=P2 + 'board_dark', gate=P2 + 'fence_green', sign_white=RF + 'Paint_white', post=RF + 'Galvanised', grey=RF + 'Galvanised', red=G2 + 'red', sign_black=P2 + 'board_dark', timber=G2 + 'brown', stone=T4 + 'st_concrete')
def slots(label):
    """{slot name: the paint the actor wears there}"""
    a = cr.actors()[label]; c = a.static_mesh_component; sm = c.get_editor_property('static_mesh'); return {str(k.get_editor_property('material_slot_name')).split('.')[0]: c.get_material(i) for i, k in enumerate(sm.get_editor_property('static_materials'))}
def cut(tag='j5'):
    D = json.load(open(HERE + r'\cuts5.json')); L = cr.actors()
    for k in D:
        c = L[k].static_mesh_component; ov = list(c.get_editor_property('override_materials')); c.set_static_mesh(unreal.load_asset(D[k]['asset'].split('.')[0])); c.set_editor_property('override_materials', ov)
    cr.apply(D, tag); print('cut', {k[-24:]: len(v['gone']) for k, v in D.items()})
def lay():
    J = json.load(open(HERE + r'\junction5.json')); old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith(('T4_David_Lloyd_road', 'T4_Junction5'))}
    for l in [l for l in old if l.startswith('T4_David')]: ea().destroy_actor(old.pop(l)); print(l, 'gone')
    S = slots('T4_SM_Streets_E487750_N166250'); V = slots('T4_SM_Verges_E487750_N166250'); his = slots(SITE); H = T3 + '/Junction_20261227'; M = {**w5.GROUND}
    P = {'g_service': S.get('g_service'), 'g_kerb': S.get('g_kerb') or unreal.load_asset(M['g_kerb']), 'g_grass': V.get('g_grass') or unreal.load_asset(M['g_grass']), 'g_woodfloor': V.get('g_woodfloor') or unreal.load_asset(M['g_woodfloor'])}
    print({k: v and v.get_name() for k, v in P.items()})
    sm, o, K = w1.mesh(H, 'SM_Junction5_ground', J['ground']); w1.stand(sm, o, K, {k: P[k] for k in K}, 'T4_Junction5_ground', 'Town v4/Coral Reef', True, True, old)
    T = J['things']; G = {'lines': [k for k in T if k in ('white', 'yellow', 'iron')], 'things': [k for k in T if k not in ('white', 'yellow', 'iron') and not k.startswith('his_')], 'signs': [k for k in T if k.startswith('his_')]}
    for n, ks in G.items():
        sm, o, K = w1.mesh(H, 'SM_Junction5_' + n, {k: T[k]['t'] for k in ks}, {k: T[k]['uv'] for k in ks}, both=n != 'lines', collide=n != 'lines'); Q = {k: his.get(k[4:]) if k.startswith('his_') else unreal.load_asset(PAINT[k]) for k in K}; miss = [k for k in K if Q[k] is None]
        w1.stand(sm, o, K, Q, 'T4_Junction5_' + n, 'Town v4/Coral Reef', n != 'lines', n != 'lines', old); print(n, sum(len(T[k]['t']) for k in ks), 'faces', 'no paint for ' + str(miss) if miss else '')
def inside(P, x, y):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
        j = i
    return c
def found(names):
    """the meshes of these names, from the volumes that use them"""
    M = {}
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume):
            for c in a.get_components_by_class(w9.ISM):
                m = c.get_editor_property('static_mesh')
                if m and m.get_name() in names: M.setdefault(m.get_name(), m)
    import w9_put as wp; M.update(wp.by_path(set(names) - set(M))); return M
def plants(file='junction5_plants.json'):
    """trees and shrubs of the place: the old ones inside the outline go, those of the survey come back where they really stand, and undergrowth covers the banks"""
    J = json.load(open(HERE + '\\' + file)); Z = J['zone']; bx = (min(p[0] for p in Z), min(p[1] for p in Z), max(p[0] for p in Z), max(p[1] for p in Z)); out = {}
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or 'Grass' in l or ' lamps E' in l: continue
        o, e = a.get_actor_bounds(False)
        if o.x - e.x > bx[2] or o.x + e.x < bx[0] or o.y - e.y > bx[3] or o.y + e.y < bx[1]: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m or not m.get_name().startswith(('SM_Tree', 'SM_Garden_Shrub', 'SM_Forest', 'SM_Car_')): continue
            R = [i for i in range(c.get_instance_count()) for t in (c.get_instance_transform(i, True).translation,) if bx[0] < t.x < bx[2] and bx[1] < t.y < bx[3] and inside(Z, t.x, t.y)]
            if R: a.modify(); c.modify(); c.remove_instances(R); k = l.split(' E')[0] + ' ' + m.get_name()[3:14]; out[k] = out.get(k, 0) + len(R)
    print('taken out', out); M = found(set(J['trees']) | set(J['under'])); miss = [n for n in list(J['trees']) + list(J['under']) if n not in M]; print('no mesh', miss)
    for lab in ('T4 junction trees', 'T4 junction undergrowth'):
        for a in [a for a in ea().get_all_level_actors() if a.get_actor_label() == lab]: ea().destroy_actor(a)
    w9.volume('T4 junction trees', 'Town v4/Coral Reef', T3 + '/Junction_20261227', {M[n]: r for n, r in J['trees'].items() if n in M}, 0, 6.0)
    w9.volume('T4 junction undergrowth', 'Town v4/Coral Reef', T3 + '/Junction_20261227', {M[n]: r for n, r in J['under'].items() if n in M}, 16000, 3.0)
