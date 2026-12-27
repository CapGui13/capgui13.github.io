/* Browser-local transport; API-like replies preserve the native UI renderer. */
(()=>{
 'use strict';
 const CACHE_ID='maniements-v9-trivial-16-web';
 const LIMIT=12_000_000;
 let stored='',saveChain=Promise.resolve(),dbPromise;
 function db(){if(!('indexedDB'in window))return Promise.reject(Error('Cache indisponible'));if(!dbPromise)dbPromise=new Promise((resolve,reject)=>{const r=indexedDB.open(CACHE_ID,1);r.onupgradeneeded=()=>r.result.createObjectStore('cache');r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error);r.onblocked=()=>reject(Error('Cache indisponible'));});return dbPromise;}
 const restored=(async()=>{try{const d=await db();await new Promise((resolve,reject)=>{const r=d.transaction('cache').objectStore('cache').get('snapshot');r.onsuccess=()=>{if(typeof r.result==='string'&&r.result.length<=LIMIT)stored=r.result;resolve();};r.onerror=()=>reject(r.error);});}catch(_){}return stored;})();
 function persist(value){if(typeof value!=='string'||value.length>LIMIT)return;stored=value;saveChain=saveChain.catch(()=>{}).then(async()=>{try{const d=await db();await new Promise((resolve,reject)=>{const tx=d.transaction('cache','readwrite');tx.objectStore('cache').put(value,'snapshot');tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error);});}catch(_){}});}
 let worker=null,ready=null,readyResolve,readyReject,next=0,pending=new Map(),progress=new Map(),workerEpoch=0;
 function abortError(){return new DOMException('Calcul annulé','AbortError');}
 // A requested guide must not wait behind the synchronous Pyodide MAX
 // proof. An on-demand second worker uses the already saved exact target
 // proof, never writes the shared cache, and expires when idle.
 let guideWorker=null,guideReady=null,guideReject=null,guideKey='',guideEpoch=0,guideIdle=null,guidePending=new Map();
 function stopGuide(error=abortError()){
  clearTimeout(guideIdle);guideIdle=null;guideEpoch++;if(guideWorker)guideWorker.terminate();guideWorker=null;guideReady=null;guideKey='';
  if(guideReject){guideReject(error);guideReject=null;}
  for(const p of guidePending.values()){p.cleanup();p.reject(error);}guidePending.clear();
 }
 function startGuide(key){
  if(guideReady&&guideKey===key)return guideReady;
  stopGuide();guideKey=key;const epoch=++guideEpoch;const w=guideWorker=new Worker(new URL('worker.mjs',document.baseURI),{type:'module'});
  let resolveReady;guideReady=new Promise((res,rej)=>{resolveReady=res;guideReject=rej;});
  const fail=message=>{if(epoch===guideEpoch&&w===guideWorker)stopGuide(new Error(message||'Guide indisponible.'));};
  w.onmessage=({data:m})=>{
   if(epoch!==guideEpoch||w!==guideWorker)return;
   if(m?.type==='ready'){guideReject=null;resolveReady();return;}
   if(m?.type==='fatal'){fail(m.error);return;}
   // Guide calls do not change the stored proof cache. In particular, never
   // overwrite a more recent snapshot emitted by the main calculation.
   if(m?.type==='result'){const p=guidePending.get(m.id);if(!p)return;guidePending.delete(m.id);p.cleanup();p.resolve({ok:m.result.status>=200&&m.result.status<300,status:m.result.status,json:async()=>m.result.body});if(!guidePending.size)guideIdle=setTimeout(()=>stopGuide(),20000);}
  };
  w.onerror=()=>fail('Le guide n’a pas pu démarrer.');w.onmessageerror=()=>fail('Le guide a été interrompu.');
  w.postMessage({type:'init',cache:stored});return guideReady;
 }
 async function guideRequest(payload,generation,signal,key){
  clearTimeout(guideIdle);await startGuide(key);if(signal?.aborted)throw abortError();
  return new Promise((resolve,reject)=>{const id=++next;const onAbort=()=>{if(guidePending.has(id))stopGuide();};const cleanup=()=>signal?.removeEventListener('abort',onAbort);guidePending.set(id,{resolve,reject,cleanup});signal?.addEventListener('abort',onAbort,{once:true});if(signal?.aborted){onAbort();return;}guideWorker.postMessage({type:'request',id,generation,payload});});
 }
 function guideCanRunSeparately(key){
  if(guideReady&&guideKey===key)return true;
  // On-demand concurrency is conservatively limited to devices explicitly
  // reporting at least 8 GB of memory and four logical CPUs. Safari's unknown
  // memory, older phones and other low-capacity devices stay single-worker.
  if((navigator.hardwareConcurrency||0)<4||!Number.isFinite(navigator.deviceMemory)||navigator.deviceMemory<8)return false;
  return !!stored&&Array.from(pending.values()).some(p=>p.action==='joint'||p.action==='recover');
 }
 function cancel(){if(guideWorker)stopGuide();if(!pending.size)return;if(worker)worker.terminate();worker=null;ready=null;workerEpoch++;for(const p of pending.values()){p.cleanup();p.reject(abortError());}pending.clear();progress.clear();}
 function start(){if(ready)return ready;const epoch=++workerEpoch;worker=new Worker(new URL('worker.mjs',document.baseURI),{type:'module'});const w=worker;
  ready=new Promise((res,rej)=>{readyResolve=res;readyReject=rej;});
  w.onmessage=({data:m})=>{if(epoch!==workerEpoch||w!==worker)return;
   if(m?.type==='ready'){readyResolve();return;}
   if(m?.type==='fatal'){fail(m.error);return;}
   if(m?.type==='progress'){if(!pending.has(m.id))return;progress.set(m.generation,m.value);if(progress.size>16)progress.delete(progress.keys().next().value);persist(m.cache);return;}
   if(m?.type==='result'){const p=pending.get(m.id);if(!p)return;pending.delete(m.id);progress.delete(m.generation);p.cleanup();persist(m.cache);p.resolve({ok:m.result.status>=200&&m.result.status<300,status:m.result.status,json:async()=>m.result.body});}
  };
  function fail(message){if(epoch!==workerEpoch||w!==worker)return;const error=new Error(message||'Impossible de charger le moteur de calcul.');readyReject(error);for(const p of pending.values()){p.cleanup();p.reject(error);}pending.clear();worker.terminate();worker=null;ready=null;progress.clear();}
  w.onerror=()=>fail('Le moteur de calcul n’a pas pu démarrer. Recharge la page.');w.onmessageerror=()=>fail('Le moteur de calcul a été interrompu.');
  restored.then(()=>{if(epoch===workerEpoch&&w===worker)w.postMessage({type:'init',cache:stored});});return ready;
 }
 const reply=(body,status=200)=>({ok:status>=200&&status<300,status,json:async()=>body});
 window.apiFetch=async function(path,options={}){
  const url=new URL(path,document.baseURI);const action=url.pathname.split('/').pop();const p=url.searchParams;const generation=Number(p.get('generation')||0);const signal=options.signal;
  if(action==='progress')return reply(progress.get(generation)||{});
  if(action==='cancel'){cancel();return reply({});}
  if(!['combination','joint','recover','guide','scan'].includes(action))return reply({error:'Opération inconnue.'},404);
  if(signal?.aborted)throw abortError();
  const payload={action,n:p.get('n')||'',s:p.get('s')||'',deep:p.get('deep')==='1'};
  if(action==='guide'){
   payload.target=Number(p.get('target')||0);try{payload.observed=JSON.parse(p.get('observed')||'[]');}catch(_){return reply({error:'Observation invalide.'},400);}
   const key=JSON.stringify([payload.n,payload.s,payload.target]);
   if(guideCanRunSeparately(key)){
    try{return await guideRequest(payload,generation,signal,key);}catch(e){if(e.name==='AbortError'||signal?.aborted)throw e;/* normal worker fallback */}
   }
  }
  await start();if(signal?.aborted)throw abortError();
  return new Promise((resolve,reject)=>{const id=++next;const onAbort=()=>{if(pending.has(id))cancel();};const cleanup=()=>signal?.removeEventListener('abort',onAbort);pending.set(id,{resolve,reject,cleanup,action});signal?.addEventListener('abort',onAbort,{once:true});if(signal?.aborted){onAbort();return;}worker.postMessage({type:'request',id,generation,payload});});
 };
 // Warm up the local runtime as soon as the page is opened; typing before
 // initialization does not unnecessarily restart it. User input cancels
 // any genuinely active old request by terminating the Worker.
 start().catch(()=>{});
 if('serviceWorker'in navigator&&location.protocol!=='file:')window.addEventListener('load',()=>navigator.serviceWorker.register('./sw.js',{scope:'./'}).catch(()=>{}));
})();
