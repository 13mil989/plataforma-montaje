# V05.44: «💥 Separar» (vista explosionada) en el grupo Selección: montenes del techo hacia arriba y de muro hacia fuera;
# las piezas separadas se dibujan y se seleccionan en su nuevo lugar; «Juntar todo» las regresa exactas
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1600,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ifc=open('pruebas/datos/nave.ifc').read()
    lines=[l for l in ifc.split('\n') if l.startswith('#450=') or l.startswith('#451=')]
    print('L0 placement:', lines)
    GIRT='''#9001=IFCCARTESIANPOINT((-200.,0.,4000.));
#9002=IFCAXIS2PLACEMENT3D(#9001,#449,#9003);
#9003=IFCDIRECTION((1.,0.,0.));
#9004=IFCLOCALPLACEMENT(#10,#9002);
#9005=IFCBEAM('0000000000000000009005',$,'G1',$,$,#9004,#458,'G1',$);
#9011=IFCCARTESIANPOINT((24200.,0.,4000.));
#9012=IFCAXIS2PLACEMENT3D(#9011,#449,#9003);
#9014=IFCLOCALPLACEMENT(#10,#9012);
#9015=IFCBEAM('0000000000000000009015',$,'G2',$,$,#9014,#458,'G2',$);
'''
    STORE['modelos-ifc/o1/333/parte-000.gz']=gzip.compress(ifc.replace('ENDSEC;\nEND-ISO', GIRT+'ENDSEC;\nEND-ISO').encode())
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    if not pg.evaluate("!!document.querySelector('#rbBar .rb-g[aria-label=\"Selección\"] #btnExplode')"): errs.append('falta 💥 Separar en Selección')
    caja=lambda i: pg.evaluate("id=>window.__mtViewerApi.boxLocal([id])", i)
    todos=pg.evaluate("window.__mtViewerApi.allIds()")
    B0={i:caja(i) for i in todos}
    tipo=pg.evaluate("ids=>ids.map(i=>{const r=window.ifcIndex.parts.get(i); return r? r.type : ''})", todos)
    # automático: piezas ligeras horizontales
    n=pg.evaluate("window.__explotar({modo:'auto', dist:3})"); print('separadas:', n)
    if not n: errs.append('no separó nada')
    mov=[(i,[round(a-b0,3) for a,b0 in zip(caja(i)[:3],B0[i][:3])]) for i in todos]
    movidas=[(i,d) for i,d in mov if any(abs(x)>1e-6 for x in d)]
    print('movidas:', len(movidas), movidas[:4])
    arriba=[d for i,d in movidas if d==[0,3,0]]; fuera=[d for i,d in movidas if d[1]==0 and (abs(d[0])==3 or abs(d[2])==3)]
    print('arriba', len(arriba), 'fuera', len(fuera))
    if len(movidas)!=n or len(arriba)+len(fuera)!=n: errs.append('direcciones: %s'%movidas[:6])
    # (V05.46) faldón vs cubierta en la nave de prueba (a dos aguas, sin pesos): L1/L2… son correas de cubierta (arriba);
    # las piezas a media altura en los muros laterales son largueros de faldón (hacia fuera)
    nom=lambda i: pg.evaluate('id=>{const r=window.ifcIndex.parts.get(id); return r? r.name : ""}', i)
    for i,d in movidas:
        n_=nom(i); bx=B0[i]
        if n_.startswith('L') and d!=[0,3,0]: errs.append('correa de cubierta %s (%s) no fue arriba: %s'%(n_,i,d))
        if bx[1] < 8 and d==[0,3,0]: errs.append('pieza a media altura (%s, y=%.1f) mandada arriba'%(i,bx[1]))
        if n_.startswith('G') and not (d[1]==0 and abs(d[0])==3 and d[0]*((bx[0]+bx[3])/2)>0): errs.append('larguero de faldón %s no fue hacia fuera: %s'%(n_,d))
    if sorted(nom(i) for i,d in movidas if nom(i).startswith('G'))!=['G1','G2']: errs.append('no separó los largueros de faldón: %s'%[nom(i) for i,_ in movidas])
    print('nombres:', [(nom(i),d) for i,d in movidas][:12])
    cols=[i for i,t in zip(todos,tipo) if 'COLUMN' in (t or '')]
    if any(i in dict(movidas) for i in cols): errs.append('movió columnas')
    # se dibujan en su nuevo lugar: el vértice del lote coincide con la caja nueva
    i0,d0=movidas[0]
    c=pg.evaluate("id=>{ const a=window.__mtViewerApi; const b=a.boxLocal([id]); return [(b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2]; }", i0)
    # y se seleccionan ahí: clic en su centro proyectado
    pg.evaluate("window.__mtViewerApi.select([])")
    pt=pg.evaluate("c=>window.__mtViewerApi.localToClient(c)", c)
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(300)
    pg.evaluate("id=>{window.__mtViewerApi.select([id]); window.__mtViewerApi.focus();}", i0); pg.wait_for_timeout(600); pg.evaluate("window.__mtViewerApi.select([])"); pg.wait_for_timeout(200)
    pt=pg.evaluate("c=>window.__mtViewerApi.localToClient(c)", c)
    pg.mouse.click(pt['x'], pt['y']); pg.wait_for_timeout(400)
    sel=pg.evaluate("window.__mtViewerApi.getSelection().raw.map(Number)"); print('clic en la pieza separada →', sel, 'esperada', i0)
    if i0 not in sel: errs.append('la pieza separada no se selecciona en su nuevo lugar')
    pg.screenshot(path='/tmp/t129.png')
    # (V05.46) barra: más lejos sin volver a clasificar; la barra flotante aparece
    if not pg.is_visible('#exFlot'): errs.append('no aparece la barra flotante de separación')
    pg.evaluate("window.__explotarDist(6)"); pg.wait_for_timeout(100)
    mov2=dict((i,[round(a-b0,3) for a,b0 in zip(caja(i)[:3],B0[i][:3])]) for i,_ in movidas)
    print('a 6 m:', list(mov2.items())[:3])
    if any(abs(sum(abs(x) for x in d)-6)>1e-3 for d in mov2.values()): errs.append('la barra no lleva a 6 m: %s'%list(mov2.values())[:4])
    # con el control de la barra flotante (arrastre de la barra)
    pg.fill('#exFlotR','1.5'); pg.dispatch_event('#exFlotR','input'); pg.wait_for_timeout(100)
    if abs(pg.evaluate("window.__explotarInfo().dist")-1.5)>1e-6: errs.append('la barra flotante no ajusta la distancia')
    if pg.inner_text('#exFlotV')!='1.5 m': errs.append('rótulo de la barra: %s'%pg.inner_text('#exFlotV'))
    pg.evaluate("window.__explotarDist(3)")
    # separar la selección
    pg.evaluate("ids=>window.__mtViewerApi.select(ids)", todos[:2])
    n2=pg.evaluate("window.__explotar({modo:'sel', dist:2})"); print('selección separada:', n2)
    if n2!=2: errs.append('separar selección: %s'%n2)
    # juntar: todo vuelve exacto
    pg.evaluate("window.__juntar()")
    dif=max(max(abs(a-b0) for a,b0 in zip(caja(i),B0[i])) for i in todos); print('diferencia al juntar:', dif)
    if dif>1e-4: errs.append('juntar no regresa exacto: %s'%dif)
    if pg.is_visible('#exFlot'): errs.append('la barra flotante sigue después de juntar')
    # botón: sin selección separa montenes; otra vez, junta
    pg.evaluate("window.__mtViewerApi.select([])"); pg.evaluate("window.__explotarBoton()")
    if not pg.evaluate("window.__explotadas()"): errs.append('el botón no separó')
    pg.evaluate("window.__explotarBoton()")
    if pg.evaluate("window.__explotadas()"): errs.append('el botón no juntó')
    print('errors', errs)
    b.close()
