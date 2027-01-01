"""The trains of about 2008 to 2015 as a second choice: Bracknell and Martins Heron = two four-coach units in white with red doors (8 coaches), Crowthorne = the three-coach diesel unit in dark blue.  Same timetable, same clock, same platforms as today's trains.     Claude (helper trains_old), 27 December 2026, for Project Bracknell.
Every function from make() to probe() is the railway helper's live_trains_r1.py, unchanged; ours is the last part ("the older trains").   NOT RUN IN UNREAL: rehearsed on the stand-in only (scripts/test_old.py).

In the hidden editor, nothing playing, nothing unsaved (files: see NOTES.md):
    import trains_old_r1 as OLD
    OLD.bring()                 # meshes, pictures, materials, the two hidden insides (through ride_inside_import_r1; only what is missing)
    OLD.DRY_RUN = False; OLD.make_all('06-23')      # the SAME hours as today's trains: LS_Trains_... in /Game/Bracknell_v3/Trains/Old_458 and Old_165
    OLD.put_all()               # two players in the open map that do nothing until they are asked; then save the map.   OLD.take_out() undoes it
In the running game:
    OLD.toggle(w)               # today's trains <-> the older ones, at the same minute of the day.   w = the game's world
    OLD.after_clock(w, hour)    # last line of walk_r7.clock(): the older trains follow the T key as well
    OLD.patch_ride(R1, RR)      # once after the import of ride_r1 and ride_r2: one can get on the older trains too"""
import unreal, os, json, zlib, array, itertools, math, time

DRY_RUN = True                                   # True: list what would be made and change nothing
ATTACH = True                                    # parts follow the coach through an Attach track (False is not supported for trains: doors and wheels need it)
START = '08:00'
PLAY_RATE = 1.0
FPS = 30
DEST = '/Game/Bracknell_v3/Trains/Live_20261225'
MAP = '/Game/Maps/Bracknell_v4_0_Landscape2m'
FOLDER = 'Town v4/Live trains'
STANDING = ('Train (looking only)', 'T4 standing train', 'Bracknell Station Train', 'Tesco Martins Heron Train')          # labels of actors (or of their parts, see _show_standing) that hold a standing train: hidden while the live ones run
PLAYER = 'Live trains player'
SET = 'town13'                                   # the town set that brings the train's parts (for the record: they are found by name)
MESHES = '/Game/Bracknell_v3'                    # the train's parts (SM_Train701_...) are looked up by name anywhere under this folder
PROJECT = os.path.abspath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
DATA = os.path.join(PROJECT, 'Data', 'Incoming', 'Claude_2026-12-24', 'trains_live', 'live')
WHO = 'live_trains_r1'
TICKS = 24000
CUBE = '/Engine/BasicShapes/Cube'
EAL = unreal.EditorAssetLibrary
S = dict(hook=None, who=None, player=None, actor=None, ok={}, meta=None, mesh=None, of=None, start=START)


def say(s): unreal.log('%s: %s' % (WHO, s)); print(s)
def warn(s): unreal.log_warning('%s: %s' % (WHO, s)); print('WARNING ' + s)


def unsaved():
    LS = unreal.EditorLoadingAndSavingUtils
    return [str(p.get_name()) for p in list(LS.get_dirty_map_packages()) + list(LS.get_dirty_content_packages())]


def stop_if_unsaved():
    d = unsaved()
    if d:
        ours = [p for p in d if p.startswith(DEST + '/')]; rest = [p for p in d if p not in ours]
        raise RuntimeError('%s: stopped, nothing was done.%s%s' % (WHO, '\nThese have unsaved changes; save or discard them first:\n  ' + '\n  '.join(rest[:20]) if rest else '', '\nLeft half-made by an earlier run; delete them in the Content Browser, do not save them:\n  ' + '\n  '.join(ours[:20]) if ours else ''))


def meta():
    if S['meta'] is None:
        p = os.path.join(DATA, 'live_trains.json')
        if not os.path.isfile(p): raise RuntimeError('%s: the data is not there: %s' % (WHO, p))
        with open(p, 'r', encoding='utf-8') as f: S['meta'] = json.load(f)
    return S['meta']


def ints(hour):
    """all numbers of one hour: the file holds differences, summed up here"""
    m = meta()['hours'][hour]
    with open(os.path.join(DATA, m['file']), 'rb') as f: raw = zlib.decompress(f.read())
    a = array.array('i'); a.frombytes(raw)
    if a.itemsize != 4 or len(a) != m['ints']: raise RuntimeError('%s: %s does not hold the %d numbers its list names' % (WHO, m['file'], m['ints']))
    return a


def arr(a, ref):
    o, n = ref; return list(itertools.accumulate(a[o:o + n]))


def hours_of(spec):
    """'08-09' -> ['08', '09'];  '8'; '06-23'; 'all'"""
    H = sorted(meta()['hours'])
    if spec in (None, 'all'): return H
    if isinstance(spec, (list, tuple)): want = ['%02d' % int(h) for h in spec]
    elif '-' in str(spec): a, b = str(spec).split('-'); want = ['%02d' % h for h in range(int(a), int(b) + 1)]
    else: want = ['%02d' % int(spec)]
    return [h for h in want if h in H]


def meshes():
    """name -> asset path of every train part found under MESHES or DEST"""
    if S['mesh'] is None:
        S['mesh'] = {}
        for root in (MESHES, DEST):
            for p in EAL.list_assets(root, recursive=True, include_folder=False):
                n = str(p).split('.')[-1]
                if n.startswith('SM_Train'): S['mesh'].setdefault(n, str(p).split('.')[0])
    return S['mesh']


def find(name): return meshes().get(name)


# ---------------------------------------------------------------- Unreal's own turning (for check() and for ATTACH = False)
def axes(roll, pitch, yaw):
    r, p, y = math.radians(roll), math.radians(pitch), math.radians(yaw); sr, cr, sp, cp, sy, cy = math.sin(r), math.cos(r), math.sin(p), math.cos(p), math.sin(y), math.cos(y)
    return (cp * cy, cp * sy, sp), (sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp), (-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp)


def place(loc, rot, local):
    X, Y, Z = axes(*rot); return tuple(loc[i] + local[0] * X[i] + local[1] * Y[i] + local[2] * Z[i] for i in range(3))


def at_time(span, a, cs):
    """a span's pose at cs hundredths of a second after the hour: (x, y, z) cm, (roll, pitch, yaw), speed in km/h"""
    t = arr(a, span['t']); V = [arr(a, span[k]) for k in ('x', 'y', 'z', 'roll', 'pitch', 'yaw')]
    i = max(1, min(len(t) - 1, next((k for k, v in enumerate(t) if v >= cs), len(t) - 1))); w = (cs - t[i - 1]) / float(max(1, t[i] - t[i - 1])); w = min(1.0, max(0.0, w))
    v = [V[k][i - 1] + (V[k][i] - V[k][i - 1]) * w for k in range(6)]; d = math.sqrt(sum((V[k][i] - V[k][i - 1]) ** 2 for k in range(3))) / 10.0 / (max(1, t[i] - t[i - 1]) / 100.0)
    return (v[0] / 10.0, v[1] / 10.0, v[2] / 10.0), (v[3] / 1000.0, v[4] / 1000.0, v[5] / 1000.0), d * 0.036


# ---------------------------------------------------------------- making the sequences
def _new_sequence(name):
    path = DEST + '/' + name
    if EAL.does_asset_exist(path): raise RuntimeError('%s: %s is already there; new assets only (delete it in the Content Browser to make it again)' % (WHO, path))
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, DEST, unreal.LevelSequence, unreal.LevelSequenceFactoryNew())
    if seq is None: raise RuntimeError('%s: could not make %s' % (WHO, path))
    seq.set_display_rate(unreal.FrameRate(FPS, 1)); return seq, path


def _spawnable(seq, mesh_path, label, block=False, unseen=False, shadow=True):
    b = seq.add_spawnable_from_class(unreal.StaticMeshActor)          # (the newer call of LevelSequenceEditorSubsystem only works on a sequence that is open in the Sequencer window: it gave an empty binding, tried on 25 December)
    b.set_display_name(label); tpl = b.get_object_template()
    if tpl is None: raise RuntimeError('%s: a spawnable gave no template to set its mesh on (see probe())' % WHO)
    c = tpl.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(unreal.load_asset(mesh_path))
    c.set_collision_profile_name('BlockAll' if block else 'NoCollision'); c.set_editor_property('cast_shadow', bool(shadow)); c.set_simulate_physics(False)
    if unseen: tpl.set_actor_hidden_in_game(True)
    return b


def _tick(cs): return unreal.FrameNumber(int(cs) * (TICKS // 100))


def _spawn_keys(b, spans, end):
    """the part exists only inside its spans [(from, to)] in hundredths of a second"""
    tr = b.find_tracks_by_type(unreal.MovieSceneSpawnTrack); tr = tr[0] if tr else b.add_track(unreal.MovieSceneSpawnTrack); secs = tr.get_sections(); sec = secs[0] if secs else tr.add_section()
    sec.set_range(0, end); ch = sec.get_all_channels()[0]; ch.set_default(False); n = 0; U = unreal.MovieSceneTimeUnit.TICK_RESOLUTION
    for a, z in spans:
        ch.add_key(_tick(a), True, 0.0, U); n += 1
        if z < 360000: ch.add_key(_tick(z), False, 0.0, U); n += 1
    if not spans or spans[0][0] > 0: ch.add_key(_tick(0), False, 0.0, U); n += 1
    return n


def _transform(b, end):
    tr = b.add_track(unreal.MovieScene3DTransformTrack); sec = tr.add_section(); sec.set_range(0, end); return sec.get_all_channels()


def _keys(ch, t, v, scale):
    U = unreal.MovieSceneTimeUnit.TICK_RESOLUTION; L = unreal.MovieSceneKeyInterpolation.LINEAR; q = TICKS // 100
    for a, b in zip(t, v): ch.add_key(unreal.FrameNumber(a * q), b * scale, 0.0, U, L)
    return len(t)


def _attach(seq, child, body, end):
    tr = child.add_track(unreal.MovieScene3DAttachTrack); sec = tr.add_section(); sec.set_range(0, end); sec.set_constraint_binding_id(seq.get_binding_id(body))
    for k in ('attachment_location_rule', 'attachment_rotation_rule', 'attachment_scale_rule'): sec.set_editor_property(k, unreal.AttachmentRule.KEEP_RELATIVE)


def _hour(hour, M, found, lists):
    """one sequence: every coach that is on the map in this hour"""
    m = M['hours'][hour]; a = ints(hour); name = 'LS_Trains_H%s' % hour; seq, path = _new_sequence(name); end = 3600 * FPS; seq.set_playback_start(0); seq.set_playback_end(end); nk = 0; nb = 0
    with unreal.ScopedSlowTask(len(m['vehicles']), '%s: %s' % (WHO, name)) as task:
        task.make_dialog(True)
        for e in m['vehicles']:
            if task.should_cancel(): raise RuntimeError('%s: stopped by hand in %s; delete the unsaved sequence' % (WHO, name))
            task.enter_progress_frame(1); v = M['vehicles'][e['vehicle']]; K = M['kinds'][v['kind']]; label = 'Train %s coach %d' % (v['train'], v['coach'])
            spans = [(s['t0'], s['t1']) for s in e['spans']]; body_mesh = find(K['mesh'])
            body = _spawnable(seq, body_mesh or CUBE, label, block=True, shadow=True); nb += 1; nk += _spawn_keys(body, spans, end); ch = _transform(body, end)
            if not body_mesh:                                # stand-in: a plain box of the coach's size (the cube's middle sits on the rails, so half of it is below them)
                for k, val in zip((6, 7, 8), (K['length'] - 0.5, K['width'], K['height'])): ch[k].set_default(val)
            for s in e['spans']:
                t = arr(a, s['t'])
                for k, key, sc in ((0, 'x', 0.1), (1, 'y', 0.1), (2, 'z', 0.1), (3, 'roll', 0.001), (4, 'pitch', 0.001), (5, 'yaw', 0.001)): nk += _keys(ch[k], t, arr(a, s[key]), sc)
            if not body_mesh:
                lists['missing'].add(K['mesh']); continue
            for q in K['parts']:
                p = find(q['mesh'])
                if not p: lists['missing'].add(q['mesh']); continue
                kid = _spawnable(seq, p, '%s %s' % (label, q['role']), shadow=(q['role'] != 'lamps')); nb += 1; nk += _spawn_keys(kid, spans, end); _attach(seq, kid, body, end); c2 = _transform(kid, end)
                for k, val in zip((0, 1, 2, 5), (q['x'], q['y'], q['z'], q['yaw'])): c2[k].set_default(val)
                if q['role'] == 'wheel':
                    for s in e['spans']: nk += _keys(c2[4], arr(a, s['ts']), arr(a, s['spin']), 0.01 * q['spin'])
                elif 'slide' in q:
                    for s in e['spans']:
                        if 'td' not in s: continue
                        td = arr(a, s['td']); out = arr(a, s['dout']); sl = arr(a, s['dslide'])
                        nk += _keys(c2[0], td, [q['x'] + q['slide'][0] * f / 1000.0 + q['out'][0] * g / 1000.0 for f, g in zip(sl, out)], 1.0)
                        nk += _keys(c2[1], td, [q['y'] + q['slide'][1] * f / 1000.0 + q['out'][1] * g / 1000.0 for f, g in zip(sl, out)], 1.0)
    EAL.save_asset(path, only_if_is_dirty=False); lists['made'].append((name, nb, nk)); return seq, path


def make(hours='08-09'):
    """One sequence per hour (LS_Trains_Hhh) and LS_Trains_Day, which plays them one after the other.  Make the same hours as the buses so that both keep the same clock."""
    M = meta(); H = hours_of(hours); S['mesh'] = None; found = meshes(); lists = dict(made=[], missing=set()); t0 = time.time()
    if not H: raise RuntimeError('%s: no such hours in the data: %r (there are %s)' % (WHO, hours, ', '.join(sorted(M['hours']))))
    need = set()
    for h in H:
        for e in M['hours'][h]['vehicles']: K = M['kinds'][M['vehicles'][e['vehicle']]['kind']]; need.add(K['mesh']); need.update(q['mesh'] for q in K['parts'])
    miss = sorted(n for n in need if not find(n))
    say('%s  hours %s: %d trains (%d coaches), most trains at once %d, %d key times on coaches (x6 channels, and x4 wheelsets)' % (M['day'], ', '.join(H), sum(M['hours'][h]['trains'] for h in H), sum(M['hours'][h]['coaches'] for h in H), max(M['hours'][h]['most_at_once'] for h in H), sum(M['hours'][h]['transform_key_times'] for h in H)))
    say('train parts found in the project: %d of %d%s' % (len(need) - len(miss), len(need), '' if not miss else '; NOT found (a coach without its body is shown as a plain box, other parts are left out): ' + ', '.join(miss)))
    exist = [n for n in ['LS_Trains_H%s' % h for h in H] + ['LS_Trains_Day'] if EAL.does_asset_exist(DEST + '/' + n)]
    if exist: say('already there (new assets only; delete them first to make them again): ' + ', '.join(exist))
    if DRY_RUN:
        d = unsaved(); say('DRY_RUN: nothing made.' + (' A real run would stop now: unsaved changes in %s' % d[:10] if d else '') + (' A real run would stop: sequences already there.' if exist else '')); return
    stop_if_unsaved()
    if exist: raise RuntimeError('%s: stopped, nothing was done: already there: %s' % (WHO, ', '.join(exist)))
    if not EAL.does_directory_exist(DEST): EAL.make_directory(DEST)
    made = []
    for h in H: made.append((h,) + _hour(h, M, found, lists))
    day, path = _new_sequence('LS_Trains_Day'); n = len(made); day.set_playback_start(0); day.set_playback_end(n * 3600 * FPS); tr = day.add_track(unreal.MovieSceneSubTrack)
    for i, (h, seq, p) in enumerate(made):
        sec = tr.add_section(); sec.set_sequence(seq); sec.set_range(i * 3600 * FPS, (i + 1) * 3600 * FPS); sec.set_row_index(i % 2)
    EAL.save_asset(path, only_if_is_dirty=False)
    info = dict(hours=[m[0] for m in made], made=lists['made'], missing=sorted(lists['missing']), attach=ATTACH, when=time.strftime('%Y-%m-%d %H:%M'))
    with open(os.path.join(DATA, 'made_in_unreal.json'), 'w') as f: json.dump(info, f, indent=1)
    for name, nb, nk in lists['made']: say('  %s: %d spawnables, %d keys' % (name, nb, nk))
    say('made %d hour sequences and LS_Trains_Day in %s, %.0f s.  Left unsaved: %s' % (n, DEST, time.time() - t0, unsaved()[:8] or 'nothing'))


# ---------------------------------------------------------------- playing them
def _made_hours():
    p = os.path.join(DATA, 'made_in_unreal.json')
    if not os.path.isfile(p): return []
    with open(p) as f: return json.load(f)['hours']


def _start_seconds(start):
    H = _made_hours(); hh, mm = [int(x) for x in str(start).split(':')[:2]]
    if not H: raise RuntimeError('%s: make() has not been run yet' % WHO)
    if '%02d' % hh not in H: warn('%s is not in the hours made (%s): starting at %s:00' % (start, ', '.join(H), H[0])); return 0.0
    return (H.index('%02d' % hh) * 3600 + mm * 60) * 1.0


def _settings(start):
    s = unreal.MovieSceneSequencePlaybackSettings(); lc = unreal.MovieSceneSequenceLoopCount(); lc.set_editor_property('value', -1)
    s.set_editor_property('auto_play', True); s.set_editor_property('loop_count', lc); s.set_editor_property('play_rate', float(PLAY_RATE)); s.set_editor_property('start_time', float(_start_seconds(start))); return s


def _play_tick(dt):
    """only used when Unreal did not take auto play on the actor from Python: starts the sequence in each Play session"""
    try:
        w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
        if not w:
            S['who'] = None; S['player'] = None; S['actor'] = None; return
        if S['who'] == w.get_name(): return
        S['who'] = w.get_name(); seq = unreal.load_asset(DEST + '/LS_Trains_Day')
        if seq is None: warn('LS_Trains_Day is not there: run make() first'); return
        S['player'], S['actor'] = unreal.LevelSequencePlayer.create_level_sequence_player(w, seq, _settings(S['start']))
        try: S['player'].play()
        except Exception as e: warn('the player did not take play(): %r (auto play is set as well)' % (e,))
        unreal.log('%s: trains are running from %s' % (WHO, S['start']))
    except Exception as e:
        unreal.log_warning('%s: stopped: %r' % (WHO, e)); _unhook()


def _unhook():
    if S['hook'] is not None: unreal.unregister_slate_post_tick_callback(S['hook']); S['hook'] = None


def _actors(label):
    return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == label]


def _show_standing(show):
    """the standing trains of the hand-made stations are hidden while the live ones run: whole actors with one of the labels in STANDING, and, inside other actors,
    the mesh parts whose name holds the word 'Train' but not 'Trains' (the station sets keep their train as a part of their own)"""
    n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        lab = a.get_actor_label(); whole = lab in STANDING
        try: comps = list(a.get_components_by_class(unreal.PrimitiveComponent))
        except Exception: comps = []
        hit = comps if whole else [c for c in comps if ('Train' in c.get_name() and 'Trains' not in c.get_name() and 'Live' not in lab)]
        if not hit and not whole: continue
        n += 1
        if whole:
            for what, f in (('in game', lambda: a.set_actor_hidden_in_game(not show)), ('in the editor', lambda: a.set_is_temporarily_hidden_in_editor(not show))):
                try: f()
                except Exception as e: warn('%s: could not %s %s: %s' % (lab, 'show' if show else 'hide', what, str(e)[:100]))
        for c in hit:
            try: c.set_visibility(bool(show), True); c.set_hidden_in_game(not show, True)
            except Exception as e: warn('%s: a part could not be %s: %s' % (lab, 'shown' if show else 'hidden', str(e)[:100]))
    return n


def _open_map(): return str(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()).split('.')[0]


def on(start=None, any_map=False):
    """Switches the live trains on in the open map (meant for MAP): hides the standing trains and puts ONE LevelSequenceActor ('Live trains player', not spatially loaded,
    Outliner folder FOLDER) that plays LS_Trains_Day by itself at Play, looping, from `start`.  The map is changed but NOT saved: saving is yours to do."""
    start = start or START; sec = _start_seconds(start); m = _open_map(); S['start'] = start
    if m != MAP and not any_map: raise RuntimeError('%s: the open map is %s, not %s (on(any_map=True) to use it all the same)' % (WHO, m, MAP))
    if DRY_RUN: say('DRY_RUN: would hide %d actor(s) called %r and put one LevelSequenceActor into %s (LS_Trains_Day, auto play, looping, from %s = %.0f s)' % (sum(1 for a_ in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a_.get_actor_label() in STANDING), STANDING, m, start, sec)); return
    seq = unreal.load_asset(DEST + '/LS_Trains_Day')
    if seq is None: raise RuntimeError('%s: LS_Trains_Day is not there: run make() first' % WHO)
    n = _show_standing(False); ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in _actors(PLAYER): ea.destroy_actor(a)
    a = ea.spawn_actor_from_class(unreal.LevelSequenceActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); a.set_actor_label(PLAYER); a.set_folder_path(FOLDER); a.set_editor_property('is_spatially_loaded', False); a.set_sequence(seq)
    want = _settings(start); ok = False
    for way in (lambda: a.set_editor_property('playback_settings', want), lambda: [a.get_editor_property('playback_settings').set_editor_property(k, want.get_editor_property(k)) for k in ('auto_play', 'loop_count', 'play_rate', 'start_time')]):
        try:
            way(); got = a.get_editor_property('playback_settings')
            if got.get_editor_property('auto_play') and abs(got.get_editor_property('start_time') - sec) < 0.5: ok = True; break
        except Exception as e: S['why'] = str(e)[:140]
    if ok: _unhook(); how = 'auto play, looping, from %s: set on the actor' % start
    else:
        if S['hook'] is None: S['hook'] = unreal.register_slate_post_tick_callback(_play_tick)
        ea.destroy_actor(a); how = 'Unreal did not take the play settings on an actor from Python (%s), so no actor was put: instead this session starts the trains at every Play (until the editor is closed or off())' % S.get('why', 'the values did not stick')
    say('live trains on: %d actor(s) with a standing train hidden; %s.  The map has unsaved changes now.' % (n, how)); return ok


def off():
    """Shows the standing trains again and takes the live trains' player out."""
    _unhook()
    if DRY_RUN: print('DRY_RUN: would show the standing trains and remove the player'); return
    n = _show_standing(True); ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); k = 0
    for a in _actors(PLAYER): ea.destroy_actor(a); k += 1
    say('live trains off: %d actor(s) with a standing train shown, %d player actor(s) removed' % (n, k))


def put(level=None, start=None):
    """As asked for in the brief: put(start='08:00') is on(start).  A level name is not needed any more: the trains go into the open joined map."""
    return on(start)


# ---------------------------------------------------------------- checks
def check(at='08:00:10', trace=True):
    """Counts which coaches are where at a time of the day, from the data; with a level open it also measures from each wheel straight down to whatever is there (the rail)."""
    M = meta(); hh, mm = [int(x) for x in str(at).split(':')[:2]]; ss = int(str(at).split(':')[2]) if str(at).count(':') > 1 else 0; h = '%02d' % hh
    if h not in M['hours']: say('no train is in view in hour %s' % h); return []
    a = ints(h); cs = (mm * 60 + ss) * 100; out = []; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world() if trace else None; worst = 0.0; nt = 0
    for e in M['hours'][h]['vehicles']:
        for s in e['spans']:
            if not (s['t0'] <= cs <= s['t1']): continue
            v = M['vehicles'][e['vehicle']]; K = M['kinds'][v['kind']]; loc, rot, kmh = at_time(s, a, cs); gaps = []
            if w is not None:
                for q in K['parts']:
                    if q['role'] != 'wheel': continue
                    for ly in (-K['half_gauge'] * 100.0, K['half_gauge'] * 100.0):
                        p = place(loc, rot, (q['x'], ly, 0.0)); hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(p[0], p[1], p[2] + 60.0), unreal.Vector(p[0], p[1], p[2] - 300.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
                        if hit: gaps.append(round(hit.to_tuple()[5].z - p[2], 1)); nt += 1; worst = max(worst, abs(gaps[-1]))
            out.append(dict(vehicle=e['vehicle'], train=v['train'], coach=v['coach'], kind=v['kind'], x=round(loc[0], 1), y=round(loc[1], 1), z=round(loc[2], 1), yaw=round(rot[2], 1), mph=round(kmh / 1.609344, 1), rail_minus_wheel_cm=gaps))
    T_ = sorted({o['train'] for o in out})
    say('%s %s: %d trains in view (%s), %d coaches' % (M['day'], at, len(T_), ', '.join(T_), len(out)))
    for o in out:
        if o['coach'] in (1, 10) or o['rail_minus_wheel_cm']: say('  %s coach %2d at X %9.1f Y %9.1f Z %7.1f cm, yaw %6.1f, %5.1f mph%s' % (o['train'], o['coach'], o['x'], o['y'], o['z'], o['yaw'], o['mph'], '  rail - wheel (cm): %s' % o['rail_minus_wheel_cm'] if o['rail_minus_wheel_cm'] else ''))
    if nt: say('wheels measured against the open level: %d, largest gap %.1f cm (the rails must have collision to be hit; ground that is not loaded gives no number)' % (nt, worst))
    for hname in ([h] if EAL.does_asset_exist(DEST + '/LS_Trains_H%s' % h) else []):
        seq = unreal.load_asset(DEST + '/LS_Trains_H%s' % hname); say('LS_Trains_H%s in the project: %d spawnables' % (hname, len(seq.get_spawnables())))
    return out


def ride(at='08:00', eye=(820.0, 45.0, 250.0)):
    """The view from the front window: makes LS_Trains_Ride_hhmm (new asset) with a camera that carries the keys of the leading coach of the first train in view at or after `at`,
    `eye` cm ahead of the coach's middle, to the right of it and above the rails (the driver sits on the left; the default looks through the middle of the screen).  Open it in Sequencer and press play, or put it in a Play session by hand."""
    M = meta(); hh, mm = [int(x) for x in str(at).split(':')[:2]]; h = '%02d' % hh; cs = mm * 6000
    if h not in M['hours']: say('no train in hour %s' % h); return None
    a = ints(h); best = None
    for e in M['hours'][h]['vehicles']:
        v = M['vehicles'][e['vehicle']]
        if v['coach'] != 1: continue
        for s in e['spans']:
            if s['t1'] > cs and (best is None or s['t0'] < best[1]['t0']): best = (v, s)
    if best is None: say('no train comes after %s in hour %s' % (at, h)); return None
    v, s = best; name = 'LS_Trains_Ride_%s%02d' % (h, mm); t = arr(a, s['t']); V = [arr(a, s[k]) for k in ('x', 'y', 'z', 'roll', 'pitch', 'yaw')]
    say('ride: train %s, in view from %02d:%02d:%02d for %d s, %d keys' % (v['train'], hh, s['t0'] // 6000, s['t0'] // 100 % 60, (s['t1'] - s['t0']) // 100, len(t)))
    if DRY_RUN: say('DRY_RUN: would make %s/%s' % (DEST, name)); return None
    stop_if_unsaved()
    if not EAL.does_directory_exist(DEST): EAL.make_directory(DEST)
    seq, path = _new_sequence(name); end = (s['t1'] - s['t0']) * FPS // 100 + 1; seq.set_playback_start(0); seq.set_playback_end(end)
    b = seq.add_spawnable_from_class(unreal.CameraActor)          # (only this call: the LevelSequenceEditorSubsystem one gives an empty binding unless the sequence is open in the Sequencer window)
    b.set_display_name('Cab camera %s' % v['train']); ch = _transform(b, end); t0 = t[0]; P = [place((V[0][i] / 10.0, V[1][i] / 10.0, V[2][i] / 10.0), (V[3][i] / 1000.0, V[4][i] / 1000.0, V[5][i] / 1000.0), eye) for i in range(len(t))]
    for k in range(3): _keys(ch[k], [q - t0 for q in t], [p[k] for p in P], 1.0)
    for k in (3, 4, 5): _keys(ch[k], [q - t0 for q in t], V[k], 0.001)
    try:
        ct = seq.add_track(unreal.MovieSceneCameraCutTrack); sec = ct.add_section(); sec.set_range(0, end); sec.set_camera_binding_id(seq.get_binding_id(b))
    except Exception as e: warn('no camera cut track (%s): pilot the camera by hand in Sequencer' % str(e)[:100])
    EAL.save_asset(path, only_if_is_dirty=False); say('made %s (the hour sequence LS_Trains_H%s shows the train itself: play both, or add this one to it as a sub-sequence)' % (path, h)); return path


def probe():
    """Tries, on one small new sequence (LS_Probe_<time>), every Sequencer call this script needs, and says which work.  Run it once before make()."""
    res = []; name = 'LS_Probe_%s' % time.strftime('%H%M%S')
    if DRY_RUN: say('DRY_RUN: probe() would make %s/%s (one box, 2 keys)' % (DEST, name)); return
    stop_if_unsaved()
    if not EAL.does_directory_exist(DEST): EAL.make_directory(DEST)
    def step(what, f):
        try: v = f(); res.append((what, 'ok')); return v
        except Exception as e: res.append((what, 'FAILED: %s' % str(e)[:160])); return None
    seq, path = _new_sequence(name); seq.set_playback_start(0); seq.set_playback_end(10 * FPS)
    body = step('spawnable with a mesh, movable, no collision (LevelSequenceEditorSubsystem.add_spawnable_from_class, get_object_template)', lambda: _spawnable(seq, CUBE, 'probe body'))
    if body is not None:
        step('spawn track keys (MovieSceneSpawnTrack, bool channel)', lambda: _spawn_keys(body, [(100, 900)], 10 * FPS))
        ch = step('transform track with 9 or more channels', lambda: _transform(body, 10 * FPS))
        if ch: step('linear keys on the tick resolution (add_key with TICK_RESOLUTION, LINEAR)', lambda: _keys(ch[0], [0, 1000], [0, 10000], 0.1)); res.append(('transform channels', '%d: %s' % (len(ch), type(ch[0]).__name__)))
        kid = step('second spawnable', lambda: _spawnable(seq, CUBE, 'probe part', block=True, unseen=True))
        if kid is not None: step('attach track to the body (MovieScene3DAttachTrack, set_constraint_binding_id, get_binding_id)', lambda: _attach(seq, kid, body, 10 * FPS))
    step('sub-sequence track (MovieSceneSubTrack, set_sequence)', lambda: seq.add_track(unreal.MovieSceneSubTrack))
    step('play settings (auto_play, loop_count -1, start_time)', lambda: _settings_probe())
    EAL.save_asset(path, only_if_is_dirty=False)
    for what, r in res: say('  %-110s %s' % (what, r))
    bad = [w for w, r in res if r.startswith('FAILED')]; say('probe: %s.  %s can be deleted.' % ('all calls work' if not bad else '%d calls failed: if only the attach track failed, set ATTACH = False' % len(bad), path)); return res


def _settings_probe():
    s = unreal.MovieSceneSequencePlaybackSettings(); lc = unreal.MovieSceneSequenceLoopCount(); lc.set_editor_property('value', -1); s.set_editor_property('auto_play', True); s.set_editor_property('loop_count', lc); s.set_editor_property('start_time', 60.0); return s


# ================================================================ the older trains
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # Data/Incoming/Claude_2026-12-24
LINES = {'458': dict(data='trains_old_458', dest='/Game/Bracknell_v3/Trains/Old_458', player='Live trains player 2010', today='Live trains player'),
         '165': dict(data='trains_old_165', dest='/Game/Bracknell_v3/Trains/Old_165', player='Live trains player Crowthorne 2010', today='Live trains player Crowthorne')}
SETS = ('train458', 'train165b'); NOW = dict(old=False)
def line(k):
    """points everything above at one of the two lines"""
    global DEST, DATA, PLAYER, WHO, STANDING, FOLDER
    L = LINES[k]; DEST, DATA, PLAYER, WHO, STANDING, FOLDER = L['dest'], os.path.join(BASE, L['data'], 'live'), L['player'], 'trains_old_' + k, (), 'Town v4/Live trains'; S.update(meta=None, mesh=None, hook=None, who=None, player=None, actor=None); return L
def bring(again=False):
    import ride_inside_import_r1 as R; R.run(list(SETS), again) if again else R.run(list(SETS))
def make_all(hours='06-23'):
    """both lines, one after the other; what is there already is left alone"""
    for k in LINES:
        line(k)
        if EAL.does_asset_exist(DEST + '/LS_Trains_Day'): say('%s is there already' % DEST); continue
        make(hours)
def put_all():
    """one player for each line, not playing by itself, its trains are not there until toggle()"""
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n = 0
    for k in LINES:
        line(k); seq = unreal.load_asset(DEST + '/LS_Trains_Day')
        if seq is None: raise RuntimeError('trains_old: %s/LS_Trains_Day is not there: run make_all() first' % DEST)
        for a in _actors(PLAYER): ea.destroy_actor(a)
        a = ea.spawn_actor_from_class(unreal.LevelSequenceActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0)); a.set_actor_label(PLAYER); a.set_folder_path(FOLDER); a.set_editor_property('is_spatially_loaded', False); a.set_sequence(seq); lc = unreal.MovieSceneSequenceLoopCount(); lc.set_editor_property('value', -1); q = a.get_editor_property('playback_settings')
        for key, v in (('auto_play', False), ('loop_count', lc)):          # on the settings themselves: the actor's own property is read-only.  A new actor does not play by itself anyway
            try: q.set_editor_property(key, v)
            except Exception as e: warn('%s stays as it was: %s' % (key, str(e)[:90]))
        if a.get_editor_property('playback_settings').get_editor_property('auto_play'): ea.destroy_actor(a); raise RuntimeError('trains_old: the player would start by itself; nothing was put')
        n += 1
    say('trains_old: %d players put in, asleep.  The map has unsaved changes now.' % n); return n
def take_out():
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n = 0
    for k in LINES:
        for a in _actors(LINES[k]['player']): ea.destroy_actor(a); n += 1
    say('trains_old: %d players taken out; save the map' % n)


# ---------------------------------------------------------------- in the running game
def _players(w): return {a.get_actor_label(): (a.get_sequence_player() if hasattr(a, 'get_sequence_player') else a.get_editor_property('sequence_player')) for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.LevelSequenceActor)}
def _hours(folder):
    f = os.path.join(BASE, folder, 'live', 'made_in_unreal.json'); return json.load(open(f))['hours'] if os.path.isfile(f) else []
def _jump(P, H, hour):
    h = '%02d' % int(hour)
    if h not in H or P is None: return False
    q = unreal.MovieSceneSequencePlaybackParams(); q.set_editor_property('time', H.index(h) * 3600.0 + (hour % 1.0) * 3600.0); q.set_editor_property('position_type', unreal.MovieScenePositionType.TIME); q.set_editor_property('update_method', unreal.UpdatePositionMethod.JUMP); P.set_playback_position(q); P.play(); return True
def _seconds(P):
    t = P.get_current_time(); f = t.get_editor_property('time').get_editor_property('frame_number').get_editor_property('value'); r = t.get_editor_property('rate'); return f * float(r.get_editor_property('denominator')) / float(r.get_editor_property('numerator'))
def use(w, old=True):
    """changes both lines over; the trains that come are where the others were.  Both sets must have been made for the same hours"""
    A = _players(w); n = 0
    for k, L in LINES.items():
        a, b = A.get(L['today']), A.get(L['player'])
        if b is None: continue
        src, dst = (a, b) if old else (b, a); s_ = _seconds(src) if src else None
        if src: src.stop()          # its trains leave with it (they are spawnables)
        if dst is None: continue
        if s_ is not None: q = unreal.MovieSceneSequencePlaybackParams(); q.set_editor_property('time', s_); q.set_editor_property('position_type', unreal.MovieScenePositionType.TIME); q.set_editor_property('update_method', unreal.UpdatePositionMethod.JUMP); dst.set_playback_position(q)
        dst.play(); n += 1
    NOW['old'] = bool(old); return n
def toggle(w):
    n = use(w, not NOW['old']); return ('trains of about 2010' if NOW['old'] else 'trains of today') if n else 'the older trains are not in this map'
def after_clock(w, hour):
    """walk_r7.clock() has just put today's trains to an hour: if the older ones are chosen, they get that hour and today's are stopped again"""
    if not NOW['old']: return
    A = _players(w)
    for k, L in LINES.items():
        if L['player'] in A and _jump(A[L['player']], _hours(L['data']), hour) and A.get(L['today']): A[L['today']].stop()
MID = {'SM_Train458_M': dict(set='train458', lamps=[(x, 0, 326) for x in (-780, -470, -160, 160, 470, 780)], hide=('ri_', 'rl_', 'ro_')), 'SM_Train165B_M': dict(set='train165b', lamps=[(x, 0, 316) for x in (-920, -560, -190, 190, 560, 920)], hide=('ri_', 'rl_', 'ro_'))}
SEAT = {'SM_Train458_M': ((-194, -106, 240, 'window seat on the left'), (-194, 106, 240, 'window seat on the right'), (26, 62, 240, 'seat on the aisle, looking back')), 'SM_Train165B_M': ((-190, -106, 238, 'window seat on the left'), (-190, 106, 238, 'window seat on the right'))}
def patch_ride(R1, RR=None):
    """the middle coaches of the older trains count as trains one can get on, with their own seats and insides"""
    if getattr(R1, '_old_trains', False): return
    bodies0, seats0 = R1.bodies, R1._seats
    def bodies(w, train=False):
        L = list(bodies0(w, train))
        if train:
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
                c = a.static_mesh_component; m = c.get_editor_property('static_mesh') if c else None; n = m.get_name() if m else ''
                if n in MID: L.append((a, n))
        return L
    R1.bodies = bodies; R1._seats = lambda: SEAT.get(R1.S['mesh']) or seats0(); R1._old_trains = True
    if RR is not None: RR.KINDS.update(MID)
