"""Smaller stand-ins for the town's ground.  Beside the Nanite mesh that is drawn, every ground piece carries an ordinary net with 40 % of its triangles, in the RAM and on the graphics card, for the whole town, all the time; nothing uses it (no collision, no distance field).  Here it goes down to 1 %.  What one sees is Nanite's own mesh and stays triangle for triangle.
Claude, 27 December 2026, for Project Bracknell.   NOT RUN IN UNREAL YET (tried with a pretend editor).
In the open editor:   import w9_mem_standins as s; s.plan('E488000_N167000')      a first trial: one square;   s.plan() all.   Writes mem\\standins.json, changes nothing
Then Unreal CLOSED, on the PC's own Python:   w9_mem_standins_night.py (starts w9_mem_standins_run.py without a window until all are done)
Unreal open again:   import w9_mem_standins as s; s.check()      then w9_mem_look, and pictures from the same places as before
Back:   in w9_mem_standins_night.py   night(back=True)      the old share for the same pieces."""
import json, os, re, sys, time
import unreal
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.append(HERE)
import w9_mem_look as look
PLAN = os.path.join(look.OUT, 'standins.json'); SOFT = ('Streets', 'Verges', 'Gardens', 'Forest', 'Paint')          # the folders that bracknell_map_r2.walkable() has made "only to be looked at"
LEAST = 1500          # triangles of a net from which on it is worth the work
def plan(only=''):
    """which meshes: worn only by ground pieces without collision, drawn by Nanite, with a net of more than 1,500 triangles that is more than a twentieth of the mesh"""
    t0 = time.time(); U = {}; keep = set()
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor): continue
        c = a.get_editor_property('static_mesh_component'); m = c.get_editor_property('static_mesh') if c else None
        if m is None: continue
        p = m.get_path_name().split('.')[0]; f = str(a.get_folder_path()); free = c.get_collision_enabled() == unreal.CollisionEnabled.NO_COLLISION and any(f == 'Town v4/Ground/' + q or f.startswith('Town v4/Ground/' + q + '/') for q in SOFT)
        if free: U.setdefault(p, a.get_actor_label(False))
        else: keep.add(p)          # somebody stands on it, or it is no ground: hands off
    L = []; why = dict(collision=0, plain=0, small=0, elsewhere=0); total = 0
    for p, l in sorted(U.items()):
        if only and only not in l: why['elsewhere'] += 1; continue
        if p in keep: why['collision'] += 1; continue
        m = unreal.find_asset(p); ns = m.get_editor_property('nanite_settings')
        if not ns.get_editor_property('enabled'): why['plain'] += 1; continue
        t, n = m.get_num_triangles(0), m.get_num_nanite_triangles()
        if t < LEAST or t < .05 * n: why['small'] += 1; continue
        total += t; L.append(dict(asset=p, label=l, net=t, nanite=n, share=round(ns.get_editor_property('fallback_percent_triangles'), 4), target=str(ns.get_editor_property('fallback_target')).split('.')[-1].split(':')[0]))
    m = ns = None; os.makedirs(look.OUT, exist_ok=True); json.dump(dict(made=time.strftime('%Y-%m-%d %H:%M:%S'), only=only, meshes=L), open(PLAN, 'w'), indent=0)
    print('stand-ins: %d meshes with %.2f million triangles in their nets; left alone: %s;  worked out: %.2f GB to gain (RAM and graphics card together);  %.1f s  -> %s' % (len(L), total / 1e6, why, 2 * .98 * total * (1.9 * 28 + 48) / 2 ** 30, time.time() - t0, PLAN)); return len(L)
def check():
    """after the night: every mesh of the plan as Unreal has it now"""
    J = json.load(open(PLAN)); ok = old = 0; bad = []; net = 0
    for q in J['meshes']:
        m = unreal.find_asset(q['asset'])
        if m is None: bad.append((q['asset'].split('/')[-1], 'not in the memory')); continue
        n, t = m.get_num_nanite_triangles(), m.get_num_triangles(0); net += t
        if abs(n - q['nanite']) > max(2, .001 * q['nanite']): bad.append((q['label'], 'Nanite %d, was %d' % (n, q['nanite'])))
        elif t > .1 * q['net'] + 400: old += 1
        else: ok += 1
    print('stand-ins: %d small now, %d still as before, nets together %.2f million triangles, NOT as expected: %s' % (ok, old, net / 1e6, bad[:6] or 'none')); return not bad and not old
