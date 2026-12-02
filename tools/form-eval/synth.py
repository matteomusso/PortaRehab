from vicon import to_mp,load
"""Turn UI-PRMD Kinect skeletons into MediaPipe-style 2D landmark streams seen by a phone camera,
with noise, visibility and failure modes modelled on real MediaPipe output."""
import numpy as np
UP=np.array([0,1.,0])
def nz(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def retarget_rotation(M,fwd,across):
    """UI-PRMD m09 is shoulder rotation with the arm out at 90 deg. Rebuild it as rotation with the
    elbow at the side (the app's exercise), keeping the measured forearm rotation angle over time."""
    M=M.copy();o=0 if np.ptp(M[:,15,1])>np.ptp(M[:,16,1]) else 1
    sh,el,wr=M[:,11+o],M[:,13+o],M[:,15+o]
    ua=nz(el-sh);fa=nz(wr-el)
    ref=nz(UP-ua*(ua@UP)[:,None]);ref2=np.cross(ua,ref)
    th=np.unwrap(np.arctan2((fa*ref2).sum(1),(fa*ref).sum(1)))
    th=th-np.median(th[:15])           # 0 = start position (forearm forward)
    if np.percentile(th,95)<-np.percentile(th,5):th=-th
    out=across if o==0 else -across
    L1=np.linalg.norm(el-sh,axis=1).mean();L2=np.linalg.norm(wr-el,axis=1).mean()
    um=nz(ua.mean(0));drift=np.arccos(np.clip(ua@um,-1,1))
    ab=np.clip(drift,0,np.radians(25))[:,None]+np.radians(8)
    nel=sh+(-UP[None]*np.cos(ab)+out*np.sin(ab))*L1
    nwr=nel+(fwd*np.cos(th[:,None])+out*np.sin(th[:,None]))*L2
    M[:,13+o]=nel;M[:,15+o]=nwr
    for k in (17,19,21):M[:,k+o]=nwr+nz(nwr-nel)*6
    return M,np.degrees(th)

def camera(M,fwd,across,view,rng,near=None,yaw=None):
    T=len(M);c=M[:,[23,24]].mean(1).mean(0)
    if view=='front':d=fwd
    else:
        near=near or rng.choice(['L','R']);d=across if near=='L' else -across
    yaw=np.radians(rng.uniform(-15,15) if yaw is None else yaw);
    Ry=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]]);d=Ry@d
    dist=rng.uniform(200,300);h=rng.uniform(70,120)
    cam=c+d*dist;cam[1]=M[:,:,1].min()+h
    tgt=c.copy();tgt[1]=(M[:,:,1].max()+M[:,:,1].min())/2
    zc=nz(tgt-cam);xr=nz(np.cross(zc,UP));yu=np.cross(xr,zc)
    P=M-cam;depth=P@zc
    H=M[0,:,1].max()-M[0,:,1].min()+25
    f=rng.uniform(.62,.85)*640/(H/np.median(depth))
    u=f*(P@xr)/depth+240;v=-f*(P@yu)/depth+320
    return np.stack([u,v],-1),depth,f/np.median(depth)*H,near

def ar1(rng,shape,rho):
    e=rng.normal(size=shape);o=np.zeros(shape);
    for t in range(shape[0]):o[t]=(o[t-1]*rho if t else 0)+e[t]*np.sqrt(1-rho*rho)
    return o

def noisy(UV,depth,Hpx,view,rng,near,kind='',level=1.0):
    T=len(UV);out=np.zeros((T,33,4));
    sw=.0028*Hpx*level;sc=.0036*Hpx*level
    mult=np.ones(33);mult[[15,16,17,18,19,20,21,22,27,28,29,30,31,32]]=1.6
    if kind=='rot':mult[[15,16]]=2.2
    far=np.zeros(33,bool)
    if view=='side':
        fs=0 if near=='L' else 1 # MediaPipe odd=left, even=right
        far[[i for i in range(11,33) if i%2==fs]]=True
    m=mult*np.where(far,2.5,1)
    n=rng.normal(size=(T,33,2))*sw*m[None,:,None]+ar1(rng,(T,33,2),.9)*sc*m[None,:,None]
    uv=UV+n
    if view=='side':
        # occluded far-side joints get pulled toward the visible near-side joint
        k=rng.uniform(0,.3)
        for i in range(11,33):
            if far[i]:
                j=i+1 if i%2==1 else i-1
                uv[:,i]=uv[:,i]*(1-k)+uv[:,j]*k
        # brief near/far leg swaps (a known MediaPipe side-view failure)
        if rng.random()<.3:
            for _ in range(rng.integers(1,4)):
                t0=rng.integers(0,max(1,T-15));L=rng.integers(5,15)
                for a in (23,25,27,29,31):uv[t0:t0+L,[a,a+1]]=uv[t0:t0+L,[a+1,a]]
    # far-side joints are guessed but MediaPipe still scores them as fairly visible (measured on real
    # side-view video: near side ~0.98, far side ~0.85-0.92, far ankle under 0.5 in ~8% of frames)
    vis=np.where(far,rng.uniform(.75,.95),rng.uniform(.93,.99))[None,:]+ar1(rng,(T,33),.8)*np.where(far,.24,.04)
    vis=np.clip(vis,0,1)
    out[:,:,:2]=uv;out[:,:,2]=vis
    dz=(depth-depth[:,[23,24]].mean(1,keepdims=True))/ (Hpx/1.0) * Hpx/480
    out[:,:,3]=dz+rng.normal(size=dz.shape)*.03
    drop=rng.random(T)<.015
    return out,drop
