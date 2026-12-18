# V05.13: pestaña 2 = módulo de Fases de suministro (PHASE del IFC); la planeación anterior queda oculta
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); if(k%10!==9) a.allProps.push({set:'Tekla Assembly',name:'PHASE',value:String(1+(k%3)*6)}); k++; }); window.__faseReleer && window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    vis=pg.evaluate("""()=>({vieja: getComputedStyle(document.getElementById('mtArmar')).display, ladoViejo: getComputedStyle(document.querySelector('#tabPaneSecuencia .mt-side:not(.fz2-side)')).display, cinta: !!document.getElementById('fz2Bar').offsetParent, lado: !!document.getElementById('fz2Side').offsetParent})""")
    print('pantalla:', vis)
    if vis['vieja']!='none' or vis['ladoViejo']!='none' or not vis['cinta'] or not vis['lado']: errs.append('la planeación vieja debe ocultarse y verse el módulo nuevo')
    E=pg.evaluate("fz2.estado()"); print('fases:', [(f['fase'],f['elementos'],f['piezas']) for f in E['fases']])
    if E['orden'][:3]!=['Fase 1','Fase 7','Fase 13']: errs.append('orden de fases')
    filas=pg.evaluate("document.querySelectorAll('#fz2Lista .fz2-f').length"); print('filas:', filas)
    por=pg.evaluate("""()=>{ const r={}; window.__mtViewerApi.allIds().forEach(id=>{ const f=window.__faseDe(id); (r[f]=r[f]||[]).push(+id); }); return r; }""")
    look=lambda i: pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i) }", i)
    lin=lambda h: pg.evaluate("(h)=>window.__mtViewerApi.hexToRgb(h).map(v=>Math.round(v*255))", h)
    col={f['fase']:f['color'] for f in E['fases']}
    a=look(por['Fase 7'][0]); print('Fase 7 por color:', a, col['Fase 7'])
    if a['look']!=lin(col['Fase 7']): errs.append('color por fase')
    # ocultar / aislar / resto oculto
    pg.click('.fz2-f[data-f="Fase 1"] [data-a="ver"]'); pg.wait_for_timeout(200)
    if look(por['Fase 1'][0])['state']!=0: errs.append('ocultar fase')
    pg.click('.fz2-f[data-f="Fase 1"] [data-a="ver"]'); pg.click('.fz2-f[data-f="Fase 13"] [data-a="ais"]'); pg.wait_for_timeout(200)
    s13,s1=look(por['Fase 13'][0])['state'],look(por['Fase 1'][0])['state']; print('aislar 13:', s13, s1)
    if s13!=1 or s1!=2: errs.append('aislar en fantasma')
    pg.click('#fz2Resto button[data-r="hide"]'); pg.wait_for_timeout(200)
    if look(por['Fase 1'][0])['state']!=0: errs.append('resto oculto')
    pg.evaluate("fz2.verTodas()")
    # marcadas: aislar varias y seleccionar
    pg.click('.fz2-f[data-f="Fase 1"] input[data-a="mk"]'); pg.click('.fz2-f[data-f="Fase 7"] input[data-a="mk"]')
    pg.click('#fz2BtnAislar'); pg.wait_for_timeout(200)
    if look(por['Fase 13'][0])['state']!=0 or look(por['Fase 7'][0])['state']!=1: errs.append('aislar marcadas')
    pg.evaluate("fz2.seleccionar()"); ns=pg.evaluate("window.__mtViewerApi.getSelection().raw.length"); print('seleccionadas 1+7:', ns, len(por['Fase 1'])+len(por['Fase 7']))
    if ns!=len(por['Fase 1'])+len(por['Fase 7']): errs.append('seleccionar marcadas')
    # ¿de qué fase? con una pieza de la fase 13 seleccionada
    pg.evaluate("fz2.verTodas(); fz2.marcarTodas(false)"); pg.evaluate("(i)=>window.__mtViewerApi.select([i])", por['Fase 13'][0]); pg.evaluate("fz2.deSeleccion()")
    if pg.evaluate("fz2.estado().marcadas")!=['Fase 13']: errs.append('¿de qué fase?')
    # secuencia: hasta la fase 7
    pg.evaluate("fz2.hasta(1)"); pg.wait_for_timeout(200)
    if look(por['Fase 13'][0])['state']!=0 or look(por['Fase 7'][0])['state']!=1: errs.append('hasta fase')
    print('paso:', pg.inner_text('#fz2Paso'))
    pg.evaluate("fz2.salirSecuencia()")
    # avance real y resaltar sin errores
    pg.click('#fz2Modo button[data-m="estado"]'); pg.wait_for_timeout(200); pg.evaluate("fz2.resaltar('Fase 7')"); pg.wait_for_timeout(500)
    pg.click('#fz2Modo button[data-m="fase"]'); pg.click('#fz2Resto button[data-r="ghost"]'); pg.wait_for_timeout(3500)
    pg.screenshot(path='/tmp/fz2.png')
    # al ir a otra pestaña, deja de pintar por fase
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(800)
    if look(por['Fase 7'][0])['look']==lin(col['Fase 7']): errs.append('el color por fase no debe pasar a otras pestañas')
    b.close()
print('errors', errs)
