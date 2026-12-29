"""Second part of round five: what one only looks at (streets, verges, gardens, paint, forest floor) gives up its collisions, because one stands on the unseen walking meshes now; and nothing of the town takes part in Unreal's own path finding, which nobody uses.  Measured 25 Dec, 23:07: the 1,500 surfaces alone filled 10 GB of memory, the 562 walking meshes 1.5 GB.     Claude, 25 December 2026
In my second editor, a strip of the town at a time (render_jobs/walkable_job.py):   import round5_walkable as r; r.run()"""
import unreal, round3 as r3
m = r3.m
def calm():
    n = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not isinstance(a, unreal.StaticMeshActor) or not str(a.get_folder_path()).startswith('Town v4/'): continue
        c = a.static_mesh_component
        if c.get_editor_property('can_ever_affect_navigation'): a.modify(); c.modify(); c.set_editor_property('can_ever_affect_navigation', False); n += 1
    m.say('out of the path finding: %d pieces' % n); m.save_some()
JOBS = [('town16', ('walkable', 'save')), calm]
def run(): r3.run(JOBS)
state = r3.state
