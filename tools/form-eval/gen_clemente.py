# Clemente et al. 2023 (CC BY 4.0): real MediaPipe Pose world landmarks of 8 people, 2 sets of 7 reps.
# Turn them into app-preview recordings like gen.py does, with a lighter added noise (the data already has MediaPipe's own).
import sys,json,numpy as np
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from synth import camera,noisy,nz,UP
from clemente_load import load,ang,J
from scipy.signal import find_peaks
def build(X):
    T=len(X);P=np.full((T,33,3),np.nan)
    W=X*100*np.array([1,-1,-1])   # m -> cm, y up
    for k,j in enumerate(J):P[:,j]=W[:,k]
    sh=(P[:,11]+P[:,12])/2;hp=(P[:,23]+P[:,24])/2;up=nz(sh-hp);tl=np.linalg.norm(sh-hp,axis=-1,keepdims=True)
    ac=nz(P[:,11]-P[:,12]) # person's left
    fwd=nz(np.cross(up,ac))
    for j,(a,f,s) in {0:(.32,6,0),1:(.36,5,2),2:(.36,5,2.5),3:(.36,5,3),4:(.36,5,-2),5:(.36,5,-2.5),6:(.36,5,-3),7:(.33,0,7),8:(.33,0,-7),9:(.25,5,1.5),10:(.25,5,-1.5)}.items():
        P[:,j]=sh+up*tl*a+fwd*f+ac*s
    for j,w in ((17,15),(19,15),(21,15),(18,16),(20,16),(22,16)):
        e=13 if w==15 else 14;P[:,j]=P[:,w]+(P[:,w]-P[:,e])*.2
    for o in (0,1):
        an=P[:,27+o];P[:,29+o]=an-fwd*5-up*4;P[:,31+o]=an+fwd*15-up*7
    return P,fwd,ac
def reps(y,prom):
    p,_=find_peaks(y,prominence=prom,distance=25);return len(p)
EX={6:[('sq','side'),('sq','front')],8:[('kx','side')],2:[('sc','front')]}
blob=[];meta=[]
for s in range(1,9):
    for e,targets in EX.items():
        try:fr,X=load(s,e)
        except Exception:continue
        cut={(2,8):2700,(4,8):2900}.get((s,e))
        if cut:k=fr<cut;fr,X=fr[k],X[k]
        T=fr[-1]-fr[0]+1;Xf=np.full((T,12,3),np.nan);Xf[fr-fr[0]]=X
        for k in range(12):   # fill short gaps
            for c in range(3):
                v=Xf[:,k,c];m=np.isnan(v);v[m]=np.interp(np.flatnonzero(m),np.flatnonzero(~m),v[~m])
        P,fwd,ac=build(Xf)
        if e==2:sig=np.maximum(ang(Xf[:,7],Xf[:,1],Xf[:,3]),ang(Xf[:,6],Xf[:,0],Xf[:,2]));prom=40
        else:sig=np.maximum(180-ang(Xf[:,6],Xf[:,8],Xf[:,10]),180-ang(Xf[:,7],Xf[:,9],Xf[:,11]));prom=30
        if e==8:sig=-np.minimum(180-ang(Xf[:,6],Xf[:,8],Xf[:,10]),180-ang(Xf[:,7],Xf[:,9],Xf[:,11]));prom=20
        n=reps(sig,prom)
        F=fwd.mean(0);A=ac.mean(0)
        for ex,view in targets:
            for lev in (0.5,1.0):
                rng=np.random.default_rng(s*1000+e*10+int(lev*10)+(view=='front'))
                near='R'
                UV,dep,H,near=camera(P,F,A,view,rng,near=near if view=='side' else None)
                o,drop=noisy(UV,dep,H,view,rng,near,level=lev);drop[:30]=False
                o=o.astype(np.float32);o[drop]=np.nan
                meta.append(dict(ex=ex,view=view,subj=s,src_ex=e,inc=False,kind='full',lev=lev,nreps=n,off=sum(b.size for b in blob),T=len(o)));blob.append(o.reshape(-1))
np.concatenate(blob).tofile('streams_clem.bin');json.dump(meta,open('streams_clem.json','w'))
print(len(meta),'streams');print([ (m['subj'],m['src_ex'],m['nreps']) for m in meta if m['lev']==1.0 and m['view']!='front' or (m['src_ex']==2 and m['lev']==1.0)])
