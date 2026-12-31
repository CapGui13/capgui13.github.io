const {chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const cases=[['RDV1082','3',4,375],['3','RDV1082',4,1280],['ARD1032','4',5,1280],['ARV','4',3,320],['RDV108x','x',4,375],['R9','AXxxxx',4,375]];
for(const [a,s0,t,width] of cases){
 const results=[];
 for(const site of ['baseline-site','candidate-site']){
  const p=await b.newPage({viewport:{width,height:800}}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:18877/'+site+'/Maniements/');
  await p.locator('#n').fill(a);await p.locator('#s').fill(s0);
  const choice=p.locator('[data-select-goal="'+t+'"]:not([disabled])'),goal=p.locator('#detailgoal'+t);
  await choice.waitFor({timeout:60000});await choice.click();await goal.locator('.objective-advice p').first().waitFor({state:'attached',timeout:60000});
  const summary=await p.evaluate(t=>({text:document.querySelector('#detailgoal'+t).innerText,score:[...document.querySelectorAll('.goal-choice')].map(e=>[e.dataset.selectGoal,e.innerText]),input:[n.value,s.value],width:[document.documentElement.clientWidth,document.documentElement.scrollWidth]}),t);
  assert.deepEqual(summary.input,[a,s0]);assert(summary.width[1]<=summary.width[0]);
  const btn=goal.locator('.guide:not(.safety-guide)').first();
  if(!await btn.isVisible()){let detail=btn.locator('xpath=ancestor::details[1]/summary');if(await detail.count())await detail.click();}await btn.click();
  const settled=()=>p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:60000});
  await settled();let trail=[];
  for(let i=0;i<12;i++){
   let c=p.locator('#guidebox .observed-card:not(:disabled)').first();if(!await c.count())break;
   // Prefer exact certified first-trick witness when exercising known case.
   if(i===0&&[a,s0].includes('RDV1082'))c=p.locator('#guidebox .observed-card[data-card="3"]');
   if(i===1&&[a,s0].includes('RDV1082'))c=p.locator('#guidebox .observed-card[data-card="9"]');
   if(i===2&&[a,s0].includes('RDV1082'))c=p.locator('#guidebox .observed-card[data-card="R"]');
   await c.click();await settled();trail.push(await p.evaluate(()=>guideState.last));
  }
  assert.deepEqual(errors,[]);await p.locator('#closeGuide').click();results.push({summary,trail});await p.close();
 }
 assert.deepEqual(results[0].summary.score,results[1].summary.score);assert.deepEqual(results[0].trail,results[1].trail);
 if(a==='RDV1082'||s0==='RDV1082'){assert(results[0].summary.text.includes('prendre si possible selon le parcours guidé'));assert(results[1].summary.text.includes('fourchette R-8'));assert(!results[1].summary.text.includes('prendre si possible selon le parcours guidé'));}
 console.log(JSON.stringify({a,s:s0,t,width,old:results[0].summary.text.slice(0,350),now:results[1].summary.text.slice(0,350),identicalGuideStates:results[0].trail.length}));
}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
