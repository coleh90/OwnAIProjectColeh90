"""Stands the places of 27 December 2026 (p27\\site_<name>.json.gz, made in the cloud by next/int_sites) in map v4.3.   Claude, for Project Bracknell.   NOT RUN YET: tried against a pretend editor that holds real pieces of the map.
Order for one place (p27_stage.py does it):  check([names])  ->  near(name)  ->  on the PC, plain Python: w9_p27_pc.prepare(name)  ->  go(name)  ground(name)  ->  later job: pieces(name)  plants(name)  old_actors(name)  ->  look(name)  count(name)  ->  save.
go(): the new pieces, each an actor 'T4_Site_<piece>' (clear glass __clear, water __water, wire mesh __mesh, dark shop panes that the rooms take the place of __panes);  ground(): faces of old houses, ground, lines and older models out, on copies of the map's meshes (cuts_r1.apply);
pieces(): what the generator of the town had put there;  back(name): takes a place out again and gives the cut meshes back.  Stems of trees: trees(name) only when asked for, one list for all is made elsewhere."""
import unreal, json, gzip, os, sys, math, time, re, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path[:0] = [p for p in (HERE, os.path.join(UP, 'render_jobs'), os.path.join(UP, 'w1'), os.path.join(UP, 'w2'), os.path.join(UP, 'unreal_scripts_r16')) if p not in sys.path]
import w9_put as w9, w1_put as w1, cuts_r1 as cr
E = unreal.EditorAssetLibrary; load = unreal.load_asset; ea = w9.ea; ISM = w9.ISM; T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Places_p27'; P27 = os.path.join(HERE, 'p27'); FOLD = 'Town v4/Places of 27 December'; LAB = 'T4_Site_'; PUT = os.path.join(P27, 'put.json')
SKIP = ('Sky', 'Landscape', 'Cloud', 'BRK', 'T4_Site_', 'T4_In_', 'T4_R27_', 'T4_Islands_', 'T4_Opladen', 'T4_Shelter', 'T4_Stop', 'T4_Boards', 'Water')
SPARE = ('SM_Street_Lamp', 'SM_Street_BusStop', 'SM_Street_Shelter')
def J(n): p = os.path.join(P27, n); return json.loads(gzip.open(p).read()) if n.endswith('.gz') else json.load(open(p))
def names(P): return [P] if isinstance(P, str) else list(P)
def site(n): return J('site_%s.json.gz' % n)
def scan(): unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H], True)
def note(f, k, v): p = os.path.join(P27, f); D = json.load(open(p)) if os.path.exists(p) else {}; D[k] = v; json.dump(D, open(p, 'w')); return D
def actors(): return ea().get_all_level_actors()
def squares(B): return {'E%d_N%d' % (e, m) for b in B for e in range(int((488000 + b[0] / 100) // 250) * 250, int(488000 + b[2] / 100) + 1, 250) for m in range(int((168000 - b[3] / 100) // 250) * 250, int(168000 - b[1] / 100) + 1, 250)}
def wide(B, m=3000.0): return [(b[0] - m, b[1] - m, b[2] + m, b[3] + m) for b in B]          # (a house near the edge of a square can hang in its neighbour's mesh)
def fetch(word, S):
    """loads the pieces of the map whose label holds `word` and ends in one of these squares (E487250_N169000)"""
    W = unreal.WorldPartitionBlueprintLibrary; g = [d.guid for d in (W.get_actor_descs() or []) if word in str(d.label) and any(str(d.label).endswith(q) for q in S)]
    if g: W.load_actors(g)
    return len(g)
def touches(a, B, m=0.0): o, e = a.get_actor_bounds(False); return e.x < 1e6 and any(o.x - e.x < b[2] + m and o.x + e.x > b[0] - m and o.y - e.y < b[3] + m and o.y + e.y > b[1] - m for b in B)
# ---------------------------------------------------------------- looking first
def check(P):
    """are the files there, all paints, the bases?  changes nothing.   NOT READY {place: what it lacks}"""
    scan(); PL = J('places.json'); T = J('paints.json'); P = names(P); no = {}; ok = {}
    for n in P:
        w = ['no ' + f % n for f in ('site_%s.json.gz', 'base_%s.npy') if n not in PL or not os.path.exists(os.path.join(P27, f % n))]
        for s in PL[n]['slots'] if n in PL else ():
            if s not in ok: ok[s] = s in T and load(T[s]['path']) is not None
            if not ok[s]: w.append('no paint ' + s)
        if w: no[n] = w[:6]
    L = {a.get_actor_label() for a in actors()}; P = [n for n in P if n not in no]; print('NOT READY', no, '| places ready', len(P), 'pieces', sum(len(PL[n]['pieces']) for n in P), 'faces', sum(PL[n]['tris'] for n in P), 'paints', len(ok), '| stand already:', sum(LAB + k in L for n in P for k in PL[n]['pieces']))
def named(rows, B):
    """loads the pieces whose names begin like one of these rows and that touch the place's boxes"""
    if not rows: return
    try:
        d = unreal.WorldPartitionBlueprintLibrary.get_actor_descs(); d = d[1] if isinstance(d, tuple) else d; have = {a.get_actor_label() for a in actors()}
        G = [q.guid for q in d if str(q.label) not in have and any(str(q.label).startswith(r) for r in rows) and any(q.bounds.min.x < b[2] and q.bounds.max.x > b[0] and q.bounds.min.y < b[3] and q.bounds.max.y > b[1] for b in B)]
        if G: unreal.WorldPartitionBlueprintLibrary.load_actors(G); print('loaded old pieces', len(G))
    except Exception as e: print('named:', repr(e)[:160])
def near(n):
    """near_a_p27_<name>.json: every face of the map round the place, for w9_p27_pc.prepare"""
    t = time.time(); B = J('places.json')[n]['boxes']; S = squares(wide(B)); [fetch(w, S) for w in ('SM_', ' kit ')]; rows = [r['label'] for r in site(n).get('_old') or []]; want = {}
    named([r for r in rows if r.startswith('T4')], B)          # old pieces that the editor has not loaded are not among the actors, but the game shows them (Martins Heron, 27 Dec, 23:28)
    for a in actors():
        if not isinstance(a, unreal.StaticMeshActor): continue
        l = a.get_actor_label()
        if any(s in l for s in SKIP) and not any(l.startswith(r) for r in rows): continue
        b = [tuple(q) for q in B if touches(a, [q])]
        if b: want[l] = b
    print(n, len(want), 'pieces of the map'); cr.dump(want, os.path.join(HERE, 'near_a_p27_%s.json' % n)); print(n, 'near done', round(time.time() - t, 1), 's')
# ---------------------------------------------------------------- the new pieces
def free(name):
    p, i = H + '/' + name, 1
    while E.does_asset_exist(p + ('_v%d' % i if i > 1 else '')): i += 1
    return name + ('_v%d' % i if i > 1 else '')
def go(n):
    """stands the pieces of p27\\now_<name>.json.gz (settled by prepare); an older one of the same label goes, and so do pieces that only an older form of the place had"""
    D = J('now_%s.json.gz' % n)['pieces']; T = J('paints.json'); miss = sorted({s for d in D.values() for s in d['parts'] if s not in T or load(T[s]['path']) is None}); L = {}
    if miss: print(n, 'NOT stood: paints missing', miss); return
    for a in actors():
        if a.get_actor_label().startswith(LAB): L.setdefault(a.get_actor_label(), []).append(a)
    was = (J('stand.json') if os.path.exists(os.path.join(P27, 'stand.json')) else {}).get(n) or []; k_ = f_ = g_ = 0; now = []
    for k, d in D.items():
        P = {s: q['t'] for s, q in d['parts'].items() if q['t']}; so = d.get('sort') or ''
        if not P: continue
        solid = so not in ('water', 'ground'); shadow = so in ('', 'panes'); sm, o, K = w1.mesh(H, free('SM_p27_' + k), P, {s: d['parts'][s]['uv'] for s in P}, both=so not in ('water', 'ground'), collide=solid)
        for a in L.pop(LAB + k, []): ea().destroy_actor(a)
        a = w1.stand(sm, o, K, {s: load(T[s]['path']) for s in K}, LAB + k, FOLD + '/' + n, solid, shadow); k_ += 1; f_ += sum(map(len, P.values())); now.append(LAB + k)
    for l in [LAB + k for k in site(n).get('_gone') or []] + was:
        if l not in now:
            for a in L.pop(l, []): ea().destroy_actor(a); g_ += 1
    note('stand.json', n, now); print(n, 'pieces stand', k_, 'faces', f_, 'older pieces out', g_)
def ground(n):
    """old houses, ground under new floors, old lines, older models: out, on a copy of each mesh; what every piece wore before is written down for back()"""
    D = {k: v for k, v in J('cut_%s.json' % n).items() if v['gone']}
    if not D: print(n, 'cut done 0, nothing to cut'); return
    A = cr.actors(); lost = [l for l in D if l not in A]; other = [l for l in D if l in A and A[l].static_mesh_component.get_editor_property('static_mesh').get_path_name() != D[l]['asset']]
    if lost or other: print(n, 'NOT cut: not loaded', lost, 'another mesh than at near()', other); return
    base = {l: D[l]['asset'].split('.')[-1].split('__')[0] for l in D}; i = 1; G = []          # cuts_r1 names a copy after what stands before the first '__': two pieces with the same beginning go in two groups
    while any(E.does_asset_exist('%s/%s__p27_%s%s' % (cr.HOME, b, n, t)) for b in base.values() for t in (['_%d%s' % (i, a) if i > 1 or a else '' for a in ('', 'b', 'c', 'd', 'e', 'f')])): i += 1
    for l in D:
        g = next((g for g in G if base[l] not in {base[q] for q in g}), None); g.append(l) if g is not None else G.append([l])
    if len(G) > 6: print(n, 'NOT cut: too many pieces with one mesh name', sorted(base.values())); return
    T = [(['_%d%s' % (i, a) if i > 1 or a else ''][0], g) for a, g in zip(('', 'b', 'c', 'd', 'e', 'f'), G)]; U = json.load(open(os.path.join(P27, 'undo.json'))) if os.path.exists(os.path.join(P27, 'undo.json')) else {}; was = U.get(n, []); wear = {l: a.static_mesh_component.get_editor_property('static_mesh').get_path_name().split('.')[0] for l, a in A.items() if l in {w[0] for w in was}}; last = {w[0]: w[2] for w in was}; was = [w for w in was if wear.get(w[0]) == last[w[0]]]; note('undo.json', n, was + [[l, D[l]['asset'].split('.')[0], '%s/%s__p27_%s%s' % (cr.HOME, base[l], n, t)] for t, g in T for l in g])
    for t, g in T: cr.apply({l: D[l] for l in g}, 'p27_' + n + t)
    print(n, 'cut done', sum(len(v['gone']) for v in D.values()), {l[-26:]: len(v['gone']) for l, v in D.items()})
# ---------------------------------------------------------------- old small things
def ringed(R, x, y, grow=0.0):
    c = near_ = False; j = len(R) - 1
    for i in range(len(R)):
        ax, ay, bx, by = R[j][0], R[j][1], R[i][0], R[i][1]
        if grow: dx, dy = bx - ax, by - ay; t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9))); near_ = near_ or math.hypot(x - ax - t * dx, y - ay - t * dy) < grow
        if (by > y) != (ay > y) and x < (ax - bx) * (y - by) / (ay - by) + bx: c = not c
        j = i
    return c or near_
def _take(R, rows, words, why):
    """instances out of the volumes whose label holds one of the words: R [(ring, grow)], rows [[name begins with, x, y, reach]]"""
    B = [(min(q[0] for q in r) - g, min(q[1] for q in r) - g, max(q[0] for q in r) + g, max(q[1] for q in r) + g, r, g) for r, g in R]; X = [(x - r, y - r, x + r, y + r) for m, x, y, r in rows]; out = {}; hit = set()
    if not B and not X: return out, hit
    [fetch(w, squares(wide([b[:4] for b in B] + X))) for w in words]
    for a in actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not any(w in l for w in words) or not touches(a, [b[:4] for b in B] + X, 50.0): continue
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh'); nm = m.get_name() if m else ''
            if not nm or nm.startswith(SPARE): continue
            w_ = [(j, q) for j, q in enumerate(rows) if nm.startswith(q[0])]; G = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True).translation; x, y = t.x, t.y
                if any(b[0] < x < b[2] and b[1] < y < b[3] and ringed(b[4], x, y, b[5]) for b in B): G.append(i); continue
                for j, q in w_:
                    if abs(q[1] - x) < q[3] and abs(q[2] - y) < q[3]: G.append(i); hit.add(j); break
            if G: a.modify(); c.modify(); c.remove_instances(G); out[nm] = out.get(nm, 0) + len(G)
    return out, hit
def pieces(n):
    """windows, doors, pipes of the old houses that went, garden fences, sheds, parked cars, plants of the generator where the new place stands (street lamps, bus stops, shelters stay)"""
    S = site(n); R = [(r, 30.0) for h in S.get('_houses') or [] for r in h['rings']] + [(r, 8.0) for k, d in S.items() if k[0] != '_' for r in d.get('clear') or []] + [(r, 0.0) for r in S.get('_sweep') or []] + [(r, 8.0) for r in (S.get('_carve') or {}).get('rings') or []]; K = S.get('_kit_out') or []; out, hit = _take(R, [q[:4] for q in K if len(q) < 5], (' kit ',), n)
    for w in {q[4] for q in K if len(q) > 4}: o2, h2 = _take([], [q[:4] for q in K if len(q) > 4 and q[4] == w], (w,), n); out.update({w + ' ' + k: v for k, v in o2.items()})
    print(n, 'taken out', sum(out.values()), dict(sorted(out.items(), key=lambda q: -q[1])[:12]), '| single things found', len(hit), 'of', sum(len(q) < 5 for q in K))
def trees(n):
    """trees whose stem stands in the new walls, and those in the outlines where none may stand"""
    S = site(n); out, hit = _take([(r, 0.0) for r in S.get('_trees_zone') or []], [['SM_', *q] for q in S.get('_trees_out') or []], (' trees E',), n); print(n, 'trees out', sum(out.values()), dict(sorted(out.items())[:8]))
def old_actors(n):
    """single things of the map that a new one takes the place of: by the name of their mesh and their place"""
    out = []
    for r in site(n).get('_old') or []:
        if r['label'].startswith('T4'): continue
        for a in list(actors()):
            if not isinstance(a, unreal.StaticMeshActor) or a.get_actor_label().startswith(LAB): continue
            m = a.static_mesh_component.get_editor_property('static_mesh')
            if not m or not m.get_name().startswith(r['label']): continue
            p = a.get_actor_location(); at = r.get('at'); ok = at and abs(p.x - at[0]) < 40 and abs(p.y - at[1]) < 40 or any(ringed(b['poly'], p.x, p.y) and (not b.get('z') or b['z'][0] < p.z < b['z'][1]) for b in r.get('boxes') or ()) or any(abs(p.x - q[0]) < 40 and abs(p.y - q[1]) < 40 for q in r.get('at_each') or ())
            if ok: out.append(a.get_actor_label()); ea().destroy_actor(a)
        P = [[r['label'], q[0], q[1], 40.0] for q in ([r['at']] if r.get('at') else []) + list(r.get('at_each') or ())]; o2, _ = _take([(b['poly'], 0.0) for b in r.get('boxes') or ()] if not P else [], P, (r['label'].split('_')[1],), n) if P or r.get('boxes') else ({}, 0); out += ['%s x%d' % q for q in o2.items()]
    print(n, 'single old things out', len(out), out[:8])
# ---------------------------------------------------------------- plants
def found(want):
    """the meshes of these names: from the volumes that use them, else the newest of the project's own"""
    M = {}; A = J('plant_meshes.json') if os.path.exists(os.path.join(P27, 'plant_meshes.json')) else {}
    for a in actors():
        if isinstance(a, unreal.PCGVolume):
            for c in a.get_components_by_class(ISM):
                m = c.get_editor_property('static_mesh')
                if m and m.get_name() in want: M.setdefault(m.get_name(), m)
    for k in want:
        for p in A.get(k, []):
            if k not in M and E.does_asset_exist(p): M[k] = load(p)
    return M
def far(k): return next((c for w, c in (('SM_Tree', 0), ('SM_Edge_Ground', 22000), ('SM_Edge_Bramble', 45000), ('SM_Edge_Ivy', 40000), ('SM_Edge_', 95000)) if k.startswith(w)), 30000)          # cm; the same limits as w9_edges
def plants(n):
    """hedges, shrubs, climbers of the place, out of the town's own garden kit, in one volume 'T4 p27 plants <name>' (after w9_edges.volume)"""
    R = J('now_%s.json.gz' % n).get('plants') or {}; lab = 'T4 p27 plants ' + n
    for a in [a for a in list(actors()) if a.get_actor_label() == lab]: ea().destroy_actor(a)
    if not R: print(n, 'plants 0 no mesh: []'); return
    M = found(set(R)); t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); home = H + '/Graphs'; V = unreal.Vector
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = b = 'G_T4_p27_plants_%s_%s' % (n, time.strftime('%H%M%S')); i = 1
    while E.does_asset_exist(home + '/' + nm): i += 1; nm = '%s_%d' % (b, i)
    graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []
    for k, L in R.items():
        if k not in M: continue
        Q = []
        for i, r in enumerate(L): q = unreal.PCGPoint(); q.set_editor_property('transform', unreal.Transform(location=V(r[0], r[1], r[2]), rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=r[3]), scale=V(r[4], r[5], r[6]))); q.set_editor_property('density', 1.0); q.set_editor_property('seed', i + 1); Q.append(q); A.append(r[:3])
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', M[k])
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', True), ('instance_end_cull_distance', far(k))): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    if A:
        E.save_asset(home + '/' + nm, only_if_is_dirty=False); X, Y, Z = zip(*A); x0, x1, y0, y1 = min(X) - 900, max(X) + 900, min(Y) - 900, max(Y) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, V((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(lab); vol.set_folder_path(FOLD + '/' + n); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
        vol.set_actor_scale3d(V(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 700) / max(ext.z, 1e-3))); c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); note('put.json', lab, len(A))
    print(n, 'plants', len(A), 'no mesh:', sorted(k for k in R if k not in M))
# ---------------------------------------------------------------- looking afterwards
def look(n):
    """is everything there that was planned?  pieces, faces, paints, and nothing of the old houses"""
    Q = J('places.json')[n]['pieces']; D = J('now_%s.json.gz' % n)['pieces']; A = {}; bad = []
    for a in actors(): A.setdefault(a.get_actor_label(), []).append(a)
    for k, d in D.items():
        nf = sum(len(q['t']) for q in d['parts'].values())
        if not nf: continue
        L = A.get(LAB + k, [])
        if len(L) != 1: bad.append('%s stands %d times' % (k, len(L))); continue
        c = L[0].static_mesh_component; sm = c.get_editor_property('static_mesh'); w = nf * (1 if d.get('sort') in ('water', 'ground') else 2); m = sm.get_num_triangles(0) if hasattr(sm, 'get_num_triangles') else w
        if abs(m - w) > .02 * w + 4: bad.append('%s has %d faces, not %d' % (k, m, w))
        if any(c.get_material(i) is None for i in range(len([s for s in d['parts'] if d['parts'][s]['t']]))): bad.append(k + ': a slot without paint')
    print(n, 'all there' if not bad else 'NOT RIGHT: %s' % bad, len(D), 'pieces')
def count(P):
    """does every volume of plants hold what was put into it?  (a later job)"""
    D = json.load(open(PUT)) if os.path.exists(PUT) else {}; bad = {}; n = 0; A = {a.get_actor_label(): a for a in actors() if isinstance(a, unreal.PCGVolume)}
    for p in names(P):
        l = 'T4 p27 plants ' + p
        if l not in D: continue
        q = sum(c.get_instance_count() for c in A[l].get_components_by_class(ISM)) if l in A else -1; n += max(0, q)
        if q != D[l]: bad[l] = (q, D[l])
    print('plants counted', n, 'not as planned', bad)
def back(n):
    """takes the place out again; the cut meshes are given back where nobody has cut them once more since"""
    k = 0; L = {LAB + q for q in J('places.json')[n]['pieces']} | set((J('stand.json') if os.path.exists(os.path.join(P27, 'stand.json')) else {}).get(n) or ()) | {LAB + n + '_new_ground', 'T4 p27 plants ' + n}
    for a in list(actors()):
        if a.get_actor_label() in L: ea().destroy_actor(a); k += 1
    U = json.load(open(os.path.join(P27, 'undo.json'))) if os.path.exists(os.path.join(P27, 'undo.json')) else {}; A = cr.actors(); ok = 0; no = []
    for l, was, now in reversed(U.get(n, [])):
        c = A[l].static_mesh_component if l in A else None
        if c is None or c.get_editor_property('static_mesh').get_path_name().split('.')[0] != now: no.append(l); continue
        ov = list(c.get_editor_property('override_materials')); A[l].modify(); c.modify(); c.set_static_mesh(load(was)); c.set_editor_property('override_materials', ov); ok += 1
    note('undo.json', n, []); note('stand.json', n, []); print(n, 'taken back: pieces', k, 'meshes', ok, 'cut again since, left as they are:', no, '(small things of the generator that were taken out do not come back)')
