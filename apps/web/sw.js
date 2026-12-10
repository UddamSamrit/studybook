const VERSION = 'v6';
const OFFLINE = 'offline.html';
const SHELL = 'studybook-shell-' + VERSION;
const PAGES = 'studybook-pages-' + VERSION;
const MAX_PAGES = 80;
const SHELL_FILES = [
  'public/assets/line.css',
  'public/assets/unit.css',
  'public/assets/unit.js',
  'public/assets/fonts.css',
  'public/fonts/gothic-a1-400-latin.woff2',
  'public/fonts/gothic-a1-500-latin.woff2',
  'public/fonts/gothic-a1-700-latin.woff2',
  'public/fonts/gothic-a1-800-latin.woff2',
  'public/fonts/noto-sans-khmer-khmer.woff2',
  'public/icons/icon.svg',
  'public/icons/icon-192.png',
  'manifest.webmanifest'
];
const PRIVATE = /^\/(?:login|logout)$|^\/it\/assurance(?:\/|$)/i;
const STATIC = /\.(?:css|js|woff2|svg|png|webmanifest)$/;

function plainCopy(res) {
  return res.blob().then((body) => new Response(body, {
    status: 200,
    headers: { 'Content-Type': res.headers.get('Content-Type') || 'text/html; charset=utf-8' }
  }));
}

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(SHELL).then((c) => Promise.all([
      fetch(OFFLINE, { cache: 'reload' }).then(plainCopy).then((r) => c.put(OFFLINE, r)),
      c.addAll(SHELL_FILES).catch(() => {})
    ])).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== SHELL && k !== PAGES).map((k) => caches.delete(k))))
      .then(() => self.registration.navigationPreload && self.registration.navigationPreload.enable())
      .then(() => self.clients.claim())
  );
});

function trim(cache) {
  return cache.keys().then((keys) => keys.length > MAX_PAGES
    ? Promise.all(keys.slice(0, keys.length - MAX_PAGES).map((k) => cache.delete(k))) : null);
}

function page(e) {
  return Promise.resolve(e.preloadResponse)
    .then((r) => r || fetch(e.request))
    .then((res) => {
      if (res && res.ok && !res.redirected) {
        const copy = res.clone();
        e.waitUntil(caches.open(PAGES).then((c) => c.put(e.request, copy).then(() => trim(c))).catch(() => null));
      }
      return res;
    })
    .catch(() => caches.match(e.request, { ignoreSearch: true }).then((hit) => hit || caches.match(OFFLINE)));
}

function asset(e) {
  return caches.match(e.request).then((hit) => {
    const fresh = fetch(e.request).then((res) => {
      if (res.ok && res.status === 200) {
        const copy = res.clone();
        caches.open(SHELL).then((c) => c.put(e.request, copy));
      }
      return res;
    });
    if (hit) {
      e.waitUntil(fresh.catch(() => null));
      return hit;
    }
    return fresh.catch(() => caches.match(e.request, { ignoreSearch: true }));
  });
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (PRIVATE.test(url.pathname)) return;
  if (req.mode === 'navigate') {
    e.respondWith(page(e));
    return;
  }
  if (req.headers.has('range') || /\.mp3$/.test(url.pathname)) return;
  if (STATIC.test(url.pathname)) e.respondWith(asset(e));
});
