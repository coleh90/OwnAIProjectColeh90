"""Round four into the map: the direction signs with their real words, Meadow Vale's halls, corridors and rooms with the step in the ground (sets town14 and town_n4), then the new surfaces on what came in.     Claude, 25 December 2026, for Project Bracknell.
In my second editor, with only the pieces open that change (render_jobs/second.py):   import round4 as r; r.run()"""
import unreal, round3 as r3
def held_soft():
    """the old blocks, water sheets and footbridges that are kept hidden: really nothing to stand on or bump into (their 'no collision' was forgotten when the map was opened again: the walk over all paths found it, 25 Dec, 20:45)"""
    n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not str(a.get_folder_path()).startswith('Held for owner approval/'): continue
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            if str(c.get_collision_profile_name()) != 'NoCollision' or c.get_collision_enabled() != unreal.CollisionEnabled.NO_COLLISION: a.modify(); c.modify(); c.set_collision_profile_name('NoCollision'); n += 1
    r3.m.say('held things made soft: %d parts' % n); r3.m.save_some()
JOBS = [('town14', ('update', 'save', 'shells', 'save')), ('town_n4', ('update', 'drop', 'save', 'shells', 'kit', 'solid', 'save')), held_soft, r3.surfaces]
def run(): r3.run(JOBS)
state = r3.state
