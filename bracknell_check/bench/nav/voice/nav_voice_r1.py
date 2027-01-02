"""The sat-nav speaks (jobs 34 and 37): plays the recorded pieces that nav_r3 asks for, one after the other, while he sits in the car.     Claude, 31 December 2026, for Project Bracknell.   Python 3.11, standard library only.
It stands beside sound_r2.py and is called by it at every picture; two lines there:
    import nav_voice_r1 as NV                                                    under  import sound_r1 as R1
    NV.tick(sys.modules[__name__], w, own, dt)                                   in _tick, before  if S['t'] < STEP: return
    once in the editor, not while playing:  import nav_voice_r1; nav_voice_r1.prepare()      the 1,366 pieces of voice C become T5_nvC_0000 ..., in the folder of sound_r2's (some minutes)
Beside it: voice_C.json and voice_C.zip (job 34).  A (a woman's voice) and B (a man's) are there to choose:  put voice_A.json and voice_A.zip here, then  nav_voice_r1.prepare('A'); nav_voice_r1.voice('A')      voice('C') goes back,
voice(None) makes it silent.  The choice is kept in nav_voice.json.
nav_r3 decides what is said and when; it asks for nothing new before the last sentence can be over.  Who gets out, or presses N, hears no more of it.  As loud as the announcements in the buses, so that one hears it over the motor."""
import json, os, sys
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)); KEEP = os.path.join(HERE, 'nav_voice.json')
LOUD = 75.0          # dB(A) at his ear, on sound_r2's scale: the announcements in the buses have the same
FILE = -22.3         # dB(A) under full scale: how loud the pieces are in the files (measured on 200 of voice C; all three have -19 LUFS)
GAP = .07            # s between two pieces
MANY = 12            # pieces that may wait at most: more is never one sentence
S = globals().get('S') or {}
def _new(): return dict(due=[], on=[], load=[], route=None, now=0.0, fail=0, dead=False, said=0, missed=0)
if not S: S.update(_new())
V = {}          # the voice that is chosen: {name, pieces {text: [file, seconds, sounds]}}
def _choice():
    try: return json.load(open(KEEP, encoding='utf-8')).get('voice', 'C')
    except Exception: return 'C'
def _load(name=0):
    if name != 0 or 'name' not in V:
        n = _choice() if name == 0 else name; f = os.path.join(HERE, 'voice_%s.json' % n); V.clear(); V.update(name=n, pieces=json.load(open(f, encoding='utf-8'))['pieces'] if n and os.path.isfile(f) else {})
    return V
def _asset(p): return 'nv%s_%s' % (V['name'], V['pieces'][p][0][:4])
def voice(name='C'):
    """'C', 'A', 'B', or None for silence; kept for the next time"""
    if name is not None and not os.path.isfile(os.path.join(HERE, 'voice_%s.json' % name)): raise ValueError('nav_voice_r1: voice_%s.json is not here' % name)
    json.dump({'voice': name}, open(KEEP, 'w', encoding='utf-8')); _load(name); S.update(due=[], load=[], route=None); print('nav_voice_r1: voice %s, %d pieces' % (name, len(V['pieces']))); return name
def prepare(name=None, again=False):
    """brings the pieces of one voice in, once, in the editor (what is there stays); may be stopped and called again"""
    import zipfile, sound_r1 as R1
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('nav_voice_r1: stop Play first')
    v = name or _choice() or 'C'; P = json.load(open(os.path.join(HERE, 'voice_%s.json' % v), encoding='utf-8'))['pieces']; AT = unreal.AssetToolsHelpers.get_asset_tools(); E = unreal.EditorAssetLibrary; Z = zipfile.ZipFile(os.path.join(HERE, 'voice_%s.zip' % v)); tmp = os.path.join(HERE, 'voice_%s_files' % v); os.makedirs(tmp, exist_ok=True); n = 0; bad = []; todo = []
    for f in sorted({q[0] for q in P.values()}):
        a = 'T5_nv%s_%s' % (v, f[:4]); path = R1.DEST + '/' + a
        if E.does_asset_exist(path) and not again: continue
        wav = os.path.join(tmp, a + '.wav'); s = wav if os.path.exists(wav) else os.path.join(tmp, a + '.flac')          # who has changed them into WAV beforehand puts them there under these names
        if s != wav: open(s, 'wb').write(Z.read(f))
        todo.append((a, s))
    for i in range(0, len(todo), 100):          # a hundred at a time: so that something is kept if the editor stops
        L = []
        for a, s in todo[i:i + 100]:
            t = unreal.AssetImportTask()
            for k, x in dict(filename=s, destination_path=R1.DEST, destination_name=a, automated=True, save=True, replace_existing=bool(again), factory=unreal.SoundFactory()).items(): t.set_editor_property(k, x)
            L.append(t)
        AT.import_asset_tasks(L)
        for a, s in todo[i:i + 100]:
            if E.does_asset_exist(R1.DEST + '/' + a): n += 1
            else: bad.append(a)
        if bad and not n: break          # it doesn't take these files at all
    print('nav_voice_r1: voice %s, %d new of %d pieces, %s' % (v, n, len(P), 'not imported: %s ...' % bad[:3] if bad else 'all there')); return not bad


# ---------------------------------------------------------------- in the game
def speak(pieces):
    """nav_r3 calls this with the pieces of one sentence"""
    P = _load()['pieces']; t = max([S['now']] + [q[1] for q in S['on']] + [u + P[p][1] for u, p in S['due'][-1:]]) if P else 0.0
    if len(S['due']) > MANY: S['due'] = []; t = S['now']
    for p in pieces:
        if p not in P: S['missed'] += 1; continue          # a name that nobody has recorded: the sentence goes on without it
        S['due'].append((t, p)); t += P[p][1] + GAP
def quiet():
    for c, _ in S['on']:
        try: c.fade_out(.15, 0.0)
        except Exception:
            try: c.stop()
            except Exception: pass
    S['on'] = []; S['due'] = []
def _ahead():
    """a new way: what will be said on it is fetched beforehand, one piece a picture"""
    N = sys.modules.get('nav_r3'); r = N.G.get('route') if N else None
    if r is S['route'] or r is None and S['route'] is None: return
    S['route'] = r; S['load'] = []
    if r is None: return
    VO = sys.modules.get('voice_r2'); want = [q[1] for q in getattr(VO, 'DISTANCES', ())]
    for t in r['turns']: want += VO.phrase(t)
    P = V['pieces']; seen = set(); S['load'] = [_asset(p) for p in reversed(want) if p in P and not (p in seen or seen.add(p))]
def _tick(R, w, own, dt):
    now = R.S['now']
    if now < S['now']: S.update(due=[], on=[], route=None)          # a new game: its clock begins again
    S['now'] = now; N = sys.modules.get('nav_r3')
    if N is not None and N.speak is None: _load(); N.speak = speak
    if S['on']: S['on'] = [q for q in S['on'] if q[1] > now]
    if own != 'car' or not R.R1.S['on']:
        if S['on'] or S['due']: quiet()
        return
    _load(); _ahead()
    if S['due'] and S['due'][0][0] <= now:
        _, p = S['due'].pop(0); q = V['pieces'][p]; n = _asset(p)
        if R._asset(n) is not None:
            c = R._start(w, n, min(1.0, 10.0 ** ((R.level(LOUD) - FILE) / 20.0)), 1.0, None, False)
            if c: S['on'].append((c, now + q[1])); S['said'] += 1
    elif S['load']: R._asset(S['load'].pop())
def tick(R, w, own, dt):
    """R: the sound script that calls; own: 'car' while he sits in one (sound_r2.sits)"""
    if R.S['now'] < S['now']: S.update(fail=0, dead=False)          # a new game: another try
    if S['dead']: return
    try: _tick(R, w, own, dt)
    except Exception as e:
        S['fail'] += 1; unreal.log_warning('nav_voice_r1, fault %d: %r' % (S['fail'], e))
        if S['fail'] >= 3: quiet(); S['dead'] = True; unreal.log_warning('nav_voice_r1 is silent from now on; the sat-nav goes on guiding')
def forget(): S.clear(); S.update(_new())
def status(): return 'nav_voice_r1: %s' % ('silent after faults' if S['dead'] else 'voice %s, %d pieces said, %d waiting, %d not recorded' % (V.get('name'), S['said'], len(S['due']), S['missed']))
