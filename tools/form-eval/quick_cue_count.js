const fs=require('fs');const [pre,exf]=process.argv.slice(2);require('./new_engine');const X=globalThis.__X;
const meta=JSON.parse(fs.readFileSync(pre+'.json'));const buf=fs.readFileSync(pre+'.bin');const F=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4);
let n=0,s=0,miss=0;for(const m of meta){if(m.kind!=='full'||m.inc||(exf&&m.ex!==exf))continue;let q=0;const E=X.mkEng(m.ex==='kx'?'kxf':m.ex,m.view,{cue:c=>{if(c==='Slower so it counts')q++},rep:()=>{}});const K=X.mkTrack();
 for(let t=0;t<m.T;t++){const b=m.off+t*132;let f=null;if(!isNaN(F[b])){f=[];for(let j=0;j<33;j++)f.push([F[b+j*4],F[b+j*4+1],F[b+j*4+2],F[b+j*4+3]])}const P=X.track(K,f,t/30);if(!P){E.m=null;continue}X.feed(E,P,t/30)}
 n++;s+=q;if(E.n<m.nreps)miss+=m.nreps-E.n;if(q)console.log(pre,m.ex,m.subj,m.lev,'reps',E.n,'/',m.nreps,'quick cues',q)}
console.log(pre,'sessions',n,'quick cues',s,'missed reps',miss)
