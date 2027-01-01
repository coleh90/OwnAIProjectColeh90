"""Where does the memory go?  Looks at the open editor for under a minute and writes it down.  It only looks: loads nothing, changes nothing, saves nothing in the project.      Claude, 27 December 2026, for Project Bracknell.
NOT RUN IN UNREAL YET: tried with a pretend editor (next/memory/fake_mem.py), every Unreal call looked up in Epic's Python pages for 5.8 (next/memory/api_58.json).
In the open editor (Unreal's own Python, for instance through the queue):
    import w9_mem_look as m; m.go('fresh')          a word for the files' name; it works a little in every frame.  While somebody plays it refuses (m.go('play', playing=True) only with his yes: it makes the picture jerk for some seconds)
    import w9_mem_look as m; m.state()              how far it is; at the end the word READY and the short table
    import w9_mem_look as m; m.compare('fresh', 'after')          two results side by side
Writes Saved\\Claude_2026-12-24\\mem\\<word>_<time>.txt (read this), .json (all numbers) and .log (Unreal's own lists)."""
import collections, ctypes, glob, json, os, re, subprocess, time, traceback
import unreal
SL = unreal.SystemLibrary
P = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())); OUT = os.path.join(P, 'Saved', 'Claude_2026-12-24', 'mem')
MOST = 55.0          # seconds; what is not done by then is left out and named
SLICE = .012         # seconds of work in one frame, so that the window stays alive
S = globals().get('S') or dict(gen=None, h=None, word='', t0=0.0, R={}, step='', left=[], files='')
WIN = os.name == 'nt'
GB = 2.0 ** 30


# ---------------------------------------------------------------- Windows (documented at learn.microsoft.com: GlobalMemoryStatusEx, GetPerformanceInfo, GetProcessMemoryInfo; Win32_Process, Win32_PageFileUsage, Win32_PageFileSetting, Win32_ComputerSystem, Win32_LogicalDisk, Get-Counter)
class _Glob(ctypes.Structure): _fields_ = [('l', ctypes.c_uint32), ('load', ctypes.c_uint32)] + [(n, ctypes.c_uint64) for n in ('tp', 'ap', 'tc', 'ac', 'tv', 'av', 'ax')]
class _Perf(ctypes.Structure): _fields_ = [('cb', ctypes.c_uint32)] + [(n, ctypes.c_size_t) for n in ('commit', 'limit', 'peak', 'phys', 'avail', 'cache', 'kernel', 'paged', 'nonpaged', 'page')] + [(n, ctypes.c_uint32) for n in ('handles', 'processes', 'threads')]
class _Proc(ctypes.Structure): _fields_ = [('cb', ctypes.c_uint32), ('faults', ctypes.c_uint32)] + [(n, ctypes.c_size_t) for n in ('peak_ws', 'ws', 'a', 'b', 'c', 'd', 'commit', 'peak_commit', 'private')]
def memory():
    """GB: what Windows can hand out in all (limit), what it has promised (used), what is left; the RAM; and what this Unreal holds of it"""
    if not WIN: return dict(limit=89.0, used=83.0, left=6.0, ram=63.7, ram_free=9.0, unreal=46.5, unreal_peak=48.0, unreal_ram=37.0, kernel_paged=1.5, kernel_nonpaged=2.0)
    k = ctypes.windll.kernel32; g = _Glob(); g.l = ctypes.sizeof(_Glob); k.GlobalMemoryStatusEx(ctypes.byref(g)); q = _Proc(); q.cb = ctypes.sizeof(_Proc); p = _Perf(); p.cb = ctypes.sizeof(_Perf)
    k.GetCurrentProcess.restype = ctypes.c_void_p; k.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32]; k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(q), q.cb); k.K32GetPerformanceInfo.argtypes = [ctypes.c_void_p, ctypes.c_uint32]; k.K32GetPerformanceInfo(ctypes.byref(p), p.cb)
    return dict(limit=g.tc / GB, used=(g.tc - g.ac) / GB, left=g.ac / GB, ram=g.tp / GB, ram_free=g.ap / GB, unreal=q.commit / GB, unreal_peak=q.peak_commit / GB, unreal_ram=q.ws / GB, kernel_paged=p.paged * p.page / GB, kernel_nonpaged=p.nonpaged * p.page / GB)
PS = "$ErrorActionPreference='SilentlyContinue'; " + '; '.join((
    "Get-CimInstance Win32_Process | ForEach-Object { 'P|'+$_.Name+'|'+$_.PageFileUsage+'|'+$_.WorkingSetSize }",
    "Get-CimInstance Win32_PageFileUsage | ForEach-Object { 'F|'+$_.Name+'|'+$_.AllocatedBaseSize+'|'+$_.CurrentUsage+'|'+$_.PeakUsage }",
    "Get-CimInstance Win32_PageFileSetting | ForEach-Object { 'S|'+$_.Name+'|'+$_.InitialSize+'|'+$_.MaximumSize }",
    "Get-CimInstance Win32_ComputerSystem | ForEach-Object { 'A|'+$_.AutomaticManagedPagefile }",
    "Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object { 'D|'+$_.DeviceID+'|'+$_.Size+'|'+$_.FreeSpace }",
    r"(Get-Counter -Counter '\GPU Adapter Memory(*)\*','\GPU Process Memory(*)\*' -MaxSamples 1).CounterSamples | Where-Object { $_.CookedValue -gt 1048576 } | ForEach-Object { 'C|'+$_.Path+'|'+$_.CookedValue }",
    "'END'"))
def ask_windows(f):
    """starts one hidden PowerShell that writes down who else holds memory (names of programs and sizes only); it runs beside us, we read the file at the end"""
    if not WIN: return None
    with open(f, 'wb') as h: return subprocess.Popen(['powershell', '-NoProfile', '-NonInteractive', '-Command', PS], creationflags=0x08000000, stdin=subprocess.DEVNULL, stdout=h, stderr=subprocess.DEVNULL)
def others(f):
    """what that PowerShell wrote, sorted: programs of the same name added up (GB promised, GB in the RAM, how many)"""
    Q = collections.defaultdict(list); num = lambda v: float(v.replace(',', '.') or 0)
    for l in open(f, encoding='utf-8', errors='replace').read().replace('\x00', '').splitlines(): q = l.strip().split('|'); Q[q[0]].append(q[1:])
    C = {}
    for n, c, w in Q['P']: q = C.setdefault(n, [0.0, 0.0, 0]); q[0] += num(c) * 1024 / GB; q[1] += num(w) / GB; q[2] += 1          # Win32_Process counts PageFileUsage in kilobytes, WorkingSetSize in bytes
    G = [(re.sub(r'^\\\\[^\\]+', '', p), num(v) / GB) for p, v in Q['C']]
    return dict(programs=sorted(([n] + q for n, q in C.items()), key=lambda q: -q[1]), pagefile=Q['F'], pagesetting=Q['S'], automatic=Q['A'][0][0] if Q['A'] else None, drives=[(a, num(b) / GB, num(c) / GB) for a, b, c in Q['D']], counters=sorted(G, key=lambda q: -q[1]), whole='END' in Q)


# ---------------------------------------------------------------- Unreal
VARS = ('r.PurgeEditorSceneDuringPIE', 'pcg.Cache.Editor.MemoryBudgetMB', 'pcg.Cache.Runtime.MemoryBudgetMB', 'pcg.Cache.MemoryBudgetMB', 'r.Streaming.PoolSize', 'r.Streaming.PoolSizeForMeshes', 'r.Nanite.Streaming.StreamingPoolSize', 'r.Nanite.CoarseMeshStreaming', 'r.LumenScene.SurfaceCache.AtlasSize', 'r.Shadow.Virtual.MaxPhysicalPages', 'r.Shadow.Virtual.Cache.StaticSeparate',
        'r.GenerateMeshDistanceFields', 'r.DistanceFields.DefaultVoxelDensity', 'r.DistanceFields.MaxPerMeshResolution', 'r.RenderTargetPoolMin', 'r.PSOPrecaching', 'r.RayTracing', 'r.ScreenPercentage', 'Editor.AsyncAssetCompilationMaxMemoryUsage')
def descs():
    r = unreal.WorldPartitionBlueprintLibrary.get_actor_descs(); r = r[1] if isinstance(r, tuple) else r
    return list(r or [])
def playing(): return bool(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
def worlds():
    e = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); return e.get_editor_world(), e.get_game_world()
def kind(l):
    """'T4_SM_Verges_E486750_N169250__m2' -> 'T4_SM_Verges',  'T4 kit E487500_N168500' -> 'T4 kit'"""
    l = re.sub(r'[ _]?E\d{3,6}[ _]?N\d{3,6}.*$', '', str(l)); l = re.sub(r'^(T4\w*?_(?:Place|Site|Lamp|In|SM|Shelter)_[A-Za-z]+).*$', r'\1', l); return re.sub(r'[\d\W_]+$', '', l)[:44] or str(l)[:44]
def place(p):
    """'/Game/Bracknell_v3/Houses/Houses_town20_20261225/Ground/SM_Verges_...' -> 'Houses/town20 Ground Verges'"""
    q = p.split('.')[0].split('/'); n = re.sub(r'^SM_', '', q[-1]); n = re.split(r'[_\d]', n)[0]
    if len(q) > 5 and q[3] == 'Houses': return 'Houses %s %s %s' % (re.sub(r'^Houses_|_\d{8}$', '', q[4]), q[5], n if q[5] == 'Ground' else '')
    return '/'.join(q[2:-1])[:70]
def corners(uv=1): return 12 + 8 + 4 * uv + 4          # bytes a corner: place, two directions, picture place(s) in half precision, colour
def many(L, secs, name):
    """goes through a list a little a frame; gives up after so many seconds and says how far it came"""
    t = time.time(); u = t
    for i, a in enumerate(L):
        if a is not None: yield i, a
        n = time.time()
        if n - u > SLICE: yield None, None; u = time.time()
        if n - t > secs or n - S['t0'] > MOST: S['left'].append('%s: %d of %d' % (name, i + 1, len(L))); return


def actors(R):
    """what stands in the map, what of it is in the memory, and what of that was brought in although it should only come near the player"""
    D = descs(); T = collections.defaultdict(lambda: [0, 0, 0, 0]); spatial = {}
    for i, d in many(D, 9.0, 'things of the map'):
        if d is None: yield; continue
        k = kind(d.get_editor_property('label')); q = T[k]; s = bool(d.get_editor_property('is_spatially_loaded')); q[0] += 1; q[1] += not s; spatial[d.get_editor_property('guid').to_string()] = s
    A = list(unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()); R['loaded'] = len(A); R['in_map'] = len(D); yield
    L = {}; C = collections.Counter(); K = collections.Counter(); V = []
    for i, a in many(A, 16.0, 'loaded things'):
        if a is None: yield; continue
        l = a.get_actor_label(False); k = kind(l); q = T[k]; q[2] += 1; q[3] += spatial.get(a.get_editor_property('actor_guid').to_string(), False); C[a.get_class().get_name()] += 1
        I = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if I:
            n = solid = 0
            for c in I:
                m = c.get_instance_count(); n += m
                if c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION: solid += m
            V.append((n, len(I), solid, l)); u = L.setdefault(k, [0, 0, 0, 0]); u[0] += 1; u[1] += len(I); u[2] += n; u[3] += solid; I = None
    a = A = None; V.sort(reverse=True)
    R['kinds'] = sorted(([k] + q for k, q in T.items()), key=lambda q: (-q[4], -q[3], q[0])); R['classes'] = C.most_common(20); R['pieces'] = sorted(([k] + q for k, q in L.items()), key=lambda q: -q[3]); R['volumes'] = V[:30]
    R['brought_in'] = sum(q[3] for q in T.values()); yield
def game_actors(R):
    """the same for the game's own copy of the town while somebody plays"""
    w = worlds()[1]
    if w is None: return
    A = list(unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)); L = {}; n = 0; yield
    for i, a in many(A, 10.0, "the game's things"):
        if a is None: yield; continue
        n += 1; I = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        if I: u = L.setdefault(kind(a.get_actor_label(False)), [0, 0, 0]); u[0] += 1; u[1] += len(I); u[2] += sum(c.get_instance_count() for c in I); I = None
    a = A = None; R['game'] = dict(things=n, pieces=sorted(([k] + q for k, q in L.items()), key=lambda q: -q[3]))


def meshes(R):
    """every mesh in the memory: the triangles Nanite draws, and the ordinary net beside them (the stand-in, or the whole mesh where Nanite is off), which lies in the RAM and on the graphics card"""
    M = [m for m in unreal.ObjectIterator(unreal.StaticMesh)]; G = {}; B = []; n = 0; yield
    for i, m in many(M, 14.0, 'meshes'):
        if m is None: yield; continue
        p = m.get_path_name()
        if 'Default__' in p: continue
        ns = m.get_editor_property('nanite_settings'); on = bool(ns.get_editor_property('enabled')); t = m.get_num_triangles(0); v = m.get_num_vertices(0); nt = m.get_num_nanite_triangles() if on else 0; g = v * corners() + t * 48; n += 1          # 48: four lists of corners (seen, depth only, both once more reversed) of 3 x 4 bytes a triangle
        k = place(p); q = G.setdefault(k, [0, 0, 0, 0, 0.0, 0]); q[0] += 1; q[1] += on; q[2] += nt; q[3] += t; q[4] += g / GB; q[5] += v; B.append((t, nt, round(g / 2 ** 20, 1), on, round(ns.get_editor_property('fallback_percent_triangles'), 3), str(ns.get_editor_property('fallback_target')).split('.')[-1].split(':')[0], p.split('.')[0]))
    m = M = ns = None; B.sort(reverse=True); R['meshes'] = dict(n=n, nanite=sum(q[1] for q in G.values()), nanite_tri=sum(q[2] for q in G.values()), net_tri=sum(q[3] for q in G.values()), net_corners=sum(q[5] for q in G.values()), net_gb=sum(q[4] for q in G.values()), folders=sorted(([k] + q for k, q in G.items()), key=lambda q: -q[5]), biggest=B[:60]); yield
def pictures(R):
    """every picture in the memory with its full size on the graphics card; streamed ones hold only a part of it there"""
    X = [x for x in unreal.ObjectIterator(unreal.Texture)]; G = {}; B = []; yield
    for i, x in many(X, 8.0, 'pictures'):
        if x is None: yield; continue
        p = x.get_path_name()
        if 'Default__' in p: continue
        b = x.blueprint_get_memory_size(); how = str(x.get_texture_streaming_method()).split('.')[-1].split(':')[0]; q = G.setdefault((how, '/'.join(p.split('.')[0].split('/')[:5])[:60]), [0, 0.0]); q[0] += 1; q[1] += b / GB; B.append((round(b / 2 ** 20, 1), how, p.split('.')[0]))
    x = X = None; B.sort(reverse=True); H = collections.defaultdict(lambda: [0, 0.0])
    for (h, _), (n, g) in G.items(): H[h][0] += n; H[h][1] += g
    R['pictures'] = dict(how={k: v for k, v in H.items()}, folders=sorted(([h, f] + q for (h, f), q in G.items()), key=lambda q: -q[3])[:30], biggest=B[:40]); yield


# Unreal's own lists.  The first ones stand in Epic's "Console Commands Reference" for 5.8; 'obj list' and memreport in Epic's page "Debugging and Optimizing Memory"; the rest is taken word for word from the engine's own file BaseEngine.ini (what memreport -full runs), so nothing is made up
OWN = ('gc.DumpMemoryStats', 'rhi.DumpMemory', 'rhi.DumpResourceMemory 80', 'r.DumpRenderTargetPoolMemory', 'r.DumpBufferPoolMemory', 'r.VT.DumpPoolUsage', 'obj list -alphasort')
def ini_commands():
    """the lines of [MemReportCommands] and [MemReportFullCommands]"""
    f = os.path.join(os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.engine_config_dir())), 'BaseEngine.ini'); L = []; on = False
    if not os.path.isfile(f): return L
    for l in open(f, encoding='utf-8', errors='replace'):
        l = l.strip()
        if l.startswith('['): on = l.lower() in ('[memreportcommands]', '[memreportfullcommands]')
        elif on and '=' in l and not l.startswith(';'): L.append(l.split('=', 1)[1].strip().strip('"'))
    return L
def logfile():
    d = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_log_dir())); L = [p for p in glob.glob(os.path.join(d, '*.log')) if 'backup' not in p]; return max(L, key=os.path.getmtime) if L else None
def lists(R):
    """runs the lists one a frame and cuts what they wrote out of Unreal's log"""
    f = logfile(); w = worlds()[0]; I = ini_commands(); R['ini'] = I; C = list(OWN)
    if '-llm' in SL.get_command_line().lower(): C.insert(0, 'DumpLLM')
    C += [c for c in I if re.match(r'(?i)obj list class=(StaticMesh|BodySetup|Texture2D|PCGGraph|StaticMeshComponent)\b', c)]; at = os.path.getsize(f) if f else 0; T = []
    for c in C:
        if time.time() - S['t0'] > MOST - 9.0: S['left'].append('list ' + c); continue
        t = time.time(); unreal.log('MEMLOOK >>> ' + c); SL.execute_console_command(w, c); T.append((c, round(time.time() - t, 2))); yield
    unreal.log('MEMLOOK >>> end'); R['took'] = T; t = time.time(); s = ''
    while time.time() - t < 4.0:          # the log is written by another thread
        yield
        if f:
            with open(f, 'rb') as h: h.seek(at); s = h.read().decode('utf-8', 'replace')
        if 'MEMLOOK >>> end' in s: break
    s = re.sub(r'(?m)^\[[\d.:-]+\]\[ *\d+\]', '', s); open(S['files'] + '.log', 'w', encoding='utf-8').write(s); R['obj'] = objects(s); yield
def objects(s):
    """the table of 'obj list': {class: {column: number}}; the columns are read from its own heading"""
    H = None; O = {}
    for l in s.splitlines():
        q = l.split()
        if len(q) > 3 and q[0] == 'Class' and q[1] == 'Count': H = q; continue
        if H and len(q) == len(H) and not q[0].replace('.', '').isdigit():
            try: O.setdefault(q[0], dict(zip(H[1:], (float(v.replace(',', '')) for v in q[1:]))))
            except ValueError: pass
        elif H and O and not q: H = None
    return O


# ---------------------------------------------------------------- the run
def _all(f):
    R = S['R']; R.update(word=S['word'], when=time.strftime('%Y-%m-%d %H:%M:%S'), before=memory(), engine=SL.get_engine_version(), command=SL.get_command_line()[:900], playing=playing(), map=worlds()[0].get_name(), faults=[]); R['vars'] = {v: SL.get_console_variable_string_value(v) for v in VARS}; p = ask_windows(f + '.others'); yield
    for step in (actors, game_actors, meshes, pictures, lists):
        S['step'] = step.__name__; t = time.time()
        try: yield from step(R)
        except Exception: R['faults'].append('%s: %s' % (step.__name__, traceback.format_exc()[-700:]))
        R.setdefault('seconds', {})[step.__name__] = round(time.time() - t, 1)
        if time.time() - S['t0'] > MOST: S['left'].append('after ' + step.__name__); break
    S['step'] = 'waiting for Windows'; t = time.time()
    while p is not None and p.poll() is None and time.time() - t < 12.0: yield
    if p is not None:
        try: R['others'] = others(f + '.others')
        except Exception as e: R['faults'].append('others: %r' % e)
        try: os.remove(f + '.others')
        except OSError: pass          # PowerShell still holds it: a small text file stays behind
    R['after'] = memory(); R['left_out'] = list(S['left']); R['all_seconds'] = round(time.time() - S['t0'], 1); json.dump(R, open(f + '.json', 'w', encoding='utf-8'), indent=1, default=str); open(f + '.txt', 'w', encoding='utf-8').write(table(R)); S['step'] = 'READY'
def _tick(dt):
    t = time.time()
    try:
        while time.time() - t < SLICE: next(S['gen'])
    except StopIteration: _stop()
    except Exception: S['step'] = 'FAULT ' + traceback.format_exc()[-900:]; unreal.log_warning(S['step']); _stop()
def _stop():
    if S['h'] is not None: unreal.unregister_slate_post_tick_callback(S['h'])
    S['h'] = S['gen'] = None
def go(word='look', playing=False):
    if S['h'] is not None: print('it is still at work: ' + S['step']); return
    if globals()['playing']() and not playing: print('somebody is playing: not started'); return
    os.makedirs(OUT, exist_ok=True); w = re.sub(r'\W+', '_', word); S.update(word=w, t0=time.time(), R={}, step='start', left=[], files=os.path.join(OUT, '%s_%s' % (w, time.strftime('%m%d_%H%M%S')))); S['gen'] = _all(S['files']); S['h'] = unreal.register_slate_post_tick_callback(_tick); print('started: ' + S['files'])
def stop(): _stop(); S['step'] = 'stopped'; print('stopped')
def state():
    print('%s  %.0f s' % (S['step'], time.time() - S['t0']))
    if S['step'] == 'READY': print(open(S['files'] + '.txt', encoding='utf-8').read()[:3800])


# ---------------------------------------------------------------- the table one reads
def table(R):
    b, o = R['before'], R.get('others') or {}; L = []; P_ = L.append; rest = b['used'] - b['unreal']; f = lambda v: format(int(v), ',')
    P_("MEMORY  '%s'  %s  %s  %s   (looked for %s s)" % (R['word'], R['when'], R.get('map'), 'WHILE PLAYING' if R.get('playing') else 'no game running', R.get('all_seconds')))
    P_('Windows can hand out %.1f GB, has promised %.1f, LEFT %.1f.   RAM %.1f, free %.1f' % (b['limit'], b['used'], b['left'], b['ram'], b['ram_free'])); P_('  this Unreal %.1f GB promised (most so far %.1f), %.1f of it in the RAM;   everything else %.1f GB' % (b['unreal'], b['unreal_peak'], b['unreal_ram'], rest)); P_('  after looking: left %.1f, this Unreal %.1f' % (R['after']['left'], R['after']['unreal']))
    if o:
        S_ = sum(q[1] for q in o['programs']); P_('\nPROGRAMS (GB promised / GB in the RAM / how many)'); [P_('  %6.2f %6.2f %4d  %s' % (q[1], q[2], q[3], q[0])) for q in o['programs'][:22]]; P_('  all programs together %.1f GB; the other %.1f GB are held by Windows itself, the graphics driver and shared memory (Windows: %.1f + %.1f)' % (S_, b['used'] - S_, b['kernel_paged'], b['kernel_nonpaged']))
        P_('PAGE FILE  managed by Windows: %s   file, MB now, MB used, most used: %s   own setting: %s   drives (GB, free): %s' % (o.get('automatic'), o.get('pagefile'), o.get('pagesetting'), ['%s %.0f, %.0f' % tuple(q) for q in o.get('drives') or []])); P_('GRAPHICS MEMORY (GB)'); [P_('  %6.2f  %s' % (v, p)) for p, v in (o.get('counters') or [])[:14]]
    m = R.get('meshes')
    if m:
        P_('\nMESHES in the memory: %d, %d with Nanite.  Nanite triangles %s.  Ordinary nets beside them: %s triangles, %s corners = %.2f GB worked out, once in the RAM and once on the graphics card' % (m['n'], m['nanite'], f(m['nanite_tri']), f(m['net_tri']), f(m['net_corners']), m['net_gb'])); P_('  GB (once)  meshes  Nanite triangles   net triangles   folder'); [P_('  %8.3f %7d %17s %15s   %s' % (q[5], q[1], f(q[3]), f(q[4]), q[0])) for q in m['folders'][:22]]; P_('  the biggest nets:'); [P_('  %10s of %11s  %6.1f MB  %s %s  %s' % (f(t), f(n), g, 'Nanite' if on else 'plain ', sh, p.split('/')[-1])) for t, n, g, on, sh, tg, p in m['biggest'][:12]]
    if R.get('kinds'):
        P_('\nTHINGS: %d in the map, %d in the memory; %d of those should only come near the player (brought in by a script or by hand)' % (R['in_map'], R['loaded'], R['brought_in'])); P_('  in the map  always there  in the memory  brought in   kind'); [P_('  %10d %13d %14d %11d   %s' % (q[1], q[2], q[3], q[4], q[0])) for q in R['kinds'][:26]]
        P_('\nPLACED PIECES in the memory: %s in %s parts of %s volumes, %s of them solid' % tuple(f(sum(q[i] for q in R['pieces'])) for i in (3, 2, 1, 4))); [P_('  %10s pieces %7s parts %5s volumes %10s solid   %s' % (f(q[3]), f(q[2]), f(q[1]), f(q[4]), q[0])) for q in R['pieces'][:14]]
    if R.get('game'): P_("\nTHE GAME'S OWN COPY: %d things" % R['game']['things']); [P_('  %10s pieces %7s parts %5s volumes   %s' % (f(q[3]), f(q[2]), f(q[1]), q[0])) for q in R['game']['pieces'][:12]]
    x = R.get('pictures')
    if x: P_('\nPICTURES, full size: ' + ', '.join('%s %d = %.2f GB' % (k, v[0], v[1]) for k, v in x['how'].items())); [P_('  %7.1f MB %-9s %s' % q) for q in x['biggest'][:12]]
    O = R.get('obj') or {}
    if O:
        c = next((k for k in ('ResExcKB', 'ResExcKBytes') if k in next(iter(O.values()))), None); g = lambda q: q.get(c, 0.0) + q.get('MaxKB', q.get('NumKB', 0.0)); P_("\nUNREAL'S OWN LIST by class (GB: the things themselves + what only they hold)"); [P_('  %7.3f GB %8d  %s' % (g(q) / 2 ** 20, q.get('Count', 0), n)) for n, q in sorted(O.items(), key=lambda q: -g(q[1]))[:26]]; P_('  together %.2f GB' % (sum(g(q) for q in O.values()) / 2 ** 20))
    P_('\nSETTINGS ' + '  '.join('%s=%s' % (k, v if v != '' else '(unknown here)') for k, v in R['vars'].items())); P_('TIME %s  lists %s' % (R.get('seconds'), R.get('took'))); P_('LEFT OUT %s   FAULTS %s' % (R.get('left_out') or 'nothing', R['faults'] or 'none')); return '\n'.join(L) + '\n'
def newest(word):
    L = sorted(p for p in glob.glob(os.path.join(OUT, re.sub(r'\W+', '_', word) + '_*.json')) if re.search(r'_\d{4}_\d{6}\.json$', p)); return json.load(open(L[-1], encoding='utf-8')) if L else None
def compare(a, b):
    """what changed between two looks (GB)"""
    A, B = newest(a), newest(b)
    if not A or not B: print('no look called', a if not A else b); return
    V = [('left', A['before']['left'], B['before']['left'])] + [(k, A['before'][k], B['before'][k]) for k in ('unreal', 'unreal_ram', 'ram_free')] + [('everything else', A['before']['used'] - A['before']['unreal'], B['before']['used'] - B['before']['unreal'])]
    if A.get('meshes') and B.get('meshes'): V += [('ordinary nets, once', A['meshes']['net_gb'], B['meshes']['net_gb']), ('meshes (number)', A['meshes']['n'], B['meshes']['n'])]
    if 'loaded' in A and 'loaded' in B: V += [('things in the memory (number)', A['loaded'], B['loaded']), ('brought in (number)', A['brought_in'], B['brought_in'])]
    print('%-32s %10s %10s %10s' % ('', a, b, 'change')); [print('%-32s %10.2f %10.2f %+10.2f' % (n, x, y, y - x)) for n, x, y in V]; O, Q = A.get('obj') or {}, B.get('obj') or {}; g = lambda q: (q.get('ResExcKB', 0.0) + q.get('MaxKB', 0.0)) / 2 ** 20
    for n in sorted(set(O) | set(Q), key=lambda n: -abs(g(Q.get(n, {})) - g(O.get(n, {}))))[:10]: print('  %-30s %10.3f %10.3f %+10.3f' % (n[:30], g(O.get(n, {})), g(Q.get(n, {})), g(Q.get(n, {})) - g(O.get(n, {}))))
