"""Thatched roofs in map v4.3 (27 December 2026).   Claude, for Project Bracknell"""
import unreal, json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr
T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Thatch_20261227'; T4, H19, H10 = w5.T4, w5.H19, w5.H10; ea = w9.ea; load = unreal.load_asset
def dump():
    D = json.load(open(HERE + r'\thatch_where.json')); want = {}
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if isinstance(a, unreal.StaticMeshActor) and '_SM_Houses_' in l:
            o, e = a.get_actor_bounds(False); B = [(min(x for x, y in p) - 120, min(y for x, y in p) - 120, max(x for x, y in p) + 120, max(y for x, y in p) + 120) for P in D.values() for p in P]; B = [b for b in B if o.x - e.x < b[2] and o.x + e.x > b[0] and o.y - e.y < b[3] and o.y + e.y > b[1]]
            if B: want[l] = B
    cr.dump(want, HERE + r'\thatch_near.json')
def cut(tag='t1'): F = json.load(open(HERE + r'\thatch_cut.json')); cr.apply(F, tag)
def stand():
    D = json.load(open(HERE + r'\thatch.json')); old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Thatch_')}
    for n, Q in D.items():
        sm, o, K = w1.mesh(H, 'SM_Thatch_' + n, {k: v['t'] for k, v in Q.items()}, {k: v['uv'] for k, v in Q.items()}, both=True, collide=True); M = {k: load(H + '/MI_T43_' + k) for k in K}; w1.stand(sm, o, K, M, 'T4_Thatch_' + n, 'Town v4/Buildings put right', True, True, old); print(n, {k: len(v['t']) for k, v in Q.items()}, [k for k in K if M[k] is None])
