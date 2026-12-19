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
#9101=IFCCARTESIANPOINT((30000.,0.,0.));
#9102=IFCDIRECTION((0.,0.,1.));
#9103=IFCDIRECTION((1.,0.,0.));
#9104=IFCAXIS2PLACEMENT3D(#9101,#9102,#9103);
#9105=IFCLOCALPLACEMENT(#10,#9104);
#9106=IFCCARTESIANPOINT((0.,0.,0.));
#9107=IFCAXIS2PLACEMENT3D(#9106,$,$);
#9108=IFCDIRECTION((0.,0.,1.));
#9109=IFCEXTRUDEDAREASOLID(#13,#9107,#9108,5000.0);
#9110=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9109));
#9111=IFCPRODUCTDEFINITIONSHAPE($,$,(#9110));
#9112=IFCCOLUMN('0000000000000000009112',$,'CA',$,$,#9105,#9111,'CA',$);
#9113=IFCCARTESIANPOINT((24150.,0.,4800.));
#9114=IFCDIRECTION((1.,0.,0.));
#9115=IFCDIRECTION((0.,1.,0.));
#9116=IFCAXIS2PLACEMENT3D(#9113,#9114,#9115);
#9117=IFCLOCALPLACEMENT(#10,#9116);
#9118=IFCCARTESIANPOINT((0.,0.,0.));
#9119=IFCAXIS2PLACEMENT3D(#9118,$,$);
#9120=IFCDIRECTION((0.,0.,1.));
#9121=IFCEXTRUDEDAREASOLID(#14,#9119,#9120,5850.0);
#9122=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9121));
#9123=IFCPRODUCTDEFINITIONSHAPE($,$,(#9122));
#9124=IFCBEAM('0000000000000000009124',$,'VA',$,$,#9117,#9123,'VA',$);
#9125=IFCCARTESIANPOINT((30000.,14000.,0.));
#9126=IFCDIRECTION((0.,0.,1.));
#9127=IFCDIRECTION((1.,0.,0.));
#9128=IFCAXIS2PLACEMENT3D(#9125,#9126,#9127);
#9129=IFCLOCALPLACEMENT(#10,#9128);
#9130=IFCCARTESIANPOINT((0.,0.,0.));
#9131=IFCAXIS2PLACEMENT3D(#9130,$,$);
#9132=IFCDIRECTION((0.,0.,1.));
#9133=IFCEXTRUDEDAREASOLID(#13,#9131,#9132,5000.0);
#9134=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9133));
#9135=IFCPRODUCTDEFINITIONSHAPE($,$,(#9134));
#9136=IFCCOLUMN('0000000000000000009136',$,'CA',$,$,#9129,#9135,'CA',$);
#9137=IFCCARTESIANPOINT((24150.,14000.,4800.));
#9138=IFCDIRECTION((1.,0.,0.));
#9139=IFCDIRECTION((0.,1.,0.));
#9140=IFCAXIS2PLACEMENT3D(#9137,#9138,#9139);
#9141=IFCLOCALPLACEMENT(#10,#9140);
#9142=IFCCARTESIANPOINT((0.,0.,0.));
#9143=IFCAXIS2PLACEMENT3D(#9142,$,$);
#9144=IFCDIRECTION((0.,0.,1.));
#9145=IFCEXTRUDEDAREASOLID(#14,#9143,#9144,5850.0);
#9146=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9145));
#9147=IFCPRODUCTDEFINITIONSHAPE($,$,(#9146));
#9148=IFCBEAM('0000000000000000009148',$,'VA',$,$,#9141,#9147,'VA',$);
#9149=IFCCARTESIANPOINT((30000.,28000.,0.));
#9150=IFCDIRECTION((0.,0.,1.));
#9151=IFCDIRECTION((1.,0.,0.));
#9152=IFCAXIS2PLACEMENT3D(#9149,#9150,#9151);
#9153=IFCLOCALPLACEMENT(#10,#9152);
#9154=IFCCARTESIANPOINT((0.,0.,0.));
#9155=IFCAXIS2PLACEMENT3D(#9154,$,$);
#9156=IFCDIRECTION((0.,0.,1.));
#9157=IFCEXTRUDEDAREASOLID(#13,#9155,#9156,5000.0);
#9158=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9157));
#9159=IFCPRODUCTDEFINITIONSHAPE($,$,(#9158));
#9160=IFCCOLUMN('0000000000000000009160',$,'CA',$,$,#9153,#9159,'CA',$);
#9161=IFCCARTESIANPOINT((24150.,28000.,4800.));
#9162=IFCDIRECTION((1.,0.,0.));
#9163=IFCDIRECTION((0.,1.,0.));
#9164=IFCAXIS2PLACEMENT3D(#9161,#9162,#9163);
#9165=IFCLOCALPLACEMENT(#10,#9164);
#9166=IFCCARTESIANPOINT((0.,0.,0.));
#9167=IFCAXIS2PLACEMENT3D(#9166,$,$);
#9168=IFCDIRECTION((0.,0.,1.));
#9169=IFCEXTRUDEDAREASOLID(#14,#9167,#9168,5850.0);
#9170=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9169));
#9171=IFCPRODUCTDEFINITIONSHAPE($,$,(#9170));
#9172=IFCBEAM('0000000000000000009172',$,'VA',$,$,#9165,#9171,'VA',$);
#9173=IFCCARTESIANPOINT((30000.,42000.,0.));
#9174=IFCDIRECTION((0.,0.,1.));
#9175=IFCDIRECTION((1.,0.,0.));
#9176=IFCAXIS2PLACEMENT3D(#9173,#9174,#9175);
#9177=IFCLOCALPLACEMENT(#10,#9176);
#9178=IFCCARTESIANPOINT((0.,0.,0.));
#9179=IFCAXIS2PLACEMENT3D(#9178,$,$);
#9180=IFCDIRECTION((0.,0.,1.));
#9181=IFCEXTRUDEDAREASOLID(#13,#9179,#9180,5000.0);
#9182=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9181));
#9183=IFCPRODUCTDEFINITIONSHAPE($,$,(#9182));
#9184=IFCCOLUMN('0000000000000000009184',$,'CA',$,$,#9177,#9183,'CA',$);
#9185=IFCCARTESIANPOINT((24150.,42000.,4800.));
#9186=IFCDIRECTION((1.,0.,0.));
#9187=IFCDIRECTION((0.,1.,0.));
#9188=IFCAXIS2PLACEMENT3D(#9185,#9186,#9187);
#9189=IFCLOCALPLACEMENT(#10,#9188);
#9190=IFCCARTESIANPOINT((0.,0.,0.));
#9191=IFCAXIS2PLACEMENT3D(#9190,$,$);
#9192=IFCDIRECTION((0.,0.,1.));
#9193=IFCEXTRUDEDAREASOLID(#14,#9191,#9192,5850.0);
#9194=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9193));
#9195=IFCPRODUCTDEFINITIONSHAPE($,$,(#9194));
#9196=IFCBEAM('0000000000000000009196',$,'VA',$,$,#9189,#9195,'VA',$);
#9197=IFCCARTESIANPOINT((30000.,56000.,0.));
#9198=IFCDIRECTION((0.,0.,1.));
#9199=IFCDIRECTION((1.,0.,0.));
#9200=IFCAXIS2PLACEMENT3D(#9197,#9198,#9199);
#9201=IFCLOCALPLACEMENT(#10,#9200);
#9202=IFCCARTESIANPOINT((0.,0.,0.));
#9203=IFCAXIS2PLACEMENT3D(#9202,$,$);
#9204=IFCDIRECTION((0.,0.,1.));
#9205=IFCEXTRUDEDAREASOLID(#13,#9203,#9204,5000.0);
#9206=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9205));
#9207=IFCPRODUCTDEFINITIONSHAPE($,$,(#9206));
#9208=IFCCOLUMN('0000000000000000009208',$,'CA',$,$,#9201,#9207,'CA',$);
#9209=IFCCARTESIANPOINT((24150.,56000.,4800.));
#9210=IFCDIRECTION((1.,0.,0.));
#9211=IFCDIRECTION((0.,1.,0.));
#9212=IFCAXIS2PLACEMENT3D(#9209,#9210,#9211);
#9213=IFCLOCALPLACEMENT(#10,#9212);
#9214=IFCCARTESIANPOINT((0.,0.,0.));
#9215=IFCAXIS2PLACEMENT3D(#9214,$,$);
#9216=IFCDIRECTION((0.,0.,1.));
#9217=IFCEXTRUDEDAREASOLID(#14,#9215,#9216,5850.0);
#9218=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9217));
#9219=IFCPRODUCTDEFINITIONSHAPE($,$,(#9218));
#9220=IFCBEAM('0000000000000000009220',$,'VA',$,$,#9213,#9219,'VA',$);
#9221=IFCCARTESIANPOINT((25000.,0.,5040.));
#9222=IFCDIRECTION((0.,1.,0.));
#9223=IFCDIRECTION((1.,0.,0.));
#9224=IFCAXIS2PLACEMENT3D(#9221,#9222,#9223);
#9225=IFCLOCALPLACEMENT(#10,#9224);
#9226=IFCCARTESIANPOINT((0.,0.,0.));
#9227=IFCAXIS2PLACEMENT3D(#9226,$,$);
#9228=IFCDIRECTION((0.,0.,1.));
#9229=IFCEXTRUDEDAREASOLID(#15,#9227,#9228,56000.0);
#9230=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9229));
#9231=IFCPRODUCTDEFINITIONSHAPE($,$,(#9230));
#9232=IFCBEAM('0000000000000000009232',$,'P1',$,$,#9225,#9231,'P1',$);
#9233=IFCCARTESIANPOINT((27000.,0.,5040.));
#9234=IFCDIRECTION((0.,1.,0.));
#9235=IFCDIRECTION((1.,0.,0.));
#9236=IFCAXIS2PLACEMENT3D(#9233,#9234,#9235);
#9237=IFCLOCALPLACEMENT(#10,#9236);
#9238=IFCCARTESIANPOINT((0.,0.,0.));
#9239=IFCAXIS2PLACEMENT3D(#9238,$,$);
#9240=IFCDIRECTION((0.,0.,1.));
#9241=IFCEXTRUDEDAREASOLID(#15,#9239,#9240,56000.0);
#9242=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9241));
#9243=IFCPRODUCTDEFINITIONSHAPE($,$,(#9242));
#9244=IFCBEAM('0000000000000000009244',$,'P2',$,$,#9237,#9243,'P2',$);
#9245=IFCCARTESIANPOINT((29000.,0.,5040.));
#9246=IFCDIRECTION((0.,1.,0.));
#9247=IFCDIRECTION((1.,0.,0.));
#9248=IFCAXIS2PLACEMENT3D(#9245,#9246,#9247);
#9249=IFCLOCALPLACEMENT(#10,#9248);
#9250=IFCCARTESIANPOINT((0.,0.,0.));
#9251=IFCAXIS2PLACEMENT3D(#9250,$,$);
#9252=IFCDIRECTION((0.,0.,1.));
#9253=IFCEXTRUDEDAREASOLID(#15,#9251,#9252,56000.0);
#9254=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9253));
#9255=IFCPRODUCTDEFINITIONSHAPE($,$,(#9254));
#9256=IFCBEAM('0000000000000000009256',$,'P3',$,$,#9249,#9255,'P3',$);
#9257=IFCCARTESIANPOINT((24200.,0.,6500.));
#9258=IFCDIRECTION((0.,1.,0.));
#9259=IFCDIRECTION((1.,0.,0.));
#9260=IFCAXIS2PLACEMENT3D(#9257,#9258,#9259);
#9261=IFCLOCALPLACEMENT(#10,#9260);
#9262=IFCCARTESIANPOINT((0.,0.,0.));
#9263=IFCAXIS2PLACEMENT3D(#9262,$,$);
#9264=IFCDIRECTION((0.,0.,1.));
#9265=IFCEXTRUDEDAREASOLID(#15,#9263,#9264,56000.0);
#9266=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9265));
#9267=IFCPRODUCTDEFINITIONSHAPE($,$,(#9266));
#9268=IFCBEAM('0000000000000000009268',$,'F1',$,$,#9261,#9267,'F1',$);
#9269=IFCCARTESIANPOINT((24200.,0.,8000.));
#9270=IFCDIRECTION((0.,1.,0.));
#9271=IFCDIRECTION((1.,0.,0.));
#9272=IFCAXIS2PLACEMENT3D(#9269,#9270,#9271);
#9273=IFCLOCALPLACEMENT(#10,#9272);
#9274=IFCCARTESIANPOINT((0.,0.,0.));
#9275=IFCAXIS2PLACEMENT3D(#9274,$,$);
#9276=IFCDIRECTION((0.,0.,1.));
#9277=IFCEXTRUDEDAREASOLID(#15,#9275,#9276,56000.0);
#9278=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9277));
#9279=IFCPRODUCTDEFINITIONSHAPE($,$,(#9278));
#9280=IFCBEAM('0000000000000000009280',$,'F2',$,$,#9273,#9279,'F2',$);
#9281=IFCCARTESIANPOINT((30200.,0.,2500.));
#9282=IFCDIRECTION((0.,1.,0.));
#9283=IFCDIRECTION((1.,0.,0.));
#9284=IFCAXIS2PLACEMENT3D(#9281,#9282,#9283);
#9285=IFCLOCALPLACEMENT(#10,#9284);
#9286=IFCCARTESIANPOINT((0.,0.,0.));
#9287=IFCAXIS2PLACEMENT3D(#9286,$,$);
#9288=IFCDIRECTION((0.,0.,1.));
#9289=IFCEXTRUDEDAREASOLID(#15,#9287,#9288,56000.0);
#9290=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9289));
#9291=IFCPRODUCTDEFINITIONSHAPE($,$,(#9290));
#9292=IFCBEAM('0000000000000000009292',$,'F3',$,$,#9285,#9291,'F3',$);
#9293=IFCCARTESIANPOINT((24200.,0.,3000.));
#9294=IFCDIRECTION((0.,1.,0.));
#9295=IFCDIRECTION((1.,0.,0.));
#9296=IFCAXIS2PLACEMENT3D(#9293,#9294,#9295);
#9297=IFCLOCALPLACEMENT(#10,#9296);
#9298=IFCCARTESIANPOINT((0.,0.,0.));
#9299=IFCAXIS2PLACEMENT3D(#9298,$,$);
#9300=IFCDIRECTION((0.,0.,1.));
#9301=IFCEXTRUDEDAREASOLID(#15,#9299,#9300,56000.0);
#9302=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9301));
#9303=IFCPRODUCTDEFINITIONSHAPE($,$,(#9302));
#9304=IFCBEAM('0000000000000000009304',$,'I1',$,$,#9297,#9303,'I1',$);
#9500=IFCRECTANGLEPROFILEDEF(.AREA.,'C',$,60.,200.);
#9501=IFCCARTESIANPOINT((24500.,0.,5100.));
#9502=IFCDIRECTION((0.,1.,0.));
#9503=IFCDIRECTION((1.,0.,0.));
#9504=IFCAXIS2PLACEMENT3D(#9501,#9502,#9503);
#9505=IFCLOCALPLACEMENT(#10,#9504);
#9506=IFCCARTESIANPOINT((0.,0.,0.));
#9507=IFCAXIS2PLACEMENT3D(#9506,$,$);
#9508=IFCDIRECTION((0.,0.,1.));
#9509=IFCEXTRUDEDAREASOLID(#9500,#9507,#9508,56000.0);
#9510=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9509));
#9511=IFCPRODUCTDEFINITIONSHAPE($,$,(#9510));
#9512=IFCBEAM('0000000000000000009512',$,'CV1',$,$,#9505,#9511,'CV1',$);
#9513=IFCCARTESIANPOINT((-130.,0.,8700.));
#9514=IFCDIRECTION((0.,1.,0.));
#9515=IFCDIRECTION((0.,0.,1.));
#9516=IFCAXIS2PLACEMENT3D(#9513,#9514,#9515);
#9517=IFCLOCALPLACEMENT(#10,#9516);
#9518=IFCCARTESIANPOINT((0.,0.,0.));
#9519=IFCAXIS2PLACEMENT3D(#9518,$,$);
#9520=IFCDIRECTION((0.,0.,1.));
#9521=IFCEXTRUDEDAREASOLID(#9500,#9519,#9520,56000.0);
#9522=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9521));
#9523=IFCPRODUCTDEFINITIONSHAPE($,$,(#9522));
#9524=IFCBEAM('0000000000000000009524',$,'GH1',$,$,#9517,#9523,'GH1',$);
#9525=IFCCARTESIANPOINT((24250.,0.,8700.));
#9526=IFCDIRECTION((0.,1.,0.));
#9527=IFCDIRECTION((0.,0.,1.));
#9528=IFCAXIS2PLACEMENT3D(#9525,#9526,#9527);
#9529=IFCLOCALPLACEMENT(#10,#9528);
#9530=IFCCARTESIANPOINT((0.,0.,0.));
#9531=IFCAXIS2PLACEMENT3D(#9530,$,$);
#9532=IFCDIRECTION((0.,0.,1.));
#9533=IFCEXTRUDEDAREASOLID(#9500,#9531,#9532,56000.0);
#9534=IFCSHAPEREPRESENTATION(#5,'Body','SweptSolid',(#9533));
#9535=IFCPRODUCTDEFINITIONSHAPE($,$,(#9534));
#9536=IFCBEAM('0000000000000000009536',$,'GH2',$,$,#9529,#9535,'GH2',$);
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
    if len(movidas)!=n: errs.append('direcciones: %s'%movidas[:6])
    # (V05.46) faldón vs cubierta en la nave de prueba (a dos aguas, sin pesos): L1/L2… son correas de cubierta (arriba);
    # las piezas a media altura en los muros laterales son largueros de faldón (hacia fuera)
    nom=lambda i: pg.evaluate('id=>{const r=window.ifcIndex.parts.get(id); return r? r.name : ""}', i)
    for i,d in movidas:
        n_=nom(i); bx=B0[i]
        if n_.startswith('L') and d!=[0,3,0]: errs.append('correa de cubierta %s (%s) no fue arriba: %s'%(n_,i,d))
    # (V05.47) cubierta escalonada: anexo a un agua a la derecha
    ESP={'CV1':[0,3,0],'GH1':[-3,0,0],'GH2':[3,0,0],'G1':[-3,0,0],'G2':[0,-3,0],'I1':[0,-3,0],'F1':[3,0,0],'F2':[3,0,0],'F3':[3,0,0],'P1':[0,3,0],'P2':[0,3,0],'P3':[0,3,0]}
    got={nom(i):[round(x,3) for x in d] for i,d in movidas}
    print('cubierta escalonada:', {k:got.get(k) for k in ESP})
    for k,v in ESP.items():
        if got.get(k)!=[float(x) for x in v]: errs.append('%s: esperaba %s, salió %s'%(k,v,got.get(k)))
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
