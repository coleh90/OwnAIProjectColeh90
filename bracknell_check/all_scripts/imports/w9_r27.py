"""Common tools for everything of 27 December that is not a single building (islands, town centre, stations' lamps, route from Opladen Way to Market Street, hedges, cars, plants).   Map v4.3.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET (only against a pretend editor that holds a copy of the map: next/int_rows).
Heights: the pieces were built on an older copy of the ground.  What is LAID (paving, kerbs, lines, islands) is moved by w9_settle.py on the PC between dump() and lay();  what STANDS in rows (posts, benches, hedges, plants) gets its height here by a trace when it is placed: down()."""
import unreal, json, gzip, os, sys, math, time, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path[:0] = [p for p in (HERE, os.path.join(UP, 'render_jobs'), os.path.join(UP, 'w1'), os.path.join(UP, 'w2'), os.path.join(UP, 'unreal_scripts_r16')) if p not in sys.path]
import w9_put as w9, cuts_r1 as cr
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; load = unreal.load_asset; ea = w9.ea; ISM = w9.ISM; T3 = '/Game/Bracknell_v3/Town_v4_3'; R27 = os.path.join(HERE, 'r27')
# whatever is solid and really ground: the town's walking mesh, and the new ground of today
SOLID = ('SM_Walk', 'T4_Islands_', 'T4_Opladen_islands', 'T4_Busgate', 'T4_Bus_link', 'T4_Centre_', 'T4_R27_', 'T4_Junction5_ground', 'T4_David_Lloyd_road', 'CoralReef', 'Platforms', 'Lexicon_streets', 'Braccan_Walk_and_Union_Square', 'Braccan_Walk_two_dark', 'Union_Square_east_side', 'Union_Square_west_side', 'The_Deck_empty', 'Princess_Square_Braccan_Walk_paving', 'Princess_Square_Terrace', 'Princess_Square_Step', 'Princess_Square_North_step', 'T4_Forest_End', 'T4_Medical_centre_slabs', 'T4_Site_', 'T4_In_')
def J(n):
    p = os.path.join(R27, n) if os.path.exists(os.path.join(R27, n)) else os.path.join(HERE, n)
    return json.loads(gzip.open(p).read()) if p.endswith('.gz') else json.load(open(p))
def scan(*f): unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(list(f), True)
def newest(p):
    """the newest of p, p_v2, p_v3 ... and the first free name"""
    b, i = None, 1
    while E.does_asset_exist(p + ('_v%d' % i if i > 1 else '')): b = p + ('_v%d' % i if i > 1 else ''); i += 1
    return b, p + ('_v%d' % i if i > 1 else '')
def fetch(word, squares):
    """loads the pieces of the map whose label holds `word` and ends in one of these squares"""
    W = unreal.WorldPartitionBlueprintLibrary; g = [d.guid for d in (W.get_actor_descs() or []) if word in str(d.label) and any(str(d.label).endswith(q) for q in squares)]
    if g: W.load_actors(g)
    return len(g)
def quarter(x, y): return (int((488000 + x / 100) // 250) * 250, int((168000 - y / 100) // 250) * 250)
def q6(x, y): return 'E%06d_N%06d' % quarter(x, y)
def km(x, y): return 'E%d_N%d' % ((488000 + x / 100) // 1000, (168000 - y / 100) // 1000)
# ---------------------------------------------------------------- heights
def tracer(limit=60.0, only=None):
    """z(x, y, planned height) = height of the ground there (only: words of the labels that count, instead of SOLID)"""
    SL = unreal.SystemLibrary; w = cr.world(); V = unreal.Vector; Q = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; D = unreal.DrawDebugTrace.NONE; skip = [a for a in ea().get_all_level_actors() if isinstance(a, unreal.PCGVolume)]
    def z(x, y, z0):
        top = z0 + limit
        for _ in range(9):
            h = SL.line_trace_single(w, V(x, y, top), V(x, y, z0 - limit), Q, True, skip, D, True)
            if not h: return None
            q = h.to_tuple(); l = q[9].get_actor_label() if q[9] else ''; g = q[4].z
            if any(k in l for k in only or SOLID) and not ('T4_Site_' in l and abs(g - z0) > 25): z.on = l; return g
            top = g - .5
        return None
    z.on = ''; return z
def down(R, limit=60.0, sink=0.0, z=None):
    """rows [[x, y, z, ...]] on the ground that is really there; more than 60 cm away from the planned height, or nothing under it: the planned height stays, and the number of the row is told"""
    z = z or tracer(limit); out = []; kept = []
    for i, r in enumerate(R):
        g = z(r[0], r[1], r[2])
        if g is None: kept.append(i); out.append(list(r))
        else: out.append([r[0], r[1], round(g - sink, 2), *r[3:]])
    return out, kept
def rows_down(file, key='rows', limit=60.0, walk=3.0):
    """the rows {mesh: [[x, y, z, yaw ...]]} of a file in r27 on the ground that is there now; `walk`: so many cm deeper where only the walking mesh tells the height (it follows the visible ground within about 5 cm)"""
    D = J(file); z = tracer(limit); n = 0; K = []; d = []
    for m, R in D[key].items():
        for i, r in enumerate(R):
            g = z(r[0], r[1], r[2]); n += 1
            if g is None: K.append((m, round(r[0]), round(r[1]))); continue
            g -= walk if 'SM_Walk_E' in z.on else 0.0; d.append(g - r[2]); r[2] = round(g, 2)
    p = os.path.join(R27, file); json.dump(D, open(p + '.t', 'w'), separators=(',', ':')); os.replace(p + '.t', p); d.sort(); print('rows done', n, 'moved by %.0f to %.0f cm, middle %.1f' % (d[0], d[-1], d[len(d) // 2]) if d else '', '| planned height kept', len(K), K[:8])
def told(name, R, D, kept):
    k_ = set(kept); d = sorted(b[2] - a[2] for i, (a, b) in enumerate(zip(R, D)) if i not in k_); print(name, len(R), 'on the ground, moved by', '%.0f to %.0f cm, middle %.0f' % (d[0], d[-1], d[len(d) // 2]) if d else 'nothing', '| planned height kept', len(kept), [[round(R[i][0]), round(R[i][1])] for i in kept[:6]])
# ---------------------------------------------------------------- meshes
def mesh(path, parts, paints, nanite=True, solid=True, both=False, own=True):
    """parts {slot: {'t': triangles, 'uv': ..} or {'p', 'n', 'u'} (flat lists, Unreal's own turning) or [triangles]}; in 't' the vector (p1 - p0) x (p2 - p0) points to the side one sees;  own: the piece has its own zero, else the zero goes to its first corner"""
    p = newest(path)[1]; d_ = path.rsplit('/', 1)[0]; dm = unreal.DynamicMesh(); V3, V2, IV = unreal.Vector, unreal.Vector2D, unreal.IntVector; nt = 0; K = []; o = (0., 0., 0.)
    if not E.does_directory_exist(d_): E.make_directory(d_)
    for s, d in parts.items():
        t = d if isinstance(d, list) else d.get('t'); V, N, U, F = [], [], [], []
        if t is None:
            P, n_, u_ = d['p'], d['n'], d['u']; m = len(P) // 3; V = [V3(P[3 * j], P[3 * j + 1], P[3 * j + 2]) for j in range(m)]; N = [V3(n_[3 * j], n_[3 * j + 1], n_[3 * j + 2]) for j in range(m)]; U = [V2(u_[2 * j], u_[2 * j + 1]) for j in range(m)]; F = [IV(j, j + 1, j + 2) for j in range(0, m, 3)]
        else:
            uv = d.get('uv') if isinstance(d, dict) else None
            if t and not K and not own: o = tuple(t[0][0])
            for q, c in enumerate(t):
                a, b, e = c; e1 = [b[j] - a[j] for j in range(3)]; e2 = [e[j] - a[j] for j in range(3)]; n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = math.sqrt(sum(x * x for x in n))
                if l < 1e-6: continue
                w = uv[q] if uv else [(r[0] / 100, r[1] / 100) for r in c]
                for g, O in ((1, (0, 2, 1)), (-1, (0, 1, 2)))[:2 if both else 1]:
                    j = len(V); k = V3(*[g * x / l for x in n]); V += [V3(c[r][0] - o[0], c[r][1] - o[1], c[r][2] - o[2]) for r in O]; N += [k] * 3; U += [V2(*w[r]) for r in O]; F.append(IV(j, j + 1, j + 2))
        if not F: continue
        b_ = unreal.GeometryScriptSimpleMeshBuffers(); [b_.set_editor_property(a, v) for a, v in (('vertices', V), ('normals', N), ('uv0', U), ('triangles', F))]; X.append_buffers_to_mesh(dm, b_, len(K)); K.append(s); nt += len(F)
    op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for a, v in (('enable_collision', solid), ('enable_nanite', nanite), ('enable_recompute_normals', False)):
        try: op.set_editor_property(a, v)
        except Exception as e: print(a, str(e)[:60])
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = load(p); [sm.set_material(i, paints[k]) for i, k in enumerate(K)]; b = sm.get_editor_property('body_setup')
    if solid and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if nanite:
        try: ns = sm.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', True); sm.set_editor_property('nanite_settings', ns)
        except Exception as e: print('nanite', str(e)[:80])
    E.save_asset(p, False); return sm, o, K, nt
def stand(sm, o, label, folder, solid=True, shadow=True, yaw=0.0):
    """one actor; an older one of this label goes"""
    for a in list(ea().get_all_level_actors()):
        if a.get_actor_label() == label: ea().destroy_actor(a)
    a = ea().spawn_actor_from_object(sm, unreal.Vector(*o), unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw)); a.set_actor_label(label); a.set_folder_path(folder); c = a.static_mesh_component; c.set_editor_property('cast_shadow', shadow); c.set_collision_profile_name('BlockAll' if solid else 'NoCollision')
    try: a.set_editor_property('is_spatially_loaded', False)
    except Exception as e: print('spatially loaded:', str(e)[:80])
    return a
def wears(square):
    """{slot: paint} of the town's own ground pieces in this kilometre square 'E487_N168' (streets first, then verges and gardens)"""
    e, n = square[1:4], square[6:9]; D = {}; L = cr.actors()
    for w in ('SM_Streets_', 'SM_Verges_', 'SM_Gardens_', 'SM_Paint_'):
        for l, a in L.items():
            if w + 'E' + e in l and '_N' + n in l:
                c = a.static_mesh_component; sm = c.get_editor_property('static_mesh')
                for i, k in enumerate(sm.get_editor_property('static_materials')): D.setdefault(str(k.get_editor_property('material_slot_name')).split('.')[0], c.get_material(i))
    return {k: v for k, v in D.items() if v}
KITS = tuple('/Game/Bracknell_v3/Houses/Houses_%s_20261225/Kit/' % q for q in ('town20', 'town8', 'town10t', 'town12', 'town19', 'town7', 'pye10', 'forest9')) + ('/Game/Bracknell_v3/Bins_v1_20261226/Kit/', '/Game/Bracknell_v3/Trees/Trees_v3_special_20261225/Meshes/', '/Game/Bracknell_v3/Trees/Trees_v2b_20261224/Meshes/', T3 + '/Wood_edges_20261227/', T3 + '/Playgrounds_20261227/')
def shapes(names):
    """{name: mesh} for shapes the town has: as the loaded volumes wear them, else from the kits' own folders"""
    names = set(names); M = {}
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.PCGVolume):
            for c in a.get_components_by_class(ISM):
                m = c.get_editor_property('static_mesh')
                if m and m.get_name() in names: M.setdefault(m.get_name(), m)
    for n in names - set(M):
        p = next((q + n for q in KITS if E.does_asset_exist(q + n)), None)
        if p: M[n] = load(p)
    return M
def unplace(word):
    """takes every actor away whose label begins like this (only ours)"""
    assert word.startswith(('T4_R27_', 'T4 r27 ')), word; n = 0
    for a in list(ea().get_all_level_actors()):
        if a.get_actor_label().startswith(word): ea().destroy_actor(a); n += 1
    print('taken away', n, word)
# ---------------------------------------------------------------- many pieces
PUT = os.path.join(R27, 'put.json')
def volume(label, folder, home, out, cull=45000, note=True):
    """out [(mesh, [paint or None per slot] or None, shadow, [[x, y, z, yaw(, sx, sy, sz)]](, cull))]: one volume with its own graph (after w9_inside.volume, which was the pattern)"""
    t = importlib.import_module('import_town_into_unreal_2026-12-25_r10'); home = home + '/Graphs'; T, V, Ro = unreal.Transform, unreal.Vector, unreal.Rotator
    for a in list(ea().get_all_level_actors()):
        if isinstance(a, unreal.PCGVolume) and a.get_actor_label() == label: ea().destroy_actor(a)
    out = [q for q in out if q[3]]
    if not out: print(label, 'nothing to put'); return 0
    if not E.does_directory_exist(home): E.make_directory(home)
    base = nm = 'G_%s_%s' % (''.join(c if c.isalnum() else '_' for c in label), time.strftime('%H%M%S')); i = 1
    while E.does_asset_exist(home + '/' + nm): i += 1; nm = base + '_%d' % i
    graph = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nm, home, unreal.PCGGraph, unreal.PCGGraphFactory()); outn = graph.get_editor_property('output_node'); A = []
    for q_ in out:
        sm, mats, shadow, R = q_[:4]; cu = int(round(q_[4] if len(q_) > 4 else cull)); Q = []          # a whole number: that is what Unreal's int32 wants
        for i, r in enumerate(R): s = r[4:7] if len(r) >= 7 else (r[4],) * 3 if len(r) == 5 else (1, 1, 1); q = unreal.PCGPoint(); q.set_editor_property('transform', T(location=V(r[0], r[1], r[2]), rotation=Ro(roll=0.0, pitch=0.0, yaw=r[3]), scale=V(*s))); q.set_editor_property('density', 1.0); q.set_editor_property('seed', i + 1); Q.append(q); A.append(r[:3])
        r_ = graph.add_node_of_type(unreal.PCGCreatePointsSettings); nc, scp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); scp.set_editor_property('points_to_create', Q); scp.set_editor_property('coordinate_space', unreal.PCGCoordinateSpace.WORLD); scp.set_editor_property('cull_points_outside_volume', False)
        r_ = graph.add_node_of_type(unreal.PCGStaticMeshSpawnerSettings); ns, ssp = (r_[0], r_[1]) if isinstance(r_, tuple) else (r_, r_.get_settings()); ssp.set_editor_property('mesh_selector_type', unreal.PCGMeshSelectorWeighted.static_class()); sel = ssp.get_editor_property('mesh_selector_parameters'); e = unreal.PCGMeshSelectorWeightedEntry(); d = e.get_editor_property('descriptor'); d.set_editor_property('static_mesh', sm)
        for k_, v_ in (('affect_dynamic_indirect_lighting', False), ('affect_distance_field_lighting', False), ('cast_shadow', shadow), ('instance_end_cull_distance', cu)): t.setp(d, k_, v_)
        if mats and any(mats):
            try: d.set_editor_property('override_materials', [m if m else sm.get_material(i) for i, m in enumerate(mats)])
            except Exception as x: print('other colours refused:', sm.get_name(), str(x)[:120])
        e.set_editor_property('descriptor', d); e.set_editor_property('weight', 1); sel.set_editor_property('mesh_entries', [e]); graph.add_edge(nc, 'Out', ns, 'In'); graph.add_edge(ns, 'Out', outn, 'Out')
    E.save_asset(home + '/' + nm, only_if_is_dirty=False); P, Q, Z = zip(*A); x0, x1, y0, y1 = min(P) - 900, max(P) + 900, min(Q) - 900, max(Q) + 900; vol = ea().spawn_actor_from_class(unreal.PCGVolume, V((x0 + x1) / 2, (y0 + y1) / 2, (min(Z) + max(Z)) / 2)); vol.set_actor_label(label); vol.set_folder_path(folder); t.setp(vol, 'is_spatially_loaded', False); o, ext = vol.get_actor_bounds(False); s = vol.get_actor_scale3d()
    vol.set_actor_scale3d(V(s.x * (x1 - x0) / 2 / max(ext.x, 1e-3), s.y * (y1 - y0) / 2 / max(ext.y, 1e-3), s.z * max(1500.0, (max(Z) - min(Z)) / 2 + 700) / max(ext.z, 1e-3))); c = vol.get_component_by_class(unreal.PCGComponent); c.set_graph(graph); t.setp(c, 'generation_trigger', unreal.PCGComponentGenerationTrigger.GENERATE_ON_DEMAND); c.generate(True)
    if note: D = json.load(open(PUT)) if os.path.exists(PUT) else {}; D[label] = len(A); json.dump(D, open(PUT, 'w'))
    return len(A)
def count(word):
    """does every volume of ours hold as many pieces as were put into it?  (a later job: the pieces come a moment after generate)"""
    W = unreal.WorldPartitionBlueprintLibrary; W.load_actors([d.guid for d in w9.descs(word)]); D = {k: v for k, v in (json.load(open(PUT)) if os.path.exists(PUT) else {}).items() if k.startswith(word)}; bad = {}; n = v = 0
    for a in ea().get_all_level_actors():
        l = a.get_actor_label()
        if not isinstance(a, unreal.PCGVolume) or not l.startswith(word): continue
        q = sum(c.get_instance_count() for c in a.get_components_by_class(ISM)); n += q; v += 1
        if q != D.pop(l, None): bad[l] = q
    print('volumes', v, 'pieces', n, 'not as planned', {**bad, **{k: 'not there' for k in D}})
# ---------------------------------------------------------------- old things out
def ringed(R, x, y, grow=0.0):
    c = near = False; j = len(R) - 1
    for i in range(len(R)):
        ax, ay, bx, by = R[j][0], R[j][1], R[i][0], R[i][1]
        if grow: dx, dy = bx - ax, by - ay; t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy + 1e-9))); near = near or math.hypot(x - ax - t * dx, y - ay - t * dy) < grow
        if (by > y) != (ay > y) and x < (ax - bx) * (y - by) / (ay - by) + bx: c = not c
        j = i
    return c or near
def take(L, reach=60.0, words=(' kit ',)):
    """L {mesh name: [[x, y]]}: pieces of the town's kit volumes at these places go (names of coloured kinds count too: SM_Car_hatch__blue for SM_Car_hatch)"""
    S = {'E%d_N%d' % quarter(*p[:2]) for v in L.values() for p in v}; [fetch(w, S) for w in words]; out = {}; miss = {(k, i) for k, v in L.items() for i in range(len(v))}
    for a in ea().get_all_level_actors():
        if not isinstance(a, unreal.PCGVolume) or not any(w in a.get_actor_label() for w in words): continue
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh'); nm = m.get_name() if m else ''; k = nm if nm in L else nm.split('__')[0]
            if k not in L: continue
            R = []
            for i in range(c.get_instance_count()):
                q = c.get_instance_transform(i, True).translation
                for j, p in enumerate(L[k]):
                    if abs(q.x - p[0]) < reach and abs(q.y - p[1]) < reach: R.append(i); miss.discard((k, j)); break
            if R: a.modify(); c.modify(); c.remove_instances(R); out[nm] = out.get(nm, 0) + len(R)
    print('taken out', out, 'of', {k: len(v) for k, v in L.items()}, '| not found', [(k, [round(q) for q in L[k][i][:2]]) for k, i in sorted(miss)][:12])
def sweep(rings, grow=0.0, starts=None, spare=('SM_Street_Lamp', 'SM_Street_BusStop', 'SM_Street_Shelter'), trees=0.0, words=(' kit ',)):
    """pieces of the town's kit volumes whose foot lies in one of the rings go (starts: only names that begin like this); trees: also trees, whose stem stands no farther than so many cm outside (0 = inside, None = no trees)"""
    B = [(r, min(q[0] for q in r), min(q[1] for q in r), max(q[0] for q in r), max(q[1] for q in r)) for r in rings]; S = set(); out = {}
    for r, x0, y0, x1, y1 in B:
        for e in range(int((488000 + x0 / 100) // 250) * 250, int(488000 + x1 / 100) + 1, 250): S |= {'E%d_N%d' % (e, n) for n in range(int((168000 - y1 / 100) // 250) * 250, int(168000 - y0 / 100) + 1, 250)}
    [fetch(w, S) for w in words]
    for a in ea().get_all_level_actors():
        l = a.get_actor_label(); tr = ' trees E' in l and trees is not None
        if not isinstance(a, unreal.PCGVolume) or not (tr or any(w in l for w in words)): continue
        g = (trees or 0.0) if tr else grow; o, e = a.get_actor_bounds(False); N = [q for q in B if o.x - e.x < q[3] + g and o.x + e.x > q[1] - g and o.y - e.y < q[4] + g and o.y + e.y > q[2] - g]
        if not N: continue
        for c in a.get_components_by_class(ISM):
            m = c.get_editor_property('static_mesh'); nm = m.get_name() if m else ''
            if not nm or nm.startswith(spare) or (starts and not tr and not nm.startswith(starts)): continue
            R = [i for i in range(c.get_instance_count()) for t in (c.get_instance_transform(i, True).translation,) if any(q[1] - g < t.x < q[3] + g and q[2] - g < t.y < q[4] + g and ringed(q[0], t.x, t.y, g) for q in N)]
            if R: a.modify(); c.modify(); c.remove_instances(R); out[nm] = out.get(nm, 0) + len(R)
    print('swept out', sum(out.values()), dict(sorted(out.items(), key=lambda q: -q[1])[:14]))
# ---------------------------------------------------------------- the ground
def dump(name, boxes, words=('SM_Streets_', 'SM_Verges_', 'SM_Gardens_', 'SM_Walk_', 'SM_Paint_'), also=()):
    """near_a_<name>.json: the faces of the town's ground pieces that touch one of the boxes (x0, y0, x1, y1); also = parts of other labels (hand-made ground)"""
    S = set(); t = time.time()
    for x0, y0, x1, y1 in boxes:
        for e in range(int((488000 + x0 / 100) // 250) * 250, int(488000 + x1 / 100) + 1, 250): S |= {'E%06d_N%06d' % (e, n) for n in range(int((168000 - y1 / 100) // 250) * 250, int(168000 - y0 / 100) + 1, 250)}
    [fetch(w, S) for w in words]; want = {}
    for l, a in cr.actors().items():
        if not (any(w in l for w in words) and l.startswith(('T4_', 'T4c_', 'T4n_')) or any(w in l for w in also)) or l.startswith('T4_R27_'): continue
        o, e = a.get_actor_bounds(False); b = [q for q in boxes if o.x - e.x < q[2] and o.x + e.x > q[0] and o.y - e.y < q[3] and o.y + e.y > q[1]]
        if b: want[l] = b
    print(name, len(want), 'pieces'); f = os.path.join(HERE, 'near_a_%s.json' % name); K = sorted(want); tmp = f + '.part'
    with open(f + '.t', 'w') as h:          # three pieces at a time: never more than those lie in the memory as lists
        h.write('{')
        for i in range(0, len(K), 3):
            cr.dump({k: want[k] for k in K[i:i + 3]}, tmp); s = open(tmp).read().strip()[1:-1].strip()
            if s: h.write((', ' if h.tell() > 1 else '') + s)
        h.write('}')
    os.path.exists(tmp) and os.remove(tmp); os.replace(f + '.t', f); print(name, 'dump done', round(time.time() - t), 's')
def cut(name, tag=None):
    """takes the faces of r27/<name>_cut.json (made on the PC by w9_r27_pc.py from the dump) out of the map's pieces: cut copies, only the actors of v4.3 wear them"""
    D = J(name + '_cut.json'); D = {k: v for k, v in D.items() if v['gone']}; tag = tag or name[:3] + time.strftime('%H%M%S')
    if not D: print('cut done 0'); return
    cr.apply(D, tag); print('cut done', sum(len(v['gone']) for v in D.values()), {k[-24:]: len(v['gone']) for k, v in D.items()})
def lay(name, ground, home, folder, paints=None, solid=True, shadow=True, nanite=False, both=False, spare=None):
    """ground {slot: triangles or {'t', 'uv'}} in world cm -> one piece a kilometre square 'T4_R27_<name>_E487_N168', in the paints which the town's own ground wears there; paints {slot: path} for what the town has not; spare {slot: paint} for what this square has not"""
    import w5_put4 as w5; w5g = w5.GROUND; G = {}; paints = paints or {}; n = 0; unplace('T4_R27_%s_E' % name)
    for s, d in ground.items():
        t = d['t'] if isinstance(d, dict) else d; uv = d.get('uv') if isinstance(d, dict) else None
        for i, c in enumerate(t):
            k = km(sum(p[0] for p in c) / 3, sum(p[1] for p in c) / 3); g = G.setdefault(k, {}).setdefault(s, dict(t=[], uv=[])); g['t'].append(c)
            if uv: g['uv'].append(uv[i])
    for k, D in sorted(G.items()):
        e, m = int(k[1:4]) * 1000, int(k[6:9]) * 1000; fetch('SM_', {'E%06d_N%06d' % (e + a, m + b) for a in range(0, 1000, 250) for b in range(0, 1000, 250)}); S = {**(spare or {}), **wears(k)}; P = {s: (load(paints[s]) if s in paints else S.get(s) or (load(w5g[s]) if s in w5g else None)) for s in D}; miss = [s for s in D if P[s] is None]
        if miss: print('NOT laid', k, 'no paint', miss, 'the town wears', sorted(S)[:20]); return
        sm, o, K, nt = mesh('%s/SM_R27_%s_%s' % (home, name, k), {s: dict(t=d['t'], uv=d['uv'] or None) for s, d in D.items()}, P, nanite, solid, both, False); stand(sm, o, 'T4_R27_%s_%s%s' % (name, k, '_SM_Walk' if solid else ''), folder, solid, shadow); n += nt          # SM_Walk in the label: so every other script of ours finds this ground when it looks downwards
    print('laid', name, len(G), 'pieces', n, 'faces')
def missing(P): return [p for p in P if load(p) is None]
