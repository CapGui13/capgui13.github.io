const {chromium}=require('playwright'),assert=require('assert/strict');
const URL=process.env.URL||'http://127.0.0.1:18869';
const cases=[['AV975','84',4,375,'first'],['84','AV975',4,1280,'last'],['R9','AXxxxx',4,1366,'void'],['AXxxxx','R9',4,320,'void'],['ARD1032','4',6,1280,'first'],['D9','V87532',4,375,'last'],['D962','3',1,375,'first']];
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});let rows=[];
for(const [a,s,t,w,kind] of (process.env.LAST_ONLY?cases.slice(-1):cases)){
 let row={a,s,t,w,kind};
 for(const site of ['baseline','candidate']){
 let p=await b.newPage({viewport:{width:w,height:820}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(URL+'/'+site+'-site/Maniements/');
 await p.locator('#n').fill(a);await p.locator('#s').fill(s);
 await p.locator('[data-select-goal="'+t+'"]:not([disabled])').waitFor({timeout:60000});await p.locator('[data-select-goal="'+t+'"]').click();
 await p.locator('#detailgoal'+t+' .guide:not(.safety-guide)').first().waitFor({state:'attached',timeout:60000});
 const btn=p.locator('#detailgoal'+t+' .guide:not(.safety-guide):visible').first();
 for(let k=0;k<4&&!await btn.count();k++){const detail=p.locator('#detailgoal'+t+' details:not([open]):visible').filter({has:p.locator('.guide:not(.safety-guide)')}).first();if(!await detail.count())break;await detail.locator(':scope > summary').click();}
 await btn.waitFor({timeout:30000});
 await p.evaluate(()=>{let base=window.apiFetch;window.calls=[];window.apiFetch=(...args)=>{if(args[0].includes('/playguide?'))calls.push(args[0]);return base(...args);};});
 async function settled(){await p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:60000});}
 const snap=()=>p.evaluate(()=>({j:guideState.last,history:guideState.observed,calls:calls.length,prob:document.querySelector('.guide-probability b')?.textContent}));
 await btn.click();await settled();let trace=[await snap()],ms=[];
 for(let i=0;i<12;i++){
  const prev=await snap(),cs=p.locator('#guidebox .observed-card:not(:disabled)');if(!await cs.count())break;
  let c=cs.first();
  if(site==='candidate'){const action=row.baseline.trace[i+1]?.history.at(-1);if(!action)break;c=p.locator('#guidebox .observed-card[data-seat="'+action[0]+'"][data-card="'+action[1]+'"]:not(:disabled)');}
  else if(kind==='last')c=cs.last();
  else if(kind==='void'&&prev.j.phase==='defender'){const v=cs.filter({hasText:'–'});if(await v.count())c=v.first();}
  const action=await c.evaluate(e=>[Number(e.dataset.seat),e.dataset.card]);
  const start=Date.now();await c.click();await settled();let after=await snap();ms.push(Date.now()-start);assert.deepEqual(after.history.at(-1),action);trace.push(after);
 }
 // Undo and replay: exact projected state stays cached on reopen.
 await p.locator('#closeGuide').click();await btn.click();await settled();
 assert.deepEqual((await snap()).history,trace.at(-1).history);
 await p.locator('#undoGuide').click();await settled();const end=await snap();assert.deepEqual(end.history,trace.at(-2).history);
 await p.locator('#closeGuide').click();assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);assert.deepEqual(errors,[]);
 row[site]={trace,ms,requests:trace.at(-1).calls-trace[0].calls};
 await p.close();
 }
 assert.equal(row.baseline.trace.length,row.candidate.trace.length);
 let immediate=0,recovered=0,exact=0;
 for(let i=0;i<row.baseline.trace.length;i++){
  let old=JSON.parse(JSON.stringify(row.baseline.trace[i].j)),now=JSON.parse(JSON.stringify(row.candidate.trace[i].j));
  if(old.best_fraction==null&&now.best_fraction!=null&&now.phase==='defender'){recovered++;delete old.best_fraction;delete now.best_fraction}
  assert.deepEqual(now,old);
  if(i&&row.candidate.trace[i].j.phase==='defender'){
   const prev=row.candidate.trace[i-1].j,step=row.candidate.trace[i].history.at(-1),c=prev.choices.find(x=>x.seat===step[0]&&x.card===step[1]);
   if(c?.fraction!=null&&['optimal','worse'].includes(c.quality)){
    exact++;assert.equal(row.candidate.trace[i].j.best_fraction,c.fraction);
    if(row.candidate.trace[i].calls===row.candidate.trace[i-1].calls)immediate++;
   }
  }
 }
 assert.equal(exact,immediate);row.immediate=immediate;row.recovered=recovered;
 rows.push(row);
 console.log(JSON.stringify({a,s,t,w,kind,moves:row.candidate.trace.length-1,old:row.baseline.requests,now:row.candidate.requests,immediate,recovered}));
}
require('fs').writeFileSync('browser-compare.json',JSON.stringify(rows));await b.close();
})().catch(e=>{console.error(e);process.exit(1)});
