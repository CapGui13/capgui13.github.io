const {chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
for(const site of ['baseline-site','candidate-site']){
 for(const width of [375,1280]){
  const p=await b.newPage({viewport:{width,height:800}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.goto('http://127.0.0.1:18874/'+site+'/Maniements/');
  await p.evaluate(()=>{let base=window.apiFetch;window.hold=false;window.releaseHeld=null;window.apiFetch=async(...args)=>{if(!args[0].includes('/playguide?'))return base(...args);let delay=hold;hold=false;const data=await base(...args);if(delay)await new Promise(r=>releaseHeld=r);return data;};});
  const settled=()=>p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:60000});
  await p.locator('#n').fill('D9');await p.locator('#s').fill('V87532');
  await p.locator('[data-select-goal="4"]:not([disabled])').waitFor({timeout:60000});await p.locator('[data-select-goal="4"]').click();
  await p.getByText('Détails avancés — moyenne et départs',{exact:true}).click();
  await p.locator('#knownW').fill('12');await p.locator('#knownE').fill('9');await p.locator('#calcVacancy').click();
  const btn=p.locator('#vacancyResult .guide');await btn.waitFor({timeout:60000});await btn.click();await settled();
  assert.deepEqual(await p.evaluate(()=>guideState.vacancies),[1,4]);
  const choose=(seat,rank)=>p.locator('#guidebox .observed-card[data-seat="'+seat+'"]'+(rank?'[data-card="'+rank+'"]':'')+':not(:disabled)').first();
  await choose(2).click();await settled();
  await p.evaluate(()=>{hold=true});
  await choose(3).click();
  await p.waitForFunction(()=>!!releaseHeld,null,{timeout:60000});
  const snapshot=()=>p.evaluate(()=>{let el=document.querySelector('#guidebox'); return {history:JSON.stringify(guideState.observed),remaining:[...el.querySelectorAll('[data-hand="3"] [data-rank]:not([data-rank="chicane"])')].map(e=>[e.dataset.rank,e.classList.contains('is-unavailable'),e.classList.contains('is-played'),e.getBoundingClientRect().x,e.getBoundingClientRect().y]),prob:el.querySelector('.guide-probability')?.innerText,choices:el.querySelectorAll('.observed-card:not(:disabled)').length,won:el.querySelector('.guide-counter').innerText}} );
  const pending=await snapshot();assert.equal(pending.choices,0);assert(pending.prob.includes('—'));const remaining=pending.remaining.filter(x=>!x[2]);assert.equal(remaining.length,4);
  await p.evaluate(()=>{releaseHeld();releaseHeld=null});await settled();const after=await snapshot();assert.equal(after.history,pending.history);assert(after.remaining.filter(x=>!x[2]).every(x=>x[1]));assert.equal(after.remaining.map(x=>x.slice(3).join(',')).join('|'),pending.remaining.map(x=>x.slice(3).join(',')).join('|'));
  if(site==='baseline-site')assert.equal(remaining.filter(x=>x[1]).length,0);else assert.equal(remaining.filter(x=>x[1]).length,4);
  await p.locator('#undoGuide').click();await settled();const undo=await snapshot();assert(undo.remaining.every(x=>!x[1]&&!x[2]));
  await p.locator('#closeGuide').click();await btn.click();await settled();assert.equal((await snapshot()).history,undo.history);
  assert.deepEqual(errors,[]);console.log({site,width,pendingGrey:remaining.filter(x=>x[1]).length,settledGrey:after.remaining.filter(x=>x[1]).length,undo:true,noShift:true,noStale:true});await p.close();
 }
}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
