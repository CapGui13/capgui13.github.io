const {chromium}=require('playwright'),assert=require('assert/strict'),fs=require('fs');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
const context=await b.newContext(),page=await context.newPage();let errors=[];page.on('pageerror',e=>errors.push(e.message));const url='http://127.0.0.1:18915/migration-site/Maniements/';
await page.goto(url);await page.waitForFunction(()=>navigator.serviceWorker.controller?.state==='activated');
await page.locator('#n').fill('ARV');await page.locator('#s').fill('4');
const target=page.locator('#detailgoal3'),goal=page.locator('[data-select-goal="3"]:not([disabled])');await target.locator('.objective-advice p').first().waitFor({state:'attached',timeout:45000});await goal.click();
const old=await target.innerText();assert(old.includes('D placée'));
await page.evaluate(async()=>{const cache=await caches.open('other-app-v1');await cache.put('/unrelated-test',new Response('intact'));});
await page.waitForTimeout(3000);
async function getState(p){return p.evaluate(async()=>{
 const dbs=await indexedDB.databases(),records={};for(const d of dbs){const db=await new Promise((resolve,reject)=>{let r=indexedDB.open(d.name);r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)});
  for(const name of db.objectStoreNames){const tx=db.transaction(name),store=tx.objectStore(name),rows=await new Promise((resolve,reject)=>{let r=store.getAll();r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)});records[d.name+'/'+name]=rows.map(x=>JSON.stringify(x));}db.close();}
 return {cache:await caches.keys(),db:dbs,records,other:await (await caches.match('/unrelated-test'))?.text()};
})}
await page.locator('#n').fill('R');await page.locator('#s').fill('Axx');await page.waitForFunction(()=>centralWork.hidden&&!out.inert&&!out.querySelector('[data-hybrid-preview]'));await page.waitForTimeout(1000);assert((await page.locator('#objectives').innerText()).includes('2 levées garanties par le jeu en tête'));const before=await getState(page);assert(before.cache.some(x=>x.includes('113-valet-eight')));assert(before.other==='intact');
await page.waitForLoadState('networkidle');await page.waitForTimeout(1500);
await page.evaluate(()=>{window.swChanged=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{window.swChanged=true},{once:true})});
for(const f of ['sw.js','index.html']){fs.copyFileSync('candidate/Maniements/'+f,'migration-site/Maniements/'+f+'.new');fs.renameSync('migration-site/Maniements/'+f+'.new','migration-site/Maniements/'+f);}
await page.waitForTimeout(1200);await page.evaluate(async()=>{await (await navigator.serviceWorker.getRegistration()).update()});
await page.waitForFunction(()=>window.swChanged&&navigator.serviceWorker.controller?.state==='activated',null,{timeout:30000});
await page.waitForLoadState('networkidle');await page.waitForTimeout(1500);
const justMigrated=await getState(page);assert(justMigrated.cache.some(x=>x.includes('114-probe-dv')));assert(justMigrated.other==='intact');
await page.reload();await page.waitForFunction(()=>navigator.serviceWorker.controller?.state==='activated');const scan=await page.evaluate(()=>fastRankScan({cards:['A'],xs:0},{cards:['D','10','8'],xs:2}));assert(scan?.total===15);await page.close();
await context.setOffline(true);
const p=await context.newPage();p.on('pageerror',e=>errors.push(e.message));await p.goto(url);await p.waitForFunction(()=>navigator.serviceWorker.controller?.state==='activated');
await p.locator('#n').fill('ARV');await p.locator('#s').fill('4');const d=p.locator('#detailgoal3'),g=p.locator('[data-select-goal="3"]:not([disabled])');await d.locator('.objective-advice p').first().waitFor({state:'attached',timeout:30000});await g.click();
const now=await d.innerText();assert(now.includes('D placée'));assert(now.includes('l’objectif est hors d’atteinte'));assert.equal(now,old);
assert.equal(await p.evaluate(()=>spotAlertRows({cards:['V','8'],xs:0},{cards:['A','9','2'],xs:1})[2]),57.5093);const boundary=await p.evaluate(()=>boundaryAnalysis({cards:['A'],xs:0},{cards:['D','10','8','5'],xs:1},[{target:2,percent:86.88198757763975}],5).rows[2]);assert(boundary?.complete&&boundary.max===100);const offlineScan=await p.evaluate(()=>fastRankScan({cards:['A'],xs:0},{cards:['D','10','8'],xs:2}));assert.deepEqual(offlineScan,scan);await p.locator('#n').fill('R');await p.locator('#s').fill('Axx');await p.waitForFunction(()=>centralWork.hidden&&!out.inert&&!out.querySelector('[data-hybrid-preview]')&&!!out.querySelector('#objectives')&&out.querySelector('#objectives').innerText.includes('2 levées garanties par le jeu en tête'),null,{timeout:45000});assert.equal(await p.locator('.goal-choice').count(),0);const after=await getState(p);assert(after.other==='intact');assert.deepEqual(before.db,after.db);
let kept=0;for(const [k,rows] of Object.entries(before.records)){for(const row of rows){assert(after.records[k].includes(row),'previous record lost '+k);kept++;}}
assert(kept>0);assert(after.cache.some(x=>x.includes('114-probe-dv')));assert(!after.cache.some(x=>x.includes('113-valet-eight')));await p.locator('#n').fill('V8');await p.locator('#s').fill('A92x');await p.waitForFunction(()=>centralWork.hidden&&!out.inert&&!out.querySelector('[data-hybrid-preview]')&&!!out.querySelector('#detailgoal2 .strategic-spot-example'),null,{timeout:45000});assert((await p.locator('#detailgoal2 .strategic-spot-example').textContent()).includes('A972'));await p.locator('#n').fill('DV23');await p.locator('#s').fill('A45');const probe=p.locator('[data-select-goal="3"]:not([disabled])');await probe.waitFor({timeout:45000});await probe.click();await p.locator('#detailgoal3 .objective-advice').first().waitFor({timeout:45000});assert((await p.locator('#detailgoal3').innerText()).includes('laisser passer le Roi'));assert.deepEqual(errors,[]);
console.log(JSON.stringify({before:before.cache,justMigrated:justMigrated.cache,after:after.cache,databases:after.db,kept,other:after.other,old:old.slice(0,200),now:now.slice(0,200),errors}));await b.close()})().catch(e=>{console.error(e);process.exit(1)});
