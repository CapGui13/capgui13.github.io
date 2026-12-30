const fs=require('fs'),{chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let p=await b.newPage();await p.goto('http://127.0.0.1:18842/candidate-site/Maniements/');
const profiles=JSON.parse(fs.readFileSync('profile.json')),all=fs.readFileSync('native.jsonl','utf8').trim().split('\n').map(JSON.parse).filter(x=>x.body).map(x=>x.body);
const indices=[...new Set([...profiles.map((x,i)=>({i,ms:x.time})).sort((a,b)=>b.ms-a.ms).slice(0,30).map(x=>x.i),...all.map((x,i)=>i).filter(i=>i%11===0)])];
let code=fs.readFileSync('candidate-site/Maniements/index.html','utf8');code=code.slice(code.indexOf('function computeCertifiedSecondPlan('),code.indexOf('// Legacy partial curves contain'));
code=code.replace('for(const o of fastOptions(left)){',`const choices=fastOptions(left);const ref=new Map();
 for(const {m,label} of pool){const hit=left&m;if(!hit||hit===left)continue;const idx=classes.findIndex(c=>(hit&c)===hit);if(idx<0)continue;const prior=ref.get(hit);if(!prior||label.length<prior.condition.length)ref.set(hit,{condition:label,idx,mask:m,hit,size:countMask(hit)});}
 const expected=[...ref.values()].sort((a,b)=>b.size-a.size||a.condition.length-b.condition.length).slice(0,12);
 const tuple=x=>[x.condition,x.idx,x.mask.toString(),x.hit.toString(),x.size].join('|');
 if(choices.length!==expected.length||choices.some((x,i)=>tuple(x)!==tuple(expected[i])))throw Error('option order mismatch');
 window.checks++;window.predicateChecks+=pool.length;window.optionsChecked+=choices.length;
 for(const o of choices){`);
await p.evaluate(code=>{window.checks=0;window.predicateChecks=0;window.optionsChecked=0;computeCertifiedSecondPlan=eval('('+code.trim()+')')},code);
for(let i=0;i<indices.length;i+=6){let rows=indices.slice(i,i+6).map(k=>all[k]);let counts=await p.evaluate(rows=>{for(const j of rows){secondPlanMemo.clear();n.value=j.north;s.value=j.south;objectiveHTML(j);}return {checks,predicateChecks,optionsChecked}},rows);console.log(i+rows.length,JSON.stringify(counts));}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
