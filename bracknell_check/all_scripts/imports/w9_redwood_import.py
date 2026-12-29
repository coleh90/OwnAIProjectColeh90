"""Brings the giant redwood in (windowless Unreal).   Claude, 27 December 2026"""
import unreal, os, time
W = r'C:\Town\Saved\Claude_2026-12-24\workers\w9f.txt'
def log(*a): open(W, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(map(str, a)) + '\n')
if os.path.exists(W): os.remove(W)
try:
    AR = unreal.AssetRegistryHelpers.get_asset_registry(); AR.search_all_assets(True); n = 'SM_Tree_Wellingtonia_v4_a'; D = '/Game/Bracknell_v3/Town_v4_3/Trees_20261227'; E = unreal.EditorAssetLibrary; src = None
    for a in AR.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', 'StaticMesh'), False):
        if str(a.asset_name) == 'SM_Tree_Cypress_Broad_v3_a': src = a.get_asset(); log('like', a.package_name)
    ui = unreal.FbxImportUI(); ui.set_editor_property('import_mesh', True); ui.set_editor_property('import_as_skeletal', False); ui.set_editor_property('import_materials', False); ui.set_editor_property('import_textures', False); ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH); s = ui.get_editor_property('static_mesh_import_data')
    for k, v in (('combine_meshes', True), ('auto_generate_collision', False), ('generate_lightmap_u_vs', False), ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS), ('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE), ('build_nanite', True)):
        try: s.set_editor_property(k, v)
        except Exception as e: log('no', k, str(e)[:60])
    t = unreal.AssetImportTask(); t.set_editor_property('filename', r'C:\Town\Data\Incoming\Claude_2026-12-24\w3\SM_Tree_Wellingtonia_v4_a.fbx'); t.set_editor_property('destination_path', D); t.set_editor_property('destination_name', n); t.set_editor_property('automated', True); t.set_editor_property('save', False); t.set_editor_property('replace_existing', True); t.set_editor_property('options', ui); unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    P = [str(p) for p in t.get_editor_property('imported_object_paths')]; log('in', P); sm = unreal.load_asset(D + '/' + n); b = sm.get_bounds(); log('half size', [round(v) for v in (b.box_extent.x, b.box_extent.y, b.box_extent.z)], 'like', [round(v) for v in (src.get_bounds().box_extent.x, src.get_bounds().box_extent.z)])
    M = {str(k.get_editor_property('material_slot_name')): k.get_editor_property('material_interface') for k in src.get_editor_property('static_materials')}; log({k: v.get_name() for k, v in M.items()})
    for i, k in enumerate(sm.get_editor_property('static_materials')): sm.set_material(i, M.get(str(k.get_editor_property('material_slot_name'))) or list(M.values())[min(i, len(M) - 1)])
    ns = src.get_editor_property('nanite_settings'); sm.set_editor_property('nanite_settings', ns)
    try: sm.get_editor_property('body_setup').set_editor_property('collision_trace_flag', src.get_editor_property('body_setup').get_editor_property('collision_trace_flag'))
    except Exception as e: log('no collision flag', str(e)[:80])
    try:
        e = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem); log('simple collisions of the pattern', e.get_simple_collision_count(src)); g = unreal.ScriptingCollisionShapeType.NDOP10_Z
    except Exception as x: log(str(x)[:80])
    E.save_asset(D + '/' + n, only_if_is_dirty=False); log('triangles', sm.get_num_triangles(0), [str(k.get_editor_property('material_interface').get_name()) for k in sm.get_editor_property('static_materials')]); log('DONE')
except Exception as e:
    import traceback; log('STOPPED', traceback.format_exc()[-600:])
