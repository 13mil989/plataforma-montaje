# Navegación tipo Trimble Connect: girar alrededor del punto donde se hace clic (se queda fijo en pantalla), clic sin arrastrar
# selecciona, rueda presionada desplaza, doble clic centra la pieza con animación
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    r = pg.evaluate("(() => { const r = __vzDbg().canvas.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    x, y = r[0] + r[2]*0.42, r[1] + r[3]*0.55
    cam = lambda: pg.evaluate("__vzDbg().camera.position.toArray().map(v => +v.toFixed(2))")
    c0 = cam(); pg.mouse.move(x, y); pg.mouse.down()
    for i in range(1, 11): pg.mouse.move(x + i*12, y - i*4); pg.wait_for_timeout(16)
    piv = pg.evaluate("__navPivote()")
    scr = pg.evaluate("(p) => { const {camera, canvas} = __vzDbg(); const v = new camera.position.constructor(...p).project(camera), r = canvas.getBoundingClientRect(); return [(v.x+1)/2*r.width + r.left, (1-v.y)/2*r.height + r.top]; }", piv) if piv else None
    vis = pg.evaluate("document.querySelector('.nav-piv.on') !== null")
    pg.mouse.up(); pg.wait_for_timeout(300)
    print('giró:', cam() != c0, '· punto de giro', [round(v,1) for v in piv] if piv else None, '· en pantalla queda en', [round(v) for v in scr] if scr else None, 'vs clic', [round(x), round(y)], '· marca visible', vis)
    print('arrastre no selecciona:', pg.evaluate("__mtViewerApi.getSelection().raw.length"))
    # clic sin arrastrar en una pieza selecciona
    pt = None
    for i in pg.evaluate("__mtViewerApi.allIds().slice(0, 400)")[::20]:
        c = pg.evaluate("(id) => { const b = __mtViewerApi.boxLocal([id]); if (!b) return null; const r = __mtViewerApi.localToClient([(b[0]+b[3])/2, (b[1]+b[4])/2, (b[2]+b[5])/2]); return r && r.x != null ? [r.x, r.y] : r; }", i)
        if c and 200 < c[0] < 1100 and 200 < c[1] < 800: pt = c; break
    pg.mouse.click(pt[0], pt[1]); pg.wait_for_timeout(500)
    print('clic selecciona:', pg.evaluate("__mtViewerApi.getSelection().raw.length"))
    # rueda presionada desplaza
    c1 = cam(); pg.mouse.move(x, y); pg.mouse.down(button='middle'); pg.mouse.move(x+80, y+30, steps=6); pg.mouse.up(button='middle'); pg.wait_for_timeout(400)
    print('rueda presionada desplaza:', cam() != c1)
    # doble clic centra la pieza
    pg.mouse.dblclick(x+80, y+30); pg.wait_for_timeout(900)
    print('doble clic: distancia al centro', round(pg.evaluate("(() => { const {camera, controls} = __vzDbg(); return camera.position.distanceTo(controls.target); })()"),2))
    pg.screenshot(path='/tmp/t79.png')
    print('errors', errs)
