"""Giant redwoods and the brickworks chimney in map v4.3 (27 December 2026).   Claude, for Project Bracknell"""
import unreal, json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; ea = w9.ea; load = unreal.load_asset
def J(): return json.load(open(HERE + r'\more.json'))
def redwoods():
    R = J()['redwoods']; n = {}; sm = load(T3 + '/Trees_20261227/SM_Tree_Wellingtonia_v4_a')
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not (' trees E' in l or ' kit E' in l): continue
        o, e = a.get_actor_bounds(False); N = [r for r in R if abs(r[0] - o.x) < e.x + 600 and abs(r[1] - o.y) < e.y + 600]
        if not N: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m or not m.get_name().startswith(('SM_Tree', 'SM_Garden_Conifer', 'SM_Garden_Shrub', 'SM_Forest_W_H')): continue
            tr = m.get_name().startswith('SM_Tree'); D = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True).translation
                if any((t.x - r[0]) ** 2 + (t.y - r[1]) ** 2 < (430 if tr else 260) ** 2 for r in N): D.append(i)
            if D: a.modify(); c.modify(); c.remove_instances(D); k = m.get_name()[3:20]; n[k] = n.get(k, 0) + len(D)
    print('made room', n); w9.volume('T4 giant redwoods', 'Town v4/Trees', T3 + '/Trees_20261227', {sm: R}, 0) if 'mesh' in (w9.volume.__doc__ or '') else None
def chimney():
    C = J()['chimney']; D = C['parts']; z = w9.ground([a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)])(*C['at']); old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Chimney_')}; P = dict(dark=H19 + 'sd_dark', timber=RF + 'Timber_dark_stain', panel=RF + 'Paint_white')
    mv = lambda T: [[[x + C['at'][0], y + C['at'][1], q + z] for x, y, q in t] for t in T]; sm, o, K = w1.mesh(T3 + '/Openings_20261227', 'SM_Chimney_brickworks', {k: mv(v['t']) for k, v in D.items()}, {k: v['uv'] for k, v in D.items()}, both=True, collide=True); M = {k: load(P[k]) if k in P else load(T4 + k) for k in K}; w1.stand(sm, o, K, M, 'T4_Chimney_brickworks', 'Town v4/Buildings put right', True, True, old); print('chimney at', [round(v) for v in C['at']], round(z), [k for k in K if M[k] is None])
