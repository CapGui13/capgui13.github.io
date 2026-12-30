const {chromium}=require('playwright'),assert=require('assert/strict');
const cases=[['3','D962',1],['D962','3',1],['A','V872',2],['V872','A',2],['D632','4',1],['8','D7654',2],['ADX82','3',4],['D4','987532',4],['R9','AXxxxx',4],['ARDV8','-',5]];
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const pages=await Promise.all([b.newPage({viewport:{width:1366,height:768}}),b.newPage({viewport:{width:1366,height:768}})]);
const errors=[];for(let i=0;i<2;i++){pages[i].on('pageerror',e=>errors.push(e.message));await pages[i].goto([process.env.BASELINE_URL,process.env.CANDIDATE_URL][i]);}
async function obs(page,n,s,t){
 await page.locator('#n').fill(n);await page.locator('#s').fill(s);await page.waitForTimeout(550);
 await page.waitForFunction(()=>centralWork.hidden&&!out.inert&&!out.classList.contains('pending-input')&&!!out.querySelector('#objectives'),null,{timeout:45000});
 const g=page.locator(`[data-select-goal="${t}"]:not([disabled])`),d=page.locator('#detailgoal'+t);
 await g.waitFor({state:'attached',timeout:45000});await d.locator('.objective-advice p').first().waitFor({state:'attached',timeout:45000});
 await g.click();await d.waitFor({timeout:15000});
 // Wait for the optional, exact pedagogical safety metadata if scheduled.
 if(await d.locator('.preferred-safety').count()){
  await page.waitForFunction(()=>!rootMetadataContext||rootMetadataContext.attempted&&!rootMetadataJob||!safetyMetadataRequests(rootMetadataContext.j).length,null,{timeout:35000}).catch(()=>{});
 }
 await page.waitForFunction(t=>centralWork.hidden&&!out.inert&&!!document.querySelector('#detailgoal'+t+' .objective-advice p'),t,{timeout:45000});
 await g.click();return page.evaluate(t=>{const box=document.querySelector('#detailgoal'+t);return {pcts:[...document.querySelectorAll('.goal-choice .num')].map(e=>e.textContent),conditions:[...box.querySelectorAll('.condition-reason,.conditions-details>summary')].map(e=>e.textContent),advice:[...box.querySelectorAll('.objective-advice,.preferred-safety')].map(e=>e.textContent),safety:[...box.querySelectorAll('.safety-card h4')].map(e=>e.textContent),buttons:[...box.querySelectorAll('.guide')].map(e=>[e.textContent,e.dataset.target,e.dataset.safety])}},t);
}
let nchanged=0;
for(const [n,s,t] of cases){
 try{const [old,now]=await Promise.all(pages.map(p=>obs(p,n,s,t)));assert(old.advice.length&&now.advice.length,'Missing advice');assert.deepEqual(old.pcts,now.pcts);assert.deepEqual(old.advice,now.advice);assert.deepEqual(old.safety,now.safety);assert.deepEqual(old.buttons,now.buttons);if(JSON.stringify(old.conditions)!==JSON.stringify(now.conditions))nchanged++;console.log(JSON.stringify({n,s,t,changed:JSON.stringify(old.conditions)!==JSON.stringify(now.conditions),old:old.conditions,now:now.conditions}));}
 catch(e){console.error(JSON.stringify({n,s,t,error:e.message.slice(0,350)}));throw e;}
}
console.log(JSON.stringify({nchanged,errors}));assert(nchanged>=5);assert.deepEqual(errors,[]);await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
