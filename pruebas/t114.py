# V05.13: pestaña 2 = módulo de Fases de suministro (PHASE del IFC); la planeación anterior queda oculta
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); if(k%10!==9) a.allProps.push({set:'Tekla Assembly',name:'PHASE',value:String(1+(k%3)*6)}); k++; }); window.__faseReleer && window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    vis=pg.evaluate("""()=>({vieja: getComputedStyle(document.getElementById('mtArmar')).display, ladoViejo: getComputedStyle(document.querySelector('#tabPaneSecuencia .mt-side:not(.fz2-side)')).display, cinta: !!document.getElementById('fz2Bar').offsetParent, lado: !!document.getElementById('fz2Side'),
      margen: getComputedStyle(document.querySelector('#tabPaneSecuencia .viewer-canvas-wrap')).marginRight, drop: document.getElementById('fz2DropN').textContent})""")
    print('pantalla:', vis)
    if vis['vieja']!='none' or vis['ladoViejo']!='none' or not vis['cinta'] or not vis['lado']: errs.append('la planeación vieja debe ocultarse; cinta nueva y panel lateral de la secuencia (V05.19)')
    if vis['drop']!='Fase 1': errs.append('la fase inicial en la cinta debe ser la primera')
    pg.click('#fz2Drop'); pg.wait_for_timeout(300)
    if pg.evaluate("document.getElementById('fz2Pop').hidden"): errs.append('la lista desplegable no abre')
    # (V05.23) «Ninguna fase» / «Todas las fases»
    pg.click('#fz2Ninguna'); pg.wait_for_timeout(200)
    oc=pg.evaluate("fz2.estado().ocultas"); print('ninguna →', oc)
    if len(oc)!=4: errs.append('ninguna fase')
    pg.click('#fz2Todas2'); pg.wait_for_timeout(200)
    if pg.evaluate("fz2.estado().ocultas"): errs.append('todas las fases')
    E=pg.evaluate("fz2.estado()"); print('fases:', [(f['fase'],f['elementos'],f['piezas']) for f in E['fases']])
    if E['orden'][:3]!=['Fase 1','Fase 7','Fase 13']: errs.append('orden de fases')
    filas=pg.evaluate("document.querySelectorAll('#fz2Lista .fz2-f').length"); print('filas:', filas)
    por=pg.evaluate("""()=>{ const r={}; window.__mtViewerApi.allIds().forEach(id=>{ const f=window.__faseDe(id); (r[f]=r[f]||[]).push(+id); }); return r; }""")
    look=lambda i: pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i) }", i)
    lin=lambda h: pg.evaluate("(h)=>window.__mtViewerApi.hexToRgb(h).map(v=>Math.round(v*255))", h)
    col={f['fase']:f['color'] for f in E['fases']}
    a=look(por['Fase 7'][0]); print('Fase 7 por color:', a, col['Fase 7'])
    if a['look']!=lin(col['Fase 7']): errs.append('color por fase')
    # desde la lista: ocultar
    pg.click('.fz2-f[data-f="Fase 1"] [data-a="ver"]'); pg.wait_for_timeout(200)
    if look(por['Fase 1'][0])['state']!=0: errs.append('ocultar fase')
    pg.click('.fz2-f[data-f="Fase 1"] [data-a="ver"]')
    # elegir la Fase 13 en la lista (cierra la lista) y trabajarla con los botones de la cinta
    pg.click('.fz2-f[data-f="Fase 13"] b[data-a="eleg"]'); pg.wait_for_timeout(200)
    print('cinta:', pg.inner_text('#fz2DropN'), pg.inner_text('#fz2DropI'), '| lista abierta:', not pg.evaluate("document.getElementById('fz2Pop').hidden"))
    if pg.inner_text('#fz2DropN')!='Fase 13' or not pg.evaluate("document.getElementById('fz2Pop').hidden"): errs.append('elegir fase en la lista')
    pg.click('#fz2BAis'); pg.wait_for_timeout(200)
    s13,s1=look(por['Fase 13'][0])['state'],look(por['Fase 1'][0])['state']; print('aislar 13:', s13, s1)
    if s13!=1 or s1!=2: errs.append('aislar en fantasma')
    if pg.evaluate("!!document.getElementById('fz2Resto') || !!document.getElementById('fz2BtnAislar')"): errs.append('«Lo apagado» y «Fases marcadas» ya no van en la cinta')
    pg.evaluate("fz2.verTodas()")
    pg.click('#fz2BSel'); n13=pg.evaluate("window.__mtViewerApi.getSelection().raw.length")
    if n13!=len(por['Fase 13']): errs.append('🔍 de la cinta')
    # marcadas: aislar varias y seleccionar
    pg.evaluate("fz2.marcar('Fase 1', true); fz2.marcar('Fase 7', true); fz2.aislar()"); pg.wait_for_timeout(200)
    if look(por['Fase 13'][0])['state']!=2 or look(por['Fase 7'][0])['state']!=1: errs.append('aislar varias')
    pg.evaluate("fz2.seleccionar()"); ns=pg.evaluate("window.__mtViewerApi.getSelection().raw.length"); print('seleccionadas 1+7:', ns, len(por['Fase 1'])+len(por['Fase 7']))
    if ns!=len(por['Fase 1'])+len(por['Fase 7']): errs.append('seleccionar marcadas')
    # ¿de qué fase? con una pieza de la fase 13 seleccionada
    pg.evaluate("fz2.verTodas(); fz2.marcarTodas(false)"); pg.evaluate("(i)=>window.__mtViewerApi.select([i])", por['Fase 13'][0]); pg.evaluate("fz2.deSeleccion()")
    if pg.evaluate("fz2.estado().marcadas")!=['Fase 13']: errs.append('¿de qué fase?')
    # secuencia: hasta la fase 7
    pg.evaluate("fz2.hasta(1)"); pg.wait_for_timeout(200)
    if look(por['Fase 13'][0])['state']!=2 or look(por['Fase 7'][0])['state']!=1: errs.append('hasta fase')
    print('paso:', pg.inner_text('#fz2Paso'))
    pg.evaluate("fz2.salirSecuencia()")
    # avance real y resaltar sin errores
    if pg.evaluate("!!document.getElementById('fz2Modo')"): errs.append('«Ver fases» ya no va en la cinta')
    pg.evaluate("fz2.resaltar('Fase 7')"); pg.wait_for_timeout(3500)
    pg.screenshot(path='/tmp/fz2.png')
    # al ir a otra pestaña, deja de pintar por fase
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(800)
    if look(por['Fase 7'][0])['look']==lin(col['Fase 7']): errs.append('el color por fase no debe pasar a otras pestañas')
    b.close()
print('errors', errs)
