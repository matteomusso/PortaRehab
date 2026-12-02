import json,numpy as np
# convert MediaPipe output to app canvas frames (480x640 portrait, cover-crop) like FormRun does
CVW,CVH=480,640;VW,VH=320,240
sc=max(CVW/VW,CVH/VH);w,h=VW*sc,VH*sc;x0,y0=(CVW-w)/2,(CVH-h)/2
segs=[('Half_squat','sq','front',500,1075,3),('Half_squat','sq','front',1215,1460,0),
      ('Leg_Extension','kx','side',859,1337,None),('Leg_Extension','kx','side',1337,1470,None),
      ('Leg_Curl','hc','side',687,995,None),('Row_Machine','rw','side',3,650,None)]
blob=[];meta=[];off=0
for n,ex,view,a,b,nr in segs:
    d=json.load(open(f'cdc/{n}.json'))['lm'][a:b];arr=np.full((len(d),33,4),np.nan,np.float32)
    for i,f in enumerate(d):
        if f:arr[i]=[[x0+p[0]*w,y0+p[1]*h,p[3],p[2]*w] for p in f]
    blob.append(arr.ravel());meta.append(dict(ex=ex,view=view,src=n,a=a,b=b,nreps=nr,off=off,T=len(d)));off+=arr.size
np.concatenate(blob).tofile('cdc/streams.bin');json.dump(meta,open('cdc/streams.json','w'))
