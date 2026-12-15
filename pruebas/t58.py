# V04.41: 👻 Fantasma no se queda pegado entre pestañas · color a mano solo en la pestaña donde se aplica · multiventana
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append('principal: '+str(e)[:300]))
    ctx.route('**/*', handle); login(pg); abrir(pg)
    pg.wait_for_timeout(2000)
    print('modelo cargado:', pg.evaluate("__mtViewerApi.hasModel()"))
    C=cols[20]; S="__mtViewerApi.stateOf(%d)" % C
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(800)
    print('pestaña 1, antes:', pg.evaluate(S))
    pg.evaluate("toggleGhostUnpainted()"); pg.wait_for_timeout(500)
    g1=pg.evaluate(S); print('pestaña 1 con 👻:', g1, '· botón activo:', pg.evaluate("document.getElementById('btnGhostOthers').classList.contains('active-toggle')"))
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1200)
    pg.evaluate("mtSetXray(false)"); pg.wait_for_timeout(600)
    g5=pg.evaluate(S); print('pestaña 5 sin rayos X:', g5, '· botón activo:', pg.evaluate("document.getElementById('btnGhostOthers').classList.contains('active-toggle')"))
    if g5 and g5['state']==2: errs.append('el fantasma de la pestaña 1 se quedó pegado en la pestaña 5')
    pg.evaluate("toggleGhostUnpainted()"); pg.wait_for_timeout(600)
    print('pestaña 5, 👻 otra vez:', pg.evaluate(S), 'xray=', pg.evaluate("montajeState.xray"))
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(1000)
    bt=pg.evaluate("document.getElementById('btnGhostOthers').classList.contains('active-toggle')")
    print('de vuelta en pestaña 1:', pg.evaluate(S), '· botón activo:', bt)
    if not bt: errs.append('el botón no refleja el fantasma de la pestaña 1')
    pg.evaluate("toggleGhostUnpainted()"); pg.wait_for_timeout(500)
    g=pg.evaluate(S); print('pestaña 1, 👻 apagado:', g)
    if g and g['state']==2: errs.append('el fantasma no se apaga en la pestaña 1')
    # color a mano solo en su pestaña
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1000)
    pg.evaluate("__mtViewerApi.select([%d])" % C); pg.wait_for_timeout(300)
    pg.evaluate("document.getElementById('manualPaintColor').value='#ff00ff'; paintCurrentSelectionManually()"); pg.wait_for_timeout(600)
    l5=pg.evaluate(S); print('pestaña 5 pintada a mano:', l5)
    if not l5 or l5['look']!=[255,0,255]: errs.append('el color no se aplicó en la pestaña 5')
    for t in ['visor','secuencia','suministro']:
        pg.evaluate("switchMainTab('%s')" % t); pg.wait_for_timeout(900)
        l=pg.evaluate(S); print('  en', t, ':', l)
        if l and l['look']==[255,0,255]: errs.append('el color de la pestaña 5 apareció en '+t)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(900)
    print('regreso a pestaña 5:', pg.evaluate(S))
    pg.evaluate("__mtViewerApi.select([%d]); clearManualTabPaint(false)" % C); pg.wait_for_timeout(500)
    print('tras quitar el color:', pg.evaluate(S))
    # multiventana: diagnóstico
    popups=[]
    ctx.on('page', lambda np: popups.append(np))
    pg.evaluate("popOutTab('montadas')"); pg.wait_for_timeout(9000)
    print('ventanas nuevas:', len(popups))
    if popups:
        w=popups[0]; w.on('pageerror', lambda e: errs.append('ventana: '+str(e)[:300]))
        w.wait_for_timeout(6000)
        try:
            print('ventana:', w.evaluate("({titulo: document.title, mw: window.__MW, modelo: !!(window.__mtViewerApi && __mtViewerApi.hasModel()), rem: (window.remisionBlocks||[]).length, pestaña: (document.querySelector('.active-tab')||{}).id})"))
        except Exception as e: print('no se pudo leer la ventana:', str(e)[:200])
        w.screenshot(path='/tmp/t58_mw.png')
    print('errors', errs)
