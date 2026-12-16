# Inicio (portal 3D): navegación como el visor — rueda hacia el punto bajo el cursor (mismo paso con cualquier ratón),
# girar alrededor del punto del clic (queda fijo en pantalla), clic sigue seleccionando, rueda presionada desplaza
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
GEN=open('pruebas/t52.py').read().split('GEN=r"""')[1].split('"""')[0]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ctx.route('**/*', handle); login(pg); pg.wait_for_timeout(1500)
    pg.evaluate(GEN, 7); pg.wait_for_timeout(2500)
    cvr = pg.evaluate("(() => { const r = document.getElementById('pCanvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
    ids = pg.evaluate("window.__portal.data().obras.map(o => o.id)")
    sc = pg.evaluate("(id) => window.__portal._scr(id)", ids[0]) if ids else None
    x, y = (cvr[0] + sc[0], cvr[1] + sc[1]) if sc else (cvr[0] + cvr[2]/2, cvr[1] + cvr[3]/2)
    cam = lambda: pg.evaluate("window.__portal._nav().cam")
    import math
    d = lambda a, b: math.dist(a, b)
    pg.mouse.move(x, y); pg.wait_for_timeout(200)
    pasos = []
    for dy in [-100, -300, 100]:
        c0 = cam(); pg.mouse.wheel(0, dy); pg.wait_for_timeout(400); pasos.append((dy, round(d(c0, cam()), 2)))
    print('rueda (delta, avance):', pasos)
    c0 = cam(); pg.mouse.down()
    for i in range(1, 11):
        pg.mouse.move(x + i*12, y - i*3); pg.wait_for_timeout(16)
        if i in (1, 2, 5):
            pv = pg.evaluate("window.__portal._nav().piv")
            if pv: print('  paso', i, [round(v) for v in pg.evaluate("(p) => { const r = document.getElementById('pCanvas').getBoundingClientRect(), v = window.__portal._nav().proj(p); return [v[0] + r.left, v[1] + r.top]; }", pv)])
    piv = pg.evaluate("window.__portal._nav().piv")
    scr = pg.evaluate("(p) => { const r = document.getElementById('pCanvas').getBoundingClientRect(), v = window.__portal._nav().proj(p); return [v[0] + r.left, v[1] + r.top]; }", piv) if piv else None
    vis = pg.evaluate("!!document.querySelector('#pView .nav-piv.on')")
    pg.mouse.up(); pg.wait_for_timeout(300)
    print('giró:', cam() != c0, '· punto de giro en pantalla', [round(v) for v in scr] if scr else None, 'vs clic', [round(x), round(y)], '· marca', vis)
    c1 = cam(); pg.mouse.move(x, y); pg.mouse.down(button='middle'); pg.mouse.move(x+80, y+30, steps=6); pg.mouse.up(button='middle'); pg.wait_for_timeout(400)
    print('rueda presionada desplaza:', cam() != c1)
    print('errors', errs)
