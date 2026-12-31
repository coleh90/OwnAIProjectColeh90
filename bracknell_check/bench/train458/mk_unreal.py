"""Makes out/scripts/trains_old_r1.py: the railway helper's live_trains_r1.py, untouched in every function, plus the part that knows two lines, brings our meshes in and switches in the running game.     python3 mk_unreal.py"""
W = '/home/claude/bracknell/next/trains_old/'; s = open('/home/claude/bracknell/next/railway/out/live_trains_r1.py', encoding='utf-8').read()
i = s.index('import unreal, os'); body = s[i:]
head = '''"""The trains of about 2008 to 2015 as a second choice: Bracknell and Martins Heron = two four-coach units in white with red doors (8 coaches), Crowthorne = the three-coach diesel unit in dark blue.  Same timetable, same clock, same platforms as today's trains.     Claude (helper trains_old), 27 December 2026, for Project Bracknell.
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
'''
tail = '''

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
'''
open(W + 'out/scripts/trains_old_r1.py', 'w', encoding='utf-8').write(head + body.rstrip() + '\n' + tail); import py_compile; py_compile.compile(W + 'out/scripts/trains_old_r1.py', doraise=True, cfile='/tmp/x.pyc'); print('written', len(head + body + tail))
