# V05.11: Reporte de avance en PDF (nivel gerencial) — se genera desde «Reportes» de la pestaña Montaje
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
import re
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500); pg.evaluate("mtSetView('mont')"); pg.wait_for_timeout(500)
    # planeación con fechas para la curva y la prioridad (si la obra de prueba no trae)
    info=pg.evaluate("""()=>{const M=montajeState; return {seq:M.seq.length, conFecha:M.seq.filter(s=>s.date).length, mont:M.mounted.size, rem:(M.supply&&M.supply.blocks||[]).length, rb:(window.remisionBlocks||[]).length}}""")
    print('obra de prueba:', info)
    h=pg.evaluate("__mtReporteHtml()")
    for k in ['RESUMEN EJECUTIVO','PLANTA DE PRODUCCIÓN','DIRECCIÓN DE MONTAJE','Curva de avance','Prioridad de suministro','Remisiones recibidas','Piezas en patio','Lectura ejecutiva','Gerencia de proyecto']:
        if k not in h: errs.append('falta: '+k)
    if 'NaN' in h or 'undefined' in h or 'Infinity' in h: errs.append('valores inválidos en el reporte: '+str([m for m in ('NaN','undefined','Infinity') if m in h]))
    print('secciones ok; tamaño', len(h))
    with pg.expect_popup() as pi:
        pg.evaluate("document.querySelector('.mc-rep-pdf').click()")
    w=pi.value; w.wait_for_load_state(); w.wait_for_timeout(800)
    print('ventana:', w.title())
    tiene_foto=w.evaluate("!!document.querySelector('img.foto') && document.querySelector('img.foto').naturalWidth")
    print('foto 3D en el reporte:', tiene_foto)
    if not tiene_foto: errs.append('sin foto 3D')
    import os
    if 'se mide en piezas' not in w.content(): errs.append('modelo sin pesos: debe medir en piezas')
    w.emulate_media(media='print'); w.pdf(path='/tmp/reporte_avance_pz.pdf', format='Letter', print_background=True)
    # con pesos (como un modelo real): toneladas
    pg.evaluate("""()=>{ const ix=window.ifcIndex; let k=0; ix.assemblies.forEach(a=>{ a.weightKg=350+(k++%7)*410; }); ix.parts.forEach(a=>{ if(!a.weightKg) a.weightKg=120; }); }""")
    h2=pg.evaluate("__mtReporteHtml()")
    if 'se mide en piezas' in h2: errs.append('con pesos no debe medir en piezas')
    if 'NaN' in h2 or 'undefined' in h2: errs.append('valores inválidos (con pesos)')
    with pg.expect_popup() as pi:
        pg.evaluate("document.querySelector('.mc-rep-pdf').click()")
    w=pi.value; w.wait_for_load_state(); w.wait_for_timeout(800)
    w.emulate_media(media='print'); w.pdf(path='/tmp/reporte_avance.pdf', format='Letter', print_background=True)
    print('pdf', os.path.getsize('/tmp/reporte_avance.pdf'))
    b.close()
print('errors', errs)
