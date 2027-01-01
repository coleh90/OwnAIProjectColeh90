"""(c3: every line kept on the carriageway as it is after 27 December, doors at the poles; same timetable as c1 and c2) Live buses: Monday 14 December 2026 replayed on our own streets of the town (E 485000-490000, N 165000-172000) AND Crowthorne (E 482000-487000, N 163000-165000, with Buckler's Park E 484000-485000, N 165000-166000), as Level Sequences.   Claude, 26 December 2026, c1.
c1 = r2 with new data (crow_moving helper): the 194 and the X94 drive on through Crowthorne without a break and go out at its outer edge, the 125, 125A and 125B are new; heights under and on bridges mended.  Only the data, the default folders and the names r2 -> c1 differ; actors and labels are the same.
New assets only, all in /Game/Bracknell_v3/Town_v4_3/Buses_day_c3/.  make() and probe() touch no map and stop if anything is unsaved; on() / off() change the open map (one actor, one hidden flag) and leave the saving to you.

In Unreal's Output Log (Python), after the data folder is on the PC (see DATA below):
    import live_buses_c3 as LB
    LB.probe()                      # first time: tries the Sequencer calls this script needs on one tiny sequence and says which work
    LB.make(hours='08-09')          # DRY_RUN = True: only lists.  Set LB.DRY_RUN = False, then again: one sequence per hour + LS_Buses_Day
    LB.on(start='08:00')            # in the open joined map: hides 'T4 standing buses', puts one LevelSequenceActor (auto play, looping, from 08:00). Not saved by this script
    LB.off()                        # the standing buses back, the player out
    LB.check('08:15')               # what stands or drives where at that time; with a level open: how far each wheel is from the ground there
What a bus is made of: body (rear-axle origin, +X forward), glass, two axles that turn, the lit display words of the trip, and an unseen box that blocks the player.
Each is a spawnable of its hour's sequence; the parts hang on the body by an Attach track (ATTACH = False: every part gets its own keys instead)."""
import unreal, os, json, zlib, array, itertools, math, time

DRY_RUN = True                                   # True: list what would be made and change nothing
ATTACH = True                                    # parts follow the body through an Attach track (False: own world keys for every part, about five times the keys)
START = '08:00'                                  # where a Play session starts in the day
PLAY_RATE = 1.0                                  # 1.0 = real speed
FPS = 30                                         # display rate of the sequences; keys sit on the tick resolution (24000 a second), not on frames
DEST = '/Game/Bracknell_v3/Town_v4_3/Buses_day_c3'
MAP = '/Game/Maps/Bracknell_v4_3_Landscape2m'   # the joined map the buses are meant for
FOLDER = 'Town v4/Live buses'                    # Outliner folder of the player actor
STANDING = 'T4 standing buses'                   # the actor with the standing buses: hidden while the live ones run
PLAYER = 'Live buses player'
SET = 'town13'                                   # the town set whose tiles.json says where each bus part is in Unreal
MESHES = '/Game/Bracknell_v3'                    # the bus parts are looked up by name anywhere under this folder
PROJECT = os.path.abspath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
DATA = os.path.join(PROJECT, 'Data', 'Incoming', 'Claude_2026-12-24', 'buses_live_c3', 'live')
WHO = 'live_buses_c3'
TICKS = 24000
# names of the parts, as agreed with the bus helper; {kind} {scheme} {slug} are filled in.  A part that is not found is left out and named in the list.
PART = dict(number='SM_Bus_{kind}_id_{fleet}', body='SM_Bus_{kind}__{scheme}', glass='SM_Bus_{kind}_glass', axle_front='SM_Bus_{kind}_axle_front', axle_rear='SM_Bus_{kind}_axle_rear', text='SM_Bus_{kind}_text_{slug}')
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
        p = os.path.join(DATA, 'live_buses.json')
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
    """name -> asset path of every bus part: where the town importer says it is (b.t.mesh_of with set SET), else by name anywhere under MESHES or DEST"""
    if S['mesh'] is None:
        S['mesh'] = {}; S['of'] = None
        for root in (MESHES, DEST):
            for p in EAL.list_assets(root, recursive=True, include_folder=False):
                n = str(p).split('.')[-1]
                if n.startswith('SM_Bus_'): S['mesh'].setdefault(n, str(p).split('.')[0])
        try:
            import bracknell_r10 as b
            b.t.use(SET); S['of'] = b.t.mesh_of
        except Exception as e: say('the town importer is not on the path (%s): bus parts are looked up by name only' % str(e)[:80])
    return S['mesh']


def find(name):
    M_ = meshes()
    if S['of'] is not None:
        try:
            p = S['of'](name)
            if p and EAL.does_asset_exist(p): return p
        except Exception: pass
    return M_.get(name)


def part_name(what, kind, scheme='', slug='', fleet=''): return PART[what].format(kind=kind, scheme=scheme, slug=slug, fleet=fleet)


def text_slugs(t):
    """the names a display-words part may have: route_Destination, as the bus helper writes them"""
    return [t['slug']]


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
    """one sequence: every bus that is in view in this hour"""
    m = M['hours'][hour]; a = ints(hour); name = 'LS_Buses_H%s' % hour; seq, path = _new_sequence(name); end = 3600 * FPS; seq.set_playback_start(0); seq.set_playback_end(end); nk = 0; nb = 0
    with unreal.ScopedSlowTask(len(m['vehicles']), '%s: %s' % (WHO, name)) as task:
        task.make_dialog(True)
        for e in m['vehicles']:
            if task.should_cancel(): raise RuntimeError('%s: stopped by hand in %s; delete the unsaved sequence' % (WHO, name))
            task.enter_progress_frame(1); v = M['vehicles'][e['vehicle']]; K = M['kinds'][v['kind']]; label = 'Bus %s %s' % (e['vehicle'], v['kind'])
            spans = [(s['t0'], s['t1']) for s in e['spans']]; body_mesh = find(part_name('body', v['kind'], v['scheme']))
            body = _spawnable(seq, body_mesh or CUBE, label, block=False, shadow=True); nb += 1; nk += _spawn_keys(body, spans, end); ch = _transform(body, end)
            if not body_mesh:                                # stand-in: a plain box of the bus's size, so that the motion can be judged before the models are in
                for k, val in zip((6, 7, 8), (K['length'], K['width'], K['height'])): ch[k].set_default(val)
            for s in e['spans']:
                t = arr(a, s['t'])
                for k, key, sc in ((0, 'x', 0.1), (1, 'y', 0.1), (2, 'z', 0.1), (3, 'roll', 0.001), (4, 'pitch', 0.001), (5, 'yaw', 0.001)): nk += _keys(ch[k], t, arr(a, s[key]), sc)
            if not body_mesh:
                lists['missing'].add(part_name('body', v['kind'], v['scheme'])); continue
            kids = []                                        # (binding, spans)
            g = find(part_name('glass', v['kind']))
            if g: kids.append((_spawnable(seq, g, label + ' glass', shadow=False), spans, None))
            else: lists['missing'].add(part_name('glass', v['kind']))
            if v.get('number'):
                g = find(v['number'])
                if g: kids.append((_spawnable(seq, g, label + ' number', shadow=False), spans, None))
                else: lists['missing'].add(v['number'])
            for which, x in (('axle_front', K['wheelbase'] * 100.0), ('axle_rear', 0.0)):
                p = find(part_name(which, v['kind']))
                if p: kids.append((_spawnable(seq, p, label + ' ' + which), spans, (x, 0.0, K.get('axle_height', K['wheel_radius']) * 100.0)))
                else: lists['missing'].add(part_name(which, v['kind']))
            box = _spawnable(seq, CUBE, label + ' box', block=True, unseen=True, shadow=False); kids.append((box, spans, 'box'))
            tx = {}
            for s in e['spans']:
                for t0, t1, k in s['texts']: tx.setdefault(k, []).append((t0, t1))
            for k, sp in sorted(tx.items()):
                t = M['texts'][k]; p = next((find(part_name('text', v['kind'], slug=sl)) for sl in text_slugs(t) if find(part_name('text', v['kind'], slug=sl))), None)
                if p: kids.append((_spawnable(seq, p, label + ' words ' + t['slug'], shadow=False), sp, None))
                else: lists['missing'].add(part_name('text', v['kind'], slug=t['slug']))
            for kid, sp, how in kids:
                nb += 1; nk += _spawn_keys(kid, sp, end)
                if ATTACH: _attach(seq, kid, body, end)
                if how is None and ATTACH: continue
                c2 = _transform(kid, end)
                if how == 'box':
                    for k, val in zip((6, 7, 8), (K['length'], K['width'], K['height'] - 0.35)): c2[k].set_default(val)
                    rel = ((K['wheelbase'] + K['front_overhang'] - K['rear_overhang']) * 50.0, 0.0, (K['height'] + 0.35) * 50.0)
                else: rel = how or (0.0, 0.0, 0.0)
                if ATTACH:
                    for k in range(3): c2[k].set_default(rel[k])
                    if how not in (None, 'box'):
                        for s in e['spans']: nk += _keys(c2[4], arr(a, s['ts']), arr(a, s['spin']), 0.01)
                else:                                        # own world keys: the body's keys, moved to where the part sits on the body
                    for s in e['spans']:
                        t = arr(a, s['t']); V = [arr(a, s[key]) for key in ('x', 'y', 'z', 'roll', 'pitch', 'yaw')]; P = [place((V[0][i] / 10.0, V[1][i] / 10.0, V[2][i] / 10.0), (V[3][i] / 1000.0, V[4][i] / 1000.0, V[5][i] / 1000.0), rel) for i in range(len(t))]
                        for k in range(3): nk += _keys(c2[k], t, [q[k] for q in P], 1.0)
                        if how in (None, 'box'):
                            for k in (3, 4, 5): nk += _keys(c2[k], t, V[k], 0.001)
                        else:                                # an axle: heading and slope of the body plus its own turning; the road's sideways tilt is left out here
                            ts = arr(a, s['ts']); sp_ = arr(a, s['spin']); j = 0; pit = []
                            for i in range(len(t)):
                                while j + 1 < len(ts) - 1 and ts[j + 1] <= t[i]: j += 1
                                w = (t[i] - ts[j]) / float(max(1, ts[min(j + 1, len(ts) - 1)] - ts[j])); pit.append(V[4][i] / 1000.0 + (sp_[j] + (sp_[min(j + 1, len(sp_) - 1)] - sp_[j]) * min(1.0, max(0.0, w))) * 0.01)
                            nk += _keys(c2[4], t, pit, 1.0); nk += _keys(c2[5], t, V[5], 0.001)
    EAL.save_asset(path, only_if_is_dirty=False); lists['made'].append((name, nb, nk)); return seq, path


def make(hours='08-09'):
    """One sequence per hour (LS_Buses_Hhh) and LS_Buses_Day, which plays them one after the other."""
    M = meta(); H = hours_of(hours); found = meshes(); S['mesh'] = None; found = meshes(); lists = dict(made=[], missing=set()); t0 = time.time()
    if not H: raise RuntimeError('%s: no such hours in the data: %r (there are %s)' % (WHO, hours, ', '.join(sorted(M['hours']))))
    need = set()
    for h in H:
        for e in M['hours'][h]['vehicles']:
            v = M['vehicles'][e['vehicle']]; need.update([part_name('body', v['kind'], v['scheme']), part_name('glass', v['kind']), part_name('axle_front', v['kind']), part_name('axle_rear', v['kind'])] + ([v['number']] if v.get('number') else []))
            for s in e['spans']:
                for t0_, t1_, k in s['texts']: need.add(part_name('text', v['kind'], slug=M['texts'][k]['slug']))
    miss = sorted(n for n in need if not find(n))
    say('%s  hours %s: %d buses in all, most at once %d, %d key times on bodies (x6 channels) + %d wheel keys%s' % (M['day'], ', '.join(H), len({e['vehicle'] for h in H for e in M['hours'][h]['vehicles']}), max(M['hours'][h]['most_at_once'] for h in H), sum(M['hours'][h]['transform_key_times'] for h in H), sum(M['hours'][h]['spin_keys'] for h in H), '' if ATTACH else '  (ATTACH is off: about five times as many)'))
    say('bus parts found in the project: %d of %d%s' % (len(need) - len(miss), len(need), '' if not miss else '; NOT found (a bus without its body is shown as a plain box, other parts are left out): ' + ', '.join(miss[:40]) + (' ...' if len(miss) > 40 else '')))
    exist = [n for n in ['LS_Buses_H%s' % h for h in H] + ['LS_Buses_Day'] if EAL.does_asset_exist(DEST + '/' + n)]
    if exist: say('already there (new assets only; delete them first to make them again): ' + ', '.join(exist))
    if DRY_RUN:
        d = unsaved(); say('DRY_RUN: nothing made.' + (' A real run would stop now: unsaved changes in %s' % d[:10] if d else '') + (' A real run would stop: sequences already there.' if exist else '')); return
    stop_if_unsaved()
    if exist: raise RuntimeError('%s: stopped, nothing was done: already there: %s' % (WHO, ', '.join(exist)))
    if not EAL.does_directory_exist(DEST): EAL.make_directory(DEST)
    made = []
    for h in H: made.append((h,) + _hour(h, M, found, lists))
    day, path = _new_sequence('LS_Buses_Day'); n = len(made); day.set_playback_start(0); day.set_playback_end(n * 3600 * FPS); tr = day.add_track(unreal.MovieSceneSubTrack)
    for i, (h, seq, p) in enumerate(made):
        sec = tr.add_section(); sec.set_sequence(seq); sec.set_range(i * 3600 * FPS, (i + 1) * 3600 * FPS); sec.set_row_index(i % 2)
    EAL.save_asset(path, only_if_is_dirty=False)
    info = dict(hours=[m[0] for m in made], made=lists['made'], missing=sorted(lists['missing']), attach=ATTACH, when=time.strftime('%Y-%m-%d %H:%M'))
    with open(os.path.join(DATA, 'made_in_unreal.json'), 'w') as f: json.dump(info, f, indent=1)
    for name, nb, nk in lists['made']: say('  %s: %d spawnables, %d keys' % (name, nb, nk))
    say('made %d hour sequences and LS_Buses_Day in %s, %.0f s.  Left unsaved: %s' % (n, DEST, time.time() - t0, unsaved()[:8] or 'nothing'))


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
        S['who'] = w.get_name(); seq = unreal.load_asset(DEST + '/LS_Buses_Day')
        if seq is None: warn('LS_Buses_Day is not there: run make() first'); return
        S['player'], S['actor'] = unreal.LevelSequencePlayer.create_level_sequence_player(w, seq, _settings(S['start']))
        try: S['player'].play()
        except Exception as e: warn('the player did not take play(): %r (auto play is set as well)' % (e,))
        unreal.log('%s: buses are running from %s' % (WHO, S['start']))
    except Exception as e:
        unreal.log_warning('%s: stopped: %r' % (WHO, e)); _unhook()


def _unhook():
    if S['hook'] is not None: unreal.unregister_slate_post_tick_callback(S['hook']); S['hook'] = None


def _actors(label):
    return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == label]


def _show_standing(show):
    """the standing buses (one actor, 'T4 standing buses') are hidden while the live ones run: some of them would stand twice"""
    L = _actors(STANDING)
    for a in L:
        for what, f in (('in game', lambda: a.set_actor_hidden_in_game(not show)), ('in the editor', lambda: a.set_is_temporarily_hidden_in_editor(not show))):
            try: f()
            except Exception as e: warn('%s: could not %s %s: %s' % (STANDING, 'show' if show else 'hide', what, str(e)[:100]))
        try:
            for c in a.get_components_by_class(unreal.PrimitiveComponent): c.set_visibility(bool(show), True); c.set_hidden_in_game(not show, True)
        except Exception as e: warn('%s: its parts could not be %s: %s' % (STANDING, 'shown' if show else 'hidden', str(e)[:100]))
    return len(L)


def _open_map(): return str(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()).split('.')[0]


def on(start=None, any_map=False):
    """Switches the live buses on in the open map (meant for MAP): hides the standing buses and puts ONE LevelSequenceActor ('Live buses player', not spatially loaded,
    Outliner folder FOLDER) that plays LS_Buses_Day by itself at Play, looping, from `start`.  The map is changed but NOT saved: saving is yours to do."""
    start = start or START; sec = _start_seconds(start); m = _open_map(); S['start'] = start
    if m != MAP and not any_map: raise RuntimeError('%s: the open map is %s, not %s (on(any_map=True) to use it all the same)' % (WHO, m, MAP))
    if DRY_RUN: say('DRY_RUN: would hide %d actor(s) called %r and put one LevelSequenceActor into %s (LS_Buses_Day, auto play, looping, from %s = %.0f s)' % (len(_actors(STANDING)), STANDING, m, start, sec)); return
    seq = unreal.load_asset(DEST + '/LS_Buses_Day')
    if seq is None: raise RuntimeError('%s: LS_Buses_Day is not there: run make() first' % WHO)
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
        ea.destroy_actor(a); how = 'Unreal did not take the play settings on an actor from Python (%s), so no actor was put: instead this session starts the buses at every Play (until the editor is closed or off())' % S.get('why', 'the values did not stick')
    say('live buses on: %d standing-bus actor(s) hidden; %s.  The map has unsaved changes now.' % (n, how)); return ok


def off():
    """Shows the standing buses again and takes the live buses' player out."""
    _unhook()
    if DRY_RUN: print('DRY_RUN: would show the standing buses and remove the player'); return
    n = _show_standing(True); ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); k = 0
    for a in _actors(PLAYER): ea.destroy_actor(a); k += 1
    say('live buses off: %d standing-bus actor(s) shown, %d player actor(s) removed' % (n, k))


def put(level=None, start=None):
    """As asked for in the brief: put(start='08:00') is on(start).  A level name is not needed any more: the buses go into the open joined map."""
    return on(start)


# ---------------------------------------------------------------- checks
def check(at='08:15', trace=True):
    """Counts what is where at a time of the day, from the data; with a level open it also measures from each wheel straight down to whatever is there."""
    M = meta(); hh, mm = [int(x) for x in str(at).split(':')[:2]]; ss = int(str(at).split(':')[2]) if str(at).count(':') > 1 else 0; h = '%02d' % hh
    if h not in M['hours']: say('no bus is in view in hour %s' % h); return []
    a = ints(h); cs = (mm * 60 + ss) * 100; out = []; w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world() if trace else None; worst = 0.0; nt = 0
    for e in M['hours'][h]['vehicles']:
        for s in e['spans']:
            if not (s['t0'] <= cs <= s['t1']): continue
            v = M['vehicles'][e['vehicle']]; K = M['kinds'][v['kind']]; loc, rot, kmh = at_time(s, a, cs); words = next((M['texts'][k] for t0, t1, k in s['texts'] if t0 <= cs <= t1), None); gaps = []
            if w is not None:
                for lx in (0.0, K['wheelbase'] * 100.0):
                    for ly in (-K['half_track'] * 100.0, K['half_track'] * 100.0):
                        p = place(loc, rot, (lx, ly, 0.0)); hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(p[0], p[1], p[2] + 150.0), unreal.Vector(p[0], p[1], p[2] - 400.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
                        if hit: gaps.append(round(hit.to_tuple()[5].z - p[2], 1)); nt += 1; worst = max(worst, abs(gaps[-1]))
            out.append(dict(vehicle=e['vehicle'], kind=v['kind'], x=round(loc[0], 1), y=round(loc[1], 1), z=round(loc[2], 1), yaw=round(rot[2], 1), kmh=round(kmh, 1), words=(words or {}).get('destination', ''), route=(words or {}).get('route', ''), ground_minus_wheel_cm=gaps))
    say('%s %s: %d buses in view, %d standing, %d moving' % (M['day'], at, len(out), sum(1 for o in out if o['kmh'] < 0.5), sum(1 for o in out if o['kmh'] >= 0.5)))
    for o in out: say('  bus %-6s %-7s %-3s %-22s at X %9.1f Y %9.1f Z %7.1f cm, yaw %6.1f, %4.1f km/h%s' % (o['vehicle'], o['kind'], o['route'], o['words'], o['x'], o['y'], o['z'], o['yaw'], o['kmh'], '  ground - wheel (cm): %s' % o['ground_minus_wheel_cm'] if o['ground_minus_wheel_cm'] else ''))
    if nt: say('wheels measured against the open level: %d, largest gap %.1f cm (a ground piece that is not loaded gives no number)' % (nt, worst))
    for hname in ([h] if EAL.does_asset_exist(DEST + '/LS_Buses_H%s' % h) else []):
        seq = unreal.load_asset(DEST + '/LS_Buses_H%s' % hname); say('LS_Buses_H%s in the project: %d spawnables' % (hname, len(seq.get_spawnables())))
    return out


def probe():
    """Tries, on one small new sequence (LS_Probe_<time>), every Sequencer call this script needs, and says which work.  Run it once before make()."""
    res = []; name = 'LS_Probe_%s' % time.strftime('%H%M%S')
    if DRY_RUN: say('DRY_RUN: probe() would make %s/%s (one bus-sized box, 2 keys)' % (DEST, name)); return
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
