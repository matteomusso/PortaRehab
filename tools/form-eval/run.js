// usage: node run.js <old|new> <streams prefix> <out.json> [TUNE json] [ex filter]
const fs=require('fs');const [eng,pre,out,tj,exf]=process.argv.slice(2);
const meta=JSON.parse(fs.readFileSync(pre+'.json'));const buf=fs.readFileSync(pre+'.bin');const F=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4);
const frames=m=>{const o=[];for(let t=0;t<m.T;t++){const b=m.off+t*132;if(isNaN(F[b])){o.push(null);continue}const f=[];for(let j=0;j<33;j++)f.push([F[b+j*4],F[b+j*4+1],F[b+j*4+2],F[b+j*4+3]]);o.push(f)}return o};
const E=eng==='old'?require('./old_engine'):require('./new_engine');if(tj&&eng==='new')Object.assign(E.TUNE,JSON.parse(tj));
const res=[];for(const m of meta){if(exf&&!exf.split(',').includes(m.ex)){res.push(null);continue}
 const id=m.ex==='kx'?'kxf':m.ex;const r=(eng==='old'?E.runOld:E.runNew)(id,m.view,frames(m),30);
 res.push({n:r.n,good:r.good,faults:r.reps.map(x=>x.k),x:r.reps.map(x=>x.x||null)})}
fs.writeFileSync(out,JSON.stringify(res));
