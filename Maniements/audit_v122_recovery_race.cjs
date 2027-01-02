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
    if(a==='departures'){recoveryQA.departures=j;recoveryQA.calls++;await new Promise(resolve=>{recoveryQA.releaseDepartures=resolve;recoveryQA.departuresGated=true;});}if(a==='linecompare')recoveryQA.line=j;if(a==='vacancies')recoveryQA.vac=j;
    return {ok:r.ok,status:r.status,json:async()=>j};
   }
   return r;
  };
 },f)
}
async function set(p,f){await p.locator('#n').fill(f.n);await p.locator('#s').fill(f.s);await p.waitForFunction(()=>window.recoveryQA?.gated,null,{timeout:120000})}
async function measure(p){return p.evaluate(()=>({goals:[...document.querySelectorAll('.goal-choice')].map(e=>[e.dataset.selectGoal,e.disabled,e.querySelector('.num').innerText]),selected:document.querySelector('.goal-choice[aria-pressed=true]')?.dataset.selectGoal??null,line:!!document.querySelector('#linecompare'),vac:!!document.querySelector('#vacancybox'),dep:!!document.querySelector('#pendingdepartures'),columns:[...document.querySelectorAll('#advancedTable th[data-advanced-target]')].map(e=>e.dataset.advancedTarget),open:document.querySelector('#out>details')?.open,overflow:document.documentElement.scrollWidth>document.documentElement.clientWidth+1,rows:[...document.querySelectorAll('#advancedTable tr')].slice(1).map(r=>[...r.cells].map(c=>c.textContent)),knownW:document.querySelector('#knownW')?.value??null,lineA:document.querySelector('#lineA')?.value??null,calls:recoveryQA.calls}))}
function proof(j){return j.curve.map(r=>[r.target,r.fraction??null]);}

(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});try{
 const f=fixtures[2],p=await b.newPage({viewport:{width:375,height:800}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));await p.goto(base+'candidate/');await hook(p,f);await set(p,f);await p.locator('#out>details>summary').click();await p.locator('#calcdepartures').click();await p.waitForFunction(()=>recoveryQA.departuresGated,null,{timeout:120000});
 assert.equal(await p.locator('#pendingdepartures').getAttribute('data-running'),'true');assert.equal(await p.locator('#pendingdepartures .work-cancel').count(),1);
 await p.evaluate(()=>recoveryQA.release());await p.waitForFunction(()=>centralWork.hidden,null,{timeout:120000});assert.equal(await p.locator('#pendingdepartures').getAttribute('data-running'),'true');assert.equal(await p.locator('#pendingdepartures .work-cancel').count(),1);
 await p.evaluate(()=>recoveryQA.releaseDepartures());await p.waitForFunction(()=>!document.querySelector('#pendingdepartures')?.dataset.running&&!!document.querySelector('#advancedTable'),null,{timeout:120000});assert.deepEqual((await measure(p)).columns,['0','4','5','6']);assert.equal(await p.locator('#calcdepartures').count(),0);assert.equal(await p.evaluate(()=>recoveryQA.calls),1);assert.deepEqual((await p.evaluate(()=>recoveryQA.departures)).root_actions,f.dep.root_actions);assert.deepEqual(errors,[]);await p.close();console.log('PASS reprise pendant réponse réelle des départs retenue : pas de recalcul');
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
