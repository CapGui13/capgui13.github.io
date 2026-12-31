const {chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
for(const [n,s,t] of [['V8','A932',2],['A932','V8',2],['DV8543','7',3],['AVT753'.replace('T','10'),'4',4],['KQT42'.replace('K','R').replace('Q','D').replace('T','10'),'3',2],['R9','AXxxxx',4],['ARD1032','4',6],['V8','A92x',2]]){
 const results=[];for(const label of ['baseline','candidate']){
 let c=await b.newContext({viewport:{width:375,height:812}}),p=await c.newPage(),errors=[];p.on('pageerror',e=>errors.push(e.message));await p.goto('http://127.0.0.1:18854/'+label+'-site/Maniements/');
 await p.evaluate(()=>{window.renderTimes=[];const f=objectiveHTML;objectiveHTML=function(...args){let start=performance.now();try{return f.apply(this,args)}finally{renderTimes.push({ms:performance.now()-start,hands:[args[0].north,args[0].south],preview:!!args[3],partial:!!args[1],refresh:args[4]!==undefined})}}});
 const settle=()=>p.waitForFunction(()=>centralWork.hidden&&!out.inert&&!out.querySelector('[data-hybrid-preview]')&&!!out.querySelector('#objectives'),null,{timeout:60000});
 await p.locator('#n').fill(n);await p.locator('#s').fill(s);await p.waitForTimeout(600);await settle();
 let choice=p.locator('[data-select-goal="'+t+'"]');if(await choice.isVisible())await choice.click();
 let snapshot=()=>p.evaluate(()=>({curves:[...document.querySelectorAll('.goal-choice')].map(e=>[e.dataset.selectGoal,e.querySelector('.num')?.textContent]),notes:document.querySelector('.objective-goal.selected')?.innerText}));
 let first=await snapshot();await p.locator('#n').fill('R');await p.locator('#s').fill('Axx');await p.waitForTimeout(600);await settle();
 await p.locator('#n').fill(n);await p.locator('#s').fill(s);await p.waitForTimeout(600);await settle();choice=p.locator('[data-select-goal="'+t+'"]');if(await choice.isVisible())await choice.click();let last=await snapshot();
 assert.deepEqual(first.curves,last.curves);assert.deepEqual(errors,[]);
 let times=await p.evaluate(()=>renderTimes);results.push({label,first,last,times});await c.close();}
 assert.deepEqual(results[0].first.curves,results[1].first.curves);for(const r of results)assert.deepEqual(r.first,r.last);let intended=!(n==='R9'||n==='ARD1032');assert.equal(results[0].first.notes!==results[1].first.notes,intended);if(intended)assert(results[1].first.notes.includes('Échec uniquement si'));console.log(JSON.stringify({n,s,t,results}));
}await b.close()})().catch(e=>{console.error(e);process.exit(1)});
