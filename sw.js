/* Tolera service worker – offline-first app shell, network-first data, cached CDN libraries and Open Food Facts lookups */
const VERSION = 'tolera-v3-2026-12-09';
const SHELL = ['./', './index.html', './analyzer.js', './data.json', './manifest.webmanifest', './icon-192.png', './icon-512.png', './icon-180.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k.startsWith('tolera-') && k !== VERSION).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
async function networkFirst(req, cacheName) {
  const c = await caches.open(cacheName);
  try { const r = await fetch(req); if (r && r.ok) c.put(req, r.clone()); return r; }
  catch (e) { const hit = await c.match(req, { ignoreSearch: req.url.includes('index.html') }); if (hit) return hit; throw e; }
}
async function cacheFirst(req, cacheName) {
  const c = await caches.open(cacheName); const hit = await c.match(req); if (hit) return hit;
  const r = await fetch(req); if (r && (r.ok || r.type === 'opaque')) c.put(req, r.clone()); return r;
}
self.addEventListener('fetch', e => {
  const req = e.request; if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.origin === self.location.origin) {
    if (req.mode === 'navigate') { e.respondWith(networkFirst(req, VERSION).catch(() => caches.match('./index.html'))); return; }
    e.respondWith(networkFirst(req, VERSION)); return;
  }
  if (/(^|\.)cdn\.jsdelivr\.net$|fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) { e.respondWith(cacheFirst(req, 'tolera-lib')); return; }
  if (/openfoodfacts\.(org|net)$/.test(u.hostname)) { e.respondWith(networkFirst(req, 'tolera-off')); return; }
});
