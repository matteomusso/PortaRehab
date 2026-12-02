"""Tune each form rule's threshold on the data, testing on people left out (leave-one-person-out)."""
import numpy as np,json
from train import load,XY
# app rule -> (feature, direction): rep is flagged if direction*(feature-threshold)>0
RULES={'sq side':{'lean':('trunkMax',1),'heel':('heelDev',1),'short':('peak',-1)},
 'st side':{'lean':('trunkMax',1),'heel':('heelDev',1),'short':('peak',-1)},
 'sq front':{'valg':('valgMax',1),'shift':('shiftMax',1),'short':('peak',-1)},
 'sc front':{'bend':('elbMin',-1),'shrug':('shrugDev',1),'tilt':('tiltDev',1),'short':('peak',-1)},
 'er front':{'abd':('abdMax',1),'shrug':('shrugDev',1),'short':('peak',-1)},
 'ir front':{'abd':('abdMax',1),'shrug':('shrugDev',1),'short':('peak',-1)},
 'rx side':{'shrug':('shrugDev',1),'lean':('trunkDev',1),'short':('peak',-1)},
 'kx side':{'thigh':('thighDev',1),'lean':('trunkDev',1),'short':('peak',-1)}}
def bal(p,y):return (np.mean(p[y])+np.mean(~p[~y]))/2
def fit(X,y,dirs):
    th=np.array([np.percentile(X[:,i],99) if d>0 else np.percentile(X[:,i],1) for i,d in enumerate(dirs)])
    for it in range(4):
        for i,d in enumerate(dirs):
            best=(-1,th[i])
            for c in np.percentile(X[:,i],np.linspace(1,99,99)):
                t=th.copy();t[i]=c;p=((X-t)*dirs>0).any(1);b=bal(p,y)
                if b>best[0]+1e-9:best=(b,c)
            th[i]=best[1]
    return th
def run(D):
    out={}
    for key,R in RULES.items():
        k=tuple(key.split())
        if k not in D:continue
        names=list(R);feats=[R[n][0] for n in names];dirs=np.array([R[n][1] for n in names])
        X,y,s,rule=XY(D[k],feats);pred=np.zeros(len(y),bool)
        for subj in np.unique(s):
            tr=s!=subj;th=fit(X[tr],y[tr],dirs);pred[s==subj]=((X[s==subj]-th)*dirs>0).any(1)
        th=fit(X,y,dirs)
        out[key]=dict(n=len(y),acc=np.mean(pred==y),sens=np.mean(pred[y]),spec=np.mean(~pred[~y]),th=dict(zip(names,np.round(th,3).tolist())),feats=feats)
    return out
if __name__=='__main__':
    D=load('./streams','./res_new.json');D.update(load('./streams_knee','./resk_new.json'))
    o=run(D)
    for k,v in o.items():print(f"{k:9} tuned rules LOPO acc {v['acc']*100:3.0f}% sens {v['sens']*100:3.0f}% spec {v['spec']*100:3.0f}%  thresholds {v['th']}")
    json.dump(o,open('./tuned_rules.json','w'),indent=1)
