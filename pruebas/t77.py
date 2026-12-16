# Zoom con la rueda en el visor principal: cada muesca acerca una fracción de la distancia a la pieza bajo el cursor (no al centro de giro lejano)
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    print('modelo cargado:', pg.evaluate("__mtViewerApi.hasModel()"))
    for tab in ['montadas']:
        pg.evaluate("switchMainTab('%s')" % tab); pg.wait_for_timeout(1500)
        print('lienzo', pg.evaluate("(() => { const c = __vzDbg().canvas; return [c.offsetWidth, c.offsetHeight, c.isConnected]; })()"))
        box = pg.evaluate("(() => { const r = __vzDbg().canvas.getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2]; })()")
        # alejar el centro de giro muy atrás de la obra (como cuando se pierde el control)
        pg.evaluate("(() => { const {camera, controls} = __vzDbg(); const d = camera.getWorldDirection(new camera.position.constructor()); controls.target.copy(camera.position).addScaledVector(d, 3000); controls.update(); })()")
        pg.mouse.move(box[0], box[1]); pg.wait_for_timeout(200)
        res=[]
        for pos in ['centro', 'piso']:
          if pos == 'piso': pg.mouse.move(box[0], box[1] + 250); pg.wait_for_timeout(150)
          pg.evaluate("(() => { const {camera, controls} = __vzDbg(); const d = camera.getWorldDirection(new camera.position.constructor()); controls.target.copy(camera.position).addScaledVector(d, 3000); controls.update(); })()")
          for dy in [-100, -300, 100]:
              d0 = pg.evaluate("(() => { const {camera} = __vzDbg(); return camera.position.toArray(); })()")
              pg.mouse.wheel(0, dy); pg.wait_for_timeout(400)
              d1 = pg.evaluate("(() => { const {camera, controls} = __vzDbg(); return [camera.position.toArray(), camera.position.distanceTo(controls.target)]; })()")
              mov = sum((a-b)**2 for a,b in zip(d0, d1[0]))**.5
              res.append((pos, dy, round(mov,2), round(d1[1],1)))
        print(tab, 'muesca (lugar, delta, avance m, distancia al centro de giro):'); [print('  ', r) for r in res]
    print('errors', errs)
