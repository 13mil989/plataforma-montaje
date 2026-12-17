# V05.03: Versiones del IFC — sin comparación A/B; solo la lista (cargar nueva versión, trabajar con otra, eliminar); en uso la más reciente
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1600,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.context.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("document.querySelector('#ifcHead [data-sub=cmp]').click()"); pg.wait_for_timeout(1500)
    R=pg.evaluate("""(()=>({ ab: document.querySelectorAll('#cmpHost input[name=cmpA], #cmpHost input[name=cmpB]').length, comparar: !!document.getElementById('cmpGo'), vista3d: !!document.getElementById('cmpCanvas'),
      filas: [...document.querySelectorAll('#cmpVers .cmp-ver li')].map(li=>li.innerText.replace(/\\s+/g,' ').slice(0,90)), subir: !!document.getElementById('cmpSubir'), nota: !!document.querySelector('#cmpVers .ver-nota'),
      enUso: document.querySelectorAll('#cmpVers li.vig').length }))()""")
    print(json.dumps(R, ensure_ascii=False, indent=1))
    if R['ab'] or R['comparar'] or R['vista3d']: errs.append('la comparación A/B debía quitarse')
    if not R['filas'] or R['enUso']!=1 or not R['nota']: errs.append('lista de versiones')
    pg.screenshot(path='/tmp/versiones.png', clip={'x':0,'y':0,'width':1600,'height':420})
    print('errors', errs)
