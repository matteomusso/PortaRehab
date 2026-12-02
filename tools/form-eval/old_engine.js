const R2=Math.PI/180;const P={knee:{ex:[]},sh:{ex:[]}};
const IDX={L:{ear:7,sh:11,el:13,wr:15,hip:23,kn:25,an:27,he:29,ft:31},R:{ear:8,sh:12,el:14,wr:16,hip:24,kn:26,an:28,he:30,ft:32}};
const CVW=480,CVH=640,dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),mid=(a,b)=>[(a[0]+b[0])/2,(a[1]+b[1])/2,Math.min(a[2],b[2])];
const ang3=(a,b,c)=>{const u=[a[0]-b[0],a[1]-b[1]],w=[c[0]-b[0],c[1]-b[1]],d=Math.hypot(...u)*Math.hypot(...w)||1;return Math.acos(Math.max(-1,Math.min(1,(u[0]*w[0]+u[1]*w[1])/d)))/R2};
const dirA=(a,b)=>Math.atan2(b[1]-a[1],b[0]-a[0])/R2,nrm=a=>((a+540)%360)-180,clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const RS=['short','over'];
const FX={
 kx:{place:'Side-on, about 2 m away, operated leg nearest the phone. Phone at knee height.',v:{side:{k:'leg',lbl:'Knee bend',prim:m=>m.bend,s0:90,s1:45,
  live:[['thigh','Thigh stays on the seat',(m,b)=>Math.abs(m.thigh-b.thigh)>10],['lean','Sit tall',(m,b)=>Math.abs(m.trunk-b.trunk)>15]],
  rep:[['over','Stop at your limit',r=>r.peak>1.22],['short','Straighten a bit more',r=>r.peak<.85],['fast','Lower slower',r=>r.down<1.2]]}}},
 hc:{place:'Side-on, about 2 m away, working leg nearest. Hold the counter with the far hand.',v:{side:{k:'leg',lbl:'Knee bend',prim:m=>m.bend,s0:5,s1:90,
  live:[['thigh','Keep your thigh still',(m,b)=>Math.abs(m.thigh-b.thigh)>15],['lean','Stand tall',(m,b)=>Math.abs(m.trunk-b.trunk)>15]],
  rep:[['short','Curl a bit higher',r=>r.peak<.85],['fast','Lower slower',r=>r.down<1.2]]}}},
 tk:{place:'Side-on, about 2 m away, strapped leg nearest. Whole body in frame.',v:{side:{k:'leg',lbl:'Knee bend',prim:m=>m.bend,s0:35,s1:5,
  live:[['lean','Stay upright',(m,b)=>Math.abs(m.trunk-b.trunk)>15]],
  rep:[['short','Straighten fully',r=>r.peak<.9],['hold','Hold at the top',r=>r.peak>=.9&&r.hold<.8]]}}},
 sq:{place:'Side-on to check depth, chest and heels. Facing the phone to check your knees and weight.',v:{
  side:{k:'leg',lbl:'Knee bend',prim:m=>m.bend,s0:5,s1:80,
   live:[['lean','Chest up',m=>m.trunk>45],['heel','Heels down',(m,b)=>m.heel-b.heel>.1]],
   rep:[['short','Sit back to the box',r=>r.peak<.85]]},
  front:{k:'legFront',lbl:'Depth',u:'%',prim:m=>m.drop,s0:0,s1:60,
   live:[['valg','Knees out over toes',m=>m.valg>.25],['shift','Weight even on both legs',m=>m.shift>.15]],
   rep:[['short','Sit back to the box',r=>r.peak<.85]]}}},
 er:{place:'Facing the phone, about 2 m away, upper body and hips in frame.',v:{front:{k:'armFront',lbl:'Rotation',prim:m=>m.rot,s0:0,s1:45,
  live:[['abd','Elbow to your side',m=>m.abd>20],['shrug','Shoulders down',(m,b)=>(b.shrug-m.shrug)/b.shrug>.2]],
  rep:[['short','Rotate a little further',r=>r.peak<.75],['fast','Return slower',r=>r.down<1.2]]}}},
 ir:{place:'Facing the phone, about 2 m away, upper body and hips in frame.',v:{front:{k:'armFront',lbl:'Rotation',prim:m=>-m.rot,s0:0,s1:60,
  live:[['abd','Elbow to your side',m=>m.abd>20],['shrug','Shoulders down',(m,b)=>(b.shrug-m.shrug)/b.shrug>.2]],
  rep:[['short','Rotate across your stomach',r=>r.peak<.75],['fast','Return slower',r=>r.down<1.2]]}}},
 rw:{place:'Side-on, about 2 m away, seated, working arm nearest.',v:{side:{k:'armSide',lbl:'Elbow back',prim:m=>m.back,s0:-40,s1:10,
  live:[['shrug','No shrugging',(m,b)=>(b.shrug-m.shrug)/b.shrug>.2],['lean',"Don't lean back",(m,b)=>Math.abs(m.trunk-b.trunk)>12]],
  rep:[['short','Pull your elbow back',r=>r.peak<.9],['fast','Return slower',r=>r.down<1.2]]}}},
 sc:{place:'Facing the phone, about 2 m away, arms and hips in frame.',v:{front:{k:'armFront',lbl:'Arm raise',prim:m=>m.elev,s0:10,s1:90,
  live:[['bend','Keep your elbow straight',m=>m.elb<150],['shrug','Shoulders down',(m,b)=>(b.shrug-m.shrug)/b.shrug>.2],['tilt','Stand tall',(m,b)=>Math.abs(m.tilt-b.tilt)>10]],
  rep:[['over','Stop at shoulder height',r=>r.peak>1.125],['short','Raise to shoulder height',r=>r.peak<.81],['fast','Lower slower',r=>r.down<1.2]]}}}
};
const EXALL=[...P.knee.ex,...P.sh.ex];
const exById=id=>EXALL.find(e=>e.id===id);
const views=id=>Object.keys(FX[id].v);
const VIEWN={side:'Side view',front:'Front view'};
const checksOf=(id,view)=>{const c=FX[id].v[view];return[...c.rep.filter(x=>RS.includes(x[0])),...c.live,...c.rep.filter(x=>!RS.includes(x[0]))]};

function feat(P,E){
 const k=E.c.k,ok=(...ii)=>ii.every(i=>P[i]&&P[i][2]>.5);
 if(k==='leg'||k==='armSide'){
  const keys=k==='leg'?['sh','hip','kn','an']:['sh','el','hip'],sc=s=>keys.reduce((a,q)=>a+P[IDX[s][q]][2],0),l=sc('L'),r=sc('R');
  if(!E.side||(E.st==='rest'&&Math.abs(l-r)>.4))E.side=l>=r?'L':'R';
  const I=IDX[E.side];if(!ok(...keys.map(q=>I[q])))return null;
  const sh=P[I.sh],hip=P[I.hip];let face=P[0][2]>.5&&Math.abs(P[0][0]-sh[0])>4?Math.sign(P[0][0]-sh[0]):Math.sign(P[I.ft][0]-P[I.he][0])||1;
  const m={trunk:Math.atan2((sh[0]-hip[0])*face,hip[1]-sh[1])/R2};
  if(k==='leg'){const kn=P[I.kn],an=P[I.an];m.bend=180-ang3(hip,kn,an);m.thigh=Math.atan2((kn[0]-hip[0])*face,kn[1]-hip[1])/R2;
   m.heel=ok(I.he,I.ft)?(P[I.ft][1]-P[I.he][1])/(dist(kn,an)||1):0;m.j=kn}
  else{const el=P[I.el];m.back=nrm(dirA(sh,el)-dirA(sh,hip))*face;m.shrug=ok(I.ear)?(sh[1]-P[I.ear][1])/(dist(sh,hip)||1):.3;m.j=sh}
  return m}
 if(!ok(11,12,23,24))return null;
 const ms=mid(P[11],P[12]),mh=mid(P[23],P[24]),tl=dist(ms,mh)||1,m={tilt:Math.atan2(ms[0]-mh[0],mh[1]-ms[1])/R2};
 if(k==='armFront'){
  for(const s of['L','R']){const w=P[IDX[s].wr];const pw=E.pw[s];if(pw&&w[2]>.5)E.mv[s]=E.mv[s]*.92+dist(w,pw)*.08;E.pw[s]=w}
  if(!E.arm||(E.st==='rest'&&E.mv[E.arm==='L'?'R':'L']>E.mv[E.arm]*1.6+.3))E.arm=E.mv.L>E.mv.R?'L':'R';
  const I=IDX[E.arm];if(!ok(I.el,I.wr))return null;
  const sh=P[I.sh],el=P[I.el],wr=P[I.wr],down=dirA(ms,mh),sg=Math.sign(el[0]-ms[0])||1;
  m.abd=Math.abs(nrm(dirA(sh,el)-down));m.elev=Math.abs(nrm(dirA(sh,wr)-down));m.elb=ang3(sh,el,wr);
  m.rot=Math.asin(clamp((wr[0]-el[0])*sg/((dist(sh,el)||1)*.9),-1,1))/R2;
  m.shrug=ok(I.ear)?(sh[1]-P[I.ear][1])/tl:.3;m.j=E.c.lbl==='Arm raise'?sh:el;return m}
 if(!ok(25,26,27,28))return null;
 const hw=dist(P[23],P[24])||1;let vg=0,dr=0;
 for(const s of['L','R']){const I=IDX[s],h=P[I.hip],kn=P[I.kn],an=P[I.an],xl=h[0]+(an[0]-h[0])*(kn[1]-h[1])/((an[1]-h[1])||1);
  vg=Math.max(vg,(kn[0]-xl)*Math.sign(mh[0]-h[0])/hw);dr+=(kn[1]-h[1])/((an[1]-kn[1])||1)}
 m.valg=vg;m.shift=Math.abs(mh[0]-mid(P[27],P[28])[0])/hw;m.drop=100*(1-dr/2);m.j=mid(P[25],P[26]);return m}

function mkEng(id,view,cb){return{id,view,c:FX[id].v[view],st:'rest',n:0,good:0,b:null,r:null,side:null,arm:null,mv:{L:0,R:0},pw:{},lt:null,v:null,p:0,m:null,cb}}
function feed(E,P,t){
 const m=feat(P,E);if(!m){E.m=null;return}
 const c=E.c,v=c.prim(m),p=(v-c.s0)/(c.s1-c.s0),dt=E.lt==null?0:clamp(t-E.lt,0,.25);E.lt=t;E.v=v;E.p=p;E.m=m;
 if(E.st==='rest'){if(!E.b)E.b={...m};else for(const q in m)if(typeof m[q]==='number')E.b[q]+=(m[q]-E.b[q])*.15;
  if(p>.35){E.st='move';E.r={t0:t,peak:p,hi:t,hold:0,live:{},f:[],said:0}}return}
 const r=E.r;if(p>r.peak)r.peak=p;if(p>=.9*r.peak)r.hi=t;if(p>=.8)r.hold+=dt;
 for(const[q,cue,fn]of c.live)if(fn(m,E.b)){r.live[q]=(r.live[q]||0)+dt;if(r.live[q]>=.3&&!r.f.some(x=>x[0]===q)){r.f.push([q,cue]);r.said=1;E.cb.cue(cue,false)}}
 if(p<.2){E.st='rest';if(r.peak<.45)return;r.down=t-r.hi;
  for(const[q,cue,fn]of c.rep)if(fn(r)&&!r.f.some(x=>x[0]===q))r.f.unshift([q,cue]);
  r.f.sort((a,b)=>checksOf(E.id,E.view).findIndex(x=>x[0]===a[0])-checksOf(E.id,E.view).findIndex(x=>x[0]===b[0]));
  E.n++;const ok=!r.f.length;if(ok)E.good++;E.last={n:E.n,ok,k:r.f.map(x=>x[0]),f:r.f.map(x=>x[1])};
  E.cb.rep(E.last,r.said)}}
// proxies used only for testing on UI-PRMD movements that are not in the app
eval(require('fs').readFileSync('./proxies.js','utf8'));
// what FormRun does before feed(): EMA .55 on x,y; no pose -> E.m=null
function runOld(id,view,frames,fps){const E=mkEng(id,view,{cue:()=>{},rep:()=>{}});let sm=null;const reps=[];E.cb.rep=(r)=>reps.push({...r,t:t});let t=0;
 for(let i=0;i<frames.length;i++){t=i/fps;const raw=frames[i];if(!raw){sm=null;E.m=null;continue}
  sm=sm?sm.map((q,j)=>[q[0]+(raw[j][0]-q[0])*.55,q[1]+(raw[j][1]-q[1])*.55,raw[j][2]]):raw.map(p=>[p[0],p[1],p[2]]);feed(E,sm,t)}
 return {n:E.n,good:E.good,reps}}
module.exports={runOld,FX};
