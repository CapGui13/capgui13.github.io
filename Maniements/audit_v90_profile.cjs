const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const page=await b.newPage({viewport:{width:1366,height:768}});page.on('pageerror',e=>console.log('ERR',e.message));
await page.goto(process.env.MANIEMENTS_URL || 'http://127.0.0.1:18800/Maniements/');
await page.evaluate(()=>{window.trace=[];for(const name of ['backgroundRootMetadata','backgroundScan','fastRankScan']){const f=window[name];window[name]=async(...args)=>{const t=performance.now();try{return await f(...args)}finally{trace.push([name,t,performance.now()-t])}}}});
for(const [n,s] of [['RV832','X7'],['D7654','8'],['V92','7654'],['D962','3'],['D4','987532'],['D9','A76532'],['R9','AXxxxx'],['AR9x','Xxx'],['D4','98753x'],['V97','R2'],['V9xx','Rxx']]){
try{const start=Date.now();await page.locator('#n').fill(n);await page.locator('#s').fill(s);
await page.waitForTimeout(600);await page.waitForFunction(()=>centralWork.hidden&&!out.inert&&!out.querySelector('[data-hybrid-preview]')&&!!out.querySelector('#objectives'),null,{timeout:60000});
const full=Date.now()-start;await page.waitForFunction(()=>!backgroundComparison&&!backgroundTimer&&(!rootMetadataContext||rootMetadataContext.attempted&&!rootMetadataJob),null,{timeout:20000}).catch(()=>{});
console.log(JSON.stringify({n,s,full,total:Date.now()-start,...await page.evaluate(()=>({metrics:hybridMetrics.at(-1),trace:trace.splice(0),remaining:rootMetadataContext?safetyMetadataRequests(rootMetadataContext.j).length:null,relevant:[...document.querySelectorAll('.goal-choice')].map(e=>e.textContent),text:document.querySelector('.objective-goal.selected')?.textContent?.slice(0,480)}))}));}
catch(e){console.log('FAIL',n,s,e.message.slice(0,250));}}
await b.close()})().catch(e=>{console.error(e);process.exit(1)});
