# V04.69: planeación tipo Project — Modelo → Fases → Etapas → Pasos, predecesoras, ruta crítica, hitos y Gantt que se arrastra
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1000)
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__n=['Fase 1','Fase 2','Etapa 1','Etapa 2']; window.__dlg.pedir = async function (m, d) { return window.__n.shift() || d; }; 0")
    # dos fases, una etapa dentro de cada una, pasos 1-2 en Etapa 1 y 3-4 en Etapa 2, paso 5 directo en Fase 2
    pg.evaluate("""async()=>{ montajeState.fases.length=0; montajeState.seq.forEach(function(s){s.fase='';}); await mtFaseNueva('fase'); await mtFaseNueva('fase'); var F=montajeState.fases.slice(); await mtPlanEtapa(F[0].id); await mtPlanEtapa(F[1].id);
      var et=montajeState.fases.filter(function(f){return f.tipo==='etapa'}), S=montajeState.seq;
      S[0].fase=et[0].id; S[1].fase=et[0].id; S[2].fase=et[1].id; S[3].fase=et[1].id; S[4].fase=F[1].id;
      ['2027-01-04','2027-01-04','2027-01-04','2027-01-04','2027-01-04'].forEach(function(d,i){S[i].date=d; S[i].fin=''; S[i].dur=[3,2,4,1,2][i]; S[i].pred=[]; });
      montajeState.fases.forEach(function(f){f.pred=[];}); }""")
    pg.wait_for_timeout(300)
    P=pg.evaluate("mtPrograma()"); keys=[(r['num'],r['tipo'],r['n'],r['nivel']) for r in P['filas']]; print('árbol:', keys)
    tipos=[r['tipo'] for r in P['filas']]
    if tipos[:4]!=['fase','etapa','paso','paso'] or P['filas'][1]['nivel']!=1 or P['filas'][2]['nivel']!=2: errs.append('la jerarquía Fase → Etapa → Paso no quedó')
    num=lambda n: [r for r in P['filas'] if r['n']==n][0]['num']
    # Etapa 2 empieza cuando termina Etapa 1 (+1 día); el paso 2 depende del paso 1 (FC); el paso 5 CC+1 del paso 4
    def setp(n, txt):
        k=[r for r in pg.evaluate("mtPrograma()")['filas'] if r['n']==n][0]['key']; pg.evaluate("([k,t])=>mtPlanSet(k,'pred',t)", [k, txt]); pg.wait_for_timeout(150)
    setp('Maniobra 2', str(num('Maniobra 1'))); setp('Etapa 2', '%dFC+1' % num('Etapa 1')); setp('Maniobra 5', '%dCC+1' % num('Maniobra 4'))
    P=pg.evaluate("mtPrograma()"); R={r['n']:r for r in P['filas']}
    for n in ['Maniobra 1','Maniobra 2','Etapa 1','Maniobra 3','Maniobra 4','Maniobra 5','Etapa 2','Fase 2']: print(' ', n, R[n]['ini'], R[n]['fin'], R[n]['dur'], 'crit' if R[n]['crit'] else 'holg %s'%R[n]['holgura'])
    # paso1 04-06, paso2 07-08, etapa1 04-08; etapa2 empieza 10: paso3 10-13, paso4 10-10, paso5 11-12; fin 13
    esp={'Maniobra 1':('2027-01-04','2027-01-06'),'Maniobra 2':('2027-01-07','2027-01-08'),'Maniobra 3':('2027-01-10','2027-01-13'),'Maniobra 4':('2027-01-10','2027-01-10'),'Maniobra 5':('2027-01-11','2027-01-12'),'Fase 2':('2027-01-10','2027-01-13')}
    for n,(a,z) in esp.items():
        if (R[n]['ini'],R[n]['fin'])!=(a,z): errs.append('fechas de %s: %s-%s, esperaba %s-%s'%(n,R[n]['ini'],R[n]['fin'],a,z))
    if not (R['Maniobra 1']['crit'] and R['Maniobra 2']['crit'] and R['Maniobra 3']['crit']): errs.append('la ruta crítica debería ser Paso 1 → Paso 2 → Paso 3')
    if R['Maniobra 4']['crit'] or R['Maniobra 5']['crit']: errs.append('pasos 4 y 5 tienen holgura, no son críticos')
    if R['Maniobra 4']['holgura']!=1: errs.append('holgura del paso 4 = %s, esperaba 1'%R['Maniobra 4']['holgura'])
    # Gantt: tabla, barras, flechas, críticas
    pg.evaluate("mtGantt()"); pg.wait_for_timeout(400)
    g=pg.evaluate("""()=>{const M=document.getElementById('mtGanttM'); return {filas:M.querySelectorAll('.gp-tabla .gp-r[data-key]').length, barras:M.querySelectorAll('.gp-area .gt-bar').length, crit:M.querySelectorAll('.gp-bar.crit').length, fl:M.querySelectorAll('.gp-fl').length, flc:M.querySelectorAll('.gp-fl.crit').length, top:M.querySelector('.gt-top').innerText}}""")
    print('gantt:', g)
    if g['barras']<9 or g['fl']!=3 or g['crit']!=3: errs.append('el Gantt no pinta barras/flechas/críticas como se esperaba')
    pg.screenshot(path='/tmp/t91_gantt.png')
    # arrastrar la barra del paso 4 dos días (dentro de su holgura) y alargar el paso 1 un día con el borde
    def bar(n): return pg.evaluate("(n)=>{const k=mtPrograma().filas.find(r=>r.n===n).key; const b=document.querySelector('#mtGanttM .gp-area .gt-bar[data-key=\"'+k+'\"]'); const cu=document.querySelector('#mtGanttM .gp-cuerpo'), tb=document.querySelector('#mtGanttM .gp-tabla'); cu.scrollLeft=Math.max(0,b.offsetLeft-150); cu.scrollTop=Math.max(0,b.offsetTop-100); const r=b.getBoundingClientRect(); return [r.left,r.top,r.width,r.height]}", n)
    x,y,w,h=bar('Maniobra 4'); pg.mouse.move(x+w/2,y+h/2); pg.mouse.down(); pg.mouse.move(x+w/2+30,y+h/2,steps=4); pg.mouse.move(x+w/2+52,y+h/2,steps=4); pg.mouse.up(); pg.wait_for_timeout(400)
    R=pg.evaluate("mtPrograma()"); R={r['n']:r for r in R['filas']}; print('paso 4 tras arrastrar:', R['Maniobra 4']['ini'], 'paso 5:', R['Maniobra 5']['ini'])
    if R['Maniobra 4']['ini']!='2027-01-12' or R['Maniobra 5']['ini']!='2027-01-13': errs.append('mover la barra no movió el paso 4 (y su sucesor)')
    x,y,w,h=bar('Maniobra 1'); pg.mouse.move(x+w-2,y+h/2); pg.mouse.down(); pg.mouse.move(x+w+26,y+h/2,steps=5); pg.mouse.up(); pg.wait_for_timeout(400)
    R=pg.evaluate("mtPrograma()"); R={r['n']:r for r in R['filas']}; print('paso 1 tras alargar:', R['Maniobra 1']['dur'], R['Maniobra 2']['ini'], R['Maniobra 3']['ini'])
    if R['Maniobra 1']['dur']!=4 or R['Maniobra 2']['ini']!='2027-01-08' or R['Maniobra 3']['ini']!='2027-01-11': errs.append('alargar el paso 1 no empujó a sus sucesoras')
    # ligar con el punto: Paso 2 → Paso 4 (FC)
    pg.evaluate("(n)=>{}", 0)
    k2=pg.evaluate("mtPrograma().filas.find(r=>r.n==='Maniobra 2').key"); x,y,w,h=bar('Maniobra 2')
    lg=pg.evaluate("(k)=>{const r=document.querySelector('#mtGanttM .gp-area .gt-bar[data-key=\"'+k+'\"] .gp-liga').getBoundingClientRect(); return [r.left+4,r.top+4]}", k2)
    x4,y4,w4,h4=bar('Maniobra 4'); lg=pg.evaluate("(k)=>{const r=document.querySelector('#mtGanttM .gp-area .gt-bar[data-key=\"'+k+'\"] .gp-liga').getBoundingClientRect(); return [r.left+4,r.top+4]}", k2)
    pg.mouse.move(lg[0],lg[1]); pg.mouse.down(); pg.mouse.move(x4+w4/2, y4+h4/2, steps=8); pg.mouse.up(); pg.wait_for_timeout(400)
    pr=pg.evaluate("mtPrograma().filas.find(r=>r.n==='Maniobra 4').pred"); print('pred paso 4:', pr)
    if not any(p['id']==k2 for p in pr): errs.append('arrastrar el punto no creó la dependencia')
    # hitos: montar todas las piezas de la Etapa 1 → hito cumplido
    pg.evaluate("""()=>{var S=montajeState.seq; [0,1].forEach(function(i){S[i].items.forEach(function(u){montajeState.mounted.set(u.uid,{date:'2027-01-09'});});});}""")
    R=pg.evaluate("mtPrograma()"); R={r['n']:r for r in R['filas']}; print('hitos:', R['Etapa 1']['hito'], R['Etapa 1']['real'], R['Fase 1']['hito'], R['Etapa 2']['hito'])
    if R['Etapa 1']['hito']!='cumplido' or R['Fase 1']['hito']!='cumplido' or R['Etapa 1']['real']!='2027-01-09' or R['Etapa 2']['hito']=='cumplido': errs.append('no detectó el hito cumplido')
    # se guarda y se recupera
    d=pg.evaluate("JSON.stringify(mtSerialize())"); j=json.loads(d)
    print('guardado fases:', [(f['nombre'],f.get('padre','')!='' , f.get('pred')) for f in j['fases']])
    if not all(s.get('id') for s in j['seq']) or not any(f.get('padre') for f in j['fases']) or not any(s.get('pred') for s in j['seq']): errs.append('no se guardan id/padre/predecesoras')
    pg.evaluate("(d)=>mtApplySync(JSON.parse(d))", d); pg.wait_for_timeout(300)
    P2=pg.evaluate("mtPrograma()"); print('tras recargar fin:', P2['fin'])
    if P2['fin']!=pg.evaluate("mtPrograma().fin") or len(P2['filas'])!=len(P['filas']): errs.append('al recargar cambió el plan')
    pg.evaluate("document.getElementById('mtGanttM').hidden=true"); pg.wait_for_timeout(200)
    print('lista:', ' '.join(pg.inner_text('#mtSeqList').split())[:300])
    if pg.locator('#mtSeqList .mt-fase.sub').count()!=2: errs.append('la lista no muestra las etapas dentro de sus fases')
    b.close()
print('errors', errs)
