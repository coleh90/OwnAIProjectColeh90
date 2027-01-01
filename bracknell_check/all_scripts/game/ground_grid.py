"""A ray from the sky every 2 m: where would one fall through the ground?      Claude, 25 December 2026.     import ground_grid as t; t.go((x0,y0,x1,y1), step, out)
out: one byte a point (0 nothing, 1 landscape, 2 my own ground or homes, 3 something else), rows from y0 on; and the names of the pieces"""
import array, json, os, time, traceback, unreal
SL, V, TT, NO = unreal.SystemLibrary, unreal.Vector, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, unreal.DrawDebugTrace.NONE; S = dict(h=None, gen=None); K = {}
def kind(c):
    if c is None: return 0
    k = c.get_path_name(); q = K.get(k)
    if q is None:
        o = c.get_owner(); l = o.get_actor_label() if o else ''; q = 2 if l.startswith(('T4_', 'T4n_')) else 1 if isinstance(o, unreal.LandscapeProxy) else 3; K[k] = q
    return q
def run(box, step, out):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); M = set(); n = 0
    for c_ in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors_components():
        if isinstance(c_, unreal.StaticMeshComponent):
            m = c_.get_editor_property('static_mesh')
            if m is not None and m.get_path_name() not in M:
                M.add(m.get_path_name()); m.get_num_sections(0); n += 1
                if n % 20 == 0: yield
    t1 = time.time()
    while time.time() - t1 < 8.0: yield
    B = array.array('B'); nx = int((box[2] - box[0]) / step); ny = int((box[3] - box[1]) / step); Z = array.array('f')
    for j in range(ny):
        y = box[1] + (j + .5) * step
        for i in range(nx):
            x = box[0] + (i + .5) * step; h = SL.line_trace_single(w, V(x, y, 25000.0), V(x, y, -3000.0), TT, True, [], NO, True)
            if h: q = h.to_tuple(); B.append(kind(q[10])); Z.append(q[5].z)
            else: B.append(0); Z.append(-1.0)
        yield
    open(out + '.bin', 'wb').write(B.tobytes()); open(out + '_z.bin', 'wb').write(Z.tobytes()); json.dump(dict(box=box, step=step, nx=nx, ny=ny), open(out + '.json', 'w')); open(out + '.txt', 'a').write('DONE %d x %d, holes %d, landscape %d\n' % (nx, ny, sum(1 for q in B if q == 0), sum(1 for q in B if q == 1)))
def _tick(dt):
    t = time.time()
    try:
        while time.time() - t < .3: next(S['gen'])
    except StopIteration: stop()
    except Exception: open(S['log'], 'a').write('FAULT ' + traceback.format_exc()[-800:]); stop()
def stop():
    if S['h'] is not None: unreal.unregister_slate_post_tick_callback(S['h']); S['h'] = None
def go(box, step, out): S.update(gen=run(box, step, out), log=out + '.txt'); open(out + '.txt', 'w').write('started\n'); S['h'] = unreal.register_slate_post_tick_callback(_tick); print('started')
