"""Paints for Opladen Way: worn red surfacing, lit bollards, sign blue, dark timber, buff tactile paving (windowless).   Claude, for Project Bracknell, 27 December 2026.   NOT RUN YET.   Needs M_T43_Worn_line (stage 'lines') first."""
import os, time, traceback
LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9op.txt'
if os.path.exists(LOG): os.remove(LOG)
def say(*a): open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
try:
    import unreal
    E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); H = '/Game/Bracknell_v3/Town_v4_3/Opladen_Way_20261227'; worn = unreal.load_asset('/Game/Bracknell_v3/Town_v4_3/Coral_Reef_lines_20261227/M_T43_Worn_line'); par = unreal.load_asset('/Game/Bracknell_v3/Landmarks/CoralReef_full_20261226/Materials/M_Reef_Surface')
    if worn is None or par is None: raise Exception('a parent paint is missing: %s %s' % (worn, par))
    if not E.does_directory_exist(H): E.make_directory(H)
    def inst(nm, parent, scal, vec):
        q = H + '/MI_T43_op_' + nm; new = not E.does_asset_exist(q)
        i_ = AT.create_asset('MI_T43_op_' + nm, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()) if new else unreal.load_asset(q); ML.set_material_instance_parent(i_, parent)
        for a, b in scal.items(): ML.set_material_instance_scalar_parameter_value(i_, a, b)
        for a, c in vec.items(): ML.set_material_instance_vector_parameter_value(i_, a, unreal.LinearColor(*c, 1.0))
        ML.update_material_instance(i_); E.save_asset(q, False); say(nm, 'made' if new else 'set again')
    U = (.050, .048, .046); inst('red', worn, dict(Worn=.33), dict(Colour=(.082, .016, .015), Under=U)); inst('redworn', worn, dict(Worn=.455), dict(Colour=(.125, .040, .034), Under=U))
    for nm, c, rough in (('yellow', (.52, .27, .010), .35), ('white', (.42, .41, .38), .4), ('blue', (.010, .052, .235), .3), ('timber', (.040, .030, .022), .85), ('tactile', (.225, .180, .120), .85)):
        inst(nm, par, dict(GrainSize=.9, GrainTone=.12, Clouds=.25, GrainRelief=.12, Roughness=rough, PatternOn=0.0, GrainRough=.2), dict(Colour=c, Colour2=c))
    say('DONE')
except Exception: say('STOPPED', traceback.format_exc()[-1500:])
