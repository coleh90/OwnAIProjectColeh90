"""python3 test_choose.py [choices 200]     job 23: the list of places in the car and on foot, with the real places_r1.py, nav_r3.py and route.bin; Unreal and the car are stand-ins (../../round2/ue_nav.py)

foot      the same random keys into two copies of places_r1, one with choose_r1 in front of it: every text, jump and key that comes back is the same
spots     are the 248 spots of car_stops.json places where a car may stop?  Judged from the raw roads (../../round2/raw.py), not with car_stops.py's own words
choices   so many random choices, three of four in the car: whole names, half-typed ones, a word from the middle, by group and page; does it guide there, does nobody jump, does the last sentence name the right side?
drives    driven to the end by a simple driver, half of them seen from outside
cases     Tab twice, stop guiding, getting out with the list open, no way there, a new game, keys that mustn't reach the car, a fault inside
times     what it costs in one picture"""
import collections, importlib.util, json, math, os, random, re, sys, time, types
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'satnav'), os.path.join(HERE, '..', '..', 'round2')]
import ue_nav as UE, raw
U = UE.U; TEXT = {}; LOG = []; FAULTS = []; clock = time.perf_counter
class Key:
    def set_editor_property(s, n, v): s.k = v
class Vector:
    def __init__(s, x=0.0, y=0.0, z=0.0): s.x, s.y, s.z = x, y, z
class SystemLibrary:
    @staticmethod
    def print_string(w, s, a, b, c, secs, key): TEXT[key] = (s, UE.TIME[0] + secs); LOG.append((key, s))
U.Key, U.Vector, U.SystemLibrary = Key, Vector, SystemLibrary; U.FloatingPawnMovement = 'move'; U.WidgetLibrary = types.SimpleNamespace(set_focus_to_game_viewport=lambda: None); U.WorldPartitionBlueprintLibrary = types.SimpleNamespace(get_actor_descs=lambda: []); U.Actor = 'actor'; U.GameplayStatics.get_all_actors_of_class = staticmethod(lambda w, c: [])
del sys.modules['places_r1']
def copy(name):
    q = importlib.util.spec_from_file_location(name, os.path.join(HERE, 'places_r1.py')); m = importlib.util.module_from_spec(q); sys.modules[name] = m; q.loader.exec_module(m); return m
PL = copy('places_r1'); PLAIN = copy('places_r1_plain'); import choose_r1 as CH; NAV = CH.NAV; RT, VO = NAV.RT, NAV.VO; UE.WARN.clear()
RAW = raw.places(); Q0 = random.Random(23)
def cm(e, n): return (e - 488000) * 100, (168000 - n) * 100
def en(x, y): return 488000 + x / 100, 168000 - y / 100
def data(groups):
    """a list like the game's: where one stands who jumps there, the way he looks, and for half of them the middle of the place itself"""
    L = []
    for i, p in enumerate(RAW):
        x, y = cm(p['east'], p['north']); yaw = Q0.uniform(-180, 180); r = dict(name=p['name'], at=[x, y, 0.0, yaw, 0.0], also=[])
        if i % 2: a = math.radians(yaw + Q0.uniform(-30, 30)); d = Q0.uniform(1000, 3000); r['spot'] = [x + d * math.cos(a), y + d * math.sin(a), 2500.0]
        L.append(r)
    return dict(groups=[['Group %d' % (g + 1), [i for i in range(len(L)) if i % groups == g]] for g in range(groups)], places=L)
class PC:
    def __init__(s): s.keys = set(); s.ignore = 0
    def is_input_key_down(s, k): return k.k in s.keys
    def set_ignore_move_input(s, v): s.ignore = max(0, s.ignore + (1 if v else -1))
    def get_control_rotation(s): return types.SimpleNamespace(yaw=0.0)
class Pawn:
    x = y = 0.0
    def get_actor_location(s): return Vector(s.x, s.y, 165.0)
    def get_component_by_class(s, c): return None
class Game:
    """what walk_r7 does with the two modules, and a car like drive_r1's"""
    def __init__(s, mod, wrapped, groups=7):
        s.PL = mod; mod.DATA = DATA[groups]; s.pc = PC(); s.p = Pawn(); s.w = UE.World(); s.jumps = []; CAR = s.CAR = types.ModuleType('drive_r1'); CAR.S = dict(car=None, view=0, keys={}); CAR.NAV = None; s.asked = 0
        def key(n):
            if n not in CAR.S['keys']: k = Key(); k.k = n; CAR.S['keys'][n] = k
            return CAR.S['keys'][n]
        CAR.key = key; s.G = dict(S=dict(clk=None, fly=False), RIDE=None, CAR=CAR, TOUR=None, jump=lambda pc, p, r: s.jumps.append(r)); s.scr = UE.Screen('car'); mod._fresh(); wrapped and CH.wrap(mod, CAR)
    def get_in(s, e, n, compass=0.0, view=0): x, y = cm(e, n); s.CAR.S['car'] = dict(x=x, y=y, yaw=compass - 90.0, v=0.0, scr=types.SimpleNamespace(static_mesh_component=s.scr)); s.CAR.S['view'] = view
    def get_out(s): s.CAR.S['car'] = None
    def picture(s, new=(), dt=1 / 60):
        UE.TIME[0] += dt; back = s.PL.tick(s.w, s.pc, s.p, dt, set(new), s.G); c = s.CAR.S['car']
        if c is not None:
            s.steer = {k for k in ('W', 'A', 'S', 'D', 'F', 'V') if s.pc.is_input_key_down(s.CAR.key(k))}
            if s.CAR.NAV and s.CAR.S['view'] == 0: s.CAR.NAV.tick(s.w, c['scr'].static_mesh_component, c['x'], c['y'], c['yaw'], c['v'], dt)
        return back
    def press(s, *keys, hold=2, rest=2):
        s.pc.keys |= set(keys); r = [s.picture() for _ in range(hold)]; s.pc.keys -= set(keys); return r + [s.picture() for _ in range(rest)]
    def type(s, text):
        for k in text.upper():
            if k == ' ': s.press('SpaceBar')
            elif k.isalpha(): s.press(k)
            elif k.isdigit(): s.press(DIGIT[int(k)])
    def run(s, secs, until=None):
        for _ in range(int(secs * 60)):
            s.picture()
            if until and until(): return True
        return False
DIGIT = ('Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine'); DATA = {7: data(7), 11: data(11)}
def name(): d = NAV.guiding(); return d and d[0]
def shown(key): t = TEXT.get(key); return t[0] if t and t[1] > UE.TIME[0] else ''
def put(name, ok, what=''): FAULTS.extend([] if ok else [name]); print('%-66s %-5s %s' % (name, 'ok' if ok else 'FAULT', what)); sys.stdout.flush()
def fresh():
    NAV.stop(); NAV.forget(); NAV.speak = None; NAV.G['warned'] = False; UE.WARN.clear(); TEXT.clear(); LOG.clear(); CH.C.update(mine=False, hint=False, told=0, off=False); UE.TIME[0] += 1000.0
def plain(m):
    """places_r1 as it was, without anything in front"""
    if getattr(m.tick, 'choose', False): m.tick, m._draw, m._go = CH.OLD['tick'], CH.OLD['draw'], CH.OLD['go']

def foot(n=60):
    q = random.Random(5); KEYS = list('ABCDEFGHIJKLMNOPQRSTUVWXYZ') + list(DIGIT) + ['Tab', 'Enter', 'BackSpace', 'SpaceBar', 'Y', 'LeftAlt', 'Tab', 'Tab', 'Enter', 'NumPadThree']; same = pictures = jumps = opened = 0; first = ''
    for k in range(n):
        out = []; seed = q.random(); groups = q.choice((7, 11))
        for mod, wrapped in ((PL, True), (PLAIN, False)):
            fresh(); plain(PL); UE.TIME[0] = 5000.0 + k; g = Game(mod, wrapped, groups); r = random.Random(seed); T = []
            if wrapped: assert mod.tick.choose
            for _ in range(400):
                if r.random() < .3: g.pc.keys ^= {r.choice(KEYS)}
                if r.random() < .1: g.pc.keys.clear()
                g.p.x += r.uniform(-300, 300); LOG.clear(); T.append((sorted(g.picture(new={'1', 'H'} if r.random() < .1 else ())), list(LOG), len(g.jumps), g.pc.ignore, mod.S['open'], mod.S['text']))
            T.append(g.jumps); out.append(T)
        pictures += 400; jumps += len(out[0][-1]); opened += sum(t[4] for t in out[0][:-1]); same += out[0] == out[1]
        if out[0] != out[1] and not first: i = next(i for i, (a, b) in enumerate(zip(*out)) if a != b); first = 'session %d picture %d: %s | %s' % (k, i, str(out[0][i])[:200], str(out[1][i])[:200])
    put('on foot: %d sessions with random keys, both copies the same' % n, same == n, '%d the same; %d pictures, the list open in %d of them, %d jumps %s' % (same, pictures, opened, jumps, first))

def judge_spots():
    W = [w for w in raw.ways('roads') if not raw.car_closed(w['tags'])]; S = raw.Segs(W); arms = collections.Counter(); bad = []; J = CH.STOPS; walk = []
    for w in W:
        if w['tags'].get('service') == 'driveway': continue
        for i, p in enumerate(w['points']): arms[tuple(p)] += 1 if i in (0, len(w['points']) - 1) else 2
    X = [p for p, n in arms.items() if n > 2]; stops = [(s['east'], s['north']) for s in json.load(open(os.path.join(HERE, '..', 'buses', 'stops.json')))['stops']]; private = 0
    for name, (e, n, m, road, pe, pn) in J.items():
        d, i, x, y, h = S.nearest(e, n); t = W[i]['tags']; v = raw.limit(t) or 0; yard = t.get('highway') == 'service'; why = []
        if d > .5: why.append('%.1f m from any road' % d)
        if t.get('junction') in ('roundabout', 'circular'): why.append('on a roundabout')
        if v >= 40 or t.get('highway', '').startswith('trunk'): why.append('on a fast road: %s %s' % (v, t.get('ref') or t.get('name')))
        if t.get('tunnel') or t.get('bridge'): why.append('on a bridge or in a tunnel')
        if t.get('service') in ('driveway', 'emergency_access'): why.append('on a drive')
        if any(t.get(k) in ('private', 'permit', 'delivery') for k in raw.CAR): private += 1
        near = min(math.dist((e, n), p) for p in X)
        if near < (3.9 if yard else 9.9): why.append('%.1f m from a junction' % near)
        if min(math.dist((e, n), p) for p in stops) < 12.9: why.append('at a bus stop')
        if why: bad.append((name, why))
        a = NAV.RT._snap(NAV.RT._nav, e, n, NAV.RT.DST_OK); walk.append(math.dist((e, n), (pe, pn)))
        if a is None or a[5] > .5: bad.append((name, ['the finder goes to another road']))
    walk.sort(); put('%d spots: a car may stop at every one' % len(J), not bad, '%s; %d on a private road, because there is nothing else; straight line to the place: half %.0f m, 9 in 10 %.0f m' % (bad[:4] or 'none wrong', private, walk[len(walk) // 2], walk[int(.9 * len(walk))]))

def letters(r):
    """the beginning of a name as far as it can be typed (letters and spaces), or its longest word if that isn't enough"""
    t = re.match('[a-z ]*', r['plain'])[0].strip(); return t[:24].strip() if len(t) > 3 else max((w for w in r['plain'].split() if w.isalpha()), key=len, default=t)
def close(g): [g.press('Tab') for _ in range(3) if PL.S['open']]          # with letters typed the first Tab only clears them
def way_of_typing(q, g, r):
    """how he finds the place in the list; returns what he did"""
    S = g.PL.S; how = q.choice(('whole name', 'half-typed', 'half-typed', 'a word from the middle', 'by group'))
    if how == 'by group':
        guided = CH.C['mine'] and NAV.guiding() is not None; i = next(i for i, (n, A) in enumerate(S['groups']) if r in A); k = i + guided; [g.press('Zero') for _ in range(k // 9)]; g.press(DIGIT[k % 9 + 1]); j = S['groups'][i][1].index(r); [g.press('Zero') for _ in range(j // 9)]; g.press(DIGIT[j % 9 + 1]); return how
    t = letters(r)
    if how != 'whole name': t = t[:q.randint(2, max(2, len(t) // 2))].strip() if how == 'half-typed' else max(t.split(), key=len)
    g.type(t)
    for _ in range(40):
        A = [x for x in S['rows'] if x[0] == 'go' and x[1] is r]
        if A: k = S['rows'].index(A[0]) + 1; g.press('Enter' if k == 1 and q.random() < .6 else DIGIT[k]); return how
        g.press('Zero')
    close(g); return 'not found'
def choices(count):
    q = random.Random(23); W = [w for w in raw.ways('roads') if not raw.car_closed(w['tags']) and not raw.car_private(w['tags']) and w['tags'].get('highway') in ('residential', 'tertiary', 'secondary', 'primary', 'unclassified')]; hows = collections.Counter(); bad = []; walked = driven = none = 0; sides = collections.Counter(); wrong_side = []; plain(PL); fresh(); g = Game(PL, True, 11); g.picture(); pick = []; slow = []
    for k in range(count):
        car = q.random() < .75; r = q.choice(PL.S['places']); w = q.choice(W); L = raw.Line(w['points']); e, n, h = L.at(q.uniform(0, L.m)); g.jumps.clear(); LOG.clear(); before = name()
        if car: g.get_in(e, n, h if raw.way_dir(w['tags']) >= 0 else h + 180, q.choice((0, 0, 1)))
        else: g.get_out()
        g.run(.1); g.press('Tab'); head = PL.S['text'].split('\n')[:2]; at_once = q.random() < .1
        if not PL.S['open'] or head[0].startswith('WHERE TO?') != car or (car and before is not None) != ('Stop guiding' in head[1]): bad.append((k, 'head', head, car, before))
        if at_once: g.press('Tab'); g.run(.1); ok = not PL.S['open'] and name() == before or bad.append((k, 'Tab twice', before, name())); g.press('Tab')          # thinks better of it, and opens it again
        t0 = clock(); how = way_of_typing(q, g, r); hows[how] += 1; walked += not car; driven += car
        if how == 'not found': bad.append((k, 'not found', r['name'])); continue
        if PL.S['open'] or g.pc.ignore: bad.append((k, 'the list is still open', r['name'], how)); continue
        if not car:
            if len(g.jumps) != 1 or g.jumps[0] != (r['name'], *[float(v) for v in r['at']]): bad.append((k, 'on foot no jump', r['name'], g.jumps))
            if name() != before: bad.append((k, 'on foot the guiding changed'))
            continue
        if g.jumps: bad.append((k, 'jumped out of the car', r['name'])); continue
        d = NAV.G['dest']; s = CH.STOPS.get(r['name'])
        if s is None: none += 1; g.run(8.0); said = [t for a, t in LOG if 'No way' in t]; NAV.guiding() is None and said or bad.append((k, 'no way there, but', r['name'], NAV.guiding(), said)); continue
        if d is None or d[0] != r['name'] or math.dist(d[1:], s[:2]) > .01: bad.append((k, 'another destination', r['name'], d)); continue
        if not g.run(20.0, lambda: NAV.G['route'] is not None): bad.append((k, 'no way after 20 s', r['name'], (round(e), round(n)))); continue
        R = NAV.G['route']; end, ahead = R['points'][-1], raw.Line(R['points']); P = en(*r['spot'][:2]) if r.get('spot') else en(r['at'][0] + 1500 * math.cos(math.radians(r['at'][3])), r['at'][1] + 1500 * math.sin(math.radians(r['at'][3])))
        if math.dist(end, s[:2]) > 1.0: bad.append((k, 'the way ends %.0f m from the spot' % math.dist(end, s[:2]), r['name']))
        a = ahead.at(max(0.0, ahead.m - 10.0)); u, v = end[0] - a[0], end[1] - a[1]; m = math.hypot(u, v)          # the side by plain vectors: metres to the right of the way he comes, metres ahead
        if m > 1.0:
            x, y = P[0] - end[0], P[1] - end[1]; right, front = (x * v - y * u) / m, (x * u + y * v) / m; side = R['side']; sides[side] += 1
            if side == 'right' and right < 0 or side == 'left' and right > 0 or side is None and abs(right) > 5.0 and abs(right) > abs(front): wrong_side.append((r['name'], side, round(right), round(front)))
    put('%d choices (%d in the car, %d on foot), typed in every way' % (count, driven, walked), not bad, '%d wrong %s; %s; no way there %d' % (len(bad), bad[:3], dict(hows), none)); put('   the side in the last sentence', not wrong_side, '%s; %d wrong %s' % (dict(sides), len(wrong_side), wrong_side[:3]))

def drives(count=14):
    PIECES = set(json.load(open(os.path.join(raw.SAT, 'sentences_r2.json')))['pieces']); q = random.Random(9); plain(PL); fresh(); g = Game(PL, True); g.picture(); bad = []; tell = []; n_side = 0; km = 0.0; seen = 0
    for k in range(count):
        view = k % 2; r, a = q.sample(PL.S['places'], 2); s = CH.STOPS.get(r['name'])
        if s is None: continue
        S = CH.STOPS[a['name']] if a['name'] in CH.STOPS else (487010.0, 168940.0); said = []; NAV.speak = lambda p: said.append(p); g.get_in(S[0], S[1], q.uniform(0, 360), view); g.run(.1); g.press('Tab'); g.type(''.join(c for c in r['plain'] if c.isalpha() or c == ' ')[:24])
        i = next((i for i, x in enumerate(PL.S['rows']) if x[1] is r), None)
        if i is None: close(g); continue
        g.press(DIGIT[i + 1]); LOG.clear()
        if not g.run(20.0, lambda: NAV.G['route'] is not None): bad.append((k, 'no way', r['name'])); continue
        R = None; m = 0.0; c = g.CAR.S['car']; lines = set(); t = 0.0; last = None
        while NAV.guiding() is not None and t < 3000:
            if NAV.G['route'] is not None and NAV.G['route'] is not R: R = NAV.G['route']; L = raw.Line(R['points']); m = 0.0; last = R
            e, n, h = L.at(m); c['v'] = min(c['v'] + 3 / 30, max(4.0, min(VO.limit_at(e, n, h) * .447, 5.0 + (L.m - m) / 6))); m = min(L.m, m + c['v'] / 30); c['x'], c['y'] = cm(e, n); c['yaw'] = h - 90.0; g.picture(dt=1 / 30); t += 1 / 30
        km += L.m / 1000; lines = [x for key, x in LOG if key == 'walknav']; words = [w for p in said for w in p]; end = said[-1] if said else []
        if NAV.guiding() is not None: bad.append((k, 'never arrives', r['name'])); continue
        if not end or end[0] != VO.ARRIVED or (last['side'] and VO.SIDES[last['side']] not in end): bad.append((k, 'last sentence', end, last['side']))
        if [w for w in words if w not in PIECES]: bad.append((k, 'a piece that nobody records', [w for w in words if w not in PIECES][:2]))
        if view and not lines or not view and lines: bad.append((k, 'the line at the top', view, len(lines)))
        n_side += bool(last['side']); seen += 1
        if len(tell) < 3 and view and lines: tell.append((r['name'], lines[len(lines) // 2], lines[-1], end))
    put('%d drives to the end, half seen from outside' % seen, not bad and seen > count // 2, '%.0f km, the last sentence names a side in %d; %s' % (km, n_side, bad[:3] or 'nothing wrong')); [print('      from outside: "%s" ... "%s"; the voice at the end: %s' % (b, c, d)) for a, b, c, d in tell]

def cases():
    def begin(view=0, groups=7): plain(PL); fresh(); g = Game(PL, True, groups); g.picture(); g.get_in(487010.0, 168940.0, 90.0, view); g.run(.2); return g
    def choose(g, name): g.press('Tab'); g.type(name); g.press('Enter')
    g = begin(); put('in the car: a hint once', sum('Tab: where to?' in t for _, t in LOG) == 1 and (g.run(3.0) or True) and sum('Tab: where to?' in t for _, t in LOG) == 1, repr(shown('walkplaces2')))
    g.press('Tab'); a = PL.S['open'], PL.S['text'].split('\n')[0]; g.press('Tab'); put('Tab twice', a[0] and a[1].startswith('WHERE TO?') and not PL.S['open'] and g.pc.ignore == 0 and NAV.guiding() is None, a[1])
    choose(g, 'look out'); ok = NAV.guiding() is not None; name = NAV.guiding() and NAV.guiding()[0]; g.run(2.0); had = NAV.G['route']; g.press('Tab'); two = PL.S['text'].split('\n')[1]; g.press('Tab'); put('Tab twice while it guides: it goes on guiding', ok and NAV.G['route'] is had is not None, '%s; first line "%s"' % (name, two))
    g.press('Tab'); g.press('One'); g.run(.5); put('"Stop guiding" stops it', NAV.guiding() is None and not PL.S['open'] and not g.jumps, repr(shown('walkplaces2'))); g.press('Tab'); put('   .. and then the line is gone', 'Stop guiding' not in PL.S['text'], ''); g.press('Tab')
    g = begin(groups=11); choose(g, 'coral reef'); g.run(1.0); g.press('Tab'); L1 = PL.S['text']; g.press('Zero'); L2 = PL.S['text']; g.press('Three'); put('eleven groups while it guides: two pages, every number right', len(L1.split('\n')) == 11 and L1.split('\n')[1].startswith('1   Stop guiding') and PL.S['group'] == 10 and 'page 2 of 2' in L2, L2.split('\n')[3] + ' -> ' + PL.S['text'].split('\n')[0]); g.press('Tab'); g.press('Tab')
    # keys that mustn't reach the car
    g = begin(); g.press('Tab'); g.pc.keys = {'W', 'F'}; g.picture(); s1 = set(g.steer); g.pc.keys = {'W'}; close(g); shut = not PL.S['open']; s2 = set(g.steer); g.pc.keys = set(); g.picture(); g.pc.keys = {'W'}; g.picture(); s3 = set(g.steer); put('typing W and F does not steer or open the door', shut and not s1 and not s2 and s3 == {'W'}, 'while open %s, W still held after closing %s, pressed anew %s' % (s1, s2, s3)); g.pc.keys = set(); g.picture()
    g.pc.keys = {'LeftAlt', 'Tab'}; g.run(.1); put('Alt + Tab does not open it', not PL.S['open']); g.pc.keys = set(); g.picture()
    # out with the list open: the car had been told to stop, he opens the list, the car stands and he is out
    g = begin(); choose(g, 'coral reef'); g.run(1.0); g.press('Tab'); g.type('gold'); g.get_out(); back = g.picture(new={'1'}); g.run(.2); a = not PL.S['open'] and g.pc.ignore == 0 and not g.jumps; g.press('Tab'); head = PL.S['text'].split('\n')[0]; g.type('golden'); g.press('Enter'); put('out of the car with the list open: closed, and on foot it is the old list', a and head.startswith('PLACES') and len(g.jumps) == 1 and 'Golden' in g.jumps[0][0], '%s; then a jump to %s' % (head, g.jumps and g.jumps[0][0]))
    put('   .. and the sat-nav has kept its destination', NAV.guiding() is not None, str(NAV.guiding() and NAV.guiding()[0]))
    # no way there
    g = begin(); choose(g, 'sawmill'); g.run(6.0); put('no way there: the sawmill in the forest', NAV.guiding() is None and any('No way there' in t for _, t in LOG) and len(UE.WARN) <= 1, '%s; warnings %d' % ([t for _, t in LOG if 'No way' in t][:1], len(UE.WARN)))
    choose(g, 'coral'); g.run(2.0); put('   .. and the next choice works', NAV.G['route'] is not None, str(NAV.guiding()))
    g = begin(); r = dict(PL.S['places'][0], name='Nowhere at all', at=[9e6, 9e6, 0, 0, 0], plain='nowhere at all', words=['nowhere', 'at', 'all']); r.pop('spot', None); PL.S['places'].append(r); choose(g, 'nowhere'); g.run(6.0); put('no way there: a place far outside the town', NAV.guiding() is None and any('No way there' in t for _, t in LOG) and not CH.C['off'], '%s; warnings %s' % ([t for _, t in LOG if 'No way' in t][:1], [x[:80] for x in UE.WARN]))
    g = begin(); r = dict(next(x for x in PL.S['places'] if x['name'] == 'Coral Reef'), name='A place built yesterday', plain='a place built yesterday', words=['a', 'place', 'built', 'yesterday']); PL.S['places'].append(r); choose(g, 'built yes'); g.run(2.0); put('a place that car_stops.json does not know: the nearest road will do', NAV.G['route'] is not None and math.dist(NAV.G['dest'][1:], en(*r['at'][:2])) < 300, '%s, %.0f m from it' % (NAV.G['dest'][0], math.dist(NAV.G['dest'][1:], en(*r['at'][:2]))))
    # nonsense, a new game, Unreal's list gone
    g = begin(); g.press('Tab'); g.type('qqqq'); t = PL.S['text'].split('\n')[0]; g.press('Enter'); g.press('One'); a = PL.S['open']; g.press('Tab'); g.press('Tab'); put('nothing by that name: Enter and 1 do nothing', a and NAV.guiding() is None and not g.jumps, t)
    g = begin(); choose(g, 'coral'); g.run(1.0); g.press('Tab'); UE.TIME[0] = 1.0; g.G['S']['clk'] = 0.0; g.get_out(); g.picture(); g.G['S']['clk'] = None; g.run(.5); g.pc.keys = set(); g.press('Tab'); put('Play is stopped with the list open and started again', PL.S['open'] and PL.S['text'].startswith('PLACES') and not CH.C['mine'], PL.S['text'].split('\n')[0]); g.press('Tab')
    g = begin(); real = NAV.go_to; NAV.go_to = lambda *a: 1 / 0; choose(g, 'coral'); g.run(.5); NAV.go_to = real; put('a fault inside: one warning, the list closes, the keys are free', not PL.S['open'] and g.pc.ignore == 0 and 1 <= len(UE.WARN) <= 2, str(UE.WARN)[:120]); choose(g, 'coral'); put('   .. and next time it works', NAV.guiding() is not None, str(NAV.guiding()))
    g = begin(); real = NAV.guiding; NAV.guiding = lambda: 1 / 0; g.press('Tab'); g.run(.5); NAV.guiding = real; g.get_out(); g.run(.1); g.pc.keys = set(); g.press('Tab'); put('a fault while drawing: on foot the old list still opens', PL.S['open'] and PL.S['text'].startswith('PLACES') and g.pc.ignore == 1, 'warnings %d' % len(UE.WARN)); g.press('Tab')

def times():
    import gc
    plain(PL); fresh(); g = Game(PL, True); g.picture(); q = random.Random(3); gc.collect(); gc.freeze(); pick, after, idle, idle0 = [], [], [], []
    def tick(m): t = clock(); m.tick(g.w, g.pc, g.p, 1 / 60, set(), g.G); return (clock() - t) * 1e3
    g.get_in(487010.0, 168940.0, 90.0); g.run(1.0)
    for _ in range(5000): UE.TIME[0] += 1 / 60; idle.append(tick(PL))
    g.get_out()
    for _ in range(5000): UE.TIME[0] += 1 / 60; idle0.append(tick(PL))
    for k in range(120):
        r = q.choice(PL.S['places'])
        if r['name'] not in CH.STOPS: continue
        s = CH.STOPS[q.choice(list(CH.STOPS))]; g.get_in(s[0], s[1], q.uniform(0, 360)); g.run(.1); g.press('Tab'); g.type(''.join(c for c in r['plain'] if c.isalpha() or c == ' ')[:24]); i = next((i for i, x in enumerate(PL.S['rows']) if x[1] is r), None)
        if i is None: close(g); continue
        g.pc.keys = {DIGIT[i + 1]}; UE.TIME[0] += 1 / 60; pick.append(tick(PL)); g.pc.keys = set(); c = g.CAR.S['car']
        for _ in range(1200):          # the search, the voice and the roundabouts, picture by picture; the drawings aren't counted here
            NAV.N1.S['t'] = 1.0; UE.TIME[0] += 1 / 60; t = clock(); NAV.tick(g.w, g.scr, c['x'], c['y'], c['yaw'], 0.0, 1 / 60); after.append((clock() - t) * 1e3)
            if NAV.G['route'] is not None: break
    p = lambda L, f: sorted(L)[min(len(L) - 1, int(f * len(L)))]
    print('times (ms a picture):  in the car, nothing pressed %.4f on average, 99 in 100 under %.4f;  on foot %.4f, %.4f' % (sum(idle) / len(idle), p(idle, .99), sum(idle0) / len(idle0), p(idle0, .99))); print('   the picture in which he chooses: %.2f on average, worst %.2f;  the pictures after it, until the way and the voice are ready: %.2f on average, 999 in 1000 under %.2f, worst %.2f, over 2 ms %d of %d' % (sum(pick) / len(pick), max(pick), sum(after) / len(after), p(after, .999), max(after), sum(a > 2 for a in after), len(after)))
    put('no picture over 2 ms while it finds the way and prepares the voice', sum(a > 2 for a in after) <= len(after) // 1000 and max(pick) < 2.0, '')
if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200; foot(); judge_spots(); choices(n); drives(); cases(); times(); print('\n' + ('all right' if not FAULTS else '%d FAULTS: %s' % (len(FAULTS), FAULTS))); sys.exit(bool(FAULTS))
