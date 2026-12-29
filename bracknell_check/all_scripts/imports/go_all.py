"""Puts the finished pieces into map v4.3 stage by stage, through the open editor's queue (Python of the PC, not Unreal's own).   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.
    import go_all as g;  g.run('lamps')   g.run('boards', 'stops')   g.state()   g.shots('stops')
Every stage looks first, stops at the first answer that is not as expected, and saves at its end (only my own v4.3 folders: damp_r1.save refuses when anything else is unsaved).  Nothing runs while somebody plays.
Order: lamps boards stops lines  bus1 (then next/busgate/things_bg.py with the dump in the cloud, commit busgate.json, busgate_cut.json)  bus2  sites (13 places, or site:crownwood ...)  medical1 (then cutfloor.py in the cloud, commit forest_end_cut.json)  medical2  woods  opladen (after lines)  buses2 (after opladen)  'in1:<places with commas>' (then next/insides/place/all_inside.py in the cloud, commit insides_cut.json)  'in2:<the same places>'  grass12 (after sites and insides)  -> back() gives the game back.   Log: Saved\\Claude_2026-12-24\\go_all.txt"""
import os, sys, time, json, re, math
P = os.environ.get('BRK_P') or r'C:\Town'; S_ = os.sep; B = S_.join((P, 'Data', 'Incoming', 'Claude_2026-12-24')); W = S_.join((P, 'Saved', 'Claude_2026-12-24')); W3 = B + S_ + 'w3'; Q = W + S_ + 'ueq'; LOG = W + S_ + 'go_all.txt'; DONE = W + S_ + 'go_all_done.json'
PRE = '''import sys, unreal, importlib
for q in %r:
    if q not in sys.path: sys.path.append(q)
assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'somebody is playing'
assert unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_name() == 'Bracknell_v4_3_Landscape2m', 'another map is open'
''' % [B + S_ + q for q in ('damp_v1', 'w1', 'w2', 'w3', 'render_jobs', 'unreal_scripts_r16')]
class Stop(Exception): pass
def say(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); print(s[:700], flush=True); open(LOG, 'a', encoding='utf-8').write(s + '\n')
def done(): return json.load(open(DONE)) if os.path.exists(DONE) else {}
def mark(k): d = done(); d[k] = time.strftime('%H:%M:%S'); json.dump(d, open(DONE, 'w'))
def state(): print(done()); print(open(LOG, encoding='utf-8').read()[-1500:] if os.path.exists(LOG) else 'no log yet')
def ue(name, code, wait=150, want=(), bad=(), pre=True, start=45):
    """one job in the open editor; want / bad: patterns that must / must not be in what it prints"""
    n = time.strftime('%Y%m%d_%H%M%S_') + str(int(time.time() * 1000) % 1000).zfill(3) + '_go_' + re.sub(r'\W+', '_', name) + '.py'; p = os.path.join(Q, 'in', n); open(p + '.tmp', 'w', encoding='utf-8').write((PRE if pre else '') + code); os.replace(p + '.tmp', p); o = os.path.join(Q, 'out', n + '.json'); t = time.time()
    while not os.path.exists(o):
        time.sleep(.15); go = time.time() - t
        if go > start and not os.path.exists(os.path.join(Q, 'out', n + '.started')):
            try: os.remove(p)          # it must not run on its own later
            except OSError: pass
            raise Stop('%s: the editor does not answer (is Unreal open?)' % name)
        if go > wait: raise Stop('%s: still running after %d s, look at %s' % (name, wait, n))
    time.sleep(.1); d = json.load(open(o, encoding='utf-8')); out = d['out'] + (d.get('err') or ''); say('  %-22s %5.1f s  %s' % (name, d['seconds'], ' | '.join(l for l in out.strip().splitlines())[-520:]))
    if not d['ok']: raise Stop(name + ': failed: ' + out[-900:])
    for q in want if isinstance(want, (tuple, list)) else (want,):
        if not re.search(q, out): raise Stop('%s: expected /%s/ in: %s' % (name, q, out[-900:]))
    for q in tuple(bad if isinstance(bad, (tuple, list)) else (bad,)) + (r'NOT cut', r'NOT replaced', r'look first'):
        if re.search(q, out): raise Stop('%s: /%s/ in: %s' % (name, q, out[-900:]))
    return out
def win(script, log, want=(), limit=420):
    """a windowless Unreal makes paints or meshes; its log says DONE or STOPPED"""
    f = os.path.join(W, 'workers', log + '.txt'); sys.path[:0] = [q for q in (B + S_ + 'render_jobs',) if q not in sys.path]; import windowless as wl
    if os.path.exists(f): os.replace(f, f[:-4] + '_before.txt')          # wl.run looks only at what is new in the log: an old one of the same length hid the word DONE (27 Dec, 17:13)
    ok = wl.run(os.path.join(W3, script), 'x', log, limit=limit, cores=8); s = open(f, encoding='utf-8', errors='replace').read() if os.path.exists(f) else ''; say('  %s: %s' % (script, ' | '.join(s.strip().splitlines()[-6:])[-420:]))
    if not ok or re.search(r'^\d\d:\d\d:\d\d STOPPED|^Traceback', s, re.M): raise Stop(script + ' did not finish: ' + s[-900:])          # the word DONE can stand in the source line of a traceback
    if re.search(r'pixel instructions 0\b', s): say('  (a windowless Unreal has no graphics card and counts 0: the open editor looks at the paints below)')
    for q in want if isinstance(want, (tuple, list)) else (want,):
        if not re.search(q, s): raise Stop('%s: expected /%s/ in its log' % (script, q))
def scan(*f):
    ue('look for new files', 'unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(%r, True); print("ok")' % [('/Game/Bracknell_v3/Town_v4_3/' + q) for q in f], want='ok')
    for q in f: compiled(q)
def compiled(folder, tries=14):
    """every own material of a folder must really be compiled in the open editor"""
    for i in range(tries):
        o = ue('paints compiled', """R = unreal.AssetRegistryHelpers.get_asset_registry(); L = sorted(str(a.package_name) for a in (R.get_assets_by_path('/Game/Bracknell_v3/Town_v4_3/%s', True) or []) if 'Material' == str(a.asset_class_path.asset_name)); print('own paints', len(L))
for p in L: m = unreal.load_asset(p); print('paint', p.split('/')[-1], unreal.MaterialEditingLibrary.get_statistics(m).get_editor_property('num_pixel_shader_instructions'))""" % folder); z = re.findall(r'paint (\S+) 0\b', o)
        if not z: return
        time.sleep(6)
    raise Stop('did not compile: %s' % z)
def save():
    """meshes that are still being built cannot be saved at once (27 Dec, 22:04: 41 of 216 were left): wait and save again"""
    for i in range(12):
        o = ue('save' if i == 0 else 'save again', 'import damp_r1 as d; d.save()', 400, want=r'saved True left \d+')
        if re.search(r'saved True left 0\b', o): return
        time.sleep(10)
    raise Stop('save: still something unsaved after two minutes: ' + o[-300:])
def free():
    """GB that Windows can still hand out (RAM and page file together); on another system: plenty"""
    if os.name != 'nt': return 99.
    import ctypes; F = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('tp', 'ap', 'tc', 'ac', 'tv', 'av', 'x')]
    M = type('M', (ctypes.Structure,), {'_fields_': F}); m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ac / 1e9
NEED = {'in2': 2., 'woods': 3., 'p27': 2., 'r27': 2., 'site': 2., 'again': 2.}          # GB that must be left before a stage starts; every other stage 2
def room(n):
    g, w = free(), NEED.get(re.split(r'[:0-9]', n)[0] if n[:3] not in ('in1', 'in2', 'p27', 'r27') else n[:3], 2.); say('  memory left %.1f GB' % g)
    if g < w: let_go(99.); g = free()
    if g < w: raise Stop('%s: only %.1f GB of memory left, %.0f wanted. Everything is saved: close Unreal, open it again (the owner\'s start file), then go on' % (n, g, w))
def light():
    """once for every session of Unreal: two switches that save memory unseen (next/memory); no fault if they are not there"""
    if not os.path.exists(os.path.join(W3, 'w9_mem_light.py')): return
    try: ue('memory switches', 'import w9_mem_light as l; l.on()', 200)
    except Stop as e: say('  (switches not set: %s)' % str(e)[:200])
def let_go(below=14.):
    """after a stage is saved: the volumes it brought into the editor leave the memory again; the game and the next stage bring them in themselves"""
    if free() > below or not os.path.exists(os.path.join(W3, 'w9_mem_unload.py')): return
    g = free()
    try: ue('let go', 'import w9_mem_unload as u; u.go()', 400, want=r'asked to let go|nothing to let go|NOT let go'); time.sleep(8); ue('let go, what is left', 'import w9_mem_unload as u; u.state()', 200); say('  memory %.1f -> %.1f GB' % (g, free()))
    except Stop as e: say('  (nothing let go: %s)' % str(e)[:200])
def first():
    os.makedirs(os.path.join(W, 'watch'), exist_ok=True); ue('nobody playing, right map', 'for k in [k for k in sys.modules if k.startswith(("w9_", "read_kit"))]: del sys.modules[k]          # changed scripts are read afresh\nimport damp_r1 as d; X = unreal.EditorLoadingAndSavingUtils; print("unsaved", [q.get_name() for q in list(X.get_dirty_map_packages()) + list(X.get_dirty_content_packages())][:6])')
OKM = r"missing[^\[]{0,20}\[\]"          # "missing: []"
# ---------------------------------------------------------------- the stages
def lamps():
    win('w9_lamp_paints.py', 'w9lp'); scan('Lamps_20261227'); L = 'import w9_lamps3 as l; '
    ue('lamps check', L + 'l.check()', want=(OKM, r'piece with the old lamps: T4_')); ue('lamps shapes', L + 'l.kit()', 400); ue('lamps platforms', L + 'l.station()', want=r'platform lamps \d+'); ue('lamps old ones out', L + 'l.old_out()', 300, want=r'faces found')
    for i in range(0, 40, 8): ue('lamps streets %d' % i, L + 'l.street(%d, %d)' % (i, i + 8), 400, want=r'squares done')
    ue('lamps lists', L + 'l.night()\nimport os, shutil\nR = %r\nif not os.path.exists(R + r"\\sky_r1_before_1227.py"): shutil.copy2(R + r"\\sky_r1.py", R + r"\\sky_r1_before_1227.py")\nshutil.copy2(%r, R + r"\\sky_r1.py"); print("sky script in")' % (B + S_ + 'unreal_scripts_r16', W3 + S_ + 'sky_r1_lamps.py'), want=(r'street lights \d{4,}', 'sky script in'))
    time.sleep(20); o = ue('lamps count', L + 'l.count()'); n = int(o.strip().split()[-1])
    if abs(n - 12319) > 40: raise Stop('lamps: %d counted, 12,061 and 258 cabinets expected' % n)
def boards():
    win('w9_board_paints.py', 'w9bp'); scan('Boards_20261227'); L = 'import w9_boards7 as b; '
    ue('boards check', L + 'b.check()', want=OKM); [ue('boards ' + n, L + c, 400) for n, c in (('frames', 'b.kit()'), ('stand', 'b.stand()'), ('faces', 'b.faces()'), ('old out Martins Heron', 'b.old_out("old")'), ('old out Bracknell', 'b.old_out("old_bs")'))]; ue('boards script', L + 'b.script()', want='reads the new boards script'); ue('boards look', L + 'b.look()')
def stops():
    win('w9_stop_paints.py', 'w9sp'); scan('Stops_20261227'); L = 'import w9_stops7 as s; '
    ue('stops check', L + 's.check()', want=(OKM, r'not found: \[\]', r'new posts made: True')); ue('stops shapes', L + 's.kit()', 500)
    for i in (0, 60, 120): ue('stops old ones out %d' % i, L + 's.old_out(%d, %d)' % (i, i + 60), 400, want=r'so far')
    ue('stops old names out', L + 's.names_out()', 300, want=r'names of the old flags out')
    for i in (0, 11, 22): ue('stops stand %d' % i, L + 's.stand(%d, %d)' % (i, i + 11), 500)
    ue('stops words', L + 's.words()', 400); ue('stops lights', L + 's.night()', want=r'lamps in shelters'); ue('stops keys', L + 's.script()', want=r'look closer'); time.sleep(20); ue('stops look', L + 's.look()', 200)
def lines():
    win('w9_reef_line_paint.py', 'w9rl'); scan('Coral_Reef_lines_20261227'); L = 'import w9_reef_lines as r; '; ue('lines check', L + 'r.check()', want=(r'paint True', r'car park True')); ue('lines old out', L + 'r.out()', 300, want=r'blue faces \d{4}'); ue('lines lay', L + 'r.lay()', 300)
NEAR = dict(crownwood=(-3343, 84915, 6926, 94063), forestpark=(49660, 66320, 56460, 76270), birchhill=(-116430, 132245, -105202, 141220), greathollands=(-244583, 53124, -235833, 63057), priestwood=(-202170, -193770, -196810, -187060), wildridings=(-188276, -34682, -181080, -24759), marketinn=(-109754, -103127, -106999, -99654), horsegroom=(-79900, -38600, -76520, -35770), easthampstead=(-167886, 32724, -163203, 36897), bullbrook=(13686, -139890, 17970, -133459), easths=(-138700, -6140, -133920, 1960), greenwood=(-438545, 307168, -433633, 310795), methodist=(-133350, -214292, -129720, -211260), whitegrove=(25447, -245080, 32554, -235805))
def inside(p, x, y, m=25.0):
    """is the point inside the outline or no more than m cm outside it"""
    c = False; j = len(p) - 1; near = False
    for i in range(len(p)):
        (ax, ay), (bx, by) = p[j], p[i]; dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy; t = 0 if q == 0 else max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / q)); near = near or math.hypot(ax + t * dx - x, ay + t * dy - y) < m
        if (ay > y) != (by > y) and x < (ax - bx) * (y - by) / (ay - by) + bx: c = not c
        j = i
    return c or near
WHOLE = dict(marketinn=('The_Market_Inn',))          # older hand-made models that a new place takes the place of
def old(s):
    """which faces of the town's plain blocks lie inside the new outlines (the cloud's sites/old.py without its library)"""
    f = os.path.join(W3, 'site_%s.json' % s); J = json.load(open(f)); N = json.load(open(os.path.join(W3, 'near_a_%s.json' % s))); G = [p for d in J.values() if isinstance(d, dict) and 'clear' in d for p in d['clear']]; X = [(min(q[0] for q in p) - 30, min(q[1] for q in p) - 30, max(q[0] for q in p) + 30, max(q[1] for q in p) + 30) for p in G]; gone = {}; R = []
    hit = lambda x, y: any(b[0] < x < b[2] and b[1] < y < b[3] and inside(p, x, y) for p, b in zip(G, X))
    for L, v in N.items():
        if any(w in L for w in WHOLE.get(s, ())): gone[L] = dict(asset=v['asset'], n=v['n'], gone={str(i): [] for i, k, p in v['tris']}); R.append('%s whole model out %d of %d' % (L, len(v['tris']), v['n'])); continue
        if 'Houses' not in L: continue
        g = {}; part = 0
        for i, k, p in v['tris']:
            n = [hit(q[0], q[1]) for q in p]
            if all(n): g[str(i)] = []
            elif any(n): part += 1
        if g or part: R.append('%s out %d partly inside, kept %d' % (L, len(g), part))
        if g: gone[L] = dict(asset=v['asset'], n=v['n'], gone=g)
    J['_gone'] = gone; json.dump(J, open(f, 'w')); say('  %s old block: %s' % (s, '; '.join(R) or 'nothing found')); return gone
def furniture(s, file, name):
    """street furniture on the map's own ground (the cloud's sites/stand_things.py; needs numpy)"""
    import numpy as np; N = json.load(open(os.path.join(W3, 'near_a_%s.json' % s))); G = []
    for L, v in N.items():
        if re.search(r'Verges|Streets|Paths|Paving|Drives|Car_park|Carpark|ground|Ground', L) and 'Paint' not in L: G += [p for i, k, p in v['tris']]
    G = np.array(G, float); A, C_, D = G[:, 0], G[:, 1], G[:, 2]; n = np.cross(C_ - A, D - A); up = np.abs(n[:, 2]) > .5 * np.linalg.norm(n, axis=1); A, C_, D = A[up], C_[up], D[up]; v0, v1 = C_[:, :2] - A[:, :2], D[:, :2] - A[:, :2]; d = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    def ground(x, y, z0):
        p = np.array([x, y]) - A[:, :2]
        with np.errstate(all='ignore'): a = (p[:, 0] * v1[:, 1] - v1[:, 0] * p[:, 1]) / d; b = (v0[:, 0] * p[:, 1] - p[:, 0] * v0[:, 1]) / d
        m = (a >= -1e-6) & (b >= -1e-6) & (a + b <= 1 + 1e-6); z = A[m, 2] + a[m] * (C_[m, 2] - A[m, 2]) + b[m] * (D[m, 2] - A[m, 2]); z = z[np.abs(z - z0) < 150]; return float(z.max()) if len(z) else None
    M = {}; none = []; dz = []
    for nm, (x, y), g, parts in json.load(open(os.path.join(W3, file))):
        z = ground(x * 100, y * 100, g * 100); e = 0. if z is None else z - g * 100; none += [nm] if z is None else []; dz.append(e)
        for k, v in parts.items(): M.setdefault(k, dict(t=[], uv=[])); M[k]['t'] += [[[a[0], a[1], round(a[2] + e, 2)] for a in t] for t in v['t']]; M[k]['uv'] += v['uv']
    f = os.path.join(W3, 'site_%s.json' % s); J = json.load(open(f)); J[name] = dict(parts=M, clear=[]); json.dump(J, open(f, 'w')); say('  %s %d pieces, moved by cm %.1f to %.1f, no ground under %s' % (name, len(dz), min(dz), max(dz), none))
def paints3():
    k = 'paints3:%d' % os.path.getmtime(os.path.join(W3, 'w9_paints3.py')) if os.path.exists(os.path.join(W3, 'w9_paints3.py')) else 'paints3'          # a newer script brings new colours; what exists is left alone
    if done().get(k): return
    win('w9_paints3.py', 'w9p3'); scan('Parades_20261227'); mark(k)
def site(s, again=False):
    """again: the mended file goes over the first one (same names in the map are replaced); the old block has gone the first time"""
    paints3(); L = 'import w9_site as w; '; ue(s + ' check', L + 'w.check([%r])' % s, want=r'not in the list \[\] no paint \[\]'); ue(s + ' what is there', 'import w9_near as n; n.near({%r: %r}, "a", skip=("Sky", "Landscape", "Cloud", "BRK", "Walk", "T4_Site_"))' % (s, NEAR[s]), 400, want=r'done')
    g = old(s)
    if s == 'crownwood': furniture(s, 'things_crownwood.json', 'Crown_Wood_things')
    if not g and not again: raise Stop(s + ': no old block found inside the new outline, look first')
    ue(s + ' stand', L + 'w.go(%r, %r)' % (s, 's%d' % (2 + len([q for q in done() if q.startswith('again:' + s)])) if again else 's1'), 600, want=r'kit volumes', bad=r'no paint'); time.sleep(6); ue(s + ' old windows out', L + 'w.pieces([%r][0])' % s, 300)
def newest_grass(v='_w11'):
    for d in ('grass_v1', 'unreal_scripts_r16'):          # the game looks for the newest grass picture first
        p = os.path.join(B, d, 'grass_r1.py'); s = open(p, encoding='utf-8').read()
        if "'%s'" % v in s: continue
        n, k = re.subn(r"\('_w(\d+)'", lambda m: "('%s', '_w%s'" % (v, m[1]), s, count=1)
        if k != 1: raise Stop('grass_r1.py: no list of versions in ' + d)
        q = p[:-3] + '_before_1227.py'; os.path.exists(q) or open(q, 'w', encoding='utf-8').write(s); open(p, 'w', encoding='utf-8').write(n)
    say('  grass_r1.py reads %s first' % v)
def grass12():
    """no grass through the new floors, forecourts and terraces (after the sites and the insides)"""
    win('w9_grass12_import.py', 'w9g12'); newest_grass('_w12')
def medical1(): L = 'import w9_forest_end as f; '; ue('surgery check', L + 'f.check()', want=OKM); ue('surgery what is there', L + 'f.dump()', 500, want=r'landscape \d+')
def medical2():
    L = 'import w9_forest_end as f; '; f = os.path.join(W3, 'forest_end_cut.json')
    if not os.path.exists(f): raise Stop('forest_end_cut.json is not there: cutfloor.py in the cloud first')
    ue('surgery stand', L + 'f.go()', 900, want=r'pieces'); ue('surgery floor cut', L + 'f.cut("f1")', 300); time.sleep(6); ue('surgery clear', L + 'f.clear()', 400); ue('surgery lamps', L + 'f.lamps()', want=r'59 lamps'); win('w9_grass11_import.py', 'w9g11')
    newest_grass()
def bus1():
    paints3(); L = 'import w9_busgate as g; '; ue('bus link check', L + 'g.check()', want=r'paints missing: \[\]'); ue('bus link what is there', L + 'g.near()', 900, want=r'done')
def bus2():
    L = 'import w9_busgate as g; '; f, n = os.path.join(W3, 'busgate_cut.json'), os.path.join(W3, 'near_a_busgate.json')
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(n): raise Stop('busgate_cut.json is missing or older than what was read from the map: things_bg.py in the cloud first')
    ue('bus link cut', L + 'g.cut()', 400, want=r'cut'); ue('bus link lay', L + 'g.lay()', 600, want=r'things'); ue('bus link old things out', L + 'g.take()', 400, want=r'taken out'); time.sleep(5); ue('bus link plants', L + 'g.plants()', 300, want=r'no mesh: \[\]'); win('w9_busgate_grass.py', 'w9bg'); newest_grass(); import shutil
    c = os.path.join(B, 'grass_v1', 'cells_E486_N169.bin'); k = c[:-4] + '_before_1227.bin'; os.path.exists(k) or shutil.copy2(c, k); shutil.copy2(os.path.join(W3, 'grass11b', 'cells_E486_N169.bin'), c); ue('bus link look', L + 'g.look()')
def woods():
    win('w9_edge_import.py', 'w9ed', limit=900); scan('Wood_edges_20261227'); L = 'import w9_edges as g; '; ue('woods check', L + 'g.check()', 300, want=r'shapes missing \[\]')
    for i in range(0, 48, 6): ue('woods edge %d' % i, L + 'g.stand(%d, %d)' % (i, i + 6), 900, want=r'squares of')
    for i in (0, 24): ue('woods ivy %d' % i, L + 'g.ivy(%d, %d)' % (i, i + 24), 600)
    for i in (0, 5): ue('woods north %d' % i, L + 'g.north(%d, %d)' % (i, i + 5), 600, bad=r'load a kit volume')
    ue('woods brick shelters', L + 'g.shelter()', 300, bad=r'paints missing'); time.sleep(60); ue('woods count', L + 'g.count()', 400, want=r'not as planned \{\}')
def opladen():
    if not done().get('lines'): raise Stop('Opladen Way: the stage lines first (its worn paint is the parent of the red)')
    win('w9_opladen_paints.py', 'w9op'); scan('Opladen_Way_20261227'); L = 'import w9_opladen as o; '; ue('Opladen check', L + 'o.check()', want=r'paints missing: \[\] \| lines not in the map: \[\]'); ue('Opladen cut', L + 'o.cut()', 900, want=r'cut done'); ue('Opladen lay', L + 'o.lay()', 900, want=r'laid'); ue('Opladen old bollards', L + 'o.take()', 300, want=r'taken out'); ue('Opladen look', L + 'o.look()')
def buses2():
    if not done().get('opladen'): raise Stop('buses2: the stage opladen first (its refuges are the reason)')
    win('buses_worker_c2.py', 'buses_c2', limit=5400); L = 'import w9_buses2 as bu; '; ue('buses, the moved day on', L + 'bu.on()', 900, want=r'Buses_day_c2'); ue('buses, walking script', L + 'bu.script()', want=r'places changed')
def inside_ready():
    """paints and shared pieces of all insides that the project has not yet; run again only when a file has changed since"""
    import glob; D = os.path.join(W3, 'insides'); f = os.path.join(W3, 'w9_inside_paints.py'); new = max([os.path.getmtime(q) for q in glob.glob(os.path.join(D, '*.json.gz')) + glob.glob(os.path.join(D, '*.png')) + ([f] if os.path.exists(f) else [])] or [0]); k = 'inside paints:%d' % new
    if k not in done(): win('w9_inside_paints.py', 'w9in', limit=900); scan('Insides_20261227'); mark(k)
    L = 'import w9_inside as w; '
    for f in sorted(glob.glob(os.path.join(D, '*kit*.json.gz'))):
        n = os.path.basename(f)[:-8]; k = 'kit:%s:%d' % (n, os.path.getsize(f))
        if k not in done(): ue('kit ' + n, L + 'w.kit(%r)' % n, 1500, want=r'meshes'); save(); mark(k)
def inside1(P):
    inside_ready(); L = 'import w9_inside as w; '
    o = ue('insides check', L + 'w.check(%r)' % P, 300); bad = [l for l in o.splitlines() if 'paints, missing' in l and ('missing []' not in l or 'without a mesh []' not in l)]
    if bad: raise Stop('insides: ' + ' | '.join(bad)[:900])
    ue('insides what is there', L + 'w.near(%r)' % P, 2400, want=r'near done')
def inside2(P):
    L = 'import w9_inside as w; '; f = os.path.join(W3, 'insides', 'insides_cut.json'); n = [os.path.join(W3, 'near_a_%s.json' % p) for p in P]
    if not os.path.exists(f) or os.path.getmtime(f) < max(map(os.path.getmtime, n)): raise Stop('insides_cut.json is missing or older than what was read from the map: all_inside.py in the cloud first')
    inside_ready(); k = 'cut:%d' % os.path.getmtime(f)
    live = [q for q in done() if q.startswith(('old:', 'p27', 'r27')) or q == 'shells']
    if k not in done() and live: raise Stop('insides: the cut list is new, and laying it goes back to the first faces of its pieces; later stages have cut some of them live already (%s): look first' % ', '.join(live)[:200])
    if k not in done(): ue('insides cut', L + 'w.cut_all("i%d")' % (len([q for q in done() if q.startswith('cut:')]) + 1), 900, want=r'cut'); save(); mark(k)
    for p in P:
        if 'in:' + p in done(): continue
        ue(p + ' stand', L + 'w.go(%r)' % p, 1200, want=r'pieces', bad=r'paints missing'); time.sleep(4); ue(p + ' old windows out', L + 'w.clear(%r)' % p, 400); ue(p + ' shelves', L + 'w.rows(%r)' % p, 600, want=r'no mesh: \[\]'); ue(p + ' lamps', L + 'w.lamps(%r)' % p, 300, want=r'lamps'); save(); mark('in:' + p)
    import old_shells as o; Q = ['in_' + p for p in P if 'in_' + p in o.insides()]          # whole old canopies, shelters and back wings that reach out of the new outline
    if Q and not o.run(sys.modules[__name__], *Q): raise Stop('insides: old blocks, see the lines above')
    time.sleep(20); ue('insides count', L + 'w.count()', 400, want=r'not as planned \{\}')
    f = os.path.join(W3, 'insides', 'spots.json')             # the key I in the game: from one inside to the next
    if os.path.exists(f): D_ = done(); q = [r for p_, r in json.load(open(f)) if 'in:' + p_ in D_]; json.dump(q, open(os.path.join(B, 'unreal_scripts_r16', 'inside_spots.json'), 'w')); say('  key I knows', len(q), 'places')
def glass():
    """clear panes in the shelters (after stops)"""
    if not done().get('stops'): raise Stop('glass: the stage stops first')
    L = 'import w9_stop_glass as g; '; ue('panes check', L + 'print("all as expected" if g.check() else "look first")', want='all as expected'); ue('panes', L + 'g.go()', 400, want=r'clear panes on \d+ kinds')
def rails():
    if not done().get('lamps'): raise Stop('rails: the stage lamps first (its paints, and their parent may be worn by instanced Nanite meshes only since then)')
    L = 'import w9_rails as r; '
    o = ue('rails check', L + 'r.check()', 300, want=r'paints missing: \[\] \| shapes not in the kit: \[\]'); n = int(re.search(r'squares to stand (\d+)', o)[1])
    ue('rails shapes', L + 'r.kit()', 600, want=r'kit done')
    for a in range(0, n, 8): ue('rails stand %d' % a, L + 'r.stand(%d, %d)' % (a, a + 8), 600, want=r'squares of')
    time.sleep(20); ue('rails count', L + 'r.count()', 300, want=r'not as planned \{\}')
def shells():
    """straight after in2: the plain old blocks whose roofs and long walls still stand in the 14 places of 27 December (next/walktest); each place keeps its own mark old:<place>"""
    if not any(q.startswith('cut:') for q in done()): raise Stop('shells: in2 first (its cut list goes back to the first faces of the pieces both of them touch)')
    import old_shells as o
    if not o.run(sys.modules[__name__]): raise Stop('shells: a place stopped, see the lines above; done places are saved')
STAGES = dict(shells=shells, rails=rails, glass=glass, bus1=bus1, bus2=bus2, lamps=lamps, boards=boards, stops=stops, lines=lines, medical1=medical1, medical2=medical2, woods=woods, opladen=opladen, buses2=buses2, grass12=grass12)
def more():
    """stages that helpers wrote in files of their own: a file with stages(module) is imported, any other is read in here and its functions without arguments are stages"""
    import glob; G = globals(); L = [(os.path.basename(os.path.dirname(q)) if os.path.dirname(q) != W3 else '', os.path.basename(q)[:-3]) for q in sorted(glob.glob(os.path.join(W3, '*_stage.py')) + glob.glob(os.path.join(W3, '*', '*_stage.py')))]
    for d, m in L:
        q = os.path.join(W3, d, m + '.py')
        if not os.path.exists(q): continue
        [sys.path.insert(0, x) for x in (W3, os.path.join(W3, d)) if x not in sys.path]
        try:
            c = open(q, encoding='utf-8').read()
            if re.search(r'^def stages\(', c, re.M): import importlib; STAGES.update(importlib.import_module(m).stages(sys.modules[__name__]))
            else: exec(compile(c, q, 'exec'), G); STAGES.update({k: G[k] for k in re.findall(r'^def (\w+)\(\)', c, re.M)})
        except Exception as e: print('stages of', m, 'not taken:', repr(e)[:300])
more()
_light = []
def run(*names, again=False):
    if not _light: _light.append(1); light()          # (this module is loaded afresh for every session)
    L = [q for n in names for q in (['site:' + s for s in NEAR] if n == 'sites' else [n])]          # 'again:birchhill' = the mended file over the first; a third time 'again:birchhill#2'
    for n in L:
        if done().get(n) and not again: say('STAGE', n, 'was done at', done()[n]); continue
        t = time.time(); say('STAGE', n)
        try: room(n); first(); site(n[5:]) if n.startswith('site:') else site(n[6:].split('#')[0], True) if n.startswith('again:') else inside1(n[4:].split(',')) if n.startswith('in1:') else inside2(n[4:].split(',')) if n.startswith('in2:') else STAGES[n](); save(); mark(n); say('STAGE %s DONE in %.0f s' % (n, time.time() - t)); let_go()
        except Stop as e: say('STAGE %s STOPPED: %s' % (n, e)); return False
        except Exception as e: import traceback; say('STAGE %s STOPPED: %s' % (n, traceback.format_exc()[-1500:])); return False
    return True
def back():
    """the game as the owner knows it, with the new scripts"""
    try: ue('game scripts again', '''import walk_r7; walk_r7.off()
for n in ('rain_r1', 'ride_r2', 'tour_r2', 'crownwood_r1', 'grass_r1', 'boards_r1', 'sky_r1', 'look_r1', 'walk_r7'):
    try: importlib.reload(importlib.import_module(n))
    except Exception as e: print('RELOAD', n, repr(e)[:200])
import walk_r7, watch_r1; walk_r7.on(); watch_r1.on(120); print('walking', walk_r7.S['h'] is not None, walk_r7.unreal is unreal)''', want=r'walking True True', bad=r'RELOAD'); return True
    except Stop as e: say('BACK STOPPED:', e); return False
def shots(name, L=None, limit=900):
    """pictures out of the running game -> watch\\go_<name>.jpg"""
    C = L or json.load(open(os.path.join(W3, 'go_cams.json')))[name]; f = W + S_ + 'shots_play.txt'
    try: ue('pictures ' + name, 'import shots_play as s; importlib.reload(s); s.go(%r, stay=False)' % (C,), want='started')
    except Stop as e: say('PICTURES STOPPED:', e); return None
    t = time.time(); s = ''
    while time.time() - t < limit:
        time.sleep(2); s = open(f, encoding='utf-8', errors='replace').read() if os.path.exists(f) else ''
        if re.search(r'DONE|NO GAME', s): break
    say('pictures', name, round(time.time() - t), 's', ' | '.join(l[9:] for l in s.splitlines() if 'picture' in l or 'FAULT' in l or 'NO GAME' in l)[-900:]); from PIL import Image, ImageDraw
    I = [(q['name'], os.path.join(W, 'shots', q['name'] + '.png')) for q in C]; I = [(n, p) for n, p in I if os.path.exists(p) and os.path.getmtime(p) > t - 5]; c = 2; w, h = 960, 540; R = Image.new('RGB', (c * w, h * ((len(I) + c - 1) // c or 1)))
    for i, (n, p) in enumerate(I): R.paste(Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS), (i % c * w, i // c * h)); ImageDraw.Draw(R).text((i % c * w + 8, i // c * h + 6), n, fill=(255, 255, 0))
    o = os.path.join(W, 'watch', 'go_%s.jpg' % name); R.save(o, quality=88); say('sheet', o, len(I), 'of', len(C)); return o
