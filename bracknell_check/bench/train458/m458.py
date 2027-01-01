"""measuring the class 458/0's side on an open photo (geograph 4139902, CC BY-SA 2.0): the plane of the side as a homography (x along the coach from its middle, z over the rail); crop pixels = 5 x (photo - (90, 175))"""
import numpy as np
P=[((893,152),(3.95,3.20)),((893,505),(3.95,1.00)),((972,150),(5.49,3.20)),((972,527),(5.49,1.00)),((508,243),(-9.97,2.76)),((508,333),(-9.97,1.81)),((508,383),(-9.97,1.30)),((890,222),(3.93,2.76)),((890,375),(3.93,1.81)),((893,457),(3.95,1.30)),((972,468),(5.49,1.30)),((975,218),(5.52,2.76)),((978,385),(5.52,1.81)),((605,412),(-4.72,1.30-.0)),((605,193),(-4.72,3.20)),((1207,330),(9.04,2.3)),((1245,340),(9.63,2.3))]
A=[]
for (u,v),(x,z) in P: A+= [[x,z,1,0,0,0,-u*x,-u*z,-u],[0,0,0,x,z,1,-v*x,-v*z,-v]]
A=np.array(A,float); s=np.linalg.norm(A,axis=1,keepdims=True); H=np.linalg.svd(A/s)[2][-1].reshape(3,3)
for (u,v),(x,z) in P: q=H@[x,z,1]; q=q[:2]/q[2]; print((x,z),'photo',(u,v),'fit',np.round(q,1))
I=np.linalg.inv(H); inv=lambda u,v:(lambda q:np.round(q[:2]/q[2],2))(I@[u,v,1])
S=dict(white_orange=[(985,165),(1035,212),(1128,320),(1190,385),(1245,470),(1270,500),(1340,600),(1410,745)],orange_red=[(1115,130),(1190,235),(1215,290),(1245,340),(1300,455),(1360,570),(1390,640),(1418,745)],line=[(972,468),(1150,495),(1200,518),(1250,553),(1320,605),(1395,740)],band_end=[(1125,213),(1125,320),(1122,402)],cabdoor=[(1192,180),(1222,180),(1192,435),(1222,440),(1245,127),(1238,480),(1250,553)],roof=[(893,107),(1125,75),(1245,45),(1360,20)],front=[(1360,118),(1385,345),(1395,395),(1540,585)],skirt=[(1285,605),(1300,740),(1540,745)],step=[(890,512),(992,528)])
for k,L in S.items(): print(k,[tuple(float(w) for w in inv(*p)) for p in L])
print('--- camera')
# photo pixels, principal point at the picture's middle: H = K [r1 r3 (r2*y0+t)]
T=np.array([[.2,0,90-320],[0,.2,175-240],[0,0,1]]); G=T@H; h1,h3,h0=G.T          # columns: x, z, 1
# conditions: r1.r3=0, |r1|=|r3| with K=diag(f,f,1)
a1=h1[0]*h3[0]+h1[1]*h3[1]; b1=h1[2]*h3[2]; a2=h1[0]**2+h1[1]**2-h3[0]**2-h3[1]**2; b2=h1[2]**2-h3[2]**2
print('f^2 from orthogonality', -a1/b1, 'from equal length', -a2/b2)
from scipy.optimize import least_squares
def cam(p): f,rx,ry,rz,tx,ty,tz=p; from_=np.array; cx,sx,cy,sy,cz,sz=np.cos(rx),np.sin(rx),np.cos(ry),np.sin(ry),np.cos(rz),np.sin(rz); R=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cy,-sy,0],[0,0,-1],[sy,cy,0]]); return f*1000,R,np.array([tx,ty,tz])
def proj(p,X): f,R,C=cam(p); q=(R@(np.asarray(X,float)-C).T).T; return np.c_[f*q[:,0]/q[:,2],f*q[:,1]/q[:,2]]
X=np.array([[x,-1.385 if z<2.9 else -1.33,z] for _,(x,z) in P]); U=np.array([T[:2,:2]@np.array(u)+T[:2,2] for u,_ in P])
best=None
for ry in np.radians(np.arange(0,360,30)):
    for f0 in (.6,1.):
        r=least_squares(lambda p:np.r_[(proj(p,X)-U).ravel(),(p[3])*20,(p[0]-.75)*4],[f0,0.,ry,0.,25.,-6.,1.7],loss='soft_l1',max_nfev=400)
        f,R,C=cam(r.x); q=(R@(X-C).T).T
        if (q[:,2]>0).all() and (best is None or r.cost<best.cost): best=r
p=best.x; f,R,C=cam(p); print('cost',round(best.cost,3),'f px',round(f,1),'camera at x,y,z',np.round(C,2),'residual px',np.round(np.abs(proj(p,X)-U).mean(),2))
def ray(u,v): d=R.T@np.array([(T[0,0]*u+T[0,2])/f,(T[1,1]*v+T[1,2])/f,1.]); return C,d
def at_y(u,v,y): c,d=ray(u,v); t=(y-c[1])/d[1]; return np.round(c+d*t,2)
def at_x(u,v,x): c,d=ray(u,v); t=(x-c[0])/d[0]; return np.round(c+d*t,2)
print('windscreen outer edge if |y|=1.25:',at_y(1360,118,-1.25),at_y(1385,345,-1.25)); print('skirt foot outer front corner',at_y(1420,745,-1.3),'inner edge at y -.55',at_y(1540,745,-.55),at_y(1540,585,-.55)); print('side skirt rear',at_y(1285,605,-1.33),at_y(1300,740,-1.3))
print('door left edge y -.55',at_y(1490,60,-.55),at_y(1545,585,-.55)); print('large lamp',at_y(1485,512,-.82),'mid',at_y(1447,468,-1.0),'top',at_y(1413,432,-1.15)); print('line',[at_y(u,v,-1.38) for u,v in S['line']]); print('gutter',[at_y(u,v,-1.25) for u,v in S['roof']])
