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
    // (V05.04) si la red tarda, se muestra la copia guardada PERO la descarga sigue y se guarda: la próxima vez abre la nueva
    // (antes se abandonaba la descarga y, con conexión lenta, la copia vieja no se renovaba nunca)
    const c0 = caches.open(CACHE);
    const red = fetch(req, { cache: 'no-cache' }).then(async (r) => { if (r && r.ok) { const c = await c0; await c.put(BASE + 'index.html', r.clone()); } return r; });
    e.waitUntil(red.catch(() => {}));
    e.respondWith((async () => {
      const c = await c0;
      try {
        const r = await conTiempo(red, 8000);
        return r.clone();
      } catch (x) {
        return (await c.match(BASE + 'index.html')) || (await c.match(req)) || (await red.catch(() => Response.error()));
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
