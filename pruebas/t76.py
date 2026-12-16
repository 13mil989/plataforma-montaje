# V04.50: en la pestaña 1, «Modelo / Versiones» y «Cargar IFC» van en una sola línea para dejarle más alto al visor
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(800)
    r=pg.evaluate("""(()=>{const q=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return {t:Math.round(b.top),b:Math.round(b.bottom),l:Math.round(b.left),r:Math.round(b.right),h:Math.round(b.height)}};
      return {sub:q('#ifcSubBar'),carga:q('#ifcCarga'),grupo:q('#tabPaneVisor .ifc-top-group'),visor:q('#viewerStage'),padre:document.getElementById('ifcCarga').parentElement.id}})()""")
    print(r)
    if r['padre']!='tabPaneVisor': errs.append('el botón de carga no se movió junto a la sub-barra')
    if abs(r['sub']['t']-r['carga']['t'])>14 or r['carga']['l']<r['sub']['r']: errs.append('«Cargar IFC» no quedó en la misma línea que Modelo / Versiones')
    if r['grupo']['h']!=0: errs.append('la fila vacía de arriba sigue ocupando espacio')
    if r['visor']['t']-r['sub']['t']>70: errs.append('el visor sigue empezando muy abajo: %d px' % (r['visor']['t']-r['sub']['t']))
    with pg.expect_file_chooser(timeout=4000) as fc: pg.click('#icCargar')
    print('Cargar IFC abre el selector de archivo:', bool(fc.value))
    pg.click('#ifcSubBar [data-sub=cmp]'); pg.wait_for_timeout(800)
    v=pg.evaluate("[getComputedStyle(document.getElementById('ifcCarga')).display, getComputedStyle(document.getElementById('cmpHost')).display]"); print('en Versiones:', v)
    if v[0]!='none' or v[1]=='none': errs.append('en Versiones y comparación no se oculta el botón de carga o no aparece la comparación')
    pg.click('#ifcSubBar [data-sub=mod]'); pg.wait_for_timeout(500)
    print('errors', errs)
