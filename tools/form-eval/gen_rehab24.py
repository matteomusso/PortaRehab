import os,zlib
import numpy as np,pandas as pd,json
from synth import camera,noisy,nz,UP
d=pd.read_csv(os.environ.get('REHAB24','data/REHAB24-6')+'/standardized_data/rehab246_squat_positions_standardized.csv')
J={'LeftShoulder':11,'RightShoulder':12,'LeftElbow':13,'RightElbow':14,'LeftWrist':15,'RightWrist':16,'LeftKnee':25,'RightKnee':26,'LeftAnkle':27,'RightAnkle':28,'LeftFootIndex':31,'RightFootIndex':32,'LeftHip':23,'RightHip':24}
def to_mp(df):
    T=len(df);M=np.zeros((T,33,3))
    for n,i in J.items():M[:,i]=df[[n+'_X',n+'_Y',n+'_Z']].values*100   # m -> cm
    across=nz((M[:,11]-M[:,12])*[1,0,1]);fwd=nz(np.cross(across,UP))
    toe=nz(((M[:,31]+M[:,32])/2-(M[:,27]+M[:,28])/2)*[1,0,1])
    if np.mean((fwd*toe).sum(1))<0:fwd=-fwd
    M[:,23]+=across*9;M[:,24]-=across*9          # only one hip joint in this skeleton: spread it to hip width
    for o in (0,1):
        M[:,29+o]=M[:,27+o]-toe*6-UP*5;M[:,17+o]=M[:,19+o]=M[:,21+o]=M[:,15+o]+nz(M[:,15+o]-M[:,13+o])*6
    sh=(M[:,11]+M[:,12])/2;hd=sh+UP*25
    M[:,0]=hd+fwd*9-UP*2
    for i in range(1,7):M[:,i]=hd+fwd*7+UP+across*(2.5 if i<4 else -2.5)
    M[:,7]=hd+across*7.5-UP*4;M[:,8]=hd-across*7.5-UP*4;M[:,9]=M[:,0]-UP*5+across*2;M[:,10]=M[:,0]-UP*5-across*2
    return M,fwd[:30].mean(0),across[:30].mean(0)
out=[];blob=[];off=0
def add(meta,o,drop):
    global off
    a=o.astype(np.float32);a[drop]=np.nan;meta['off']=off;meta['T']=len(a);off+=a.size;blob.append(a.reshape(-1));out.append(meta)
for (subj,src),g in d.groupby(['subject_id','source_file']):
    reps=[r for _,r in g.groupby('repetition',sort=True)]
    sid=int(subj.split('_')[1])
    items=[('seg',[r]) for r in reps]
    for c in (True,False):
        rs=[r for r in reps if bool(r.is_correct.iloc[0])==c]
        if rs:items.append(('full',rs))
    for i,(kind,rs) in enumerate(items):
        Ms=[];_,f0,_=to_mp(rs[0].sort_values('frame'))
        for r in rs:
            M,f,a=to_mp(r.sort_values('frame'));pad=25 if kind=='seg' else 30
            # subjects faced different directions between reps: turn every rep to face like the first
            ang=np.arctan2(f[0],f[2])-np.arctan2(f0[0],f0[2]);c,s_=np.cos(-ang),np.sin(-ang)
            Ry=np.array([[c,0,s_],[0,1,0],[-s_,0,c]]);ctr=M[:,[23,24]].mean(1).mean(0)
            M=(M-ctr)@Ry.T+ctr
            Ms.append(np.concatenate([np.repeat(M[:1],pad,0),M,np.repeat(M[-1:],pad,0)]))
        M=np.concatenate(Ms);_,f,a=to_mp(rs[0])
        inc=not bool(rs[0].is_correct.iloc[0])
        for view in ('side','front'):
            for lev in (1.0,1.7):
                rng=np.random.default_rng(zlib.crc32(repr((sid,i,view,lev)).encode()))
                UV,dep,H,near=camera(M,f,a,view,rng);o,drop=noisy(UV,dep,H,view,rng,near,level=lev);drop[:30]=False
                add(dict(ex='sq',view=view,subj=sid,inc=inc,kind=kind,ep=i,lev=lev,near=near,nreps=len(rs)),o,drop)
np.concatenate(blob).tofile('./streams_r24.bin');json.dump(out,open('./streams_r24.json','w'));print(len(out))
