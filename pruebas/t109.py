# V05.02: al abrir la obra se veía el suministro ANTERIOR hasta volver a «Actualizar»: la lista de GlobalId de cada remisión se
# memorizaba por nombre la primera vez y se volvía a guardar vieja; al abrir, «anclar» reemplazaba las piezas por las viejas.
import json, copy
exec(open('pruebas/t100.py').read().split("D='pruebas/datos/remisiones/'")[0])
D='pruebas/datos/remisiones/'
SUP="(()=>(montajeState.supply.blocks||[]).map(b=>b.name+':'+b.ids.length))()"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle2); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.remisionBlocks.length=0; renderRemisionBlocks(); window.__dlg.confirmar=async()=>true; switchMainTab('remisiones')")
    pg.set_input_files('#remisionFileInput', [D+'R-01.pdf', D+'R-02.pdf']); pg.wait_for_function("remisionBlocks.length>=2", timeout=60000)
    pg.evaluate("mtUpdateSupply()"); pg.wait_for_timeout(7000); A=pg.evaluate(SUP); pg.evaluate("window.__cloudSave()"); pg.wait_for_timeout(2500)
    print('1er «Actualizar»:', A, '· GlobalId guardados:', [(x['name'],len(x.get('gs',[]))) for x in ESTADO['d']['mt']['supply']['blocks']])
    # cambia la remisión R-01 (quita V1) y vuelve a actualizar: mismos nombres, otras piezas
    pg.evaluate("remisionBlocks[0].items=remisionBlocks[0].items.filter(i=>i.mark!=='V1'); renderRemisionBlocks(); mtUpdateSupply()"); pg.wait_for_timeout(7000)
    B=pg.evaluate(SUP); pg.evaluate("window.__cloudSave()"); pg.wait_for_timeout(2500)
    G=[(x['name'],len(x['ids']),len(x.get('gs',[]))) for x in ESTADO['d']['mt']['supply']['blocks']]
    print('2º «Actualizar»:', B, '· guardado (piezas, GlobalId):', G)
    if any(i!=g for _,i,g in G): errs.append('los GlobalId guardados no corresponden a las piezas actuales')
    guardado=copy.deepcopy(ESTADO['d'])
    def abrir2(datos, et):
        ESTADO['d']=datos
        ctx=b.new_context(viewport={'width':1440,'height':900}); q=ctx.new_page(); q.on('pageerror', lambda e: errs.append(str(e)[:300]))
        ctx.route('**/*', handle2); login(q); abrir(q); q.wait_for_timeout(4000)
        r=q.evaluate(SUP); print(et, r); ctx.close(); return r
    C=abrir2(copy.deepcopy(guardado), 'al abrir en otra sesión →')
    if C!=B: errs.append('al abrir se ve otro suministro: %s (esperado %s)' % (C,B))
    # datos «contaminados» como los guardados por la versión anterior: piezas nuevas con la lista de GlobalId vieja
    sucio=copy.deepcopy(guardado)
    for bl in sucio['mt']['supply']['blocks']: bl['gs']=bl['gs']+bl['gs'][:3]
    D2=abrir2(sucio, 'con GlobalId viejo guardado →')
    if D2!=B: errs.append('con GlobalId viejo se reemplazan las piezas: %s' % D2)
    print('errors', errs)
