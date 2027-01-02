"""Plays the whole game in an awkward way, without Unreal: pictures of 0 to 5 seconds, any key at any moment, all times of day, and Play stopped and pressed again.     (2 January, after GitHub Copilot's second look)

    python rough.py <folder with the game's scripts> <folder with the traffic> [seed 1] [seconds 3000]
    python rough.py                                                                  builds a pretend PC from this repository, with every step in, and plays three times

It uses start_game.py's stand-in and gives it a sun, a moon, a sky and 200 shop lamps, so that T and the shops work, and 20 buses that drive, stand and come to an end, so that B, V, Q at a stop, walking about on board and the announcements do.  F gets him into a car that simply rolls along (the real driving needs Unreal's ground), with the sat-nav, Tab and its voice.  It changes nothing in the folders.  Python alone is enough.
At the end: what has given up, and every warning once, with the moment it came and the keys before it.  Exit code 1 if the walk, the cars, the lights, the people, Q, Tab in the car or the shop lamps have given up.
Some parts lack something of Unreal here and say so in every game.  Whoever wants to know what is new runs it on the folders as they were, and then on those with the new steps."""
import bisect, collections, json, math, os, random, re, shutil, subprocess, sys, tempfile, time, types
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import start_game as SG
PICTURES = [1 / 60] * 40 + [1 / 30] * 6 + [.1] * 3 + [.3, .9, 2.0, 5.0, 0.0, 1e-4]          # how long one takes
KEYS = ['T'] * 5 + ['Q'] * 3 + ['B'] * 5 + ['F'] * 3 + ['Tab'] * 3 + ['P', 'Seven'] * 2 + ['W'] * 4 + ['E', 'V'] * 2 + 'H Tab C N L P K J X R B V F I Y U O M G E Enter BackSpace Escape W A S D Z One Two Three Four Five Six Seven Eight Nine Zero'.split()
OURS = ('walk, fault', 'walk stopped', 'traffic_r#', 'traffic stopped', 'lights_r#', 'the traffic lights stopped', 'walkers_r#', 'the people on', 'no skipping of waits', 'walking about in buses', 'no more choosing', 'nav_r#', 'nav_voice_r#', 'bus_voice_r#', 'sound_r#', 'sound stopped', 'bus ride stopped', 'the buses are not', 'light inside stopped')          # how their warnings begin
STOP = .0015          # so often, in each picture, Play is stopped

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
class Props:
    def __init__(s, **k): s.__dict__.update(k)
    def set_editor_property(s, n, v): setattr(s, n, v)
    def get_editor_property(s, n): return getattr(s, n)
class Buses:
    """the moving buses: an actor for each journey, new ones whenever the clock is moved, as Unreal's sequence makes them"""
    def __init__(s, U, W7, Pawn, q):
        s.U, s.q, s.n, s.on, s.trips = U, q, 0, [], 0; R1, BV = sys.modules.get('ride_r1'), sys.modules.get('bus_voice_r1'); s.hours = list(range(2, 25)); s.tmp = None; s.places = [(p[1], p[2], p[3] - 165.0) for p in W7.SPOTS + W7.MORE + W7.CROW]
        try: s.talk = sorted((e[0], n) for n, L in BV._load()['buses'].items() for e in L)          # when which bus says something
        except Exception: s.talk = []
        s.kinds = ('lion', 'flight', 'redd', 'plaind', 'south', 'plain', 'red', 'brack', 'brackl', 'x94')
        if not all(os.path.isfile(f) for f in W7.RUNS.values()):          # which hours the sequences have: on the PC their own files say so
            s.tmp = tempfile.mkdtemp(prefix='runs_'); f = os.path.join(s.tmp, 'made_in_unreal.json'); json.dump(dict(hours=['%02d' % h for h in s.hours]), open(f, 'w')); W7.RUNS = {n: f for n in W7.RUNS}
            if R1: R1.DATA = os.path.join(s.tmp, 'live_buses.json')
        world = lambda b, v: (lambda c, n: U.Vector(b.loc.x + v.x * c - v.y * n, b.loc.y + v.x * n + v.y * c, b.loc.z + v.z))(math.cos(math.radians(b.rot.yaw)), math.sin(math.radians(b.rot.yaw)))
        inside = lambda b, v: (lambda c, n, x, y: U.Vector(x * c + y * n, y * c - x * n, v.z - b.loc.z))(math.cos(math.radians(b.rot.yaw)), math.sin(math.radians(b.rot.yaw)), v.x - b.loc.x, v.y - b.loc.y)
        class Body(U.StaticMeshActor):
            def __init__(b, mesh, tags=()): s.n += 1; super().__init__('Static Mesh Actor%d' % s.n); b.name = 'StaticMeshActor_%d' % s.n; b.tags = tags; b.parts = []; b.static_mesh_component = Props(static_mesh=types.SimpleNamespace(get_name=lambda: mesh, get_editor_property=lambda n: []))
            def get_name(b): return b.name
            def get_attached_actors(b): return list(b.parts)
            def get_attach_parent_actor(b): return None
            def get_actor_transform(b): return Props(loc=U.Vector(b.loc.x, b.loc.y, b.loc.z), rot=U.Rotator(0.0, 0.0, b.rot.yaw))
            def get_editor_property(b, n): return False
            def set_actor_hidden_in_game(b, v): pass
        class Seq(U.LevelSequenceActor):
            def __init__(b, label): super().__init__(label); b.pos = 0.0
            def get_sequence_player(b): return b
            def set_playback_position(b, p): b.pos = p.time; s.jump = s.jump or b._label == 'Live buses player'
            def play(b): pass
            def get_current_time(b): return Props(rate=Props(numerator=30, denominator=1), time=Props(frame_number=Props(value=int(b.pos * 30.0))))
        s.Body, s.Seq = Body, Seq; U.MathLibrary = types.SimpleNamespace(transform_location=world, inverse_transform_location=inside); L = U.GameplayStatics; L.get_all_actors_of_class_with_tag = staticmethod(lambda w, c, t: [a for a in U.ACTORS if isinstance(a, c) and t in getattr(a, 'tags', ())])
        Pawn.bus = None          # he can sit in a bus: then he goes where it goes
        def attach(p, b, *a): p.rel = inside(b, p.get_actor_location()); p.bus = b
        def detach(p, *a): p.loc = p.get_actor_location(); p.bus = None
        def go(p, v, *a): p.loc = v; p.rel = inside(p.bus, v) if p.bus else None; Pawn.moved += 1
        Pawn.attach_to_actor, Pawn.detach_from_actor, Pawn.set_actor_location = attach, detach, go; Pawn.set_actor_relative_location = lambda p, v, *a: setattr(p, 'rel', v); Pawn.get_actor_location = lambda p: world(p.bus, p.rel) if p.bus else p.loc
    def number(s, t):
        """the number of a bus that has something to say within the next minute, where there is one"""
        a = bisect.bisect_left(s.talk, (t + 2.0, '')); b = bisect.bisect_left(s.talk, (t + 50.0, '')); return s.q.choice(s.talk[a:b])[1] if b > a else '0'
    def begin(s):
        """a new game: the three players of the sequences"""
        s.jump = True; s.on = []; s.players = [s.Seq(n) for n in ('Live buses player', 'Live trains player', 'Live trains player Crowthorne')]; s.U.ACTORS += s.players
    def _gone(s, b, pawn):
        if pawn.bus is b: pawn.detach_from_actor()
        for a in [b] + b.parts: s.U.ACTORS.remove(a); a.static_mesh_component.__class__ = SG.Gone; a.__class__ = SG.Gone
    def go(s, dt, pawn):
        """a picture later: 20 s at a stop, 40 s on the way at 8 m/s, and then this journey is over and another bus comes"""
        for p in s.players: p.pos = (p.pos + dt) % (len(s.hours) * 3600.0)
        t = s.players[0].pos
        if s.jump: [s._gone(b, pawn) for b, *_ in s.on]; s.on = []; s.jump = False
        for i in range(20):
            k, u = divmod(t + 37.0 * i, 60.0)
            if i < len(s.on) and s.on[i][1] != k: s._gone(s.on[i][0], pawn); s.on[i] = None
            if i >= len(s.on) or s.on[i] is None:
                kind = s.q.choice(s.kinds); b = s.Body('SM_Bus_%s__livery' % kind, ('SequencerActor',)); b.parts = [s.Body('SM_Bus_%s_id_%s' % (kind, s.number(s.hours[int(t // 3600)] * 3600.0 + t % 3600.0)))]; b.rot = s.U.Rotator(0.0, 0.0, s.q.uniform(-180.0, 180.0)); s.U.ACTORS += [b] + b.parts; s.trips += 1; x, y, z = s.places[i % len(s.places)]; new = (b, k, x + s.q.uniform(-1500.0, 1500.0), y + s.q.uniform(-1500.0, 1500.0), z)
                if i < len(s.on): s.on[i] = new
                else: s.on.append(new)
            b, _, x, y, z = s.on[i]; d = 800.0 * max(0.0, u - 20.0); a = math.radians(b.rot.yaw); b.loc = s.U.Vector(x + d * math.cos(a), y + d * math.sin(a), z)
def car(U, W7, Pawn):
    """takes the place of drive_r1.tick: in with F, off at up to 13 m/s, always to the nearest piece of road ahead, out with F; the screen in the dashboard as drive_r1 asks for it"""
    from unittest.mock import MagicMock
    class Canvas:          # the screen in the dashboard, with a canvas to draw on that forgets everything
        def __getattr__(s, n): return lambda *a, **k: (s, U.Vector(640.0, 400.0, 0.0), s) if n.startswith('begin_') else U.Vector(60.0, 20.0, 0.0) if n.endswith('_size') else Canvas()
    U.RenderingLibrary = Canvas(); U.Vector2D = type('Vector2D', (), dict(__init__=lambda s, x=0.0, y=0.0: s.__dict__.update(x=x, y=y)))
    CAR = W7.CAR; S = CAR.S; held = [True]; told = dict(n=0, guided=0)
    def tick(w, pc, p, dt):
        CAR._same_game(w); f = pc.is_input_key_down(W7._key('F')); hit = f and not held[0]; held[0] = f; c = S['car']
        if c is None:
            if not hit: return False
            a = p.get_actor_location(); c = S['car'] = dict(x=a.x, y=a.y, z=a.z - 120.0, yaw=p.rot.yaw, v=0.0, scr=MagicMock(), K=dict(box=dict(height=150.0, length=440.0, width=180.0)), brk=0.0); S['view'] = told['n'] % 3 == 2; told['n'] += 1; return True
        if hit: S['car'] = None; return False
        NAV = CAR.NAV; r = NAV.G.get('route') if hasattr(NAV, 'G') else None; c['v'] += (1300.0 - c['v']) * min(1.0, dt); told['guided'] += r is not None
        if r:          # he follows the way he is shown
            e, n = NAV.RT._point_at(r['points'], r['_dist'], min(r['metres'], NAV.G['along'] + 12.0 + c['v'] * dt / 100.0))[:2]; x, y = (e - 488000.0) * 100.0, (168000.0 - n) * 100.0
            if math.hypot(x - c['x'], y - c['y']) > 50.0: c['yaw'] = math.degrees(math.atan2(y - c['y'], x - c['x']))
            d = min(c['v'] * dt, math.hypot(x - c['x'], y - c['y']))
        else: d = c['v'] * dt
        a = math.radians(c['yaw']); c['x'] += d * math.cos(a); c['y'] += d * math.sin(a); p.set_actor_location(U.Vector(c['x'], c['y'], c['z'] + 120.0), False, True)
        if NAV and S['view'] == 0: NAV.tick(w, c['scr'].static_mesh_component, c['x'], c['y'], c['yaw'], c['v'], dt)
        return True
    CAR.tick = tick; return told
def world(U):
    """everything of one game: the cars and traffic lights, and what belongs to the sky"""
    A = SG.actors(U, U.LOG); L = [U.DirectionalLight('Sun'), U.DirectionalLight('T4 moon'), U.SkyLight('sky'), U.PostProcessVolume('post'), U.VolumetricCloud('clouds'), U.ExponentialHeightFog('fog'), U.SkyAtmosphere('air')]
    L += [U.PointLight('T4_Shop_%d%s' % (i, 'u' if i % 2 else 'd'), U.Vector(-100000.0 + 700.0 * (i % 20), -140000.0 + 900.0 * (i // 20), 7800.0)) for i in range(200)] + [U.SpotLight('T4 street light %d' % i) for i in range(24)]; U.ACTORS += L; return A, L
def play(game, traffic, seed, secs):
    q = random.Random(seed); U, pc, now, text, Pawn, W = SG.stand_in(); sky(U); sys.path[:0] = [p for p in (os.path.join(game, 'drive_new'), game) if os.path.isdir(p)]; import walk_r7 as W7
    BU = Buses(U, W7, Pawn, q); told = car(U, W7, Pawn) if W7.CAR else dict(n=0, guided=0); W7.on(); A, L = world(U); BU.begin(); rode = said = 0; t = hold = 0.0; keys = set(); last = []; seen = collections.Counter(); first = {}; ms = []; times = collections.Counter(); games = 1; changes = 0; T = sys.modules.get('traffic_r1'); t0 = time.time(); gone = lambda o: setattr(o, '__class__', SG.Gone)
    NX = sys.modules.get('next_r1'); waits = lambda p: NX is not None and p.bus is None and not (W7.CAR and W7.CAR.S.get('car')) and bool(NX.platform(p.loc.x, p.loc.y, p.loc.z) or NX.stops(p.loc.x, p.loc.y))
    lamps = lambda: sum(getattr(c, 'n', 0) for a in A for c in a._comps)
    while t < secs:
        dt = q.choice(PICTURES); t += dt; now[0] += dt; hold -= dt; pc.just = set()
        off = [k for k, m, n in (('C', T, 'on'), ('N', sys.modules.get('sound_r1'), 'on')) if m and not m.S[n]] if hold <= 0.0 else ()
        if off and q.random() < .3: was = keys; keys = {off[0]}; hold = .1; last = last[-2:] + off[:1]; pc.just = keys - was          # the cars and the sounds come back after some seconds
        elif hold <= 0.0 and W7.PLACES and W7.PLACES.S.get('open') and q.random() < .8: was = keys; keys = set() if was else {q.choice(KEYS[-10:])}; hold = .1; last = last[-2:] + ['+'.join(keys) or '-']; pc.just = keys - was          # the list of places is open: he picks something
        elif hold <= 0.0 and waits(pc.pawn) and q.random() < .6: was = keys; keys = set() if was else {'Q'}; hold = .1; last = last[-2:] + ['+'.join(keys) or '-']; pc.just = keys - was          # he stands at a stop or on a platform: Q, and Q again
        elif hold <= 0.0: was = keys; keys = set(q.sample(KEYS, q.choice((0, 1, 1, 1, 2)))) | {k for k, p in (('LeftShift', .15), ('LeftControl', .1)) if q.random() < p} - ({'B'} if pc.pawn.bus and q.random() < .8 else set()) - ({'F'} if W7.CAR and W7.CAR.S.get('car') and q.random() < .8 else set()); hold = q.uniform(.05, 1.2); last = last[-2:] + ['+'.join(sorted(keys)) or '-']; pc.just = keys - was
        pc.keys = set(keys); n = len(U.LOG); BU.go(dt, pc.pawn); a = time.perf_counter(); W7._tick(dt); rode += pc.pawn.bus is not None; ms.append((time.perf_counter() - a) * 1000.0); times[T.S.get('label') if T else None] += 1
        for l in U.LOG[n:]: k = re.sub(r'\d+', '#', l)[:110]; seen[k] += 1; first.setdefault(k, 'game %d, %.1f s in all, a picture of %.4f s, keys %s: %s' % (games, t, dt, ' then '.join(last), l[:200]))
        if q.random() < STOP:          # Play is stopped, and what belonged to it can't be touched any more; a moment later it begins again
            changes += lamps(); [BU._gone(b, pc.pawn) for b, *_ in BU.on]; W[0] = None; U.ACTORS[:] = []; [gone(p) for p in BU.players]; [gone(c) for a in A for c in a._comps]; [gone(a.light_component) for a in L]; [gone(a) for a in A + L]
            for _ in range(q.choice((1, 3, 30))): W7._tick(1 / 60)
            now[0] = 0.0; W[0] = U.World(); pc.__init__(); A, L = world(U); BU.begin(); games += 1; keys = set()
    changes += lamps(); ms.sort(); M = lambda n: sys.modules.get(n); off = []
    for n, bad in (('walk_r7', lambda m: m.S['h'] is None), ('traffic_r1', lambda m: m.S['fail'] > 3 or W7.S.get('traf') is False), ('lights_r1', lambda m: m.S['fail'] > 3 or W7.S.get('lig') is False), ('walkers_r1', lambda m: 3 < m.S['fail'] < 9 or W7.S.get('wlk') is False), ('next_r1', lambda m: m.S['off']), ('choose_r1', lambda m: m.C['off']), ('open_r1', lambda m: m.R['off'] > 3), ('ride_r2', lambda m: W7.S.get('bus') is False), ('aboard_bus_r3', lambda m: m.A['off']), ('near_buses_r1', lambda m: W7.S.get('near') is False), ('sound_r2', lambda m: W7.S.get('snd') is False), ('bus_voice_r1', lambda m: m.S['dead']), ('nav_voice_r1', lambda m: m.S['dead'])):
        if M(n) and bad(M(n)): off.append(n)
    print('seed %d: %d pictures, %d games, %.0f minutes of play in %.0f s; %d changes of a traffic light; pictures at each time of day: %s' % (seed, len(ms), games, t / 60, time.time() - t0, changes, ', '.join('%s %d' % (k or 'without cars', v) for k, v in sorted(times.items(), key=str))))
    if BU.tmp: shutil.rmtree(BU.tmp)
    V, N = M('bus_voice_r1'), M('nav_voice_r1'); print('   he sat or walked in a bus in %d pictures, %d journeys went by; he got into a car %d times and was guided in %d pictures; pieces of announcements in the bus %d, of the sat-nav %d; Q told him %d times what comes next and skipped the wait %d times' % (rode, BU.trips, told['n'], told['guided'], V.S['said'] if V else 0, N.S['said'] if N else 0, sum(k == 'walknext' and s.startswith('Next ') for _, k, s in text), sum(k == 'walknext' and s.endswith('is coming') for _, k, s in text)))
    print('   the scripts need %.2f ms in half of the pictures, %.0f ms at most in 99 of 100, %.0f ms in the longest (T reads the cars of another time of day)' % (ms[len(ms) // 2], ms[int(len(ms) * .99)], ms[-1])); print('   given up: %s%s' % (', '.join(off) or 'nothing', '' if W7.S.get('sky') else '; the sky, and with it T and the shops')); [print('   %4d x  %s' % (v, first[k])) for k, v in seen.most_common()]; bad = [k for k in seen if k.startswith(OURS) and not re.search('no actor|no "Live', k)]; print('   faults in what install_r4.py brings: %s' % ('; '.join(bad) or 'none')); return not off and not bad
def pretend(to):
    """the two folders of the PC as they will be with every step in"""
    sys.argv[1:] = ['quick']; import test_install as X; net = X.I.read(X.R('bench', 'traffic', 'odd', 'traffic_net_r2.bin')); X.I.make_net = lambda g, p: net; G, C = X.pc(to, net=False)          # (the PC's own net gets the new marks: test_install.py does that; here the finished one is taken)
    for n in X.I.ORDER: r, o = X.cmd(G, C, 'do', n); assert r == 0, o
    shutil.rmtree(X.T, ignore_errors=True); return G, C
if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) >= 2: sys.exit(not play(os.path.abspath(a[0]), os.path.abspath(a[1]), int(a[2]) if len(a) > 2 else 1, float(a[3]) if len(a) > 3 else 3000.0))
    D = tempfile.mkdtemp(prefix='rough_'); G, C = pretend(D); bad = [s for s in (1, 2, 3) if subprocess.run([sys.executable, os.path.abspath(__file__), G, C, str(s)]).returncode]; shutil.rmtree(D); print('\n' + ('all right' if not bad else 'WRONG with seed %s' % bad)); sys.exit(bool(bad))
