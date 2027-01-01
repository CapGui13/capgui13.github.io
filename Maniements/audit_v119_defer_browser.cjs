'use strict';
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const URL=process.env.AUDIT_BASE||'http://127.0.0.1:19012/';
const cases=process.env.AUDIT_REVERSE==='1'?[['4','ARV',320]]:[['ARV','4',1366]];
const normalize=j=>({history:j.history,won:j.won,best:j.best_fraction??null,phase:j.phase,status:j.objective_status,possible:j.possible,choices:j.choices.map(c=>[c.seat,c.card,c.quality||null,c.fraction||null]).sort()});
async function wait(p,h){await p.waitForFunction(h=>guideState?.last?.interactive&&JSON.stringify(guideState.confirmed)===JSON.stringify(h)&&!document.querySelector('.guide-state')?.textContent.includes('Calcul de la suite'),h,{timeout:100000})}
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});const rows=[];
try{for(const label of ['base','candidate'])for(const [n,s,width] of cases){
 const p=await b.newPage({viewport:{width,height:800}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));await p.goto(URL+label+'/');
 await p.evaluate(()=>{window.hybridDisabled=true;window.events=[];const old=window.apiFetch;
  window.apiFetch=async(path,opt={})=>{const a=new URL(path,location.href).pathname.split('/').pop();
   if(['joint','playguide','departures'].includes(a)){events.push({event:'start',a,when:performance.now()});if(opt.signal)opt.signal.addEventListener('abort',()=>events.push({event:'abort',a}),{once:true});
    const r=await old(path,opt);events.push({event:'return',a,status:r.status});if(a==='joint')await new Promise(resolve=>window.releaseMean=resolve);return r;}
   return old(path,opt);};
 });
 await p.locator('#n').fill(n);await p.locator('#s').fill(s);
 await p.waitForFunction(()=>!!out.querySelector('#calcmax')&&!out.inert&&centralWork.hidden,null,{timeout:100000});
 assert.equal(await p.locator('#advancedTable').count(),0);
 await p.locator('#out > details > summary').click();await p.locator('#calcmax').click();
 await p.waitForFunction(()=>!!window.releaseMean,null,{timeout:100000});
 await p.locator('.objective-goal.selected .guide:visible').first().click();await wait(p,[]);
 const root=normalize(await p.evaluate(()=>guideState.last));await p.evaluate(()=>releaseMean());
 await p.waitForFunction(()=>!!document.querySelector('#pendingmax .guide'),null,{timeout:15000});
 const mean=await p.locator('#pendingmax').innerText();
 // The only artificial timing is the delivery of the fully computed mean:
 // the native calculation and guide states are genuine.
 if(label==='base'){
  await p.waitForFunction(()=>events.some(e=>e.a==='departures'&&e.event==='start'),null,{timeout:10000});
  assert.equal(await p.evaluate(()=>!!guideState),true);
  // Stop the unwanted job; avoid using extra test time for a known failure.
  await p.evaluate(()=>stopDepartureWork());
 }else{
  assert.equal(await p.evaluate(()=>events.filter(e=>e.a==='departures'&&e.event==='start').length),0);
 }
 const history=[];let j=await p.evaluate(()=>guideState.last);
 let c=j.choices.find(c=>c.quality==='optimal');history.push([c.seat,c.card]);await p.locator(`.observed-card[data-seat="${c.seat}"][data-card="${c.card}"]`).click();await wait(p,history);const defender=normalize(await p.evaluate(()=>guideState.last));
 j=await p.evaluate(()=>guideState.last);c=j.choices.find(c=>c.card!=='chicane')||j.choices[0];history.push([c.seat,c.card]);await p.locator(`.observed-card[data-seat="${c.seat}"][data-card="${c.card}"]`).click();await wait(p,history);const next=normalize(await p.evaluate(()=>guideState.last));
 if(label==='candidate')assert.equal(await p.evaluate(()=>events.filter(e=>e.a==='departures'&&e.event==='start').length),0);
 await p.locator('#undoGuide').click();await wait(p,history.slice(0,1));assert.deepEqual(normalize(await p.evaluate(()=>guideState.last)),defender);
 await p.locator('#closeGuide').click();
 if(label==='candidate'){await p.waitForFunction(()=>events.some(e=>e.a==='departures'&&e.event==='start'),null,{timeout:10000});assert.equal(await p.evaluate(()=>events.filter(e=>e.a==='departures'&&e.event==='start').length),1);assert.equal(await p.evaluate(()=>!!guideState),false);}
 console.log(JSON.stringify({label,n,s,width,events:await p.evaluate(()=>events),root:root.best,after:next.best,errors}));
 rows.push({root,defender,next,mean});assert.deepEqual(errors,[]);await p.close();
 }assert.deepEqual(rows[0],rows[1]);console.log('PASS actual deferred departures with exact mean and guide states');}finally{await b.close()}
})().catch(err=>{console.error(err);process.exit(1)});
