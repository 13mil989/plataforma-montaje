# V05.31: ejes del IFC (IfcGrid): se leen del archivo y se dibujan con su globo; botón «Ejes» en Visibilidad para encender/apagar
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
# nave.ifc + una retícula colocada 1 m a la derecha: el eje «2» (x local 23000) debe caer en la columna C1B (x = 24000 mm)
GRID='''#900=IFCCARTESIANPOINT((1000.,0.,0.));
#901=IFCAXIS2PLACEMENT3D(#900,$,$);
#902=IFCLOCALPLACEMENT(#10,#901);
#910=IFCCARTESIANPOINT((-1000.,-3000.));
#911=IFCCARTESIANPOINT((-1000.,20000.));
#912=IFCPOLYLINE((#910,#911));
#913=IFCGRIDAXIS('1',#912,.T.);
#920=IFCCARTESIANPOINT((23000.,-3000.));
#921=IFCCARTESIANPOINT((23000.,20000.));
#922=IFCPOLYLINE((#920,#921));
#923=IFCGRIDAXIS('2',#922,.T.);
#940=IFCCARTESIANPOINT((-4000.,0.));
#941=IFCCARTESIANPOINT((27000.,0.));
#942=IFCPOLYLINE((#940,#941));
#943=IFCGRIDAXIS('A',#942,.T.);
#950=IFCGRID('0000000000000000000950',$,'Ejes',$,$,#902,$,(#913,#923),(#943),$,$);
'''
ifc=open('pruebas/datos/nave.ifc').read().replace('ENDSEC;\nEND-ISO', GRID+'ENDSEC;\nEND-ISO')
assert '#950=IFCGRID' in ifc
STORE['modelos-ifc/o1/333/parte-000.gz']=gzip.compress(ifc.encode())
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: m.type=='warning' and 'Ejes' in m.text and errs.append(m.text[:200]))
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(2000)
    inf=pg.evaluate("window.__ejesInfo()"); print('ejes', {k:inf[k] for k in ('n','on','visible','rotulos')})
    if inf['n']!=3: errs.append('esperaba 3 ejes: %s'%inf['n'])
    if sorted(set(inf['rotulos']))!=['1','2','A'] or len(inf['rotulos'])!=6: errs.append('globos: %s'%inf['rotulos'])
    if not inf['visible']: errs.append('los ejes no se ven al abrir')
    s=inf['seg']; segs=[s[i:i+6] for i in range(0,len(s),6)]
    # columnas C1A (#27) y C1B (#39): centro en planta (x, z de three)
    for eje,col in ((0,27),(1,39)):
        bx=pg.evaluate("id=>window.__mtViewerApi.boxLocal([id])", col); cx=(bx[0]+bx[3])/2
        x0,x1=segs[eje][0],segs[eje][3]
        print('eje %d x=%.3f  columna #%d x=%.3f'%(eje+1,x0,col,cx))
        if abs(x0-cx)>0.02 or abs(x1-cx)>0.02: errs.append('eje %d no pasa por la columna #%d (%.3f vs %.3f)'%(eje+1,col,x0,cx))
    # eje A (y IFC = 0) pasa por las columnas de la fila A: misma z que C1A y C1B
    bz=pg.evaluate("window.__mtViewerApi.boxLocal([27])"); cz=(bz[2]+bz[5])/2
    if abs(segs[2][2]-cz)>0.02 or abs(segs[2][5]-cz)>0.02: errs.append('eje A fuera de la fila de columnas (%.3f vs %.3f)'%(segs[2][2],cz))
    # al nivel del desplante (y = base de las columnas)
    if abs(segs[0][1]-bz[1])>0.02: errs.append('ejes fuera del nivel 0: %.3f vs %.3f'%(segs[0][1],bz[1]))
    # longitud real: eje 1 mide 23 m
    if abs(abs(segs[0][5]-segs[0][2])-23)>0.02: errs.append('longitud del eje 1: %.3f'%abs(segs[0][5]-segs[0][2]))
    # botón grande en Visibilidad
    if not pg.evaluate("!!document.querySelector('#rbBar .rb-g[aria-label=\"Visibilidad\"] #btnEjesIfc')"): errs.append('falta el botón Ejes en Visibilidad')
    pg.screenshot(path='/tmp/t123a.png')
    pg.click('#btnEjesIfc'); pg.wait_for_timeout(300)
    inf=pg.evaluate("window.__ejesInfo()")
    if inf['visible'] or inf['on']: errs.append('no se apagaron')
    if pg.evaluate("document.getElementById('btnEjesIfc').classList.contains('active-toggle')"): errs.append('el botón sigue marcado')
    if pg.evaluate("localStorage.getItem('plat_ejes')")!='0': errs.append('no recuerda apagado')
    pg.click('#btnEjesIfc'); pg.wait_for_timeout(300)
    if not pg.evaluate("window.__ejesInfo().visible"): errs.append('no se volvieron a encender')
    # --- (V05.33) reabrir: la malla sale de la copia local y los ejes también
    pg.wait_for_timeout(1500); pg.evaluate("window.__geoPendiente")
    def reabrir():
        pg.goto('http://localhost:8766/beta/index.html'); pg.wait_for_timeout(2000)
        if pg.is_visible('#clEmail'): pg.fill('#clEmail','x@x.mx'); pg.fill('#clPass','123456'); pg.click('#clFormLogin button[type=submit]'); pg.wait_for_timeout(2500)
        abrir(pg); pg.wait_for_timeout(2500)
    reabrir()
    inf=pg.evaluate("window.__ejesInfo()"); print('desde copia local:', pg.evaluate("window.__geoDesdeCache"), inf['n'], inf['visible'])
    if not pg.evaluate("window.__geoDesdeCache"): errs.append('no abrió desde la copia local')
    if inf['n']!=3 or not inf['visible']: errs.append('ejes no se ven al abrir desde la copia local: %s'%inf['n'])
    seg0=inf['seg']
    # copia de antes (sin ejes guardados): se calculan aparte y quedan en el mismo lugar
    pg.evaluate("""()=>new Promise(res=>{ const r=indexedDB.open('plataforma-malla',1); r.onsuccess=()=>{ const db=r.result, tx=db.transaction('modelos','readwrite'), st=tx.objectStore('modelos'); const q=st.openCursor(); q.onsuccess=()=>{ const c=q.result; if(!c){ return; } const v=c.value; if(v && v.fmt){ delete v.ej; c.update(v); } c.continue(); }; tx.oncomplete=()=>res(); }; })""")
    reabrir(); pg.wait_for_timeout(2500)
    inf=pg.evaluate("window.__ejesInfo()"); print('copia vieja:', pg.evaluate("window.__geoDesdeCache"), inf['n'])
    if inf['n']!=3: errs.append('copia sin ejes: no se calcularon (%s)'%inf['n'])
    elif max(abs(a-b) for a,b in zip(sorted(inf['seg']),sorted(seg0)))>0.01: errs.append('copia sin ejes: posición distinta %s vs %s'%(inf['seg'][:6],seg0[:6]))
    ej=pg.evaluate("""()=>new Promise(res=>{ const r=indexedDB.open('plataforma-malla',1); r.onsuccess=()=>{ const st=r.result.transaction('modelos').objectStore('modelos'); const q=st.getAll(); q.onsuccess=()=>res(q.result.filter(v=>v&&v.fmt).map(v=>Array.isArray(v.ej)?v.ej.length:-1)); }; })""")
    print('ejes anotados en la copia:', ej)
    if 3 not in ej: errs.append('no se anotaron los ejes en la copia local')
    # Deseleccionar ya no está en la cinta
    if pg.is_visible('#rbBar #rbDesel'): errs.append('Deseleccionar sigue en la cinta')
    print('errors', errs)
    b.close()
