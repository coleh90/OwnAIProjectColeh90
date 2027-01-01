"""Goes over every bridge and through every subway the way the walker does, without a picture: finds steps, holes, low ceilings and things in the way.   Claude, 25 December 2026.
In an editor with the map open:  import walk_test as t; t.run('.../walk_lines.json', '.../walk_result.json')"""
import json, unreal
TT = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; NO = unreal.DrawDebugTrace.NONE; SL = unreal.SystemLibrary; V = unreal.Vector
def ray(w, a, b):
    h = SL.line_trace_single(w, a, b, TT, True, [], NO, True)
    if not h: return None
    t = h.to_tuple(); c = t[10]; m = c.get_editor_property('static_mesh') if isinstance(c, unreal.StaticMeshComponent) else None
    return t[5], t[7], (m.get_name() if m else (c.get_class().get_name() if c else '?'))
def one(w, L, step=20.0, side=0.0):
    ax, ay = L['a']; bx, by = L['b']; d = ((bx - ax) ** 2 + (by - ay) ** 2) ** .5; ux, uy = (bx - ax) / d, (by - ay) / d; ax -= uy * side; bx -= uy * side; ay += ux * side; by += ux * side; n = int(d / step); out = []; z = None; e = L['ext'] * 100.0
    # the start: on the floor by the first mouth; go back from there to the outside, then walk the whole line
    zs = L['z0']; start = ray(w, V(ax + ux * e, ay + uy * e, zs + 120.0), V(ax + ux * e, ay + uy * e, zs - 300.0))
    if not start: return dict(id=L['id'], note='no floor at the first end', faults=[])
    order = [(i, -1) for i in range(int(e / step), -1, -1)] + [(i, 1) for i in range(int(e / step), n + 1)]; way = 0; prof = []
    for i, w_ in order:
        if w_ != way: z = start[0].z; way = w_; lx, ly = ax + ux * e, ay + uy * e
        x, y = ax + ux * step * i, ay + uy * step * i; g = ray(w, V(x, y, z + 45.0), V(x, y, z - 600.0))
        if not g: out.append((round(step * i / 100, 1), 'no ground')); continue
        dz = g[0].z - z
        if abs(dz) > 22.0: out.append((round((step * i) / 100, 1), 'step %+.0f cm' % dz, g[2]))
        if abs(x - lx) + abs(y - ly) > 1:
            f = ray(w, V(lx, ly, z + 72.0), V(x, y, z + 72.0))
            if f and abs(f[1].z) < .8: out.append((round(step * i / 100, 1), 'in the way at knee height', f[2]))
        z = g[0].z; c = ray(w, V(x, y, z + 40.0), V(x, y, z + 195.0))
        if c: out.append((round(step * i / 100, 1), 'only %.2f m high' % ((c[0].z - z) / 100), c[2]))
        lx, ly = x, y
        if w_ == 1: prof.append(round(z / 100, 2))
    return dict(id=L['id'], typ=L['typ'], len=L['len'], name=L['name'], faults=out, profile=prof[::5])
def run(src, dst, step=20.0):
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); R = []
    for L in json.load(open(src)):
        for side in (0.0, min(60.0, L['width'] * 25.0)):
            try: r = one(w, L, step, side); r['side'] = side; R.append(r)
            except Exception as e: R.append(dict(id=L['id'], error=repr(e)[:200], faults=[], side=side))
    json.dump(R, open(dst, 'w')); bad = [r for r in R if r['faults'] or r.get('note') or r.get('error')]; print('lines', len(R), 'with something', len(bad)); return R
