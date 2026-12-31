const {chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const p=await b.newPage({viewport:{width:1280,height:800}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
await p.goto('http://127.0.0.1:18872/candidate-site/Maniements/');
await p.evaluate(()=>{let base=window.apiFetch;window.calls=[];window.hold=false;window.releaseHeld=null;window.apiFetch=async(...args)=>{if(!args[0].includes('/playguide?'))return base(...args);let delay=hold;hold=false;calls.push(args[0]);const data=await base(...args);if(delay)await new Promise(r=>releaseHeld=r);return data;};});
async function combo(a,s,t){await p.locator('#n').fill(a);await p.locator('#s').fill(s);await p.locator('[data-select-goal="'+t+'"]:not([disabled])').waitFor({timeout:60000});return choose(t);}
async function choose(t){await p.locator('[data-select-goal="'+t+'"]').click();const btn=p.locator('#detailgoal'+t+' .guide:not(.safety-guide):visible').first();await btn.waitFor({timeout:60000});return btn;}
const settled=()=>p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:60000});
const state=()=>p.evaluate(()=>JSON.stringify(guideState.last));
const close=()=>p.locator('#closeGuide').click(),play=()=>p.locator('#guidebox .observed-card:not(:disabled)').first().click();
let btn=await combo('R9','AXxxxx',4);await btn.click();await settled();await play();await settled();const one=await state();await play();await settled();const two=await state();await close();
const next=await choose(6);await next.click();await settled();assert.equal(await p.evaluate(()=>guideState.observed.length),0);assert.equal(await p.evaluate(()=>guideState.target),6);await play();await settled();await close();
btn=await choose(4);await btn.click();await settled();assert.equal(await state(),two);await p.evaluate(()=>calls=[]);await p.locator('#undoGuide').click();await settled();assert.equal(await state(),one);assert.equal(await p.evaluate(()=>calls.length),0);await close();
// Switching concrete holdings must never retrieve a cached state from the other hand.
const other=await combo('AV975','84',4);await other.click();await settled();assert.equal(await p.evaluate(()=>guideState.observed.length),0);assert.equal(await p.evaluate(()=>guideState.n),'AV975');await close();
btn=await combo('R9','AXxxxx',4);await btn.click();await settled();assert.equal(await state(),one);await p.locator('#undoGuide').click();await settled();await p.locator('#guidebox .observed-card:not(:disabled)').last().click();await settled();await p.evaluate(()=>{calls=[];hold=true;});await p.locator("#guidebox .observed-card:not(:disabled)").first().click();await p.waitForFunction(()=>!!releaseHeld,null,{timeout:60000});await close();
await p.evaluate(()=>{releaseHeld();releaseHeld=null;});await p.waitForFunction(()=>guidePending.size===0);const count=await p.evaluate(()=>calls.length);await btn.click();await settled();assert.equal(await p.evaluate(()=>calls.length),count);assert.equal(await p.evaluate(()=>guideState.observed.length),2);await close();assert.deepEqual(errors,[]);
console.log(JSON.stringify({goalIsolation:true,handIsolation:true,returnAfterDifferentHand:true,closedRequestResumedWithoutAnotherSolve:true,requests:count}));await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
