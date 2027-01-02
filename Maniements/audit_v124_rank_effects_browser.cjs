const {chromium}=require('playwright'),assert=require('node:assert/strict');
const root=process.env.AUDIT_BASE||'http://127.0.0.1:18924';
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
try {
 const rows=[],errors=[];
 for(const [a,d] of [['R9xxx','V'],['V','R9xxx']])for(const variant of ['base','candidate']){
  const c=await b.newContext({viewport:{width:a==='V'?320:1366,height:900},serviceWorkers:'block'}),p=await c.newPage();p.on('pageerror',e=>errors.push(String(e)));
  await p.goto(root+'/'+variant+'/');await p.evaluate(()=>{window.calls=0;const scan=backgroundScan;window.backgroundScan=async(...args)=>{calls++;return await scan(...args)}});
  await p.locator('#n').fill(a);await p.locator('#s').fill(d);
  await p.waitForFunction(()=>centralWork.hidden&&!out.inert&&!!out.querySelector('#objectives')&&!out.querySelector('[data-hybrid-preview]'),null,{timeout:120000});
  const main=await p.locator('#objectives .goal-choice').allTextContents();
  await p.locator('[data-select-goal="3"]:not([disabled])').click();
  await p.waitForFunction(()=>scanView?.result,null,{timeout:115000});
  const read=()=>p.evaluate(()=>({n:n.value,s:s.value,calls,curve:scanView.result.curve,counts:scanView.result.curve_counts,total:scanView.result.total,effects:scanView.result.rank_effects,summary:document.querySelector('#scanresult')?.textContent,overflow:document.documentElement.scrollWidth>innerWidth}));
  const exact=await read();assert.equal(exact.counts[2],20);assert(exact.counts.some(x=>x<20),'needs real partial comparison');assert.equal(exact.calls,1);assert(!exact.overflow);
  const detail=exact.effects.flatMap(r=>r.targets.filter(t=>t.target===3).map(t=>({rank:r.rank,...t})));
  if(variant==='base'){assert.equal(detail.length,0);assert(exact.summary.includes('Exemples'));}else{assert(detail.length>0);assert(exact.summary.includes('possédé'));assert(!exact.summary.includes('Exemples'));}
  await p.locator('[data-select-goal="2"]:not([disabled])').click();const partial=await read();assert.equal(partial.calls,1);assert(partial.counts[1]<20);assert(partial.summary.includes('comparaison partielle'));assert(partial.summary.includes('Exemples observés'));assert(!partial.summary.includes('possédé'));
  await p.locator('[data-select-goal="3"]:not([disabled])').click();assert.equal((await read()).summary,exact.summary);
  assert.equal(await p.locator('#n').inputValue(),a);assert.equal(await p.locator('#s').inputValue(),d);
  assert(partial.effects.every(r=>r.targets.every(t=>partial.counts[t.target-1]===partial.total)));
  rows.push({a,d,variant,main,exact,partial});console.log(variant,a,d,JSON.stringify({exact,partial}));await c.close();
 }
 for(let i=0;i<rows.length;i+=2){const [x,y]=rows.slice(i,i+2);assert.deepEqual(x.main,y.main);assert.deepEqual(x.exact.curve[2],y.exact.curve[2]);assert.equal(x.exact.total,y.exact.total);assert.equal(x.partial.summary,y.partial.summary);}
 assert.deepEqual(errors,[]);console.log('PASS 4 real page variants; exact and partial objectives, zero JS errors');
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
