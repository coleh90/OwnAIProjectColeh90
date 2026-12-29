"""which pieces give the ground at an underpass when the four usual kinds do not: names by height at a few places (reads only)"""
import unreal, json
def go(P):
    SL=unreal.SystemLibrary; w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); B=[]
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a,(unreal.StaticMeshActor,unreal.LandscapeProxy)) and not a.get_editor_property('hidden'):
            o,e=a.get_actor_bounds(False); B.append((a.get_actor_label(),o.x,o.y,e.x,e.y))
    for n,x,y in P: print(n,sorted({l for l,ox,oy,ex,ey in B if abs(ox-x)<ex+3000 and abs(oy-y)<ey+3000 and not any(k in l for k in ('_Streets_','_Verges_','_Gardens_','_Houses_','_Signs_','_Paint_','_Walk_'))})[:16])
