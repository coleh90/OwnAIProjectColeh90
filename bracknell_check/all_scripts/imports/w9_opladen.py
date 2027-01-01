"""Opladen Way as it is painted in reality: red hatched strip along the middle, white hatching, pockets with arrows, crossing with red approaches, refuges with lit bollards and keep-left signs, timber knee rail.   Map v4.3.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
Order (open editor, no game running): paints (w9_opladen_paints, windowless; after stage 'lines') -> check() -> cut() -> lay() -> take() -> look() -> save -> pictures.   Data: opladen.json"""
import unreal, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, cuts_r1 as cr, w9_junction as j5
T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Opladen_Way_20261227'; OP = H + '/MI_T43_op_'; PR = T3 + '/Parades_20261227/MI_T43_pr_'; RF = w5.RF; P2 = T3 + '/Pitches_20261226/MI_T43_'; ea = w9.ea; load = unreal.load_asset; FOLD = 'Town v4/Opladen Way'
PAINT = dict(red=OP + 'red', redworn=OP + 'redworn', boll_yellow=OP + 'yellow', boll_white=OP + 'white', sign_blue=OP + 'blue', sign_white=RF + 'Paint_white', post=RF + 'Galvanised', black=PR + 'black', timber=OP + 'timber', tactile=OP + 'tactile', white=P2 + 'line_white', yellow=P2 + 'line_yellow')
_D = {}
def data():
    if not _D: _D.update(json.load(open(HERE + r'\opladen.json')))
    return _D
def labels(): return ['T4_SM_Paint_' + q for q in data()['paint']]
def check():
    L = cr.actors(); print('paints missing:', [k for k, p in PAINT.items() if load(p) is None], '| lines not in the map:', [l for l in labels() if l not in L], '| slots', {l[-15:]: sorted(j5.slots(l)) for l in labels() if l in L})
def cut(tag='op1'):
    """the old middle line, the crossing's and the mini-roundabout's paint out of the map's line meshes (yellow stop cages and the side roads' lines stay)"""
    J = data(); R = {int(k): v for k, v in J['rows'].items()}; W = HERE + r'\opladen_dump.json'; b = J['box']; L = cr.actors(); cr.dump({l: [tuple(b)] for l in labels() if l in L}, W); D = json.load(open(W)); out = {}; n = 0
    for l, v in D.items():
        g = {}
        for i, k, p in v['tris']:
            if not k.startswith('g_line'): continue
            x, y = sum(q[0] for q in p) / 3, sum(q[1] for q in p) / 3
            if any(a <= x <= c for a, c in R.get(int(y // 25), ())): g[str(i)] = []
        if g: out[l] = dict(asset=v['asset'], n=v['n'], gone=g); n += len(g)
        print(l, 'faces', len(v['tris']), 'old lines that go', len(g))
    if n < 900: print('NOT cut: only', n, 'old faces found, look first'); return          # 947 is right: only the stretch by Crown Wood had a middle line (looked at 27 Dec 17:53)
    cr.apply(out, tag); print('cut done', n)
def lay():
    J = data(); old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Opladen_')}
    for sq, P in J['paint'].items():
        S = j5.slots('T4_SM_Paint_' + sq) if 'T4_SM_Paint_' + sq in cr.actors() else {}; g = lambda k: (S.get('g_line') if k == 'white' else S.get('st_line_y') if k == 'yellow' else None) or load(PAINT[k])
        sm, o, K = w1.mesh(H, 'SM_Opladen_paint_' + sq, {k: v['t'] for k, v in P.items()}, {k: v['uv'] for k, v in P.items()}, both=False, collide=False); w1.stand(sm, o, K, {k: g(k) for k in K}, 'T4_Opladen_paint_' + sq, FOLD, False, False, old)
    st = next((l for l in ('T4_SM_Streets_E488000_N167000', 'T4_SM_Streets_E487750_N167250') if l in cr.actors()), None); S = j5.slots(st) if st else {}; g = lambda k: S.get(k) or load(w5.GROUND[k])
    sm, o, K = w1.mesh(H, 'SM_Opladen_islands', J['ground']); w1.stand(sm, o, K, {k: g(k) for k in K}, 'T4_Opladen_islands', FOLD, True, True, old)
    T = J['things']; sm, o, K = w1.mesh(H, 'SM_Opladen_things', {k: v['t'] for k, v in T.items()}, {k: v['uv'] for k, v in T.items()}, both=False, collide=True); w1.stand(sm, o, K, {k: load(PAINT[k]) for k in K}, 'T4_Opladen_things', FOLD, True, True, old)
    print('laid', len(J['paint']), 'squares of paint, islands', {k: len(v) for k, v in J['ground'].items()}, 'things', {k: len(v['t']) for k, v in T.items()})
def take():
    """the two old plain bollards on the refuge at Vandyke go (new ones stand there)"""
    J = data()['take']; W_ = unreal.WorldPartitionBlueprintLibrary; W_.load_actors([d.guid for d in W_.get_actor_descs() if ' kit ' in str(d.label) and str(d.label).split(' ')[-1] in ('E487750_N167500', 'E488000_N167500')]); out = {}
    for a in ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or ' kit ' not in a.get_actor_label(): continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m or not m.get_name().startswith('SM_Street_Bollard'): continue
            R = []
            for i in range(c.get_instance_count()):
                q = c.get_instance_transform(i, True).translation
                if any(abs(q.x - x) < r and abs(q.y - y) < r for x, y, r in J): R.append(i)
            if R: a.modify(); c.modify(); c.remove_instances(R); out[m.get_name()] = out.get(m.get_name(), 0) + len(R)
    print('taken out', out)
def look(): print([(a.get_actor_label(), a.static_mesh_component.get_editor_property('static_mesh').get_name()) for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Opladen_')])
