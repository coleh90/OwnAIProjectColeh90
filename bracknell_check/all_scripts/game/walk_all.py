"""Walks every mapped road and path of the town the way the walker does, without a picture, and writes down where one would fall, bump into something or hit one's head.   Claude, 25 December 2026.
In my second editor with the map open:   import walk_all as t; t.go('.../walks.json', '.../walk_all.json')      goes on in slices, state in walk_all.txt"""
import json, os, time, traceback, unreal
TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NO = unreal.DrawDebugTrace.NONE; SL = unreal.SystemLibrary; V = unreal.Vector; STEP = 25.0
S = dict(h=None, gen=None, n=0, of=0, t=0.0)
def ray(w, a, b):
    h = SL.line_trace_single(w, a, b, TT, True, [], NO, True)
    if not h: return None
    t = h.to_tuple(); return t[5], t[7], t[10]
NAMES = {}
def name(c):
    if c is None: return '?'
    k = c.get_path_name(); n = NAMES.get(k)
    if n is None:
        m = c.get_editor_property('static_mesh') if isinstance(c, unreal.StaticMeshComponent) else None; o = c.get_owner(); n = (m.get_name() if m else c.get_class().get_name()) + ('' if o is None else '|' + o.get_actor_label()[:40]); NAMES[k] = n
    return n
def way(w, q):
    P = q['p']; out = []; z = q['z']; under = {}; pos = 0.0; ev = None; first = True; high = 45.0; lx = ly = lz = None
    def add(kind, v, c):
        n = name(c) if c is not None else ''
        for e in out[-4:]:
            if e[0] == kind and e[5] == n and pos - e[2] < 120.0: e[2] = pos; e[3] = v if abs(v) > abs(e[3]) else e[3]; e[4] += 1; return
        out.append([kind, pos, pos, v, 1, n, round(x), round(y), round(z)])
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        d = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5
        if d < 1: continue
        ux, uy = (bx - ax) / d, (by - ay) / d; s = 0.0
        while s < d:
            x, y = ax + ux * s, ay + uy * s
            if first: g = ray(w, V(x, y, z + 150.0), V(x, y, z - 500.0)); first = False
            else: g = ray(w, V(x, y, z + high), V(x, y, z - 600.0))
            if g is None: add('gap', 0.0, None); s += STEP; pos += STEP; lx = None; high = 150.0; continue
            nz = g[0].z; dz = nz - z
            if lx is not None:
                if abs(dz) > 22.0: add('step', round(dz), g[2])
                f = ray(w, V(lx, ly, z + 72.0), V(x, y, nz + 72.0))
                if f and abs(f[1].z) < .8: add('block', 72, f[2])
                else:
                    f = ray(w, V(lx, ly, z + 150.0), V(x, y, nz + 150.0))
                    if f and abs(f[1].z) < .8: add('head', 150, f[2])
            z = nz; c = ray(w, V(x, y, z + 40.0), V(x, y, z + 190.0))
            if c: add('low', round(c[0].z - z), c[2])
            n = g[2]; k = name(n); under[k] = under.get(k, 0) + 1; lx, ly = x, y; high = 45.0; s += STEP; pos += STEP
    return dict(id=q['id'], half=q['half'], hw=q['hw'], kind=q['kind'], name=q['name'], m=round(pos / 100, 1), ev=[[e[0], round(e[1] / 100, 1), round(e[2] / 100, 1)] + e[3:] for e in out], under=sorted(((v, k) for k, v in under.items()), reverse=True)[:4])
def run(src, dst, box=None):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); Q = json.load(open(src)); R = []
    if box: Q = [q for q in Q if box[0] <= q['p'][0][0] < box[2] and box[1] <= q['p'][0][1] < box[3]]
    S['of'] = len(Q)
    # the meshes are made ready in the background after a map has been opened: ask each one something that waits for it, then give the collisions a moment (25 Dec: the first walks found no ground in whole tiles)
    M = {}; n = 0
    for c_ in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors_components():
        if isinstance(c_, unreal.StaticMeshComponent):
            m = c_.get_editor_property('static_mesh')
            if m is not None and m.get_path_name() not in M:
                M[m.get_path_name()] = m.get_num_triangles(0) if hasattr(m, 'get_num_triangles') else m.get_num_sections(0); n += 1
                if n % 20 == 0: yield
    open(dst.replace('.json', '.txt'), 'a').write('%s %d meshes are ready\n' % (time.strftime('%H:%M:%S'), n)); t1 = time.time()
    while time.time() - t1 < 8.0: yield
    for i, q in enumerate(Q):
        S['n'] = i
        try: R.append(way(w, q))
        except Exception as e: R.append(dict(id=q['id'], error=traceback.format_exc()[-300:]))
        if i % 10 == 0: yield
        if i % 1000 == 999: open(dst.replace('.json', '.txt'), 'a').write('%s %d of %d ways, %.0f s\n' % (time.strftime('%H:%M:%S'), i + 1, len(Q), time.time() - S['t']))
    json.dump(R, open(dst, 'w'), separators=(',', ':')); open(dst.replace('.json', '.txt'), 'a').write('DONE %d ways, %.1f km, %.0f s\n' % (len(R), sum(r.get('m', 0) for r in R) / 1000, time.time() - S['t']))
def _tick(dt):
    t = time.time()
    try:
        while time.time() - t < .3: next(S['gen'])
    except StopIteration: stop()
    except Exception: open(S['log'], 'a').write('FAULT ' + traceback.format_exc()[-800:]); stop()
def stop():
    if S['h'] is not None: unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
def go(src, dst, box=None):
    S.update(gen=run(src, dst, box), t=time.time(), log=dst.replace('.json', '.txt')); open(S['log'], 'w').write('started %s\n' % time.strftime('%H:%M:%S')); S['h'] = unreal.register_slate_post_tick_callback(_tick); print('started')
