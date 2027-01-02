'use strict';
const fs=require('fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
const fixtures=JSON.parse(fs.readFileSync(process.argv[2]||'../../fixtures.json'));
const base=process.env.AUDIT_BASE||'http://127.0.0.1:18923/';
async function hook(p,f){
 await p.evaluate(f=>{
  window.hybridDisabled=true;
  const old=window.apiFetch;window.recoveryQA={response:null,departures:null,line:null,vac:null,gated:false,calls:0};
  window.apiFetch=async(path,opt)=>{
   const u=new URL(path,location.href),a=u.pathname.split('/').pop(),matches=u.searchParams.get('n')===f.n&&u.searchParams.get('s')===f.s;
   if(a==='combination'&&matches)return {ok:true,status:200,json:async()=>structuredClone(f.partial)};
   const r=await old(path,opt);
   if(matches&&r.ok&&['recover','departures','linecompare','vacancies'].includes(a)){
    const j=await r.json();if(a==='recover'){recoveryQA.response=j;await new Promise(resolve=>{recoveryQA.release=resolve;recoveryQA.gated=true;});}
    if(a==='departures'){recoveryQA.departures=j;recoveryQA.calls++;}if(a==='linecompare')recoveryQA.line=j;if(a==='vacancies')recoveryQA.vac=j;
    return {ok:r.ok,status:r.status,json:async()=>j};
   }
   return r;
  };
 },f)
}
async function set(p,f){await p.locator('#n').fill(f.n);await p.locator('#s').fill(f.s);await p.waitForFunction(()=>window.recoveryQA?.gated,null,{timeout:120000})}
async function measure(p){return p.evaluate(()=>({goals:[...document.querySelectorAll('.goal-choice')].map(e=>[e.dataset.selectGoal,e.disabled,e.querySelector('.num').innerText]),selected:document.querySelector('.goal-choice[aria-pressed=true]')?.dataset.selectGoal??null,line:!!document.querySelector('#linecompare'),vac:!!document.querySelector('#vacancybox'),dep:!!document.querySelector('#pendingdepartures'),columns:[...document.querySelectorAll('#advancedTable th[data-advanced-target]')].map(e=>e.dataset.advancedTarget),open:document.querySelector('#out>details')?.open,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,rows:[...document.querySelectorAll('#advancedTable tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent)),knownW:document.querySelector('#knownW')?.value??null,lineA:document.querySelector('#lineA')?.value??null,calls:recoveryQA.calls}))}
function proof(j){return j.curve.map(r=>[r.target,r.fraction??null]);}
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 try{
 for(const [i,f] of fixtures.entries())if(!process.env.RUN_KIND||f.kind===process.env.RUN_KIND)for(const label of ['base','candidate']){
   const p=await b.newPage({viewport:{width:i%2?390:1024,height:844}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));await p.goto(base+label+'/');await hook(p,f);await set(p,f);assert.deepEqual(proof(await p.evaluate(()=>recoveryQA.response)),proof(f.full));await p.locator('#out>details>summary').click();
   if(f.kind==='middle'){
    await p.locator('[data-select-goal="4"]').click();await p.locator('#knownW').fill('1');await p.locator('#lineA').selectOption({index:1});await p.locator('#calcdepartures').click();await p.waitForFunction(()=>!!document.querySelector('#advancedTable')&&!document.querySelector('#pendingdepartures')?.dataset.running,null,{timeout:120000});
    assert.deepEqual((await p.evaluate(()=>recoveryQA.departures)).root_actions,f.dep.root_actions);
   }
   const pre=await measure(p);await p.evaluate(()=>recoveryQA.release());await p.waitForFunction(()=>centralWork.hidden,null,{timeout:120000});const post=await measure(p);
   assert.equal(post.open,true);assert.equal(post.overflow,false);assert.deepEqual(errors,[]);
   if(f.kind==='first'){
    assert.equal(pre.line,false);assert.equal(pre.vac,false);
    assert.equal(post.line,label==='candidate');assert.equal(post.vac,label==='candidate');assert.equal(post.selected,'3');
    if(label==='candidate'){
     assert.equal(pre.dep,false);assert.equal(post.dep,true);await p.locator('#calcdepartures').click();await p.waitForFunction(()=>!!document.querySelector('#advancedTable')&&!document.querySelector('#pendingdepartures')?.dataset.running,null,{timeout:120000});assert.deepEqual((await p.evaluate(()=>recoveryQA.departures)).root_actions,f.dep.root_actions);
     await p.locator('#compareLines').click();await p.locator('#lineResult table').waitFor({timeout:120000});await p.locator('#calcVacancy').click();await p.locator('#vacancyResult table').waitFor({timeout:120000});assert((await p.evaluate(()=>recoveryQA.line)).exact);assert((await p.evaluate(()=>recoveryQA.vac)).exact);assert.equal((await p.evaluate(()=>recoveryQA.vac)).fraction,'1/2');
    }
   }else if(f.kind==='vanish'){assert.equal(pre.line,false);assert.equal(pre.vac,false);assert.equal(post.line,false);assert.equal(post.vac,false);assert.equal(post.selected,null);assert.deepEqual(post.goals,[]);assert.equal(post.dep,label==='base');
   }else{
    assert.deepEqual(pre.columns,['0','4','6']);assert.deepEqual(post.columns,label==='candidate'?['0','4','5','6']:['0','4','6']);assert.equal(post.knownW,pre.knownW);assert.equal(post.lineA,pre.lineA);assert.equal(post.selected,'4');assert.equal(post.calls,pre.calls);
    if(label==='candidate'){
     assert.deepEqual(post.rows.map(r=>[r[0],r[1],r[2],r[4]]),pre.rows);assert.equal(await p.locator('#calcdepartures').count(),0);
     await p.locator('[data-select-goal="5"]').click();assert.equal(await p.locator('#advancedTable th[data-advanced-target="5"].active-column').count(),1);assert.equal(await p.locator('#advancedTable td[data-advanced-target="5"].best-match').count(),5);
    }
   }
   console.log(JSON.stringify({label,n:f.n,s:f.s,pre:{columns:pre.columns,line:pre.line,vac:pre.vac},post:{columns:post.columns,line:post.line,vac:post.vac,selection:post.selected,overflow:post.overflow}}));await p.close();
 }
 if(!process.env.RUN_KIND){
 // A late reply must not apply to a different generation.
 const f=fixtures[0],p=await b.newPage({viewport:{width:375,height:800}});await p.goto(base+'candidate/');await hook(p,f);await set(p,f);await p.locator('#n').fill('A');await p.locator('#s').fill('R');await p.waitForFunction(()=>centralWork.hidden&&!!document.querySelector('#pendingmax')&&document.querySelector('#n').value==='A'&&document.querySelector('#s').value==='R',null,{timeout:120000});const before=await measure(p);await p.evaluate(()=>recoveryQA.release());await p.waitForTimeout(300);const after=await measure(p);assert.deepEqual(after,before);await p.close();console.log('PASS stale recovery');}
 console.log('PASS browser A/B');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)});
