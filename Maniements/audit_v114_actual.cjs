const {chromium}=require('playwright'),assert=require('node:assert/strict');
const cases=[['DV23','A45',1366,3,true],['A54','DV76',375,3,true],['DVxx','Axx',320,3,true],['Axx','DVxx',375,3,true],['DV82','A54',1366,3,false],['DV82','A54',375,4,false],['AD64','R102',375,4,false]];
(async()=>{const b=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
for(const [a,s,w,t,changed] of cases){
 let rr=[];
 for(const site of ['base-site','candidate']){
  const p=await b.newPage({viewport:{width:w,height:820}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
  await p.goto('http://127.0.0.1:18914/'+site+'/Maniements/');
  await p.locator('#n').fill(a);await p.locator('#s').fill(s);
  const goal=p.locator('[data-select-goal="'+t+'"]:not([disabled])');await goal.waitFor({timeout:45000});await goal.click();
  const detail=p.locator('#detailgoal'+t);await detail.locator('.objective-advice').first().waitFor({timeout:45000});
  const html=await detail.innerHTML(),text=await detail.innerText(),headers=await p.locator('[data-select-goal]').allTextContents();
  if(changed&&site==='candidate'){assert(text.includes('laisser passer le Roi'));assert(text.includes('renouveler l’impasse vers la Dame'));assert(headers.some(x=>x.includes('68,98')))}
  const btn=detail.locator('.guide:not(.safety-guide)').first();
  await btn.click();await p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:45000});
  const root=await p.evaluate(()=>{let j=structuredClone(guideState.last);j.choices.sort((a,b)=>a.seat-b.seat||a.card.localeCompare(b.card));return j});
  assert.deepEqual(errors,[]);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
  rr.push({html,text,headers,root});await p.close();
 }
 assert.deepEqual(rr[0].headers,rr[1].headers);assert.deepEqual(rr[0].root,rr[1].root);
 if(changed)assert.notEqual(rr[0].text,rr[1].text);else assert.equal(rr[0].html,rr[1].html);
 console.log(JSON.stringify({a,s,w,t,changed,old:rr[0].text,now:rr[1].text}));
}await b.close()})().catch(err=>{console.error(err);process.exit(1)});
