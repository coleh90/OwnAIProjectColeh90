"""The parked cars with the new bodies of next/cars3 (windowless Unreal): body and glass of every kind come into a NEW folder under their old names, with the paints of the car that stands in the map now, and one copy for every colour the map uses.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET in Unreal.
Nothing of the old cars is touched: w9_cars3.go() changes which mesh the town's car pieces show, w9_cars3.back() changes it back."""
import os, time, json, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9c3.txt'; F = B + r'\w3\cars3'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Cars_20261227'; AR = unreal.AssetRegistryHelpers.get_asset_registry(); AR.search_all_assets(True)
    if not E.does_directory_exist(H): E.make_directory(H)
    J = json.load(open(F + r'\set.json')); OLD = {}
    for a in AR.get_assets_by_path('/Game/Bracknell_v3/Houses', True) or []:          # the cars that stand in the map: Houses_town.../Kit/SM_Car_...; the newest kit folder wins
        q = str(a.package_name); n = q.split('/')[-1]
        if n.split('__')[0] in J['meshes'] and '/Kit/' in q and (n not in OLD or q > OLD[n]): OLD[n] = q
    say('old car meshes in the kits', len(OLD)); slots = lambda sm: [str(k.get_editor_property('material_slot_name')) for k in sm.get_editor_property('static_materials')]
    def paints(sm): return {str(k.get_editor_property('material_slot_name')): k.get_editor_property('material_interface') for k in sm.get_editor_property('static_materials')}
    ui = unreal.FbxImportUI()          # the same settings as the town's importer (import_town_into_unreal r10, fbx_options): the files are in metres
    for k, v in (('import_mesh', True), ('import_as_skeletal', False), ('import_materials', False), ('import_textures', False), ('import_animations', False), ('create_physics_asset', False), ('automated_import_should_detect_type', False), ('mesh_type_to_import', unreal.FBXImportType.FBXIT_STATIC_MESH)):
        try: ui.set_editor_property(k, v)
        except Exception as e: say('no', k, str(e)[:60])
    s = ui.get_editor_property('static_mesh_import_data')
    for k, v in (('convert_scene', True), ('convert_scene_unit', True), ('force_front_x_axis', False), ('transform_vertex_to_absolute', True), ('bake_pivot_in_vertex', False), ('import_uniform_scale', 1.0), ('combine_meshes', True), ('auto_generate_collision', False), ('generate_lightmap_u_vs', False), ('remove_degenerates', False), ('build_nanite', False), ('vertex_color_import_option', unreal.VertexColorImportOption.REPLACE), ('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)):
        try: s.set_editor_property(k, v)
        except Exception as e: say('no', k, str(e)[:60])
    made = copies = 0; lack = []
    for n, v in sorted(J['meshes'].items()):
        if n not in OLD: say(n, 'is not in the map: left out'); continue
        old = unreal.load_asset(OLD[n]); P = paints(old); p = H + '/' + n
        if not E.does_asset_exist(p):
            t = unreal.AssetImportTask(); [t.set_editor_property(k, w) for k, w in (('filename', F + '\\' + v['file']), ('destination_path', H), ('destination_name', n), ('automated', True), ('save', False), ('replace_existing', False), ('options', ui))]; AT.import_asset_tasks([t])
            if not E.does_asset_exist(p): raise RuntimeError(n + ' did not come in under its name')
        sm = unreal.load_asset(p); b = sm.get_bounding_box(); got = (b.min.x, b.max.x, max(-b.min.y, b.max.y), b.min.z, b.max.z); bad = max(abs(x - y) for x, y in zip(got, v['box_cm']))
        if bad > 1.5: raise RuntimeError('%s came in the wrong size or the wrong way round: %s, wanted %s' % (n, [round(x, 1) for x in got], v['box_cm']))
        sl = slots(sm); miss = [k for k in sl if P.get(k) is None]
        if miss: lack.append((n, miss))
        for i, k in enumerate(sl):
            if P.get(k) is not None: sm.set_material(i, P[k])
        sm.set_editor_property('nanite_settings', old.get_editor_property('nanite_settings')); E.save_asset(p, only_if_is_dirty=False); made += 1
        say(n, sm.get_num_triangles(0), 'triangles, file', v['triangles'], '| slots', len(sl), 'as the old one' if sl == slots(old) else 'OTHER ORDER than the old one (paints go by name)', '| nanite', sm.get_editor_property('nanite_settings').get_editor_property('enabled'))
        for c in sorted(k for k in OLD if k.startswith(n + '__')):          # the colours: a copy with the old copy's paint in the slot cr_paint
            q = H + '/' + c
            if E.does_asset_exist(q): continue
            cm = E.duplicate_asset(p, q); pc = paints(unreal.load_asset(OLD[c])).get('cr_paint')
            if cm is None or pc is None: lack.append((c, ['no copy' if cm is None else 'cr_paint'])); continue
            for i, k in enumerate(slots(cm)):
                if k == 'cr_paint': cm.set_material(i, pc)
            E.save_asset(q, only_if_is_dirty=False); copies += 1
    say('meshes', made, 'colour copies', copies, '| paints missing:', lack)
    say('STOPPED paints missing' if lack else 'DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
