"""Warfield Park's homes in map v4.3 (27 December 2026): designs as instances, paths and drives on the ground.   Claude, for Project Bracknell"""
import unreal, json, os, sys, math, importlib, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, w1_put as w1, w5_put4 as w5, w9_pitch as wp, cuts_r1 as cr
T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Park_homes_20261227'; T4, H19, H10, RF = w5.T4, w5.H19, w5.H10, w5.RF; P3 = T3 + '/Pitches_20261227/MI_T43_'; E = unreal.EditorAssetLibrary; ea = w9.ea; load = unreal.load_asset
PAINT = dict(cream=T4 + 'cl_render', white=T4 + 'cl_board', pale=H19 + 'sd_sheet_cream', dark=H10 + 'cl_board_black', slate=H10 + 'cl_board_grey', roof_b=T4 + 'rt_brown', roof_g=T4 + 'rt_greybrown', roof_c=T4 + 'rt_clay', skirt_r=T4 + 'br_redbrown', skirt_y=T4 + 'br_yellowbuff', skirt_d=T4 + 'br_darkred',
    fascia=H10 + 'fascia', gutter=H10 + 'gutter_w', frame=H19 + 'sd_frame_white', frame_d=H19 + 'sd_frame_dark', glass=H19 + 'sd_glass', door=H19 + 'sd_door_white', rail=RF + 'Paint_white', step=T4 + 'st_concrete', pebble=H10 + 'cl_dash', timber=H10 + 'cl_timber_brown', sheet=H19 + 'sd_roofsheet')
GROUND = dict(slabs=T4 + 'LM_BS_t_slab', tarmac=P3 + 'court_tarmac', paving=RF + 'Block_paving_buff')
def J(): return json.load(open(HERE + r'\homes.json'))
def kit(D):
    M = {}; bad = [k for k, p in {**PAINT, **GROUND}.items() if not load(p)]; bad and print('no paint', bad)
    for n, P in D['kit'].items():
        sm, o, K = w1.mesh(H, 'SM_' + n, {k: v['t'] for k, v in P.items()}, {k: v['uv'] for k, v in P.items()}, both=True, collide=True)
        for i, k in enumerate(K): sm.set_material(i, load(PAINT[k]))
        M[n] = (sm, o); E.save_asset(sm.get_path_name().split('.')[0], only_if_is_dirty=False)
    return M
def place(D, M, lab='T4 park homes'):
    z = w9.ground([a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume) or a.get_actor_label().startswith('T4_ParkHomes')]); t = importlib.import_module('import_town_into_unreal_2026-12-25_r10')
    for a in [a for a in ea().get_all_level_actors() if a.get_actor_label() == lab]: ea().destroy_actor(a)
    nm = 'G_T4_park_homes_' + time.strftime('%H%M%S'); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, H, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []; none = 0
    for n, R in D['rows'].items():
        sm, o = M[n]; Q = []
        for i, (x, y, yaw, sz, sx, sy) in enumerate(R):
            a = math.radians(yaw); c, d = math.cos(a), math.sin(a); L, W = (560 * sx, 270 * sy); h = [v for v in (z(x + c * p * L - d * q * W, y + d * p * L + c * q * W) for p, q in ((0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))) if v is not None]
            if not h: none += 1; continue
            g = min(max(h), sum(h) / len(h) + 35); ox, oy = o[0] * sx, o[1] * sy; p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(x + ox * c - oy * d, y + ox * d + oy * c, g + o[2] * sz), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(sx, sy, sz))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); Q.append(p); A.append((x, y, g))
        if not Q: continue
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', True), ('affect_distance_field_lighting', True), ('cast_shadow', True), ('instance_end_cull_distance', 0)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    E.save_asset(H + '/' + nm, only_if_is_dirty=False); X, Y, Z = zip(*A); x0, x1, y0, y1 = min(X) - 1500, max(X) + 1500, min(Y) - 1500, max(Y) + 1500; vol = ea().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(lab); vol.set_folder_path('Town v4/Warfield Park'); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d(); vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / ext.x, s.y * (y1 - y0) / 2 / ext.y, s.z * ((max(Z) - min(Z)) / 2 + 3000) / ext.z))
    c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); print('homes and sheds', len(A), 'without ground', none)
def soft(D):
    z = w9.ground([a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_ParkHomes') or isinstance(a, unreal.PCGVolume)]); SQ = {}; old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_ParkHomes_ground')}; bad = 0
    for p in D['soft']:
        c, s_ = math.cos(p['a']), math.sin(p['a']); d = dict(n='', sq='', hard=False, c=[p['c'][0] - 488000, 168000 - p['c'][1]], u=[c, -s_], v=[-s_, -c], L=p['w'] / 2, W=p['h'] / 2, pl=None, o=[['r', p['k'], -p['w'] / 2, -p['h'] / 2, p['w'] / 2, p['h'] / 2, p.get('z', .035)]]); S = wp.Site(d, z)
        if S.f is None: bad += 1; continue
        S.draw(); Q = SQ.setdefault('E%d_N%d' % (p['c'][0] // 1000, p['c'][1] // 1000), {})
        for k, (t, uv) in S.P.items(): q = Q.setdefault(k, ([], [])); q[0].extend(t); q[1].extend(uv)
    for sq, Q in sorted(SQ.items()):
        sm, o, K = w1.mesh(H, 'SM_ParkHomes_ground_' + sq, {k: v[0] for k, v in Q.items()}, {k: v[1] for k, v in Q.items()}, collide=True); w1.stand(sm, o, K, {k: load(GROUND[k]) for k in K}, 'T4_ParkHomes_ground_' + sq, 'Town v4/Warfield Park', True, False, old)
    print('paths and drives in', len(SQ), 'squares, without ground', bad)
def inside(P, x, y):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
        j = i
    return c
def clear(D):
    """plants, trees and cars that stand in a home or on a drive; every piece of the old buildings that go"""
    box = lambda P, g=0: [(p, min(a for a, _ in p) - g, max(a for a, _ in p) + g, min(b for _, b in p) - g, max(b for _, b in p) + g) for p in P]; HM, OLD = box(D['clear']), box(D['old'], 60); n = {}; cx = (min(b[1] for b in HM), max(b[2] for b in HM), min(b[3] for b in HM), max(b[4] for b in HM))
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or l == 'T4 park homes' or not l.startswith(('T4 ', 'T4n ')): continue
        o, e = a.get_actor_bounds(False)
        if o.x - e.x > cx[1] or o.x + e.x < cx[0] or o.y - e.y > cx[3] or o.y + e.y < cx[2]: continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh')
            if not m: continue
            nm = m.get_name(); plant = nm.startswith(('SM_Tree', 'SM_Forest', 'SM_Garden', 'SM_Car')); R = []
            if nm.startswith('SM_Lamp') or 'lamps' in l: continue
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True).translation; x, y = t.x, t.y
                if not (cx[0] < x < cx[1] and cx[2] < y < cx[3]): continue
                if plant and any(b[1] < x < b[2] and b[3] < y < b[4] and inside(b[0], x, y) for b in HM) or any(b[1] < x < b[2] and b[3] < y < b[4] for b in OLD): R.append(i)
            if R: a.modify(); c.modify(); c.remove_instances(R); k = nm[3:14]; n[k] = n.get(k, 0) + len(R)
    print('taken out', sum(n.values()), dict(sorted(n.items(), key=lambda q: -q[1])[:12]))
def dump(D):
    """the town's house meshes round the old buildings"""
    want = {}
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if isinstance(a, unreal.StaticMeshActor) and '_SM_Houses_' in l:
            o, e = a.get_actor_bounds(False); B = [(min(x for x, y in p) - 90, min(y for x, y in p) - 90, max(x for x, y in p) + 90, max(y for x, y in p) + 90) for p in D['old']]; B = [b for b in B if o.x - e.x < b[2] and o.x + e.x > b[0] and o.y - e.y < b[3] and o.y + e.y > b[1]]
            if B: want[l] = B
    cr.dump(want, HERE + r'\homes_near.json'); print(list(want))
def cut(tag='h1'): F = json.load(open(HERE + r'\homes_cut.json')); cr.apply(F, tag); print({k[-15:]: len(v['gone']) for k, v in F.items()})
