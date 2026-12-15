# V04.45: el contratista pide insumos desde su cuenta (botón 📦 del visor); el supervisor los aprueba o rechaza en Almacén y al surtirlos queda «Entregado»
import json, urllib.parse as up
src=open('pruebas/t28.py').read().split('with sync_playwright() as p:')[0]
exec(src)
T={'almacen_solicitudes':[]}; NID=[0]
def filtra(rows, q):
    for k,v in up.parse_qsl(q):
        if k in ('select','order','limit','offset','columns'): continue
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
        if path in T:
            L=T[path]
            if req.method=='GET': return ok(filtra(L,q)[0] if obj and filtra(L,q) else filtra(L,q))
            if req.method=='POST':
                d=json.loads(req.post_data); d=d[0] if isinstance(d,list) else d; NID[0]+=1
                d=dict({'id':'as%d'%NID[0],'creado_en':'2026-12-15T10:00:%02dZ'%NID[0],'comentario':None,'revisado_por':None},**d); L.append(d)
                return ok(d if obj else [d],201)
            if req.method=='PATCH':
                d=json.loads(req.post_data); hit=filtra(L,q)
                for r in hit: r.update(d)
                return ok(hit[0] if obj else hit)
            if req.method=='DELETE':
                hit=filtra(L,q); T[path]=[r for r in L if r not in hit]; return route.fulfill(status=204, body='')
    return _h(route, req)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader'])
    ctx=b.new_context(viewport={'width':1440,'height':900}, service_workers='block')
    pg=ctx.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('dialog', lambda d: d.accept())
    ctx.route('**/*', handle); login(pg); abrir(pg); pg.wait_for_timeout(1500)
    pg.evaluate("window.__dlg.pedir = async function (m, d) { return window.__respuesta != null ? String(window.__respuesta) : d; }")
    print('botón en el visor del contratista:', pg.locator('#visor #vzIns').count())
    if not pg.locator('#visor #vzIns').count(): errs.append('no está el botón 📦 en el visor del contratista')
    # un insumo ya dado de alta en el almacén de la obra
    pg.evaluate("switchMainTab('montadas')"); pg.wait_for_timeout(1000)
    pg.click('#mtSubBar [data-sub=almacen]'); pg.wait_for_timeout(600)
    pg.click('#alNuevo'); pg.wait_for_timeout(300)
    pg.fill('#alSide [data-nf=nombre]','Disco de corte 7"'); pg.fill('#alSide [data-nf=unidad]','pieza'); pg.fill('#alSide [data-nf=stock]','40'); pg.click('#alSide [data-a=crear]'); pg.wait_for_timeout(400)
    # el contratista pide desde su cuenta
    pg.evaluate("window.__insumosAbrir()"); pg.wait_for_timeout(1200)
    print('sugerencias del almacén:', pg.locator('#insDl option').count(), '· pide:', pg.input_value('#insM [name=pide]'))
    pg.fill('#insM [name=insumo]','Disco de corte 7"'); pg.fill('#insM [name=cant]','10'); pg.fill('#insM [name=para]','Eje 4'); pg.click('#insM [type=submit]'); pg.wait_for_timeout(1200)
    pg.fill('#insM [name=insumo]','Guantes de carnaza'); pg.fill('#insM [name=cant]','6'); pg.fill('#insM [name=unidad]','par'); pg.click('#insM [type=submit]'); pg.wait_for_timeout(1200)
    pg.fill('#insM [name=insumo]','Electrodo 6013'); pg.fill('#insM [name=cant]','5'); pg.fill('#insM [name=unidad]','kg'); pg.click('#insM [type=submit]'); pg.wait_for_timeout(1200)
    R=T['almacen_solicitudes']; print('pedidos:', [(r['insumo'], r['cant'], r['estado'], r['item'] is not None) for r in R], '· mis pedidos:', pg.locator('#insM li').count())
    if len(R)!=3 or any(r['estado']!='enviada' for r in R) or not R[0]['item']: errs.append('los pedidos del contratista no quedaron por revisar')
    if 'Por revisar' not in pg.inner_text('#insM ul'): errs.append('el contratista no ve el estado de sus pedidos')
    pg.click('#insM [data-x]'); pg.wait_for_timeout(300)
    # el supervisor los filtra en Almacén
    pg.evaluate("window.__almacenPedidosRecargar()"); pg.wait_for_timeout(1000)
    print('por revisar en Almacén:', pg.locator('#alSide tr[data-asc]').count())
    if pg.locator('#alSide tr[data-asc]').count()!=3: errs.append('el almacén no muestra los pedidos de contratistas por revisar')
    pg.click('#alSide tr[data-asc="%s"] [data-a=ascok]' % R[0]['id']); pg.wait_for_timeout(900)
    pg.click('#alSide tr[data-asc="%s"] [data-a=ascok]' % R[1]['id']); pg.wait_for_timeout(900)
    pg.evaluate("window.__respuesta = 'Usa el 7018 que ya hay'"); pg.click('#alSide tr[data-asc="%s"] [data-a=ascno]' % R[2]['id']); pg.wait_for_timeout(900)
    A=pg.evaluate("__almacen()")
    print('revisados:', [(r['insumo'], r['estado'], r.get('comentario')) for r in R], '· insumos:', [i['nombre'] for i in A['items']], '· por surtir:', [(s['cant'], s['estado'], bool(s.get('nube'))) for s in A['sols']])
    if [r['estado'] for r in R]!=['aprobada','aprobada','rechazada'] or len(A['sols'])!=2 or len(A['items'])!=2: errs.append('aprobar o rechazar no dejó las solicitudes por surtir y el insumo nuevo')
    # al surtir, el pedido del contratista queda entregado
    it=A['items'][0]; c='#alSide [data-it="%s"]' % it['id']
    so=[s for s in A['sols'] if s['item']==it['id']][0]
    pg.click('#alSide tr[data-s="%s"] [data-a=surtir]' % so['id']); pg.wait_for_timeout(300); pg.click(c+' [data-a=guardarMov]'); pg.wait_for_timeout(1000)
    print('después de surtir:', R[0]['estado'], pg.evaluate("__almacenEstado('%s')" % it['id'])['stock'])
    if R[0]['estado']!='surtida': errs.append('surtir no marcó el pedido del contratista como entregado')
    pg.evaluate("window.__insumosAbrir()"); pg.wait_for_timeout(1200)
    t=pg.inner_text('#insM ul'); print('lo que ve el contratista:', ' | '.join(t.split('\n'))[:300])
    if 'Entregado' not in t or 'Rechazado' not in t or 'Usa el 7018' not in t: errs.append('el contratista no ve entregado, rechazado y el motivo')
    print('errors', errs)
