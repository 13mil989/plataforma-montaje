/* Plataforma de Montaje · guarda el programa en el equipo para que abra sin señal.
   - La página (index.html): primero la red (así llegan las versiones nuevas); sin red, la última copia.
   - Librerías (vendor/): la copia guardada al instante y se renueva por detrás.
   - Todo lo demás (Supabase, archivos de obra, revisión de versión) pasa directo a la red. */
const BASE = new URL('./', self.location).pathname;
const PRUEBAS = BASE.includes('/beta/');                          // la copia de pruebas guarda aparte
const CACHE = 'plataforma-app-v1' + (PRUEBAS ? '-pruebas' : '');

self.addEventListener('install', (e) => { self.skipWaiting(); });
self.addEventListener('activate', (e) => {
  e.waitUntil((async () => {
    const ks = await caches.keys();
    await Promise.all(ks.filter((k) => k.startsWith('plataforma-app-') && k.endsWith('-pruebas') === PRUEBAS && k !== CACHE).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

function conTiempo(p, ms) { return Promise.race([p, new Promise((_, ko) => setTimeout(() => ko(new Error('timeout')), ms))]); }

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.searchParams.has('nv')) return;                         // revisión de versión nueva: siempre a la red
  const path = url.pathname;
  if (path.startsWith(BASE + 'beta/')) return;                     // la versión de pruebas tiene su propia copia guardada (beta/sw.js)
  const esPagina = req.mode === 'navigate' || path === BASE || path === BASE + 'index.html';
  if (esPagina) {
    e.respondWith((async () => {
      const c = await caches.open(CACHE);
      try {
        const r = await conTiempo(fetch(req), 8000);
        if (r && r.ok) c.put(BASE + 'index.html', r.clone());
        return r;
      } catch (x) {
        return (await c.match(BASE + 'index.html')) || (await c.match(req)) || Response.error();
      }
    })());
    return;
  }
  if (path.startsWith(BASE + 'vendor/')) {
    e.respondWith((async () => {
      const c = await caches.open(CACHE), hit = await c.match(req);
      const red = fetch(req).then((r) => { if (r && r.ok) c.put(req, r.clone()); return r; }).catch(() => null);
      if (hit) { e.waitUntil(red); return hit; }
      return (await red) || Response.error();
    })());
  }
});
