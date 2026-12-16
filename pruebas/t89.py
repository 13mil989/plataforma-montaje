# Selección por ventana: solo lo que se ve. Lo oculto (Ocultar, vistas que apagan piezas, corte) no se selecciona ni se pinta de amarillo
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    for tab in ['secuencia', 'montadas']:
        pg.evaluate("switchMainTab('%s')" % tab); pg.wait_for_timeout(1500); pg.evaluate("window.clearSelection()")
        r = pg.evaluate("(() => { const r = __vzDbg().canvas.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; })()")
        ids = pg.evaluate("__mtViewerApi.allIds()")
        # ocultar la mitad de las piezas
        pg.evaluate("(ids) => { __mtViewerApi.select(ids); hideCurrentlySelectedElements(); window.clearSelection(); }", ids[:len(ids)//2]); pg.wait_for_timeout(500)
        vis = pg.evaluate("(() => { const A = __mtViewerApi; return A.allIds().filter(id => { const s = A.stateOf(id); return s && s.state > 0; }).length; })()")
        pg.evaluate("nvxSetNavTool('boxsel')"); pg.wait_for_timeout(200)
        pg.mouse.move(r[0] + 5, r[1] + 5); pg.mouse.down(); pg.mouse.move(r[0] + r[2] - 5, r[1] + r[3] - 5, steps=6); pg.mouse.up(); pg.wait_for_timeout(600)
        sel = pg.evaluate("__mtViewerApi.getSelection()")
        ocultas = pg.evaluate("(raw) => { const A = __mtViewerApi; return raw.filter(id => { const s = A.stateOf(id); return !s || s.state === 0; }).length; }", sel['targets'])
        print(tab, '· visibles', vis, 'de', len(ids), '· seleccionadas', len(sel['raw']), '(destinos', len(sel['targets']), ') · ocultas en la selección', ocultas)
        pg.evaluate("nvxSetNavTool('select'); window.clearSelection(); restoreAllHiddenElementsAndLayers()"); pg.wait_for_timeout(300)
    print('errors', errs)
