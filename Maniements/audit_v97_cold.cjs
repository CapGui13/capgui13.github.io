const fs=require('fs'),{chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage(),q=await b.newPage();await p.goto('http://127.0.0.1:18837/baseline-site/Maniements/');await q.goto('http://127.0.0.1:18837/candidate-site/Maniements/');
const profiles=JSON.parse(fs.readFileSync('profile.json')),all=fs.readFileSync('native.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.body).map(x=>x.body);
const indices=profiles.map((x,i)=>({i,ms:x.time})).sort((a,b)=>b.ms-a.ms).filter((x,i)=>i%3===0).slice(0,20).map(x=>x.i);
const rows=indices.map(i=>all[i]);
const render=j=>{if(typeof secondPlanMemo!=='undefined')secondPlanMemo.clear();n.value=j.north;s.value=j.south;let t=performance.now(),h=objectiveHTML(j);return {h,ms:performance.now()-t}};
let out=[];for(let repeat=0;repeat<3;repeat++)for(let i=0;i<rows.length;i++){let j=rows[i],a,c;if((i+repeat)%2){c=await q.evaluate(render,j);a=await p.evaluate(render,j)}else{a=await p.evaluate(render,j);c=await q.evaluate(render,j)}assert.equal(a.h,c.h);out.push({n:j.north,s:j.south,repeat,old:a.ms,new:c.ms});fs.writeFileSync('cold.json',JSON.stringify(out));console.log(i,repeat,a.ms,c.ms)}await b.close()})().catch(e=>{console.error(e);process.exit(1)});
