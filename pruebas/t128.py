# V05.43: la ventana separada (multiventana) lleva TODO el programa: antes solo lo escrito hasta un punto del archivo,
# así la pestaña 2 salía con la planeación vieja. Aquí: planeación por fases, organizador y sincronía de etapas entre ventanas
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1600,'height':900}); pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(['14','15'][k++%2])}); }); window.__faseReleer(); }""")
    pg.evaluate("fz2.etNueva('Estructura')"); pg.wait_for_timeout(200)
    popups=[]
    def nueva(np):
        popups.append(np); np.on('pageerror', lambda e: errs.append('ventana: '+(e.stack or str(e))[:300]))
    ctx.on('page', nueva); ctx.unroute('**/*')
    pg.evaluate("popOutTab('secuencia')"); pg.wait_for_timeout(10000)
    if not popups: errs.append('no se abrió la ventana separada')
    else:
        w=popups[0]; w.wait_for_timeout(2000)
        info=w.evaluate("""()=>({fz2: !!window.fz2, cinta: !!document.getElementById('fz2Bar'), org: !!document.getElementById('fz2Org'), arbol: !!document.querySelector('#fz2Pasos .fz2-tr-p'),
           vieja: (()=>{ const c=document.querySelector('#tabPaneSecuencia .mt-seq-cards, #tabPaneSecuencia #mtSeqList'); return !!(c && c.offsetParent); })(), etapas: window.fz2 ? fz2.arbol().etapas.map(e=>e.n) : null})""")
        print('ventana:', info)
        if not info['fz2'] or not info['cinta'] or not info['org'] or not info['arbol']: errs.append('la ventana no trae la planeación por fases: %s'%info)
        if info['vieja']: errs.append('la ventana muestra la planeación vieja')
        if info['etapas']!=['Estructura']: errs.append('la ventana no recibió las etapas: %s'%info['etapas'])
        # cambio en la ventana separada → llega a la principal
        w.evaluate("fz2.etNueva('Cubierta')"); w.wait_for_timeout(800)
        m=pg.evaluate("fz2.arbol().etapas.map(e=>e.n)"); print('principal:', m)
        if m!=['Estructura','Cubierta']: errs.append('la principal no recibió el cambio de la ventana: %s'%m)
        # cambio en la principal → llega a la ventana
        pg.evaluate("fz2.proyectoNombre('AQUIPSA')"); pg.wait_for_timeout(800)
        if 'AQUIPSA' not in w.inner_text('#fz2Pasos .fz2-tr-p'): errs.append('la ventana no recibió el nombre del proyecto')
        w.evaluate("fz2.gantt()"); w.wait_for_timeout(500)
        if not w.is_visible('#foGantt .gn'): errs.append('Gantt en la ventana separada')
        w.screenshot(path='/tmp/t128.png')
    print('errors', errs)
    b.close()
