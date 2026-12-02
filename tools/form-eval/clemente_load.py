import numpy as np
import os;D=os.path.join(os.environ.get('CLEMENTE','data/3D-HPE-dataset'),'data_pos_mediapipe','')
J=[11,12,13,14,15,16,23,24,25,26,27,28]
def load(s,e):
    a=np.loadtxt(f'{D}{s}{e}.txt');fr=a[:,0].astype(int);X=a[:,1:].reshape(len(a),12,3)
    return fr,X
def ang(a,b,c):
    u=a-b;w=c-b;return np.degrees(np.arccos(np.clip((u*w).sum(-1)/np.linalg.norm(u,axis=-1)/np.linalg.norm(w,axis=-1),-1,1)))
