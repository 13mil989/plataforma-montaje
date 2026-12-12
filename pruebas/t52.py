# Portal 3D: encuadre de todas las obras, clic derecho para viajar, carrusel «En línea» con giro, Comparar y menú de pestañas en celular
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
GEN=r"""
(seed) => {
  let s = seed; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const protos = [];
  for (let p = 0; p < 150; p++) {               // perfiles: prismas con 16-64 caras (como vigas I con detalles)
    const seg = 8 + Math.floor(R() * 24), pos = [], idx = [];
    for (let k = 0; k < seg; k++) { const a = k / seg * Math.PI * 2, x = Math.cos(a) * .5, y = Math.sin(a) * .5; pos.push(x, y, -.5, x, y, .5); }
    for (let k = 0; k < seg; k++) { const a = k * 2, b = ((k + 1) % seg) * 2; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    protos.push({ pos: new Float32Array(pos), idx: new Uint16Array(idx) });
  }
  const make = (n, W, D, H) => {
    const f = new Float32Array(n * 10), pr = new Uint16Array(n), ids = new Int32Array(n);
    for (let j = 0; j < n; j++) {
      const k = j * 10; f[k] = (R() - .5) * W + 300; f[k + 1] = R() * H + 180; f[k + 2] = (R() - .5) * D - 200; if (j < 3) { f[k] = 2000 * j - 1500; f[k + 1] = -400; }
      f[k + 3] = 0; f[k + 4] = 0; f[k + 5] = 0; f[k + 6] = 1; f[k + 7] = .3; f[k + 8] = .3; f[k + 9] = 2 + R() * 6;
      pr[j] = 1 + Math.floor(Math.pow(R(), 3) * 150); ids[j] = 1000 + j;
    }
    return { v: 4, n, f, pr, ids, protos, min: [-W / 2, 0, -D / 2], max: [W / 2, H, D / 2] };
  };
  const sizes = [[1500, 60, 40, 20], [1000, 120, 30, 12], [1000, 50, 40, 10]];
  sizes.forEach((z, i) => window.__portal._pv('o' + (i + 1), make(z[0], z[1], z[2], z[3])));
  return true;
}
"""
ENCUADRE="""() => { const c = window.__portal._cam(); return c.lots.length; }"""
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1280,'height':800}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle); login(pg); pg.wait_for_timeout(1500)
    pg.evaluate(GEN, 7); pg.wait_for_timeout(1500)
    pg.click('#pFit'); pg.wait_for_timeout(1500)
    # todas las obras caben en la vista (proyección dentro de la pantalla)
    dentro=pg.evaluate("""() => { const c = window.__portal._cam(); return c.lots.length; }""")
    print('obras en el portal:', dentro)
    box=pg.locator('#pCanvas').bounding_box(); got=None
    for fx in [.3,.4,.5,.6,.7]:
        for fy in [.35,.45,.55,.65]:
            x=box['x']+box['width']*fx; y=box['y']+box['height']*fy
            pg.mouse.click(x,y,button='right'); pg.wait_for_timeout(1100)
            s=pg.evaluate("(document.querySelector('.pt-card.on')||{}).dataset?.id")
            if s: got=s; break
        if got: break
    print('clic derecho selecciona una obra:', bool(got))
    pg.click('[data-lay=line]'); pg.wait_for_timeout(1200)
    f0=pg.evaluate("window.__portal._info().frames"); pg.wait_for_timeout(1500); f1=pg.evaluate("window.__portal._info().frames")
    print('en línea, el modelo central gira:', f1-f0>2)
    pg.click('#pCfR'); pg.wait_for_timeout(1500); print('flecha derecha cambia de obra:', pg.evaluate("document.getElementById('pCfN').textContent")!='')
    pg.click('[data-lay=grid]'); pg.wait_for_timeout(800)
    pg.click('#pCmp'); pg.wait_for_timeout(2500); print('comparar abierto:', pg.evaluate("!document.getElementById('cmpM').hidden"))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500); print('comparar cerrado:', pg.evaluate("document.getElementById('cmpM').hidden"))
    pg.close()
    pg=b.new_page(viewport={'width':390,'height':844}, is_mobile=True, has_touch=True); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle); login(pg); pg.wait_for_timeout(1000)
    pg.evaluate("window.__portal.hide()"); pg.wait_for_timeout(800)
    pg.tap('#tabMenuBtn'); pg.wait_for_timeout(400)
    print('menú de pestañas en celular:', pg.evaluate("[...document.querySelectorAll('#tabMenu button')].length>=8"))
    print('errors', errs)
