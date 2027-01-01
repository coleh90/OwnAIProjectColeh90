"""Clear glass for the landmarks in map v4.2: their panes were a quarter white paint (tint 0.8 at opacity 0.25), so shops and shelters looked milky by day.  New materials in a folder of their own, put on the things of this map only; the older maps keep theirs.   Claude, 26 December 2026
In an open editor with v4.2:  import clear_glass_r1 as g; g.run()     (saves nothing by itself: g.save())"""
import unreal, bracknell_map_r2 as m
HOME = '/Game/Bracknell_v3/Landmarks/Glass_v4_2_20261226'; KEEP = ('lx_etfe', 'cn_dot', 'bi_glassware', 'roofglass', 'shelterroof', 'bw_dark')          # films, printed dots, drinking glasses, roof sheets: these may be milky
TINT = (.030, .036, .036); OPACITY = .15
ML = unreal.MaterialEditingLibrary; E = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
def clear(i):
    p = i.get_path_name().split('.')[0]; n = p.split('/')[-1]; f = p.split('/')[-3]; q = '%s/%s__%s' % (HOME, n, f)
    if E.does_asset_exist(q): return unreal.load_asset(q)
    if not E.does_directory_exist(HOME): E.make_directory(HOME)
    k = AT.create_asset(q.split('/')[-1], HOME, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(k, i); ML.set_material_instance_vector_parameter_value(k, 'Tint', unreal.LinearColor(*TINT, 1.0)); ML.set_material_instance_scalar_parameter_value(k, 'Opacity', OPACITY); ML.update_material_instance(k); E.save_asset(q, only_if_is_dirty=False); return k
def run():
    n = 0; K = set()
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not a.get_actor_label().startswith('T4_Place_') or not hasattr(a, 'static_mesh_component'): continue
        c = a.static_mesh_component; s = c.get_editor_property('static_mesh')
        for j, k in enumerate(s.get_editor_property('static_materials') if s else ()):
            i = c.get_material(j)
            if not isinstance(i, unreal.MaterialInstanceConstant) or '/Glass_v4_2_' in i.get_path_name(): continue
            if i.get_editor_property('parent').get_name() != 'M_LM_Glass' or any(q in i.get_name() for q in KEEP): continue
            a.modify(); c.modify(); c.set_material(j, clear(i)); n += 1; K.add(i.get_name())
    print('panes changed on %d places, %d kinds' % (n, len(K)))
def save(): m.S['tag'] = 'town19'; print('saved', m.save_some())
