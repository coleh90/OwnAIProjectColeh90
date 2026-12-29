"""Playgrounds of map v4.3 (27 December 2026): own equipment as instances, soft surfacing on the ground, bow-top fences.   Claude, for Project Bracknell"""
import unreal, json, os, sys, math, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, w9_pitch as wp
T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Playgrounds_20261227'; RF = w5.RF; P2 = T3 + '/Pitches_20261226/MI_T43_'; P3 = T3 + '/Pitches_20261227/MI_T43_'; G2 = T3 + '/Garages_20261226/MI_T43_garage_'; E = unreal.EditorAssetLibrary; ea = w9.ea
PAINT = dict(steel=P2 + 'fence_green', steel_grey=RF + 'Galvanised', chain=RF + 'Galvanised', spring=RF + 'Galvanised', slide=RF + 'Galvanised', timber=RF + 'Timber_dark_stain', deck=RF + 'Timber_dark_stain', red=G2 + 'red', blue=G2 + 'blue', green=G2 + 'green', yellow=P2 + 'line_yellow', rubber_black=P2 + 'board_dark', rope=P2 + 'board_dark', sign_green=G2 + 'green', sign_white=RF + 'Paint_white')
def kit():
    J = json.load(open(HERE + r'\play.json')); M = {}
    for n, P in J['kit'].items():
        sm, o, K = w1.mesh(H, 'SM_Play_' + n, {k: v['t'] for k, v in P.items()}, {k: v['uv'] for k, v in P.items()}, both=True, collide=True)
        for i, k in enumerate(K): m = unreal.load_asset(PAINT[k]); m or print('no paint', k); sm.set_material(i, m)
        M[n] = (sm, o); E.save_asset(sm.get_path_name().split('.')[0], only_if_is_dirty=False)
    return J, M
def place():
    J, M = kit(); rows = {}
    for n, R in J['rows'].items():          # the mesh starts at its own first corner: move each piece so that its middle comes to stand on its place
        sm, o = M[n]; Q = []
        for x, y, yaw, sz, s in R: a = math.radians(yaw); c, d = math.cos(a), math.sin(a); Q.append([x + (o[0] * c - o[1] * d) * s, y + (o[0] * d + o[1] * c) * s, yaw, sz, s, x, y])
        rows[n] = (sm, o[2], Q)
    z = w9.ground([a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]); t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); lab = 'T4 playgrounds'
    for a in [a for a in ea().get_all_level_actors() if a.get_actor_label() == lab]: ea().destroy_actor(a)
    nm = 'G_T4_playgrounds_' + __import__('time').strftime('%H%M%S'); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, H, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []; none = 0
    for n, (sm, oz, R) in rows.items():
        Q = []
        for i, (x, y, yaw, sz, s, cx, cy) in enumerate(R):
            h = z(cx, cy)
            if h is None: none += 1; continue
            p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(x, y, h + oz), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(s, s, sz))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); Q.append(p); A.append((x, y, h))
        if not Q: continue
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', True), ('instance_end_cull_distance', 45000)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    E.save_asset(H + '/' + nm, only_if_is_dirty=False); X, Y, Z = zip(*A); x0, x1, y0, y1 = min(X) - 900, max(X) + 900, min(Y) - 900, max(Y) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(lab); vol.set_folder_path('Town v4/Playgrounds'); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d(); vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / ext.x, s.y * (y1 - y0) / 2 / ext.y, s.z * ((max(Z) - min(Z)) / 2 + 3000) / ext.z))
    c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); print('playground pieces', len(A), 'without ground', none)
def soft():
    J = json.load(open(HERE + r'\play.json')); z = w9.ground([a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Play27_')]); SQ = {}; old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Play27_')}; C = dict(rubber=P3 + 'court_tarmac', rubber_green=P3 + 'court_green', rubber_red=P3 + 'court_red'); bad = 0
    for p in J['soft']:
        c, s_ = math.cos(p['a']), math.sin(p['a']); d = dict(n='', sq='', hard=False, c=[p['c'][0] - 488000, 168000 - p['c'][1]], u=[c, -s_], v=[-s_, -c], L=p['w'] / 2, W=p['h'] / 2, pl=None, o=[['r', p['k'], -p['w'] / 2, -p['h'] / 2, p['w'] / 2, p['h'] / 2, .035]]); S = wp.Site(d, z)
        if S.f is None: bad += 1; continue
        S.draw(); Q = SQ.setdefault('E%d_N%d' % (p['c'][0] // 1000, p['c'][1] // 1000), {})
        for k, (t, uv) in S.P.items(): q = Q.setdefault(k, ([], [])); q[0].extend(t); q[1].extend(uv)
    for sq, Q in sorted(SQ.items()):
        sm, o, K = w1.mesh(H, 'SM_Play27_' + sq, {k: v[0] for k, v in Q.items()}, {k: v[1] for k, v in Q.items()}, collide=True); w1.stand(sm, o, K, {k: unreal.load_asset(C[k]) for k in K}, 'T4_Play27_' + sq, 'Town v4/Playgrounds', True, False, old)
    print('soft surfacing in', len(SQ), 'squares, without ground', bad)
def clear():
    """undergrowth and bushes inside the fences, and trees whose stem stands on a patch"""
    J = json.load(open(HERE + r'\play.json')); PL = [[tuple(q) for q in p] for p in J['clear']]; TR = []
    for p in J['soft']: c, s_ = math.cos(p['a']), math.sin(p['a']); TR.append([((p['c'][0] + c * x - s_ * y - 488000) * 100, (168000 - p['c'][1] - s_ * x - c * y) * 100) for x, y in ((-p['w'] / 2, -p['h'] / 2), (p['w'] / 2, -p['h'] / 2), (p['w'] / 2, p['h'] / 2), (-p['w'] / 2, p['h'] / 2))])
    bb = lambda P: [(p, min(a for a, _ in p), max(a for a, _ in p), min(b for _, b in p), max(b for _, b in p)) for p in P]; B, T = bb(PL), bb(TR); n = {}
    def inside(P, x, y):
        c = False; j = len(P) - 1
        for i in range(len(P)):
            if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
            j = i
        return c
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not (' trees E' in l or ' kit E' in l): continue
        o, e = a.get_actor_bounds(False); N = [b for b in (T if ' trees E' in l else B) if o.x - e.x < b[2] and o.x + e.x > b[1] and o.y - e.y < b[4] and o.y + e.y > b[3]]
        if not N: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m or not m.get_name().startswith(('SM_Tree', 'SM_Forest', 'SM_Garden', 'SM_Car')): continue
            R = [i for i in range(c.get_instance_count()) for t in (c.get_instance_transform(i, True).translation,) if any(b[1] < t.x < b[2] and b[3] < t.y < b[4] and inside(b[0], t.x, t.y) for b in N)]
            if R: a.modify(); c.modify(); c.remove_instances(R); k = m.get_name()[3:13]; n[k] = n.get(k, 0) + len(R)
    print('taken out', n)
