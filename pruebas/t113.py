# V05.12: Capas IFC «Por Fase (PHASE del IFC)»: activar / ocultar, fantasma, aislar, identificar (seleccionar y por color)
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(800)
    # fases como las trae Tekla (Pset «Tekla Assembly» › PHASE) en los ensambles
    n=pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); if(k%10!==9) a.allProps.push({set:'Tekla Assembly',name:'PHASE',value:String(1+(k%3)*6)}); k++; }); window.__faseReleer && window.__faseReleer(); return k; }""")
    print('ensambles con fase:', n)
    pg.evaluate("toggleRightSubPanel('panelIfcLayers')"); pg.wait_for_timeout(300)
    print('panel visible:', pg.evaluate("getComputedStyle(document.getElementById('panelIfcLayers')).display"))
    pg.evaluate("document.getElementById('layerGroupModeSelect').value='phase'; renderIfcLayersPanel()"); pg.wait_for_timeout(300)
    est=pg.evaluate("faseEstado()"); print('fases:', [(f['fase'],f['n']) for f in est['fases']])
    nombres=[f['fase'] for f in est['fases']]
    if nombres[:3]!=['Fase 1','Fase 7','Fase 13']: errs.append('orden o lectura de fases: '+str(nombres))
    filas=pg.evaluate("[...document.querySelectorAll('#ifcLayersListContainer .layer-row-title span')].map(s=>s.textContent)"); print('filas del panel:', filas)
    IDS="(f)=>{ const out=[]; window.__mtViewerApi.allIds().forEach(id=>{ const st=window.faseEstado; }); return out; }"
    porFase=pg.evaluate("""()=>{ const r={}; window.__mtViewerApi.allIds().forEach(id=>{ const a=window.ifcIndex.parts.get(+id), as=(a&&a.parentAssemblyId&&window.ifcIndex.assemblies.get(a.parentAssemblyId))||a; const ph=as&&as.allProps?(as.allProps.find(p=>p.name==='PHASE')||{}).value:null; const k=ph?'Fase '+ph:'Sin fase'; (r[k]=r[k]||[]).push(+id); }); return r; }""")
    # identificar por color
    pg.evaluate("faseIdentificar(true)"); pg.wait_for_timeout(400)
    lin=lambda h: pg.evaluate("(h)=>window.__mtViewerApi.hexToRgb(h).map(v=>Math.round(v*255))", h)
    est=pg.evaluate("faseEstado()"); col={f['fase']:f['color'] for f in est['fases']}
    for f in ['Fase 1','Fase 7']:
        idf=porFase.get(f,[])[0]; lk=pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i).look }", idf)
        print(f, 'color', col[f], '→ pieza', lk)
        if lk!=lin(col[f]): errs.append('color de '+f)
    # cambiar color de una fase y que se guarde
    pg.evaluate("faseColor('Fase 7', '#123456')"); pg.wait_for_timeout(300)
    lk=pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i).look }", porFase['Fase 7'][0])
    if lk!=lin('#123456'): errs.append('cambio de color de fase')
    if '123456' not in pg.evaluate("localStorage.getItem('plat_fase_col')||''"): errs.append('color de fase no se guarda')
    pg.screenshot(path='/tmp/fases_panel.png', clip={'x':0,'y':0,'width':1500,'height':900})
    # aislar fase 13: las demás en fantasma
    pg.evaluate("isolateIfcLayerWithGhost('phase::Fase 13')"); pg.wait_for_timeout(300)
    st=lambda i: pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i).state }", i)
    a,bb=st(porFase['Fase 13'][0]), st(porFase['Fase 1'][0]); print('aislar Fase 13 → propia', a, '· otra', bb)
    if a!=1 or bb!=2: errs.append('aislar fase')
    pg.evaluate("resetAllIfcLayersVisibility()")
    # ocultar fase 1
    pg.evaluate("toggleIfcLayerState('phase::Fase 1','hidden')"); pg.wait_for_timeout(300)
    if st(porFase['Fase 1'][0])!=0 or st(porFase['Fase 7'][0])!=1: errs.append('ocultar fase')
    # identificar (seleccionar y encuadrar): la vuelve a mostrar
    pg.evaluate("faseSeleccionar('Fase 1')"); pg.wait_for_timeout(400)
    ns=pg.evaluate("window.__mtViewerApi.getSelection().raw.length"); print('seleccionadas Fase 1:', ns, 'de', len(porFase['Fase 1']))
    if ns!=len(porFase['Fase 1']): errs.append('identificar: selección')
    if st(porFase['Fase 1'][0])==0: errs.append('identificar debe volver a mostrar la fase')
    pg.evaluate("faseIdentificar(false)"); pg.wait_for_timeout(300)
    lk=pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i).look }", porFase['Fase 7'][0])
    if lk==lin('#123456'): errs.append('al apagar «identificar» debe quitar el color')
    b.close()
print('errors', errs)
