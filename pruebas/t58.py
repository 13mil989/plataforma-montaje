# V04.41: 👻 Fantasma no se queda pegado entre pestañas · color a mano solo en la pestaña donde se aplica · multiventana
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
REC=[{"id":"c1","tipo":"contratista","clave":"CT-1","nombre":"Montajes Ruiz","activo":True},{"id":"c2","tipo":"contratista","clave":"CT-2","nombre":"Grúas y Montaje Paz","activo":True}]
_h=handle
def handle(route, req):
    if '/rest/v1/recursos' in req.url: return route.fulfill(status=200, body=json.dumps(REC), content_type='application/json')
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append('principal: '+str(e)[:300]))
    ctx.route('**/*', handle); login(pg); abrir(pg)
    pg.wait_for_timeout(2000)
    print('modelo cargado:', pg.evaluate("__mtViewerApi.hasModel()"))
    C=cols[14]; S="__mtViewerApi.stateOf(%d)" % C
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
    # visor del contratista: demostración y colores por forma (piezas idénticas = mismo color)
    pg.evaluate("window.__cloudVisor()"); pg.wait_for_timeout(500)
    f0=pg.evaluate("__mtViewerApi.stateOf(%d)" % beams[20]); pg.wait_for_timeout(3200)
    sig=pg.evaluate("(()=>{ const a=__mtViewerApi, m={}; a.allIds().forEach(i=>{ const s=a.shapeSig(i); (m[s]=m[s]||[]).push(i); }); return Object.values(m).filter(v=>v.length>1).slice(0,3); })()")
    print('visor contratista abierto:', pg.evaluate("document.body.classList.contains('modo-v9')"), '· grupos de piezas idénticas:', len(sig))
    if sig:
        L=[pg.evaluate("__mtViewerApi.stateOf(%d)" % i)['look'] for i in sig[0][:4]]
        print('  colores de piezas idénticas:', L)
    pg.keyboard.press('Escape'); pg.wait_for_timeout(800)
    # destajos: el contratista se elige del catálogo de Recursos
    pg.evaluate("switchMainTab('montadas')"); pg.click('#mtSubBar [data-sub=destajos]'); pg.wait_for_timeout(500)
    pg.evaluate("window.__mtViewerApi.select(%s)" % json.dumps(cols[:2])); pg.click('#djNuevo'); pg.wait_for_timeout(1200)
    print('contratista del destajo:', pg.evaluate("(()=>{ const e=document.querySelector('.dj-card [data-f=contratista]'); return e ? e.tagName + ' ' + [...(e.options||[])].map(o=>o.text).join(',') : null; })()"))
    pg.click('.dj-card [data-a=aislar]'); pg.wait_for_timeout(700)
    dentro=pg.evaluate("__mtViewerApi.stateOf(%d)" % cols[0]); fuera=pg.evaluate("__mtViewerApi.stateOf(%d)" % cols[9])
    print('aislar destajo: pieza del destajo', dentro, '· pieza fuera', fuera)
    if not dentro or dentro['state']==0: errs.append('al aislar se ocultó una pieza del destajo')
    if not fuera or fuera['state']!=0: errs.append('al aislar no se ocultaron las demás piezas')
    pg.evaluate("restoreAllHiddenElementsAndLayers()"); pg.wait_for_timeout(400)
    # multiventana: diagnóstico
    popups=[]
    def nueva(np):
        popups.append(np)
        np.on('console', lambda m: print('  [ventana consola]', m.type, m.text[:200]) if m.type in ('error','warning','log') else None)
        np.on('pageerror', lambda e: print('  [ventana error]', str(e)[:300]))
    ctx.on('page', nueva)
    print('principal: rawIfcText', pg.evaluate("(window.rawIfcText||'').length"), '· __mwModel', pg.evaluate("!!(window.__mwModel && window.__mwModel())"), '· ifcVer', pg.evaluate("window.__ifcVer"))
    ctx.unroute('**/*')      # Playwright deja colgados los pedidos de una ventana abierta en blanco cuando hay rutas; el servidor local sirve todo
    pg.evaluate("popOutTab('montadas')"); pg.wait_for_timeout(9000)
    print('ventanas nuevas:', len(popups))
    if popups:
        w=popups[0]; w.on('pageerror', lambda e: errs.append('ventana: '+str(e)[:300]))
        w.wait_for_timeout(4000)
        try:
            V=w.evaluate("({titulo: document.title, mw: window.__MW, modelo: !!(window.__mtViewerApi && __mtViewerApi.hasModel()), raw: (window.rawIfcText||'').length, idx: !!(window.ifcIndex), nube: !!window.__cloudVisor, destajos: !!document.getElementById('djNuevo'), rem: (window.remisionBlocks||[]).length, pestaña: (document.querySelector('.active-tab')||{}).id})"); print('ventana:', V)
            if not V['modelo']: errs.append('la ventana separada no cargó el modelo')
            if not V['titulo'].replace('🧪 PRUEBAS · ','').startswith('5.'): errs.append('la ventana separada no armó su programa')
        except Exception as e: print('no se pudo leer la ventana:', str(e)[:200])
        try:
            print('ventana, prueba manual:', w.evaluate("(async()=>{ const r={}; const to=(p,n)=>Promise.race([p,new Promise(res=>setTimeout(()=>res('se tardó '+n),4000))]); r.fetch = await to(fetch('vendor/three/three.module.min.js').then(x=>x.status).catch(e=>'err '+e), 'fetch'); r.impAbs = await to(import(new URL('vendor/three/three.module.min.js', document.baseURI).href).then(T=>Object.keys(T).length).catch(e=>'err '+String(e).slice(0,150)), 'abs'); r.imp = await to(import('three').then(T=>Object.keys(T).length).catch(e=>'err '+String(e).slice(0,150)), 'mapa'); r.blob = await to(import(URL.createObjectURL(new Blob(['export const x=1'],{type:'text/javascript'}))).then(m=>m.x).catch(e=>'err '+String(e).slice(0,150)), 'blob'); r.recursos = performance.getEntriesByType('resource').map(x=>x.name.split('/').slice(-2).join('/')).filter(n=>/three|ifc|vendor/.test(n)).slice(0,8); r.estado = document.readyState; Object.assign(r, {mapas: [...document.querySelectorAll('script[type=importmap]')].map(x=>x.textContent.slice(0,160)), modulos: document.querySelectorAll('script[type=module]').length, base: document.baseURI, fn: typeof window.buildBatchedGpuModelFromString, three: typeof window.THREE, viewer: !!document.getElementById('ifcCanvasContainer'), opModel: !!(window.opener.__mwModel && window.opener.__mwModel())}); try { await window.buildBatchedGpuModelFromString('', '', false); r.ok = true; } catch(e) { r.err = String(e && e.stack || e).slice(0,400); } r.modelo = !!(window.__mtViewerApi && window.__mtViewerApi.hasModel()); return r; })()"))
        except Exception as e: print('falló la prueba manual:', str(e)[:300])
        w.screenshot(path='/tmp/t58_mw.png')
    print('errors', errs)
