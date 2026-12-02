const fs=require('fs');
function rot(pre,filt){const meta=JSON.parse(fs.readFileSync(pre+'.json'));const buf=fs.readFileSync(pre+'.bin');const F=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4);
 const out=[];meta.forEach((m,k)=>{if(!filt(m))return;const a=[],s=[];for(let t=0;t<Math.min(m.T,20);t++){const b=m.off+t*132;if(isNaN(F[b]))continue;const g=j=>[F[b+j*4],F[b+j*4+1],F[b+j*4+2],F[b+j*4+3]];
  const L=g(11),R=g(12),Lh=g(23),Rh=g(24);a.push(Math.abs(Math.atan2((L[3]-R[3]+Lh[3]-Rh[3])/2,Math.abs(L[0]-R[0]+Lh[0]-Rh[0])/2))*57.3);
  s.push(Math.abs(L[0]-R[0])/Math.abs((L[1]+R[1])/2-(Lh[1]+Rh[1])/2))}
  a.sort((x,y)=>x-y);s.sort((x,y)=>x-y);out.push([a[a.length>>1],s[s.length>>1],m.ex,m.subj])});return out}
const q=(v,p)=>{v=[...v].sort((x,y)=>x-y);return v[Math.floor(p*(v.length-1))].toFixed(2)};
for(const [pre,f] of [['streams',m=>m.view==='front'&&m.ex==='sq'],['streams_r24',m=>m.view==='front'],['cdc/streams',m=>m.ex==='sq'],['real',m=>1]]){const o=rot(pre,f);if(!o.length)continue;
 console.log(pre,'n',o.length,'rot deg p5/p50/p95',q(o.map(x=>x[0]),.05),q(o.map(x=>x[0]),.5),q(o.map(x=>x[0]),.95),'| sw p5/p50/p95',q(o.map(x=>x[1]),.05),q(o.map(x=>x[1]),.5),q(o.map(x=>x[1]),.95))}
