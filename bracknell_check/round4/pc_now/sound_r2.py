"""More quiet sounds for the walk round Bracknell, only for what one sees or sits in: buses, cars that pass near, trains, running water, the pub's fire, the hum of the cooled shelves, a till far away, the roof of a petrol station.   Claude (helper sound2), 27 December 2026, for Project Bracknell.
It stands on sound_r1 and leaves that file as it is: rain, far traffic, wind and the car he drives go on as before.  N switches everything off and on, as before.  No voices, no birds, no music, no recordings: shaped noise, damped tones and standard signals (next/sound2/scripts/make2.py).
    once in the editor, not while playing:  import sound_r2; sound_r2.prepare()      new assets only: T5_..., in the folder of sound_r1's
    in walk_r7:                             import sound_r2 as SOUND                 instead of sound_r1; the same tick, forget and S
How loud: every sound has its true loudness in dB(A) at his ear, by distance and speed (published figures: next/sound2/SOURCES.md); that is pressed together round 57 dB(A), so that all stays quiet and nothing changes its order.  LOUD = -3.0 makes all of it a little quieter.
At most eight voices at once (seven loops and one single sound).  Buses and trains: their places come from the same recorded day that moves them (sound2/buses.bin, trains.bin), read with the clock of their player: so doors, brakes, indicator and signals come at the right moment.  Cars: traffic_r1's own list."""
import array, itertools, json, math, os, random, struct, sys, zlib
import unreal
import sound_r1 as R1
HERE = os.path.dirname(os.path.abspath(__file__)); FILES = os.path.join(HERE, 'sound2'); DEST = R1.DEST
LOUD = 0.0          # dB, for all of this file's sounds
MOST = 8            # voices at once
PRESS, ZERO, AT = .62, 57.0, -41.0          # true dB(A) -> level in the game, dB(A) under full scale: 57 -> -41, and .62 dB for every dB
SOFT = .15          # s: nine tenths of every change are done after a third of a second
PAN = 20.0          # degrees at most to the left or right of straight ahead (0: everything from the middle)
STEP = .1           # s between two looks round
FULL = 32.0         # dB(A): what would be weaker than this at his ear is left out
LEV = {}            # name -> dB(A) in the file (levels.json)
BENT = {}           # name -> the same at other pitches, against pitch 1 (.4 to 2.0 in eight steps)
S = globals().get('S') or dict(w=None)
def _new(): return dict(w=None, v={}, one=[], t=0.0, ask=0.0, clk=None, was=None, a={}, load=[], fail=0, dead=False, dir=None, lpf=True, data=None, len={}, hour=None, bus=[], todo=[], near=[], trn=[], look=0.0, enc=[0.0] * 8, ei=0, share=0.0, wet=0.0, bell=False, next={}, shop=None, shopt=0.0, wat=[], said=False, acc=0.0, lastv=0.0, yaw=0.0, lead=None, moved=True, now=0.0, n=0, on=True)
if 'v' not in S: S.update(_new())


# ---------------------------------------------------------------- once, in the editor
def prepare(again=False):
    """brings the sounds in (what is there stays); loops get their mark; kept as plain samples, so that no packing spoils a seam"""
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('sound_r2: stop Play first')
    AT_ = unreal.AssetToolsHelpers.get_asset_tools(); E = unreal.EditorAssetLibrary; L = json.load(open(os.path.join(FILES, 'levels.json'), encoding='utf-8')); n = 0; bad = []
    for name, q in sorted(L.items()):
        a = 'T5_' + name; path = DEST + '/' + a
        if E.does_asset_exist(path) and not again: continue
        t = unreal.AssetImportTask()
        for k, v in dict(filename=os.path.join(FILES, a + '.wav'), destination_path=DEST, destination_name=a, automated=True, save=False, replace_existing=bool(again), factory=unreal.SoundFactory()).items(): t.set_editor_property(k, v)
        AT_.import_asset_tasks([t]); o = unreal.load_asset(path)
        if o is None: bad.append(a); continue
        o.set_editor_property('looping', bool(q['loop']))
        try: o.set_editor_property('sound_asset_compression_type', unreal.SoundAssetCompressionType.PCM)
        except Exception as e: print('sound_r2: %s keeps the usual packing: %s' % (a, str(e)[:90]))
        E.save_loaded_asset(o, only_if_is_dirty=False); n += 1
    d = DEST + '/T5_direction'
    if not E.does_asset_exist(d):          # where a sound comes from (left or right); how loud it is with distance is worked out here, not there
        try:
            o = AT_.create_asset('T5_direction', DEST, unreal.SoundAttenuation, unreal.SoundAttenuationFactory()); s = o.get_editor_property('attenuation'); s.set_editor_property('attenuate', False); s.set_editor_property('spatialize', True); s.set_editor_property('enable_reverb_send', False); o.set_editor_property('attenuation', s); E.save_loaded_asset(o, only_if_is_dirty=False)
        except Exception as e: print('sound_r2: no direction, everything comes from the middle: %s' % str(e)[:120])
    print('sound_r2: %d new of %d sounds, %s, direction %s' % (n, len(L), 'not imported: %s' % bad if bad else 'all there', E.does_asset_exist(d))); return not bad


# ---------------------------------------------------------------- loudness
_AW = (-26.2, -16.1, -8.6, -3.2, 0.0, 1.2, 1.0, -1.1)          # A-weighting of the octaves 63 to 8000 Hz
_CAR = ((79.7, 85.7, 84.5, 90.2, 97.3, 93.9, 84.1, 74.3), (30, 41.5, 38.9, 25.7, 32.5, 37.2, 39, 40), (94.5, 89.2, 88, 85.9, 84.2, 86.9, 83.3, 76.1), (-1.3, 7.2, 7.7, 8, 8, 8, 8, 8))          # EU method for road noise, table F-1: tyres a + b lg(v/70), drive p + q (v-70)/70
_BUS = ((84, 88.7, 91.5, 96.7, 97.4, 90.9, 83.8, 80.5), (30, 35.8, 32.6, 23.8, 30.1, 36.2, 38.3, 40.1), (101, 96.5, 98.8, 96.8, 98.6, 95.2, 88.8, 82.7), (-1.9, 4.7, 6.4, 6.5, 6.5, 6.5, 6.5, 6.5))
_WET = (0, 0, 0, 0, 1.5, 5.0, 10.0, 14.0)
def _sum(L): return 10.0 * math.log10(sum(10.0 ** (q / 10.0) for q in L) or 1e-9)
def _power(C, v, wet=0.0):
    """sound power of one vehicle at v m/s: (tyres, drive) in dB(A)"""
    k = max(3.6 * v, 15.0); g = math.log10(k / 70.0); r = _sum([a + b * g + w * wet + o for a, b, w, o in zip(C[0], C[1], _WET, _AW)]); p = _sum([a + b * (k - 70.0) / 70.0 + o for a, b, o in zip(C[2], C[3], _AW)]); less = 0.0 if 3.6 * v >= 15.0 else 30.0 * math.log10(max(3.6 * v, 1.0) / 15.0); return r + less, p
CAR_LW = [[_sum(_power(_CAR, v, w)) for v in range(46)] for w in (0.0, 1.0)]; BUS_LW = [_power(_BUS, v) for v in range(46)]
def _tab(T, v): i = min(44, max(0, int(v))); f = min(1.0, max(0.0, v - i)); return T[i] + (T[i + 1] - T[i]) * f
def _far(d, more=.06): return 20.0 * math.log10(max(d, 1.5)) + 8.0 + max(0.0, d - 20.0) * more          # a point on hard ground; beyond 20 m ground and houses take a little more
def _line(d, more=.04): d = max(d, 2.5); return 10.0 * math.log10(d / 7.5) + (10.0 * math.log10(d / 65.0) if d > 65.0 else 0.0) + max(0.0, d - 20.0) * more          # a long train, against 7.5 m
def level(L): return AT + PRESS * (L - ZERO) + LOUD
def _vol(name, L, pitch=1.0):
    q = LEV[name]; b = BENT.get(name)
    if b and abs(pitch - 1.0) > .02: k = max(0.0, min(6.999, 7.0 * math.log(max(pitch, .4) / .4) / 1.6094)); i = int(k); q += b[i] + (b[i + 1] - b[i]) * (k - i)
    return min(1.0, 10.0 ** ((level(L) - q) / 20.0))


# ---------------------------------------------------------------- the recorded day
def _data():
    """heads of the two files, places; the hours themselves come when they are needed"""
    D = S['data'] = {}
    L = json.load(open(os.path.join(FILES, 'levels.json'), encoding='utf-8')); LEV.update({k: q['la'] for k, q in L.items()}); BENT.update({k: q['bent'] for k, q in L.items() if 'bent' in q}); S['len'] = {k: q['sec'] for k, q in L.items()}; D['p'] = json.load(open(os.path.join(FILES, 'places.json'), encoding='utf-8')); G = {}
    for q in D['p']['water']: G.setdefault((int(q[0] // 5000), int(q[1] // 5000)), []).append(q)
    D['wat'] = G
    for k, q in D['p']['shops'].items(): xs, ys = [a[0] for a in q['foot']], [a[1] for a in q['foot']]; q['box'] = (min(xs), min(ys), max(xs), max(ys)); q['units'] = sum(h[2] for h in q['hum'])
    f = os.path.join(FILES, 'buses.bin'); b = open(f, 'rb').read(8 + 4); n = struct.unpack('<I', b[8:])[0]; h = open(f, 'rb'); h.seek(12); D['bus'] = json.loads(h.read(n).decode()); D['bus0'] = 12 + n; h.close()
    b = open(os.path.join(FILES, 'trains.bin'), 'rb').read(); n = struct.unpack('<I', b[8:12])[0]; T = json.loads(b[12:12 + n].decode()); a = array.array('h'); a.frombytes(zlib.decompress(b[12 + n:])); o = 0; D['trn'] = []
    if sys.byteorder != 'little': a.byteswap()
    for name, typ, t0, m, stops in T['trains']:
        W = []
        for _ in range(3): W.append([array.array('h', itertools.accumulate(a[o + m * j:o + m * j + m])) for j in range(3)]); o += 3 * m
        D['trn'].append(dict(name=name, typ=typ, t0=t0, n=m, stops=stops, W=W))
def _hour(h):
    """the buses of one hour; unpacked a few at a time by _unpack"""
    S['hour'] = h; S['bus'] = []; S['near'] = []; S['todo'] = []; q = S['data']['bus']['hours'].get('%02d' % h)
    if not q: return
    with open(os.path.join(FILES, 'buses.bin'), 'rb') as f: f.seek(S['data']['bus0'] + q[0]); a = array.array('h'); a.frombytes(zlib.decompress(f.read(q[1])))
    if sys.byteorder != 'little': a.byteswap()
    o = 0
    for j, (k, t0, n) in enumerate(q[2]): S['todo'].append((a, o, j, k, t0, n)); o += 3 * n
def _unpack(m=1):
    for _ in range(min(m, len(S['todo']))):
        a, o, j, k, t0, n = S['todo'].pop(); X, Y, Z = (array.array('h', itertools.accumulate(a[o + n * i:o + n * i + n])) for i in range(3)); S['bus'].append(dict(id=j, kind=S['data']['bus']['kinds'][k], t0=t0, n=n, X=X, Y=Y, Z=Z, st=None, d=1e9))
def _at(b, u, X=None):
    """x, y, z in cm at second u"""
    i = int(u) - b['t0']; f = u - int(u); X, Y, Z = X or (b['X'], b['Y'], b['Z'])
    if i < 0: i, f = 0, 0.0
    if i >= b['n'] - 1: i, f = b['n'] - 2, 1.0
    return ((X[i] + (X[i + 1] - X[i]) * f) * 25.0, (Y[i] + (Y[i + 1] - Y[i]) * f) * 25.0, (Z[i] + (Z[i + 1] - Z[i]) * f) * 25.0)
def _v(b, u, X=None):
    """speed in m/s at second u, from the places a second before and behind"""
    p, q = _at(b, u - .7, X), _at(b, u + .7, X); return math.hypot(q[0] - p[0], q[1] - p[1]) / 140.0
def _stands(b, u):
    """(since, until) when it stands now, else None; (next stop within 12 s) is b['nx']"""
    i = int(u) - b['t0']; X, Y, n = b['X'], b['Y'], b['n']; st = b['st']
    if st and st[0] <= u < st[1]: return st
    still = lambda k: 0 <= k < n - 1 and abs(X[k + 1] - X[k]) + abs(Y[k + 1] - Y[k]) < 1
    b['nx'] = None
    if still(i) and still(i + 1) or still(i) and still(i - 1):
        j = i; k = i
        while still(j - 1): j -= 1
        while still(k + 1) and k - i < 1500: k += 1
        b['st'] = (b['t0'] + j, b['t0'] + k + 1); return b['st']
    b['st'] = None
    for k in range(i + 1, i + 13):
        if still(k) and still(k + 1): b['nx'] = b['t0'] + k; break
    return None
def turns(v, a):
    """engine speed of a city bus with torque converter and four gears (turns a minute): the steps one hears when it pulls away"""
    if v < .3: return 800.0 if a < .25 else 1200.0
    if a < -.25: r = 800.0 + 70.0 * v if v < 5.0 else (140.0 if v < 9.0 else 95.0) * v          # foot off: the gears go down by themselves
    else: k = (5.8, 8.7, 12.4) if a > .35 else (4.2, 6.5, 9.3); r = 1150.0 + 105.0 * v if v < k[0] else 200.0 * v if v < k[1] else 140.0 * v if v < k[2] else 95.0 * v          # it changes up at about 1750 turns under load, at 1300 when rolling along
    return max(800.0, min(2050.0, r))
def _gain(b, u, X=None, m=1.3): return (_v(b, u + m, X) - _v(b, u - m, X)) / (2.0 * m)          # m/s2 (the places are rounded to 25 cm: over a longer time that does not matter)
def _pull(a): return -3.0 + 8.3 * min(a, .9) if a > 0.0 else -3.0 + 10.0 * max(a, -.5)          # dB: foot off -8, rolling along -3, pulling hard +4.5


# ---------------------------------------------------------------- voices
def _asset(name):
    a = S['a'].get(name)
    if a is None and name not in S['a']:
        a = S['a'][name] = unreal.load_asset(DEST + '/T5_' + name)
        if a is None and not S['said']: S['said'] = True; unreal.log_warning('sound_r2: T5_%s is not in the project: run sound_r2.prepare() in the editor' % name)
    return a
def _place(az):
    """a point thirty metres off, so much to the left or right of where he looks as PAN allows (how far does not matter to the engine: T5_direction only turns)"""
    q = math.radians(S['yaw'] + az); a = S['lead']; return unreal.Vector(a[0] + 3000.0 * math.cos(q), a[1] + 3000.0 * math.sin(q), a[2])
def _side(x, y):
    """degrees to the right for something at x, y"""
    if x is None: return None
    dx, dy = x - S['lead'][0], y - S['lead'][1]; d = math.hypot(dx, dy)
    if d < 80.0: return 0.0
    q = math.radians(S['yaw']); return PAN * (dy * math.cos(q) - dx * math.sin(q)) / d
def _start(w, name, vol, pitch, az, stays):
    """az None: from everywhere (what is in the same room or vehicle)"""
    a = _asset(name)
    if a is None: return None
    if PAN and az is not None and S['dir'] is None:
        try: S['dir'] = unreal.load_asset(DEST + '/T5_direction') or False
        except Exception: S['dir'] = False
    c = None
    if PAN and az is not None and S['dir']:
        try: c = unreal.GameplayStatics.spawn_sound_at_location(w, a, _place(az), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0), max(.0001, vol), pitch, 0.0, S['dir'], None, not stays)
        except Exception as e: S['dir'] = False; unreal.log_warning('sound_r2: no direction: %r' % e)
    if c is None: c = unreal.GameplayStatics.spawn_sound2d(w, a, max(.0001, vol), pitch, 0.0, None, False, not stays)
    return c
def _single(w, name, L, pitch=1.0, x=None, y=None, spread=.03):
    """one sound that ends by itself"""
    if L < FULL or not R1.S['on'] or len(S['v']) + len(S['one']) >= MOST or name not in LEV: return False
    c = _start(w, name, _vol(name, L), max(.4, min(2.0, pitch * (1.0 + random.uniform(-spread, spread)))), _side(x, y), False)
    if c: S['one'].append([S['now'] + S['len'].get(name, 1.0) + .1, name]); S['n'] += 1
    return bool(c)
def _filter(v, dull):
    """dull: the walls or the windows between him and it take the high part away"""
    f = 0.0 if dull > -5.0 else max(450.0, 700.0 * 2.0 ** ((dull + 18.0) / 6.0))          # -6 dB: 2800 Hz, -12: 1400, -18: 700
    if not S['lpf'] or abs(f - v['f']) < .12 * max(f, v['f'], 1.0): return
    v['f'] = f
    try: v['c'].set_low_pass_filter_enabled(f > 0.0); v['c'].set_low_pass_filter_frequency(f or 20000.0)
    except Exception as e: S['lpf'] = False; unreal.log_warning('sound_r2: no duller sound behind walls: %r' % e)
def _voices(w, W):
    """W: what there is to hear now: (rank, key, name, volume, pitch, degrees, dullness).  The strongest get a voice; who has one keeps it against a rival that is hardly louder"""
    V = S['v']; W = sorted(((r + (2.0 if k in V else 0.0), k, n, vol, p, az, dull) for r, k, n, vol, p, az, dull in W), key=lambda q: -q[0])[:MOST - 1]; keep = set()
    for r, k, n, vol, p, az, dull in W:
        v = V.get(k)
        if v is not None and v['n'] == n: v['w'], v['p'], v['z'] = vol, p, az; keep.add(k); _filter(v, dull)
        elif v is not None: v['w'] = 0.0; keep.add(k)          # another sound for the same thing: this one goes first
        elif len(V) < MOST - 1:
            c = _start(w, n, .0001, p, az, True)
            if c: v = V[k] = dict(c=c, n=n, v=0.0, w=vol, p=p, q=p, z=az, y=az, o=-1.0, u=p, f=0.0, d=bool(PAN and S['dir'] and az is not None)); keep.add(k); _filter(v, dull); S['n'] += 1
    for k, v in V.items():
        if k not in keep: v['w'] = 0.0
def _follow(dt):
    """every picture: volumes, pitches and directions go after what is wanted"""
    k = 1.0 - math.exp(-dt / SOFT); kp = 1.0 - math.exp(-dt / .25); gone = None
    for key, v in S['v'].items():
        x = v['v'] = v['v'] + (v['w'] - v['v']) * k
        if x < .004 and v['w'] <= 0.0: gone = (gone or []) + [key]; continue
        if abs(x - v['o']) > .012 * x: v['o'] = x; v['c'].set_volume_multiplier(x if x > .0001 else .0001)
        q = v['q'] = v['q'] + (v['p'] - v['q']) * kp
        if abs(q - v['u']) > .003: v['u'] = q; v['c'].set_pitch_multiplier(q)
        if v['d'] and v['z'] is not None:
            z = v['y'] = v['y'] + (v['z'] - v['y']) * k
            if S['moved'] or abs(z - v['z']) > .4: v['c'].set_world_location(_place(z), False, True)
    for key in gone or (): _end(S['v'].pop(key)['c'])
def _end(c):
    c.stop()
    try: c.destroy_component(c)          # or it would stay in the world, silent, until the game ends
    except Exception: pass
def quiet():
    """ends every voice at once"""
    for v in S['v'].values():
        try: _end(v['c'])
        except Exception: pass
    S['v'] = {}; S['one'] = []


# ---------------------------------------------------------------- what he sits in, where he is
def _mod(n): return getattr(sys.modules.get(n), 'S', None) or {}
def sits():
    """None on foot, 'car', 'bus', 'outside' (behind the bus he rides), 'train'"""
    R = sys.modules.get('ride_r1'); q = getattr(R, 'S', None) or {}
    if q.get('bus') is not None:
        if q.get('kind') == 'train': return 'train'
        L = R._seats(); return 'outside' if L[q['seat'] % len(L)][3] == R.OUTSIDE[3] else 'bus'
    return 'car' if _mod('drive_r1').get('car') else None
def _shut(share):
    """dB that a roof and walls take from what is outside: an open canopy 1, a shop with a wide door about 10, a closed room with its windows shut 25"""
    return -(1.0 + 24.0 * max(0.0, min(1.0, (share - .3) / .7)) ** 1.15)
def _base(w, dt, wet, under, hour, speed):
    """sound_r1 mixes the far town, wind and rain ten times a second with one fixed step for "under a roof"; here the same voices follow how closed the room is"""
    Q = R1.S; C = Q.get('c') or {}
    if not C or not under or speed is not None: S['b'] = None; return
    a = S['lead'] or (0.0, 0.0, 0.0); road, trees = R1._here(a[0], a[1]); quiet = .35 if hour >= 23 or hour < 5.2 else .7 if hour >= 21 or hour < 6.5 else 1.0; g = 10.0 ** (_shut(S.get('share') or 0.0) / 20.0); k = min(1.0, dt * 2.2); B = S.get('b') or {n: Q['v'].get(n, 0.0) for n in ('T4_town', 'T4_wind', 'T4_rain_in')}; S['b'] = B
    for n, x in (('T4_town', (.05 + .34 * road) * quiet * g), ('T4_wind', .36 * trees ** 1.3 * g), ('T4_rain_in', wet * (.16 + .26 * min(1.0, g * 1.6)))):
        if n in C: B[n] += ((x * R1.LOUD if Q['on'] else 0.0) - B[n]) * k; Q['v'][n] = B[n]; C[n].set_volume_multiplier(max(.0001, B[n]))
def _closed(w, p, a, under):
    """how much of the way round him is wall within twelve metres (0 to 1): one look into one of eight directions each time"""
    if not under: S['enc'] = [0.0] * 8; S['share'] = 0.0; return 0.0
    i = S['ei'] = (S['ei'] + 3) % 8; q = i * .785398; z = a.z - 15.0; h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(a.x, a.y, z), unreal.Vector(a.x + 1200.0 * math.cos(q), a.y + 1200.0 * math.sin(q), z), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [p], unreal.DrawDebugTrace.NONE, True); S['enc'][i] = 1.0 if h else 0.0; S['share'] = sum(S['enc']) / 8.0; return S['share']
def _inside(P, x, y):
    c = False; j = len(P) - 1
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[j]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
        j = i
    return c
def _clock(w, dt):
    """seconds of the recorded day, read off the buses' own player once a second"""
    if S['clk'] is not None: S['clk'] += dt
    S['ask'] -= dt
    if S['ask'] <= 0.0:
        S['ask'] = 1.0; R = sys.modules.get('ride_r2')
        try: q = R._clock(w) if R else None
        except Exception: q = None          # no moving buses in this map
        if q is None or S['clk'] is None or abs(q - S['clk']) > .25: S['clk'] = q
    return S['clk']


# ---------------------------------------------------------------- the things that sound; each adds to W
def _add(W, key, name, L, pitch, x, y, dull=0.0, first=0.0):
    L += dull
    if L >= FULL and name in LEV: pitch = max(.4, min(2.0, pitch)); W.append((level(L) + first, key, name, _vol(name, L, pitch), pitch, _side(x, y), dull))
def _cars(W, dull):
    T = _mod('traffic_r1')
    if not T.get('on') or not T.get('shown'): return
    ax, ay, az = S['lead']; L = []; wet = 1 if S['wet'] > .5 else 0; T_ = CAR_LW[wet]; name = 'car_wet' if wet else 'car_dry'
    for v in list(T['shown'].values()):
        if v.d2 < 4.9e7 and v.v > .8: x, y = v.x + v.cy * v.v * 15.0, v.y + v.sy * v.v * 15.0; d = math.sqrt((x - ax) ** 2 + (y - ay) ** 2 + (v.z + 40.0 - az) ** 2) / 100.0; L.append((_tab(T_, v.v) - _far(d), v.i, x, y, v.v))          # (15 hundredths of a second ahead: the voice follows a little late)
    L.sort(reverse=True)
    for q in L[:2]: _add(W, ('car', q[1]), name, q[0], (.86 + .012 * q[4]) * (.96 + .08 * (q[1] * 7 % 11) / 10.0), q[2], q[3], dull)
    if len(L) > 2: E = [10.0 ** (q[0] / 10.0) for q in L[2:]]; e = sum(E); _add(W, 'cars', name, 10.0 * math.log10(e), .93, sum(q[2] * k for q, k in zip(L[2:], E)) / e, sum(q[3] * k for q, k in zip(L[2:], E)) / e, dull)
SMALL = {'brack': (.80, -2.0), 'brackl': (.80, -1.5), 'x94': (.94, 0.0)}          # four cylinders sound lower at the same turns
def _events(b, u0, u1, L):
    """[(second, what)] of L that lie between the last look and this one"""
    return [q for t, q in L if u0 < t <= u1]
def _buses(w, W, u, u0, dull, own):
    a = S['lead']
    for b in S['near']:
        if b is own: continue
        x, y, z = _at(b, u + .15); d = math.sqrt((x - a[0]) ** 2 + (y - a[1]) ** 2 + (z + 60.0 - a[2]) ** 2) / 100.0
        if d > 130.0 or not b['t0'] <= u <= b['t0'] + b['n'] - 1: continue
        st = _stands(b, u); p, less = SMALL.get(b['kind'], (1.0, 0.0)); i = b['id']
        if st:
            long_ = st[1] - st[0] > 90.0
            if not long_ or u - st[0] < 15.0 or st[1] - u < 12.0: _add(W, ('bus', i, 0), 'bus_idle', 91.9 + less - _far(d), p, x, y, dull)          # waiting long at a stand it is switched off
            if d < 45.0:
                for q in _events(b, u0, u, ((st[0] + .25, 'air'), (st[0] + 1.4, 'door'), (st[1] - 3.2, 'door'), (st[1] - .3, 'air2'))):
                    if st[1] - st[0] < 5.0 and q == 'door': continue
                    _single(w, 'bus_door' if q == 'door' else 'bus_air', (64.0 if q == 'door' else 70.0 if q == 'air' else 63.0) - 20.0 * math.log10(max(d, 2.0) / 5.0) + dull, 1.0 if q != 'air2' else 1.12, x, y)
        else:
            v = _v(b, u); acc = _gain(b, u); r, g = BUS_LW[min(45, int(v))]; _add(W, ('bus', i, 1), 'bus_pull', g + less + _pull(acc) - _far(d), turns(v, acc) / 1500.0 * p, x, y, dull)
            if d < 60.0 and v > 3.0: _add(W, ('bus', i, 2), 'car_wet' if S['wet'] > .5 else 'car_dry', r + 5.0 * S['wet'] - _far(d), .80, x, y, dull)
SEAT = (('upstairs', -5.0, -10.0), ('raised', -3.0, 0.0), ('back', 2.0, -12.0), ('', -1.0, -4.0))          # motor and indicator by the seat's name
def _in_bus(w, W, b, u, u0, dt):
    R = sys.modules['ride_r1']; q = R.S; L = R._seats(); seat = L[q['seat'] % len(L)][3]; m, k = next((x[1], x[2]) for x in SEAT if x[0] in seat); up = 'upstairs' in seat; st = None; nx = None
    if b is not None:
        st = _stands(b, u); v = 0.0 if st else _v(b, u); acc = 0.0 if st and st[1] - u > .6 else _gain(b, u); nx = None if st else b.get('nx'); p = SMALL.get(b['kind'], (1.0, 0.0))[0]
    else: v = q['v']; S['acc'] += ((v - S['lastv']) / max(dt, 1e-3) - S['acc']) * .2; S['lastv'] = v; acc = S['acc']; p = 1.0
    r = turns(v, acc); off = st and st[1] - st[0] > 90.0 and u - st[0] > 15.0 and st[1] - u > 12.0
    if not off: _add(W, 'in motor', 'bus_in', 56.0 + m + 10.0 * (r - 800.0) / 700.0 + (.35 * _pull(acc) if v > .3 else 0.0), r / 1500.0 * p, None, None, 0.0, 6.0)
    if v > 1.0: _add(W, 'in road', 'bus_road', 62.0 + 30.0 * math.log10(v / 13.4) + (1.5 if S['wet'] > .5 else 0.0), .85 + .02 * v, None, None, 0.0, 6.0)
    blink = False
    if b is not None:          # pulling out, pulling in, turning off
        blink = bool(st and st[1] - u < 3.5) or bool(nx and nx - u < 5.0) or bool(st and u - st[0] < .8) or (not st and v < 5.0 and acc > .25)
        if not blink and v > 1.5:
            A, B = _at(b, u + .5), _at(b, u + 2.0); C, D = _at(b, u + 4.0), _at(b, u + 5.5); g1, g2 = (B[0] - A[0], B[1] - A[1]), (D[0] - C[0], D[1] - C[1]); n1, n2 = math.hypot(*g1), math.hypot(*g2); blink = n1 > 60 and n2 > 60 and (g1[0] * g2[0] + g1[1] * g2[1]) / n1 / n2 < .80
        if st:
            for e in _events(b, u0, u, ((st[0] + .25, 'air'), (st[0] + 1.4, 'door'), (st[1] - 3.2, 'door'))):
                if st[1] - st[0] >= 5.0 or e == 'air': _single(w, 'bus_door' if e == 'door' else 'bus_air', (60.0 if e == 'door' else 57.0) + (-6.0 if up else 0.0), .96)
    if blink: _add(W, 'in tick', 'tick', 45.0 + k, 1.0, None, None, 0.0, 3.0)
    if v > 2.0 and random.random() < STEP * (.02 + .012 * v): _single(w, 'rattle%d' % random.randint(1, 3), random.uniform(47.0, 57.0), 1.0, None, None, .14)
def _trains(w, W, t, t0, dull, own):
    a = S['lead']; old = bool(getattr(sys.modules.get('trains_old_r1'), 'NOW', {}).get('old')); c = S.get('say')
    if own is None and c is not None:          # he got out in the middle of a sentence
        S['say'] = None
        try: c.fade_out(.6, 0.0)
        except Exception: pass
    for q in S['trn']:
        if q is own: continue
        u = t + .15; F, M, E = (_at(q, u, X) for X in q['W']); best = None
        for A, B in ((F, M), (M, E)):
            dx, dy = B[0] - A[0], B[1] - A[1]; n = dx * dx + dy * dy; f = 0.0 if n < 1.0 else max(-.04, min(1.04, ((a[0] - A[0]) * dx + (a[1] - A[1]) * dy) / n)); x, y = A[0] + dx * f, A[1] + dy * f; d = math.hypot(x - a[0], y - a[1])
            if best is None or d < best[0]: best = (d, x, y, A[2])
        d = math.hypot(best[0], best[3] + 60.0 - a[2]) / 100.0; x, y = best[1], best[2]
        if d > 400.0: continue
        v = _v(q, t, q['W'][1]); acc = _gain(q, t, q['W'][1], 2.0); n = q['name']; far = _line(d); dmu = q['typ'] == '165'
        if v > .4: _add(W, (n, 'roll'), 'train_roll', 78.0 + (2.0 if old or dmu else 0.0) + 30.0 * math.log10(max(v, 1.0) / 22.2) - far, max(.62, min(1.25, (v / 16.9) ** .5)) * (.96 if old else 1.0), x, y, dull)
        if dmu:
            if v < .3 and acc < .1: _add(W, (n, 'stand'), 'bus_idle', 68.0 - far, .86, x, y, dull)
            else: _add(W, (n, 'pull'), 'bus_pull', (77.0 if acc > .1 else 68.0) - far, 1.22 if acc > .1 else .72, x, y, dull)
        else:
            if v < 6.0: _add(W, (n, 'stand'), 'old_stand' if old else 'train_stand', 60.0 + (3.0 if old else 0.0) - far, 1.0, x, y, dull)
            if old: _old(W, n, 70.0 - far, acc, v, x, y, dull)
            elif .8 < v < 22.0: _add(W, (n, 'pull'), 'train_pull', 67.0 + _motor(acc, v) - far, v / 10.0, x, y, dull)
        if d < 60.0: _doors(w, W, q, t, t0, 70.0 - 20.0 * math.log10(max(d, 2.0) / 2.0) + dull, x, y, old)
def _motor(a, v): return max(-30.0, 20.0 * math.log10(max(abs(a), .01) / .6)) + (-3.0 if a < 0.0 else 0.0) - 1.2 * max(0.0, v - 16.0)          # dB: an electric motor sings as hard as it pulls or brakes; at speed the rails cover it
_GEAR = ((0, -14), (2.1, -14), (4.3, -1), (5.3, 5), (6.2, 0), (7.2, 5), (7.8, 7), (9.2, 0), (10.8, 8), (11.25, 9), (11.6, 3), (12.2, -3), (13.9, -4), (18, -7), (19.7, -4), (20.9, 3), (21.5, -4), (40, -8))          # dB(A) against the average: where the coach of a 458 sings with its gears (measured on a film of 458010, 2014)
def _old(W, n, L, acc, v, x, y, dull, first=0.0):
    """the motors of an old 458: gears that follow the speed (two files, one hands over to the other at 5 m/s), the steady note of 1510 Hz between 8 and 17 m/s, another one while starting and stopping"""
    if not .6 < v < 24.0 or abs(acc) < .09: return
    L += _motor(acc, v); i = next(k for k in range(1, len(_GEAR)) if _GEAR[k][0] >= v); (a, p), (b, q) = _GEAR[i - 1], _GEAR[i]; c = p + (q - p) * (v - a) / (b - a); lo = max(0.0, min(1.0, (5.6 - v) / 1.4))
    if lo > .02: _add(W, (n, 'gearlo'), 'old_gearlo', L + c + 10.0 * math.log10(lo), v / 3.0, x, y, dull, first)
    if lo < .98: _add(W, (n, 'gear'), 'old_gear', L + c + 10.0 * math.log10(1.0 - lo), v / 10.0, x, y, dull, first)
    if 7.8 < v < 16.8: _add(W, (n, 'whine'), 'old_whine', L - 2.0, 1.0, x, y, dull, first)
    if 1.2 < v < 8.2: _add(W, (n, 'start'), 'old_start', L - 2.0, .955 + .013 * v, x, y, dull, first)
def _say(w, name, L, x=None, y=None):
    """a sentence of the announcer on the old trains; kept in hand, so that it goes when one gets out"""
    if L < FULL or not R1.S['on'] or name not in LEV: return
    c = _start(w, name, _vol(name, L), 1.0, _side(x, y), False)
    if c: S['one'].append([S['now'] + S['len'].get(name, 1.0) + .1, name]); S['n'] += 1; S['say'] = c if x is None else S.get('say')
def _doors458(w, W, q, t, t0, L, x, y):
    """an old 458 at the platform: three dings when the doors are unlocked, then the announcement; before leaving 3 s of alarm.  Inside also, well before each stop: we are now approaching ..."""
    for a, b in q['stops']:
        if a - 50 < t < b + 1:
            at = 'mh' if _at(q, a + 3, q['W'][1])[0] > 0 else 'br'; say = lambda name, k: _say(w, name, L + k + (4.0 if x is None else -13.0), x, y)          # inside 2.5 dB louder since 29 December 2026 (4 dB true loudness are 2.5 dB in the game)
            if x is None and t0 < a - 45.0 <= t: say('old_ap_' + at, 7.0)
            if t0 < a + 1.9 <= t: _single(w, 'old_ding', L + 2.0, 1.0, x, y, 0.0)
            if t0 < a + 7.6 <= t: say('old_%s_%s' % (at, q['name'][0].lower()), 6.0)
            if b - 12.1 < t < b - 9.2: _add(W, (q['name'], 'doors'), 'old_alarm', L, 1.0, x, y, 0.0, 4.0)
def _doors(w, W, q, t, t0, L, x, y, old):
    """the doors' signals: the leaves open two seconds after the stop and begin to close nine seconds before it leaves (as the moving train does it); the warning begins three seconds earlier and lasts until they are shut"""
    if old and q['typ'] != '165': return _doors458(w, W, q, t, t0, L if x is not None else 68.0, x, y)
    for a, b in q['stops']:
        if a - 1 < t < b + 1:
            if t0 < a + 1.9 <= t and not old: _single(w, 'door_open', L, 1.0, x, y, 0.0)          # the older trains had only the warning
            if b - 12.0 < t < b - 6.1: _add(W, (q['name'], 'doors'), 'door_close', L, .92 if old else 1.0, x, y, 0.0, 4.0)
def _in_train(w, W, q, t, t0):
    old = bool(getattr(sys.modules.get('trains_old_r1'), 'NOW', {}).get('old')); r = _mod('ride_r1'); dmu = '165' in str(r.get('mesh', '')); v, acc = r.get('v', 0.0), 0.0
    if q is not None: v = _v(q, t, q['W'][1]); acc = _gain(q, t, q['W'][1], 2.0)
    if old and not dmu: _add(W, 'in air', 'old_stand', 57.0, 1.0, None, None, 0.0, 6.0)
    else: _add(W, 'in air', 'train_air', 51.0 if dmu else 57.0, 1.0, None, None, 0.0, 6.0)
    if v > .5: _add(W, 'in rail', 'train_rail', 60.0 + (3.0 if old or dmu else 0.0) + 30.0 * math.log10(max(v, 1.0) / 17.9), max(.62, min(1.3, (v / 16.9) ** .5)), None, None, 0.0, 6.0)
    if dmu: g = acc > .1; _add(W, 'in motor', 'bus_in', 57.0 if v < .3 and not g else 67.0 if g else 60.0, .50 if v < .3 and not g else 1.20 if g else .70, None, None, 0.0, 6.0)
    elif old: _old(W, 'in', 61.0, acc, v, None, None, 0.0, 3.0)
    elif .8 < v < 22.0: _add(W, 'in pull', 'train_pull', 54.0 + _motor(acc, v), v / 10.0, None, None, 0.0, 3.0)
    if q is not None: _doors(w, W, q, t, t0, 63.0, None, None, old)
def _pa_plan():
    """the day's announcements on the platforms: second of the day, first pieces, station, train, the platform's line on the ground"""
    D = S['data']; f = os.path.join(FILES, 'pa.json'); D['pal'] = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; E = []; f = os.path.join(FILES, 'speakers.json'); D['spk'] = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    for q in D['trn'] if D['pal'] else ():
        if q['typ'] == '165': continue
        for a, b in q['stops']:
            at = 'mh' if _at(q, a + 4, q['W'][1])[0] > 0 else 'br'; u = q['name'][0].lower(); n = '1' if u == 'u' else '2'; G = at + n; k = '%s%02d%02d' % (u, int(b) // 3600 % 24, int(b) // 60 % 60)
            if k in D['pal']: E += [(a - 120.0, ('next' + n, .10, k, .50, 'call_%s_%s' % (at, u), .50), G), (a - 26.0, ('appr' + n, .10, k, .50), G)]
    D['pa'] = sorted(E, key=lambda e: e[0])
def _pa(w, t, t0, dull):
    """whose time has come goes into its platform's queue, piece by piece, if one of the platform's loudspeakers is within 160 m"""
    D = S['data']
    if 'pa' not in D: _pa_plan()
    S['pad'] = dull
    if not 0.0 < t - t0 < 1.5: return
    for at, L, G in D['pa']:
        if at > t: break
        if at <= t0 or _pa_near(G, 1)[0][0] > 160.0: continue
        Q = S.setdefault('paq', []); u = max([S['now'] + .05] + [q[3] + 1.2 for q in Q if q[2] == G])
        if u > S['now'] + 25.0: continue
        L = L + ('coach8' if getattr(sys.modules.get('trains_old_r1'), 'NOW', {}).get('old') else 'coach10', 0.0)
        for i in range(0, len(L), 2): e = u + D['pal'][L[i]]; Q.append((u, L[i], G, e)); u = e + L[i + 1]
        Q.sort(key=lambda q: q[0])
def _pa_near(G, n):
    """the n nearest loudspeakers of a platform: (metres to his ear, place)"""
    a = S['lead']; return sorted((math.dist(q, (a[0], a[1], a[2] + 70.0)) / 100.0, q) for q in S['data']['spk'].get(G, ()))[:n] or [(1e9, None)]
def _pa_level(v):
    """(dB(A) at his ear, top of what is left of the high part in Hz): a horn is loud and clear three metres off and loses 6 dB with every doubling; the air, the fences and the trains take the high part first.  What comes back from the whole station hardly gets weaker, so far off one hears mostly that"""
    a = S['lead']; d = math.dist(v['p'], (a[0], a[1], a[2] + 70.0)) / 100.0; k = S.get('pad', 0.0)
    L, f = (72.0 - 20.0 * math.log10(max(d, 3.0) / 3.0), 9500.0 * 2.0 ** (-d / 42.0)) if v['k'] else (57.0 - 12.0 * math.log10(max(d, 25.0) / 25.0), 20000.0)
    if k < -5.0: f = min(f, max(450.0, 700.0 * 2.0 ** ((k + 18.0) / 6.0)))
    return L + k, f if f < 5200.0 else 0.0
def _pa_play(w):
    """every picture: a piece that is due starts at the three nearest loudspeakers, at each one later by the way its sound has to go (that makes the doubled sound between two of them), and the station's echo under it; loudness, dullness and direction follow him while it speaks"""
    A = S.setdefault('pav', [])
    while S['paq'] and S['paq'][0][0] <= S['now']:
        u, name, G, e = S['paq'].pop(0); N = _pa_near(G, 3)
        if N[0][0] > 160.0: continue
        A += [dict(t=u + d / 343.0, n='pa_' + name, p=q, k=1, c=None, f=0.0, o=-1.0) for d, q in N if d < N[0][0] + 45.0] + [dict(t=u + N[0][0] / 343.0 + .02, n='pw_' + name, p=N[0][1], k=0, c=None, f=0.0, o=-1.0)]
    for v in A:
        if v['c'] is None and v['t'] <= S['now']:
            L, f = _pa_level(v); v['e'] = S['now'] + S['len'].get(v['n'], 1.0) + .1
            if L < FULL - 6.0 or not R1.S['on'] or v['n'] not in LEV: v['e'] = 0.0; v['c'] = False; continue
            v['o'] = _vol(v['n'], L); v['c'] = _start(w, v['n'], v['o'], 1.0, _side(v['p'][0], v['p'][1]) if v['k'] else None, False); S['n'] += 1; _pa_dull(v, f)
    S['pav'] = [v for v in A if v['c'] is None or v['e'] > S['now'] and v['c']]
def _pa_dull(v, f):
    if not S['lpf'] or not v['c'] or abs(f - v['f']) < .10 * max(f, v['f'], 1.0): return
    v['f'] = f
    try: v['c'].set_low_pass_filter_enabled(f > 0.0); v['c'].set_low_pass_filter_frequency(f or 20000.0)
    except Exception as e: S['lpf'] = False; unreal.log_warning('sound_r2: no duller sound: %r' % e)
def _pa_follow():
    """ten times a second: he walks while it speaks"""
    for v in S.get('pav', ()):
        if not v['c']: continue
        L, f = _pa_level(v); x = _vol(v['n'], L) if L > FULL - 8.0 else .0001
        if abs(x - v['o']) > .03 * v['o']: v['o'] = x; v['c'].set_volume_multiplier(x)
        _pa_dull(v, f)
        if v['k'] and PAN and S['dir'] and S['moved']: v['c'].set_world_location(_place(_side(v['p'][0], v['p'][1])), False, True)
def _water(W, dull):
    a = S['lead']; E = {}
    for x, y, z, k, L in S['wat']:
        d2 = ((x - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2) / 1e4
        if d2 < 6400.0: e = 10.0 ** (L / 10.0) / max(d2, 1.0); q = E.setdefault(k, [0.0, 0.0, 0.0]); q[0] += e; q[1] += e * x; q[2] += e * y
    for k, (e, x, y) in E.items(): L = 10.0 * math.log10(e); _add(W, ('water', k), ('brook', 'fall')[k], L, 1.0, x / e, y / e, dull)
def _rooms(w, W, hour):
    """fires, shops, petrol stations: only what is round him"""
    a = S['lead']; P = S['data']['p']; x, y = a[0], a[1]
    for i, f in enumerate(P['fires']):
        d = math.dist(f[:3], a) / 100.0
        if d < 14.0:
            L = 10.0 * math.log10(10.0 ** ((43.0 - 20.0 * math.log10(max(d, 1.0) / 1.5)) / 10.0) + 10.0 ** 3.1); _add(W, ('fire', i), 'fire', L, .97 + .05 * i, f[0], f[1])
            n = S['next'].get(i)
            if n is None or S['now'] > n: S['next'][i] = S['now'] + random.expovariate(1 / 8.0) + 1.5; n is not None and _single(w, 'crack%d' % random.randint(1, 3), L + random.uniform(5.0, 15.0), 1.0, f[0], f[1], .22)
    if S['now'] > S['shopt']:
        S['shopt'] = S['now'] + .5; S['shop'] = next((q for q in P['shops'].values() if q['box'][0] < x < q['box'][2] and q['box'][1] < y < q['box'][3] and -60.0 < a[2] - q['floor'] < 420.0 and _inside(q['foot'], x, y)), None)
    q = S['shop']
    if q:
        e = 10.0 ** 4.65 if q['units'] > 3 else 1.0          # the whole room: about the same in a small shop and a large one
        for hx, hy, n in q['hum']: e += n * 10.0 ** 4.4 / max(((hx - x) ** 2 + (hy - y) ** 2) / 1e4, 1.0)
        _add(W, 'shop', 'fridge', 10.0 * math.log10(e), 1.0, None, None)
        if q['till'] and 7.0 <= hour < 22.0:
            n = S['next'].get('till')
            if n is None: S['next']['till'] = S['now'] + random.uniform(6.0, 25.0)
            elif S['now'] > n:
                c = S['next'].get('pips', 0)
                if c <= 0: c = random.choice((1, 2, 2, 3, 5)); T = [k for k in q['till'] if math.hypot(k[0] - x, k[1] - y) > 500.0] or q['till']; S['next']['at'] = random.choice(T); S['next']['tone'] = random.uniform(.80, 1.0)
                k = S['next']['at']; _single(w, 'pip', 62.0 - 20.0 * math.log10(max(math.hypot(k[0] - x, k[1] - y) / 100.0, 3.0)), S['next']['tone'], k[0], k[1], 0.0); S['next']['pips'] = c - 1; S['next']['till'] = S['now'] + (random.uniform(.9, 3.2) if c > 1 else random.uniform(20.0, 70.0))
    for i, (cx, cy, hx, hy, z, n) in enumerate(P['canopies']):
        dx, dy = max(0.0, abs(x - cx) - hx), max(0.0, abs(y - cy) - hy)
        if dx < 900.0 and dy < 900.0 and -100.0 < a[2] - z < 500.0 and not q: _add(W, ('canopy', i), 'canopy', (40.0 if hour < 7.0 or hour > 17.5 else 37.0) - 1.1 * math.hypot(dx, dy) / 100.0, 1.0, cx, cy)


# ---------------------------------------------------------------- the tick
def forget():
    """a new game (or none): everything of the last one is let go; what was read from the files stays"""
    n = _new(); n['data'], n['len'], n['hour'], n['bus'], n['todo'] = S.get('data'), S.get('len'), S.get('hour'), S.get('bus', []), S.get('todo', []); S.clear(); S.update(n); R1.forget()
def tick(w, p, dt, wet=0.0, under=False, hour=14.0, speed=None, pressed=False):
    """the same call as sound_r1's.  While he sits in a bus the motor and tyres of the car keep still: the bus has its own"""
    try: own = sits()
    except Exception: own = None
    bus = own in ('bus', 'outside'); R1.tick(w, p, dt, wet, under or own == 'bus', hour, None if bus else speed, pressed); S['on'] = R1.S['on']; own is None and S['lead'] and _base(w, dt, wet, under, hour, None if bus else speed)
    if S['dead']: return
    try: own == 'car' and _engine(w, dt); _tick(w, p, dt, wet, under, hour, own)
    except Exception as e:
        S['fail'] += 1; unreal.log_warning('sound_r2, fault %d: %r' % (S['fail'], e))
        if S['fail'] >= 4: S['dead'] = True; quiet(); unreal.log_warning('sound_r2 is silent from now on; the sounds of sound_r1 go on')
def _engine(w, dt):
    """the car he drives (drive_r1 of 28 December knows its gears): the motor follows the turns of the engine and the foot, not only the speed; a kerb or a knock is heard"""
    c = _mod('drive_r1').get('car'); C = (R1.S.get('c') or {}).get('T4_motor')
    if not c or 'gear' not in c or C is None: return
    r = c['revs']; C.set_pitch_multiplier(max(.4, min(2.0, .40 + .27 * r))); x = (.045 + .014 * r + .055 * c['thr'] * (.45 if c['cut'] > 0.0 else 1.0)) * R1.LOUD if R1.S['on'] else 0.0; m = S.get('mot', 0.0); m += (x - m) * min(1.0, dt * 9.0); S['mot'] = m; R1.S['v']['T4_motor'] = m; C.set_volume_multiplier(max(.0001, m))
    b = c.get('bang', 0.0); was = S.get('bng', 0.0); S['bng'] = b
    if b > was + .6: _single(w, 'rattle%d' % random.randint(1, 3), 58.0 + 4.0 * min(4.0, b), .48, None, None, .10)
def _yaw(p):
    try: return p.get_control_rotation().yaw
    except Exception: return p.get_actor_rotation().yaw
def _tick(w, p, dt, wet, under, hour, own):
    if S['w'] != w.get_path_name():
        if S['w'] is not None: forget()
        S['w'] = w.get_path_name(); S['now'] = 0.0
        if S['data'] is None: _data()
        S['load'] = sorted(LEV)
    S['now'] += dt; S['t'] += dt; a = p.get_actor_location(); y = _yaw(p); l = S['lead']; S['moved'] = l is None or abs(l[0] - a.x) + abs(l[1] - a.y) + abs(l[2] - a.z) > 25.0 or abs(y - S['yaw']) > .8
    if S['moved']: S['lead'] = (a.x, a.y, a.z); S['yaw'] = y
    if S['v']: _follow(dt)
    if S.get('paq') or S.get('pav'): S.setdefault('paq', []); _pa_play(w)
    if S['t'] < STEP: return
    step = S['t']; S['t'] = 0.0
    if S['one']: S['one'] = [q for q in S['one'] if q[0] > S['now']]
    if S['load']: _asset(S['load'].pop())          # one after the other, not all in one picture
    if not R1.S['on'] or getattr(sys.modules.get('arrive_r1'), 'S', {}).get('t') is not None: S['clk'] = None; S['ask'] = 0.0; _voices(w, []); return          # switched off, or the picture is still black
    S['wet'] = wet; W = []; t = _clock(w, step); t0 = S['was']; S['was'] = t; t0 = t if t is None or t0 is None or not 0.0 <= t - t0 < 1.5 else t0
    share = _closed(w, p, a, under) if own is None else 0.0; dull = {'car': -13.0, 'bus': -14.0, 'train': -18.0}.get(own, _shut(share) if under and own is None else 0.0)
    mine = None; ridden = None
    if t is not None:
        h = int(t // 3600); u = t - 3600.0 * h; u0 = t0 - 3600.0 * h
        if S['hour'] != h: _hour(h)
        if S['todo']: _unpack()
        if S['now'] > S['look']:          # who is near, twice a second
            S['look'] = S['now'] + .5; x, y = a.x / 25.0, a.y / 25.0; N = []
            for b in S['bus']:
                i = int(u) - b['t0']
                if 0 <= i < b['n']: d = abs(b['X'][i] - x) + abs(b['Y'][i] - y); b['d'] = d; d < 900.0 and N.append(b)
            S['near'] = N; day = t % 86400.0; S['trn'] = [q for q in S['data']['trn'] if q['t0'] + 1 < day < q['t0'] + q['n'] - 2]
            G = S['data']['wat']; i, j = int(a.x // 5000), int(a.y // 5000); S['wat'] = [q for g in range(i - 2, i + 3) for k in range(j - 2, j + 3) for q in G.get((g, k), ())]
        if own in ('bus', 'outside') and S['near']:
            mine = min(S['near'], key=lambda b: math.dist(_at(b, u)[:2], (a.x, a.y))); mine = mine if math.dist(_at(mine, u)[:2], (a.x, a.y)) < 1600.0 else None
        elif own == 'train' and S['trn']:
            D = lambda q: min(math.dist(_at(q, t, X)[:2], (a.x, a.y)) for X in q['W']); ridden = min(S['trn'], key=D); ridden = ridden if D(ridden) < 12000.0 else None
        _buses(w, W, u, u0, dull, mine if own == 'bus' else None)
        if S['trn']: _trains(w, W, t % 86400.0, t0 % 86400.0, dull, ridden)
        _pa(w, t % 86400.0, t0 % 86400.0, dull)
        if own == 'train': _in_train(w, W, ridden, t % 86400.0, t0 % 86400.0)
    elif own == 'train': _in_train(w, W, None, 0.0, 0.0)
    if own == 'bus': _in_bus(w, W, mine, u if t is not None else 0.0, u0 if t is not None else 0.0, step); r = _mod('ride_r1').get('bell'); r and not S['bell'] and _single(w, 'bell', 66.0, 1.0, None, None, 0.0); S['bell'] = bool(r)
    else: S['bell'] = False
    _cars(W, dull)
    if own is None or own == 'outside': _rooms(w, W, hour)
    if S['wat']: _water(W, dull)
    if S.get('pav'): S['pad'] = dull; _pa_follow()
    _voices(w, W)
def status(): return 'sound_r2: %s, %d voices: %s' % ('silent after faults' if S['dead'] else 'on' if R1.S['on'] else 'off', len(S['v']) + len(S['one']), ', '.join('%s %.3f' % (v['n'], v['v']) for v in S['v'].values()))
