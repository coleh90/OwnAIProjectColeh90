"""python3 t_grass.py [places 200] [seed 5]     is grass_fast really grass_r1?  (job 21)
python3 t_grass.py hour                      an hour without a stop: what the remembered tables cost

An own stand-in for Unreal that writes down every call.  Both scripts play the same scene, one after the other: a new place, waiting, walking, driving, flying up and down, jumps, long
pictures (5 to 250 ms), the edge of the data, a square whose pictures are missing, O pressed, single rings switched off, a second game, forget() in the middle, and other sets of rings.
Compared picture by picture: the calls in their order, and at the end where every cell stands, whether it is seen and what it wears."""
import collections, importlib.util, json, math, os, random, struct, sys, tempfile, time, types, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(tempfile.gettempdir(), 't_grass_%d' % os.getpid()); LOG = []
u = types.ModuleType('unreal'); sys.modules['unreal'] = u; ACTORS = []; NONE = set()
class Vector:
    def __init__(s, x=0.0, y=0.0, z=0.0): s.x, s.y, s.z = x, y, z
class Key:
    def set_editor_property(s, n, v): s.name = v
class Mat:
    def __init__(s, parent): s.parent, s.t, s.v = parent, {}, {}
    def set_texture_parameter_value(s, n, v): s.t[n] = v.path
    def set_vector_parameter_value(s, n, v): s.v[n] = v.a
class Asset:
    def __init__(s, path): s.path = path
    def set_force_mip_levels_to_be_resident(s, t): LOG.append(('ask', s.path))
class Comp:
    def __init__(s, a): s.a = a; s.m = None
    def set_material(s, i, m): s.m = m; LOG.append(('wear', s.a.label, m.parent.path, tuple(sorted(m.t.items()))))
    def set_force_disable_nanite(s, v): pass
class Actor:
    def __init__(s, label, w): s.label, s.w, s.hidden, s.at = label, w, False, None; s.static_mesh_component = Comp(s)
    def get_actor_label(s): return s.label
    def get_world(s): return s.w
    def set_actor_hidden_in_game(s, v): s.hidden = v; LOG.append(('hide', s.label, v))
    def set_actor_location(s, v, a, b): s.at = (v.x, v.y, v.z); LOG.append(('move', s.label, s.at))
u.Vector = Vector; u.Key = Key; u.StaticMeshActor = Actor; u.LinearColor = type('LC', (), {'__init__': lambda s, *a: setattr(s, 'a', a)}); u.load_asset = lambda p: None if any(n in p for n in NONE) else Asset(p)
u.GameplayStatics = types.SimpleNamespace(get_all_actors_of_class=lambda w, c: ACTORS); u.MaterialLibrary = types.SimpleNamespace(create_dynamic_material_instance=lambda w, p: Mat(p), set_vector_parameter_value=lambda *a: None)
u.SystemLibrary = types.SimpleNamespace(print_string=lambda *a: LOG.append(('say', a[1]))); u.Paths = types.SimpleNamespace(project_content_dir=lambda: '/nowhere/', convert_relative_path_to_full=lambda p: p); u.log = lambda s: None; u.log_warning = lambda s: LOG.append(('warn', s))
SIZES = (3.90625, 7.8125, 15.625, 31.25, 62.5)
SETS = [(('A1', 390.625, 24, 4400.0, 'lawn'), ('B1', 781.25, 24, 8800.0, 'lawn'), ('C1', 1562.5, 24, 17500.0, 'long'), ('C2', 6250.0, 16, 45000.0, 'lawn'), ('F1', 390.625, 16, 2800.0, 'flowers')),
        (('A1', 390.625, 13, 2500.0, 'lawn'), ('B1', 1562.5, 9, 7000.0, 'long'), ('C1', 3125.0, 15, 20000.0, 'lawn')),          # odd numbers of cells
        (('A1', 390.625, 10, 9000.0, 'lawn'), ('B1', 781.25, 32, 11000.0, 'flowers'), ('C2', 6250.0, 12, 30000.0, 'long'))]          # a reach beyond the window
def make(r):
    os.makedirs(os.path.join(DATA, 'fbx'), exist_ok=True); sq = {}
    for e in (488, 489, 490):
        for n in (165, 166, 167):
            if (e, n) == (490, 165): continue          # a corner without data
            name = '%d_%d' % (e, n); sq[name] = dict(e_km=e, n_km=n, x_ue_cm=(e - 488) * 1e5, y_ue_cm=(167 - n) * 1e5, over_cm=200, side_cm=100400, lo_cm=5000 + 100 * e % 700, hi_cm=8000); raw = bytearray()
            for m in SIZES:
                side = int(round(1000.0 / m))
                for j in range(side):
                    for i in range(side): raw += struct.pack('<HBB', 1000 + int(300 * math.sin(i * m / 80) + 250 * math.cos(j * m / 110)), r.randint(1, 20), r.choice((1, 1, 3, 5, 7, 2, 0)) if (i // 4 + j // 4) % 7 else 0)
            open(os.path.join(DATA, 'cells_%s.bin' % name), 'wb').write(zlib.compress(bytes(raw), 1))
    json.dump(dict(squares=sq, sizes_m=SIZES), open(os.path.join(DATA, 'grass_squares.json'), 'w'))
def rings(k): json.dump(dict(rings=[dict(name=n, cell_cm=s, cells=c, reach_cm=reach, kind=kind) for n, s, c, reach, kind in SETS[k]]), open(os.path.join(DATA, 'fbx', 'rings.json'), 'w'))
class World:
    def __init__(s, n): s.n = n
    def get_path_name(s): return s.n
class PC:
    cam, o = None, False
    def is_input_key_down(s, k): return s.o and k.name == 'O'
    def get_editor_property(s, n): return s
    def get_camera_location(s): return s.cam
def module(path):
    sp = importlib.util.spec_from_file_location('grass_under_test', path); G = importlib.util.module_from_spec(sp); sp.loader.exec_module(G); G.SRC = DATA; G._J.clear(); G.S.clear(); G.S.update(world=None); return G
def scene(q):
    """[(seconds, x, y, z, O pressed, what else)] picture by picture"""
    out = []; x, y, h = q.uniform(-20000, 320000), q.uniform(-20000, 320000), 170.0; z0 = 6300.0
    def go(sec, speed, head, dh=0.0, turn=0.0, dts=(1 / 60,), what=None):
        nonlocal x, y, h
        t = 0.0; a = head
        while t < sec: dt = q.choice(dts); t += dt; a += turn * dt; x += speed * 100 * dt * math.cos(a); y += speed * 100 * dt * math.sin(a); h = max(100.0, h + dh * dt); out.append((dt, x, y, z0 + h, False, what)); what = None
    go(1.6, 0.0, 0.0)          # waiting for the pictures
    for _ in range(q.randint(3, 6)):
        k = q.randrange(9); a = q.uniform(0, 6.28); LONG = (.005, 1 / 60, .05, .25)
        if k == 0: go(2.0, 1.7, a, turn=q.uniform(-1, 1))
        elif k == 1: go(2.0, 13.4, a, turn=q.uniform(-.5, .5), dts=LONG)
        elif k == 2: go(1.5, 60.0, a, dh=q.choice((3000.0, -3000.0)))
        elif k == 3: go(1.5, 5.0, a, dh=q.choice((20000.0, -20000.0)), dts=LONG)          # up and down through every reach
        elif k == 4: x, y = q.uniform(-20000, 320000), q.uniform(-20000, 320000); go(1.4, 0.0, a)          # a jump far away
        elif k == 5: x, y = x + q.uniform(-3000, 3000), y + q.uniform(-3000, 3000); go(.6, 1.7, a)          # a short one: a tenth of a square
        elif k == 6: x = round(x / 1e5) * 1e5 + q.uniform(-2000, 2000); y = round(y / 1e5) * 1e5 + q.uniform(-2000, 2000); go(2.0, 8.0, a, turn=3.0, dts=LONG)          # round the corner of four squares
        elif k == 7: out.append((1 / 60, x, y, z0 + h, True, None)); go(.4, 1.7, a); out.append((1 / 60, x, y, z0 + h, True, None)); go(.8, 1.7, a)
        else: go(.8, 1.7, a, what=q.choice(('rings', 'all rings', 'new game', 'forget', 'fault')))
    return out
def play(path, S, setno, missing):
    """every picture's calls, the end, the seconds spent"""
    global ACTORS
    rings(setno); NONE.clear(); NONE.update(missing); w = World('/w'); pc = PC(); ACTORS[:] = [Actor('T4 grass %s %d' % (n, i), w) for n, s, c, reach, k in SETS[setno] for i in range(c * c)]; G = module(path); G.reset(); out = []; T = []
    for dt, x, y, z, o, what in S:
        LOG.clear(); pc.cam = Vector(x, y, z); pc.o = o
        if what == 'rings': G.rings_on(SETS[setno][0][0], SETS[setno][-1][0])
        elif what == 'all rings': G.rings_on()
        elif what == 'forget': G.forget()
        elif what == 'new game': w = World('/w'); ACTORS[:] = [Actor(a.label, w) for a in ACTORS]
        elif what == 'fault': G.stop(); G.on()
        t = time.perf_counter(); G.tick(w, pc, None, dt); T.append(time.perf_counter() - t); out.append(list(LOG))
    G.S and out.append([(a.label, a.at if not a.hidden else None, a.hidden, None if a.hidden or a.static_mesh_component.m is None else tuple(sorted(a.static_mesh_component.m.t.items()))) for a in ACTORS]); return out, T, G
def main(n, seed):
    A, F = os.path.join(HERE, '..', '9_grass_r1.py'), os.path.join(HERE, '..', 'bench', 'grass', 'grass_fast.py'); q = random.Random(seed); make(q); bad = []; pics = calls = 0; ta = tf = 0.0; order = 0; wa, wf = [], []; G = None; shown = 0
    for i in range(n):
        s = q.randrange(10 ** 9); S = scene(random.Random(s)); k = i % 3; miss = [('T_Grass_D_489_166',)[0]] if i % 5 == 0 else []
        a, Ta, _ = play(A, S, k, miss); f, Tf, G = play(F, S, k, miss); pics += len(S); calls += sum(map(len, a)); ta += sum(Ta[100:]); tf += sum(Tf[100:]); wa.append(max(Ta[100:])); wf.append(max(Tf[100:])); shown += sum(1 for c in a[-1] if not c[2])
        d = next((j for j, (p, r) in enumerate(zip(a, f)) if p != r), None)
        if d is not None:
            only = next(j for j, (p, r) in enumerate(zip(a, f)) if p != r and sorted(map(repr, p)) != sorted(map(repr, r))) if any(sorted(map(repr, p)) != sorted(map(repr, r)) for p, r in zip(a, f)) else None
            if only is None: order += 1
            else: bad.append((s, k, only, len(S), [c for c in a[only] if c not in f[only]][:3], [c for c in f[only] if c not in a[only]][:3]))
    big = sum(len(v) for v in G._T.values()); print('%d places (seed %d), %d pictures, %d calls to Unreal compared; %d cells in sight at the ends' % (n, seed, pics, calls, shown)); print('scenes with a difference: %d; the same calls in another order: %d' % (len(bad), order)); [print('  ', b) for b in bad[:5]]
    wa.sort(); wf.sort(); print('time a picture (without the first 100): grass_r1 %.4f ms, grass_fast %.4f ms, %.0f %% less; the longest picture of a scene, in the middle: %.2f and %.2f ms, at most %.2f and %.2f' % (ta / pics * 1000, tf / pics * 1000, 100 - 100 * tf / ta, wa[n // 2] * 1000, wf[n // 2] * 1000, wa[-1] * 1000, wf[-1] * 1000))
def hour():
    """one game, an hour on foot, by car and in the air: tables, memory and the longest pictures, ten minutes at a time"""
    import tracemalloc
    F = os.path.join(HERE, '..', 'bench', 'grass', 'grass_fast.py'); q = random.Random(9); make(q); rings(0); w = World('/w'); pc = PC(); ACTORS[:] = [Actor('T4 grass %s %d' % (n, i), w) for n, s, c, reach, k in SETS[0] for i in range(c * c)]; G = module(F); G.reset(); tracemalloc.start(); m0 = 0
    x, y, a, h, sp = 150000.0, 150000.0, 0.0, 170.0, 170.0; T = []
    for f in range(60 * 60 * 60):
        if f % 600 == 0: sp, h = q.choice(((170.0, 170.0), (170.0, 170.0), (600.0, 170.0), (1340.0, 140.0), (1340.0, 140.0), (6000.0, 3500.0)))
        a += q.uniform(-.02, .02); x += sp / 60 * math.cos(a); y += sp / 60 * math.sin(a)
        if not 2000 < x < 298000 or not 2000 < y < 198000: a += .3; x = min(max(x, 2000), 298000); y = min(max(y, 2000), 198000)
        LOG.clear(); pc.cam = Vector(x, y, 6300.0 + h); G.tick(w, pc, None, 1 / 60)
        if f == 300: m0 = tracemalloc.get_traced_memory()[0]
        if (f + 1) % 36000 == 0: print('after %2d minutes: %d tables, %.1f MB more than at the start' % ((f + 1) // 3600, len(G._T), (tracemalloc.get_traced_memory()[0] - m0) / 1e6))
if __name__ == '__main__' and sys.argv[1:] == ['hour']: hour()
elif __name__ == '__main__': main(int(sys.argv[1]) if len(sys.argv) > 1 else 200, int(sys.argv[2]) if len(sys.argv) > 2 else 5)
