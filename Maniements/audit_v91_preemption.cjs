const {chromium}=require('playwright'),assert=require('assert/strict');
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
let tested=0;
for(const viewport of [{width:1366,height:768},{width:375,height:667},{width:320,height:568}]){
const p=await b.newPage({viewport});let errors=[];p.on('pageerror',e=>errors.push(e.message));
await p.goto(process.env.MANIEMENTS_URL);await p.evaluate(()=>{window.jobs=[];const f=backgroundRootMetadata;window.backgroundRootMetadata=async(...args)=>{const job={n:args[0],s:args[1],started:performance.now(),done:false,aborted:false};jobs.push(job);args[3].signal.addEventListener('abort',()=>{job.aborted=true},{once:true});try{return await f(...args)}finally{job.done=true}}});
async function enter(n,s,t){await p.locator('#n').fill(n);await p.locator('#s').fill(s);await p.waitForTimeout(600);await p.waitForFunction(()=>centralWork.hidden&&!out.inert&&!out.querySelector('[data-hybrid-preview]')&&!!out.querySelector('#objectives'),null,{timeout:45000});await p.locator('[data-select-goal="'+t+'"]:not([disabled])').click()}
await enter('D4','987532',4);
await p.waitForFunction(()=>jobs.some(j=>!j.done),null,{timeout:20000});
const guide=p.locator('#detailgoal4 .safety-guide').first();await guide.click();
await p.waitForFunction(()=>guideState?.last?.interactive&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed),null,{timeout:20000});
assert(await p.evaluate(()=>jobs[0].aborted&&jobs[0].done));
await p.locator('#closeGuide').click();
await p.waitForFunction(()=>rootMetadataContext?.attempted&&!rootMetadataJob&&safetyMetadataRequests(rootMetadataContext.j).length===0,null,{timeout:30000});
assert(await p.locator('#detailgoal4 .preferred-safety').innerText().then(x=>x.includes('Au deuxième tour')));
const jobs=await p.evaluate(()=>window.jobs);assert(jobs.length>=2&&jobs.at(-1).done&&!jobs.at(-1).aborted);
await enter('D9','A76532',5);
await p.waitForFunction(()=>jobs.some(j=>j.n==='D9'&&!j.done),null,{timeout:20000});
await enter('R9','AXxxxx',4);
assert(await p.evaluate(()=>jobs.find(j=>j.n==='D9').aborted));
assert(await p.locator('#detailgoal4').innerText().then(x=>x.includes('Pour faire')===false&&x.includes('98,04')));
assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);assert.deepEqual(errors,[]);tested++;console.log(JSON.stringify({viewport:viewport.width,guidePreempts:true,resumes:true,inputPreempts:true,jobs:await p.evaluate(()=>window.jobs)}));await p.close();
}
await b.close();assert.equal(tested,3)})().catch(e=>{console.error(e);process.exit(1)});
