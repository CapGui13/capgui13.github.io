/* Legacy PLAY-beta scope only. Keep live pages running; never navigate clients
   or delete existing application caches. New navigations use the public alias. */
const legacyScope = new URL(self.registration.scope);
const enabled = legacyScope.pathname === '/PLAY-beta/';
self.addEventListener('install', event => { if(enabled) event.waitUntil(self.skipWaiting()); });
self.addEventListener('activate', event => { if(enabled) event.waitUntil(self.clients.claim()); });
async function oldCache(request) {
  for(const name of (await caches.keys()).filter(n=>n.startsWith('play-beta-'))) {
    const response=await (await caches.open(name)).match(request);
    if(response) return response;
  }
  return null;
}
self.addEventListener('fetch', event => {
  const request=event.request,u=new URL(request.url);
  if(!enabled || request.method!=='GET'||u.origin!==legacyScope.origin||!u.pathname.startsWith(legacyScope.pathname))return;
  const rest=u.pathname.slice(legacyScope.pathname.length);
  if(rest==='sw.js')return;
  if(request.mode==='navigate'&&['','index.html','solo.html'].includes(rest)) {
    event.respondWith((async()=>{try{const response=await fetch(request,{cache:'no-store'});if(response.ok)return response;}catch(_){}return await oldCache(request)||await oldCache(new URL(rest||'index.html',legacyScope).href)||Response.error();})());
  } else {
    event.respondWith((async()=>{const cached=await oldCache(request);if(cached)return cached;const target=new URL('/play2/'+rest,legacyScope.origin);target.search=u.search;return fetch(target.href);})());
  }
});
