# V04.46: enlace a la partida desde la validación en Recursos (abre 5 · Partidas con sus piezas seleccionadas)
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
PART={"id":"pp1","nombre":"Columnas eje A","clave":"P-01","tipo":"kg","precio":10,"recursos":[],"items":[{"uid":"a%d"%i,"mark":"C","ids":[i],"weightKg":1500} for i in cols[:3]]}
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/estado_obra' in u and 'partidas' in u:
        return route.fulfill(status=200, body=json.dumps([{"obra_id":"o1","partidas":{"list":[PART]}}]), content_type='application/json')
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    # la partida existe en la obra abierta
    pg.evaluate("window.__partidas().list.push(%s)" % json.dumps(PART))
    pg.evaluate("switchMainTab('visor')"); pg.wait_for_timeout(500)
    pg.evaluate("window.__recursosAbrir()"); pg.wait_for_timeout(600)
    pg.click('#recM [data-t="validar"]'); pg.wait_for_timeout(1200)
    txt=' '.join(pg.inner_text('#recM').split()); print('validar:', txt[txt.find('Obra'):][:300])
    if 'Ver en el modelo' not in txt: errs.append('no aparece el enlace «Ver en el modelo» en la partida')
    pg.click('#recM [data-a="verPartida"]'); pg.wait_for_timeout(1200)
    sel=pg.evaluate("window.__mtViewerApi.getSelection().raw"); P=pg.evaluate("[window.__partidas().activo, document.getElementById('tabPaneMontadas').classList.contains('pt-on'), document.getElementById('recM').classList.contains('on')]")
    print('seleccionadas:', sorted(sel), '| activa, partidas a la vista, recursos abierto:', P)
    if not set(cols[:3])<=set(sel): errs.append('no se seleccionaron las piezas de la partida')
    if P[0]!='pp1' or not P[1]: errs.append('no se abrió 5 · Partidas con la partida activa')
    if P[2]: errs.append('la ventana de Recursos debía cerrarse')
    b.close()
print('errors', errs)
