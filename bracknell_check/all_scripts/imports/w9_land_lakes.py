"""Beds for the lakes, ponds and brooks of map v4.3: the town's own grass and soil under the water are cut away, a bed is laid (shallow muddy margin, dark silt with leaves further in), and the water sheets take the new water paint.   Open editor, nobody playing.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET (tried against a pretend editor: next/land/fake_lakes.py).
    import w9_land_lakes as k;   k.check()   k.near(0, 12) ... (until it says "near done")   -> stage near_a_lakes_*.json, cloud: python3 next/land/lake_cut.py <folder>, commit land\\lakes_cut.json and land\\lakes_lay.json.gz
    k.cut('k1', 0, 10) ... (until "cut done")   k.lay(0, 20) ...   k.sheets()   k.count()        undo: k.back()  and  k.uncut()
Data: land\\lakes.json (106 waters: outline, level, the box of ground to read).  Paints: w9_land_paints.py (windowless) makes MI_T43_lake / _pond / _brook; the beds use paints the town has.
What stays as it is: the water sheets' shapes and levels (T4_Water_E.._N..), the walking sheet (one still walks over a pond as before, not on its bed), paths, kerbs and drives at the bank."""
import gzip, json, os, sys, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w1_put as w1, cuts_r1 as cr
E = unreal.EditorAssetLibrary; X = unreal.GeometryScript_MeshEdits; load = unreal.load_asset; MAP = 'Bracknell_v4_3_Landscape2m'; D = os.path.join(HERE, 'land'); T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Lakes_20261227'; T4 = '/Game/Bracknell_v3/Town_v4_1/Ground/MI/MI_T4_'
PAINT = dict(bed_mud=T4 + 'tr_earth', bed_gravel=T4 + 'tr_gravel', bed_silt=T3 + '/Ground/MI/MI_T43_g_woodfloor_damp', lake=H + '/MI_T43_lake', pond=H + '/MI_T43_pond', brook=H + '/MI_T43_brook')
OLD_WATER = T3 + '/Water_20261226/M_T43_Pond'; FOLDER = 'Town v4/Water beds'
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def world():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); assert w.get_name() == MAP, w.get_name()
    assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'somebody is playing'; return w
def waters(): return json.load(open(os.path.join(D, 'lakes.json')))['waters']
def laid(): return json.loads(gzip.open(os.path.join(D, 'lakes_lay.json.gz')).read())
def ground():
    """the town's own ground pieces that hold grass, soil and woodland floor, with their boxes"""
    R = []
    for a in ea().get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor) and 'SM_Verges' in a.get_actor_label(): o, e = a.get_actor_bounds(False); R.append((a.get_actor_label(), o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y))
    return R
def want():
    """{ground piece: [boxes of the waters on it]}, and the waters that have no ground piece at all"""
    G = ground(); R = {}; none = []
    for w in waters():
        b = w['box']; L = [g[0] for g in G if g[1] < b[2] and g[3] > b[0] and g[2] < b[3] and g[4] > b[1]]
        if not L: none.append(w['id'])
        for l in L: R.setdefault(l, []).append(b)
    return R, none
def check():
    world(); R, none = want(); W = waters(); miss = [k for k, p in PAINT.items() if load(p) is None]; S = {a.get_actor_label() for a in ea().get_all_level_actors() if a.get_actor_label().startswith('T4_Water_')}; need = sorted({w['sheet'] for w in W if w.get('sheet')})
    print('paints missing: %s | waters %d | ground pieces to read %d | waters without a ground piece: %s | water sheets in the map %d, of ours not there: %s | old water paint there: %s' % (miss, len(W), len(R), none[:8], len(S), [s for s in need if s not in S][:6], load(OLD_WATER) is not None))
def near(a=0, b=12):
    """reads the faces of ground pieces a..b under and round the waters (cuts_r1.dump) -> near_a_lakes_<a>.json beside this file; call again with the next numbers until it says near done"""
    world(); R, none = want(); L = sorted(R); part = L[a:b]
    if part: cr.dump({l: R[l] for l in part}, os.path.join(HERE, 'near_a_lakes_%03d.json' % a))
    print('near: ground pieces %d to %d of %d read; %s' % (a, min(b, len(L)), len(L), 'near done' if b >= len(L) else 'go on with near(%d, %d)' % (b, b + (b - a))))
def wake():
    """loads the town's ground pieces under and round the waters that are in the map but not loaded just now (World Partition), so that they can be read and cut"""
    world(); W_ = unreal.WorldPartitionBlueprintLibrary; r = W_.get_actor_descs(); r = r[1] if isinstance(r, tuple) else r; have = {g[0] for g in ground()}; B = [w['box'] for w in waters()]; g = []
    for d in r or []:
        l = str(d.label)
        if 'SM_Verges' not in l or l in have: continue
        m = d.bounds
        if any(m.min.x < b[2] and m.max.x > b[0] and m.min.y < b[3] and m.max.y > b[1] for b in B): g.append(d.guid)
    if g: W_.load_actors(g)
    print('ground pieces loaded before %d, woken now %d' % (len(have), len(g)))
def stale(J):
    """ground pieces of the cut list that are no longer the mesh that was read (somebody else has cut them since), and those that carry this cut already"""
    A = cr.actors(); old = []; done = []
    for l, d in J.items():
        a = A.get(l)
        if a is None: old.append(l + ' (not loaded)'); continue
        sm = a.static_mesh_component.get_editor_property('static_mesh'); p = sm.get_path_name()
        if p != d['asset']: (done if p.split('.')[0].startswith(cr.HOME) and J[l].get('tag') and p.split('.')[0].endswith('__' + J[l]['tag']) else old).append(l); continue
        if cr.opened(sm).get_triangle_count() != d['n']: old.append(l)
    return old, done
def cut(tag='k1', a=0, b=10 ** 6):
    """takes grass, soil and woodland floor out inside every water's cut outline (the cloud's lakes_cut.json), ground pieces a..b.  All or nothing: if one piece is not the mesh that was read, NOTHING is cut and it says which"""
    world(); f = os.path.join(D, 'lakes_cut.json'); J = json.load(open(f)); mark = os.path.join(D, 'lakes_cut_done.json'); M = json.load(open(mark)) if os.path.exists(mark) else {}
    for l in J: J[l]['tag'] = M.get(l)
    old, done = stale(J)
    if old: print('NOT cut: %d ground pieces are not the meshes that were read: %s; read them again (near) and run lake_cut.py again' % (len(old), old[:6])); return
    part = [l for l in sorted(J)[a:b] if l not in done]
    if part: cr.apply({l: {k: v for k, v in J[l].items() if k != 'tag'} for l in part}, tag)
    for l in part: M[l] = tag
    json.dump(M, open(mark, 'w')); n = len([l for l in J if l in M]); print('cut: ground pieces %d to %d of %d, faces %d, with this cut already %d; %s' % (a, min(b, len(J)), len(J), sum(len(J[l]['gone']) for l in part), len(done), 'cut done' if n >= len(J) else 'go on with cut(%r, %d, %d)' % (tag, b, b + (b - a))))
def uncut():
    """gives every ground piece of the cut list its mesh from before the cut again"""
    world(); J = json.load(open(os.path.join(D, 'lakes_cut.json'))); A = cr.actors(); n = 0; mark = os.path.join(D, 'lakes_cut_done.json')
    for l, d in J.items():
        a = A.get(l); sm = load(d['asset'].split('.')[0])
        if a is None or sm is None: continue
        c = a.static_mesh_component
        if c.get_editor_property('static_mesh').get_path_name() != d['asset']: ov = list(c.get_editor_property('override_materials')); a.modify(); c.modify(); c.set_static_mesh(sm); c.set_editor_property('override_materials', ov); n += 1
    if os.path.exists(mark): os.remove(mark)
    print('ground pieces with their old mesh again', n, 'of', len(J))
def mesh(name, parts, nanite=True):
    """parts {paint: triangles in world cm}; seen from above; no collision (one walks on the walking sheet as before); returns mesh, origin, paints"""
    if not E.does_directory_exist(H): E.make_directory(H)
    p = H + '/' + name
    if E.does_asset_exist(p): E.delete_asset(p)
    K = [k for k in parts if parts[k]]; o = parts[K[0]][0][0]; dm = unreal.DynamicMesh()
    for i, k in enumerate(K):
        V, N, U, F = [], [], [], []
        for t in parts[k]:
            a, c, d = t; e1 = [c[j] - a[j] for j in range(3)]; e2 = [d[j] - a[j] for j in range(3)]; n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; l = max(1e-9, sum(x * x for x in n) ** .5); n = [x / l for x in n]; I = (0, 2, 1)
            if n[2] < 0: I = (0, 1, 2); n = [-x for x in n]          # as w1_put.mesh: every face looks up
            j = len(V)
            for r in I: V.append(unreal.Vector(t[r][0] - o[0], t[r][1] - o[1], t[r][2] - o[2])); N.append(unreal.Vector(*n)); U.append(unreal.Vector2D(t[r][0] / 100, t[r][1] / 100))
            F.append(unreal.IntVector(j, j + 1, j + 2))
        b = unreal.GeometryScriptSimpleMeshBuffers(); [b.set_editor_property(x, v) for x, v in (('vertices', V), ('normals', N), ('uv0', U), ('triangles', F))]; X.append_buffers_to_mesh(dm, b, i)
    op = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    for a, b in (('enable_collision', False), ('enable_nanite', nanite), ('enable_recompute_normals', True)):
        try: op.set_editor_property(a, b)
        except Exception as e: print(a, str(e)[:60])
    unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm, p, op); sm = load(p); E.save_asset(p, False); return sm, o, K
def lay(a=0, b=20):
    """beds a..b (in the order of lakes_lay.json.gz): one mesh for each water"""
    world(); J = laid(); ids = sorted(k for k in J if k[0] != '_'); miss = [k for k in ('bed_mud', 'bed_gravel', 'bed_silt') if load(PAINT[k]) is None]
    if miss: print('paints missing:', miss); return
    old = {x.get_actor_label(): x for x in ea().get_all_level_actors() if x.get_actor_label().startswith(('T4_Bed_', 'T4_Water_new_'))}; n = f = 0
    for i in ids[a:b]:
        d = J[i]; sm, o, K = mesh('SM_Bed_' + i[2:], d['parts']); w1.stand(sm, o, K, {k: load(PAINT[k]) for k in K}, d['label'], FOLDER, False, False, old); n += 1; f += d['faces']
        if d.get('sheet'):          # a water that had no sheet yet
            m = load(PAINT[d['paint']]) or load(OLD_WATER); sm, o, K = mesh('SM_Water_' + i[2:], dict(water=d['sheet']), nanite=False); w1.stand(sm, o, K, dict(water=m), 'T4_Water_new_' + i[2:], 'Town v4/Water', False, False, old)
    print('beds %d to %d of %d laid, faces %d; %s' % (a, min(b, len(ids)), len(ids), f, 'all beds laid' if b >= len(ids) else 'go on with lay(%d, %d)' % (b, b + (b - a))))
def sheets(new=True):
    """the old water sheets take the new water (or, new=False, the old paint again).  Only sheets all of whose waters have a bed in the map: clear water over grass would look worse than before"""
    world(); J = laid(); A = {x.get_actor_label(): x for x in ea().get_all_level_actors()}; W = waters(); n = 0; left = []
    for s, kind in sorted(J['_sheets'].items()):
        a = A.get(s); need = [w['id'] for w in W if w.get('sheet') == s]; lack = [i for i in need if 'T4_Bed_' + i[2:] not in A]
        if a is None or (new and lack): left.append((s, len(lack))); continue
        m = load(PAINT[kind]) if new else load(OLD_WATER)
        if m is None: left.append((s, 'no paint')); continue
        c = a.static_mesh_component; a.modify(); c.modify(); c.set_material(0, m); n += 1
    print('sheets painted %d of %d with %s; left as they were: %s' % (n, len(J['_sheets']), 'the new water' if new else 'the old paint', left[:8]))
def count():
    world(); J = laid(); A = {x.get_actor_label() for x in ea().get_all_level_actors() if x.get_actor_label().startswith('T4_Bed_')}; plan = {J[k]['label'] for k in J if k[0] != '_'}
    print('beds in the map %d, planned %d; not as planned %s' % (len(A), len(plan), {k: v for k, v in dict(missing=sorted(plan - A)[:6], strange=sorted(A - plan)[:6]).items() if v}))
def back():
    """takes the beds out again and gives the sheets their old paint; uncut() gives the ground its meshes from before the cut (cuts_r1 works on copies named ..__<tag>: the meshes before are still in the project)"""
    world(); n = 0
    for x in list(ea().get_all_level_actors()):
        if x.get_actor_label().startswith(('T4_Bed_', 'T4_Water_new_')): n += bool(ea().destroy_actor(x))
    sheets(False); print('beds taken out', n)
