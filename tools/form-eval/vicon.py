import numpy as np,os
ROOT=os.environ.get('UIPRMD','data/UI-PRMD')
# Plug-in Gait marker order (39)
N='LFHD RFHD LBHD RBHD C7 T10 CLAV STRN RBAK LSHO LUPA LELB LFRM LWRA LWRB LFIN RSHO RUPA RELB RFRM RWRA RWRB RFIN LASI RASI LPSI RPSI LTHI LKNE LTIB LANK LHEE LTOE RTHI RKNE RTIB RANK RHEE RTOE'.split()
I={n:i for i,n in enumerate(N)}
def rd(f):
    with open(f) as fh:return np.array(fh.read().replace(',',' ').split(),float)
def nz(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
UP=np.array([0,1.,0])
def load(folder,mv,subj,ep=None,inc=False):
    s=f'm{mv:02d}_s{subj:02d}'+(f'_e{ep:02d}' if ep else '')
    f=f'{ROOT}/{folder}/Vicon/Positions/{s}_positions{"_inc" if inc else ""}.txt'
    if not os.path.exists(f):return None
    a=rd(f).reshape(-1,39,3)
    a=a[:,:,[0,2,1]]/10.0;a[:,:,2]*=-1   # -> cm, y up, right-handed
    t=np.arange(0,len(a)-1,100/30.)       # 100 Hz -> 30 fps
    i0=np.floor(t).astype(int);w=(t-i0)[:,None,None]
    return a[i0]*(1-w)+a[i0+1]*w
def to_mp(V):
    g=lambda *n:np.mean([V[:,I[k]] for k in n],0)
    T=len(V);M=np.zeros((T,33,3))
    V=V.copy();miss=np.abs(V).sum(-1)==0
    # some recordings lost the front pelvis (ASIS) markers: rebuild them from the back ones and the trunk
    if miss[:,[I['LASI'],I['RASI']]].any():
        f2=nz((g('CLAV','STRN')-g('C7','T10'))*[1,0,1])
        for s in 'LR':
            m=miss[:,I[s+'ASI']];V[m,I[s+'ASI']]=V[m,I[s+'PSI']]+f2[m]*18
    if miss.any():
        for j in np.nonzero(miss.any(0))[0]:
            ok=~miss[:,j]
            if ok.sum()>2:
                for c in range(3):V[~ok,j,c]=np.interp(np.nonzero(~ok)[0],np.nonzero(ok)[0],V[ok,j,c])
    fwd=nz((g('LASI','RASI')-g('LPSI','RPSI'))*[1,0,1]);across=nz((V[:,I['LASI']]-V[:,I['RASI']])*[1,0,1])
    for s,o in (('L',0),('R',1)):
        hip=g(s+'ASI',s+'PSI')*.5+V[:,I[s+'ASI']]*.5-UP*9+across*(1 if s=='L' else -1)*1.5
        M[:,11+o]=V[:,I[s+'SHO']]-UP*2;M[:,13+o]=V[:,I[s+'ELB']];M[:,15+o]=g(s+'WRA',s+'WRB')
        M[:,23+o]=hip;M[:,25+o]=V[:,I[s+'KNE']];M[:,27+o]=V[:,I[s+'ANK']];M[:,29+o]=V[:,I[s+'HEE']];M[:,31+o]=V[:,I[s+'TOE']]
        for k in (17,19,21):M[:,k+o]=V[:,I[s+'FIN']]
    hd=g('LFHD','RFHD','LBHD','RBHD');front=g('LFHD','RFHD');hf=nz(front-g('LBHD','RBHD'))
    M[:,0]=front+hf*3-UP*6
    for i in range(1,7):M[:,i]=front+hf*1-UP*2+across*(2.5 if i<4 else -2.5)
    M[:,7]=hd+across*7.5-UP*4;M[:,8]=hd-across*7.5-UP*4;M[:,9]=M[:,0]-UP*5+across*2;M[:,10]=M[:,0]-UP*5-across*2
    return M,fwd[:30].mean(0),across[:30].mean(0)
