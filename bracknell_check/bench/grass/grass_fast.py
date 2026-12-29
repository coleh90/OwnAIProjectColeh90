"""grass_r1 with cheaper planning (bench/grass, job 12): the same cells, but only those that can have changed are looked at.

Real grass, part 2: the grass while you walk, drive, ride or fly round Bracknell.      Claude, 26 December 2026, for Project Bracknell.      NOT YET RUN IN UNREAL (rehearsed on the stand-in, next/grass/standin).
The town has 46 square kilometres; every lawn, verge and bank has its grass, true to size.  Only what is smaller than half a pixel is not drawn: the material (grass_hlsl.py) lets a blade get narrower until it has no width once it is that far away.
So the cells that stand ready in the map (grass_import_r1.put) are always laid out round the eye as far as anything of them could be seen, and a cell changes its place only where all its blades have no width: nothing ever grows, slides or ends.
    O   grass off or on (only to compare)
patch_walk.py puts it into the walking script: in every frame, before anything that returns early (bus, car, tour):   GRASS.tick(w, pc, p, dt)      no game:   GRASS.forget()      a new game:   GRASS.reset()      arrive_r1 keeps a new place black until also   GRASS.ready()
In the editor's Python line while playing:   import grass_r1 as g; print(g.status())
    g.measure()                stand still: after 17 seconds the time of a frame with Nanite, with ordinary meshes and without grass (needs  t.MaxFPS 0  and no V-sync)
    g.nanite(False)            ordinary meshes instead of Nanite (all blades are in both), g.nanite() back
    g.rings_on('C1', 'C2')     only these rings; g.rings_on() all
Files: Data/Incoming/Claude_2026-12-24/grass_v1:  grass_squares.json, cells_<square>.bin, fbx/rings.json"""
import json, math, os, struct, sys, zlib
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = next((d for d in (os.path.join(os.path.dirname(HERE), 'grass_v1'), HERE) if os.path.isfile(os.path.join(d, 'fbx', 'rings.json'))), HERE)
HOME = '/Game/Bracknell_v3/Grass_v1_20261226'; LAB = 'T4 grass '; KM = 100000.0
MOVES = 24          # so many cells may change their place in one frame (walking needs one now and then; flying low with Shift about ten)
SLOTS = 4           # squares whose grass can be in the picture at the same time (a corner where four meet)
EARLY = 45000.0     # so far ahead of the edge of a square its pictures are asked for in full size (cm)
ASKED = .8          # seconds after that before they are used (the material looks for itself too: no blade before its pictures are there in full size)
OPEN = 3            # pictures opened in one frame at the start of the game, while it is still black (only their small sizes; nothing is ever loaded later on the way)
LEAD = 2.0          # frames: what is laid now is seen in the next picture, so the place of the eye two frames on counts
CLASS = (5, 15)     # half the relief of a cell, in steps of 10 cm: up to 50 cm, up to 150 cm, more: three materials that differ only in how far they may move a point (the shorter, the less Nanite must look at for nothing)
S = globals().get('S') or dict(world=None)
_J = {}


# ---------------------------------------------------------------- what grass_maps.py wrote
def data():
    if not _J:
        J = json.load(open(os.path.join(SRC, 'grass_squares.json'))); _J.update(sq={(q['e_km'], q['n_km']): dict(q, name=n) for n, q in J['squares'].items()}, sizes=[float(v) for v in J['sizes_m']], rings=json.load(open(os.path.join(SRC, 'fbx', 'rings.json')))['rings'])
    return _J
def square_at(x, y): return 488 + int(math.floor(x / KM)), 167 - int(math.floor(y / KM))          # (e_km, n_km) of an Unreal place
def cells(k):
    """the tables of one square: {size in cm: (cells a side, bytes)}; 4 bytes a cell: middle height (cm over the square's lowest), half relief (10 cm), what grows there"""
    q = data()['sq'].get(k)
    if q is None: return None
    if 'tab' not in q:
        b = zlib.decompress(open(os.path.join(SRC, 'cells_%s.bin' % q['name']), 'rb').read()); o = 0; q['tab'] = {}
        for m in data()['sizes']: n = int(round(1000.0 / m)); q['tab'][m * 100.0] = (n, b[o:o + 4 * n * n]); o += 4 * n * n
    return q['tab']
def look(k, size, i, j):
    """cell (i, j) counted from the north-west corner of the square k -> (what grows there: 1 short grass, 2 long, 4 flowers;  middle height in cm;  half the relief in steps of 10 cm)"""
    T = cells(k)
    if T is None: return 0, 0.0, 0
    n, b = T[size]
    if not (0 <= i < n and 0 <= j < n): return 0, 0.0, 0
    z, r, f = struct.unpack_from('<HBB', b, 4 * (j * n + i)); return f, data()['sq'][k]['lo_cm'] + z, r


# ---------------------------------------------------------------- a new game
def _say(w, s, secs=4.0): unreal.SystemLibrary.print_string(w, s, True, False, unreal.LinearColor(1.0, .95, .75, 1.0), secs, 'walkgrass')
def forget():
    """no game any more: nothing of it may be held on to"""
    S.clear(); S.update(world=None)
def reset(): forget()
def _find(w):
    """the waiting cells of this game's own copy of the map"""
    D = data(); R = {q['name']: [None] * q['cells'] ** 2 for q in D['rings']}; L = []
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
        l = a.get_actor_label()
        if not l.startswith(LAB): continue
        n, i = l[len(LAB):].rsplit(' ', 1)
        if n in R and int(i) < len(R[n]): R[n][int(i)] = a; a.set_actor_hidden_in_game(True)          # (also after a reset in the middle of a game: what is shown is laid anew)
    for q in D['rings']:
        A = R[q['name']]; n = q['cells']
        if None in A: unreal.log_warning('grass: only %d of %d cells of ring %s are in the map, it is left out' % (sum(a is not None for a in A), n * n, q['name'])); continue
        L.append(dict(name=q['name'], S=float(q['cell_cm']), n=n, reach=float(q['reach_cm']), need={'lawn': 1, 'long': 2, 'flowers': 4}[q['kind']], acts=A, comps=[a.static_mesh_component for a in A], at=[None] * n * n, shown=[False] * n * n, mat=[None] * n * n, mid=None, todo=[], on=True,
                      parents=[unreal.load_asset('%s/Materials/MI_Grass_%s_%d.MI_Grass_%s_%d' % (HOME, q['name'], c, q['name'], c)) for c in range(len(CLASS) + 1)]))
        if None in L[-1]['parents']: unreal.log_warning('grass: no material for ring %s, it is left out' % q['name']); L.pop()
    S.clear(); S.update(world=w.get_path_name(), rings=L, slots=[None] * SLOTS, dmi={}, tex={}, open=None, on=True, key=False, last=None, v=(0.0, 0.0), n=0, moved=0, most=0, wind=None, winter=0.0, press=None, wait=0.0, late=0, top=None, done=False, bench=None, mpc=unreal.load_asset(HOME + '/MPC_Grass.MPC_Grass'))


# ---------------------------------------------------------------- pictures and materials of the squares near the eye
def _gap(k, x, y): i, j = k[0] - 488, 167 - k[1]; return math.hypot(max(i * KM - x, 0.0, x - (i + 1) * KM), max(j * KM - y, 0.0, y - (j + 1) * KM))
def _near(x, y, far):
    """the squares that hold ground within `far` of the eye, nearest first"""
    a, b = int(math.floor((x - far) / KM)), int(math.floor((y - far) / KM)); L = [(488 + i, 167 - j) for i in range(a, int(math.floor((x + far) / KM)) + 1) for j in range(b, int(math.floor((y + far) / KM)) + 1)]; return [k for d, k in sorted((_gap(k, x, y), k) for k in L) if d <= far]
def _pictures(x, y, dt):
    """at the start all pictures are opened, a few a frame, the nearest first; those near the eye are then asked for in full size, in good time, and kept so"""
    D = data()['sq']; T = S['tex']
    if S['open'] is None: S['open'] = [(k, c) for k in sorted(D, key=lambda k: -_gap(k, x, y)) for c in 'HDK']
    for _ in range(OPEN):
        if not S['open']: break
        k, c = S['open'].pop(); n = 'T_Grass_%s_%s' % (c, D[k]['name']); n += next((v for v in ('_w13', '_w12', '_w11', '_w10', '_w9', '_w8', '_w7', '_w6', '_w5', '_w4', '_w3', '_w2', '_w1') if __import__('os').path.exists(str(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())) + 'Bracknell_v3/Grass_v1_20261226/Textures/%s%s.uasset' % (n, v))), '') if c in 'DH' else ''; q = T.setdefault(k, dict(t=None)); q[c] = unreal.load_asset('%s/Textures/%s.%s' % (HOME, n, n)); cells(k)
        if q[c] is None: unreal.log_warning('grass: no picture %s, no grass in that square' % n); q['bad'] = True
    for k in _near(x, y, EARLY):
        q = T.get(k)
        if q is None or not all(q.get(c) for c in 'HDK'): continue
        if q['t'] is None or q['t'] > 60.0:
            for c in 'HDK': q[c].set_force_mip_levels_to_be_resident(180.0)
            q['t'] = 0.0 if q['t'] is None else ASKED + 1.0
        else: q['t'] += dt
    for k, q in T.items():
        if q['t'] is not None and k not in S['slots'] and _gap(k, x, y) > EARLY + 60000.0: q['t'] = None          # far behind: asked for anew when he comes back
def _ready(k): q = S['tex'].get(k); return bool(q) and q['t'] is not None and q['t'] > ASKED
def _dress(m, k):
    """the pictures of the square k for one material"""
    q, T = data()['sq'][k], S['tex'][k]
    for c in 'HDK': m.set_texture_parameter_value('T' + c, T[c])
    m.set_vector_parameter_value('Sq', unreal.LinearColor(float(q['x_ue_cm'] - q['over_cm']), float(q['y_ue_cm'] - q['over_cm']), 1.0 / q['side_cm'], 0.0)); m.set_vector_parameter_value('Hr', unreal.LinearColor(q['lo_cm'], q['hi_cm'] - q['lo_cm'], 0.0, 0.0))
def _slot(k):
    """the set of materials for this square; None while its pictures are still coming"""
    if k in S['slots']: return S['slots'].index(k)
    if not _ready(k): return None
    x, y = S['last'][:2]; far = max(r['reach'] for r in S['rings']) + 9000.0; i = next((i for i, q in enumerate(S['slots']) if q is None), None)
    if i is None: i = next((i for i, q in enumerate(S['slots']) if _gap(q, x, y) > far), None)
    if i is None: S['late'] += 1; return None
    S['slots'][i] = k
    for (a, _, _), m in S['dmi'].items():
        if a == i: _dress(m, k)
    return i
def _material(w, r, i, c):
    m = S['dmi'].get((i, r['name'], c))
    if m is None: m = S['dmi'][i, r['name'], c] = unreal.MaterialLibrary.create_dynamic_material_instance(w, r['parents'][c]); _dress(m, S['slots'][i])
    return m
def _around(w, slow):
    """what the other parts of the walk know: strength of the wind (rain_r1), winter (winter_r1), the car he drives (drive_r1); all grass and its ground read it from one parameter collection"""
    if S['mpc'] is None: return
    X = sys.modules; put = lambda n, *v: unreal.MaterialLibrary.set_vector_parameter_value(w, S['mpc'], n, unreal.LinearColor(*[float(q) for q in v])); part = lambda n: getattr(X.get(n), 'S', None) or {}
    c = part('drive_r1').get('car'); press = None
    if c: b = c['K']['box']; press = (c['x'], c['y'], math.radians(c['yaw']), b['length'] / 2.0 - 8.0, b['width'] / 2.0 - 6.0)          # the grass under his car does not come through its floor
    if press != S['press'] or slow:
        if slow: S['wind'] = .8 * (part('rain_r1').get('now') or {}).get('wind', 1.4) / 1.4; S['winter'] = 1.0 if part('winter_r1').get('on') else 0.0; put('Wind', .8, -.6, S['wind'], 0.0)
        S['press'] = press; q = press or (0.0,) * 5; put('Look', S['winter'], 1.0 - S['winter'], q[4], 0.0); put('Press', *q[:4])


# ---------------------------------------------------------------- the cells
_T = {}          # worked out once: which cells of a ring are seen from where in its window, and which change with a step
def _window(n, s, reach, ox, oy, up):
    """the cells of a window that begins (ox, oy) cells from the eye's cell: {place in the ring: (di, dj, gap, seen)}"""
    key = (n, s, reach, ox, oy, up); T = _T.get(key)
    if T is None:
        T = {}
        for a in range(n):
            di = ox + (a - ox) % n
            for b in range(n):
                dj = oy + (b - oy) % n; gap = math.hypot(max(abs(di) - 1, 0), max(abs(dj) - 1, 0)) * s; T[a, b] = (di, dj, gap, up and gap < reach)          # by residue from the eye's cell
        _T[key] = T
    return T
def _all(n, s, reach, ox, oy, up):
    key = ('all', n, s, reach, ox, oy, up); L = _T.get(key)
    if L is None: L = _T[key] = sorted(((gap, di, dj, seen) for di, dj, gap, seen in _window(n, s, reach, ox, oy, up).values()), key=lambda q: q[0], reverse=True)
    return L
def _step(n, s, reach, ox0, oy0, ox1, oy1, mx, my, up):
    """the cells whose place changes when the eye's cell moves by (mx, my) and the window from (ox0, oy0) to (ox1, oy1)"""
    key = ('step', n, s, reach, ox0, oy0, ox1, oy1, mx, my, up); L = _T.get(key)
    if L is None:
        old = _window(n, s, reach, ox0, oy0, up); L = []
        for gap, di, dj, seen in _all(n, s, reach, ox1, oy1, up):
            i, j, _, was = old[(di + mx) % n, (dj + my) % n]          # who had this place, seen from the old eye's cell
            if was != seen or (seen and (i - mx, j - my) != (di, dj)): L.append((gap, di, dj, seen))
        _T[key] = L
    return L
def _plan(r, x, y, h):
    """which place every cell of this ring should have now, nearest first.  A cell keeps its place as long as it lies in the window; the window moves with the eye in whole cells"""
    n, s = r['n'], r['S']; c0, c1 = int(round(x / s - n / 2.0)), int(round(y / s - n / 2.0)); up = r['on'] and S['on'] and h < r['reach']; ex, ey = int(math.floor(x / s)), int(math.floor(y / s))
    mid = ((c0, c1), ex, ey, up); old = r['mid']
    if old == mid: return
    r['mid'] = mid; reach = r['reach']; L = None
    if old is not None and not r['todo'] and old[3] == up:          # everything stood as planned: only what changes
        (p0, p1), fx, fy = old[0], old[1], old[2]
        if abs(ex - fx) <= 2 and abs(ey - fy) <= 2: L = _step(n, s, reach, p0 - fx, p1 - fy, c0 - ex, c1 - ey, ex - fx, ey - fy, up)
    if L is None: L = _all(n, s, reach, c0 - ex, c1 - ey, up)
    at = r['at']; todo = []
    for gap, di, dj, seen in L:
        i, j = ex + di, ey + dj; want = (i, j) if seen else None; k = j % n * n + i % n
        if at[k] != want: todo.append((gap, k, want))
    todo.sort(key=lambda q: (-q[0], q[1] % n, q[1] // n))          # furthest first and, among equals, in grass_r1's order: what moves in a frame is the same
    r['todo'] = todo
def _lay(w, r, k, want):
    """one cell goes to its new place; False: not yet (pictures still coming)"""
    if want is None: _show(r, k, False); r['at'][k] = None; return True
    s = r['S']; x, y = want[0] * s, want[1] * s; q = square_at(x + s / 2, y + s / 2); m = int(round(KM / s)); f, z, rel = look(q, s, want[0] % m, want[1] % m)
    if not f & r['need'] or S['tex'].get(q, {}).get('bad'): _show(r, k, False); r['at'][k] = want; return True
    i = _slot(q)
    if i is None: _show(r, k, False); return False
    c = sum(rel > v for v in CLASS)
    if r['mat'][k] != (i, c): r['comps'][k].set_material(0, _material(w, r, i, c)); r['mat'][k] = (i, c)
    r['acts'][k].set_actor_location(unreal.Vector(x, y, z), False, True); _show(r, k, True); r['at'][k] = want; return True
def _show(r, k, on):
    if r['shown'][k] != on: r['acts'][k].set_actor_hidden_in_game(not on); r['shown'][k] = on
def _top(x, y):
    """the highest grass near the eye (cm), None if there is none"""
    s = 6250.0; i, j = int(math.floor(x / s)), int(math.floor(y / s)); L = [look(square_at((a + .5) * s, (b + .5) * s), s, a % 16, b % 16) for a in (i - 1, i, i + 1) for b in (j - 1, j, j + 1)]; return max((z + 10.0 * r for f, z, r in L if f), default=None)
def _mine(w):
    """the cells belong to this very game (a second game has a world of the same name)"""
    try: return not S['rings'] or S['rings'][0]['acts'][0].get_world() == w
    except Exception: return False
def tick(w, pc, p, dt, pressed=False):
    """called in every frame of the game"""
    if S.get('world') != w.get_path_name() or (S['n'] % 30 == 0 and not _mine(w)): _find(w)
    S['n'] += 1
    if not S['rings']: return          # no cells in this map
    o = bool(pc.is_input_key_down(_key('O'))); hit = o and not S['key']; S['key'] = o
    if hit or pressed: S['on'] = not S['on']; _say(w, 'grass on' if S['on'] else 'grass off')
    if S['bench']: _bench(w, dt)
    try: c = pc.get_editor_property('player_camera_manager').get_camera_location()
    except Exception: c = p.get_actor_location()
    l = S['last']
    if l is None or math.hypot(c.x - l[0], c.y - l[1]) > max(3000.0, 25000.0 * dt): S['v'] = (0.0, 0.0)          # the start, or a jump to another place
    elif dt > 1e-4: k = min(1.0, dt * 6.0); S['v'] = tuple(v + ((a - b) / dt - v) * k for v, a, b in zip(S['v'], (c.x, c.y), l))
    S['last'] = (c.x, c.y, c.z); S['wait'] -= dt; slow = S['wait'] <= 0.0; _around(w, slow)
    if slow: S['wait'] = .25; S['top'] = _top(c.x, c.y)
    _pictures(c.x, c.y, dt); h = c.z - S['top'] if S['top'] is not None else 0.0; v = math.hypot(*S['v']); a = LEAD * min(dt, .05); x, y = c.x + S['v'][0] * a, c.y + S['v'][1] * a; left = MOVES if v < 20000.0 else 10 ** 6; done = 0
    for r in S['rings']:
        _plan(r, x, y, h)
        while r['todo'] and done < left:
            q = r['todo'].pop()
            if _lay(w, r, q[1], q[2]): done += 1
            else: r['mid'] = None; r['todo'] = []; break          # pictures still coming: ask again in the next frame
    S['done'] = all(r['mid'] is not None and not r['todo'] for r in S['rings']); S['moved'] += done; S['most'] = max(S['most'], done) if S['n'] > 60 else 0
def ready():
    """for arrive_r1: the grass round the eye stands"""
    return S.get('world') is None or not S.get('rings') or not S['on'] or S['done']
def _key(n):
    k = _J.get('key ' + n)
    if k is None: k = unreal.Key(); k.set_editor_property('key_name', n); _J['key ' + n] = k
    return k


# ---------------------------------------------------------------- for tests
def stop():
    """after a fault: nothing of it stays in the picture, and nobody waits for it"""
    S['on'] = False
    for r in S.get('rings') or ():
        for a in r['acts']:
            try: a.set_actor_hidden_in_game(True)
            except Exception: pass
def off(): S['on'] = False
def on(): S['on'] = True
def rings_on(*names):
    for r in S.get('rings') or (): r['on'] = not names or r['name'] in names; r['mid'] = None
def nanite(yes=True):
    n = 0
    for r in S.get('rings') or ():
        for c in r['comps']: c.set_force_disable_nanite(not yes); n += 1
    return n
WAYS = (('with Nanite', True, True), ('ordinary meshes', False, True), ('no grass', True, False))
def measure(secs=4.0): S['bench'] = dict(i=-1, t=0.0, secs=secs, sum=0.0, n=0, out=[]); return 'stand still for %d seconds' % (3 * (secs + 1.6))
def _bench(w, dt):
    b = S['bench']
    if b['i'] >= 0 and b['t'] > 1.5: b['sum'] += dt; b['n'] += 1
    b['t'] += dt
    if b['i'] >= 0 and b['t'] < 1.5 + b['secs']: return
    if b['i'] >= 0: b['out'].append('%s %.2f ms' % (WAYS[b['i']][0], 1000.0 * b['sum'] / max(b['n'], 1)))
    b['i'] += 1; b.update(t=0.0, sum=0.0, n=0)
    if b['i'] < len(WAYS): nanite(WAYS[b['i']][1]); S['on'] = WAYS[b['i']][2]; return
    nanite(True); S.update(on=True, bench=None, times=b['out']); unreal.log('grass, time of a frame: ' + ', '.join(b['out'])); _say(w, ', '.join(b['out']), 20.0)
def status():
    N = lambda k: data()['sq'][k]['name'] if k else None; R = S.get('rings') or ()
    return dict(world=S.get('world'), on=S.get('on'), ready=ready(), rings={r['name']: '%d of %d shown, %d to move' % (sum(r['shown']), len(r['shown']), len(r['todo'])) for r in R}, squares=[N(k) for k in S.get('slots') or ()], still_to_open=len(S.get('open') or ()), full_size=sorted(N(k) for k, q in (S.get('tex') or {}).items() if q['t'] is not None), materials=len(S.get('dmi') or ()),
                moves=S.get('moved'), most_in_a_frame=S.get('most'), frames=S.get('n'), no_slot=S.get('late'), wind=S.get('wind'), winter=S.get('winter'), times=S.get('times'))
