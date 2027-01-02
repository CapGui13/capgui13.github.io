const {chromium}=require('playwright'),assert=require('node:assert/strict');
const cases=[['AD102','R543',1366,true],['R543','AD102',320,true],['AR106','D543',375,true],['RD107','A432',375,true],['AD10x','Rxxx',320,true],['Rxxx','AD10x',1366,true],['AD109','R876',375,false],['AD102','R53',375,false]];
const root=process.env.AUDIT_BASE||'http://127.0.0.1:18928';
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
try{for(const [a,s,w,changed] of cases){
 let rr=[];
 for(const site of ['base','candidate']){
  const p=await b.newPage({viewport:{width:w,height:820}}),errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.goto(root+'/'+site+'/');await p.locator('#n').fill(a);await p.locator('#s').fill(s);
  const goal=p.locator('[data-select-goal="4"]:not([disabled])');await goal.waitFor({timeout:90000});await goal.click();
  const detail=p.locator('#detailgoal4');await detail.locator('.objective-advice').first().waitFor({timeout:90000});
  const html=await detail.innerHTML(),text=await detail.innerText(),headers=await p.locator('[data-select-goal]').allTextContents();
  if(changed&&site==='candidate'){
   const front=a.includes('10')?'Ouest':'Est',behind=a.includes('10')?'Est':'Ouest';
   assert(text.includes('V en '+front+', ou V au plus troisième en '+behind));assert(text.includes('Au troisième tour'));assert(text.includes('fourchette'));assert(text.includes('Si '+behind+' a défaussé au premier ou au deuxième tour'));assert(text.includes('Suite équivalente possible'));assert(headers.some(x=>x.includes('86,74')));
  }
  let guide=null;
  if(a==='AD102'&&s==='R543'||a==='R543'&&s==='AD102'){
   await detail.locator('.guide:not(.safety-guide)').first().click();await p.waitForFunction(()=>guideState?.last?.complete&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:90000});guide=await p.evaluate(()=>{let j=structuredClone(guideState.last);j.choices.sort((a,b)=>a.seat-b.seat||a.card.localeCompare(b.card));return j});await p.locator('#closeGuide').click();
  }
  assert.deepEqual(errors,[]);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);rr.push({html,text,headers,guide});await p.close();
 }
 assert.deepEqual(rr[0].headers,rr[1].headers);assert.deepEqual(rr[0].guide,rr[1].guide);if(changed)assert.notEqual(rr[0].text,rr[1].text);else assert.equal(rr[0].html,rr[1].html);
 console.log(JSON.stringify({a,s,w,changed,old:rr[0].text,now:rr[1].text}));
}}finally{await b.close()}})().catch(err=>{console.error(err);process.exit(1)});
