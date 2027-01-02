"""What one hears in the bus: the number and where it goes, the next stop, the end of the line (job 35).     Claude, 31 December 2026, for Project Bracknell.   Python 3.11, standard library only.
It stands beside sound_r2.py and is called by it at every picture; two lines there (see RESULTS.md):
    import bus_voice_r1 as BV                                                    under  import sound_r1 as R1
    BV.tick(sys.modules[__name__], w, own, dt)                                   in _tick, before  if S['t'] < STEP: return
    once in the editor, not while playing:  import bus_voice_r1; bus_voice_r1.prepare()      the 353 pieces become T5_bv_0000 ..., in the folder of sound_r2's
What is said when stands in bus_voice.json: it was worked out beforehand from the recorded day that moves the buses (make_bus_voice.py), for each bus by its own number.  So here nothing is decided:
the bus he sits in is looked up by the number on it (ride_r2._number), and when the second of a sentence comes, its pieces are played one after the other.  Who gets on in the middle of a sentence doesn't hear
the rest of it; who gets off hears it fade away within a third of a second.  Behind the bus (the view from outside), on foot and with the sounds switched off (N) nothing is heard.
It comes from three loudspeakers in the ceiling of the deck he is on, the nearest one loudest, a little dull as such loudspeakers are, together as loud as the voice in the old trains."""
import bisect, json, math, os, sys
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, 'bus_voice.json'); ZIP = os.path.join(HERE, 'voice_bus.zip')
LOUD = 75.0          # dB(A) at his ear, all loudspeakers together: sound_r2 gives the announcements in the old 458s 68 + 7
DULL = 5200.0        # Hz: what lies above is taken away
FADE = .3            # s
LATE = 1.5           # s: a sentence that much too late isn't begun any more
S = globals().get('S') or {}
def _new(): return dict(bus=None, number='', plan=(), i=0, t=0.0, due=[], on=[], load=[], look=0.0, fail=0, dead=False, said=0, seen=0.0)
if not S: S.update(_new())
D = {}
def _load():
    if not D: D.update(json.load(open(FILE, encoding='utf-8')))
    return D
def prepare(again=False):
    """brings the pieces in, once, in the editor (what is there stays)"""
    import zipfile, sound_r1 as R1
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('bus_voice_r1: stop Play first')
    AT = unreal.AssetToolsHelpers.get_asset_tools(); E = unreal.EditorAssetLibrary; Z = zipfile.ZipFile(ZIP); tmp = os.path.join(HERE, 'voice_bus_files'); os.makedirs(tmp, exist_ok=True); n = 0; bad = []
    for i in range(len(_load()['pieces'])):
        a = 'T5_bv_%04d' % i; path = R1.DEST + '/' + a
        if E.does_asset_exist(path) and not again: continue
        wav = os.path.join(tmp, a + '.wav'); f = wav if os.path.exists(wav) else os.path.join(tmp, a + '.flac')          # who has changed them into WAV beforehand puts them there under these names
        if f != wav: open(f, 'wb').write(Z.read('%04d.flac' % i))
        t = unreal.AssetImportTask()
        for k, v in dict(filename=f, destination_path=R1.DEST, destination_name=a, automated=True, save=True, replace_existing=bool(again), factory=unreal.SoundFactory()).items(): t.set_editor_property(k, v)
        AT.import_asset_tasks([t])
        if E.does_asset_exist(path): n += 1
        else: bad.append(a)
    print('bus_voice_r1: %d new of %d pieces, %s' % (n, len(D['pieces']), 'not imported: %s ...' % bad[:3] if bad else 'all there')); return not bad


# ---------------------------------------------------------------- in the game
def quiet():
    """whatever is being said fades away; what was still to come is not said"""
    for c, _, _ in S['on']:
        try: c.fade_out(FADE, 0.0)
        except Exception:
            try: c.stop()
            except Exception: pass
    S['on'] = []; S['due'] = []
def _there(bus):
    """is it still there?  When its journey is over, or T has sent the buses to another time, Unreal takes it away, and ride_r1 holds on to it for up to two seconds more"""
    try: return bool(unreal.SystemLibrary.is_valid(bus))
    except Exception: return False
def _aboard(bus, t):
    n = ''
    try: n = sys.modules['ride_r2']._number(bus)
    except Exception: pass
    S.update(bus=bus, number=n, plan=_load()['buses'].get(n, ()), t=t); S['i'] = bisect.bisect_left(S['plan'], [t]); S['load'] = [i for e in S['plan'][S['i']:S['i'] + 2] for i in e[1:]]
def _speakers(R):
    """the loudspeakers of his deck: [(share of the loudness, x, y in the world)]"""
    b = S['bus']; o = b.get_actor_location(); y = math.radians(b.get_actor_rotation().yaw); c, s = math.cos(y), math.sin(y); a = R.S['lead']; dx, dy = a[0] - o.x, a[1] - o.y; at = (dx * c + dy * s, dy * c - dx * s, a[2] - o.z); K = D['speakers']; q = K.get(R._mod('ride_r1').get('kind')) or K['south']; L = q[1] if len(q) > 1 and at[2] > 270.0 else q[0]
    W = [1.0 / max(60.0, math.dist(p, at)) for p in L]; e = sum(W); return [(w / e, o.x + p[0] * c - p[1] * s, o.y + p[0] * s + p[1] * c) for w, p in zip(W, L)]
def _play(R, w, i):
    name = 'bv_%04d' % i
    if R._asset(name) is None: return
    v = min(1.0, 10.0 ** ((R.level(LOUD) - D['la']) / 20.0)); end = R.S['now'] + D['pieces'][i][1] + .1
    for k, (share, x, y) in enumerate(_speakers(R)):
        c = R._start(w, name, max(.0001, v * share), 1.0, R._side(x, y), False)
        if not c: continue
        S['on'].append((c, end, k)); S['said'] += 1
        if R.S['lpf']:
            try: c.set_low_pass_filter_enabled(True); c.set_low_pass_filter_frequency(DULL)
            except Exception: R.S['lpf'] = False
def _turn(R):
    """he looks about while it speaks: ten times a second the loudspeakers go to their side again"""
    if not (R.PAN and R.S['dir'] and R.S['moved']): return
    P = _speakers(R)
    for c, _, k in S['on']: c.set_world_location(R._place(R._side(P[k][1], P[k][2])), False, True)
def _tick(R, w, own, dt):
    now = R.S['now']
    if S['on'] and any(q[1] <= now for q in S['on']): S['on'] = [q for q in S['on'] if q[1] > now]
    bus = R._mod('ride_r1').get('bus') if own == 'bus' and R.R1.S['on'] else None; t = R.S['was']
    if bus is None or t is None or not _there(bus):
        if S['bus'] is not None: quiet(); S['bus'] = None
        return
    t += R.S['t']
    if bus is not S['bus'] or not -.5 < t - S['t'] < 1.5: quiet(); _aboard(bus, t)          # another bus, another game, or the clock has jumped
    S['t'] = t; E = S['plan']
    while S['i'] < len(E) and E[S['i']][0] <= t:
        e = E[S['i']]; S['i'] += 1
        if t - e[0] < LATE and not S['due']:
            u = now
            for i in e[1:]: S['due'].append((u, i)); u += D['pieces'][i][1] + D['gap']
            S['load'] = [i for i in E[S['i']][1:]] if S['i'] < len(E) else []
    while S['due'] and S['due'][0][0] <= now: _play(R, w, S['due'].pop(0)[1])
    if S['load'] and not S['due']: R._asset('bv_%04d' % S['load'].pop())          # the next sentence is fetched beforehand, one piece a picture
    if S['on'] and now >= S['look']: S['look'] = now + .1; _turn(R)
def tick(R, w, own, dt):
    """R: the sound script that calls; own: 'bus' while he sits in one (sound_r2.sits)"""
    if R.S['now'] < S['seen']: S.update(fail=0, dead=False)          # a new game: another try
    S['seen'] = R.S['now']
    if S['dead'] or own != 'bus' and S['bus'] is None: return
    try: _tick(R, w, own, dt)
    except Exception as e:
        S['fail'] += 1; unreal.log_warning('bus_voice_r1, fault %d: %r' % (S['fail'], e))
        if S['fail'] >= 3: quiet(); S['dead'] = True; unreal.log_warning('bus_voice_r1 is silent from now on; everything else goes on')
def forget():
    """a new game"""
    S.clear(); S.update(_new())
try: _load()          # 4 ms, while the game loads its scripts and not when he gets on
except Exception: pass
def status(): return 'bus_voice_r1: %s' % ('silent after faults' if S['dead'] else 'bus %s, %d sentences to come' % (S['number'] or '?', len(S['plan']) - S['i']) if S['bus'] is not None else 'not in a bus')
