# V04.70: armar la planeación por niveles — ① fases en todo el modelo, ② aislar fase y repartir en etapas, ③ aislar etapa y armar maniobras (individual / en conjunto)
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1000)
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__n=['Fase A','Fase B','Etapa A1','Etapa A2']; window.__dlg.pedir = async function (m, d) { return window.__n.shift() || d; }; 0")
    pg.evaluate("()=>{ var M=montajeState; M.fases.length=0; M.seq.length=0; M.asig.clear(); M.mounted.clear(); mtInvalidate(); }")
    A="window.__mtViewerApi"
    # unidades del modelo (ensambles) con sus ids
    pg.click('#mtArmar button:has-text("① Fases")'); pg.wait_for_timeout(300)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(300)
    tot=pg.evaluate(A+".getSelection().raw.length"); print('piezas del modelo:', tot)
    # la mitad de las piezas → Fase A, el resto → Fase B
    pg.evaluate("()=>{const a=window.__mtViewerApi, ids=a.allIds().sort((x,y)=>x-y); a.select(ids.slice(0, Math.floor(ids.length/2)));}")
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(400)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(300)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(400)
    E=pg.evaluate("mtArmarEstado()"); F=pg.evaluate("montajeState.fases.map(f=>[f.id,f.nombre,f.tipo,f.padre||''])"); print('fases:', F, 'asignadas:', len(E['asig']))
    fa,fb=F[0][0],F[1][0]
    nA=sum(1 for x in E['asig'] if x[1]==fa); nB=sum(1 for x in E['asig'] if x[1]==fb); print('A', nA, 'B', nB)
    if len(F)!=2 or not nA or not nB: errs.append('no se armaron las dos fases con piezas')
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    if pg.evaluate(A+".getSelection().raw.length")!=0: errs.append('tras asignar todo no deberían quedar pendientes en el nivel 1')
    pg.screenshot(path='/tmp/t92_n1.png')
    # ② aislar Fase A: lo de Fase B queda oculto
    pg.evaluate("(id)=>mtFaseAislar(id)", fa); pg.wait_for_timeout(500)
    E=pg.evaluate("mtArmarEstado()"); print('nivel 2:', E['nivel'], E['aislar']==fa, 'pendientes', E['pendientes'])
    vis=pg.evaluate("""([fa,fb])=>{const M=montajeState, a=window.__mtViewerApi; const st=g=>{const u=[...M.asig.values()].find(x=>x.g===g).u; return a.stateOf(u.ids[0]).state}; return [st(fa), st(fb)]}""",[fa,fb])
    print('estado A, B:', vis)
    if E['nivel']!=2 or E['pendientes']!=nA or vis[0]==0 or vis[1]!=0: errs.append('aislar la fase no ocultó lo demás o no cuenta sus pendientes')
    # la selección por ventana / todo no toma lo oculto
    pg.evaluate("()=>{const a=window.__mtViewerApi; a.select(a.allIds());}")
    pg.evaluate("(fa)=>{const a=window.__mtViewerApi, M=montajeState, ids=[...M.asig.values()].filter(x=>x.g===fa).slice(0,2).flatMap(x=>x.u.ids); a.select(ids);}", fa)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(400)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(300)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(400)
    F=pg.evaluate("montajeState.fases.map(f=>[f.id,f.nombre,f.tipo,f.padre||''])"); print('con etapas:', F)
    et=[f for f in F if f[2]=='etapa']
    if len(et)!=2 or any(f[3]!=fa for f in et): errs.append('las etapas no quedaron dentro de la Fase A')
    e1,e2=et[0][0],et[1][0]
    E=pg.evaluate("mtArmarEstado()"); n1=sum(1 for x in E['asig'] if x[1]==e1); n2=sum(1 for x in E['asig'] if x[1]==e2); print('etapa1', n1, 'etapa2', n2, 'pend', E['pendientes'])
    if n1!=2 or n2!=nA-2 or E['pendientes']!=0: errs.append('reparto en etapas incorrecto')
    pg.screenshot(path='/tmp/t92_n2.png')
    # ③ aislar Etapa A1 y armar maniobras individuales; Etapa A2 en conjunto
    pg.evaluate("(id)=>mtFaseAislar(id)", e1); pg.wait_for_timeout(400)
    E=pg.evaluate("mtArmarEstado()"); print('nivel 3:', E['nivel'], 'pend', E['pendientes'])
    pg.click('#mtArmar button:has-text("Individual")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(400)
    pg.select_option('#mtArmAis', e2); pg.wait_for_timeout(400)
    pg.click('#mtArmar button:has-text("En conjunto")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("🎯 Pendientes")'); pg.wait_for_timeout(200)
    pg.click('#mtArmar button:has-text("Asignar selección")'); pg.wait_for_timeout(400)
    S=pg.evaluate("montajeState.seq.map(s=>[s.fase, s.items.length])"); print('maniobras:', S)
    if S!=[[e1,1],[e1,1],[e2,nA-2]]: errs.append('maniobras mal armadas: %s'%S)
    labels=pg.evaluate("document.querySelectorAll('#mtLabelsOverlay .mt-lbl').length"); print('números 3D:', labels)
    if labels!=nA-2: errs.append('los números 3D deberían ser solo de la etapa aislada')
    pg.screenshot(path='/tmp/t92_n3.png')
    # Gantt: árbol Fase A > etapas > maniobras; Fase B sin maniobras pero con sus piezas; hito al montar todo Fase B
    pg.evaluate("(fb)=>{const M=montajeState; [...M.asig.values()].filter(x=>x.g===fb).forEach(x=>M.mounted.set(x.u.uid, Object.assign({},x.u,{date:'2027-02-01',color:'#16A34A'})));}", fb)
    P=pg.evaluate("mtPrograma()"); R={r['n']:r for r in P['filas']}; print('gantt:', [(r['num'],r['tipo'],r['n'],r['nivel'],r['hito']) for r in P['filas']])
    if R['Fase B']['hito']!='cumplido' or R['Fase A']['hito']=='cumplido': errs.append('hito de Fase B (sin maniobras) no se detectó')
    # guardar y recargar conserva la asignación
    d=pg.evaluate("JSON.stringify(mtSerialize())"); j=json.loads(d); print('asig guardada:', len(j.get('asig',[])))
    pg.evaluate("(d)=>mtApplySync(JSON.parse(d))", d); pg.wait_for_timeout(300)
    E2=pg.evaluate("mtArmarEstado()")
    if sorted(map(tuple,E2['asig']))!=sorted(map(tuple,pg.evaluate("mtArmarEstado()")['asig'])) or len(E2['asig'])!=len(j['asig']): errs.append('no se recupera la asignación')
    # quitar Fase A completa: sus etapas suben, piezas de etapas quedan con su etapa
    pg.click('#mtArmar button:has-text("① Fases")'); pg.wait_for_timeout(300)
    if pg.evaluate("mtArmarEstado().aislar")!='': errs.append('el nivel 1 debe mostrar todo el modelo')
    b.close()
print('errors', errs)
