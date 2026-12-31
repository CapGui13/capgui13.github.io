const {chromium}=require('playwright'),assert=require('node:assert/strict');
const cases=[['R9','AXxxxx',4,1366,'ordinary'],['AXxxxx','R9',4,375,'ordinary'],['ARV','4',3,320,'ordinary'],['D9','V87532',4,375,'safety'],['D9','V87532',4,1280,'vacancy'],['D9','V87532',4,1366,'mean']];
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM,headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']});
for(const [a,s,target,width,mode] of cases){
 const results=[];
 for(const site of ['base-site','candidate']){
 const p=await browser.newPage({viewport:{width,height:800}}),errors=[];p.on('pageerror',e=>errors.push(String(e)));
 await p.goto('http://127.0.0.1:18895/'+site+'/Maniements/');
 await p.evaluate(()=>{let base=window.apiFetch;window.hold=false;window.held=[];window.apiFetch=async(...args)=>{if(!args[0].includes('/playguide?'))return base(...args);let delay=hold;hold=false;const data=await base(...args);if(delay)await new Promise(r=>held.push(r));return data;};});
 await p.locator('#n').fill(a);await p.locator('#s').fill(s);
 const goal=p.locator('[data-select-goal="'+target+'"]:not([disabled])');await goal.waitFor({timeout:60000});await goal.click();
 let btn;
 if(mode==='ordinary')btn=p.locator('#detailgoal'+target+' .guide:not(.safety-guide)').first();
 else if(mode==='safety')btn=p.locator('#detailgoal'+target+' .safety-guide').first();
 else{await p.getByText('Détails avancés — moyenne et départs',{exact:true}).click();
 if(mode==='vacancy'){await p.locator('#knownW').fill('10');await p.locator('#knownE').fill('8');await p.locator('#calcVacancy').click();btn=p.locator('#vacancyResult .guide');}
 else{const calc=p.locator('#calcmax');if(await calc.count())await calc.click();btn=p.locator('#pendingmax .guide').first();}}
 await btn.waitFor({timeout:60000});await btn.click();
 const settled=()=>p.waitForFunction(()=>guideState?.last&&JSON.stringify(guideState.observed)===JSON.stringify(guideState.confirmed)&&!document.querySelector('#guidebox .guide-state')?.textContent.includes('Calcul de la suite'),null,{timeout:60000});
 const state=()=>p.evaluate(()=>{const j=structuredClone(guideState.last);j.choices.sort((a,b)=>a.seat-b.seat||a.card.localeCompare(b.card));const diagram=document.querySelector('.guide-current');return {j,title:diagram.getAttribute('aria-label'),played:diagram.querySelectorAll('.played').length,winner:diagram.querySelectorAll('.winner').length,history:document.querySelector('.guide-history')?.outerHTML||'',leadButtons:[...document.querySelectorAll('.observed-card:not(:disabled)')].map(e=>[e.dataset.seat,e.dataset.card,e.className,e.title]).sort(),counter:document.querySelector('.guide-counter').innerText};});
 const choice=()=>p.locator('#guidebox .observed-card:not(:disabled)');
 const play=async()=>{const choices=await choice().evaluateAll(es=>es.map(e=>({seat:e.dataset.seat,card:e.dataset.card,optimal:e.classList.contains('quality-optimal')})));const c=choices.find(c=>c.optimal)||choices[0];assert(c,'No playable card');await p.locator('.observed-card[data-seat="'+c.seat+'"][data-card="'+c.card+'"]:not(:disabled)').click();return c;};
 await settled();let snapshots=[];
 const check=async()=>{const x=await state(),n=x.j.history.length,part=n%4,advance=n>0&&part===0&&!x.j.finished&&x.j.phase==='declarer';
 assert.equal(x.title,'Pli '+(advance&&site==='candidate'?n/4+1:Math.max(1,Math.ceil(n/4))));
 assert.equal(x.played,advance&&site==='candidate'?0:part||Math.min(n,4));
 assert.equal(x.winner,n>0&&part===0&&!(advance&&site==='candidate')?1:0);
 assert.equal(await p.locator('.guide-history tbody tr').count(),Math.ceil(n/4));
 assert.equal(await p.locator('.guide-history .history-winner').count(),Math.floor(n/4));
 const {title,played,winner,...same}=x;snapshots.push(same);return x;};
 await check();
 for(let i=0;i<8;i++){if((await state()).j.finished)break;
 if(i===3){await p.evaluate(()=>{hold=true});await play();await p.waitForFunction(()=>held.length===1,null,{timeout:60000});assert.equal(await p.locator('.guide-current').getAttribute('aria-label'),'Pli 1');assert.equal(await p.locator('.guide-current .played').count(),4);await p.evaluate(()=>held[0]());}
 else await play();await settled();await check();}
 const after=await state();await p.locator('#undoGuide').click();await settled();await check();
 if(!after.j.finished){const next=after.j.history.at(-1);await p.locator('.observed-card[data-seat="'+next[0]+'"][data-card="'+next[1]+'"]:not(:disabled)').click();await settled();assert.deepEqual((await state()).j,after.j);await check();}
 await p.locator('#closeGuide').click();await btn.click();await settled();await check();
 await p.locator('#resetGuide').click();await settled();await check();assert.equal((await state()).j.history.length,0);
 assert.deepEqual(errors,[]);assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);results.push(snapshots);await p.close();
 console.log(JSON.stringify({site,mode,width,states:snapshots.length,result:'ok'}));}
 assert.deepEqual(results[0],results[1]);console.log('A/B exact payload, compact history, choices and counter:',mode,width);
}
await browser.close()})().catch(e=>{console.error(e);process.exit(1)});
