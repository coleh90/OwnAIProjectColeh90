"""Buildings put right on 27 December 2026 (map v4.3): takes the wrong ones out of the town's house meshes and stands the new ones.   Claude, for Project Bracknell"""
import unreal, json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr
T3 = '/Game/Bracknell_v3/Town_v4_3'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; M2 = T3 + '/Medical_centre_20261226/MI_T43_'; G2 = T3 + '/Garages_20261226/MI_T43_garage_'; P9 = T3 + '/Blocks_20261227/MI_T43_'
BASE = dict(frame_d=H19 + 'sd_frame_dark', glass=H19 + 'sd_glass', flat=H10 + 'rf_flat', roof=H10 + 'rf_flat', inside=H10 + 'rf_flat', coping=M2 + 'clad_grey', gutter=H10 + 'gutter', plinth=T4 + 'st_concrete', base=T4 + 'st_concrete', roller=G2 + 'shutter', clad=P9 + 'clad_greygreen', clad_light=P9 + 'clad_light', clad_dark=P9 + 'clad_bluegrey', clad_blue=P9 + 'clad_bluegrey', panel_white=P9 + 'panel_white', panel_red=P9 + 'terracotta', brick=T4 + 'br_yellowbuff', brick_d=T4 + 'br_brown')
def data(): return json.load(open(HERE + r'\blocks.json'))
def near():
    """house meshes and instance volumes that reach over the outlines"""
    J = data(); B = {n: (min(x for x, y in p) - 120, min(y for x, y in p) - 120, max(x for x, y in p) + 120, max(y for x, y in p) + 120) for n, p in J['cut']}; want = {}; V = {}
    for a in w9.ea().get_all_level_actors():
        l = a.get_actor_label(); hit = None
        if isinstance(a, unreal.StaticMeshActor) and 'Houses' in l or isinstance(a, unreal.PCGVolume): 
            o, e = a.get_actor_bounds(False); hit = [b for b in B.values() if o.x - e.x < b[2] and o.x + e.x > b[0] and o.y - e.y < b[3] and o.y + e.y > b[1]]
        if hit: 
            if isinstance(a, unreal.PCGVolume): V[l] = sum(c.get_instance_count() for c in a.get_components_by_class(w9.ISM))
            else: want[l] = hit
    return want, V
def dump(): W, V = near(); print(V); cr.dump(W, HERE + r'\blocks_near.json')
def stand(only=None):
    J = data(); old = {a.get_actor_label(): a for a in w9.ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Block_')}; load = unreal.load_asset
    for n, D in J['parts'].items():
        if only and n not in only: continue
        sm, o, K = w1.mesh(T3 + '/Blocks_20261227', 'SM_Block_' + n, {k: v['t'] for k, v in D.items()}, {k: v['uv'] for k, v in D.items()}, both=True, collide=True); M = {k: load(BASE[k]) for k in K}
        if None in M.values(): print(n, 'NO PAINT', [k for k in M if M[k] is None])
        w1.stand(sm, o, K, M, 'T4_Block_' + n, 'Town v4/Buildings put right', True, True, old); print(n, sum(len(v['t']) for v in D.values()), 'faces')
def cut(only, tag='b1'):
    D = json.load(open(HERE + r'\blocks_cut.json')); D = {k: v for k, v in D.items() if any(o in k for o in only)}; cr.apply(D, tag); print({k: len(v['gone']) for k, v in D.items()})
def pieces(names, limit=400000):
    """instances (windows, doors, aerials, cars and so on) whose middle lies inside one of the outlines, grown by 1.2 m"""
    J = data(); P = []
    for n, p in J['cut']:
        if n in names: xs, ys = [q[0] for q in p], [q[1] for q in p]; P.append((p, min(xs) - 120, max(xs) + 120, min(ys) - 120, max(ys) + 120))
    def inside(p, x, y):
        c = False; j = len(p) - 1; near = False
        for i in range(len(p)):
            ax, ay, bx, by = *p[j], *p[i]; dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
            if math.hypot(x - ax - t * dx, y - ay - t * dy) < 120: near = True
            if (ay > y) != (by > y) and x < (ax - bx) * (y - by) / (ay - by) + bx: c = not c
            j = i
        return c or near
    out = {}
    for a in w9.ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or ' trees E' in a.get_actor_label() or ' lamps E' in a.get_actor_label(): continue
        o, e = a.get_actor_bounds(False); N = [q for q in P if o.x - e.x < q[2] and o.x + e.x > q[1] and o.y - e.y < q[4] and o.y + e.y > q[3]]
        if not N: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh'); k = c.get_instance_count()
            if not m or k > limit: continue
            R = []
            for i in range(k):
                t = c.get_instance_transform(i, True).translation; x, y = t.x, t.y
                for q in N:
                    if q[1] < x < q[2] and q[3] < y < q[4] and inside(q[0], x, y): R.append(i); break
            if R: a.modify(); c.modify(); c.remove_instances(R); g = a.get_actor_label().split(' E')[0] + ' ' + m.get_name()[:22]; out[g] = out.get(g, 0) + len(R)
    print('taken out', out)
