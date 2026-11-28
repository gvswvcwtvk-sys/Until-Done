/* Until Done service worker.
   Strategy: stale-while-revalidate for the app shell.
   The app opens instantly from cache (works offline), and a fresh copy is
   fetched in the background so updates appear on the next launch.
   To force an update for everyone, bump VERSION. */
const VERSION = 'v2';
const CACHE = 'until-done-' + VERSION;
const INDEX = './index.html';
const SHELL = [
  './',
  INDEX,
  './manifest.webmanifest',
  './icons/icon.svg',
  './icons/icon-192.png',
  './icons/icon-512.png',
  './icons/icon-maskable-192.png',
  './icons/icon-maskable-512.png',
  './icons/apple-touch-icon.png',
  './icons/favicon-32.png'
];

self.addEventListener('install', e => {
  e.waitUntil(
    caches.open(CACHE)
      .then(c => c.addAll(SHELL.map(u => new Request(u, { cache: 'reload' }))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k.startsWith('until-done-') && k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;

  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const nav = req.mode === 'navigate';
    const key = nav ? INDEX : req;
    const cached = await cache.match(key, { ignoreSearch: nav });

    const update = fetch(req)
      .then(res => {
        // Never cache redirects or errors; a redirected response can't be served to a navigation.
        if (res && res.ok && res.type === 'basic' && !res.redirected) cache.put(key, res.clone());
        return res;
      })
      .catch(() => null);

    if (cached) {
      e.waitUntil(update);
      return cached;
    }
    const res = await update;
    if (res) return res;
    if (nav) {
      const fallback = await cache.match(INDEX);
      if (fallback) return fallback;
    }
    return Response.error();
  })());
});

// Tapping an adhan notification brings the app to the front.
self.addEventListener('notificationclick', e => {
  e.notification.close();
  e.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
      for (const c of list) if ('focus' in c) return c.focus();
      return self.clients.openWindow('./');
    })
  );
});
