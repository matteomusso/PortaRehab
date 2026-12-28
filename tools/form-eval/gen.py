import numpy as np,json,zlib
from synth import to_mp,load,retarget_rotation,camera,noisy
# app exercise <- UI-PRMD movement
CFG=[('sq','side',1),('sq','front',1),('sc','front',10),('er','front',9),('ir','front',9),('rx','side',8),('st','side',5)]
out=[];blob=[];off=0
def add(meta,o,drop):
    global off
    a=o.astype(np.float32);a[drop]=np.nan
    meta['off']=off;meta['T']=len(a);off+=a.size;blob.append(a.reshape(-1));out.append(meta)
for ex,view,mv in CFG:
    for subj in range(1,11):
        for inc in (False,True):
            for kind in ('full','seg'):
                folder=('Incorrect ' if inc else '')+('Movements' if kind=='full' else 'Segmented Movements')
                eps=[None] if kind=='full' else list(range(1,11))
                for ep in eps:
                    V=load(folder,mv,subj,ep,inc)
                    if V is None or len(V)<10 or not np.isfinite(V).all():continue
                    M,f,a=to_mp(V)
                    if ex in('er','ir'):M,_=retarget_rotation(M,f,a)
                    pad=45 if kind=='full' else 25
                    M=np.concatenate([np.repeat(M[:1],pad,0),M,np.repeat(M[-1:],pad,0)])
                    for lev in (1.0,1.7):
                        seed=zlib.crc32(repr((ex,view,subj,inc,kind,ep,lev)).encode())
                        rng=np.random.default_rng(seed)
                        nr=None
                        if ex=='rx':nr='L' if np.ptp(M[:,15,0])+np.ptp(M[:,15,2])>np.ptp(M[:,16,0])+np.ptp(M[:,16,2]) else 'R'
                        UV,dep,H,near=camera(M,f,a,view,rng,near=nr)
                        o,drop=noisy(UV,dep,H,view,rng,near,kind='rot' if ex in('er','ir') else '',level=lev)
                        if kind=='full':drop[:pad]=False
                        add(dict(ex=ex,view=view,mv=mv,subj=subj,inc=inc,kind=kind,ep=ep,lev=lev,near=near),o,drop)
np.concatenate(blob).tofile('./streams.bin');json.dump(out,open('./streams.json','w'))
print(len(out),'streams',sum(m['T'] for m in out),'frames')
