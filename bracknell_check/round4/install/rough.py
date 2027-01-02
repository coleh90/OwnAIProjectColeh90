"""Plays the whole game in an awkward way, without Unreal: pictures of 0 to 5 seconds, any key at any moment, all times of day, and Play stopped and pressed again.     (2 January, after GitHub Copilot's second look)

    python rough.py <folder with the game's scripts> <folder with the traffic> [seed 1] [seconds 3000]
    python rough.py                                                                  builds a pretend PC from this repository, with every step in, and plays three times

It uses start_game.py's stand-in, gives it a sun, a moon, a sky and 200 shop lamps, so that T and the shops work too, and changes nothing in the folders.  Python alone is enough.
At the end: what has given up, and every warning once, with the moment it came and the keys before it.  Exit code 1 if the walk, the cars, the lights, the people, Q, Tab in the car or the shop lamps have given up.
Some parts lack something of Unreal here and say so in every game.  Whoever wants to know what is new runs it on the folders as they were, and then on those with the new steps."""
import collections, json, os, random, re, shutil, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import start_game as SG
PICTURES = [1 / 60] * 14 + [1 / 30, .1, .3, .9, 2.0, 5.0, 0.0, 1e-4]          # how long one takes
KEYS = ['T'] * 6 + ['Q'] * 2 + 'H Tab C N L P K J X R B V F I Y U O M G E Enter BackSpace Escape W A S D Z One Two Three Four Five Six Seven Eight Nine Zero'.split()
STOP = .003          # so often, in each picture, Play is stopped

def sky(U):
    """classes for what sky_r1 looks for in the map"""
    color = lambda *c: U.LinearColor(*c, 1.0)
    usual = dict(intensity=3.0, light_color=color(255.0, 250.0, 240.0), lower_hemisphere_color=color(.1, .1, .1), other_absorption=color(.0, .0, .0), auto_exposure_bias=.35, fog_density=.02, attenuation_radius=900.0)
    class Part:
        """has every property and every method"""
        def __init__(s, at=None): s.p = {}; s.at = at or U.Vector()
        def get_editor_property(s, n): return s.p.get(n, usual.get(n, 0.0))
        def set_editor_property(s, n, v): s.p[n] = v
        def get_world_location(s): return s.at
        def __getattr__(s, n):
            if n.startswith('__'): raise AttributeError(n)
            return lambda *a, **k: None
    class Light(U.Actor):
        def __init__(s, label, at=None): super().__init__(label); s.loc = at or U.Vector(); s.rot = U.Rotator(0.0, -40.0, 120.0); s.light_component = Part(at); s.more = dict(settings=Part())
        def get_editor_property(s, n): return s.more[n] if n in s.more else s.light_component.get_editor_property(n)
        def set_editor_property(s, n, v): s.more[n] = v
        def get_component_by_class(s, c): return s.light_component
        def set_actor_location(s, v, *a): s.loc = v
        def set_actor_rotation(s, r, *a): s.rot = r
        def set_actor_location_and_rotation(s, v, r, *a): s.loc, s.rot = v, r
        def set_actor_hidden_in_game(s, b): pass
    for n in ('DirectionalLight', 'SkyLight', 'PostProcessVolume', 'VolumetricCloud', 'ExponentialHeightFog', 'SkyAtmosphere', 'PointLight', 'SpotLight'): setattr(U, n, type(n, (Light,), {}))
def world(U):
    """everything of one game: the cars and traffic lights, and what belongs to the sky"""
    A = SG.actors(U, U.LOG); L = [U.DirectionalLight('Sun'), U.DirectionalLight('T4 moon'), U.SkyLight('sky'), U.PostProcessVolume('post'), U.VolumetricCloud('clouds'), U.ExponentialHeightFog('fog'), U.SkyAtmosphere('air')]
    L += [U.PointLight('T4_Shop_%d%s' % (i, 'u' if i % 2 else 'd'), U.Vector(-100000.0 + 700.0 * (i % 20), -140000.0 + 900.0 * (i // 20), 7800.0)) for i in range(200)] + [U.SpotLight('T4 street light %d' % i) for i in range(24)]; U.ACTORS += L; return A, L
def play(game, traffic, seed, secs):
    q = random.Random(seed); U, pc, now, text, Pawn, W = SG.stand_in(); sky(U); sys.path[:0] = [p for p in (os.path.join(game, 'drive_new'), game) if os.path.isdir(p)]; import walk_r7 as W7
    W7.on(); A, L = world(U); t = hold = 0.0; keys = set(); last = []; seen = collections.Counter(); first = {}; ms = []; times = collections.Counter(); games = 1; changes = 0; T = sys.modules.get('traffic_r1'); t0 = time.time(); gone = lambda o: setattr(o, '__class__', SG.Gone)
    lamps = lambda: sum(getattr(c, 'n', 0) for a in A for c in a._comps)
    while t < secs:
        dt = q.choice(PICTURES); t += dt; now[0] += dt; hold -= dt; pc.just = set()
        if hold <= 0.0: was = keys; keys = set(q.sample(KEYS, q.choice((0, 1, 1, 1, 2)))) | {k for k, p in (('LeftShift', .15), ('LeftControl', .1)) if q.random() < p}; hold = q.uniform(.05, 1.2); last = last[-2:] + ['+'.join(sorted(keys)) or '-']; pc.just = keys - was
        pc.keys = set(keys); n = len(U.LOG); a = time.perf_counter(); W7._tick(dt); ms.append((time.perf_counter() - a) * 1000.0); times[T.S.get('label') if T else None] += 1
        for l in U.LOG[n:]: k = re.sub(r'\d+', '#', l)[:110]; seen[k] += 1; first.setdefault(k, 'game %d, %.1f s in all, a picture of %.4f s, keys %s: %s' % (games, t, dt, ' then '.join(last), l[:200]))
        if q.random() < STOP:          # Play is stopped, and what belonged to it can't be touched any more; a moment later it begins again
            changes += lamps(); W[0] = None; U.ACTORS[:] = []; [gone(c) for a in A for c in a._comps]; [gone(a.light_component) for a in L]; [gone(a) for a in A + L]
            for _ in range(q.choice((1, 3, 30))): W7._tick(1 / 60)
            now[0] = 0.0; W[0] = U.World(); pc.__init__(); A, L = world(U); games += 1; keys = set()
    changes += lamps(); ms.sort(); M = lambda n: sys.modules.get(n); off = []
    for n, bad in (('walk_r7', lambda m: m.S['h'] is None), ('traffic_r1', lambda m: m.S['fail'] > 3 or W7.S.get('traf') is False), ('lights_r1', lambda m: m.S['fail'] > 3 or W7.S.get('lig') is False), ('walkers_r1', lambda m: 3 < m.S['fail'] < 9 or W7.S.get('wlk') is False), ('next_r1', lambda m: m.S['off']), ('choose_r1', lambda m: m.C['off']), ('open_r1', lambda m: m.R['off'] > 3)):
        if M(n) and bad(M(n)): off.append(n)
    print('seed %d: %d pictures, %d games, %.0f minutes of play in %.0f s; %d changes of a traffic light; pictures at each time of day: %s' % (seed, len(ms), games, t / 60, time.time() - t0, changes, ', '.join('%s %d' % (k or 'without cars', v) for k, v in sorted(times.items(), key=str))))
    print('   the scripts need %.2f ms in half of the pictures, %.0f ms at most in 99 of 100, %.0f ms in the longest (T reads the cars of another time of day)' % (ms[len(ms) // 2], ms[int(len(ms) * .99)], ms[-1])); print('   given up: %s%s' % (', '.join(off) or 'nothing', '' if W7.S.get('sky') else '; the sky, and with it T and the shops')); [print('   %4d x  %s' % (v, first[k])) for k, v in seen.most_common()]; return not off
def pretend(to):
    """the two folders of the PC as they will be with every step in"""
    sys.argv[1:] = ['quick']; import test_install as X; net = X.I.read(X.R('bench', 'traffic', 'odd', 'traffic_net_r2.bin')); X.I.make_net = lambda g, p: net; G, C = X.pc(to, net=False)          # (the PC's own net gets the new marks: test_install.py does that; here the finished one is taken)
    for n in X.I.ORDER: r, o = X.cmd(G, C, 'do', n); assert r == 0, o
    shutil.rmtree(X.T, ignore_errors=True); return G, C
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2: sys.exit(not play(os.path.abspath(a[0]), os.path.abspath(a[1]), int(a[2]) if len(a) > 2 else 1, float(a[3]) if len(a) > 3 else 3000.0))
    D = tempfile.mkdtemp(prefix='rough_'); G, C = pretend(D); bad = [s for s in (1, 2, 3) if subprocess.run([sys.executable, os.path.abspath(__file__), G, C, str(s)]).returncode]; shutil.rmtree(D); print('\n' + ('all right' if not bad else 'WRONG with seed %s' % bad)); sys.exit(bool(bad))
