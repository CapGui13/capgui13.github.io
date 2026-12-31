const {chromium}=require('playwright'),assert=require('assert/strict');
const url=process.env.URL||'http://127.0.0.1:18863',caseList=[['R9','AXxxxx',4,1366,false],['AV975','84',4,375,false],['ARD1032','4',6,320,false],['D9','V87532',4,1280,true]];
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
let rows=[];
for(const [a,s,t,w,safety] of caseList){
 let all={a,s,t,w,safety};console.error('case',all);
 for(const site of ['baseline','candidate']){
 const p=await browser.newPage({viewport:{width:w,height:820}});let errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(url+'/'+site+'-site/Maniements/');
 await p.locator('#n').fill(a);await p.locator('#s').fill(s);
 const goal=p.locator('[data-select-goal="'+t+'"]:not([disabled])');await goal.waitFor({timeout:60000});await goal.click();
 const btn=p.locator('#detailgoal'+t+(safety?' .safety-guide':' .guide:not(.safety-guide)')).first();
 await btn.waitFor({timeout:25000});console.error(site,'button visible');
 await p.evaluate(()=>{window.calls=[];window.hold=false;window.releaseHeld=null;const api=window.apiFetch;window.apiFetch=async(...args)=>{if(!args[0].includes('/playguide?'))return api(...args);const delay=window.hold;window.hold=false;calls.push(args[0]);const result=await api(...args);if(delay)await new Promise(r=>window.releaseHeld=r);return result;};});
 const settled=()=>p.waitForFunction(()=>guideState&&guideState.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:60000});
 const state=()=>p.evaluate(()=>JSON.stringify(guideState.last));
 const equal=(now,old)=>{const a=JSON.parse(now),b=JSON.parse(old);if(b.best_fraction===undefined){delete a.best_fraction;}assert.deepEqual(a,b);};
 const select=()=>p.locator('#guidebox .observed-card:not(:disabled)').first().click();
 await btn.click();await settled();console.error(site,'initial');const states=[await state()];
 for(let i=0;i<5;i++){if(await p.locator('#guidebox .observed-card:not(:disabled)').count()===0)break;await select();await settled();states.push(await state());console.error(site,'move',i);}
 assert(states.length>=5);let last=states.at(-1);
 await p.locator('#closeGuide').click();await btn.click();await settled();assert.equal(await state(),last);
 await p.evaluate(()=>calls=[]);const times=[];
 for(let i=states.length-2;i>=0;i--){const started=Date.now();await p.locator('#undoGuide').click();await settled();times.push(Date.now()-started);equal(await state(),states[i]);}
 console.error(site,'undo done');const undoCalls=await p.evaluate(()=>calls.length);
 // Reset completed previous observations; choose a different legal first card
 // that was not evaluated before, then close while its real reply is held.
 const choices=p.locator('#guidebox .observed-card:not(:disabled)');
 assert(await choices.count()>1);
 await p.evaluate(()=>{calls=[];hold=true;});
 // Direct action from the live card, without artificial delay before compute.
 await choices.last().click();
 console.error(site,'race selected');await p.waitForFunction(()=>!!releaseHeld,null,{timeout:60000});
 await p.locator('#closeGuide').click();await btn.click();
 // render in-progress same history; baseline issues a duplicate request
 await p.waitForTimeout(100);
 const raceCalls=await p.evaluate(()=>calls.length);
 await p.evaluate(()=>{releaseHeld();releaseHeld=null;});
 await settled();const final=await state();
 await p.locator('#closeGuide').click();
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);assert.deepEqual(errors,[]);
 all[site]={states,final,undoCalls,raceCalls,times};await p.close();
 }
 for(let i=0;i<all.baseline.states.length;i++){const a=JSON.parse(all.candidate.states[i]),b=JSON.parse(all.baseline.states[i]);if(a.best_fraction===undefined||b.best_fraction===undefined){delete a.best_fraction;delete b.best_fraction;}assert.deepEqual(a,b);}
 const aFinal=JSON.parse(all.candidate.final),bFinal=JSON.parse(all.baseline.final);if(aFinal.best_fraction===undefined||bFinal.best_fraction===undefined){delete aFinal.best_fraction;delete bFinal.best_fraction;}assert.deepEqual(aFinal,bFinal);
 assert(all.candidate.undoCalls<=all.baseline.undoCalls);assert(all.candidate.undoCalls<=all.candidate.states.slice(0,-1).filter(x=>JSON.parse(x).best_fraction===undefined).length);
 assert.equal(all.candidate.raceCalls,1);
 assert.equal(all.baseline.raceCalls,2);
 rows.push(all);
 console.log(JSON.stringify({a,s,t,w,safety,baseline:{undo:all.baseline.undoCalls,race:all.baseline.raceCalls,times:all.baseline.times},candidate:{undo:all.candidate.undoCalls,race:all.candidate.raceCalls,times:all.candidate.times}}));
}
await browser.close();require('fs').writeFileSync('guide-compare.json',JSON.stringify(rows));})().catch(e=>{console.error(e);process.exit(1)});
