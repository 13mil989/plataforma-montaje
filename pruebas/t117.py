# V05.19: pestaña 2 · pasos de montaje «fase-paso» con clic (siguiente paso), Ctrl + clic (grupo), Alt + clic (quitar);
# cada fase empieza en el paso 1; la secuencia queda en el panel lateral; números 3D; se guarda con la obra
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(k++%2?'15':'14')}); }); window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    U=pg.evaluate("window.__mtUnidadesTodas().map(u=>({uid:u.uid,ids:u.ids,mark:u.mark,fase:window.__faseDe(u.ids[0])}))")
    f14=[u for u in U if u['fase']=='Fase 14']; f15=[u for u in U if u['fase']=='Fase 15']
    lado=pg.evaluate("(()=>{ const s=document.getElementById('fz2Side'); return s && s.offsetWidth>100 && getComputedStyle(s).display!=='none' })()")
    if not lado: errs.append('el panel lateral de la secuencia no se ve')
    clic=lambda u, ctrl=False, alt=False: pg.evaluate("([id,c,a])=>window.__mtClickHook({ctrlKey:c,metaKey:false,altKey:a}, id)", [u['ids'][0], ctrl, alt])
    pg.click('#fz2MAsig'); pg.wait_for_timeout(200)
    clic(f14[0]); clic(f14[1]); clic(f14[2], ctrl=True); clic(f14[3])
    E=pg.evaluate("fz2.manEstado('Fase 14')"); r=[(m['nom'],m['pz']) for m in E['maniobras']]; print('Fase 14:', r)
    if r!=[('14-1',1),('14-2',2),('14-3',1)]: errs.append('clic / ctrl+clic')
    clic(f14[1], alt=True); E=pg.evaluate("fz2.manEstado('Fase 14')"); r=[(m['nom'],m['pz']) for m in E['maniobras']]; print('Alt+clic:', r)
    if r!=[('14-1',1),('14-2',1),('14-3',1)]: errs.append('alt+clic quita')
    # otra fase: empieza en 1
    clic(f15[0]); clic(f15[1]); E=pg.evaluate("fz2.manEstado('Fase 15')"); r=[m['nom'] for m in E['maniobras']]; print('Fase 15:', r)
    if r!=['15-1','15-2']: errs.append('cada fase inicia en el paso 1')
    # clic real sobre el modelo
    pg.evaluate("fz2.marcar && 0"); u=f15[2]
    pt=pg.evaluate("(ids)=>{ const a=window.__mtViewerApi, b=a.boxLocal(ids); return a.localToClient([(b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2]); }", u['ids'])
    pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(300)
    E=pg.evaluate("fz2.manEstado('Fase 15')"); print('clic real →', [(m['nom'],m['pz']) for m in E['maniobras']])
    if len(E['maniobras'])!=3: errs.append('clic real sobre el modelo')
    # panel lateral
    pg.evaluate("fz2.elegir('Fase 14')"); pg.wait_for_timeout(200)
    filas=pg.evaluate("[...document.querySelectorAll('#fz2Pasos .fz2-m b')].map(b=>b.textContent)"); print('panel (fase):', filas)
    if filas!=['14-1','14-2','14-3']: errs.append('panel lateral fase')
    pg.wait_for_timeout(200)   # (V05.40) el panel siempre muestra el árbol
    pg.click('#fz2Pasos .fz2-tr-f[data-f="Fase 15"] [data-t=tog]'); pg.wait_for_timeout(200)   # (V05.35) árbol: las demás fases se abren con ▸
    filas=pg.evaluate("[...document.querySelectorAll('#fz2Pasos .fz2-m b')].map(b=>b.textContent)"); print('panel (todas):', filas)
    if filas!=['14-1','14-2','14-3','15-1','15-2','15-3']: errs.append('panel lateral todas')
    pg.wait_for_timeout(400)
    ne=pg.evaluate("[...document.querySelectorAll('#fz2Etq span')].filter(s=>s.style.display!=='none').map(s=>s.textContent)"); print('números 3D:', ne)
    if ne!=['14-1','14-2','14-3']: errs.append('números 3D')
    pg.screenshot(path='/tmp/pasos.png')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    if pg.evaluate("fz2.estado && window.__fz2.verMan"): errs.append('Esc sale de asignar')
    # reordenar desde el panel y guardar con la obra
    antes=pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']
    pg.click('#fz2Pasos .fz2-m[data-k="2"][data-f="Fase 14"] [data-a="up"]'); pg.wait_for_timeout(200)
    despues=pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']
    if despues[1]['uids']!=antes[2]['uids'] or despues[2]['uids']!=antes[1]['uids']: errs.append('reordenar (↑) desde el panel')
    mt=pg.evaluate("window.__cloudBody().mt"); man=(mt.get('maniobras') or {}).get('fases',{}); print('guardado:', {k:len(v) for k,v in man.items()})
    if len(man.get('Fase 14',[]))!=3 or len(man.get('Fase 15',[]))!=3: errs.append('guardado con la obra')
    b.close()
print('errors', errs)
