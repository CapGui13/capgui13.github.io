/* Own-scope cache only; no unrelated GitHub Pages app is touched. */
const VERSION='maniements-static-20270102-123-fallback-proof';
const PREFIX='maniements:'+self.registration.scope+':';
const CACHE=PREFIX+VERSION;
const ASSETS=['./','./index.html','./design.css','./transport.js','./rank-scan.js','./spot-alerts.js','./boundary-alerts.js','./safety-conditions.js','./ui-work.js','./worker.mjs','./engine.py','./rust-fast/preview.js','./rust-fast/worker.mjs','./rust-fast/suit_combination_web.js','./rust-fast/suit_combination_web_bg.wasm','./manifest.webmanifest','./icon.svg','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./runtime/pyodide.mjs','./runtime/pyodide.js','./runtime/pyodide.asm.js','./runtime/pyodide.asm.wasm','./runtime/python_stdlib.zip','./runtime/pyodide-lock.json'];
const assetURLs=ASSETS.map(p=>new URL(p,self.registration.scope).href);
const allowed=new Set(assetURLs);
const runtimePrefix=new URL('./runtime/',self.registration.scope).href;

// Install only after a complete offline snapshot, bypassing the HTTP cache.
self.addEventListener('install',event=>event.waitUntil((async()=>{
 const cache=await caches.open(CACHE);
 await cache.addAll(assetURLs.map(url=>new Request(url,{cache:'reload'})));
 await self.skipWaiting();
})()));

self.addEventListener('activate',event=>event.waitUntil((async()=>{
 const keys=await caches.keys();
 await Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k)));
 await self.clients.claim();
})()));

function cacheKey(request){
 const url=new URL(request.url);
 url.search='';url.hash='';
 return allowed.has(url.href)||url.href===new URL('./rank-scan-v1.bin',self.registration.scope).href||url.href===new URL('./rank-scan-v3.bin',self.registration.scope).href||url.href===new URL('./rank-scan-v2.bin',self.registration.scope).href||url.href===new URL('./rank-proofs-v3-fallback.json',self.registration.scope).href||url.href===new URL('./rank-proofs-v1.json',self.registration.scope).href?url.href:null;
}

async function fresh(request,key){
 const cache=await caches.open(CACHE);
 try{
  // The page and application sources must never be served cache-first online.
  const response=await fetch(request,{cache:'no-store'});
  if(response.ok){
   try{await cache.put(key,response.clone());}catch(_){}
   return response;
  }
  if(response.status>=500)return (await cache.match(key))||response;
  return response;
 }catch(error){
  const hit=await cache.match(key);
  if(hit)return hit;
  throw error;
 }
}

async function runtime(request,key){
 const cache=await caches.open(CACHE);
 const hit=await cache.match(key);
 return hit||fresh(request,key);
}

self.addEventListener('fetch',event=>{
 const request=event.request;
 if(request.method!=='GET'||request.headers.has('range'))return;
 const key=cacheKey(request);
 if(!key)return;
 event.respondWith((key.startsWith(runtimePrefix)||/\/rank-(?:scan-v[123]\.bin|proofs-(?:v1|v3-fallback)\.json)$/.test(key))?runtime(request,key):fresh(request,key));
});
