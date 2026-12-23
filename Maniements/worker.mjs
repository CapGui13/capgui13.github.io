import {loadPyodide} from './runtime/pyodide.mjs';
// All resources come from this same static directory. The worker accepts
// only structured action messages, never arbitrary Python or JS source.
let runtime, initialized=false;
const post=(m)=>self.postMessage(m);
self.onmessage=async({data:m})=>{
 if(m?.type==='init'&&!initialized){
  try{
   const t=performance.now();runtime=await loadPyodide({indexURL:new URL('./runtime/',import.meta.url).href,stdout:()=>{},stderr:()=>{}});
   const r=await fetch(new URL('./engine.py',import.meta.url));if(!r.ok)throw Error('Moteur introuvable.');runtime.runPython(await r.text());
   runtime.globals.set('_saved_cache',typeof m.cache==='string'?m.cache:'');runtime.runPython('cache_restore(_saved_cache)');runtime.globals.delete('_saved_cache');initialized=true;
   post({type:'ready',seconds:(performance.now()-t)/1000});
  }catch(e){post({type:'fatal',error:'Impossible de charger le moteur de calcul. Réessaie après rechargement.'});}
  return;
 }
 if(m?.type!=='request'||!initialized)return;
 try{
  const t=performance.now();runtime.globals.set('_request_json',JSON.stringify(m.payload));
  runtime.globals.set('_progress_cb',(value,cache)=>post({type:'progress',id:m.id,generation:m.generation,value:JSON.parse(value),cache}));
  const result=JSON.parse(runtime.runPython('web_call(_request_json, _progress_cb)'));
  const cache=runtime.runPython('cache_export()');runtime.globals.delete('_request_json');runtime.globals.delete('_progress_cb');
  post({type:'result',id:m.id,generation:m.generation,result,cache,seconds:(performance.now()-t)/1000});
 }catch(e){post({type:'result',id:m.id,generation:m.generation,result:{status:500,body:{error:'Calcul interrompu. Aucun chiffre estimé.'}}});}
};
