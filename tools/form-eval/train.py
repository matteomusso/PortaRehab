import json,numpy as np,collections,sys
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
IGN={'fast','hold','over'}
def load(pre,res):
    meta=json.load(open(pre+'.json'));R=json.load(open(res));D=collections.defaultdict(list)
    for m,r in zip(meta,R):
        if r is None:continue
        ex=m['ex'];src_ok=(m['kind']=='full') if ex in('er','ir') else (m['kind']=='seg')
        if not src_ok:continue
        for f,x in zip(r['faults'],r['x']):
            D[(ex,m['view'])].append(dict(subj=m['subj'],inc=m['inc'],lev=m['lev'],rule=any(k not in IGN for k in f),x=x,err=m.get('err','')))
    return D
FEATS={'sq side':['peak','trunkMax','trunkDev','heelDev','thighDev','dur'],'st side':['peak','trunkMax','trunkDev','heelDev','thighDev','dur'],
 'sq front':['peak','valgMax','shiftMax','tiltDev','dur'],'sc front':['peak','elbMin','shrugDev','tiltDev','abdMax','dur'],
 'er front':['peak','abdMax','shrugDev','tiltDev','elbMin','dur'],'ir front':['peak','abdMax','shrugDev','tiltDev','elbMin','dur'],
 'rx side':['peak','shrugDev','trunkDev','dur'],'kx side':['peak','thighDev','trunkDev','dur']}
def XY(rows,feats):
    X=np.array([[ (r['x'].get(f,0) if r['x'] else 0) - (r['x']['p0'] if f=='peak' else 0) for f in feats] for r in rows],float)
    return np.nan_to_num(X),np.array([r['inc'] for r in rows]),np.array([r['subj'] for r in rows]),np.array([r['rule'] for r in rows])
def evaluate(D,out=None):
    res={};models={}
    for (ex,view),rows in sorted(D.items()):
        key=f'{ex} {view}';feats=FEATS[key];X,y,s,rule=XY(rows,feats)
        if len(set(y))<2:continue
        pred=np.zeros(len(y),bool);prob=np.zeros(len(y))
        for subj in np.unique(s):     # leave one person out
            tr=s!=subj;te=s==subj
            mu=X[tr].mean(0);sd=X[tr].std(0)+1e-9
            clf=LogisticRegression(C=.5,class_weight='balanced',max_iter=2000).fit((X[tr]-mu)/sd,y[tr])
            prob[te]=clf.predict_proba((X[te]-mu)/sd)[:,1];pred[te]=prob[te]>.5
        mu=X.mean(0);sd=X.std(0)+1e-9;clf=LogisticRegression(C=.5,class_weight='balanced',max_iter=2000).fit((X-mu)/sd,y)
        models[key]=dict(f=feats,mu=mu.round(4).tolist(),sd=sd.round(4).tolist(),w=clf.coef_[0].round(4).tolist(),b=round(float(clf.intercept_[0]),4))
        def st(p):return dict(acc=np.mean(p==y),sens=np.mean(p[y]),spec=np.mean(~p[~y]))
        res[key]=dict(n=len(y),people=len(np.unique(s)),rule=st(rule),lr=st(pred),auc=roc_auc_score(y,prob))
    return res,models
if __name__=='__main__':
    D=load('./streams','./res_new.json');Dk=load('./streams_knee','./resk_new.json');D.update(Dk)
    res,models=evaluate(D)
    print(f"{'exercise':10} reps people | rules: acc sens spec | learned (leave-one-person-out): acc sens spec AUC")
    for k,v in res.items():
        print(f"{k:10} {v['n']:5} {v['people']:3} | {v['rule']['acc']*100:4.0f}% {v['rule']['sens']*100:4.0f}% {v['rule']['spec']*100:4.0f}% | {v['lr']['acc']*100:4.0f}% {v['lr']['sens']*100:4.0f}% {v['lr']['spec']*100:4.0f}% {v['auc']:.2f}")
    json.dump(models,open('./models.json','w'),indent=0)

def cross(train_D,test_D,key):
    feats=FEATS[key];X,y,s,_=XY(train_D[tuple(key.split())],feats);Xt,yt,st_,rule=XY(test_D[tuple(key.split())],feats)
    mu=X.mean(0);sd=X.std(0)+1e-9;clf=LogisticRegression(C=.5,class_weight='balanced',max_iter=2000).fit((X-mu)/sd,y)
    pr=clf.predict_proba((Xt-mu)/sd)[:,1];p=pr>.5
    f=lambda q:(np.mean(q==yt),np.mean(q[yt]),np.mean(~q[~yt]))
    return f(rule),f(p),roc_auc_score(yt,pr),len(yt)
