"""The bodies of the cars that drive (Drive_20261225_r2, 50,000 to 63,000 triangles each) as Nanite meshes: up to 160 of them move about at once now, and Nanite draws only as much of each as one can see.   Windowless:  bodies_nanite.py go      Claude, 25 December 2026"""
import os, sys, time, traceback, unreal
P = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())); F = open(os.path.join(P, 'Saved', 'Claude_2026-12-24', 'workers', 'bodies_nanite.txt'), 'a', encoding='utf-8')
def say(s): F.write(time.strftime('%H:%M:%S ') + s + '\n'); F.flush()
try:
    D = '/Game/Bracknell_v3/Vehicles/Drive_20261225_r2'; E = unreal.EditorAssetLibrary; n = 0; L = [str(a).split('.')[0] for a in E.list_assets(D, recursive=True)]
    for a in sorted(q for q in L if q.split('/')[-1].startswith('SM_Drive_') and q.endswith('_body')):
        m = unreal.load_asset(a); s = m.get_editor_property('nanite_settings').copy(); was = s.enabled
        if not was:
            s.enabled = True
            for k, v in (('position_precision', 7), ('fallback_target', getattr(unreal.NaniteFallbackTarget, 'PERCENT_TRIANGLES')), ('fallback_percent_triangles', 1.0)):
                try: s.set_editor_property(k, v)
                except Exception as x: say('   %s: %s' % (k, str(x)[:100]))
            m.modify(); m.set_editor_property('nanite_settings', s); E.save_asset(a, only_if_is_dirty=False); n += 1
        q = m.get_editor_property('nanite_settings'); say('%s was %s now %s, %d triangles, slots %s' % (a.split('/')[-1], was, q.enabled, m.get_num_triangles(0), [str(x.get_editor_property('material_slot_name')) for x in m.get_editor_property('static_materials')][:8]))
    say('DONE %d of %d' % (n, len(L)))
except BaseException: say('STOPPED ' + traceback.format_exc()[-1500:])
F.close()
