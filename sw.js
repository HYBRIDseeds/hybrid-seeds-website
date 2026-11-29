/* Fotos y Palabras service worker. Lives in /spanish/ and only controls /spanish/ (scope ./).
   On first visit it downloads the app shell + every photo/audio pack, so the app then works with no connection. */
const VERSION='2026.11.28-1649';
const CACHE='fyp-'+VERSION;
const PRECACHE=["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./media/pk00.bin", "./media/pk01.bin", "./media/pk02.bin", "./media/pk03.bin", "./media/pk04.bin", "./media/pk05.bin", "./media/pk06.bin", "./media/pk07.bin", "./media/pk08.bin", "./media/pk09.bin", "./media/pk10.bin", "./media/pk11.bin", "./media/pk12.bin", "./media/pk13.bin", "./media/pk14.bin", "./media/pk15.bin", "./media/pk16.bin", "./media/pk17.bin", "./media/pk18.bin", "./media/pk19.bin", "./media/pk20.bin", "./media/pk21.bin", "./media/pk22.bin", "./media/pk23.bin", "./media/pk24.bin", "./media/pk25.bin", "./media/pk26.bin", "./media/ip00.bin", "./media/ip01.bin", "./media/ip02.bin", "./media/ip03.bin", "./media/ip04.bin", "./media/ip05.bin", "./media/ip06.bin", "./media/ip07.bin", "./media/ip08.bin", "./media/ip09.bin", "./media/ip10.bin", "./media/ip11.bin", "./media/ip12.bin", "./media/ip13.bin", "./media/ip14.bin", "./media/ip15.bin", "./media/ip16.bin", "./media/ip17.bin", "./media/ip18.bin", "./media/ip19.bin", "./media/ip20.bin", "./media/ip21.bin", "./media/ip22.bin", "./media/ip23.bin"];
self.addEventListener('install',e=>{
  e.waitUntil((async()=>{
    const c=await caches.open(CACHE);
    // the page itself must succeed; the media packs are fetched best-effort (the app also fetches any missing one when used)
    await c.addAll(PRECACHE.filter(u=>!u.includes('/media/')));
    await Promise.allSettled(PRECACHE.filter(u=>u.includes('/media/')).map(u=>c.add(u)));
  })());
  self.skipWaiting();
});
self.addEventListener('activate',e=>{
  e.waitUntil((async()=>{
    for(const k of await caches.keys()) if(k.startsWith('fyp-')&&k!==CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});
self.addEventListener('fetch',e=>{
  const r=e.request;
  if(r.method!=='GET') return;
  const u=new URL(r.url);
  if(u.origin!==location.origin) return;
  const isPack=/\/media\/[a-z]{2}\d+\.bin$/.test(u.pathname);
  e.respondWith((async()=>{
    const cached=await caches.match(r,{ignoreSearch:true});
    if(isPack&&cached) return cached;                       // packs never change inside one version: cache first
    try{
      const res=await fetch(r);
      if(res&&res.ok){const copy=res.clone(); caches.open(CACHE).then(c=>c.put(r,copy))}
      return res;
    }catch(err){                                            // offline
      if(cached) return cached;
      if(r.mode==='navigate'){const home=await caches.match('./index.html'); if(home) return home}
      throw err;
    }
  })());
});
