"""Street lights and roadside cabinets at the council's own places in map v4.3 (lamps.json from next/lamps).   Claude, 27 December 2026, for Project Bracknell"""
import json, os, sys, math, time, unreal, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE)
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', B + r'\unreal_scripts_r16', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import cuts_r1 as cr
E = unreal.EditorAssetLibrary; T3 = '/Game/Bracknell_v3/Town_v4_3'; ISM = unreal.InstancedStaticMeshComponent
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def descs(word):
    W_ = unreal.WorldPartitionBlueprintLibrary; return sorted((d for d in (W_.get_actor_descs() or []) if word in str(d.label)), key=lambda d: str(d.label))
def clear(names, i0, i1, word=' kit E'):
    """takes every piece of these meshes out of the kit volumes i0 to i1 (loads them, leaves them loaded)"""
    D = descs(word); L = D[i0:i1]; unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in L]); W = {str(d.label) for d in L}; n = v = 0
    for a in ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or a.get_actor_label() not in W: continue
        v += 1
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh')
            if m and m.get_name() in names and c.get_instance_count(): a.modify(); c.modify(); n += c.get_instance_count(); c.clear_instances()
    print('volumes', v, 'of', len(L), '(all %d)' % len(D), 'taken out', n); return len(D)
def meshes(names):
    M = {}
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume) and ' kit ' in a.get_actor_label():
            for c in a.get_components_by_class(ISM):
                m = c.get_editor_property('static_mesh')
                if m and m.get_name() in names and m.get_name() not in M: M[m.get_name()] = m
            if len(M) == len(names): break
    M.update(by_path(set(names) - set(M))); return M
KITS = ('Houses_town10t_20261225', 'Houses_town20_20261225', 'Houses_town_n9_20261225', 'Houses_town_c4_20261225')          # where to look first when a piece lies in several kits
_K = {}
def by_path(names):
    """the same pieces straight from the project's kit folders: right after a start of Unreal no volume that uses them is open"""
    if not names: return {}
    if not _K:
        for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path('/Game/Bracknell_v3/Houses', True) or []:
            q = str(a.package_name)
            if '/Kit/' in q: _K.setdefault(q.split('/')[-1], []).append(q)
    O = {}
    for n in names:
        L = _K.get(n)
        if L: O[n] = unreal.load_asset(min(L, key=lambda q: (next((i for i, k in enumerate(KITS) if '/' + k + '/' in q), 9), q)))
    return {n: m for n, m in O.items() if isinstance(m, unreal.StaticMesh)}
def ground(skip):
    SL = unreal.SystemLibrary; w = cr.world()
    def z(x, y, houses=False):
        top = 14000
        for _ in range(8):
            h = SL.line_trace_single(w, unreal.Vector(x, y, top), unreal.Vector(x, y, 2500), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, skip, unreal.DrawDebugTrace.NONE, True)
            if not h: return None
            q = h.to_tuple(); l = q[9].get_actor_label() if q[9] else ''
            if 'SM_Walk' in l or 'CoralReef' in l or 'David_Lloyd' in l or 'Landscape' in l: return q[4].z
            if houses and 'SM_Houses' in l: return None
            top = q[4].z - 1
        return None
    return z
def volume(label, folder, home, rows, cull, sink=0.0, shadow=True, over=None, houses=False):
    """rows {mesh: [[x, y, yaw, sz, sxy]]}: one volume with its own graph"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); V = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]
    for a in V:
        if a.get_actor_label() == label: ea().destroy_actor(a)
    z = ground([a for a in V if a.get_actor_label() != label])
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []; none = 0
    for sm, R in rows.items():
        Q = []
        for i, (x, y, yaw, sz, sxy) in enumerate(R):
            h = z(x, y, houses)
            if h is None: none += 1; continue
            p = unreal.PCGPoint(); p.set_editor_property('transform', unreal.Transform(location=unreal.Vector(x, y, h - sink), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw), scale=unreal.Vector(sxy, sxy, sz))); p.set_editor_property('density', 1.0); p.set_editor_property('seed', i + 1); Q.append(p); A.append((x, y, h))
        if not Q: continue
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        if over and sm in over: d.set_editor_property('override_materials', over[sm])
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', shadow), ('instance_end_cull_distance', cull)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    if not A: print(label, 'nothing to put, without ground', none); return
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); X, Y, Z = zip(*A); x0, x1, y0, y1 = min(X) - 900, max(X) + 900, min(Y) - 900, max(Y) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, unreal.Vector((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(folder); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d(); vol.set_actor_scale3d(unreal.Vector(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 500) / max(ext.z, 1e-3)))
    c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); print(label, len(A), 'without ground', none)
def lamps(i0, i1):
    J = json.load(open(HERE + r'\lamps.json')); K = sorted(J)[i0:i1]; M = meshes({'SM_Street_Lamp', 'SM_Street_Cabinet_S'})
    if 'SM_Street_Lamp' not in M: print('no lamp mesh loaded', list(M)); return
    for sq in K:
        r = {M['SM_Street_Lamp']: J[sq].get('lamp', [])}
        if 'SM_Street_Cabinet_S' in M: r[M['SM_Street_Cabinet_S']] = J[sq].get('cab', [])
        volume('T4 lamps ' + sq, 'Town v4/Street lights', T3 + '/Street_lights_20261227', r, 90000)

def clear_places(gone, cells, squares, tree_r=None):
    """pieces of the kit at given places {volume: [[name, x, y]]}, and trees whose stem stands in one of the half-metre cells {square: [[a, b]]}"""
    C = {tuple(q) for sq in squares for q in cells.get(sq, ())}; big = [sq[:4] + '000' + sq[4:] + '000' for sq in squares]; n = {}; W_ = unreal.WorldPartitionBlueprintLibrary
    D = [d for d in (W_.get_actor_descs() or []) if str(d.label).split(' ', 1)[-1] in gone]; W_.load_actors([d.guid for d in D])
    for a in ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume): continue
        l = a.get_actor_label(); k = l.split(' ', 1)[-1]; tr = ' trees E' in l and any(q in l for q in big)
        if k not in gone and not tr: continue
        want = {}
        for nm, x, y in gone.get(k, ()): want.setdefault(nm, []).append((x, y))
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh')
            if not m: continue
            nm = m.get_name(); out = []
            if tr: out = [i for i in range(c.get_instance_count()) for t in (c.get_instance_transform(i, True).translation,) if (math.floor(t.x / 50), math.floor(t.y / 50)) in C]
            else:
                L = [p for q, v in want.items() if q == nm or q.split('__')[0] == nm.split('__')[0] for p in v]
                if L:
                    for i in range(c.get_instance_count()):
                        t = c.get_instance_transform(i, True).translation
                        if any(abs(t.x - x) < 6 and abs(t.y - y) < 6 for x, y in L): out.append(i)
            if out: a.modify(); c.modify(); c.remove_instances(out); q = 'tree' if tr else nm.split('__')[0]; n[q] = n.get(q, 0) + len(out)
    print('taken out', n)
def bridges(file='bridges.json', name='Bridge_flats'):
    import w1_put as w1, w5_put4 as w5
    J = json.load(open(HERE + '\\' + file)); H = T3 + '/Bridge_flats_20261227'; T4, H19, H10 = w5.T4, w5.H19, w5.H10; L = unreal.load_asset; P = dict(boards=T4 + 'cl_board', door=H19 + 'sd_trim_white', felt=H10 + 'rf_flat', glass=H19 + 'sd_glass', gutter=H10 + 'gutter', soffit=H10 + 'soffit', white=H19 + 'sd_trim_white'); old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_' + name + '_')}
    for sq, D in sorted(J['parts'].items()):
        sm, o, K = w1.mesh(H, 'SM_' + name + '_' + sq, {k: v['t'] for k, v in D.items()}, {k: v['uv'] for k, v in D.items()}, both=True, collide=True); M = {k: L(P[k]) if k in P else L(T4 + k) for k in K}; w1.stand(sm, o, K, M, 'T4_' + name + '_' + sq, 'Town v4/Flats over paths', True, True, old); print(sq, len(K), 'no paint', [k for k in K if M[k] is None])
    clear_places(J['gone'], J['cells'], sorted(J['cells']))

def felled():
    """woods felled since the tree survey (woods check by a friend's Claude: laser survey and Sentinel-2 pictures): the trees go, a few stay, stumps and brash are left"""
    import random
    J = json.load(open(HERE + r'\felled.json')); R = random.Random(27); L = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume) and ' trees E' in a.get_actor_label()]; M = meshes({'SM_Forest_W_Stump_a', 'SM_Forest_W_Branch_a'}); done = {}
    def inside(P, x, y):
        c = False; j = len(P) - 1
        for i in range(len(P)):
            if (P[i][1] > y) != (P[j][1] > y) and x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]: c = not c
            j = i
        return c
    for q in J: q['box'] = (min(p[0] for p in q['poly']), min(p[1] for p in q['poly']), max(p[0] for p in q['poly']), max(p[1] for p in q['poly'])); q['at'] = []
    for a in L:
        o, e = a.get_actor_bounds(False); N = [q for q in J if o.x - e.x < q['box'][2] and o.x + e.x > q['box'][0] and o.y - e.y < q['box'][3] and o.y + e.y > q['box'][1]]
        if not N: continue
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh')
            if not m or not m.get_name().startswith('SM_Tree'): continue
            out = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True).translation
                for q in N:
                    b = q['box']
                    if b[0] < t.x < b[2] and b[1] < t.y < b[3] and inside(q['poly'], t.x, t.y):
                        if R.random() > q['keep']: out.append(i); q['at'].append((t.x, t.y))
                        else: done[q['id'] + ' kept'] = done.get(q['id'] + ' kept', 0) + 1
                        break
            if out: a.modify(); c.modify(); c.remove_instances(out)
    print('meshes', sorted(m for m in M)); json.dump([[q['id'], q['at']] for q in J], open(HERE + r'\felled_done.json', 'w'))
    for q in J:
        rows = {}
        if 'SM_Forest_W_Stump_a' in M: rows[M['SM_Forest_W_Stump_a']] = [[round(x, 1), round(y, 1), R.uniform(0, 360), R.uniform(.5, .8), R.uniform(.8, 1.25)] for x, y in q['at']]
        if 'SM_Forest_W_Branch_a' in M: rows[M['SM_Forest_W_Branch_a']] = [[x + R.uniform(-260, 260), y + R.uniform(-260, 260), R.uniform(0, 360), 1.0, R.uniform(.7, 1.2)] for x, y in q['at'] for _ in range(2)]
        print(q['id'], 'felled', len(q['at']))
        if q['at'] and rows: volume('T4 felled ' + q['id'], 'Town v4/Felled woods', T3 + '/Felled_20261227', rows, 30000, 2.0)
    print(done)

def dump_trees(name='trees_all.bin', starts=('SM_Tree',), word=' trees E'):
    """every tree of the model: x, y, z in cm and the number of its mesh, as floats"""
    import array
    X = array.array('f'); N = []
    for a in ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or word not in a.get_actor_label(): continue
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh')
            if m and m.get_name().startswith(starts):
                if m.get_name() not in N: N.append(m.get_name())
                k = N.index(m.get_name())
                for i in range(c.get_instance_count()): t = c.get_instance_transform(i, True); X.extend((t.translation.x, t.translation.y, t.translation.z, k, t.scale3d.x))
    X.tofile(open(HERE + '\\' + name, 'wb')); json.dump(N, open(HERE + '\\' + name + '.json', 'w')); print(len(X) // 5, 'dumped', len(N), 'meshes')
