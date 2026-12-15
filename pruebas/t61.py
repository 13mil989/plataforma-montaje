# V04.43: bolsas alternas en Recursos (estado de cuenta, pago real) e incidencias en la pestaña 5 (presupuesto validado que entra a la bolsa de incidencias)
import json, base64, urllib.parse as up
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
T={'bolsas':[], 'bolsa_movimientos':[]}; FOTOS=[]; NID=[0]
REC=[{"id":"r1","clave":"MO-01","nombre":"Cuadrilla de soldadores","tipo":"personal","costo":3500,"unidad_costo":"dia","activo":True,"moneda":"MXN"},
     {"id":"r2","clave":"IN-01","nombre":"Pintura primer","tipo":"insumo","costo":850,"unidad_costo":"lote","activo":True,"moneda":"MXN"}]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAgAAAAICAIAAABLbSncAAAAEklEQVR4nGP4z8CAFWEXHbQSACj/P8Fu7N9hAAAAAElFTkSuQmCC')
open('/tmp/foto_inc.png','wb').write(PNG)
def filtra(rows, q):
    for k,v in up.parse_qsl(q):
        if k in ('select','order','limit','offset','columns'): continue
        if k=='or':
            alts=v.strip('()').split(',')
            def okor(r):
                for a in alts:
                    c,op,val=a.split('.',2)
                    if op=='eq' and str(r.get(c))==val: return True
                    if op=='is' and val=='null' and r.get(c) is None: return True
                return False
            rows=[r for r in rows if okor(r)]; continue
        op,_,val=v.partition('.')
        if op=='eq': rows=[r for r in rows if str(r.get(k))==val]
        elif op=='is' and val=='null': rows=[r for r in rows if r.get(k) is None]
    m=re.search(r'limit=(\d+)', q)
    return rows[:int(m.group(1))] if m else rows
_h=handle
def handle(route, req):
    u=req.url
    if 'supabase.co' in u and '/rest/v1/' in u:
        path=u.split('/rest/v1/')[-1].split('?')[0]; q=u.split('?')[1] if '?' in u else ''
        obj='pgrst.object' in req.headers.get('accept','')
        ok=lambda d,st=200: route.fulfill(status=st, body=json.dumps(d), content_type='application/json')
        if path=='recursos': return ok(REC)
        if path in T:
            L=T[path]
            if req.method=='GET': return ok(filtra(L,q)[0] if obj and filtra(L,q) else filtra(L,q))
            if req.method=='POST':
                d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; NID[0]+=1
                d=dict({'id':'%s%d'%(path[:2],NID[0]),'creado_en':'2026-12-15T10:00:%02dZ'%NID[0],'activa':True,'pagado':None,'ref':None,'comentario':None,'firma':None,'obra_id':None},**d); L.append(d)
                return ok(d if obj else [d],201)
            if req.method=='PATCH':
                d=json.loads(req.post_data); hit=filtra(L,q)
                for r in hit: r.update(d)
                return ok(hit[0] if obj else hit)
            if req.method=='DELETE':
                hit=filtra(L,q); T[path]=[r for r in L if r not in hit]; return route.fulfill(status=204, body='')
        if path=='seguimiento_fotos':
            if req.method=='POST':
                d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; d['id']='f%d'%len(FOTOS); FOTOS.append(d)
                return ok(d if obj else [d],201)
            return ok(filtra(FOTOS,q))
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
    pg.evaluate("window.__dlg.pedir = async function (m, d) { return window.__respuesta != null ? String(window.__respuesta) : d; }")
    # ---------- incidencias ----------
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1000)
    pg.click('#mtSubBar [data-sub=incidencias]'); pg.wait_for_timeout(800)
    print('pestaña de incidencias visible:', pg.is_visible('#icSide'), pg.is_visible('#icBar'))
    if not pg.is_visible('#icSide'): errs.append('no se ve la pestaña de incidencias')
    pg.evaluate("__mtViewerApi.select(%s)" % json.dumps(cols[:3])); pg.wait_for_timeout(700)
    pg.click('#icNueva'); pg.wait_for_timeout(500)
    IC=pg.evaluate("__incidencias()"); x=IC['list'][0]; print('incidencia:', x['folio'], x['estado'], len(x['ids']), x['zona'])
    if len(x['ids'])!=3: errs.append('la incidencia no quedó ligada a las piezas')
    card='#icSide .sg-ob[data-i="%s"]' % x['id']
    pg.fill(card+' textarea[data-f=titulo]','Columna C3 golpeada en el traslado'); pg.locator(card+' textarea[data-f=titulo]').dispatch_event('change')
    pg.select_option(card+' select[data-f=causa]','traslado'); pg.wait_for_timeout(300)
    pg.evaluate("__mtViewerApi.select([])"); pg.wait_for_timeout(700)
    lk=pg.evaluate("__mtViewerApi.stateOf(%d)" % cols[0]); print('color de la pieza con incidencia pendiente:', lk)
    if not (lk and isinstance(lk['look'], list) and lk['look'][0]>180 and lk['look'][1]<90): errs.append('la incidencia pendiente no se pinta de rojo')
    # presupuesto: un concepto del catálogo y uno personalizado
    pg.wait_for_timeout(300); print('conceptos del catálogo ofrecidos:', pg.locator(card+' select[data-a2=cat] option').count()-1)
    pg.select_option(card+' select[data-a2=cat]','r1'); pg.wait_for_timeout(300)
    pg.fill(card+' tr[data-l] input[data-lf=cant]','2'); pg.locator(card+' tr[data-l] input[data-lf=cant]').dispatch_event('change'); pg.wait_for_timeout(300)
    pg.click(card+' [data-a=lnueva]'); pg.wait_for_timeout(300)
    tr=pg.locator(card+' tr[data-l]').nth(1)
    tr.locator('input[data-lf=concepto]').fill('Enderezado en taller'); tr.locator('input[data-lf=concepto]').dispatch_event('change'); pg.wait_for_timeout(200)
    tr=pg.locator(card+' tr[data-l]').nth(1); tr.locator('input[data-lf=pu]').fill('4000'); tr.locator('input[data-lf=pu]').dispatch_event('change'); pg.wait_for_timeout(300)
    tot=pg.evaluate("__incidenciaTotal(__incidencias().list[0])"); print('presupuesto:', tot)
    if abs(tot-11000)>0.01: errs.append('el presupuesto no suma bien (%s)' % tot)
    # foto antes
    pg.locator(card+' input[data-fo=antes]').set_input_files('/tmp/foto_inc.png'); pg.wait_for_timeout(3000)
    print('fotos:', [(f.get('modulo'), f.get('etapa'), f['path'].split('/')[1]) for f in FOTOS])
    if len(FOTOS)!=1 or FOTOS[0].get('modulo')!='incidencias' or FOTOS[0].get('etapa')!='antes': errs.append('la foto de antes no se guardó como de incidencias')
    # validación por Recursos (Josué es admin): entra a la bolsa de incidencias de la obra
    pg.click(card+' [data-a=validar]'); pg.wait_for_timeout(1500)
    print('bolsas:', [(b0['nombre'], b0['tipo'], b0['obra_id']) for b0 in T['bolsas']], '· movimientos:', [(m['tipo'], m['estado'], m['monto'], m['ref']) for m in T['bolsa_movimientos']])
    if not T['bolsa_movimientos'] or T['bolsa_movimientos'][0]['monto']!=11000 or T['bolsa_movimientos'][0]['estado']!='autorizado': errs.append('al validar no entró el monto a la bolsa de incidencias')
    print('etiqueta:', pg.inner_text(card+' details summary'))
    # si el presupuesto cambia, deja de contar como validado
    tr=pg.locator(card+' tr[data-l]').nth(1); tr.locator('input[data-lf=pu]').fill('5000'); tr.locator('input[data-lf=pu]').dispatch_event('change'); pg.wait_for_timeout(300)
    print('tras el cambio:', pg.inner_text(card+' details summary'))
    if 'Cambió' not in pg.inner_text(card+' details summary'): errs.append('no avisa que el presupuesto cambió después de validarse')
    pg.select_option(card+' select[data-f=estado]','atendida'); pg.wait_for_timeout(700)
    lk=pg.evaluate("__mtViewerApi.stateOf(%d)" % cols[0]); print('color ya atendida:', lk)
    if not (lk and isinstance(lk['look'], list) and lk['look'][1]>60 and lk['look'][1]>3*lk['look'][0]): errs.append('la incidencia atendida no se pinta de verde')
    bd=pg.evaluate("__cloudBody().incidencias"); print('se guarda con la obra:', bd and len(bd['list']))
    if not bd or len(bd['list'])!=1: errs.append('las incidencias no van en los datos de la obra')
    print('en la lista de permisos:', pg.evaluate("document.documentElement.innerHTML.indexOf('5 · Incidencias (retrabajos)')>0"))
    # ---------- bolsas alternas en Recursos ----------
    pg.evaluate("window.__recursosAbrir()"); pg.wait_for_timeout(1200)
    pg.click('#recM [data-t=bolsas]'); pg.wait_for_timeout(1500)
    print('bolsas en Recursos:', pg.locator('#recM tr[data-bid]').count())
    pg.click('#recM [data-b=nueva]'); pg.wait_for_timeout(400)
    f='#recM form[data-bf=bolsa]'
    pg.fill(f+' input[name=nombre]','Renta de grúa 50 t'); pg.fill(f+' input[name=origen]','Presupuesto de la obra'); pg.select_option(f+' select[name=obra_id]','o1'); pg.fill(f+' input[name=monto_inicial]','50000')
    pg.click(f+' button[type=submit]'); pg.wait_for_timeout(1200)
    g=[b0 for b0 in T['bolsas'] if b0['nombre']=='Renta de grúa 50 t']; print('bolsa creada:', g and (g[0]['obra_id'], g[0]['monto_inicial'], g[0]['tipo']))
    if not g: errs.append('no se creó la bolsa alterna')
    else:
        # desde Destajos se pide a la bolsa (se simula con la misma función que usa la tarjeta del destajo)
        pg.evaluate("window.__bolsas.pedir({ bolsa_id: '%s', obra_id: 'o1', monto: 12000, categoria: 'Renta', concepto: 'Semana 51', contratista: 'Grúas del Centro', ref: 'destajo:d1' })" % g[0]['id']); pg.wait_for_timeout(500)
        pg.click('#recM [data-b=recargar]'); pg.wait_for_timeout(1500)
        pg.click('#recM tr[data-bid="%s"] [data-b=cuenta]' % g[0]['id']); pg.wait_for_timeout(800)
        print('movimientos en el estado de cuenta:', pg.locator('#recM tr[data-mid]').count())
        pg.evaluate("window.__respuesta = 9000")
        pg.click('#recM tr[data-mid] [data-b=pagar]'); pg.wait_for_timeout(1200)
        m=[m for m in T['bolsa_movimientos'] if m.get('ref')=='destajo:d1'][0]; print('pago real:', m['estado'], m['monto'], m['pagado'])
        if m['estado']!='pagado' or float(m['pagado'])!=9000: errs.append('no se registró el pago real')
        txt=pg.inner_text('#recM .rc-body'); print('cuenta:', ' '.join(txt.split())[:260])
        if '41,000.00' not in txt or '3,000.00' not in txt: errs.append('el estado de cuenta no descuenta el pago real (disponible 41,000 y 3,000 sin pagar)')
    print('errors', errs)
