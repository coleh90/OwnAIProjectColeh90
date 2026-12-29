"""The Lexicon at Christmas: the tree on Union Square, the lights over Braccan Walk, cabins and shooting star.  In the game they show only in winter (key L: 14 December).     Claude, 26 December 2026, for Project Bracknell.
In my hidden editor with the newest map open:   import christmas_r1 as c; c.run()    c.state()          new files only, in HOME; actors 'T4_Xmas_...' in the new map only
Files: Data/Incoming/Claude_2026-12-24/christmas (fbx, materials.json, placements.csv, tree_lights.csv), built by hand from photos that were only looked at; no names, no logos."""
import csv, importlib, json, os, time, unreal
import round3 as r3
m = r3.m; t = importlib.import_module('import_town_into_unreal_2026-12-25_r10')
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(os.path.dirname(HERE), 'christmas'); HOME = '/Game/Bracknell_v3/Landmarks/Christmas_Lexicon_20261226'; LAB = 'T4_Xmas_'; FOLD = 'Town v4/Christmas (winter only)'
EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools()
WHITE = 3.2          # sunlit white paper at exposure 0: what glows is given as a share of this (winter_r1 keeps 'White' right as the eye opens)
GLOWS = ('SM_Xmas_Tree_Lights', 'SM_Xmas_Tree_Star', 'SM_Xmas_Canopy_BraccanWalk', 'SM_Xmas_Curtain_EagleLane', 'SM_Xmas_Curtain_Arch', 'SM_Xmas_Icicles_3m', 'SM_Xmas_Red_Lamps', 'SM_Xmas_Shooting_Star')          # wires and beads: no Nanite (it would drop the beads), no shadow
SOLID = ('SM_Xmas_Tree_Box', 'SM_Xmas_Cabin_A', 'SM_Xmas_Cabin_B', 'SM_Xmas_Cabin_C', 'SM_Xmas_Bar', 'SM_Xmas_Stall_Big', 'SM_Xmas_Kiosk')          # one bumps into these


def collection():
    p = HOME + '/MPC_Christmas'
    if not EAL.does_asset_exist(p):
        c = AT.create_asset('MPC_Christmas', HOME, unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); L = []
        for n, v in (('White', WHITE * 2.0 ** -.35), ('Dark', 0.0)):
            q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', v); L.append(q)
        c.set_editor_property('scalar_parameters', L); EAL.save_asset(p, only_if_is_dirty=False)
    return unreal.load_asset(p)


def parent(two):
    """the same sums as in the helper's pictures: own shade of every board and spray in the vertex colours, lamplight on the parts themselves in the second UV channel"""
    n_ = 'M_Xmas_Two' if two else 'M_Xmas'; p = HOME + '/Materials/' + n_
    if EAL.does_asset_exist(p): return unreal.load_asset(p)
    C = collection(); M = AT.create_asset(n_, HOME + '/Materials', unreal.Material, unreal.MaterialFactoryNew()); n, s, w = t.node, t.scalar, t.wire
    if two: t.setp(M, 'two_sided', True)
    col = t.vector(M, 'Colour', (.5, .5, .5), -1100, 0); vc = n(M, 'MaterialExpressionVertexColor', -1100, 180); u0 = n(M, 'MaterialExpressionTextureCoordinate', -1100, 360, coordinate_index=0); u1 = n(M, 'MaterialExpressionTextureCoordinate', -1100, 460, coordinate_index=1)
    fol = s(M, 'Foliage', 0., -1100, 560); rough = s(M, 'Roughness', .6, -500, 420); met = s(M, 'Metallic', 0., -500, 520); gd = s(M, 'GlowDay', 0., -1100, 660); gn = s(M, 'GlowDark', 0., -1100, 760); lit = s(M, 'TakesLamplight', 0., -1100, 860)
    white = n(M, 'MaterialExpressionCollectionParameter', -1100, 960, collection=C, parameter_name='White'); dark = n(M, 'MaterialExpressionCollectionParameter', -1100, 1060, collection=C, parameter_name='Dark')
    base = t.custom(M, 'float a = 0.82 + 0.36 * R; float b = (0.55 + 0.45 * G) * (0.80 + 0.40 * R) * (0.80 + 0.45 * (1.0 - UV.y)); return C * lerp(a, b, F);', 'CMOT_FLOAT3', ['C', 'R', 'G', 'UV', 'F'], -700, 0, 'every board and every spray a little different')
    for src, pin, o in ((col, 'C', 'RGB'), (vc, 'R', 'R'), (vc, 'G', 'G'), (u0, 'UV', ''), (fol, 'F', '')): w(src, base, pin, o)
    em = t.custom(M, 'return C * lerp(GD, GN, D) * W + B * float3(1.0, 0.74, 0.42) * (U.x * K * lerp(0.1, 2.2, D) * W);', 'CMOT_FLOAT3', ['C', 'GD', 'GN', 'D', 'W', 'B', 'U', 'K'], -700, 700, 'lamps, and lamplight on what is near them')
    for src, pin, o in ((col, 'C', 'RGB'), (gd, 'GD', ''), (gn, 'GN', ''), (dark, 'D', ''), (white, 'W', ''), (base, 'B', ''), (u1, 'U', ''), (lit, 'K', '')): w(src, em, pin, o)
    for e, q in ((base, 'MP_BASE_COLOR'), (rough, 'MP_ROUGHNESS'), (met, 'MP_METALLIC'), (em, 'MP_EMISSIVE_COLOR')): t.to_property(e, q)
    t.finish_material(M, p, ('MATUSAGE_NANITE', 'MATUSAGE_INSTANCED_STATIC_MESHES')); return M


def instances():
    J = json.load(open(os.path.join(SRC, 'materials.json'), encoding='utf-8'))['materials']; out = {}
    for name, q in sorted(J.items()):
        p = HOME + '/Materials/MI_Xmas_' + name
        if EAL.does_asset_exist(p): out[name] = unreal.load_asset(p); continue
        i = AT.create_asset('MI_Xmas_' + name, HOME + '/Materials', unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, parent(q['two_sided'])); c = q['colour_linear']
        MEL.set_material_instance_vector_parameter_value(i, 'Colour', unreal.LinearColor(c[0], c[1], c[2], 1.0)); lamp = q['glow_on_screen_by_day'] > 0 or q['glow_on_screen_at_18'] > 0
        for k, v in (('Roughness', q['roughness']), ('Metallic', q['metallic']), ('GlowDay', q['glow_on_screen_by_day']), ('GlowDark', q['glow_on_screen_at_18']), ('TakesLamplight', 1.0 if q['takes_lamplight'] and not lamp else 0.0), ('Foliage', 1.0 if name == 'Foliage' else 0.0)): MEL.set_material_instance_scalar_parameter_value(i, k, float(v))
        MEL.update_material_instance(i); EAL.save_asset(p, only_if_is_dirty=False); out[name] = i
    return out


def bring():
    """materials and meshes, saved one by one"""
    for f in (HOME, HOME + '/Materials', HOME + '/Meshes'):
        if not EAL.does_directory_exist(f): EAL.make_directory(f)
    I = instances(); P = json.load(open(os.path.join(SRC, 'parts.json'), encoding='utf-8')); ui = t.fbx_options(combine=True); n = 0; odd = []
    for name, q in sorted(P.items()):
        p = HOME + '/Meshes/' + name
        if EAL.does_asset_exist(p): continue
        sm = unreal.load_asset(t.import_fbx(os.path.join(SRC, 'fbx', name + '.fbx'), HOME + '/Meshes', name, ui)[0]); L = []
        for k in sm.get_editor_property('static_materials'):
            k = k.copy(); s = str(k.get_editor_property('material_slot_name')).split('.')[0]
            if s in I: k.set_editor_property('material_interface', I[s])
            else: odd.append('%s: no material %s' % (name, s))
            L.append(k)
        sm.set_editor_property('static_materials', L); nan = name not in GLOWS
        t.set_nanite(sm, nan, t.enum('NaniteShapePreservation', 'PRESERVE_AREA') if name == 'SM_Xmas_Tree' else None, True, 6)
        b = sm.get_editor_property('body_setup')
        if name in SOLID and b is not None: b.modify(); b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        k = t.triangles(sm); n += 1
        if abs(k - q['triangles']) > .02 * q['triangles'] + 2: odd.append('%s: %d triangles, %d in the file' % (name, k, q['triangles']))
        EAL.save_asset(p, only_if_is_dirty=False); yield
    m.say('christmas: %d materials, %d meshes new of %d; odd: %s' % (len(I), n, len(P), odd[:6]))


def put():
    """124 things and 4 lamps into the map: always there, but hidden and without bodies until winter"""
    e = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); d = unreal.WorldPartitionBlueprintLibrary.get_actor_descs(); d = d[1] if isinstance(d, tuple) else d; there = {str(q.label) for q in d} | {a.get_actor_label() for a in e.get_all_level_actors()}; n = k = 0
    for i, r in enumerate(csv.DictReader(open(os.path.join(SRC, 'placements.csv'), encoding='utf-8'))):
        l = '%s%s_%03d' % (LAB, r['part'][8:], i)
        if l in there: k += 1; continue
        f = {q: float(r[q]) for q in ('x_ue_cm', 'y_ue_cm', 'z_ue_cm', 'yaw_deg', 'scale_x', 'scale_y', 'scale_z')}; a = e.spawn_actor_from_object(unreal.load_asset(HOME + '/Meshes/' + r['part']), unreal.Vector(f['x_ue_cm'], f['y_ue_cm'], f['z_ue_cm']), unreal.Rotator(roll=0.0, pitch=0.0, yaw=f['yaw_deg']))
        a.set_actor_scale3d(unreal.Vector(f['scale_x'], f['scale_y'], f['scale_z'])); a.set_actor_label(l); a.set_folder_path(FOLD); a.set_editor_property('is_spatially_loaded', False); c = a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.STATIC)
        if r['part'] in GLOWS:
            c.set_cast_shadow(False); t.setp(c, 'affect_dynamic_indirect_lighting', False); t.setp(c, 'affect_distance_field_lighting', False)
        if r['part'] not in SOLID: c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        a.set_actor_hidden_in_game(True); a.set_actor_enable_collision(False); n += 1
        if n % 40 == 0: yield
    for r in csv.DictReader(open(os.path.join(SRC, 'tree_lights.csv'), encoding='utf-8')):
        l = LAB + 'light_' + r['name']
        if l in there: k += 1; continue
        a = e.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm'])), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0)); a.set_actor_label(l); a.set_folder_path(FOLD); a.set_editor_property('is_spatially_loaded', False); c = a.get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE); t.setp(c, 'intensity_units', unreal.LightUnits.CANDELAS); c.set_intensity(float(r['lumens']) / 2050.0); t.setp(c, 'attenuation_radius', float(r['radius_cm'])); t.setp(c, 'source_radius', float(r['source_cm'])); t.setp(c, 'use_temperature', True); t.setp(c, 'temperature', float(r['kelvin'])); t.setp(c, 'cast_shadows', False); c.set_visibility(False); n += 1
    for i, r in enumerate(csv.DictReader(open(os.path.join(SRC, 'placements.csv'), encoding='utf-8'))):          # a warm lamp in every hut: what falls on the paving in front of it
        if r['part'] not in SOLID[1:]: continue
        l = '%slight_hut_%03d' % (LAB, i)
        if l in there: k += 1; continue
        a = e.spawn_actor_from_class(unreal.PointLight, unreal.Vector(float(r['x_ue_cm']), float(r['y_ue_cm']), float(r['z_ue_cm']) + 205.0), unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0)); a.set_actor_label(l); a.set_folder_path(FOLD); a.set_editor_property('is_spatially_loaded', False); c = a.get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE); t.setp(c, 'intensity_units', unreal.LightUnits.CANDELAS); c.set_intensity(.8 if r['part'] in ('SM_Xmas_Bar', 'SM_Xmas_Stall_Big') else .45); t.setp(c, 'attenuation_radius', 750.0); t.setp(c, 'source_radius', 20.0); t.setp(c, 'use_temperature', True); t.setp(c, 'temperature', 2700.0); t.setp(c, 'cast_shadows', False); c.set_visibility(False); n += 1
    w = m.save_some(); m.say('christmas: %d put in, %d were there; files saved %d; still unsaved %d' % (n, k, w, len(m.dirty()))); yield


def _steps(f):
    """my rounds run one plain call per step: this one goes through a generator to its end"""
    def g():
        m.S['busy'] = True          # the importer lets the editor's clock run on: without this the next step began in the middle of this one (26 Dec, 04:18)
        try:
            for _ in f(): pass
        finally: m.S['busy'] = False
    g.__name__ = f.__name__; return g
def run(): r3.run([_steps(bring), _steps(put)])
state = r3.state
