# (V04.54) V04.50/51: sin renglón propio para las sub-pestañas: en la pestaña 1 van dentro de la barra del visor; en la 5, al inicio de la barra de la sub-pestaña activa
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1900,'height':950})
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(1200)
    r=pg.evaluate("""(()=>{const q=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return {t:Math.round(b.top),b:Math.round(b.bottom),l:Math.round(b.left),r:Math.round(b.right),h:Math.round(b.height)}};
      const h=document.getElementById('ifcHead');
      return {head:q('#ifcHead'),lock:q('#btnToolsLock'),pane:q('#tabPaneVisor'),stage:q('#viewerStage'),enBarra:!!h.closest('#viewerStage [data-tool-fixed]'),
        tb:[...document.querySelectorAll('#tabPaneVisor .viewer-toolbar')].map(x=>Math.round(x.getBoundingClientRect().height))}})()""")
    print(r)
    if not r['enBarra']: errs.append('Modelo / Versiones y Cargar IFC no entraron a la barra del visor')
    if r['stage']['t']-r['pane']['t']>16: errs.append('sigue habiendo un renglón arriba del visor: %d px' % (r['stage']['t']-r['pane']['t']))
    if not r['head'] or r['head']['h']==0: errs.append('no se ven Modelo / Versiones y Cargar IFC')
    with pg.expect_file_chooser(timeout=4000) as fc: pg.click('#icCargar')
    print('Cargar IFC abre el selector de archivo:', bool(fc.value))
    pg.click('#ifcSubBar [data-sub=cmp]'); pg.wait_for_timeout(900)
    v=pg.evaluate("[document.getElementById('ifcHead').parentElement.id, getComputedStyle(document.getElementById('ifcSubBar')).display, getComputedStyle(document.getElementById('cmpHost')).display, getComputedStyle(document.getElementById('ifcCarga')).display]"); print('en Versiones:', v)
    if v[0]!='tabPaneVisor' or v[1]=='none' or v[2]=='none' or v[3]!='none': errs.append('en Versiones no quedó visible la sub-barra arriba o no aparece la comparación')
    pg.click('#ifcSubBar [data-sub=mod]'); pg.wait_for_timeout(900)
    if not pg.evaluate("!!document.getElementById('ifcHead').closest('#viewerStage [data-tool-fixed]')"): errs.append('al volver a Modelo, la sub-barra no regresó a la barra del visor')
    # pestaña 5
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    print('pestaña 5, la cabecera de la 1 se ve:', pg.is_visible('#ifcHead'))
    if pg.is_visible('#ifcHead'): errs.append('Modelo / Versiones aparece en la pestaña 5')
    for k,bar in (('mont',None),('destajos','djBar'),('partidas','ptBar'),('seguimiento','sgBar'),('incidencias','icBar'),('almacen','alBar'),('album','PANE'),('mont',None)):
        pg.click('#mtSubBar [data-sub=%s]' % k); pg.wait_for_timeout(700)
        pa=pg.evaluate("(()=>{const p=document.getElementById('mtSubBar').parentElement;return [p.id||'', p.className]})()")
        vis=pg.is_visible('#mtSubBar [data-sub=almacen]')
        print(k, '→ dentro de', pa, 'visible:', vis)
        if not vis: errs.append('la barra de sub-pestañas no se ve en %s' % k)
        if bar=='PANE' and pa[0]!='tabPaneMontadas': errs.append('en el álbum la barra debería ir arriba')
        if bar and bar!='PANE' and pa[0]!=bar: errs.append('en %s la barra no entró a su renglón (%s)' % (k, pa))
        # (V04.98) en Montaje la barra va completa (cinta oscura) y las sub-pestañas quedan justo arriba de ella
        if bar is None and not pg.evaluate("(()=>{const sb=document.getElementById('mtSubBar');return sb.nextElementSibling&&sb.nextElementSibling.id==='mtMontBar'})()"): errs.append('en Montaje las sub-pestañas deben ir arriba de la cinta')
    print('errors', errs)
