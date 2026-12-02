import cv2,json,numpy as np,sys
n=sys.argv[1];c=cv2.VideoCapture(f'cdc/{n}.webm');prev=None;cuts=[0];i=0
while True:
    ok,f=c.read()
    if not ok:break
    h=cv2.calcHist([cv2.cvtColor(f,cv2.COLOR_BGR2HSV)],[0,1],None,[16,8],[0,180,0,256]);cv2.normalize(h,h)
    if prev is not None and cv2.compareHist(prev,h,cv2.HISTCMP_BHATTACHARYYA)>.35:cuts.append(i)
    prev=h;i+=1
cuts.append(i)
d=json.load(open(f'cdc/{n}.json'))['lm']
for a,b in zip(cuts[:-1],cuts[1:]):
    if b-a<45:continue
    L=[x for x in d[a:b] if x];
    if not L:print(a,b,'none');continue
    L=np.array(L);v=L[:,[11,12,23,24,25,26,27,28],3].mean(0)
    ht=np.nanmedian(L[:,[27,28],1].mean(1)-L[:,[11,12],1].mean(1))
    print(f'{a:5d}-{b:5d} ({(b-a)/30:4.1f}s) det {len(L)/(b-a):.2f} vis sh/hip/kn/an {v[:2].mean():.2f}/{v[2:4].mean():.2f}/{v[4:6].mean():.2f}/{v[6:].mean():.2f} body h {ht:.2f}')
