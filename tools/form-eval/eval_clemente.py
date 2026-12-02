import json,sys,collections,numpy as np
m=json.load(open('streams_clem.json'));R={k:json.load(open(f'res_clem_{k}.json')) for k in sys.argv[1:]}
g=collections.defaultdict(lambda:collections.defaultdict(list))
for i,x in enumerate(m):
    for k,r in R.items():
        g[(x['ex'],x['view'],x['lev'])][k].append((r[i]['n']-x['nreps'],r[i]['n'],x['nreps'],np.mean([any(f not in('fast','hold','over','slow') for f in fl) for fl in r[i]['faults']]) if r[i]['faults'] else np.nan))
for key,d in sorted(g.items()):
    print(key,' | '.join(f"{k}: exact {np.mean([e==0 for e,*_ in v])*100:.0f}% ±1 {np.mean([abs(e)<=1 for e,*_ in v])*100:.0f}% MAE {np.mean([abs(e) for e,*_ in v]):.2f} FA {np.nanmean([f for *_,f in v])*100:.0f}%" for k,v in d.items()))
    if '-v' in sys.argv[0:1]:pass
