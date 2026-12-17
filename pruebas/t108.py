# V05.01: paleta de 15 colores pastel en todos los selectores de color (además del selector normal en «Más colores…»)
# y color elegible para lo NO suministrado en Montaje
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1600,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("localStorage.removeItem('plat_mont_capas'); switchMainTab('montadas')"); pg.wait_for_timeout(1500)
    pg.evaluate("mtSetView('mont')"); pg.wait_for_timeout(300)
    lin=lambda h: pg.evaluate("(h)=>window.__mtViewerApi.hexToRgb(h).map(v=>Math.round(v*255)).join(',')", h)
    # 1) No suministrado
    pg.click('label:has(#mcRColor)'); pg.wait_for_timeout(300)
    n=pg.evaluate("document.querySelectorAll('.pal-pop .pal-c').length"); print('paleta al abrir el color de «No suministrado»:', n, 'colores')
    if n!=15: errs.append('la paleta debe tener 15 colores')
    pg.screenshot(path='/tmp/paleta.png', clip={'x':0,'y':0,'width':1600,'height':330})
    pg.click('.pal-pop [data-c="#BAE1FF"]'); pg.wait_for_timeout(400)
    g=pg.evaluate("(()=>{const ids=window.__mtViewerApi.allIds(); for(const i of ids){const o=__mtOverride(+i); if(o&&o.soft) return o.rgb.map(v=>Math.round(v*255)).join(',')} return null})()")
    print('no suministrado →', g, 'esperado', lin('#BAE1FF'), '· guardado:', pg.evaluate("mtCapasEstado().rhex"), '· paleta cerrada:', not pg.evaluate("__paleta.abierta()"))
    if g!=lin('#BAE1FF') or pg.evaluate("mtCapasEstado().rhex").upper()!="#BAE1FF": errs.append('color de no suministrado')
    # 2) Color para marcar montaje
    pg.click('label:has(#mtMountColor)'); pg.wait_for_timeout(300)
    pg.click('.pal-pop [data-c="#FFB3BA"]'); pg.wait_for_timeout(300)
    print('color de montaje:', pg.evaluate("montajeState.mountColor"))
    if pg.evaluate("montajeState.mountColor").upper()!='#FFB3BA': errs.append('color de montaje desde la paleta')
    # 3) Esc cierra; «Más colores…» abre el selector normal sin errores
    pg.click('label:has(#mcColor)'); pg.wait_for_timeout(200); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    if pg.evaluate("__paleta.abierta()"): errs.append('Esc no cierra la paleta')
    pg.click('label:has(#mcColor)'); pg.wait_for_timeout(200); pg.click('.pal-pop .pal-mas'); pg.wait_for_timeout(300)
    print('«Más colores…» cierra la paleta:', not pg.evaluate("__paleta.abierta()"))
    # 4) color de una remisión (pestaña 3)
    pg.keyboard.press('Escape'); pg.evaluate("switchMainTab('remisiones')"); pg.wait_for_timeout(800)
    pg.click('#remisionBlocksList .block-color-picker'); pg.wait_for_timeout(300)
    pg.click('.pal-pop [data-c="#B5EAD7"]'); pg.wait_for_timeout(400)
    print('color de la remisión:', pg.evaluate("remisionBlocks[0].color"))
    if pg.evaluate("remisionBlocks[0].color").upper()!='#B5EAD7': errs.append('color de remisión desde la paleta')
    print('errors', errs)
