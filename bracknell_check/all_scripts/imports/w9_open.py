"""Archways and paths opened through houses of map v4.3 (27 December 2026).   Claude, for Project Bracknell"""
import unreal, json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10 = w5.T4, w5.H19, w5.H10; ea = w9.ea; load = unreal.load_asset
P = dict(white=H19 + 'sd_trim_white', soffit=H10 + 'soffit')
def J(): return json.load(open(HERE + r'\openings.json'))
def corners(q, g=0.): return [((q['o'][0] + q['u'][0] * a + q['v'][0] * b) * 100, (q['o'][1] + q['u'][1] * a + q['v'][1] * b) * 100) for a, b in ((q['s0'] - g, -q['hw'] - g), (q['s1'] + g, -q['hw'] - g), (q['s1'] + g, q['hw'] + g), (q['s0'] - g, q['hw'] + g))]
def dump():
    D = J(); want = {}
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if isinstance(a, unreal.StaticMeshActor) and '_SM_Houses_' in l:
            o, e = a.get_actor_bounds(False); B = []
            for q in D['jobs']:
                c = corners(q, 2.6); b = (min(x for x, y in c), min(y for x, y in c), max(x for x, y in c), max(y for x, y in c))
                if o.x - e.x < b[2] and o.x + e.x > b[0] and o.y - e.y < b[3] and o.y + e.y > b[1]: B.append(b)
            if B: want[l] = B
    cr.dump(want, HERE + r'\open_near2.json')
def cut(tag='o1'): F = json.load(open(HERE + r'\open_cut.json')); cr.apply(F, tag)
def stand():
    D = J(); H = T3 + '/Openings_20261227'; old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Openings_')}
    for sq, Q in sorted(D['parts'].items()):
        sm, o, K = w1.mesh(H, 'SM_Openings_' + sq, {k: v['t'] for k, v in Q.items()}, {k: v['uv'] for k, v in Q.items()}, both=True, collide=True); M = {k: load(P[k]) if k in P else load(T4 + k) for k in K}; w1.stand(sm, o, K, M, 'T4_Openings_' + sq, 'Town v4/Flats over paths', True, True, old); None in M.values() and print(sq, 'no paint', [k for k in K if M[k] is None])
def clear():
    """windows, doors, pipes, fences, plants and cars that would hang or stand in an opening"""
    D = J(); n = {}
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not (' kit E' in l or ' trees E' in l): continue
        o, e = a.get_actor_bounds(False); N = [q for q in D['jobs'] if abs(q['o'][0] * 100 - o.x) < e.x + 1500 and abs(q['o'][1] * 100 - o.y) < e.y + 1500]
        if not N: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m: continue
            nm = m.get_name(); house = nm.startswith(('SM_House', 'SM_Shed')); R = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True).translation
                for q in N:
                    x, y = t.x / 100 - q['o'][0], t.y / 100 - q['o'][1]; s, b = x * q['u'][0] + y * q['u'][1], x * q['v'][0] + y * q['v'][1]
                    if (house and q['b0'] - .5 < s < q['b1'] + .5 and abs(b) < q['hw'] + .3 and t.z / 100 < q['ztop'] - .1) or (not house and q['b0'] - 2.2 < s < q['b1'] + 2.2 and abs(b) < q['hw'] - .1 and 'Iron' not in nm and 'Drain' not in nm): R.append(i); break
            if R: a.modify(); c.modify(); c.remove_instances(R); k = nm[3:16]; n[k] = n.get(k, 0) + len(R)
    print('taken out', n)
