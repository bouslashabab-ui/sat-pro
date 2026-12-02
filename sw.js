// سات برو — offline support. Bump CACHE on every deploy that changes core files.
const CACHE = 'satpro-v2';
const CORE = [
  './', 'index.html', 'table.html', 'manifest.webmanifest',
  'icon-192.png', 'icon-512.png', 'icon-512-maskable.png',
  'data/index.json', 'data/changes.json', 'data/sdx_template.json',
  'data/sat_7w.json', 'data/sat_26e.json', 'data/sat_25_5e.json',
  'data/sat_13e.json', 'data/sat_19_2e.json', 'data/sat_42e.json', 'data/sat_52_5e.json'
];
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  const u = new URL(e.request.url);
  if (u.origin !== location.origin) return;
  const isData = u.pathname.includes('/data/');
  const isDoc = e.request.mode === 'navigate' || u.pathname.endsWith('.html') || u.pathname.endsWith('/');
  if (isData || isDoc) {
    // network first: fresh channel data and pages, cache as offline fallback
    e.respondWith(fetch(e.request).then(r => {
      const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); return r;
    }).catch(() => caches.match(e.request).then(m => m || caches.match('index.html'))));
  } else {
    // cache first for static files (icons, downloads)
    e.respondWith(caches.match(e.request).then(m => m || fetch(e.request).then(r => {
      const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); return r;
    })));
  }
});
