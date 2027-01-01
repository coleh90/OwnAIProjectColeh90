"""The town's 529 traffic lights change with the recording of the cars (job 30): traffic_r1 plays traffic_0800.bin, and lights_0800.bin beside it says what every light shows at which second.   30 December 2026, for Project Bracknell.
Plain Python 3.11, standard library only.

In the game, once a picture after TRAFFIC.tick:
    LIGHTS.in_step(w, TRAFFIC, RIDE._clock, dt)                    the cars' recording on the second of the moving buses: only then do buses have green, and cars wait behind them
    LIGHTS.tick(w, p, TRAFFIC.S['t'], TRAFFIC.S['label'])
    A time without a file of lights (0430, 2345 ...): they stand as they were built, as today.   LIGHTS.status() says what it sees.
Once in the editor, the town's map open, not while playing:
    import lights_r1 as L; L.prepare()     then save the map        (L.unprepare() takes it all out again)

How it works.  The heads in the town are fixed meshes with one lens lit in the mesh.  prepare() puts one actor "Live lights" beside them, made of the heads' own lenses: over the lens that is lit now
a dark cap that stays for good, and in front of every lens a second one that shines.  In the game nothing is made: a shining lens is shown, or hidden far under the ground, one call each, and only when a light within 200 m changes.
The six lights that are off get nothing and stay dark.
prepare() has only been rehearsed with a stand-in (test_lights.py): UNTESTED in the real editor."""
import array, bisect, json, math, os, struct, sys, time, zlib
try: import unreal
except ImportError: unreal = None

HERE = os.path.dirname(os.path.abspath(__file__))
def _find_file(name): return next((f for f in (os.path.join(d, name) for d in (os.path.join(HERE, 'traffic'), os.path.join(os.path.dirname(HERE), 'traffic'), HERE)) if os.path.isfile(f)), None)
LABEL = 'Live lights'; TAG = 'T5_traffic_lights'; FOLDER = 'Town v4/Traffic lights'; OWN = '/Game/Bracknell_v3/Town_v4_3/Live_lights_20261230'
FAR = 20000.0          # cm: every light this near the player is right
AGAIN = 30             # pictures between two looks at who is near (he may have moved on 15 m by then: looked for a little further than FAR)
MOST = 6               # lenses shown or hidden in one picture; a whole junction is through in three or four
HIDE_Z = -200000.0
LENS = ('red', 'amber', 'green'); LIT = {0: (0, 0, 0), 1: (1, 0, 0), 2: (1, 1, 0), 3: (0, 0, 1), 4: (0, 1, 0)}          # off, red, red with amber, green, amber
BUILT = {'SM_Sig_Head_Go': 3, 'SM_Sig_Head_Stop': 1}          # what a head shows as it was built; the rest are off
CELL = 5000.0
S = globals().get('S') or dict(on=True, world=None, heads=None, comps=None, fail=0, data={}, label=None, D=None, t_in=None, own=0.0, clock=0.0, t=0.0, groups={}, due=0.0, todo=[], frame=0, men=[], step=None)


# ------------------------------------------------------------------ files
def _read(path):
    b = open(path, 'rb').read()
    if b[:8] != b'BRKLITE1': raise RuntimeError('lights_r1: %s is no file of lights' % path)
    n = struct.unpack('<I', b[8:12])[0]; head = json.loads(b[12:12 + n].decode()); raw = zlib.decompress(b[12 + n:]); o = 0; A = {}
    for name, code, count in head['arrays']:
        a = array.array(code); size = a.itemsize * count; a.frombytes(raw[o:o + size]); o += size
        if sys.byteorder != 'little': a.byteswap()
        A[name] = a
    return head, A
def load(label):
    """what the lights show in this recording; None if there is no file for it"""
    if label not in S['data']:
        f = _find_file('lights_%s.bin' % label) if label else None
        if f: h, A = _read(f); g0 = A['g0']; S['data'][label] = dict(T=h['seconds'], start=h['clock'], of=A['head'], when=[[v * h['dt'] for v in A['t'][a:b]] for a, b in zip(g0, g0[1:])], what=[A['c'][a:b] for a, b in zip(g0, g0[1:])], num={g['id']: i for i, g in enumerate(h['groups'])})
        else: S['data'][label] = None
    return S['data'][label]
def _type(h): return h['mesh'].rsplit('_', 1)[0], h['mesh'][12:]          # SM_Sig_Head_Go, Go_W
def heads():
    """the lights of heads.json: [(x, y, z, yaw, type or None, its place among the lights of its type, what it was built to show)]"""
    if S['heads'] is None:
        n = {}; out = []
        for h in json.load(open(_find_file('heads.json'), encoding='utf-8')):
            q, k = _type(h); b = BUILT.get(q, 0)
            if b: n[k] = n.get(k, -1) + 1
            out.append((*h['at'], k if b else None, n[k] if b else -1, b))
        S['heads'] = out
    return S['heads']
def state(label, i, t):
    """what light i shows at second t of a recording: 0 off, 1 red, 2 red with amber, 3 green, 4 amber (for tests and for others who want to know)"""
    D = load(label)
    if D is None: return heads()[i][6]
    g = D['of'][i]; return D['what'][g][max(0, bisect.bisect_right(D['when'][g], t) - 1)]


# ------------------------------------------------------------------ once, in the editor
PAINTS = dict(red='/Game/Bracknell_v3/Town_v4_3/Rail_signals_20261228/MI_T43_rail_red', amber='/Game/Bracknell_v3/Town_v4_3/Rail_signals_20261228/MI_T43_rail_yellow', green='/Game/Bracknell_v3/Town_v4_3/Rail_signals_20261228/MI_T43_rail_green')          # the railway's lamps: they shine by day and less after dark
DARK = dict(red='red_off', amber='amber_off', green='green_off'); SLOTS = dict(red=('red_off', 'red_on'), amber=('amber_off',), green=('green_off', 'green_on')); CAP, FRONT = 1.2, 2.2          # cm the dark cap and the shining lens stand before the lens of the mesh
def _sub(a, b): return [a[k] - b[k] for k in range(3)]
def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def forward(tris, d, skirt=False):
    """the same faces d cm further out, the way they look; with a skirt: closed round the edge back to where they were"""
    n = [0.0, 0.0, 0.0]
    for t in tris: c = _cross(_sub(t[1], t[0]), _sub(t[2], t[0])); n = [n[k] + c[k] for k in range(3)]
    l = math.sqrt(sum(v * v for v in n)) or 1.0; n = [v / l * d for v in n]; go = lambda p: [p[k] + n[k] for k in range(3)]; out = [[go(p) for p in t] for t in tris]
    if skirt:
        key = lambda p: tuple(round(v, 2) for v in p); E = {}
        for t in tris:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): E[key(a), key(b)] = (a, b)
        for (a, b), (p, q) in E.items():
            if (b, a) not in E and a != b: out += [[p, q, go(q)], [p, go(q), go(p)]]
    return out
def parts(J):
    """the meshes that prepare() makes, out of the shapes of signals.json: {name: (triangles, paint)}, one set for each type of head"""
    out = {}
    for q, k in sorted({_type(h) for h in json.load(open(_find_file('heads.json'), encoding='utf-8'))}):
        if q not in BUILT: continue
        M = J['meshes'][q + k[k.index('_'):]]
        for c in LENS:
            s = next((s for s in SLOTS[c] if s in M), None)
            if s is None: raise RuntimeError('lights_r1: %s has no %s lens (slots %s)' % (q, c, sorted(M)))
            T = M[s]['t']; out['%s_%s' % (c, k)] = (forward(T, FRONT), PAINTS[c])
            if s.endswith('_on'): out['cap_%s' % k] = (forward(T, CAP, True), DARK[c])
    return out
def men(J, near=3000.0):
    """the boxes with a red man at the crossings that turn red by themselves: [(mesh, x, y, z, yaw, group)]"""
    f = next((f for f in (_find_file('lights_%s.bin' % q) for q in ('0800', '1400', '1730')) if f), None)
    if f is None: return []
    h, A = _read(f); W = [(set(g['approaches']), g['site'], g['id']) for g in h['groups'] if g['kind'] == 'walkers']; H = json.load(open(_find_file('heads.json'), encoding='utf-8')); P = [(q['at'][0], q['at'][1], i) for q in H for a, s, i in W if q['site'] == s and q['approach'] in a]; out = []
    for m, d in J['meshes'].items():
        if 'man_on' not in d: continue
        for x, y, z, yaw in J['rows'].get(m, ()):
            q = min(((x - a) ** 2 + (y - b) ** 2, i) for a, b, i in P)
            if q[0] < near * near: out.append((m, x, y, z, yaw, q[1]))
    return out
def _editor_only():
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('lights_r1: stop Play first')
def _where(x, y, z, yaw): return unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw), unreal.Vector(1.0, 1.0, 1.0))
def prepare(again=False, signals='w9_signals'):
    """UNTESTED in the real editor.  Makes the lenses (with w9_signals.mesh, out of its own signals.json) and puts the actor into the map, every lens as the town has it now.  Then save the map"""
    import importlib
    _editor_only(); eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); there = [a for a in eas.get_all_level_actors() if a.get_actor_label() == LABEL]
    if there and not again: print('lights_r1: "%s" is in the map already (prepare(again=True) makes it anew)' % LABEL); return 0
    [a.destroy_actor() for a in there]; sg = importlib.import_module(signals); J = sg.data(); P = parts(J); boxes = men(J); EAL = unreal.EditorAssetLibrary; paint = {n: unreal.load_asset(n if n.startswith('/') else sg.PAINT[n]) for n in {p for t, p in P.values()} | {'green_off'}}; miss = [n for n, m in paint.items() if m is None]
    if miss: raise RuntimeError('lights_r1: paints missing: %s' % miss)
    H = heads(); C = {n: [[q for q in H if q[4] == n.split('_', 1)[1]], None] for n in P}; was, sg.H = sg.H, OWN
    try:
        for n, (T, p) in P.items(): C[n][1] = sg.mesh('SM_Light_' + n, {'lens': (T, None)}, {'lens': paint[p]}, False, False, False)[0]
        for m in sorted({b[0] for b in boxes}): T = J['meshes'][m]['man_on']['t']; C['man_' + m[3:]] = [[b for b in boxes if b[0] == m], sg.mesh('SM_Light_man_' + m[3:], {'cap': (forward(T, .3, True), None), 'lens': (forward(T, .6), None)}, {'cap': paint['green_off'], 'lens': paint[PAINTS['green']]}, False, False, False)[0]]
    finally: sg.H = was
    a = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0.0, 0.0, 0.0)); a.set_actor_label(LABEL); a.set_folder_path(FOLDER); a.set_editor_property('is_spatially_loaded', False); a.set_editor_property('tags', [TAG])
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); root = sds.k2_gather_subobject_data_for_instance(a)[0]; lib = unreal.SubobjectDataBlueprintFunctionLibrary; hid = _where(0.0, 0.0, HIDE_Z, 0.0); n = 0
    for name, (R, sm) in sorted(C.items()):
        h, why = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=root, new_class=unreal.InstancedStaticMeshComponent, blueprint_context=None)); c = lib.get_object(sds.k2_find_subobject_data_from_handle(h)); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(sm); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        for k, v in dict(cast_shadow=False, instance_end_cull_distance=45000, affect_dynamic_indirect_lighting=False, affect_distance_field_lighting=False).items():
            try: c.set_editor_property(k, v)
            except Exception as e: print('lights_r1: could not set %s: %s' % (k, str(e)[:80]))
        kind = name.split('_')[0]; T = [hid] * len(R) if kind == 'man' else [_where(*q[:4]) if kind == 'cap' or LIT[q[6]][LENS.index(kind)] else hid for q in R]; c.add_instances(T, False, True); n += len(T)
    json.dump([[m, x, y, z, yaw, g] for m, x, y, z, yaw, g in boxes], open(os.path.join(HERE, 'lights_men.json'), 'w')); print('lights_r1: "%s" with %d parts and %d lenses, %d boxes with a man at crossings; save the map now' % (LABEL, len(C), n, len(boxes))); return len(C)
def unprepare():
    _editor_only(); n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if a.get_actor_label() == LABEL: a.destroy_actor(); n += 1
    print('lights_r1: %d actors taken out' % n); return n


# ------------------------------------------------------------------ in the game
def _begin(w, name):
    """a new game: the actor's parts by the names of their meshes; every light as it was built"""
    S.update(world=name, comps={}, D=None, label='', t_in=None, own=0.0, t=0.0, groups={}, due=0.0, todo=[], frame=0, men=[], fail=0); H = heads(); S['now'] = [LIT[q[6]] for q in H]; S['hid'] = _where(0.0, 0.0, HIDE_Z, 0.0); S['at'] = [None] * len(H); S['grid'] = {}
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w, TAG):
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property('static_mesh'); m = m.get_name() if m else ''
            if m.startswith('SM_Light_'):
                m = m[9:]; v = m.rsplit('_v', 1); S['comps'][v[0] if len(v) == 2 and v[1].isdigit() else m] = c
    for i, q in enumerate(H):
        if q[4]: S['grid'].setdefault((int(q[0] // CELL), int(q[1] // CELL)), []).append(i)
    if not S['comps']: S['fail'] = 9; unreal.log_warning('lights_r1: no actor "%s" in this map: run prepare() in the editor and save' % LABEL); return
    f = _find_file('lights_men.json'); M = json.load(open(f, encoding='utf-8')) if f else []; n = {}
    for m, x, y, z, yaw, g in M:
        k = 'man_' + m[3:]; j = n[k] = n.get(k, -1) + 1; i = len(S['now']); S['now'].append((0,)); S['at'].append(None); S['men'].append((x, y, z, yaw, k, j, g)); S['grid'].setdefault((int(x // CELL), int(y // CELL)), []).append(i)
def _who_is_near(x, y, t):
    """the lights within reach, by group; each group's place in its list of changes"""
    H = S['heads']; D = S['D']; far = FAR + 1500.0; n = len(H); G = {}; r = int(far // CELL) + 1; ci, cj = int(x // CELL), int(y // CELL); grid = S['grid']; f2 = far * far
    for i in range(ci - r, ci + r + 1):
        for j in range(cj - r, cj + r + 1):
            for k in grid.get((i, j), ()):
                q = H[k] if k < n else S['men'][k - n]; u = q[0] - x; v = q[1] - y
                if u * u + v * v < f2:
                    g = (D['of'][k] if k < n else D['num'].get(q[6], -1)) if D else -1 - k          # without a file every light is for itself
                    if D is None or g >= 0: G.setdefault(g, []).append(k)
    S['groups'] = G; _look(t, G)
def _look(t, G):
    """what the groups G show now, and when the next light within reach changes"""
    D = S['D']; now = S['now']; n = len(S['heads']); todo = S['todo']
    for g, L in G.items():
        c = D['what'][g][max(0, bisect.bisect_right(D['when'][g], t) - 1)] if D else None
        for i in L:
            want = (LIT[c] if D else LIT[S['heads'][i][6]]) if i < n else (1 if c == 3 else 0,)
            if now[i] != want and i not in todo: todo.append(i)
    if D:
        due = 1e9; W = D['when']
        for g in S['groups']:
            k = bisect.bisect_right(W[g], t)
            if k < len(W[g]) and W[g][k] < due: due = W[g][k]
        S['due'] = due
    else: S['due'] = 1e9
def _set(i, t):
    """light i as it should be now -> how many calls that took"""
    n = len(S['heads']); D = S['D']; now = S['now']
    if i < n: q = S['heads'][i]; want = LIT[state(S['label'], i, t)] if D else LIT[q[6]]; names = [c + '_' + q[4] for c in LENS]; k = q[5]
    else: q = S['men'][i - n]; g = D['num'].get(q[6], -1) if D else -1; want = (1 if g >= 0 and D['what'][g][max(0, bisect.bisect_right(D['when'][g], t) - 1)] == 3 else 0,); names = [q[4]]; k = q[5]
    if now[i] == want: return 0
    if S['at'][i] is None: S['at'][i] = _where(*q[:4])
    m = 0
    for j, (old, new) in enumerate(zip(now[i], want)):
        if old != new:
            c = S['comps'].get(names[j]); m += 1
            if c: c.update_instance_transform(k, S['at'][i] if new else S['hid'], True, True, True)
    now[i] = want; return m
def in_step(w, T, clock, dt):
    """once a picture, T: the module of the cars, clock: ride_r2._clock (the buses' second of the day).  The game sets the buses to their time a second after it starts, and long pictures count differently, so the two
    drift apart, and cars would drive through buses.  Up to 3 s are made up unseen, with cars that go a tenth faster or slower; more at once, as after the key T.  Returns the seconds the cars are behind (None: no clock, or no file of lights)"""
    D = load(T.S.get('label')); Q = S['step']
    if not D or not T.S.get('on', True): S['step'] = None; return None
    if Q is None or Q['label'] != T.S['label']: Q = S['step'] = dict(label=T.S['label'], wait=0.0, now=None, behind=None)
    Q['wait'] -= dt
    if Q['wait'] <= 0.0: now = clock(w); Q.update(wait=.5, now=now, behind=None if now is None or now == Q['now'] else (now - D['start'] - T.S['t'] + D['T'] / 2.0) % D['T'] - D['T'] / 2.0)          # a clock that stands still is none
    b = Q['behind']
    if b is None: return None
    if abs(b) > 3.0: T._clear(); T.S['t'] = (T.S['t'] + b) % D['T']; Q['behind'] = 0.0
    else: m = max(-.1 * dt, min(.1 * dt, b)); T.S['t'] += m; Q['behind'] = b - m
    return b
def tick(w, p, t, label):
    """once a picture; t: the recording's own second, label: which recording.  Returns how many lenses it changed"""
    if not S['on'] or S['fail'] > 3: return 0
    try:
        name = w.get_path_name()
        if S['world'] != name or S['comps'] is None: _begin(w, name)
        if S['fail'] > 3: return 0
        now = time.perf_counter()
        if t == S['t_in']: S['own'] += min(now - S['clock'], .1)          # the cars are switched off (key C): the lights go on by themselves
        else: S['own'] = 0.0; S['t_in'] = t
        S['clock'] = now; t += S['own']; new = label != S['label']
        if new: S['label'] = label; S['D'] = load(label); S['todo'] = []
        D = S['D']
        if D and t >= D['T']: t %= D['T']
        S['frame'] += 1; back = t < S['t']; S['t'] = t
        if new or back or S['frame'] % AGAIN == 1: a = p.get_actor_location(); _who_is_near(a.x, a.y, t)
        elif t >= S['due']: _look(t, S['groups'])
        n = 0; todo = S['todo']
        while todo and n < MOST: n += _set(todo.pop(0), t)
        return n
    except Exception as e:
        S['fail'] += 1; unreal.log_warning('lights_r1: %r%s' % (e, '; stopped' if S['fail'] > 3 else '')); return 0
def reset(): S.update(world=None, comps=None, fail=0)
def status(): return 'lights_r1: %s, recording %s second %.1f%s; %d parts, %d lights and men within reach, next change at %.1f' % ('stopped' if S['fail'] > 3 else 'at work', S['label'], S['t'], '' if S['D'] else ' (no file of lights for it: they stand as built)', len(S['comps'] or {}), sum(map(len, S['groups'].values())), S['due'])
