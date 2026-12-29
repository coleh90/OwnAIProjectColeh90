"""Clear panes for the bus shelters (27 December 2026).   Claude, for Project Bracknell.   NOT RUN YET.
Why: the lower panes of the council's black shelters and all panes of the green ones wear M_T43_Frosted, which is solid: they look like white boards.  Street View (Ullswater, May 2025; Deansgate, Sept 2024): one sees right through both.
What: one new paint, MI_T43_Stop_clear, a child of the see-through glass the upper panes already wear (a touch of dust in it), on the slots 'milk' and 'pane' of eight kinds of shelter.  Nanite knows no see-through paint, so these eight meshes go without Nanite (about 4,000 faces each).  Nothing is placed anew: every shelter in the map wears the same meshes.  Roof panes and domes stay milky.
Open editor, no game running:   import w9_stop_glass as g;  g.check()  g.go()  -> look at a shelter (Deansgate 486491,166920; Ullswater 485414,166972)  -> save.      g.back() puts the old look back.
Windowless: run this file as it is (log workers\\w9sg.txt, last line DONE)."""
import unreal, json, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = r'C:\Town\Saved\Claude_2026-12-24\workers\w9sg.txt'
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; H = '/Game/Bracknell_v3/Town_v4_3/Stops_20261227'; GLASS = '/Game/Bracknell_v3/Houses/Houses_town10t_20261225/Kit/SM_Street_Shelter_B_glass'; NEW = H + '/MI_T43_Stop_clear'; PANES = ('milk', 'pane')
def say(*a):
    s = ' '.join(str(x) for x in a); print(s)
    try: open(LOG, 'a', encoding='utf-8').write(time.strftime('%H:%M:%S ') + s + '\n')
    except Exception: pass
def scan(): unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H], True)
def newest(name):
    p = H + '/' + name; i = 2
    if not E.does_asset_exist(p): return None
    while E.does_asset_exist(H + '/%s_v%d' % (name, i)): p = H + '/%s_v%d' % (name, i); i += 1
    return unreal.load_asset(p)
def plan():
    """{kind: [(slot number, its name)]}; the order of the slots is that of stops7_shapes.json without 'glass' (a mesh of its own)"""
    D = json.load(open(os.path.join(HERE, 'stops7_shapes.json'))); return {k: [(i, s) for i, s in enumerate([s for s in d['parts'] if s != 'glass']) if s in PANES] for k, d in D.items() if any(s in d['parts'] for s in PANES)}
def worn(sm, i): m = sm.get_material(i); return m.get_name() if m else 'nothing'
def nanite(sm, on):
    ns = sm.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', bool(on)); unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_nanite_settings(sm, ns, apply_changes=True)
def see_through():
    """the glass of the upper panes, or that of the college's inside; None when neither is see-through"""
    for p in (GLASS, '/Game/Bracknell_v3/Landmarks/Garth_inside_v6_20261226/Materials/MI_gi_glass'):
        a = unreal.load_asset(p) if E.does_asset_exist(p) else None; m = a.get_material(0) if isinstance(a, unreal.StaticMesh) else a
        if m and m.get_base_material().get_editor_property('blend_mode') == unreal.BlendMode.BLEND_TRANSLUCENT: return m
def check():
    scan(); P = plan(); bad = []; g = see_through()
    for k, L in P.items():
        sm = newest('SM_Stop_' + k)
        if sm is None: say('SM_Stop_' + k, 'is not made yet: left out (run go() again after w9_stops7.kit())'); continue
        w = [(i, s, worn(sm, i)) for i, s in L]; bad += ['%s slot %d wears %s' % (k, i, n) for i, s, n in w if n not in ('MI_T43_st_' + s, 'MI_T43_Stop_clear')]; say(sm.get_name(), w, 'nanite', sm.get_editor_property('nanite_settings').get_editor_property('enabled'))
    n = sum(newest('SM_Stop_' + k) is not None for k in P); say('see-through glass:', g.get_name() if g else 'NONE', '| kinds', len(P), 'there', n, '| not as expected:', bad); return bool(g) and n > 0 and not bad
def paint():
    if E.does_asset_exist(NEW): return unreal.load_asset(NEW)
    g = see_through(); m = unreal.AssetToolsHelpers.get_asset_tools().create_asset('MI_T43_Stop_clear', H, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ML.set_material_instance_parent(m, g)
    S, V = {str(x) for x in ML.get_scalar_parameter_names(m)}, {str(x) for x in ML.get_vector_parameter_names(m)}
    for a, b in dict(Clear=.17, Edge=.80, Roughness=.10).items():
        if a in S: ML.set_material_instance_scalar_parameter_value(m, a, b)
    if 'Colour' in V: ML.set_material_instance_vector_parameter_value(m, 'Colour', unreal.LinearColor(.055, .060, .058, 1.0))
    ML.update_material_instance(m); E.save_asset(NEW, False); say('paint made, child of', g.get_name(), '| numbers it knows', sorted(S), sorted(V)); return m
def go():
    if not check(): say('stopped: nothing changed'); return False
    c = paint(); n = 0
    for k, L in plan().items():
        sm = newest('SM_Stop_' + k)
        if sm is None: continue
        sm.modify(); [sm.set_material(i, c) for i, _ in L]; nanite(sm, False); E.save_asset(sm.get_path_name().split('.')[0], False); n += 1; say(sm.get_name(), 'slots', [i for i, _ in L], 'now', sorted({worn(sm, i) for i, _ in L}), 'nanite', sm.get_editor_property('nanite_settings').get_editor_property('enabled'), 'faces', sm.get_num_triangles(0))
    say('clear panes on', n, 'kinds of shelter'); return True
def back():
    for k, L in plan().items():
        sm = newest('SM_Stop_' + k)
        if sm is not None: [sm.set_material(i, unreal.load_asset(H + '/MI_T43_st_' + s)) for i, s in L]; nanite(sm, True); E.save_asset(sm.get_path_name().split('.')[0], False)
    say('old look back')
if __name__ == '__main__':
    if os.path.exists(LOG): os.remove(LOG)
    try: say('DONE' if go() else 'STOPPED')
    except Exception: say('STOPPED', traceback.format_exc()[-1500:])
