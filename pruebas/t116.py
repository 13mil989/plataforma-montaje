# V05.17: al abrir la obra el visor siempre muestra el modelo original (aunque haya remisiones aplicadas);
# letreros flotantes por fase (botón en la cinta del visor) en todas las pestañas con visor
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(2000)
    modo=pg.evaluate("[window.__mtViewerApi.getDisplayMode(), document.getElementById('btnViewOriginalModel').classList.contains('active-mode'), document.getElementById('btnViewPaintedModel').classList.contains('active-mode'), (window.remisionBlocks||[]).length, !!window.montajeState.supply]")
    print('al abrir: modo', modo[0], '· Original activo', modo[1], '· Pintado activo', modo[2], '· remisiones', modo[3], '· suministro', modo[4])
    if modo[0]!='original' or not modo[1] or modo[2]: errs.append('al abrir debe verse el modelo original')
    if not modo[4]: errs.append('el suministro (para las otras pestañas) debe seguir calculado')
    # «Pintado» sigue funcionando
    pg.evaluate("switchViewerIfcSource('painted')"); pg.wait_for_timeout(2500)
    if pg.evaluate("window.__mtViewerApi.getDisplayMode()")!='painted': errs.append('el botón Pintado debe seguir funcionando')
    pg.evaluate("switchViewerIfcSource('original')"); pg.wait_for_timeout(2500)
    # letreros por fase
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(10+(k++%4))}); }); window.__faseReleer(); }""")
    if not pg.evaluate("!!document.getElementById('btnFaseEtq')"): errs.append('falta el botón de letreros')
    pg.evaluate("document.getElementById('btnFaseEtq').click()"); pg.wait_for_timeout(600)
    cuenta=lambda: pg.evaluate("[...document.querySelectorAll('#fzLetreros span')].filter(s=>s.style.display!=='none').map(s=>s.textContent)")
    for tab in ['visor','secuencia','montadas']:
        pg.evaluate("(t)=>switchMainTab(t)", tab); pg.wait_for_timeout(900)
        c=cuenta(); print(tab, '→ letreros:', c)
        if len(c)!=4: errs.append('letreros en '+tab)
    if pg.evaluate("localStorage.getItem('plat_fase_letreros')")!='1': errs.append('el botón debe recordarse')
    if not pg.evaluate("document.getElementById('btnFaseEtq').classList.contains('active-toggle')"): errs.append('botón encendido')
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(500); pg.screenshot(path='/tmp/letreros.png')
    # una fase oculta pierde su letrero
    pg.evaluate("document.getElementById('layerGroupModeSelect').value='phase'; toggleIfcLayerState('phase::Fase 10','hidden')"); pg.wait_for_timeout(900)
    c=cuenta(); print('Fase 10 oculta →', c)
    if any('Fase 10' in x for x in c): errs.append('fase oculta con letrero')
    pg.evaluate("resetAllIfcLayersVisibility()")
    pg.evaluate("faseLetreros(false)"); pg.wait_for_timeout(300)
    if pg.evaluate("!!document.getElementById('fzLetreros') && document.getElementById('fzLetreros').isConnected"): errs.append('apagar letreros')
    b.close()
print('errors', errs)
