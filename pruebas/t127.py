# V05.40: apartado 4 «Organizar y diagramas» (Organizar · Ramificaciones · Gantt); panel = estructura interactiva
# (clic en etapa/fase la ve en el modelo; 👁 🎯 🔍 ✨ por nodo; nombre del proyecto editable) y diagrama de Gantt con fechas
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1800,'height':950}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(['14','15','16'][k++%3])}); }); window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    U=pg.evaluate("window.__mtUnidadesTodas().map(u=>({uid:u.uid,ids:u.ids,fase:window.__faseDe(u.ids[0])}))")
    f14=[u for u in U if u['fase']=='Fase 14']; f15=[u for u in U if u['fase']=='Fase 15']; f16=[u for u in U if u['fase']=='Fase 16']
    clic=lambda u: pg.evaluate("id=>window.__mtClickHook({ctrlKey:false,metaKey:false,altKey:false}, id)", u['ids'][0])
    pg.evaluate("fz2.elegir('Fase 14')"); pg.click('#fz2MAsig'); pg.wait_for_timeout(150)
    for u in f14[:3]: clic(u)
    pg.evaluate("fz2.manVer(false)")
    # --- apartado 4 en la cinta; fuera del apartado 2 y del panel
    b4=pg.evaluate("[...document.querySelectorAll('#fz2Bar > .mc-g:last-child button')].map(b=>b.textContent.trim())"); print('apartado 4:', b4)
    if b4!=['🌳 Organizar','🌿 Ramificaciones','📊 Diagrama de Gantt']: errs.append('apartado 4: %s'%b4)
    if pg.evaluate("[...document.querySelectorAll('#fz2Bar > .mc-g:nth-child(2) button')].some(b=>/Organizar|Ramific/.test(b.textContent))"): errs.append('Organizar sigue en el apartado 2')
    if pg.evaluate("!!document.querySelector('#fz2Side .fz2-liga, #fz2Alc, #fz2Agr')") or 'Secuencia de montaje (fase-paso)' in pg.inner_text('#fz2Side'): errs.append('el panel conserva accesos/encabezado quitados')
    # --- estructura: etapa con 14 y 15; 16 suelta
    pg.evaluate("fz2.etNueva('Estructura')"); pg.evaluate("fz2.faseAEtapa('Fase 14',0)"); pg.evaluate("fz2.faseAEtapa('Fase 15',0)"); pg.wait_for_timeout(100)
    est=lambda u: pg.evaluate("id=>{ const o=window.__capasColor[0](id); return !o ? 'normal' : o.hide ? 'oculta' : o.ghost ? 'fantasma' : 'color'; }", u['ids'][0])
    # clic en el nombre de la etapa = verla en el modelo (sus fases; las demás en fantasma)
    pg.click('#fz2Pasos .fz2-tr-e[data-e="0"] > b[data-t=evis]'); pg.wait_for_timeout(200)
    print('etapa vista:', est(f14[5]), est(f15[0]), est(f16[0]))
    if est(f16[0])!='fantasma' or est(f15[0])=='fantasma': errs.append('clic en etapa no la visualiza')
    if not pg.evaluate("document.querySelector('#fz2Pasos .fz2-tr-e[data-e=\"0\"]').classList.contains('vis')"): errs.append('no marca el nodo visible')
    # clic en una fase
    pg.click('#fz2Pasos .fz2-tr-f[data-f="Fase 16"] > b[data-t=elige]'); pg.wait_for_timeout(200)
    if est(f14[5])!='fantasma' or est(f16[0])=='fantasma': errs.append('clic en fase no la visualiza')
    # clic en el proyecto = todo
    pg.click('#fz2Pasos .fz2-tr-p > b[data-t=pvis]'); pg.wait_for_timeout(200)
    if 'fantasma' in (est(f14[5]),est(f16[0])): errs.append('clic en proyecto no muestra todo')
    # herramientas del nodo de la etapa: 👁 oculta sus fases; 🎯 aísla
    pg.click('#fz2Pasos .fz2-tr-e[data-e="0"] [data-h=ver]'); pg.wait_for_timeout(150)
    print('👁 etapa:', est(f14[5]), est(f15[0]), est(f16[0]))
    if est(f14[5]) in ('normal','color') or est(f16[0]) in ('oculta','fantasma'): errs.append('👁 de la etapa')
    pg.click('#fz2Pasos .fz2-tr-e[data-e="0"] [data-h=ver]'); pg.wait_for_timeout(150)
    pg.click('#fz2Pasos .fz2-tr-f[data-f="Fase 15"] [data-h=ais]'); pg.wait_for_timeout(150)
    if est(f14[5])!='fantasma' or est(f15[0])=='fantasma': errs.append('🎯 de la fase')
    # (V05.41) aislar una fase SIN pasos: las piezas con paso de otra fase (Fase 14) quedan en fantasma, sin números 3D
    pg.evaluate("fz2.elegir('Fase 14')"); pg.wait_for_timeout(100)
    pg.click('#fz2Pasos .fz2-tr-f[data-f="Fase 16"] [data-h=ais]'); pg.wait_for_timeout(300)
    print('aislar 16 → 14-1:', est(f14[0]), ' números:', pg.evaluate("[...document.querySelectorAll('#fz2Etq > *')].filter(e=>e.style.display!=='none').length"))
    if est(f14[0])!='fantasma': errs.append('pieza con paso visible fuera del aislamiento')
    if pg.evaluate("[...document.querySelectorAll('#fz2Etq > *')].filter(e=>e.style.display!=='none').length"): errs.append('números 3D de una fase fuera del aislamiento')
    pg.click('#fz2Pasos .fz2-tr-f[data-f="Fase 14"] [data-h=ais]'); pg.wait_for_timeout(300)
    if est(f14[0])!='color': errs.append('al aislar su fase, la pieza con paso no toma su color: %s'%est(f14[0]))
    pg.click('#fz2Pasos .fz2-tr-e[data-e="0"] [data-h=sel]'); pg.wait_for_timeout(150)
    n=pg.evaluate("window.__mtViewerApi.getSelection().raw.length"); print('🔍 etapa selecciona:', n)
    if n < len(f14)+len(f15): errs.append('🔍 de la etapa: %s'%n)
    pg.click('#fz2Pasos .fz2-tr-e[data-e="0"] [data-h=res]'); pg.wait_for_timeout(100)
    # nombre del proyecto editable: ✏ abre el diálogo
    pg.click('#fz2Pasos .fz2-tr-p [data-t=pren]'); pg.wait_for_timeout(300)
    dlg=pg.locator('.dlg-in, #dlgIn, dialog input, .__dlg input').first
    if dlg.count(): dlg.fill('AQUIPSA'); pg.keyboard.press('Enter'); pg.wait_for_timeout(200)
    else: pg.evaluate("fz2.proyectoRenombrar('AQUIPSA')")
    print('proyecto:', pg.inner_text('#fz2Pasos .fz2-tr-p > b'))
    if 'AQUIPSA' not in pg.inner_text('#fz2Pasos .fz2-tr-p > b'): errs.append('renombrar proyecto')
    pg.screenshot(path='/tmp/t127a.png', clip={'x':1150,'y':120,'width':650,'height':500})
    # --- Gantt
    pg.click('#fz2Bar button:has-text("Diagrama de Gantt")'); pg.wait_for_timeout(400)
    if not pg.is_visible('#foGantt .gn'): errs.append('no abrió el Gantt')
    filas=pg.evaluate("[...document.querySelectorAll('#foGantt .gn-row')].map(r=>r.className.replace('gn-row ','')+':'+r.querySelector('.gn-nom b').textContent)"); print('filas:', filas)
    if filas[:3]!=['pr:🏗 AQUIPSA','et:🗂 Estructura','fase:Fase 14'] or 'paso:14-1' not in filas: errs.append('filas del Gantt: %s'%filas)
    # sin fechas: clic en un día de la fila 14-1 → le pone esa fecha
    pista=pg.locator('#foGantt .gn-row.paso[data-k="0"] .gn-pista'); bb=pista.bounding_box(); g=pg.evaluate("fz2.__ganG ? fz2.__ganG : null")
    pg.mouse.click(bb['x']+5*30+10, bb['y']+bb['height']/2); pg.wait_for_timeout(200)
    f0=pg.evaluate("(window.__fz2ManGet().fases['Fase 14'][0].d||null)"); print('fecha por clic:', f0)
    if not f0: errs.append('clic en el día no puso fecha')
    # arrastrar el paso 2 días a la derecha
    bar=pg.locator('#foGantt .gn-paso[data-k="0"]'); bb=bar.bounding_box()
    pg.mouse.move(bb['x']+bb['width']/2, bb['y']+bb['height']/2); pg.mouse.down(); pg.mouse.move(bb['x']+bb['width']/2+62, bb['y']+bb['height']/2, steps=6); pg.mouse.up(); pg.wait_for_timeout(250)
    f1=pg.evaluate("(window.__fz2ManGet().fases['Fase 14'][0].d||null)"); print('tras arrastrar:', f1)
    import datetime
    if not f1 or (datetime.date.fromisoformat(f1)-datetime.date.fromisoformat(f0)).days!=2: errs.append('arrastrar 2 días: %s → %s'%(f0,f1))
    # barras resumen de fase/etapa/proyecto aparecen
    if pg.evaluate("document.querySelectorAll('#foGantt .gn-bar').length")<3: errs.append('faltan barras resumen')
    # escala semanas
    pg.click('#foGantt [data-o=gzoom][data-z=semana]'); pg.wait_for_timeout(200)
    if not pg.evaluate("[...document.querySelectorAll('#foGantt .gn-d span')].some(s=>s.textContent.startsWith('sem'))"): errs.append('escala semanas')
    pg.screenshot(path='/tmp/t127b.png')
    print('errors', errs)
    b.close()
