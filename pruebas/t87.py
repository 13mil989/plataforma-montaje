# Rueda de herramientas (tipo Revit): N la abre en la posición del ratón; centro Pieza / Ensamble; 7 botones con herramientas de la barra;
# clic usa la herramienta (las listas muestran sus opciones); clic derecho la cambia por cualquier herramienta; se recuerda; Esc la cierra
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    r = pg.evaluate("(() => { const r = __vzDbg().canvas.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    mx, my = r[0] + 300, r[1] + 250
    pg.mouse.move(mx, my); pg.keyboard.press('n'); pg.wait_for_timeout(400)
    bb = pg.locator('.rn-wrap').bounding_box()
    print('N la abre en el ratón:', pg.is_visible('.rn-wrap'), '· centro', [round(bb['x'] + bb['width']/2), round(bb['y'] + bb['height']/2)], 'vs ratón', [round(mx), round(my)])
    print('botones:', pg.evaluate("[...document.querySelectorAll('.rn-wrap [data-i]')].map(e => e.getAttribute('aria-label'))"))
    print('sin recuadro:', pg.evaluate("!document.querySelector('.rn-marco')"))
    pg.click('.rn-wrap [data-m=part]'); pg.wait_for_timeout(200)
    print('centro → Pieza:', pg.evaluate("__mtViewerApi.getSelMode()"), '· botón Pieza activo', pg.evaluate("document.getElementById('btnModePart').classList.contains('active-mode')"))
    pg.click('.rn-wrap [data-m=assembly]'); pg.wait_for_timeout(200); print('centro → Ensamble:', pg.evaluate("__mtViewerApi.getSelMode()"))
    # Fantasma (botón 6) se usa y la rueda se cierra
    x0 = pg.evaluate("window.montajeState.xray"); pg.click('.rn-wrap [data-i=\"5\"]'); pg.wait_for_timeout(500)
    print('Fantasma desde la rueda:', x0, '→', pg.evaluate("window.montajeState.xray"), '· rueda cerrada', not pg.is_visible('.rn-wrap'))
    # Vistas (lista) muestra opciones
    pg.mouse.move(mx, my); pg.keyboard.press('n'); pg.wait_for_timeout(300); pg.click('.rn-wrap [data-i=\"0\"]'); pg.wait_for_timeout(300)
    print('Vistas muestra opciones:', pg.evaluate("[...document.querySelectorAll('.rn-pop [data-v]')].map(b => b.textContent).slice(0, 4)"))
    c0 = pg.evaluate("__vzDbg().camera.position.toArray()"); pg.click('.rn-pop [data-v=top]'); pg.wait_for_timeout(900)
    print('vista superior aplicada:', c0 != pg.evaluate("__vzDbg().camera.position.toArray()"), '· rueda cerrada', not pg.is_visible('.rn-wrap'))
    # personalizar: clic derecho en el botón 2 → Rejilla
    pg.mouse.move(mx, my); pg.keyboard.press('n'); pg.wait_for_timeout(300)
    pg.click('.rn-wrap [data-i=\"1\"]', button='right'); pg.wait_for_timeout(300)
    n = pg.evaluate("document.querySelectorAll('.rn-pop [data-k]').length"); pg.fill('.rn-pop input', 'rejilla'); pg.wait_for_timeout(200)
    pg.click('.rn-pop [data-k=btnToggleGrid]'); pg.wait_for_timeout(300)
    print('herramientas para elegir:', n, '· botón 2 ahora:', pg.evaluate("document.querySelector('.rn-wrap [data-i=\"1\"]').getAttribute('aria-label')"))
    pg.screenshot(path='/tmp/t87.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200); print('Esc la cierra:', not pg.is_visible('.rn-wrap'))
    pg.reload(); pg.wait_for_timeout(3000); abrir(pg); pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1000)
    pg.mouse.move(mx, my); pg.keyboard.press('n'); pg.wait_for_timeout(300)
    print('tras recargar, botón 2:', pg.evaluate("document.querySelector('.rn-wrap [data-i=\"1\"]').getAttribute('aria-label')"))
    print('errors', errs)
