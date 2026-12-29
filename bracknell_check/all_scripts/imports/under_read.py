"""Heights round every underpass of the town, read from above in the open editor (changes nothing) -> patches\\subways_depth.zip     Claude, 28 December 2026"""
import sys, time, io, contextlib, os, json, zipfile
import numpy as np
W3=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,W3)
import go_all as g
H='''
import sys; P=r"C:\\\\Users\\\\user\\\\Documents\\\\Project Bracknell\\\\Data\\\\Incoming\\\\Claude_2026-12-24\\\\unreal_scripts_r16"
P in sys.path or sys.path.insert(0,P)
'''.replace('\\\\\\\\','\\\\')
V=r'C:\Town\Saved\Claude_2026-12-24\voids'; LAY=dict(str=('T4_SM_Streets_',),soft=('T4_SM_Verges_','T4_SM_Gardens_','T4_Islands_'),sub=('T4_SM_Subways_',),site=('T4_Site_',))
def go(only=None,out='subways_depth.zip',res=641,stay=1.0,lay=None):
    B=io.StringIO(); J=json.load(open(W3+r'\patches\subways.json')); L=[(q['id'],q['E'],q['N'],64 if q['len']<34 else 84) for q in J if not only or q['id'] in only]; t0=time.time(); info={}; Z=zipfile.ZipFile(W3+'\\patches\\'+out,'w',zipfile.ZIP_DEFLATED)
    for la,pre in LAY.items():
        if lay and la not in lay: continue
        for part in range(0,len(L),24):
            l=L[part:part+24]
            try:
                with contextlib.redirect_stdout(B): g.ue('depth %s %d'%(la,part), H+'import depths as D\nD.LAY[%r]=%r\nD.go(%r, layer=%r, stay=%r, res=%d)'%(la,pre,l,la,stay,res), 300, pre=False)
            except Exception as e: print(la,part,'FAILED',str(e)[-300:],flush=True); continue
            d=V+r'\depths_done_%s.json'%la; t=time.time()
            while not os.path.exists(d) and time.time()-t<900: time.sleep(1)
            K=json.load(open(d))
            for n,E,N,m in l:
                f=V+'\\%s_%s.f32'%(n,la)
                if not os.path.exists(f): continue
                a=np.fromfile(f,np.float32); r=int(round(len(a)**.5)); a=a[:r*r].reshape(r,r); z=np.where((a>5000)|(a<=0),np.nan,K['top'][n]-a); q=np.where(np.isfinite(z),np.round(z*2),-32768).astype(np.int16); Z.writestr('%s_%s.i16'%(n,la),q.tobytes()); os.remove(f); info[n]=(E,N,m,r)
            print(la,part,round(time.time()-t0),'s',K['done'],K['err'],'free GB',round(g.free(),1),flush=True)
    Z.writestr('info.json',json.dumps(info)); Z.close(); print(round(os.path.getsize(W3+'\\patches\\'+out)/1e6,1),'MB',round((time.time()-t0)/60,1),'min')
