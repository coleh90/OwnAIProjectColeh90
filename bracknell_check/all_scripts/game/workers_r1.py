"""Brings a big set in with several editors at once.     Claude, 25 December 2026, for Project Bracknell.
In the open editor:   import workers_r1 as w;  w.materials('town10')        pictures and materials (one editor has to do that)
                      w.start('town10', 6)                                  six windowless editors each make a sixth of the meshes (new files only, in the set's own folder)
                      w.progress('town10')                                  how far they are
                      w.finish('town10')                                    looks that everything is there, makes the cars' colours
A windowless editor runs this same file with  -script="workers_r1.py part <set> <number> <of how many>".
The ground keeps 40 % of its triangles in the stand-in mesh (used for walking on), everything else all of them."""
import glob, importlib, json, os, subprocess, sys, time, traceback
import unreal
EACH = int(os.environ.get('LM_EACH', '0'))          # so many meshes per windowless editor, 0 = all
HERE = r'C:\Town\Data\Incoming\Claude_2026-12-24\unreal_scripts_r15'
if HERE not in sys.path: sys.path.insert(0, HERE)
t = importlib.import_module('import_town_into_unreal_2026-12-25_r10')
OUT = os.path.join(t.PROJECT, 'Saved', 'Claude_2026-12-24', 'workers'); EXE = r'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'; UPROJ = os.path.join(t.PROJECT, 'Bracknell.uproject')


class _Stub:
    """a windowless editor has no static mesh subsystem: the same two calls done by hand"""
    def has_vertex_colors(self, sm): return True
    def set_nanite_settings(self, sm, ns, apply_changes=True): sm.modify(); sm.set_editor_property('nanite_settings', ns)
if unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) is None:          # only in a windowless editor, and only once
    def _wrap(real, stub): return lambda c: stub if c is unreal.StaticMeshEditorSubsystem else real(c)
    unreal.get_editor_subsystem = _wrap(unreal.get_editor_subsystem, _Stub())


def todo(J):
    SB = t.shared(); L = [(n, os.path.normpath(os.path.join(t.SRC, q['file'])), 'Meshes', q['triangles']) for n, q in J['tiles'].items() if q['file'] and not q.get('same')] + [(n, os.path.normpath(os.path.join(t.SRC, q['file'])), 'Ground', q['triangles']) for n, q in J.get('ground', {}).items() if not q.get('same')]          # same=...: an earlier set has it already (pack/diff_set.py)
    L += [(n, os.path.join(t.SRC, 'fbx', 'kit', n + '.fbx'), 'Kit', q['triangles']) for n, q in J['kit'].items() if n not in SB]
    if not os.path.isdir(os.path.join(t.SRC, 'fbx')) and os.path.isdir(os.path.join(t.SRC, 'fbx_held')): L = [(n, p.replace(os.path.join(t.SRC, 'fbx') + os.sep, os.path.join(t.SRC, 'fbx_held') + os.sep), s, k) for n, p, s, k in L]          # the folder's name while older workers run out
    return sorted(L, key=lambda q: (-q[3], q[0]))
def mat_path(J, m):
    """a set that only brings what is new takes the other materials from the earlier set"""
    f = J.get('mat_from', {}).get(m); return ('/Game/Bracknell_v3/Houses/' + f if f else t.DEST) + '/Materials/' + ('M_Forest_Floor' if m == 'gf_floor' else 'MI_House_' + m)
def lies_right(name, sm, J):
    """right size and the right way round: inside the box written by the export (a point no face uses may make that box larger than the mesh), and most of its height"""
    b = sm.get_bounding_box(); q = J['tiles'].get(name, {}).get('box_cm'); e = (b.min.x, b.max.x, b.min.y, b.max.y, b.min.z, b.max.z)
    if not q: return t.check_tile(name, sm)
    if any(e[i] < q[i] - 60 or e[i + 1] > q[i + 1] + 60 for i in (0, 2, 4)) or e[5] - e[4] < min(300.0, .5 * (q[5] - q[4])): raise RuntimeError('lies wrong: %s, wanted inside %s' % ([round(v) for v in e], q))
def on_disk(sub, name): return os.path.isfile(os.path.join(t.PROJECT, 'Content', *(t.DEST[len('/Game/'):] + '/' + sub + '/' + name).split('/')) + '.uasset')


def materials(tag, force=False):
    """pictures and materials of the set, as run_import makes them; then the cars' colours can follow in finish()"""
    t.use(tag); J = t.read_json(); full = len(J['colours']); names = sorted(J['tiles']); T0 = time.time()
    miss = [p for _, p, _, _ in todo(J) if not os.path.isfile(p)]; gone = [n for n, f in t.shared().items() if not t.have(f + n)]
    if miss or (gone and not force): raise RuntimeError('%d files missing (first %s), %d parts of earlier sets missing (first %s)' % (len(miss), miss[:1], len(gone), gone[:1]))
    bad = [p for p in t.unsaved() if not p.startswith(t.DEST)]
    if bad: raise RuntimeError('unsaved changes are open: %s' % bad[:5])
    with unreal.ScopedSlowTask(30, 'Pictures and materials') as bar:
        old = J.get('mat_from', {}); J = dict(J, colours={m: c for m, c in J['colours'].items() if m not in old}, baked={m: b for m, b in J.get('baked', {}).items() if m not in old}); J = dict(J, forest_floor=None) if 'gf_floor' in old else J
        bar.make_dialog(True); T = t.import_textures(J, bar); t.make_folder(t.DEST + '/Materials'); baked = J.get('baked', {}); [t.GLOW.update(q.get('glow', {})) or t.TWO_SIDED.update(q.get('two_sided', [])) for q in J['tiles'].values()]
        col = dict(J['colours']); flr = col.pop('gf_floor', None); inst = t.build_instances(t.build_parent(), col, t.build_textured(T, baked[sorted(baked)[0]]) if baked else None, baked, T)
        if flr: inst['gf_floor'] = t.build_floor(J, T)
    for s in ('Meshes', 'Ground', 'Kit'): t.make_folder(t.DEST + '/' + s)
    L = todo(J); print('materials: %d (of %d, the others come from the earlier set), pictures %d, %.0f s; meshes to make: %d, %d triangles, on disk already %d; unsaved %d' % (len(inst), full, len(T or ()), time.time() - T0, len(L), sum(q[3] for q in L), sum(on_disk(q[2], q[0]) for q in L), len(t.unsaved())))


def start(tag, n=4, cores=6):
    """few workers with few cores each: seven with all 24 threads each were slower together than two (measured 25 Dec, 15:37)"""
    os.makedirs(OUT, exist_ok=True); P = []; f = os.path.join(OUT, 'stop_workers.txt'); os.remove(f) if os.path.exists(f) else None
    for k in range(n):
        a = '"%s" "%s" -run=pythonscript -script="%s part %s %d %d" -nullrhi -corelimit=%d -unattended -nosplash -nopause -nosound -stdout -FullStdOutLogOutput -abslog="%s"' % (EXE, UPROJ, os.path.join(HERE, 'workers_r1.py').replace('\\', '/'), tag, k, n, cores, os.path.join(OUT, '%s_%d_of_%d.log' % (tag, k, n)))
        P.append(subprocess.Popen(a, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000 | 0x00004000).pid); time.sleep(.5)
    print('started', P); open(os.path.join(OUT, '%s_pids.txt' % tag), 'a').write('%s %s\n' % (time.strftime('%H:%M:%S'), P))


def relay(tag, cores=5, each=40, lanes=1):
    """for when somebody plays: one small worker after another, each only for so many meshes, so that the memory stays free (two that went on and on had filled it to 7 GB, 25 Dec, 17:04)"""
    os.makedirs(OUT, exist_ok=True); f = os.path.join(OUT, 'stop_workers.txt'); os.remove(f) if os.path.exists(f) else None
    py = r'C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\ThirdParty\Python3\Win64\python.exe'; P = []
    for k in range(lanes): P.append(subprocess.Popen([py, os.path.join(HERE, 'relay_r1.py'), tag, str(cores), str(each), str(k), str(lanes)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000 | 0x00004000).pid)
    print('relay started', P)


def part(tag, k, n):
    f = open(os.path.join(OUT, '%s_%d_of_%d.txt' % (tag, k, n)), 'a', encoding='utf-8')
    def say(s): f.write(time.strftime('%H:%M:%S ') + s + '\n'); f.flush()
    try:
        t.use(tag); J = t.read_json(); L = [q for i, q in enumerate(todo(J)) if (i % (2 * n)) in (k, 2 * n - 1 - k)]; col = J['colours']; t0 = time.time(); made = tris = 0; bad = 0
        [t.TWO_SIDED.update(q.get('two_sided', [])) for q in J['tiles'].values()]; t.CLEAR.update(m for m, c in col.items() if c.get('glass') and m in t.SEE_THROUGH)
        FILE = lambda a: os.path.join(t.PROJECT, 'Content', *a[len('/Game/'):].split('/')) + '.uasset'; inst = {}; wait = []
        def mat(m):
            if m not in inst and m in col and os.path.isfile(FILE(mat_path(J, m))):          # made by the open editor meanwhile: read straight from the disk
                a = mat_path(J, m); v = unreal.load_object(None, a + '.' + a.split('/')[-1])
                if v is not None: inst[m] = v
            return inst.get(m)
        on = set(); q_dressed = lambda q: q[1] in on
        def put_on(sm, ms, how):
            """all slots at once: set_material() built the mesh again for every single slot (found 25 Dec, 15:43)"""
            L_ = []
            for q_, v in zip(sm.get_editor_property('static_materials'), ms):
                q_ = q_.copy()
                if v is not None: q_.set_editor_property('material_interface', v)
                L_.append(q_)
            sm.set_editor_property('static_materials', L_, how)
        def dress(last=False):
            """gives the waiting meshes their materials as soon as those are there, and saves them"""
            done = []; sm = q = None
            for q in list(wait):
                sm, path, slots = q; ms = [mat(s) for s in slots]
                if None in ms and not (last and any(ms)): continue
                if not q_dressed(q): put_on(sm, ms, unreal.PropertyAccessChangeNotifyMode.DEFAULT)
                for n_, v in enumerate(ms):
                    if v is None: t.warn('%s: no material for slot %s' % (path, slots[n_]))
                t.EAL.save_asset(path, only_if_is_dirty=False); wait.remove(q); done.append(sm.get_outermost())
            sm = q = ms = v = None
            if done:          # what is saved leaves the memory: four workers had filled 64 GB between them (25 Dec, 15:54)
                try: unreal.EditorLoadingAndSavingUtils.unload_packages(done)
                except Exception as e: say('not unloaded: %s' % str(e)[:160])
        say('worker %d of %d: %d meshes, %d triangles' % (k, n, len(L), sum(q[3] for q in L))); ui = t.fbx_options(combine=True); full = t.set_nanite; flat = t.fbx_options(combine=True); t.setp(flat.get_editor_property('static_mesh_import_data'), 'distance_field_resolution_scale', 0.0)          # ground: no distance field (3 s and 3 MB each, and the light needs none of it: the sky light's lower half stands for the ground)
        def nan(sm, on, shape=None, full_fallback=False, precision=4):
            ns = sm.get_editor_property('nanite_settings').copy(); ns.enabled = bool(on)          # a copy: every change made to the mesh's own settings would build the mesh again (five builds instead of one, found 15:23)
            if on:
                t.setp(ns, 'position_precision', precision)
                if shape is not None: t.setp(ns, 'shape_preservation', shape)
                e = t.enum('NaniteFallbackTarget', 'PERCENT_TRIANGLES')
                if e is not None: t.setp(ns, 'fallback_target', e); t.setp(ns, 'fallback_percent_triangles', S['share'])
            unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(sm, ns, apply_changes=True)
        S = dict(share=1.0); t.set_nanite = nan
        f_ = os.path.join(OUT, 'skip_%s.txt' % tag); skip = set(open(f_).read().split()) if os.path.exists(f_) else set()          # pieces that a later set replaces anyway
        for i, (name, path, sub, want) in enumerate(L):
            if name in skip: continue
            if os.path.exists(os.path.join(OUT, 'stop_workers.txt')): say('told to stop at %d of %d' % (i, len(L))); break
            if on_disk(sub, name): continue
            S['share'] = .4 if sub == 'Ground' and want > 3000 else 1.0
            try:
                p = t.import_fbx(path, t.DEST + '/' + sub, name, flat if sub == 'Ground' and not name.startswith('SM_Subways') else ui)[0]; sm = unreal.load_asset(p); slots = [str(m.get_editor_property('material_slot_name')) for m in sm.get_editor_property('static_materials')]
                if sub in ('Meshes', 'Ground'): lies_right(name, sm, J)
                if not any(s in col for s in slots): raise RuntimeError('none of its material slots is known: %s' % slots[:6])
                ms = [mat(s) for s in slots]
                if None not in ms: put_on(sm, ms, unreal.PropertyAccessChangeNotifyMode.NEVER); on.add(p)          # the one build that follows knows them already
                nan(sm, not name.startswith('SM_Walk_') and not any(s in t.CLEAR for s in slots), t.enum('NaniteShapePreservation', 'PRESERVE_AREA') if name.startswith(('SM_Garden_', 'SM_Forest_')) else None, True, 7 if name.startswith('SM_Forest_') else 4)
                n_ = t.triangles(sm); tris += n_; made += 1; wait.append((sm, p, slots))
                if abs(n_ - want) > .02 * want + 2: t.warn('%s: %d triangles in the engine, %d in the file' % (name, n_, want))
            except Exception as e: bad += 1; say('FAILED %s: %s' % (name, str(e)[:300]))
            sm = None
            if made % 10 == 0 or i == len(L) - 1: dress(); say('%d of %d, %d made, %d waiting for materials, %d triangles, %.0f s' % (i + 1, len(L), made, len(wait), tris, time.time() - t0))
            if made % 40 == 0: unreal.SystemLibrary.collect_garbage()
            if EACH and made >= EACH and i < len(L) - 1: dress(True); say('hands over after %d meshes' % made); break          # the next one starts with empty memory (relay)
        t1 = time.time()
        while wait and time.time() - t1 < 1500: dress(); time.sleep(3)
        dress(True); say('%d meshes are left without materials' % len(wait)) if wait else None
        say('DONE made %d, triangles %d, failed %d, warnings %d %s, %.0f s' % (made, tris, bad, len(t.WARN), t.WARN[:4], time.time() - t0))
    except BaseException: say('STOPPED ' + traceback.format_exc()[-1500:])
    f.close()


def alone(tag, places=True, cores=4, modes=None):
    """everything but the meshes without the open editor: a windowless one makes the materials (and, when the meshes are there, the cars' other colours), another one brings the landmarks in.  For when somebody is walking round in the open editor"""
    os.makedirs(OUT, exist_ok=True); P = []
    for m in modes or ('mats',) + (('places',) if places else ()):
        a = '"%s" "%s" -run=pythonscript -script="%s %s %s" -nullrhi -corelimit=%d -unattended -nosplash -nopause -nosound -stdout -FullStdOutLogOutput -abslog="%s"' % (EXE, UPROJ, os.path.join(HERE, 'workers_r1.py').replace('\\', '/'), m, tag, cores, os.path.join(OUT, '%s_%s_unreal.log' % (tag, m)))
        P.append(subprocess.Popen(a, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000 | 0x00004000).pid)
    print('started alone', P)
def _single(mode, tag):
    f = open(os.path.join(OUT, '%s_%s.txt' % (tag, mode)), 'a', encoding='utf-8')
    def say(s): f.write(time.strftime('%H:%M:%S ') + s + '\n'); f.flush()
    try:
        import io, contextlib
        def run(g, *q):
            b = io.StringIO(); t0 = time.time()
            with contextlib.redirect_stdout(b): g(*q)
            say('%s: %s (%.0f s)' % (getattr(g, '__name__', '?'), ' | '.join(b.getvalue().strip().split('\n')[-6:])[:1500], time.time() - t0))
        def night_and_rain():          # lit rooms after dark, wet surfaces in the rain: here, without the map (in the open editor 240 materials filled 100 GB, 25 December, 18:13)
            import importlib
            for n in ('sky_r1', 'rain_r1'): run(importlib.import_module(n).materials, tag)
        if mode == 'finish': run(finish, tag); night_and_rain()
        elif mode == 'night': night_and_rain()
        elif mode == 'mats':
            run(materials, tag); t0 = time.time(); J = t.read_json(); L = todo(J)
            while time.time() - t0 < 5400 and not all(on_disk(q[2], q[0]) for q in L) and not os.path.exists(os.path.join(OUT, 'stop_workers.txt')): time.sleep(10)
            run(finish, tag); night_and_rain()
        else:
            import places_r10 as p
            p.use(tag); new = [k for k, q in sorted(p.S['J'].items()) if not q.get('same')]; say('landmarks to bring in: %s' % ', '.join(new))
            for k in new:          # one after the other, and out of the memory again: six of them had filled 14 GB (25 Dec, 17:18)
                run(p.run, [k])
                try: unreal.EditorLoadingAndSavingUtils.unload_packages([q for q in {unreal.find_package(str(a).split('.')[0]) for a in unreal.EditorAssetLibrary.list_assets(p.S['dest'], recursive=True)} if q is not None])
                except Exception as e: say('not unloaded: %s' % str(e)[:160])
                unreal.SystemLibrary.collect_garbage()
        say('DONE')
    except BaseException: say('STOPPED ' + traceback.format_exc()[-1800:])
    f.close()


def progress(tag):
    t.use(tag); L = todo(t.read_json()); d = sum(on_disk(q[2], q[0]) for q in L); print(time.strftime('%H:%M:%S'), 'on disk %d of %d meshes, %.0f %% of the triangles' % (d, len(L), 100.0 * sum(q[3] for q in L if on_disk(q[2], q[0])) / max(sum(q[3] for q in L), 1)))
    for p in sorted(glob.glob(os.path.join(OUT, tag + '_*_of_*.txt'))): print('  ', os.path.basename(p), open(p, encoding='utf-8').read().strip().split('\n')[-1][:220])


def finish(tag):
    """the open editor learns of the new files; the cars' other colours; what is missing"""
    t.use(tag); J = t.read_json(); R = unreal.AssetRegistryHelpers.get_asset_registry(); R.scan_paths_synchronous([t.DEST], True); L = todo(J); miss = [q[0] for q in L if not t.have('%s/%s/%s' % (t.DEST, q[2], q[0]))]; SB = t.shared(); n = 0
    inst = lambda m: unreal.load_asset(mat_path(J, m))
    for name, v in sorted(J.get('variants', {}).items()):
        if name in SB or t.have(t.DEST + '/Kit/' + name) or not t.have(t.mesh_of(v['base'])): continue
        sm = t.EAL.duplicate_asset(t.mesh_of(v['base']), t.DEST + '/Kit/' + name)
        for i, m in enumerate(sm.get_editor_property('static_materials')):
            if str(m.get_editor_property('material_slot_name')) == v['slot']: sm.set_material(i, inst(v['material']))
        t.EAL.save_asset(t.DEST + '/Kit/' + name, only_if_is_dirty=False); n += 1
    print('meshes %d, missing %d %s; copies in other colours %d; unsaved %d' % (len(L), len(miss), miss[:8], n, len(t.unsaved())))


if len(sys.argv) > 2 and sys.argv[-2] in ('mats', 'places', 'finish', 'night'): _single(sys.argv[-2], sys.argv[-1])
if 'part' in sys.argv:
    i = sys.argv.index('part'); part(sys.argv[i + 1], int(sys.argv[i + 2]), int(sys.argv[i + 3]))
