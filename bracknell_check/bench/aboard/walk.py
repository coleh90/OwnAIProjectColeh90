import sys, math, types; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__))]
SET=sys.argv[1]; DMN,MN,P1,P2,HALF,CAB,FL_,DX=dict(t701=('SM_Train701_DM','SM_Train701_M',1990.,1990.,930,930,7510.,473),t458=('SM_Train458_DM','SM_Train458_M',1994.,1994.,966,833,7515.,472),t165B=('SM_Train165B_DM','SM_Train165B_M',2325.,2325.,1140,972,7515.,487))[SET]
import unreal as U
class World:
    def get_path_name(s): return '/w'
w=World(); W7=types.ModuleType('walk_r7'); W7.S={}; FL=[]; W7.fly=lambda *a:(FL.append(1),W7.S.update(fly=False)); sys.modules['walk_r7']=W7
import ride_r2 as RR; import ride_r1 as R1; AB=RR.ABOARD
YAW=20.; TR=[]
def mk(mesh,k): a=U.StaticMeshActor(mesh,(0,0,0),YAW,'c'); U.GAME.append(a); TR.append((a,k)); return a
mk(DMN,P1);mk(MN,0.);mk(MN,-P2); D=[0.]
u=(math.cos(math.radians(YAW)),math.sin(math.radians(YAW)))
def place():
    for a,k in TR: a.loc=[(D[0]+k)*u[0],(D[0]+k)*u[1],7400.]
place(); plat=U.StaticMeshActor('SM_Walk',(0,0,0)); track=U.StaticMeshActor('SM_Track',(0,0,0))
def ground(x,y):
    s=x*u[0]+y*u[1]; t=-x*u[1]+y*u[0]          # along, across (right +)
    L=[(7380.,track)]
    if -900<=t<=-148 and (-3500<s<3500 or 96500<s<103500): L.append((7480.,plat))
    for a,k in TR:
        q=U.MathLibrary.inverse_transform_location(a.get_actor_transform(),U.Vector(x,y,0))
        if -HALF<q.x<(CAB if '_DM' in a.static_mesh_component.get_editor_property('static_mesh').get_name() else HALF) and abs(q.y)<130: L.append((FL_,a))
    return L
U.FLOORS.append(ground); keys=set()
class PC:
    r=U.Rotator()
    def is_input_key_down(s,k): return k.k in keys
    def get_control_rotation(s): return U.Rotator(yaw=s.r.yaw,pitch=s.r.pitch)
    def set_control_rotation(s,r): s.r=r
    def set_ignore_move_input(s,v): s.ig=v
    def reset_ignore_move_input(s): s.ig=False
pc=PC(); pc.ig=False
def pos(s,t,z): return (s*u[0]-t*u[1],s*u[1]+t*u[0],z)
p=U.Actor(at=pos(DX,-400,7480+165)); dt=1/40.; big=[0.]; prev=[None]; v=[0.]
def step(n,press=(),b=False,shift=False,acc=0.,vmax=2500.):
    for i in range(n):
        v[0]=max(0.,min(vmax,v[0]+acc*dt)); D[0]+=v[0]*dt; place(); V='V' in press and i==0
        if V: keys.add('V')
        r=RR.tick(w,pc,p,dt,b and i==0,V,shift)
        if V: keys.discard('V')
        if not r:
            f=('W' in keys)-('S' in keys); s=('D' in keys)-('A' in keys)
            if f or s: y=math.radians(pc.r.yaw); h=math.hypot(f,s); q=p.get_actor_location(); sp=170*dt/h; p.set_actor_location(U.Vector(q.x+(f*math.cos(y)-s*math.sin(y))*sp,q.y+(f*math.sin(y)+s*math.cos(y))*sp,q.z),0,0)
            q=p.get_actor_location(); h=U.SystemLibrary.line_trace_single(w,U.Vector(q.x,q.y,q.z-25),U.Vector(q.x,q.y,q.z-3000),0,0,0,0,0); z=h.to_tuple()[5].z+165; p.set_actor_location(U.Vector(q.x,q.y,q.z+(z-q.z)*min(1,dt*11)),0,0)
        q=p.get_actor_location(); c=(q.x-D[0]*u[0],q.y-D[0]*u[1],q.z) if RR.S['bus'] else (q.x,q.y,q.z)
        if prev[0] and prev[0][1]==bool(RR.S['bus']): big[0]=max(big[0],math.dist(prev[0][0],c))
        prev[0]=(c,bool(RR.S['bus']))
def loc():
    b=RR.S['bus']; q=p.get_actor_location()
    if b: q=U.MathLibrary.inverse_transform_location(b.get_actor_transform(),q); return RR.S['mesh'][11:],TR[[a for a,_ in TR].index(b)][1],round(q.x),round(q.y),round(q.z)
    x,y=q.x,q.y; return 'on foot',round(x*u[0]+y*u[1]-D[0]),round(-x*u[1]+y*u[0]),round(q.z-7400)
def say(s): print('%-46s'%s,loc(),'biggest step %.0f cm'%big[0],U.SAID[-1][:70] if U.SAID else '',U.WARN); big[0]=0.

SK=RR.ABOARD
def spot():
    b=RR.S['bus']; q=U.MathLibrary.inverse_transform_location(b.get_actor_transform(),p.get_actor_location()); return RR.S['mesh'],q.x,q.y,q.z
def inside():
    m,x,y,z=spot(); c,h=SK.limit(m,x); return SK.ENDS[m][0]-1<=x<=SK.ENDS[m][1]+(30 if '701' in m else 1) and (abs(y-c)<=h+13 or min(abs(x-q) for q in SK.DOORS[m])<61)
say('on the platform'); pc.r=U.Rotator(yaw=YAW+90); keys.add('W'); step(160); say('walked in'); assert RR.S['bus'] is not None; m0=RR.S['mesh']; step(60); say('against the closed doors opposite'); keys.clear()
step(20*40,acc=100.,vmax=2500.); say('20 s: the train has left with him'); assert RR.S['bus'] is not None and inside()
seen=set(); keys.add('W'); worst=0.
for yaw,n in ((180,1400),(0,2600)):
    pc.r=U.Rotator(yaw=YAW+yaw)
    for i in range(n): step(1); m,x,y,z=spot(); seen.add([a for a,_ in TR].index(RR.S['bus'])); assert inside(),(m,x,y); worst=max(worst,abs(z-SK.stand(m)))
    say('to the end, looking to %d'%yaw)
assert seen=={0,1,2},seen; print('all three coaches walked through; eyes at most %.1f cm off'%worst); keys.clear()
for yaw in (100,-100,0,180):
    pc.r=U.Rotator(yaw=YAW+yaw); step(2,press='V'); step(60); m,x,y,z=spot(); S_=min(SK.seats(m),key=lambda q: math.hypot(q[0]-x,q[1]-y)); assert abs(z-SK.sit(m))<.6 and math.hypot(S_[0]-x,S_[1]-y)<.6,(m,x,y,z); say('V: sits'); step(2,press='V'); step(60); assert inside() and abs(spot()[3]-SK.stand(m))<.6
D[0]=100000.; v[0]=0.; place(); step(60)
for want in (1,):
    keys.add('W'); n=0
    while n<4000:
        m,x,y,z=spot(); d=min(SK.DOORS[m],key=lambda q:abs(q-x)); 
        if abs(x-d)<12: break
        pc.r=U.Rotator(yaw=YAW+(0 if d>x else 180)); step(1); n+=1
say('at a door, the train stands'); pc.r=U.Rotator(yaw=YAW+90); step(80); say('out on the wrong side: not possible'); assert RR.S['bus'] is not None; pc.r=U.Rotator(yaw=YAW-90); step(160); say('out on the platform'); assert RR.S['bus'] is None; keys.clear(); step(40)
step(200,acc=100); assert RR.S['bus'] is None; say('the train leaves without him')
# into the end coach as well, by its own door
v[0]=0; D[0]=0.; place(); q=pos(P1+SK.DOORS[DMN][0],-300,7645); p.loc=list(q); step(40); pc.r=U.Rotator(yaw=YAW+90); keys.add('W'); step(110); keys.clear(); assert RR.S['bus'] is not None and RR.S['mesh']==DMN,RR.S['mesh']; say('into the end coach'); step(100,acc=100.); assert RR.S['bus'] is not None and inside()
print('warnings',U.WARN,'switched off:',SK.A['off']); assert not SK.A['off'] and not U.WARN; print('FINE',SET)
# ten minutes of a restless passenger: random ways, seats, stops at platforms (which are on the left)
import random; random.seed(5); out=0; far=0.; t=0
v[0]=0.; D[0]=100000.; place(); 
for i in range(1200):
    if RR.S['bus'] is None: out+=1; D[0]=100000.; v[0]=0.; place(); k=random.choice(TR)[1]; p.loc=list(pos(D[0]+k+random.choice(SK.DOORS[DMN if k==P1 else MN]),-260,7645)); keys.clear(); step(40); pc.r=U.Rotator(yaw=YAW+90); keys.add('W'); step(100); keys.clear(); assert RR.S['bus'] is not None
    keys.clear(); keys.update(random.sample(['W','A','S','D'],random.choice((1,1,1,2)))); (random.random()<.3) and keys.add('LeftShift'); pc.r=U.Rotator(yaw=random.choice((0,180,90,-90,random.uniform(-180,180)))+YAW)
    if random.random()<.2: step(2,press='V')
    if random.random()<.06: D[0]=100000.; v[0]=0.; place()
    big[0]=0.; step(20,acc=random.choice((0,0,100,-100)))
    if RR.S['bus'] is not None: assert inside() or A_to() if False else (inside() or SK.A['to'] is not None or not SK.A['foot']),spot(); far=max(far,big[0])
print('ten minutes: got out',out,'times, biggest step %.0f cm in one picture, faults'%far,U.WARN,SK.A['off']); assert not SK.A['off']
