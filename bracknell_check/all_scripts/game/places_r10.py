"""The landmarks of a town set (The Lexicon, Princess Square, the station and so on): brings them in and stands them in the open test level.   Claude, 25 December 2026, for Project Bracknell.
import places_r10 as p;  p.use('town9');  p.run()          imports what is not there yet (new assets only, in DEST)
p.put()                                                    in the open test level made by bracknell_r8: stands every place whose squares are in the level
Uses the landmark importer of 24 December (import_new_places_into_unreal_2026-12-24_r2.py, beside this file) for the work."""
import importlib, json, os, sys
import unreal
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else ''
if HERE and HERE not in sys.path:
    sys.path.insert(0, HERE)
NP = importlib.import_module('import_new_places_into_unreal_2026-12-24_r2')
PROJECT = os.path.normpath(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
S = dict(src='', J={}, dest='')
LIFT = {'ground': 4.0}                # cm: a place's own ground lies a little over the town's where the two meet
def use(tag):
    d = os.path.join(PROJECT, 'Data', 'Incoming', 'Claude_2026-12-24', 'houses_r8', 'unreal_%s' % tag)
    S['J'] = json.load(open(os.path.join(d, 'tiles.json'), encoding='utf-8')).get('places', {}); S['src'] = os.path.join(d, 'places'); S['dest'] = '/Game/Bracknell_v3/Landmarks/Places_%s_20261225' % tag
    print('places in this set:', ', '.join(sorted(S['J'])))
def run(only=None, dry=False):
    NP.SRC = S['src']; NP.DEST = S['dest']; NP.PLACES = tuple(only or sorted(S['J'])); NP.RESUME = True; NP.DRY_RUN = dry; NP.LEAVES = True
    NP.run()
def put(only=None):
    """stands the places in the open level: only in a test level"""
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); n = w.get_path_name()
    if '/Game/Bracknell_v3/Tests/' not in n:
        raise RuntimeError('open a test level first (open now: %s)' % n)
    ea = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); there = {a.get_actor_label() for a in ea.get_all_level_actors()}; tiles = {str(a.get_actor_label()) for a in ea.get_all_level_actors()}; made = 0
    for k, q in sorted(S['J'].items()):
        if only and k not in only:
            continue
        for part, f in sorted(q['files'].items()):
            folder = S['dest'] + '/Meshes/' + os.path.splitext(f)[0]
            for p in unreal.EditorAssetLibrary.list_assets(folder, recursive=False):
                m = unreal.load_asset(str(p)); lab = 'Place_%s_%s' % (k, m.get_name()) if m else ''
                if not isinstance(m, unreal.StaticMesh) or lab in there:
                    continue
                a = ea.spawn_actor_from_object(m, unreal.Vector(q['x_ue_cm'], q['y_ue_cm'], q['z_ue_cm'] + LIFT.get(part, 2.0)), unreal.Rotator(0.0, 0.0, 0.0)); a.set_actor_label(lab); a.set_folder_path('Places/' + k); made += 1
                c = a.get_component_by_class(unreal.StaticMeshComponent); c.set_mobility(unreal.ComponentMobility.STATIC)
                if part in ('glass',):
                    c.set_editor_property('cast_shadow', False)
    print('places: %d meshes stand in %s' % (made, n.split('/')[-1]))


def put_near(tiles):
    """the places that stand on the squares of the open level"""
    k = [n for n, q in S['J'].items() if tiles & set(q['tiles'])]
    if k:
        put(k)
    else:
        print('places: none on these squares')
