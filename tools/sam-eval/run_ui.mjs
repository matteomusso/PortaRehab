// Runs every question in questions.json through Ask Sam in a real browser page and scores the answers.
// Usage: node run_ui.mjs <url> [out.json]   (the page answers with its built-in path unless a model is loaded)
import {createRequire} from 'module';import fs from 'fs';
const loadPW=()=>{for(const p of[import.meta.url,'/opt/node22/lib/node_modules/']){try{return createRequire(p)('playwright')}catch(e){}}throw new Error('playwright not found: npm i playwright')};
const {chromium}=loadPW();
const [url,out]=process.argv.slice(2);const Q=JSON.parse(fs.readFileSync(new URL('./questions.json',import.meta.url)));
const exe=process.env.CHROME_PATH||(fs.existsSync('/usr/bin/google-chrome')?'/usr/bin/google-chrome':undefined);
const b=await chromium.launch(exe?{executablePath:exe}:{});const p=await b.newPage();
await p.goto(url);await p.waitForTimeout(1200);
const res=[];
for(const t of Q){
 await p.evaluate(()=>{location.hash='coach'});await p.waitForTimeout(100);
 const n0=await p.$$eval('.b.them',x=>x.length);
 await p.fill('#msgIn',t.q);await p.press('#msgIn','Enter');
 await p.waitForFunction(n=>{const b=[...document.querySelectorAll('.b.them')];return b.length>n&&b.at(-1).textContent&&!document.getElementById('msgIn').disabled},n0,{timeout:20000});
 const a=await p.$eval('.b.them:last-of-type',x=>x.textContent).catch(async()=>p.evaluate(()=>[...document.querySelectorAll('.b.them')].at(-1).textContent));
 const lo=a.toLowerCase(),miss=t.has.filter(h=>!lo.includes(h.toLowerCase())),bad=t.no.filter(h=>lo.includes(h.toLowerCase()));
 res.push({q:t.q,pass:!miss.length&&!bad.length,miss,bad,a});
}
await b.close();
const n=res.filter(r=>r.pass).length;console.log(`${n}/${res.length} passed`);for(const r of res)if(!r.pass)console.log('FAIL',r.q,'| missing:',r.miss.join(', '),'| should not have:',r.bad.join(', '));
if(out)fs.writeFileSync(out,JSON.stringify(res,null,1));
