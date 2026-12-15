# V04.43: reporte de seguimiento de obra (visitas): anotaciones ligadas al modelo, fotos en su galería, seguimiento en la siguiente visita
import json, base64, os
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
FOTOS=[]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAIAAABLbSncAAAAEklEQVR4nGP4z8CAFWEXHbQSACj/P8Fu7N9hAAAAAElFTkSuQmCC')
open('/tmp/foto_seg.png','wb').write(PNG)
_h=handle
def handle(route, req):
    u=req.url
    if '/rest/v1/seguimiento_fotos' in u:
        if req.method=='POST':
            d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; d['id']='f%d'%len(FOTOS); FOTOS.append(d)
            obj='pgrst.object' in req.headers.get('accept','')
            return route.fulfill(status=201, body=json.dumps(d if obj else [d]), content_type='application/json')
        if req.method=='DELETE':
            m=re.search(r'id=eq\.([^&]+)',u); FOTOS[:]=[f for f in FOTOS if f['id']!=m.group(1)]; return route.fulfill(status=204, body='')
        return route.fulfill(status=200, body=json.dumps(FOTOS), content_type='application/json')
    if '/storage/v1/object/sign/seguimiento-obra' in u and req.method=='POST':
        d=json.loads(req.post_data or '{}')
        if 'paths' in d: return route.fulfill(status=200, body=json.dumps([{"path":p,"signedURL":"/object/sign/seguimiento-obra/"+p+"?token=t","error":None} for p in d['paths']]), content_type='application/json')
    if '/storage/v1/object/sign/seguimiento-obra' in u and req.method=='GET':
        return route.fulfill(status=200, body=PNG, content_type='image/png')
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    print('modelo cargado:', pg.evaluate("__mtViewerApi.hasModel()"))
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1000)
    pg.click('#mtSubBar [data-sub=seguimiento]'); pg.wait_for_timeout(800)
    print('pestaña visible:', pg.is_visible('#sgSide'), '· barra:', pg.is_visible('#sgBar'), '· barra de montaje oculta:', not pg.is_visible('#tabPaneMontadas .mt-bar:not(#sgBar)'))
    if not pg.is_visible('#sgSide'): errs.append('no se ve la pestaña de seguimiento')
    pg.click('#sgNueva'); pg.wait_for_timeout(300)
    pg.evaluate("__mtViewerApi.select(%s)" % json.dumps(cols[:2])); pg.wait_for_timeout(900)
    print('piezas seleccionadas que ve el formulario:', pg.inner_text('#sgNSel'))
    pg.select_option('#sgTipo','error'); pg.select_option('#sgPrio','alta'); pg.fill('#sgTexto','Casquillo mal soldado en columna'); pg.fill('#sgResp1','Contratista Pérez')
    pg.check('#sgUsaSel'); pg.click('#sgAgregar'); pg.wait_for_timeout(400)
    pg.select_option('#sgTipo','acierto'); pg.fill('#sgTexto','Buen avance en la fachada norte'); pg.click('#sgAgregar'); pg.wait_for_timeout(400)
    pg.select_option('#sgTipo','material'); pg.fill('#sgTexto','Faltan 40 tornillos A325'); pg.click('#sgAgregar'); pg.wait_for_timeout(400)
    SG=pg.evaluate("__seguimiento()"); print('visitas:', len(SG['visitas']), '· anotaciones:', [(o['tipo'], len(o['ids']), o['estado'], o['zona']) for o in SG['obs']])
    if len(SG['obs'])!=3 or SG['obs'][0]['ids']!=cols[:2]: errs.append('la anotación no quedó ligada a las piezas seleccionadas')
    pg.evaluate("__mtViewerApi.select([])"); pg.wait_for_timeout(800)
    lk=pg.evaluate("__mtViewerApi.stateOf(%d)" % cols[0]); print('color en el modelo del error pendiente:', lk)
    if not (lk and isinstance(lk['look'], list) and lk['look'][0]>180 and lk['look'][1]<90): errs.append('el error pendiente no se pinta de rojo en el modelo')
    print('planeación de la siguiente semana:', pg.inner_text('#sgSide .sg-plan') if pg.is_visible('#sgSide .sg-plan') else None)
    # foto en la anotación
    inp=pg.locator('#sgSide .sg-ob[data-o="%s"] input[type=file]' % SG['obs'][0]['id'])
    inp.set_input_files('/tmp/foto_seg.png'); pg.wait_for_timeout(3000)
    print('fotos en la nube:', [(f['visita'] is not None, f['obs'], f['path'].split('/')[0]) for f in FOTOS])
    if len(FOTOS)!=1 or FOTOS[0]['obs']!=SG['obs'][0]['id']: errs.append('la foto no se guardó ligada a la anotación')
    print('miniatura en la tarjeta:', pg.locator('#sgSide .sg-ob img[data-foto]').count())
    if pg.locator('#sgSide .sg-ob img[data-foto]').count()!=1: errs.append('no se ve la foto en la tarjeta')
    bd=pg.evaluate("__cloudBody().seguimiento"); print('se guarda con la obra:', bd and len(bd['obs']))
    if not bd or len(bd['obs'])!=3: errs.append('el seguimiento no va en los datos de la obra')
    # siguiente visita: el error y el material aparecen para darles seguimiento; el acierto no
    pg.wait_for_timeout(50); pg.click('#sgNueva'); pg.wait_for_timeout(400)
    prev=pg.locator('#sgSide .sg-ob [data-a=atendida]').count(); print('pendientes de la visita anterior con botones de seguimiento:', prev)
    if prev!=2: errs.append('en la siguiente visita no aparecen los pendientes anteriores')
    pg.click('#sgSide .sg-ob[data-o="%s"] [data-a=atendida]' % SG['obs'][0]['id']); pg.wait_for_timeout(600)
    o=pg.evaluate("__seguimiento().obs[0]"); print('error tras la revisión:', o['estado'], o['rev'])
    if o['estado']!='atendida' or len(o['rev'])!=1: errs.append('no quedó registrada como atendida')
    lk=pg.evaluate("__mtViewerApi.stateOf(%d)" % cols[0]); print('color del error ya atendido:', lk)
    if not (lk and isinstance(lk['look'], list) and lk['look'][1]>60 and lk['look'][1]>3*lk['look'][0]): errs.append('el error atendido no se pinta de verde')
    print('pendientes en la obra:', pg.inner_text('#sgSide .sg-k.rojo b'), '· contador de la pestaña:', pg.inner_text('#sgCount'))
    # la visita anterior sigue mostrando lo que se anotó ese día
    pg.select_option('#sgSel', SG['visitas'][0]['id']); pg.wait_for_timeout(400)
    print('anotaciones en la primera visita:', pg.locator('#sgSide .sg-ob').count())
    # reporte en PDF
    with pg.expect_popup() as pop: pg.click('#sgPdf')
    w=pop.value; w.wait_for_timeout(1500); html=w.content(); print('reporte:', 'Casquillo mal soldado' in html, 'Reporte de seguimiento de obra' in html, '<img' in html)
    if 'Casquillo mal soldado' not in html: errs.append('el reporte para PDF no tiene las anotaciones')
    w.close()
    # permisos: la pestaña aparece en la lista de accesos
    print('en la lista de permisos:', pg.evaluate("document.documentElement.innerHTML.indexOf(\"5 · Reporte de seguimiento de obra\")>0"))
    print('errors', errs)
