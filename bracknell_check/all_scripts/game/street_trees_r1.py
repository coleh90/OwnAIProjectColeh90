"""Brings the street forms of the trees in (the same trees with their low branches off, for roads and pavements): new meshes only, in a folder of their own, with the materials that set b's trees have already.     Claude, 26 December 2026, for Project Bracknell.
In an open editor:   import street_trees_r1 as s; s.start()      a windowless editor does the work; log: Saved\\Claude_2026-12-24\\workers\\street_trees.txt"""
import json, os, subprocess, sys, time, traceback
import unreal
HERE = r'C:\Town\Data\Incoming\Claude_2026-12-24\unreal_scripts_r15'; SRC = r'C:\Town\Data\Incoming\Claude_2026-12-24\trees_v4_street'
DEST = '/Game/Bracknell_v3/Trees/Trees_v4_street_20261226'; MATS = '/Game/Bracknell_v3/Trees/Trees_v2b_20261224/Materials/'; MATS3 = '/Game/Bracknell_v3/Trees/Trees_v3_special_20261225/Materials/'
if HERE not in sys.path: sys.path.insert(0, HERE)
import workers_r1 as w
t = w.t; LOG = os.path.join(w.OUT, 'street_trees.txt')
def start(cores=6):
    a = '"%s" "%s" -run=pythonscript -script="%s street_trees_go" -nullrhi -corelimit=%d -unattended -nosplash -nopause -nosound -stdout -FullStdOutLogOutput -abslog="%s"' % (w.EXE, w.UPROJ, os.path.join(HERE, 'street_trees_r1.py').replace('\\', '/'), cores, os.path.join(w.OUT, 'street_trees_unreal.log'))
    print('started', subprocess.Popen(a, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000 | 0x00004000).pid)
def go():
    f = open(LOG, 'a', encoding='utf-8')
    def say(s): f.write(time.strftime('%H:%M:%S ') + s + '\n'); f.flush()
    try:
        S = json.load(open(os.path.join(SRC, 'tree_stats.json'))); t.make_folder(DEST + '/Meshes'); ui = t.fbx_options(combine=True); t0 = time.time(); made = bad = 0; say('%d street forms' % len(S))
        again = set(open(os.path.join(SRC, 'again.txt')).read().split()) if os.path.exists(os.path.join(SRC, 'again.txt')) else set()          # changed since: my own meshes of this folder, made anew
        for n in sorted(S, key=lambda n: S[n]['tris']):
            q = S[n]; p = DEST + '/Meshes/' + n
            if n in again and t.EAL.does_asset_exist(p): t.EAL.delete_asset(p); say('made anew: ' + n)
            if os.path.isfile(os.path.join(t.PROJECT, 'Content', *p[len('/Game/'):].split('/')) + '.uasset'): continue
            try:
                p = t.import_fbx(os.path.join(SRC, 'fbx', n + '.fbx'), DEST + '/Meshes', n, ui)[0]; sm = unreal.load_asset(p); b = sm.get_bounding_box(); want = q['top_m'] * 100
                if abs(b.max.z - want) > .02 * want or not -40 < b.min.z < -5: raise RuntimeError('it stands from %.0f to %.0f cm, wanted about -30 to %.0f' % (b.min.z, b.max.z, want))
                F_ = MATS3 if 'Maple' in q['species'] else MATS; M = {k: unreal.load_asset(F_ + 'MI_Tree_%s_%s_v2' % (k, q['species'])) for k in ('Bark',) + (() if q.get('winter') else ('Foliage',))}; L = []
                if None in M.values(): raise RuntimeError('its materials are not there: %s' % q['species'])
                for s in sm.get_editor_property('static_materials'): s = s.copy(); s.set_editor_property('material_interface', M[str(s.get_editor_property('material_slot_name'))]); L.append(s)
                sm.set_editor_property('static_materials', L, unreal.PropertyAccessChangeNotifyMode.NEVER); ns = sm.get_editor_property('nanite_settings').copy(); ns.enabled = True; t.setp(ns, 'shape_preservation', t.enum('NaniteShapePreservation', 'PRESERVE_AREA')); unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(sm, ns, apply_changes=True)
                k = t.triangles(sm); t.EAL.save_asset(p, only_if_is_dirty=False); made += 1; say('%-36s %7d triangles (file %7d), top %.1f m, %.0f s' % (n, k, q['tris'], b.max.z / 100, time.time() - t0)); g = sm.get_outermost(); sm = None; unreal.EditorLoadingAndSavingUtils.unload_packages([g])
            except Exception as e: bad += 1; say('FAILED %s: %s' % (n, str(e)[:300]))
            if made % 8 == 0: unreal.SystemLibrary.collect_garbage()
        say('DONE made %d, failed %d, warnings %d %s, %.0f s' % (made, bad, len(t.WARN), t.WARN[:3], time.time() - t0))
    except BaseException: say('STOPPED ' + traceback.format_exc()[-1500:])
    f.close()
if 'street_trees_go' in sys.argv: go()
