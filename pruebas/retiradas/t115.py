# V05.16: maniobras dentro de cada fase («fase-maniobra»): nueva, a la maniobra, quitar, auto, más pesada / más larga,
# estructura ligera (< 500 kg) fuera, vista por maniobra, etiquetas 3D, guardado con la obra
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
import json
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    # todas en la fase 14; pesos: cada 4.ª pieza ligera (300 kg); LENGTH en mm como lo exporta Tekla
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>!/^(PHASE|LENGTH)$/.test(p.name)); a.allProps.push({set:'Tekla Assembly',name:'PHASE',value:'14'}); a.allProps.push({set:'Tekla Assembly',name:'LENGTH',value:String(4000+(k%6)*1500)}); a.weightKg = k%4===3 ? 300 : 600+(k%5)*250; k++; }); window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    U=pg.evaluate("window.__mtUnidadesTodas().map(u=>({uid:u.uid,ids:u.ids,kg:u.weightKg,mark:u.mark}))")
    pesadas=[u for u in U if u['kg']>=500]; ligeras=[u for u in U if u['kg']<500]
    print('ensambles:', len(U), 'pesados', len(pesadas), 'ligeros', len(ligeras))
    if not pg.is_visible('#fz2MVer'): errs.append('falta el apartado Maniobras en la cinta')
    sel=lambda us: pg.evaluate("(ids)=>window.__mtViewerApi.select(ids)", sum([u['ids'] for u in us],[]))
    # 14-1 con dos ensambles (grupo) + uno ligero (debe omitirse)
    sel([pesadas[0],pesadas[1],ligeras[0]]); pg.click('#fz2Bar .fz2-gm button:has-text("Nueva")'); pg.wait_for_timeout(200)
    E=pg.evaluate("fz2.manEstado()"); print('tras 1:', [(m['nom'],m['pz']) for m in E['maniobras']])
    if [m['nom'] for m in E['maniobras']]!=['14-1'] or E['maniobras'][0]['pz']!=2: errs.append('nueva maniobra con grupo (sin ligeros)')
    # 14-2 y luego sumar otro ensamble a la 14-2
    sel([pesadas[2]]); pg.evaluate("fz2.manNueva()"); sel([pesadas[3]]); pg.evaluate("fz2.manAgregar()")
    E=pg.evaluate("fz2.manEstado()"); print('tras 2:', [(m['nom'],m['pz']) for m in E['maniobras']])
    if [m['pz'] for m in E['maniobras']]!=[2,2]: errs.append('agregar a la maniobra')
    # quitar uno de la 14-1
    sel([pesadas[0]]); pg.evaluate("fz2.manQuitar()")
    E=pg.evaluate("fz2.manEstado()")
    if [m['pz'] for m in E['maniobras']]!=[1,2]: errs.append('quitar de maniobra')
    # auto: una por cada pesado sin maniobra; nunca los ligeros
    pg.evaluate("fz2.manAuto()"); E=pg.evaluate("fz2.manEstado()")
    total=sum(m['pz'] for m in E['maniobras']); print('auto:', len(E['maniobras']), 'maniobras ·', total, 'ensambles · sin', E['sin'], '· ligeros', E['ligeras'])
    if total!=len(pesadas) or E['sin']!=0 or E['ligeras']!=len(ligeras): errs.append('auto')
    noms=[m['nom'] for m in E['maniobras']]
    if noms[:3]!=['14-1','14-2','14-3'] or noms[-1]!='14-%d'%len(noms): errs.append('nomenclatura fase-maniobra')
    mk=max(E['maniobras'], key=lambda m:m['kg']); ml=max(E['maniobras'], key=lambda m:m['len'])
    print('más pesada', E['masPesada'], mk['nom'], '· más larga', E['masLarga'], ml['nom'], round(ml['len'],2),'m')
    if E['masPesada']!=mk['nom'] or E['masLarga']!=ml['nom']: errs.append('más pesada / más larga')
    if abs(ml['len']-11.5)>0.01: errs.append('longitud desde LENGTH (mm→m): %s'%ml['len'])
    # vista por maniobra: otra maniobra en su color, ligera en fantasma, la elegida en rojo
    pg.evaluate("fz2.manVer(true); fz2.manElegir(0)"); pg.wait_for_timeout(300)
    st=lambda i: pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i) }", i)
    lin=lambda h: pg.evaluate("(h)=>window.__mtViewerApi.hexToRgb(h).map(v=>Math.round(v*255))", h)
    m0=E['maniobras'][0]['uids'][0]; u0=[u for u in U if u['uid']==m0][0]
    if st(u0['ids'][0])['look']!=lin('#DC2626'): errs.append('maniobra elegida en rojo')
    if st(ligeras[0]['ids'][0])['state']!=2: errs.append('estructura ligera en fantasma')
    pg.wait_for_timeout(500)
    ne=pg.evaluate("[...document.querySelectorAll('#fz2Etq span')].filter(s=>s.style.display!=='none').length"); print('etiquetas visibles:', ne)
    if ne<1: errs.append('etiquetas 3D')
    # lista de maniobras ordenada por peso
    pg.click('#fz2MDrop'); pg.wait_for_timeout(200); pg.click('.fz2-ord button[data-o="kg"]'); pg.wait_for_timeout(200)
    prim=pg.inner_text('#fz2MLista .fz2-m b'); print('primera por peso:', prim)
    if prim!=E['masPesada']: errs.append('ordenar por peso')
    pg.screenshot(path='/tmp/man.png'); pg.keyboard.press('Escape')
    # reordenar: subir la 2 a la 1
    pg.evaluate("fz2.manMover(1,-1)"); E2=pg.evaluate("fz2.manEstado()")
    if E2['maniobras'][0]['uids']!=E['maniobras'][1]['uids']: errs.append('reordenar')
    # se guarda con la obra y se recupera
    mt=pg.evaluate("window.__cloudBody().mt"); man=mt.get('maniobras')
    print('guardado:', {k:len(v) for k,v in (man or {}).get('fases',{}).items()})
    if not man or len(man['fases'].get('Fase 14',[]))!=len(E2['maniobras']): errs.append('no se guarda con la obra')
    pg.evaluate("fz2.manBorrar = fz2.manBorrar; window.__fz2ManSet(null)")
    if pg.evaluate("fz2.manEstado().maniobras.length")!=0: errs.append('reinicio')
    pg.evaluate("(d)=>window.mtLoadState(d)", mt); pg.wait_for_timeout(300)
    E3=pg.evaluate("fz2.manEstado()")
    if [m['uids'] for m in E3['maniobras']]!=[m['uids'] for m in E2['maniobras']]: errs.append('no se recupera al abrir la obra')
    # umbral: con 0 kg los ligeros entran
    pg.evaluate("fz2.manUmbral(0)")
    if pg.evaluate("fz2.manEstado().ligeras")!=0: errs.append('umbral de estructura ligera')
    b.close()
print('errors', errs)
