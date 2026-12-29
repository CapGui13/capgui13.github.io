// Experimental proof transfer. The reference renderer accepts only
// independently verified witnesses, or falls back to native V82.
window.hybridMetrics=[];
window.hybridDisabled=false;
window.fastRustObjectives=function(north,south,signal){
 if(window.hybridDisabled||signal?.aborted)return Promise.resolve(null);
 return new Promise(resolve=>{
  let worker,done=false,timer;
  const finish=value=>{if(done)return;done=true;clearTimeout(timer);signal?.removeEventListener('abort',cancel);worker?.terminate();resolve(value)};
  const cancel=()=>finish(null);
  try{
   worker=new Worker(new URL('rust-fast/worker.mjs',document.baseURI),{type:'module'});
   timer=setTimeout(cancel,1500);signal?.addEventListener('abort',cancel,{once:true});
   worker.onerror=cancel;worker.onmessageerror=cancel;
   worker.onmessage=({data})=>finish(data?.ok?data:null);
   worker.postMessage({north,south});
  }catch(e){finish(null)}
 });
};
