# V05.29: menú «Vistas» sin repetidos (7 vistas estándar), menú «Mis vistas» en Navegación (cargar con un clic) y la vista guarda la selección
import json, urllib.parse as up
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
OTRO="9f0c1d2e-0000-4000-8000-000000000001"
VIS=[{"id":"v-ana","user_id":OTRO,"autor":"Ana","obra_id":"o1","modelo":"nave.ifc","pestana":"visor","nombre":"Ejes sin cubierta","compartida":True,"actualizado":"2026-12-14T10:00:00Z",
      "datos":{"h":[cols[0],1],"l":[],"c":[[30,20,30],[5,0,5],1],"g":False,"p":{str(cols[1]):"#ff0000"}}}]
REQ=[]
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/vistas_compartidas' in u:
        ok=lambda d,st=200: route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
        q=up.unquote(u.split('?',1)[1]) if '?' in u else ''
        REQ.append((req.method, q, req.post_data))
        if req.method=='GET': return ok([r for r in VIS if 'obra_id=eq.'+r['obra_id'] in q])
        if req.method=='POST':
            b=json.loads(req.post_data); b=b[0] if isinstance(b,list) else b
            b=dict(b, id='v%d'%len(VIS), user_id=ME, actualizado='2026-12-15T10:00:00Z'); VIS.insert(0,b); return ok([b],201)
        if req.method=='PATCH':
            b=json.loads(req.post_data)
            for r in VIS:
                if 'id=eq.'+r['id'] in q and 'user_id=eq.'+r['user_id'] in q: r.update(b)
            return ok([])
        if req.method=='DELETE':
            VIS[:]=[r for r in VIS if not ('id=eq.'+r['id'] in q and 'user_id=eq.'+r['user_id'] in q)]; return ok([])
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    # Vistas: 7 vistas estándar visibles, sin la lista desplegable ni «Lateral» repetidos
    pg.click('#rbBar .rb-split:has(.rb-dd[data-rb-ic=cubo]) .rb-car'); pg.wait_for_timeout(250)
    vis=pg.evaluate("[...document.querySelectorAll('.rb-menu:not([hidden]) > *')].filter(e=>e.offsetParent).map(e=>e.textContent.trim())")
    print('Vistas:', vis)
    if vis!=['Vistas','Isométrica','Superior (planta)','Inferior','Frontal','Posterior','Derecha','Izquierda']: errs.append('menú Vistas: %s'%vis)
    c0=pg.evaluate("window.__mtViewerApi.camSig()"); pg.click('#rbVPost'); pg.wait_for_timeout(400)
    if pg.evaluate("window.__mtViewerApi.camSig()")==c0: errs.append('Posterior no movió la cámara')
    if pg.is_visible('#rbVPost'): errs.append('el menú Vistas no se cerró')
    # «Vistas guardadas» ya no está suelto en Modelo & Capas
    if pg.evaluate("!!document.querySelector('#rbBar .rb-g[aria-label=\"Modelo & Capas\"] #btnVistas')"): errs.append('btnVistas sigue en Modelo & Capas')
    # guardar una vista propia
    sel=pg.evaluate("window.__mtViewerApi.allIds().slice(0,3)"); pg.evaluate("ids=>window.__mtViewerApi.select(ids)", sel)
    pg.evaluate("window.__vistasAbrir()"); pg.wait_for_timeout(500); pg.fill('#vsNombre','Ejes 1-5'); pg.click('#vsGuardar'); pg.wait_for_timeout(1000); pg.click('#vsCerrar')
    pg.click('#rbMisVistasBtn'); pg.wait_for_timeout(1000)
    txt=pg.inner_text('#rbMisVistas'); print('Mis vistas:', txt.replace('\n',' | '))
    if 'Ejes 1-5' not in txt or 'Ejes sin cubierta' not in txt or 'De Ana' not in txt: errs.append('menú Mis vistas: %s'%txt)
    if '3 seleccionadas' not in txt: errs.append('no muestra la selección guardada')
    if not pg.is_visible('#btnVistas'): errs.append('falta Guardar o administrar vistas en el menú')
    # cargar la de Ana desde el menú: mueve la cámara y cierra el menú, sin abrir el diálogo
    c1=pg.evaluate("window.__mtViewerApi.camSig()")
    pg.click('#rbMisVistas [data-mv="v-ana"]'); pg.wait_for_timeout(800)
    if pg.evaluate("window.__mtViewerApi.camSig()")==c1: errs.append('cargar desde el menú no movió la cámara')
    if pg.is_visible('#rbMisVistas'): errs.append('el menú no se cerró al cargar')
    if pg.is_visible('#vsM'): errs.append('se abrió el diálogo al cargar')
    # cargar la propia: vuelve a seleccionar las 3 piezas guardadas
    pg.evaluate("window.__mtViewerApi.select([])"); pg.click('#rbMisVistasBtn'); pg.wait_for_timeout(800)
    pg.click('#rbMisVistas button:has-text("Ejes 1-5")'); pg.wait_for_timeout(600)
    s2=pg.evaluate("window.__mtViewerApi.getSelection().raw.map(Number).sort((a,b)=>a-b)"); print('selección restaurada:', s2, sorted(sel))
    if s2!=sorted(sel): errs.append('no restauró la selección: %s'%s2)
    # «Guardar o administrar vistas…» abre el diálogo
    pg.click('#rbMisVistasBtn'); pg.wait_for_timeout(500); pg.click('#btnVistas'); pg.wait_for_timeout(400)
    if not pg.is_visible('#vsM'): errs.append('no abrió el diálogo de vistas')
    pg.screenshot(path='/tmp/t122.png')
    print('errors', errs)
    b.close()
