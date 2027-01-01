"""Traffic lights and signal crossings of the whole town in the British arrangement: posts, lights, push-button boxes, red men, cabinets, stop lines, zigzags, studs, blister paving, four middle islands.   Map v4.3.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET (only against a pretend editor: next/signals/fake_signals.py).
Order (open editor, no game running; signals_stage.py does it): check() -> dump() -> on the PC w9_signals_pc.settle() -> kit() -> cut() -> lay() -> heights() -> stand(0, 8), stand(8, 16) ... (check() prints how many squares) -> take() -> save -> a later job: count(), look() -> pictures.
dump(): the map's ground under my flat pieces, for the sums on the PC;  heights(): every post on the ground that is really there (a trace, as for the islands);  kit(): the shapes as meshes with Nanite;  cut(): old lines, studs and blister paving that do not belong there come out of the street pieces;  lay(): islands and flat pieces, two meshes for a kilometre square;  stand(): one volume for a kilometre square;  take(): the generator's 329 old signal posts go.
Everything may be run again after a new signals.json.  All paints exist already (MI_House_st_*, Opladen Way's red): nothing to make first.   Data: signals.json"""
import unreal, json, os, sys, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path[:0] = [p for p in (HERE, os.path.join(UP, 'w1'), os.path.join(UP, 'w2')) if p not in sys.path]
import w9_put as w9, w5_put4 as w5, cuts_r1 as cr, w9_junction as j5
T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Signals_20261227'; ST = w5.H10 + 'st_'; E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; ea = w9.ea; load = unreal.load_asset; FOLD = 'Town v4/Traffic lights'; WORD = 'T4 signals '; FAR = 45000          # a whole number: Unreal's int32
PAINT = dict(sigblack=ST + 'sigblack', sighood=ST + 'sighood', sigdark=ST + 'sigdark', black=ST + 'black', galv=ST + 'galv', white=ST + 'signwhite', yellow=ST + 'sigyellow', steel=ST + 'alu', cab_grey=ST + 'galv', concrete=ST + 'concrete', wait=ST + 'papergrey', red_off=ST + 'sigred', amber_off=ST + 'sigamber', green_off=ST + 'sigdark', green_on=ST + 'siggreen_on', red_on=ST + 'sigredman_on', man_on=ST + 'sigredman_on')
FLAT = dict(st_stud=ST + 'stud', st_tact_red=ST + 'tact_red', red=T3 + '/Opladen_Way_20261227/MI_T43_op_red'); RAISED = ('g_kerb', 'g_pavement', 'drop_kerb', 'drop_pavement')          # drop_: a dropped kerb with its ramp, in the paints of kerb and pavement
_D = {}
def data():
    """signals.json, with the ground of signals_now.json (after w9_signals_pc.settle()) and the rows of signals_rows_now.json (after heights()) where they belong to the same signals.json"""
    t = tuple(os.path.getmtime(p) if os.path.exists(p) else 0 for p in (os.path.join(HERE, n) for n in ('signals.json', 'signals_now.json', 'signals_rows_now.json')))
    if _D.get('_t') != t:
        _D.clear(); _D.update(json.load(open(os.path.join(HERE, 'signals.json'))), _t=t, _have=[])
        for k, n, q in (('ground', 'signals_now.json', t[1]), ('rows', 'signals_rows_now.json', t[2])):
            N = json.load(open(os.path.join(HERE, n))) if q else {}
            if N.get('stamp') == _D['stamp']: _D[k] = N[k]; _D['_have'].append(k)
    return _D
def km(x, y): return 'E%d_N%d' % ((488000 + x / 100) // 1000, (168000 - y / 100) // 1000)
def quarter(x, y): return 'E%06d_N%06d' % ((488000 + x / 100) // 250 * 250, (168000 - y / 100) // 250 * 250)
def streets():
    """{square of 250 m: label of the map's street piece there}"""
    return {l.split('SM_Streets_')[1]: l for l in cr.actors() if 'SM_Streets_E' in l}
def by_km():
    """the rows by kilometre square: {square: {mesh: rows}}"""
    out = {}
    for m, R in data()['rows'].items():
        for r in R: out.setdefault(km(r[0], r[1]), {}).setdefault(m, []).append(r)
    return dict(sorted(out.items()))
def fetch(word, squares):
    """loads the pieces of the map whose label ends in one of these squares"""
    W = unreal.WorldPartitionBlueprintLibrary; g = [d.guid for d in (W.get_actor_descs() or []) if word in str(d.label) and str(d.label).split(' ')[-1].split('SM_Streets_')[-1] in squares]
    if g: W.load_actors(g)
    return len(g)
def check():          # (a ring may reach a few cm over the edge of our town: its middle counts)
    J = data(); S = sorted({s for d in J['meshes'].values() for s in d}); F = sorted({s for P in J['ground'].values() for s in P if s in FLAT}); want = {quarter(*p) for R in J['cut'].values() for r in R for p in r} | set(J['ground']); fetch('SM_Streets_', want); T = streets(); print('paints missing:', [s for s in S if s not in PAINT or load(PAINT[s]) is None] + [s for s in F if load(FLAT[s]) is None], '| street pieces not in the map:', sorted(q for q in {quarter(sum(p[0] for p in r) / len(r), sum(p[1] for p in r) / len(r)) for R in J['cut'].values() for r in R} | set(J['ground']) if q not in T and int(q[1:7]) < 490000)); print('shapes', len(J['meshes']), 'rows', sum(map(len, J['rows'].values())), 'squares to stand', len(by_km()), 'to lay', len({k[:4] + k[7:12] for k in J['ground']}), 'rings to cut', {k: len(v) for k, v in J['cut'].items()}, 'old posts out', {k: len(v) for k, v in J['take'].items()}, 'left open', len(J['open']))
def dump():
    """near_a_signals.json: the streets (and the islands of today) under and round my flat pieces"""
    import w9_r27 as r; r.dump('signals', data()['boxes'], words=('SM_Streets_',), also=('T4_Islands_',))
def dump_drop():
    """near_a_signals_drop.json: all ground round the kerbs that are to be dropped (after cut(): the numbers of the faces must be the ones of now)"""
    import w9_r27 as r; r.dump('signals_drop', [[min(p[0] for p in z['ring']) - 80, min(p[1] for p in z['ring']) - 80, max(p[0] for p in z['ring']) + 80, max(p[1] for p in z['ring']) + 80] for z in data()['drop']], words=('SM_Streets_', 'SM_Verges_', 'SM_Gardens_', 'SM_Walk_'))
def cut_drop():
    import w9_r27 as r; r.cut('signals_drop')
def heights():
    """signals_rows_now.json: every post, light and box on the ground that is there now (more than 60 cm off, or nothing there: the planned height stays).  All pieces of one post get one height"""
    import w9_r27 as r; J = json.load(open(os.path.join(HERE, 'signals.json'))); z = r.tracer(60.0); Z = {}; kept = []; d = []
    for R in J['rows'].values():
        for q in R:
            k = (q[0], q[1])
            if k not in Z:
                g = z(q[0], q[1], q[2]); g = None if g is None else g - (3.0 if 'SM_Walk_E' in z.on else 0.0)          # the walking mesh follows the visible ground within about 5 cm: a little deeper
                if g is None: kept.append([round(x) for x in k]); Z[k] = 0.0
                else: Z[k] = g - q[2]; d.append(Z[k])
            q[2] = round(q[2] + Z[k], 2)
    p = os.path.join(HERE, 'signals_rows_now.json'); json.dump(dict(stamp=J['stamp'], rows=J['rows']), open(p + '.t', 'w'), separators=(',', ':')); os.replace(p + '.t', p); d.sort(); print('rows done', len(Z), 'posts', 'moved by %.0f to %.0f cm, middle %.1f' % (d[0], d[-1], d[len(d) // 2]) if d else '', '| planned height kept', len(kept), kept[:8])
def bollards():
    """the lit bollards of today's islands (T4 islands) that stand where my middle islands lie now: up onto them"""
    import w9_r27 as r; P = data().get('lift', []); z = r.tracer(60.0, ('T4_Signal_islands_',)); n = m = 0; unreal.WorldPartitionBlueprintLibrary.load_actors([d.guid for d in w9.descs('T4 islands')])
    for a in ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or not a.get_actor_label().startswith('T4 islands'): continue
        for c in a.get_components_by_class(w9.ISM):
            sm = c.get_editor_property('static_mesh')
            if not sm or 'Bollard' not in sm.get_name(): continue
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True); p = t.translation
                if not any(abs(p.x - x) < 40 and abs(p.y - y) < 40 for x, y in P): continue
                g = z(p.x, p.y, p.z); n += 1
                if g is not None and abs(g - p.z) > .3: a.modify(); c.modify(); t.translation = unreal.Vector(p.x, p.y, g); c.update_instance_transform(i, t, True, True, True); m += 1
    print('bollards on my islands', n, 'of', len(P), 'moved', m)
def newest(name):
    b, i = None, 1
    while E.does_asset_exist(H + '/' + name + ('_v%d' % i if i > 1 else '')): b = H + '/' + name + ('_v%d' % i if i > 1 else ''); i += 1
    return b, i
def mesh(name, D, paints, nanite, home, solid=True):
    """D {slot: (triangles, uv)}; (p1 - p0) x (p2 - p0) in the file's own numbers points to the side one sees; home: origin at the first corner, else the piece's own"""
    b, i = newest(name); p = H + '/' + name + ('_v%d' % i if i > 1 else ''); K = [k for k in D if D[k][0]]; o = D[K[0]][0][0][0] if home else (0., 0., 0.); dm = unreal.DynamicMesh(); V3, V2, IV = unreal.Vector, unreal.Vector2D, unreal.IntVector; nt = 0
    if not E.does_directory_exist(H): E.make_directory(H)
    for s, k in enumerate(K):
        V, N, U, T = [], [], [], []
        for q, t in enumerate(D[k][0]):
            a, c, d = t; e1 = [c[j] - a[j] for j in range(3)]; e2 = [d[j] - a[j] for j in range(3)]; n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = sum(x * x for x in n) ** .5
            if l < 1e-6: continue
            n = V3(*[x / l for x in n]); j = len(V); u = D[k][1][q] if D[k][1] else [(r[0] / 100, r[1] / 100) for r in t]
            for r in (0, 2, 1): V.append(V3(t[r][0] - o[0], t[r][1] - o[1], t[r][2] - o[2])); N.append(n); U.append(V2(*u[r]))
            T.append(IV(j, j + 1, j + 2))
        nt += len(T); b_ = unreal.GeometryScriptSimpleMeshBuffers(); [b_.set_editor_property(x, v) for x, v in (('vertices', V), ('normals', N), ('uv0', U), ('triangles', T))]; X.append_buffers_to_mesh(dm, b_, s)
    op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for a, v in (('enable_collision', solid), ('enable_nanite', nanite), ('enable_recompute_normals', False)):
        try: op.set_editor_property(a, v)
        except Exception as e: print(a, str(e)[:60])
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = load(p); [sm.set_material(i, paints[k]) for i, k in enumerate(K)]; b = sm.get_editor_property('body_setup')
    if solid and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    E.save_asset(p, False); return sm, o, K, nt
def kit():
    J = data(); P = {s: load(p) for s, p in PAINT.items()}; miss = [s for d in J['meshes'].values() for s in d if P.get(s) is None]; n = 0
    if miss: print('NOT made: paints missing', sorted(set(miss))); return
    for name, d in J['meshes'].items(): sm, o, K, nt = mesh(name, {k: (v['t'], v['uv']) for k, v in d.items()}, P, True, False); n += nt
    print('kit done', len(J['meshes']), 'shapes', n, 'faces')
def ringed(R, x, y):
    c = False; j = len(R) - 1
    for i in range(len(R)):
        if (R[i][1] > y) != (R[j][1] > y) and x < (R[j][0] - R[i][0]) * (y - R[i][1]) / (R[j][1] - R[i][1]) + R[i][0]: c = not c
        j = i
    return c
def cut(tag=None):
    """old white lines (give-way lines and stop lines on the way out of signal junctions, middle dashes under the new zigzags), studs and blister paving on the wrong side of the four new islands, out of the street pieces; the road under them is whole"""
    tag = tag or time.strftime('si%H%M'); J = data(); B = {}; [B.setdefault(q, []).append((r, what)) for what, RR in J['cut'].items() for r in RR for q in {quarter(*p) for p in r}]; fetch('SM_Streets_', set(B)); T = streets(); L = {T[q]: R for q, R in B.items() if q in T}; W = os.path.join(HERE, 'signals_dump.json')
    if not L: print('NOT cut: no street piece found'); return
    cr.dump({l: [(min(p[0] for p in r) - 5, min(p[1] for p in r) - 5, max(p[0] for p in r) + 5, max(p[1] for p in r) + 5) for r, what in R] for l, R in L.items()}, W); D = json.load(open(W)); out = {}; n = {}
    for l, v in D.items():
        g = {}
        for i, k, p in v['tris']:
            k = str(k); kind = next((w for w in J['cut'] if k.startswith(w)), None)
            if kind is None: continue
            x, y = sum(q[0] for q in p) / 3, sum(q[1] for q in p) / 3
            if any(what == kind and ringed(r, x, y) for r, what in L[l]): g[str(i)] = []; n[kind] = n.get(kind, 0) + 1
        if g: out[l] = dict(asset=v['asset'], n=v['n'], gone=g)
    print('faces of old lines, studs and paving', n, 'in', len(out), 'pieces; planned about', J.get('cut_faces'))
    if not n: print('cut done 0 (nothing left to cut)'); return
    if sum(n.values()) > 2 * sum(J.get('cut_faces', {}).values()) + 200: print('NOT cut: many more faces than planned, look first'); return
    cr.apply(out, tag); print('cut done', sum(n.values()))
def lay():
    """islands (solid) and flat pieces (stop lines, zigzags, studs, blister paving, red surfacing), two meshes for a kilometre square, lines and kerbs in the paints that the street pieces of that square wear"""
    J = data(); G = {}
    if 'ground' not in J['_have']: print('NOT laid: first dump() and w9_signals_pc.settle()'); return
    old = [a for a in ea().get_all_level_actors() if a.get_actor_label().startswith(('T4_Signal_islands_', 'T4_Signal_lines_'))]; n = 0; m_ = 0
    for q, P in J['ground'].items():
        k = 'E%d_N%d' % (int(q[1:7]) // 1000, int(q[9:15]) // 1000)
        for s, t in P.items(): G.setdefault((k, s in RAISED), {}).setdefault(s, []).extend(t)
    fetch('SM_Streets_', set(J['ground'])); T = streets()
    for a in old: ea().destroy_actor(a)
    for (k, up), D in sorted(G.items()):
        S = {}
        for q, l in T.items():
            if q[1:4] == k[1:4] and q[9:12] == k[6:9]:
                for s, m in j5.slots(l).items():
                    if m and s not in S: S[s] = m
        P = {s: load(FLAT[s]) if s in FLAT else S.get(s.replace('drop_', 'g_')) or load(w5.GROUND.get(s.replace('drop_', 'g_')) or w5.GROUND['g_footpath']) for s in D}; nm = ('Signal_islands_' if up else 'Signal_lines_') + k; sm, o, K, nt = mesh('SM_' + nm, {s: (t, None) for s, t in D.items()}, P, False, True, up); a = ea().spawn_actor_from_object(sm, unreal.Vector(*o)); a.set_actor_label('T4_' + nm + ('_SM_Walk' if up else '')); a.set_folder_path(FOLD)          # SM_Walk in the label: so every script of ours finds these islands when it looks downwards
        a.static_mesh_component.set_collision_profile_name('BlockAll' if up else 'NoCollision'); n += nt; m_ += 1
        if not up: a.static_mesh_component.set_editor_property('cast_shadow', False)
        try: a.set_editor_property('is_spatially_loaded', False)
        except Exception as e: print('spatially loaded:', str(e)[:80])
    print('laid', m_, 'pieces', n, 'faces')
def volume(label, rows):
    """rows [(mesh, [[x, y, z, yaw]])]: one volume with its own graph (after w9_inside.volume)"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); home = H + '/Graphs'; T, V, Ro = unreal.Transform, unreal.Vector, unreal.Rotator
    for a in list(ea().get_all_level_actors()):
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label() == label: ea().destroy_actor(a)
    if not E.does_directory_exist(home): E.make_directory(home)
    nm = 'G_%s_%s' % (label.replace(' ', '_'), time.strftime('%H%M%S')); graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []
    for sm, R in rows:
        Q = []
        for i, r in enumerate(R): q = unreal.PCGPoint(); q.set_editor_property('transform', T(location=V(r[0], r[1], r[2]), rotation=Ro(roll=0.0, pitch=0.0, yaw=r[3]), scale=V(1, 1, 1))); q.set_editor_property('density', 1.0); q.set_editor_property('seed', i + 1); Q.append(q); A.append(r[:3])
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', True), ('instance_end_cull_distance', FAR)): t.setp(d, k_, v_)
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); P, Q, Z = zip(*A); x0, x1, y0, y1 = min(P) - 900, max(P) + 900, min(Q) - 900, max(Q) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, V((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(FOLD); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
    vol.set_actor_scale3d(V(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 700) / max(ext.z, 1e-3))); c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True); return len(A)
def stand(i0, i1):
    if 'rows' not in data()['_have']: print('NOT placed: first heights()'); return
    S = by_km(); K = list(S)[i0:i1]; n = 0; M = {m: newest(m)[0] for k in K for m in S[k]}; none = [m for m, p in M.items() if p is None]
    if none: print('NOT placed: shapes missing', none); return
    for k in K: n += volume(WORD + k, [(load(M[m]), R) for m, R in S[k].items()])
    print('things', n, 'in', len(K), 'squares of', len(S))
def take():
    """the generator's own signal posts (all green, one light each, 37 of them in the road)"""
    J = data()['take']; S = {quarter(*p) for v in J.values() for p in v}; fetch(' kit ', S); out = {}
    for a in ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or ' kit ' not in a.get_actor_label(): continue
        for c in a.get_components_by_class(w9.ISM):
            m = c.get_editor_property('static_mesh'); nm = m.get_name() if m else ''
            if nm not in J: continue
            R = []
            for i in range(c.get_instance_count()):
                q = c.get_instance_transform(i, True).translation
                if any(abs(q.x - x) < 60 and abs(q.y - y) < 60 for x, y in J[nm]): R.append(i)
            if R: a.modify(); c.modify(); c.remove_instances(R); out[nm] = out.get(nm, 0) + len(R)
    print('taken out', out, 'of', {k: len(v) for k, v in J.items()})
def count():
    fetch_ = unreal.WorldPartitionBlueprintLibrary; fetch_.load_actors([d.guid for d in w9.descs(WORD)]); S = {WORD + k: sum(map(len, v.values())) for k, v in by_km().items()}; bad = {}; n = 0
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not l.startswith(WORD): continue
        q = sum(c.get_instance_count() for c in a.get_components_by_class(w9.ISM)); n += q
        if q != S.pop(l, None): bad[l] = q
    print('things', n, 'not as planned', bad if not S else {**bad, **{k: 'not there' for k in S}})
def look(): print([(a.get_actor_label(), a.static_mesh_component.get_editor_property('static_mesh').get_name()) for a in ea().get_all_level_actors() if a.get_actor_label().startswith(('T4_Signal_islands_', 'T4_Signal_lines_'))])
