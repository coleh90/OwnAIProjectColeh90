"""Lowers the owner's landscape in map v4.3 where it stands above new floors, forecourts, roads and lake beds.   Open editor, nobody playing.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET in the real editor (tried against a pretend editor: next/land/fake_land.py).
    import w9_land as l;   l.check()   l.lower(dry=True)   l.lower(['sainsburys'], dry=False)   then, as a NEW job:  l.verify(['sainsburys'])     undo:  l.back(['sainsburys'], dry=False)  and  l.verify(['sainsburys'], before=True)
    l.pick(False) = the places where the landscape is not drawn (nothing to see), l.pick(True) = where it is drawn: lower those as a step of their own and look at them
Why: inside the town the landscape is not drawn (its material leaves it out), but it is still there to stand on: the walking script feels downwards from 1.4 m above the feet and stops at the first thing, so one floats over a floor that lies under it.
How: LandscapeProxy.editor_apply_spline ("Deform landscape using a given spline"), lower_heights only: one short straight spline along each row of landscape points (they stand 2 m apart), 1.2 m wide, so that it takes that row and no other.
     Every call is in Epic's Python pages for 5.8 (next/land/DOCS.md).  Only what is loaded is changed; a place whose landscape piece is not in this map is passed over.
Data: land\\land.json from the cloud (next/land/calc.py): for each place the rows [row, first column, last column, wanted stored height], points to feel before and after, and the old heights for back().
Undo: (1) back() raises every changed point to its old height again (raise_heights only);  (2) before the first change every landscape piece that will be touched is copied to Saved\\Claude_2026-12-24\\land_backup (copy them back with Unreal closed)."""
import json, math, os, shutil, time, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, 'land'); MAP = 'Bracknell_v4_3_Landscape2m'; FILE = 'land.json'          # l.FILE = 'land_all.json' takes every patch that was found (7,917 places) instead of the default 686
X0, Y0, STEP = -796100.0, -765100.0, 200.0          # world cm of landscape point (row 0, column 0); 2 m between points
TOL = 1.6                                           # cm: two steps of the stored height (0.78 cm each)
WIDTH, OVER = 120.0, 60.0                           # the spline's width, and how far it runs past the first and last point of a row (the next row and the next point are 200 away)
SL = unreal.SystemLibrary
def ea(): return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def world():
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); assert w.get_name() == MAP, w.get_name()
    assert not unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), 'somebody is playing'; return w
def data(names=None):
    J = json.load(open(os.path.join(D, FILE))); P = J['places']
    if names is not None:
        names = [names] if isinstance(names, str) else list(names); miss = [n for n in names if n not in P]
        if miss: raise RuntimeError('not in %s: %s' % (FILE, miss))
        P = {n: P[n] for n in names}
    return J, P
def pick(drawn=False):
    """the names of the places where the landscape is drawn (True: Coral Reef's rim, the town's last metre: a change shows there) or not drawn (False: invisible, only stood on)"""
    return [k for k, p in data()[1].items() if bool(p.get('drawn')) == drawn]
def state(): f = os.path.join(D, 'land_state.json'); return json.load(open(f)) if os.path.exists(f) else {}
def keep(S): json.dump(S, open(os.path.join(D, 'land_state.json'), 'w'))
def landscape():
    L = [a for a in ea().get_all_level_actors() if a.get_class().get_name() == 'Landscape']
    if len(L) != 1: raise RuntimeError('%d Landscape actors in the map, one expected' % len(L))
    return L[0]
def layers(L):
    """the landscape's edit layers: [(name, class, visible, locked)]; [] if it has none"""
    return [(str(q.get_name_bp()), q.get_class().get_name(), bool(q.get_editor_property('visible')), bool(q.get_editor_property('locked'))) for q in (L.get_edit_layers_bp() or [])]
def layer(L):
    """the one layer the heights are in; stops when there are several that count, because lowering one of them would not lower the sum by the same"""
    E = layers(L); on = [q for q in E if q[2]]
    if not E: return 'None'
    if len(on) != 1 or on[0][3]: raise RuntimeError('edit layers %s: exactly one visible, unlocked layer expected; look first' % E)
    return on[0][0]
def pieces():
    """the landscape pieces that are loaded: [(actor, x0, y0, x1, y1)]"""
    R = []
    for a in ea().get_all_level_actors():
        if a.get_class().get_name() in ('LandscapeStreamingProxy', 'Landscape'):
            o, e = a.get_actor_bounds(False)
            if e.x > 1.0: R.append((a, o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y))
    return R
def meshes():
    """every mesh and plant volume of the map with its box, read once for a job"""
    R = []
    for a in ea().get_all_level_actors():
        if isinstance(a, (unreal.StaticMeshActor, unreal.PCGVolume)): o, e = a.get_actor_bounds(False); R.append((a, o.x - e.x, o.y - e.y, o.x + e.x, o.y + e.y))
    return R
def others(b, M):
    """meshes over the place that a feeler must pass through"""
    return [q[0] for q in M if q[1] < b[2] and q[3] > b[0] and q[2] < b[3] and q[4] > b[1]]
def feel(w, x, y, z, skip):
    """the landscape's height at a point, or None when no landscape is there (other things in the way are passed through, eight at most)"""
    skip = list(skip)
    for _ in range(8):
        h = SL.line_trace_single(w, unreal.Vector(x, y, z + 3000.0), unreal.Vector(x, y, z - 3000.0), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, skip, unreal.DrawDebugTrace.NONE, True)
        if not h: return None
        q = h.to_tuple(); a = q[9]
        if a is None: return None
        if 'Landscape' in a.get_class().get_name(): return q[4].z
        skip.append(a)
    return None
def felt(w, p, M):
    sk = others(p['rect'], M); return [feel(w, q[0], q[1], q[2], sk) for q in p['points']]
def judge(p, Z):
    """'none' no landscape under the place; 'before' as the file has it; 'after' lowered as planned; 'other' neither"""
    got = [(q, z) for q, z in zip(p['points'], Z) if z is not None]
    if not got: return 'none', 0.0
    b = max(abs(z - q[2]) for q, z in got); a = max(abs(z - q[3]) for q, z in got); part = '' if len(got) == len(Z) else ' (felt at %d of %d points)' % (len(got), len(Z))
    return ('before' if b <= TOL else 'after' if a <= TOL else 'other') + part, min(a, b)
def check(names=None):
    """reads only.  Says whether the map's landscape is what the cloud reckoned with, place by place"""
    w = world(); J, P = data(names); L = landscape(); o = L.get_actor_location(); s = L.get_actor_scale3d(); r = L.get_actor_rotation(); E = layers(L); N = pieces()
    print('landscape', L.get_actor_label(), 'at', [round(o.x), round(o.y), round(o.z)], 'scale', [round(s.x, 2), round(s.y, 2), round(s.z, 2)], 'yaw', round(r.yaw, 3), '| expected for the cloud\'s numbers: scale [200, 200, 100], yaw 0, heights in the file')
    print('edit layers', E, '| pieces loaded', len(N), '| size of one m', sorted({round((q[3] - q[1]) / 100.0) for q in N if q[0].get_class().get_name() != 'Landscape'})[:4], '| drawn with Nanite', [L.get_editor_property('enable_nanite')])
    print('tools: spline', hasattr(unreal.LandscapeProxy, 'editor_apply_spline'), '| rail', hasattr(unreal, 'CameraRig_Rail'), '| patch plugin', hasattr(unreal, 'LandscapeTexturePatch'))
    try: print('layer to work in:', layer(L))
    except RuntimeError as e: print('LAYERS: look first:', e)
    S = state(); n = dict(before=[], after=[], none=[], other=[]); M = meshes()
    for k, p in P.items():
        v, d = judge(p, felt(w, p, M)); S[k] = dict(S.get(k, {}), seen=v, at=time.strftime('%H:%M:%S')); n[v.split(' ')[0]].append(k)
        if v.startswith('other') or '(' in v: print('  ', k, v, 'nearest %.1f cm' % d)
    keep(S); print('check: as the file %d | lowered already %d | no landscape there %d | NOT as the file %s' % (len(n['before']), len(n['after']), len(n['none']), n['other']))
    X = unreal.EditorLoadingAndSavingUtils; print('unsaved', [q.get_name() for q in list(X.get_dirty_map_packages()) + list(X.get_dirty_content_packages())][:6])
def backup(rects):
    """copies the files of the landscape pieces that will be touched, once; returns how many"""
    B = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))), 'Saved', 'Claude_2026-12-24', 'land_backup'); C = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())); n = 0; no = []
    os.makedirs(B, exist_ok=True); L = os.path.join(B, 'files.json'); F = json.load(open(L)) if os.path.exists(L) else {}
    for a, x0, y0, x1, y1 in pieces():
        if a.get_class().get_name() != 'Landscape' and not any(x0 < b[2] and x1 > b[0] and y0 < b[3] and y1 > b[1] for b in rects): continue
        g = a.get_package().get_name()
        if not g.startswith('/Game/'): no.append(g); continue
        f = os.path.join(C, *g[6:].split('/')) + '.uasset'
        if not os.path.exists(f): f = f[:-7] + '.umap'
        if not os.path.exists(f): no.append(g); continue
        t = os.path.join(B, g[6:].replace('/', '__') + os.path.splitext(f)[1])
        if not os.path.exists(t): shutil.copy2(f, t); F[t] = f; n += 1
    json.dump(F, open(L, 'w')); print('backup: %d files copied now, %d in all, in %s; no file of its own: %s' % (n, len(F), B, no[:3])); return len(F)
def rail():
    """a helper that owns a spline; never saved, taken away again by tidy()"""
    tidy(); a = ea().spawn_actor_from_class(unreal.CameraRig_Rail, unreal.Vector(0.0, 0.0, 0.0), unreal.Rotator(0.0, 0.0, 0.0), True); a.set_actor_label('T4_Land_helper'); return a, a.get_rail_spline_component()
def tidy():
    for a in ea().get_all_level_actors():
        if a.get_actor_label() == 'T4_Land_helper': ea().destroy_actor(a)
def stroke(L, sp, lay, i, j0, j1, u, up=False):
    """one row of points from column j0 to j1 down (or, for back(), up) to the stored height u"""
    y = Y0 + STEP * i; z = (u - 32768.0) * 0.78125; W = unreal.SplineCoordinateSpace.WORLD
    sp.set_spline_points([unreal.Vector(X0 + STEP * j0 - OVER, y, z), unreal.Vector(X0 + STEP * j1 + OVER, y, z)], W, True)
    sp.set_spline_point_type(0, unreal.SplinePointType.LINEAR, False); sp.set_spline_point_type(1, unreal.SplinePointType.LINEAR, True)
    L.editor_apply_spline(sp, WIDTH, WIDTH, 0.0, 0.0, 0.0, 0.0, 4, up, not up, None, lay)
def lower(names=None, dry=True, first=0, last=None, seconds=100.0):
    """dry=True only reports.  Else lowers rows first..last (counted over the places given, in their order) and says where it stopped, so that a long list can be done in several jobs"""
    w = world(); J, P = data(names); S = state(); seen = lambda k: str(S.get(k, {}).get('seen', 'not checked yet')); gone = [k for k in P if seen(k) == 'none']; P = {k: p for k, p in P.items() if seen(k) != 'none'}
    todo = [(k, r) for k, p in P.items() for r in p['runs']]; last = len(todo) if last is None else min(last, len(todo))
    if gone: print('passed over, no landscape there:', len(gone), gone[:6])
    if dry:
        for k, p in sorted(P.items(), key=lambda q: -q[1]['changed'])[:30]: print('  %-26s rows %4d points to lower %5d most %5.1f cm mean %5.1f | moves ground up to %.1f m outside the outline | %s%s' % (k, len(p['runs']), p['changed'], p['most'], p['mean'], p['reach_slope'], seen(k), ' | DRAWN there: look at it afterwards' if p.get('drawn') else ''))          # the thirty biggest
        print('dry run: %d places (%d where the landscape is drawn), %d rows, %d points would come down; nothing changed' % (len(P), sum(bool(p.get('drawn')) for p in P.values()), len(todo), sum(p['changed'] for p in P.values()))); return
    bad = [k for k in P if not seen(k).startswith(('before', 'after'))]
    if bad: raise RuntimeError('look first: check() has not found these as the file has them: %s' % bad[:8])
    L = landscape(); lay = layer(L)
    if first == 0: backup([p['rect'] for p in P.values()])
    a, sp = rail(); t = time.time(); n = first
    try:
        while n < last and time.time() - t < seconds:
            k, r = todo[n]; stroke(L, sp, lay, r[0], r[1], r[2], r[3]); n += 1
    finally: tidy()
    for k in P: S[k] = dict(S.get(k, {}), lowered=time.strftime('%H:%M:%S'))
    keep(S); print('lowered rows %d to %d of %d in %.0f s, layer %s; %s' % (first, n, len(todo), time.time() - t, lay, 'all rows done' if n >= len(todo) else 'go on with first=%d' % n))
def verify(names=None, before=False):
    """feels the points again (a NEW job, after the editor has had a moment): are they where the plan has them after lowering (before=True: where they were)"""
    w = world(); J, P = data(names); S = state(); bad = []; none = []; worst = 0.0; M = meshes()
    for k, p in P.items():
        Z = felt(w, p, M); got = [(q, z) for q, z in zip(p['points'], Z) if z is not None]
        if not got: none.append(k); continue
        d = max(abs(z - q[2 if before else 3]) for q, z in got); worst = max(worst, d); S[k] = dict(S.get(k, {}), verified=('before' if before else 'after') if d <= TOL else 'NOT', off=round(d, 1))
        if d > TOL: bad.append((k, round(d, 1)))
    keep(S); print('verify (%s): %d places felt, furthest off %.1f cm, no landscape there %d' % ('as before' if before else 'as planned', len(P) - len(none), worst, len(none)))
    print('verify: all as planned' if not bad else 'verify: NOT as planned %s' % bad[:10])
def back(names=None, dry=True, first=0, last=None, seconds=100.0):
    """raises every changed point to the height it had (one point a stroke: slow but exact)"""
    w = world(); J, P = data(names); todo = [(r[0], r[1] + c, u) for k, p in P.items() for r in p['old'] for c, u in enumerate(r[2])]; last = len(todo) if last is None else min(last, len(todo))
    if dry: print('dry run: %d points of %d places would go back up; nothing changed' % (len(todo), len(P))); return
    L = landscape(); lay = layer(L); a, sp = rail(); t = time.time(); n = first
    try:
        while n < last and time.time() - t < seconds:
            i, j, u = todo[n]; stroke(L, sp, lay, i, j, j, u, True); n += 1
    finally: tidy()
    S = state()
    for k in P: S[k] = dict(S.get(k, {}), back=time.strftime('%H:%M:%S'))
    keep(S); print('raised points %d to %d of %d in %.0f s; %s' % (first, n, len(todo), time.time() - t, 'all points back' if n >= len(todo) else 'go on with first=%d' % n))
