# Remisiones: papelera e historial — borrar marca, remisión y "Limpiar todo" las manda a la papelera; «Historial» las recupera (también desde versiones guardadas)
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
HIST[:]=[{"version":9,"guardado_en":"2026-12-12T10:00:00Z","guardado_por":ME,"remisiones":[
  {"id":"r1","name":"R-001","color":"#2563EB","date":"2026-12-08","items":[{"id":"i1","mark":"C1A","qty":1},{"id":"i9","mark":"V1B","qty":2}]},
  {"id":"r7","name":"R-007 manual","color":"#DC2626","date":"2026-12-09","items":[{"id":"i7","mark":"C1B","qty":1}]}]}]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg)
    R="JSON.stringify((window.remisionBlocks||[]).map(b=>[b.name,(b.items||[]).map(i=>i.mark)]))"
    print('al abrir:', pg.evaluate(R), '· botón historial:', pg.evaluate("[...document.querySelectorAll('button')].some(b=>b.textContent.includes('Historial'))"))
    pg.evaluate("removeMarkFromBlock(0,0)"); pg.wait_for_timeout(300)
    pap=pg.evaluate("(window.remisionPapelera||[]).map(p=>p.motivo+':'+p.b.items.map(i=>i.mark))")
    print('tras quitar marca:', pg.evaluate(R), '· papelera:', pap)
    if pap!=['Quitar marca:C1A']: errs.append('papelera marca')
    pg.evaluate("window.__remHistorial()"); pg.wait_for_timeout(800)
    items=pg.evaluate("[...document.querySelectorAll('.rh-it b')].map(b=>b.textContent)")
    print('historial ofrece:', items)
    if len(items)<2: errs.append('historial no ofrece papelera y versión guardada')
    pg.evaluate("document.querySelector('.rh-it [data-i]').click()"); pg.wait_for_timeout(300)
    print('tras recuperar:', pg.evaluate(R))
    if 'C1A' not in pg.evaluate(R): errs.append('no recuperó la marca')
    pg.evaluate("document.querySelector('.rh-fondo [data-x]').click()")
    pg.evaluate("removeRemisionBlock(0)"); pg.wait_for_timeout(300)
    print('tras quitar remisión:', pg.evaluate(R), '· en papelera:', pg.evaluate("window.remisionPapelera.length"))
    pg.evaluate("window.__remHistorial()"); pg.wait_for_timeout(800)
    n=pg.evaluate("document.querySelectorAll('.rh-it').length"); print('candidatos tras borrar remisión:', n)
    pg.evaluate("[...document.querySelectorAll('.rh-it [data-i]')].forEach(b=>b.click())"); pg.wait_for_timeout(300)
    pg.evaluate("document.querySelector('.rh-fondo [data-x]').click()")
    print('tras recuperar todo:', pg.evaluate(R))
    pg.evaluate("clearAllRemisionBlocks()"); pg.wait_for_timeout(300)
    print('tras limpiar todo:', pg.evaluate(R), '· papelera:', pg.evaluate("window.remisionPapelera.length"))
    if pg.evaluate("window.remisionBlocks.length")!=0: errs.append('limpiar todo no limpió')
    B=json.loads(pg.evaluate("JSON.stringify(window.__cloudBody())"))
    print('papelera viaja en el guardado:', len(B.get('remisionesPapelera',[])))
    if not B.get('remisionesPapelera'): errs.append('papelera no se guarda')
    print('errors', errs)
