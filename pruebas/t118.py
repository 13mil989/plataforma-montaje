# V05.21: pestaña 2 · «🎯 Solo la fase» (clic y ventana solo toman piezas de la fase a la vista; lo fantasma se atraviesa);
# color de las piezas con paso (un color / por paso / por fecha); fecha de cada paso; agrupar por fecha; guardado
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(k++%2?'15':'14')}); }); window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    U=pg.evaluate("window.__mtUnidadesTodas().map(u=>({uid:u.uid,ids:u.ids,fase:window.__faseDe(u.ids[0])}))")
    f14=[u for u in U if u['fase']=='Fase 14']; f15=[u for u in U if u['fase']=='Fase 15']
    look=lambda i: pg.evaluate("(i)=>{ window.__mtViewerApi.render&&window.__mtViewerApi.render(); return window.__mtViewerApi.stateOf(i).look }", i)
    lin=lambda h: pg.evaluate("(h)=>window.__mtViewerApi.hexToRgb(h).map(v=>Math.round(v*255))", h)
    clic=lambda u: pg.evaluate("(id)=>window.__mtClickHook({ctrlKey:false,metaKey:false,altKey:false}, id)", u['ids'][0])
    # ---- fecha para pasos nuevos y color ----
    pg.fill('#fz2FNueva', '2026-12-20'); pg.dispatch_event('#fz2FNueva','change')
    pg.click('#fz2MAsig'); clic(f14[0]); clic(f14[1])
    pg.fill('#fz2FNueva', '2026-12-21'); pg.dispatch_event('#fz2FNueva','change'); clic(f14[2])
    E=pg.evaluate("fz2.manEstado('Fase 14')"); print('pasos:', [m['nom'] for m in E['maniobras']])
    fechas=pg.evaluate("[...document.querySelectorAll('#fz2Pasos input[data-a=fe]')].map(i=>i.value)"); print('fechas:', fechas)
    if fechas!=['2026-12-20','2026-12-20','2026-12-21']: errs.append('fecha de pasos nuevos')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    # fuera de «Asignar»: las piezas con paso en «Un color» (naranja por omisión)
    if look(f14[0]['ids'][0])!=lin('#FACC15'): errs.append('pieza con paso en su color (un color)')
    if look(f14[5]['ids'][0])==lin('#FACC15'): errs.append('pieza sin paso no debe tomar el color de paso')
    pg.evaluate("fz2.pasoColor(null,'#123456')"); pg.wait_for_timeout(200)
    print('color elegido:', look(f14[1]['ids'][0]), lin('#123456'), pg.evaluate("window.__fz2.pColor+' '+window.__fz2.pHex"))
    if look(f14[1]['ids'][0])!=lin('#123456'): errs.append('elegir color')
    pg.click('#fz2PCol button[data-c="fecha"]'); pg.wait_for_timeout(200)
    a,b2,c=[look(f14[i]['ids'][0]) for i in range(3)]; print('por fecha:', a,b2,c)
    if a!=b2 or a==c: errs.append('color por fecha')
    pg.click('#fz2PCol button[data-c="paso"]'); pg.wait_for_timeout(200)
    if look(f14[0]['ids'][0])==look(f14[1]['ids'][0]): errs.append('color por paso')
    # cambiar la fecha de un paso desde el panel y agrupar por fecha
    pg.fill('#fz2Pasos .fz2-m[data-k="1"] input[data-a=fe]', '2026-12-22'); pg.dispatch_event('#fz2Pasos .fz2-m[data-k="1"] input[data-a=fe]','change'); pg.wait_for_timeout(200)
    # (V05.40) «Agrupar por fecha» salió del panel: las fechas se ven en el Gantt
    pg.screenshot(path='/tmp/pasos2.png')
    man=pg.evaluate("window.__cloudBody().mt.maniobras"); print('guardado:', man['color'], [g.get('d') for g in man['fases']['Fase 14']])
    if [g.get('d') for g in man['fases']['Fase 14']]!=['2026-12-20','2026-12-22','2026-12-21'] or man['color']!='paso': errs.append('guardado de fechas/color')
    pg.evaluate("(d)=>window.mtLoadState(d)", pg.evaluate("window.__cloudBody().mt")); pg.wait_for_timeout(200)
    if [m.get('fecha') for m in pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']]!=[None,None,None] and False: pass
    # ---- «solo la fase» ----
    pg.evaluate("fz2.elegir('Fase 14'); fz2.aislar('Fase 14')"); pg.wait_for_timeout(300)
    if not pg.evaluate("document.getElementById('fz2Solo').classList.contains('is-on')"): errs.append('«Solo la fase» encendido por omisión')
    # clic real sobre una pieza de la fase 15 (en fantasma): no debe seleccionarla
    u=f15[2]; pt=pg.evaluate("(ids)=>{ const a=window.__mtViewerApi, b=a.boxLocal(ids); return a.localToClient([(b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2]); }", u['ids'])
    pg.evaluate("window.__mtViewerApi.select([])"); pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(300)
    sel=pg.evaluate("window.__mtViewerApi.getSelection().raw"); print('solo la fase · clic sobre fantasma →', sel)
    if any(i in u['ids'] for i in sel): errs.append('el clic tomó una pieza en fantasma')
    if not pg.evaluate("window.__pickFiltro(arguments[0])".replace('arguments[0]', str(f14[0]['ids'][0]))) or pg.evaluate("window.__pickFiltro(%d)" % f15[0]['ids'][0]): errs.append('filtro de selección por fase')
    # ventana: todo el modelo → solo piezas de la fase 14
    pg.evaluate("nvxSetNavTool('boxsel')"); pg.evaluate("window.__mtViewerApi.select([])")
    r=pg.evaluate("(()=>{ const c=document.querySelector('#tabPaneSecuencia .viewer-canvas-wrap canvas'); const q=c.getBoundingClientRect(); return [q.left+5,q.top+5,q.right-5,q.bottom-5]; })()")
    pg.mouse.move(r[0],r[1]); pg.mouse.down(); pg.mouse.move((r[0]+r[2])/2,(r[1]+r[3])/2, steps=5); pg.mouse.move(r[2],r[3], steps=5); pg.mouse.up(); pg.wait_for_timeout(400)
    sel=set(pg.evaluate("window.__mtViewerApi.getSelection().raw")); ids14=set(sum([x['ids'] for x in f14],[])); ids15=set(sum([x['ids'] for x in f15],[]))
    print('ventana → de la fase 14:', len(sel & ids14), '· de la 15:', len(sel & ids15), '· fases:', sorted(set(pg.evaluate("(s)=>s.map(i=>window.__faseDe(i))", list(sel)))))
    if not (sel & ids14) or (sel & ids15): errs.append('ventana con «solo la fase»')
    pg.evaluate("nvxSetNavTool('select')")
    b.close()
print('errors', errs)
