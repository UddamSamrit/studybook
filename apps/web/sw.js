// Studybook service worker. Online only by design: nothing is cached for
// offline study. It exists so the app installs cleanly and shows a clear page, not the browser's
// error, when there is no signal.
const OFFLINE = 'offline.html';
const CACHE = 'studybook-offline-v3';

self.addEventListener('install', (e) => {
  e.waitUntil(
    fetch(OFFLINE, { cache: 'reload' })
      .then((r) => r.blob())
      .then((body) => caches.open(CACHE).then((c) => c.put(OFFLINE, new Response(body, { headers: { 'Content-Type': 'text/html; charset=utf-8' } }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  if (e.request.mode !== 'navigate') return;
  e.respondWith(fetch(e.request).catch(() => caches.match(OFFLINE)));
});
