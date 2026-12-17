# V04.92: área de extracción POR PÁGINA — cada página con su propia área (la tabla cambia de lugar), las páginas sin área
# heredan la de la anterior (o se omiten), vista previa con el desglose por página y todas las marcas de todas las páginas
import json
src=open('pruebas/t100.py').read().split('D=\'pruebas/datos/remisiones/\'')[0]
exec(src)
D='pruebas/datos/remisiones/'
H=792.0
def rect(ytop, filas):     # rectángulo (fracciones) desde el encabezado de la tabla hasta su última fila
    return [0.03, (H-ytop-10)/H, 0.9, (H-ytop+16+14*(filas-1)+6)/H]
R1, R2, R3 = rect(H-150,2), rect(H-420,2), rect(H-200,1)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle2); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.remisionBlocks.length=0; renderRemisionBlocks(); window.__dlg.confirmar=async()=>true; localStorage.removeItem('plat_rem_area'); switchMainTab('remisiones')")
    pg.set_input_files('#remisionFileInput', [D+'R-multi.pdf']); pg.wait_for_function("remisionBlocks.length>=1", timeout=60000); pg.wait_for_timeout(500)
    print('carga automática:', pg.evaluate("remisionBlocks[0].items.map(i=>i.mark+'x'+i.qty)"))
    pg.evaluate("remArea(0)"); pg.wait_for_timeout(1500)
    def prev(): return pg.evaluate("[...document.querySelectorAll('#remAreaM .ra-tab tbody tr')].map(r=>r.cells[0].textContent+'x'+r.cells[1].textContent)")
    def tira(): return pg.evaluate("[...document.querySelectorAll('#remAreaM .ra-pg')].map(b=>b.textContent)")
    # 1) solo la página 1 con área, heredando: las páginas 2 y 3 usan la misma (la tabla de la 2 está en otro lugar → se pierde)
    pg.evaluate("(r)=>__remAreaApi.fijar(r,1)", R1); pg.wait_for_timeout(1500)
    print('pág.1 con área, las demás la heredan →', prev(), tira())
    # 2) área propia en la página 2
    pg.evaluate("__remAreaApi.pagina(2)"); pg.wait_for_timeout(800)
    pg.evaluate("(r)=>__remAreaApi.fijar(r)", R2); pg.wait_for_timeout(1500)
    print('pág.2 con su área (la 3 hereda la de la 2) →', prev(), tira())
    # 3) área propia en la página 3
    pg.evaluate("__remAreaApi.pagina(3)"); pg.wait_for_timeout(800)
    pg.evaluate("(r)=>__remAreaApi.fijar(r)", R3); pg.wait_for_timeout(1500)
    fin=prev(); print('cada página con su área →', fin, tira())
    print('desglose:', pg.evaluate("(document.querySelector('#remAreaM .ra-pp')||{}).textContent"))
    if sorted(fin)!=['C1x12','V1x3']: errs.append('todas las páginas: esperado C1x12, V1x3 · obtenido %s' % fin)
    pg.screenshot(path='/tmp/rem_area_pag.png')
    # 4) sin heredar: borrar el área de la 3 → la 3 no se lee
    pg.evaluate("__remAreaApi.heredar(false); __remAreaApi.fijar(null)"); pg.wait_for_timeout(1500)
    sh=prev(); print('sin heredar y sin área en la pág.3 →', sh, tira())
    if sorted(sh)!=['C1x7','V1x3']: errs.append('sin heredar: %s' % sh)
    pg.evaluate("(r)=>__remAreaApi.fijar(r)", R3); pg.wait_for_timeout(1500)
    pg.evaluate("__remAreaApi.aplicar()"); pg.wait_for_timeout(400)
    it=pg.evaluate("remisionBlocks[0].items.map(i=>i.mark+'x'+i.qty)"); ar=pg.evaluate("JSON.stringify(remisionBlocks[0].area)")
    print('remisión tras aplicar:', it, '· área guardada:', ar[:120])
    if sorted(it)!=['C1x12','V1x3']: errs.append('aplicar')
    # 5) al volver a abrir, recuerda las 3 áreas
    pg.evaluate("remArea(0)"); pg.wait_for_timeout(2500)
    re=prev(); print('al reabrir →', re, tira())
    if sorted(re)!=['C1x12','V1x3']: errs.append('no recuerda las áreas por página')
    print('errors', errs)
