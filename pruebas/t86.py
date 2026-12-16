# Modelo ya procesado guardado en el equipo: la segunda vez que se abre el mismo IFC no se triangula (se carga la malla directo)
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
import time
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg)
    t0=time.time(); abrir(pg); 
    info = lambda: pg.evaluate("({ cache: !!window.__geoDesdeCache, indice: !!window.__indiceDesdeCache, ensambles: window.ifcIndex.assemblies.size, partes: window.ifcIndex.parts.size, marcas: window.ifcIndex.markToExpressIds.size, modelo: __mtViewerApi.hasModel(), piezas: __mtViewerApi.allIds().length, caja: __mtViewerApi.modelBox() && __mtViewerApi.modelBox().map(v => +v.toFixed(2)) })")
    a = info(); print('1a vez:', a)
    pg.wait_for_timeout(3000)
    print('guardado:', pg.evaluate("window.__geoCache.info()"))
    pg.reload(); pg.wait_for_timeout(4000)
    abrir(pg); b2 = info(); print('2a vez (tras recargar):', b2)
    print('misma malla e índice:', all(a[k] == b2[k] for k in ['piezas', 'caja', 'ensambles', 'partes', 'marcas']))
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    print('colores en Montaje tras cargar de la copia:', pg.evaluate("(() => { const A = __mtViewerApi; let s = 0; A.allIds().forEach(id => { const x = A.stateOf(id); if (x && x.state === 1) s++; }); return s; })()"))
    pg.click('#wsBtn'); pg.wait_for_timeout(800); print('menú:', pg.text_content('#cacheLbl'))
    pg.click('#cacheLibrar'); pg.wait_for_timeout(800); print('tras liberar:', pg.evaluate("window.__geoCache.info()"), pg.text_content('#cacheLbl'))
    print('errors', errs)
