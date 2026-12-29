"""Round five into the map: Martins Heron's ground, the ways through the terraces, no fence or hedge across a path, the last street corrections, unseen light meshes to walk on, the buses over the whole town, moving cars (sets town15, town16 and town_n5).     Claude, 25 December 2026, for Project Bracknell.
In my second editor (render_jobs/round_job.py):   import round5 as r; r.run()"""
import importlib, os, sys, traceback, unreal, round3 as r3
from round4 import held_soft
m = r3.m; BASE = r3.BASE
def buses():
    """the buses of the whole town in place of those of the southern half"""
    p = os.path.join(BASE, 'buses_live_r2')
    if p not in sys.path: sys.path.insert(0, p)
    import live_buses_r2 as LB; importlib.reload(LB); unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([LB.DEST], True); LB.DRY_RUN = False; LB.MAP = m.NEW; r3.quiet(LB.on, '08:00'); m.save_some()
def last_parapet():
    """one piece of the old footbridges was still in the game"""
    n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if str(a.get_folder_path()).startswith('Held for owner approval/') and not a.get_editor_property('hidden'):
            a.modify(); a.set_actor_hidden_in_game(True); m.setp(a, 'is_editor_only_actor', True); n += 1
            for c in a.get_components_by_class(unreal.PrimitiveComponent): c.modify(); c.set_visibility(False, True); c.set_collision_profile_name('NoCollision')
        elif str(a.get_folder_path()).startswith('Held for owner approval/') and not a.get_editor_property('is_editor_only_actor'): a.modify(); m.setp(a, 'is_editor_only_actor', True); n += 1
    m.say('held things that were still in the game: %d' % n); m.save_some()
def both():
    """two southern sets go in together: the meshes of both, but every volume of windows, plants and cars is made only once, from the newer one"""
    m.S['tag'] = 'town15'; m.S['anew_of'] = ''; a = set(m.anew()); m.S['tag'] = 'town16'; m.S['anew_of'] = ''; b = set(m.anew()); m.S['anew_of'] = 'town16'; m.S['anew'] = a | b; m.say('volumes to make anew: %d and %d, together %d' % (len(a), len(b), len(a | b)))
JOBS = [('town15', ('load_some', 'update', 'save')), both, ('town16', ('update', 'drop', 'save', 'shells', 'places', 'save', 'trees', 'kit', 'buses', 'lamps', 'solid', 'walkable', 'save')), ('town_n5', ('update', 'drop', 'save', 'shells', 'trees', 'kit', 'lamps', 'solid', 'walkable', 'save')), buses, held_soft, last_parapet, r3.surfaces]
def run(jobs=None): r3.run(jobs or JOBS)
state = r3.state
