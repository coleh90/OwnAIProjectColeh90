"""Crowthorne station by hand: house, canopy on platform 1, brick shelter on platform 2, lamps, benches.   crow_moving helper, 26 December 2026, for Project Bracknell.   UNTESTED in the real editor (rehearsed on a stand-in).
    import station_crow_r1 as SC
    SC.DRY_RUN = False; SC.import_parts()      # five pieces (folder station_parts beside this script) into DEST; every colour is one of the town set's own MI_House_...
    SC.place()                                  # 16 actors into the open map, Outliner folder FOLDER; the map is changed, saving is yours to do
    SC.take_out()                               # takes those actors out again
House 4099 of Crowthorne's set (the plain block on the same spot) has to be left out, or the two stand in each other."""
import unreal, os, json, re
DRY_RUN = True
DEST = '/Game/Bracknell_v3/Places/Crowthorne_station_20261226'
FOLDER = 'Town v4/Crowthorne station'; LABEL = 'Crowthorne station '
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else ''
WHO = 'station_crow_r1'; EAL = unreal.EditorAssetLibrary
def say(s): unreal.log('%s: %s' % (WHO, s)); print(s)
def _data():
    f = next((p for p in (os.path.join(HERE, 'station_parts'), os.path.join(HERE, '..', 'trains_crow', 'station_parts')) if os.path.isfile(os.path.join(p, 'station_parts.json'))), None)
    if f is None: raise RuntimeError('%s: the folder station_parts is not beside the script (nor in trains_crow)' % WHO)
    return f, json.load(open(os.path.join(f, 'station_parts.json'), encoding='utf-8'))
def _colours(want):
    """the newest set's own materials by name"""
    age = lambda p: (int((re.findall(r'/Houses_town_?[a-z]*(\d+)', p) or ['0'])[0]), p); M = {}
    for a in EAL.list_assets('/Game/Bracknell_v3/Houses', recursive=True, include_folder=False):
        a = str(a).split('.')[0]; n = a.split('/')[-1][9:] if a.split('/')[-1].startswith('MI_House_') else None
        if n in want and (n not in M or age(a) > age(M[n])): M[n] = a
    miss = sorted(set(want) - set(M))
    if miss: raise RuntimeError('%s: stopped, the project has no MI_House_ material for %s' % (WHO, miss))
    return {n: unreal.load_asset(p) for n, p in M.items()}
def _no_game():
    if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world(): raise RuntimeError('%s: stop Play first' % WHO)
def import_parts(town='import_town_into_unreal_2026-12-25_r10'):
    """new assets only"""
    import importlib
    _no_game(); f, J = _data(); want = {m for q in J['parts'].values() for m in q['materials']}; M = _colours(want)
    if DRY_RUN: say('DRY_RUN: would bring in %s into %s; all %d colours are there' % (', '.join(sorted(J['parts'])), DEST, len(want))); return 0
    t = importlib.import_module(town); ui = t.fbx_options(True); made = 0
    for name, q in sorted(J['parts'].items()):
        path = DEST + '/' + name
        if EAL.does_asset_exist(path): continue
        t.import_fbx(os.path.join(f, q['file']), DEST, name, ui); made += 1; sm = unreal.load_asset(path)
        for i, s in enumerate(sm.get_editor_property('static_materials')): sm.set_material(i, M[str(s.get_editor_property('material_slot_name'))])
        b = sm.get_editor_property('body_setup')
        if b: b.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)          # one can walk up to the walls and under the canopy
        EAL.save_asset(path, only_if_is_dirty=False)
    say('%d pieces brought in, %d were there' % (made, len(J['parts']) - made)); return made
def _mine(): return [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label().startswith(LABEL)]
def place():
    _no_game(); f, J = _data(); have = _mine()
    if have: say('%d actors "%s..." are in this map already' % (len(have), LABEL)); return 0
    miss = sorted({q['part'] for q in J['places'] if not EAL.does_asset_exist(DEST + '/' + q['part'])})
    if DRY_RUN: say('DRY_RUN: would put %d actors into the open map%s' % (len(J['places']), '; not imported yet: %s' % miss if miss else '')); return 0
    if miss: raise RuntimeError('%s: import_parts() first, missing: %s' % (WHO, miss))
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); n = 0
    for q in J['places']:
        n += 1; a = ea.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm']), unreal.Rotator(roll=0.0, pitch=0.0, yaw=q['yaw_deg'])); a.static_mesh_component.set_static_mesh(unreal.load_asset(DEST + '/' + q['part'])); a.set_actor_label('%s%s %d' % (LABEL, q['part'].split('_')[-1], n)); a.set_folder_path(FOLDER)
    say('%d actors placed; save the map now' % n); return n
def take_out():
    _no_game(); L = _mine()
    if DRY_RUN: say('DRY_RUN: would take %d actors out' % len(L)); return 0
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); [ea.destroy_actor(a) for a in L]; say('%d actors taken out' % len(L)); return len(L)
