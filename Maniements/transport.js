/* Browser-local transport; API-like replies preserve the native UI renderer. */
(()=>{
 'use strict';
 const CACHE_ID='maniements-v9-trivial-16-web';
 const LIMIT=12_000_000;
 let stored='',saveChain=Promise.resolve(),dbPromise;
 function db(){if(!('indexedDB'in window))return Promise.reject(Error('Cache indisponible'));if(!dbPromise)dbPromise=new Promise((resolve,reject)=>{const r=indexedDB.open(CACHE_ID,1);r.onupgradeneeded=()=>r.result.createObjectStore('cache');r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);r.onblocked=()=>reject(Error('Cache indisponible'));});return dbPromise;}
 const restored=(async()=>{try{const d=await db();await new Promise((resolve,reject)=>{const r=d.transaction('cache').objectStore('cache').get('snapshot');r.onsuccess=()=>{if(typeof r.result==='string'&&r.result.length<=LIMIT)stored=r.result;resolve();};r.onerror=()=>reject(r.error);});}catch(_){}return stored;})();
 function persist(value){if(typeof value!=='string'||value.length>LIMIT)return;stored=value;saveChain=saveChain.catch(()=>{}).then(async()=>{try{const d=await db();await new Promise((resolve,reject)=>{const tx=d.transaction('cache','readwrite');tx.objectStore('cache').put(value,'snapshot');tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error);});}catch(_){}});}
 // Ready-to-render results are separate from the solver's internal snapshot.
 // Keep a small, versioned MRU list; never evict numerical proofs here.
 // Bump this key if the numerical or result-payload schema becomes incompatible.
 const RECENT_KEY='recent-results:V9-trivial-20261223-16:1';
 const RECENT_COUNT=10,RECENT_LIMIT=8_000_000;
 let recent=[],recentSaves=Promise.resolve();
 function boundedRecent(rows){
  if(!Array.isArray(rows))return [];
  const kept=[];let size=0;
  for(const entry of rows){
   if(!entry||typeof entry.key!=='string'||!Array.isArray(entry.hands)||entry.hands.length!==2||!entry.hands.every(x=>typeof x==='string'&&x.length<=40)||!entry.result||!Array.isArray(entry.result.curve)||!entry.result.pattern||kept.some(x=>x.key===entry.key))continue;
   const length=JSON.stringify(entry).length;
   if(length>RECENT_LIMIT-size)continue;
   kept.push(entry);size+=length;if(kept.length===RECENT_COUNT)break;
  }
  return kept;
 }
 const recentReady=(async()=>{try{const d=await db();await new Promise((resolve,reject)=>{const r=d.transaction('cache').objectStore('cache').get(RECENT_KEY);r.onsuccess=()=>{recent=boundedRecent(r.result);resolve()};r.onerror=()=>reject(r.error);});}catch(_){}return recent;})();
 window.recentCombinations={
  async list(){await recentReady;return recent.map(({key,hands})=>({key,hands:[...hands]}));},
  async get(key){await recentReady;const entry=recent.find(x=>x.key===key);return entry?JSON.parse(JSON.stringify(entry.result)):null;},
  async put(key,hands,result){
   await recentReady;
   // Snapshot the response so later rendering/recovery cannot mutate it.
   const entry={key,hands:[...hands],result:JSON.parse(JSON.stringify(result))};
   if(JSON.stringify(entry).length>RECENT_LIMIT)return;
   recent=boundedRecent([entry,...recent]);
   // Merge with current disk state in a single transaction, including another
   // open tab's entries; failures leave the in-memory history usable.
   recentSaves=recentSaves.catch(()=>{}).then(async()=>{try{
    const d=await db();await new Promise((resolve,reject)=>{
     const tx=d.transaction('cache','readwrite'),store=tx.objectStore('cache'),r=store.get(RECENT_KEY);
     r.onsuccess=()=>{store.put(boundedRecent([entry,...boundedRecent(r.result)]),RECENT_KEY)};
     tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error);
    });
   }catch(_){}});
  }
 };
 let worker=null,ready=null,isReady=false,readyResolve,readyReject,next=0,pending=new Map(),progress=new Map(),workerEpoch=0;
 function abortError(){return new DOMException('Calcul annulé','AbortError');}
 function cancel(){if(!pending.size)return;if(worker)worker.terminate();worker=null;ready=null;isReady=false;workerEpoch++;for(const p of pending.values()){p.cleanup();p.reject(abortError());}pending.clear();progress.clear();}
 function start(){if(ready)return ready;const epoch=++workerEpoch;worker=new Worker(new URL('worker.mjs',document.baseURI),{type:'module'});const w=worker;
  ready=new Promise((res,rej)=>{readyResolve=res;readyReject=rej;});
  w.onmessage=({data:m})=>{if(epoch!==workerEpoch||w!==worker)return;
   if(m?.type==='ready'){isReady=true;readyResolve();return;}
   if(m?.type==='fatal'){fail(m.error);return;}
   if(m?.type==='progress'){if(!pending.has(m.id))return;progress.set(m.generation,m.value);if(progress.size>16)progress.delete(progress.keys().next().value);persist(m.cache);return;}
   if(m?.type==='result'){const p=pending.get(m.id);if(!p)return;pending.delete(m.id);progress.delete(m.generation);p.cleanup();persist(m.cache);p.resolve({ok:m.result.status>=200&&m.result.status<300,status:m.result.status,json:async()=>m.result.body});}
  };
  function fail(message){if(epoch!==workerEpoch||w!==worker)return;const error=new Error(message||'Impossible de charger le moteur de calcul.');readyReject(error);for(const p of pending.values()){p.cleanup();p.reject(error);}pending.clear();worker.terminate();worker=null;ready=null;isReady=false;progress.clear();}
  w.onerror=()=>fail('Le moteur de calcul n’a pas pu démarrer. Recharge la page.');w.onmessageerror=()=>fail('Le moteur de calcul a été interrompu.');
  restored.then(()=>{if(epoch===workerEpoch&&w===worker)w.postMessage({type:'init',cache:stored});});return ready;
 }
 const reply=(body,status=200)=>({ok:status>=200&&status<300,status,json:async()=>body});
 window.apiFetch=async function(path,options={}){
  const url=new URL(path,document.baseURI);const action=url.pathname.split('/').pop();const p=url.searchParams;const generation=Number(p.get('generation')||0);const signal=options.signal;
  if(action==='progress')return reply(progress.get(generation)||{});
  if(action==='status')return reply({ready:isReady,busy:pending.size>0});
  if(action==='cancel'){cancel();return reply({});}
  if(!['combination','hybrid-seed','hybrid-reject','joint','recover','guide','playguide','scan','departures','linecompare','vacancies'].includes(action))return reply({error:'Opération inconnue.'},404);
  if(signal?.aborted)throw abortError();await start();if(signal?.aborted)throw abortError();
  const payload={action,n:p.get('n')||'',s:p.get('s')||'',deep:p.get('deep')==='1'};
  if(action==='hybrid-seed'){payload.seed=options.seed;}
  if(action==='vacancies'){payload.target=Number(p.get('target'));try{payload.vacancies=JSON.parse(p.get('vacancies')||'[]')}catch(_){return reply({error:'Places vacantes invalides.'},400);}}
  if(action==='linecompare'){payload.target=Number(p.get('target'));try{payload.actions=JSON.parse(p.get('actions')||'[]')}catch(_){return reply({error:'Départs inconnus.'},400);}}
  if(action==='departures'){try{payload.targets=JSON.parse(p.get('targets')||'[]')}catch(_){return reply({error:'Objectif inconnu.'},400);}}
  if(action==='scan'){payload.quick=p.get('quick')==='1';payload.objectives_only=p.get('objectives_only')==='1';}
  if(action==='playguide'){payload.target=Number(p.get('target')||0);payload.safety=p.get('safety')==='1';if(p.has('vacant_w')||p.has('vacant_e')){if(!p.has('vacant_w')||!p.has('vacant_e')||![p.get('vacant_w'),p.get('vacant_e')].every(v=>/^([0-9]|1[0-3])$/.test(v)))return reply({error:'Places vacantes invalides.'},400);payload.vacancies=[Number(p.get('vacant_w')),Number(p.get('vacant_e'))];}payload.warm=p.get('warm')==='1';try{payload.history=JSON.parse(p.get('history')||'[]');}catch(_){return reply({error:'Observation invalide.'},400);}}
  if(action==='guide'){payload.target=Number(p.get('target')||0);payload.safety=p.get('safety')==='1';payload.warm=p.get('warm')==='1';try{payload.observed=JSON.parse(p.get('observed')||'[]');}catch(_){return reply({error:'Observation invalide.'},400);}}
  return new Promise((resolve,reject)=>{const id=++next;const onAbort=()=>{if(pending.has(id))cancel();};const cleanup=()=>signal?.removeEventListener('abort',onAbort);pending.set(id,{resolve,reject,cleanup});signal?.addEventListener('abort',onAbort,{once:true});if(signal?.aborted){onAbort();return;}worker.postMessage({type:'request',id,generation,payload});});
 };
 // An independent, disposable worker precomputes the small-card comparison
 // without occupying the main worker (which is needed for bidding the guide
 // and new combinations). Its result is cached by the UI; its older snapshot
 // must NEVER replace the primary worker's numerical cache.
 async function backgroundRequest(payload,options={},timeout=110000){
  const signal=options.signal;if(signal?.aborted)throw abortError();await restored;if(signal?.aborted)throw abortError();
  return new Promise((resolve,reject)=>{
   let finished=false;const w=new Worker(new URL('worker.mjs',document.baseURI),{type:'module'});
   const cleanup=()=>{clearTimeout(timer);signal?.removeEventListener('abort',abort);w.terminate()};
   const done=(value,error)=>{if(finished)return;finished=true;cleanup();error?reject(error):resolve(value)};
   const abort=()=>done(null,abortError()),timer=setTimeout(()=>done(null,new Error(payload.action==='scan'?'Comparaison interrompue.':'Calcul interrompu.')),timeout);
   signal?.addEventListener('abort',abort,{once:true});if(signal?.aborted){abort();return;}
   w.onmessage=({data:m})=>{
    if(finished)return;
    if(m?.type==='ready'){w.postMessage({type:'request',id:1,generation:0,payload});return;}
    if(m?.type==='progress'){options.onProgress?.(m.value);return;}
    if(m?.type==='fatal'){done(null,new Error(m.error));return;}
    if(m?.type==='result'){done(reply(m.result.body,m.result.status));}
   };
   w.onerror=()=>done(null,new Error('Comparaison interrompue.'));
   // A safety-only projection depends on its supplied certificate, not
   // the primary numerical snapshot. Legacy witness recovery and scans
   // still read the complete snapshot; the disposable worker never saves it.
   const safetyOnly=payload.action==='root-metadata'&&Array.isArray(payload.targets)&&payload.targets.length===0;
   w.postMessage({type:'init',cache:safetyOnly?'':stored,disposable:true,reportProgress:typeof options.onProgress==='function'});
  });
 }
 window.backgroundScan=(a,b,options={})=>backgroundRequest({action:'scan',n:a,s:b,quick:false,objectives_only:true},options);
 // Presentation-only recovery uses the already persisted solver proofs in
 // its own disposable worker. Like comparisons, it must never persist that
 // worker's stale copy of the primary numerical snapshot.
 window.backgroundRootMetadata=(a,b,targets,options={},certificates=[])=>backgroundRequest({action:'root-metadata',n:a,s:b,targets,certificates},options,16000);
 // Warm up the local runtime as soon as the page is opened; typing before
 // initialization does not unnecessarily restart it. User input cancels
 // any genuinely active old request by terminating the Worker.
 start().catch(()=>{});
 if('serviceWorker'in navigator&&location.protocol!=='file:')window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js',{scope:'./',updateViaCache:'none'}).catch(()=>{}));
})();
