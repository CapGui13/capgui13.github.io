const {chromium}=require('playwright'),assert=require('assert/strict'),path=require('path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM || path.resolve('qpjb2-v36-work/browser/chromium'),headless:true,args:['--no-sandbox']});
const p=await browser.newPage({viewport:{width:1366,height:768}});let errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto(process.env.MANIEMENTS_URL || 'http://127.0.0.1:18879/candidate-site/Maniements/');
await p.evaluate(()=>{const original=window.apiFetch;window.guideCalls=[];window.apiFetch=(url,options)=>{if(url.includes('/api/playguide?'))window.guideCalls.push(url);return original(url,options)}});
const settled=()=>p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:30000});
const snap=()=>p.evaluate(()=>({target:guideState.target,safety:guideState.safety,vacancies:guideState.vacancies,history:JSON.stringify(guideState.observed),payload:JSON.stringify(guideState.last),calls:window.guideCalls.length,memo:guideState.memo.size}));
async function combo(a,b,t){await p.locator('#n').fill(a);await p.locator('#s').fill(b);const goal=p.locator(`[data-select-goal="${t}"]:not([disabled])`);await goal.waitFor({timeout:30000});await goal.click()}
async function walk(btn,expect){
 await btn.click();await settled();const st=await snap();expect(st);let trail=[st],hits=0,immediate=0,undoExact=0;
 for(let i=0;i<8;i++){const c=p.locator('#guidebox .observed-card:not(:disabled)').first();if(!await c.count())break;const move=await c.evaluate(e=>[e.dataset.seat,e.dataset.card]);await c.click();await settled();trail.push({...await snap(),move})}
 await p.locator('#closeGuide').click();await btn.click();await settled();assert.equal((await snap()).payload,trail.at(-1).payload);
 for(let i=trail.length-2;i>=0;i--){const prev=await snap();const exact=await p.evaluate(x=>cacheableGuide(guideState,JSON.parse(x.payload),x.history),trail[i]);if(exact)undoExact++;const result=await p.evaluate(()=>{const t=performance.now();document.querySelector('#undoGuide').click();return {sync:JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed),ms:performance.now()-t}});await settled();let got=await snap();if(exact)assert.equal(got.calls,prev.calls);if(got.calls===prev.calls){assert.equal(got.payload,trail[i].payload);assert.equal(result.sync,true);hits++;if(result.ms<25)immediate++}trail[i]={...trail[i],...got}}
 for(let i=1;i<trail.length;i++){const [seat,rank]=trail[i].move;const prev=await snap();await p.locator(`#guidebox .observed-card[data-seat="${seat}"][data-card="${rank}"]:not(:disabled)`).click();await settled();const got=await snap();if(got.calls===prev.calls){assert.equal(got.payload,trail[i].payload);hits++}}
 console.log('mode',st.target,st.safety,st.vacancies,'hits',hits,'exact undo',undoExact,'instant undo under 25ms',immediate);assert(hits>=4);
 await p.locator('#closeGuide').click();
}
await combo('D9','V87532',4);const safety=p.locator('#detailgoal4 .safety-guide').first();await safety.waitFor({timeout:30000});
await walk(safety,s=>assert.equal(s.safety,true));
await p.getByText('Détails avancés — moyenne et départs',{exact:true}).click();
await p.locator('#knownW').fill('10');await p.locator('#knownE').fill('8');await p.locator('#calcVacancy').click();
const vacant=p.locator('#vacancyResult .guide');await vacant.waitFor({timeout:30000});await walk(vacant,s=>{assert.equal(s.safety,false);assert.deepEqual(s.vacancies,[3,5])});
const calc=p.locator('#calcmax');if(await calc.count())await calc.click();
const max=p.locator('#pendingmax .guide').first();await max.waitFor({timeout:65000});await walk(max,s=>assert.equal(s.target,0));
assert.deepEqual(errors,[]);await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
