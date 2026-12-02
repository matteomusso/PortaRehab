import numpy as np,glob,os
from scipy.signal import butter,filtfilt
ROOT=os.environ.get('KNEEPAD','data/KneE-PAD/dataset')
LEG={1:'left',2:'left',3:'left',4:'right',5:'right',6:'left',7:'right',8:'right',9:'right',10:'right',11:'right',12:'right',13:'right',14:'right',15:'right',16:'left',17:'left',18:'left',19:'right',20:'left',21:'right',22:'right',23:'right',24:'left',25:'right',26:'right',27:'left',28:'right',29:'right',30:'left',31:'right'}
FS=148.148
b,a=butter(2,3/(FS/2))
def tilt(acc):
    g=filtfilt(b,a,acc,axis=1);g=g/np.linalg.norm(g,axis=0,keepdims=True)
    g0=g[:,:15].mean(1);g0/=np.linalg.norm(g0)
    return np.degrees(np.arccos(np.clip(g0@g,-1,1)))
def trial(subj,act,tr):
    x=np.load(f'{ROOT}/Subject_{subj}/{act}/Trial_{tr}/imu.npy')
    # sensors 1-4 right leg, 5-8 left leg; use the leg that actually moved (a few subjects' metadata
    # names the other leg)
    best=None
    for o in (0,4):
        th=tilt(x[(o+0)*6:(o+0)*6+3]);sh=tilt(x[(o+2)*6:(o+2)*6+3])
        if best is None or np.ptp(sh)>np.ptp(best[0]):best=(sh,th)
    shank,thigh=best
    t=np.arange(x.shape[1])/FS;T=np.arange(0,t[-1],1/30)
    return np.interp(T,t,shank),np.interp(T,t,thigh)
def trials(acts):
    out=[]
    for d in sorted(glob.glob(f'{ROOT}/Subject_*')):
        s=int(d.split('_')[-1])
        for act in acts:
            for f in sorted(glob.glob(f'{d}/{act}/Trial_*')):
                out.append((s,act,int(f.split('_')[-1])))
    return out
