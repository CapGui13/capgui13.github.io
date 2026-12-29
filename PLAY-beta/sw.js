/* Retirement of the former beta only. The production worker and local player data remain untouched. */
const path = new URL(self.registration.scope).pathname;
const retiring = path === '/play2/' || path === '/PLAY-beta/';
self.addEventListener('install', event => { if (retiring) event.waitUntil(self.skipWaiting()); });
self.addEventListener('activate', event => {
  if (retiring) event.waitUntil((async () => {
    await self.clients.claim();
    await self.registration.unregister();
  })());
});
