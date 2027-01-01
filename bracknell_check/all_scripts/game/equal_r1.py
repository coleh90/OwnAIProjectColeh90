"""The map made equal to the two newest sets, whatever stood there before: every home, ground piece, walking mesh, landmark and lamp is compared with the sets' own lists, and only what differs is changed.  A second run that finds nothing to do is the proof that the map is complete.     Claude, 25 December 2026, for Project Bracknell.
Measured the same evening beside the owner's open Unreal: the surfaces one only looks at filled 10 GB as long as they had collisions, so new ones never get any; and nothing of the town takes part in Unreal's own path finding.
In my second editor, through the small scripts equal_pieces, equal_places and round5_volumes (render_jobs/round_job.py)."""
import csv, json, math, os, re, time, unreal, round3 as r3
m = r3.m; HERE = os.path.dirname(os.path.abspath(__file__)); SETS = json.load(open(os.path.join(HERE, 'newest_sets.json')))          # {"south": "town17", "north": "town_n6", "volumes_south": [...], "volumes_north": [...]}
_mf = os.path.join(os.path.dirname(HERE), 'render_jobs', 'most.txt'); MOST = int(open(_mf).read()) if os.path.exists(_mf) else 3500000; S = dict(left=-1); LOOK = ('streets', 'verges', 'gardens', 'paint', 'forest'); SKIP = {'T4n_SM_Stops_E487250_N170750', 'T4_SM_Stops_E487250_N170750'}
RX = re.compile(r'T4[nc]?_SM_')
def tags(): return (SETS['south'], SETS['north'])
def use(tag): m.S['tag'] = tag; t = m.town(); return t, t.read_json(), m.px()
def path(o): return unreal.SystemLibrary.get_path_name(o).split('.')[0] if o else ''
def wanted(sides=('south', 'north')):
    """label -> (mesh, the set's entry, folder)"""
    W = {}
    for tag in [SETS[q] for q in sides]:
        t, J, p = use(tag)
        for sub, D in (('Meshes', J['tiles']), ('Ground', J.get('ground', {}))):
            for k, q in D.items():
                if q['file'] and m.inside(q) and p + '_' + k not in SKIP: W[p + '_' + k] = (m.home(t, q) + '/%s/%s' % (sub, k), q, 'Town v4/' + ('Homes' if sub == 'Meshes' else 'Ground/' + q['kind'].capitalize()))
    return W
def soft(a):
    c = a.static_mesh_component
    if str(c.get_collision_profile_name()) != 'NoCollision': a.modify(); c.modify(); c.set_collision_profile_name('NoCollision'); return 1
    return 0
def calm(a):
    c = a.static_mesh_component
    if c.get_editor_property('can_ever_affect_navigation'): a.modify(); c.modify(); c.set_editor_property('can_ever_affect_navigation', False); return 1
    return 0
def pieces(sides=('south', 'north')):
    """so many triangles at a time and then a fresh start of the editor: each new mesh is worked out once when it is first loaded, and that memory only comes back when the editor closes"""
    m.in_new(); m.crow() if tuple(sides) == ('crow',) else m.north(); W = wanted(sides); RX_ = re.compile({('south',): r'T4_SM_', ('north',): r'T4n_SM_', ('crow',): r'T4c_SM_'}.get(tuple(sides), r'T4n?_SM_')); A = {l: a for l, a in m.labels().items() if RX_.match(l)}; walk = {re.search(r'E\d+_N\d+', l).group(0) for l, w in W.items() if w[1].get('kind') == 'walk'}; Q = []; over = [l for l in A if l not in W]
    for l, (p, q, f) in W.items():
        a = A.get(l)
        if a is None or path(a.static_mesh_component.get_editor_property('static_mesh')) != p: Q.append((q['triangles'], l, p, q, f, a))
    Q.sort(key=lambda z: -z[0]); n = new = tris = s = c = 0; miss = []
    if len(over) > 60: raise RuntimeError('more than 60 pieces would go, that is not right: %s' % sorted(over)[:12])
    if over: m.say('   too many: %s' % sorted(over)[:12])
    for l in over: m.eas().destroy_actor(A[l])
    for tr, l, p, q, f, a in Q:
        if tris and tris + tr > MOST: continue
        sm = unreal.load_asset(p)
        if sm is None: miss.append(l); continue
        if a is None:
            a = m.stand(sm, l, f, q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm'], q.get('kind') != 'paint'); new += 1; A[l] = a
            if q.get('kind') == 'walk': m.unseen(a)
        else: a.modify(); a.static_mesh_component.modify(); a.static_mesh_component.set_static_mesh(sm)
        tris += tr; n += 1
    for l, a in A.items():
        if l in over: continue
        q = W[l][1]; g = re.search(r'E\d+_N\d+', l)
        if q.get('kind') in LOOK and g and g.group(0) in walk: s += soft(a)
        c += calm(a)
    k = m.save_some(); S['left'] = len(Q) - n - len(miss)
    m.say('equal, ' + ' and '.join(sides) + ': %d wanted, %d differed, %d put in (%d of them new), %d triangles, %d too many taken out, collisions off %d, path finding off %d, files saved %d, not imported %d %s; LEFT %d' % (len(W), len(Q), n, new, tris, len(over), s, c, k, len(miss), miss[:4], S['left']))
def places():
    """the landmarks of the newest southern set: any mesh that is not from the right folder goes, what is missing comes"""
    import places_r10 as p
    m.in_new(); m.north(); t, J, _ = use(SETS['south']); p.use(SETS['south']); n = 0; F = {k: '/Game/Bracknell_v3/Landmarks/Places_%s_20261225' % (q.get('same') or SETS['south']) for k, q in p.S['J'].items()}
    for l, a in list(m.labels().items()):
        if not l.startswith('T4_Place_'): continue
        k = l[9:].split('_')[0]; w = path(a.static_mesh_component.get_editor_property('static_mesh')) if hasattr(a, 'static_mesh_component') else ''
        if k not in F or not w.startswith(F[k] + '/'): m.eas().destroy_actor(a); n += 1
    m.say('landmarks: %d meshes of older sets taken out; folders %s' % (n, {k: v.split('Places_')[1].split('_')[0] for k, v in F.items()}))
    m.save_some()          # else the names of those just taken out still count as there (25 Dec, 23:52: 201 were missing)
    for _ in m.places(): pass
    want = {'T4_Place_%s_%s' % (k, str(a).split('.')[-1]) for k, q in p.S['J'].items() for f in q['files'].values() for a in m.EAL.list_assets(F[k] + '/Meshes/' + os.path.splitext(f)[0], recursive=False)}; have = {l for l in m.labels() if l.startswith('T4_Place_')}
    m.say('landmarks wanted: %d, missing %d %s, too many %d %s' % (len(want), len(want - have), sorted(want - have)[:3], len(have - want), sorted(have - want)[:3]))
    c = sum(calm(a) for l, a in m.labels().items() if l.startswith('T4_Place_') and hasattr(a, 'static_mesh_component')); m.say('landmarks stand: %d; path finding off %d' % (sum(l.startswith('T4_Place_') for l in m.labels()), c)); m.save_some()
def lamps():
    """lamps indoors and in the subways: those that stand right stay"""
    m.in_new(); m.north(); W = {}
    for tag in tags():
        t, J, _ = use(tag)
        for f in [q['lights'] for k, q in J['tiles'].items() if q.get('lights') and m.inside(q)] + list(J.get('lights_more', [])):
            for r in csv.DictReader(open(os.path.join(t.SRC, f), newline='', encoding='utf-8')): W['T4_Lamp_' + r['name']] = (float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm']))
    n = 0; A = {l: a for l, a in m.labels().items() if l.startswith('T4_Lamp_')}
    for l, a in A.items():
        v = a.get_actor_location(); w = W.get(l)
        if w is None or math.dist((v.x, v.y, v.z), w) > 1.0: m.eas().destroy_actor(a); n += 1
    m.say('lamps: %d wanted, %d stood there, %d of them taken out' % (len(W), len(A), n))
    for tag in tags():
        use(tag)
        for _ in m.lamps(): pass
    m.say('lamps stand: %d' % sum(l.startswith('T4_Lamp_') for l in m.labels())); m.save_some()
def solid():
    m.in_new()
    for _ in m.solid(): pass
    m.save_some()
def volumes():
    """the volumes of windows, plants, cars and trees that any of the sets since the last round changes: each made once, from the newest set"""
    m.in_new(); m.north(); J = []
    for side in ('south', 'north'):
        U = set()
        for tag in SETS['volumes_' + side]: use(tag); m.S['anew_of'] = ''; U |= set(m.anew())
        if SETS.get('all_trees'): use(SETS[side]); U |= {l for l in m.names() if l.startswith(m.px() + ' trees ')} | {m.px() + ' trees E%d_N%d' % q for q in m.SQUARES if (q[1] >= 170000) == (m.px() == 'T4n')}          # the tree lists changed everywhere (trunks off the pavements, 25 Dec, 23:50)
        J.append((SETS[side], U))
    return J
