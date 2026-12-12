# Avance con dron: lectura de una nube PLY, alineación por pares de puntos y detección de piezas montadas
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
GEN=r"""
async () => {
  const api = window.__mtViewerApi, us = window.__mtUnidadesTodas();
  // nube sintética: puntos sobre la superficie de la mitad de las piezas, en coordenadas «de campo» (Z arriba y desplazadas como UTM)
  const pts = [], toCampo = (p) => [p[0] + 584000.123, -p[2] + 2105000.456, p[1] + 2150.5];   // inversa de Z arriba + traslado
  const montadas = us.filter((u, i) => i % 2 === 0);
  montadas.forEach((u) => { const b = api.boxLocal(u.ids); if (!b) return; for (let k = 0; k < 400; k++) { const p = [b[0] + Math.random() * (b[3] - b[0]), b[1] + Math.random() * (b[4] - b[1]), b[2] + Math.random() * (b[5] - b[2])]; const f = Math.floor(Math.random() * 3); p[f] = Math.random() < .5 ? b[f] : b[f + 3]; pts.push(toCampo(p)); } });
  const head = 'ply\nformat binary_little_endian 1.0\nelement vertex ' + pts.length + '\nproperty double x\nproperty double y\nproperty double z\nproperty uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n';
  const buf = new ArrayBuffer(pts.length * 27), dv = new DataView(buf);
  pts.forEach((p, i) => { const o = i * 27; dv.setFloat64(o, p[0], true); dv.setFloat64(o + 8, p[1], true); dv.setFloat64(o + 16, p[2], true); dv.setUint8(o + 24, 200); dv.setUint8(o + 25, 120); dv.setUint8(o + 26, 60); });
  const f = new File([new TextEncoder().encode(head), buf], 'vuelo_prueba.ply');
  window.__dronAbrir(); await window.__dronCargar(f);
  // pares conocidos: 4 esquinas de piezas (nube → modelo)
  const D = window.__dron; D.pares = montadas.slice(0, 4).map((u) => { const b = api.boxLocal(u.ids); const m = [b[0], b[1], b[2]]; return [toCampo(m), m]; });
  document.querySelector('#drP [data-a=calc]').disabled = false; document.querySelector('#drP [data-a=calc]').click();
  document.querySelector('#drP [data-a=det]').click();
  await new Promise(r => setTimeout(r, 1500));
  const set = new Set(montadas.map(u => u.uid)); const conf = { tp: 0, fp: 0, fn: 0, tn: 0, dudReal: 0, dudFalso: 0 }; D.res.forEach((r, uid) => { const real = set.has(uid); if (r.est === 'det') { if (real) conf.tp++; else { conf.fp++; (conf.fpm = conf.fpm || []).push(r.u.mark + ':' + r.n + ':' + api.boxLocal(r.u.ids).map(v=>v.toFixed(1)).join('/')); } } else if (r.est === 'dud') real ? conf.dudReal++ : conf.dudFalso++; else real ? conf.fn++ : conf.tn++; });
  return { conf, unidades: us.length, montadasNube: montadas.length, puntos: pts.length, cnt: D.cnt, msg: document.querySelector('#drP .dr-msg').textContent, M: D.M.map(v => +v.toFixed(3)) };
}
"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle); login(pg); abrir(pg)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    r=pg.evaluate(GEN)
    print('piezas reales detectadas:', r['conf']['tp'], 'de', r['montadasNube'], '· no detectadas por error:', r['conf']['fn'])
    print('error de alineación (traslado recuperado):', r['M'][3], r['M'][7], r['M'][11])
    print('errors', errs)
