"""The boards on the platforms: the time and the next trains, off the same timetable and the same clock as the trains (the owner, 26 Dec 2026, 19:07; 20:23: the second and third train take turns in the bottom line; 27 Dec 2026, 05:10: finer symbols and letters).  Called by walk_r7 while the game runs.   Claude, for Project Bracknell"""
import json, os, unreal
W3 = os.path.join(r'C:\Town\Data\Incoming\Claude_2026-12-24', 'w3'); S = dict(world=None, D={}, m=[], wait=0.0)
def reset(): S.update(world=None, m=[], wait=0.0)
def tick(w, dt, clock):
    S['wait'] -= dt
    if S['wait'] > 0: return
    S['wait'] = .2
    if not S['D']:
        for n in ('martins_heron', 'bracknell'):
            f = os.path.join(W3, 'boards7_%s.json' % n)
            if os.path.exists(f): S['D'][n] = json.load(open(f, encoding='utf-8'))
    if S['world'] != w.get_path_name():
        S['world'] = w.get_path_name(); G = {}
        for a in unreal.GameplayStatics.get_all_actors_with_tag(w, 'T4Board'):
            tags = [str(t) for t in a.tags]; n = next((t for t in tags if t in S['D']), 'martins_heron'); k = next((t for t in tags if t in S['D'].get(n, {}).get('trains', {})), None); c = a.static_mesh_component
            if not k: continue
            for i in range(c.get_num_materials()):
                m0 = c.get_material(i)
                if m0 and 'Board7' in str(m0.get_name()):
                    m = c.create_dynamic_material_instance(i)
                    if m: m.set_scalar_parameter_value('Platform', float(S['D'][n]['plat'][k])); G.setdefault((n, k), []).append(m)
        S['m'] = [[n, k, L, None, None] for (n, k), L in G.items()]
    if not S['m']: return
    c = clock(w)
    if c is None: return
    c = float(c) % 86400.0; d = c + (86400.0 if c < 14400.0 else 0.0); now = unreal.GameplayStatics.get_time_seconds(w); sec = float(int(c))
    for q in S['m']:
        n, k, M, i0, s0 = q; L = S['D'][n]['trains'][k]
        if sec != s0:
            q[4] = sec
            for m in M: m.set_scalar_parameter_value('Clock', sec)
        i = next((i for i, t in enumerate(L) if t['s'] + 25 > d), len(L))
        if i != i0:
            q[3] = i; a, b, e = ((L[i + j] if i + j < len(L) else None) for j in range(3))
            for p, v in (('First', a['row'] if a else -1), ('Second', b['row'] if b else -1), ('Third', e['row'] if e else -1), ('Length', a['length'] if a else 8), ('ScrollStart', now)):
                for m in M: m.set_scalar_parameter_value(p, float(v))
def said(): return [(n, k, i, S['D'][n]['trains'][k][i] if i is not None and i < len(S['D'][n]['trains'][k]) else None) for n, k, M, i, s in S['m']]
