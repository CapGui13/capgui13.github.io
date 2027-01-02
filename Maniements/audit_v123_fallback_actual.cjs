const {chromium}=require('playwright'),assert=require('node:assert/strict');
const root=process.env.AUDIT_BASE||'http://127.0.0.1:18924';
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
try {
 const rows=[],errors=[];
 for(const variant of ['base','candidate']){
  const c=await b.newContext({viewport:{width:variant==='base'?1366:375,height:900},serviceWorkers:'block'}),p=await c.newPage();p.on('pageerror',e=>errors.push(String(e)));
  await p.goto(root+'/'+variant+'/');await p.evaluate(()=>{window.calls=0;const scan=backgroundScan;window.backgroundScan=async(...args)=>{calls++;window.scanStart=performance.now();try{return await scan(...args)}finally{window.scanEnd=performance.now()}}});
  await p.locator('#n').fill('R9xxx');await p.locator('#s').fill('V');
  await p.waitForFunction(()=>centralWork.hidden&&!out.inert&&!!out.querySelector('#objectives')&&!out.querySelector('[data-hybrid-preview]'),null,{timeout:120000});
  const main=await p.locator('#objectives .goal-choice').allTextContents();
  if(await p.locator('[data-select-goal="2"]:not([disabled])').count())await p.locator('[data-select-goal="2"]:not([disabled])').click();
  await p.waitForFunction(()=>scanView?.result&&window.scanEnd,null,{timeout:115000});
  const row=await p.evaluate(()=>({n:n.value,s:s.value,calls,elapsed:scanEnd-scanStart,curve:scanView.result.curve,counts:scanView.result.curve_counts,total:scanView.result.total,summary:document.querySelector('#scanresult')?.textContent,overflow:document.documentElement.scrollWidth>innerWidth}));
  assert.equal(row.n,'R9xxx');assert.equal(row.s,'V');assert.equal(row.calls,1);assert(!row.overflow);rows.push({...row,main,variant});
  await p.locator('[data-select-goal="3"]:not([disabled])').click();assert.equal(await p.evaluate(()=>calls),1);
  console.log(variant,JSON.stringify(row));await c.close();
 }
 assert.deepEqual(rows[0].main,rows[1].main);assert.equal(rows[0].total,rows[1].total);
 for(let i=0;i<rows[0].counts.length;i++)if(rows[0].counts[i]===rows[0].total&&rows[1].counts[i]===rows[1].total)assert.deepEqual(rows[0].curve[i],rows[1].curve[i]);
 assert(rows[1].counts.every((v,i)=>v>=rows[0].counts[i]));assert.deepEqual(errors,[]);console.log(JSON.stringify({rows,errors}));
 }finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)});
