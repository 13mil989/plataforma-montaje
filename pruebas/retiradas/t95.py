# V04.73: tipo de animación — cada paso enciende una maniobra, etapa, fase, proyecto, o lo de un día / semana / mes
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1000)
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__n=['P1','F1','F2','E1','E2']; window.__dlg.pedir = async function (m, d) { return window.__n.shift() || d; }; 0")
    # P1 > F1 > E1 (maniobras 1,2), E2 (3) ; F2 (4,5) ; fechas en dos semanas
    pg.evaluate("""async()=>{ var M=montajeState; M.fases.length=0; M.asig.clear(); M.seq.forEach(function(s){s.fase='';s.pred=[];s.fin='';s.dur=1;});
      await mtFaseNueva('proyecto'); var P=M.fases[0]; var F1=await mtPlanHijo(P.id); var F2=await mtPlanHijo(P.id); var E1=await mtPlanHijo(F1.id); var E2=await mtPlanHijo(F1.id);
      var S=M.seq; S[0].fase=E1.id; S[1].fase=E1.id; S[2].fase=E2.id; S[3].fase=F2.id; S[4].fase=F2.id;
      ['2027-01-04','2027-01-05','2027-01-06','2027-01-12','2027-01-13'].forEach(function(d,i){S[i].date=d;}); mtInvalidate(); }""")
    n=lambda: pg.evaluate("mtAnimSerie()")
    res={}
    for v in ['maniobra','etapa','fase','week','day']:
        pg.select_option('#mtAnimPor', v); pg.wait_for_timeout(250); res[v]=n(); print(v, [(x['label'], x['n']) for x in res[v]])
    if len(res['maniobra'])!=5 or len(res['etapa'])!=3 or len(res['fase'])!=2 or len(res['week'])!=2 or len(res['day'])!=5:
        errs.append('número de pasos por tipo de animación incorrecto')
    if 'F2' not in res['etapa'][-1]['label']: errs.append('F2 (sin etapas) debería ser su propio paso al animar por etapa')
    # reproducir por fase: el paso 1 enciende F1 (3 maniobras) y apaga lo demás
    pg.select_option('#mtAnimPor', 'fase'); pg.wait_for_timeout(200)
    pg.evaluate("mtAnimGo(1)"); pg.wait_for_timeout(400)
    vis=pg.evaluate("""()=>{const M=montajeState,a=window.__mtViewerApi; return M.seq.map(s=>a.stateOf(s.items[0].ids[0]).state)}"""); print('visibles en paso 1:', vis)
    if vis[:3].count(0)!=0 or vis[3]!=0 or vis[4]!=0: errs.append('el paso 1 por fase debería encender solo F1')
    lbl=pg.inner_text('#mtAnimLbl'); print('etiqueta:', lbl)
    if not lbl.startswith('1 / 2'): errs.append('el contador no usa los pasos por fase')
    pg.evaluate("mtAnimGo(MT_LEN())"); pg.wait_for_timeout(300)
    vis=pg.evaluate("""()=>{const M=montajeState,a=window.__mtViewerApi; return M.seq.map(s=>a.stateOf(s.items[0].ids[0]).state)}"""); print('al 100 %:', vis)
    if 0 in vis: errs.append('al 100 % debería estar todo encendido')
    # V04.81: piezas que están solo en el proyecto (sin fase) no forman un paso
    pg.evaluate("()=>{const M=montajeState, P=M.fases[0], a=window.__mtViewerApi, en=new Set(M.seq.flatMap(x=>x.items.map(u=>u.uid))); let n=0; a.allIds().forEach(i=>{ if(n>=3) return; a.select([i]); }); }")
    pg.evaluate("""()=>{const M=montajeState, P=M.fases[0]; M.asig.set('suelta',{u:{uid:'suelta',kind:'a',key:999999,ids:[999999],mark:'S',weightKg:1},g:P.id}); mtInvalidate();}""")
    for v in ['fase','etapa']:
        pg.select_option('#mtAnimPor', v); pg.wait_for_timeout(200); L=[x['label'] for x in pg.evaluate("mtAnimSerie()")]; print(v, L)
        if any('P1' in x for x in L): errs.append('el proyecto no debe ser un paso al animar por %s'%v)
    pg.evaluate("()=>{montajeState.asig.delete('suelta'); mtInvalidate();}")
    # V04.78: sin «Proyecto» en Animar por; inicio con modelo fantasma
    ops=pg.evaluate("[...document.querySelectorAll('#mtAnimPor option')].map(o=>o.value)"); print('opciones:', ops)
    if 'proyecto' in ops: errs.append('quitar la opción Proyecto')
    look=lambda: pg.evaluate("""()=>{const M=montajeState,a=window.__mtViewerApi; return M.seq.map(s=>{const x=a.stateOf(s.items[0].ids[0]); return x.state})}""")
    pg.uncheck('#mtAnimFant'); pg.evaluate("mtAnimGo(0)"); pg.wait_for_timeout(300); v0=look(); print('en blanco:', v0)
    if any(v0): errs.append('sin la casilla el paso 0 debe estar en blanco')
    pg.check('#mtAnimFant'); pg.wait_for_timeout(300); v1=look(); a1=pg.evaluate("()=>{const a=window.__mtViewerApi; return a.stateOf(montajeState.seq[0].items[0].ids[0]).look}"); print('con fantasma:', v1, a1)
    if 0 in v1: errs.append('con la casilla todo lo planeado debe verse en fantasma tenue')
    otro=pg.evaluate("()=>{const a=window.__mtViewerApi, M=montajeState, s=new Set(M.seq.flatMap(x=>x.items.flatMap(u=>u.ids))); const f=a.allIds().find(i=>!s.has(i)); return f==null?null:a.stateOf(f).state}"); print('pieza sin planear:', otro)
    if otro not in (None,0): errs.append('lo que no está planeado no se muestra')
    pg.evaluate("mtAnimGo(1)"); pg.wait_for_timeout(300); v2=look(); print('paso 1 por fase con fantasma:', v2)
    if v2[0]!=1 or v2[3]==0: errs.append('al encender F1, F2 debe seguir en fantasma')
    pg.uncheck('#mtAnimFant')
    b.close()
print('errors', errs)
