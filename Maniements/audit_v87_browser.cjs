const {chromium}=require('playwright'),assert=require('assert'),path=require('path');
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM || path.resolve('qpjb2-v36-work/browser/chromium'),headless:true,args:['--no-sandbox']});
let tested=0,avoided=0,firstMs=[],memoMs=[];
for(const viewport of [{width:1366,height:768},{width:375,height:667},{width:320,height:568}]){
 const p=await browser.newPage({viewport});let errors=[];p.on('pageerror',e=>errors.push(e.message));
 await p.goto(process.env.MANIEMENTS_URL || 'http://127.0.0.1:18752/Maniements/');
 await p.evaluate(()=>{const original=window.apiFetch;window.guideCalls=[];window.apiFetch=(url,options)=>{if(url.includes('/api/playguide?'))window.guideCalls.push(url);return original(url,options)}});
 for(const [a,b,t] of [['R9','A107654',6],['A107654','R9',4],['D4','987532',2],['D9','A76532',3],['AR9x','Xxx',3],['A1098','-',2]]){
  await p.locator('#n').fill(a);await p.locator('#s').fill(b);
  let goal=p.locator(`[data-select-goal="${t}"]:not([disabled])`);
  try{await goal.waitFor({timeout:20000});}catch(e){if(a==='A1098')continue;throw e;} 
  await goal.click();
  const btn=p.locator(`#detailgoal${t} .guide:not(.safety-guide)`).first();
  await btn.click();
  const settled=()=>p.waitForFunction(()=>guideState&&guideState.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),{timeout:20000});
  const snap=()=>p.evaluate(()=>({history:JSON.stringify(guideState.observed),payload:JSON.stringify(guideState.last),calls:window.guideCalls.length,memo:guideState.memo.size}));
  await settled();
  let trail=[];const initial=await snap();trail.push(initial);
  for(let i=0;i<5;i++){
   let card=p.locator('#guidebox .observed-card:not(:disabled)').first();const voidCard=p.locator('#guidebox .observed-card[data-card=chicane]:not(:disabled)').first();if(a==='D4'&&i===1&&await voidCard.count())card=voidCard;if(!await card.count())break;
   const move=await card.evaluate(e=>[e.dataset.seat,e.dataset.card]);const at=Date.now();
   await card.click();await settled();firstMs.push(Date.now()-at);trail.push({...await snap(),move});
  }
  for(let i=trail.length-2;i>=0;i--){
   let prev=await snap();let at=Date.now();await p.locator('#undoGuide').click();await settled();let got=await snap();
   if(got.calls===prev.calls){assert.equal(got.payload,trail[i].payload);assert.equal(got.history,trail[i].history);avoided++;memoMs.push(Date.now()-at)}
   trail[i]={...trail[i],...got};
  }
  for(let i=1;i<trail.length;i++){
   const [seat,rank]=trail[i].move;let prev=await snap();let at=Date.now();await p.locator(`#guidebox .observed-card[data-seat="${seat}"][data-card="${rank}"]:not(:disabled)`).click();await settled();let got=await snap();
   if(got.calls===prev.calls){assert.equal(got.payload,trail[i].payload);assert.equal(got.history,trail[i].history);avoided++;memoMs.push(Date.now()-at)}
  }
  let last=await snap();await p.locator('#closeGuide').click();await btn.click();await settled();let resume=await snap();assert.equal(resume.payload,last.payload);assert.equal(resume.memo,0);
  await p.locator('#resetGuide').click();await settled();assert.equal((await snap()).history,'[]');
  await p.locator('#closeGuide').click();assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  tested++;console.log(viewport.width,a,b,t,'moves',trail.length-1,'avoided',avoided);
 }
 assert.deepEqual(errors,[]);await p.close();
}
await browser.close();console.log({tested,avoided,firstMedian:firstMs.sort((a,b)=>a-b)[firstMs.length>>1],memoMedian:memoMs.sort((a,b)=>a-b)[memoMs.length>>1]});assert(avoided>=60);
})().catch(e=>{console.error(e);process.exit(1)});
