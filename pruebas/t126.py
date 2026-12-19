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
    # Esc cierra
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    if pg.is_visible('#fz2Org .fo-win'): errs.append('Esc no cerró')
    print('errors', errs)
    b.close()
