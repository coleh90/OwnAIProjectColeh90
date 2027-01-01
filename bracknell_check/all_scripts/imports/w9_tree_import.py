"""Brings three new evergreens in (windowless Unreal): a Leyland cypress, a holly tree, a cherry laurel, with leaf paints of their own.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET.   Made after w9_edge_import.py."""
import os, time, json, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9tr.txt'; F = B + r'\w3\trees'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Trees_20261227'; AR = unreal.AssetRegistryHelpers.get_asset_registry(); AR.search_all_assets(True); S3 = '/Game/Bracknell_v3/Trees/Trees_v3_special_20261225/'
    if not E.does_directory_exist(H): E.make_directory(H)
    J = json.load(open(F + r'\shapes.json')); par = unreal.load_asset(S3 + 'Materials/M_Tree_Foliage_v2'); like = unreal.load_asset(S3 + 'Meshes/SM_Tree_HolmOak_Broad_v3_a'); bark = {k: unreal.load_asset(S3 + 'Materials/MI_Tree_Bark_%s_v2' % k) for k in ('Lawson', 'HolmOak')}; miss = [n for n, a in dict(bark, parent=par, pattern=like).items() if a is None]
    if miss: raise RuntimeError('missing: ' + ', '.join(miss))
    PA = {}
    for sp, v in J['paints'].items():
        q = H + '/MI_T43_tr_' + sp
        if E.does_asset_exist(q): PA[sp] = unreal.load_asset(q); continue
        m = AT.create_asset('MI_T43_tr_' + sp, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, par)
        for a, b in (('ColorA', 'a'), ('ColorB', 'b'), ('SubsurfaceTint', 'sub')): ML.set_material_instance_vector_parameter_value(m, a, unreal.LinearColor(*v[b], 1.0))
        for a, b in (('InnerDarken', 'inner'), ('RootDarken', 'root'), ('Translucency', 'trans'), ('Roughness', 'rough')): ML.set_material_instance_scalar_parameter_value(m, a, v[b])
        ML.update_material_instance(m); E.save_asset(q, only_if_is_dirty=False); PA[sp] = m
    say('leaf paints', len(PA)); ui = unreal.FbxImportUI()
    for k, v in (('import_mesh', True), ('import_as_skeletal', False), ('import_materials', False), ('import_textures', False), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)): ui.set_editor_property(k, v)
    s = ui.get_editor_property('static_mesh_import_data')
    for k, v in (('combine_meshes', True), ('auto_generate_collision', False), ('generate_lightmap_u_vs', False), ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS), ('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE), ('build_nanite', True)):
        try: s.set_editor_property(k, v)
        except Exception as e: say('no', k, str(e)[:60])
    for n, v in J['shapes'].items():
        if E.does_asset_exist(H + '/' + n): say(n, 'is there already'); continue
        t = unreal.AssetImportTask(); [t.set_editor_property(k, w) for k, w in (('filename', F + '\\' + n + '.fbx'), ('destination_path', H), ('destination_name', n), ('automated', True), ('save', False), ('replace_existing', True), ('options', ui))]; AT.import_asset_tasks([t]); sm = unreal.load_asset(H + '/' + n)
        if not sm: raise RuntimeError(n + ' did not come in')
        b = sm.get_bounding_box(); sl = [str(k.get_editor_property('material_slot_name')) for k in sm.get_editor_property('static_materials')]
        for i, k in enumerate(sl): sm.set_material(i, PA[v['paint']] if 'oliage' in k else bark['Lawson' if v['paint'] == 'Leyland' else 'HolmOak'])
        ns = like.get_editor_property('nanite_settings').copy(); ns.enabled = True; ns.set_editor_property('fallback_target', unreal.NaniteFallbackTarget.AUTO); sm.set_editor_property('nanite_settings', ns)          # everything as the map's holm oak has it (leaves keep their area far away), switched on for certain; the stand-in net stays small
        if not sm.get_editor_property('nanite_settings').get_editor_property('enabled'): raise RuntimeError(n + ': Nanite did not go on')
        E.save_asset(H + '/' + n, only_if_is_dirty=False); ok = abs(b.max.z - v['top']) < 8 and sorted(sl) == ['Bark', 'Foliage']; say(n, sm.get_num_triangles(0), 'of', v['tris'], 'top', round(b.max.z), 'want', round(v['top']), sl if not ok else 'fits', 'nanite', sm.get_editor_property('nanite_settings').get_editor_property('enabled'), sm.get_num_nanite_triangles())
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
