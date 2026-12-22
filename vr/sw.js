/* Shared GhostCorp VR + Owner Action Center PWA worker.
 * The Pages build injects a unique cache version for every deployed commit.
 * Private API/auth requests and the remote build marker are never cached.
 */
const VERSION="ghostcorp-vr-dev";
const PRECACHE=[
  "./",
  "./index.html",
  "./chat.html",
  "./action-center.html",
  "./project-board.html",
  "./manifest.webmanifest",
  "./owner-app.webmanifest",
  "./owner-app-version.json",
  "./icon.svg"
];

self.addEventListener("install",event=>{
  event.waitUntil(
    caches.open(VERSION)
      .then(cache=>cache.addAll(PRECACHE))
      .then(()=>self.skipWaiting())
  );
});

self.addEventListener("activate",event=>{
  event.waitUntil(
    caches.keys()
      .then(keys=>Promise.all(
        keys.filter(key=>key.startsWith("ghostcorp-vr-")&&key!==VERSION)
          .map(key=>caches.delete(key))
      ))
      .then(()=>self.clients.claim())
  );
});

self.addEventListener("message",event=>{
  if(event.data==="SKIP_WAITING")self.skipWaiting();
});

self.addEventListener("fetch",event=>{
  const request=event.request;
  if(request.method!=="GET")return;
  const url=new URL(request.url);
  if(url.origin!==self.location.origin)return;

  // Never store owner data, session endpoints, or the release/version signal.
  if(
    url.pathname.startsWith("/api/") ||
    url.pathname.startsWith("/auth/") ||
    url.pathname.endsWith("/owner-app-version.json") ||
    request.cache==="no-store"
  )return;

  // Always ask the network first for navigations and app entry/config files.
  const isAppDocument=request.mode==="navigate" ||
    url.pathname.endsWith(".html") ||
    url.pathname.endsWith(".webmanifest");
  if(isAppDocument){
    event.respondWith(
      fetch(request,{cache:"no-store"}).then(response=>{
        if(response.ok){
          const copy=response.clone();
          caches.open(VERSION).then(cache=>cache.put(request,copy));
        }
        return response;
      }).catch(()=>caches.match(request).then(hit=>
        hit || caches.match(url.pathname.endsWith("action-center.html")?"./action-center.html":"./index.html")
      ))
    );
    return;
  }

  // Static icons/scripts may use the current deployment cache, with background refresh.
  const cacheable=url.origin===self.location.origin ||
    (/cdn\.jsdelivr\.net$/.test(url.hostname)&&request.destination==="script");
  if(!cacheable)return;
  event.respondWith(caches.match(request).then(cached=>{
    const network=fetch(request).then(response=>{
      if(response.ok&&(response.type==="basic"||response.type==="cors")){
        caches.open(VERSION).then(cache=>cache.put(request,response.clone()));
      }
      return response;
    });
    return cached || network;
  }));
});
