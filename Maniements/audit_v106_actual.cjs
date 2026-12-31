const {chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const cases=[['AR8743','D5',5,375,true],['D5','AR8743',5,1280,true],['R9','A107654',5,320,false],['D10964x','5',2,375,false],['5','D10964x',2,1280,false],['R9','AXxxxx',4,375,false]];
for(const [a,s0,t,width,third] of cases){
 const results=[];
 for(const site of ['baseline-site','candidate-site']){
  const p=await b.newPage({viewport:{width,height:800}}),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:18883/'+site+'/Maniements/');
  await p.locator('#n').fill(a);await p.locator('#s').fill(s0);
  const choice=p.locator('[data-select-goal="'+t+'"]:not([disabled])'),goal=p.locator('#detailgoal'+t);
  await choice.waitFor({timeout:60000});await choice.click();await goal.locator('.objective-advice p').first().waitFor({state:'attached',timeout:60000});
  const summary=await p.evaluate(t=>({text:document.querySelector('#detailgoal'+t).innerText,score:[...document.querySelectorAll('.goal-choice')].map(e=>[e.dataset.selectGoal,e.innerText]),input:[n.value,s.value],width:[document.documentElement.clientWidth,document.documentElement.scrollWidth],conditionalNested:[...document.querySelectorAll('#detailgoal'+t+' .safety-card')].find(x=>x.querySelector('h4')?.textContent==='Garantie conditionnelle')?.closest('details.alternate-optimal')!==undefined&&!![...document.querySelectorAll('#detailgoal'+t+' .safety-card')].find(x=>x.querySelector('h4')?.textContent==='Garantie conditionnelle')?.closest('details.alternate-optimal')}),t);
  assert.deepEqual(summary.input,[a,s0]);assert(summary.width[1]<=summary.width[0]);
  const btn=goal.locator('.guide:not(.safety-guide)').first();
  if(!await btn.isVisible()){let detail=btn.locator('xpath=ancestor::details[1]/summary');if(await detail.count())await detail.click();}await btn.click();
  const settled=()=>p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:60000});
  await settled();let trail=[];
  for(let i=0;i<12;i++){
   let c=p.locator('#guidebox .observed-card:not(:disabled)').first();if(!await c.count())break;
   if(third&&i<4)c=p.locator('#guidebox .observed-card[data-card="'+['A','chicane','5','V'][i]+'"]');
   await c.click();await settled();trail.push(await p.evaluate(()=>guideState.last));
  }
  if(third){assert.equal(trail[3].objective_status,'impossible');assert.equal(trail[3].best_fraction,'0');}
  assert.deepEqual(errors,[]);await p.locator('#closeGuide').click();results.push({summary,trail});await p.close();
 }
 assert.deepEqual(results[0].summary.score,results[1].summary.score);assert.deepEqual(results[0].trail,results[1].trail);
 if(third){assert(!results[0].summary.text.includes('hors d’atteinte'));assert(results[1].summary.text.includes('hors d’atteinte'));assert(results[1].summary.text.includes('Au troisième tour, tirer le Roi.'));}
 if(a.includes('D10964x')||s0.includes('D10964x')){assert.equal(results[0].summary.conditionalNested,true);assert.equal(results[1].summary.conditionalNested,false);}
 console.log(JSON.stringify({a,s:s0,t,width,old:results[0].summary.text.slice(0,320),now:results[1].summary.text.slice(0,320),identicalGuideStates:results[0].trail.length}));
}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
