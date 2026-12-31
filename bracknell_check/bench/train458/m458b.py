"""the cab front of the class 458/0 in space from four open photos (geograph 4139902, 3014117, 3309305, 3078200): cameras and symmetric points together, scale from the 19.94 m coach (m458.py)"""
import io, contextlib, numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('/home/claude/bracknell/next/trains_old/scripts/m458.py').read())
pD=best.x
# picks: name -> (left = train's right side y<0, right y>0)
A=dict(off=(208,232),k=7,dt=((277,130),(597,132)),db=((292,838),(605,832)),wot=((83,222),(795,212)),wit=((277,220),(597,212)),wib=((280,515),(600,512)),wob=((83,515),(803,510)),l1=((126,635),(762,622)),l2=((166,685),(724,675)),l3=((217,742),(675,736)),ct=((85,588),(800,573)),cb=((290,828),(607,825)),si=((290,1045),(613,1040)),so=((112,1045),(795,1030)),dit=((283,93),(585,93)),dib=((283,122),(587,122)))
B=dict(off=(250,140),k=6,dt=((215,150),(457,152)),db=((208,715),(448,722)),wot=((61,213),(621,220)),wit=((212,215),(465,222)),wib=((207,455),(458,460)),wob=((52,450),(615,467)),l1=((83,543),(582,560)),l2=((112,585),(548,602)),l3=((148,634),(505,648)),ct=((55,505),(612,525)),cb=((202,708),(452,715)),si=((203,875),(463,897)),so=((61,868),(597,900)),dit=((220,118),(458,120)),dib=((218,142),(458,143)))
C=dict(off=(350,90),k=4.2222,dt=((290,125),(525,128)),db=((318,722),(557,720)),wot=((135,197),(672,205)),wit=((288,200),(530,202)),wib=((300,447),(543,445)),wob=((150,445),(690,447)),l1=((180,545),(665,538)),l2=((217,588),(643,578)),l3=((258,642),(612,632)),ct=((153,508),(692,500)),cb=((313,712),(563,705)),si=((317,900),None),so=(None,None),dit=((290,95),(518,100)),dib=((290,122),(518,127)))
D=dict(off=(90,175),k=5,dt=((1490,55),None),db=((1545,585),None),wot=((1360,118),None),wit=((1495,118),None),wib=((1512,345),None),wob=((1385,345),None),l1=((1413,432),None),l2=((1447,468),None),l3=((1485,512),None),ct=((1393,398),None),cb=((1540,580),None),si=((1543,745),None),so=((1420,745),None),dit=(None,None),dib=(None,None))
N=['dt','db','wot','wit','wib','wob','l1','l2','l3','ct','cb','si','so','dit','dib']; S0=dict(dt=(10.40,.55,3.41),db=(10.83,.55,1.12),wot=(10.50,1.24,3.15),wit=(10.52,.57,3.15),wib=(10.72,.57,2.18),wob=(10.72,1.25,2.18),l1=(10.78,1.13,1.80),l2=(10.8,.98,1.64),l3=(10.82,.8,1.45),ct=(10.75,1.25,1.95),cb=(10.85,.55,1.13),si=(10.8,.55,.42),so=(10.9,1.2,.42),dit=(10.35,.5,3.6),dib=(10.38,.5,3.45))
s0=np.array([S0[n] for n in N]).ravel()
def pix(Q,n,j): q=Q[n][j]; return None if q is None else ((q[0]/Q['k'])+Q['off'][0]-320,(q[1]/Q['k'])+Q['off'][1]-(213.5 if Q is not C else 213.5))
hgt={id(A):427,id(B):409,id(C):427,id(D):480}
def pix(Q,n,j): q=Q[n][j]; return None if q is None else ((q[0]/Q['k'])+Q['off'][0]-320,(q[1]/Q['k'])+Q['off'][1]-hgt[id(Q)]/2)
def res(v,full=False):
    s=v[:45].reshape(15,3); r=[]
    for Q,p in ((A,v[45:52]),(B,v[52:59]),(C,v[59:66]),(D,pD)):
        X,Y=[],[]
        for i,n in enumerate(N):
            for j,sg in ((0,-1),(1,1)):
                u=pix(Q,n,j)
                if u is not None: X.append(s[i]*[1,sg,1]); Y.append(u)
        e=proj(p,np.array(X))-np.array(Y); r.append(e.ravel()*(1.6 if Q is D else 1.))
    if full: return [np.abs(q).mean() for q in r]
    return np.concatenate(r+[(v[:45]-s0)*.35, [ (s[0,1]-s[1,1])*20,(s[2,1]-s[5,1])*3 ]])
def cam0(f,C): 
    # looks from C to the nose: find angles by a small fit
    tgt=np.array([[10.7,0,2.2],[10.7,1.,2.2],[10.7,0,3.2]]); d=np.array([10.7,0,2.2])-np.array(C); D_=np.linalg.norm(d); bestr=None
    for ry in np.radians(np.arange(0,360,20)):
        r=least_squares(lambda q:np.r_[(proj([f/1000,q[0],q[1],0,*C],tgt[:1])).ravel()/50,((lambda w:(w[1]-w[0]))(proj([f/1000,q[0],q[1],0,*C],tgt[:2])))/50-np.array([f/D_/50,0])],[0.,ry]); R=cam([f/1000,r.x[0],r.x[1],0,*C])[1]
        if (R@(tgt[0]-np.array(C)))[2]>0 and (bestr is None or r.cost<bestr[0]): bestr=(r.cost,[f/1000,r.x[0],r.x[1],0.,*C])
    return bestr[1]
v0=np.r_[s0,cam0(2100,(60.,2.,8.)),cam0(900,(28.,3.,6.)),cam0(900,(20.,-3.,2.7))]
r=least_squares(res,v0,loss='soft_l1',x_scale=np.r_[np.full(45,.05),np.tile([.05,.01,.01,.01,2.,.5,.5],3)],max_nfev=600)
s=r.x[:45].reshape(15,3); print('mean error px',np.round(res(r.x,True),2))
for k,n in enumerate('ABC'): f,R,Cc=cam(r.x[45+7*k:52+7*k]); print(n,'f',round(f),'camera',np.round(Cc,1))
for n,q in zip(N,s): print(n,np.round(q,2))
np.save('/home/claude/bracknell/next/trains_old/work/cams458.npy',r.x)
