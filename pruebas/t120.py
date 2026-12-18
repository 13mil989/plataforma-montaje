# V05.24: pestaña 3 · Informe de suministro en PDF (para el cliente / gerencial; anexo opcional)
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('remisiones')"); pg.wait_for_timeout(500)
    if not pg.is_visible('#irBtn'): errs.append('falta el botón Informe PDF en la pestaña 3')
    # sin pesos en el modelo: en piezas
    h=pg.evaluate("__informeSuministroHtml('cliente', false)")
    for k in ['INFORME DE SUMINISTRO','RESUMEN','REMISIONES','Remisiones recibidas','Recibe · Cliente','se mide en piezas']:
        if k not in h: errs.append('cliente sin: '+k)
    if 'Aclaraciones con el fabricante' in h: errs.append('la versión cliente no lleva aclaraciones')
    # con pesos y fases (como un modelo real)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.weightKg=a.weightKg||(300+(k%5)*220); a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(10+(k%3))}); k++; }); window.__faseReleer(); }""")
    h=pg.evaluate("__informeSuministroHtml('gerencial', true)")
    for k in ['GERENCIAL','Suministro por fase','Fase 10','Aclaraciones con el fabricante','ANEXO','Gerencia de proyecto','Suministro acumulado']:
        if k not in h: errs.append('gerencial sin: '+k)
    for bad in ('NaN','undefined','Infinity'):
        if bad in h: errs.append('valor inválido: '+bad)
    # desde el menú
    pg.click('#irBtn'); pg.wait_for_timeout(200); pg.check('#irAnexo')
    with pg.expect_popup() as pi: pg.click('#irMenu .ir-op[data-v="gerencial"]')
    w=pi.value; w.wait_for_load_state(); w.wait_for_timeout(600)
    print('ventana:', w.title())
    w.emulate_media(media='print'); w.pdf(path='/tmp/informe_sum.pdf', format='Letter', print_background=True)
    b.close()
print('errors', errs)
