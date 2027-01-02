"""Puts the finished jobs into the game, one step at a time, and takes them out again (job 37).   Python 3.11, standard library only.

    python install_r4.py <folder with the game's scripts> <folder with the traffic> list
                                                                                    do 4            (or several: do 4 5 8)
                                                                                    undo 4
                                                                                    check

The first folder is the one with walk_r7.py (unreal_scripts_r16; drive_new in it is found by itself), the second the one with traffic_r1.py (traffic_c1).  This script stays where it is, in the folder of the repository (round4/install): it takes the new files from there.
do      looks first whether everything is as expected, makes a copy of every file it will change (install_r4_kept, with the date), and only then writes.  Twice does no harm.
undo    everything as it was before that step, to the byte; the steps that were put in later stay in.
check   which steps are in, whether every script can be read by Python, and whether the names that the scripts use of each other are there.
--anyway      goes on although a script isn't the one that was expected (the place for each line must still be found exactly once)
--python P    another Python for the step that needs numpy and scipy (1)

Close Unreal before "do" and "undo", or at least restart it afterwards: it keeps the scripts it has loaded.  Nothing here touches the map: what has to be done inside Unreal is printed at the end of a step."""
import argparse, ast, datetime, hashlib, json, os, shutil, struct, subprocess, sys, tempfile, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); KEPT = 'install_r4_kept'; NET_LANES = 47853
B, F, N = 'bench/', 'bench/traffic/full/', 'round4/names/'
class No(Exception): pass


# ---------------------------------------------------------------- the steps
def new(name, src, to='game'): return dict(kind='new', name=name, src=src, to=to)
def over(name, src, to='game', was=(), look=None, or_new=False): return dict(kind='over', name=name, src=src, to=to, was=was, look=look, or_new=or_new)          # was: the versions it may take the place of; look: what kind of file it has to be; or_new: it may also not be there yet
def line(name, text, after=None, before=None, was=(), to='game'): return dict(kind='line', name=name, text=text, after=after, before=before, was=was, to=to)          # after = None and before = None: at the end
WALK = ('round4/pc_now/walk_r7.py',); SOUND = ('round4/pc_now/sound_r2.py',); RIDE = (B + 'aboard/ride_r2.py', 'all_scripts/game/ride_r2.py')
PLACES = "except Exception as e: PLACES = None; unreal.log_warning('no list of places: %r' % e)\n"
NEW_GAME = "            if sp: sp.set_sphere_radius(SLIM, True)\n"          # the line in walk_r7 after the one that runs once when a game begins
OTHERS = ('0430', '0540', '1127', '2020', '2135', '2210', '2345')          # the times of day besides 8:00, 14:00 and 17:30
STEPS = {
 1: dict(name='cars drive smoothly, keep their distance and stop for buses', jobs='29, 31, 32', needs=(), numpy=True, minutes=3,
    files=[over('traffic_r1.py', F + 'traffic_r4.py', 'traffic', ('round4/pc_now/traffic_r1.py',)), dict(kind='net', name='traffic_net.bin', to='data')], must=('near_buses_r1.py',),
    see='Stand at Twin Bridges by day for two minutes. No car stands in another, none slides sideways where lanes meet, and a car behind a bus waits when it stops.',
    ask="import traffic_r1 as T; print(T.status())          # 'by itself' after the number of cars means: it leaves some out only if they cost more than 2 ms a picture"),
 2: dict(name='traffic lights that change, cars that obey them, and fuller roads at 8:00, 14:00 and 17:30', jobs='30, 32', needs=(1,), minutes=6,
    files=[over('traffic_%s.bin' % h, F + 'traffic_%s.bin' % h, 'data', look=b'BRKTVEH1') for h in ('0800', '1400', '1730')] + [new('lights_%s.bin' % h, F + 'lights_%s.bin' % h, 'data') for h in ('0800', '1400', '1730')] + [
        new('stops.json', B + 'traffic/lights/stops.json', 'data'), new('heads.json', B + 'traffic/lights/heads.json', 'data'), new('lights_r1.py', B + 'traffic/lights/lights_r1.py', 'traffic'),
        line('walk_r7.py', """try: import lights_r1 as LIGHTS          # the town's traffic lights change with the cars
except Exception as e: LIGHTS = None; unreal.log_warning('the traffic lights stand still: %r' % e)
""", after="except Exception as e: TRAFFIC = None; unreal.log_warning('no moving traffic: %r' % e)\n", was=WALK),
        line('walk_r7.py', "            if LIGHTS: LIGHTS.reset(); S['lig'] = True          # each Play has lights of its own, in a world with the same name as the last one's\n", before=NEW_GAME, was=WALK),
        line('walk_r7.py', """            if LIGHTS and S.get('lig', True):
                try:
                    if RIDE: LIGHTS.in_step(w, TRAFFIC, RIDE._clock, dt)          # the cars on the second of the moving buses
                    LIGHTS.tick(w, p, TRAFFIC.S['t'], TRAFFIC.S['label'])
                except Exception as e: S['lig'] = False; unreal.log_warning('the traffic lights stopped: %r' % e)
""", after="            except Exception as e: S['traf'] = False; unreal.log_warning('traffic stopped: %r' % e)\n", was=WALK)],
    unreal=['# the town\'s map open, not while playing.  It needs w9_signals.py and its signals.json, which made the heads (the folder that has them must be on sys.path)', "import sys; sys.path.append(r'{traffic}')", 'import lights_r1 as L; L.prepare()', '# then save the map.  Without this the cars stop at red, but the lights in the town stand still'],
    before_undo=['# first in Unreal, the town\'s map open, not while playing:', "import sys; sys.path.append(r'{traffic}')", 'import lights_r1 as L; L.unprepare()', '# then save the map, close Unreal and go on with undo'],
    see='Press T until it is 8:00, 14:00 or 17:30, then 5 and walk to Twin Bridges. The lights change, cars stop at red and go at green, buses have green when they come. At the other times the lights stand as they were built until step 3 is in.',
    ask='import lights_r1 as L; print(L.status())'),
 3: dict(name='the other times of day, too: as many cars as counted, and lights that change (4:30, 5:40, 11:27, 20:20, 21:35, 22:10, 23:45)', jobs='46', needs=(2,), minutes=3,
    files=[over('traffic_%s.bin' % h, F + 'traffic_%s.bin' % h, 'data', look=b'BRKTVEH1', or_new=True) for h in OTHERS] + [new('lights_%s.bin' % h, F + 'lights_%s.bin' % h, 'data') for h in OTHERS],
    see='Press T until it is 21:35, then 5 and walk to Twin Bridges: the lights change, and the few cars stop at red. At 23:45 hardly anybody is on the road. P (the bus at Crown Wood, 11:27) has lights that change, too.'),
 4: dict(name='Q on a platform or at a bus stop: what comes next, and no waiting for it', jobs='24', needs=(), minutes=3, must=('places_r1.py', 'boards_r1.py'),
    files=[new('next_r1.py', B + 'next/next_r1.py'), new('next_times.json', B + 'next/next_times.json'), line('walk_r7.py', """try: import next_r1; next_r1.wrap(PLACES)          # Q on a platform or at a bus stop: what comes next, and no waiting for it
except Exception as e: unreal.log_warning('no skipping of waits: %r' % e)
""", after=PLACES, was=WALK)], see='Press 7 (the station), go down to a platform, wait 5 s: a line tells you of Q. Press Q, and Q again: 40 s later the train comes in. Does the picture stand still for a moment in the jump?'),
 5: dict(name='walking about in all ten kinds of bus', jobs='22', needs=(), minutes=3, must=('ride_r1.py',),
    files=[new('aboard_bus_r3.py', B + 'aboard/aboard_bus_r3.py'), new('bus_rooms.json', B + 'aboard/bus_rooms.json'), line('ride_r2.py', """try:          # walking about in buses
    import aboard_bus_r3 as ABOARD_BUS; tick = ABOARD_BUS.wrap(tick)
except Exception as e: unreal.log_warning('no walking about in buses: %r' % e)
""", was=RIDE)], see='Press B at a bus stop, then W: he gets up. Go to the back (two steps up) and, in a double-decker, up the stairs. Do his feet stand on the floor?'),
 6: dict(name='Tab in the car: where to? The sat-nav shows the way', jobs='23, 33, 36', needs=(), minutes=4, must=('places_r1.py', 'drive_r1.py', 'nav_r1.py', 'satnav.bin'),
    files=[new('choose_r1.py', B + 'nav/choose_r1.py'), new('nav_r3.py', B + 'nav/nav_r3.py'), new('route_r1.py', B + 'satnav/route_r1.py'), new('voice_r1.py', B + 'satnav/voice_r1.py'), new('voice_r2.py', B + 'satnav/voice_r2.py'), new('route.bin', N + 'route.bin'), new('roads.json.gz', N + 'roads.json.gz'), new('car_stops.json', B + 'nav/west/car_stops.json'),
        line('walk_r7.py', """try:          # in the car the list of places tells the sat-nav where to go
    if PLACES and CAR: import choose_r1; choose_r1.wrap(PLACES, CAR)
except Exception as e: unreal.log_warning('no choosing in the car: %r' % e)
""", after=PLACES, was=WALK)], see='Get into a parked car (F) and press Tab: the list says "WHERE TO?". Choose Coral Reef. The screen in the dashboard shows the next turn; from outside the car it stands in a line at the top.'),
 7: dict(name="the sat-nav speaks, in voice C", jobs='34, 36', needs=(6,), minutes=12,
    files=[new('nav_voice_r1.py', B + 'nav/voice/nav_voice_r1.py'), new('voice_C.json', N + 'voice_C.json'), new('voice_C.zip', B + 'nav/voice/voice_C.zip'), line('sound_r2.py', 'import nav_voice_r1 as NV          # the sat-nav speaks\n', after='import sound_r1 as R1\n', was=SOUND), line('sound_r2.py', '    NV.tick(sys.modules[__name__], w, own, dt)\n', before="    if S['t'] < STEP: return\n", was=SOUND)],
    unreal=['# not while playing; it brings in 1,366 short sounds, which may take some minutes', "import sys; sys.path.append(r'{game}')", 'import nav_voice_r1 as V; V.prepare()', "# it must say: all there.  If the editor doesn't take FLAC files, see bench/nav/voice/NAV_VOICE.md"], see='As step 6: now one hears "in 200 yards, at the roundabout, take the second exit". N switches it off with the other sounds. Voices A and B: bench/nav/voice/NAV_VOICE.md.', ask='import nav_voice_r1 as V; print(V.status())'),
 8: dict(name='the buses say their number, where they go and each next stop', jobs='35', needs=(), minutes=6, must=('ride_r2.py',),
    files=[new('bus_voice_r1.py', B + 'buses/voice/bus_voice_r1.py'), new('bus_voice.json', B + 'buses/voice/bus_voice.json'), new('voice_bus.zip', B + 'buses/voice/voice_bus.zip'), line('sound_r2.py', 'import bus_voice_r1 as BV          # announcements in the buses\n', after='import sound_r1 as R1\n', was=SOUND), line('sound_r2.py', '    BV.tick(sys.modules[__name__], w, own, dt)\n', before="    if S['t'] < STEP: return\n", was=SOUND)],
    unreal=['# not while playing; it brings in 354 short sounds', "import sys; sys.path.append(r'{game}')", 'import bus_voice_r1 as V; V.prepare()', '# it must say: all there'], see='Press B at a bus stop and ride along: shortly after the bus has left, "The next stop is ...". If it is hard to hear over the motor: LOUD in bus_voice_r1.py, 80 instead of 75.', ask='import bus_voice_r1 as V; print(V.status())'),
 9: dict(name='grass for a quarter to a third less time', jobs='12', needs=(), minutes=2, files=[over('grass_r1.py', B + 'grass/grass_fast.py', was=('all_scripts/game/grass_r1.py',))], see='Walk over a meadow (2, the forest) and run: the grass looks as before, and stays round him when he turns.'),
 10: dict(name="eight street names put right in the game's own lists", jobs='36', needs=(), minutes=1, files=[dict(kind='names', name='*.json, *.csv, *.gz', to='game')], see='Press Y (names of the streets) in Quelm Park: Cooke Rise, not Cook Rise. If a file is named here that something else reads by these names (labels of actors in the map), look at that place, too.'),
 11: dict(name='no picture of 13 ms now and then', jobs='21', needs=(), minutes=1,
    files=[line('walk_r7.py', """                if not S.get('tidy'):          # Python looks through everything that was loaded only this once, not again and again while he walks
                    import gc; S['tidy'] = True; gc.collect(); gc.freeze()
""", after="                S['clk'] = None\n", was=WALK)], see='Nothing to see: once, a second after the start, it takes about a tenth of a second.'),
 12: dict(name='shops shut at their real times, and most of their lamps stay on all night (as the owner wants it)', jobs='27', needs=(), minutes=2,
    files=[new('open_r1.py', B + 'open/open_r1.py'), new('open_hours.json', B + 'open/open_hours.json'), line('walk_r7.py', """try: import open_r1 as OPEN; OPEN.load()          # what is open when
except Exception as e: OPEN = None; unreal.log_warning('no opening times: %r' % e)
""", after=PLACES, was=WALK), line('walk_r7.py', """                if OPEN: OPEN.shop_lamps(SKY, 0, ((CW.hour() if CW else None) or SKY.TIMES[SKY.S['i']][1] or 14.0) * 3600)          # when the shops of The Lexicon have shut, most rooms stay lit, some at a third, a few go dark
""", after="                SKY.S['fly'] = bool(S.get('fly')); SKY.tick(w, pc, p, dt, 'T' in new, pc.is_input_key_down(_key('LeftShift')), RAIN.factors() if RAIN else None, wet)\n", was=WALK)], see='At 17:30 all the shops of The Lexicon are lit. At 20:20 and 23:45 they are shut: two in three are lit as before, about one in five at a third, one in eight is dark. Sainsbury\'s and the other insides stay as they are, lit all night.'),
 13: dict(name='people on the pavements, the very last step: it brings the script and its files; nobody is seen until somebody writes show(), the two at the bus stop first', jobs='47', needs=(3,), minutes=60,
    files=[new('walkers_r1.py', B + 'walkers/walkers_r1.py', 'traffic')] + [new('walkers_%s.bin' % h, B + 'walkers/walkers_%s.bin' % h, 'data') for h in ('0800', '1400', '1730', '2135')] + [
        line('walk_r7.py', """try: import walkers_r1 as WALKERS          # people on the pavements; nobody until show('two') or show('all')
except Exception as e: WALKERS = None; unreal.log_warning('nobody walks: %r' % e)
""", after="except Exception as e: TRAFFIC = None; unreal.log_warning('no moving traffic: %r' % e)\n", was=WALK),
        line('walk_r7.py', "            if WALKERS: WALKERS.reset(); S['wlk'] = True          # each Play has people of its own\n", before=NEW_GAME, was=WALK),
        line('walk_r7.py', """            if WALKERS and S.get('wlk', True):
                try: WALKERS.tick(w, p, TRAFFIC.S['t'], TRAFFIC.S['label'], dt, bool(globals().get('LIGHTS')))
                except Exception as e: S['wlk'] = False; unreal.log_warning('the people on the pavements stopped: %r' % e)
""", after="            except Exception as e: S['traf'] = False; unreal.log_warning('traffic stopped: %r' % e)\n", was=WALK)],
    unreal=['# when everything else is in.  The town\'s map open, not while playing; about an hour, most of it by itself (bench/walkers/RESULTS.md)', "import sys; sys.path.append(r'{traffic}')", 'import walkers_r1 as W', "W.bring_in(r'{repo}/bench/people')          # the figures; then give them their materials, as for the drivers", 'W.prepare()          # 68 hidden actors; then save the map', '# the two at the bus stop need no more.  For everybody, on another day, when the three car parks stand, because those change the ground and what is in the way:', 'W.look_over()          # how high the ground is on all their ways and what stands there'],
    before_undo=['# first in Unreal, the town\'s map open, not while playing:', "import sys; sys.path.append(r'{traffic}'); import walkers_r1 as W; W.unprepare()", '# then save the map, close Unreal and go on with undo'],
    see="Nobody, until somebody writes   import walkers_r1 as W; W.show('two')   while he plays: then press P, two people wait at the bus stop at Crown Wood and look up the road. Only when these two look right, W.show('all'): everybody, at 8:00, 14:00, 17:30 and 21:35. W.show(None): nobody. For good: SHOW in walkers_r1.py.",
    ask='import walkers_r1 as W; print(W.status())'),
}
ORDER = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13)


# ---------------------------------------------------------------- files
def sha(b): return hashlib.sha256(b).hexdigest()
def read(p):
    with open(p, 'rb') as f: return f.read()
def write(p, b):
    with open(p + '.r4new', 'wb') as f: f.write(b); f.flush(); os.fsync(f.fileno())          # on the disk before it gets its name: else a power cut could leave an empty file
    os.replace(p + '.r4new', p)
def _bare(src):
    """the code without comments and the texts at the beginning of functions: names of people in them are others here than on the PC"""
    t = ast.parse(src)
    for n in ast.walk(t):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str): n.body = n.body[1:] or [ast.Pass()]
    return t
def same_code(a, b):
    """is it the same script?  -> (yes, where they part)"""
    A, B_ = _bare(a), _bare(b)
    if ast.dump(A) == ast.dump(B_): return True, ''
    for x, y in zip(A.body, B_.body):
        if ast.dump(x) != ast.dump(y): return False, 'the first difference is in line %d%s' % (x.lineno, ' (%s)' % x.name if hasattr(x, 'name') else '')
    return False, 'one of them has more at the end'
class Game:
    def __init__(s, game, traffic, anyway=False, python=None):
        s.dir = dict(game=os.path.abspath(game), traffic=os.path.abspath(traffic)); s.anyway = anyway; s.python = python or sys.executable
        for k, f, what in (('game', 'walk_r7.py', 'first'), ('traffic', 'traffic_r1.py', 'second')):
            if not os.path.isfile(os.path.join(s.dir[k], f)): raise No('%s is not in the %s folder: %s' % (f, what, s.dir[k]))
        T = s.dir['traffic']; s.dir['data'] = next((d for d in (os.path.join(T, 'traffic'), os.path.join(os.path.dirname(T), 'traffic'), T) if os.path.isfile(os.path.join(d, 'traffic_net.bin'))), None)
        if not s.dir['data']: raise No('traffic_net.bin is not where traffic_r1.py looks for it (%s)' % os.path.join(T, 'traffic'))
        if os.path.isdir(os.path.join(s.dir['game'], 'drive_new')): s.dir['drive'] = os.path.join(s.dir['game'], 'drive_new')          # it stands before the other on Python's path
        s.kept = os.path.join(s.dir['game'], KEPT); s.file = os.path.join(s.kept, 'state.json'); s.state = json.load(open(s.file, encoding='utf-8')) if os.path.isfile(s.file) else {}
    def save(s): os.makedirs(s.kept, exist_ok=True); write(s.file, json.dumps(s.state, indent=1).encode())
    def at(s, to, name): return os.path.join(s.dir[to], name)
    def is_in(s, n): return str(n) in s.state
    def half(s, n): return bool(s.state.get(str(n), {}).get('half'))          # cut off in the middle of 'do' or 'undo'
    def folders(s): return [k for k in ('drive', 'game', 'traffic') if k in s.dir]
    def find(s, name): return next((p for p in (s.at(k, name) for k in s.folders()) if os.path.isfile(p)), None)
def eol(b): return b'\r\n' if b.count(b'\r\n') * 2 > b.count(b'\n') else b'\n'
def _marks(n, i, indent): return ['%s# >>> install_r4, step %d%s' % (indent, n, ' (%d)' % i if i else ''), '%s# <<< install_r4, step %d%s' % (indent, n, ' (%d)' % i if i else '')]
def block(n, i, text, e):
    ind = text[:len(text) - len(text.lstrip(' '))]; a, z = _marks(n, i, ind); return (a + '\n' + text + z + '\n').encode().replace(b'\n', e)
def without(b, g):
    """the file as it would be without the lines of the steps that are in"""
    for k, q in g.state.items():
        for f in q['files']:
            if f['kind'] == 'line': x = f['block'].encode('latin-1'); b = b.replace(x, b'', 1) if b.count(x) == 1 else b
    return b
def put_line(b, f, n, i, name):
    e = eol(b); x = block(n, i, f['text'], e); joint = b''
    if f['after'] is None and f['before'] is None:
        if b and not b.endswith(b'\n'): joint = e          # (a last line without its end)
        return b + joint + x, joint + x
    w = (f['after'] or f['before']).encode().replace(b'\n', e); k = b.count(w)
    if k != 1: raise No('%s: the place for a line was found %d times instead of once: %r' % (name, k, (f['after'] or f['before']).strip()[:110]))
    j = b.index(w)
    if j and b[j - 1:j] != b'\n': raise No('%s: the place for a line is not at the beginning of a line: %r' % (name, (f['after'] or f['before']).strip()[:110]))
    j += len(w) if f['after'] else 0; return b[:j] + x + b[j:], x
def compiles(b, name):
    try: compile(b, name, 'exec', dont_inherit=True); return None
    except (SyntaxError, ValueError) as e: return '%s: %s' % (name, e)
def source(rel):
    p = os.path.join(ROOT, *rel.split('/'))
    if not os.path.isfile(p): raise No('%s is not in the repository here: pull the branch bracknell-check' % rel)
    return p
def head_of(b): n = struct.unpack('<I', b[8:12])[0]; return json.loads(b[12:12 + n])
def net_lanes(b):
    if b[:8] != b'BRKTNET1': raise No('traffic_net.bin is no net of roads')
    return {q[0]: q[2] for q in head_of(b)['arrays']}['start'] - 1


# ---------------------------------------------------------------- do
def make_net(g, p):
    """job 29's smooth lanes made out of the game's own net, whose heights have been put right (round2/MERGE.md)"""
    old = read(p)
    if net_lanes(old) != NET_LANES: raise No('traffic_net.bin has %d lanes, not %d: none of the recordings here plays on it' % (net_lanes(old), NET_LANES))
    d = tempfile.mkdtemp(); out = os.path.join(d, 'net.bin'); print('   making the smooth lanes out of the game\'s own net, about a minute ...', flush=True)
    r = subprocess.run([g.python, source(B + 'traffic/odd/mend_net.py'), p, out], capture_output=True, text=True)
    if r.returncode or not os.path.isfile(out): raise No('mend_net.py did not work: %s\n   It needs a Python that has numpy and scipy (this one was %s).  There is one on the PC: its path goes in with --python' % ((r.stderr or r.stdout).strip().split('\n')[-1], g.python))
    b = read(out); shutil.rmtree(d, ignore_errors=True)
    if net_lanes(b) != NET_LANES: raise No('the new net has another number of lanes')
    return b
def names_in(g):
    """the game's own lists with one of the eight misspelt names: [(folder, name, old, new)]"""
    sys.path.insert(0, os.path.dirname(source(N + 'fix_names.py'))); import fix_names as FN; out = []; ours = {(f['to'], f['name']) for q in g.state.values() for f in q['files']}
    for to in g.folders():
        for f in sorted(os.listdir(g.dir[to])):
            p = g.at(to, f)
            if not os.path.isfile(p) or not f.lower().endswith(('.json', '.csv', '.gz')) or (to, f) in ours: continue
            b = read(p)
            try: x = FN.inner(b, f.lower(), {})
            except Exception as e: print('   %s is left as it is: %s' % (f, e)); continue
            if x != b: out.append((to, f, b, x))
    return out
def unpacked(b):
    """a recording of the cars in the same format, but stored without being packed.  The game reads the whole of it when T is pressed, and nearly all of that time goes into unpacking: 50 ms instead of 250, for twice the room on the disk"""
    n = 12 + struct.unpack('<I', b[8:12])[0]; raw = zlib.decompress(b[n:]); c = b[:n] + zlib.compress(raw, 0)
    if zlib.decompress(c[n:]) != raw: raise No('a recording of the cars could not be unpacked')
    return c
def plan(g, n):
    """everything that step n would write, worked out before anything is written: [(record, folder, name, old bytes or None, new bytes)]"""
    out = {}; order = []; t = STEPS[n]
    for f in t.get('must', ()):
        if not g.find(f): raise No('%s is missing in the game, and this step stands on it' % f)
    def now(to, name):
        if (to, name) in out: return out[to, name]['new']
        p = g.at(to, name); return read(p) if os.path.isfile(p) else None
    def put(to, name, old, b, rec):
        if (to, name) not in out: out[to, name] = dict(old=old, recs=[]); order.append((to, name))
        out[to, name]['new'] = b; out[to, name]['recs'].append(rec)
    i = 0
    for f in t['files']:
        to = f['to']; name = f['name']
        if f['kind'] == 'new':
            b = read(source(f['src'])); old = now(to, name)
            if old is not None and old != b and (not name.endswith('.py') or not same_code(old, b)[0]):
                if not g.anyway: raise No('there is another %s in %s already' % (name, g.dir[to]))
            put(to, name, old, b, dict(kind='new' if old is None else 'over', of=sha(b)))
        elif f['kind'] == 'over':
            b = read(source(f['src'])); old = now(to, name); of = sha(b)
            if f['look'] == b'BRKTVEH1': b = unpacked(b)
            if old is None and not f['or_new']: raise No('%s is not in %s' % (name, g.dir[to]))
            if old is not None and f['look'] and old[:8] != f['look']: raise No('%s is another kind of file than expected' % name)
            if f['was'] and not g.anyway:
                R = [same_code(old, read(source(w))) for w in f['was']]
                if not any(r[0] for r in R): raise No('%s is not the one that was expected: %s.  Has somebody changed it?  Then the change has to go into the new one, too (--anyway puts the new one in as it is)' % (name, R[0][1]))
            put(to, name, old, b, dict(kind='new' if old is None else 'over', of=of))          # of: the file on the branch that it comes from
        elif f['kind'] == 'line':
            old = now(to, name)
            if old is None: raise No('%s is not in %s' % (name, g.dir[to]))
            if (to, name) not in out and not g.anyway:
                R = [same_code(without(old, g), read(source(w))) for w in f['was']]
                if not any(r[0] for r in R): raise No('%s is not the one that was expected: %s.  If that change is known and does no harm: --anyway' % (name, R[0][1]))
            b, x = put_line(old, f, n, i, name); i += 1; put(to, name, old, b, dict(kind='line', block=x.decode('latin-1')))
        elif f['kind'] == 'net': old = now('data', name); put('data', name, old, make_net(g, g.at('data', name)), dict(kind='over'))
        elif f['kind'] == 'names':
            for to, name, old, b in names_in(g): put(to, name, old, b, dict(kind='over'))
    P = [(to, name, out[to, name]['old'], out[to, name]['new'], out[to, name]['recs']) for to, name in order]
    for to, name, old, b, _ in P:
        if name.endswith('.py'):
            e = compiles(b, name)
            if e: raise No('with the new lines Python could not read it any more: %s' % e)
            if old is not None:
                two = sorted(twice(b) - twice(old))
                if two: raise No('%s would have a name twice that must be there only once: %s' % (name, ', '.join(two)))
    return P
def do(g, n):
    t = STEPS[n]; print('\nStep %d: %s' % (n, t['name']))
    if g.half(n): print('   was cut off half-way on %s. What is there of it goes out first, then it goes in from the start.' % g.state[str(n)]['date']); undo(g, n, quiet=True)
    if g.is_in(n):
        why = wrong(g, n)
        if why: raise No('step %d is in since %s, but %s.  undo %d takes it out, then do %d puts it in again' % (n, g.state[str(n)]['date'], '; '.join(why), n, n))
        print('   is in already (since %s). Nothing to do.' % g.state[str(n)]['date']); return True
    for k in t['needs']:
        if not g.is_in(k): raise No('step %d has to be in before it: %s' % (k, STEPS[k]['name']))
        if g.half(k): raise No('step %d has to be in before it, and it was cut off half-way: do %d first' % (k, k))
    P = plan(g, n); stamp = datetime.datetime.now().strftime('%Y-%m-%d_%H%M%S'); safe = 'step%02d_%s' % (n, stamp); rec = dict(date=stamp, safe=safe, half=True, files=[])
    for to, name, old, b, recs in P:
        if old is not None: d = os.path.join(g.kept, safe, to); os.makedirs(d, exist_ok=True); write(os.path.join(d, name), old)
        L = [r for r in recs if r['kind'] == 'line'] or recs[:1]; rec['files'] += [dict(r, to=to, name=name, sha=sha(b)) for r in L]
    g.state[str(n)] = rec; g.save()          # written down first: if it stops half way, undo knows what to do
    try:
        for to, name, old, b, recs in P: write(g.at(to, name), b)
    except OSError as e: undo(g, n, quiet=True); raise No('%s could not be written (is Unreal still open?): %s.  Everything is as it was' % (name, e))
    del rec['half']; g.save()
    for to, name, old, b, recs in P: print('   %-9s %s' % ('changed' if any(r['kind'] == 'line' for r in recs) else 'replaced' if old is not None else 'new', os.path.join(os.path.basename(g.dir[to]), name)))
    if not P: print('   nothing had to be changed')
    e = [x for x in (compiles(read(g.at(to, name)), name) for to, name, *_ in P if name.endswith('.py')) if x]
    if e: raise No('; '.join(e))
    print('   the old files are in %s' % os.path.join(KEPT, safe)) if any(q[2] is not None for q in P) else None
    if t.get('unreal'): print('   Now in Unreal, in the Python line of the Output Log:'); [print('      ' + l.format(repo=ROOT, **g.dir)) for l in t['unreal']]
    print('   In the game: %s' % t['see']); t.get('ask') and print('   To ask it:   %s' % t['ask']); return True


# ---------------------------------------------------------------- undo
def undo(g, n, quiet=False):
    t = STEPS[n]; say = (lambda *a: None) if quiet else print; say('\nStep %d out: %s' % (n, t['name']))
    if not g.is_in(n): say('   is not in. Nothing to do.'); return True
    for k, q in STEPS.items():
        if n in q['needs'] and g.is_in(k): raise No('step %d stands on it and has to go first: undo %d' % (k, k))
    rec = g.state[str(n)]; todo = []; done = set()
    for f in rec['files']:
        p = g.at(f['to'], f['name']); b = read(p) if os.path.isfile(p) else None; kept = os.path.join(g.kept, rec['safe'], f['to'], f['name'])
        if f['kind'] == 'line':
            x = f['block'].encode('latin-1'); b = next((c for q, c, _ in todo if q == p), b)
            if b is None: raise No('%s is gone' % p)
            if b.count(x) == 1: todo = [z for z in todo if z[0] != p] + [(p, b.replace(x, b'', 1), 'lines out')]
            elif b.count(b'install_r4, step %d' % n) == 0 and os.path.isfile(kept): continue          # it never got that far
            else: raise No('%s: the lines of this step have been changed since. Take them out by hand (they stand between ">>> install_r4, step %d" and "<<<"), or put back %s' % (f['name'], n, kept))
        elif p in done: continue
        elif f['kind'] == 'new':
            done.add(p)
            if b is None: continue
            if sha(b) != f['sha']:
                if not g.anyway: raise No('%s has been changed since it was put in. With --anyway it goes into %s and out of the game' % (f['name'], KEPT))
                d = os.path.join(g.kept, 'changed_since'); os.makedirs(d, exist_ok=True); write(os.path.join(d, f['name']), b)
            todo.append((p, None, 'away'))
        else:
            done.add(p); old = read(kept)
            if b is not None and b != old and sha(b) != f['sha']:
                y = _others(g, n, f, b)          # another step has put lines into the file that this one brought
                if y is None:
                    if not g.anyway: raise No('%s has been changed since. With --anyway the old one comes back all the same (the present one is kept in %s)' % (f['name'], KEPT))
                    d = os.path.join(g.kept, 'changed_since'); os.makedirs(d, exist_ok=True); write(os.path.join(d, f['name']), b)
                else: raise No('step %d has put lines into %s and has to go first: undo %d' % (y, f['name'], y))
            todo.append((p, old, 'the old one'))
    rec['half'] = True; g.save()          # if this is cut off, 'undo' or 'do' goes on from here
    for f in rec['files']:
        p = g.at(f['to'], f['name']) + '.r4new'
        if os.path.isfile(p): os.remove(p)          # left behind by a cut in the middle of writing
    for p, b, what in todo:
        if b is None: os.remove(p)
        else: write(p, b)
        say('   %-12s %s' % (what, os.path.join(os.path.basename(os.path.dirname(p)), os.path.basename(p))))
    del g.state[str(n)]; g.save(); bad = [e for e in (compiles(read(p), p) for p, b, _ in todo if b is not None and p.endswith('.py')) if e]
    if bad: raise No('; '.join(bad))
    if t.get('before_undo') and not quiet: print('   Has the map been put back, too?  In Unreal:'); [print('      ' + l.format(**g.dir)) for l in t['before_undo'][1:-1]]; print('      # then save the map')
    return True
def _others(g, n, f, b):
    for k, q in g.state.items():
        if int(k) != n and any(x['kind'] == 'line' and (x['to'], x['name']) == (f['to'], f['name']) for x in q['files']): return int(k)


# ---------------------------------------------------------------- check
def _targets(n):
    if isinstance(n, ast.Name): yield n.id
    elif isinstance(n, (ast.Tuple, ast.List)):
        for e in n.elts: yield from _targets(e)
    elif isinstance(n, ast.Starred): yield from _targets(n.value)
def _bound(st):
    """names that one statement of a script binds in the script itself (what stands in functions doesn't count)"""
    if isinstance(st, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)): yield st.name
    elif isinstance(st, (ast.Import, ast.ImportFrom)):
        for a in st.names: yield a.asname or a.name.split('.')[0]
    elif isinstance(st, ast.Assign):
        for t in st.targets: yield from _targets(t)
    elif isinstance(st, (ast.AnnAssign, ast.AugAssign)): yield from _targets(st.target)
    elif isinstance(st, (ast.For, ast.AsyncFor)): yield from _targets(st.target)
    elif isinstance(st, (ast.With, ast.AsyncWith)):
        for i in st.items: yield from _targets(i.optional_vars) if i.optional_vars else ()
    for f in ('body', 'orelse', 'finalbody', 'handlers'):
        if not isinstance(st, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef, ast.Lambda)):
            for s in getattr(st, f, None) or (): yield from _bound(s)
    for w in ast.walk(st) if isinstance(st, (ast.Expr, ast.Assign, ast.If, ast.While)) else ():
        if isinstance(w, ast.NamedExpr): yield from _targets(w.target)
def defined(tree):
    out = {n for st in tree.body for n in _bound(st)} | {'__file__', '__name__', '__doc__', '__dict__', '__spec__'}
    for w in ast.walk(tree):
        if isinstance(w, ast.Global): out.update(w.names)
    return out
def twice(b):
    """names that a script gives to two different things, one after the other: the second takes the place of the first (KEYS in walk_r7.py, on 29 December: the screen stayed black).  Loops, the same import twice and a try with its except don't count"""
    try: t = ast.parse(b)
    except SyntaxError: return set()
    seen = {}; out = set()
    for st in t.body:
        if isinstance(st, (ast.For, ast.While, ast.AugAssign)): continue
        kind = 'import' if isinstance(st, (ast.Import, ast.ImportFrom)) else 'try' if isinstance(st, (ast.Try, ast.If)) else 'def' if isinstance(st, (ast.FunctionDef, ast.ClassDef)) else 'set'
        for n in set(_bound(st)):
            if n.startswith('_') and len(n) < 3: continue
            if n in seen and not (kind == seen[n] == 'import'): out.add(n)
            seen.setdefault(n, kind)
    return out
def crossed(files):
    """files: {module: path}.  Names that one script uses of another and that aren't there: [(script, line, 'other.name')]"""
    T = {}; bad = []
    for m, p in files.items():
        try: T[m] = ast.parse(read(p))
        except (SyntaxError, ValueError): pass
    D = {m: defined(t) for m, t in T.items()}; use = []
    for m, t in T.items():
        top = {}
        def alias(node, into):
            for st in ast.walk(node):
                if isinstance(st, ast.Import):
                    for a in st.names:
                        if a.name in T: into[a.asname or a.name] = a.name
                elif isinstance(st, ast.ImportFrom) and st.module in T and not st.level:
                    for a in st.names:
                        if a.name != '*' and a.name not in D[st.module]: bad.append((m, st.lineno, '%s.%s' % (st.module, a.name)))
                elif isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
                    k = _module_of(st.value)
                    if k in T: into[st.targets[0].id] = k
        def scan(node, known, inside):
            for c in ast.iter_child_nodes(node):
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                    a = c.args; own = {x.arg for x in a.args + a.kwonlyargs + a.posonlyargs + [y for y in (a.vararg, a.kwarg) if y]}; k = {n: v for n, v in known.items() if n not in own}
                    if not isinstance(c, ast.Lambda):
                        loc = {}; [alias(s, loc) for s in c.body]; glob = {n for w in ast.walk(c) if isinstance(w, ast.Global) for n in w.names}; setl = {n for w in ast.walk(c) if isinstance(w, (ast.Assign, ast.For, ast.AugAssign, ast.NamedExpr, ast.comprehension)) for x in (w.targets if isinstance(w, ast.Assign) else [w.target]) for n in _targets(x)} - glob
                        k = {n: v for n, v in k.items() if n not in setl}; k.update(loc)
                    scan(c, k, True); continue
                if isinstance(c, ast.Attribute) and isinstance(c.value, ast.Name) and c.value.id in known:
                    if isinstance(c.ctx, ast.Load): use.append((m, c.lineno, known[c.value.id], c.attr))
                    else: D[known[c.value.id]].add(c.attr)          # put there from outside
                elif isinstance(c, ast.Attribute) and _module_of(c.value) in T and isinstance(c.ctx, ast.Load): use.append((m, c.lineno, _module_of(c.value), c.attr))
                scan(c, known, inside)
        for st in t.body:
            if not isinstance(st, (ast.FunctionDef, ast.ClassDef)): alias(st, top)
        scan(t, top, False)
    asked = {(m, w.args[1].value) for m, t in T.items() for w in ast.walk(t) if isinstance(w, ast.Call) and isinstance(w.func, ast.Name) and w.func.id in ('hasattr', 'getattr') and len(w.args) > 1 and isinstance(w.args[1], ast.Constant)}
    return bad + [(m, l, '%s.%s' % (k, a)) for m, l, k, a in use if a not in D[k] and (m, a) not in asked and not (a.startswith('__') and a.endswith('__'))]
def _module_of(v):
    """sys.modules['x'], sys.modules.get('x'), importlib.import_module('x')"""
    if isinstance(v, ast.Subscript) and isinstance(v.value, ast.Attribute) and v.value.attr == 'modules' and isinstance(v.slice, ast.Constant): return v.slice.value
    if isinstance(v, ast.Call) and isinstance(v.func, ast.Attribute) and v.args and isinstance(v.args[0], ast.Constant):
        if v.func.attr == 'get' and isinstance(v.func.value, ast.Attribute) and v.func.value.attr == 'modules' or v.func.attr == 'import_module': return v.args[0].value
def reached(g, start='walk_r7'):
    """the scripts that the game loads, from walk_r7 on: {module: path}"""
    out = {}; todo = [start]
    while todo:
        m = todo.pop(); p = g.find(m + '.py')
        if m in out or not p: continue
        out[m] = p
        try: t = ast.parse(read(p))
        except (SyntaxError, ValueError): continue
        for w in ast.walk(t):
            if isinstance(w, ast.Import): todo += [a.name for a in w.names]
            elif isinstance(w, ast.ImportFrom) and w.module: todo.append(w.module)
            k = _module_of(w); k and isinstance(k, str) and todo.append(k)
    return out
def wrong(g, n):
    """what of step n isn't as it was put in"""
    why = []
    for f in g.state[str(n)]['files']:
        p = g.at(f['to'], f['name'])
        if not os.path.isfile(p): why.append('%s is gone' % f['name']); continue
        b = read(p)
        if f['kind'] == 'line' and b.count(f['block'].encode('latin-1')) != 1: why.append('its lines in %s have been changed' % f['name'])
        if f['kind'] != 'line' and sha(b) != f['sha'] and _others(g, n, f, b) is None: why.append('%s has been changed since' % f['name'])
    there = ''.join(f['block'] for f in g.state[str(n)]['files'] if f['kind'] == 'line').replace('\r\n', '\n')
    if any(f['kind'] == 'line' and f['text'] not in there for f in STEPS[n]['files']): why.append('it lacks a line that it brings now: it went in with an older version of this installer')
    had = {(f['to'], f['name']): f.get('of', f['sha']) for f in g.state[str(n)]['files'] if f['kind'] != 'line'}
    for f in STEPS[n]['files']:
        p = os.path.join(ROOT, *f['src'].split('/')) if f['kind'] in ('new', 'over') else ''
        if (f['to'], f['name']) in had and os.path.isfile(p) and sha(read(p)) != had[f['to'], f['name']]: why.append('there is a newer %s on the branch' % f['name'])
    return sorted(set(why))
def check(g):
    good = True; print('\nSteps that are in:')
    for n in ORDER:
        if not g.is_in(n): print('   %2d  -    %s' % (n, STEPS[n]['name'])); continue
        why = (['it was cut off half-way: do %d puts it in from the start, undo %d takes it out' % (n, n)] if g.half(n) else []) + wrong(g, n)
        good &= not why; print('   %2d  in   %s%s' % (n, STEPS[n]['name'], '   BUT: ' + '; '.join(why) if why else ''))
    n = 0; bad = []
    for k in g.folders():
        for f in sorted(os.listdir(g.dir[k])):
            if f.endswith('.py'):
                n += 1; e = compiles(read(g.at(k, f)), f)
                if e: bad.append(e)
    good &= not bad; print('\n%d scripts, all can be read by Python%s' % (n, '' if not bad else ' BUT:\n   ' + '\n   '.join(bad)))
    R = reached(g); X = sorted(set(crossed(R))); good &= not X; print('%d scripts are loaded by the game; names that one uses of another and that are not there: %s' % (len(R), 'none' if not X else '\n   ' + '\n   '.join('%s.py, line %d: %s' % x for x in X)))
    D = {m: twice(read(p)) for m, p in R.items()}; D = {m: v for m, v in D.items() if v}; ref = {}
    for m in D:
        w = next((w for t in STEPS.values() for f in t['files'] for w in f.get('was', ()) if os.path.basename(w) == m + '.py'), None); w = w and os.path.join(ROOT, *w.split('/')); ref[m] = twice(read(w)) if w and os.path.isfile(w) else set()
    D = {m: sorted(v - ref[m]) for m, v in D.items() if v - ref[m]}; T = {k: v for k, v in D.items() if k in ('walk_r7', 'sound_r2', 'ride_r2')}
    print('names given twice in one script (that is how the screen stayed black on 29 December): %s' % ('none' if not D else '\n   ' + '\n   '.join('%s.py: %s' % (m, ', '.join(v)) for m, v in sorted(D.items())))); good &= not T
    print('\n' + ('All right.' if good else 'NOT all right, see above.')); return good
def listing(g):
    print(__doc__.split('\n')[0]); print('Game: %s\nTraffic: %s, its files in %s\n' % (g.dir['game'], g.dir['traffic'], g.dir['data']))
    for n in ORDER:
        t = STEPS[n]; print('%2d  %s   [%s]' % (n, t['name'], 'not in' if not g.is_in(n) else 'CUT OFF HALF-WAY on ' + g.state[str(n)]['date'] if g.half(n) else 'in since ' + g.state[str(n)]['date'])); L = {}
        for f in t['files']: L.setdefault('lines in' if f['kind'] == 'line' else 'made from the game\'s own' if f['kind'] in ('net', 'names') else 'takes the place of' if f['kind'] == 'over' else 'new', []).append(f['name'])
        for k, v in L.items(): print('      %s: %s' % (k, ', '.join(dict.fromkeys(v))))
        print('      jobs %s; before it: %s%s%s; about %d min' % (t['jobs'], ', '.join('step %d' % k for k in t['needs']) or 'nothing', '; needs numpy and scipy' if t.get('numpy') else '', '; then something to do inside Unreal' if t.get('unreal') else '', t['minutes'])); print('      in the game: ' + t['see'])
    return True
def main(argv=None):
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('game'); q.add_argument('traffic'); q.add_argument('command', choices=('list', 'do', 'undo', 'check')); q.add_argument('steps', nargs='*', type=int); q.add_argument('--anyway', action='store_true'); q.add_argument('--python'); a = q.parse_args(argv)
    try:
        g = Game(a.game, a.traffic, a.anyway, a.python)
        if a.command in ('do', 'undo'):
            if not a.steps or any(n not in STEPS for n in a.steps): raise No('which step?  %s 1 to %d' % (a.command, max(STEPS)))
            for n in a.steps: (do if a.command == 'do' else undo)(g, n)
            return 0
        return 0 if (listing if a.command == 'list' else check)(g) else 1
    except No as e: print('   STOPPED, nothing was changed by this step: %s' % e); return 2
if __name__ == '__main__': sys.dont_write_bytecode = True; sys.exit(main())
