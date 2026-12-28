"""The railway signals into the open map: three lamp paints, four shapes, eleven pieces with a tag (rail_signals.json).  For rail_signals_stage.py.   Claude, 28 December 2026, for Project Bracknell.   NOT RUN YET."""
import unreal, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path[:0] = [p for p in (HERE, os.path.join(UP, 'w1'), os.path.join(UP, 'w2')) if p not in sys.path]
import w9_signals as sg, w9_put as w9, w9_r27 as r27
T3 = '/Game/Bracknell_v3/Town_v4_3'; H = T3 + '/Rail_signals_20261228'; LP = T3 + '/Lamps_20261227/MI_T43_lp_'; FOLD = 'Town v4/Railway signals'; LAB = 'T5_rail_'; TAG = 'T5_rail_signal'
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); ea = w9.ea; load = unreal.load_asset
WEAR = dict(black='black', board='grey', post='steel', bolt='bolt', concrete='grey', cream='cream')
LIGHT = dict(red=(1.0, .010, .006), yellow=(1.0, .36, .008), green=(.012, .80, .36))
def data(): return json.load(open(os.path.join(HERE, 'rail_signals.json'), encoding='utf-8'))
def check():
    J = data(); miss = [k for k, v in WEAR.items() if not E.does_asset_exist(LP + v)]; ids = [d for d in w9.descs(LAB)]
    print('paints missing', miss, '| signals', sum(r['mesh'] != 'SM_Rail_Handrail' for r in J['rows']), 'pieces', len(J['rows']), '| in the map already', len(ids), '| night switch', E.does_asset_exist('/Game/Bracknell_v3/Town_v4_0/Night/MPC_Town_Night'))
def paints():
    """a lamp that shines by day as well; after dark less, so that it does not glare"""
    if not E.does_directory_exist(H): E.make_directory(H)
    p = H + '/M_T43_rail_led'
    if not E.does_asset_exist(p):
        M = AT.create_asset('M_T43_rail_led', H, unreal.Material, unreal.MaterialFactoryNew()); N = lambda c, x, y: ML.create_material_expression(M, c, x, y)
        def scal(n, v, y): q = N(unreal.MaterialExpressionScalarParameter, -1000, y); q.set_editor_property('parameter_name', n); q.set_editor_property('default_value', v); return q
        col = N(unreal.MaterialExpressionVectorParameter, -1000, 0); col.set_editor_property('parameter_name', 'Light'); col.set_editor_property('default_value', unreal.LinearColor(1, 0, 0, 1)); st = scal('Strength', 14.0, 250); an = scal('AtNight', .22, 350); ro = scal('Roughness', .2, 450)
        ni = N(unreal.MaterialExpressionCollectionParameter, -1000, 550); ni.set_editor_property('collection', load('/Game/Bracknell_v3/Town_v4_0/Night/MPC_Town_Night')); ni.set_editor_property('parameter_name', 'Night'); one = N(unreal.MaterialExpressionConstant, -1000, 650); one.set_editor_property('r', 1.0)
        le = N(unreal.MaterialExpressionLinearInterpolate, -700, 400); m1 = N(unreal.MaterialExpressionMultiply, -500, 300); m2 = N(unreal.MaterialExpressionMultiply, -300, 100); da = N(unreal.MaterialExpressionMultiply, -500, -150); k = N(unreal.MaterialExpressionConstant, -700, -100); k.set_editor_property('r', .25); C = ML.connect_material_expressions; Q = ML.connect_material_property; MP = unreal.MaterialProperty
        ok = [C(one, '', le, 'A'), C(an, '', le, 'B'), C(ni, '', le, 'Alpha'), C(st, '', m1, 'A'), C(le, '', m1, 'B'), C(col, '', m2, 'A'), C(m1, '', m2, 'B'), C(col, '', da, 'A'), C(k, '', da, 'B'), Q(da, '', MP.MP_BASE_COLOR), Q(ro, '', MP.MP_ROUGHNESS), Q(m2, '', MP.MP_EMISSIVE_COLOR)]
        for u in ('MATUSAGE_NANITE',): ML.set_material_usage(M, getattr(unreal.MaterialUsage, u))
        ML.recompile_material(M); E.save_asset(p, False); print('wires', all(ok), ok)
    par = load(p); n = 0
    for k_, c in LIGHT.items():
        q = H + '/MI_T43_rail_' + k_
        if E.does_asset_exist(q): continue
        i = AT.create_asset('MI_T43_rail_' + k_, H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(i, par); ML.set_material_instance_vector_parameter_value(i, 'Light', unreal.LinearColor(*c, 1.0)); ML.update_material_instance(i); E.save_asset(q, False); n += 1
    print('lamp paints done', n, 'new', [E.does_asset_exist(H + '/MI_T43_rail_' + k_) for k_ in LIGHT])
def kit():
    J = data(); P = {k: load(LP + v) for k, v in WEAR.items()}; P['lens'] = load(H + '/MI_T43_rail_red'); was, sg.H = sg.H, H; n = 0
    try:
        for name, D in J['meshes'].items(): sm, o, K, nt = sg.mesh(name, {k: (v, None) for k, v in D.items()}, P, True, False); n += nt; print(name, K, nt)
    finally: sg.H = was
    print('kit done', len(J['meshes']), 'shapes', n, 'faces')
def stand():
    J = data(); sg_H, sg.H = sg.H, H; M = {k: load(sg.newest(k)[0]) for k in J['meshes']}; sg.H = sg_H; old = {a.get_actor_label(): a for a in ea().get_all_level_actors() if a.get_actor_label().startswith(LAB)}; z = r27.tracer(260.0); n = 0; far = []
    for r in J['rows']:
        l = LAB + r['name']
        if l in old: ea().destroy_actor(old[l])
        g = z(r['x'], r['y'], r['z']); h = r['z'] if g is None else g
        if g is None or abs(g - r['z']) > 90.0: far.append((r['name'], None if g is None else round(g - r['z']), getattr(z, 'on', '')))
        if g is not None and g < r['rail'] - 160.0: h = r['rail'] - 60.0          # a deep ditch beside the track: the foot is long enough
        a = ea().spawn_actor_from_object(M[r['mesh']], unreal.Vector(r['x'], r['y'], h), unreal.Rotator(roll=0.0, pitch=0.0, yaw=r['yaw'])); a.set_actor_label(l); a.set_folder_path(FOLD); a.set_editor_property('tags', [TAG, r['name']] if r['mesh'] != 'SM_Rail_Handrail' else ['T5_rail_part']); a.set_editor_property('is_spatially_loaded', False); n += 1; print(l, 'ground %+.0f cm against plan, on %s' % (0 if g is None else g - r['z'], getattr(z, 'on', '')))
    print('stands', n, 'of', len(J['rows']), '| more than 90 cm off the plan:', far)
def look():
    """places for pictures: from the track side, 14 m before each signal"""
    import math; out = []
    for r in data()['rows']:
        if r['mesh'] == 'SM_Rail_Handrail': continue
        q = math.radians(r['yaw']); d = 1400.0 if 'tall' in r['mesh'] else 700.0; out.append(dict(name='rsig_' + r['name'], at=[r['x'] + math.cos(q) * d, r['y'] + math.sin(q) * d, r['rail'] + 230.0, r['yaw'] + 180.0, 0.0], wait=4))
    print(json.dumps(out))
def back():
    n = 0
    for a in ea().get_all_level_actors():
        if a.get_actor_label().startswith(LAB): ea().destroy_actor(a); n += 1
    print('taken out', n)
