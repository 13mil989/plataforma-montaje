# Tablero de empresa: avance, pronóstico de término, toneladas por mes y resumen que se guarda con la obra
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
import datetime
H=datetime.date.today()
def dd(n): return (H+datetime.timedelta(days=n)).isoformat()
# más montaje con fechas en las últimas semanas para el pronóstico
MT['mounted']=[dict(U(i),color="#16A34A",date=dd(-k*3)) for k,i in enumerate(cols+beams[:20])]
MT['seq']=SEQ
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_page(viewport={'width':1440,'height':900}); pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('dialog', lambda d: d.accept())
    pg.context.route('**/*', handle); login(pg); pg.wait_for_timeout(2500)
    pg.click('#pEmp'); pg.wait_for_timeout(800)
    print(json.dumps([[r['o']['nombre'], r['estado'], round(r['kgMont']), round(r['r4'])] for r in pg.evaluate("window.__empresaDatos()")])[:600])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    abrir(pg)
    body=pg.evaluate("JSON.stringify(window.__cloudBody().resumen)"); print('resumen:', body[:300])
    print('errors', errs)
