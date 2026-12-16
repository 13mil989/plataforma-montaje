# V04.77: «⟲ Reiniciar planeación» borra toda la planeación de la pestaña 2 solo si se escribe BORRAR; no toca lo montado
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1000)
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(800)
    pg.evaluate("window.__resp='P1'; window.__msj=''; window.__dlg.pedir = async function (m, d) { window.__msj=m; return window.__resp; }; 0")
    pg.evaluate("async()=>{ await mtFaseNueva('proyecto'); montajeState.seq[0].fase=montajeState.fases[0].id; montajeState.mounted.set('x',{uid:'x',ids:[1],kind:'a',key:1,mark:'X',weightKg:1,date:'2026-12-01',color:'#16A34A'}); mtInvalidate(); }")
    est=lambda: pg.evaluate("[montajeState.seq.length, montajeState.fases.length, montajeState.mounted.size]")
    a0=est(); print('antes:', a0)
    btn='button:has-text("Reiniciar planeación")'
    if pg.locator(btn).count()!=1: errs.append('falta el botón')
    for r in [None, '', 'borra', 'SI']:
        pg.evaluate("(r)=>{window.__resp=r}", r); pg.click(btn); pg.wait_for_timeout(300)
        if est()!=a0: errs.append('se borró sin escribir BORRAR (%r)'%r)
    print('mensaje:', pg.evaluate("window.__msj")[:200].replace('\n',' | '))
    if 'BORRAR' not in pg.evaluate("window.__msj"): errs.append('la ventana debe indicar que se escriba BORRAR')
    print('aviso:', pg.inner_text('.mt-bar-armar .mt-status'))
    pg.evaluate("window.__resp=' borrar '"); pg.click(btn); pg.wait_for_timeout(400)
    a1=est(); print('después:', a1, pg.inner_text('.mt-bar-armar .mt-status')[:80])
    if a1!=[0,0,a0[2]]: errs.append('no se reinició la planeación o tocó lo montado')
    if pg.evaluate("JSON.parse(JSON.stringify(mtSerialize())).seq.length")!=0: errs.append('lo serializado conserva maniobras')
    b.close()
print('errors', errs)
