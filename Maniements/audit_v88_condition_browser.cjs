const {chromium}=require('playwright'),assert=require('assert/strict');
const cases=[['73','RX9',1],['DV875','942',3],['ADXV9','542',5],['RX97653','82',5],['RX653','A872',5],['VX6','AD7532',6],['X6','RV98542',6],['82','RX97653',5],['A872','RX653',5],['RXxxxxx','8x',5],['R9','A107654',4]];
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const pages=await Promise.all([b.newPage({viewport:{width:1366,height:768}}),b.newPage({viewport:{width:1366,height:768}})]);
const errors=[];for(let i=0;i<2;i++){pages[i].on('pageerror',e=>errors.push(e.message));await pages[i].goto([process.env.BASELINE_URL,process.env.CANDIDATE_URL][i]);}
async function obs(page,n,s,t){
 await page.locator('#n').fill(n);await page.locator('#s').fill(s);
 const g=page.locator(`[data-select-goal="${t}"]:not([disabled])`),d=page.locator('#detailgoal'+t);
 await g.waitFor({state:'attached',timeout:45000});await d.locator('.objective-advice p').first().waitFor({state:'attached',timeout:45000});
 await g.click();await d.waitFor({timeout:10000});
 return page.evaluate(t=>{const box=document.querySelector('#detailgoal'+t);return {pcts:[...document.querySelectorAll('.goal-choice .num')].map(e=>e.textContent),conditions:[...box.querySelectorAll('.condition-reason,.conditions-details>summary')].map(e=>e.textContent),advice:[...box.querySelectorAll('.objective-advice')].map(e=>e.textContent),safety:[...box.querySelectorAll('.safety-card h4')].map(e=>e.textContent),buttons:[...box.querySelectorAll('.guide')].map(e=>[e.textContent,e.dataset.target,e.dataset.safety])}},t);
}
let nchanged=0;
for(const [n,s,t] of cases){
 try{const [old,now]=await Promise.all(pages.map(p=>obs(p,n,s,t)));assert.deepEqual(old.pcts,now.pcts);assert.deepEqual(old.advice,now.advice);assert.deepEqual(old.safety,now.safety);assert.deepEqual(old.buttons,now.buttons);if(JSON.stringify(old.conditions)!==JSON.stringify(now.conditions))nchanged++;console.log(JSON.stringify({n,s,t,old:old.conditions,now:now.conditions}));}
 catch(e){console.error(JSON.stringify({n,s,t,error:e.message.slice(0,250)}));throw e;}
}
console.log(JSON.stringify({nchanged,errors}));assert.equal(nchanged,9);await b.close();assert.deepEqual(errors,[]);
})().catch(e=>{console.error(e);process.exit(1)});
