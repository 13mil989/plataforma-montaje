# Rueda de navegación (tipo Revit): ZOOM, ÓRBITA, DESPLAZAR arrastrando cada sección; REGRESAR vuelve a la vista anterior;
# se personaliza (cambiar la acción de una sección) y se recuerda al recargar
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
import math
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    pg.click('#btnRuedaNav'); pg.wait_for_timeout(400)
    print('rueda visible:', pg.is_visible('.rn-wrap'), '· botón activo:', pg.evaluate("document.getElementById('btnRuedaNav').classList.contains('active-toggle')"))
    cam = lambda: pg.evaluate("(() => { const {camera, controls} = __vzDbg(); return [camera.position.toArray(), controls.target.toArray(), camera.position.distanceTo(controls.target)]; })()")
    def arrastra(k, dx, dy):
        bb = pg.locator('.rn-wrap [data-k=%s]' % k).bounding_box(); x, y = bb['x'] + bb['width']/2, bb['y'] + bb['height']/2
        pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + dx, y + dy, steps=8); pg.mouse.up(); pg.wait_for_timeout(700)
    c0 = cam(); arrastra('cArr', 0, -60); c1 = cam(); print('ZOOM (arrastrar arriba): distancia', round(c0[2],1), '→', round(c1[2],1))
    arrastra('aArr', 80, 0); c2 = cam(); print('ÓRBITA: cámara se movió', round(math.dist(c1[0], c2[0]),1), 'm · centro igual', math.dist(c1[1], c2[1]) < 1e-3)
    arrastra('aAba', 60, 30); c3 = cam(); print('DESPLAZAR: centro se movió', round(math.dist(c2[1], c3[1]),2), 'm')
    pg.wait_for_timeout(600)
    bb = pg.locator('.rn-wrap [data-k=cAba]').bounding_box(); pg.mouse.click(bb['x'] + bb['width']/2, bb['y'] + bb['height']/2); pg.wait_for_timeout(900)
    c4 = cam(); print('REGRESAR: vuelve a la vista anterior', math.dist(c4[0], c2[0]) < 0.05, '· historial', pg.evaluate("__ruedaNavDbg().hist"))
    # personalizar: el aro derecho pasa a ENCUADRAR
    pg.click('.rn-menu'); pg.wait_for_timeout(300); pg.select_option('.rn-pop select[data-s=aDer]', 'encuadrar'); pg.click('.rn-pop [data-a=ok]'); pg.wait_for_timeout(300)
    print('aro derecho ahora:', pg.evaluate("document.querySelector('.rn-wrap [data-k=aDer]').getAttribute('aria-label')"))
    pg.screenshot(path='/tmp/t87.png')
    pg.reload(); pg.wait_for_timeout(3000); abrir(pg); pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1000)
    print('tras recargar: visible', pg.is_visible('.rn-wrap'), '· aro derecho', pg.evaluate("document.querySelector('.rn-wrap [data-k=aDer]').getAttribute('aria-label')"))
    pg.keyboard.press('Shift+W'); pg.wait_for_timeout(300); print('Shift+W la oculta:', not pg.is_visible('.rn-wrap'))
    print('errors', errs)
