import {loadPyodide} from './runtime/pyodide.mjs';
// All resources come from this same static directory. The worker accepts
// only structured action messages, never arbitrary Python or JS source.
let runtime, initialized=false, proofsTried=false, disposable=false, reportProgress=true;
// Keep the legacy native fallback and independently verified V3 subset.
async function rankProofFile(name,hash,limit){
 try{
  const c=new AbortController(),timer=setTimeout(()=>c.abort(),1200);
  let bytes;
  try {const r=await fetch(new URL(name,import.meta.url),{signal:c.signal});if(!r.ok)return null;bytes=await r.arrayBuffer();}
  finally{clearTimeout(timer);}
  if(bytes.byteLength>limit)return null;
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).map(x=>x.toString(16).padStart(2,'0')).join('');
  if(digest!==hash)return null;
  const data=JSON.parse(new TextDecoder().decode(bytes));
  return data.version==='rank-proof-v1'&&data.denominator===10400600&&data.curves&&typeof data.curves==='object'?data:null;
 }catch(e){return null;}
}
async function loadRankProofs(){
 if(proofsTried)return;proofsTried=true;
 try{
  const [legacy,extra]=await Promise.all([
   rankProofFile('./rank-proofs-v1.json','5b5670061a8bd31fe29c05a16417b7a91fca215c70d128994c86f9ecba414adf',700000),
   rankProofFile('./rank-proofs-v3-fallback.json','956bec80fe1ecaddb792bcab50e021ffa15ea97a89f632762a0f5db5127bbad7',15000)
  ]);
  if(!legacy&&!extra)return;
  // No supplement may replace a legacy proof, even if a future archive
  // accidentally includes the same signature. Python validates each curve.
  const data={version:'rank-proof-v1',denominator:10400600,curves:{...extra?.curves,...legacy?.curves}};
  runtime.globals.set('_rank_proof_json',JSON.stringify(data));
  try{runtime.runPython('rank_proofs_install(_rank_proof_json)');}finally{runtime.globals.delete('_rank_proof_json');}
 }catch(e){/* optional acceleration, exact on-demand solver remains active */}
}
const post=(m)=>self.postMessage(m);
self.onmessage=async({data:m})=>{
 if(m?.type==='init'&&!initialized){
  try{
   const t=performance.now();disposable=m.disposable===true;reportProgress=!disposable||m.reportProgress===true;runtime=await loadPyodide({indexURL:new URL('./runtime/',import.meta.url).href,stdout:()=>{},stderr:()=>{}});
   const r=await fetch(new URL('./engine.py',import.meta.url));if(!r.ok)throw Error('Moteur introuvable.');runtime.runPython(await r.text());
   runtime.globals.set('_saved_cache',typeof m.cache==='string'?m.cache:'');runtime.runPython('cache_restore(_saved_cache)');runtime.globals.delete('_saved_cache');initialized=true;
   post({type:'ready',seconds:(performance.now()-t)/1000});
  }catch(e){post({type:'fatal',error:'Impossible de charger le moteur de calcul. Réessaie après rechargement.'});}
  return;
 }
 if(m?.type!=='request'||!initialized)return;
 try{
  const t=performance.now();if(m.payload?.action==='scan'&&m.payload?.objectives_only===true)await loadRankProofs();runtime.globals.set('_request_json',JSON.stringify(m.payload));
  if(reportProgress)runtime.globals.set('_progress_cb',(value,cache)=>post({type:'progress',id:m.id,generation:m.generation,value:JSON.parse(value),...(!disposable?{cache}:{})}));
  const result=JSON.parse(runtime.runPython(reportProgress?'web_call(_request_json, _progress_cb)':'web_call(_request_json)'));
  // Only the foreground worker owns the durable numerical snapshot.
  // Optional jobs' snapshots cannot be merged, so never serialize or send
  // a discarded result cache back to the main thread.
  const cache=disposable?undefined:runtime.runPython('cache_export()');runtime.globals.delete('_request_json');if(reportProgress)runtime.globals.delete('_progress_cb');
  post({type:'result',id:m.id,generation:m.generation,result,...(!disposable?{cache}:{}),seconds:(performance.now()-t)/1000});
 }catch(e){post({type:'result',id:m.id,generation:m.generation,result:{status:500,body:{error:'Calcul interrompu. Aucun chiffre estimé.'}}});}
};
