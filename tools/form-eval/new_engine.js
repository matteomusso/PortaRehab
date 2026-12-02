const R2=Math.PI/180;const P={knee:{ex:[]},sh:{ex:[]}};
eval(require('fs').readFileSync('engine_app.js','utf8')+"\n;eval(require('fs').readFileSync('./proxies.js','utf8'));\nglobalThis.__X={FX,TUNE,mkEng,feed,mkTrack,track};");
function runNew(id,view,frames,fps){const E=mkEng(id,view,{cue:()=>{},rep:()=>{}});const K=mkTrack();const reps=[];E.cb.rep=r=>reps.push(r);
 for(let i=0;i<frames.length;i++){const t=i/fps;const P=track(K,frames[i],t);if(!P){E.m=null;continue}feed(E,P,t)}
 return {n:E.n,good:E.good,reps}}
module.exports={runNew,FX:globalThis.__X.FX,TUNE:globalThis.__X.TUNE};
