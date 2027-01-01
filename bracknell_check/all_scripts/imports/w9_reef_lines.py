"""Coral Reef's car park in map v4.3 (the owner, 27 December 2026, on the arrow across the parking bays: "Blue arrows look out of place").   Claude, for Project Bracknell.   NOT RUN YET.
Real place (two visitors' photos, looked at only): the worn blue line runs about a metre out from the ends of the bays, as the edge of a walkway; no arrows or footprints to be seen; two rows of short white dashes on the south side of the crossing by the entrance.
Order (open editor, no game running):  w9_reef_line_paint windowless, scan ->  check()  out()  lay()  -> save -> pictures.
out(): every blue line, arrow and footprint comes out of a copy of his car park (only the actor in v4.3 wears it; his own mesh stays as it is);  lay(): the lines a metre farther out, and the white dashes."""
import json, os, sys, unreal
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE)
for p in (B + r'\render_jobs', B + r'\w1', B + r'\w2', HERE):
    if p not in sys.path: sys.path.insert(0, p)
import cuts_r1 as cr, w1_put as w1
E = unreal.EditorAssetLibrary; H = '/Game/Bracknell_v3/Town_v4_3/Coral_Reef_lines_20261227'; SITE = 'SM_CoralReef_v300_Site_Car_park_part1'; DUMP = os.path.join(HERE, 'reef_lines_dump.json'); WANT = 4276
def J(): return json.load(open(os.path.join(HERE, 'reef_lines.json')))
def site(): return next((a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label() == SITE), None)
def check():
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([H], True); a = site(); m = a and a.static_mesh_component.get_editor_property('static_mesh'); print('paint', E.does_asset_exist(H + '/M_T43_Worn_line'), '| car park', bool(a), m and m.get_path_name(), '| faces to lay', {k: len(v) for k, v in J().items()})
def out():
    cr.dump({SITE: [(-23000, 153500, -8000, 165500)]}, DUMP); D = json.load(open(DUMP))[SITE]; gone = {i: [] for i, s, t in D['tris'] if s == 'Road_line_blue'}; print('blue faces', len(gone), 'of', WANT)
    if len(gone) < .97 * WANT: print('NOT cut: too few found, look first'); return
    ov = list(site().static_mesh_component.get_editor_property('override_materials')); cr.apply({SITE: dict(asset=D['asset'], n=D['n'], gone=gone)}, 'L2'); c = site().static_mesh_component
    if ov and list(c.get_editor_property('override_materials')) != ov: c.set_editor_property('override_materials', ov); print('paints put back')
def lay():
    a = site(); c = a.static_mesh_component; S = [str(k.get_editor_property('material_slot_name')).split('.')[0] for k in c.get_editor_property('static_mesh').get_editor_property('static_materials')]; L = w1.actors(); old = {x.get_actor_label(): x for x in L if x.get_actor_label() == 'T4_Coral_Reef_blue_lines'}; D = J(); sm, o, K = w1.mesh(H, 'SM_Blue_lines', dict(blue=D['blue'], white=D['white'])); w1.stand(sm, o, K, dict(blue=unreal.load_asset(H + '/M_T43_Worn_line'), white=c.get_material(S.index('Road_line_white'))), 'T4_Coral_Reef_blue_lines', 'Town v4/Coral Reef', False, False, old); print('laid', sm.get_path_name())
