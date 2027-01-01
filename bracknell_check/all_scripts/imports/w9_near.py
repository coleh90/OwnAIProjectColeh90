"""Lists every triangle near a few spots, for mending small gaps (27 December 2026).   Claude, for Project Bracknell"""
import unreal, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w1'), os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import w9_put as w9, cuts_r1 as cr
def near(B, out, skip=('Sky', 'Landscape', 'Cloud'), top=None):
    """B = {name: (x0, y0, x1, y1)} in world cm; writes out_<name>.json and says which actors were read"""
    t = time.time()
    for n, b in B.items():
        want = {}
        for a in w9.ea().get_all_level_actors():
            if not isinstance(a, unreal.StaticMeshActor): continue
            l = a.get_actor_label()
            if any(s in l for s in skip): continue
            o, e = a.get_actor_bounds(False)
            if e.x > 1e6 or not (o.x - e.x < b[2] and o.x + e.x > b[0] and o.y - e.y < b[3] and o.y + e.y > b[1]): continue
            want[l] = [tuple(b)]
        print(n, len(want), 'actors', round(time.time() - t, 1)); cr.dump(want, HERE + r'\near_%s_%s.json' % (out, n)); print(n, 'done', round(time.time() - t, 1))
