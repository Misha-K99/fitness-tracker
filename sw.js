// Offline-Cache: App-Dateien werden gespeichert, damit die App auch ohne Netz startet.
const CACHE = 'ft-v10';
const FILES = ['./', './index.html', './manifest.json', './icon-180.png', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  // Netz zuerst (damit Updates ankommen), sonst Cache.
  const same = new URL(e.request.url).origin === location.origin;
  // no-cache: immer beim Server nachfragen, ob es eine neue Version gibt (sonst bis zu 10 Min. alte Dateien).
  e.respondWith(fetch(e.request, same ? {cache: 'no-cache'} : {}).then(r => {
    if (r.ok && (new URL(e.request.url).origin === location.origin)) { const c = r.clone(); caches.open(CACHE).then(x => x.put(e.request, c)); }
    return r;
  }).catch(() => caches.match(e.request).then(r => r || caches.match('./index.html'))));
});
