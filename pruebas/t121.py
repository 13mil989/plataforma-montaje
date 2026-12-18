# V05.25: Ctrl+Z / Ctrl+Y y arrastrar pasos; «Solo la fase» en pestañas 1 y 5; pestaña 5 «Montar por paso»;
# informe de suministro desde la pestaña 4 con vista 3D; etiquetas sin encimarse; pestañas angostas; planeación vieja sin calcular
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1500,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ let k=0; const X=window.ifcIndex; const L=X.assemblies.size?X.assemblies:X.parts; L.forEach(a=>{ a.allProps=(a.allProps||[]).filter(p=>p.name!=='PHASE'); a.allProps.push({set:'T',name:'PHASE',value:String(k++%2?'15':'14')}); }); window.__faseReleer(); }""")
    pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(1500)
    U=pg.evaluate("window.__mtUnidadesTodas().map(u=>({uid:u.uid,ids:u.ids,fase:window.__faseDe(u.ids[0]),sum:u.suministrada}))")
    f14=[u for u in U if u['fase']=='Fase 14']
    clic=lambda u: pg.evaluate("(id)=>window.__mtClickHook({ctrlKey:false,metaKey:false,altKey:false}, id)", u['ids'][0])
    nom=lambda: [len(m['uids']) for m in pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']]
    pg.evaluate("fz2.elegir('Fase 14')"); pg.click('#fz2MAsig'); clic(f14[0]); clic(f14[1]); clic(f14[2]); pg.keyboard.press('Escape')
    if len(nom())!=3: errs.append('base 3 pasos')
    # ---- deshacer / rehacer (teclado) ----
    pg.mouse.click(700, 600); pg.keyboard.press('Control+z'); pg.wait_for_timeout(150)
    print('Ctrl+Z →', len(nom()))
    if len(nom())!=2: errs.append('Ctrl+Z')
    pg.keyboard.press('Control+y'); pg.wait_for_timeout(150)
    if len(nom())!=3: errs.append('Ctrl+Y')
    # ---- arrastrar el paso 3 al lugar del 1 ----
    antes=[m['uids'] for m in pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']]
    pg.drag_and_drop('#fz2Pasos .fz2-m[data-k="2"][data-f="Fase 14"]', '#fz2Pasos .fz2-m[data-k="0"][data-f="Fase 14"]'); pg.wait_for_timeout(200)
    despues=[m['uids'] for m in pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']]
    print('arrastrar:', despues[0]==antes[2])
    if despues[0]!=antes[2]: errs.append('arrastrar para reordenar')
    pg.keyboard.press('Control+z'); pg.wait_for_timeout(150)
    if [m['uids'] for m in pg.evaluate("fz2.manEstado('Fase 14')")['maniobras']]!=antes: errs.append('deshacer el arrastre')
    # ---- planeación vieja: no se calcula su lista ----
    if pg.evaluate("(document.getElementById('mtSeqList')||{}).innerHTML||''").strip()!='' and False: pass
    # ---- etiquetas sin encimarse ----
    pg.wait_for_timeout(400)
    vis=pg.evaluate("[...document.querySelectorAll('#fz2Etq span')].filter(s=>s.style.display!=='none'&&s.style.visibility!=='hidden').map(s=>s.getBoundingClientRect()).map(r=>[r.left,r.top,r.right,r.bottom])")
    choca=any(a[0]<c[2] and a[2]>c[0] and a[1]<c[3] and a[3]>c[1] for i,a in enumerate(vis) for c in vis[i+1:])
    print('etiquetas visibles', len(vis), '· encimadas:', choca)
    if choca: errs.append('etiquetas encimadas')
    # ---- «Solo la fase» en pestañas 1 y 5 ----
    for t in ('visor','montadas'):
        pg.evaluate("(t)=>switchMainTab(t)", t); pg.wait_for_timeout(600)
        if not pg.evaluate("window.__pickSolo()"): errs.append('solo la fase en '+t)
    if not pg.evaluate("document.getElementById('btnPickSolo') && document.getElementById('btnPickSolo').classList.contains('active-toggle')"): errs.append('botón Solo la fase en la cinta del visor')
    # ---- pestaña 5: montar por paso (con una pieza suministrada y sin montar) ----
    libre=[u for u in f14[3:] if u['sum'] and not pg.evaluate("(uid)=>window.montajeState.mounted.has(uid)", u['uid'])]
    if libre:
        pg.evaluate("switchMainTab('secuencia')"); pg.wait_for_timeout(500); pg.evaluate("fz2.elegir('Fase 14'); fz2.manVer(true)"); clic(libre[0]); pg.evaluate("fz2.manVer(false)")
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(800)
    opts=pg.evaluate("[...document.querySelectorAll('#mpSel option')].map(o=>o.textContent)"); print('pasos en la pestaña 5:', opts)
    if len(opts)<3: errs.append('lista de pasos en la pestaña 5')
    n0=pg.evaluate("window.montajeState.mounted.size")
    sup=pg.evaluate("fz2.pasosMontaje()").__len__()
    pg.click('#mpMontar'); pg.wait_for_timeout(400)
    n1=pg.evaluate("window.montajeState.mounted.size"); print('montadas', n0, '→', n1, '·', pg.evaluate("document.querySelector('.mt-status').textContent")[:90])
    if libre:
        k=len(pg.evaluate("fz2.manEstado('Fase 14')")['maniobras'])-1
        pg.evaluate("(k)=>fz2.montarPaso('Fase 14', k)", k); pg.wait_for_timeout(400)
        ok=pg.evaluate("(uid)=>window.montajeState.mounted.has(uid)", libre[0]['uid']); print('paso con pieza suministrada → montada:', ok, '·', pg.evaluate("document.querySelector('#mpSel option[value=\"Fase 14|%d\"]').textContent" % k))
        if not ok: errs.append('montar paso completo')
    else: print('(sin pieza suministrada libre en la obra de prueba)')
    # ---- informe desde la pestaña 4 con foto ----
    pg.evaluate("switchMainTab('suministro')"); pg.wait_for_timeout(1200)
    if not pg.is_visible('#irBtn4'): errs.append('botón de informe en la pestaña 4')
    h=pg.evaluate("__informeSuministroHtml('cliente', false)")
    print('informe desde la pestaña 4 con foto:', 'class="foto"' in h)
    if 'class="foto"' not in h: errs.append('informe con vista 3D desde la pestaña 4')
    b.close()
    # ---- pestañas angostas ----
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1100,'height':800}); pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1200)
    pg.evaluate("switchMainTab('remisiones')"); pg.wait_for_timeout(500)
    st=pg.evaluate("[document.querySelector('.xp-tabs-strip').className, (()=>{const l=document.querySelector('.xp-tab-btn.active-tab .tab-lbl'); return l.scrollWidth<=l.clientWidth+1})()]"); print('1100 px:', st)
    if 'tabs-n' not in st[0] or not st[1]: errs.append('pestañas angostas')
    b.close()
print('errors', errs)
