# V04.48 y V04.49: el contratista ve en su visor (y en la pestaña 9) las observaciones de las visitas y las incidencias de la obra, solo consulta, sin notas de planeación ni dinero
import json
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
OTRA={'sg':None,'ic':None}
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/estado_obra' in u and 'sg' in u and 'incidencias' in u:
        d=OTRA if OTRA['sg'] else {'sg':None,'ic':None}
        return route.fulfill(status=200, body=json.dumps(d), content_type='application/json')
    if 'supabase.co' in u and '/rest/v1/seguimiento_fotos' in u:
        return route.fulfill(status=200, body=json.dumps([{'id':'f1','modulo':'incidencias','obs':'iA','etapa':'antes','path':'o1/a.jpg','thumb_path':'o1/a_t.jpg','tomada_en':'2026-12-14T10:00:00Z'}]), content_type='application/json')
    if 'supabase.co' in u and '/storage/v1/object/sign/seguimiento-obra' in u:
        ps=json.loads(req.post_data or '{}').get('paths',[])
        return route.fulfill(status=200, body=json.dumps([{'path':x,'signedURL':'/object/sign/seguimiento-obra/'+x+'?token=t','signedUrl':'https://x.supabase.co/storage/v1/object/sign/seguimiento-obra/'+x+'?token=t','error':None} for x in ps]), content_type='application/json')
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    if not pg.locator('#visor #vzPend').count(): errs.append('no está el botón 📋 en el visor del contratista')
    datos={'sg':{'visitas':[{'id':'v1','fecha':'2026-12-10'},{'id':'v2','fecha':'2026-12-14'}],'obs':[
        {'id':'o1','visita':'v1','tipo':'error','texto':'Falta torque en placa base','ids':[cols[0]],'zona':'Eje 4','prioridad':'alta','responsable':'Montajes del Centro','compromiso':'2026-12-12','estado':'pendiente','rev':[]},
        {'id':'o2','visita':'v1','tipo':'material','texto':'Faltan 20 tornillos A325','ids':[],'zona':'','responsable':'Grúas Apoyo','estado':'pendiente','rev':[]},
        {'id':'o3','visita':'v2','tipo':'plan','texto':'Mover grúa el lunes (interno)','ids':[],'estado':'pendiente','rev':[]},
        {'id':'o4','visita':'v1','tipo':'error','texto':'Soldadura incompleta','ids':[cols[1]],'zona':'Eje 2','responsable':'Montajes del Centro','estado':'pendiente','rev':[{'visita':'v2','estado':'atendida','nota':'Ya quedó'}]}]},
      'ic':{'list':[
        {'id':'iA','folio':'INC-001','fecha':'2026-12-13','causa':'traslado','titulo':'Viga golpeada','estado':'reparacion','responsable':'Montajes del Centro','ids':[cols[1]],'zona':'Eje 2','pres':{'lineas':[{'concepto':'Reparación','cant':1,'pu':7777}]},'cobro':{'monto':7777}},
        {'id':'iB','folio':'INC-002','fecha':'2026-12-11','causa':'diseno','titulo':'Placa mal barrenada','estado':'atendida','responsable':'Montajes del Centro','ids':[],'zona':''}]}}
    # ---------- obra que el contratista ve desde su portal (se lee de la nube) ----------
    OTRA.update(datos)
    pg.evaluate("window.__obraVisorOrig = window.__obraVisor; window.__obraVisor = function () { return { id: 'o9', nombre: 'Nave Apizaco' }; }")
    pg.evaluate("window.__pendientesAbrir()"); pg.wait_for_timeout(1800)
    t=pg.inner_text('#vpM'); print('desde la nube:', ' | '.join(x for x in t.split('\n') if x.strip())[:700])
    if 'Falta torque en placa base' not in t or 'Faltan 20 tornillos' not in t: errs.append('no se ven las observaciones pendientes')
    if 'Mover grúa' in t: errs.append('las notas internas de planeación no deben verse')
    if 'Soldadura incompleta' in t or 'INC-002' in t: errs.append('lo atendido no debe verse de inicio')
    if 'INC-001' not in t or 'En reparación' not in t: errs.append('no se ve la incidencia abierta')
    if '7,777' in t or '7777' in t: errs.append('el presupuesto o el cobro de la incidencia no debe verse')
    if 'Vencida' not in t: errs.append('no marca el compromiso vencido')
    if pg.locator('#vpM .vp-fx img').count()!=1: errs.append('no se ve la foto de la incidencia')
    pg.check('#vpTodas'); pg.wait_for_timeout(300); t=pg.inner_text('#vpM')
    if 'Soldadura incompleta' not in t or 'Ya quedó' not in t or 'INC-002' not in t: errs.append('«ver también lo atendido» no muestra lo atendido')
    pg.select_option('#vpQuien','Grúas Apoyo'); pg.wait_for_timeout(300); t=pg.inner_text('#vpM .vp-l')
    print('solo Grúas Apoyo:', ' | '.join(x for x in t.split('\n') if x.strip())[:300])
    if 'Faltan 20 tornillos' not in t or 'Falta torque' in t or 'INC-001' in t: errs.append('el filtro por responsable no funciona')
    print('globo:', pg.inner_text('#vzPend b'))
    if pg.inner_text('#vzPend b')!='3': errs.append('el globo del botón no cuenta 3 pendientes')
    pg.click('#vpM [data-x]'); pg.wait_for_timeout(300)
    pg.evaluate("window.__obraVisor = window.__obraVisorOrig")
    # ---------- obra abierta en la plataforma: pestaña 9, datos locales ----------
    pg.evaluate("(function(d){ var s=__seguimiento(); s.visitas=d.sg.visitas; s.obs=d.sg.obs; __incidencias().list=d.ic.list; })(%s)" % json.dumps(datos))
    OTRA['sg']=None
    pg.evaluate("window.__cloudVisor()"); pg.wait_for_timeout(1500)
    print('pestaña 9 abierta:', pg.evaluate("document.getElementById('v9ui').classList.contains('on')"))
    pg.click('#v9Pend'); pg.wait_for_timeout(1500)
    pg.select_option('#vpQuien',''); pg.uncheck('#vpTodas'); pg.wait_for_timeout(300)   # el filtro elegido se conserva entre aperturas
    t=pg.inner_text('#vpM'); print('pestaña 9:', ' | '.join(x for x in t.split('\n') if x.strip())[:300])
    if 'Falta torque en placa base' not in t or 'INC-001' not in t: errs.append('la pestaña 9 no muestra los pendientes de la obra abierta')
    pg.click('#vpM li:has-text("Falta torque") [data-ver]'); pg.wait_for_timeout(800)
    sel=pg.evaluate("window.__mtViewerApi.getSelection().raw")
    print('seleccionadas:', sel, '· panel abierto:', pg.evaluate("document.getElementById('vpM').classList.contains('on')"))
    if cols[0] not in [int(x) for x in sel]: errs.append('«Ver en el modelo» no marcó la pieza')
    # ---------- (V04.49) cuenta de contratista: solo ve lo suyo, con el filtro bloqueado ----------
    OTRA.update(datos)
    pg.evaluate("var q=__nube.perfil(); q.rol='contratista'; q.contratista='Grúas Apoyo'; window.__obraVisor = function () { return { id: 'o9', nombre: 'Nave Apizaco' }; }")
    pg.evaluate("window.__pendientesAbrir()"); pg.wait_for_timeout(1800)
    t=pg.inner_text('#vpM'); print('como contratista:', ' | '.join(x for x in t.split('\n') if x.strip())[:400])
    if 'Faltan 20 tornillos' not in t or 'Falta torque' in t or 'INC-001' in t or 'Montajes del Centro' in t: errs.append('el contratista ve pendientes de otros contratistas')
    if pg.is_enabled('#vpQuien'): errs.append('el filtro debe quedar bloqueado para el contratista')
    pg.check('#vpTodas'); pg.wait_for_timeout(300)
    if 'Soldadura incompleta' in pg.inner_text('#vpM') or 'INC-002' in pg.inner_text('#vpM'): errs.append('lo atendido de otros contratistas no debe verse')
    pg.uncheck('#vpTodas'); pg.click('#vpM [data-x]'); pg.wait_for_timeout(200)
    pg.evaluate("__nube.perfil().contratista=null"); pg.evaluate("window.__pendientesAbrir()"); pg.wait_for_timeout(1500)
    t=pg.inner_text('#vpM'); print('sin ligar:', ' '.join(t.split())[:300])
    if 'no está ligada' not in t or 'Faltan 20 tornillos' in t: errs.append('una cuenta de contratista sin ligar no debe ver pendientes')
    pg.click('#vpM [data-x]'); pg.evaluate("var q=__nube.perfil(); q.rol='admin'"); pg.wait_for_timeout(200)
    pg.evaluate("window.__pendientesAbrir()"); pg.wait_for_timeout(1500)
    if not pg.is_enabled('#vpQuien') or 'Montajes del Centro' not in pg.inner_text('#vpM'): errs.append('el administrador debe conservar el filtro completo')
    b.close()
print('errors', errs)
