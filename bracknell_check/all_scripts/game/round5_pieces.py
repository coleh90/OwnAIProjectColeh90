"""First part of round five: the new homes, ground pieces and unseen walking meshes of three sets, so many triangles at a time and then a fresh start of the editor (each mesh is worked out once when it is first loaded, and that memory only comes back when the editor closes: twice it had taken all there was, 25 Dec, 22:53 and 22:55).     Claude, 25 December 2026, for Project Bracknell.
In my second editor (render_jobs/round_job.py):   import round5_pieces as r; r.run()        r.state() ends with LEFT 0 when everything is in"""
import time, unreal, round3 as r3
m = r3.m; SETS = ('town16', 'town_n5', 'town15'); MOST = 3500000; S = dict(left=-1)
def pieces():
    m.in_new(); m.north(); A = m.labels(); Q = []; newer = set()
    for tag in SETS:
        m.S['tag'] = tag; t = m.town(); J = t.read_json(); p = m.px()
        for sub, D in (('Meshes', J['tiles']), ('Ground', J.get('ground', {}))):
            for k, q in sorted(D.items()):
                if not q['file'] or q.get('same') or not m.inside(q): continue
                if tag == 'town15' and k in newer: continue          # town16 has a newer one
                if tag == 'town16': newer.add(k)
                want = t.DEST + '/%s/%s' % (sub, k); a = A.get(p + '_' + k)
                if a is not None:
                    c = a.static_mesh_component.get_editor_property('static_mesh')
                    if c is not None and unreal.SystemLibrary.get_path_name(c).split('.')[0] == want: continue
                Q.append((q['triangles'], want, p + '_' + k, sub, q, a))
    Q.sort(key=lambda z: -z[0]); n = new = tris = 0; done = []
    for tr, want, lab, sub, q, a in Q:
        if tris and tris + tr > MOST: continue
        sm = unreal.load_asset(want)
        if sm is None: m.say('   not imported: ' + want); continue
        if a is None:
            a = m.stand(sm, lab, 'Town v4/' + ('Homes' if sub == 'Meshes' else 'Ground/' + q['kind'].capitalize()), q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm'], q.get('kind') != 'paint'); new += 1
            if q.get('kind') == 'walk': m.unseen(a)
        else: a.modify(); a.static_mesh_component.modify(); a.static_mesh_component.set_static_mesh(sm)
        tris += tr; n += 1; done.append(lab)
    m.save_some(); S['left'] = len(Q) - n; m.say('pieces: %d of %d put in (%d of them new), %d triangles; LEFT %d' % (n, len(Q), new, tris, S['left']))
JOBS = [pieces]
def run(): r3.run(JOBS)
def state(): r3.state(); print('LEFT %d' % S['left'])
