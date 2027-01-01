const {chromium}=require('playwright'),assert=require('node:assert/strict');
const cases=[['AD102','R53',1366,4,true],['R53','AD102',320,4,true],['AR106','D45',375,4,true],['A24','RD107',375,4,true],['AD10x','Rxx',320,4,true],['Rxx','AD10x',1366,4,true]];
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
for(const [a,s,w,t,changed] of cases){
 let rr=[];
 for(const site of ['base-site','candidate']){
  const p=await b.newPage({viewport:{width:w,height:820}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
  await p.goto('http://127.0.0.1:18920/'+site+'/Maniements/');
  await p.locator('#n').fill(a);await p.locator('#s').fill(s);
  const goal=p.locator('[data-select-goal="'+t+'"]:not([disabled])');await goal.waitFor({timeout:90000});await goal.click();
  const detail=p.locator('#detailgoal'+t);await detail.locator('.objective-advice').first().waitFor({timeout:90000});
  const html=await detail.innerHTML(),text=await detail.innerText(),headers=await p.locator('[data-select-goal]').allTextContents();
  if(changed&&site==='candidate'){
   assert(text.includes('au plus troisième'));assert(text.includes('cinquième ou sixième'));assert(text.includes('Au troisième tour'));assert(text.includes('fourchette'));assert(text.includes('a défaussé au premier ou au deuxième tour'));assert(text.includes('Suite équivalente possible'));
   const longFirst=a.includes('10');assert(text.includes('cinquième ou sixième en '+(longFirst?'Ouest':'Est')));assert(text.includes('Si '+(longFirst?'Est':'Ouest')+' a défaussé'));assert(headers.some(x=>x.includes('60,90')));
  }
  let root=null;
  if((a==='AD102'&&s==='R53')||(a==='R53'&&s==='AD102')){
   const btn=detail.locator('.guide:not(.safety-guide)').first();
   await btn.click();
   await p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:90000});
   root=await p.evaluate(()=>{let j=structuredClone(guideState.last);j.choices.sort((a,b)=>a.seat-b.seat||a.card.localeCompare(b.card));return j});
  }
  assert.deepEqual(errors,[]);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  rr.push({html,text,headers,root});await p.close();
 }
 assert.deepEqual(rr[0].headers,rr[1].headers);if(rr[0].root&&rr[1].root){assert(rr[0].root.complete&&rr[1].root.complete);assert.deepEqual(rr[0].root,rr[1].root);}
 if(changed)assert.notEqual(rr[0].text,rr[1].text);else assert.equal(rr[0].html,rr[1].html);
 console.log(JSON.stringify({a,s,w,t,changed,old:rr[0].text,now:rr[1].text}));
}await b.close()})().catch(err=>{console.error(err);process.exit(1)});
