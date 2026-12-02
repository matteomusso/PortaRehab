import json,sys,numpy as np,collections,argparse
ap=argparse.ArgumentParser();ap.add_argument('meta');ap.add_argument('res',nargs='+');ap.add_argument('--subj',default='');ap.add_argument('--ignore',default='fast,hold,over')
a=ap.parse_args();meta=json.load(open(a.meta+'.json'));ign=set(a.ignore.split(','))
subj=set(int(x) for x in a.subj.split(',')) if a.subj else None
def table(res):
  rows=collections.defaultdict(list)
  for m,r in zip(meta,res):
    if r is None or (subj and m['subj'] not in subj):continue
    rows[(m['ex'],m['view'],m['kind'],m['lev'])].append((m,r))
  out={}
  for (ex,view,kind,lev) in sorted({(k[0],k[1],k[3]) + ('',) for k in rows},key=str):pass
  keys=sorted({(k[0],k[1],k[3]) for k in rows})
  for ex,view,lev in keys:
    F=rows.get((ex,view,'full',lev),[]);S=rows.get((ex,view,'seg',lev),[])
    Fc=[(m,r) for m,r in F if not m['inc']]
    err=np.array([r['n']-m.get('nreps',10) for m,r in Fc]) if Fc else np.array([np.nan])
    # form: every counted rep is labelled by its recording (correct / incorrect)
    src=F if ex in('er','ir') else S
    y=[];p=[]
    for m,r in src:
      for f in r['faults']:
        y.append(m['inc']);p.append(any(k not in ign for k in f))
    y=np.array(y,bool);p=np.array(p,bool)
    det=np.mean([r['n']>=1 for m,r in S if not m['inc']]) if S else np.nan
    out[(ex,view,lev)]=dict(exact=np.mean(err==0),pm1=np.mean(abs(err)<=1),mae=np.mean(abs(err)),det=det,acc=np.mean(y==p) if len(y) else np.nan,sens=np.mean(p[y]) if y.any() else np.nan,spec=np.mean(~p[~y]) if (~y).any() else np.nan,n=len(y))
  return out
T=[table(json.load(open(f))) for f in a.res]
print(f"{'exercise':16} lev | " + " || ".join(f"{f.split('/')[-1][:14]:14}: exact ±1  MAE  det | form acc sens spec" for f in a.res))
for k in T[0]:
  print(f"{k[0]+' '+k[1]:16} {k[2]} | "+" || ".join(f"{t[k]['exact']*100:5.0f}% {t[k]['pm1']*100:4.0f}% {t[k]['mae']:4.2f} {t[k]['det']*100:4.0f}% | {t[k]['acc']*100:4.0f}% {t[k]['sens']*100:4.0f}% {t[k]['spec']*100:4.0f}%" for t in T))
