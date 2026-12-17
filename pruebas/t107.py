# V04.97: al abrir la obra en otra sesión, el suministro guardado ya aplicado NO debe aparecer como «cambios sin aplicar» (antes la carga del IFC lo marcaba)
import json
exec(open('pruebas/t100.py').read().split("D='pruebas/datos/remisiones/'")[0])
D='pruebas/datos/remisiones/'
def estado(pg):
    return pg.evaluate("""(()=>({rem: remisionBlocks.map(b=>b.name+':'+b.items.length+(b.validada?'✅':'')), sup: (montajeState.supply&&montajeState.supply.blocks||[]).map(b=>b.name+':'+b.ids.length), dirty: !!window.supplyDirty,
       pill: getComputedStyle(document.getElementById('remDirtyPill')).display, stamp: (document.getElementById('mtSupplyStamp')||{}).textContent,
       banner: (document.getElementById('mtSupplyBanner')||{}).textContent, painted: !!window.modifiedIfcText }))()""")
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle2); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.remisionBlocks.length=0; renderRemisionBlocks(); window.__dlg.confirmar=async()=>true; switchMainTab('remisiones')")
    pg.set_input_files('#remisionFileInput', [D+'R-01.pdf', D+'R-02.pdf']); pg.wait_for_function("remisionBlocks.length>=2", timeout=60000)
    pg.evaluate("remisionBlocks.forEach((b,i)=>b.date='2026-12-0'+(i+1))")
    pg.evaluate("mtUpdateSupply()"); pg.wait_for_timeout(7000)
    pg.evaluate("remValidar(0)"); pg.wait_for_timeout(500)
    print('SESIÓN 1 tras actualizar:', estado(pg))
    pg.evaluate("window.__cloudSave()"); pg.wait_for_timeout(3000)
    print('guardado en la nube (mock):', [ (r['name'], len(r['items'])) for r in ESTADO['d']['remisiones']], 'supply:', [(x['name'],len(x['ids'])) for x in ESTADO['d']['mt']['supply']['blocks']])
    ctx2=b.new_context(viewport={'width':1440,'height':900}); pg2=ctx2.new_page(); pg2.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ctx2.route('**/*', handle2); login(pg2); abrir(pg2); pg2.wait_for_timeout(4000)
    pg2.evaluate("switchMainTab('remisiones')"); pg2.wait_for_timeout(800)
    print('SESIÓN 2 al abrir:', estado(pg2))
    pg2.screenshot(path='/tmp/ses2_rem.png')
    pg2.evaluate("switchMainTab('suministro')"); pg2.wait_for_timeout(2500)
    print('SESIÓN 2 suministro:', estado(pg2), pg2.evaluate("(()=>{let n=0;window.__mtViewerApi.allIds().forEach(i=>{const o=__mtOverride(+i); if(o&&!o.soft&&!o.hide) n++}); return n})()"))
    pg2.screenshot(path='/tmp/ses2_sum.png')
    E2=estado(pg2)
    if E2['dirty'] or E2['pill']!='none' or E2['banner'] or not E2['painted']: errs.append('al reabrir aparece como cambios sin aplicar')
    if E2['rem']!=['R-01:2✅','R-02:1'] or E2['sup']!=['R-01:7','R-02:4']: errs.append('no se recuperó lo guardado')
    print('errors', errs)
