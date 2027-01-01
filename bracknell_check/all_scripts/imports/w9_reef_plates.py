"""Coral Reef's slides: post collars that hang in the air (their posts are not in the model) taken out of a copy of our own; the owner's own piece stays as it is.   28 December 2026.   Claude
go()   makes the copy and lets map v4.3 use it.      back()   puts the owner's own piece back."""
import unreal, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.join(os.path.dirname(HERE), 'w2')) if p not in sys.path]
import cuts_r1 as cr, w9_patch as wp
E = unreal.EditorAssetLibrary; OLD = '/Game/Landmarks/CoralReef_v3_00b_tri/SM_CoralReef_v300_Slides'; NEW = wp.HOME + '/SM_Reef_Slides_r1'
def actor(names): return next((a for a in wp.ea().get_all_level_actors() if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.get_editor_property('static_mesh') and a.static_mesh_component.get_editor_property('static_mesh').get_path_name().split('.')[0] in names), None)
def swap(a, sm): c = a.static_mesh_component; ov = list(c.get_editor_property('override_materials')); a.modify(); c.modify(); c.set_static_mesh(sm); c.set_editor_property('override_materials', ov)
def go():
    wp.world(); t0 = time.time(); a = actor((OLD,)); assert a, 'the slides are not there or wear our copy already'; B = json.load(open(os.path.join(HERE, 'patches', 'reef_plates.json'))); tf = a.get_actor_transform()
    E.does_directory_exist(wp.HOME) or E.make_directory(wp.HOME)
    if E.does_asset_exist(NEW): E.delete_asset(NEW)
    sm = E.duplicate_asset(OLD, NEW); dm = cr.opened(sm); n = dm.get_triangle_count(); out = []; lo = min(b[4] for b in B) - 1; hi = max(b[5] for b in B) + 1
    for t in range(n):
        p = cr.b._v(cr.Q.get_triangle_positions(dm, t)); w = tf.transform_location(p[0])
        if not lo < w.z < hi: continue
        W = [w] + [tf.transform_location(q) for q in p[1:]]
        if any(all(b[0] - .6 < q.x < b[1] + .6 and b[2] - .6 < q.y < b[3] + .6 and b[4] - .6 < q.z < b[5] + .6 for q in W) for b in B): out.append(t)
    for t in sorted(out, reverse=True): cr.X.delete_triangle_from_mesh(dm, t)
    q = unreal.GeometryScriptCopyMeshToAssetOptions()
    for k, v in dict(enable_recompute_normals=False, enable_recompute_tangents=True, enable_remove_degenerates=False, replace_materials=False, apply_nanite_settings=False, emit_transaction=False, defer_mesh_post_edit_change=False, use_original_vertex_order=False, use_build_scale=False).items(): q.set_editor_property(k, v)
    r = cr.A.copy_mesh_to_static_mesh(dm, sm, q, cr.b._lod(unreal.GeometryScriptMeshWriteLOD)); E.save_loaded_asset(sm, only_if_is_dirty=False); swap(a, sm); print('collars', len(B), 'faces', n, 'out', len(out), str(r[1])[:40], round(time.time() - t0, 1), 's')
def back(): a = actor((NEW,)); a and swap(a, unreal.load_asset(OLD)); print('back', bool(a))
