"""lights_r1.py rehearsed with a stand-in for Unreal (job 30).   python3 test_lights.py [0800 ...]
1. prepare() in a pretend editor, with pretend shapes for the heads (the real ones are in signals.json, which isn't here): are the caps closed and in front of the lens, is every light where heads.json has it.
2. The game: on foot, by car, a jump across the town, the recording's end, another time of day, a time without a file, the cars switched off.  After every picture every light within 200 m is compared with the file, read by check_lights.py's own reader.
3. in_step: the cars' recording on the buses' second.
4. The time a picture takes."""
import collections, json, math, os, random, statistics, sys, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]; import unreal as U, check_lights as CL
bad = []
def say(*a): print(*a); sys.stdout.flush()
def must(ok, what):
    if not ok: bad.append(what); say('   WRONG:', what)
# ------------------------------------------------ the pretend editor
class Mesh:
    def __init__(s, name, D, paints): s.name, s.D, s.paints = name, D, paints
    def get_name(s): return s.name
class ISM(U.InstancedStaticMeshComponent):
    def __init__(s): super().__init__('c', '', None, 0); s.mesh = None; s.prop = {}
    def set_mobility(s, m): pass
    def set_static_mesh(s, m): s.mesh = m
    def set_collision_enabled(s, m): pass
    def set_editor_property(s, k, v): s.prop[k] = v
    def get_editor_property(s, k): assert k == 'static_mesh'; return s.mesh
    def add_instances(s, T, ids, world): assert world and not ids and all(isinstance(t, U.Transform) for t in T); s.inst += T
class EdActor(U.Actor):
    tags = ()
    def set_actor_label(s, l): s._label = l
    def set_folder_path(s, f): pass
    def set_editor_property(s, k, v): assert k in ('is_spatially_loaded', 'tags'); s.tags = v if k == 'tags' else s.tags
    def destroy_actor(s): U.ACTORS.remove(s)
    def get_components_by_class(s, c): return [q for q in s._comps if isinstance(q, U.InstancedStaticMeshComponent)]
class Editor:
    def get_game_world(s): return None
    def get_all_level_actors(s): return list(U.ACTORS)
    def spawn_actor_from_class(s, c, at): a = EdActor(); U.ACTORS.append(a); return a
class Subobjects:
    def k2_gather_subobject_data_for_instance(s, a): s.a = a; return ['root']
    def add_new_subobject(s, p): c = p['new_class_made']; s.a._comps.append(c); return c, ''
    def k2_find_subobject_data_from_handle(s, h): return h
class Any:
    def __getattr__(s, k): return k
def pretend():
    U.get_editor_subsystem = lambda c: Editor(); U.get_engine_subsystem = lambda c: Subobjects(); U.UnrealEditorSubsystem = U.EditorActorSubsystem = U.SubobjectDataSubsystem = object; U.EditorAssetLibrary = Any(); U.load_asset = lambda p: 'paint ' + p; U.Actor.__name__
    U.AddNewSubobjectParams = lambda parent_handle, new_class, blueprint_context: dict(new_class_made=ISM()); U.SubobjectDataBlueprintFunctionLibrary = types.SimpleNamespace(get_object=lambda h: h); U.ComponentMobility = types.SimpleNamespace(MOVABLE=1); U.CollisionEnabled = types.SimpleNamespace(NO_COLLISION=0)
    U.GameplayStatics.get_all_actors_with_tag = staticmethod(lambda w, t: [a for a in U.ACTORS if t in getattr(a, 'tags', ())])
def shapes(H, lights):
    """pretend signals.json: a head is three round lenses of 20 cm that look back at the traffic (-x), one of them lit; a box with a red man at every crossing"""
    def disc(z, r=10.0, x=-9.0, n=16): P = [[x, r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)] for k in range(n)]; c = [x, 0.0, z]; return dict(t=[[c, P[(k + 1) % n], P[k]] for k in range(n)], uv=None)
    M = {}
    for m in {h['mesh'] for h in H}: q = m.split('_')[3]; M[m] = {'sigblack': disc(290.0, 40.0, 5.0), 'red_on' if q == 'Stop' else 'red_off': disc(320.0), 'amber_off': disc(290.0), 'green_on' if q == 'Go' else 'green_off': disc(260.0)}
    M['SM_Sig_Push'] = {'yellow': disc(110.0, 12.0, 4.0), 'man_on': disc(118.0, 4.0, -4.0)}; W = [g for g in lights['groups'] if g['kind'] == 'walkers']; R = []
    for g in W:
        h = next(h for h in H if h['site'] == g['site'] and h['approach'] in g['approaches']); x, y, z, yaw = h['at']; R.append([x + 300.0, y - 200.0, z, yaw + 90.0])
    return dict(meshes=M, rows={'SM_Sig_Push': R})
def signals(J, L):
    m = types.ModuleType('w9_signals'); m.H = '/there'; m.PAINT = {k: '/P/' + k for k in ('red_off', 'amber_off', 'green_off')}; m.data = lambda: J
    def mesh(name, D, paints, nanite, home, solid=True):
        assert m.H == L.OWN and not nanite and not home and set(D) == set(paints) and all(t for t, u in D.values()); return Mesh(name, D, paints), (0, 0, 0), list(D), sum(len(t) for t, u in D.values())
    m.mesh = mesh; sys.modules['w9_signals'] = m; return m
def closed(T):
    """how many edges of these faces are open"""
    E = collections.Counter(); k = lambda p: tuple(round(v, 2) for v in p)
    for t in T:
        for a, b in ((0, 1), (1, 2), (2, 0)): E[k(t[a]), k(t[b])] += 1
    return sum((b, a) not in E for a, b in E)
def editor(L, lights):
    say('1. the pretend editor'); pretend(); H = json.load(open(os.path.join(HERE, 'heads.json'), encoding='utf-8')); del U.ACTORS[:]; J = shapes(H, lights); signals(J, L); n = L.prepare(); must(L.prepare() == 0, 'prepare() twice makes two'); a = U.ACTORS[0]; must(len(U.ACTORS) == 1 and n == len(a._comps), 'one actor with all parts')
    for c in a._comps:
        m = c.mesh; name = m.name[9:]
        for slot, (T, uv) in m.D.items():
            q = [b for b in ('cap', 'man') if name.startswith(b)]; nx = [(t[1][1] - t[0][1]) * (t[2][2] - t[0][2]) - (t[1][2] - t[0][2]) * (t[2][1] - t[0][1]) for t in T]; must(min(nx) > -1e-6 and max(nx) < 1e-6 or name.startswith('cap') or slot == 'cap' or all(v < 0 for v in nx), '%s looks the wrong way' % name)
            if name.startswith('cap'): x = [p[0] for t in T for p in t]; must(abs(min(x) + 9.0 + L.CAP) < 1e-6 and abs(max(x) + 9.0) < 1e-6 and closed(T) == 16, '%s is no cap' % name)
            elif not name.startswith('man'): must(all(abs(p[0] + 9.0 + L.FRONT) < 1e-6 for t in T for p in t), '%s stands in the wrong place' % name)
    # every light: once for every colour, at its place; the lens that is lit now is covered and the shining one is there
    by = {c.mesh.name[9:]: c for c in a._comps}; seen = collections.Counter()
    for (x, y, z, yaw, k, j, b), h in zip(L.heads(), H):
        if h['state'] == 'off': must(k is None, 'an off light has parts'); continue
        for q in ('red', 'amber', 'green'):
            t = by[q + '_' + k].inst[j]; on = t.translation.z > -1e5; seen[q, on] += 1; must(on == (q == {'go': 'green', 'stop': 'red'}[h['state']]), 'wrong lens at first'); must(not on or abs(t.translation.x - h['at'][0]) + abs(t.translation.y - h['at'][1]) + abs(t.translation.z - h['at'][2]) + abs(t.rotation.yaw - h['at'][3]) < 1e-6, 'lens in the wrong place')
        must(abs(by['cap_' + k].inst[j].translation.x - h['at'][0]) < 1e-6, 'cap in the wrong place')
    say('   %d parts, lenses shown at first %s, %d boxes with a man' % (n, dict(seen), sum(len(c.inst) for q, c in by.items() if q.startswith('man')))); return a, H
# ------------------------------------------------ the game
class Look:
    """what is lit now, from the parts themselves, against the file"""
    def __init__(s, L, a, H, shown): s.L = L; s.c = {c.mesh.name[9:]: c for c in a._comps}; s.H = H; s.shown = shown; s.late = {}; s.worst = 0; s.n = 0; s.k = [(h['at'][0], h['at'][1]) for h in H]; s.wait = 0
    def lit(s, i):
        q = s.L.heads()[i]
        return (0, 0, 0) if q[4] is None else tuple(int(s.c[c + '_' + q[4]].inst[q[5]].translation.z > -1e5) for c in s.L.LENS)
    def check(s, x, y, t, lab, what):
        for i, (hx, hy) in enumerate(s.k):
            if (hx - x) ** 2 + (hy - y) ** 2 > 20000.0 ** 2: continue
            s.n += 1; Z = s.shown.get(lab); w = int(Z.state(Z.of[i], [t])[0]) if Z else {'go': 3, 'stop': 1, 'off': 0}[s.H[i]['state']]; must(not (s.H[i]['state'] == 'off' and w), 'the file lights a light that is off')
            if s.lit(i) == s.L.LIT[w]: s.late.pop(i, None); continue
            s.late[i] = s.late.get(i, 0) + 1; s.worst = max(s.worst, s.late[i])
            if s.late[i] > s.wait: must(False, '%s: light %d shows %s instead of %s for %d pictures' % (what, i, s.lit(i), s.L.LIT[w], s.late[i])); s.late[i] = -10 ** 6
def game(L, a, H, labels):
    shown = {q: CL.Shown(os.path.join(HERE, 'lights_%s.bin' % q)) for q in labels}; W = U.World(); p = U.Actor('player'); p._label = 'player'; q = Look(L, a, H, shown); rng = random.Random(30); say('2. the game')
    def go(what, secs, x, y, vx, vy, t, lab, start=False, frozen=False, fps=60.0, wait=6):
        q.worst = 0; q.n = 0; q.late = {}; q.wait = wait; calls = 0; most = 0; n = int(secs * fps)
        for k in range(n):
            p.loc = U.Vector(x, y, 7000.0); m = L.tick(W, p, t, lab); calls += m; most = max(most, m); T = L.S['t']; q.check(x, y, T, lab, what) if (not start or k > 40) else None; x += vx / fps; y += vy / fps
            if not frozen: t += 1 / fps
            elif k == 0: time.sleep(.01)
        say('   %-58s %6d looks at lights, %4d lenses changed, at most %d in a picture, never later than %d pictures' % (what, q.n, calls, most, q.worst)); return t, x, y
    tb = lambda e, n: ((e - 488000) * 100.0, (168000 - n) * 100.0); lab = labels[0]; x, y = tb(486265, 168935)
    go('on foot at Twin Bridges, 3 minutes', 180, x, y, 120.0, 30.0, 100.0, lab, True); s = lambda n: next((h['at'][0], h['at'][1]) for h in H if h['site'] == n); a1, b1 = s('met_office'), s('coral_reef'); f = 3100.0 / math.dist(a1, b1); go('by car from the Met Office roundabout to Coral Reef at 70 mph', math.dist(a1, b1) / 3100.0, *a1, (b1[0] - a1[0]) * f, (b1[1] - a1[1]) * f, 1000.0, lab, True)
    for k in range(5): h = rng.choice(H); go('a jump across the town (to %s)' % h['site'], 8, h['at'][0] + 900, h['at'][1], 0.0, 0.0, rng.uniform(0, 3500), lab, True)
    h = next(h for h in H if h['site'] == 'met_office'); x, y = h['at'][:2]; go('the end of the recording', 6, x, y, 0, 0, shown[lab].seconds - 6.0, lab, True); go('  .. and it begins again', 6, x, y, 0, 0, 0.0, lab, wait=25)
    for other in labels[1:]: go('another time of day (%s)' % other, 20, x, y, 0, 0, 500.0, other, wait=25)
    go('a time without a file (2345): as they were built', 4, x, y, 0, 0, 10.0, '2345', wait=25); go('the cars switched off: the lights go on by themselves', 4, x, y, 0, 0, 200.0, lab, wait=25, frozen=True); must(L.S['own'] > 0, 'the lights stand still while the cars are off')
    # the little men
    D = L.load(lab); n = 0
    for j, (mx, my, mz, yaw, k, i, g) in enumerate(L.S['men']):
        W_ = D['when'][D['num'][g]]; C = D['what'][D['num'][g]]; t = next(a for a, c in zip(W_, C) if c == 3)
        for t2, want in ((t + 1.0, True), (t - 1.0, False)):
            p.loc = U.Vector(mx, my, mz)
            for _ in range(40): L.tick(W, p, t2, lab); t2 += 1e-4
            must((q.c[k].inst[i].translation.z > -1e5) == want, 'the man at %s' % g); n += 1
    say('   the little men at %d crossings: green when the file says so, %d looks' % (len(L.S['men']), n)); must(L.S['fail'] == 0 and not [w for w in U.LOG if 'lights_r1' in w], 'faults: %s' % U.LOG[-3:]); return W, p
def step(L, lab):
    """in_step: a pretend module of cars and a pretend clock of the buses"""
    say('3. in step with the buses'); D = L.load(lab); T = types.SimpleNamespace(S=dict(t=0.0, label=lab, on=True), n=0); T._clear = lambda: setattr(T, 'n', T.n + 1); C = dict(now=float(D['start']), run=True); rng = random.Random(4)
    def go(what, secs, clears, still=False, gives=True):
        T.n = 0; fast = slow = 1.0; last = None; k = 0.0
        while k < secs:
            dt = rng.choice((1 / 60, 1 / 60, 1 / 45, 1 / 30)) if rng.random() > .004 else .5; k += dt; C['now'] += dt if C['run'] else 0.0
            if T.S['on']: T.S['t'] += min(dt, .2); T.S['t'] -= D['T'] if T.S['t'] >= D['T'] else 0.0          # here a long picture counts less for the cars
            a = T.S['t']; n = T.n; r = L.in_step(None, T, lambda w: C['now'] if gives else None, dt); must((r is None) == (not gives or not T.S['on'] or still and k > 1.0) or k < 1.0, '%s: gives %r' % (what, r))
            if T.n == n: q = 1.0 + (T.S['t'] - a) / dt; fast = max(fast, q); slow = min(slow, q)
        off = (C['now'] - D['start'] - T.S['t'] + D['T'] / 2) % D['T'] - D['T'] / 2; must(T.n == clears, '%s: %d jumps instead of %d' % (what, T.n, clears)); must(.899 < slow and fast < 1.101, '%s: the cars go %.2f to %.2f times as fast' % (what, slow, fast)); say('   %-66s %+.2f s apart after %d s, %d jumps, cars at %.2f to %.2f of their speed' % (what, off, secs, T.n, slow, fast)); return off
    C['now'] -= 1.0; must(abs(go('the buses set to their time a second after the cars', 20, 0)) < .1, 'not in step'); must(abs(go('five minutes with long pictures in between', 300, 0)) < .3, 'not in step'); C['now'] += 1800.0; must(abs(go('the clock is moved on by half an hour', 10, 1)) < .1, 'not in step')
    T.S['on'] = False; go('the cars are off for a minute', 60, 0); T.S['on'] = True; must(abs(go('  .. and on again', 10, 1)) < .1, 'not in step'); C['now'] += D['T'] - T.S['t'] - 5.0; T.S['t'] = D['T'] - 5.0; must(abs(go('the recording ends and begins again, the buses drive on', 20, 0)) < .1, 'not in step')
    go('no clock', 10, 0, gives=False); C['run'] = False; go('a clock that stands still', 30, 0, still=True); T.S['label'] = '2345'; must(L.in_step(None, T, lambda w: 1.0, .02) is None, 'in step with a time that has no lights')
def timing(L, W, p, lab):
    say('4. the time (this machine, the calls into Unreal are the stand-in\'s)'); U.CHECK = False
    at = lambda n: next((q[0], q[1]) for q, h in zip(L.heads(), L._raw) if h['site'] == n); L._raw = json.load(open(os.path.join(HERE, 'heads.json'), encoding='utf-8')); G = collections.Counter((int(q[0] // 20000), int(q[1] // 20000)) for q in L.heads()); (i, j), n = G.most_common(1)[0]
    for what, (x, y), vx, vy in (('on foot at Twin Bridges', at('twin_bridges'), 120.0, 0.0), ('by car past the Sports Centre', at('sports_centre'), 300.0, 2000.0), ('on foot in Crowthorne', at('dukes_new_wok'), 0.0, 120.0), ('where most lights stand', (i * 20000 + 10000, j * 20000 + 10000), 1.0, 0.0), ('a quiet street (Ringwood)', (-230000.0, 160000.0), 100.0, 0.0)):
        ms = []; t = 600.0
        for k in range(60 * 60): p.loc = U.Vector(x, y, 7000.0); a = time.perf_counter(); L.tick(W, p, t, lab); ms.append((time.perf_counter() - a) * 1000); t += 1 / 60; x += vx / 60; y += vy / 60
        ms = ms[60:]; say('   %-28s %d lights within reach: %.4f ms a picture on average, %.3f worst of 95 in 100, %.3f worst of 999 in 1000, %.3f worst' % (what, sum(map(len, L.S['groups'].values())), statistics.mean(ms), sorted(ms)[int(len(ms) * .95)], sorted(ms)[int(len(ms) * .999)], max(ms))); must(statistics.mean(ms) < .2 and sorted(ms)[int(len(ms) * .999)] < .2, 'too slow')
def main():
    labels = [a for a in sys.argv[1:] if a.isdigit()] or [q for q in ('0800', '1400', '1730') if os.path.exists(os.path.join(HERE, 'lights_%s.bin' % q))]; had = os.path.exists(os.path.join(HERE, 'lights_men.json')); import lights_r1 as L; lights = CL.Shown(os.path.join(HERE, 'lights_%s.bin' % labels[0])).head
    try: a, H = editor(L, lights); W, p = game(L, a, H, labels); step(L, labels[0]); timing(L, W, p, labels[0])
    finally:
        if not had and os.path.exists(os.path.join(HERE, 'lights_men.json')): os.remove(os.path.join(HERE, 'lights_men.json'))
    say('\nall right' if not bad else '\n%d things wrong' % len(bad))
if __name__ == '__main__': main(); sys.exit(bool(bad))
