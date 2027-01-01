'use strict';
const {chromium}=require('playwright'),assert=require('node:assert/strict');
const URL=process.env.AUDIT_BASE||'http://127.0.0.1:18920/';
const wait=(p,h)=>p.waitForFunction(h=>guideState&&JSON.stringify(guideState.confirmed)===JSON.stringify(h)&&guideState.last&&!document.querySelector('.guide-state')?.textContent.includes('Calcul de la suite'),h,{timeout:30000});
const norm=j=>({...j,best_fraction:j.best_fraction??null,choices:j.choices.map(c=>[c.seat,c.card,c.quality||null,c.fraction||null]).sort()});
const cases=process.env.MEAN_ROOT_ONLY==='1'?[['A','R',375,false],['R','A',320,false]]:[['ARV','4',320,false],['4','ARV',375,false],['R9','A107654',1366,false],['A107654','R9',375,false],['ADV10987','-',320,false],['ARD10xxx','-',1366,false],['A98xx','R54',375,true]];
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
 const versions=new Map();
 for(const label of ['base','candidate']){
  const p=await b.newPage({viewport:{width:375,height:800}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
  await p.goto(URL+label+'/');
  await p.evaluate(()=>{window.hybridDisabled=true;window.guideCalls=[];const old=window.apiFetch;window.apiFetch=async(path,opt)=>{if(path.startsWith('/api/playguide')&&new URL(path,location.href).searchParams.get('target')==='0'){guideCalls.push(path);await new Promise(r=>setTimeout(r,180));}return old(path,opt);};});
  const rows=[];
  for(const [n,s,width,hybrid] of cases){
   await p.setViewportSize({width,height:800});
   await p.evaluate(hybrid=>{window.hybridDisabled=!hybrid;guideCalls.length=0;},hybrid);
   await p.locator('#n').fill(n);await p.locator('#s').fill(s);
   await p.waitForFunction(()=>!!document.querySelector('#pendingmax')&&!document.querySelector('#central-work [role="progressbar"]'),null,{timeout:120000});
   if(width===1366&&!hybrid&&n==='R9'){await p.evaluate(()=>go(true));await p.waitForFunction(()=>!!document.querySelector('#pendingmax')&&!document.querySelector('#central-work [role="progressbar"]'),null,{timeout:120000});}
   await p.locator('#out > details > summary').click();
   if(await p.locator('#calcmax').count()){await p.locator('#calcmax').click();await p.locator('#pendingmax .guide').waitFor({timeout:120000});}
   await p.locator('#pendingmax .guide').click();await wait(p,[]);assert.equal(await p.evaluate(()=>guideState.target),0);
   let h=[],states=[norm(await p.evaluate(()=>guideState.last))],root=await p.evaluate(()=>!!guideState.rootResult),callsAtStart=await p.evaluate(()=>guideCalls.length);
   for(let i=0;i<8;i++){
    const j=await p.evaluate(()=>guideState.last);if(j.finished)break;
    const sorted=j.choices.slice().sort((a,b)=>a.seat-b.seat||a.card.localeCompare(b.card));
    const c=j.phase==='declarer'?sorted.find(c=>c.quality==='optimal')||sorted[0]:sorted.find(c=>c.card!=='chicane')||sorted[0];
    h.push([c.seat,c.card]);await p.locator(`.observed-card[data-seat="${c.seat}"][data-card="${c.card}"]`).click();await wait(p,h);
    states.push(norm(await p.evaluate(()=>guideState.last)));
   }
   const calls=await p.evaluate(()=>guideCalls.length);
   await p.locator('#undoGuide').click();h.pop();await wait(p,h);assert.deepEqual(norm(await p.evaluate(()=>guideState.last)),states.at(-2));
   await p.locator('#closeGuide').click();await p.locator('#pendingmax .guide').click();await wait(p,h);
   assert.deepEqual(norm(await p.evaluate(()=>guideState.last)),states.at(-2));await p.locator('#resetGuide').click();await wait(p,[]);assert.deepEqual(norm(await p.evaluate(()=>guideState.last)),states[0]);
   assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>document.documentElement.clientWidth+1),false);assert.deepEqual(errors,[]);
   rows.push({states,calls,root,callsAtStart});console.log(JSON.stringify({label,n,s,width,hybrid,calls,callsAtStart,root,states:states.length}));await p.locator('#closeGuide').click();
  }
  versions.set(label,rows);await p.close();
 }
 for(let i=0;i<cases.length;i++){const a=versions.get('base')[i],c=versions.get('candidate')[i];assert.deepEqual(a.states,c.states,cases[i].slice(0,2).join('/'));assert(c.calls<a.calls);if(process.env.MEAN_ROOT_ONLY==='1'){assert.equal(c.root,true);assert.equal(c.callsAtStart,0);}}
 await b.close();console.log('PASS real mean guide A/B');
})().catch(err=>{console.error(err);process.exit(1);});
