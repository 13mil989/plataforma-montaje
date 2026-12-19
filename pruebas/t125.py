# V05.35: árbol del proyecto en el panel de pasos: Proyecto › Etapas (agrupan fases) › Fases (agrupan pasos) › Pasos;
# herramientas para salir de un grupo o unirse a uno: fase ⇤/⇥/lista de etapas · paso ⇥ (unir al anterior) / ⇤ (separar grupo)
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
    clic=lambda u, ctrl=False: pg.evaluate("([id,c])=>window.__mtClickHook({ctrlKey:c,metaKey:false,altKey:false}, id)", [u['ids'][0], ctrl])
    pg.evaluate("fz2.elegir('Fase 14')"); pg.click('#fz2MAsig'); pg.wait_for_timeout(150)
    clic(f14[0]); clic(f14[1]); clic(f14[2]); clic(f14[3], ctrl=True)    # 14-1, 14-2, 14-3 (2 piezas)
    pg.evaluate("fz2.manVer(false)")
    nombres=lambda: [(m['nom'],m['pz']) for m in pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']]
    print('pasos:', nombres())
    # --- árbol
    pg.wait_for_timeout(150)   # (V05.40) el panel siempre muestra el árbol
    if pg.is_visible('#fz2Alc') or pg.is_visible('#fz2Agr'): errs.append('siguen Ver/Agrupar en el panel')
    raiz=pg.inner_text('#fz2Pasos .fz2-tr-p'); print('raíz:', raiz.replace('\\n',' '))
    if 'Proyecto' not in raiz or '3 fases' not in raiz: errs.append('raíz: %s'%raiz)
    # etapas: crear dos (sin diálogo)
    pg.evaluate("fz2.etNueva('Etapa A')"); pg.evaluate("fz2.etNueva('Etapa B')"); pg.wait_for_timeout(100)
    # ⇥ en Fase 14 (suelta): se une a la etapa de arriba = la última (Etapa B)
    pg.click('#fz2Pasos .fz2-tr-f[data-f="Fase 14"] [data-t=fune]'); pg.wait_for_timeout(100)
    A=pg.evaluate("fz2.arbol()"); print('tras ⇥:', A['etapas'])
    if A['etapas'][1]['f']!=['Fase 14']: errs.append('⇥ fase → etapa de arriba')
    # lista: Fase 15 a la Etapa A
    pg.select_option('#fz2Pasos .fz2-tr-f[data-f="Fase 15"] select[data-t=fet]', '0'); pg.wait_for_timeout(100)
    A=pg.evaluate("fz2.arbol()"); print('tras lista:', A['etapas'], A['sueltas'])
    if A['etapas'][0]['f']!=['Fase 15'] or A['sueltas']!=['Fase 16']: errs.append('lista de etapas')
    # orden del árbol: Etapa A (15), Etapa B (14), suelta (16) → la secuencia del proyecto lo sigue
    if A['orden']!=['Fase 15','Fase 14','Fase 16']: errs.append('orden del árbol: %s'%A['orden'])
    # subir Etapa B
    pg.click('#fz2Pasos .fz2-tr-e[data-e="1"] [data-t=eup]'); pg.wait_for_timeout(100)
    A=pg.evaluate("fz2.arbol()")
    if [e['n'] for e in A['etapas']]!=['Etapa B','Etapa A'] or A['orden'][0]!='Fase 14': errs.append('subir etapa: %s'%A)
    # vista del árbol: etapas con sus fases dentro
    txt=pg.inner_text('#fz2Pasos'); 
    if txt.index('Etapa B')>txt.index('Fase 14') or txt.index('Fase 14')>txt.index('Etapa A'): errs.append('el árbol no anida las fases en sus etapas')
    pg.screenshot(path='/tmp/t125a.png', clip={'x':1150,'y':120,'width':550,'height':700})
    # ⇤ fase: sale de su etapa
    pg.click('#fz2Pasos .fz2-tr-f[data-f="Fase 14"] [data-t=fsal]'); pg.wait_for_timeout(100)
    A=pg.evaluate("fz2.arbol()")
    if 'Fase 14' not in A['sueltas']: errs.append('⇤ fase no salió de la etapa')
    # --- pasos: ⇥ une 14-2 al 14-1; ⇤ separa el grupo
    pg.click('#fz2Pasos .fz2-m[data-f="Fase 14"][data-k="1"] [data-a=une]'); pg.wait_for_timeout(100)
    print('⇥ paso:', nombres())
    if nombres()!=[('14-1',2),('14-2',2)]: errs.append('⇥ unir al paso anterior: %s'%nombres())
    pg.click('#fz2Pasos .fz2-m[data-f="Fase 14"][data-k="0"] [data-a=sep]'); pg.wait_for_timeout(100)
    print('⇤ paso:', nombres())
    if nombres()!=[('14-1',1),('14-2',1),('14-3',2)]: errs.append('⇤ separar grupo: %s'%nombres())
    # deshacer devuelve el grupo
    pg.evaluate("fz2.deshacer()"); pg.wait_for_timeout(100)
    if nombres()!=[('14-1',2),('14-2',2)]: errs.append('deshacer: %s'%nombres())
    # --- se guarda con la obra y vuelve igual
    G=pg.evaluate("window.__fz2ManGet()"); print('guardado etapas:', G.get('etapas'))
    if not G.get('etapas') or G['etapas'][1]['f']!=['Fase 15']: errs.append('las etapas no se guardan')
    pg.evaluate("g=>{ window.__fz2ManSet(null); window.__fz2ManSet(g); }", G); pg.wait_for_timeout(100)
    A=pg.evaluate("fz2.arbol()")
    if [e['n'] for e in A['etapas']]!=['Etapa B','Etapa A'] or A['etapas'][1]['f']!=['Fase 15']: errs.append('al cargar: %s'%A)
    # quitar etapa: sus fases quedan sueltas
    pg.evaluate("fz2.etBorrar(1)"); A=pg.evaluate("fz2.arbol()")
    if 'Fase 15' not in A['sueltas'] or len(A['etapas'])!=1: errs.append('quitar etapa')
    print('errors', errs)
    b.close()
