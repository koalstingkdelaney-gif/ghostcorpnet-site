/* GhostCorp admin PWA shell. Never cache authenticated or cross-origin traffic. */
"use strict";
var CACHE="ghostcorp-admin-shell-v3";
var SHELL=["./index.html","./manifest.webmanifest","./assets/admin-icon-192.png","./assets/admin-icon-512.png"];

self.addEventListener("install",function(event){
  event.waitUntil(caches.open(CACHE).then(function(cache){return cache.addAll(SHELL);}).then(function(){return self.skipWaiting();}));
});
self.addEventListener("activate",function(event){
  event.waitUntil(caches.keys().then(function(keys){
    return Promise.all(keys.map(function(key){return key!==CACHE?caches.delete(key):Promise.resolve();}));
  }).then(function(){return self.clients.claim();}));
});
self.addEventListener("fetch",function(event){
  var request=event.request;
  if(request.method!=="GET")return;
  var url=new URL(request.url);
  if(url.origin!==self.location.origin)return;
  if(url.search||url.pathname.indexOf("/admin")!==-1)return;
  if(request.mode==="navigate"){
    event.respondWith(fetch(request).then(function(response){
      if(response.ok){var copy=response.clone();caches.open(CACHE).then(function(cache){cache.put("./index.html",copy);});}
      return response;
    }).catch(function(){return caches.match("./index.html");}));
    return;
  }
  if(SHELL.indexOf(url.pathname.slice(url.pathname.lastIndexOf("/admin-app/")+1))!==-1||url.pathname.indexOf("/admin-app/")!==-1){
    event.respondWith(caches.match(request).then(function(cached){
      var network=fetch(request).then(function(response){
        if(response.ok){var copy=response.clone();caches.open(CACHE).then(function(cache){cache.put(request,copy);});}
        return response;
      });
      return cached||network;
    }));
  }
});
