"""Plays the map without anybody at the keyboard and writes down what happens: jumps to every place, walks, rides a bus and a train, drives a car, changes time and weather.   Claude, 25 December 2026.
Only for my own second editor.      import pie_test as t; t.go()      result: Saved\\Claude_2026-12-24\\pie_test.json, pie_test.txt"""
import json, math, os, sys, time, traceback, unreal
P = r'C:/Town/Data/Incoming/Claude_2026-12-24/unreal_scripts_r16'
for q in (P + '/drive_new', P):
    if q not in sys.path: sys.path.insert(0, q)
OUT = r'C:/Town/Saved/Claude_2026-12-24/'
K = dict(down=set(), h=None, gen=None, log=[], dts=[], t0=0.0)
SL, V, TT, NO = unreal.SystemLibrary, unreal.Vector, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, unreal.DrawDebugTrace.NONE
class PC:
    """the real player's controller, only that the keys come from this test"""
    def __init__(s, pc): object.__setattr__(s, 'pc', pc)
    def __getattr__(s, n): return getattr(object.__getattribute__(s, 'pc'), n)
    def is_input_key_down(s, k): return str(k.get_editor_property('key_name')) in K['down']
class GS:
    def __getattr__(s, n): return getattr(unreal.GameplayStatics, n)
    def get_player_controller(s, w, i): q = unreal.GameplayStatics.get_player_controller(w, i); return PC(q) if q else None
class U:
    GameplayStatics = GS()
    def __getattr__(s, n): return getattr(unreal, n)
def say(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); K['log'].append(s); open(OUT + 'pie_test.txt', 'a', encoding='utf-8').write(s + '\n')
def world(): return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
def me(): w = world(); pc = unreal.GameplayStatics.get_player_controller(w, 0) if w else None; return w, pc, (pc.get_controlled_pawn() if pc else None)
def wait(s):
    t = 0.0
    while t < s: t += (yield)
def there(W, most=25.0):
    """until the place is complete (arrive_r1 keeps the picture black that long)"""
    A = getattr(W, 'ARRIVE', None); t = 0.0
    while A and A.busy() and t < most: t += (yield)
    return t
def press(*k):
    K['down'] = set(k); yield; yield; K['down'] = set(); yield
def ray(w, a, b, skip=()):
    h = SL.line_trace_single(w, a, b, TT, True, list(skip), NO, True)
    if not h: return None
    t = h.to_tuple(); c = t[10]; m = c.get_editor_property('static_mesh') if isinstance(c, unreal.StaticMeshComponent) else None; return t[5], t[7], (m.get_name() if m else (c.get_class().get_name() if c else '?'))
def around(w, p):
    a = p.get_actor_location(); D = {}
    f = ray(w, a, V(a.x, a.y, a.z - 400), [p]); u = ray(w, a, V(a.x, a.y, a.z + 5000), [p]); L = []
    for i in range(8): q = ray(w, a, V(a.x + 3000 * math.cos(i * math.pi / 4), a.y + 3000 * math.sin(i * math.pi / 4), a.z), [p]); L.append(round(math.dist((q[0].x, q[0].y), (a.x, a.y)) / 100, 1) if q else 30)
    return dict(at=[round(a.x), round(a.y), round(a.z)], eye=round((a.z - f[0].z) / 100, 2) if f else None, on=f[2] if f else None, above=[round((u[0].z - a.z) / 100, 1), u[2]] if u else None, near=L)
def volumes(w, p):
    """what of the town's volumes has come into the game"""
    a = p.get_actor_location(); L = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PCGVolume)); parts = cars = near = inst = 0; best = None
    for v in L:
        for c in v.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property('static_mesh'); parts += 1; k = c.get_instance_count(); inst += k
            if m and m.get_name().startswith('SM_Car_') and not m.get_name().endswith('_glass'):
                cars += k
                for i in range(k):
                    q = c.get_instance_transform(i, True); d = math.hypot(q.translation.x - a.x, q.translation.y - a.y) if q else 1e9; near += d < 6000
                    if best is None or d < best[0]: best = (d, q.translation.x, q.translation.y, q.translation.z, m.get_name())
    K['car'] = best; return {'volumes': len(L), 'parts': parts, 'things': inst, 'cars': cars, 'cars within 60 m': near, 'nearest': (round(best[0]), best[4]) if best else None}
def plan(box=None, parts=('sky', 'bus', 'train', 'car')):
    import importlib; NM = 'walk_r6' if open(P + '/../render_jobs/map_now.txt').read().strip() == 'v4_1' else 'walk_r7'; W = importlib.import_module(NM)
    R = K['res']; say(NM, 'loaded; sky', bool(W.SKY), 'rain', bool(W.RAIN), 'sound', bool(W.SOUND), 'ride', bool(W.RIDE), 'car', bool(W.CAR), 'traffic', bool(W.TRAFFIC)); u = U(); W.unreal = u
    W.on(); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play(); t = time.time()
    while not me()[2]:
        yield
        if time.time() - t > 120: say('NO GAME after 120 s'); return
    say('the game runs after %.0f s' % (time.time() - t)); yield from wait(4.0); w, pc, p = me(); say('player', p.get_class().get_name(), around(w, p)); n = len(K['dts']); say('frames a second: %.0f' % (1 / max(1e-3, sum(K['dts'][-30:]) / max(1, len(K['dts'][-30:])))))
    old = [q.get_actor_label() for q in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor) if str(q.get_folder_path()).startswith('Held for owner')]; say('old held things that are in the game all the same: %d %s' % (len(old), old[:3]))
    say('parts that gave up:', [k for k in ('sky', 'car', 'snd', 'bus', 'traf', 'tour') if not W.S.get(k, True)])
    for L, name in ((W.SPOTS, 'SPOTS'), (W.MORE, 'MORE'), (list(W.THIRD.values()) + list(W.SHIFTED.values()), 'THIRD'), (getattr(W, 'CROW', ()), 'CROW')):
        for s in L:
            if box and not (box[0] <= s[1] < box[2] and box[1] <= s[2] < box[3]): continue
            W.jump(PC(pc), p, s); yield from wait(1.6); n_ = yield from there(W); q = around(w, p); R['places'][s[0]] = q; say('  %-40s eye %s on %s above %s nearest %s; complete after %.1f s' % (s[0], q['eye'], q['on'], q['above'], min(q['near']), n_ + 1.6))
    if hasattr(W, 'CROW') and 'crow' in parts:          # K goes from place to place in Crowthorne, Left Shift + K back
        for keys in (('K',), ('K',), ('LeftShift', 'K'), ('LeftShift', 'K')): yield from press(*keys); yield from wait(1.6); yield from there(W); q = around(w, p); a = p.get_actor_location(); s = min(W.CROW, key=lambda c: math.dist((c[1], c[2]), (a.x, a.y))); say('%s -> %s, %.1f m from it, eye %s on %s' % (' + '.join(keys), s[0], math.dist((s[1], s[2]), (a.x, a.y)) / 100, q['eye'], q['on']))
    # time and weather
    for i in range(3 if 'sky' in parts else 0): yield from press('T'); yield from wait(1.0); say('T ->', W.SKY.TIMES[W.SKY.S['i']] if W.SKY else None, 'still working', W.S['sky'])
    for i in range(3 if 'sky' in parts else 0): yield from press('R'); yield from wait(1.0); say('R ->', W.RAIN.S.get('i') if W.RAIN else None, 'still working', W.S['sky'])
    if 'winter' in parts and getattr(W, 'WINTER', None):          # L: the trees lose their leaves, the sun stands low; L again: all back
        def kinds():
            L = [c.get_editor_property('static_mesh') for v in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PCGVolume) if ' trees ' in v.get_actor_label() for c in v.get_components_by_class(unreal.InstancedStaticMeshComponent)]; N = [m.get_name() for m in L if m]; return len(N), sum(n.endswith('_W') for n in N), sum(W.WINTER.bare(n) for n in N), sorted(set(N))
        k0 = kinds(); say('trees: %d groups, %d bare, %d with leaves to lose' % k0[:3]); yield from press('L'); yield from wait(1.0); n0 = len(K['dts']); t = 0.0
        while W.WINTER.S['todo'] and t < 60.0: t += (yield)
        yield from wait(3.0); k1 = kinds(); d = sorted(K['dts'][n0:]); say('L -> winter %s: %d groups, %d bare, %d still with leaves, %d without a twin, after %.1f s, slowest picture %.0f ms; time %s, sun %.1f degrees high; still working %s' % (W.WINTER.S['on'], *k1[:3], W.WINTER.S['miss'], t, d[-1] * 1000, W.SKY.TIMES[W.SKY.S['i']][0], W.SKY.S['now']['h'], W.S['win']))
        for i in range(3): yield from press('T'); yield from wait(3.0); say('   T ->', W.SKY.TIMES[W.SKY.S['i']][0], 'sun %.1f' % W.SKY.S['now']['h'], 'still working', W.S['sky'])
        yield from press('L'); t = 0.0; yield from wait(1.0)
        while W.WINTER.S['todo'] and t < 60.0: t += (yield)
        yield from wait(3.0); k2 = kinds(); say('L -> summer: %d bare, the same trees as before %s; time %s, sun %.1f; still working %s' % (k2[1], k2[3] == k0[3], W.SKY.TIMES[W.SKY.S['i']][0], W.SKY.S['now']['h'], W.S['win']))
    if 'fly' in parts:
        a = p.get_actor_location(); yield from press('X'); yield from wait(2.5); b = p.get_actor_location(); say('X: %.1f m up, flying %s, max speed %s' % ((b.z - a.z) / 100, W.S.get('fly'), p.get_component_by_class(unreal.FloatingPawnMovement).get_editor_property('max_speed')))
        for i in range(120): p.add_movement_input(V(1, 0, 0), 1.0); yield
        c = p.get_actor_location(); say('   two seconds or so straight on: %.0f m, height kept within %.1f m' % (math.dist((b.x, b.y), (c.x, c.y)) / 100, abs(c.z - b.z) / 100)); yield from press('X'); yield from wait(1.2); q = around(w, p); say('X again: eye %s on %s above %s' % (q['eye'], q['on'], q['above']))
    if 'tour' in parts and W.TOUR:          # the guided tour, quickly: every place, how far the camera goes, whether it stays above ground and out of walls
        T = W.TOUR; keep = (T.BLACK, T.SHOW, T.NAMES); at = T._spots((W.SPOTS, W.MORE, W.THIRD, W.SHIFTED) + ((W.CROW,) if hasattr(W, 'CROW') else ())); T.NAMES = tuple(n for n in T.NAMES if not box or (box[0] <= at[n][1] < box[2] and box[1] <= at[n][2] < box[3])); say('tour:', len(T.NAMES), 'places in this part'); T.BLACK, T.SHOW = 1.6, 1.4; yield from press('J'); say('J: tour on', T.S['on'], 'still working', W.S['tour']); t = 0.0; seen = {}
        while T.S['on'] and t < 480.0:
            t += (yield); q = T.S['q']
            if q and T.S['t'] > T.BLACK + T.SHOW * .5 and T.S['i'] not in seen:
                c = p.get_actor_location(); g = ray(w, c, V(c.x, c.y, c.z - 6000), [p]); L = []
                for i in range(8): r_ = ray(w, c, V(c.x + 300 * math.cos(i * math.pi / 4), c.y + 300 * math.sin(i * math.pi / 4), c.z), [p]); L.append(round(math.dist((r_[0].x, r_[0].y), (c.x, c.y)) / 100, 1) if r_ else 3.0)
                seen[T.S['i']] = 1; say('   %-38s %s %.1f m; half way %.1f m over %s, nearest wall %.1f' % (T.S['spot'][0], q['kind'], q['d'] / 100, (c.z - g[0].z) / 100 if g else -1, g[2] if g else None, min(L)))
        yield from wait(1.5); q = around(w, p); say('tour ended after %.0f s, %d places, on %s, still working %s; eye %s on %s; fade %s' % (t, len(seen), T.S['on'], W.S['tour'], q['eye'], q['on'], T.S.get('nofade', 'works')))
        yield from press('J'); yield from wait(4.5); K['down'] = {'W'}; yield; yield; yield; K['down'] = set(); yield from wait(1.5); q = around(w, p); say('ended by walking: on %s, eye %s on %s' % (T.S['on'], q['eye'], q['on'])); T.BLACK, T.SHOW, T.NAMES = keep
    # the cars on the roads: how many, how long each picture takes, does one stop for him
    if 'traffic' in parts and W.TRAFFIC:
        T = W.TRAFFIC; say('traffic:', T.VERSION, 'data', os.path.isdir(T.DATA), sorted(os.listdir(T.DATA))[:12] if os.path.isdir(T.DATA) else '')
        for s in [q for q in list(W.SPOTS) + list(W.MORE) if (not box or (box[0] <= q[1] < box[2] and box[1] <= q[2] < box[3]))][:4]:
            W.jump(PC(pc), p, s); yield from wait(1.0); yield from there(W); yield from wait(2.0); n0 = len(K['dts']); yield from wait(6.0); d = sorted(K['dts'][n0:]); say('  %-34s %s; pictures: middle %.1f ms, slowest %.0f ms; still on %s' % (s[0], T.status(), d[len(d) // 2] * 1000, d[-1] * 1000, W.S['traf']))
        near = min(T.S['shown'].values(), key=lambda v: abs(getattr(v, 'x', 0) - p.get_actor_location().x) + abs(getattr(v, 'y', 0) - p.get_actor_location().y)) if T.S['shown'] else None
        if near is not None:
            say('   the nearest one:', {k: getattr(near, k) for k in getattr(type(near), '__slots__', ()) if hasattr(near, k) and isinstance(getattr(near, k), (int, float))})
        yield from press('C'); yield from wait(1.0); say('   C ->', T.S['on'], T.status()); yield from press('C'); yield from wait(1.0); say('   C ->', T.S['on'], T.status())
    # bus and train
    if W.RIDE and not hasattr(W.RIDE, '_off0'):
        W.RIDE._off0 = W.RIDE._off
        def _why(w, pc, p, why=''): say('   he gets off at', [round(v) for v in W.RIDE.S['at'] or ()], 'because:', why or 'he wanted to', 'speed %.0f km/h' % (W.RIDE.S['v'] * 3.6)); return W.RIDE._off0(w, pc, p, why)
        W.RIDE._off = _why
    for keys, what in ((('B',), 'bus'), (('LeftShift', 'B'), 'train')):
        if what not in parts: continue
        yield from press(*keys); yield from wait(.6)
        if not W.RIDE or not W.RIDE.S['bus']: say(what, 'NOT ON BOARD', len(W.RIDE.bodies(w, what == 'train')) if W.RIDE else '', 'on the road'); continue
        say(what, 'on board:', W.RIDE.S['name'], W.RIDE.S['mesh'], around(w, p)['at']); a = p.get_actor_location(); mx = 0.0; way = 0.0; b = a; t = 0.0
        while t < 45.0:
            dt = yield; t += dt; c = p.get_actor_location(); way += math.dist((c.x, c.y), (b.x, b.y)) / 100; b = c; mx = max(mx, W.RIDE.S['v'])
            if int(t / 10) != int((t - dt) / 10): yield from press('V')
        say(what, 'rode %.0f m in %.0f s, fastest %.0f km/h, still on board %s, sound on %s' % (way, t, mx * 3.6, bool(W.RIDE.S['bus']), W.S['snd'])); t = 0.0
        if W.RIDE.S['bus']: yield from press('B')
        while W.RIDE.S['bus'] and t < 60.0: t += (yield)
        yield from wait(1.5); q = around(w, p); say(what, 'off after %.0f s: eye %s on %s nearest %s' % (t, q['eye'], q['on'], min(q['near'])))
        if W.RIDE.S['bus']: yield from press('B'); yield from press('B')
        yield from wait(1.0)
    # a car
    if 'car' not in parts: C = None
    else:
        W.jump(PC(pc), p, W.SPOTS[0]); C = W.CAR; yield from wait(1.0); yield from there(W)
        for t in (2.0, 3.0, 5.0, 10.0, 15.0):
            yield from wait(t); n = volumes(w, p); say('   things round here after %.0f s more:' % t, n)
            if n['cars within 60 m']: break
        if K.get('car'):          # F works beside a car (3.5 m): walk up to the nearest one
            d, x, y, z, _n = K['car']; a = p.get_actor_location(); f = min(1.0, 260.0 / max(d, 1.0)); p.set_actor_location(V(x + (a.x - x) * f, y + (a.y - y) * f, z + 175.0), False, True); W.S['n'] = 0; yield from wait(1.0); say('   beside it:', around(w, p))
        yield from press('F'); yield from wait(1.5); say('   the car script says:', {k: (len(v) if hasattr(v, '__len__') else v) for k, v in C.S.items() if k in ('vols', 'car', 'msg', 'round', 'near', 'game', 'who', 'err')})
    if C is None: pass
    elif not C.S.get('car'): say('car: NOT IN', W.S['car'], C.S.get('log', [])[-3:] if C else '')
    else:
        c = C.S['car']; x, y = c['x'], c['y']; say('car', c.get('kind'), 'taken at', round(x), round(y)); K['down'] = {'W'}; mx = 0.0; t = 0.0
        while t < 6.0: t += (yield); mx = max(mx, abs(c.get('v', 0.0)))
        K['down'] = {'SpaceBar'}; yield from wait(2.0); K['down'] = {'S'}; yield from wait(3.0); K['down'] = set(); say('car drove %.0f m, fastest %s' % (math.hypot(c['x'] - x, c['y'] - y) / 100, round(mx, 1)), 'working', W.S['car']); yield from press('F'); yield from wait(1.5); say('out again', not C.S.get('car'), around(w, p)['eye'])
    say('parts that gave up:', [k for k in ('sky', 'car', 'snd', 'bus', 'traf', 'tour') if not W.S.get(k, True)])
    d = sorted(K['dts']); say('frames: middle %.0f ms, slowest %.0f ms' % (d[len(d) // 2] * 1000, d[-1] * 1000)); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play(); t = time.time()
    while world() and time.time() - t < 30: yield
    W.unreal = unreal; W.on(); say('game over: DONE')
def _t(dt):
    try:
        K['dts'].append(dt); K['gen'].send(dt if K['on'] else None); K['on'] = True
    except StopIteration: stop('done')
    except Exception: say('FAULT ' + traceback.format_exc()[-1500:]); stop('fault')
def stop(why=''):
    if K['h'] is not None: unreal.unregister_slate_post_tick_callback(K['h']); K['h'] = None
    json.dump(K['res'], open(OUT + 'pie_test.json', 'w')); open(OUT + 'pie_test.txt', 'a').write('stopped: %s\n' % why)
def quick():
    """full speed although another window is in front (this session only, nothing is saved)"""
    try: unreal.load_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings').set_editor_property('bThrottleCPUWhenNotForeground', False)
    except Exception as e: say('quick:', repr(e)[:120])
def go(box=None, parts=('sky', 'bus', 'train', 'car'), fresh=True):
    open(OUT + 'pie_test.txt', 'w' if fresh else 'a').write(''); K.update(gen=plan(box, parts), on=False, res=dict(places={}), dts=[]); K['h'] = unreal.register_slate_post_tick_callback(_t); quick(); print('started')
