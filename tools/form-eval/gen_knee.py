import numpy as np,json,zlib
from kneepad import trial,trials
from synth import to_mp,load,camera,noisy,nz,UP
V=load("Movements",5,1);MM,fwd,across=to_mp(V);M0=MM[np.argmin(MM[:,23,1])]   # seated frame of UI-PRMD sit-to-stand
def rot(v,axis,deg):
    a=np.radians(deg);axis=axis/np.linalg.norm(axis);return v*np.cos(a)+np.cross(axis,v)*np.sin(a)+axis*(axis@v)*(1-np.cos(a))
def pose(shank,thigh,o):
    T=len(shank);M=np.repeat(M0[None],T,0)
    hip,kn=M0[23+o],M0[25+o];ax=across  # flexion axis (person's left)
    sgn=1 if rot(kn-hip,ax,10)[1]>(kn-hip)[1] else -1   # sign that lifts the knee
    for t in range(T):
        th=thigh[t]*sgn;nk=hip+rot(kn-hip,ax,th);M[t,25+o]=nk
        for j in (27,29,31):
            v=M0[j+o]-kn;v=rot(v,ax,th);v=rot(v,ax,shank[t]*sgn);M[t,j+o]=nk+v
    return M
out=[];blob=[];off=0
def add(meta,o,drop):
    global off
    a=o.astype(np.float32);a[drop]=np.nan;meta['off']=off;meta['T']=len(a);off+=a.size;blob.append(a.reshape(-1));out.append(meta)
# shank rotation is measured from the seated start (knee ~90 deg bent); the template's knee bend
def kb(M,o):
    u=M[:,23+o]-M[:,25+o];w=M[:,27+o]-M[:,25+o];return 180-np.degrees(np.arccos((u*w).sum(-1)/np.linalg.norm(u,axis=-1)/np.linalg.norm(w,axis=-1)))
print('template knee bend L/R',kb(M0[None],0),kb(M0[None],1))
TR=trials([3,4,5]);by={}
for s,a,t in TR:by.setdefault((s,a),[]).append(t)
for (s,a),ts in by.items():
    o=1  # right leg in MediaPipe numbering = even index offset 1
    segs=[trial(s,a,t) for t in ts]
    for kind in ('seg','full'):
        groups=[[g] for g in segs] if kind=='seg' else [segs]
        for gi,g in enumerate(groups):
            sh=[];th=[]
            for x in g:
                pad=30;sh+= [x[0][0]]*pad+list(x[0])+[x[0][-1]]*pad;th+=[x[1][0]]*pad+list(x[1])+[x[1][-1]]*pad
            sh=np.array(sh);th=np.array(th);M=pose(sh,th,o)
            for lev in (1.0,1.7):
                rng=np.random.default_rng(zlib.crc32(repr((s,a,kind,gi,lev)).encode()))
                UV,dep,H,near=camera(M,fwd,across,'side',rng,near='R')
                no,drop=noisy(UV,dep,H,'side',rng,near,level=lev);drop[:30]=False
                add(dict(ex='kx',view='side',mv=a,subj=s,inc=a!=3,err={3:'',4:'short',5:'thigh'}[a],kind=kind,ep=gi,lev=lev,near=near,nreps=len(g)),no,drop)
np.concatenate(blob).tofile('./streams_knee.bin');json.dump(out,open('./streams_knee.json','w'));print(len(out),'streams')
