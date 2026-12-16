# Inicio: el panel de obras se ajusta arrastrando su borde (como la pestaña 5), se recuerda y doble clic lo restablece
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ctx.route('**/*', handle); login(pg); pg.wait_for_timeout(2000)
    w=lambda: round(pg.evaluate("document.querySelector('#portal .pt-side').getBoundingClientRect().width"))
    cv=lambda: round(pg.evaluate("document.getElementById('pView').getBoundingClientRect().width"))
    print('portal visible:', pg.is_visible('#pGrip'), '· panel', w(), '· vista', cv())
    gb=pg.locator('#pGrip').bounding_box(); x=gb['x']+gb['width']/2; y=gb['y']+gb['height']/2
    pg.mouse.move(x,y); pg.mouse.down(); pg.mouse.move(x+220,y,steps=8); pg.mouse.up(); pg.wait_for_timeout(500)
    print('tras arrastrar +220:', w(), '· vista', cv(), '· lienzo', pg.evaluate("document.getElementById('pCanvas').clientWidth"))
    pg.mouse.move(x+220,y); pg.mouse.down(); pg.mouse.move(x-400,y,steps=8); pg.mouse.up(); pg.wait_for_timeout(300)
    print('mínimo:', w())
    pg.reload(); pg.wait_for_timeout(4000)
    print('se recuerda tras recargar:', w())
    pg.dblclick('#pGrip'); pg.wait_for_timeout(300); print('doble clic → original:', w())
    print('errors', errs)
