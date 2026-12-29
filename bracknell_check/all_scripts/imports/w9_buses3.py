"""The buses' day c3 and the one net of moving cars c3 (27 December 2026).   Claude, for Project Bracknell.   NOT RUN YET (tried in next/stage_test's strict pretend editor).
Beside it in w3: live_buses_c3.py, buses_worker_c3.py, buses_c3\\ (live = 24 hours of buses, traffic = ten car files and their net, cars_out3.json = parked cars in the way, list.json = sizes and sums of all of them).
The stage does it all:   import go_all as g;  g.run('buses3')          and back:  g.run('buses3_back')
By hand, in the open editor, nobody playing:   import w9_buses3 as b;   b.check()   b.files()   -> windowless buses_worker_c3.py (log workers\\buses_c3.txt)   -> b.on()   b.script()   b.cars()   b.parked()   b.state()   -> save.        b.back() takes all of it back.
Every step may be run again: what is done already is left alone.  What was there before is written down in w3\\buses_c3_was.json at the first run."""
import unreal, os, sys, json, shutil, hashlib, math, re
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); R16 = os.path.join(B, 'unreal_scripts_r16'); sys.path[:0] = [p for p in (HERE, R16) if p not in sys.path]
D = os.path.join(HERE, 'buses_c3'); LIVE = os.path.join(B, 'buses_live_c3', 'live'); CARS = os.path.join(B, 'traffic_c1', 'traffic'); CARS0 = os.path.join(B, 'traffic_c1', 'traffic_before_c3'); WAS = os.path.join(HERE, 'buses_c3_was.json')
PLAYER = 'Live buses player'; MAP = '/Game/Maps/Bracknell_v4_3_Landscape2m'
SCRIPTS = (os.path.join(R16, 'walk_r7.py'), os.path.join(R16, 'ride_r1.py'), os.path.join(HERE, 'walk_r7_look.py'))          # they read which hours exist, and the words on the buses, from the day's own folder
def was(): return json.load(open(WAS, encoding='utf-8')) if os.path.exists(WAS) else {}
def note(**k): d = was(); d.update(k); open(WAS + '.tmp', 'w', encoding='utf-8').write(json.dumps(d)); os.replace(WAS + '.tmp', WAS)
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def listed(): return json.load(open(os.path.join(D, 'list.json'), encoding='utf-8'))
def same(a, b): return os.path.exists(b) and os.path.getsize(a) == os.path.getsize(b) and sha(a) == sha(b)
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def player(): return [a for a in ea().get_all_level_actors() if isinstance(a, unreal.LevelSequenceActor) and a.get_actor_label() == PLAYER]
def check():
    """are all files here and whole, and is what they go into there"""
    L = listed(); bad = [f for f, (h, n) in L.items() if not os.path.exists(os.path.join(D, *f.split('/'))) or os.path.getsize(os.path.join(D, *f.split('/'))) != n or sha(os.path.join(D, *f.split('/'))) != h]; no = [p for p in (os.path.join(CARS, 'traffic_net.bin'), SCRIPTS[0], SCRIPTS[1]) if not os.path.exists(p)]
    print('files', len(L), 'missing or broken:', bad[:8], '| not there on this computer:', no, '| buses play', [a.get_sequence().get_path_name().split('.')[0] for a in player()]); return not bad and not no
def files():
    """the hour files into B\\buses_live_c3\\live (beside c1's and c2's)"""
    os.makedirs(LIVE, exist_ok=True); n = 0; new = False
    for f in sorted(listed()):
        if not f.startswith('live/'): continue
        a, b = os.path.join(D, *f.split('/')), os.path.join(LIVE, f.split('/')[-1])
        if not same(a, b): shutil.copyfile(a, b + '.tmp'); os.replace(b + '.tmp', b); n += 1; new = True
    m = os.path.join(LIVE, 'made_in_unreal.json')
    if new and os.path.exists(m): os.remove(m)          # other data than the sequences were made of: the worker makes them afresh
    print('hour files brought', n, 'of', sum(f.startswith('live/') for f in listed()), 'to', LIVE)
def on():
    """the player of the buses plays c3 from now on"""
    import live_buses_c3 as LB
    P = [a.get_sequence() for a in player()]; P = [q.get_path_name().split('.')[0] for q in P if q]
    if 'sequence' not in was() and P and not P[0].startswith(LB.DEST): note(sequence=P[0])
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([LB.DEST], True); LB.DRY_RUN = False; LB.MAP = MAP; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name(); assert w == MAP.split('/')[-1], 'another map is open: ' + w
    print('buses', str(LB.on('08:00', any_map=True))[:300])
    for a in player(): print('  %s plays %s' % (a.get_actor_label(), a.get_sequence().get_path_name()))
def script():
    """the game's scripts read the day's own folder; the scripts as they were stay beside them as <name>_before_c3.py"""
    left = 0
    for p in SCRIPTS:
        if not os.path.exists(p): print(os.path.basename(p), 'is not here'); continue
        s = open(p, encoding='utf-8').read(); t = re.sub(r"'buses_live_c[12]'", "'buses_live_c3'", s); n = len(re.findall(r"'buses_live_c[12]'", s))
        if n: q = p[:-3] + '_before_c3.py'; shutil.copy2(p, q); open(p + '.tmp', 'w', encoding='utf-8', newline='').write(t); os.replace(p + '.tmp', p)
        left += t.count("'buses_live_c3'") == 0; print(os.path.basename(p), 'places changed', n, 'c3 stands in it', t.count("'buses_live_c3'"))
    print('scripts without c3:', left)
def forget():
    """the traffic script keeps its files in the memory of this editor: read them afresh at the next Play"""
    m = sys.modules.get('traffic_r1'); S = getattr(m, 'S', None)
    if S is None: return 'not loaded'
    o = S.get('on', True)
    try: m.off()
    except Exception as e: print('  (cars: %r)' % (e,))
    S.update(on=o, net=None, veh=None, label=None, shown={}, cand={}, scan=[], scan_i=0); return 'forgotten'
def cars():
    """the ten car files and their net change place; the files as they were stay in traffic_c1\\traffic_before_c3"""
    os.makedirs(CARS0, exist_ok=True); n = 0; F = sorted(f.split('/')[-1] for f in listed() if f.startswith('traffic/')); New = {f: os.path.join(D, 'traffic', f) for f in F}
    for f in F:                                   # first every old file is kept, then the new ones go in: files and net belong together
        b, k = os.path.join(CARS, f), os.path.join(CARS0, f)
        if os.path.exists(b) and not os.path.exists(k) and not same(New[f], b): shutil.copyfile(b, k + '.tmp'); os.replace(k + '.tmp', k)
    for f in F:
        b = os.path.join(CARS, f)
        if not same(New[f], b): shutil.copyfile(New[f], b + '.tmp'); os.replace(b + '.tmp', b); n += 1
    print('car files changed', n, 'of', len(F), '| right now', sum(same(New[f], os.path.join(CARS, f)) for f in F), 'of', len(F), '| kept', len(os.listdir(CARS0)), '| in the memory:', forget())
def _volumes(P):
    """the kit volumes in whose squares the points (Unreal cm) lie, loaded"""
    W = unreal.WorldPartitionBlueprintLibrary; want = set()
    for x, y in P:
        for e in (-1, 1):
            for f in (-1, 1): X, Y = 488000 + x / 100 + e, 168000 - y / 100 + f; want |= {'E%d_N%d' % (X // 250 * 250, Y // 250 * 250), 'E%d_N%d' % (X // 1000, Y // 1000), 'E%d_N%d' % (X // 1000 * 1000, Y // 1000 * 1000)}
    want |= {re.sub(r'E(\d{6})_N', r'E0\1_N', q) for q in want}; Q = [d for d in (W.get_actor_descs() or []) if ' kit ' in ' ' + str(d.label) + ' ' and str(d.label).split(' ')[-1] in want]
    if Q: W.load_actors([d.guid for d in Q])
    L = {str(d.label) for d in Q}; return [a for a in ea().get_all_level_actors() if a.get_actor_label() in L]
def _num(t): p, r, s = t.translation, t.rotation.rotator(), t.scale3d; return [round(v, 4) for v in (p.x, p.y, p.z, r.roll, r.pitch, r.yaw, s.x, s.y, s.z)]
def parked():
    """parked cars where buses now stand or drive leave the map (every piece of them); written down for back()"""
    R = json.load(open(os.path.join(D, 'cars_out3.json'), encoding='utf-8')); gone = was().get('parked', []); hit = set(); n = 0
    for a in _volumes([(r['x'], r['y']) for r in R]):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property('static_mesh'); k = m.get_name() if m else ''
            if 'Car_' not in k: continue
            I = []
            for i in range(c.get_instance_count()):
                t = c.get_instance_transform(i, True); p = t.translation; h = [j for j, r in enumerate(R) if abs(p.x - r['x']) < 45 and abs(p.y - r['y']) < 45 and abs(p.z - r['z']) < 200]
                if h:
                    I.append(i); hit.add(h[0]); g = [a.get_actor_label(), c.get_name(), m.get_path_name().split('.')[0], _num(t)]
                    if g not in gone: gone.append(g)
            if I: note(parked=gone); a.modify(); c.modify(); c.remove_instances(I); n += len(I)          # (written down first: a stop in the middle loses nothing)
    there = {j for j, r in enumerate(R) if any(abs(g[3][0] - r['x']) < 45 and abs(g[3][1] - r['y']) < 45 for g in gone)}; print('parked cars out now', len(hit), 'pieces', n, '| out in all', len(there), 'of', len(R), '| never found', [(round(R[j]['x']), round(R[j]['y'])) for j in range(len(R)) if j not in there][:6])
def state():
    """everything as it should be?"""
    import live_buses_c3 as LB
    p = os.path.join(LIVE, 'made_in_unreal.json'); H = json.load(open(p))['hours'] if os.path.exists(p) else []; M = json.load(open(os.path.join(LIVE, 'live_buses.json'), encoding='utf-8')) if os.path.exists(os.path.join(LIVE, 'live_buses.json')) else {}; P = [a.get_sequence().get_path_name().split('.')[0] for a in player() if a.get_sequence()]; F = [f.split('/')[-1] for f in listed() if f.startswith('traffic/')]; c = sum(same(os.path.join(D, 'traffic', f), os.path.join(CARS, f)) for f in F); s = [os.path.basename(q) for q in SCRIPTS if os.path.exists(q) and "'buses_live_c3'" not in open(q, encoding='utf-8').read()]
    ok = len(H) == len(M.get('hours', {})) > 0 and P == [LB.DEST + '/LS_Buses_Day'] and c == len(F) and not s; print('hours made', len(H), 'of', len(M.get('hours', {})), '| player', P, '| car files right', c, 'of', len(F), '| scripts still old', s, '|', 'ALL RIGHT' if ok else 'NOT YET RIGHT'); return ok
def back():
    """the day, the car files, the scripts and the parked cars as they were before (the sequences of c3 stay in the project, unused)"""
    d = was(); done = []
    for p in SCRIPTS:
        if os.path.exists(p):
            s = open(p, encoding='utf-8').read(); o = 'buses_live_c2' if 'Buses_day_c2' in d.get('sequence', '') else 'buses_live_c1'
            if "'buses_live_c3'" in s: open(p + '.tmp', 'w', encoding='utf-8', newline='').write(s.replace("'buses_live_c3'", "'%s'" % o)); os.replace(p + '.tmp', p); done.append(os.path.basename(p))
    n = 0
    for f in sorted(os.listdir(CARS0)) if os.path.isdir(CARS0) else []:
        if f.endswith('.bin'): shutil.copyfile(os.path.join(CARS0, f), os.path.join(CARS, f + '.tmp')); os.replace(os.path.join(CARS, f + '.tmp'), os.path.join(CARS, f)); n += 1
    if d.get('sequence'):
        q = unreal.load_asset(d['sequence'])
        for a in player():
            if q: a.modify(); a.set_sequence(q)
    G = d.get('parked', []); k = 0
    if G:
        A = {a.get_actor_label(): a for a in _volumes([(g[3][0], g[3][1]) for g in G])}; left = []
        for lab, cn, mp, t in G:
            a = A.get(lab); C = [c for c in (a.get_components_by_class(unreal.InstancedStaticMeshComponent) if a else []) if c.get_name() == cn and c.get_editor_property('static_mesh') and c.get_editor_property('static_mesh').get_path_name().split('.')[0] == mp]
            if not C: left.append([lab, cn, mp, t]); continue
            if any(abs(q.x - t[0]) < 1 and abs(q.y - t[1]) < 1 for q in (C[0].get_instance_transform(i, True).translation for i in range(C[0].get_instance_count()))): continue          # it never went
            a.modify(); C[0].modify(); C[0].add_instance(unreal.Transform(location=unreal.Vector(*t[:3]), rotation=unreal.Rotator(roll=t[3], pitch=t[4], yaw=t[5]), scale=unreal.Vector(*t[6:])), True); k += 1
        note(parked=left)
    print('back: scripts', done, '| car files', n, forget(), '| buses play', [a.get_sequence().get_path_name().split('.')[0] for a in player() if a.get_sequence()], '| parked pieces again', k, 'of', len(G))
