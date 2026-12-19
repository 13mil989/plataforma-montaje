# V05.36: organizador (tablero): columnas = etapas, tarjetas = fases que se arrastran entre columnas (Ctrl + clic para varias);
# a la derecha los pasos de la fase: arrastrar al borde = cambiar el orden, al centro = unir en grupo; ⇤ Separar
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1700,'height':950}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(['14','15','16'][k++%3])}); }); window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    U=pg.evaluate("window.__mtUnidadesTodas().map(u=>({uid:u.uid,ids:u.ids,fase:window.__faseDe(u.ids[0])}))")
    f14=[u for u in U if u['fase']=='Fase 14']
    clic=lambda u: pg.evaluate("id=>window.__mtClickHook({ctrlKey:false,metaKey:false,altKey:false}, id)", u['ids'][0])
    pg.evaluate("fz2.elegir('Fase 14')"); pg.click('#fz2MAsig'); pg.wait_for_timeout(150)
    for u in f14[:4]: clic(u)                       # 14-1 … 14-4
    pg.evaluate("fz2.manVer(false)")
    uids=lambda: [m['uids'] for m in pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']]
    u0=uids()
    # abrir desde la cinta
    pg.click('#fz2Bar button:has-text("Organizar")'); pg.wait_for_timeout(300)
    if not pg.is_visible('#fz2Org .fo-win'): errs.append('no abrió el organizador')
    # (V05.42) ocupa toda la ventana y tiene botón de pantalla completa
    wb=pg.locator('#fz2Org .fo-win').bounding_box(); print('ventana:', wb)
    if wb['width']<1690 or wb['height']<940: errs.append('el organizador no ocupa toda la ventana: %s'%wb)
    if not pg.is_visible('#foFs'): errs.append('falta el botón de pantalla completa')
    col=pg.evaluate("getComputedStyle(document.querySelector('#foBoard .fo-card b')).color"); print('color nombre fase:', col)
    if col!='rgb(15, 23, 42)': errs.append('nombre de fase poco legible: %s'%col)
    cols=pg.evaluate("[...document.querySelectorAll('#foBoard .fo-col')].map(c=>c.dataset.e)"); print('columnas:', cols)
    if cols!=['-1','new']: errs.append('columnas iniciales: %s'%cols)
    # arrastrar Fase 15 a «Nueva etapa» → crea Etapa 1 con ella
    pg.drag_and_drop('#foBoard .fo-card[data-f="Fase 15"]', '#foBoard .fo-col.nueva'); pg.wait_for_timeout(200)
    A=pg.evaluate("fz2.arbol()"); print('tras soltar en nueva:', A['etapas'])
    if A['etapas']!=[{'n':'Etapa 1','f':['Fase 15']}]: errs.append('soltar en nueva etapa')
    # renombrar en la columna
    pg.fill('#foBoard .fo-col[data-e="0"] .fo-ch input', 'Cubierta'); pg.press('#foBoard .fo-col[data-e="0"] .fo-ch input', 'Enter'); pg.wait_for_timeout(150)
    if pg.evaluate("fz2.arbol().etapas[0].n")!='Cubierta': errs.append('renombrar etapa')
    # varias fases con Ctrl + clic → arrastre a la etapa
    pg.click('#foBoard .fo-card[data-f="Fase 14"]'); pg.click('#foBoard .fo-card[data-f="Fase 16"]', modifiers=['Control']); pg.wait_for_timeout(100)
    pg.drag_and_drop('#foBoard .fo-card[data-f="Fase 16"]', '#foBoard .fo-col[data-e="0"]'); pg.wait_for_timeout(200)
    A=pg.evaluate("fz2.arbol()"); print('varias:', A['etapas'], A['sueltas'])
    if sorted(A['etapas'][0]['f'])!=['Fase 14','Fase 15','Fase 16'] or A['sueltas']: errs.append('mover varias fases')
    # de regreso a «Sin etapa»
    pg.drag_and_drop('#foBoard .fo-card[data-f="Fase 16"]', '#foBoard .fo-col[data-e="-1"]'); pg.wait_for_timeout(200)
    if pg.evaluate("fz2.arbol().sueltas")!=['Fase 16']: errs.append('sacar a «Sin etapa»')
    pg.screenshot(path='/tmp/t126a.png')
    # pasos de la Fase 14 a la derecha
    pg.click('#foBoard .fo-card[data-f="Fase 14"]'); pg.wait_for_timeout(150)
    n=pg.evaluate("document.querySelectorAll('#foSteps .fo-step').length"); print('pasos a la derecha:', n)
    if n!=4: errs.append('pasos de la fase: %s'%n)
    # arrastrar 14-4 al borde de arriba de 14-1 → queda primero
    bb=pg.locator('#foSteps .fo-step[data-k="0"]').bounding_box()
    pg.drag_and_drop('#foSteps .fo-step[data-k="3"]', '#foSteps .fo-step[data-k="0"]', target_position={'x':bb['width']/2,'y':3}); pg.wait_for_timeout(200)
    print('reordenar:', uids()==[u0[3],u0[0],u0[1],u0[2]])
    if uids()!=[u0[3],u0[0],u0[1],u0[2]]: errs.append('reordenar arrastrando')
    # arrastrar el 2º al centro del 1º → se unen en grupo
    bb=pg.locator('#foSteps .fo-step[data-k="0"]').bounding_box()
    pg.drag_and_drop('#foSteps .fo-step[data-k="1"]', '#foSteps .fo-step[data-k="0"]', target_position={'x':bb['width']/2,'y':bb['height']/2}); pg.wait_for_timeout(200)
    g=uids(); print('unir:', [len(x) for x in g])
    if [len(x) for x in g]!=[2,1,1]: errs.append('unir arrastrando al centro: %s'%[len(x) for x in g])
    if not pg.is_visible('#foSteps .fo-step[data-k="0"] [data-o=sep]'): errs.append('falta ⇤ Separar en el grupo')
    pg.screenshot(path='/tmp/t126b.png')
    pg.click('#foSteps .fo-step[data-k="0"] [data-o=sep]'); pg.wait_for_timeout(150)
    if [len(x) for x in uids()]!=[1,1,1,1]: errs.append('separar: %s'%[len(x) for x in uids()])
    # deshacer desde el organizador
    pg.click('#fz2Org [data-o=undo]'); pg.wait_for_timeout(150)
    if [len(x) for x in uids()]!=[2,1,1]: errs.append('deshacer en el organizador')
    # (V05.37) rango principal: nombre del proyecto, y «⇧» convierte una etapa en el proyecto
    pg.fill('#foProj', 'OBRA X'); pg.press('#foProj', 'Enter'); pg.wait_for_timeout(150)
    if pg.evaluate("window.__fz2ManGet().proyecto")!='OBRA X': errs.append('nombre del proyecto no se guarda')
    pg.evaluate("fz2.etNueva('AQUIPSA')"); pg.wait_for_timeout(150)
    i=pg.evaluate("fz2.arbol().etapas.findIndex(e=>e.n==='AQUIPSA')")
    pg.click('#foBoard .fo-col[data-e="%d"] [data-o=principal]'%i); pg.wait_for_timeout(150)
    A=pg.evaluate("fz2.arbol()"); pj=pg.input_value('#foProj'); print('principal:', pj, [e['n'] for e in A['etapas']])
    if pj!='AQUIPSA' or 'AQUIPSA' in [e['n'] for e in A['etapas']]: errs.append('⇧ subir etapa a principal')
    pg.keyboard.press('Escape'); pg.evaluate("fz2.organizar(false)"); pg.wait_for_timeout(150)
    if 'AQUIPSA' not in pg.inner_text('#fz2Pasos .fz2-tr-p'): errs.append('el árbol no muestra el proyecto')
    pg.evaluate("fz2.organizar(true)"); pg.wait_for_timeout(150)
    # (V05.38) sub-etapas: ⇥ en la columna la vuelve sub-etapa de la anterior; arrastrar su encabezado también
    pg.evaluate("fz2.etNueva('Etapa 2')"); pg.wait_for_timeout(150)
    i2=pg.evaluate("fz2.arbol().etapas.findIndex(e=>e.n==='Etapa 2')")
    pg.click('#foBoard .fo-col[data-e="%d"] > .fo-ch [data-o=ein]'%i2); pg.wait_for_timeout(150)
    A=pg.evaluate("fz2.arbol()"); print('sub-etapa:', A['etapas'])
    if [e.get('p') for e in A['etapas'] if e['n']=='Etapa 2']!=['Cubierta']: errs.append('⇥ sub-etapa')
    if not pg.evaluate("!!document.querySelector('#foBoard .fo-col.padre .fo-sub .fo-col.hija')"): errs.append('la sub-etapa no se ve dentro de su etapa')
    # una fase a la sub-etapa: cuenta en la etapa padre y sigue el orden del árbol
    pg.drag_and_drop('#foBoard .fo-card[data-f="Fase 16"]', '#foBoard .fo-col[data-e="%d"]'%i2); pg.wait_for_timeout(150)
    A=pg.evaluate("fz2.arbol()"); print('orden:', A['orden'])
    if A['orden'][-1]!='Fase 16' or A['sueltas']: errs.append('fase en sub-etapa: %s'%A)
    pg.screenshot(path='/tmp/t126c.png')
    # ⇤ la regresa al nivel de arriba
    pg.click('#foBoard .fo-col[data-e="%d"] > .fo-ch [data-o=eout]'%i2); pg.wait_for_timeout(150)
    if [e.get('p') for e in pg.evaluate("fz2.arbol()")['etapas'] if e['n']=='Etapa 2']!=[None]: errs.append('⇤ salir de la etapa')
    # arrastrar el encabezado de Etapa 2 sobre Cubierta → sub-etapa otra vez
    pg.drag_and_drop('#foBoard .fo-col[data-e="%d"] > .fo-ch .h'%i2, '#foBoard .fo-col[data-e="0"] > .fo-cards'); pg.wait_for_timeout(150)
    if [e.get('p') for e in pg.evaluate("fz2.arbol()")['etapas'] if e['n']=='Etapa 2']!=['Cubierta']: errs.append('arrastrar encabezado → sub-etapa')
    # no se puede meter una etapa dentro de su propia sub-etapa
    pg.evaluate("i=>fz2.etPadre(0, fz2.arbol && (window.__fz2ManGet().etapas.find(e=>e.n==='Etapa 2')||{}).id)")
    if [e.get('p') for e in pg.evaluate("fz2.arbol()")['etapas'] if e['n']=='Cubierta']!=[None]: errs.append('ciclo de etapas permitido')
    # se guarda y vuelve igual
    G=pg.evaluate("window.__fz2ManGet()"); pg.evaluate("g=>{ window.__fz2ManSet(null); window.__fz2ManSet(g); }", G)
    if [e.get('p') for e in pg.evaluate("fz2.arbol()")['etapas'] if e['n']=='Etapa 2']!=['Cubierta']: errs.append('sub-etapas no se guardan')
    # árbol lateral: la sub-etapa dentro de su etapa
    pg.evaluate("fz2.organizar(false)"); pg.wait_for_timeout(150)
    if not pg.evaluate("!!document.querySelector('#fz2Pasos .fz2-tr-e.sub')"): errs.append('el árbol no muestra la sub-etapa')
    # (V05.39) ramificaciones: diagrama con proyecto › etapas › sub-etapas › fases › pasos
    pg.evaluate("fz2.organizar(false)"); pg.click('#fz2Bar button:has-text("Ramificaciones")'); pg.wait_for_timeout(300)
    if not pg.is_visible('#foDiag .dz-tree'): errs.append('la liga no abre las ramificaciones')
    if pg.is_visible('#foBoard'): errs.append('el tablero sigue visible en el diagrama')
    niv=pg.evaluate("[...document.querySelectorAll('#foDiag .dz-n')].map(n=>n.className.replace('dz-n ','').split(' ')[0]+':'+n.querySelector('b').textContent.trim())"); print('ramas:', niv)
    if 'dz-p:🏗 AQUIPSA' not in niv or 'dz-e:🗂 Cubierta' not in niv or 'dz-e:📁 Etapa 2' not in niv or 'dz-f:Fase 16' not in niv: errs.append('ramas: %s'%niv)
    chips=pg.evaluate("[...document.querySelectorAll('#foDiag .dz-chip')].map(c=>c.textContent)"); print('pasos:', chips)
    if not chips or not chips[0].startswith('14-1'): errs.append('pasos en el diagrama: %s'%chips)
    # Etapa 2 cuelga de Cubierta (rama anidada)
    if not pg.evaluate("!!document.evaluate(\"//div[contains(@class,'dz-e') and contains(.,'Cubierta')]/following-sibling::ul//div[contains(@class,'dz-e') and contains(.,'Etapa 2')]\", document, null, 9, null).singleNodeValue"): errs.append('Etapa 2 no cuelga de Cubierta')
    pg.screenshot(path='/tmp/t126d.png')
    pg.uncheck('#dzPasos'); pg.wait_for_timeout(150)
    if pg.evaluate("document.querySelectorAll('#foDiag .dz-chip').length"): errs.append('ocultar pasos')
    pg.click('#fz2Org [data-o=vtab]'); pg.wait_for_timeout(150)
    if not pg.is_visible('#foBoard') or pg.is_visible('#foDiag'): errs.append('volver al tablero')
    if '24/' in pg.evaluate("fz2.organizar(true), document.querySelector('#foSteps .fo-sh small')?.textContent || ''"): errs.append('sigue el conteo de ensambles')
    # Esc cierra
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    if pg.is_visible('#fz2Org .fo-win'): errs.append('Esc no cerró')
    print('errors', errs)
    b.close()
