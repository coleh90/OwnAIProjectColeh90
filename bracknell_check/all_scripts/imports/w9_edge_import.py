"""Brings the dense plants for the woods' edges in (windowless Unreal): 19 shapes, their leaf paints, and the plain colours of the little brick shelter.   Claude, 27 December 2026, for Project Bracknell.   NOT RUN YET."""
import os, time, json, traceback
B = r'C:\Town\Data\Incoming\Claude_2026-12-24'; LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9ed.txt'; F = B + r'\w3\edges'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Wood_edges_20261227'; AR = unreal.AssetRegistryHelpers.get_asset_registry(); AR.search_all_assets(True)
    if not E.does_directory_exist(H): E.make_directory(H)
    J = json.load(open(F + r'\edges.json')); need = {'M_Tree_Foliage_v2', 'SM_Tree_HolmOak_Broad_v3_a'} | {'MI_Tree_Bark_%s_v2' % v['bark'] for v in J['paints'].values()}; G = {}
    for cls in ('Material', 'MaterialInstanceConstant', 'StaticMesh'):
        for a in AR.get_assets_by_class(unreal.TopLevelAssetPath('/Script/Engine', cls), False):
            n = str(a.asset_name)
            if n in need: G.setdefault(n, []).append(str(a.package_name))
    miss = sorted(need - set(G)); say('found', {k: v[:2] for k, v in G.items()}, 'missing', miss)
    if miss: raise RuntimeError('without ' + ', '.join(miss))
    pick = lambda n: unreal.load_asset(sorted(G[n], key=lambda p: ('v3_special' not in p, p))[0]); par = pick('M_Tree_Foliage_v2'); like = pick('SM_Tree_HolmOak_Broad_v3_a'); ns = like.get_editor_property('nanite_settings'); PA = {}
    for sp, v in J['paints'].items():
        q = H + '/MI_T43_ed_' + sp
        if E.does_asset_exist(q): PA[sp] = unreal.load_asset(q); continue
        m = AT.create_asset('MI_T43_ed_' + sp, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, par)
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
        b = sm.get_bounding_box(); bark = pick('MI_Tree_Bark_%s_v2' % J['paints'][v['paint']]['bark']); sl = [str(k.get_editor_property('material_slot_name')) for k in sm.get_editor_property('static_materials')]
        for i, k in enumerate(sl): sm.set_material(i, PA[v['paint']] if 'oliage' in k else bark)
        sm.set_editor_property('nanite_settings', ns); E.save_asset(H + '/' + n, only_if_is_dirty=False); ok = abs(b.max.z - v['top']) < 6 and sorted(sl) == ['Bark', 'Foliage']; say(n, sm.get_num_triangles(0), 'of', v['tris'], 'top', round(b.max.z), 'want', round(v['top']), sl if not ok else 'fits', 'nanite', sm.get_editor_property('nanite_settings').get_editor_property('enabled'))
    rp = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface')          # plain colours for the brick shelter, as in w9_paints3
    for n, (c, r) in J['plain'].items():
        q = H + '/MI_T43_ed_' + n
        if E.does_asset_exist(q): continue
        m = AT.create_asset('MI_T43_ed_' + n, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, rp)
        for a, b in dict(GrainSize=.9, GrainTone=.12, Clouds=.25, GrainRelief=.12, Roughness=r, PatternOn=0.0, GrainRough=.2).items(): ML.set_material_instance_scalar_parameter_value(m, a, b)
        for a in ('Colour', 'Colour2'): ML.set_material_instance_vector_parameter_value(m, a, unreal.LinearColor(*c, 1.0))
        ML.update_material_instance(m); E.save_asset(q, False)
    say('plain colours', len(J['plain'])); say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
