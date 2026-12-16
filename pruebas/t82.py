# (V04.54) V04.51: 👻 Fantasma prende y apaga bien en la pestaña 1 y en cada sub-pestaña de Montaje, también al cambiar de pestaña
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    todos=cols+beams
    def estados(): return pg.evaluate("(ids=>{const c={0:0,1:0,2:0};ids.forEach(i=>{const s=__mtViewerApi.stateOf(i);if(s)c[s.state]++});return c})(%s)" % json.dumps(todos))
    def boton(): return pg.evaluate("document.getElementById('btnGhostOthers').classList.contains('active-toggle')")
    def fantasma(): pg.evaluate("toggleGhostUnpainted()"); pg.wait_for_timeout(500)
    def revisar(donde, esperado_on):
        e=estados(); bt=boton(); print(donde, 'fantasma', 'prendido' if esperado_on else 'apagado', '· botón:', bt, '· piezas (oculta, sólida, fantasma):', e)
        if bt!=esperado_on: errs.append('%s: el botón no coincide con el estado (%s)' % (donde, bt))
        if esperado_on and e['2']==0: errs.append('%s: con el fantasma prendido ninguna pieza se ve translúcida' % donde)
        if not esperado_on and e['2']>0: errs.append('%s: con el fantasma apagado quedan %d piezas translúcidas' % (donde, e['2']))
    # pestaña 1 en vista original: todo lo no pintado se vuelve fantasma
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(1000)
    pg.evaluate("window.updateGpuVertexColorsInstant('original')"); pg.wait_for_timeout(400)
    if boton(): fantasma()
    revisar('pestaña 1', False); fantasma(); revisar('pestaña 1', True); fantasma(); revisar('pestaña 1', False); fantasma(); revisar('pestaña 1', True)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(1200)
    revisar('pestaña 1 al volver', True); fantasma(); revisar('pestaña 1 al volver', False)
    # pestaña 5: cada sub-pestaña con su propio fantasma (rayos X)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    for k in ('destajos','partidas','seguimiento','incidencias'):
        pg.click('#mtSubBar [data-sub=%s]' % k); pg.wait_for_timeout(900)
        if not boton(): fantasma()
        revisar(k, True); fantasma(); revisar(k, False); fantasma(); revisar(k, True)
    # dejar Destajos apagado y Partidas prendido: cada una retoma lo suyo
    pg.click('#mtSubBar [data-sub=destajos]'); pg.wait_for_timeout(900); fantasma(); revisar('destajos', False)
    pg.click('#mtSubBar [data-sub=partidas]'); pg.wait_for_timeout(900); revisar('partidas al volver', True)
    pg.click('#mtSubBar [data-sub=destajos]'); pg.wait_for_timeout(900); revisar('destajos al volver', False)
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(1000); pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    revisar('destajos tras ir a la pestaña 1', False)
    print('errors', errs)
