/* Own-scope cache only; no unrelated GitHub Pages app is touched. */
const VERSION='maniements-static-20261228-38-ardoise';
const PREFIX='maniements:'+self.registration.scope+':';const CACHE=PREFIX+VERSION;
const ASSETS=['./','./index.html','./design.css','./transport.js','./worker.mjs','./engine.py','./manifest.webmanifest','./icon.svg','./icon-192.png','./icon-512.png','./apple-touch-icon.png','./runtime/pyodide.mjs','./runtime/pyodide.js','./runtime/pyodide.asm.js','./runtime/pyodide.asm.wasm','./runtime/python_stdlib.zip','./runtime/pyodide-lock.json'];
const allowed=new Set(ASSETS.map(p=>new URL(p,self.registration.scope).href));
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS))));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith(PREFIX)&&k!==CACHE).map(k=>caches.delete(k))))));
self.addEventListener('fetch',event=>{const r=event.request;if(r.method!=='GET'||!allowed.has(r.url))return;event.respondWith(caches.open(CACHE).then(async c=>{const hit=await c.match(r);return hit||fetch(r);}));});
