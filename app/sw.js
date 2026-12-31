// service worker do Meu 2027: guarda o app para abrir sem internet
const CACHE = 'meu2027-2027.1';
const PRE = ["./", "fonts/InstrumentSerif-latin-ext.woff2", "fonts/InstrumentSerif-latin.woff2", "fonts/Inter-latin-ext.woff2", "fonts/Inter-latin.woff2", "fonts/Montserrat-latin-ext.woff2", "fonts/Montserrat-latin.woff2", "fonts/fonts.css", "icones/icone-192.png", "icones/icone-512.png", "img/conquistas/medalha-100-dias.webp", "img/conquistas/medalha-30-dias.webp", "img/conquistas/medalha-7-dias.webp", "img/conquistas/trofeu.webp", "img/fundo.jpg", "img/objetos/bola-futebol.webp", "img/objetos/halter.webp", "img/objetos/oculos-natacao.webp", "img/objetos/tenis-corrida.webp", "img/pico.jpg", "img/sonhos/apartamento-novo.webp", "img/sonhos/casa-alto-padrao.webp", "img/sonhos/escritorio-empresa.webp", "img/sonhos/europa.webp", "img/sonhos/parque-orlando.webp", "img/video/fundo-poster.webp", "index.html", "manifest.webmanifest"];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(PRE)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin || r.headers.has('range')) return;
  if (r.mode === 'navigate') {
    e.respondWith(fetch(r).then(res => { const c = res.clone(); caches.open(CACHE).then(k => k.put('./', c)); return res; }).catch(() => caches.match('./')));
    return;
  }
  e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(res => {
    if (res.ok && res.type === 'basic' && !r.url.endsWith('.mp4')) { const c = res.clone(); caches.open(CACHE).then(k => k.put(r, c)); }
    return res;
  })));
});
