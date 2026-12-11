/* REDWATER service worker: makes the site installable as a real app. Pages are network-first (always the newest build), with the last copy kept for offline. Audio and everything else go straight to the network. */
const CACHE='redwater-shell-v175';
self.addEventListener('install',e=>{self.skipWaiting();});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()));});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  if(r.mode==='navigate'){e.respondWith(fetch(r).then(res=>{const c=res.clone();caches.open(CACHE).then(ch=>ch.put('/',c));return res;}).catch(()=>caches.match('/').then(m=>m||Response.error())));}
});
