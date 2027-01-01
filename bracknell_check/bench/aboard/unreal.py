import math
class Vector:
    def __init__(s,x=0.,y=0.,z=0.): s.x,s.y,s.z=float(x),float(y),float(z)
class Rotator:
    def __init__(s,roll=0.,pitch=0.,yaw=0.): s.roll,s.pitch,s.yaw=float(roll),float(pitch),float(yaw)
class LinearColor:
    def __init__(s,*a): pass
class _En:
    def __init__(s,n): s.n=n
    def __getattr__(s,k):
        if k.startswith('__'): raise AttributeError(k)
        return s.n+'.'+k
AttachmentRule=_En('A');DetachmentRule=_En('D');TraceTypeQuery=_En('T');DrawDebugTrace=_En('Dbg')
class Key:
    def set_editor_property(s,n,v): s.k=v
class Mesh:
    def __init__(s,n): s.n=n
    def get_name(s): return s.n
    def get_editor_property(s,n): return []
class StaticMeshComponent:
    def __init__(s,o,m): s.o,s.m=o,m
    def get_owner(s): return s.o
    def get_editor_property(s,n): return s.m
    def get_material(s,i): return None
    def set_material(s,i,m): pass
class Tr:
    def __init__(s,a): s.a=a
class Actor:
    N=0
    def __init__(s,mesh=None,at=(0,0,0),yaw=0.,label=''):
        Actor.N+=1; s.id='A%d'%Actor.N; s.loc=list(map(float,at)); s.yaw=yaw; s.par=None; s.rel=None; s.label=label; s.static_mesh_component=StaticMeshComponent(s,Mesh(mesh)) if mesh else None
    def get_name(s): return s.id
    def get_actor_label(s): return s.label
    def get_actor_location(s):
        if s.par: return MathLibrary.transform_location(Tr(s.par),Vector(*s.rel))
        return Vector(*s.loc)
    def get_actor_rotation(s): return Rotator(yaw=s.yaw)
    def get_actor_transform(s): return Tr(s)
    def set_actor_location(s,v,a,b): assert s.par is None,'attached'; s.loc=[v.x,v.y,v.z]
    def attach_to_actor(s,b,*a): 
        v=s.get_actor_location(); s.par=None; s.rel=[*(lambda q:(q.x,q.y,q.z))(MathLibrary.inverse_transform_location(Tr(b),v))]; s.par=b
    def set_actor_relative_location(s,v,a,b): assert s.par; s.rel=[v.x,v.y,v.z]
    def detach_from_actor(s,*a): 
        v=s.get_actor_location(); s.par=None; s.loc=[v.x,v.y,v.z]
    def get_attach_parent_actor(s): return s.par
    def get_attached_actors(s): return []
    def get_component_by_class(s,c): return Mv()
class Mv:
    def stop_movement_immediately(s): pass
class StaticMeshActor(Actor): pass
class SpotLight(Actor): pass
class LevelSequenceActor(Actor): pass
class FloatingPawnMovement: pass
class MathLibrary:
    @staticmethod
    def transform_location(t,v):
        a=t.a; o=a.get_actor_location(); y=math.radians(a.yaw); return Vector(o.x+math.cos(y)*v.x-math.sin(y)*v.y,o.y+math.sin(y)*v.x+math.cos(y)*v.y,o.z+v.z)
    @staticmethod
    def inverse_transform_location(t,v):
        a=t.a; o=a.get_actor_location(); y=math.radians(a.yaw); dx,dy=v.x-o.x,v.y-o.y; return Vector(math.cos(y)*dx+math.sin(y)*dy,-math.sin(y)*dx+math.cos(y)*dy,v.z-o.z)
CMD=[]; GAME=[]; SAID=[]; WARN=[]; FLOORS=[]          # FLOORS: function(x,y) -> [(z, actor)]
class Hit:
    def __init__(s,z,x,y,o): s.v=(True,False,0,0,Vector(x,y,z),Vector(x,y,z),Vector(0,0,1),Vector(0,0,1),None,o,o.static_mesh_component if o else None)
    def to_tuple(s): return s.v
class SystemLibrary:
    @staticmethod
    def line_trace_single(w,a,b,q,c,ig,d,s):
        L=[]
        for F in FLOORS: L+=[(z,o) for z,o in F(a.x,a.y) if b.z<=z<=a.z]
        if not L: return None
        z,o=max(L,key=lambda q:q[0]); return Hit(z,a.x,a.y,o)
    @staticmethod
    def execute_console_command(w,c): CMD.append(c)
    @staticmethod
    def print_string(w,s,*a): SAID.append(s)
    @staticmethod
    def is_valid(a): return a in GAME
class GameplayStatics:
    @staticmethod
    def get_all_actors_of_class(w,c): return [a for a in GAME if isinstance(a,c)]
class MaterialLibrary:
    @staticmethod
    def set_scalar_parameter_value(*a): pass
def load_object(a,b): return None
def log_warning(s): WARN.append(s)
