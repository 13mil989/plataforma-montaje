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
    print('errors', errs)
    b.close()
