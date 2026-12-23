/* Guarda o caderno no aparelho na primeira visita e depois abre sempre dali, com ou sem internet. Uma versão nova é baixada por trás e vale na próxima abertura. */
const NOME = 'caderno-10538ebb46d8', ARQS = ['./', 'manifest.webmanifest', 'icone-192.png', 'icone-512.png', 'icone-mascara.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(NOME).then(c => c.addAll(ARQS.map(a => new Request(a, { cache: 'reload' })))).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(L => Promise.all(L.filter(n => n.startsWith('caderno-') && n !== NOME).map(n => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith(caches.open(NOME).then(async c => await c.match(e.request.mode === 'navigate' ? './' : e.request, { ignoreSearch: true }) || fetch(e.request)));
});
