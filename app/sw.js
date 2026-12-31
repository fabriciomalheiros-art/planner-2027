// service worker do Meu 2027: guarda o app para abrir sem internet
const CACHE = 'meu2027-2027.2';
const PRE = ["./", "fonts/InstrumentSerif-latin-ext.woff2", "fonts/InstrumentSerif-latin.woff2", "fonts/Inter-latin-ext.woff2", "fonts/Inter-latin.woff2", "fonts/Montserrat-latin-ext.woff2", "fonts/Montserrat-latin.woff2", "fonts/fonts.css", "icones/icone-192.png", "icones/icone-512.png", "index.html", "manifest.webmanifest"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(PRE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  if (r.mode === 'navigate') {
    e.respondWith(fetch(r).then(res => { const c = res.clone(); caches.open(CACHE).then(k => k.put('./', c)); return res; }).catch(() => caches.match('./')));
    return;
  }
  e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => {
    if (res.ok && res.type === 'basic') { const c = res.clone(); caches.open(CACHE).then(k => k.put(r, c)); }
    return res;
  })));
});
