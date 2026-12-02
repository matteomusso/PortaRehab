import sys,cv2,numpy as np,mediapipe as mp,json
from mediapipe.tasks.python import vision, BaseOptions
vid,model,mode,out=sys.argv[1:5]
opt=vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=f'models/pose_{model}.task'),running_mode=vision.RunningMode.VIDEO,num_poses=1,min_pose_detection_confidence=.5,min_tracking_confidence=.5)
pl=vision.PoseLandmarker.create_from_options(opt)
c=cv2.VideoCapture(vid);fps=c.get(5);i=0;L=[];W=[]
while True:
    ok,f=c.read()
    if not ok:break
    if mode=='app':  # cover-crop to 480x640 portrait like the app canvas
        h,w=f.shape[:2];sc=max(480/w,640/h);f=cv2.resize(f,(int(w*sc+.5),int(h*sc+.5)));H,Wd=f.shape[:2];x0=(Wd-480)//2;y0=(H-640)//2;f=f[y0:y0+640,x0:x0+480]
    img=mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(f,cv2.COLOR_BGR2RGB))
    r=pl.detect_for_video(img,int(i*1000/fps));i+=1
    if r.pose_landmarks:
        L.append([[p.x,p.y,p.z,p.visibility] for p in r.pose_landmarks[0]]);W.append([[p.x,p.y,p.z] for p in r.pose_world_landmarks[0]])
    else: L.append(None);W.append(None)
print("ok");json.dump({'fps':fps,'lm':L,'world':W},open(out,'w'))
print(vid,model,mode,'frames',i,'detected',sum(x is not None for x in L))
