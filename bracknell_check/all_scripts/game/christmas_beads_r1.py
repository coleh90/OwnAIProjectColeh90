"""Fairy lights that stay visible from far away: every bead grows with the distance so that it is never smaller than about two pixels, and glows without taking light.     Claude, 26 December 2026
In an open editor:  import christmas_beads_r1 as b; b.run()          (new material in the Christmas folder; the three lamp materials get it as their parent)"""
import importlib, unreal
t = importlib.import_module('import_town_into_unreal_2026-12-25_r10')
HOME = '/Game/Bracknell_v3/Landmarks/Christmas_Lexicon_20261226'; EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
def parent():
    p = HOME + '/Materials/M_Xmas_Bead'
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    C = unreal.load_asset(HOME + '/MPC_Christmas'); M = AT.create_asset('M_Xmas_Bead', HOME + '/Materials', unreal.Material, unreal.MaterialFactoryNew()); n, s, w = t.node, t.scalar, t.wire
    t.setp(M, 'shading_model', unreal.MaterialShadingModel.MSM_UNLIT)
    col = t.vector(M, 'Colour', (1., .7, .4), -1100, 0); gd = s(M, 'GlowDay', 2.6, -1100, 200); gn = s(M, 'GlowDark', 30., -1100, 300)
    white = n(M, 'MaterialExpressionCollectionParameter', -1100, 400, collection=C, parameter_name='White'); dark = n(M, 'MaterialExpressionCollectionParameter', -1100, 500, collection=C, parameter_name='Dark')
    em = t.custom(M, 'return C * lerp(A, B, saturate(D)) * W;', 'CMOT_FLOAT3', ['C', 'A', 'B', 'D', 'W'], -500, 100, 'what the lamp gives')
    for src, pin, o in ((col, 'C', 'RGB'), (gd, 'A', ''), (gn, 'B', ''), (dark, 'D', ''), (white, 'W', '')): w(src, em, pin, o)
    t.to_property(em, 'MP_EMISSIVE_COLOR')
    pos = n(M, 'MaterialExpressionWorldPosition', -1100, 700, world_position_shader_offset=unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); cam = n(M, 'MaterialExpressionCameraPositionWS', -1100, 800); sub = n(M, 'MaterialExpressionSubtract', -850, 750); w(pos, sub, 'A', ''); w(cam, sub, 'B', '')
    nrm = n(M, 'MaterialExpressionVertexNormalWS', -1100, 900); k = s(M, 'Least', .00105, -1100, 1000); r = s(M, 'Own', 1.0, -1100, 1100)
    wpo = t.custom(M, 'return N * max(0.0, min(length(P) * K, 5.0) - R);', 'CMOT_FLOAT3', ['P', 'N', 'K', 'R'], -500, 800, 'never smaller than about two pixels')
    for src, pin in ((sub, 'P'), (nrm, 'N'), (k, 'K'), (r, 'R')): w(src, wpo, pin, '')
    t.to_property(wpo, 'MP_WORLD_POSITION_OFFSET'); t.finish_material(M, p, ('MATUSAGE_INSTANCED_STATIC_MESHES',)); return unreal.load_asset(p)
def run(glow=dict(Lamp_White=26.0, Lamp_Warm=22.0, Lamp_Red=12.0)):
    P = parent()
    for name, v in glow.items():
        p = HOME + '/Materials/MI_Xmas_' + name; i = unreal.load_asset(p); c = MEL.get_material_instance_vector_parameter_value(i, 'Colour'); d = MEL.get_material_instance_scalar_parameter_value(i, 'GlowDay')
        if i.get_editor_property('parent') != P: i.modify(); MEL.set_material_instance_parent(i, P)
        MEL.set_material_instance_vector_parameter_value(i, 'Colour', c); MEL.set_material_instance_scalar_parameter_value(i, 'GlowDay', d); MEL.set_material_instance_scalar_parameter_value(i, 'GlowDark', v); MEL.update_material_instance(i); print(name, [round(x, 2) for x in (c.r, c.g, c.b)], d, v, EAL.save_asset(p, only_if_is_dirty=False))
